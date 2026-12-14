"""Database access functions for travel workflows."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import ItineraryVersionRecord, TripRecord


class TripRepository:
    """Persistence operations scoped to one SQLAlchemy session."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, trip_id: str, request_data: dict) -> TripRecord:
        record = TripRecord(id=trip_id, request_data=request_data)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def get(self, trip_id: str) -> TripRecord | None:
        return self.session.get(TripRecord, trip_id)

    def save_result(self, trip: TripRecord, state: dict, status: str) -> None:
        trip.status = status
        next_itinerary = state.get("itinerary")
        itinerary_changed = next_itinerary is not None and next_itinerary != trip.itinerary_data
        trip.itinerary_data = next_itinerary
        trip.research_data = state.get("research_sources", [])
        trip.validation_data = state.get("validation")
        trip.approval_status = state.get("approval_status", "pending")
        trip.error_message = state.get("error")
        if itinerary_changed:
            version = len(trip.versions) + 1
            trip.versions.append(ItineraryVersionRecord(
                version=version,
                itinerary_data=trip.itinerary_data,
                validation_data=trip.validation_data or {},
            ))
        self.session.commit()

    def list_all(self) -> list[TripRecord]:
        return list(self.session.scalars(select(TripRecord)).all())
