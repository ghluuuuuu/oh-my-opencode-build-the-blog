from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "My Blog"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./blog.db"
    
    # Admin Credentials (single admin)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    
    # Session
    SESSION_EXPIRE_HOURS: int = 24
    
    # Site Settings
    SITE_TITLE: str = "My Blog"
    SITE_DESCRIPTION: str = "A simple blog powered by FastAPI"
    SITE_KEYWORDS: str = "blog, python, fastapi"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()