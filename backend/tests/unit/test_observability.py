from app.config import Settings
from app.observability.phoenix import configure_phoenix


def test_phoenix_is_inert_when_disabled():
    assert configure_phoenix(Settings(phoenix_enabled=False)) is False


def test_phoenix_missing_endpoint_does_not_fail_startup():
    assert configure_phoenix(Settings(phoenix_enabled=True, phoenix_collector_endpoint=None)) is False
