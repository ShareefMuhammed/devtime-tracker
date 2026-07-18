"""
Core tracker business logic for Developer Time Tracker.
Manages session execution, validation, states, and deletion.
"""

from datetime import datetime
from typing import List, Optional, Set
from constants import STATUS_COMPLETED, STATUS_RUNNING
from exceptions import (
    SessionNotFoundError,
    TrackerAlreadyRunningError,
    TrackerNotRunningError,
)
from models import Session
from storage import JSONStorage
from utils import validate_project_name


class TimeTracker:
    """Orchestrates starting, stopping, listing, and deleting tracker sessions."""

    def __init__(self, storage: Optional[JSONStorage] = None) -> None:
        self.storage = storage or JSONStorage()

    def start(self, project: str, start_time: Optional[datetime] = None) -> Session:
        """
        Starts a tracking session for a specific project.
        Raises TrackerAlreadyRunningError if a timer is already active.
        """
        project_name = validate_project_name(project)
        sessions = self.storage.load_sessions()

        # Check for active running sessions
        running_session = self._find_running(sessions)
        if running_session:
            raise TrackerAlreadyRunningError(running_session.project)

        # Allocate unique ID (increment from max ID, start at 1)
        next_id = max((s.id for s in sessions), default=0) + 1
        
        now = start_time or datetime.now()
        # Strip microsecond precision for storage alignment
        now = now.replace(microsecond=0)

        new_session = Session(
            id=next_id,
            project=project_name,
            start=now,
            end=None,
            duration_seconds=0,
            status=STATUS_RUNNING,
        )

        sessions.append(new_session)
        self.storage.save_sessions(sessions)
        return new_session

    def stop(self, stop_time: Optional[datetime] = None) -> Session:
        """
        Stops the currently running session and records duration.
        Raises TrackerNotRunningError if no active tracking is occurring.
        """
        sessions = self.storage.load_sessions()
        running_session = self._find_running(sessions)

        if not running_session:
            raise TrackerNotRunningError()

        now = stop_time or datetime.now()
        now = now.replace(microsecond=0)

        # Validation: Stop time cannot be before start time
        if now < running_session.start:
            # Use current time if override stop_time is invalid, or adjust
            now = running_session.start

        duration_seconds = int((now - running_session.start).total_seconds())

        # Update the session in place
        running_session.end = now
        running_session.duration_seconds = max(0, duration_seconds)
        running_session.status = STATUS_COMPLETED

        self.storage.save_sessions(sessions)
        return running_session

    def get_status(self) -> Optional[Session]:
        """Returns the currently active session, or None if idle."""
        sessions = self.storage.load_sessions()
        return self._find_running(sessions)

    def delete(self, session_id: int) -> Session:
        """
        Deletes a session record by its ID.
        Raises SessionNotFoundError if the ID does not map to any record.
        """
        sessions = self.storage.load_sessions()
        target_session = None
        
        for session in sessions:
            if session.id == session_id:
                target_session = session
                break

        if not target_session:
            raise SessionNotFoundError(session_id)

        sessions.remove(target_session)
        self.storage.save_sessions(sessions)
        return target_session

    def get_all_sessions(self) -> List[Session]:
        """Returns a list of all recorded sessions."""
        return self.storage.load_sessions()

    def get_all_projects(self) -> List[str]:
        """Returns sorted unique names of all projects worked on."""
        sessions = self.storage.load_sessions()
        projects: Set[str] = {session.project for session in sessions}
        return sorted(list(projects))

    def _find_running(self, sessions: List[Session]) -> Optional[Session]:
        """Helper to find the first running session in a list."""
        for session in sessions:
            if session.status == STATUS_RUNNING:
                return session
        return None
