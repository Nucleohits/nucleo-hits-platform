from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AstroHub"
    env: str = "dev"
    debug: bool = True

    database_url: str = "postgresql+psycopg://postgres:postgres@postgres:5432/astrohub"
    redis_url: str = "redis://redis:6379/0"

    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 60 * 24

    ingestion_mock_mode: bool = True
    ingestion_interval_minutes: int = 15


@lru_cache
def get_settings() -> Settings:
    return Settings()
