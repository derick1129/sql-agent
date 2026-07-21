from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os


class Settings(BaseSettings):
    project_name: str = "SQL Agent Backend"
    env: str = "development"
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/sqlagent"

    # LLM
    gemini_api_key: str = ""
    default_llm_model: str = "gemini-2.5-flash"

    # Guardrails & Retries
    max_sql_retries: int = 3
    sql_query_timeout_seconds: int = 15
    default_row_limit: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """Returns cached application settings."""
    return Settings()
