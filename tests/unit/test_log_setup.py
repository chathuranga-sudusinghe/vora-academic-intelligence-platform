"""Tests for the logging set-up. Every value is invented, and nothing uses a network."""

import asyncio
import errno
import io
import json
import logging
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Any

import pytest
import structlog
import uvicorn
from fastapi import FastAPI
from uvicorn.lifespan.on import LifespanOn
from uvicorn.protocols.http.h11_impl import H11Protocol
from uvicorn.server import ServerState

from vora_aip.config import Settings, load_settings
from vora_aip.log_setup import configure_logging

SECRET = "invented-secret-value"  # noqa: S105  # not a real secret
CLIENT = "192.0.2.7"
ENVIRONMENTS = ["local", "production"]  # readable text and JSON
LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]
DATABASE = {
    "database_host": "database.invalid",
    "database_name": "invented_name",
    "database_user": "invented_user",
    "database_password": "invented-password",
    "institution_identifier": "invented-institution",
    "trusted_origin": "https://invented.example",
}


def settings_for(log_level: str = "INFO", environment: str = "test") -> Settings:
    """Return valid settings with the given log level and environment."""
    return Settings.model_validate({"environment": environment, "log_level": log_level, **DATABASE})


def refuse_constant(name: str) -> None:
    """Refuse NaN and the infinities, which Python accepts but JSON does not allow."""
    raise AssertionError(f"not valid JSON: {name}")


def records(capsys: pytest.CaptureFixture[str]) -> list[dict[str, Any]]:
    """Return every line written so far. Each must be valid JSON, and nothing goes to stderr."""
    captured = capsys.readouterr()
    assert captured.err == ""
    return [json.loads(line, parse_constant=refuse_constant) for line in captured.out.splitlines()]


def fail_with_secret() -> None:
    """Raise an error that holds the secret in its message, a note and a local variable."""
    local_value = SECRET
    error = ValueError(f"refused: {local_value}")
    error.add_note(local_value)
    raise error


