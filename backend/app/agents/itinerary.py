"""Structured itinerary generation using LangChain model integration."""

from typing import Protocol

from app.models import Itinerary, ResearchSource, TravelRequest
from app.prompts.itinerary_v1 import ITINERARY_SYSTEM_PROMPT


_GEMINI_ITINERARY_SCHEMA = {
    "type": "object",
    "properties": {
        "overview": {"type": "string"},
        "days": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "format": "date"},
                    "activities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "time_window": {"type": "string"},
                                "name": {"type": "string"},
                                "location": {"type": "string"},
                                "description": {"type": "string"},
                                "recommendation_rationale": {"type": "string"},
                                "source_urls": {"type": "array", "items": {"type": "string"}},
                                "estimated_cost": {
                                    "type": "object",
                                    "properties": {
                                        "minimum": {"type": "number"},
                                        "maximum": {"type": "number"},
                                        "currency": {"type": "string"},
                                        "basis": {"type": "string"},
                                        "source_urls": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                    },
                                    "required": ["minimum", "maximum", "currency", "basis"],
                                },
                                "factual_claims": {"type": "array", "items": {"type": "string"}},
                            },
                            "required": [
                                "time_window",
                                "name",
                                "location",
                                "description",
                                "recommendation_rationale",
                            ],
                        },
                    },
                    "practical_warnings": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["date", "activities"],
            },
        },
        "assumptions": {"type": "array", "items": {"type": "string"}},
        "practical_warnings": {"type": "array", "items": {"type": "string"}},
        "research_source_urls": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["overview", "days"],
}


class ItineraryGenerator(Protocol):
    """Interface for structured itinerary generators."""

    def generate(self, request: TravelRequest, sources: list[ResearchSource]) -> Itinerary: ...


class LangChainItineraryGenerator:
    """Generate structured itineraries with the selected LangChain chat provider."""

    def __init__(self, provider: str, model_name: str, api_key: str, timeout_seconds: float = 90) -> None:
        if not api_key:
            raise ValueError(f"An API key is required for the selected {provider} provider")
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            chat_model = ChatOpenAI(
                model=model_name,
                api_key=api_key,
                temperature=0,
                timeout=timeout_seconds,
                max_retries=1,
            )
        elif provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI

            chat_model = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                temperature=0,
                request_timeout=timeout_seconds,
                retries=2,
            )
            self.model = chat_model.with_structured_output(
                _GEMINI_ITINERARY_SCHEMA,
                method="json_schema",
            )
        else:
            raise ValueError("LLM_PROVIDER must be either 'openai' or 'gemini'")
        if provider == "openai":
            self.model = chat_model.with_structured_output(Itinerary)

    def generate(self, request: TravelRequest, sources: list[ResearchSource]) -> Itinerary:
        payload = {
            "request": request.model_dump(mode="json"),
            "research": [source.model_dump(mode="json") for source in sources],
        }
        result = self.model.invoke([
            ("system", ITINERARY_SYSTEM_PROMPT),
            ("human", str(payload)),
        ])
        return Itinerary.model_validate(result)
