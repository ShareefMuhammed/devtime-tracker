"""
Unit tests for the tracker business logic layer of Developer Time Tracker.
"""

import sys
import unittest
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from exceptions import (
    SessionNotFoundError,
    TrackerAlreadyRunningError,
    TrackerNotRunningError,
)
from storage import JSONStorage
from tracker import TimeTracker


class TestTracker(unittest.TestCase):
    """Verifies timing workflows, double starting checks, and deletion rules."""

    def setUp(self) -> None:
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.storage = JSONStorage(Path(self.temp_file.name))
        self.tracker = TimeTracker(self.storage)

    def tearDown(self) -> None:
        path = Path(self.temp_file.name)
        if path.exists():
            path.unlink()

    def test_start_tracker(self) -> None:
        start_time = datetime(2026, 7, 17, 10, 0, 0)
        session = self.tracker.start("Portfolio", start_time=start_time)
        
        self.assertEqual(session.id, 1)
        self.assertEqual(session.project, "Portfolio")
        self.assertEqual(session.start, start_time)
        self.assertEqual(session.status, "running")
        self.assertIsNone(session.end)
        self.assertEqual(session.duration_seconds, 0)

        # Check saved state
        sessions = self.storage.load_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].project, "Portfolio")

    def test_start_tracker_already_running(self) -> None:
        self.tracker.start("Portfolio")
        
        with self.assertRaises(TrackerAlreadyRunningError):
            self.tracker.start("Python Practice")

    def test_stop_tracker(self) -> None:
        start_time = datetime(2026, 7, 17, 10, 0, 0)
        stop_time = datetime(2026, 7, 17, 12, 15, 0)  # 2 hours 15 mins (8100 seconds)
        
        self.tracker.start("Portfolio", start_time=start_time)
        session = self.tracker.stop(stop_time=stop_time)
        
        self.assertEqual(session.project, "Portfolio")
        self.assertEqual(session.status, "completed")
        self.assertEqual(session.end, stop_time)
        self.assertEqual(session.duration_seconds, 8100)

        # Verify storage updated
        sessions = self.storage.load_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].status, "completed")
        self.assertEqual(sessions[0].duration_seconds, 8100)

    def test_stop_tracker_not_running(self) -> None:
        with self.assertRaises(TrackerNotRunningError):
            self.tracker.stop()

    def test_status_idle_and_active(self) -> None:
        # Idle status
        self.assertIsNone(self.tracker.get_status())
        
        # Active status
        self.tracker.start("ProjectA")
        active = self.tracker.get_status()
        self.assertIsNotNone(active)
        self.assertEqual(active.project, "ProjectA")

    def test_delete_session(self) -> None:
        session1 = self.tracker.start("ProjectA")
        self.tracker.stop()
        session2 = self.tracker.start("ProjectB")
        self.tracker.stop()
        
        sessions = self.tracker.get_all_sessions()
        self.assertEqual(len(sessions), 2)
        
        deleted = self.tracker.delete(session1.id)
        self.assertEqual(deleted.id, session1.id)
        self.assertEqual(deleted.project, "ProjectA")
        
        sessions_after = self.tracker.get_all_sessions()
        self.assertEqual(len(sessions_after), 1)
        self.assertEqual(sessions_after[0].id, session2.id)

    def test_delete_session_not_found(self) -> None:
        with self.assertRaises(SessionNotFoundError):
            self.tracker.delete(999)


if __name__ == "__main__":
    unittest.main()
