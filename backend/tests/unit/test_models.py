from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models import Itinerary, ItineraryActivity, ItineraryDay, TravelRequest


def request(**changes):
    data = {"origin": "New York", "destination": "Lisbon", "start_date": "2027-05-01",
            "end_date": "2027-05-03", "travellers": 2, "budget": "1500", "currency": "USD"}
    data.update(changes)
    return TravelRequest.model_validate(data)


def test_valid_request_counts_inclusive_days():
    trip = request()
    assert trip.duration_days == 3
    assert trip.budget == Decimal(1500)


@pytest.mark.parametrize("changes", [
    {"end_date": "2027-05-01"}, {"end_date": "2027-04-30"}, {"travellers": 0},
    {"travellers": -1}, {"budget": "-10"}, {"currency": "US"},
])
def test_invalid_request_rejected(changes):
    with pytest.raises(ValidationError):
        request(**changes)


def test_duplicate_itinerary_dates_rejected():
    activity = ItineraryActivity(time_window="Morning", name="Museum", location="Lisbon",
        description="Visit a museum.", recommendation_rationale="Matches interests.")
    day = ItineraryDay(date=date(2027, 5, 1), activities=[activity])
    with pytest.raises(ValidationError):
        Itinerary(overview="A thoughtful itinerary for a three day trip.", days=[day, day])
