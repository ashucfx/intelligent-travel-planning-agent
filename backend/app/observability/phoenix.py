"""Optional Arize Phoenix tracing for LangChain and LangGraph execution."""

from __future__ import annotations

import logging

from app.config import Settings

logger = logging.getLogger(__name__)
_tracer_provider = None


def configure_phoenix(settings: Settings) -> bool:
    """Enable redacted Phoenix tracing when configured; otherwise remain inert."""
    global _tracer_provider
    if not settings.phoenix_enabled:
        return False
    if not settings.phoenix_collector_endpoint:
        logger.warning("phoenix_disabled_missing_endpoint")
        return False
    try:
        from openinference.instrumentation import TraceConfig
        from openinference.instrumentation.langchain import LangChainInstrumentor
        from phoenix.otel import register

        api_key = settings.phoenix_api_key.get_secret_value() if settings.phoenix_api_key else None
        _tracer_provider = register(
            project_name=settings.phoenix_project_name,
            endpoint=settings.phoenix_collector_endpoint,
            api_key=api_key,
            auto_instrument=False,
            batch=True,
        )
        LangChainInstrumentor().instrument(
            tracer_provider=_tracer_provider,
            config=TraceConfig(hide_inputs=True, hide_outputs=True),
        )
        return True
    except ImportError:
        logger.warning("phoenix_packages_unavailable")
        return False
    except Exception as exc:  # noqa: BLE001 - optional telemetry must not prevent service startup.
        logger.warning("phoenix_configuration_failed", extra={"exception_type": type(exc).__name__})
        return False
