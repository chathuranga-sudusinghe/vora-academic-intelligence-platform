"""Setting a password with a one-time set-up code (W16)."""

import hashlib
import hmac
from typing import LiteralString
from uuid import UUID

import psycopg
import structlog
from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool

from vora_aip.db.transactions import find_active_institution, institution_transaction
from vora_aip.identity.attempts import count_attempt, give_back
from vora_aip.identity.audit import add_staff_event
from vora_aip.identity.password_rules import check_new_password
from vora_aip.identity.passwords import PasswordChecker, TooBusyError
from vora_aip.identity.sign_in import Account, find_account

logger = structlog.stdlib.get_logger(__name__)


class SetupRefusedError(Exception):
    """The set-up failed. The reason is in the audit table only, and never reaches the person."""


class OutcomeUnknownError(Exception):
    """The database went away while it saved the change, so it can be saved or not."""


def hash_setup_code(setup_code: str) -> bytes:
    """Return what the database stores. Spaces around a copied code do not count."""
    return hashlib.sha256(setup_code.strip().encode()).digest()


async def set_up_password(
    pool: AsyncConnectionPool,
    passwords: PasswordChecker,
    *,
    institution_identifier: str,
    username: str,
    setup_code: str,
    new_password: str,
    address: str | None,
    request_id: UUID,
) -> None:
    """Use the code, save the password and end the sessions of the account.

    It raises ``PasswordRuleError``, ``SetupRefusedError``, ``TooManyAttemptsError``,
    ``TooBusyError`` or ``OutcomeUnknownError``. Every counted attempt costs one password hash, so
    that the time taken says nothing about the account. No database connection is held meanwhile.
    """
    username = username.strip().lower()  # stored in lower case
    check_new_password(
        new_password, username=username, institution_identifier=institution_identifier
    )
    institution_id = await find_active_institution(pool, institution_identifier)
    if institution_id is None:
        await passwords.hash(new_password)
        logger.error("password_setup_institution_not_found")
        raise SetupRefusedError

    counted = await count_attempt(pool, institution_id, username, address, purpose="setup")
    try:
        password_hash = await passwords.hash(new_password)
    except TooBusyError:
        async with institution_transaction(pool, institution_id) as connection:
            await give_back(connection, institution_id, counted)
        raise

    ready_to_commit = False
    try:
        async with institution_transaction(pool, institution_id) as connection:
            code_hash = hash_setup_code(setup_code)
            # A refusal waits for no lock. Waiting would show that the account exists.
            account, refusal = await _check_code(connection, username, code_hash)
            if refusal is None:
                # With the locks, a sign-in, a new code or a deactivation happens either before all
                # of this or after it. The account is locked first.
                account, refusal = await _check_code(connection, username, code_hash, lock=True)
            if account is not None and refusal is None:
                refusal = await _use_code(connection, account.staff_id)
            if account is not None and refusal is None:
                await _save_password(connection, account.staff_id, password_hash)
                await give_back(connection, institution_id, counted)
            await add_staff_event(
                connection,
                institution_id=institution_id,
                event="setup_code_use",
                request_id=request_id,
                actor_id=account.staff_id if account and refusal is None else None,
                staff_id=account.staff_id if account else None,
                refused_because=refusal,
                changed_fields=["password_hash"] if refusal is None else None,
            )
            ready_to_commit = refusal is None
    except psycopg.OperationalError:
        if ready_to_commit:
            raise OutcomeUnknownError from None
        raise
    if refusal is not None:
        # Raised after the transaction, so that the event of the refusal is saved.
        raise SetupRefusedError


async def _check_code(
    connection: AsyncConnection, username: str, code_hash: bytes, *, lock: bool = False
) -> tuple[Account | None, str | None]:
    """Return the account, if there is one, and why the code cannot be used, or nothing."""
    account = await find_account(connection, username, lock=lock)
    if account is None:
        return None, "unknown_account"
    if not account.is_active:
        return account, "inactive_account"
    query: LiteralString = """
        SELECT code_hash, expires_at > statement_timestamp() FROM vora_aip.staff_setup_codes
        WHERE staff_id = %s AND used_at IS NULL AND cancelled_at IS NULL
        """
    cursor = await connection.execute(query + ("FOR UPDATE" if lock else ""), (account.staff_id,))
    row = await cursor.fetchone()
    if row is None:
        return account, "no_open_code"
    open_hash, is_valid = row
    if not hmac.compare_digest(open_hash, code_hash):
        return account, "wrong_code"
    return account, None if is_valid else "expired_code"


async def _use_code(connection: AsyncConnection, staff_id: int) -> str | None:
    """Mark the open code of a locked account as used, or return why it cannot be used."""
    # The same statement checks the end and sets the time, so the code cannot expire in between.
    used = await connection.execute(
        """
        UPDATE vora_aip.staff_setup_codes SET used_at = statement_timestamp()
        WHERE staff_id = %s AND used_at IS NULL AND cancelled_at IS NULL
            AND expires_at > statement_timestamp()
        """,
        (staff_id,),
    )
    return None if used.rowcount == 1 else "expired_code"


async def _save_password(connection: AsyncConnection, staff_id: int, password_hash: str) -> None:
    """Save the password and end every session of the account."""
    await connection.execute(
        "UPDATE vora_aip.staff SET password_hash = %s WHERE staff_id = %s",
        (password_hash, staff_id),
    )
    await connection.execute(
        """
        UPDATE vora_aip.staff_sessions SET ended_at = statement_timestamp()
        WHERE staff_id = %s AND ended_at IS NULL
        """,
        (staff_id,),
    )
