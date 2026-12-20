"""Tests that the database keeps two institutions apart, with the real login of the service."""

import asyncio
from collections.abc import Iterator

import psycopg
import pytest
from psycopg.errors import (
    CheckViolation,
    ForeignKeyViolation,
    InsufficientPrivilege,
    InvalidParameterValue,
    UniqueViolation,
)

from vora_aip.config import Settings
from vora_aip.db.pool import connection_parameters, create_pool
from vora_aip.db.transactions import institution_transaction

TABLES = [
    "institutions",
    "faculties",
    "staff",
    "staff_setup_codes",
    "staff_sessions",
    "sign_in_attempts",
]


@pytest.fixture
def web(settings: Settings, institutions: tuple[int, int]) -> Iterator[psycopg.Connection]:
    """Return a connection with the login of the service, with no institution set."""
    with psycopg.connect(**connection_parameters(settings), autocommit=True) as connection:
        assert connection.execute("SELECT current_user").fetchone() == ("vora_aip_web",)
        yield connection


def choose(connection: psycopg.Connection, institution_id: int) -> None:
    """Set the institution for the rest of the connection."""
    connection.execute(
        "SELECT set_config('vora_aip.institution_id', %s, false)", (str(institution_id),)
    )


@pytest.mark.parametrize("table", TABLES)
def test_no_institution_means_no_rows(web: psycopg.Connection, table: str) -> None:
    assert web.execute(f"SELECT * FROM vora_aip.{table}").fetchall() == []  # noqa: S608


@pytest.mark.parametrize("table", TABLES)
def test_only_the_rows_of_the_chosen_institution_are_read(
    web: psycopg.Connection, institutions: tuple[int, int], table: str
) -> None:
    for institution_id in institutions:
        choose(web, institution_id)
        rows = web.execute(f"SELECT institution_id FROM vora_aip.{table}").fetchall()  # noqa: S608
        assert rows == [(institution_id,)]


def test_an_account_can_be_added_and_changed_in_the_chosen_institution(
    web: psycopg.Connection,
) -> None:
    choose(web, 1)

    web.execute(
        "INSERT INTO vora_aip.staff (institution_id, username, full_name, role)"
        " VALUES (1, 'second.user', 'Second User', 'administrator')"
    )
    changed = web.execute("UPDATE vora_aip.staff SET is_active = false")

    assert changed.rowcount == 2


@pytest.mark.parametrize("chosen", [None, 1])
def test_an_account_cannot_be_added_to_another_institution(
    web: psycopg.Connection, chosen: int | None
) -> None:
    if chosen is not None:
        choose(web, chosen)

    with pytest.raises(InsufficientPrivilege, match="row-level security"):
        web.execute(
            "INSERT INTO vora_aip.staff (institution_id, username, full_name, role)"
            " VALUES (2, 'second.user', 'Second User', 'staff')"
        )


def test_an_account_of_another_institution_cannot_be_changed(
    web: psycopg.Connection, owner: psycopg.Connection
) -> None:
    choose(web, 1)

    changed = web.execute("UPDATE vora_aip.staff SET is_active = false WHERE institution_id = 2")

    assert changed.rowcount == 0
    choose(owner, 2)
    assert owner.execute("SELECT is_active FROM vora_aip.staff").fetchall() == [(True,)]


def test_the_institution_ends_with_its_transaction(
    settings: Settings, institutions: tuple[int, int]
) -> None:
    async def use_one_connection_twice() -> None:
        query = "SELECT pg_backend_pid(), (SELECT count(*) FROM vora_aip.staff)"
        one_connection = Settings.model_validate(
            {**settings.model_dump(), "database_pool_max_size": 1}
        )
        async with create_pool(one_connection) as pool:
            async with institution_transaction(pool, 1) as connection:
                first = await (await connection.execute(query)).fetchone()
            # The end of a transaction that fails must clear the institution too.
            with pytest.raises(RuntimeError):
                async with institution_transaction(pool, 2) as connection:
                    raise RuntimeError("invented failure")
            async with pool.connection() as connection:
                last = await (await connection.execute(query)).fetchone()

        assert first is not None
        assert last is not None
        assert first[0] == last[0]  # the same connection
        assert (first[1], last[1]) == (1, 0)

    asyncio.run(use_one_connection_twice())


def test_a_failed_transaction_saves_nothing(
    settings: Settings, institutions: tuple[int, int], owner: psycopg.Connection
) -> None:
    async def fail() -> None:
        async with create_pool(settings) as pool:
            with pytest.raises(RuntimeError):
                async with institution_transaction(pool, 1) as connection:
                    changed = await connection.execute(
                        "UPDATE vora_aip.staff SET full_name = 'Changed'"
                    )
                    assert changed.rowcount == 1
                    raise RuntimeError("invented failure")

    asyncio.run(fail())

    choose(owner, 1)
    assert owner.execute("SELECT full_name FROM vora_aip.staff").fetchall() == [("Invented User",)]


