"""
Configuration settings for Smart Attendance System
Uses Pydantic for validation and environment variable management
"""
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "Smart Attendance System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str = Field(default="sqlite:///./attendance.db")
    
    # Security
    SECRET_KEY: str = Field(min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Encryption (AES-256)
    ENCRYPTION_KEY: str = Field(min_length=64)  # 32 bytes hex = 64 chars
    SALT: str = Field(min_length=16)
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # File Storage
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    UPLOAD_DIR: Path = Field(default=Path("./data/student_images"))
    SNAPSHOT_DIR: Path = Field(default=Path("./data/frame_snapshots"))
    EXPORT_DIR: Path = Field(default=Path("./data/exports"))
    MAX_UPLOAD_SIZE_MB: int = 500
    
    # Face Recognition
    RECOGNITION_THRESHOLD: float = Field(default=0.6, ge=0.0, le=1.0)
    LIVENESS_THRESHOLD: float = Field(default=0.8, ge=0.0, le=1.0)
    MIN_FACE_SIZE: int = Field(default=80, ge=20)
    MIN_IMAGES_PER_STUDENT: int = Field(default=5, ge=1)
    MAX_IMAGES_PER_STUDENT: int = Field(default=10, ge=1)
    
    # Camera
    DEFAULT_CAMERA_INDEX: int = 0
    CAMERA_RESOLUTION_WIDTH: int = 1280
    CAMERA_RESOLUTION_HEIGHT: int = 720
    CAMERA_FPS: int = 30
    
    # Model Paths
    FACE_DETECTOR_MODEL: Path = Field(default=Path("./models/face_detector/mtcnn.pth"))
    FACE_RECOGNIZER_MODEL: Path = Field(default=Path("./models/face_recognizer/buffalo_l.onnx"))
    LIVENESS_MODEL: Path = Field(default=Path("./models/liveness_detector/minifasnet.pth"))
    FAISS_INDEX_PATH: Path = Field(default=Path("./models/faiss_index/index.faiss"))
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Path = Field(default=Path("./logs/app.log"))
    LOG_MAX_BYTES: int = 10485760  # 10MB
    LOG_BACKUP_COUNT: int = 5
    
    # Email (optional)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@attendance.system"
    
    # Session
    SESSION_TIMEOUT_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    
    # Data Retention (days)
    ATTENDANCE_RETENTION_DAYS: int = 2555  # ~7 years
    AUDIT_LOG_RETENTION_DAYS: int = 1825   # ~5 years
    SNAPSHOT_RETENTION_DAYS: int = 365     # 1 year
    
    @validator('UPLOAD_DIR', 'SNAPSHOT_DIR', 'EXPORT_DIR', 'LOG_FILE', pre=True)
    def resolve_paths(cls, v, values):
        """Convert string paths to absolute Path objects"""
        if isinstance(v, str):
            path = Path(v)
            if not path.is_absolute():
                base_dir = values.get('BASE_DIR', Path(__file__).resolve().parent.parent)
                path = base_dir / path
            return path
        return v
    
    def get_cors_origins_list(self) -> List[str]:
        """Get CORS origins as list"""
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(',')]
        return []
    
    def create_directories(self):
        """Create required directories if they don't exist"""
        directories = [
            self.UPLOAD_DIR,
            self.SNAPSHOT_DIR,
            self.EXPORT_DIR,
            self.LOG_FILE.parent,
            self.FACE_DETECTOR_MODEL.parent,
            self.FACE_RECOGNIZER_MODEL.parent,
            self.LIVENESS_MODEL.parent,
            self.FAISS_INDEX_PATH.parent,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Create required directories on import
settings.create_directories()
