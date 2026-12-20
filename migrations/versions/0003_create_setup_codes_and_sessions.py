"""Create set-up codes, sessions and the two functions that run before the institution is known."""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

TABLES = ("staff_setup_codes", "staff_sessions")
FUNCTIONS = ("find_active_institution(text)", "find_session(bytea)")
TRIGGER_FUNCTIONS = ("protect_setup_code()", "protect_session()")

# The clock of the statement is used, because now() stands still during a transaction.
WITHIN_LIMITS = """
    {row}.signed_in_at > statement_timestamp() - interval '8 hours'
    AND {row}.last_seen_at > statement_timestamp() - interval '30 minutes'
"""


def upgrade() -> None:
    # Both tables hold SHA-256 hashes. The code and the session ID never reach the database.
    op.execute(
        """
        CREATE TABLE vora_aip.staff_setup_codes (
            staff_setup_code_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            institution_id bigint NOT NULL,
            staff_id bigint NOT NULL,
            code_hash bytea NOT NULL CHECK (octet_length(code_hash) = 32),
            -- Empty when the maintenance command made the code.
            created_by bigint,
            created_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL CHECK (
                expires_at > created_at AND expires_at <= created_at + interval '24 hours'
            ),
            used_at timestamptz CHECK (used_at <= expires_at),
            cancelled_at timestamptz,
            CHECK (used_at IS NULL OR cancelled_at IS NULL),
            FOREIGN KEY (institution_id, staff_id)
                REFERENCES vora_aip.staff (institution_id, staff_id),
            FOREIGN KEY (institution_id, created_by)
                REFERENCES vora_aip.staff (institution_id, staff_id)
        )
        """
    )
    # An expired code still counts as open here, so it is cancelled before a new one is made.
    op.execute(
        """
        CREATE UNIQUE INDEX staff_setup_codes_one_open_code
        ON vora_aip.staff_setup_codes (institution_id, staff_id)
        WHERE used_at IS NULL AND cancelled_at IS NULL
        """
    )
    op.execute(
        """
        CREATE TABLE vora_aip.staff_sessions (
            staff_session_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            institution_id bigint NOT NULL,
            staff_id bigint NOT NULL,
            session_hash bytea NOT NULL UNIQUE CHECK (octet_length(session_hash) = 32),
            signed_in_at timestamptz NOT NULL DEFAULT now(),
            last_seen_at timestamptz NOT NULL DEFAULT now() CHECK (last_seen_at >= signed_in_at),
            ended_at timestamptz CHECK (ended_at >= signed_in_at),
            FOREIGN KEY (institution_id, staff_id)
                REFERENCES vora_aip.staff (institution_id, staff_id)
        )
        """
    )
    # To end all sessions of one account.
    op.execute(
        """
        CREATE INDEX staff_sessions_open
        ON vora_aip.staff_sessions (institution_id, staff_id)
        WHERE ended_at IS NULL
        """
    )
    for table in TABLES:
        op.execute(f"ALTER TABLE vora_aip.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE vora_aip.{table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY institution_isolation ON vora_aip.{table}
            TO vora_aip_owner, vora_aip_web
            USING (
                institution_id
                = nullif(current_setting('vora_aip.institution_id', true), '')::bigint
            )
            """
        )

    # The lookup role below has rules of its own. Several rules are joined with OR, so the rule of
    # the institution must not apply to it.
    for table in ("institutions", "faculties", "staff"):
        op.execute(
            f"""
            ALTER POLICY institution_isolation ON vora_aip.{table}
            TO vora_aip_owner, vora_aip_web
            """
        )

    # These two triggers keep a closed code and a session that is over as they are, also when the
    # code of the service has a fault. The database sets the times itself.
    op.execute(
        """
        CREATE FUNCTION vora_aip.protect_setup_code() RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, pg_temp
        AS $$
        BEGIN
            IF OLD.used_at IS NOT NULL OR OLD.cancelled_at IS NOT NULL THEN
                RAISE EXCEPTION 'this set-up code is closed'
                    USING ERRCODE = 'object_not_in_prerequisite_state';
            END IF;
            IF NEW.used_at IS NOT NULL THEN
                -- A check on the table refuses this time when the code has expired.
                NEW.used_at := statement_timestamp();
            END IF;
            IF NEW.cancelled_at IS NOT NULL THEN
                NEW.cancelled_at := statement_timestamp();
            END IF;
            RETURN NEW;
        END
        $$
        """
    )
    op.execute(
        f"""
        CREATE FUNCTION vora_aip.protect_session() RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, pg_temp
        AS $$
        BEGIN
            IF OLD.ended_at IS NOT NULL THEN
                RAISE EXCEPTION 'this session has ended'
                    USING ERRCODE = 'object_not_in_prerequisite_state';
            END IF;
            IF NEW.ended_at IS NOT NULL THEN
                NEW.ended_at := statement_timestamp();
                NEW.last_seen_at := OLD.last_seen_at;
            ELSIF {WITHIN_LIMITS.format(row="OLD")} THEN
                NEW.last_seen_at := statement_timestamp();
            ELSE
                RAISE EXCEPTION 'this session has expired'
                    USING ERRCODE = 'object_not_in_prerequisite_state';
            END IF;
            RETURN NEW;
        END
        $$
        """
    )
    for table, function in zip(TABLES, TRIGGER_FUNCTIONS, strict=True):
        op.execute(f"REVOKE ALL ON FUNCTION vora_aip.{function} FROM PUBLIC")
        op.execute(
            f"""
            CREATE TRIGGER protect BEFORE UPDATE ON vora_aip.{table}
            FOR EACH ROW EXECUTE FUNCTION vora_aip.{function}
            """
        )

    # The web login cannot choose the time of a sign-in, and cannot delete or move a row.
    op.execute(
        """
        GRANT SELECT,
            INSERT (institution_id, staff_id, code_hash, created_by, expires_at),
            UPDATE (used_at, cancelled_at)
        ON vora_aip.staff_setup_codes TO vora_aip_web
        """
    )
    op.execute(
        """
        GRANT SELECT,
            INSERT (institution_id, staff_id, session_hash),
            UPDATE (last_seen_at, ended_at)
        ON vora_aip.staff_sessions TO vora_aip_web
        """
    )

    # The owner of the two functions sees the rows of every institution, but only the active ones
    # and only these columns. Nobody can sign in with it.
    op.execute("GRANT USAGE ON SCHEMA vora_aip TO vora_aip_lookup")
    op.execute(
        """
        GRANT SELECT (institution_id, identifier, is_active)
        ON vora_aip.institutions TO vora_aip_lookup
        """
    )
    op.execute(
        "GRANT SELECT (institution_id, staff_id, is_active) ON vora_aip.staff TO vora_aip_lookup"
    )
    op.execute(
        """
        GRANT SELECT (
            institution_id, staff_id, session_hash, signed_in_at, last_seen_at, ended_at
        )
        ON vora_aip.staff_sessions TO vora_aip_lookup
        """
    )
    for table, condition in (
        ("institutions", "is_active"),
        ("staff", "is_active"),
        ("staff_sessions", "ended_at IS NULL"),
    ):
        op.execute(
            f"""
            CREATE POLICY lookup ON vora_aip.{table}
            FOR SELECT TO vora_aip_lookup USING ({condition})
            """
        )

    # The functions repeat these conditions, so that they do not depend on the policies alone.
    op.execute(
        """
        CREATE FUNCTION vora_aip.find_active_institution(wanted_identifier text)
        RETURNS bigint
        LANGUAGE sql STABLE SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp
        AS $$
            SELECT i.institution_id
            FROM vora_aip.institutions AS i
            WHERE i.identifier = wanted_identifier AND i.is_active
        $$
        """
    )
    op.execute(
        f"""
        CREATE FUNCTION vora_aip.find_session(wanted_hash bytea)
        RETURNS TABLE (institution_id bigint, staff_id bigint)
        LANGUAGE sql STABLE SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp
        AS $$
            SELECT s.institution_id, s.staff_id
            FROM vora_aip.staff_sessions AS s
            JOIN vora_aip.staff AS a
                ON a.institution_id = s.institution_id AND a.staff_id = s.staff_id
            JOIN vora_aip.institutions AS i ON i.institution_id = s.institution_id
            WHERE s.session_hash = wanted_hash
                AND s.ended_at IS NULL
                AND {WITHIN_LIMITS.format(row="s")}
                AND a.is_active
                AND i.is_active
        $$
        """  # noqa: S608  # fixed text only
    )
    # A function can be given only to a role that may create in the schema, so that right is lent.
    op.execute("GRANT CREATE ON SCHEMA vora_aip TO vora_aip_lookup")
    for function in FUNCTIONS:
        # Everyone may run a new function, until this line.
        op.execute(f"REVOKE ALL ON FUNCTION vora_aip.{function} FROM PUBLIC, vora_aip_owner")
        op.execute(f"GRANT EXECUTE ON FUNCTION vora_aip.{function} TO vora_aip_web")
        op.execute(f"ALTER FUNCTION vora_aip.{function} OWNER TO vora_aip_lookup")
    op.execute("REVOKE CREATE ON SCHEMA vora_aip FROM vora_aip_lookup")


def downgrade() -> None:
    # This deletes the rows of the two tables too.
    for function in FUNCTIONS:
        op.execute(f"DROP FUNCTION vora_aip.{function}")
    op.execute("DROP TABLE vora_aip.staff_sessions, vora_aip.staff_setup_codes")
    for function in TRIGGER_FUNCTIONS:
        op.execute(f"DROP FUNCTION IF EXISTS vora_aip.{function}")
    for table in ("institutions", "faculties", "staff"):
        op.execute(f"ALTER POLICY institution_isolation ON vora_aip.{table} TO PUBLIC")
    op.execute("DROP POLICY lookup ON vora_aip.staff")
    op.execute("DROP POLICY lookup ON vora_aip.institutions")
    op.execute(
        """
        REVOKE SELECT (institution_id, staff_id, is_active)
        ON vora_aip.staff FROM vora_aip_lookup
        """
    )
    op.execute(
        """
        REVOKE SELECT (institution_id, identifier, is_active)
        ON vora_aip.institutions FROM vora_aip_lookup
        """
    )
    op.execute("REVOKE USAGE ON SCHEMA vora_aip FROM vora_aip_lookup")
