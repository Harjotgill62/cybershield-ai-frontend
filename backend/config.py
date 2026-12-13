from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
    app_name: str = "CyberShield AI"
    app_version: str = "1.0.0"
    database_url: str = "sqlite:///./data/cybershield.db"
    cors_origins: str = "http://localhost:5173"
    max_upload_mb: int = 20
    model_dir: str = "models"
    model_version: str = "demo-synthetic-1.0"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    @property
    def cors_origin_list(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

@lru_cache
def get_settings():
    return Settings()
