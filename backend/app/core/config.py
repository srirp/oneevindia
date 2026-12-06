import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str = "OneEV India API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/oneevindia"
    )

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "https://oneevindia.pages.dev",
    ]
    # Extra origins, comma-separated (e.g. a custom domain). Set on the host as
    # EXTRA_CORS_ORIGINS=https://oneevindia.in,https://www.oneevindia.in
    EXTRA_CORS_ORIGINS: str = ""

    # Data Freshness Thresholds (in hours)
    LIVE_VERIFIED_THRESHOLD_HOURS: int = 1
    STALE_DATA_THRESHOLD_HOURS: int = 72

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
settings.BACKEND_CORS_ORIGINS = settings.BACKEND_CORS_ORIGINS + [
    o.strip().rstrip("/") for o in settings.EXTRA_CORS_ORIGINS.split(",") if o.strip()
]
