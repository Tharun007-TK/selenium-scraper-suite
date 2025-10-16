"""Configuration management for the scraper application"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = BASE_DIR / "src"
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class Settings:
    """Application settings from environment variables"""

    # Selenium Configuration
    CHROMEDRIVER_PATH: str = os.getenv("CHROMEDRIVER_PATH", "./chromedriver.exe")
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"
    INCOGNITO: bool = os.getenv("INCOGNITO", "true").lower() == "true"
    TIMEOUT: int = int(os.getenv("TIMEOUT", "30"))
    PAGE_LOAD_TIMEOUT: int = int(os.getenv("PAGE_LOAD_TIMEOUT", "60"))
    IMPLICIT_WAIT: int = int(os.getenv("IMPLICIT_WAIT", "10"))

    # FastAPI Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/scraper.db")

    # Application Settings
    MAX_WORKERS: int = int(os.getenv("MAX_WORKERS", "3"))
    SCRAPE_INTERVAL: int = int(os.getenv("SCRAPE_INTERVAL", "3600"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY: int = int(os.getenv("RETRY_DELAY", "5"))

    # Paths
    DATA_DIR: Path = DATA_DIR
    LOG_DIR: Path = LOG_DIR
    BASE_DIR: Path = BASE_DIR

    @classmethod
    def to_dict(cls) -> dict:
        """Convert settings to dictionary"""
        return {k: v for k, v in cls.__dict__.items() if not k.startswith("_")}


settings = Settings()
