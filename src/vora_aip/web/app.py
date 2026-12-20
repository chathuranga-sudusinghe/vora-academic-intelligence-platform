"""Creation of the FastAPI application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.telemetry import TelemetryConfig
from pydantic import BaseModel

from vora_aip.config import Settings, load_settings
from vora_aip.db.pool import create_pool, is_reachable
from vora_aip.identity.passwords import PasswordChecker
from vora_aip.log_setup import configure_logging
from vora_aip.web.auth import router as auth_router
from vora_aip.web.errors import add_error_handlers
from vora_aip.web.middleware import API_PREFIX, RequestMiddleware

logger = structlog.stdlib.get_logger(__name__)

# FastAPI collects traces, metrics and logs by default, and an environment variable can make it
# send them to another service. All of it stays off until a decision says what may be collected.
TELEMETRY_OFF: TelemetryConfig = {
    "tracing": False,
    "metrics": False,
    "logs": False,
    "operation_spans": False,
    "auto_configure": False,
}


class Health(BaseModel):
    """The answer of the health check."""

    status: Literal["ok"] = "ok"


async def health() -> Health:
    """Say that the process is running. It checks nothing else."""
    return Health()


class Readiness(BaseModel):
    """The answer of the readiness check."""

    status: Literal["ready", "unavailable"]


async def ready(request: Request, response: Response) -> Readiness:
    """Say whether the database answers. It gives no detail about a failure."""
    if await is_reachable(request.app.state.database_pool):
        return Readiness(status="ready")
    response.status_code = 503
    return Readiness(status="unavailable")


class Api(FastAPI):
    """The application, with the real media type of its errors in the schema."""

    def openapi(self) -> dict[str, Any]:
        """Return the schema. FastAPI describes every error as ordinary JSON."""
        schema = super().openapi()
        for operations in schema["paths"].values():
            for operation in operations.values():
                for response in operation["responses"].values():
                    content = response.get("content", {})
                    described = content.get("application/json", {}).get("schema")
                    if described == {"$ref": "#/components/schemas/Problem"}:
                        content["application/problem+json"] = content.pop("application/json")
        return schema


def create_app(settings: Settings) -> FastAPI:
    """Create the application from validated settings."""
    # Without a schema address, FastAPI serves no schema and no documentation pages.
    openapi_url = None if settings.environment == "production" else "/openapi.json"

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # The pool connects in the background, so the service also starts without a database.
        with PasswordChecker() as passwords:
            async with create_pool(settings) as pool:
                app.state.passwords = passwords
                app.state.database_pool = pool
                yield

    app = Api(
        title="Vora Academic Intelligence Platform",
        lifespan=lifespan,
        openapi_url=openapi_url,
        telemetry=TELEMETRY_OFF,
    )
    app.state.settings = settings
    app.add_middleware(RequestMiddleware)
    add_error_handlers(app)
    app.include_router(auth_router, prefix=API_PREFIX)
    app.add_api_route("/health", health, methods=["GET"])
    app.add_api_route(
        "/ready",
        ready,
        methods=["GET"],
        responses={503: {"model": Readiness, "description": "The database does not answer"}},
    )
    return app


def create_app_from_environment(env_file: Path | None = None) -> FastAPI:
    """Create the application for the server. It fails if a setting is missing or invalid."""
    settings = load_settings(env_file)
    configure_logging(settings)
    logger.info("service_starting", environment=settings.environment, log_level=settings.log_level)
    return create_app(settings)
