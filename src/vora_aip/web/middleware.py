"""What happens around every request: its ID, the size limit, caching and unexpected failures."""

from uuid import uuid4

import structlog
from fastapi import Request
from starlette.datastructures import Headers, MutableHeaders
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from vora_aip.web.errors import request_too_large, unexpected_error

logger = structlog.stdlib.get_logger(__name__)

API_PREFIX = "/api/v1"
# The framework reads a whole body before any check of a route. No route needs more than this. The
# limit of FastAPI itself would answer in plain text.
MAX_BODY_BYTES = 64 * 1024


class RequestMiddleware:
    """Give each request an ID, limit its size, and answer an unexpected failure."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Handle one request."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid4()
        scope.setdefault("state", {})["request_id"] = request_id
        started = False
        received = 0

        async def send_with_headers(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = str(request_id)
                if scope["path"].startswith(f"{API_PREFIX}/"):
                    headers["Cache-Control"] = "no-store"
            await send(message)

        async def receive_with_limit() -> Message:
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > MAX_BODY_BYTES:
                # The framework passes this one kind of error on to its handler unchanged.
                raise HTTPException(413)
            return message

        with structlog.contextvars.bound_contextvars(request_id=str(request_id)):
            announced = Headers(scope=scope).get("Content-Length", "")
            if announced.isdecimal() and int(announced) > MAX_BODY_BYTES:
                await request_too_large(Request(scope))(scope, receive, send_with_headers)
                return
            try:
                await self.app(scope, receive_with_limit, send_with_headers)
            except Exception:
                # The log holds the type and the code locations only.
                logger.exception("request_failed")
                if started:
                    raise
                await unexpected_error(Request(scope))(scope, receive, send_with_headers)
