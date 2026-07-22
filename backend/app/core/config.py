"""Centralized application configuration, loaded from environment variables / .env file."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"

    # LLM provider
    llm_provider: str = "fake"  # "anthropic" | "gemini" | "fake"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-6"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.1-flash-lite"

    # Search provider
    search_provider: str = "fake"  # "tavily" | "fake"
    tavily_api_key: str | None = None

    # Database
    database_url: str = "sqlite+aiosqlite:///./research_agent.db"

    # CORS
    cors_origins: str = "http://localhost:3000"

    # Research limits
    max_sources_default: int = 5
    max_sources_limit: int = 10
    page_timeout_seconds: int = 20
    max_content_chars: int = 15000
    source_retry_count: int = 1

    screenshot_dir: str = "./screenshots"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
