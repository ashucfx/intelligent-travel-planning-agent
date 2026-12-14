from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.models import Base
from app.database.repositories import TripRepository


def test_trip_and_itinerary_version_persist(tmp_path):
    database = tmp_path / "test-trips.sqlite"
    engine = create_engine(f"sqlite:///{database}")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    try:
        repository = TripRepository(session)
        trip = repository.create("trip-1", {"destination": "Lisbon"})
        state = {
            "itinerary": {"overview": "A suggested trip."},
            "research_sources": [{"url": "https://example.org"}],
            "validation": {"valid": True, "errors": [], "warnings": []},
            "approval_status": "pending",
        }
        repository.save_result(trip, state, "awaiting_approval")
        refreshed = repository.get("trip-1")
        assert refreshed is not None
        assert refreshed.status == "awaiting_approval"
        assert refreshed.research_data == state["research_sources"]
        assert len(refreshed.versions) == 1
        repository.save_result(refreshed, state, "approved")
        assert len(refreshed.versions) == 1
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()
