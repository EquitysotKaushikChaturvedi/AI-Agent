from pydantic_settings import BaseSettings
from typing import Optional
import sys

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    OPENAI_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "gemini"
    REDIS_URL: str = "redis://localhost:6379"

    class Config:
        env_file = ".env"

try:
    settings = Settings()
except Exception as e:
    print(f"CRITICAL: Missing or invalid environment variables.\n{e}")
    sys.exit(1)
