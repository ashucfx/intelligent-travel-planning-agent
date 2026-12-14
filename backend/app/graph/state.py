"""Typed state shared by graph nodes."""

from typing import TypedDict


class TravelState(TypedDict, total=False):
    request: dict
    research_queries: list[str]
    research_sources: list[dict]
    research_warnings: list[str]
    itinerary: dict
    validation: dict
    revision_count: int
    error: str | None
    approval_status: str
    delivery_status: str
    preview_ready: bool
