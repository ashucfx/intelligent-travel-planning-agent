"""SQLAlchemy engine and session factory."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    """Declarative model base."""


settings = get_settings()
_engine_args = {"pool_pre_ping": True}
if settings.database_url.startswith("sqlite"):
    _engine_args["connect_args"] = {"check_same_thread": False}
engine = create_engine(settings.database_url, **_engine_args)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
