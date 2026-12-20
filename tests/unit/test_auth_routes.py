"""Tests for the routes under /auth and the error format. The work behind them is replaced.

They need no database. Every name, password and session ID is invented.
"""

import json
import re
from collections.abc import Iterator
from contextlib import nullcontext
from pathlib import Path
from typing import Any
from uuid import UUID

import psycopg
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from psycopg_pool import PoolTimeout

from vora_aip.config import Settings
from vora_aip.identity.attempts import TooManyAttemptsError
from vora_aip.identity.password_rules import PasswordRuleError
from vora_aip.identity.password_setup import OutcomeUnknownError, SetupRefusedError
from vora_aip.identity.passwords import TooBusyError
from vora_aip.identity.sessions import SessionEndedError, SignedInStaff, csrf_token
from vora_aip.identity.sign_in import SignInRefusedError
from vora_aip.log_setup import configure_logging
from vora_aip.web.app import create_app
from vora_aip.web.auth import SESSION_COOKIE
from vora_aip.web.middleware import MAX_BODY_BYTES

ORIGIN = "https://invented.example"
SESSION_ID = "invented-session-id"
PASSWORD = "invented-password"  # noqa: S105  # not a real secret
CREDENTIALS = {"username": "invented.user", "password": PASSWORD}
SETUP = {
    "username": "invented.user",
    "setup_code": "invented-setup-code",
    "new_password": "invented new password",
}
SYSTEM_DESIGN = Path(__file__).parents[2] / "docs" / "system-design.md"


class Work:
    """Takes the place of the functions behind the routes, and records how they are called."""

    def __init__(self) -> None:
        self.failure: Exception | None = None
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def _answer(self, name: str, arguments: dict[str, Any]) -> None:
        self.calls.append((name, arguments))
        if self.failure is not None:
            raise self.failure

    async def sign_in(self, *_: object, **arguments: object) -> str:
        self._answer("sign_in", arguments)
        return SESSION_ID

    async def read_session(self, _: object, session_id: str) -> SignedInStaff:
        self._answer("read_session", {"session_id": session_id})
        return SignedInStaff(1, 2, "Invented User", "staff")

    async def sign_out(self, _: object, session_id: str, request_id: UUID) -> None:
        self._answer("sign_out", {"session_id": session_id, "request_id": request_id})

    async def set_up_password(self, *_: object, **arguments: object) -> None:
        self._answer("set_up_password", arguments)


@pytest.fixture
def work(monkeypatch: pytest.MonkeyPatch) -> Work:
    """Replace the work behind the routes."""
    replaced = Work()
    for name in ("sign_in", "read_session", "sign_out", "set_up_password"):
        monkeypatch.setattr(f"vora_aip.web.auth.{name}", getattr(replaced, name))
    return replaced


