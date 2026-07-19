"""
Report module for Developer Time Tracker.
Processes session aggregations, statistical summaries, and exports to CSV.
"""

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from developer_time_tracker.config import EXPORT_DIR, ensure_dirs
from developer_time_tracker.constants import (
    CSV_HEADERS,
    DATETIME_STORAGE_FORMAT,
    STATUS_RUNNING,
    WEEKDAY_NAMES,
)
from developer_time_tracker.models import ProjectSummary, Session
from developer_time_tracker.storage import JSONStorage
from developer_time_tracker.utils import (
    format_duration,
    get_start_of_day,
    get_start_of_month,
    get_start_of_week,
)


class ReportGenerator:
    """Generates period reports, metrics, and handles exports."""

    def __init__(self, storage: Optional[JSONStorage] = None) -> None:
        self.storage = storage or JSONStorage()

    def _get_effective_duration(self, session: Session, now: datetime) -> int:
        """
        Calculates duration for a session.
        If running, calculates elapsed time up to 'now'.
        """
        if session.status == STATUS_RUNNING:
            elapsed = int((now - session.start).total_seconds())
            return max(0, elapsed)
        return session.duration_seconds

    def get_sessions_in_range(
        self,
        start_dt: datetime,
        end_dt: datetime,
        now: Optional[datetime] = None,
    ) -> List[Tuple[Session, int]]:
        """
        Retrieves sessions falling within the start and end range.
        Returns (Session, calculated_duration) tuples.
        """
        sessions = self.storage.load_sessions()
        ref_now = now or datetime.now()
        filtered: List[Tuple[Session, int]] = []

        for s in sessions:
            if start_dt <= s.start <= end_dt:
                dur = self._get_effective_duration(s, ref_now)
                filtered.append((s, dur))
        return filtered

    def get_summary_metrics(
        self, sessions_with_dur: List[Tuple[Session, int]]
    ) -> Dict[str, Any]:
        """
        Computes KPIs: Total duration, longest session, average session,
        unique projects.
        """
        total_time = sum(dur for _, dur in sessions_with_dur)
        num_sessions = len(sessions_with_dur)

        longest_dur = 0
        longest_proj = "N/A"
        unique_projects: Set[str] = set()

        for s, dur in sessions_with_dur:
            unique_projects.add(s.project)
            if dur > longest_dur:
                longest_dur = dur
                longest_proj = s.project

        avg_dur = int(total_time / num_sessions) if num_sessions > 0 else 0

        return {
            "total_time": total_time,
            "session_count": num_sessions,
            "longest_duration": longest_dur,
            "longest_project": longest_proj,
            "average_duration": avg_dur,
            "project_count": len(unique_projects),
        }

    def aggregate_by_project(
        self, sessions_with_dur: List[Tuple[Session, int]]
    ) -> List[ProjectSummary]:
        """Aggregates sessions by project, sorted from most active to least."""
        durations: Dict[str, int] = defaultdict(int)
        counts: Dict[str, int] = defaultdict(int)

        for s, dur in sessions_with_dur:
            durations[s.project] += dur
            counts[s.project] += 1

        summaries = [
            ProjectSummary(proj, dur, counts[proj])
            for proj, dur in durations.items()
        ]
        return sorted(
            summaries, key=lambda x: x.total_duration_seconds, reverse=True
        )

    def get_today_report(
        self, now: Optional[datetime] = None
    ) -> Tuple[List[ProjectSummary], Dict[str, Any]]:
        """Generates report metrics and project list for today."""
        ref_now = now or datetime.now()
        start = get_start_of_day(ref_now)
        end = ref_now

        sessions = self.get_sessions_in_range(start, end, ref_now)
        projects = self.aggregate_by_project(sessions)
        metrics = self.get_summary_metrics(sessions)
        return projects, metrics

    def get_weekly_report(
        self, now: Optional[datetime] = None
    ) -> Tuple[Dict[str, int], Dict[str, Any]]:
        """
        Generates daily aggregated totals for the current week starting Monday.
        """
        ref_now = now or datetime.now()
        start = get_start_of_week(ref_now)
        end = ref_now

        sessions = self.get_sessions_in_range(start, end, ref_now)
        metrics = self.get_summary_metrics(sessions)

        day_totals = {day: 0 for day in WEEKDAY_NAMES}

        for s, dur in sessions:
            day_name = s.start.strftime("%A")
            if day_name in day_totals:
                day_totals[day_name] += dur

        return day_totals, metrics

    def get_monthly_report(
        self, now: Optional[datetime] = None
    ) -> Tuple[List[ProjectSummary], Dict[str, Any]]:
        """Generates project aggregations and metrics for the current month."""
        ref_now = now or datetime.now()
        start = get_start_of_month(ref_now)
        end = ref_now

        sessions = self.get_sessions_in_range(start, end, ref_now)
        projects = self.aggregate_by_project(sessions)
        metrics = self.get_summary_metrics(sessions)
        return projects, metrics

    def export_csv(
        self,
        output_path: Optional[Path] = None,
        now: Optional[datetime] = None,
    ) -> Path:
        """
        Exports all sessions to a CSV report.
        Default location: ~/.devtracker/exports/report-YYYY-MM-DD.csv
        Override with output_path for a custom location.
        """
        ref_now = now or datetime.now()

        if output_path is not None:
            export_file = Path(output_path)
            export_file.parent.mkdir(parents=True, exist_ok=True)
        else:
            ensure_dirs()
            date_str = ref_now.strftime("%Y-%m-%d")
            export_file = EXPORT_DIR / f"report-{date_str}.csv"

        sessions = self.storage.load_sessions()
        sessions = sorted(sessions, key=lambda x: x.start, reverse=True)

        try:
            with open(export_file, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(CSV_HEADERS)

                for s in sessions:
                    dur_secs = self._get_effective_duration(s, ref_now)
                    dur_str = format_duration(dur_secs)
                    hours = round(dur_secs / 3600, 2)

                    start_str = s.start.strftime(DATETIME_STORAGE_FORMAT)
                    end_str = (
                        s.end.strftime(DATETIME_STORAGE_FORMAT)
                        if s.end
                        else "RUNNING"
                    )

                    writer.writerow(
                        [s.id, s.project, start_str, end_str, dur_str, hours]
                    )
        except PermissionError as err:
            raise PermissionError(
                f"Permission denied writing CSV export at {export_file}"
            ) from err
        except Exception as err:
            raise RuntimeError(
                f"Failed to generate CSV export: {err}"
            ) from err

        return export_file
