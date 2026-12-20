"""Tests for password hashing. Every password is invented."""

import asyncio
import threading

import pytest

from vora_aip.identity import passwords
from vora_aip.identity.passwords import PasswordChecker, TooBusyError, hash_password

PASSWORD = "invented pässword"  # noqa: S105  # not a real secret


def test_the_stored_text_names_the_method_and_settings_and_has_a_random_salt() -> None:
    first, second = hash_password(PASSWORD), hash_password(PASSWORD)

    assert first.startswith("$argon2id$v=19$m=19456,t=2,p=1$")
    assert first != second
    assert PASSWORD not in first


def test_only_the_right_password_matches() -> None:
    stored = hash_password(PASSWORD)

    async def check() -> list[bool]:
        with PasswordChecker() as checker:
            return [
                await checker.matches(stored, PASSWORD),
                # The same letter, typed as two characters.
                await checker.matches(stored, "invented pa\u0308ssword"),
                await checker.matches(stored, "Invented pässword"),
                await checker.matches(stored, ""),
            ]

    assert asyncio.run(check()) == [True, True, False, False]


def test_a_missing_password_costs_a_check_and_never_matches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checked: list[str] = []

    def always(stored: str, _: str) -> bool:
        checked.append(stored)
        return True

    monkeypatch.setattr(passwords, "_matches", always)

    async def check() -> bool:
        with PasswordChecker() as checker:
            return await checker.matches(None, PASSWORD)

    assert asyncio.run(check()) is False
    assert len(checked) == 1
    assert checked[0].startswith("$argon2id$v=19$m=19456,t=2,p=1$")


@pytest.mark.parametrize("stored", ["invented-stored-text", "invented-störed-text"])
def test_an_unusable_stored_text_never_matches(
    capsys: pytest.CaptureFixture[str], stored: str
) -> None:
    async def check() -> bool:
        with PasswordChecker() as checker:
            return await checker.matches(stored, PASSWORD)

    assert asyncio.run(check()) is False
    output = capsys.readouterr().out
    assert "stored_password_hash_unusable" in output
    assert stored not in output


def test_a_new_hash_matches_its_password() -> None:
    async def check() -> bool:
        with PasswordChecker() as checker:
            return await checker.matches(await checker.hash(PASSWORD), PASSWORD)

    assert asyncio.run(check()) is True


def test_new_hashes_and_checks_share_the_same_threads(monkeypatch: pytest.MonkeyPatch) -> None:
    release = threading.Event()

    def wait(*_: str) -> bool:
        return release.wait(30)

    monkeypatch.setattr(passwords, "_matches", wait)
    monkeypatch.setattr(passwords, "MAX_WAIT_SECONDS", 0.2)

    async def check() -> list[str | bool | BaseException]:
        with PasswordChecker() as checker:
            try:
                return await asyncio.gather(
                    *(checker.matches("invented", PASSWORD) for _ in range(2)),
                    checker.hash(PASSWORD),
                    return_exceptions=True,
                )
            finally:
                release.set()

    assert [type(result) for result in asyncio.run(check())] == [TooBusyError] * 3


def test_checks_are_limited_and_do_not_stop_the_event_loop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    release = threading.Event()
    started: list[str] = []

    def wait(stored: str, _: str) -> bool:
        started.append(stored)
        return release.wait(30)

    monkeypatch.setattr(passwords, "_matches", wait)
    monkeypatch.setattr(passwords, "MAX_WAIT_SECONDS", 0.2)

    async def check() -> list[bool | BaseException]:
        with PasswordChecker() as checker:
            try:
                # The time limit can only end these if the event loop keeps running.
                return await asyncio.gather(
                    *(checker.matches("invented", PASSWORD) for _ in range(5)),
                    return_exceptions=True,
                )
            finally:
                release.set()

    results = asyncio.run(check())

    assert [type(result) for result in results] == [TooBusyError] * 5
    assert len(started) == passwords.MAX_CHECKS_AT_ONCE
