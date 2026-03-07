from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import AnyUrl, Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────────────────
    APP_NAME: str = "hawih.App"
    APP_ENV: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ───────────────────────────────────────────────────────────
    DATABASE_URL: PostgresDsn = Field(
        default="postgresql+asyncpg://hawih:hawih@localhost:5432/hawih_dev"
    )

    # ── Redis ──────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── JWT ────────────────────────────────────────────────────────────────
    JWT_SECRET: str = Field(min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # ── Encryption (TOTP secrets) ──────────────────────────────────────────
    FERNET_KEY: str  # generate: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

    # ── Email ──────────────────────────────────────────────────────────────
    EMAIL_BACKEND: Literal["mailpit", "ses"] = "mailpit"
    MAILPIT_HOST: str = "localhost"
    MAILPIT_PORT: int = 1025
    SES_FROM_ADDRESS: str = "noreply@hawih.app"
    AWS_REGION: str = "me-south-1"

    # ── TOTP ───────────────────────────────────────────────────────────────
    TOTP_ISSUER: str = "hawih.App"

    # ── Provisioning ───────────────────────────────────────────────────────
    PROVISION_MAX_RETRIES: int = 3
    PROVISION_RETRY_BASE_DELAY_SECONDS: int = 2

    # ── CORS ───────────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:3001"]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
