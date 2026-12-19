"""Tests for the pool and the readiness check on the test database."""

import asyncio
import socket
import time

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg_pool import PoolTimeout

from vora_aip.config import (
    LOCAL_ENV_FILE,
    MigrationSettings,
    Settings,
    load_superuser_settings,
)
from vora_aip.db.pool import connection_parameters, create_pool
from vora_aip.log_setup import configure_logging
from vora_aip.web.app import create_app


def changed(settings: Settings, **values: object) -> Settings:
    """Return a validated copy of the settings with other values."""
    return Settings.model_validate({**settings.model_dump(), **values})


def test_ready_with_the_database(settings: Settings) -> None:
    with TestClient(create_app(settings)) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_not_ready_without_the_database(settings: Settings) -> None:
    with socket.create_server(("127.0.0.1", 0)) as server:
        free_port = server.getsockname()[1]

    with TestClient(create_app(changed(settings, database_port=free_port))) as client:
        start = time.monotonic()
        response = client.get("/ready")
        duration = time.monotonic() - start
        health = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert duration < 3
    assert health.status_code == 200


def test_a_refused_password_is_not_logged(
    settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    wrong = "invented-wrong-password"
    refused = changed(settings, database_password=wrong, log_level="INFO")
    # The right password works and the wrong one is the only reason for the refusal.
    psycopg.connect(**connection_parameters(settings)).close()
    with pytest.raises(psycopg.OperationalError, match="password authentication failed"):
        psycopg.connect(**connection_parameters(refused))
    configure_logging(refused)

    with TestClient(create_app(refused)) as client:
        assert client.get("/ready").status_code == 503

    output = capsys.readouterr()
    assert "database_unreachable" in output.out
    assert wrong not in output.out + output.err


@pytest.mark.parametrize("login", ["superuser", "migrator"])
def test_a_login_with_more_rights_is_refused(
    settings: Settings,
    migration_settings: MigrationSettings,
    capsys: pytest.CaptureFixture[str],
    login: str,
) -> None:
    if login == "superuser":
        user, password = "postgres", load_superuser_settings(LOCAL_ENV_FILE).password
    else:
        user, password = migration_settings.migration_user, migration_settings.migration_password
    other = changed(settings, database_user=user, database_password=password, log_level="INFO")
    # The login itself works, so the check is the only reason for the refusal.
    psycopg.connect(**connection_parameters(other)).close()
    configure_logging(other)

    with TestClient(create_app(other)) as client:
        assert client.get("/ready").status_code == 503

    assert "database_login_not_restricted" in capsys.readouterr().out


def test_a_superuser_that_works_as_a_restricted_role_is_refused(settings: Settings) -> None:
    superuser = changed(
        settings,
        database_user="postgres",
        database_password=load_superuser_settings(LOCAL_ENV_FILE).password,
    )

    async def connect() -> None:
        pool = create_pool(superuser)
        assert isinstance(pool.kwargs, dict)
        pool.kwargs["options"] = "-c role=vora_aip_web"
        async with pool:
            with pytest.raises(PoolTimeout):
                async with pool.connection(timeout=1):
                    pass

    asyncio.run(connect())


def test_the_pool_never_opens_more_than_its_limit(settings: Settings) -> None:
    async def use_all_connections() -> None:
        async with create_pool(changed(settings, database_pool_max_size=2)) as pool:
            async with pool.connection() as first, pool.connection() as second:
                assert first.info.backend_pid != second.info.backend_pid
                with pytest.raises(PoolTimeout):
                    async with pool.connection(timeout=0.5):
                        pass
                assert pool.get_stats()["pool_size"] == 2

    asyncio.run(use_all_connections())


def test_a_slow_statement_is_stopped(settings: Settings) -> None:
    async def run_slow_statement() -> None:
        async with create_pool(changed(settings, database_statement_timeout_ms=200)) as pool:
            with pytest.raises(psycopg.errors.QueryCanceled):
                async with pool.connection() as connection:
                    await connection.execute("SELECT pg_sleep(5)")
            # The pool still works afterwards.
            async with pool.connection() as connection:
                await connection.execute("SELECT 1")

    asyncio.run(run_slow_statement())
