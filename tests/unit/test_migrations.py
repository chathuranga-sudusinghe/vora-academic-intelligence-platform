"""Tests for the migrations. They print SQL or replace the connection, so they need no database."""

import re
import traceback
from io import StringIO
from pathlib import Path
from typing import Any

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic.util import CommandError
from psycopg.errors import FinishedPGconn

from vora_aip.config import MigrationSettings

ALEMBIC_INI = Path(__file__).parents[2] / "alembic.ini"


def test_there_is_one_line_of_migrations() -> None:
    assert len(ScriptDirectory.from_config(Config(ALEMBIC_INI)).get_heads()) == 1


def test_the_first_migration_creates_the_schema() -> None:
    output = StringIO()

    command.upgrade(Config(ALEMBIC_INI, output_buffer=output), "0001", sql=True)

    sql = output.getvalue()
    assert "CREATE SCHEMA vora_aip;" in sql
    assert "public.alembic_version" in sql
    assert sql.index("BEGIN;") < sql.index("CREATE SCHEMA") < sql.index("COMMIT;")


def test_the_first_migration_can_be_reversed() -> None:
    output = StringIO()

    command.downgrade(Config(ALEMBIC_INI, output_buffer=output), "0001:base", sql=True)

    assert "DROP SCHEMA vora_aip;" in output.getvalue()


def test_every_table_has_forced_row_security() -> None:
    output = StringIO()

    command.upgrade(Config(ALEMBIC_INI, output_buffer=output), "head", sql=True)

    sql = output.getvalue()
    tables = re.findall(r"CREATE TABLE vora_aip\.(\w+)", sql)
    assert {"institutions", "faculties", "staff"} <= set(tables)
    for table in tables:
        assert f"ALTER TABLE vora_aip.{table} ENABLE ROW LEVEL SECURITY;" in sql
        assert f"ALTER TABLE vora_aip.{table} FORCE ROW LEVEL SECURITY;" in sql
        assert f"CREATE POLICY institution_isolation ON vora_aip.{table}" in sql


def test_a_step_back_empties_the_counts_before_the_old_check_returns() -> None:
    output = StringIO()

    command.downgrade(Config(ALEMBIC_INI, output_buffer=output), "0006:0005", sql=True)

    sql = output.getvalue()
    assert "setup_user_name" not in sql
    assert sql.index("TRUNCATE vora_aip.sign_in_attempts;") < sql.index("ADD CONSTRAINT")


def test_every_function_with_the_rights_of_its_owner_is_closed_first() -> None:
    output = StringIO()

    command.upgrade(Config(ALEMBIC_INI, output_buffer=output), "head", sql=True)

    sql = output.getvalue()
    functions = re.findall(r"CREATE FUNCTION vora_aip\.(\w+)(.*?)AS \$\$", sql, re.DOTALL)
    assert all("SET search_path = pg_catalog, pg_temp" in options for _, options in functions)
    with_owner_rights = {name for name, options in functions if "SECURITY DEFINER" in options}
    assert with_owner_rights == {"find_active_institution", "find_session"}
    for name in with_owner_rights:
        steps = [
            f"CREATE FUNCTION vora_aip.{name}(",
            f"REVOKE ALL ON FUNCTION vora_aip.{name}(",
            f"GRANT EXECUTE ON FUNCTION vora_aip.{name}(",
            f"ALTER FUNCTION vora_aip.{name}(",
        ]
        places = [sql.index(step) for step in steps]
        assert places == sorted(places)
        # One transaction holds all four steps, so nobody else can run the function in between.
        assert "COMMIT;" not in sql[places[0] : places[-1]]


def test_a_failed_connection_never_shows_the_password(monkeypatch: pytest.MonkeyPatch) -> None:
    password = "invented-password"  # noqa: S105  # not a real secret
    config = Config(ALEMBIC_INI)
    config.attributes["settings"] = MigrationSettings.model_validate(
        {
            "environment": "test",
            "database_host": "database.invalid",
            "database_name": "invented_name",
            "migration_user": "invented_user",
            "migration_password": password,
        }
    )

    def refuse(**_: object) -> None:
        # psycopg attaches the closed connection, with its password, to the error.
        connection: Any = FinishedPGconn(password=password.encode())
        raise psycopg.OperationalError(f"invented refusal of {password}", pgconn=connection)

    monkeypatch.setattr("psycopg.connect", refuse)

    with pytest.raises(CommandError, match="Could not connect") as caught:
        command.upgrade(config, "head")

    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    # The first frame is this test, which holds the password itself.
    shown = traceback.TracebackException(
        caught.type, caught.value, caught.tb.tb_next, capture_locals=True
    )
    assert password not in "".join(shown.format())
