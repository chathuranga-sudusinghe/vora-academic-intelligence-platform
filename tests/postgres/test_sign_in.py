"""Tests for sign-in and sign-out through the routes, with the real login of the service.

Every account and password is invented.
"""

import threading
import time
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import ExitStack

import psycopg
import pytest
from fastapi.testclient import TestClient

from vora_aip.config import Settings
from vora_aip.identity.passwords import PasswordChecker, TooBusyError, hash_password
from vora_aip.identity.sessions import end_session
from vora_aip.log_setup import configure_logging
from vora_aip.web.app import create_app
from vora_aip.web.auth import SESSION_COOKIE

ORIGIN = "https://invented.example"
PASSWORD = "invented password of a test"  # noqa: S105  # not a real secret
OTHER = "another invented password"
SIGN_IN = "/api/v1/auth/sign-in"
SESSION = "/api/v1/auth/session"
SIGN_OUT = "/api/v1/auth/sign-out"


def choose(connection: psycopg.Connection, institution_id: int) -> None:
    """Set the institution for the rest of the connection."""
    connection.execute(
        "SELECT set_config('vora_aip.institution_id', %s, false)", (str(institution_id),)
    )


@pytest.fixture
def db(owner: psycopg.Connection, institutions: tuple[int, int]) -> psycopg.Connection:
    """Return a connection that sees institution 1, whose account has a password now.

    The account of institution 2 has the same user name and another password.
    """
    for institution_id, password in ((2, OTHER), (1, PASSWORD)):
        choose(owner, institution_id)
        owner.execute("DELETE FROM vora_aip.sign_in_attempts")
        owner.execute("UPDATE vora_aip.staff SET password_hash = %s", (hash_password(password),))
    return owner


@pytest.fixture
def app_settings(settings: Settings) -> Settings:
    """Return the settings of a service for institution 1."""
    return settings.model_copy(
        update={"institution_identifier": "invented-1", "trusted_origin": ORIGIN}
    )


@pytest.fixture
def client(db: psycopg.Connection, app_settings: Settings) -> Iterator[TestClient]:
    """Return a browser without a session."""
    with browser(app_settings) as opened:
        yield opened


def browser(settings: Settings, address: str = "192.0.2.1") -> TestClient:
    """Return a browser for a copy of the service of its own."""
    return TestClient(create_app(settings), base_url=ORIGIN, client=(address, 50000))


def sign_in(client: TestClient, username: str = "invented.user", password: str = PASSWORD) -> int:
    """Try to sign in, and return the status."""
    response = client.post(
        SIGN_IN, json={"username": username, "password": password}, headers={"Origin": ORIGIN}
    )
    return response.status_code


def events(db: psycopg.Connection) -> list[tuple[str, str, str | None, bool, bool]]:
    """Return each event: name, outcome, reason, and if it has an actor and a record."""
    return db.execute(
        "SELECT event, outcome, reason, actor_staff_id IS NOT NULL, record_key IS NOT NULL"
        " FROM vora_aip.audit_events ORDER BY audit_event_id"
    ).fetchall()


def attempts(db: psycopg.Connection) -> dict[str, int]:
    """Return the counted attempts of each kind."""
    return dict(
        db.execute(
            "SELECT kind, sum(attempts)::integer FROM vora_aip.sign_in_attempts GROUP BY kind"
        ).fetchall()
    )


def open_sessions(db: psycopg.Connection) -> int:
    """Count the sessions made by a sign-in. The one of the set-up is left out."""
    row = db.execute(
        "SELECT count(*) FROM vora_aip.staff_sessions"
        " WHERE ended_at IS NULL AND session_hash <> sha256('invented-session-1')"
    ).fetchone()
    assert row is not None
    count: int = row[0]
    return count


def test_sign_in_session_and_sign_out(client: TestClient, db: psycopg.Connection) -> None:
    assert sign_in(client, " Invented.User ") == 204
    session = client.get(SESSION)
    cookie = client.cookies[SESSION_COOKIE]

    assert session.status_code == 200
    assert session.json()["full_name"] == "Invented User"
    assert session.json()["role"] == "staff"
    assert open_sessions(db) == 1
    assert attempts(db) == {"network_address": 0, "user_name": 0}

    ended = client.post(SIGN_OUT, headers={"X-CSRF-Token": session.json()["csrf_token"]})

    assert ended.status_code == 204
    assert SESSION_COOKIE not in client.cookies
    assert open_sessions(db) == 0
    client.cookies.set(SESSION_COOKIE, cookie)
    assert client.get(SESSION).status_code == 401
    assert events(db) == [
        ("sign_in", "succeeded", None, True, True),
        ("sign_out", "succeeded", None, True, True),
    ]


