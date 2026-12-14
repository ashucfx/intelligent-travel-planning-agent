"""Persist actual LangGraph node progress on trips."""

from alembic import op
import sqlalchemy as sa

revision = "0002_workflow_stage"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "trips",
        sa.Column("workflow_stage", sa.String(length=40), nullable=False, server_default="queued"),
    )


def downgrade() -> None:
    op.drop_column("trips", "workflow_stage")
