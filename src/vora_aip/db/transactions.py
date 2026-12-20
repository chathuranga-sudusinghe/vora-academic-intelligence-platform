"""Transactions that are limited to one institution, and the two reads that come before them."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool


@asynccontextmanager
async def institution_transaction(
    pool: AsyncConnectionPool, institution_id: int, staff_id: int | None = None
) -> AsyncIterator[AsyncConnection]:
    """Open a transaction in which row-level security shows the rows of one institution only.

    The institution and the staff member come from the signed-in session or a stored job, never
    from a request. Sign-in is the exception: it gets the institution from the settings, and has no
    staff member yet. Both end with the transaction, so they cannot reach the next user of the
    connection. The transaction commits at the end of the block, or rolls back if the block raises.
    """
    async with pool.connection() as connection, connection.transaction():
        # The last argument limits the setting to this transaction, like SET LOCAL.
        await connection.execute(
            "SELECT set_config('vora_aip.institution_id', %s, true)", (str(institution_id),)
        )
        if staff_id is not None:
            await connection.execute(
                "SELECT set_config('vora_aip.staff_id', %s, true)", (str(staff_id),)
            )
        yield connection


async def find_active_institution(pool: AsyncConnectionPool, identifier: str) -> int | None:
    """Return the key of an active institution, or nothing."""
    async with pool.connection() as connection:
        cursor = await connection.execute(
            "SELECT vora_aip.find_active_institution(%s)", (identifier,)
        )
        row = await cursor.fetchone()
    return None if row is None else row[0]


async def find_session(pool: AsyncConnectionPool, session_hash: bytes) -> tuple[int, int] | None:
    """Return the institution and the staff member of a session that has not ended, or nothing.

    The answer proves nothing by itself. The account and the session are checked again inside the
    transaction that uses them.
    """
    async with pool.connection() as connection:
        cursor = await connection.execute(
            "SELECT institution_id, staff_id FROM vora_aip.find_session(%s)", (session_hash,)
        )
        row = await cursor.fetchone()
    return None if row is None else (row[0], row[1])