@pytest.mark.parametrize("environment", ["test", "production"])
def test_every_source_writes_one_json_line(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    uvicorn.Config("unused:app")  # sets up Uvicorn's own handlers, as a real start does
    configure_logging(settings_for(environment=environment))

    structlog.stdlib.get_logger("vora_aip.example").info("from_structlog", count=3)
    logging.getLogger("other_library").warning("from %s", "logging")
    logging.getLogger("uvicorn.error").info("from uvicorn")

    written = records(capsys)
    assert [(item["event"], item["level"], item["logger"]) for item in written] == [
        ("from_structlog", "info", "vora_aip.example"),
        ("from logging", "warning", "other_library"),
        ("from uvicorn", "info", "uvicorn.error"),
    ]
    assert written[0]["count"] == 3
    for item in written:
        assert datetime.fromisoformat(item["timestamp"]).utcoffset() == timedelta(0)


def test_every_source_writes_one_readable_line_locally(
    capsys: pytest.CaptureFixture[str],
) -> None:
    uvicorn.Config("unused:app")
    configure_logging(settings_for(environment="local"))

    structlog.stdlib.get_logger("vora_aip.example").info("from_structlog", count=3, name="a b")
    logging.getLogger("other_library").warning("from %s", "logging")
    logging.getLogger("uvicorn.error").info("from uvicorn")

    captured = capsys.readouterr()
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert all(re.match(r"\d\d:\d\d:\d\dZ  ", line) for line in lines)
    assert [line[11:] for line in lines] == [
        "INFO      from_structlog  count=3  name=a b  [vora_aip.example]",
        "WARNING   from logging  [other_library]",
        "INFO      from uvicorn  [uvicorn.error]",
    ]


def test_readable_lines_hide_the_same_details(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(settings_for(environment="local"))

    try:
        fail_with_secret()
    except ValueError as error:
        structlog.stdlib.get_logger("vora_aip").exception("failed", error=error)
    logging.getLogger("uvicorn.error").error(OSError(errno.EADDRINUSE, SECRET))
    logging.getLogger("asyncio").error("Exception in callback example(%r)", SECRET)
    logging.getLogger("other_library").warning("%d", SECRET)
    logging.getLogger("uvicorn.access").info(SECRET)

    captured = capsys.readouterr()
    assert captured.err == ""
    assert SECRET not in captured.out
    failed, port, callback, unwritten = captured.out.splitlines()
    assert "failed  error=ValueError  exception=ValueError > " in failed
    assert "test_log_setup.py:" in failed
    assert failed.endswith(" in fail_with_secret  [vora_aip]")
    assert "Address already in use (OSError, EADDRINUSE)" in port
    assert "asyncio reported a problem. Details are withheld." in callback
    assert "A log record could not be written. Details are withheld." in unwritten


def test_readable_line_cannot_be_split_or_control_the_terminal(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(settings_for(environment="local"))
    value = "first\r\nforged\u2028\x1b[31mlast"

    structlog.stdlib.get_logger("vora_aip").info("example", value=value, nested=[value])
    logging.getLogger("other_library").info("%s", value)
    logging.getLogger(f"library.{value}").info("shown")
    logging.getLogger(f"library.{value}").info("%d", "not a number")

    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 4
    assert all(line.isprintable() for line in lines)


@pytest.mark.parametrize("log_level", LEVELS)
def test_log_level_is_applied(capsys: pytest.CaptureFixture[str], log_level: str) -> None:
    configure_logging(settings_for(log_level))

    for name in ("vora_aip.example", "other_library", "uvicorn.error"):
        for level in LEVELS:
            structlog.stdlib.get_logger(name).log(logging.getLevelName(level), "structlog")
            logging.getLogger(name).log(logging.getLevelName(level), "logging")

    shown = [(item["logger"], item["level"].upper(), item["event"]) for item in records(capsys)]
    own = LEVELS[LEVELS.index(log_level) :]
    others = [level for level in own if level != "DEBUG"]
    assert shown == [
        (name, level, source)
        for name, levels in (
            ("vora_aip.example", own),
            ("other_library", others),
            ("uvicorn.error", others),
        )
        for level in levels
        for source in ("structlog", "logging")
    ]


def test_library_with_its_own_debug_level_is_still_limited(
    capsys: pytest.CaptureFixture[str],
) -> None:
    library = logging.getLogger("other_library.with_own_level")
    library.setLevel(logging.DEBUG)
    lookalike = logging.getLogger("vora_aip_lookalike")
    lookalike.setLevel(logging.DEBUG)
    configure_logging(settings_for("DEBUG"))

    library.debug(SECRET)
    lookalike.debug(SECRET)
    library.info("shown")

    assert [item["event"] for item in records(capsys)] == ["shown"]


def test_access_logger_writes_nothing_at_any_level(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(settings_for())

    logging.getLogger("uvicorn.access").error(SECRET)

    assert records(capsys) == []


def test_numbers_that_json_does_not_allow_become_text(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(settings_for())

    structlog.stdlib.get_logger("vora_aip").info(
        "example", value=float("nan"), nested=[float("-inf"), 1.5]
    )

    [item] = records(capsys)
    assert item["value"] == "NaN"
    assert item["nested"] == ["-Infinity", 1.5]


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_exception_among_named_arguments_shows_its_type_only(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    configure_logging(settings_for(environment=environment))
    error = ValueError(SECRET)

    for logger in (structlog.stdlib.get_logger("vora_aip"), logging.getLogger("vora_aip")):
        logger.error("failed: %(reason)s", {"reason": error})
        logger.error("failed: %s %s", {"reason": error}, [error])

    captured = capsys.readouterr()
    assert captured.err == ""
    assert SECRET not in captured.out
    assert captured.out.count("failed: ValueError") == 2
    assert len(captured.out.splitlines()) == 4


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_failure_while_logging_stays_inside_logging(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    configure_logging(settings_for(environment=environment))
    nested: list[Any] = [SECRET]
    for _ in range(100_000):
        nested = [nested]

    structlog.stdlib.get_logger("vora_aip").info("example", value=nested)
    structlog.stdlib.get_logger("vora_aip").info("%d", SECRET)

    captured = capsys.readouterr()
    assert captured.err == ""
    assert SECRET not in captured.out
    assert captured.out.count("A log record could not be written. Details are withheld.") == 2
    assert len(captured.out.splitlines()) == 2


def test_failed_output_adds_no_second_line_and_no_error() -> None:
    class FullDisk(io.StringIO):
        def flush(self) -> None:
            raise OSError(errno.ENOSPC, SECRET)

    configure_logging(settings_for())
    [handler] = logging.getLogger().handlers
    assert isinstance(handler, logging.StreamHandler)
    handler.stream = output = FullDisk()

    logging.getLogger("other_library").info("example")

    assert len(output.getvalue().splitlines()) == 1


def test_text_that_the_output_cannot_encode_is_reported() -> None:
    configure_logging(settings_for(environment="local"))
    [handler] = logging.getLogger().handlers
    assert isinstance(handler, logging.StreamHandler)
    written = io.BytesIO()
    handler.stream = io.TextIOWrapper(written, encoding="ascii")

    logging.getLogger("other_library").info("caf\u00e9")

    [line] = written.getvalue().decode("ascii").splitlines()
    assert "A log record could not be written. Details are withheld." in line


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_ordinary_field_named_exception_is_kept(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    configure_logging(settings_for(environment=environment))

    structlog.stdlib.get_logger("vora_aip").info("example", exception="plain")

    out = capsys.readouterr().out
    assert "example" in out
    assert "exception=plain" in out or '"exception": "plain"' in out


def test_record_that_cannot_be_written_does_not_show_its_values(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(settings_for())

    logging.getLogger("other_library").warning("%d", SECRET)
    structlog.stdlib.get_logger("vora_aip").info("example", value={(SECRET,): SECRET})

    written = records(capsys)
    assert [(item["logger"], item["level"]) for item in written] == [
        ("other_library", "error"),
        ("vora_aip", "error"),
    ]
    for item in written:
        assert item["event"] == "A log record could not be written. Details are withheld."
        assert datetime.fromisoformat(item["timestamp"]).utcoffset() == timedelta(0)
    assert SECRET not in json.dumps(written)


def test_exception_used_as_a_message_shows_its_type_only(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(settings_for())
    error = ValueError(SECRET)

    # Uvicorn logs a port that is already in use in this way.
    logging.getLogger("uvicorn.error").error(OSError(errno.EADDRINUSE, SECRET))
    logging.getLogger("other_library").error("failed: %s", error)
    logging.getLogger("other_library").error("failed: %(reason)s", {"reason": error})
    structlog.stdlib.get_logger("vora_aip").error("failed: %s", error)

    assert [item["event"] for item in records(capsys)] == [
        "Address already in use (OSError, EADDRINUSE)",
        "failed: ValueError",
        "failed: ValueError",
        "failed: ValueError",
    ]


def test_line_break_in_a_value_stays_on_one_line(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(settings_for())
    value = 'first\r\n{"event": "forged"}\u2028last'

    structlog.stdlib.get_logger("vora_aip").info("example", value=value)
    logging.getLogger("other_library").info("%s", value)

    written = records(capsys)
    assert [item["event"] for item in written] == ["example", value]
    assert written[0]["value"] == value


def test_set_up_twice_writes_each_record_once(capsys: pytest.CaptureFixture[str]) -> None:
    logger = structlog.stdlib.get_logger("vora_aip.example")
    configure_logging(settings_for("ERROR"))
    logger.info("hidden")
    configure_logging(settings_for("INFO"))

    logger.info("from_structlog")
    logging.getLogger("uvicorn.error").info("from uvicorn")

    assert [item["event"] for item in records(capsys)] == ["from_structlog", "from uvicorn"]


def test_pydantic_settings_logger_stays_off(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("VORA_AIP_ENVIRONMENT", "test")
    monkeypatch.setenv("VORA_AIP_LOG_LEVEL", "DEBUG")
    for name, value in DATABASE.items():
        monkeypatch.setenv(f"VORA_AIP_{name.upper()}", value)
    logging.getLogger("pydantic_settings").disabled = False
    configure_logging(load_settings())

    logging.getLogger("pydantic_settings").error(SECRET)

    assert records(capsys) == []


@pytest.mark.parametrize("source", ["structlog", "logging"])
def test_exception_shows_type_and_location_only(
    capsys: pytest.CaptureFixture[str], source: str
) -> None:
    configure_logging(settings_for())

    try:
        try:
            fail_with_secret()
        except ValueError as error:
            raise ExceptionGroup(SECRET, [error, KeyError(SECRET)]) from error
    except ExceptionGroup as group:
        if source == "structlog":
            structlog.stdlib.get_logger("vora_aip").exception("failed", error=group)
        else:
            logging.getLogger("vora_aip").exception("failed")

    [item] = records(capsys)
    assert SECRET not in json.dumps(item)
    assert item["event"] == "failed"
    assert [error["type"] for error in item["exception"]] == [
        "ExceptionGroup",
        "ValueError",
        "KeyError",
    ]
    location = item["exception"][1]["locations"][-1]
    assert "test_log_setup.py:" in location
    assert location.endswith(" in fail_with_secret")


def test_failed_background_task_does_not_show_its_message(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(settings_for())

    async def fail() -> None:
        fail_with_secret()

    async def leave_a_failed_task() -> None:
        task = asyncio.create_task(fail())
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        del task

    asyncio.run(leave_a_failed_task())

    [item] = records(capsys)
    assert item["event"] == "Task exception was never retrieved"
    assert item["exception"][0]["type"] == "ValueError"
    assert SECRET not in json.dumps(item)


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_failed_callback_does_not_show_its_arguments(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    configure_logging(settings_for(environment=environment))

    def callback(_: str) -> None:
        fail_with_secret()

    async def run_the_callback() -> None:
        asyncio.get_running_loop().call_soon(callback, SECRET)
        await asyncio.sleep(0)
        await asyncio.sleep(0)

    asyncio.run(run_the_callback())

    captured = capsys.readouterr()
    assert captured.err == ""
    [line] = captured.out.splitlines()
    assert "asyncio reported a problem. Details are withheld." in line
    assert "ValueError" in line
    assert " in fail_with_secret" in line
    assert SECRET not in line


@pytest.mark.parametrize("moment", ["start-up", "shutdown"])
def test_failed_start_up_or_shutdown_does_not_show_its_message(
    capsys: pytest.CaptureFixture[str], moment: str
) -> None:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if moment == "start-up":
            fail_with_secret()
        yield
        fail_with_secret()

    config = uvicorn.Config(FastAPI(lifespan=lifespan), lifespan="on")
    config.load()
    configure_logging(settings_for())

    async def start_and_stop() -> None:
        server_lifespan = LifespanOn(config)
        await server_lifespan.startup()
        assert server_lifespan.should_exit == (moment == "start-up")
        await server_lifespan.shutdown()

    asyncio.run(start_and_stop())

    written = records(capsys)
    assert "Application start-up or shutdown failed. Details are withheld." in [
        item["event"] for item in written
    ]
    assert SECRET not in json.dumps(written)


class FakeTransport(asyncio.Transport):
    """A connection that keeps the answer in memory."""

    def __init__(self) -> None:
        super().__init__({"peername": (CLIENT, 50000), "sockname": ("127.0.0.1", 8000)})
        self.answer = b""

    def write(self, data: bytes | bytearray | memoryview) -> None:
        self.answer += data

    def is_closing(self) -> bool:
        return False

    def close(self) -> None:
        """Do nothing: there is no real connection."""


def send_to_uvicorn(app: FastAPI, path: str, environment: str) -> bytes:
    """Send one request through Uvicorn's own request handling, without a network."""

    def create() -> FastAPI:
        configure_logging(settings_for("DEBUG", environment))
        return app

    async def send() -> bytes:
        state = ServerState()
        protocol = H11Protocol(uvicorn.Config(create, factory=True), state, {})
        transport = FakeTransport()
        protocol.connection_made(transport)
        request = f"GET {path} HTTP/1.1\r\nHost: example.test\r\nConnection: close\r\n\r\n"
        protocol.data_received(request.encode())
        await asyncio.gather(*state.tasks)
        protocol.connection_lost(None)
        return transport.answer

    return asyncio.run(send())


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_request_leaves_no_query_string_or_client_address(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    app = FastAPI()
    app.add_api_route("/example", lambda: "ok")

    answer = send_to_uvicorn(app, f"/example?value={SECRET}", environment)

    assert answer.startswith(b"HTTP/1.1 200")
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_failed_request_shows_type_and_location_only(
    capsys: pytest.CaptureFixture[str], environment: str
) -> None:
    app = FastAPI()
    app.add_api_route("/example", fail_with_secret)

    answer = send_to_uvicorn(app, f"/example?value={SECRET}", environment)

    assert answer.startswith(b"HTTP/1.1 500")
    captured = capsys.readouterr()
    assert captured.err == ""
    [line] = captured.out.splitlines()
    assert "uvicorn.error" in line
    assert "ValueError" in line
    assert " in fail_with_secret" in line
    assert SECRET not in line
    assert CLIENT not in line
