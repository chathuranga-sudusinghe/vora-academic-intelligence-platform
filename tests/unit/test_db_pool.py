"""Tests for the set-up of the connection pool. The pool stays closed, so nothing connects."""

import asyncio

from psycopg_pool import AsyncConnectionPool

from vora_aip.config import MigrationSettings, Settings
from vora_aip.db.pool import connection_parameters, create_pool

SETTINGS = Settings.model_validate(
    {
        "environment": "test",
        "database_host": "database.invalid",
        "database_port": 6543,
        "database_name": "invented_name",
        "database_user": "invented_user",
        "database_password": "invented-password",
        "institution_identifier": "invented-institution",
        "trusted_origin": "https://invented.example",
        "database_pool_max_size": 3,
        "database_connect_timeout_seconds": 4,
        "database_statement_timeout_ms": 1500,
    }
)


def test_the_connection_uses_the_settings() -> None:
    assert connection_parameters(SETTINGS) == {
        "host": "database.invalid",
        "port": 6543,
        "dbname": "invented_name",
        "user": "invented_user",
        "password": "invented-password",
        "connect_timeout": 4,
        "application_name": "vora_aip",
    }


def test_the_migrations_use_their_own_login() -> None:
    settings = MigrationSettings.model_validate(
        {
            "environment": "test",
            "database_host": "database.invalid",
            "database_name": "invented_name",
            "migration_user": "invented_migrator",
            "migration_password": "invented-migration-password",
        }
    )

    parameters = connection_parameters(settings)

    assert parameters["user"] == "invented_migrator"
    assert parameters["password"] == "invented-migration-password"  # noqa: S105  # invented


def test_the_pool_is_closed_and_has_its_limits() -> None:
    async def create() -> AsyncConnectionPool:
        return create_pool(SETTINGS)

    pool = asyncio.run(create())

    assert pool.closed
    assert pool.max_size == 3
    assert pool.timeout == 4
    assert isinstance(pool.kwargs, dict)
    assert pool.kwargs["options"] == "-c statement_timeout=1500"
    assert "invented-password" not in repr(pool)