def test_the_event_has_the_id_of_the_request(client: TestClient, db: psycopg.Connection) -> None:
    response = client.post(
        SIGN_IN, json={"username": "unknown", "password": PASSWORD}, headers={"Origin": ORIGIN}
    )

    saved = db.execute("SELECT request_id::text FROM vora_aip.audit_events").fetchall()
    assert saved == [(response.headers["X-Request-ID"],)]


def test_the_institution_decides_which_account_signs_in(
    db: psycopg.Connection, app_settings: Settings
) -> None:
    second = app_settings.model_copy(update={"institution_identifier": "invented-2"})
    with browser(app_settings) as first_client, browser(second) as second_client:
        assert sign_in(first_client, password=OTHER) == 401
        assert sign_in(second_client, password=PASSWORD) == 401
        assert sign_in(second_client, password=OTHER) == 204

    # Each institution counts for itself.
    assert attempts(db) == {"network_address": 1, "user_name": 1}


@pytest.mark.parametrize(
    ("change", "username", "password", "reason"),
    [
        (None, "unknown", PASSWORD, "unknown_account"),
        (None, "invented.user", OTHER, "wrong_password"),
        (
            "UPDATE vora_aip.staff SET password_hash = NULL",
            "invented.user",
            PASSWORD,
            "no_password",
        ),
        (
            "UPDATE vora_aip.staff SET is_active = false",
            "invented.user",
            PASSWORD,
            "inactive_account",
        ),
        (
            "UPDATE vora_aip.institutions SET is_active = false",
            "invented.user",
            PASSWORD,
            None,  # an inactive institution is like an unknown one, so nothing is counted
        ),
    ],
)
def test_every_refusal_looks_the_same(
    client: TestClient,
    db: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
    change: str | None,
    username: str,
    password: str,
    reason: str | None,
) -> None:
    if change is not None:
        db.execute(change.encode())
    checks: list[str | None] = []
    original = PasswordChecker.matches

    async def matches(self: PasswordChecker, stored: str | None, typed: str) -> bool:
        checks.append(stored)
        return await original(self, stored, typed)

    monkeypatch.setattr(PasswordChecker, "matches", matches)

    response = client.post(
        SIGN_IN, json={"username": username, "password": password}, headers={"Origin": ORIGIN}
    )

    body = response.json()
    assert body.pop("request_id")
    assert (response.status_code, body) == (
        401,
        {
            "type": "about:blank",
            "title": "Unauthorized",
            "status": 401,
            "detail": "The user name or the password is not right.",
            "code": "sign_in_failed",
        },
    )
    assert len(checks) == 1
    assert "Set-Cookie" not in response.headers
    assert open_sessions(db) == 0
    if reason is None:
        assert (events(db), attempts(db)) == ([], {})
    else:
        known = reason != "unknown_account"
        assert events(db) == [("sign_in", "refused", reason, False, known)]
        assert attempts(db) == {"network_address": 1, "user_name": 1}


@pytest.mark.parametrize(
    "change",
    [
        "UPDATE vora_aip.staff SET password_hash = NULL",
        "UPDATE vora_aip.staff SET password_hash = 'invented other text'",
        "UPDATE vora_aip.staff SET is_active = false",
        "UPDATE vora_aip.institutions SET is_active = false",
    ],
)
def test_a_change_during_the_password_check_is_noticed(
    client: TestClient, db: psycopg.Connection, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    original = PasswordChecker.matches

    async def matches(self: PasswordChecker, stored: str | None, typed: str) -> bool:
        result = await original(self, stored, typed)
        db.execute(change.encode())
        return result

    monkeypatch.setattr(PasswordChecker, "matches", matches)

    assert sign_in(client) == 401
    assert open_sessions(db) == 0
    assert events(db) == [("sign_in", "refused", "account_changed", False, True)]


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
                threads.map(lambda number: sign_in(clients[number % 2], username, OTHER), range(16))
            )

        assert sorted(statuses) == [401] * 10 + [429] * 6
        # The right password does not help either, and the answer does not say so.
        response = clients[0].post(
            SIGN_IN, json={"username": username, "password": PASSWORD}, headers={"Origin": ORIGIN}
        )

    assert response.status_code == 429
    assert 0 < int(response.headers["Retry-After"]) <= 15 * 60
    assert attempts(db) == {"network_address": 10, "user_name": 10}
    assert len(events(db)) == 10


def test_one_address_is_limited_over_many_user_names(
    client: TestClient, db: psycopg.Connection, app_settings: Settings
) -> None:
    sign_in(client, "unknown-1", OTHER)
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100 WHERE kind = 'network_address'")

    assert sign_in(client) == 429
    with browser(app_settings, "192.0.2.2") as elsewhere:
        assert sign_in(elsewhere) == 204


