from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Freelance Hunter"
    app_env: Literal["development", "test", "staging", "production"] = "development"
    debug: bool = False
    api_base_url: str = "http://localhost:8000"

    database_url: str = "postgresql+asyncpg://freelance:freelance@localhost:5432/freelance_hunter"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = Field(default="change-this-in-production", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_timeout_seconds: int = 30
    ai_min_local_score: int = 55

    telegram_bot_token: str | None = None
    telegram_webhook_secret: str | None = None

    scraper_user_agent: str = "FreelanceHunterBot/0.1"
    scraper_min_delay_seconds: float = 2.0
    scraper_max_delay_seconds: float = 7.0
    scraper_max_retries: int = 3
    scraper_timeout_seconds: float = 20.0

    default_keywords: str = (
        "crypto,blockchain,web3,AI,machine learning,Telegram,bots,content writing,"
        "journalism,research,meme coin,automation"
    )
    min_budget_usd: float = 75.0
    rate_limit_default: str = "120/minute"

    @field_validator("jwt_secret_key")
    @classmethod
    def reject_default_jwt_secret(cls, value: str) -> str:
        if value == "change-this-in-production":
            return value
        if len(value) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters outside examples")
        return value

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "prod", "production", "0", "false", "no", "off"}:
                return False
            if normalized in {"debug", "dev", "development", "1", "true", "yes", "on"}:
                return True
        return value

    @property
    def keyword_list(self) -> list[str]:
        return [item.strip() for item in self.default_keywords.split(",") if item.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
