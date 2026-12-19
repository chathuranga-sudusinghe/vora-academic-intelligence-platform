"""Run the migrations with the settings of the service. Alembic loads this file itself."""

import psycopg
from alembic import context
from alembic.util import CommandError
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from vora_aip.config import load_settings
from vora_aip.db.pool import connection_parameters
from vora_aip.log_setup import configure_logging

# The table that records the current revision stays outside the project schema, because a step back
# to the start removes that schema. It is named here, so that no search path can move it.
VERSION_TABLE_SCHEMA = "public"


def print_sql() -> None:
    """Print the SQL of the migrations for a review. It needs no settings and no database."""
    context.configure(dialect_name="postgresql", version_table_schema=VERSION_TABLE_SCHEMA)
    with context.begin_transaction():
        context.run_migrations()


def run_on_database() -> None:
    """Run the migrations in one transaction, so that a failure changes nothing."""
    settings = load_settings()
    # Set only when the alembic command runs. Tests keep their own logging.
    if context.config.cmd_opts is not None:
        configure_logging(settings)

    def connect() -> psycopg.Connection:
        # A statement stops after waiting 5 seconds for a lock. A lock that a migration holds itself
        # still lasts until the end of its transaction. There is no statement timeout, because
        # changing a large table takes time.
        try:
            return psycopg.connect(**connection_parameters(settings), options="-c lock_timeout=5s")
        except psycopg.Error as error:
            reason = str(error)
        # The original error holds the password in one of its fields, so it is not attached. Its
        # text names the host and the user only.
        raise CommandError(f"Could not connect to the database: {reason}")

    # The connection is made above, so the password never becomes part of an address.
    engine = create_engine("postgresql+psycopg://", creator=connect, poolclass=NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, version_table_schema=VERSION_TABLE_SCHEMA)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    print_sql()
else:
    run_on_database()
