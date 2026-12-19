"""Create institutions, faculties and staff, with row-level security."""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

TABLES = ("institutions", "faculties", "staff")


def upgrade() -> None:
    op.execute(
        r"""
        CREATE TABLE vora_aip.institutions (
            institution_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            identifier text NOT NULL UNIQUE
                CHECK (length(identifier) <= 63 AND identifier ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
            name text NOT NULL CHECK (name ~ '\S'),
            time_zone text NOT NULL
                -- PostgreSQL raises an error here for a time zone that it does not know.
                CHECK ((timestamptz '2000-01-01 00:00+00' AT TIME ZONE time_zone) IS NOT NULL),
            is_simulated boolean NOT NULL,
            is_active boolean NOT NULL DEFAULT true
        )
        """
    )
    # The unique pairs of institution and key are the targets of later links. A link that holds
    # both can never point to a row of another institution.
    op.execute(
        r"""
        CREATE TABLE vora_aip.faculties (
            faculty_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            institution_id bigint NOT NULL REFERENCES vora_aip.institutions,
            name text NOT NULL CHECK (name ~ '\S'),
            UNIQUE (institution_id, faculty_id),
            UNIQUE (institution_id, name)
        )
        """
    )
    op.execute(
        r"""
        CREATE TABLE vora_aip.staff (
            staff_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            institution_id bigint NOT NULL REFERENCES vora_aip.institutions,
            -- Lower case only, so that two accounts never differ in capital letters alone.
            username text NOT NULL
                CHECK (username ~ '^\S+$' AND username = lower(username)),
            password_hash text CHECK (password_hash <> ''),
            full_name text NOT NULL CHECK (full_name ~ '\S'),
            role text NOT NULL CHECK (role IN ('staff', 'administrator')),
            is_active boolean NOT NULL DEFAULT true,
            row_version integer NOT NULL DEFAULT 1 CHECK (row_version > 0),
            UNIQUE (institution_id, staff_id),
            UNIQUE (institution_id, username)
        )
        """
    )
    for table in TABLES:
        op.execute(f"ALTER TABLE vora_aip.{table} ENABLE ROW LEVEL SECURITY")
        # Without FORCE, the owner of the table would see every row.
        op.execute(f"ALTER TABLE vora_aip.{table} FORCE ROW LEVEL SECURITY")
        # The setting is missing on a new connection and empty after a transaction that used it.
        # Both become NULL, which matches no row. The rule covers reading and writing.
        op.execute(
            f"""
            CREATE POLICY institution_isolation ON vora_aip.{table}
            USING (
                institution_id
                = nullif(current_setting('vora_aip.institution_id', true), '')::bigint
            )
            """
        )

    op.execute("GRANT USAGE ON SCHEMA vora_aip TO vora_aip_web")
    op.execute(
        "GRANT SELECT ON vora_aip.institutions, vora_aip.faculties, vora_aip.staff TO vora_aip_web"
    )
    # Accounts are made inactive and never deleted, and never move to another institution.
    op.execute(
        """
        GRANT INSERT (institution_id, username, password_hash, full_name, role, is_active),
            UPDATE (username, password_hash, full_name, role, is_active, row_version)
        ON vora_aip.staff TO vora_aip_web
        """
    )


def downgrade() -> None:
    # This deletes the rows of the three tables too.
    op.execute("DROP TABLE vora_aip.staff, vora_aip.faculties, vora_aip.institutions")
    op.execute("REVOKE USAGE ON SCHEMA vora_aip FROM vora_aip_web")
