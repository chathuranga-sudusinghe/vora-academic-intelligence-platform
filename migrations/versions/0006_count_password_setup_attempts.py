"""Count the attempts to set a password apart from the sign-in attempts."""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

SIGN_IN = "'network_address', 'user_name'"
SETUP = "'setup_network_address', 'setup_user_name'"


def _allow(kinds: str) -> None:
    op.execute(
        f"""
        ALTER TABLE vora_aip.sign_in_attempts
            DROP CONSTRAINT sign_in_attempts_kind_check,
            ADD CONSTRAINT sign_in_attempts_kind_check CHECK (kind IN ({kinds}))
        """
    )


def upgrade() -> None:
    _allow(f"{SIGN_IN}, {SETUP}")


def downgrade() -> None:
    # The old check refuses the new kinds. Row security hides the rows from a DELETE of the owner,
    # so this forgets every counted attempt, and all limits start again.
    op.execute("TRUNCATE vora_aip.sign_in_attempts")
    _allow(SIGN_IN)
