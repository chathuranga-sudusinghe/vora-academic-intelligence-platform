"""Tests that run the migrations on the test database."""

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.exc import DBAPIError


def state(owner: psycopg.Connection) -> tuple[str, list[str], int, bool]:
    """Return the revision, the tables, the number of policies and the schema right of the web."""
    row = owner.execute(
        "SELECT (SELECT version_num FROM public.alembic_version),"
        " ARRAY(SELECT tablename::text FROM pg_tables WHERE schemaname = 'vora_aip' ORDER BY 1),"
        " (SELECT count(*) FROM pg_policies WHERE schemaname = 'vora_aip'),"
        " has_schema_privilege('vora_aip_web', 'vora_aip', 'USAGE')"
    ).fetchone()
    assert row is not None
    return row


def schema_exists(owner: psycopg.Connection) -> bool:
    """Say whether the project schema exists."""
    row = owner.execute("SELECT to_regnamespace('vora_aip') IS NOT NULL").fetchone()
    return row == (True,)


def test_the_migrations_run_forward_back_and_forward_again(
    owner: psycopg.Connection, alembic: Config
) -> None:
    command.upgrade(alembic, "head")
    assert schema_exists(owner)

    command.downgrade(alembic, "base")
    assert not schema_exists(owner)

    command.upgrade(alembic, "head")
    assert schema_exists(owner)


def test_the_second_migration_creates_and_removes_its_tables(
    owner: psycopg.Connection, alembic: Config
) -> None:
    before: tuple[str, list[str], int, bool] = ("0001", [], 0, False)
    after = ("0002", ["faculties", "institutions", "staff"], 3, True)

    command.upgrade(alembic, "0001")
    assert state(owner) == before
    command.upgrade(alembic, "0002")
    assert state(owner) == after
    command.downgrade(alembic, "0001")
    assert state(owner) == before
    command.upgrade(alembic, "0002")
    assert state(owner) == after


def test_the_third_migration_creates_and_removes_its_objects(
    owner: psycopg.Connection, alembic: Config
) -> None:
    def functions() -> list[tuple[str, str]]:
        return owner.execute(
            "SELECT proname::text, pg_get_userbyid(proowner)::text FROM pg_proc"
            " WHERE pronamespace = 'vora_aip'::regnamespace ORDER BY 1"
        ).fetchall()

    def lookup_rights() -> tuple[bool, int]:
        row = owner.execute(
            "SELECT has_schema_privilege('vora_aip_lookup', 'vora_aip', 'USAGE'),"
            " (SELECT count(*) FROM pg_attribute JOIN pg_class ON pg_class.oid = attrelid"
            " WHERE relnamespace = 'vora_aip'::regnamespace AND relkind = 'r' AND attnum > 0"
            " AND has_column_privilege('vora_aip_lookup', attrelid, attnum, 'SELECT'))"
        ).fetchone()
        assert row is not None
        return row

    def isolated_roles() -> list[tuple[list[str]]]:
        return owner.execute(
            "SELECT DISTINCT roles::text[] FROM pg_policies"
            " WHERE schemaname = 'vora_aip' AND policyname = 'institution_isolation'"
        ).fetchall()

    before = ("0002", ["faculties", "institutions", "staff"], 3, True)
    after = (
        "0003",
        ["faculties", "institutions", "staff", "staff_sessions", "staff_setup_codes"],
        8,
        True,
    )

    for _ in range(2):
        command.upgrade(alembic, "0002")
        assert state(owner) == before
        assert functions() == []
        assert isolated_roles() == [(["public"],)]
        assert lookup_rights() == (False, 0)
        command.upgrade(alembic, "0003")
        assert state(owner) == after
        assert functions() == [
            ("find_active_institution", "vora_aip_lookup"),
            ("find_session", "vora_aip_lookup"),
            ("protect_session", "vora_aip_owner"),
            ("protect_setup_code", "vora_aip_owner"),
        ]
        assert isolated_roles() == [(["vora_aip_owner", "vora_aip_web"],)]
        assert lookup_rights() == (True, 12)
        command.downgrade(alembic, "0002")


