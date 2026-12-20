"""Set-up for the tests that need PostgreSQL.

They change the schema of the database they run on, so they accept the test database only. Without
``VORA_AIP_DATABASE_NAME`` they are skipped, so the normal ``pytest`` command needs no database.
"""

import os
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import psycopg
import pytest
from alembic import command
from alembic.config import Config

from vora_aip.config import (
    LOCAL_ENV_FILE,
    MigrationSettings,
    Settings,
    load_migration_settings,
    load_settings,
    load_superuser_settings,
)
from vora_aip.db.pool import connection_parameters

TEST_DATABASE = "vora_aip_test"
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
ALEMBIC_INI = Path(__file__).parents[2] / "alembic.ini"

type Refusal = Callable[[Settings, Mapping[str, str]], str | None]


def find_refusal(settings: Settings, environment: Mapping[str, str]) -> str | None:
    """Return why the tests must not run with these settings, or nothing."""
    # The PostgreSQL client library reads these itself. PGHOSTADDR, for example, replaces the
    # address of the host in the settings.
    client_variables = sorted(name for name in environment if name.startswith("PG"))
    if client_variables:
        return f"these variables can change the connection: {', '.join(client_variables)}"
    if settings.environment != "test":
        return "VORA_AIP_ENVIRONMENT is not 'test'"
    if settings.database_name != TEST_DATABASE:
        return f"VORA_AIP_DATABASE_NAME is not '{TEST_DATABASE}'"
    if settings.database_host not in LOCAL_HOSTS:
        return "VORA_AIP_DATABASE_HOST is not this machine"
    return None


@pytest.fixture
def refusal() -> Refusal:
    """Give the check itself to its own tests, which need no database."""
    return find_refusal


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Return the settings of the test database, or stop before anything connects."""
    if "VORA_AIP_DATABASE_NAME" not in os.environ:
        pytest.skip("needs PostgreSQL: VORA_AIP_DATABASE_NAME is not set")
    loaded = load_settings(LOCAL_ENV_FILE)
    reason = find_refusal(loaded, os.environ)
    if reason is not None:
        pytest.exit(f"Refused to run the database tests: {reason}", returncode=1)
    return loaded


@pytest.fixture
def migration_settings(settings: Settings) -> MigrationSettings:
    """Return the settings of the migrations, after the check that the database is the test one."""
    return load_migration_settings(LOCAL_ENV_FILE)


@pytest.fixture
def alembic(migration_settings: MigrationSettings) -> Config:
    """Return the set-up of the migrations for the test database."""
    config = Config(ALEMBIC_INI)
    config.attributes["settings"] = migration_settings
    return config


@pytest.fixture
def owner(migration_settings: MigrationSettings) -> Iterator[psycopg.Connection]:
    """Return a connection of the owner role to the test database, without the project schema."""
    with psycopg.connect(
        **connection_parameters(migration_settings),
        options="-c role=vora_aip_owner",
        autocommit=True,
    ) as connection:
        # The name is checked once more on the connection, because the next line deletes.
        assert connection.info.dbname == TEST_DATABASE
        connection.execute("DROP SCHEMA IF EXISTS vora_aip CASCADE")
        connection.execute("DROP TABLE IF EXISTS public.alembic_version")
        yield connection


@pytest.fixture
def institutions(owner: psycopg.Connection, alembic: Config) -> tuple[int, int]:
    """Create the tables, and two invented institutions.

    Each has one faculty, one account, one open set-up code, one session and one counted attempt.
    """
    command.upgrade(alembic, "head")
    for key in (1, 2):
        # Row-level security applies to the owner too, so it sets the institution first.
        owner.execute("SELECT set_config('vora_aip.institution_id', %s, false)", (str(key),))
        owner.execute(
            "INSERT INTO vora_aip.institutions"
            " (institution_id, identifier, name, time_zone, is_simulated)"
            " OVERRIDING SYSTEM VALUE VALUES (%s, %s, 'Invented', 'Europe/London', true)",
            (key, f"invented-{key}"),
        )
        owner.execute(
            "INSERT INTO vora_aip.faculties (institution_id, name) VALUES (%s, 'Invented')", (key,)
        )
        # Both institutions use the same user name.
        owner.execute(
            "INSERT INTO vora_aip.staff (institution_id, username, full_name, role)"
            " VALUES (%s, 'invented.user', 'Invented User', 'staff')",
            (key,),
        )
        owner.execute(
            "INSERT INTO vora_aip.staff_setup_codes"
            " (institution_id, staff_id, code_hash, expires_at)"
            " SELECT institution_id, staff_id, sha256(%s), now() + interval '1 day'"
            " FROM vora_aip.staff",
            (f"invented-code-{key}".encode(),),
        )
        owner.execute(
            "INSERT INTO vora_aip.staff_sessions (institution_id, staff_id, session_hash)"
            " SELECT institution_id, staff_id, sha256(%s) FROM vora_aip.staff",
            (f"invented-session-{key}".encode(),),
        )
        owner.execute(
            "INSERT INTO vora_aip.sign_in_attempts"
            " (institution_id, kind, subject_hash, attempts, window_ends_at)"
            " VALUES (%s, 'user_name', sha256('invented'), 1, now() + interval '15 minutes')",
            (key,),
        )
    return 1, 2


@pytest.fixture
def superuser(settings: Settings, institutions: tuple[int, int]) -> Iterator[psycopg.Connection]:
    """Return a connection of the superuser. Nothing that a test changes is kept."""
    parameters: dict[str, Any] = connection_parameters(settings)
    parameters["user"] = "postgres"
    parameters["password"] = load_superuser_settings(LOCAL_ENV_FILE).password.get_secret_value()
    connection = psycopg.connect(**parameters)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()
