"""Audit events about accounts. They are written in the transaction of the change itself."""

from collections.abc import Sequence
from typing import Literal
from uuid import UUID

from psycopg import AsyncConnection


async def add_staff_event(
    connection: AsyncConnection,
    *,
    institution_id: int,
    event: Literal["sign_in", "sign_out", "setup_code_use"],
    request_id: UUID,
    actor_id: int | None,
    staff_id: int | None,
    refused_because: str | None = None,
    changed_fields: Sequence[str] | None = None,
) -> None:
    """Add an event about one account.

    ``actor_id`` is the person who caused it. After a refusal nobody has proved who they are, so it
    is empty. ``staff_id`` is the account that the event is about, and is empty when the account is
    unknown. The reason is a short fixed name. ``changed_fields`` holds names, never values.
    """
    await connection.execute(
        """
        INSERT INTO vora_aip.audit_events (
            institution_id, actor_staff_id, event, outcome, reason, record_type, record_key,
            changed_fields, request_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            institution_id,
            actor_id,
            event,
            "succeeded" if refused_because is None else "refused",
            refused_because,
            None if staff_id is None else "staff",
            staff_id,
            None if changed_fields is None else list(changed_fields),
            request_id,
        ),
    )
