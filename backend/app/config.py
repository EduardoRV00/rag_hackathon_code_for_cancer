"""Application configuration loading via environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Code4Cancer Backend"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = Field(default="change-me", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=60 * 24, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    sqlite_db_path: str = Field(default="sqlite:///./backend/data/app.db", alias="SQLITE_DB_PATH")
    sqlite_echo: bool = Field(default=False, alias="SQLITE_ECHO")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    openai_temperature: float = Field(default=0.2, alias="OPENAI_TEMPERATURE")
    openai_transcribe_model: str = Field(default="gpt-4o-mini-transcribe", alias="OPENAI_TRANSCRIBE_MODEL")
    openai_tts_model: str = Field(default="tts-1", alias="OPENAI_TTS_MODEL")
    openai_tts_voice: str = Field(default="alloy", alias="OPENAI_TTS_VOICE")

    whatsapp_api_url: str | None = Field(default=None, alias="WHATSAPP_API_URL")
    whatsapp_api_token: str | None = Field(default=None, alias="WHATSAPP_API_TOKEN")
    whatsapp_phone_number_id: str | None = Field(default=None, alias="WHATSAPP_PHONE_NUMBER_ID")

    rag_max_context_chunks: int = Field(default=3, alias="RAG_MAX_CONTEXT_CHUNKS")
    rag_similarity_threshold: float = Field(default=0.15, alias="RAG_SIMILARITY_THRESHOLD")

    data_dir: Path = Field(default_factory=lambda: Path("backend/data"))


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    return settings


settings = get_settings()