def test_a_returned_connection_keeps_no_settings(
    settings: Settings, institutions: tuple[int, int]
) -> None:
    async def leave_a_setting_behind() -> None:
        query = (
            "SELECT pg_backend_pid(), (SELECT count(*) FROM vora_aip.staff),"
            " current_setting('statement_timeout')"
        )
        one_connection = Settings.model_validate(
            {
                **settings.model_dump(),
                "database_pool_max_size": 1,
                "database_statement_timeout_ms": 4000,
            }
        )
        async with create_pool(one_connection) as pool:
            async with pool.connection() as connection:
                # Wrong use: without a transaction of its own, and for the whole connection.
                await connection.execute(
                    "SELECT set_config('vora_aip.institution_id', '1', false),"
                    " set_config('statement_timeout', '0', false)"
                )
                first = await (await connection.execute(query)).fetchone()
            async with pool.connection() as connection:
                second = await (await connection.execute(query)).fetchone()

        assert first is not None
        assert second is not None
        assert first[0] == second[0]  # the same connection
        assert first[1:] == (1, "0")
        assert second[1:] == (0, "4s")

    asyncio.run(leave_a_setting_behind())


def test_a_cancelled_transaction_leaves_nothing_behind(
    settings: Settings, institutions: tuple[int, int], owner: psycopg.Connection
) -> None:
    async def cancel() -> None:
        one_connection = Settings.model_validate(
            {**settings.model_dump(), "database_pool_max_size": 1}
        )
        async with create_pool(one_connection) as pool:
            changed = asyncio.Event()

            async def work() -> None:
                async with institution_transaction(pool, 1) as connection:
                    result = await connection.execute(
                        "UPDATE vora_aip.staff SET full_name = 'Changed'"
                    )
                    assert result.rowcount == 1
                    changed.set()
                    await connection.execute("SELECT pg_sleep(4)")

            task = asyncio.create_task(work())
            async with asyncio.timeout(3):
                await changed.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

            async with pool.connection() as connection:
                rows = await connection.execute("SELECT * FROM vora_aip.staff")
                assert await rows.fetchall() == []

    asyncio.run(cancel())

    choose(owner, 1)
    assert owner.execute("SELECT full_name FROM vora_aip.staff").fetchall() == [("Invented User",)]


def test_a_replaced_connection_works_the_same_way(
    settings: Settings, web: psycopg.Connection
) -> None:
    async def replace() -> None:
        query = "SELECT pg_backend_pid(), (SELECT count(*) FROM vora_aip.staff)"
        one_connection = Settings.model_validate(
            {**settings.model_dump(), "database_pool_max_size": 1}
        )
        async with create_pool(one_connection) as pool:
            async with institution_transaction(pool, 1) as connection:
                first = await (await connection.execute(query)).fetchone()
            assert first is not None
            web.execute("SELECT pg_terminate_backend(%s, 2000)", (first[0],))

            async with pool.connection() as connection:
                second = await (await connection.execute(query)).fetchone()
            async with institution_transaction(pool, 2) as connection:
                third = await (await connection.execute(query)).fetchone()

        assert second is not None
        assert third is not None
        assert first[0] != second[0]
        assert (first[1], second[1], third[1]) == (1, 0, 1)

    asyncio.run(replace())


@pytest.mark.parametrize(
    "statement",
    [
        "CREATE TABLE vora_aip.invented (id integer)",
        "CREATE TABLE public.invented (id integer)",
        "CREATE TEMPORARY TABLE invented (id integer)",
        "CREATE SCHEMA invented",
        "ALTER TABLE vora_aip.staff DISABLE ROW LEVEL SECURITY",
        "ALTER TABLE vora_aip.staff NO FORCE ROW LEVEL SECURITY",
        "DROP POLICY institution_isolation ON vora_aip.staff",
        "DROP TABLE vora_aip.staff",
        "ALTER ROLE vora_aip_web BYPASSRLS",
        "SET ROLE vora_aip_owner",
        "SET ROLE vora_aip_lookup",
        "SET ROLE vora_aip_audit_reviewer",
        "SET ROLE vora_aip_migrator",
        "SET ROLE postgres",
        "DELETE FROM vora_aip.staff",
        "UPDATE vora_aip.staff SET institution_id = 2",
        "UPDATE vora_aip.institutions SET name = 'Changed'",
        "INSERT INTO vora_aip.faculties (institution_id, name) VALUES (1, 'Second')",
        "SELECT * FROM public.alembic_version",
        "DELETE FROM vora_aip.staff_setup_codes",
        "DELETE FROM vora_aip.staff_sessions",
        "UPDATE vora_aip.staff_setup_codes SET expires_at = 'infinity'",
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now()",
        "UPDATE vora_aip.staff_sessions SET staff_id = 2",
        "UPDATE vora_aip.sign_in_attempts SET institution_id = 2",
        "UPDATE vora_aip.sign_in_attempts SET subject_hash = sha256('other')",
    ],
)
def test_the_service_has_no_other_rights(web: psycopg.Connection, statement: str) -> None:
    choose(web, 1)

    with pytest.raises(InsufficientPrivilege):
        web.execute(statement.encode())


