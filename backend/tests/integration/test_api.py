from fastapi.testclient import TestClient

from app.api.main import app
from app.database.models import Base
from app.database.session import engine


def test_health_endpoint_reports_database():
    Base.metadata.create_all(engine)
    with TestClient(app) as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_create_trip_rejects_invalid_request():
    Base.metadata.create_all(engine)
    body = {
        "origin": "Boston", "destination": "Lisbon", "start_date": "2027-05-03",
        "end_date": "2027-05-01", "travellers": 0, "budget": -50,
    }
    with TestClient(app) as client:
        response = client.post("/api/v1/trips", json=body)
    assert response.status_code == 422


def test_unknown_trip_is_not_found():
    Base.metadata.create_all(engine)
    with TestClient(app) as client:
        response = client.get("/api/v1/trips/does-not-exist/status")
    assert response.status_code == 404
