"""
Configuration settings for EduBlockVerify
"""

import os
from typing import List, Optional
from pydantic import BaseSettings, validator


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_SECRET: str = "your-jwt-secret-change-in-production"
    DEBUG: bool = True
    RELOAD: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/vidyapramanik"
    REDIS_URL: str = "redis://localhost:6379"
    
    # ML Services
    ML_LAYOUT_SERVICE_URL: str = "http://localhost:8001"
    ML_PHOTO_SERVICE_URL: str = "http://localhost:8002"
    ML_SEAL_SERVICE_URL: str = "http://localhost:8003"
    ML_SIGNATURE_SERVICE_URL: str = "http://localhost:8004"
    
    # Blockchain
    RPC_URL: str = "https://sepolia.infura.io/v3/your-api-key"
    PRIVATE_KEY: str = "your-private-key-for-testnet-only"
    ANCHOR_CONTRACT_ADDRESS: str = "0x0000000000000000000000000000000000000000"
    REGISTRY_CONTRACT_ADDRESS: str = "0x0000000000000000000000000000000000000000"
    CHAIN_ID: int = 11155111
    
    # File Storage (Cloudflare R2)
    R2_ACCOUNT_ID: str = "your-r2-account-id"
    R2_ACCESS_KEY_ID: str = "your-r2-access-key"
    R2_SECRET_ACCESS_KEY: str = "your-r2-secret-key"
    R2_BUCKET_NAME: str = "vidyapramanik-certificates"
    R2_ENDPOINT_URL: str = "https://your-account-id.r2.cloudflarestorage.com"
    MAX_FILE_SIZE: int = 10485760  # 10MB
    
    # Security
    ENCRYPTION_KEY: str = "your-encryption-key-32-chars-long"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    
    @validator('ALLOWED_ORIGINS', pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    @validator('SECRET_KEY')
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError('SECRET_KEY must be at least 32 characters long')
        return v
    
    @validator('ENCRYPTION_KEY')
    def validate_encryption_key(cls, v):
        if len(v) != 32:
            raise ValueError('ENCRYPTION_KEY must be exactly 32 characters long')
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
