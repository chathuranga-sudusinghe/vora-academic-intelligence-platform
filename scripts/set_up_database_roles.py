"""Create or update the database roles, for local development only.

Roles belong to the whole PostgreSQL server, so they are created here and not in a migration. The
rights on a database belong to that database, so run this once for each one. It can run again at any
time, also to change the passwords. It signs in as the superuser ``postgres``. The settings and the
passwords come from the environment or from ``.env``. README.md has the command.
"""

import os
import sys
from collections.abc import Mapping
from typing import LiteralString

import psycopg
import structlog
from psycopg import sql

from vora_aip.config import (
    LOCAL_ENV_FILE,
    MigrationSettings,
    Settings,
    SettingsError,
    load_migration_settings,
    load_settings,
    load_superuser_settings,
)
from vora_aip.db.pool import connection_parameters
from vora_aip.log_setup import configure_logging

logger = structlog.stdlib.get_logger("vora_aip.scripts.set_up_database_roles")

OWNER = "vora_aip_owner"
MIGRATOR = "vora_aip_migrator"
WEB = "vora_aip_web"
LOOKUP = "vora_aip_lookup"
REVIEWER = "vora_aip_audit_reviewer"

DATABASES = ("vora_aip", "vora_aip_test")
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")

# A password hash is part of one statement, so the server must not write it to its log.
NO_STATEMENT_LOG = (
    "-c log_statement=none -c log_min_duration_statement=-1 -c log_min_duration_sample=-1"
    " -c log_transaction_sample_rate=0 -c log_min_error_statement=panic"
)

RESTRICTED = sql.SQL("NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS")


# Each query finds rights that this script never gives. They can only come from a change by hand.
# The rights on single tables come from the migrations, so they are not checked here.
UNEXPECTED: dict[str, LiteralString] = {
    "membership": """
        SELECT EXISTS (
            SELECT FROM pg_auth_members
            WHERE (member::regrole::text = ANY(%(roles)s) OR roleid::regrole::text = ANY(%(roles)s))
                AND NOT (
                    (roleid::regrole::text, member::regrole::text) IN (
                        ('vora_aip_owner', 'vora_aip_migrator'),
                        ('vora_aip_lookup', 'vora_aip_owner')
                    )
                    AND set_option AND NOT inherit_option AND NOT admin_option
                )
        )
    """,
    # This catalog covers the objects of every database of the server. The lookup role owns
    # the two functions of the migrations and nothing else.
    "ownership": """
        SELECT EXISTS (
            SELECT 1 FROM pg_shdepend
            WHERE refclassid = 'pg_authid'::regclass AND deptype = 'o'
                AND (
                    refobjid::regrole::text = ANY(%(no_objects)s)
                    OR refobjid = 'vora_aip_lookup'::regrole AND classid <> 'pg_proc'::regclass
                )
            UNION ALL
            SELECT 1 FROM pg_proc
            WHERE proowner = 'vora_aip_lookup'::regrole
                AND (pronamespace::regnamespace::text, proname, oidvectortypes(proargtypes))
                    NOT IN (
                        ('vora_aip', 'find_active_institution', 'text'),
                        ('vora_aip', 'find_session', 'bytea')
                    )
        )
    """,
    "right_to_create": """
        SELECT EXISTS (
            SELECT FROM unnest(%(no_create)s::name[]) AS role
            WHERE has_database_privilege(role, current_database()::text, 'CREATE, TEMPORARY')
                OR EXISTS (
                    SELECT FROM pg_namespace WHERE has_schema_privilege(role, oid, 'CREATE')
                )
        )
    """,
    "default_rights": "SELECT EXISTS (SELECT FROM pg_default_acl)",
    "role_settings": """
        SELECT EXISTS (
            SELECT FROM pg_db_role_setting
            WHERE setrole <> 0 AND setrole::regrole::text = ANY(%(roles)s)
        )
    """,
}


class UnexpectedRightsError(Exception):
    """A role has rights that this script never gives. The message names the kinds only."""


def find_problem(
    settings: Settings, migration: MigrationSettings, environment: Mapping[str, str]
) -> str | None:
    """Return why the roles cannot be set up with these settings, or nothing."""
    if settings.environment == "production":
        return "this script is for local development only"
    if settings.database_host not in LOCAL_HOSTS:
        return "VORA_AIP_DATABASE_HOST is not this machine"
    if settings.database_name not in DATABASES:
        return f"VORA_AIP_DATABASE_NAME is not one of: {', '.join(DATABASES)}"
    # The PostgreSQL client library reads these itself, and they can lead to another server.
    client_variables = sorted(name for name in environment if name.startswith("PG"))
    if client_variables:
        return f"these variables can change the connection: {', '.join(client_variables)}"
    if settings.database_user != WEB:
        return f"VORA_AIP_DATABASE_USER is not '{WEB}'"
    if migration.migration_user != MIGRATOR:
        return f"VORA_AIP_MIGRATION_USER is not '{MIGRATOR}'"
    return None


