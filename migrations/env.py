"""Run the migrations with the settings of the service. Alembic loads this file itself."""

from contextlib import suppress

import psycopg
from alembic import context
from alembic.util import CommandError
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

from vora_aip.config import LOCAL_ENV_FILE, load_migration_settings
from vora_aip.db.pool import connection_parameters
from vora_aip.log_setup import configure_logging

# The table that records the current revision stays outside the project schema, because a step back
# to the start removes that schema. It is named here, so that no search path can move it.
VERSION_TABLE_SCHEMA = "public"

# The migration login owns nothing itself. It works as the owner role, so that everything a
# migration creates belongs to a role that nobody can sign in with.
OPTIONS = "-c lock_timeout=5s -c role=vora_aip_owner"


def print_sql() -> None:
    """Print the SQL of the migrations for a review. It needs no settings and no database."""
    context.configure(dialect_name="postgresql", version_table_schema=VERSION_TABLE_SCHEMA)
    with context.begin_transaction():
        context.run_migrations()


def run_on_database() -> None:
    """Run the migrations in one transaction, so that a failure changes nothing."""
    # Set only when the alembic command runs. Tests give their own settings and keep their logging.
    if context.config.cmd_opts is not None:
        settings = load_migration_settings(LOCAL_ENV_FILE)
        configure_logging(settings)
    else:
        settings = context.config.attributes["settings"]

    def connect() -> psycopg.Connection:
        # A statement stops after waiting 5 seconds for a lock. A lock that a migration holds itself
        # still lasts until the end of its transaction. There is no statement timeout, because
        # changing a large table takes time.
        with suppress(psycopg.Error):
            return psycopg.connect(**connection_parameters(settings), options=OPTIONS)
        # The original error holds the password in one of its fields, so neither it nor its text is
        # shown.
        raise CommandError(
            "Could not connect to the database. Check that it runs, that its roles exist and that"
            " the settings are right. The log of the database can give the reason."
        )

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