def test_open_sessions_continue_at_the_limit(client: TestClient, db: psycopg.Connection) -> None:
    sign_in(client)
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100")

    assert sign_in(client) == 429
    assert client.get(SESSION).status_code == 200


def test_the_count_starts_again_after_the_window(
    client: TestClient, db: psycopg.Connection
) -> None:
    sign_in(client, password=OTHER)
    sign_in(client, "unknown", OTHER)
    db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100, window_ends_at = now()")

    assert sign_in(client, password=OTHER) == 401
    # The old row of the other user name is gone.
    assert attempts(db) == {"network_address": 1, "user_name": 1}


def test_a_success_gives_back_its_own_attempt_only(
    client: TestClient, db: psycopg.Connection
) -> None:
    sign_in(client, password=OTHER)
    sign_in(client, password=OTHER)

    assert sign_in(client) == 204
    assert attempts(db) == {"network_address": 2, "user_name": 2}


def test_the_table_holds_no_user_name_and_no_address(
    client: TestClient, db: psycopg.Connection
) -> None:
    sign_in(client, password=OTHER)

    rows = db.execute("SELECT a::text FROM vora_aip.sign_in_attempts AS a").fetchall()
    assert len(rows) == 2
    for private in ("invented.user", "192.0.2.1"):
        assert private not in str(rows)
        assert private.encode().hex() not in str(rows)


def test_a_new_sign_in_ends_the_session_of_the_browser(
    client: TestClient, db: psycopg.Connection
) -> None:
    sign_in(client)
    first = client.cookies[SESSION_COOKIE]
    sign_in(client)

    assert client.cookies[SESSION_COOKIE] != first
    assert client.get(SESSION).status_code == 200
    assert open_sessions(db) == 1
    assert [event[0] for event in events(db)] == ["sign_in", "sign_out", "sign_in"]
    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE, first)
    assert client.get(SESSION).status_code == 401


def add_second_account(db: psycopg.Connection) -> None:
    """Add an account to institution 1, with the same invented password."""
    db.execute(
        "INSERT INTO vora_aip.staff (institution_id, username, password_hash, full_name, role)"
        " SELECT institution_id, 'second.user', password_hash, 'Second User', role"
        " FROM vora_aip.staff WHERE username = 'invented.user'"
    )


def people(db: psycopg.Connection) -> list[tuple[str, str, str]]:
    """Return each event with the user names of its actor and its account."""
    return db.execute(
        "SELECT e.event, actor.username, account.username FROM vora_aip.audit_events AS e"
        " JOIN vora_aip.staff AS actor ON actor.staff_id = e.actor_staff_id"
        " JOIN vora_aip.staff AS account ON account.staff_id = e.record_key"
        " ORDER BY e.audit_event_id"
    ).fetchall()


def test_the_person_who_replaces_a_session_is_the_actor(
    client: TestClient, db: psycopg.Connection
) -> None:
    add_second_account(db)
    sign_in(client)
    sign_in(client, "second.user")

    assert client.get(SESSION).json()["full_name"] == "Second User"
    assert people(db) == [
        ("sign_in", "invented.user", "invented.user"),
        ("sign_out", "second.user", "invented.user"),
        ("sign_in", "second.user", "second.user"),
    ]


