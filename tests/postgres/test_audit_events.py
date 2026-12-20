"""Tests that audit events can be added by the service, read by the reviewer and never changed."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID

import psycopg
import pytest
from psycopg import sql
from psycopg.errors import (
    CheckViolation,
    ForeignKeyViolation,
    InsufficientPrivilege,
    ObjectNotInPrerequisiteState,
)

from vora_aip.config import Settings
from vora_aip.db.pool import connection_parameters

REQUEST_ID = UUID("00000000-0000-4000-8000-000000000001")  # invented


@pytest.fixture
def web(settings: Settings, institutions: tuple[int, int]) -> Iterator[psycopg.Connection]:
    """Return a connection with the login of the service, with no institution set."""
    with psycopg.connect(**connection_parameters(settings), autocommit=True) as connection:
        yield connection


@pytest.fixture
def accounts(owner: psycopg.Connection, institutions: tuple[int, int]) -> dict[int, int]:
    """Return the key of the invented account of each institution."""
    keys = {}
    for institution_id in institutions:
        choose(owner, institution_id)
        row = owner.execute("SELECT staff_id FROM vora_aip.staff").fetchone()
        assert row is not None
        keys[institution_id] = row[0]
    return keys


def choose(connection: psycopg.Connection, institution_id: int | None) -> None:
    """Set the institution for the rest of the connection, or none."""
    connection.execute(
        "SELECT set_config('vora_aip.institution_id', %s, false)", (str(institution_id or ""),)
    )


def sign_in(institution_id: int, staff_id: int) -> dict[str, object]:
    """Return the values of a valid event."""
    return {
        "institution_id": institution_id,
        "actor_staff_id": staff_id,
        "event": "sign_in",
        "outcome": "succeeded",
        "record_type": "staff",
        "record_key": staff_id,
        "request_id": REQUEST_ID,
    }


def add(connection: psycopg.Connection, values: dict[str, object]) -> None:
    """Add one event."""
    connection.execute(
        sql.SQL("INSERT INTO vora_aip.audit_events ({}) VALUES ({})").format(
            sql.SQL(", ").join(map(sql.Identifier, values)),
            sql.SQL(", ").join(map(sql.Placeholder, values)),
        ),
        values,
    )


def count(owner: psycopg.Connection, institution_id: int) -> int:
    """Return the number of events of an institution."""
    choose(owner, institution_id)
    row = owner.execute("SELECT count(*) FROM vora_aip.audit_events").fetchone()
    assert row is not None
    number: int = row[0]
    return number


def test_the_database_sets_the_time_and_the_writer(
    web: psycopg.Connection, owner: psycopg.Connection, accounts: dict[int, int]
) -> None:
    choose(web, 1)
    add(web, sign_in(1, accounts[1]))

    choose(owner, 1)
    rows = owner.execute("SELECT written_by, occurred_at FROM vora_aip.audit_events").fetchall()

    assert [row[0] for row in rows] == ["vora_aip_web"]
    assert abs(datetime.now(UTC) - rows[0][1]) < timedelta(minutes=1)


@pytest.mark.parametrize(
    ("column", "value"),
    [("occurred_at", datetime(2000, 1, 1, tzinfo=UTC)), ("written_by", "invented")],
)
def test_the_service_cannot_choose_the_time_or_the_writer(
    web: psycopg.Connection, accounts: dict[int, int], column: str, value: object
) -> None:
    choose(web, 1)

    with pytest.raises(InsufficientPrivilege, match="permission denied"):
        add(web, {**sign_in(1, accounts[1]), column: value})


@pytest.mark.parametrize("chosen", [None, 1])
def test_the_service_cannot_add_an_event_to_another_institution(
    web: psycopg.Connection,
    owner: psycopg.Connection,
    accounts: dict[int, int],
    chosen: int | None,
) -> None:
    choose(web, chosen)

    with pytest.raises(InsufficientPrivilege, match="row-level security"):
        add(web, sign_in(2, accounts[2]))

    assert count(owner, 2) == 0


def test_an_actor_of_another_institution_is_refused(
    web: psycopg.Connection, accounts: dict[int, int]
) -> None:
    choose(web, 1)

    with pytest.raises(ForeignKeyViolation):
        add(web, sign_in(1, accounts[2]))


@pytest.mark.parametrize(
    "statement",
    [
        "SELECT count(*) FROM vora_aip.audit_events",
        "INSERT INTO vora_aip.audit_events (institution_id, event, outcome, reason, request_id)"
        " VALUES (1, 'sign_in', 'refused', 'unknown_account', gen_random_uuid())"
        " RETURNING audit_event_id",
        "UPDATE vora_aip.audit_events SET outcome = 'refused'",
        "DELETE FROM vora_aip.audit_events",
        "TRUNCATE vora_aip.audit_events",
        "ALTER TABLE vora_aip.audit_events DISABLE TRIGGER protect",
    ],
)
def test_the_service_can_only_add(web: psycopg.Connection, statement: str) -> None:
    choose(web, 1)

    with pytest.raises(InsufficientPrivilege):
        web.execute(statement.encode())


@pytest.mark.parametrize("role", ["owner", "superuser"])
@pytest.mark.parametrize("chosen", [None, 1])
@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE vora_aip.audit_events SET outcome = outcome",
        "DELETE FROM vora_aip.audit_events",
        "TRUNCATE vora_aip.audit_events",
        "TRUNCATE vora_aip.staff CASCADE",
    ],
)
def test_the_trigger_stops_every_role(
    web: psycopg.Connection,
    accounts: dict[int, int],
    request: pytest.FixtureRequest,
    role: str,
    chosen: int | None,
    statement: str,
) -> None:
    choose(web, 1)
    add(web, sign_in(1, accounts[1]))
    connection: psycopg.Connection = request.getfixturevalue(role)
    choose(connection, chosen)

    with pytest.raises(ObjectNotInPrerequisiteState, match="audit events cannot be changed"):
        connection.execute(statement.encode())


def test_the_reviewer_reads_one_institution_at_a_time(
    web: psycopg.Connection, superuser: psycopg.Connection, accounts: dict[int, int]
) -> None:
    for institution_id, staff_id in accounts.items():
        choose(web, institution_id)
        add(web, sign_in(institution_id, staff_id))
    superuser.execute("SET ROLE vora_aip_audit_reviewer")

    for chosen, expected in ((None, []), (1, [(1, accounts[1])]), (2, [(2, accounts[2])])):
        choose(superuser, chosen)
        rows = superuser.execute(
            "SELECT institution_id, record_key FROM vora_aip.audit_events"
        ).fetchall()
        assert rows == expected


def test_the_service_has_rights_on_these_columns_only(web: psycopg.Connection) -> None:
    rights = web.execute(
        "SELECT attname::text,"
        " has_column_privilege(attrelid, attnum, 'INSERT'),"
        " has_column_privilege(attrelid, attnum, 'SELECT, UPDATE, REFERENCES')"
        " FROM pg_attribute WHERE attrelid = 'vora_aip.audit_events'::regclass"
        " AND attnum > 0 AND NOT attisdropped ORDER BY attnum"
    ).fetchall()

    assert rights == [
        ("audit_event_id", False, False),
        ("institution_id", True, False),
        ("occurred_at", False, False),
        ("written_by", False, False),
        ("actor_staff_id", True, False),
        ("event", True, False),
        ("outcome", True, False),
        ("reason", True, False),
        ("record_type", True, False),
        ("record_key", True, False),
        ("changed_fields", True, False),
        ("request_id", True, False),
    ]


def test_the_reviewer_cannot_read_the_migration_table(superuser: psycopg.Connection) -> None:
    superuser.execute("SET ROLE vora_aip_audit_reviewer")

    with pytest.raises(InsufficientPrivilege, match="alembic_version"):
        superuser.execute("SELECT * FROM public.alembic_version")


def test_the_reviewer_has_no_other_right(web: psycopg.Connection) -> None:
    rights = web.execute(
        "SELECT relname::text,"
        " has_any_column_privilege('vora_aip_audit_reviewer', oid, 'SELECT'),"
        " has_any_column_privilege('vora_aip_audit_reviewer', oid, 'INSERT, UPDATE, REFERENCES')"
        " OR has_table_privilege('vora_aip_audit_reviewer', oid,"
        " 'DELETE, TRUNCATE, TRIGGER, MAINTAIN')"
        " FROM pg_class WHERE relnamespace = 'vora_aip'::regnamespace AND relkind IN ('r', 'p')"
        " ORDER BY 1"
    ).fetchall()

    assert rights == [
        ("audit_events", True, False),
        ("faculties", False, False),
        ("institutions", False, False),
        ("sign_in_attempts", False, False),
        ("staff", False, False),
        ("staff_sessions", False, False),
        ("staff_setup_codes", False, False),
    ]


def test_a_refused_sign_in_needs_no_person(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    choose(web, 1)

    add(
        web,
        {
            "institution_id": 1,
            "event": "sign_in",
            "outcome": "refused",
            "reason": "unknown_account",
            "request_id": REQUEST_ID,
        },
    )

    assert count(owner, 1) == 1


def test_names_of_changed_fields_are_kept(
    web: psycopg.Connection, owner: psycopg.Connection, accounts: dict[int, int]
) -> None:
    choose(web, 1)
    names = ["full_name", "role"]

    add(web, {**sign_in(1, accounts[1]), "event": "account_change", "changed_fields": names})

    choose(owner, 1)
    rows = owner.execute("SELECT changed_fields FROM vora_aip.audit_events").fetchall()
    assert rows == [(names,)]


def test_work_outside_the_service_needs_no_request_and_no_actor(
    owner: psycopg.Connection, accounts: dict[int, int]
) -> None:
    choose(owner, 1)

    add(
        owner,
        {
            "institution_id": 1,
            "event": "setup_code_create",
            "outcome": "succeeded",
            "record_type": "staff",
            "record_key": accounts[1],
        },
    )

    rows = owner.execute("SELECT written_by FROM vora_aip.audit_events").fetchall()
    assert rows == [("vora_aip_migrator",)]


@pytest.mark.parametrize(
    "change",
    [
        {"event": "invented"},
        {"outcome": "invented"},
        {"outcome": "refused"},
        {"reason": "wrong_password"},
        {"outcome": "refused", "reason": "Wrong password"},
        {"outcome": "refused", "reason": ""},
        {"outcome": "refused", "reason": "a" * 64},
        {"record_type": "invented"},
        {"record_type": None},
        {"record_key": None},
        {"record_type": None, "record_key": None},
        {"actor_staff_id": None},
        {"request_id": None},
        {"changed_fields": []},
        {"changed_fields": [None]},
        {"changed_fields": ["role", None]},
        {"changed_fields": ["role", ""]},
        {"changed_fields": ["Invented User"]},
        {"changed_fields": ["role\n"]},
        {"changed_fields": ["role,full_name"]},
    ],
)
def test_bad_values_are_refused(
    web: psycopg.Connection, accounts: dict[int, int], change: dict[str, object]
) -> None:
    choose(web, 1)

    with pytest.raises(CheckViolation):
        add(web, {**sign_in(1, accounts[1]), **change})


def test_a_change_is_not_saved_without_its_event(
    web: psycopg.Connection, owner: psycopg.Connection, accounts: dict[int, int]
) -> None:
    choose(web, 1)

    with pytest.raises(CheckViolation) as caught, web.transaction():
        changed = web.execute("UPDATE vora_aip.staff SET full_name = 'Changed'")
        assert changed.rowcount == 1
        add(web, {**sign_in(1, accounts[1]), "event": "invented"})

    # The event was refused, and not the change before it.
    assert caught.value.diag.table_name == "audit_events"
    choose(owner, 1)
    assert owner.execute("SELECT full_name FROM vora_aip.staff").fetchall() == [("Invented User",)]
    assert count(owner, 1) == 0
