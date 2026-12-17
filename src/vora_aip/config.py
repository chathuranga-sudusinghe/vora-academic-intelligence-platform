"""Application settings, read from environment variables that start with ``VORA_AIP_``."""

import logging
from typing import Literal

from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class SettingsError(Exception):
    """The settings are missing or invalid. The message never repeats a submitted value."""


class Settings(BaseSettings):
    """Validated settings. ``environment`` has no default, so it is always a deliberate choice.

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
