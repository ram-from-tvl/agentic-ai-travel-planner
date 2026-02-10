"""
Configuration settings for the AI Travel Agent API.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Settings
    API_TITLE: str = "AI Travel Agent API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "A multi-agent travel assistant powered by Groq and LangGraph"
    DEBUG: bool = True
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS Settings
    CORS_ORIGINS: list[str] = ["*"]
    
    # LLM Settings (Groq)
    GROQ_API_KEY: str = ""
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    LLM_TEMPERATURE: float = 0.7
    
    # Amadeus API (Flights & Hotels)
    AMADEUS_CLIENT_ID: str = ""
    AMADEUS_CLIENT_SECRET: str = ""
    AMADEUS_HOSTNAME: str = "test"
    
    # OpenWeatherMap API
    OPENWEATHERMAP_API_KEY: str = ""
    
    # Search APIs
    TAVILY_API_KEY: Optional[str] = None
    SERPAPI_API_KEY: Optional[str] = None
    
    # Session Settings
    MAX_CONVERSATION_HISTORY: int = 50
    SESSION_TIMEOUT_MINUTES: int = 60
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience function
settings = get_settings()
