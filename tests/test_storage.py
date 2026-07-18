"""
Unit tests for the storage layer of Developer Time Tracker.
"""

import sys
import unittest
import tempfile
import json
from datetime import datetime
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from exceptions import StorageCorruptedError
from models import Session
from storage import JSONStorage


class TestStorage(unittest.TestCase):
    """Verifies reading, writing, and corruption checks of the database."""

    def setUp(self) -> None:
        # Create a temp file for database
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.storage = JSONStorage(Path(self.temp_file.name))

    def tearDown(self) -> None:
        # Clean up the temp file
        path = Path(self.temp_file.name)
        if path.exists():
            path.unlink()
        # Clean up temporary backup files if any
        tmp_path = path.with_suffix(".tmp")
        if tmp_path.exists():
            tmp_path.unlink()

    def test_ensure_initialized(self) -> None:
        path = Path(self.temp_file.name)
        if path.exists():
            path.unlink()
            
        sessions = self.storage.load_sessions()
        self.assertEqual(sessions, [])
        self.assertTrue(path.exists())

    def test_save_and_load(self) -> None:
        start_time = datetime(2026, 7, 17, 9, 0, 0)
        end_time = datetime(2026, 7, 17, 10, 30, 0)
        
        session1 = Session(
            id=1,
            project="ProjectA",
            start=start_time,
            end=end_time,
            duration_seconds=5400,
            status="completed",
        )
        
        session2 = Session(
            id=2,
            project="ProjectB",
            start=start_time,
            end=None,
            duration_seconds=0,
            status="running",
        )
        
        self.storage.save_sessions([session1, session2])
        
        loaded = self.storage.load_sessions()
        self.assertEqual(len(loaded), 2)
        
        self.assertEqual(loaded[0].id, 1)
        self.assertEqual(loaded[0].project, "ProjectA")
        self.assertEqual(loaded[0].duration_seconds, 5400)
        self.assertEqual(loaded[0].status, "completed")
        self.assertEqual(loaded[0].start, start_time)
        self.assertEqual(loaded[0].end, end_time)

        self.assertEqual(loaded[1].id, 2)
        self.assertEqual(loaded[1].project, "ProjectB")
        self.assertEqual(loaded[1].duration_seconds, 0)
        self.assertEqual(loaded[1].status, "running")
        self.assertEqual(loaded[1].start, start_time)
        self.assertIsNone(loaded[1].end)

    def test_corrupted_json(self) -> None:
        # Write invalid raw JSON
        with open(self.temp_file.name, "w", encoding="utf-8") as f:
            f.write("{ invalid json data ... }")
            
        with self.assertRaises(StorageCorruptedError):
            self.storage.load_sessions()

    def test_invalid_json_schema(self) -> None:
        # Valid JSON but not list
        with open(self.temp_file.name, "w", encoding="utf-8") as f:
            json.dump({"sessions": []}, f)
            
        with self.assertRaises(StorageCorruptedError):
            self.storage.load_sessions()

        # List but has missing start date
        invalid_data = [{"id": 1, "project": "P1", "start": "", "status": "running"}]
        with open(self.temp_file.name, "w", encoding="utf-8") as f:
            json.dump(invalid_data, f)
            
        with self.assertRaises(StorageCorruptedError):
            self.storage.load_sessions()


if __name__ == "__main__":
    unittest.main()
