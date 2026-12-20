"""The rules for a new password (D49). They use only what the person typed and the settings."""

import string
import unicodedata
from pathlib import Path

MIN_LENGTH = 15
MAX_LENGTH = 128

# One password on each line. A line that starts with "# " is a note about the source.
COMMON_PASSWORDS_FILE = Path(__file__).with_name("common_passwords.txt")


class PasswordRuleError(Exception):
    """A new password breaks a rule. The message names the rule and never the password."""


def _prepare(text: str) -> str:
    """Return the text without the differences that the rules ignore."""
    return unicodedata.normalize("NFC", text).casefold()


def _read_common_passwords() -> frozenset[str]:
    lines = COMMON_PASSWORDS_FILE.read_text(encoding="utf-8").splitlines()
    return frozenset(_prepare(line) for line in lines if line and not line.startswith("# "))


COMMON_PASSWORDS = _read_common_passwords()


def _is_one_piece_repeated(text: str) -> bool:
    """Say whether the text is a piece of at most half its length, again and again."""
    return any(text[size:] == text[:-size] for size in range(1, len(text) // 2 + 1))


def _without_spaces_and_punctuation(text: str) -> str:
    return "".join(
        character
        for character in text
        if character not in string.punctuation and unicodedata.category(character)[0] not in "PZ"
    )


def _is_only_name(text: str, name: str) -> bool:
    """Say whether the text is the name with nothing but digits, spaces or punctuation added."""
    text, name = map(_without_spaces_and_punctuation, (text, name))
    if name.isdecimal():
        # A very short number would be found in many good passwords.
        return len(name) >= 4 and text.isdecimal() and name in text
    found = 0
    for character in text:
        if name[found : found + 1] == character:
            found += 1
        elif not character.isdecimal():
            return False
    return 0 < found == len(name)


def check_new_password(password: str, *, username: str, institution_identifier: str) -> None:
    """Raise ``PasswordRuleError`` if the password cannot be chosen."""
    length = len(unicodedata.normalize("NFC", password))
    if length < MIN_LENGTH:
        raise PasswordRuleError(f"Use at least {MIN_LENGTH} characters.")
    if length > MAX_LENGTH:
        raise PasswordRuleError(f"Use at most {MAX_LENGTH} characters.")
    text = _prepare(password)
    if text in COMMON_PASSWORDS:
        raise PasswordRuleError("This password is too common. Choose another one.")
    if _is_one_piece_repeated(text):
        raise PasswordRuleError("Do not repeat one short piece. Choose another password.")
    if any(_is_only_name(text, _prepare(name)) for name in (username, institution_identifier)):
        raise PasswordRuleError(
            "Do not use only your user name or the name of the institution. Add other words."
        )
