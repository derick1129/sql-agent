from sqlalchemy import create_engine, Engine, text
from app.config.settings import get_settings
from app.utils.logger import logger

_engine: Engine | None = None


def get_engine() -> Engine:
    """Returns the single SQLAlchemy Engine instance configured for Neon PostgreSQL."""
    global _engine
    if _engine is None:
        settings = get_settings()
        database_url = settings.database_url
        
        # Ensure database URL uses postgresql+psycopg dialet if missing dialect prefix
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
        elif database_url.startswith("postgresql://") and not database_url.startswith("postgresql+psycopg://"):
            database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)

        logger.info(f"Initializing SQLAlchemy engine with dialect: {database_url.split('://')[0]}")
        _engine = create_engine(
            database_url,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            pool_recycle=300,
        )
    return _engine


def check_db_connection() -> bool:
    """Tests the database connection with a simple SELECT 1 query."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database connection check failed: {e}")
        return False
