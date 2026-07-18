"""
Unit tests for the utils module of Developer Time Tracker.
"""

import sys
import unittest
from datetime import datetime
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from exceptions import ValidationError
from utils import (
    format_duration,
    get_start_of_day,
    get_start_of_month,
    get_start_of_week,
    validate_project_name,
)


class TestUtils(unittest.TestCase):
    """Verifies time formatting, validations, and date conversions."""

    def test_format_duration(self) -> None:
        self.assertEqual(format_duration(15), "15s")
        self.assertEqual(format_duration(90), "1m 30s")
        self.assertEqual(format_duration(3600), "1h")
        self.assertEqual(format_duration(7385), "2h 3m 5s")
        self.assertEqual(format_duration(0), "0s")
        self.assertEqual(format_duration(-10), "0s")

    def test_validate_project_name(self) -> None:
        self.assertEqual(validate_project_name("  Portfolio  "), "Portfolio")
        self.assertEqual(validate_project_name("Project-123_abc"), "Project-123_abc")
        
        with self.assertRaises(ValidationError):
            validate_project_name("")
        with self.assertRaises(ValidationError):
            validate_project_name("   ")
        with self.assertRaises(ValidationError):
            validate_project_name("Project#One")
        with self.assertRaises(ValidationError):
            validate_project_name("data/db")

    def test_date_helpers(self) -> None:
        # Thursday 2026-07-16 14:30:15
        dt = datetime(2026, 7, 16, 14, 30, 15)
        
        # Start of day
        self.assertEqual(get_start_of_day(dt), datetime(2026, 7, 16, 0, 0, 0))
        
        # Start of week (Monday of that week: 2026-07-13)
        self.assertEqual(get_start_of_week(dt), datetime(2026, 7, 13, 0, 0, 0))
        
        # Start of month (2026-07-01)
        self.assertEqual(get_start_of_month(dt), datetime(2026, 7, 1, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
