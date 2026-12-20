"""Tests for the script that creates the database roles. They stop before it connects."""

import os
import runpy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[2] / "scripts" / "set_up_database_roles.py"
PASSWORD = "invented-password"  # noqa: S105  # not a real secret
VALID = {
    "VORA_AIP_ENVIRONMENT": "local",
    "VORA_AIP_DATABASE_HOST": "127.0.0.1",
    "VORA_AIP_DATABASE_NAME": "vora_aip",
    "VORA_AIP_DATABASE_USER": "vora_aip_web",
    "VORA_AIP_DATABASE_PASSWORD": PASSWORD,
    "VORA_AIP_INSTITUTION_IDENTIFIER": "invented-institution",
    "VORA_AIP_TRUSTED_ORIGIN": "https://invented.example",
    "VORA_AIP_MIGRATION_USER": "vora_aip_migrator",
    "VORA_AIP_MIGRATION_PASSWORD": PASSWORD,
    "POSTGRES_PASSWORD": PASSWORD,
}


@pytest.mark.parametrize(
    ("name", "value", "reason"),
    [
        ("VORA_AIP_ENVIRONMENT", "production", "local development only"),
        ("VORA_AIP_DATABASE_HOST", "database.invalid", "VORA_AIP_DATABASE_HOST"),
        ("VORA_AIP_DATABASE_NAME", "postgres", "VORA_AIP_DATABASE_NAME"),
        ("PGHOSTADDR", "192.0.2.1", "PGHOSTADDR"),
        ("VORA_AIP_DATABASE_USER", "postgres", "VORA_AIP_DATABASE_USER"),
        ("VORA_AIP_MIGRATION_USER", "postgres", "VORA_AIP_MIGRATION_USER"),
        ("VORA_AIP_MIGRATION_PASSWORD", "", "VORA_AIP_MIGRATION_PASSWORD"),
        ("POSTGRES_PASSWORD", "", "POSTGRES_PASSWORD"),
    ],
)
def test_wrong_settings_are_refused_before_a_connection(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    name: str,
    value: str,
    reason: str,
) -> None:
    def no_connection(**_: object) -> None:
        raise AssertionError("the script tried to connect")

    monkeypatch.setattr("psycopg.connect", no_connection)
    monkeypatch.setattr("vora_aip.config.LOCAL_ENV_FILE", tmp_path / "missing.env")
    for existing in list(os.environ):
        if existing.startswith(("VORA_AIP_", "PG")):
            monkeypatch.delenv(existing)
    for known, valid in {**VALID, name: value}.items():
        monkeypatch.setenv(known, valid)

    with pytest.raises(SystemExit) as caught:
        runpy.run_path(str(SCRIPT), run_name="__main__")

    output = capsys.readouterr()
    assert caught.value.code == 1
    assert reason in output.out + output.err
    assert PASSWORD not in output.out + output.err
