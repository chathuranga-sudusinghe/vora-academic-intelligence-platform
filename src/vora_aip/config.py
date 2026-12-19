"""Application settings, read from environment variables that start with ``VORA_AIP_``."""

import logging
from typing import Annotated, Literal

from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

type RequiredText = Annotated[str, Field(min_length=1)]


class SettingsError(Exception):
    """The settings are missing or invalid. The message never repeats a submitted value."""


class Settings(BaseSettings):
    """Validated settings. A setting without a default is always a deliberate choice.

    Application code gets its settings from ``load_settings()`` only. Creating this class directly
    can raise a ``ValidationError`` whose ``errors()`` and ``json()`` hold the submitted values.
    """

    model_config = SettingsConfigDict(
        env_prefix="VORA_AIP_",
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    environment: Literal["local", "test", "production"]
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    database_host: RequiredText
    database_port: int = Field(default=5432, ge=1, le=65535)
    database_name: RequiredText
    database_user: RequiredText
    database_password: SecretStr = Field(min_length=1)

    # Starting limits for one process. They are tuned from measurements later (D10).
    database_pool_max_size: int = Field(default=5, ge=1, le=50)
    database_connect_timeout_seconds: int = Field(default=5, ge=2, le=60)
    database_statement_timeout_ms: int = Field(default=5000, ge=100, le=60000)


def load_settings() -> Settings:
    """Read and validate the settings, or raise ``SettingsError`` naming each bad variable."""
    # In its debug mode this library logs the raw values of every setting, so its logger is off.
    logging.getLogger("pydantic_settings").disabled = True

    try:
        return Settings()
    except ValidationError as error:
        problems = error.errors(include_url=False, include_context=False, include_input=False)

    # Raised outside the handler, so the original error, which holds the values, is not attached.
    details = "; ".join(
        f"VORA_AIP_{'_'.join(str(part) for part in problem['loc']).upper()}: {problem['msg']}"
        for problem in problems
    )
    raise SettingsError(f"Invalid settings. {details}")
