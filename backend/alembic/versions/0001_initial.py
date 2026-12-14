"""Create trip and itinerary version tables."""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trips",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("request_data", sa.JSON(), nullable=False),
        sa.Column("itinerary_data", sa.JSON(), nullable=True),
        sa.Column("research_data", sa.JSON(), nullable=True),
        sa.Column("validation_data", sa.JSON(), nullable=True),
        sa.Column("approval_status", sa.String(length=32), nullable=False),
        sa.Column("email_status", sa.String(length=64), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_trips_status", "trips", ["status"])
    op.create_table(
        "itinerary_versions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("trip_id", sa.String(length=36), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("itinerary_data", sa.JSON(), nullable=False),
        sa.Column("validation_data", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_itinerary_versions_trip_id", "itinerary_versions", ["trip_id"])


def downgrade() -> None:
    op.drop_index("ix_itinerary_versions_trip_id", table_name="itinerary_versions")
    op.drop_table("itinerary_versions")
    op.drop_index("ix_trips_status", table_name="trips")
    op.drop_table("trips")
