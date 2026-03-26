"""
Configuration management for PingDB application.
Loads settings from .env file and environment variables.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
ENV_PATH = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_PATH)


class Config:
    """Base configuration class."""

    # Application
    FLASK_ENV = os.getenv("FLASK_ENV", "production")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in ("true", "1", "yes")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Speedtest
    SPEEDTEST_INTERVAL_MINUTES = int(os.getenv("SPEEDTEST_INTERVAL_MINUTES", "60"))
    SPEEDTEST_SERVER_ID = os.getenv("SPEEDTEST_SERVER_ID", "")
    SPEEDTEST_API_KEY = os.getenv("SPEEDTEST_API_KEY", "")

    # Flask
    FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))

    # Database
    DB_PATH = os.getenv("DB_PATH", "./data/speedtest.db")
    DB_DIR = Path(DB_PATH).parent
    DB_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls):
        """Create config from environment variables."""
        return cls()

    def __repr__(self):
        return f"<Config: env={self.FLASK_ENV}, interval={self.SPEEDTEST_INTERVAL_MINUTES}min>"


# Create default config instance
config = Config.from_env()
