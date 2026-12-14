"""Small, independently testable LangGraph node functions."""

from typing import Any

from app.agents.itinerary import ItineraryGenerator
from app.models import Itinerary, ResearchSource, TravelRequest
from app.services.itinerary import validate_itinerary
from app.tools.search import ResearchService


def validate_input_node(state: dict[str, Any]) -> dict[str, Any]:
    request = TravelRequest.model_validate(state["request"])
    return {"request": request.model_dump(mode="json"), "revision_count": state.get("revision_count", 0), "error": None}


def plan_research_node(state: dict[str, Any]) -> dict[str, Any]:
    request = TravelRequest.model_validate(state["request"])
    interest_query = ", ".join(request.interests + request.preferred_activities)
    return {"research_queries": [
        f"{request.destination} destination visitor information",
        f"{request.destination} attractions activities {interest_query}".strip(),
        f"{request.destination} local transportation visitor travel",
        f"{request.destination} practical travel guidance accessibility {', '.join(request.constraints)}".strip(),
    ]}


def research_node(state: dict[str, Any], service: ResearchService) -> dict[str, Any]:
    request = TravelRequest.model_validate(state["request"])
    sources, warnings = service.research_trip(request)
    return {"research_sources": [source.model_dump(mode="json") for source in sources], "research_warnings": warnings}


def normalize_research_node(state: dict[str, Any]) -> dict[str, Any]:
    """Revalidate source records and keep only one record for each URL."""
    normalized: dict[str, ResearchSource] = {}
    for source in state.get("research_sources", []):
        record = ResearchSource.model_validate(source)
        normalized[str(record.url)] = record
    return {"research_sources": [source.model_dump(mode="json") for source in normalized.values()]}


def generate_itinerary_node(state: dict[str, Any], generator: ItineraryGenerator) -> dict[str, Any]:
    request = TravelRequest.model_validate(state["request"])
    sources = [ResearchSource.model_validate(source) for source in state.get("research_sources", [])]
    itinerary = generator.generate(request, sources)
    return {"itinerary": itinerary.model_dump(mode="json"), "preview_ready": True}


def validate_itinerary_node(state: dict[str, Any]) -> dict[str, Any]:
    request = TravelRequest.model_validate(state["request"])
    itinerary = Itinerary.model_validate(state["itinerary"])
    sources = [ResearchSource.model_validate(source) for source in state.get("research_sources", [])]
    report = validate_itinerary(request, itinerary, sources)
    return {"validation": report.model_dump(mode="json")}


def revision_node(state: dict[str, Any], generator: ItineraryGenerator) -> dict[str, Any]:
    """Generate one bounded revision using prior errors as additional context when supported."""
    # Keep interface simple: a fresh structured draft uses the same researched sources.
    # The graph counter enforces the revision bound independently of model behavior.
    request = TravelRequest.model_validate(state["request"])
    sources = [ResearchSource.model_validate(source) for source in state.get("research_sources", [])]
    itinerary = generator.generate(request, sources)
    return {"itinerary": itinerary.model_dump(mode="json"), "revision_count": state.get("revision_count", 0) + 1}


def approval_node(state: dict[str, Any]) -> dict[str, Any]:
    """Mark preview as pending approval; graph interrupts before reaching this node."""
    return {"approval_status": "pending", "preview_ready": True}


def delivery_node(state: dict[str, Any]) -> dict[str, Any]:
    """Terminal placeholder for an approved delivery request; API calls email service explicitly."""
    return {"delivery_status": state.get("delivery_status", "not_requested")}
