"""Logging for the whole process: one line for each record, on standard output.

The line is readable text in the ``local`` environment and JSON in every other one. Both leave out
the same private details.

Application code gets its logger with ``structlog.stdlib.get_logger(__name__)``. Never put a secret,
personal data or the text of an exception in a log message or field: nothing here can detect it.
"""

import contextlib
import errno
import json
import logging
import os
import sys
import traceback
from collections import deque
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any, TextIO

import structlog
from structlog.typing import EventDict, Processor, WrappedLogger

from vora_aip.config import CommonSettings

type Renderer = Callable[[WrappedLogger, str, EventDict], str]

MAX_EXCEPTIONS = 10
MAX_LOCATIONS = 50
MAX_READABLE_LOCATIONS = 3

# The messages of asyncio can hold the arguments of a failed callback. These two are always safe.
SAFE_ASYNCIO_MESSAGES = (
    "Task exception was never retrieved",
    "Future exception was never retrieved",
)


def _type_name(error: BaseException) -> str:
    kind = type(error)
    name = kind.__qualname__
    return name if kind.__module__ == "builtins" else f"{kind.__module__}.{name}"


def _without_text(value: object) -> object:
    """Replace an exception with its type.

    An error of the operating system, such as a port already in use, also gets the system's own
    fixed description of its code. That description never holds a value.
    """
    if not isinstance(value, BaseException):
        return value
    number = value.errno if isinstance(value, OSError) else None
    if number is not None and number in errno.errorcode:
        return f"{os.strerror(number)} ({_type_name(value)}, {errno.errorcode[number]})"
    return _type_name(value)


