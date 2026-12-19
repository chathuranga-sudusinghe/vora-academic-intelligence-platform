"""The connection pool of the service, with its limits."""

import asyncio
from typing import Any

import psycopg
import structlog
from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool

from vora_aip.config import MigrationSettings, Settings

logger = structlog.stdlib.get_logger(__name__)

READY_TIMEOUT_SECONDS = 2.0
# The wait between attempts doubles until this time is over. A short time lets the service find a
# database that came back within seconds.
RECONNECT_TIMEOUT_SECONDS = 10.0


def connection_parameters(settings: Settings | MigrationSettings) -> dict[str, Any]:
    """Return the arguments of a connection. They hold the password, so never log them."""
    if isinstance(settings, MigrationSettings):
        user, password = settings.migration_user, settings.migration_password
    else:
        user, password = settings.database_user, settings.database_password
    return {
        "host": settings.database_host,
        "port": settings.database_port,
        "dbname": settings.database_name,
        "user": user,
        "password": password.get_secret_value(),
        "connect_timeout": settings.database_connect_timeout_seconds,
        "application_name": "vora_aip",
    }


async def _refuse_unrestricted_login(connection: AsyncConnection) -> None:
    """Refuse a login that has, or can take, more rights than the service needs.

    With the superuser, for example, every query would work and show the rows of all institutions.
    """
    cursor = await connection.execute(
        """
        SELECT session_user = current_user
            AND NOT rolsuper
            AND NOT rolbypassrls
            AND NOT EXISTS (SELECT FROM pg_auth_members WHERE member = pg_roles.oid)
        FROM pg_roles WHERE rolname = session_user
        """
    )
    row = await cursor.fetchone()
    await connection.commit()
    if row != (True,):
        logger.error("database_login_not_restricted")
        raise psycopg.OperationalError("the database login has too many rights")


async def _clear_settings(connection: AsyncConnection) -> None:
    """Remove what code has set on a connection, such as an institution, before its next use."""
    # The limits from the start of the connection stay.
    await connection.execute("RESET ALL")
    await connection.commit()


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
        configure=_refuse_unrestricted_login,
        reset=_clear_settings,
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
