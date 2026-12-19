"""Tests that run the migrations on the test database."""

from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.exc import DBAPIError

from vora_aip.config import Settings
from vora_aip.db.pool import connection_parameters

ALEMBIC = Config(Path(__file__).parents[2] / "alembic.ini")


@pytest.fixture
def database(settings: Settings) -> Iterator[psycopg.Connection]:
    """Return a connection to the test database, without the project schema."""
    with psycopg.connect(**connection_parameters(settings), autocommit=True) as connection:
        # The name is checked once more on the server, because the next line deletes.
        assert connection.info.dbname == "vora_aip_test"
        connection.execute("DROP SCHEMA IF EXISTS vora_aip CASCADE")
        connection.execute("DROP TABLE IF EXISTS public.alembic_version")
        yield connection


def schema_exists(database: psycopg.Connection) -> bool:
    """Say whether the project schema exists."""
    row = database.execute("SELECT to_regnamespace('vora_aip') IS NOT NULL").fetchone()
    return row == (True,)


def test_the_migrations_run_forward_back_and_forward_again(database: psycopg.Connection) -> None:
    command.upgrade(ALEMBIC, "head")
    assert schema_exists(database)

    command.downgrade(ALEMBIC, "base")
    assert not schema_exists(database)

    command.upgrade(ALEMBIC, "head")
    assert schema_exists(database)


def test_a_step_back_never_deletes_a_table(database: psycopg.Connection) -> None:
    command.upgrade(ALEMBIC, "0001")
    database.execute("CREATE TABLE vora_aip.invented (id integer)")

    with pytest.raises(DBAPIError) as caught:
        command.downgrade(ALEMBIC, "base")
    assert isinstance(caught.value.orig, psycopg.errors.DependentObjectsStillExist)

    assert database.execute("SELECT count(*) FROM vora_aip.invented").fetchone() == (0,)
    assert database.execute("SELECT version_num FROM public.alembic_version").fetchone() == (
        "0001",
    )
