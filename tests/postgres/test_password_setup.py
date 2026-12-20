"""Tests for password set-up through the route, with the real login of the service.

Every account, code and password is invented.
"""

import hashlib
import time
from collections.abc import AsyncIterator, Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import ExitStack, asynccontextmanager
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg_pool import AsyncConnectionPool

from vora_aip.config import Settings
from vora_aip.db.transactions import institution_transaction
from vora_aip.identity.audit import add_staff_event
from vora_aip.identity.passwords import PasswordChecker, TooBusyError, hash_password
from vora_aip.log_setup import configure_logging
from vora_aip.web.app import create_app
from vora_aip.web.auth import SESSION_COOKIE

ORIGIN = "https://invented.example"
OLD = "the old invented password"
NEW = "a new invented password"
CODE = "invented-code-1"  # the open code of the account in institution 1
SIGN_IN = "/api/v1/auth/sign-in"
SESSION = "/api/v1/auth/session"
SETUP = "/api/v1/auth/password-setup"

CANCEL_CODE = (
    "UPDATE vora_aip.staff_setup_codes SET cancelled_at = now()"
    " WHERE used_at IS NULL AND cancelled_at IS NULL"
)
ADD_CODE = (
    "INSERT INTO vora_aip.staff_setup_codes (institution_id, staff_id, code_hash, expires_at)"
    " SELECT institution_id, staff_id, sha256('newer-code'), now() + interval '1 hour'"
    " FROM vora_aip.staff"
)
USE_CODE = "UPDATE vora_aip.staff_setup_codes SET used_at = now()"
DEACTIVATE = "UPDATE vora_aip.staff SET is_active = false"
LOCK_ACCOUNT = "SELECT FROM vora_aip.staff FOR UPDATE"
# What an administrator's change does in one transaction (W16), until its own code exists.
STOP_ACCESS = [
    LOCK_ACCOUNT,
    "UPDATE vora_aip.staff SET password_hash = NULL",
    CANCEL_CODE,
    "UPDATE vora_aip.staff_sessions SET ended_at = now() WHERE ended_at IS NULL",
]
REPLACE_PASSWORD = [*STOP_ACCESS, ADD_CODE]
MAKE_INACTIVE = [*STOP_ACCESS, DEACTIVATE]


@pytest.fixture
def db(owner: psycopg.Connection, institutions: tuple[int, int]) -> psycopg.Connection:
    """Return a connection that sees institution 1. Its account has a password and an open code."""
    for institution_id in (2, 1):
        owner.execute(
            "SELECT set_config('vora_aip.institution_id', %s, false)", (str(institution_id),)
        )
        owner.execute("DELETE FROM vora_aip.sign_in_attempts")
    owner.execute("UPDATE vora_aip.staff SET password_hash = %s", (hash_password(OLD),))
    return owner


@pytest.fixture
def app_settings(settings: Settings) -> Settings:
    """Return the settings of a service for institution 1."""
    return settings.model_copy(
        update={"institution_identifier": "invented-1", "trusted_origin": ORIGIN}
    )


def browser(settings: Settings, address: str = "192.0.2.1") -> TestClient:
    """Return a browser for a copy of the service of its own."""
    return TestClient(create_app(settings), base_url=ORIGIN, client=(address, 50000))


@pytest.fixture
def client(db: psycopg.Connection, app_settings: Settings) -> Iterator[TestClient]:
    """Return a browser without a session."""
    with browser(app_settings) as opened:
        yield opened


def set_up(
    client: TestClient, code: str = CODE, password: str = NEW, username: str = "invented.user"
) -> int:
    """Try to set a password, and return the status."""
    body = {"username": username, "setup_code": code, "new_password": password}
    return client.post(SETUP, json=body, headers={"Origin": ORIGIN}).status_code


def sign_in(client: TestClient, password: str) -> int:
    """Try to sign in, and return the status."""
    body = {"username": "invented.user", "password": password}
    return client.post(SIGN_IN, json=body, headers={"Origin": ORIGIN}).status_code


