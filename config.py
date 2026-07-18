"""
Configuration module for the Developer Time Tracker.
Manages file paths, database directories, and custom overrides via environment variables.
"""

import os
from pathlib import Path
from constants import DEFAULT_DATA_DIR, DEFAULT_DB_FILE, DEFAULT_REPORTS_DIR


class Config:
    """Manages system configuration settings and file paths."""

    def __init__(self) -> None:
        # Check if user overrides default directory via environment variable
        self._custom_dir = os.environ.get("DEVELOPER_TIME_TRACKER_DIR")

    @property
    def base_dir(self) -> Path:
        """Returns the base data directory path."""
        if self._custom_dir:
            return Path(self._custom_dir)
        return Path(__file__).resolve().parent

    @property
    def db_file_path(self) -> Path:
        """Returns the path to the JSON database file."""
        if self._custom_dir:
            return Path(self._custom_dir) / "tracker.json"
        return self.base_dir / DEFAULT_DB_FILE

    @property
    def reports_dir_path(self) -> Path:
        """Returns the path to the CSV export directory."""
        if self._custom_dir:
            return Path(self._custom_dir) / "reports"
        return self.base_dir / DEFAULT_REPORTS_DIR

    def ensure_directories_exist(self) -> None:
        """Helper to create necessary storage directories if missing."""
        self.db_file_path.parent.mkdir(parents=True, exist_ok=True)
        self.reports_dir_path.mkdir(parents=True, exist_ok=True)


# Global config instance
config = Config()
