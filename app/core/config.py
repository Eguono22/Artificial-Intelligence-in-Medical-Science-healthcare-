"""Application configuration via environment variables."""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Application
    APP_NAME: str = "AI Healthcare Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Security
    SECRET_KEY: str = "changeme-use-a-secure-random-value-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = "sqlite:///./healthcare.db"

    # API
    API_V1_STR: str = "/api/v1"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
