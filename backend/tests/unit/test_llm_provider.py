import sys
from types import ModuleType

import pytest
from pydantic import SecretStr, ValidationError

from app.agents.itinerary import LangChainItineraryGenerator
from app.config import Settings


class FakeChatModel:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def with_structured_output(self, schema, **kwargs):
        self.schema = schema
        self.structured_output_kwargs = kwargs
        return self


def test_settings_support_both_provider_configurations():
    openai = Settings(llm_provider="openai", openai_api_key=SecretStr("openai-test"))
    gemini = Settings(llm_provider="gemini", gemini_api_key=SecretStr("gemini-test"))

    assert openai.llm_provider == "openai"
    assert gemini.llm_provider == "gemini"


def test_settings_reject_unknown_provider():
    with pytest.raises(ValidationError):
        Settings(llm_provider="other")


@pytest.mark.parametrize(
    ("provider", "module_name", "class_name", "expected_args"),
    [
        ("openai", "langchain_openai", "ChatOpenAI", {"model": "test-model", "api_key": "test-key", "temperature": 0, "timeout": 90, "max_retries": 1}),
        ("gemini", "langchain_google_genai", "ChatGoogleGenerativeAI", {"model": "test-model", "google_api_key": "test-key", "temperature": 0, "request_timeout": 90, "retries": 2}),
    ],
)
def test_generator_initializes_selected_provider(monkeypatch, provider, module_name, class_name, expected_args):
    module = ModuleType(module_name)
    setattr(module, class_name, FakeChatModel)
    monkeypatch.setitem(sys.modules, module_name, module)

    generator = LangChainItineraryGenerator(provider, "test-model", "test-key")

    assert generator.model.kwargs == expected_args


def test_generator_requires_api_key():
    with pytest.raises(ValueError, match="API key is required"):
        LangChainItineraryGenerator("gemini", "test-model", "")


def test_gemini_uses_simplified_json_schema(monkeypatch):
    module = ModuleType("langchain_google_genai")
    setattr(module, "ChatGoogleGenerativeAI", FakeChatModel)
    monkeypatch.setitem(sys.modules, "langchain_google_genai", module)

    generator = LangChainItineraryGenerator("gemini", "test-model", "test-key")

    assert generator.model.schema["type"] == "object"
    assert generator.model.structured_output_kwargs == {"method": "json_schema"}
