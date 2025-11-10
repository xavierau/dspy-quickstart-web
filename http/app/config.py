"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict
import os
from dotenv import load_dotenv
load_dotenv



class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Skeleton API"
    app_version: str = "0.1.0"
    debug: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Google
    google_api_key: str = os.getenv('GOOGLE_API_KEY',"")
    google_model: str = os.getenv("GOOGLE_MODEL", "gemini-2.5-flash-lite")

    # Mem0
    mem0_api_key: str = ""

    # DSPY
    dspy_model: str = "my-dspy-agent"


settings = Settings()
