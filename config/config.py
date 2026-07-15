"""
Configuration management module for SmartTodo.
Responsible for initializing workspace folders, setting up logs, and loading env configurations.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from config.constants import DB_DIR, ASSETS_DIR, BASE_DIR

# Load environment variables
load_dotenv(dotenv_path=BASE_DIR / ".env")

# App Configurations
JWT_SECRET = os.getenv("JWT_SECRET", "smart_todo_jwt_default_secret_key_2026")
LOG_LEVEL_STR = os.getenv("LOG_LEVEL", "INFO").upper()

# Ensure base directories exist
def init_directories():
    """Create necessary application directories if they do not exist."""
    directories = [
        DB_DIR,
        ASSETS_DIR,
        ASSETS_DIR / "icons",
        BASE_DIR / "config",
        BASE_DIR / "modules",
        BASE_DIR / "pages",
        BASE_DIR / "utils",
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

# Initialize logging
def init_logging():
    """Setup logging system-wide to log to both file and standard console output."""
    log_dir = BASE_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "app.log"
    
    # Map string log level to logging constants
    log_level = getattr(logging, LOG_LEVEL_STR, logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger("SmartTodo")
    logger.info("SmartTodo initialized. Log level set to %s", LOG_LEVEL_STR)

# Auto-execute directory and log configuration on import
init_directories()
init_logging()
logger = logging.getLogger("SmartTodo")
