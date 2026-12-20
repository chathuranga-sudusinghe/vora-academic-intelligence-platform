"""The ID of each request."""

from uuid import UUID

from fastapi import Request


def request_id_of(request: Request) -> UUID:
    """Return the ID that the service gave to this request. One sent by a browser is ignored."""
    request_id: UUID = request.state.request_id
    return request_id
