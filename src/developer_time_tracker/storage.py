"""
Data storage layer for Developer Time Tracker.
Manages reading, writing, and atomic updates to the local JSON database file.
"""

import json
import os
from pathlib import Path
from typing import List, Optional

from developer_time_tracker.config import DATA_FILE, ensure_dirs
from developer_time_tracker.exceptions import StorageCorruptedError
from developer_time_tracker.models import Session


class JSONStorage:
    """Manages persistence of time tracking sessions to a local JSON file."""

    def __init__(self, file_path: Optional[Path] = None) -> None:
        self.file_path = file_path if file_path is not None else DATA_FILE

    def _ensure_initialized(self) -> None:
        """Creates the data directory and empty JSON file if missing."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            self._write_raw([])

    def _read_raw(self) -> list:
        """Reads raw JSON list from disk."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as err:
            raise StorageCorruptedError(
                f"File is not valid JSON: {err}"
            ) from err
        except PermissionError as err:
            raise PermissionError(
                f"Permission denied reading {self.file_path}"
            ) from err

    def _write_raw(self, data: list) -> None:
        """Atomically writes a list to disk (temp file + os.replace)."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temp_file = self.file_path.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(temp_file, self.file_path)
        except PermissionError as err:
            self._cleanup_temp(temp_file)
            raise PermissionError(
                f"Permission denied writing to {self.file_path}"
            ) from err
        except Exception as err:
            self._cleanup_temp(temp_file)
            raise StorageCorruptedError(
                f"Failed to write database: {err}"
            ) from err

    @staticmethod
    def _cleanup_temp(temp_file: Path) -> None:
        """Best-effort removal of a temp file."""
        try:
            if temp_file.exists():
                temp_file.unlink()
        except Exception:
            pass

    def load_sessions(self) -> List[Session]:
        """Loads and returns all sessions from the database file."""
        self._ensure_initialized()
        data = self._read_raw()

        if not isinstance(data, list):
            raise StorageCorruptedError(
                "Root element of tracking database must be a JSON array."
            )

        sessions: List[Session] = []
        for index, item in enumerate(data):
            try:
                sessions.append(Session.from_dict(item))
            except ValueError as err:
                raise StorageCorruptedError(
                    f"Invalid record at index {index}: {err}"
                ) from err
        return sessions

    def save_sessions(self, sessions: List[Session]) -> None:
        """Saves the sessions list to the database file atomically."""
        data = [session.to_dict() for session in sessions]
        self._write_raw(data)
