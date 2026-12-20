"""Create the table that counts sign-in attempts, so that all copies of the service share it."""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE vora_aip.sign_in_attempts (
            institution_id bigint NOT NULL REFERENCES vora_aip.institutions,
            kind text NOT NULL CHECK (kind IN ('network_address', 'user_name')),
            -- SHA-256 of the address or the typed user name. The text never reaches the database.
            -- Someone who can read the hash can still test guesses, so it is personal data.
            subject_hash bytea NOT NULL CHECK (octet_length(subject_hash) = 32),
            attempts integer NOT NULL CHECK (attempts >= 0),
            window_ends_at timestamptz NOT NULL,
            PRIMARY KEY (institution_id, kind, subject_hash)
        )
        """
    )
    # To delete the rows whose window is over.
    op.execute(
        """
        CREATE INDEX sign_in_attempts_by_end
        ON vora_aip.sign_in_attempts (institution_id, window_ends_at)
        """
    )
    op.execute("ALTER TABLE vora_aip.sign_in_attempts ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE vora_aip.sign_in_attempts FORCE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY institution_isolation ON vora_aip.sign_in_attempts
        TO vora_aip_owner, vora_aip_web
        USING (
            institution_id
            = nullif(current_setting('vora_aip.institution_id', true), '')::bigint
        )
        """
    )
    op.execute(
        """
        GRANT SELECT, INSERT, DELETE, UPDATE (attempts, window_ends_at)
        ON vora_aip.sign_in_attempts TO vora_aip_web
        """
    )


def downgrade() -> None:
    # This forgets every counted attempt, so the limits start again.
    op.execute("DROP TABLE vora_aip.sign_in_attempts")
