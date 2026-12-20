"""Tests for the FastAPI application. They call it in the same process, without a network."""

import asyncio
import json
import os
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Self

import psycopg
import pytest
from fastapi.telemetry import TelemetryConfig
from fastapi.testclient import TestClient

from vora_aip.config import Settings, SettingsError
from vora_aip.web.app import create_app, create_app_from_environment

SCHEMA_PATHS = ["/openapi.json", "/docs", "/redoc"]

DATABASE = {
    "database_host": "database.invalid",
    "database_name": "invented_name",
    "database_user": "invented_user",
    "database_password": "invented-password",
    "institution_identifier": "invented-institution",
    "trusted_origin": "https://invented.example",
}


class StubPool:
    """Takes the place of the connection pool, so that no test opens a connection."""

    def __init__(self) -> None:
        self.failure: Exception | None = None
        self.delay = 0.0
        self.cancel_delay = 0.0
        self.opened = 0
        self.closed = 0

    async def __aenter__(self) -> Self:
        self.opened += 1
        return self

    async def __aexit__(self, *_: object) -> None:
        self.closed += 1

    @asynccontextmanager
    async def connection(self) -> AsyncIterator[Self]:
        try:
            await asyncio.sleep(self.delay)
        except asyncio.CancelledError:
            await asyncio.sleep(self.cancel_delay)
            raise
        if self.failure is not None:
            raise self.failure
        yield self

    async def execute(self, _: str) -> None:
        """Answer every query."""


@pytest.fixture(autouse=True)
def stub_pool(monkeypatch: pytest.MonkeyPatch) -> StubPool:
    """Give every application of these tests the same stub."""
    pool = StubPool()
    monkeypatch.setattr("vora_aip.web.app.create_pool", lambda _: pool)
    return pool


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove any VORA_AIP_ variable of the machine, then set invented database values."""
    for name in list(os.environ):
        if name.upper().startswith("VORA_AIP_"):
            monkeypatch.delenv(name)
    for name, value in DATABASE.items():
        monkeypatch.setenv(f"VORA_AIP_{name.upper()}", value)


def client_for(environment: str) -> TestClient:
    """Return a test client for an application in the given environment."""
    return TestClient(create_app(Settings.model_validate({"environment": environment, **DATABASE})))


@pytest.mark.parametrize("environment", ["local", "test", "production"])
def test_health_says_only_that_the_process_runs(environment: str) -> None:
    response = client_for(environment).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_the_pool_opens_and_closes_with_the_service(stub_pool: StubPool) -> None:
    client = client_for("local")
    assert stub_pool.opened == 0

    with client:
        assert (stub_pool.opened, stub_pool.closed) == (1, 0)

    assert (stub_pool.opened, stub_pool.closed) == (1, 1)


def test_ready_when_the_database_answers() -> None:
    with client_for("local") as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_not_ready_when_the_database_fails(
    stub_pool: StubPool, capsys: pytest.CaptureFixture[str]
) -> None:
    stub_pool.failure = psycopg.OperationalError("invented-private-detail")

    with client_for("local") as client:
        response = client.get("/ready")
        health = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    output = capsys.readouterr().out
    assert "database_unreachable" in output
    assert "invented-private-detail" not in output
    assert health.status_code == 200


def test_not_ready_when_the_database_is_too_slow(
    stub_pool: StubPool, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub_pool.delay = 60
    # A connection that stopped answering also takes long to cancel. The answer must not wait.
    stub_pool.cancel_delay = 60
    monkeypatch.setattr("vora_aip.db.pool.READY_TIMEOUT_SECONDS", 0.01)

    with client_for("local") as client:
        start = time.monotonic()
        response = client.get("/ready")
        duration = time.monotonic() - start

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert duration < 5


@pytest.mark.parametrize("path", SCHEMA_PATHS)
def test_schema_and_documentation_are_not_served_in_production(path: str) -> None:
    assert client_for("production").get(path).status_code == 404


@pytest.mark.parametrize("path", SCHEMA_PATHS)
def test_schema_and_documentation_are_served_locally(path: str) -> None:
    assert client_for("local").get(path).status_code == 200


def test_the_server_gets_an_application_with_valid_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "production")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", "INFO")

    client = TestClient(create_app_from_environment())

    assert client.get("/health").status_code == 200
    assert client.get("/openapi.json").status_code == 404


def test_the_start_is_logged_with_environment_and_level(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "test")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", "DEBUG")

    create_app_from_environment()

    [line] = capsys.readouterr().out.splitlines()
    item = json.loads(line)
    assert item.pop("timestamp")
    assert item == {
        "event": "service_starting",
        "environment": "test",
        "log_level": "DEBUG",
        "level": "info",
        "logger": "vora_aip.web.app",
    }


@pytest.mark.parametrize("log_level", ["WARNING", "ERROR"])
def test_the_start_is_not_logged_above_info(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], log_level: str
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "test")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", log_level)

    create_app_from_environment()

    assert capsys.readouterr().out == ""


def test_the_server_gets_no_application_without_settings() -> None:
    with pytest.raises(SettingsError, match="VORA_AIP_ENVIRONMENT"):
        create_app_from_environment()


def test_the_server_gets_no_application_with_invalid_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "invented-value")

    with pytest.raises(SettingsError, match="VORA_AIP_ENVIRONMENT"):
        create_app_from_environment()


def test_telemetry_stays_off_whatever_the_environment_says(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("FASTAPI_OTEL_AUTO_CONFIGURE", "true")
    # FastAPI calls this function at start-up to set up an export. The replacement only records
    # the configuration it receives, so nothing can be sent.
    received: list[TelemetryConfig] = []
    monkeypatch.setattr("fastapi.telemetry._runtime._configure_from_environment", received.append)

    with client_for("local") as client:
        assert client.get("/health").status_code == 200

    assert len(received) == 1
    for setting in ("tracing", "metrics", "logs", "operation_spans", "auto_configure"):
        assert received[0][setting] is False, setting
