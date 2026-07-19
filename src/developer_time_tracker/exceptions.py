"""
Custom exceptions for the Developer Time Tracker application.
Allows domain-specific error handling and friendly terminal error reporting.
"""


class TrackerError(Exception):
    """Base exception for all Developer Time Tracker errors."""
    pass


class TrackerAlreadyRunningError(TrackerError):
    """Raised when starting a tracker but another project is already running."""

    def __init__(self, project_name: str) -> None:
        self.project_name = project_name
        super().__init__(
            f"Tracker is already running for project: '{project_name}'. "
            "Please stop it first."
        )


class TrackerNotRunningError(TrackerError):
    """Raised when attempting to stop or query a tracker when none is active."""

    def __init__(self) -> None:
        super().__init__(
            "No active tracker is running. "
            "Start one with 'tracker start <project>'."
        )


class StorageError(TrackerError):
    """Base exception for data storage issues."""
    pass


class StorageCorruptedError(StorageError):
    """Raised when the JSON storage file is corrupted or invalid."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Database file is corrupted: {detail}")


class SessionNotFoundError(TrackerError):
    """Raised when trying to manipulate a session that doesn't exist."""

    def __init__(self, session_id: int) -> None:
        self.session_id = session_id
        super().__init__(f"Session with ID {session_id} not found.")


class ValidationError(TrackerError):
    """Raised when CLI arguments or input data fails domain validations."""
    pass
