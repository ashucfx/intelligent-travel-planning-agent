"""Persisted travel request and workflow records."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class TripRecord(Base):
    __tablename__ = "trips"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    workflow_stage: Mapped[str] = mapped_column(String(40), default="queued", nullable=False)
    request_data: Mapped[dict] = mapped_column(JSON)
    itinerary_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    research_data: Mapped[list | None] = mapped_column(JSON, nullable=True)
    validation_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    approval_status: Mapped[str] = mapped_column(String(32), default="pending")
    email_status: Mapped[str] = mapped_column(String(64), default="not_requested")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
    versions: Mapped[list["ItineraryVersionRecord"]] = relationship(back_populates="trip", cascade="all, delete-orphan")


class ItineraryVersionRecord(Base):
    __tablename__ = "itinerary_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    version: Mapped[int] = mapped_column()
    itinerary_data: Mapped[dict] = mapped_column(JSON)
    validation_data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    trip: Mapped[TripRecord] = relationship(back_populates="versions")
