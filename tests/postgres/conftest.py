"""Set-up for the tests that need PostgreSQL.

They change the schema of the database they run on, so they accept the test database only. Without
``VORA_AIP_DATABASE_NAME`` they are skipped, so the normal ``pytest`` command needs no database.
"""

import os
from collections.abc import Callable, Mapping

import pytest

from vora_aip.config import Settings, load_settings

TEST_DATABASE = "vora_aip_test"
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")


type Refusal = Callable[[Settings, Mapping[str, str]], str | None]


def find_refusal(settings: Settings, environment: Mapping[str, str]) -> str | None:
    """Return why the tests must not run with these settings, or nothing."""
    # The PostgreSQL client library reads these itself. PGHOSTADDR, for example, replaces the
    # address of the host in the settings.
    client_variables = sorted(name for name in environment if name.startswith("PG"))
    if client_variables:
        return f"these variables can change the connection: {', '.join(client_variables)}"
    if settings.environment != "test":
        return "VORA_AIP_ENVIRONMENT is not 'test'"
    if settings.database_name != TEST_DATABASE:
        return f"VORA_AIP_DATABASE_NAME is not '{TEST_DATABASE}'"
    if settings.database_host not in LOCAL_HOSTS:
        return "VORA_AIP_DATABASE_HOST is not this machine"
    return None


@pytest.fixture
def refusal() -> Refusal:
    """Give the check itself to its own tests, which need no database."""
    return find_refusal


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Return the settings of the test database, or stop before anything connects."""
    if "VORA_AIP_DATABASE_NAME" not in os.environ:
        pytest.skip("needs PostgreSQL: VORA_AIP_DATABASE_NAME is not set")
    loaded = load_settings()
    reason = find_refusal(loaded, os.environ)
    if reason is not None:
        pytest.exit(f"Refused to run the database tests: {reason}", returncode=1)
    return loaded
