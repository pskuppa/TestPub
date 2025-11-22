"""
Database base configuration and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
import os

Base = declarative_base()

# Global engine and session factory
_engine = None
_SessionFactory = None


def init_db(database_url: str = None):
    """
    Initialize the database engine and create all tables.

    Args:
        database_url: Database connection string. If None, uses SQLite default.
    """
    global _engine, _SessionFactory

    if database_url is None:
        # Default to SQLite in data directory
        db_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(db_dir, exist_ok=True)
        database_url = f"sqlite:///{db_dir}/astro_engine.db"

    _engine = create_engine(database_url, echo=False)
    _SessionFactory = sessionmaker(bind=_engine)

    # Create all tables
    Base.metadata.create_all(_engine)

    return _engine


def get_session() -> Session:
    """
    Get a new database session.

    Returns:
        SQLAlchemy Session object
    """
    global _SessionFactory
    if _SessionFactory is None:
        init_db()
    return _SessionFactory()


@contextmanager
def session_scope():
    """
    Provide a transactional scope around a series of operations.

    Usage:
        with session_scope() as session:
            session.add(obj)
            # ... more operations
    """
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
