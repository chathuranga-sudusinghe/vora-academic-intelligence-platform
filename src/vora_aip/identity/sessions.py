"""Sessions of signed-in staff."""

import hashlib
import hmac
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from psycopg import AsyncConnection
from psycopg.errors import ObjectNotInPrerequisiteState
from psycopg_pool import AsyncConnectionPool

from vora_aip.db.transactions import find_session, institution_transaction
from vora_aip.identity.audit import add_staff_event


class SessionEndedError(Exception):
    """The session is missing, has ended, or belongs to an account that is no longer active."""


@dataclass(frozen=True)
class SignedInStaff:
    """The person of a checked session."""

    institution_id: int
    staff_id: int
    full_name: str
    role: Literal["staff", "administrator"]


def new_session_id() -> str:
    """Return a random 256-bit ID. Only the cookie of the browser holds it."""
    return secrets.token_urlsafe(32)


def hash_session_id(session_id: str) -> bytes:
    """Return what the database stores."""
    return hashlib.sha256(session_id.encode()).digest()


def csrf_token(session_id: str) -> str:
    """Return the CSRF token of a session.

    It comes from the session ID, so it needs no storage, and the ID cannot be found from it.
    """
    return hmac.new(session_id.encode(), b"vora_aip csrf", hashlib.sha256).hexdigest()


@asynccontextmanager
async def signed_in_transaction(
    pool: AsyncConnectionPool, session_id: str
) -> AsyncIterator[tuple[AsyncConnection, SignedInStaff]]:
    """Open a transaction for the person of a session, or raise ``SessionEndedError``.

    The account and then the session stay locked until the end, so that neither can end in between.
    """
    session_hash = hash_session_id(session_id)
    found = await find_session(pool, session_hash)
    if found is None:
        raise SessionEndedError
    institution_id, staff_id = found

    async with institution_transaction(pool, institution_id, staff_id) as connection:
        cursor = await connection.execute(
            """
            SELECT a.full_name, a.role
            FROM vora_aip.staff AS a
            JOIN vora_aip.institutions AS i ON i.institution_id = a.institution_id
            WHERE a.staff_id = %s AND a.is_active AND i.is_active
            FOR SHARE OF a
            """,
            (staff_id,),
        )
        account = await cursor.fetchone()
        if account is None:
            raise SessionEndedError
        try:
            # A trigger sets the time itself, and refuses a session that is past its limits.
            used = await connection.execute(
                """
                UPDATE vora_aip.staff_sessions SET last_seen_at = statement_timestamp()
                WHERE session_hash = %s AND staff_id = %s AND ended_at IS NULL
                """,
                (session_hash, staff_id),
            )
        except ObjectNotInPrerequisiteState:
            raise SessionEndedError from None
        if used.rowcount != 1:
            raise SessionEndedError
        yield connection, SignedInStaff(institution_id, staff_id, *account)


async def read_session(pool: AsyncConnectionPool, session_id: str) -> SignedInStaff:
    """Return the signed-in person, or raise ``SessionEndedError``."""
    async with signed_in_transaction(pool, session_id) as (_, staff):
        return staff


async def end_session(connection: AsyncConnection, session_id: str) -> bool:
    """End a session that is still open. Say whether there was one."""
    ended = await connection.execute(
        """
        UPDATE vora_aip.staff_sessions SET ended_at = statement_timestamp()
        WHERE session_hash = %s AND ended_at IS NULL
        """,
        (hash_session_id(session_id),),
    )
    return ended.rowcount == 1


async def sign_out(pool: AsyncConnectionPool, session_id: str, request_id: UUID) -> None:
    """End the session of the request, or raise ``SessionEndedError``."""
    async with signed_in_transaction(pool, session_id) as (connection, staff):
        await end_session(connection, session_id)
        await add_staff_event(
            connection,
            institution_id=staff.institution_id,
            event="sign_out",
            request_id=request_id,
            actor_id=staff.staff_id,
            staff_id=staff.staff_id,
        )
