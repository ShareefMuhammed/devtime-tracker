"""
Unit tests for the reporting module of Developer Time Tracker.
"""

import sys
import unittest
import tempfile
import csv
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models import Session
from report import ReportGenerator
from storage import JSONStorage


class TestReport(unittest.TestCase):
    """Verifies reports aggregation logic, dynamic running elapsed times, and CSV output."""

    def setUp(self) -> None:
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.storage = JSONStorage(Path(self.temp_file.name))
        
        # Override config.db_file_path using global configs requires modifying or injecting
        self.reporter = ReportGenerator(self.storage)

        # Set up standard data
        # Thursday 2026-07-16
        self.dt_thursday = datetime(2026, 7, 16, 12, 0, 0)
        # Friday 2026-07-17 (today)
        self.dt_today = datetime(2026, 7, 17, 14, 0, 0)
        
        # Session records
        # Thursday: ProjectA 1.5h
        self.s1 = Session(
            id=1, project="ProjectA",
            start=datetime(2026, 7, 16, 9, 0, 0),
            end=datetime(2026, 7, 16, 10, 30, 0),
            duration_seconds=5400, status="completed"
        )
        # Today: ProjectA 1h
        self.s2 = Session(
            id=2, project="ProjectA",
            start=datetime(2026, 7, 17, 9, 0, 0),
            end=datetime(2026, 7, 17, 10, 0, 0),
            duration_seconds=3600, status="completed"
        )
        # Today: ProjectB 30m
        self.s3 = Session(
            id=3, project="ProjectB",
            start=datetime(2026, 7, 17, 11, 0, 0),
            end=datetime(2026, 7, 17, 11, 30, 0),
            duration_seconds=1800, status="completed"
        )
        # Today: ProjectA running (started 1h ago)
        self.s4 = Session(
            id=4, project="ProjectA",
            start=datetime(2026, 7, 17, 13, 0, 0),
            end=None, duration_seconds=0, status="running"
        )

        self.storage.save_sessions([self.s1, self.s2, self.s3, self.s4])

    def tearDown(self) -> None:
        path = Path(self.temp_file.name)
        if path.exists():
            path.unlink()

    def test_get_sessions_in_range(self) -> None:
        start = datetime(2026, 7, 17, 0, 0, 0)
        end = datetime(2026, 7, 17, 23, 59, 59)
        
        # We query for Friday July 17th. S2, S3, S4 fall in range.
        sessions = self.reporter.get_sessions_in_range(start, end, now=self.dt_today)
        self.assertEqual(len(sessions), 3)
        
        # S4 is running, duration should calculate dynamically: 13:00 to 14:00 (3600 seconds)
        s4_record = next(item for item in sessions if item[0].id == 4)
        self.assertEqual(s4_record[1], 3600)

    def test_aggregate_by_project(self) -> None:
        start = datetime(2026, 7, 17, 0, 0, 0)
        end = datetime(2026, 7, 17, 23, 59, 59)
        sessions = self.reporter.get_sessions_in_range(start, end, now=self.dt_today)
        
        aggregates = self.reporter.aggregate_by_project(sessions)
        self.assertEqual(len(aggregates), 2)
        
        # ProjectA: S2 (3600s) + S4 (3600s dynamic) = 7200s
        proj_a = next(a for a in aggregates if a.project == "ProjectA")
        self.assertEqual(proj_a.total_duration_seconds, 7200)
        self.assertEqual(proj_a.session_count, 2)

        # ProjectB: S3 (1800s)
        proj_b = next(a for a in aggregates if a.project == "ProjectB")
        self.assertEqual(proj_b.total_duration_seconds, 1800)
        self.assertEqual(proj_b.session_count, 1)

    def test_today_report(self) -> None:
        # Generate report for today (Friday July 17th)
        projects, metrics = self.reporter.get_today_report(now=self.dt_today)
        
        # Project lists
        self.assertEqual(len(projects), 2)
        self.assertEqual(projects[0].project, "ProjectA")  # Most duration first
        self.assertEqual(projects[0].total_duration_seconds, 7200)
        
        # Metrics check
        # Total: ProjectA (7200) + ProjectB (1800) = 9000s (2.5 hours)
        self.assertEqual(metrics["total_time"], 9000)
        self.assertEqual(metrics["session_count"], 3)
        self.assertEqual(metrics["longest_duration"], 3600)  # S2 (3600) or S4 (3600)
        self.assertEqual(metrics["project_count"], 2)

    def test_weekly_report(self) -> None:
        # Thursday July 16 to Friday July 17
        day_totals, metrics = self.reporter.get_weekly_report(now=self.dt_today)
        
        # Monday (July 13th) to Sunday (July 19th)
        # S1 (Thursday) -> 5400s
        self.assertEqual(day_totals["Thursday"], 5400)
        # S2+S3+S4 (Friday) -> 9000s
        self.assertEqual(day_totals["Friday"], 9000)
        # Rest of days should be 0
        self.assertEqual(day_totals["Monday"], 0)
        
        self.assertEqual(metrics["total_time"], 14400)  # 5400 + 9000
        self.assertEqual(metrics["session_count"], 4)

    def test_csv_export(self) -> None:
        # Test export triggers and constructs valid formatting csv schema
        import config as cfg
        original_reports_dir = cfg.config._custom_dir
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Override custom export path
            cfg.config._custom_dir = temp_dir
            cfg.config.ensure_directories_exist()
            
            filepath = self.reporter.export_csv(now=self.dt_today)
            self.assertTrue(filepath.exists())
            self.assertEqual(filepath.name, "report-2026-07-17.csv")
            
            # Read CSV contents
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                headers = next(reader)
                rows = list(reader)
                
            self.assertEqual(headers, ["Session ID", "Project", "Start", "End", "Duration", "Hours"])
            # 4 total sessions
            self.assertEqual(len(rows), 4)
            
            # Verify details of session 4 (running row formatting)
            running_row = next(r for r in rows if r[0] == "4")
            self.assertEqual(running_row[1], "ProjectA")
            self.assertEqual(running_row[3], "RUNNING")
            self.assertEqual(running_row[4], "1h")  # 3600 seconds = 1 hour
            self.assertEqual(running_row[5], "1.0")

        cfg.config._custom_dir = original_reports_dir


if __name__ == "__main__":
    unittest.main()
