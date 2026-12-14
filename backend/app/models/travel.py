"""Structured request, research, and itinerary models."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator


class TravelRequest(BaseModel):
    """User supplied trip requirements. No payment or identity credentials are collected."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    origin: str = Field(min_length=2, max_length=120)
    destination: str = Field(min_length=2, max_length=120)
    start_date: date
    end_date: date
    travellers: int = Field(ge=1, le=20)
    budget: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="USD", pattern=r"^[A-Z]{3}$")
    interests: list[str] = Field(default_factory=list, max_length=20)
    preferred_activities: list[str] = Field(default_factory=list, max_length=30)
    pace: Literal["relaxed", "balanced", "packed"] = "balanced"
    accommodation_preferences: list[str] = Field(default_factory=list, max_length=20)
    constraints: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("interests", "preferred_activities", "accommodation_preferences", "constraints")
    @classmethod
    def clean_string_lists(cls, values: list[str]) -> list[str]:
        cleaned = [v.strip() for v in values if v and v.strip()]
        if any(len(v) > 200 for v in cleaned):
            raise ValueError("List values must be at most 200 characters")
        return cleaned

    @model_validator(mode="after")
    def dates_are_ordered(self) -> TravelRequest:
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self

    @property
    def duration_days(self) -> int:
        """Number of calendar days touched by the trip, inclusive."""
        return (self.end_date - self.start_date).days + 1


class ResearchSource(BaseModel):
    """A retrieved fact with a source and retrieval time."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=300)
    snippet: str = Field(min_length=1, max_length=3000)
    url: HttpUrl
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    query: str = Field(min_length=1, max_length=500)

    @field_validator("retrieved_at")
    @classmethod
    def require_aware_time(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("retrieved_at must include a timezone")
        return value


class ResearchBundle(BaseModel):
    """Normalized research results; empty results are explicit and valid."""

    sources: list[ResearchSource] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CostEstimate(BaseModel):
    """An explicitly estimated range, never a provider quote."""

    minimum: Decimal = Field(ge=0)
    maximum: Decimal = Field(ge=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    basis: str = Field(min_length=1, max_length=300)
    source_urls: list[HttpUrl] = Field(default_factory=list)
    is_estimate: Literal[True] = True

    @model_validator(mode="after")
    def ordered_range(self) -> CostEstimate:
        if self.maximum < self.minimum:
            raise ValueError("maximum must be greater than or equal to minimum")
        return self


class ItineraryActivity(BaseModel):
    """Suggested activity; factual claims must point to retrieved research."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    time_window: str = Field(min_length=3, max_length=80)
    name: str = Field(min_length=2, max_length=160)
    location: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=5, max_length=1000)
    recommendation_rationale: str = Field(min_length=3, max_length=500)
    source_urls: list[HttpUrl] = Field(default_factory=list)
    estimated_cost: CostEstimate | None = None
    factual_claims: list[str] = Field(default_factory=list, max_length=20)


class ItineraryDay(BaseModel):
    date: date
    activities: list[ItineraryActivity] = Field(min_length=1, max_length=6)
    practical_warnings: list[str] = Field(default_factory=list, max_length=10)


class Itinerary(BaseModel):
    """Draft itinerary. Facts and recommendations are separately labeled."""

    model_config = ConfigDict(extra="forbid")

    overview: str = Field(min_length=20, max_length=2000)
    days: list[ItineraryDay] = Field(min_length=1, max_length=31)
    assumptions: list[str] = Field(default_factory=list)
    practical_warnings: list[str] = Field(default_factory=list)
    research_source_urls: list[HttpUrl] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    approval_status: Literal["pending", "approved", "rejected"] = "pending"

    @field_validator("generated_at")
    @classmethod
    def require_aware_generated_time(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("generated_at must include a timezone")
        return value

    @model_validator(mode="after")
    def unique_dates(self) -> Itinerary:
        dates = [day.date for day in self.days]
        if len(set(dates)) != len(dates):
            raise ValueError("Itinerary day dates must be unique")
        return self


class ValidationReport(BaseModel):
    valid: bool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class SearchResult(BaseModel):
    """Raw search result after minimum URL and content validation."""

    title: str = Field(min_length=1, max_length=300)
    snippet: str = Field(min_length=1, max_length=3000)
    url: str = Field(min_length=1, max_length=2048)

    @field_validator("url")
    @classmethod
    def require_web_url(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Search result URL must be an absolute HTTP(S) URL")
        return value
