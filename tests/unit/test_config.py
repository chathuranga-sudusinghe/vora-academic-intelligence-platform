"""Tests for the application settings. Every value is invented."""

import logging
import os
import traceback
from pathlib import Path

import pytest
from pydantic import ValidationError

from vora_aip.config import (
    Settings,
    SettingsError,
    load_migration_settings,
    load_settings,
    load_superuser_settings,
)

DATABASE = {
    "database_host": "database.invalid",
    "database_name": "invented_name",
    "database_user": "invented_user",
    "database_password": "invented-password",
    "institution_identifier": "invented-institution",
    "trusted_origin": "https://invented.example",
}
REQUIRED_DATABASE_VARIABLES = [f"VORA_AIP_{name.upper()}" for name in DATABASE]


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove any VORA_AIP_ variable of the machine, then set invented database values."""
    for name in list(os.environ):
        if name.upper().startswith("VORA_AIP_"):
            monkeypatch.delenv(name)
    for name, value in DATABASE.items():
        monkeypatch.setenv(f"VORA_AIP_{name.upper()}", value)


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


@pytest.mark.parametrize("name", REQUIRED_DATABASE_VARIABLES)
def test_database_settings_are_required(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")

    monkeypatch.setenv(name, "")
    with pytest.raises(SettingsError, match=name):
        load_settings()

    monkeypatch.delenv(name)
    with pytest.raises(SettingsError, match=name):
        load_settings()


@pytest.mark.parametrize("value", ["", "Invented", "invented_name", "-invented", "a" * 64])
def test_a_bad_institution_identifier_is_refused(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv("VORA_AIP_INSTITUTION_IDENTIFIER", value)

    with pytest.raises(SettingsError, match="VORA_AIP_INSTITUTION_IDENTIFIER"):
        load_settings()


@pytest.mark.parametrize(
    ("environment", "value"),
    [
        ("local", ""),
        ("local", "null"),
        ("local", "*"),
        ("local", "invented.example"),
        ("local", "https://invented.example/"),
        ("local", "https://Invented.example"),
        ("production", "http://invented.example"),
        ("local", "https://invented.example:443"),
        ("local", "http://127.0.0.1:80"),
    ],
)
def test_a_bad_trusted_origin_is_refused(
    monkeypatch: pytest.MonkeyPatch, environment: str, value: str
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", environment)
    monkeypatch.setenv("VORA_AIP_TRUSTED_ORIGIN", value)

    with pytest.raises(SettingsError, match="VORA_AIP_TRUSTED_ORIGIN"):
        load_settings()


def test_a_local_origin_needs_no_https(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv("VORA_AIP_TRUSTED_ORIGIN", "http://127.0.0.1:8000")

    assert load_settings().trusted_origin == "http://127.0.0.1:8000"


def test_the_migrations_need_their_own_login(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")

    with pytest.raises(SettingsError) as caught:
        load_migration_settings()

    assert "VORA_AIP_MIGRATION_USER" in str(caught.value)
    assert "VORA_AIP_MIGRATION_PASSWORD" in str(caught.value)


def test_each_program_takes_only_its_own_settings_from_the_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    for name in [name for name in os.environ if name.startswith(("VORA_AIP_", "POSTGRES_"))]:
        monkeypatch.delenv(name)
    env_file = tmp_path / "invented.env"
    env_file.write_text(
        "POSTGRES_PASSWORD=invented-superuser\n"
        "VORA_AIP_ENVIRONMENT=local\n"
        "VORA_AIP_DATABASE_HOST=database.invalid\n"
        "VORA_AIP_DATABASE_NAME=invented_name\n"
        "VORA_AIP_DATABASE_USER=invented_web\n"
        "VORA_AIP_DATABASE_PASSWORD=invented-web\n"
        "VORA_AIP_INSTITUTION_IDENTIFIER=invented-institution\n"
        "VORA_AIP_TRUSTED_ORIGIN=https://invented.example\n"
        "VORA_AIP_MIGRATION_USER=invented_migrator\n"
        "VORA_AIP_MIGRATION_PASSWORD=invented-migrator\n"
    )
    before = dict(os.environ)

    service = load_settings(env_file)
    migration = load_migration_settings(env_file)
    superuser = load_superuser_settings(env_file)

    assert service.database_password.get_secret_value() == "invented-web"
    assert not any(name.startswith(("migration", "postgres")) for name in service.model_dump())
    assert migration.migration_password.get_secret_value() == "invented-migrator"
    assert "database_password" not in migration.model_dump()
    assert list(superuser.model_dump()) == ["password"]
    assert dict(os.environ) == before


def test_the_environment_comes_before_the_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "test")
    env_file = tmp_path / "invented.env"
    env_file.write_text("VORA_AIP_ENVIRONMENT=local\n")

    assert load_settings(env_file).environment == "test"


def test_the_service_does_not_need_the_login_of_the_migrations(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")
    monkeypatch.setenv("VORA_AIP_MIGRATION_PASSWORD", "invented-migration-password")

    assert "invented-migration-password" not in str(load_settings().model_dump())


def test_database_limits_have_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")

    settings = load_settings()

    assert settings.database_port == 5432
    assert settings.database_pool_max_size == 5
    assert settings.database_connect_timeout_seconds == 5
    assert settings.database_statement_timeout_ms == 5000


def test_the_password_is_hidden_when_settings_are_shown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "local")

    settings = load_settings()

    password = DATABASE["database_password"]
    assert settings.database_password.get_secret_value() == password
    for shown in (repr(settings), str(settings), settings.model_dump_json()):
        assert password not in shown


def test_settings_of_other_vora_projects_are_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VORA_ENVIRONMENT", "local")

    with pytest.raises(SettingsError, match="VORA_AIP_ENVIRONMENT"):
        load_settings()


@pytest.mark.parametrize(
    "name",
    [
        "VORA_AIP_ENVIRONMENT",
        "VORA_AIP_LOG_LEVEL",
        "VORA_AIP_DATABASE_PORT",
        "VORA_AIP_DATABASE_POOL_MAX_SIZE",
        "VORA_AIP_DATABASE_CONNECT_TIMEOUT_SECONDS",
        "VORA_AIP_DATABASE_STATEMENT_TIMEOUT_MS",
    ],
)
@pytest.mark.parametrize("value", ["", "0", "invented-secret-value"])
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
        Settings.model_validate({"environment": "local", **DATABASE, "unknown": "value"})

    assert [problem["type"] for problem in caught.value.errors()] == ["extra_forbidden"]
