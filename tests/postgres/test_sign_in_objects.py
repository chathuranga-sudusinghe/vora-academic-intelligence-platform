"""Tests for the set-up codes, the sessions and the two functions that find an institution."""

from collections.abc import Iterator

import psycopg
import pytest
from psycopg.errors import (
    CheckViolation,
    ForeignKeyViolation,
    InsufficientPrivilege,
    ObjectNotInPrerequisiteState,
    UniqueViolation,
)

from vora_aip.config import Settings
from vora_aip.db.pool import connection_parameters

ADD_CODE = (
    "INSERT INTO vora_aip.staff_setup_codes (institution_id, staff_id, code_hash, expires_at)"
    " VALUES (%s, %s, sha256('new code'), now() + interval '1 day')"
)
ADD_SESSION = (
    "INSERT INTO vora_aip.staff_sessions (institution_id, staff_id, session_hash)"
    " VALUES (%s, %s, sha256('new session'))"
)


@pytest.fixture
def web(settings: Settings, institutions: tuple[int, int]) -> Iterator[psycopg.Connection]:
    """Return a connection with the login of the service, with no institution set."""
    with psycopg.connect(**connection_parameters(settings), autocommit=True) as connection:
        yield connection


def choose(connection: psycopg.Connection, institution_id: int) -> None:
    """Set the institution for the rest of the connection."""
    connection.execute(
        "SELECT set_config('vora_aip.institution_id', %s, false)", (str(institution_id),)
    )


def change_freely(owner: psycopg.Connection, statement: str) -> None:
    """Change the rows of institution 1 without the triggers, to make old rows for a test."""
    choose(owner, 1)
    with owner.transaction():
        for table in ("staff_setup_codes", "staff_sessions"):
            owner.execute(f"ALTER TABLE vora_aip.{table} DISABLE TRIGGER protect")
        assert owner.execute(statement.encode()).rowcount == 1
        for table in ("staff_setup_codes", "staff_sessions"):
            owner.execute(f"ALTER TABLE vora_aip.{table} ENABLE TRIGGER protect")


def account(owner: psycopg.Connection, institution_id: int) -> int:
    """Return the key of the invented account of an institution."""
    choose(owner, institution_id)
    row = owner.execute("SELECT staff_id FROM vora_aip.staff").fetchone()
    assert row is not None
    key: int = row[0]
    return key


def find_session(connection: psycopg.Connection, session: str) -> list[tuple[int, int]]:
    """Return what the session function finds for an invented session."""
    return connection.execute(
        "SELECT * FROM vora_aip.find_session(sha256(%s))", (session.encode(),)
    ).fetchall()


def find_institution(connection: psycopg.Connection, identifier: str) -> int | None:
    """Return what the sign-in function finds for an identifier."""
    row = connection.execute(
        "SELECT vora_aip.find_active_institution(%s)", (identifier,)
    ).fetchone()
    assert row is not None
    key: int | None = row[0]
    return key


