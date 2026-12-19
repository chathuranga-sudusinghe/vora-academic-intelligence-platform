"""Transactions that are limited to one institution."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool


@asynccontextmanager
async def institution_transaction(
    pool: AsyncConnectionPool, institution_id: int
) -> AsyncIterator[AsyncConnection]:
    """Open a transaction in which row-level security shows the rows of one institution only.

    The institution comes from the signed-in session or a stored job, never from a request. It ends
    with the transaction, so it cannot reach the next user of the connection. The transaction
    commits at the end of the block, or rolls back if the block raises.
    """
    async with pool.connection() as connection, connection.transaction():
        # The last argument limits the setting to this transaction, like SET LOCAL.
        await connection.execute(
            "SELECT set_config('vora_aip.institution_id', %s, true)", (str(institution_id),)
        )
        yield connection
