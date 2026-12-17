"""Tests for the FastAPI application. They call it in the same process, without a network."""

import json
import os

import pytest
from fastapi.telemetry import TelemetryConfig
from fastapi.testclient import TestClient

from vora_aip.config import Settings, SettingsError
from vora_aip.web.app import create_app, create_app_from_environment

SCHEMA_PATHS = ["/openapi.json", "/docs", "/redoc"]


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove any VORA_AIP_ variable of the machine that runs the tests."""
    for name in list(os.environ):
        if name.upper().startswith("VORA_AIP_"):
            monkeypatch.delenv(name)


def client_for(environment: str) -> TestClient:
    """Return a test client for an application in the given environment."""
    return TestClient(create_app(Settings.model_validate({"environment": environment})))


@pytest.mark.parametrize("environment", ["local", "test", "production"])
def test_health_says_only_that_the_process_runs(environment: str) -> None:
    response = client_for(environment).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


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
