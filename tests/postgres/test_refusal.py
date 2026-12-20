"""Tests for the check that protects other databases. They need no database themselves."""

from collections.abc import Callable, Mapping

import pytest

from vora_aip.config import Settings

type Refusal = Callable[[Settings, Mapping[str, str]], str | None]

ALLOWED = {
    "environment": "test",
    "database_host": "127.0.0.1",
    "database_name": "vora_aip_test",
    "database_user": "invented_user",
    "database_password": "invented-password",
    "institution_identifier": "invented-institution",
    "trusted_origin": "https://invented.example",
}


def test_the_test_database_is_accepted(refusal: Refusal) -> None:
    assert refusal(Settings.model_validate(ALLOWED), {"PATH": "/invented"}) is None


@pytest.mark.parametrize("name", ["PGHOSTADDR", "PGSERVICE", "PGOPTIONS"])
def test_variables_of_the_client_library_are_refused(refusal: Refusal, name: str) -> None:
    reason = refusal(Settings.model_validate(ALLOWED), {name: "invented-value"})

    assert reason is not None
    assert name in reason
    assert "invented-value" not in reason


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("environment", "local"),
        ("environment", "production"),
        ("database_name", "vora_aip"),
        ("database_name", "vora_aip_test2"),
        ("database_host", "database.invalid"),
    ],
)
def test_everything_else_is_refused(refusal: Refusal, name: str, value: str) -> None:
    reason = refusal(Settings.model_validate({**ALLOWED, name: value}), {})

    assert reason is not None
    assert f"VORA_AIP_{name.upper()}" in reason
