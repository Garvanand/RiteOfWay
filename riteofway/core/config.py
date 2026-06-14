"""
RiteOfWay Configuration settings.
"""
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "mock-key")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "mock-key")
    database_url: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost:5432/agentos")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/5")
    
    # Portal Credentials
    consumer_user: str = os.getenv("CONSUMER_HELPLINE_USER", "")
    consumer_pass: str = os.getenv("CONSUMER_HELPLINE_PASS", "")
    epfo_uan: str = os.getenv("EPFO_UAN", "")
    epfo_pass: str = os.getenv("EPFO_PASS", "")
    
    # Non-negotiable legal constraint applied to every generated document
    LEGAL_DISCLAIMER: str = (
        "\n\n***\n"
        "This document was prepared with AI assistance. Please review before filing. "
        "For complex legal matters, consult a qualified advocate. "
        "This system does not provide legal advice."
    )

    class Config:
        env_file = ".env"
        extra = "ignore"

def get_settings():
    return Settings()
