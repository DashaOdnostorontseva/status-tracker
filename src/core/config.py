from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Конфигурация приложения."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "local"
    debug: bool = False

    database_url: str = "postgresql+asyncpg://tender:tender@db:5432/tender"

    # Список CORS-источников, например: ["http://localhost:5173"].
    cors_origins: list[str] = []


@lru_cache
def get_settings() -> Settings:
    return Settings()
