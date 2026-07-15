"""
Constants configuration file for SmartTodo application.
Defines system-wide categories, priorities, statuses, date formats, and styling maps.
"""

import os
from pathlib import Path

# Base Directories
BASE_DIR = Path(__file__).resolve().parent.parent

# Database Files
DB_DIR = BASE_DIR / "database"
USERS_DB = DB_DIR / "users.json"
TASKS_DB = DB_DIR / "tasks.json"
HISTORY_DB = DB_DIR / "history.json"

# Assets
ASSETS_DIR = BASE_DIR / "assets"
STYLE_CSS = ASSETS_DIR / "style.css"
LOGO_PNG = ASSETS_DIR / "logo.png"

# Tasks Config
PRIORITIES = {
    "Low": {
        "color": "#2ecc71",     # Emerald green
        "bg_color": "rgba(46, 204, 113, 0.15)",
        "priority_level": 1
    },
    "Medium": {
        "color": "#f1c40f",  # Warm yellow
        "bg_color": "rgba(241, 196, 15, 0.15)",
        "priority_level": 2
    },
    "High": {
        "color": "#e74c3c",    # Alizarin red
        "bg_color": "rgba(231, 76, 60, 0.15)",
        "priority_level": 3
    }
}

STATUSES = {
    "Pending": {
        "color": "#3498db",     # Sky blue
        "bg_color": "rgba(52, 152, 219, 0.15)"
    },
    "Completed": {
        "color": "#2ecc71",   # Emerald green
        "bg_color": "rgba(46, 204, 113, 0.15)"
    }
}

CATEGORIES = [
    "Work",
    "Personal",
    "Shopping",
    "Health",
    "Finance",
    "Education",
    "Other"
]

# Date/Time Formats
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
TIME_FORMAT = "%I:%M %p"

# Session Keys
SESSION_LOGGED_IN = "logged_in"
SESSION_USER_ID = "user_id"
SESSION_USERNAME = "username"
SESSION_USER_EMAIL = "user_email"
SESSION_THEME = "theme"

# Themes
THEME_DARK = "dark"
THEME_LIGHT = "light"
