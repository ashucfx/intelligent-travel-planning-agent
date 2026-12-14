
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.api import main as api_main
from app.config import Settings
from app.models import Itinerary, ItineraryActivity, ItineraryDay, TravelRequest


class ImmediateExecutor:
    def submit(self, function, *args, **kwargs):
        function(*args, **kwargs)

    def shutdown(self, **kwargs):
        return None


class FakeGraph:
    def __init__(self):
        self.states = {}

    def invoke(self, command, config):
        thread_id = config["configurable"]["thread_id"]
        if isinstance(command, dict):
            request = TravelRequest.model_validate(command["request"])
            activity = ItineraryActivity(
                time_window="Morning", name="Harbour walk", location=request.destination,
                description="A suggested walk along the harbour.",
                recommendation_rationale="Fits the requested relaxed pace.",
            )
            itinerary = Itinerary(
                overview="A suggested day itinerary with a relaxed pace and local waterfront time.",
                assumptions=["Confirm local access before travel."],
                days=[ItineraryDay(date=request.start_date, activities=[activity])],
            )
            state = {
                "itinerary": itinerary.model_dump(mode="json"),
                "research_sources": [],
                "validation": {"valid": True, "errors": [], "warnings": []},
                "approval_status": "pending",
            }
            self.states[thread_id] = state
            return state
        state = self.states[thread_id]
        state["approval_status"] = "approved" if command.resume is True else "rejected"
        state["itinerary"]["approval_status"] = state["approval_status"]
        return state


class AcceptedEmail:
    constructed = False
    called = False

    def __init__(self, api_key):
        type(self).constructed = api_key == "test-only"
        self.api_key = api_key

    def send(self, sender, recipient, subject, html):
        type(self).called = True
        self.sent_html = html
        return 202


def test_create_review_approve_and_explicit_email_flow(monkeypatch):
    monkeypatch.setattr(api_main, "_executor", ImmediateExecutor())
    monkeypatch.setattr(api_main, "SendGridClient", AcceptedEmail)
    monkeypatch.setattr(api_main, "settings", Settings(
        sendgrid_api_key=SecretStr("test-only"),
        sendgrid_from_email="planner@example.com",
    ))
    with TestClient(api_main.app) as client:
        monkeypatch.setattr(api_main, "_graph", FakeGraph())
        request_body = {
            "origin": "Boston", "destination": "Lisbon", "start_date": "2027-05-01",
            "end_date": "2027-05-02", "travellers": 1,
        }
        created = client.post("/api/v1/trips", json=request_body)
        assert created.status_code == 202
        trip_id = created.json()["trip_id"]
        assert client.get(f"/api/v1/trips/{trip_id}/status").json()["status"] == "awaiting_approval"
        preview = client.get(f"/api/v1/trips/{trip_id}/itinerary")
        assert preview.status_code == 200
        assert preview.json()["preview_ready"] is True

        email_before_approval = client.post(f"/api/v1/trips/{trip_id}/email", json={"recipient": "guest@example.com"})
        assert email_before_approval.status_code == 409

        approved = client.post(f"/api/v1/trips/{trip_id}/approve", json={"approved": True})
        assert approved.status_code == 200
        assert approved.json()["approval_status"] == "approved"
        email_preview = client.post(f"/api/v1/trips/{trip_id}/email/preview")
        assert email_preview.status_code == 200
        assert "Harbour walk" in email_preview.json()["html"]
        sent = client.post(f"/api/v1/trips/{trip_id}/email", json={"recipient": "guest@example.com"})
        assert AcceptedEmail.constructed is True
        assert AcceptedEmail.called is True
        assert sent.status_code == 200
        assert "HTTP 202" in sent.json()["email_status"]
