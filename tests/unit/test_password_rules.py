"""Tests for the rules of a new password. Every password and name is invented."""

import pytest

from vora_aip.identity import password_rules
from vora_aip.identity.password_rules import (
    COMMON_PASSWORDS,
    MIN_LENGTH,
    PasswordRuleError,
    check_new_password,
)

# Not one piece repeated, and no name.
LONG = "".join(chr(0x4E00 + number) for number in range(200))


def refusal(password: str, username: str = "invented.user") -> str | None:
    """Return the message of the broken rule, or nothing."""
    try:
        check_new_password(
            password, username=username, institution_identifier="invented-university"
        )
    except PasswordRuleError as error:
        return str(error)
    return None


@pytest.mark.parametrize(
    ("password", "message"),
    [
        (LONG[:14], "Use at least 15 characters."),
        (LONG[:15], None),
        (LONG[:128], None),
        (LONG[:129], "Use at most 128 characters."),
        # Typed as two characters each, but counted as one.
        ("e\u0301a\u0301" + LONG[:12], "Use at least 15 characters."),
        ("e\u0301a\u0301" + LONG[:13], None),
        ("e\u0301a\u0301" + LONG[:126], None),
        # One character outside the basic range counts once.
        ("\U0001f600" + LONG[:13], "Use at least 15 characters."),
        ("   a phrase with spaces   ", None),
    ],
)
def test_the_length_counts_characters_in_normal_form(password: str, message: str | None) -> None:
    assert refusal(password) == message


@pytest.mark.parametrize(
    "password", ["invented common text", "INVENTED common TEXT", "invented cömmon", "x" * 15]
)
def test_a_common_password_is_refused_in_any_case(
    monkeypatch: pytest.MonkeyPatch, password: str
) -> None:
    listed = {"invented common text", "invented cömmon", "x" * 15}
    monkeypatch.setattr(password_rules, "COMMON_PASSWORDS", listed)

    assert refusal(password) == "This password is too common. Choose another one."


def test_a_password_that_only_holds_a_common_one_is_accepted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(password_rules, "COMMON_PASSWORDS", {"invented common text"})

    assert refusal("invented common text and more") is None


def test_the_list_in_the_package_holds_passwords_that_are_long_enough() -> None:
    assert COMMON_PASSWORDS
    assert min(map(len, COMMON_PASSWORDS)) >= MIN_LENGTH
    assert refusal(min(COMMON_PASSWORDS)) == "This password is too common. Choose another one."


@pytest.mark.parametrize(
    ("password", "refused"),
    [
        ("z" * 20, True),
        ("invented" * 2, True),
        ("InventedinventeD", True),
        ("abcabcabcabcabcab", True),  # the last piece is not complete
        ("invented piece, invented word", False),
    ],
)
def test_one_piece_repeated_is_refused(password: str, refused: bool) -> None:
    expected = "Do not repeat one short piece. Choose another password." if refused else None
    assert refusal(password) == expected


@pytest.mark.parametrize(
    ("username", "password", "refused"),
    [
        ("invented.user", "Invented User 2026!", True),
        ("invented.user", "2026 invented-user", True),
        ("invented.user", "invented 2026 user", True),
        ("invented.user", "$invented+user= 1", True),
        ("invented.user", "Invented University 1", True),
        ("invented.user", "invented user likes tea", False),
        # Other characters are not additions that the rule ignores.
        ("invented.user", "invented.user \U0001f600", False),
        ("invented.user", "invented.user x\u0331", False),
        ("invented.us\u0331er", "invented.user 2026", False),
        # The digits of a name belong to it.
        ("user2026", "user2026 - 987654", True),
        ("user2026", "User 1 2026 987654", True),
        ("user2026", "user 987654321098", False),
        # A name of digits only must be there in one piece, and have at least 4 of them.
        ("10023456", "2026-10023456-2026", True),
        ("10023456", "2026-1002-3456-99", True),
        ("10023456", "1928002736495867", False),
        ("10023456", "my number 10023456", False),
        ("8182", "271828182845904523", True),
        ("818", "271828182845904523", False),
        ("u7", "271828182845904523", False),
        ("...", "271828182845904523", False),
    ],
)
def test_a_name_with_digits_or_punctuation_is_refused(
    username: str, password: str, refused: bool
) -> None:
    # The message never repeats what the person typed.
    message = "Do not use only your user name or the name of the institution. Add other words."
    assert refusal(password, username) == (message if refused else None)