def set_role(connection: psycopg.Connection, name: str, password: str | None) -> None:
    """Create a role if it is missing, then set its attributes. Without a password, no login."""
    role = sql.Identifier(name)
    if not connection.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (name,)).fetchone():
        connection.execute(sql.SQL("CREATE ROLE {}").format(role))
    if password is None:
        login = sql.SQL("NOLOGIN PASSWORD NULL")
    else:
        # The server receives a hash, so the password itself cannot reach its log.
        hashed = connection.pgconn.encrypt_password(
            password.encode(), name.encode(), b"scram-sha-256"
        )
        login = sql.SQL("LOGIN PASSWORD {}").format(sql.Literal(hashed.decode()))
    connection.execute(sql.SQL("ALTER ROLE {} {} {}").format(role, RESTRICTED, login))


def set_rights(connection: psycopg.Connection, database: str) -> None:
    """Give the roles their rights on this database, and take the default ones from everyone."""
    owner, migrator, web, lookup = map(sql.Identifier, (OWNER, MIGRATOR, WEB, LOOKUP))
    name = sql.Identifier(database)
    for statement in (
        # The migration login works as the owner only after it asks for it.
        sql.SQL("GRANT {} TO {} WITH INHERIT FALSE, SET TRUE, ADMIN FALSE").format(owner, migrator),
        # A migration gives the functions that run before the institution is known to this role.
        sql.SQL("GRANT {} TO {} WITH INHERIT FALSE, SET TRUE, ADMIN FALSE").format(lookup, owner),
        sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(name),
        sql.SQL("GRANT CONNECT ON DATABASE {} TO {}, {}").format(name, migrator, web),
        sql.SQL("GRANT CREATE ON DATABASE {} TO {}").format(name, owner),
        # Alembic keeps its version table in this schema.
        sql.SQL("GRANT USAGE, CREATE ON SCHEMA public TO {}").format(owner),
    ):
        connection.execute(statement)

    # Before these roles existed, the superuser ran the first migration and owns its result.
    if connection.execute("SELECT to_regnamespace('vora_aip')").fetchone() != (None,):
        connection.execute(sql.SQL("ALTER SCHEMA vora_aip OWNER TO {}").format(owner))
    if connection.execute("SELECT to_regclass('public.alembic_version')").fetchone() != (None,):
        connection.execute(sql.SQL("ALTER TABLE public.alembic_version OWNER TO {}").format(owner))


def find_unexpected_rights(connection: psycopg.Connection) -> list[str]:
    """Return the kinds of rights that the roles have and should not have."""
    names = {
        "roles": [OWNER, MIGRATOR, WEB, LOOKUP, REVIEWER],
        "no_objects": [MIGRATOR, WEB, REVIEWER],
        "no_create": [MIGRATOR, WEB, LOOKUP, REVIEWER],
    }
    return [
        kind
        for kind, query in UNEXPECTED.items()
        if connection.execute(query, names).fetchone() != (False,)
    ]


def main() -> int:
    """Set up the roles in one transaction, so that a failure changes nothing."""
    try:
        settings = load_settings(LOCAL_ENV_FILE)
        migration = load_migration_settings(LOCAL_ENV_FILE)
        superuser = load_superuser_settings(LOCAL_ENV_FILE)
    except SettingsError as error:
        sys.stderr.write(f"{error}\n")  # it names the variables and never a value
        return 1
    configure_logging(settings)
    problem = find_problem(settings, migration, os.environ)
    if problem is not None:
        logger.error("database_roles_refused", reason=problem)
        return 1

    parameters = connection_parameters(settings)
    parameters |= {
        "user": "postgres",
        "password": superuser.password.get_secret_value(),
        "options": NO_STATEMENT_LOG,
    }
    try:
        with psycopg.connect(**parameters) as connection:
            set_role(connection, OWNER, None)
            set_role(connection, LOOKUP, None)
            set_role(connection, REVIEWER, None)
            set_role(connection, MIGRATOR, migration.migration_password.get_secret_value())
            set_role(connection, WEB, settings.database_password.get_secret_value())
            set_rights(connection, settings.database_name)
            found = find_unexpected_rights(connection)
            if found:
                raise UnexpectedRightsError(", ".join(found))  # this also undoes the changes
    except UnexpectedRightsError as error:
        logger.error("database_roles_have_unexpected_rights", kinds=str(error))
        return 1
    except psycopg.Error:
        # The log holds the type and the code locations only.
        logger.exception("database_roles_failed")
        return 1
    logger.info("database_roles_ready", database=settings.database_name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
