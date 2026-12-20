"""Tests that the role script finds rights that were given by hand.

Each test signs in as the superuser, changes the roles in one transaction and rolls it back.
"""

import runpy
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest

from vora_aip.config import LOCAL_ENV_FILE, Settings, load_superuser_settings
from vora_aip.db.pool import connection_parameters

SCRIPT: dict[str, Any] = runpy.run_path(
    str(Path(__file__).parents[2] / "scripts" / "set_up_database_roles.py")
)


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


def test_the_rights_of_the_script_and_the_migrations_are_expected(
    superuser: psycopg.Connection,
) -> None:
    assert SCRIPT["find_unexpected_rights"](superuser) == []


@pytest.mark.parametrize(
    ("change", "kind"),
    [
        ("GRANT vora_aip_owner TO vora_aip_web", "membership"),
        ("GRANT pg_read_all_data TO vora_aip_web", "membership"),
        ("GRANT vora_aip_web TO vora_aip_migrator", "membership"),
        ("GRANT vora_aip_lookup TO vora_aip_web", "membership"),
        ("ALTER TABLE vora_aip.staff OWNER TO vora_aip_web", "ownership"),
        ("ALTER TABLE vora_aip.staff OWNER TO vora_aip_lookup", "ownership"),
        (
            "CREATE FUNCTION vora_aip.invented() RETURNS integer LANGUAGE sql AS 'SELECT 1';"
            " ALTER FUNCTION vora_aip.invented() OWNER TO vora_aip_lookup",
            "ownership",
        ),
        (
            "CREATE FUNCTION vora_aip.find_session(text) RETURNS integer LANGUAGE sql"
            " AS 'SELECT 1'; ALTER FUNCTION vora_aip.find_session(text) OWNER TO vora_aip_lookup",
            "ownership",
        ),
        ("GRANT CREATE ON SCHEMA vora_aip TO vora_aip_lookup", "right_to_create"),
        ("GRANT CREATE ON SCHEMA vora_aip TO vora_aip_web", "right_to_create"),
        ("GRANT TEMPORARY ON DATABASE vora_aip_test TO vora_aip_web", "right_to_create"),
        (
            "ALTER DEFAULT PRIVILEGES FOR ROLE vora_aip_owner GRANT DELETE ON TABLES"
            " TO vora_aip_web",
            "default_rights",
        ),
        ("ALTER ROLE vora_aip_web SET row_security = off", "role_settings"),
    ],
)
def test_a_right_given_by_hand_is_found(
    superuser: psycopg.Connection, change: str, kind: str
) -> None:
    superuser.execute(change.encode())

    assert kind in SCRIPT["find_unexpected_rights"](superuser)


def test_the_script_takes_back_the_right_to_give_the_owner_role_to_others(
    superuser: psycopg.Connection,
) -> None:
    superuser.execute("GRANT vora_aip_owner TO vora_aip_migrator WITH ADMIN TRUE, INHERIT TRUE")
    assert "membership" in SCRIPT["find_unexpected_rights"](superuser)

    SCRIPT["set_rights"](superuser, "vora_aip_test")

    assert SCRIPT["find_unexpected_rights"](superuser) == []
