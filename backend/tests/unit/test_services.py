from datetime import date

import pytest

from app.models import Itinerary, ItineraryActivity, ItineraryDay, TravelRequest
from app.services.email import EmailDeliveryError, EmailService, validate_email_address
from app.services.itinerary import validate_itinerary
from app.tools.search import ResearchError, ResearchService


class FakeProvider:
    def __init__(self, results=None, error=None):
        self.results, self.error, self.calls = results or [], error, []

    def search(self, query, timeout, limit):
        self.calls.append((query, timeout, limit))
        if self.error:
            raise self.error
        return self.results


class FakeEmail:
    def __init__(self, status=202): self.status = status
    def send(self, sender, recipient, subject, html): return self.status


class BrokenEmail:
    def send(self, sender, recipient, subject, html):
        raise TimeoutError("transport detail must not leak")


def make_request():
    return TravelRequest(origin="Boston", destination="Lisbon", start_date="2027-05-01",
                         end_date="2027-05-02", travellers=1)


def make_itinerary(status="pending", day_date=date(2027, 5, 1), claims=None, sources=None):
    activity = ItineraryActivity(time_window="Morning", name="City walk", location="Lisbon",
        description="Explore the city on foot.", recommendation_rationale="Fits a relaxed pace.",
        factual_claims=claims or [], source_urls=sources or [])
    return Itinerary(overview="A suggested one day trip for the Lisbon visit.", approval_status=status,
                     days=[ItineraryDay(date=day_date, activities=[activity])])


def test_research_validates_urls_and_timestamps():
    provider = FakeProvider([
        {"title": "Visitor info", "snippet": "Useful guidance", "link": "https://example.org/info"},
        {"title": "Invalid", "snippet": "Not a URL", "link": "javascript:alert(1)"},
    ])
    sources = ResearchService(provider).search("Lisbon visitor information")
    assert len(sources) == 1
    assert sources[0].retrieved_at.tzinfo is not None
    assert provider.calls[0][1] > 0


def test_research_errors_are_normalized():
    with pytest.raises(ResearchError):
        ResearchService(FakeProvider(error=TimeoutError())).search("Lisbon visitor info")


def test_validator_flags_wrong_dates_and_unsourced_claims():
    report = validate_itinerary(make_request(), make_itinerary(day_date=date(2027, 5, 2), claims=["Open daily"]), [])
    assert not report.valid
    assert any("every trip date" in error for error in report.errors)
    assert any("no source" in error for error in report.errors)


def test_email_requires_approval_and_valid_recipient():
    service = EmailService(FakeEmail(), "planner@example.com")
    with pytest.raises(PermissionError):
        service.send_approved(make_request(), make_itinerary(), "guest@example.com", approved=False)
    with pytest.raises(ValueError):
        validate_email_address("invalid")


def test_email_reports_provider_acceptance():
    service = EmailService(FakeEmail(202), "planner@example.com")
    result = service.send_approved(make_request(), make_itinerary(status="approved"),
                                   "guest@example.com", approved=True)
    assert "HTTP 202" in result


def test_email_failure_is_reported_without_transport_details():
    service = EmailService(BrokenEmail(), "planner@example.com")
    with pytest.raises(EmailDeliveryError) as error:
        service.send_approved(make_request(), make_itinerary(status="approved"),
                              "guest@example.com", approved=True)
    assert "transport detail" not in str(error.value)
