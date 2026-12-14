"""LangGraph construction and approval interrupt configuration."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from app.agents.itinerary import ItineraryGenerator
from app.graph.nodes import (
    approval_node,
    generate_itinerary_node,
    normalize_research_node,
    plan_research_node,
    research_node,
    revision_node,
    validate_input_node,
    validate_itinerary_node,
)
from app.graph.state import TravelState
from app.models import ValidationReport
from app.tools.search import ResearchService


def human_approval_node(state: TravelState) -> dict[str, Any]:
    """Pause execution so a caller can review the complete preview before approval."""
    decision = interrupt({
        "type": "itinerary_approval",
        "itinerary": state["itinerary"],
        "validation": state["validation"],
    })
    approval_status = "approved" if decision is True else "rejected"
    itinerary = dict(state["itinerary"])
    itinerary["approval_status"] = approval_status
    return {"approval_status": approval_status, "itinerary": itinerary}


def build_graph(
    research_service: ResearchService,
    generator: ItineraryGenerator,
    checkpointer: Any | None = None,
    max_revisions: int = 1,
):
    """Compile bounded planning graph with interrupt before the approval decision."""
    if max_revisions < 0 or max_revisions > 3:
        raise ValueError("max_revisions must be between 0 and 3")
    graph = StateGraph(TravelState)
    graph.add_node("validate_input", validate_input_node)
    graph.add_node("plan_research", plan_research_node)
    graph.add_node("destination_research", lambda state: research_node(state, research_service))
    graph.add_node("normalize_research", normalize_research_node)
    graph.add_node("generate_itinerary", lambda state: generate_itinerary_node(state, generator))
    graph.add_node("validate_itinerary", validate_itinerary_node)
    graph.add_node("revise_itinerary", lambda state: revision_node(state, generator))
    graph.add_node("approval_checkpoint", approval_node)
    graph.add_node("human_approval", human_approval_node)
    graph.add_edge(START, "validate_input")
    graph.add_edge("validate_input", "plan_research")
    graph.add_edge("plan_research", "destination_research")
    graph.add_edge("destination_research", "normalize_research")
    graph.add_edge("normalize_research", "generate_itinerary")
    graph.add_edge("generate_itinerary", "validate_itinerary")

    def route_validation(state: TravelState) -> str:
        if ValidationReport.model_validate(state["validation"]).valid:
            return "approval_checkpoint"
        if state.get("revision_count", 0) < max_revisions:
            return "revise_itinerary"
        return "approval_checkpoint"

    graph.add_conditional_edges("validate_itinerary", route_validation, {
        "approval_checkpoint": "approval_checkpoint",
        "revise_itinerary": "revise_itinerary",
    })
    graph.add_edge("revise_itinerary", "validate_itinerary")
    graph.add_edge("approval_checkpoint", "human_approval")
    graph.add_edge("human_approval", END)
    return graph.compile(checkpointer=checkpointer or MemorySaver())


@contextmanager
def build_postgres_checkpointer(database_url: str) -> Iterator[Any]:
    """Open and initialize LangGraph's PostgreSQL checkpointer.

    ``PostgresSaver.from_conn_string`` is a context manager in supported
    LangGraph versions. The application lifespan enters this context so its
    connection pool remains open for the compiled graph's lifetime.
    """
    from langgraph.checkpoint.postgres import PostgresSaver

    psycopg_url = database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    with PostgresSaver.from_conn_string(psycopg_url) as saver:
        saver.setup()
        yield saver


def invoke_preview(graph: Any, request: Any, thread_id: str) -> dict[str, Any]:
    """Run graph through preview and return state while it waits at approval."""
    request_data = request.model_dump(mode="json") if hasattr(request, "model_dump") else request
    return graph.invoke({"request": request_data, "revision_count": 0}, {"configurable": {"thread_id": thread_id}})
