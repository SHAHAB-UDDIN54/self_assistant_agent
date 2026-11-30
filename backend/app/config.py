"""Application configuration management using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables and root .env."""

    app_name: str = Field(default="Self Assistant Agent", min_length=1)
    app_env: Literal["development", "test", "staging", "production"] = Field(
        default="development"
    )
    app_debug: bool = Field(default=False)
    app_version: str = Field(default="1.0.0", min_length=1)
    api_prefix: str = Field(default="/api/v1", min_length=1)

    # Database configuration (PostgreSQL)
    db_host: str = Field(default="localhost", min_length=1)
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: str = Field(default="self_assistant_agent", min_length=1)
    db_user: str = Field(default="postgres", min_length=1)
    db_password: SecretStr = Field(default=SecretStr(""))

    # Groq LLM configuration (OpenAI-compatible API)
    groq_api_key: SecretStr = Field(default=SecretStr(""))
    groq_model: str = Field(default="openai/gpt-oss-20b", min_length=1)
    groq_base_url: str = Field(
        default="https://api.groq.com/openai/v1",
        min_length=1,
    )
    llm_timeout_seconds: float = Field(default=30.0, gt=0.0, le=300.0)
    chat_context_message_limit: int = Field(default=20, ge=1, le=100)

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("api_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        """Ensure the API prefix starts with a leading slash and has no trailing slash."""
        cleaned = value.strip()
        if not cleaned.startswith("/"):
            raise ValueError("api_prefix must start with '/'")
        if len(cleaned) > 1:
            cleaned = cleaned.rstrip("/")
        return cleaned

    @field_validator("groq_model")
    @classmethod
    def validate_groq_model(cls, value: str) -> str:
        """Ensure the configured Groq model name is non-empty."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("groq_model must not be empty")
        return cleaned

    @field_validator("groq_base_url")
    @classmethod
    def validate_groq_base_url(cls, value: str) -> str:
        """Ensure the Groq base URL is a valid HTTP(S) URL without trailing slash."""
        cleaned = value.strip().rstrip("/")
        if not cleaned.startswith(("http://", "https://")):
            raise ValueError("groq_base_url must start with 'http://' or 'https://'")
        return cleaned

    def get_database_url(self) -> URL:
        """Construct the PostgreSQL connection URL safely using SQLAlchemy URL.create()."""
        raw_password = self.db_password.get_secret_value()
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=raw_password if raw_password else None,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