def test_the_functions_find_the_right_institution_before_one_is_set(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    for key in (1, 2):
        assert find_institution(web, f"invented-{key}") == key
        assert find_session(web, f"invented-session-{key}") == [(key, account(owner, key))]

    # They leave no institution behind.
    assert web.execute("SELECT * FROM vora_aip.staff").fetchall() == []


@pytest.mark.parametrize("identifier", ["", "unknown", "invented-%", "INVENTED-1"])
def test_an_unknown_identifier_finds_nothing(web: psycopg.Connection, identifier: str) -> None:
    assert find_institution(web, identifier) is None


@pytest.mark.parametrize("chosen", [None, 1])
def test_an_inactive_institution_is_not_found(
    web: psycopg.Connection, owner: psycopg.Connection, chosen: int | None
) -> None:
    choose(owner, 1)
    owner.execute("UPDATE vora_aip.institutions SET is_active = false")
    if chosen is not None:
        # The policy of the institution would show the row, so the function must refuse it itself.
        choose(web, chosen)

    assert find_institution(web, "invented-1") is None
    assert find_session(web, "invented-session-1") == []
    assert find_institution(web, "invented-2") == 2


@pytest.mark.parametrize("chosen", [None, 1])
@pytest.mark.parametrize(
    "change",
    [
        "UPDATE vora_aip.staff SET is_active = false",
        "UPDATE vora_aip.staff_sessions SET ended_at = now()",
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '8 hours 1 second'",
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '1 hour',"
        " last_seen_at = now() - interval '30 minutes 1 second'",
    ],
)
def test_a_session_that_is_over_is_not_found(
    web: psycopg.Connection, owner: psycopg.Connection, change: str, chosen: int | None
) -> None:
    change_freely(owner, change)
    if chosen is not None:
        choose(web, chosen)

    assert find_session(web, "invented-session-1") == []
    assert len(find_session(web, "invented-session-2")) == 1


def test_a_session_just_inside_both_limits_is_found(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    change_freely(
        owner,
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '7 hours 59 minutes',"
        " last_seen_at = now() - interval '29 minutes'",
    )

    assert len(find_session(web, "invented-session-1")) == 1


def test_a_session_can_end_during_a_transaction(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    change_freely(
        owner,
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '1 hour',"
        " last_seen_at = clock_timestamp() - interval '29 minutes 58 seconds'",
    )

    with web.transaction():
        assert len(find_session(web, "invented-session-1")) == 1
        web.execute("SELECT pg_sleep(2.5)")
        assert find_session(web, "invented-session-1") == []


@pytest.mark.parametrize("value", ["'infinity'", "now() + interval '1 day'", "signed_in_at"])
def test_the_database_sets_the_time_of_the_last_use(
    web: psycopg.Connection, owner: psycopg.Connection, value: str
) -> None:
    change_freely(
        owner,
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '1 hour',"
        " last_seen_at = now() - interval '10 minutes'",
    )
    choose(web, 1)

    web.execute(f"UPDATE vora_aip.staff_sessions SET last_seen_at = {value}".encode())  # noqa: S608

    row = web.execute(
        "SELECT last_seen_at BETWEEN now() - interval '1 minute' AND now()"
        " FROM vora_aip.staff_sessions"
    ).fetchone()
    assert row == (True,)


@pytest.mark.parametrize(
    "state",
    [
        "signed_in_at = now() - interval '8 hours 1 second'",
        "signed_in_at = now() - interval '1 hour',"
        " last_seen_at = now() - interval '30 minutes 1 second'",
    ],
)
def test_an_expired_session_can_only_be_ended(
    web: psycopg.Connection, owner: psycopg.Connection, state: str
) -> None:
    change_freely(owner, f"UPDATE vora_aip.staff_sessions SET {state}")  # noqa: S608
    choose(web, 1)

    with pytest.raises(ObjectNotInPrerequisiteState, match="expired"):
        web.execute("UPDATE vora_aip.staff_sessions SET last_seen_at = now()")
    assert web.execute("UPDATE vora_aip.staff_sessions SET ended_at = now()").rowcount == 1


@pytest.mark.parametrize("change", ["ended_at = NULL", "last_seen_at = now()", "ended_at = now()"])
def test_an_ended_session_stays_ended(web: psycopg.Connection, change: str) -> None:
    choose(web, 1)
    web.execute("UPDATE vora_aip.staff_sessions SET ended_at = 'infinity'")
    before = web.execute("SELECT ended_at <= now() FROM vora_aip.staff_sessions").fetchone()
    assert before == (True,)

    with pytest.raises(ObjectNotInPrerequisiteState, match="ended"):
        web.execute(f"UPDATE vora_aip.staff_sessions SET {change}".encode())  # noqa: S608


@pytest.mark.parametrize("closed_by", ["used_at", "cancelled_at"])
@pytest.mark.parametrize(
    "change",
    ["used_at = NULL, cancelled_at = NULL", "used_at = now()", "cancelled_at = now()"],
)
def test_a_closed_code_stays_closed(web: psycopg.Connection, closed_by: str, change: str) -> None:
    choose(web, 1)
    web.execute(f"UPDATE vora_aip.staff_setup_codes SET {closed_by} = now()".encode())  # noqa: S608

    with pytest.raises(ObjectNotInPrerequisiteState, match="closed"):
        web.execute(f"UPDATE vora_aip.staff_setup_codes SET {change}".encode())  # noqa: S608


def test_an_expired_code_cannot_be_used_with_an_earlier_time(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    change_freely(
        owner,
        "UPDATE vora_aip.staff_setup_codes SET created_at = now() - interval '24 hours',"
        " expires_at = now() - interval '1 hour'",
    )
    choose(web, 1)

    with pytest.raises(CheckViolation):
        web.execute("UPDATE vora_aip.staff_setup_codes SET used_at = now() - interval '2 hours'")
    web.execute("UPDATE vora_aip.staff_setup_codes SET cancelled_at = now()")


def test_a_code_lasts_24_hours_at_most(web: psycopg.Connection, owner: psycopg.Connection) -> None:
    own = account(owner, 1)
    choose(web, 1)
    web.execute("UPDATE vora_aip.staff_setup_codes SET cancelled_at = now()")
    add = (
        "INSERT INTO vora_aip.staff_setup_codes (institution_id, staff_id, code_hash, expires_at)"
        " VALUES (1, %s, sha256('new code'), now() + %s::interval)"
    )

    with pytest.raises(CheckViolation):
        web.execute(add, (own, "24 hours 1 second"))
    web.execute(add, (own, "24 hours"))


def test_an_unknown_session_is_not_found(web: psycopg.Connection) -> None:
    assert find_session(web, "unknown") == []


def test_only_the_web_login_may_run_the_functions(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    rights = web.execute(
        "SELECT proname::text, grantee::regrole::text, privilege_type"
        " FROM pg_proc, aclexplode(proacl)"
        " WHERE pronamespace = 'vora_aip'::regnamespace AND prosecdef ORDER BY 1, 2"
    ).fetchall()
    assert rights == [
        ("find_active_institution", "vora_aip_web", "EXECUTE"),
        ("find_session", "vora_aip_web", "EXECUTE"),
    ]

    effective = web.execute(
        "SELECT role, has_function_privilege(role::name, function, 'EXECUTE')"
        " FROM unnest(ARRAY['public', 'vora_aip_lookup', 'vora_aip_migrator', 'vora_aip_owner',"
        " 'vora_aip_web']) AS role,"
        " unnest(ARRAY['vora_aip.find_active_institution(text)', 'vora_aip.find_session(bytea)'])"
        " AS function GROUP BY 1, 2 ORDER BY 1"
    ).fetchall()
    assert effective == [
        ("public", False),
        ("vora_aip_lookup", False),
        ("vora_aip_migrator", False),
        ("vora_aip_owner", False),
        ("vora_aip_web", True),
    ]
    with pytest.raises(InsufficientPrivilege):
        find_institution(owner, "invented-1")


@pytest.mark.parametrize("chosen", [None, 1])
def test_the_lookup_role_never_sees_inactive_or_ended_rows(
    owner: psycopg.Connection, institutions: tuple[int, int], chosen: int | None
) -> None:
    choose(owner, 1)
    owner.execute("UPDATE vora_aip.institutions SET is_active = false")
    owner.execute("UPDATE vora_aip.staff SET is_active = false")
    owner.execute("UPDATE vora_aip.staff_sessions SET ended_at = now()")
    owner.execute("SELECT set_config('vora_aip.institution_id', %s, false)", (str(chosen or ""),))

    owner.execute("SET ROLE vora_aip_lookup")
    for table in ("institutions", "staff", "staff_sessions"):
        rows = owner.execute(f"SELECT institution_id FROM vora_aip.{table}").fetchall()  # noqa: S608
        assert rows == [(2,)]


def test_the_lookup_role_reads_only_the_columns_it_needs(web: psycopg.Connection) -> None:
    columns = web.execute(
        "SELECT relname::text, array_agg(attname::text ORDER BY attname::text)"
        " FROM pg_attribute JOIN pg_class ON pg_class.oid = attrelid"
        " WHERE relnamespace = 'vora_aip'::regnamespace AND relkind = 'r' AND attnum > 0"
        " AND has_column_privilege('vora_aip_lookup', attrelid, attnum, 'SELECT')"
        " GROUP BY relname ORDER BY 1"
    ).fetchall()
    assert columns == [
        ("institutions", ["identifier", "institution_id", "is_active"]),
        ("staff", ["institution_id", "is_active", "staff_id"]),
        (
            "staff_sessions",
            [
                "ended_at",
                "institution_id",
                "last_seen_at",
                "session_hash",
                "signed_in_at",
                "staff_id",
            ],
        ),
    ]

    writes = web.execute(
        "SELECT relname FROM pg_class"
        " WHERE relnamespace = 'vora_aip'::regnamespace AND relkind = 'r'"
        " AND (has_any_column_privilege('vora_aip_lookup', oid, 'INSERT, UPDATE, REFERENCES')"
        " OR has_table_privilege('vora_aip_lookup', oid, 'DELETE, TRUNCATE, TRIGGER, MAINTAIN'))"
    ).fetchall()
    assert writes == []


def test_objects_with_the_same_names_do_not_change_the_functions(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    owner.execute("DROP SCHEMA IF EXISTS invented CASCADE")
    owner.execute("CREATE SCHEMA invented")
    try:
        owner.execute(
            "CREATE TABLE invented.institutions AS"
            " SELECT 99::bigint AS institution_id, 'invented-1' AS identifier, true AS is_active"
        )
        owner.execute(
            "CREATE FUNCTION invented.statement_timestamp() RETURNS timestamptz LANGUAGE sql"
            " AS $$ SELECT timestamptz '2000-01-01 00:00+00' $$"
        )
        owner.execute(
            "CREATE FUNCTION invented.always(text, text) RETURNS boolean LANGUAGE sql"
            " AS $$ SELECT true $$"
        )
        owner.execute(
            "CREATE OPERATOR invented.= (LEFTARG = text, RIGHTARG = text,"
            " FUNCTION = invented.always)"
        )
        owner.execute("GRANT USAGE ON SCHEMA invented TO vora_aip_web, vora_aip_lookup")
        owner.execute("GRANT SELECT ON invented.institutions TO vora_aip_web, vora_aip_lookup")
        change_freely(
            owner, "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '9 hours'"
        )
        web.execute("SET search_path = invented, pg_catalog")
        # The invented objects really come first for the web login.
        assert web.execute("SELECT institution_id FROM institutions").fetchall() == [(99,)]
        assert web.execute("SELECT statement_timestamp() < '2001-01-01'").fetchone() == (True,)
        assert web.execute("SELECT 'one'::text = 'two'::text").fetchone() == (True,)

        assert find_institution(web, "invented-1") == 1
        assert find_institution(web, "unknown") is None
        assert find_session(web, "invented-session-1") == []
    finally:
        owner.execute("DROP SCHEMA invented CASCADE")


@pytest.mark.parametrize("statement", [ADD_CODE, ADD_SESSION])
@pytest.mark.parametrize("chosen", [None, 1])
def test_the_web_login_cannot_add_a_row_to_another_institution(
    web: psycopg.Connection, owner: psycopg.Connection, statement: str, chosen: int | None
) -> None:
    other = account(owner, 2)
    if chosen is not None:
        choose(web, chosen)

    with pytest.raises(InsufficientPrivilege, match="row-level security"):
        web.execute(statement.encode(), (2, other))


@pytest.mark.parametrize(
    ("statement", "check"),
    [
        (
            "UPDATE vora_aip.staff_setup_codes SET cancelled_at = now() WHERE institution_id = 2",
            "SELECT cancelled_at FROM vora_aip.staff_setup_codes",
        ),
        (
            "UPDATE vora_aip.staff_sessions SET ended_at = now() WHERE institution_id = 2",
            "SELECT ended_at FROM vora_aip.staff_sessions",
        ),
    ],
)
def test_the_web_login_cannot_change_a_row_of_another_institution(
    web: psycopg.Connection, owner: psycopg.Connection, statement: str, check: str
) -> None:
    choose(web, 1)

    assert web.execute(statement.encode()).rowcount == 0

    choose(owner, 2)
    assert owner.execute(check.encode()).fetchall() == [(None,)]


@pytest.mark.parametrize("statement", [ADD_CODE, ADD_SESSION])
def test_a_link_to_an_account_of_another_institution_is_refused(
    web: psycopg.Connection, owner: psycopg.Connection, statement: str
) -> None:
    other = account(owner, 2)
    choose(web, 1)

    with pytest.raises(ForeignKeyViolation):
        web.execute(statement.encode(), (1, other))


def test_a_code_cannot_name_a_maker_of_another_institution(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    own, other = account(owner, 1), account(owner, 2)
    choose(web, 1)
    web.execute("UPDATE vora_aip.staff_setup_codes SET cancelled_at = now()")
    add = (
        "INSERT INTO vora_aip.staff_setup_codes"
        " (institution_id, staff_id, code_hash, created_by, expires_at)"
        " VALUES (1, %s, sha256('new code'), %s, now() + interval '1 day')"
    )

    with pytest.raises(ForeignKeyViolation):
        web.execute(add, (own, other))
    web.execute(add, (own, own))


@pytest.mark.parametrize("closed_by", ["used_at", "cancelled_at"])
def test_an_account_has_one_open_code_at_most(
    web: psycopg.Connection, owner: psycopg.Connection, closed_by: str
) -> None:
    own = account(owner, 1)
    choose(web, 1)

    with pytest.raises(UniqueViolation, match="staff_setup_codes_one_open_code"):
        web.execute(ADD_CODE, (1, own))

    web.execute(f"UPDATE vora_aip.staff_setup_codes SET {closed_by} = now()".encode())  # noqa: S608
    web.execute(ADD_CODE, (1, own))


@pytest.mark.parametrize(
    ("statement", "error"),
    [
        ("UPDATE vora_aip.staff_setup_codes SET code_hash = 'short'", CheckViolation),
        ("UPDATE vora_aip.staff_setup_codes SET expires_at = created_at", CheckViolation),
        ("UPDATE vora_aip.staff_setup_codes SET used_at = expires_at + '1 second'", CheckViolation),
        (
            "UPDATE vora_aip.staff_setup_codes SET used_at = now(), cancelled_at = now()",
            CheckViolation,
        ),
        ("UPDATE vora_aip.staff_sessions SET session_hash = 'short'", CheckViolation),
        (
            "UPDATE vora_aip.staff_sessions SET last_seen_at = signed_in_at - interval '1 second'",
            CheckViolation,
        ),
        (
            "UPDATE vora_aip.staff_sessions SET ended_at = signed_in_at - interval '1 second'",
            CheckViolation,
        ),
        (
            "INSERT INTO vora_aip.staff_sessions (institution_id, staff_id, session_hash)"
            " SELECT institution_id, staff_id, sha256('invented-session-2') FROM vora_aip.staff",
            UniqueViolation,
        ),
    ],
)
def test_bad_values_are_refused(
    owner: psycopg.Connection,
    institutions: tuple[int, int],
    statement: str,
    error: type[psycopg.Error],
) -> None:
    choose(owner, 1)
    # The triggers would replace some of these values before the checks see them.
    owner.execute("ALTER TABLE vora_aip.staff_setup_codes DISABLE TRIGGER protect")
    owner.execute("ALTER TABLE vora_aip.staff_sessions DISABLE TRIGGER protect")

    with pytest.raises(error):
        owner.execute(statement.encode())
