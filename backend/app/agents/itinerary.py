"""Structured itinerary generation using LangChain model integration."""

from typing import Protocol

from app.models import Itinerary, ResearchSource, TravelRequest
from app.prompts.itinerary_v1 import ITINERARY_SYSTEM_PROMPT


class ItineraryGenerator(Protocol):
    """Interface for structured itinerary generators."""

    def generate(self, request: TravelRequest, sources: list[ResearchSource]) -> Itinerary: ...


class LangChainItineraryGenerator:
    """Use a ChatOpenAI model with Pydantic structured output."""

    def __init__(self, model_name: str, api_key: str) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for itinerary generation")
        from langchain_openai import ChatOpenAI

        self.model = ChatOpenAI(model=model_name, api_key=api_key, temperature=0).with_structured_output(Itinerary)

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
