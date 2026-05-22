"""
JARVIS Configuration — Pydantic Settings.

All configuration is loaded from environment variables / .env file.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    jarvis_env: Literal["development", "staging", "production"] = "development"
    jarvis_debug: bool = True
    jarvis_host: str = "127.0.0.1"
    jarvis_port: int = 8741
    jarvis_secret_key: str = "change-me-to-a-random-secret-key"

    # --- AI / Gemini ---
    google_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_temperature: float = 0.7
    gemini_max_tokens: int = 8192

    # --- Voice ---
    whisper_model: str = "base"
    whisper_language: str = "en"
    porcupine_access_key: str = ""
    tts_engine: Literal["edge-tts", "elevenlabs"] = "edge-tts"
    tts_voice: str = "en-US-GuyNeural"

    # --- ElevenLabs (optional) ---
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = ""

    # --- Database ---
    database_url: str = "sqlite+aiosqlite:///./jarvis.db"

    # --- Security ---
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 1440

    # --- System ---
    log_level: str = "INFO"
    enable_gpu: bool = False
    max_workers: int = 4

    @property
    def is_development(self) -> bool:
        return self.jarvis_env == "development"

    @property
    def is_production(self) -> bool:
        return self.jarvis_env == "production"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parent.parent

    @property
    def data_dir(self) -> Path:
        path = self.project_root / "data"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def models_dir(self) -> Path:
        path = self.project_root / "models"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def logs_dir(self) -> Path:
        path = self.project_root / "logs"
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get cached application settings singleton."""
    return Settings()
