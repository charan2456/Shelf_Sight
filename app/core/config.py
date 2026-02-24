from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "ShelfSight AI"
    VERSION: str = "2.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database - Standardized on PostgreSQL
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/shelfsight"
    
    # Redis for Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # AI Configuration
    DEFAULT_MODEL: str = "yolov8n-seg.pt"  # Segmentation model for precise footprints
    CONFIDENCE_THRESHOLD: float = 0.25
    TILE_SIZE: int = 640
    TILE_OVERLAP: float = 0.15
    
    # Logging
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
