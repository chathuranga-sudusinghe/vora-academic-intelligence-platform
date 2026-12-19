"""Application settings, read from environment variables that start with ``VORA_AIP_``.

For local development, a program can also read them from the file ``.env``. Each program takes only
its own settings from it, so the other passwords in the file never reach its environment.
"""

import logging
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# Only the programs that a person starts by hand use this file. Tests never do by default.
LOCAL_ENV_FILE = Path(__file__).parents[2] / ".env"

type RequiredText = Annotated[str, Field(min_length=1)]


class SettingsError(Exception):
    """The settings are missing or invalid. The message never repeats a submitted value."""


class CommonSettings(BaseSettings):
    """What the service and the migrations share. A setting without a default must be chosen.

    Code gets its settings from the functions below only. Creating one of these classes
    directly can raise a ``ValidationError`` whose ``errors()`` and ``json()`` hold the submitted
    values.
    """

    model_config = SettingsConfigDict(
        env_prefix="VORA_AIP_",
        # Other lines of the file .env are left out. They belong to other programs.
        dotenv_filtering="only_existing",
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    environment: Literal["local", "test", "production"]
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    database_host: RequiredText
    database_port: int = Field(default=5432, ge=1, le=65535)
    database_name: RequiredText
    database_connect_timeout_seconds: int = Field(default=5, ge=2, le=60)


class Settings(CommonSettings):
    """The settings of the service, with the login that row-level security applies to."""

    database_user: RequiredText
    database_password: SecretStr = Field(min_length=1)

    # Starting limits for one process. They are tuned from measurements later (D10).
    database_pool_max_size: int = Field(default=5, ge=1, le=50)
    database_statement_timeout_ms: int = Field(default=5000, ge=100, le=60000)


class MigrationSettings(CommonSettings):
    """The settings of the migrations. The service never reads their login."""

    migration_user: RequiredText
    migration_password: SecretStr = Field(min_length=1)


class SuperuserSettings(BaseSettings):
    """The password of the local superuser. Only the script that creates the roles needs it."""

    model_config = SettingsConfigDict(
        env_prefix="POSTGRES_",
        dotenv_filtering="only_existing",
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    password: SecretStr = Field(min_length=1)


def load_settings(env_file: Path | None = None) -> Settings:
    """Return the settings of the service, or raise ``SettingsError`` naming each bad variable.

    A variable of the environment comes before the same one in the file.
    """
    return _load(Settings, env_file)


def load_migration_settings(env_file: Path | None = None) -> MigrationSettings:
    """Return the settings of the migrations, with the same checks."""
    return _load(MigrationSettings, env_file)


def load_superuser_settings(env_file: Path | None = None) -> SuperuserSettings:
    """Return the password of the local superuser, with the same checks."""
    return _load(SuperuserSettings, env_file)


def _load[Kind: BaseSettings](kind: type[Kind], env_file: Path | None) -> Kind:
    # In its debug mode this library logs the raw values of every setting, so its logger is off.
    logging.getLogger("pydantic_settings").disabled = True

    try:
        return kind(_env_file=env_file)
    except ValidationError as error:
        problems = error.errors(include_url=False, include_context=False, include_input=False)

    # Raised outside the handler, so the original error, which holds the values, is not attached.
    prefix = kind.model_config.get("env_prefix", "")
    details = "; ".join(
        f"{prefix}{'_'.join(str(part) for part in problem['loc']).upper()}: {problem['msg']}"
        for problem in problems
    )
    raise SettingsError(f"Invalid settings. {details}")
