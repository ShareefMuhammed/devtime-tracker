"""
Data storage layer for Developer Time Tracker.
Manages reading, writing, and atomic updates to the local JSON database file.
"""

import json
import os
from pathlib import Path
from typing import List
from config import config
from exceptions import StorageCorruptedError
from models import Session


class JSONStorage:
    """Manages the persistence of time tracking sessions to a local JSON file."""

    def __init__(self, file_path: Path = config.db_file_path) -> None:
        self.file_path = file_path

    def _ensure_initialized(self) -> None:
        """Creates the data directory and default empty JSON database if missing or empty."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            self.save_sessions([])

    def load_sessions(self) -> List[Session]:
        """Loads and returns all sessions from the database file."""
        self._ensure_initialized()
        
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as err:
            raise StorageCorruptedError(f"File is not valid JSON: {err}") from err
        except PermissionError as err:
            raise PermissionError(f"Permission denied accessing database at {self.file_path}: {err}") from err
        except Exception as err:
            raise StorageCorruptedError(f"Failed to read database: {err}") from err

        if not isinstance(data, list):
            raise StorageCorruptedError("Root element of tracking database must be a JSON array.")

        sessions = []
        for index, item in enumerate(data):
            try:
                sessions.append(Session.from_dict(item))
            except ValueError as err:
                raise StorageCorruptedError(f"Invalid record at index {index}: {err}") from err

        return sessions

    def save_sessions(self, sessions: List[Session]) -> None:
        """Saves the sessions list to the database file atomically."""
        data = [session.to_dict() for session in sessions]
        
        # Ensure target directory exists
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write atomically using a temporary file in the same directory
        temp_file = self.file_path.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Replace original file with the fully written temp file
            # os.replace is atomic on POSIX, and will overwrite on Windows
            os.replace(temp_file, self.file_path)
        except PermissionError as err:
            # Clean up temp file if it was created
            if temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass
            raise PermissionError(f"Permission denied writing database at {self.file_path}: {err}") from err
        except Exception as err:
            if temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass
            raise StorageCorruptedError(f"Failed to write database: {err}") from err
