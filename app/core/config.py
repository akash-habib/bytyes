"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation and environment variable support."""

    # Application
    app_name: str = Field(default="AI Storybook AI Module", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    app_env: Literal["development", "staging", "production"] = Field(
        default="development", description="Application environment"
    )
    debug: bool = Field(default=False, description="Debug mode")

    # Server
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")

    # Groq API
    groq_api_key: str = Field(..., description="Groq API key")
    groq_text_model: str = Field(
        default="llama-3.3-70b-versatile", description="Groq text model"
    )
    groq_vision_model: str = Field(
        default="llama-3.2-90b-vision-preview", description="Groq vision model"
    )
    groq_base_url: str = Field(
        default="https://api.groq.com/openai/v1",
        description="Groq API base URL",
    )
    
    # OpenAI API (for DALL-E image generation)
    openai_api_key: str = Field(
        default="", description="OpenAI API key for image generation (optional)"
    )
    dalle_model: str = Field(
        default="dall-e-3", description="DALL-E model for image generation"
    )
    image_size: str = Field(
        default="1024x1024", description="Generated image size"
    )

    # File Storage
    storage_dir: Path = Field(default=Path("./storage"), description="Storage directory")
    pdf_output_dir: Path = Field(
        default=Path("./storage/pdfs"), description="PDF output directory"
    )
    temp_dir: Path = Field(
        default=Path("./storage/temp"), description="Temporary files directory"
    )
    max_upload_size: int = Field(
        default=10 * 1024 * 1024, description="Maximum upload size in bytes"
    )

    # API Configuration
    api_timeout: int = Field(
        default=120, ge=10, le=300, description="API request timeout in seconds"
    )
    max_retries: int = Field(
        default=3, ge=1, le=10, description="Maximum retry attempts"
    )

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level"
    )
    log_format: Literal["json", "text"] = Field(
        default="json", description="Log output format"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("groq_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate that API key is not empty."""
        if not v or v.strip() == "":
            raise ValueError("GROQ_API_KEY cannot be empty")
        return v.strip()

    def create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.pdf_output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    settings = Settings()
    settings.create_directories()
    return settings
