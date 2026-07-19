"""
Configuration module for the Developer Time Tracker.
Manages file paths using OS-appropriate user-level storage locations.

Data lives in ~/.devtracker/ so that the CLI works from ANY directory.
"""

import os
from pathlib import Path

APP_DIR = Path(os.environ.get("DEVTRACKER_DIR", Path.home() / ".devtracker"))
DATA_FILE = APP_DIR / "tracker.json"
EXPORT_DIR = APP_DIR / "exports"


def ensure_dirs() -> None:
    """Creates the application directories if they don't exist."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