def one(db: psycopg.Connection, query: str) -> object:
    """Return the only value of a query."""
    row = db.execute(query.encode()).fetchone()
    assert row is not None
    return row[0]


def code_is_open(db: psycopg.Connection) -> bool:
    """Say whether the first code can still be used."""
    return bool(
        one(
            db,
            "SELECT used_at IS NULL AND cancelled_at IS NULL FROM vora_aip.staff_setup_codes"
            " WHERE code_hash = sha256('invented-code-1')",
        )
    )


def password_hash(db: psycopg.Connection) -> object:
    """Return the stored text of the password."""
    return one(db, "SELECT password_hash FROM vora_aip.staff")


def open_sessions(db: psycopg.Connection) -> object:
    """Count the open sessions of the account."""
    return one(db, "SELECT count(*) FROM vora_aip.staff_sessions WHERE ended_at IS NULL")


def attempts(db: psycopg.Connection) -> dict[str, int]:
    """Return the counted attempts of each kind."""
    return dict(
        db.execute(
            "SELECT kind, sum(attempts)::integer FROM vora_aip.sign_in_attempts GROUP BY kind"
        ).fetchall()
    )


def setup_events(
    db: psycopg.Connection,
) -> list[tuple[str, str | None, bool, bool, list[str] | None]]:
    """Return each set-up event: outcome, reason, if it has an actor and a record, and fields."""
    return db.execute(
        "SELECT outcome, reason, actor_staff_id IS NOT NULL, record_key IS NOT NULL,"
        " changed_fields FROM vora_aip.audit_events WHERE event = 'setup_code_use'"
        " ORDER BY audit_event_id"
    ).fetchall()


WAITING = (
    "SELECT count(DISTINCT pid) FROM pg_locks JOIN pg_stat_activity USING (pid)"
    " WHERE NOT granted AND datname = current_database() AND usename = %s"
)


def wait_for_locks(db: psycopg.Connection, requests: int) -> None:
    """Return when this number of requests of the service wait for a lock."""
    deadline = time.monotonic() + 4  # less than the time limit of a statement
    while db.execute(WAITING, ("vora_aip_web",)).fetchone() != (requests,):
        assert time.monotonic() < deadline
        time.sleep(0.01)


def test_a_code_sets_the_password_and_ends_the_sessions(
    client: TestClient, db: psycopg.Connection, app_settings: Settings
) -> None:
    with browser(app_settings) as earlier:
        assert sign_in(earlier, OLD) == 204
        assert open_sessions(db) == 2

        assert set_up(client, f" {CODE}\n", username=" Invented.User ") == 204

        assert earlier.get(SESSION).status_code == 401
    assert open_sessions(db) == 0
    assert not code_is_open(db)
    assert SESSION_COOKIE not in client.cookies
    assert setup_events(db) == [("succeeded", None, True, True, ["password_hash"])]
    assert attempts(db)["setup_user_name"] == attempts(db)["setup_network_address"] == 0
    assert sign_in(client, OLD) == 401
    assert sign_in(client, NEW) == 204


def test_an_account_without_a_password_gets_its_first_one(
    client: TestClient, db: psycopg.Connection
) -> None:
    db.execute("UPDATE vora_aip.staff SET password_hash = NULL")

    assert set_up(client) == 204
    assert sign_in(client, NEW) == 204


def test_a_code_works_once(client: TestClient, db: psycopg.Connection) -> None:
    assert set_up(client) == 204
    saved = password_hash(db)

    assert set_up(client, password="another invented password") == 401  # noqa: S106
    assert password_hash(db) == saved


def test_two_uses_at_the_same_time_give_one_success(
    db: psycopg.Connection, app_settings: Settings
) -> None:
    with (
        browser(app_settings) as first,
        browser(app_settings) as second,
        ThreadPoolExecutor(2) as threads,
    ):
        with db.transaction():
            db.execute(LOCK_ACCOUNT)
            uses = [threads.submit(set_up, each) for each in (first, second)]
            wait_for_locks(db, 2)

        assert sorted(use.result() for use in uses) == [204, 401]

    assert sorted((event[0], event[1] or "") for event in setup_events(db)) == [
        ("refused", "no_open_code"),
        ("succeeded", ""),
    ]


