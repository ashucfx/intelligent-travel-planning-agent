"""SerpAPI-backed, validated web research tools."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any, Protocol

import requests
from pydantic import BaseModel, Field

from app.config import Settings, get_settings
from app.models import ResearchSource, SearchResult, TravelRequest
from app.utils.logging import get_logger


class SearchProvider(Protocol):
    """Minimal provider interface, injectable for tests."""

    def search(self, query: str, timeout: float, limit: int) -> list[dict[str, Any]]: ...


class SerpApiProvider:
    """SerpAPI Google search adapter with a bounded request timeout."""

    def __init__(self, api_key: str, logger: logging.Logger | None = None) -> None:
        if not api_key:
            raise ValueError("SERPAPI_API_KEY is required for live research")
        self.api_key = api_key
        self.logger = logger or get_logger(__name__)

    def search(self, query: str, timeout: float, limit: int) -> list[dict[str, Any]]:
        try:
            response = requests.get(
                "https://serpapi.com/search.json",
                params={"engine": "google", "q": query, "api_key": self.api_key},
                timeout=timeout,
            )
            if response.status_code == 429:
                raise ResearchError("Search provider rate limit reached")
            response.raise_for_status()
            data = response.json()
            organic = data.get("organic_results", [])
            return organic[:limit] if isinstance(organic, list) else []
        except ResearchError:
            raise
        except requests.Timeout as exc:
            self.logger.warning("research_timeout", extra={"context": {"query_length": len(query)}})
            raise ResearchError("Search provider request timed out") from exc
        except requests.HTTPError as exc:
            code = exc.response.status_code if exc.response is not None else None
            self.logger.warning("research_http_error", extra={"context": {"status_code": code}})
            raise ResearchError(f"Search provider returned HTTP {code}") from exc
        except Exception as exc:
            self.logger.warning("research_provider_error", extra={"context": {"kind": type(exc).__name__}})
            raise ResearchError(f"Search provider request failed ({type(exc).__name__})") from exc


class ResearchError(RuntimeError):
    """Safe, user-displayable research error."""


class SearchInput(BaseModel):
    query: str = Field(min_length=3, max_length=500)


class ResearchService:
    """Performs query groups and converts provider responses into sourced facts."""

    def __init__(self, provider: SearchProvider, settings: Settings | None = None) -> None:
        self.provider = provider
        self.settings = settings or get_settings()
        self.logger = get_logger(__name__)

    def search(self, query: str) -> list[ResearchSource]:
        """Search and normalize results while dropping malformed entries."""
        try:
            raw_results = self.provider.search(
                query, self.settings.research_timeout_seconds, self.settings.max_research_results
            )
        except ResearchError:
            raise
        except Exception as exc:
            self.logger.warning("research_provider_error", extra={"context": {"kind": type(exc).__name__}})
            raise ResearchError("Research provider request failed") from exc
        timestamp = datetime.now(UTC)
        results: list[ResearchSource] = []
        for item in raw_results:
            if not isinstance(item, dict):
                continue
            try:
                result = SearchResult.model_validate({
                    "title": item.get("title"),
                    "snippet": item.get("snippet") or item.get("snippet_highlighted_words", [None])[0],
                    "url": item.get("link"),
                })
                results.append(ResearchSource(
                    title=result.title,
                    snippet=result.snippet,
                    url=result.url,
                    retrieved_at=timestamp,
                    query=query,
                ))
            except (ValueError, TypeError, IndexError):
                continue
        return results

    def research_trip(self, request: TravelRequest) -> tuple[list[ResearchSource], list[str]]:
        """Search the destination across general, activities, local travel, and guidance topics."""
        destination = request.destination
        interests = ", ".join(request.interests + request.preferred_activities)
        queries = [
            f"{destination} destination visitor information",
            f"{destination} attractions activities {interests}".strip(),
            f"{destination} local transportation visitor travel",
            f"{destination} practical travel guidance accessibility {', '.join(request.constraints)}".strip(),
        ]
        sources: list[ResearchSource] = []
        warnings: list[str] = []
        for query in queries:
            try:
                sources.extend(self.search(query))
            except ResearchError:
                warnings.append(f"Research unavailable for query category: {query}")
        # Deduplicate using actual source URLs and retain provider retrieval timestamps.
        by_url = {str(source.url): source for source in sources}
        if not by_url:
            warnings.append("No validated research sources were returned; itinerary facts must be limited accordingly.")
        return list(by_url.values()), warnings


def create_search_tools(service: ResearchService):
    """Create LangChain tools bound to this service instance."""
    from langchain_core.tools import tool

    @tool("destination_search", args_schema=SearchInput)
    def destination_search(query: str) -> list[dict[str, Any]]:
        """Search the web for destination facts and return sourced results."""
        return [source.model_dump(mode="json") for source in service.search(query)]

    return [destination_search]


def build_default_research_service(settings: Settings | None = None) -> ResearchService:
    """Build a live SerpAPI service; fails clearly when the API key is absent."""
    settings = settings or get_settings()
    key = settings.serpapi_api_key.get_secret_value() if settings.serpapi_api_key else ""
    return ResearchService(SerpApiProvider(key), settings)
