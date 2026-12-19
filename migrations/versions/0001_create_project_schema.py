"""Create the empty project schema."""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA vora_aip")


def downgrade() -> None:
    # Without CASCADE, PostgreSQL refuses to remove a schema that still holds something.
    op.execute("DROP SCHEMA vora_aip")
