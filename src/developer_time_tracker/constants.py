"""
Constants for the Developer Time Tracker application.
Defines system-wide formatting, file paths, and state values.
"""

APP_NAME = "Developer Time Tracker"
APP_NAME_SHORT = "tracker"

STATUS_RUNNING = "running"
STATUS_COMPLETED = "completed"

DATETIME_STORAGE_FORMAT = "%Y-%m-%dT%H:%M:%S"
TIME_DISPLAY_FORMAT = "%I:%M %p"
DATE_DISPLAY_FORMAT = "%Y-%m-%d"

CSV_HEADERS = ["Session ID", "Project", "Start", "End", "Duration", "Hours"]

WEEKDAY_NAMES = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday",
]
