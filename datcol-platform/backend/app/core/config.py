from pydantic_settings import BaseSettings # type: ignore
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Project
    PROJECT_NAME: str = "Data Collection Platform"
    VERSION: str = "2.0.0"
    DEBUG: bool = True
    
    # Database
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "datcol_platform"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Application Configuration (from .env)
    APP_NAME: str = "DataCol Platform"
    APP_VERSION: str = "2.0.0"
    ENVIRONMENT: str = "development"
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: str = "100MB"
    ALLOWED_FILE_TYPES: str = ".txt,.json,.csv,.jpg,.jpeg,.png,.mp3,.wav,.mp4,.avi"
    ALLOWED_EXTENSIONS: List[str] = [
        "txt", "pdf", "doc", "docx",
        "jpg", "jpeg", "png", "gif", "bmp", "tiff",
        "mp3", "wav", "flac", "aac", "ogg",
        "mp4", "avi", "mov", "wmv", "flv", "webm"
    ]
    
    # Email Configuration
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = 587
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_USERNAME: str = ""
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # External Services
    OPENAI_API_KEY: str = ""
    GOOGLE_CLOUD_KEY: str = ""
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001"
    ]
    
    # Processing
    ENABLE_AUDIO_PROCESSING: bool = True
    ENABLE_VIDEO_PROCESSING: bool = True
    ENABLE_IMAGE_PROCESSING: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
