"""The limits on failed sign-ins and password set-ups, shared by all copies of the service."""

import hashlib
import ipaddress
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

from psycopg import AsyncConnection
from psycopg_pool import AsyncConnectionPool

from vora_aip.db.transactions import institution_transaction

# Starting values, tuned later. Many people of one institution can share a network address.
WINDOW = timedelta(minutes=15)
MAX_FAILURES = {
    "network_address": 100,
    "user_name": 10,
    # Counted apart, so that failed sign-ins never block a set-up, or the other way round.
    "setup_network_address": 100,
    "setup_user_name": 10,
}
MAX_ROWS_DELETED = 100


class TooManyAttemptsError(Exception):
    """A limit is reached. It names the kind of limit and never the user name or the address."""

    def __init__(self, kind: str, retry_after_seconds: int) -> None:
        super().__init__(kind)
        self.kind = kind
        self.retry_after_seconds = retry_after_seconds


@dataclass(frozen=True)
class CountedAttempt:
    """One attempt that was counted, so that a success can give it back."""

    kind: str
    subject_hash: bytes
    window_ends_at: datetime


def network_of(address: str | None) -> str:
    """Return what is counted for an address: an IPv4 address, or the /64 network of an IPv6 one.

    One IPv6 subscriber has a whole /64 network, and could use a new address for each attempt.
    """
    try:
        parsed = ipaddress.ip_address(address or "")
    except ValueError:
        return "unknown"
    if isinstance(parsed, ipaddress.IPv6Address):
        if parsed.ipv4_mapped is None:
            return str(ipaddress.IPv6Network((int(parsed), 64), strict=False))
        parsed = parsed.ipv4_mapped
    return str(parsed)


async def count_attempt(
    pool: AsyncConnectionPool,
    institution_id: int,
    username: str,
    address: str | None,
    *,
    purpose: Literal["sign_in", "setup"] = "sign_in",
) -> list[CountedAttempt]:
    """Count an attempt before its password work, or raise ``TooManyAttemptsError``.

    Counting first means that requests at the same time cannot pass the limit together. A refused
    attempt is not counted, because the error rolls the transaction back.
    """
    prefix = "setup_" if purpose == "setup" else ""
    subjects = {f"{prefix}network_address": network_of(address), f"{prefix}user_name": username}
    async with institution_transaction(pool, institution_id) as connection:
        # Always in this order, so that two transactions never wait for each other.
        counted = [
            await _count(connection, institution_id, kind, hashlib.sha256(text.encode()).digest())
            for kind, text in subjects.items()
        ]
        # Last, and without waiting for a locked row, for the same reason.
        await connection.execute(
            """
            DELETE FROM vora_aip.sign_in_attempts
            WHERE (institution_id, kind, subject_hash) IN (
                SELECT institution_id, kind, subject_hash FROM vora_aip.sign_in_attempts
                WHERE window_ends_at <= statement_timestamp()
                LIMIT %s FOR UPDATE SKIP LOCKED
            )
            """,
            (MAX_ROWS_DELETED,),
        )
    return counted


async def _count(
    connection: AsyncConnection, institution_id: int, kind: str, subject_hash: bytes
) -> CountedAttempt:
    cursor = await connection.execute(
        """
        INSERT INTO vora_aip.sign_in_attempts AS old
            (institution_id, kind, subject_hash, attempts, window_ends_at)
        VALUES (%s, %s, %s, 1, statement_timestamp() + %s)
        ON CONFLICT (institution_id, kind, subject_hash) DO UPDATE SET
            attempts = CASE
                WHEN old.window_ends_at <= statement_timestamp() THEN 1 ELSE old.attempts + 1
            END,
            window_ends_at = CASE
                WHEN old.window_ends_at <= statement_timestamp() THEN EXCLUDED.window_ends_at
                ELSE old.window_ends_at
            END
        RETURNING attempts, window_ends_at,
            ceil(extract(epoch FROM window_ends_at - statement_timestamp()))::integer
        """,
        (institution_id, kind, subject_hash, WINDOW),
    )
    row = await cursor.fetchone()
    if row is None:
        raise RuntimeError("the attempt was not counted")
    attempts, window_ends_at, seconds_left = row
    if attempts > MAX_FAILURES[kind]:
        raise TooManyAttemptsError(kind, max(seconds_left, 1))
    return CountedAttempt(kind, subject_hash, window_ends_at)


async def give_back(
    connection: AsyncConnection, institution_id: int, counted: list[CountedAttempt]
) -> None:
    """Take back an attempt that did not fail, so that only failures stay counted."""
    for attempt in counted:
        await connection.execute(
            """
            UPDATE vora_aip.sign_in_attempts SET attempts = attempts - 1
            WHERE institution_id = %s AND kind = %s AND subject_hash = %s
                AND window_ends_at = %s AND attempts > 0
            """,
            (institution_id, attempt.kind, attempt.subject_hash, attempt.window_ends_at),
        )
