"""
ACOD — Database Connection Manager
====================================
Creates the SQLAlchemy engine and provides session management
for the SQLite database used by the Unification Engine.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase

from config.settings import DATABASE_PATH
from utils.logger import get_logger

log = get_logger(__name__)


# ──────────────────────────────────────────────
#  Base Model
# ──────────────────────────────────────────────
class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


# ──────────────────────────────────────────────
#  Engine & Session Factory
# ──────────────────────────────────────────────
_engine = create_engine(
    f"sqlite:///{DATABASE_PATH}",
    echo=False,
    connect_args={"check_same_thread": False},   # required for SQLite + FastAPI
)

SessionLocal = sessionmaker(bind=_engine, autocommit=False, autoflush=False)


def init_db() -> None:
    """Create all tables defined by ORM models if they don't already exist."""
    from database import models  # noqa: F401 — import needed so Base sees the models
    Base.metadata.create_all(bind=_engine)
    log.info(f"Database initialised  →  {DATABASE_PATH}")


def get_db() -> Session:
    """
    FastAPI dependency that yields a DB session and
    guarantees cleanup after the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
