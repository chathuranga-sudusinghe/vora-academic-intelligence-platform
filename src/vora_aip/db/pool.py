"""The connection pool of the service, with its limits."""

import asyncio
from typing import Any

import psycopg
import structlog
from psycopg_pool import AsyncConnectionPool

from vora_aip.config import Settings

logger = structlog.stdlib.get_logger(__name__)

READY_TIMEOUT_SECONDS = 2.0
# The wait between attempts doubles until this time is over. A short time lets the service find a
# database that came back within seconds.
RECONNECT_TIMEOUT_SECONDS = 10.0


def connection_parameters(settings: Settings) -> dict[str, Any]:
    """Return the arguments of a connection. They hold the password, so never log them."""
    return {
        "host": settings.database_host,
        "port": settings.database_port,
        "dbname": settings.database_name,
        "user": settings.database_user,
        "password": settings.database_password.get_secret_value(),
        "connect_timeout": settings.database_connect_timeout_seconds,
        "application_name": "vora_aip",
    }


def create_pool(settings: Settings) -> AsyncConnectionPool:
    """Create a closed pool. ``async with`` opens it, without waiting for the database."""
    return AsyncConnectionPool(
        kwargs={
            **connection_parameters(settings),
            "options": f"-c statement_timeout={settings.database_statement_timeout_ms}",
        },
        min_size=1,
        max_size=settings.database_pool_max_size,
        timeout=settings.database_connect_timeout_seconds,
        reconnect_timeout=RECONNECT_TIMEOUT_SECONDS,
        # A connection that broke while it was unused is replaced before it is handed out.
        check=AsyncConnectionPool.check_connection,
        name="vora_aip",
        open=False,
    )


# Probes that still run. asyncio itself keeps only weak references to its tasks.
_probes: set[asyncio.Task[None]] = set()


async def _probe(pool: AsyncConnectionPool) -> None:
    async with pool.connection() as connection:
        await connection.execute("SELECT 1")


def _finish_probe(probe: asyncio.Task[None]) -> None:
    _probes.discard(probe)
    if not probe.cancelled():
        # Reading the exception stops asyncio from reporting it a second time.
        probe.exception()


async def is_reachable(pool: AsyncConnectionPool) -> bool:
    """Say whether the database answers a query within the time limit.

    When the network stops answering, psycopg can need about 10 seconds to give up a query that was
    cancelled. The probe is therefore a task of its own, and the answer does not wait for its end.
    Only a probe that holds a connection can be that slow, so the pool limits their number.
    """
    probe = asyncio.create_task(_probe(pool))
    _probes.add(probe)
    probe.add_done_callback(_finish_probe)
    try:
        await asyncio.wait({probe}, timeout=READY_TIMEOUT_SECONDS)
        if not probe.done():
            logger.warning("database_unreachable", error_type="TimeoutError")
            return False
    finally:
        probe.cancel()  # does nothing to a probe that has ended

    try:
        probe.result()
    except psycopg.Error as error:
        logger.warning("database_unreachable", error_type=type(error).__name__)
        return False
    return True
