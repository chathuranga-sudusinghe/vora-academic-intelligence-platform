"""Creation of the FastAPI application."""

from typing import Literal

from fastapi import FastAPI
from fastapi.telemetry import TelemetryConfig
from pydantic import BaseModel

from vora_aip.config import Settings, load_settings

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


def create_app(settings: Settings) -> FastAPI:
    """Create the application from validated settings."""
    # Without a schema address, FastAPI serves no schema and no documentation pages.
    openapi_url = None if settings.environment == "production" else "/openapi.json"

    app = FastAPI(
        title="Vora Academic Intelligence Platform",
        openapi_url=openapi_url,
        telemetry=TELEMETRY_OFF,
    )
    app.add_api_route("/health", health, methods=["GET"])
    return app


def create_app_from_environment() -> FastAPI:
    """Create the application for the server. It fails if a setting is missing or invalid."""
    return create_app(load_settings())
