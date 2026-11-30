"""
Database configuration module.

Design goals:
- Importing this module NEVER opens a database connection. Engine creation is
  deferred to the first actual use, so pytest collection and module imports
  work without MySQL running.
- Tests override ``engine`` and ``SessionLocal`` after import, before the
  FastAPI ``TestClient`` is created, to redirect all sessions to SQLite.
- Production startup verifies the connection once inside the lifespan context
  and raises a clear error if the database is unreachable.
"""

from __future__ import annotations

import logging
from typing import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""


def _build_engine(url: str):
    """
    Create a SQLAlchemy engine for the given URL.

    - For SQLite (used in tests) the ``check_same_thread`` argument is set.
    - For MySQL (production) connection pooling with pre-ping is enabled so
      stale connections are automatically recycled.
    - ``pool_pre_ping=True`` prevents the app from handing out broken
      connections after a MySQL restart without touching import-time behavior.
    """
    kwargs: dict = {}

    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
        kwargs["echo"] = settings.APP_ENV == "development"
    else:
        kwargs.update(
            {
                "pool_pre_ping": True,
                "pool_recycle": 1800,       # recycle connections every 30 min
                "pool_size": 10,
                "max_overflow": 20,
                "pool_timeout": 30,         # wait at most 30 s for a free slot
                "connect_args": {
                    "connect_timeout": 10,  # TCP connect timeout in seconds
                },
                "echo": settings.APP_ENV == "development",
            }
        )

    return create_engine(url, **kwargs)


# ---------------------------------------------------------------------------
# Module-level singletons
# ---------------------------------------------------------------------------
# ``engine`` is created once from the configured DATABASE_URL.  Creating the
# engine object itself does NOT open a socket — the first connection attempt
# happens only when the engine is *used* (e.g. inside a request handler or
# during the lifespan health-check).
#
# Tests replace both ``engine`` and ``SessionLocal`` before instantiating the
# TestClient:
#
#   import app.core.database as db_mod
#   db_mod.engine = sqlite_engine
#   db_mod.SessionLocal = sessionmaker(bind=sqlite_engine, ...)
#
engine = _build_engine(settings.DATABASE_URL)

SessionLocal: sessionmaker = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------

def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure it is closed after the request."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Startup connectivity check (called explicitly from app lifespan)
# ---------------------------------------------------------------------------

def verify_db_connection() -> None:
    """
    Attempt a lightweight query to confirm the database is reachable.

    Raises ``RuntimeError`` with a human-readable message on failure so that
    the application refuses to start rather than silently degrading.

    Call this inside the FastAPI lifespan context, NOT at module level.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection verified successfully.")
    except OperationalError as exc:
        db_url_safe = settings.DATABASE_URL.split("@")[-1] if "@" in settings.DATABASE_URL else settings.DATABASE_URL
        raise RuntimeError(
            f"Cannot connect to database ({db_url_safe}). "
            "Ensure MySQL is running and DATABASE_URL / MYSQL_* env vars are correct. "
            f"Original error: {exc}"
        ) from exc