@pytest.mark.parametrize(
    ("changes", "username", "code", "reason"),
    [
        ([], "unknown", CODE, "unknown_account"),
        ([], "invented.user", "wrong", "wrong_code"),
        ([], "invented.user", "invented-code-2", "wrong_code"),  # of the other institution
        ([USE_CODE], "invented.user", CODE, "no_open_code"),
        ([CANCEL_CODE], "invented.user", CODE, "no_open_code"),
        ([CANCEL_CODE, ADD_CODE], "invented.user", CODE, "wrong_code"),
        ([DEACTIVATE], "invented.user", CODE, "inactive_account"),
        (
            [
                "ALTER TABLE vora_aip.staff_setup_codes DISABLE TRIGGER protect",
                "UPDATE vora_aip.staff_setup_codes"
                " SET created_at = now() - interval '2 hours', expires_at = now()",
                "ALTER TABLE vora_aip.staff_setup_codes ENABLE TRIGGER protect",
            ],
            "invented.user",
            CODE,
            "expired_code",
        ),
        (
            ["UPDATE vora_aip.institutions SET is_active = false"],
            "invented.user",
            CODE,
            None,  # an inactive institution is like an unknown one, so nothing is counted
        ),
    ],
)
def test_every_refusal_looks_the_same(
    client: TestClient,
    db: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
    changes: list[str],
    username: str,
    code: str,
    reason: str | None,
) -> None:
    for change in changes:
        db.execute(change.encode())
    before = password_hash(db)
    hashed: list[str] = []
    original = PasswordChecker.hash

    async def count(self: PasswordChecker, password: str) -> str:
        hashed.append(password)
        return await original(self, password)

    monkeypatch.setattr(PasswordChecker, "hash", count)

    response = client.post(
        SETUP,
        json={"username": username, "setup_code": code, "new_password": NEW},
        headers={"Origin": ORIGIN},
    )

    body = response.json()
    assert body.pop("request_id")
    assert (response.status_code, body) == (
        401,
        {
            "type": "about:blank",
            "title": "Unauthorized",
            "status": 401,
            "detail": "The user name or the code is not right, or the code is no longer valid.",
            "code": "setup_failed",
        },
    )
    assert hashed == [NEW]
    assert password_hash(db) == before
    assert open_sessions(db) == 1
    if reason is None:
        assert (setup_events(db), attempts(db)) == ([], {})
    else:
        known = reason != "unknown_account"
        assert setup_events(db) == [("refused", reason, False, known, None)]
        assert attempts(db) == {"setup_network_address": 1, "setup_user_name": 1}


def test_a_code_of_another_account_is_refused(client: TestClient, db: psycopg.Connection) -> None:
    db.execute(
        "INSERT INTO vora_aip.staff (institution_id, username, full_name, role)"
        " VALUES (1, 'second.user', 'Second User', 'staff')"
    )

    assert set_up(client, username="second.user") == 401
    assert code_is_open(db)


@pytest.mark.parametrize(
    ("changes", "reason"),
    [(REPLACE_PASSWORD, "wrong_code"), (MAKE_INACTIVE, "inactive_account")],
)
def test_a_change_of_the_account_before_a_set_up_wins(
    client: TestClient, db: psycopg.Connection, changes: list[str], reason: str
) -> None:
    with ThreadPoolExecutor(1) as threads:
        with db.transaction():
            for change in changes:
                db.execute(change.encode())
            started = threads.submit(set_up, client)
            wait_for_locks(db, 1)
        assert started.result() == 401

    assert (password_hash(db), open_sessions(db), code_is_open(db)) == (None, 0, False)
    assert [event[1] for event in setup_events(db)] == [reason]


