"""
Constants for the Developer Time Tracker application.
Defines system-wide formatting, file paths, and state values.
"""

from pathlib import Path

# Application Names and Directories
APP_NAME = "Developer Time Tracker"
DEFAULT_DATA_DIR = Path("data")
DEFAULT_DB_FILE = DEFAULT_DATA_DIR / "tracker.json"
DEFAULT_REPORTS_DIR = Path("reports")

# Session Status Types
STATUS_RUNNING = "running"
STATUS_COMPLETED = "completed"

# Time & Date Formats
# ISO 8601 representation used for persistent JSON storage
DATETIME_STORAGE_FORMAT = "%Y-%m-%dT%H:%M:%S"

# Human readable representation formats
TIME_DISPLAY_FORMAT = "%I:%M %p"  # e.g., 09:20 AM
DATE_DISPLAY_FORMAT = "%Y-%m-%d"  # e.g., 2026-07-17

# Export configurations
CSV_HEADERS = ["Session ID", "Project", "Start", "End", "Duration", "Hours"]
