"""Configuration module for FastAPI application.

This module provides settings management using pydantic-settings
with support for environment variables and .env file loading.
"""

import os
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file.

    Attributes:
        telegram_bot_token: Token for Telegram bot API
        database_url: Database connection URL
        wb_api_key: Wildberries API key
        api_host: Host address for API server (default: "0.0.0.0")
        api_port: Port number for API server (default: 8000)
        debug: Enable debug mode (default: False)
        environment: Application environment (default: "development")
        secret_key: Secret key for cryptographic operations
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    telegram_bot_token: str = Field(
        ...,
        description="Telegram bot token from BotFather",
        min_length=1,
    )

    database_url: str = Field(
        ...,
        description="Database connection URL (e.g., postgresql+asyncpg://user:pass@localhost/db)",
        min_length=1,
    )

    wb_api_key: str = Field(
        ...,
        description="Wildberries API key for seller API access",
        min_length=1,
    )

    api_host: str = Field(
        default="0.0.0.0",
        description="Host address for API server",
    )

    api_port: int = Field(
        default=8000,
        description="Port number for API server",
        ge=1,
        le=65535,
    )

    debug: bool = Field(
        default=False,
        description="Enable debug mode for detailed error messages",
    )

    environment: str = Field(
        default="development",
        description="Application environment (development, staging, production)",
    )

    secret_key: str = Field(
        ...,
        description="Secret key for JWT tokens and cryptographic operations",
        min_length=32,
    )

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment value.

        Args:
            v: Environment string value

        Returns:
            Validated environment string

        Raises:
            ValueError: If environment is not one of allowed values
        """
        allowed_environments = ["development", "staging", "production"]
        if v.lower() not in allowed_environments:
            raise ValueError(
                f"Environment must be one of {allowed_environments}, got: {v}"
            )
        return v.lower()

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Validate secret key length.

        Args:
            v: Secret key string

        Returns:
            Validated secret key

        Raises:
            ValueError: If secret key is too short
        """
        if len(v) < 32:
            raise ValueError(
                "Secret key must be at least 32 characters long for security"
            )
        return v

    def __init__(self, **kwargs) -> None:
        """Initialize settings with error handling.

        Args:
            **kwargs: Settings values

        Raises:
            ValueError: If required settings are missing or invalid
        """
        try:
            super().__init__(**kwargs)
        except Exception as e:
            raise ValueError(
                f"Failed to load settings: {str(e)}. "
                "Please check your .env file and environment variables."
            ) from e


def get_settings() -> Settings:
    """Get application settings instance.

    Creates a singleton instance of Settings loaded from environment
    variables and .env file.

    Returns:
        Settings instance with loaded configuration

    Raises:
        ValueError: If required settings cannot be loaded
    """
    try:
        return Settings()
    except Exception as e:
        error_msg = (
            "Failed to initialize application settings. "
            "Please ensure all required environment variables are set:\n"
            "- TELEGRAM_BOT_TOKEN\n"
            "- DATABASE_URL\n"
            "- WB_API_KEY\n"
            "- SECRET_KEY\n\n"
            f"Error: {str(e)}"
        )
        raise ValueError(error_msg) from e


# Global settings instance
settings: Optional[Settings] = None


def load_settings() -> Settings:
    """Load and cache settings instance.

    Returns:
        Cached Settings instance
    """
    global settings
    if settings is None:
        settings = get_settings()
    return settings
