"""Sign-in with a user name and a password (W1)."""

from dataclasses import dataclass
from typing import LiteralString
from uuid import UUID

import structlog
from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool

from vora_aip.db.transactions import find_active_institution, institution_transaction
from vora_aip.identity.attempts import CountedAttempt, count_attempt, give_back
from vora_aip.identity.audit import add_staff_event
from vora_aip.identity.passwords import PasswordChecker, TooBusyError
from vora_aip.identity.sessions import end_session, hash_session_id, new_session_id

logger = structlog.stdlib.get_logger(__name__)


class SignInRefusedError(Exception):
    """The sign-in failed. The reason is in the audit table only, and never reaches the person."""


@dataclass(frozen=True)
class Account:
    """What sign-in and password set-up need to know about an account."""

    staff_id: int
    password_hash: str | None
    is_active: bool


async def find_account(
    connection: AsyncConnection, username: str, *, lock: bool = False
) -> Account | None:
    """Return the account with this user name, or nothing."""
    query: LiteralString = """
        SELECT a.staff_id, a.password_hash, a.is_active AND i.is_active
        FROM vora_aip.staff AS a
        JOIN vora_aip.institutions AS i ON i.institution_id = a.institution_id
        WHERE a.username = %s
        """
    cursor = await connection.execute(query + ("FOR UPDATE OF a" if lock else ""), (username,))
    row = await cursor.fetchone()
    return None if row is None else Account(*row)


def _refusal(account: Account | None, password_matches: bool) -> str | None:
    if account is None:
        return "unknown_account"
    if not account.is_active:
        return "inactive_account"
    if account.password_hash is None:
        return "no_password"
    return None if password_matches else "wrong_password"


async def sign_in(
    pool: AsyncConnectionPool,
    passwords: PasswordChecker,
    *,
    institution_identifier: str,
    username: str,
    password: str,
    address: str | None,
    earlier_session_id: str | None,
    request_id: UUID,
) -> str:
    """Check the user name and password, and return the ID of a new session.

    It raises ``SignInRefusedError``, ``TooManyAttemptsError`` or ``TooBusyError``. No database
    connection is held during the password check.
    """
    username = username.strip().lower()  # stored in lower case
    institution_id = await find_active_institution(pool, institution_identifier)
    if institution_id is None:
        await passwords.matches(None, password)
        # It has no audit trail of its own. The settings are wrong, or it was made inactive.
        logger.error("sign_in_institution_not_found")
        raise SignInRefusedError

    counted = await count_attempt(pool, institution_id, username, address)
    async with institution_transaction(pool, institution_id) as connection:
        checked = await find_account(connection, username)
    try:
        matches = await passwords.matches(checked.password_hash if checked else None, password)
    except TooBusyError:
        # No password was judged. After a lost database or a cancelled request it stays counted,
        # because it is not certain then that the attempt can be given back.
        async with institution_transaction(pool, institution_id) as connection:
            await give_back(connection, institution_id, counted)
        raise

    refusal = _refusal(checked, matches)
    async with institution_transaction(pool, institution_id) as connection:
        if checked is not None and refusal is None:
            current = await find_account(connection, username, lock=True)
            if current == checked:
                return await _start_session(
                    connection,
                    institution_id,
                    checked.staff_id,
                    counted,
                    earlier_session_id,
                    request_id,
                )
            refusal = "account_changed"
        await add_staff_event(
            connection,
            institution_id=institution_id,
            event="sign_in",
            request_id=request_id,
            actor_id=None,
            staff_id=checked.staff_id if checked else None,
            refused_because=refusal,
        )
    # Raised after the transaction, so that the event of the refusal is saved.
    raise SignInRefusedError


async def _start_session(
    connection: AsyncConnection,
    institution_id: int,
    staff_id: int,
    counted: list[CountedAttempt],
    earlier_session_id: str | None,
    request_id: UUID,
) -> str:
    """Replace the earlier session of this browser with a new one."""
    if earlier_session_id is not None:
        cursor = await connection.execute(
            "SELECT staff_id FROM vora_aip.find_session(%s) WHERE institution_id = %s",
            (hash_session_id(earlier_session_id), institution_id),
        )
        earlier = await cursor.fetchone()
        if earlier is not None and await end_session(connection, earlier_session_id):
            # It can belong to another person who used the same browser. The actor is the person who
            # signs in now. The link to the actor locks that account, which is locked already, so
            # two people who switch accounts at the same time never wait for each other.
            await add_staff_event(
                connection,
                institution_id=institution_id,
                event="sign_out",
                request_id=request_id,
                actor_id=staff_id,
                staff_id=earlier[0],
            )

    session_id = new_session_id()
    await connection.execute(
        """
        INSERT INTO vora_aip.staff_sessions (institution_id, staff_id, session_hash)
        VALUES (%s, %s, %s)
        """,
        (institution_id, staff_id, hash_session_id(session_id)),
    )
    await add_staff_event(
        connection,
        institution_id=institution_id,
        event="sign_in",
        request_id=request_id,
        actor_id=staff_id,
        staff_id=staff_id,
    )
    await give_back(connection, institution_id, counted)
    return session_id