@pytest.mark.parametrize(
    ("changes", "newer_code_works"), [(REPLACE_PASSWORD, True), (MAKE_INACTIVE, False)]
)
def test_a_change_of_the_account_after_a_set_up_wins_too(
    client: TestClient,
    db: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
    changes: list[str],
    newer_code_works: bool,
) -> None:
    changed: list[Future[None]] = []

    def change_the_account() -> None:
        with db.transaction():
            for change in changes:
                db.execute(change.encode())

    with ThreadPoolExecutor(1) as threads:

        async def add_event_while_the_change_waits(
            connection: psycopg.AsyncConnection,
            **arguments: Any,  # noqa: ANN401  # passed on as they are
        ) -> None:
            await add_staff_event(connection, **arguments)
            if changed:
                return
            changed.append(threads.submit(change_the_account))
            deadline = time.monotonic() + 4
            while True:
                cursor = await connection.execute(WAITING, ("vora_aip_migrator",))
                if await cursor.fetchone() == (1,):
                    return
                assert time.monotonic() < deadline

        monkeypatch.setattr(
            "vora_aip.identity.password_setup.add_staff_event", add_event_while_the_change_waits
        )
        assert set_up(client) == 204
        changed[0].result()

    assert (password_hash(db), open_sessions(db), code_is_open(db)) == (None, 0, False)
    assert sign_in(client, NEW) == 401
    assert (set_up(client, "newer-code") == 204) == newer_code_works


def test_a_refusal_does_not_wait_for_a_locked_account(
    client: TestClient, db: psycopg.Connection
) -> None:
    with db.transaction():
        db.execute(LOCK_ACCOUNT)
        db.execute("SELECT FROM vora_aip.staff_setup_codes FOR UPDATE")

        assert set_up(client, "wrong") == 401
        assert set_up(client, username="unknown") == 401


