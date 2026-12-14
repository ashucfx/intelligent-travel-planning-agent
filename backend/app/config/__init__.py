"""Application configuration."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated settings loaded from process environment or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_provider: Literal["openai", "gemini"] = "openai"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.8-flash"
    serpapi_api_key: SecretStr | None = None
    sendgrid_api_key: SecretStr | None = None
    sendgrid_from_email: str | None = None
    research_timeout_seconds: float = Field(default=15, gt=0, le=120)
    model_timeout_seconds: float = Field(default=90, gt=0, le=300)
    max_research_results: int = Field(default=5, ge=1, le=20)
    max_itinerary_revisions: int = Field(default=1, ge=0, le=3)
    database_url: str = "sqlite:///./travel_agent.db"
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    frontend_origin: str = "http://localhost:5173"
    phoenix_enabled: bool = False
    phoenix_collector_endpoint: str | None = None
    phoenix_api_key: SecretStr | None = None
    phoenix_project_name: str = "intelligent-travel-planning-agent"


@lru_cache
def get_settings() -> Settings:
    """Return cached application configuration."""
    return Settings()