@pytest.fixture
def app(work: Work, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Return the application, without a database."""
    monkeypatch.setattr("vora_aip.web.app.create_pool", lambda _: nullcontext())
    settings = Settings.model_validate(
        {
            "environment": "test",
            "database_host": "database.invalid",
            "database_name": "invented_name",
            "database_user": "invented_user",
            "database_password": "invented-database-password",
            "institution_identifier": "invented-institution",
            "trusted_origin": ORIGIN,
        }
    )
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Return a browser without a session. The cookie needs HTTPS."""
    with TestClient(app, base_url=ORIGIN, client=("192.0.2.1", 50000)) as opened:
        yield opened


def test_sign_in_sets_a_protected_cookie_and_returns_no_body(
    client: TestClient, work: Work
) -> None:
    response = client.post("/api/v1/auth/sign-in", json=CREDENTIALS, headers={"Origin": ORIGIN})

    assert response.status_code == 204
    assert response.content == b""
    name_and_value, *attributes = response.headers["Set-Cookie"].split("; ")
    assert name_and_value == f"{SESSION_COOKIE}={SESSION_ID}"
    assert {item.lower() for item in attributes} == {"httponly", "path=/", "samesite=lax", "secure"}
    [(_, arguments)] = work.calls
    assert str(arguments.pop("request_id")) == response.headers["X-Request-ID"]
    assert arguments == {
        "institution_identifier": "invented-institution",
        **CREDENTIALS,
        "address": "192.0.2.1",
        "earlier_session_id": None,
    }


def test_a_forwarded_address_is_ignored(client: TestClient, work: Work) -> None:
    client.post(
        "/api/v1/auth/sign-in",
        json=CREDENTIALS,
        headers={"Origin": ORIGIN, "X-Forwarded-For": "192.0.2.99"},
    )

    assert work.calls[0][1]["address"] == "192.0.2.1"


@pytest.mark.parametrize(
    "origins", [[], ["null"], ["https://other.example"], [ORIGIN + ":444"], [ORIGIN, ORIGIN]]
)
def test_sign_in_from_another_origin_is_refused(
    client: TestClient, work: Work, origins: list[str]
) -> None:
    response = client.post(
        "/api/v1/auth/sign-in",
        json=CREDENTIALS,
        headers=[("Origin", origin) for origin in origins],
    )

    assert response.status_code == 403
    assert response.json()["code"] == "origin_refused"
    assert work.calls == []


def test_password_setup_passes_on_what_was_typed_and_signs_nobody_in(
    client: TestClient, work: Work
) -> None:
    response = client.post("/api/v1/auth/password-setup", json=SETUP, headers={"Origin": ORIGIN})

    assert response.status_code == 204
    assert response.content == b""
    assert response.headers["Cache-Control"] == "no-store"
    assert "Set-Cookie" not in response.headers
    [(name, arguments)] = work.calls
    assert name == "set_up_password"
    assert str(arguments.pop("request_id")) == response.headers["X-Request-ID"]
    assert arguments == {
        "institution_identifier": "invented-institution",
        **SETUP,
        "address": "192.0.2.1",
    }


@pytest.mark.parametrize("origin", [None, "null", "https://other.example"])
def test_password_setup_from_another_origin_is_refused(
    client: TestClient, work: Work, origin: str | None
) -> None:
    headers = {} if origin is None else {"Origin": origin}

    response = client.post("/api/v1/auth/password-setup", json=SETUP, headers=headers)

    assert response.status_code == 403
    assert response.json()["code"] == "origin_refused"
    assert work.calls == []


@pytest.mark.parametrize(
    ("failure", "status", "code"),
    [
        (SetupRefusedError(), 401, "setup_failed"),
        (PasswordRuleError("Invented rule."), 422, "invalid_fields"),
        (TooManyAttemptsError("setup_user_name", 90), 429, "too_many_requests"),
        (OutcomeUnknownError(), 500, "outcome_unknown"),
        (TooBusyError(), 503, "try_again"),
        (psycopg.OperationalError("invented-private-detail"), 503, "try_again"),
    ],
)
def test_every_failure_of_password_setup_uses_the_standard_format(
    app: FastAPI,
    client: TestClient,
    work: Work,
    capsys: pytest.CaptureFixture[str],
    failure: Exception,
    status: int,
    code: str,
) -> None:
    configure_logging(app.state.settings)
    work.failure = failure

    response = client.post("/api/v1/auth/password-setup", json=SETUP, headers={"Origin": ORIGIN})

    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.headers.get("WWW-Authenticate") == ("Session" if status == 401 else None)
    body = response.json()
    assert (response.status_code, body["status"], body["code"]) == (status, status, code)
    assert body.get("errors") == (
        [{"field": "new_password", "message": "Invented rule."}] if status == 422 else None
    )
    assert ("Nothing was saved." in body["detail"]) == (status == 503)
    output = capsys.readouterr().out
    assert ("service_unavailable" in output) == (status == 503)
    for private in ("invented-private-detail", *SETUP.values()):
        assert private not in output + response.text


@pytest.mark.parametrize("field", ["username", "setup_code", "new_password"])
@pytest.mark.parametrize("value", [None, "", 5, "invented\ud800"])
def test_a_bad_field_of_password_setup_is_refused_without_repeating_it(
    client: TestClient, work: Work, field: str, value: object
) -> None:
    response = client.post(
        "/api/v1/auth/password-setup",
        content=json.dumps({**SETUP, field: value}),
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert [error["field"] for error in response.json()["errors"]] == [field]
    assert "invented" not in response.text
    assert work.calls == []


def test_the_session_names_the_person_and_gives_the_csrf_token(client: TestClient) -> None:
    client.cookies.set(SESSION_COOKIE, SESSION_ID)

    response = client.get("/api/v1/auth/session")

    assert response.status_code == 200
    assert response.json() == {
        "full_name": "Invented User",
        "role": "staff",
        "csrf_token": csrf_token(SESSION_ID),
    }
    assert SESSION_ID not in response.text


def test_sign_out_removes_the_cookie(client: TestClient, work: Work) -> None:
    client.cookies.set(SESSION_COOKIE, SESSION_ID)

    response = client.post(
        "/api/v1/auth/sign-out", headers={"X-CSRF-Token": csrf_token(SESSION_ID)}
    )

    assert response.status_code == 204
    assert work.calls[0][1]["session_id"] == SESSION_ID
    cookie = response.headers["Set-Cookie"]
    assert cookie.startswith(f'{SESSION_COOKIE}="";')
    assert "Max-Age=0" in cookie
    # Without these two, a browser ignores a cookie with this name.
    assert "Secure" in cookie
    assert "Path=/" in cookie


@pytest.mark.parametrize("token", [None, "", "wrong", csrf_token("other-session"), "é"])
def test_sign_out_without_the_right_token_is_refused(
    client: TestClient, work: Work, token: str | None
) -> None:
    client.cookies.set(SESSION_COOKIE, SESSION_ID)
    headers = [] if token is None else [(b"X-CSRF-Token", token.encode())]

    response = client.post("/api/v1/auth/sign-out", headers=headers)

    assert response.status_code == 403
    assert response.json()["code"] == "csrf_failed"
    assert work.calls == []


@pytest.mark.parametrize(
    ("method", "path"), [("GET", "/api/v1/auth/session"), ("POST", "/api/v1/auth/sign-out")]
)
def test_a_missing_session_is_refused(
    client: TestClient, work: Work, method: str, path: str
) -> None:
    response = client.request(method, path)

    assert response.status_code == 401
    assert response.json()["code"] == "session_ended"
    assert work.calls == []


@pytest.mark.parametrize(
    ("failure", "status", "code"),
    [
        (SignInRefusedError(), 401, "sign_in_failed"),
        (SessionEndedError(), 401, "session_ended"),
        (TooManyAttemptsError("user_name", 90), 429, "too_many_requests"),
        (TooBusyError(), 503, "try_again"),
        (PoolTimeout("invented-private-detail"), 503, "try_again"),
        (psycopg.OperationalError("invented-private-detail"), 503, "try_again"),
        (psycopg.ProgrammingError("invented-private-detail"), 500, "unexpected_error"),
        (RuntimeError("invented-private-detail"), 500, "unexpected_error"),
    ],
)
def test_every_failure_uses_the_standard_format(
    app: FastAPI,
    client: TestClient,
    work: Work,
    capsys: pytest.CaptureFixture[str],
    failure: Exception,
    status: int,
    code: str,
) -> None:
    # Set up here, because the log keeps the output that exists at this moment.
    configure_logging(app.state.settings)
    work.failure = failure

    response = client.post("/api/v1/auth/sign-in", json=CREDENTIALS, headers={"Origin": ORIGIN})

    assert response.status_code == status
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers.get("WWW-Authenticate") == ("Session" if status == 401 else None)
    assert response.headers.get("Retry-After") == ("90" if status == 429 else None)
    assert "Set-Cookie" not in response.headers
    body = response.json()
    assert set(body) == {"type", "title", "status", "detail", "code", "request_id"}
    assert (body["status"], body["code"]) == (status, code)
    assert body["request_id"] == response.headers["X-Request-ID"]
    output = capsys.readouterr().out
    assert (body["request_id"] in output) == (status not in (401,))
    for private in ("invented-private-detail", "invented.user", PASSWORD, SESSION_ID):
        assert private not in output + response.text


@pytest.mark.parametrize(
    ("body", "status", "field"),
    [
        ('{"username": "invented.user", "password": ', 400, None),
        ("{}", 422, "username"),
        ('["invented-value"]', 422, "body"),
        ('{"username": "", "password": "invented-value"}', 422, "username"),
        ('{"username": 5, "password": "invented-value"}', 422, "username"),
        ('{"username": "invented-value", "password": ""}', 422, "password"),
        # Text that PostgreSQL or an encoder cannot take.
        ('{"username": "invented-value\\u0000", "password": "invented-value"}', 422, "username"),
        ('{"username": "invented-value\\ud800", "password": "invented-value"}', 422, "username"),
        ('{"username": "invented-value", "password": "invented-value\\ud800"}', 422, "password"),
    ],
)
def test_a_bad_request_is_refused_without_repeating_it(
    client: TestClient, work: Work, body: str, status: int, field: str | None
) -> None:
    response = client.post(
        "/api/v1/auth/sign-in",
        content=body,
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )

    assert response.status_code == status
    assert response.headers["Content-Type"] == "application/problem+json"
    assert "invented" not in response.text
    if field is not None:
        assert field in [error["field"] for error in response.json()["errors"]]
    assert work.calls == []


@pytest.mark.parametrize(
    ("method", "path", "status", "code"),
    [
        ("GET", "/api/v1/unknown", 404, "not_found"),
        ("GET", "/api/v1/auth/sign-in", 405, "method_not_allowed"),
    ],
)
def test_errors_of_the_framework_use_the_standard_format(
    client: TestClient, method: str, path: str, status: int, code: str
) -> None:
    response = client.request(method, path)

    assert response.status_code == status
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.json()["code"] == code


@pytest.mark.parametrize("announced", [True, False])
def test_a_request_that_is_too_large_is_refused(
    client: TestClient, work: Work, announced: bool
) -> None:
    body = b" " * (MAX_BODY_BYTES + 1)

    # Without a known length, the size shows only while the body arrives.
    response = client.post(
        "/api/v1/auth/sign-in",
        content=body if announced else iter([body[:-1], body[-1:]]),
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )

    assert ("Content-Length" in response.request.headers) == announced
    assert response.status_code == 413
    assert response.headers["Content-Type"] == "application/problem+json"
    assert response.json()["code"] == "request_too_large"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert work.calls == []


def test_a_request_at_the_size_limit_is_read(client: TestClient, work: Work) -> None:
    body = b'{"username": "invented.user", "password": "invented-password"}'

    response = client.post(
        "/api/v1/auth/sign-in",
        content=body.ljust(MAX_BODY_BYTES),
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )

    assert response.status_code == 204
    assert len(work.calls) == 1


def test_the_schema_describes_the_errors_as_they_are_sent(app: FastAPI) -> None:
    paths = app.openapi()["paths"]
    errors = {
        (method, path.removeprefix("/api/v1/auth/")): {
            status: list(response["content"])
            for status, response in operation["responses"].items()
            if int(status) >= 400
        }
        for path, operations in paths.items()
        if path.startswith("/api/v1/")
        for method, operation in operations.items()
    }

    assert {route: sorted(statuses) for route, statuses in errors.items()} == {
        ("post", "sign-in"): ["400", "401", "403", "413", "422", "429", "500", "503"],
        ("get", "session"): ["401", "500", "503"],
        ("post", "sign-out"): ["401", "403", "413", "500", "503"],
        ("post", "password-setup"): ["400", "401", "403", "413", "422", "429", "500", "503"],
    }
    media_types = {
        media_type
        for statuses in errors.values()
        for media_types_of_one in statuses.values()
        for media_type in media_types_of_one
    }
    assert media_types == {"application/problem+json"}


def test_an_id_sent_by_a_browser_is_ignored(client: TestClient) -> None:
    sent = "00000000-0000-4000-8000-000000000001"

    first = client.get("/health", headers={"X-Request-ID": sent}).headers["X-Request-ID"]
    second = client.get("/health").headers["X-Request-ID"]

    assert len({sent, str(UUID(first)), str(UUID(second))}) == 3


def test_the_routes_match_the_system_design(app: FastAPI) -> None:
    [line] = re.findall(
        r"^\*\*Built so far:\*\*.*$", SYSTEM_DESIGN.read_text(encoding="utf-8"), re.MULTILINE
    )
    designed = {(method, path) for method, path in re.findall(r"`([A-Z]+) (/\S+)`", line)}

    registered = {
        (method.upper(), path.removeprefix("/api/v1"))
        for path, operations in app.openapi()["paths"].items()
        if path.startswith("/api/v1/")
        for method in operations
    }

    assert registered == designed