def test_two_people_can_switch_accounts_at_the_same_time(
    db: psycopg.Connection, app_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_second_account(db)
    both_hold_their_account = threading.Barrier(2, timeout=10)

    async def wait_then_end(connection: psycopg.AsyncConnection, session_id: str) -> bool:
        both_hold_their_account.wait()
        return await end_session(connection, session_id)

    with browser(app_settings) as first, browser(app_settings) as second:
        assert sign_in(first) == 204
        assert sign_in(second, "second.user") == 204
        monkeypatch.setattr("vora_aip.identity.sign_in.end_session", wait_then_end)
        with ThreadPoolExecutor(2) as threads:
            switches = [
                threads.submit(sign_in, first, "second.user"),
                threads.submit(sign_in, second, "invented.user"),
            ]
            assert [switch.result() for switch in switches] == [204, 204]

    assert open_sessions(db) == 2


def test_a_sign_out_during_a_replacement_finds_the_session_ended(
    db: psycopg.Connection, app_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    with (
        browser(app_settings) as first,
        browser(app_settings) as second,
        ThreadPoolExecutor(1) as threads,
    ):
        sign_in(first)
        token = first.get(SESSION).json()["csrf_token"]
        second.cookies.set(SESSION_COOKIE, first.cookies[SESSION_COOKIE])
        started: list[Future[int]] = []

        def sign_out() -> int:
            return second.post(SIGN_OUT, headers={"X-CSRF-Token": token}).status_code

        async def end_while_the_other_waits(
            connection: psycopg.AsyncConnection, session_id: str
        ) -> bool:
            result = await end_session(connection, session_id)
            started.append(threads.submit(sign_out))
            deadline = time.monotonic() + 10
            # The sign-out has found the session, and waits for the lock on the account.
            while db.execute("SELECT count(*) FROM pg_locks WHERE NOT granted").fetchone() == (0,):
                assert time.monotonic() < deadline
                time.sleep(0.01)
            return result

        monkeypatch.setattr("vora_aip.identity.sign_in.end_session", end_while_the_other_waits)

        assert sign_in(first) == 204
        assert started[0].result() == 401

    assert [event[0] for event in events(db)] == ["sign_in", "sign_out", "sign_in"]
    assert open_sessions(db) == 1


def test_an_attempt_is_given_back_when_no_password_was_judged(
    client: TestClient, db: psycopg.Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def too_busy(*_: object) -> bool:
        raise TooBusyError

    monkeypatch.setattr(PasswordChecker, "matches", too_busy)

    assert sign_in(client) == 503
    assert attempts(db) == {"network_address": 0, "user_name": 0}
    assert events(db) == []


def test_a_failed_sign_in_keeps_the_session_of_the_browser(client: TestClient) -> None:
    sign_in(client)

    assert sign_in(client, password=OTHER) == 401
    assert client.get(SESSION).status_code == 200


@pytest.mark.parametrize(
    "change",
    [
        "UPDATE vora_aip.staff SET is_active = false",
        "UPDATE vora_aip.institutions SET is_active = false",
        "UPDATE vora_aip.staff_sessions SET signed_in_at = now() - interval '40 minutes',"
        " last_seen_at = now() - interval '31 minutes'",
        "UPDATE vora_aip.staff_sessions SET signed_in_at = signed_in_at - interval '8 hours'",
    ],
)
def test_a_session_that_is_over_is_refused(
    client: TestClient, db: psycopg.Connection, change: str
) -> None:
    sign_in(client)
    token = client.get(SESSION).json()["csrf_token"]
    with db.transaction():
        db.execute("ALTER TABLE vora_aip.staff_sessions DISABLE TRIGGER protect")
        db.execute(change.encode())
        db.execute("ALTER TABLE vora_aip.staff_sessions ENABLE TRIGGER protect")

    for response in (
        client.get(SESSION),
        client.post(SIGN_OUT, headers={"X-CSRF-Token": token}),
    ):
        assert response.status_code == 401
        assert response.json()["code"] == "session_ended"
        assert response.headers["WWW-Authenticate"] == "Session"


def test_each_use_extends_the_session(client: TestClient, db: psycopg.Connection) -> None:
    sign_in(client)
    query = "SELECT max(last_seen_at) FROM vora_aip.staff_sessions"
    before = db.execute(query).fetchone()
    client.get(SESSION)
    after = db.execute(query).fetchone()

    assert before is not None
    assert after is not None
    assert after[0] > before[0]


def test_nothing_changes_when_the_event_cannot_be_written(
    client: TestClient,
    db: psycopg.Connection,
    app_settings: Settings,
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(app_settings)
    sign_in(client)
    db.execute("REVOKE INSERT ON vora_aip.audit_events FROM vora_aip_web")

    response = client.post(
        SIGN_IN,
        json={"username": "invented.user", "password": PASSWORD},
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 500
    assert response.json()["code"] == "unexpected_error"
    assert "audit_events" not in response.text
    assert "Set-Cookie" not in response.headers
    # The event is what failed, and the earlier session, which had ended by then, is open again.
    output = capsys.readouterr().out
    assert "InsufficientPrivilege" in output
    assert "in add_staff_event" in output
    assert open_sessions(db) == 1
    assert client.get(SESSION).status_code == 200


def test_the_logs_hold_nothing_private(
    db: psycopg.Connection, app_settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    configure_logging(app_settings.model_copy(update={"log_level": "DEBUG"}))
    with browser(app_settings) as client:
        sign_in(client)
        cookie = client.cookies[SESSION_COOKIE]
        token = client.get(SESSION).json()["csrf_token"]
        sign_in(client, password=OTHER)
        db.execute("UPDATE vora_aip.sign_in_attempts SET attempts = 100")
        sign_in(client)
        db.execute("REVOKE SELECT ON vora_aip.staff FROM vora_aip_web")
        assert client.get(SESSION).status_code == 500

    output = capsys.readouterr().out
    assert "sign_in_limit_reached" in output
    assert "request_failed" in output
    for private in (PASSWORD, OTHER, "invented.user", "192.0.2.1", cookie, token, "argon2id"):
        assert private not in output
