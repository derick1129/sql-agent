from contextlib import contextmanager
from typing import Generator
from sqlalchemy.orm import sessionmaker, Session
from app.database.engine import get_engine
from app.utils.logger import logger


def get_session_maker() -> sessionmaker:
    engine = get_engine()
    return sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Context manager for providing a transactional SQLAlchemy session."""
    session_factory = get_session_maker()
    session: Session = session_factory()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database session error, rolling back: {e}")
        raise e
    finally:
        session.close()
