"""
Configuration management for JobMatch Newsletter
Centralizes all configuration and validates environment variables
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY must be set in environment variables")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./jobmatch.db")
    
    # Gemini AI
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY must be set in environment variables")
    
    # Email Configuration
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    SENDER_EMAIL: str = os.getenv("SENDER_EMAIL", "noreply@jobmatch.com")
    
    # Application Settings
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    TEMP_DIR: str = os.getenv("TEMP_DIR", "/tmp")
    
    # Job Search Settings
    DEFAULT_LOCATION: str = os.getenv("DEFAULT_LOCATION", "Dhaka, Bangladesh")
    JOBS_PER_QUERY: int = int(os.getenv("JOBS_PER_QUERY", "15"))
    MAX_MATCHES: int = int(os.getenv("MAX_MATCHES", "100"))
    
    # JWT Settings
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))  # 7 days
    ALGORITHM: str = "HS256"

# Create singleton instance
config = Config()
