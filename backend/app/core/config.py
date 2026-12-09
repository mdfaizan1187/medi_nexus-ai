from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    APP_NAME: str = "MediNexus AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    CORS_ORIGINS: str = "http://localhost:5173"
    LOG_LEVEL: str = "INFO"
    FORECAST_DEFAULT_HORIZON: int = 14
    FORECAST_HISTORY_DAYS: int = 90
    MAX_SIMULATION_HORIZON: int = 90
    DEMO_MODE_ENABLED: bool = False
    DEMO_TOKEN_SECRET: str = ""
    DEMO_TOKEN_TTL_SECONDS: int = 7200
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def cors_origins(self) -> list[str]:
        return [x.strip() for x in self.CORS_ORIGINS.split(",") if x.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()
