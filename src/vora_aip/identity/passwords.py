"""Password hashing with Argon2id."""

import asyncio
import secrets
import unicodedata
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Self

import structlog
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

logger = structlog.stdlib.get_logger(__name__)

# The smallest setting that OWASP recommends: 19 MiB of memory, 2 passes and 1 lane.
_HASHER = PasswordHasher(
    time_cost=2, memory_cost=19 * 1024, parallelism=1, hash_len=32, salt_len=16, type=Type.ID
)
# Each check or new hash needs its memory and one processor core, so a few run and the others wait.
MAX_CHECKS_AT_ONCE = 2
MAX_WAIT_SECONDS = 5.0


class TooBusyError(Exception):
    """Too many passwords are waiting to be checked or hashed."""


def _prepare(password: str) -> bytes:
    # The same letter can be typed as different characters on two devices.
    return unicodedata.normalize("NFC", password).encode()


def hash_password(password: str) -> str:
    """Return the text to store. It holds the settings and a random salt. This call is slow."""
    return _HASHER.hash(_prepare(password))


def _matches(stored: str, password: str) -> bool:
    try:
        return _HASHER.verify(stored, _prepare(password))
    except VerifyMismatchError:
        return False
    except (InvalidHashError, VerificationError, UnicodeEncodeError):
        # Only damaged data leads here. The sign-in is refused like any other.
        logger.error("stored_password_hash_unusable")
        return False


class PasswordChecker:
    """Checks and hashes passwords in threads of its own, so that the event loop never waits."""

    def __init__(self) -> None:
        self._threads = ThreadPoolExecutor(MAX_CHECKS_AT_ONCE, thread_name_prefix="password")
        # Checked when there is no account or no password, so that the time taken is similar.
        self._nobody = hash_password(secrets.token_urlsafe())

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self._threads.shutdown(cancel_futures=True)

    async def matches(self, stored: str | None, password: str) -> bool:
        """Say whether the password is the stored one. Without a stored one, it never is."""
        return await self._run(_matches, stored or self._nobody, password) and stored is not None

    async def hash(self, password: str) -> str:
        """Return the text to store for a new password."""
        return await self._run(hash_password, password)

    async def _run[Result](self, work: Callable[..., Result], *arguments: str) -> Result:
        started = asyncio.get_running_loop().run_in_executor(self._threads, work, *arguments)
        try:
            # Work that is still waiting for a thread is dropped at the end of this time.
            return await asyncio.wait_for(started, MAX_WAIT_SECONDS)
        except TimeoutError:
            raise TooBusyError from None
