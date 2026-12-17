"""Tests for the application settings. Every value is invented."""

import logging
import os
import traceback

import pytest
from pydantic import ValidationError

from vora_aip.config import Settings, SettingsError, load_settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove any VORA_AIP_ variable of the machine that runs the tests."""
    for name in list(os.environ):
        if name.upper().startswith("VORA_AIP_"):
            monkeypatch.delenv(name)


def test_reads_settings_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", "DEBUG")

    settings = load_settings()

    assert settings.environment == "local"
    assert settings.log_level == "DEBUG"


@pytest.mark.parametrize("value", ["local", "test", "production"])
def test_every_environment_is_accepted(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", value)

    assert load_settings().environment == value


@pytest.mark.parametrize("value", ["DEBUG", "INFO", "WARNING", "ERROR"])
def test_every_log_level_is_accepted(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", value)

    assert load_settings().log_level == value


def test_log_level_defaults_to_info(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "test")

    assert load_settings().log_level == "INFO"


def test_environment_is_required() -> None:
    with pytest.raises(SettingsError, match="VORA_AIP_ENVIRONMENT"):
        load_settings()


def test_settings_of_other_vora_projects_are_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_ENVIRONMENT", "local")

    with pytest.raises(SettingsError, match="VORA_AIP_ENVIRONMENT"):
        load_settings()


@pytest.mark.parametrize("name", ["VORA_AIP_ENVIRONMENT", "VORA_AIP_LOG_LEVEL"])
@pytest.mark.parametrize("value", ["", "invented-secret-value"])
def test_invalid_value_is_refused(monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv(name, value)

    with pytest.raises(SettingsError, match=name):
        load_settings()


def test_error_never_contains_the_submitted_value(monkeypatch: pytest.MonkeyPatch) -> None:
    submitted = "invented-secret-value"
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", submitted)

    with pytest.raises(SettingsError) as caught:
        load_settings()

    assert submitted not in "".join(traceback.format_exception(caught.value))
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None


@pytest.mark.parametrize("name", ["VORA_AIP_ENVIRONMENT", "VORA_AIP_LOG_LEVEL"])
def test_debug_logs_never_contain_the_submitted_value(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, name: str
) -> None:
    submitted = "invented-secret-value"
    monkeypatch.setenv("PYDANTIC_SETTINGS_DEBUG", "1")
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv(name, submitted)
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="pydantic_settings")

    with pytest.raises(SettingsError) as caught:
        load_settings()

    assert submitted not in caplog.text
    assert submitted not in str(caught.value)


def test_settings_cannot_be_changed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    settings = load_settings()

    with pytest.raises(ValidationError) as caught:
        settings.log_level = "ERROR"  # type: ignore[misc]  # the refusal is what is tested

    assert [problem["type"] for problem in caught.value.errors()] == ["frozen_instance"]


def test_unknown_setting_is_refused() -> None:
    with pytest.raises(ValidationError) as caught:
        Settings.model_validate({"environment": "local", "unknown": "value"})

    assert [problem["type"] for problem in caught.value.errors()] == ["extra_forbidden"]