def _clean_argument(value: object) -> object:
    """Replace an exception, also when it is an item of a mapping, a list or a tuple."""
    if isinstance(value, Mapping):
        return {key: _without_text(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_without_text(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_without_text(item) for item in value)
    return _without_text(value)


class _Described(list[dict[str, Any]]):
    """The description of an exception, so that it is never mistaken for an ordinary field."""


def _describe_exception(error: BaseException) -> _Described:
    """Return the type and code locations of an exception and of those behind it.

    Messages, notes and local variables are left out, because they can hold submitted values.
    """
    described = _Described()
    seen: set[int] = set()
    waiting = deque([error])
    while waiting and len(described) < MAX_EXCEPTIONS:
        current = waiting.popleft()
        if id(current) in seen:
            continue
        seen.add(id(current))

        # The last locations are kept, because they are the closest to the failure.
        locations = deque(
            (
                f"{frame.f_code.co_filename}:{line} in {frame.f_code.co_qualname}"
                for frame, line in traceback.walk_tb(current.__traceback__)
            ),
            maxlen=MAX_LOCATIONS,
        )
        described.append({"type": _type_name(current), "locations": list(locations)})

        if isinstance(current, BaseExceptionGroup):
            waiting.extend(current.exceptions)
        if current.__cause__ is not None:
            waiting.append(current.__cause__)
        elif current.__context__ is not None and not current.__suppress_context__:
            waiting.append(current.__context__)
    return described


def _render_exception(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    """Replace ``exc_info`` with a description that holds no values."""
    exc_info = event_dict.pop("exc_info", None)
    if isinstance(exc_info, tuple):
        error = exc_info[1]
    elif isinstance(exc_info, BaseException):
        error = exc_info
    else:
        error = sys.exception() if exc_info else None

    if error is not None:
        event_dict["exception"] = _describe_exception(error)
    return event_dict


def _withhold_exception_text(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    """Remove exception text that a library writes into an ordinary message."""
    message = str(event_dict["event"])
    if event_dict["logger"] == "asyncio":
        first_line = message.partition("\n")[0]
        event_dict["event"] = (
            first_line
            if first_line in SAFE_ASYNCIO_MESSAGES
            else "asyncio reported a problem. Details are withheld."
        )
    elif "Traceback (most recent call last)" in message:
        # Starlette sends a failed start-up or shutdown to Uvicorn as a traceback in plain text.
        event_dict["event"] = (
            "Application start-up or shutdown failed. Details are withheld."
            if event_dict["logger"] == "uvicorn.error"
            else "A traceback was logged as text. Details are withheld."
        )
    return event_dict


def _clean_arguments(_: WrappedLogger, __: str, event_dict: EventDict) -> EventDict:
    """Replace exceptions among the arguments of a message before they become text."""
    if "positional_args" in event_dict:
        event_dict["positional_args"] = tuple(map(_clean_argument, event_dict["positional_args"]))
    return event_dict


def _to_json_value(value: object) -> str:
    """Convert a value that JSON does not know. An exception gives its type only."""
    return str(_without_text(value))


def _to_json(value: object) -> str:
    """Return strict JSON, with NaN and the infinities written as text."""
    try:
        return json.dumps(value, allow_nan=False, default=_to_json_value)
    except ValueError:
        text = json.dumps(value, default=_to_json_value)
        return json.dumps(json.loads(text, parse_constant=str))


def _render_json(_: WrappedLogger, __: str, event_dict: EventDict) -> str:
    """Return one line for a log system."""
    return _to_json(event_dict)


def _readable(value: object) -> str:
    """Return a value as text without line breaks or terminal control characters."""
    encoded = _to_json(value)
    plain = json.loads(encoded)
    return plain if isinstance(plain, str) and plain.isprintable() else encoded


def _readable_exception(described: _Described) -> str:
    """Return each exception with its last locations. The JSON format holds all of them."""
    return "; ".join(
        " > ".join([error["type"], *error["locations"][-MAX_READABLE_LOCATIONS:]])
        for error in described
    )


def _render_readable(_: WrappedLogger, __: str, event_dict: EventDict) -> str:
    """Return one line for a person: time, level, event, fields and logger."""
    time = event_dict.pop("timestamp")[11:19]  # from the ISO form, always in UTC
    level = _readable(event_dict.pop("level").upper())
    event = _readable(event_dict.pop("event"))
    logger = _readable(event_dict.pop("logger"))
    if isinstance(event_dict.get("exception"), _Described):
        event_dict["exception"] = _readable_exception(event_dict["exception"])
    fields = [f"{_readable(name)}={_readable(value)}" for name, value in event_dict.items()]
    return "  ".join([f"{time}Z", f"{level:<8}", event, *fields, f"[{logger}]"])


class _SafeFormatter(structlog.stdlib.ProcessorFormatter):
    """Format a record after replacing exceptions in its message and arguments."""

    def format(self, record: logging.LogRecord) -> str:
        # A copy is changed, so that other handlers still get the original record.
        record = logging.makeLogRecord(record.__dict__)
        record.msg = _without_text(record.msg)
        if isinstance(record.args, Mapping):
            record.args = {key: _without_text(value) for key, value in record.args.items()}
        elif record.args:
            record.args = tuple(map(_clean_argument, record.args))
        return super().format(record)


class _SafeHandler(logging.StreamHandler[TextIO]):
    """Write to standard output, and enforce the levels whatever another library configured."""

    def __init__(self, level: int, library_level: int, renderer: Renderer) -> None:
        super().__init__(sys.stdout)
        self._renderer = renderer
        self._own_level = level
        self._library_level = library_level

    def filter(self, record: logging.LogRecord) -> bool | logging.LogRecord:
        own = record.name == "vora_aip" or record.name.startswith("vora_aip.")
        if record.levelno < (self._own_level if own else self._library_level):
            return False
        return super().filter(record)

    def emit(self, record: logging.LogRecord) -> None:
        """Write one line. A failure never reaches the code that logs, and shows no values."""
        try:
            line = self.format(record)
        except Exception:
            line = self._withheld(record)

        # When the output itself fails, there is nowhere left to report it.
        with contextlib.suppress(Exception):
            try:
                self.stream.write(line + self.terminator)
            except UnicodeEncodeError:
                self.stream.write(self._withheld(record) + self.terminator)
            self.flush()

    def _withheld(self, record: logging.LogRecord) -> str:
        report: EventDict = {
            "event": "A log record could not be written. Details are withheld.",
            "level": "error",
            "logger": record.name,
            "timestamp": datetime.now(UTC).isoformat(),
        }
        return self._renderer(None, "error", report)


def configure_logging(settings: CommonSettings) -> None:
    """Send the log records of the process through one output. It can be called again.

    It replaces the handlers of the root logger and of Uvicorn. A handler that another library adds
    to its own logger is left alone.
    """
    level = logging.getLevelNamesMapping()[settings.log_level]
    # The debug records of other libraries can hold request or connection details.
    library_level = max(level, logging.INFO)

    shared: list[Processor] = [
        # The request ID, during a request.
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
    ]
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            *shared,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
    )

    renderer: Renderer = _render_readable if settings.environment == "local" else _render_json
    handler = _SafeHandler(level, library_level, renderer)
    handler.setFormatter(
        _SafeFormatter(
            foreign_pre_chain=[*shared, _withhold_exception_text],
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                # These run here, and not in the list above, so that a failure stays in the handler.
                _clean_arguments,
                structlog.stdlib.PositionalArgumentsFormatter(),
                _render_exception,
                renderer,
            ],
        )
    )

    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(library_level)
    logging.getLogger("vora_aip").setLevel(level)

    # Uvicorn sets up its own handlers before it creates the application. Its records go to the
    # handler above instead.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.asgi"):
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger.propagate = True
        logger.setLevel(library_level)

    # The access log holds client addresses and query strings. Uvicorn skips it when it has no
    # handler, and turning it off stops every other record.
    access = logging.getLogger("uvicorn.access")
    access.handlers.clear()
    access.propagate = False
    access.disabled = True