def test_a_sign_in_with_the_old_password_during_a_set_up_is_refused(
    client: TestClient,
    db: psycopg.Connection,
    app_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = PasswordChecker.matches

    with browser(app_settings) as other:

        async def matches(self: PasswordChecker, stored: str | None, typed: str) -> bool:
            result = await original(self, stored, typed)
            assert set_up(other) == 204
            return result

        monkeypatch.setattr(PasswordChecker, "matches", matches)

        assert sign_in(client, OLD) == 401

    assert open_sessions(db) == 0


def test_a_refused_password_uses_no_attempt_and_leaves_the_code(
    client: TestClient, db: psycopg.Connection
) -> None:
    assert set_up(client, password="short") == 422  # noqa: S106
    assert set_up(client, password="Invented User 2026") == 422  # noqa: S106

    assert code_is_open(db)
    assert (attempts(db), setup_events(db)) == ({}, [])


@pytest.mark.parametrize("username", ["invented.user", "unknown"])
def test_the_limit_holds_for_requests_at_the_same_time_on_two_copies(
    db: psycopg.Connection, app_settings: Settings, username: str
) -> None:
    with ExitStack() as stack:
        clients = [
            stack.enter_context(browser(app_settings, address))
            for address in ("192.0.2.1", "192.0.2.2")
        ]
        with ThreadPoolExecutor(6) as threads:
            statuses = list(
                threads.map(
                    lambda number: set_up(clients[number % 2], "wrong", username=username),
                    range(16),
                )
            )

        assert sorted(statuses) == [401] * 10 + [429] * 6
        # The right code does not help either.
        assert set_up(clients[0], username=username) == 429

    assert attempts(db) == {"setup_network_address": 10, "setup_user_name": 10}
    assert len(setup_events(db)) == 10


def test_one_address_is_limited_over_many_user_names(
    client: TestClient, db: psycopg.Connection, app_settings: Settings
) -> None:
    set_up(client, username="unknown-1")
    db.execute(
        "UPDATE vora_aip.sign_in_attempts SET attempts = 99 WHERE kind = 'setup_network_address'"
    )

    assert set_up(client, username="unknown-2") == 401
    assert set_up(client) == 429
    with browser(app_settings, "192.0.2.2") as elsewhere:
        assert set_up(elsewhere) == 204


def test_the_count_starts_again_after_the_window(
    client: TestClient, db: psycopg.Connection
) -> None:
    set_up(client, "wrong")
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100, window_ends_at = now()")

    assert set_up(client, "wrong") == 401
    assert attempts(db) == {"setup_network_address": 1, "setup_user_name": 1}


def test_sign_in_and_set_up_are_counted_apart(client: TestClient, db: psycopg.Connection) -> None:
    sign_in(client, NEW)
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100")
    assert sign_in(client, OLD) == 429
    assert set_up(client) == 204

    db.execute("DELETE FROM vora_aip.sign_in_attempts")
    set_up(client, "wrong")
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100")
    assert set_up(client, "wrong") == 429
    assert sign_in(client, NEW) == 204


def test_an_attempt_is_given_back_when_the_service_is_too_busy(
    client: TestClient, db: psycopg.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def too_busy(*_: object) -> str:
        raise TooBusyError

    monkeypatch.setattr(PasswordChecker, "hash", too_busy)

    assert set_up(client) == 503
    assert attempts(db) == {"setup_network_address": 0, "setup_user_name": 0}
    assert code_is_open(db)


def test_nothing_changes_when_the_event_cannot_be_written(
    client: TestClient,
    db: psycopg.Connection,
    app_settings: Settings,
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(app_settings)
    before = password_hash(db)
    db.execute("REVOKE INSERT ON vora_aip.audit_events FROM vora_aip_web")

    assert set_up(client) == 500

    output = capsys.readouterr().out
    assert "InsufficientPrivilege" in output
    assert "in add_staff_event" in output
    assert password_hash(db) == before
    assert code_is_open(db)
    assert open_sessions(db) == 1
    # It was counted before, and only a success gives it back.
    assert attempts(db) == {"setup_network_address": 1, "setup_user_name": 1}


def test_a_lost_answer_to_the_commit_is_reported_as_unknown(
    client: TestClient, db: psycopg.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    @asynccontextmanager
    async def lose_the_answer(
        pool: AsyncConnectionPool, institution_id: int
    ) -> AsyncIterator[psycopg.AsyncConnection]:
        async with institution_transaction(pool, institution_id) as connection:
            yield connection
        raise psycopg.OperationalError

    monkeypatch.setattr("vora_aip.identity.password_setup.institution_transaction", lose_the_answer)

    response = client.post(
        SETUP,
        json={"username": "invented.user", "setup_code": CODE, "new_password": NEW},
        headers={"Origin": ORIGIN},
    )

    assert (response.status_code, response.json()["code"]) == (500, "outcome_unknown")
    assert not code_is_open(db)


def test_the_logs_and_the_tables_hold_nothing_private(
    db: psycopg.Connection, app_settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    configure_logging(app_settings.model_copy(update={"log_level": "DEBUG"}))
    with browser(app_settings) as client:
        set_up(client, "wrong")
        set_up(client)
        stored = str(password_hash(db))
        db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100")
        assert set_up(client) == 429
        db.execute("DELETE FROM vora_aip.sign_in_attempts")
        db.execute("REVOKE SELECT ON vora_aip.staff FROM vora_aip_web")
        assert set_up(client) == 500

    output = capsys.readouterr().out
    assert "attempt_limit_reached" in output
    assert "request_failed" in output
    events = str(db.execute("SELECT e::text FROM vora_aip.audit_events AS e").fetchall())
    codes = str(db.execute("SELECT c::text FROM vora_aip.staff_setup_codes AS c").fetchall())
    digest = hashlib.sha256(CODE.encode()).digest()
    assert digest.hex() in codes
    assert stored.startswith("$argon2id$")
    for private in (NEW, CODE, "invented.user", "192.0.2.1"):
        assert private not in output + events + codes
    for private in (stored, "argon2id", digest.hex(), str(digest)[2:-1]):
        assert private not in output + events
