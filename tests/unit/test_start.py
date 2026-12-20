"""Test for ``python -m vora_aip``. The server is replaced, so nothing listens or connects."""

import os
import runpy
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI


def test_the_service_starts_on_this_machine_with_the_settings_of_the_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    for name in [name for name in os.environ if name.startswith("VORA_AIP_")]:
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
    )
    monkeypatch.setattr("vora_aip.config.LOCAL_ENV_FILE", env_file)
    started: list[tuple[Any, dict[str, Any]]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **options: started.append((app, options)))

    runpy.run_module("vora_aip", run_name="__main__")

    [(create, options)] = started
    assert options == {"factory": True, "host": "127.0.0.1", "port": 8000, "proxy_headers": False}
    assert isinstance(create(), FastAPI)
    assert "POSTGRES_PASSWORD" not in os.environ
