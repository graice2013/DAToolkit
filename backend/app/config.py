"""
Application Configuration
"""

from typing import Any, List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application Settings from Environment Variables or .env file"""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # Application
    app_name: str = "DataMind"
    version: str = "1.0.0"
    debug: bool = True
    api_prefix: str = "/api/v1"
    secret_key: str = "your-super-secret-key"
    algorithm: str = "HS256"

    # Security
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Database
    database_url: str = "sqlite:///./datamind.db"

    # CORS
    backend_cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # File Storage
    upload_dir: str = "./uploads"
    max_upload_size: int = 104857600

    # Default Admin
    first_superuser_username: str = "admin"
    first_superuser_password: str = "admin123"
    first_superuser_email: str = "admin@example.com"


settings = Settings()
