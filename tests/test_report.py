"""
Unit tests for the reporting module.
"""

import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from developer_time_tracker.models import Session
from developer_time_tracker.report import ReportGenerator
from developer_time_tracker.storage import JSONStorage


class TestReport(unittest.TestCase):
    """Verifies report aggregation logic and CSV output."""

    def setUp(self) -> None:
        self.temp_file = tempfile.NamedTemporaryFile(
            delete=False, suffix=".json"
        )
        self.temp_file.close()
        self.storage = JSONStorage(Path(self.temp_file.name))
        self.reporter = ReportGenerator(self.storage)

        self.dt_thursday = datetime(2026, 7, 16, 12, 0, 0)
        self.dt_today = datetime(2026, 7, 17, 14, 0, 0)

        self.s1 = Session(
            id=1, project="ProjectA",
            start=datetime(2026, 7, 16, 9, 0, 0),
            end=datetime(2026, 7, 16, 10, 30, 0),
            duration_seconds=5400, status="completed",
        )
        self.s2 = Session(
            id=2, project="ProjectA",
            start=datetime(2026, 7, 17, 9, 0, 0),
            end=datetime(2026, 7, 17, 10, 0, 0),
            duration_seconds=3600, status="completed",
        )
        self.s3 = Session(
            id=3, project="ProjectB",
            start=datetime(2026, 7, 17, 11, 0, 0),
            end=datetime(2026, 7, 17, 11, 30, 0),
            duration_seconds=1800, status="completed",
        )
        self.s4 = Session(
            id=4, project="ProjectA",
            start=datetime(2026, 7, 17, 13, 0, 0),
            end=None, duration_seconds=0, status="running",
        )

        self.storage.save_sessions([self.s1, self.s2, self.s3, self.s4])

    def tearDown(self) -> None:
        path = Path(self.temp_file.name)
        if path.exists():
            path.unlink()

    def test_get_sessions_in_range(self) -> None:
        start = datetime(2026, 7, 17, 0, 0, 0)
        end = datetime(2026, 7, 17, 23, 59, 59)

        sessions = self.reporter.get_sessions_in_range(
            start, end, now=self.dt_today
        )
        self.assertEqual(len(sessions), 3)

        s4_record = next(item for item in sessions if item[0].id == 4)
        self.assertEqual(s4_record[1], 3600)

    def test_aggregate_by_project(self) -> None:
        start = datetime(2026, 7, 17, 0, 0, 0)
        end = datetime(2026, 7, 17, 23, 59, 59)
        sessions = self.reporter.get_sessions_in_range(
            start, end, now=self.dt_today
        )

        aggregates = self.reporter.aggregate_by_project(sessions)
        self.assertEqual(len(aggregates), 2)

        proj_a = next(a for a in aggregates if a.project == "ProjectA")
        self.assertEqual(proj_a.total_duration_seconds, 7200)
        self.assertEqual(proj_a.session_count, 2)

        proj_b = next(a for a in aggregates if a.project == "ProjectB")
        self.assertEqual(proj_b.total_duration_seconds, 1800)
        self.assertEqual(proj_b.session_count, 1)

    def test_today_report(self) -> None:
        projects, metrics = self.reporter.get_today_report(now=self.dt_today)

        self.assertEqual(len(projects), 2)
        self.assertEqual(projects[0].project, "ProjectA")
        self.assertEqual(projects[0].total_duration_seconds, 7200)

        self.assertEqual(metrics["total_time"], 9000)
        self.assertEqual(metrics["session_count"], 3)
        self.assertEqual(metrics["longest_duration"], 3600)
        self.assertEqual(metrics["project_count"], 2)

    def test_weekly_report(self) -> None:
        day_totals, metrics = self.reporter.get_weekly_report(now=self.dt_today)

        self.assertEqual(day_totals["Thursday"], 5400)
        self.assertEqual(day_totals["Friday"], 9000)
        self.assertEqual(day_totals["Monday"], 0)

        self.assertEqual(metrics["total_time"], 14400)
        self.assertEqual(metrics["session_count"], 4)

    def test_csv_export(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "test-export.csv"
            filepath = self.reporter.export_csv(
                output_path=output_path, now=self.dt_today
            )
            self.assertTrue(filepath.exists())

            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                headers = next(reader)
                rows = list(reader)

            self.assertEqual(
                headers,
                ["Session ID", "Project", "Start", "End", "Duration", "Hours"],
            )
            self.assertEqual(len(rows), 4)

            running_row = next(r for r in rows if r[0] == "4")
            self.assertEqual(running_row[1], "ProjectA")
            self.assertEqual(running_row[3], "RUNNING")
            self.assertEqual(running_row[4], "1h")
            self.assertEqual(running_row[5], "1.0")


if __name__ == "__main__":
    unittest.main()
