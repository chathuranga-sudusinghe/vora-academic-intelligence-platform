"""Set-up shared by the unit tests."""

import logging
from collections.abc import Iterator

import pytest
import structlog


def all_loggers() -> list[logging.Logger]:
    """Return the root logger and every named logger that exists now."""
    named = logging.getLogger().manager.loggerDict.values()
    return [logging.getLogger(), *(item for item in named if isinstance(item, logging.Logger))]


@pytest.fixture(autouse=True)
def restore_logging(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Put the logging of the test process back after each test."""
    # Uvicorn's set-up would otherwise close the handlers that pytest itself uses, and leave its
    # own level name behind.
    monkeypatch.setattr("logging.config._clearExistingHandlers", lambda: None)
    monkeypatch.setattr("logging._levelToName", dict(logging._levelToName))
    monkeypatch.setattr("logging._nameToLevel", dict(logging._nameToLevel))

    saved = {
        item: (item.handlers[:], item.level, item.propagate, item.disabled)
        for item in all_loggers()
    }
    logger_class = logging.getLoggerClass()
    structlog_settings = structlog.get_config() if structlog.is_configured() else None
    yield
    for item in all_loggers():
        # A logger that the test created gets the values of a new logger.
        handlers, level, propagate, disabled = saved.get(item, ([], logging.NOTSET, True, False))
        item.handlers[:] = handlers
        item.setLevel(level)
        item.propagate = propagate
        item.disabled = disabled
    structlog.reset_defaults()
    if structlog_settings is not None:
        structlog.configure(**structlog_settings)
    logging.setLoggerClass(logger_class)
