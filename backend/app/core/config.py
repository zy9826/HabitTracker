from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Habit Tracker API"
    app_env: str = "local"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    api_v1_prefix: str = "/api/v1"
    cors_allow_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    database_url: str = "sqlite:///./habit_tracker.db"

    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5432
    postgres_db: str = "habit_tracker"
    postgres_user: str = "habit_user"
    postgres_password: str = "change_me"

    jwt_secret_key: str = "replace-with-a-strong-secret"
    jwt_access_token_expire_minutes: int = 30
    login_rate_limit_max_attempts: int = 5
    login_rate_limit_window_seconds: int = 300
    privacy_unlock_rate_limit_max_attempts: int = 5
    privacy_unlock_rate_limit_window_seconds: int = 300


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
