from contextlib import contextmanager
from unittest.mock import Mock

import pytest
from langgraph.types import Command

pytest.importorskip("langgraph")

from app.graph.nodes import validate_input_node
from app.graph.workflow import build_graph
from app.models import Itinerary, ItineraryActivity, ItineraryDay, TravelRequest
from app.tools.search import ResearchService


class FakeProvider:
    def search(self, query, timeout, limit):
        return [{"title": "Official", "snippet": "Visitor details", "link": "https://example.org/travel"}]


class FakeGenerator:
    def generate(self, request, sources):
        activity = ItineraryActivity(time_window="Morning", name="Old town walk", location=request.destination,
            description="Walk through the historic district.", recommendation_rationale="Matches culture interests.",
            source_urls=[sources[0].url] if sources else [])
        return Itinerary(overview="A suggested itinerary for the requested city visit.",
            assumptions=["Check access and local conditions before travel."],
            research_source_urls=[sources[0].url] if sources else [],
            days=[ItineraryDay(date=request.start_date, activities=[activity]),
                  ItineraryDay(date=request.end_date, activities=[activity.model_copy(update={"name": "Riverside walk"})])])


def test_input_node_parses_structured_request():
    result = validate_input_node({"request": {"origin": "Boston", "destination": "Lisbon",
        "start_date": "2027-05-01", "end_date": "2027-05-02", "travellers": 1}})
    assert TravelRequest.model_validate(result["request"]).destination == "Lisbon"


def test_graph_returns_preview_and_interrupts_before_human_decision():
    request = TravelRequest(origin="Boston", destination="Lisbon", start_date="2027-05-01",
        end_date="2027-05-02", travellers=1)
    graph = build_graph(ResearchService(FakeProvider()), FakeGenerator())
    config = {"configurable": {"thread_id": "graph-test"}}
    state = graph.invoke({"request": request, "revision_count": 0}, config)
    assert state["preview_ready"] is True
    assert state["approval_status"] == "pending"
    assert state["itinerary"]["approval_status"] == "pending"
    assert graph.get_state(config).next == ("human_approval",)
    resumed = graph.invoke(Command(resume=True), config)
    assert resumed["approval_status"] == "approved"
    assert resumed["itinerary"]["approval_status"] == "approved"


def test_revision_count_is_bounded():
    class InvalidGenerator(FakeGenerator):
        def __init__(self):
            self.calls = 0

        def generate(self, request, sources):
            self.calls += 1
            item = ItineraryActivity(time_window="Morning", name="Short draft", location=request.destination,
                description="A suggested walk through town.", recommendation_rationale="A light start.")
            return Itinerary(overview="A short draft itinerary that intentionally misses the second date.",
                days=[ItineraryDay(date=request.start_date, activities=[item])])

    generator = InvalidGenerator()
    graph = build_graph(ResearchService(FakeProvider()), generator, max_revisions=1)
    request = TravelRequest(origin="Boston", destination="Lisbon", start_date="2027-05-01",
        end_date="2027-05-02", travellers=1)
    state = graph.invoke({"request": request.model_dump(mode="json"), "revision_count": 0},
                         {"configurable": {"thread_id": "bounded-revision"}})
    assert generator.calls == 2
    assert state["revision_count"] == 1
    assert state["validation"]["valid"] is False


def test_postgres_checkpointer_factory_returns_lifespan_context_manager(monkeypatch):
    from langgraph.checkpoint.postgres import PostgresSaver

    from app.graph.workflow import build_postgres_checkpointer

    saver = Mock(name="postgres_checkpointer")

    @contextmanager
    def fake_connection(connection_string):
        assert connection_string == "postgresql://user:pass@localhost/trips"
        yield saver

    factory = Mock(side_effect=fake_connection)
    monkeypatch.setattr(PostgresSaver, "from_conn_string", factory)

    with build_postgres_checkpointer("postgresql+psycopg://user:pass@localhost/trips") as result:
        assert result is saver

    saver.setup.assert_called_once_with()
    factory.assert_called_once_with("postgresql://user:pass@localhost/trips")
