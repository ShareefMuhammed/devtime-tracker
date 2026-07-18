"""
Data models for the Developer Time Tracker.
Defines python dataclasses used throughout the domain layer.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional
from constants import DATETIME_STORAGE_FORMAT, STATUS_RUNNING


@dataclass
class Session:
    """Represents a single time-tracking session."""
    id: int
    project: str
    start: datetime
    end: Optional[datetime] = None
    duration_seconds: int = 0
    status: str = STATUS_RUNNING

    def to_dict(self) -> Dict[str, Any]:
        """Converts the Session object into a serializable dictionary."""
        return {
            "id": self.id,
            "project": self.project,
            "start": self.start.strftime(DATETIME_STORAGE_FORMAT),
            "end": self.end.strftime(DATETIME_STORAGE_FORMAT) if self.end else None,
            "duration_seconds": self.duration_seconds,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Session":
        """Creates a Session object from a dictionary."""
        try:
            start_dt = datetime.strptime(data["start"], DATETIME_STORAGE_FORMAT)
            end_dt = (
                datetime.strptime(data["end"], DATETIME_STORAGE_FORMAT)
                if data.get("end")
                else None
            )
            return cls(
                id=int(data["id"]),
                project=str(data["project"]),
                start=start_dt,
                end=end_dt,
                duration_seconds=int(data.get("duration_seconds", 0)),
                status=str(data.get("status", STATUS_RUNNING)),
            )
        except (KeyError, ValueError, TypeError) as err:
            # Let the caller handle serialization error mapping
            raise ValueError(f"Invalid session schema: {err}") from err


@dataclass
class ProjectSummary:
    """Holds time aggregation details for a specific project."""
    project: str
    total_duration_seconds: int
    session_count: int


@dataclass
class DailyReport:
    """Holds summary statistics for a given day."""
    date_str: str  # YYYY-MM-DD
    total_duration_seconds: int
    projects: Dict[str, int]  # maps project name to duration in seconds
    session_count: int
