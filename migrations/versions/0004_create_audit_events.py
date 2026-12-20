"""Create the audit table. Events can be added, but never changed or deleted."""

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

# A short fixed name in lower case, such as "wrong_password". It keeps out sentences and most typed
# values, but it cannot tell a name of a field from a value that looks like one.
NAME = "[a-z]+(_[a-z]+)*"


def upgrade() -> None:
    # The columns hold no values of records. An issue that needs more adds a column for it.
    op.execute(
        f"""
        CREATE TABLE vora_aip.audit_events (
            audit_event_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            institution_id bigint NOT NULL REFERENCES vora_aip.institutions,
            -- The database sets the time and the login. The service has no right to these columns.
            occurred_at timestamptz NOT NULL DEFAULT statement_timestamp(),
            written_by text NOT NULL DEFAULT session_user,
            -- The signed-in person. Empty when nobody has proved who they are.
            actor_staff_id bigint,
            event text NOT NULL CHECK (event IN (
                'sign_in', 'sign_out',
                'setup_code_create', 'setup_code_use', 'setup_code_cancel',
                'account_create', 'account_change'
            )),
            outcome text NOT NULL CHECK (outcome IN ('succeeded', 'refused')),
            reason text CHECK (length(reason) <= 63 AND reason ~ '^{NAME}$'),
            -- No link to the record, because the event must remain after the record is deleted.
            record_type text CHECK (record_type IN ('staff')),
            record_key bigint,
            -- A missing name becomes a space here, which the pattern refuses. A name that holds a
            -- comma would look like two names, so the number of names is compared too.
            changed_fields text[] CHECK (
                array_to_string(changed_fields, ',', ' ') ~ '^{NAME}(,{NAME})*$'
                AND cardinality(changed_fields)
                    = cardinality(string_to_array(array_to_string(changed_fields, ',', ' '), ','))
            ),
            request_id uuid,
            CHECK ((outcome = 'refused') = (reason IS NOT NULL)),
            CHECK ((record_type IS NULL) = (record_key IS NULL)),
            -- Only a refusal may concern an unknown account.
            CHECK (outcome = 'refused' OR record_key IS NOT NULL),
            CHECK (
                written_by <> 'vora_aip_web'
                OR request_id IS NOT NULL AND (outcome = 'refused' OR actor_staff_id IS NOT NULL)
            ),
            FOREIGN KEY (institution_id, actor_staff_id)
                REFERENCES vora_aip.staff (institution_id, staff_id)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX audit_events_by_time
        ON vora_aip.audit_events (institution_id, occurred_at)
        """
    )
    op.execute("ALTER TABLE vora_aip.audit_events ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE vora_aip.audit_events FORCE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY institution_isolation ON vora_aip.audit_events
        TO vora_aip_owner, vora_aip_web, vora_aip_audit_reviewer
        USING (
            institution_id
            = nullif(current_setting('vora_aip.institution_id', true), '')::bigint
        )
        """
    )

    # No runtime role has a right to change events. This trigger also stops the owner and the
    # superuser from doing it by mistake. Row security does not apply to TRUNCATE. The trigger runs
    # once for each statement, so it answers with an error even when no row matches.
    op.execute(
        """
        CREATE FUNCTION vora_aip.protect_audit_events() RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, pg_temp
        AS $$
        BEGIN
            RAISE EXCEPTION 'audit events cannot be changed or deleted'
                USING ERRCODE = 'object_not_in_prerequisite_state';
        END
        $$
        """
    )
    op.execute("REVOKE ALL ON FUNCTION vora_aip.protect_audit_events() FROM PUBLIC")
    op.execute(
        """
        CREATE TRIGGER protect BEFORE UPDATE OR DELETE OR TRUNCATE ON vora_aip.audit_events
        FOR EACH STATEMENT EXECUTE FUNCTION vora_aip.protect_audit_events()
        """
    )

    # The service adds events and cannot read them back, not even with RETURNING.
    op.execute(
        """
        GRANT INSERT (
            institution_id, actor_staff_id, event, outcome, reason, record_type, record_key,
            changed_fields, request_id
        )
        ON vora_aip.audit_events TO vora_aip_web
        """
    )
    op.execute("GRANT USAGE ON SCHEMA vora_aip TO vora_aip_audit_reviewer")
    op.execute("GRANT SELECT ON vora_aip.audit_events TO vora_aip_audit_reviewer")


def downgrade() -> None:
    # This deletes every audit event too.
    op.execute("DROP TABLE vora_aip.audit_events")
    op.execute("DROP FUNCTION vora_aip.protect_audit_events()")
    op.execute("REVOKE USAGE ON SCHEMA vora_aip FROM vora_aip_audit_reviewer")