def test_the_roles_have_no_special_rights(web: psycopg.Connection) -> None:
    roles = web.execute(
        "SELECT rolname, rolcanlogin, rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication"
        " OR rolbypassrls FROM pg_roles WHERE rolname LIKE 'vora\\_aip\\_%' ORDER BY rolname"
    ).fetchall()
    assert roles == [
        ("vora_aip_audit_reviewer", False, False),
        ("vora_aip_lookup", False, False),
        ("vora_aip_migrator", True, False),
        ("vora_aip_owner", False, False),
        ("vora_aip_web", True, False),
    ]

    memberships = web.execute(
        "SELECT roleid::regrole::text, member::regrole::text, inherit_option, admin_option"
        " FROM pg_auth_members WHERE member::regrole::text LIKE 'vora\\_aip\\_%'"
        " ORDER BY 1"
    ).fetchall()
    assert memberships == [
        ("vora_aip_lookup", "vora_aip_owner", False, False),
        ("vora_aip_owner", "vora_aip_migrator", False, False),
    ]


def test_every_table_has_forced_row_security(web: psycopg.Connection) -> None:
    unprotected = web.execute(
        "SELECT relname FROM pg_class WHERE relnamespace = 'vora_aip'::regnamespace"
        " AND relkind IN ('r', 'p') AND NOT (relrowsecurity AND relforcerowsecurity)"
    ).fetchall()

    assert unprotected == []


@pytest.mark.parametrize(
    ("statement", "error"),
    [
        (
            "INSERT INTO vora_aip.staff (institution_id, username, full_name, role)"
            " VALUES (1, 'invented.user', 'Second User', 'staff')",
            UniqueViolation,
        ),
        ("UPDATE vora_aip.staff SET role = 'auditor'", CheckViolation),
        ("UPDATE vora_aip.staff SET username = 'Invented.User'", CheckViolation),
        ("UPDATE vora_aip.staff SET username = 'two words'", CheckViolation),
        ("UPDATE vora_aip.staff SET full_name = ' '", CheckViolation),
        ("UPDATE vora_aip.staff SET password_hash = ''", CheckViolation),
        ("UPDATE vora_aip.staff SET row_version = 0", CheckViolation),
        ("UPDATE vora_aip.institutions SET identifier = 'Not Allowed'", CheckViolation),
        ("UPDATE vora_aip.institutions SET time_zone = 'Invented/Zone'", InvalidParameterValue),
        (
            "INSERT INTO vora_aip.faculties (institution_id, name) VALUES (1, 'Invented')",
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

    with pytest.raises(error):
        owner.execute(statement.encode())


def test_two_institutions_cannot_share_an_identifier(
    owner: psycopg.Connection, institutions: tuple[int, int]
) -> None:
    choose(owner, 3)

    with pytest.raises(UniqueViolation):
        owner.execute(
            "INSERT INTO vora_aip.institutions"
            " (institution_id, identifier, name, time_zone, is_simulated)"
            " OVERRIDING SYSTEM VALUE VALUES (3, 'invented-1', 'Third', 'UTC', true)"
        )


def test_a_link_to_another_institution_is_refused(
    owner: psycopg.Connection, institutions: tuple[int, int]
) -> None:
    # No real table links to a faculty or an account yet, so an invented one uses the same keys.
    owner.execute(
        "CREATE TABLE vora_aip.invented_links (institution_id bigint, faculty_id bigint,"
        " FOREIGN KEY (institution_id, faculty_id)"
        " REFERENCES vora_aip.faculties (institution_id, faculty_id))"
    )
    choose(owner, 2)
    row = owner.execute("SELECT faculty_id FROM vora_aip.faculties").fetchone()
    assert row is not None
    insert = "INSERT INTO vora_aip.invented_links VALUES (%s, %s)"

    owner.execute(insert, (2, row[0]))
    with pytest.raises(ForeignKeyViolation):
        owner.execute(insert, (1, row[0]))