def test_the_fourth_migration_creates_and_removes_its_objects(
    owner: psycopg.Connection, alembic: Config
) -> None:
    def audit_objects() -> tuple[bool, bool, bool] | None:
        return owner.execute(
            "SELECT to_regclass('vora_aip.audit_events') IS NOT NULL,"
            " to_regproc('vora_aip.protect_audit_events') IS NOT NULL,"
            " has_schema_privilege('vora_aip_audit_reviewer', 'vora_aip', 'USAGE')"
        ).fetchone()

    command.upgrade(alembic, "0003")
    before = state(owner)
    for _ in range(2):
        assert audit_objects() == (False, False, False)
        command.upgrade(alembic, "0004")
        assert audit_objects() == (True, True, True)
        command.downgrade(alembic, "0003")
        assert state(owner) == before


def test_the_fifth_migration_creates_and_removes_its_table(
    owner: psycopg.Connection, alembic: Config
) -> None:
    command.upgrade(alembic, "0004")
    before = state(owner)
    for _ in range(2):
        command.upgrade(alembic, "0005")
        _, tables, policies, _ = state(owner)
        assert set(tables) - set(before[1]) == {"sign_in_attempts"}
        assert policies == before[2] + 1
        command.downgrade(alembic, "0004")
        assert state(owner) == before


def test_the_sixth_migration_allows_set_up_attempts_and_empties_the_counts_on_a_step_back(
    owner: psycopg.Connection, alembic: Config
) -> None:
    def count_setup_attempt() -> None:
        owner.execute(
            "INSERT INTO vora_aip.sign_in_attempts"
            " (institution_id, kind, subject_hash, attempts, window_ends_at)"
            " VALUES (1, 'setup_user_name', sha256('invented'), 1, now())"
        )

    command.upgrade(alembic, "0005")
    before = state(owner)
    owner.execute("SELECT set_config('vora_aip.institution_id', '1', false)")
    owner.execute(
        "INSERT INTO vora_aip.institutions"
        " (institution_id, identifier, name, time_zone, is_simulated)"
        " OVERRIDING SYSTEM VALUE VALUES (1, 'invented-1', 'Invented', 'Europe/London', true)"
    )
    for _ in range(2):
        with pytest.raises(psycopg.errors.CheckViolation):
            count_setup_attempt()
        command.upgrade(alembic, "0006")
        count_setup_attempt()
        command.downgrade(alembic, "0005")
        assert state(owner) == before
        assert owner.execute("SELECT count(*) FROM vora_aip.sign_in_attempts").fetchone() == (0,)


def test_a_step_back_never_deletes_a_table(owner: psycopg.Connection, alembic: Config) -> None:
    command.upgrade(alembic, "0001")
    owner.execute("CREATE TABLE vora_aip.invented (id integer)")

    with pytest.raises(DBAPIError) as caught:
        command.downgrade(alembic, "base")
    assert isinstance(caught.value.orig, psycopg.errors.DependentObjectsStillExist)

    assert owner.execute("SELECT count(*) FROM vora_aip.invented").fetchone() == (0,)
    assert owner.execute("SELECT version_num FROM public.alembic_version").fetchone() == ("0001",)


def test_the_owner_role_owns_everything(owner: psycopg.Connection, alembic: Config) -> None:
    command.upgrade(alembic, "head")

    owners = owner.execute(
        "SELECT DISTINCT pg_get_userbyid(relowner) FROM pg_class"
        " WHERE relnamespace = 'vora_aip'::regnamespace"
        " UNION SELECT tableowner FROM pg_tables WHERE tablename = 'alembic_version'"
        " UNION SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname = 'vora_aip'"
    ).fetchall()

    assert owners == [("vora_aip_owner",)]
