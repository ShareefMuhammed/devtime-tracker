"""
Utilities module for Developer Time Tracker.
Provides date arithmetic, human-friendly formatting, string validation,
and basic CLI table rendering.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from exceptions import ValidationError


def format_duration(seconds: int) -> str:
    """
    Converts seconds into a human-readable duration string.
    Example: 7800 -> '2h 10m'
             180  -> '3m'
             15   -> '15s'
    """
    if seconds < 0:
        return "0s"
    
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")
        
    return " ".join(parts)


def validate_project_name(name: str) -> str:
    """
    Sanitizes and validates a project name.
    Raises ValidationError if the project name is invalid.
    """
    if not name:
        raise ValidationError("Project name cannot be empty.")
    
    sanitized = name.strip()
    if not sanitized:
        raise ValidationError("Project name cannot consist of whitespace only.")
        
    # Restrict characters that could disrupt paths or terminal parsing
    illegal_chars = set('\\/:*?"<>|#%&')
    found = illegal_chars.intersection(sanitized)
    if found:
        chars_str = " ".join(found)
        raise ValidationError(f"Project name contains invalid characters: {chars_str}")
        
    return sanitized


def get_start_of_day(dt: datetime) -> datetime:
    """Returns a datetime set to the beginning of the given day (00:00:00)."""
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def get_start_of_week(dt: datetime) -> datetime:
    """Returns a datetime set to the beginning of the week (Monday 00:00:00)."""
    # weekday() returns 0 for Monday, 6 for Sunday
    monday_delta = timedelta(days=dt.weekday())
    return get_start_of_day(dt - monday_delta)


def get_start_of_month(dt: datetime) -> datetime:
    """Returns a datetime set to the beginning of the current month."""
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def render_table(headers: List[str], rows: List[List[str]], col_align: List[str] = None) -> str:
    """
    Renders a text-based table with clean borders and variable-width columns.
    col_align: List of 'L' or 'R' representing alignment. Defaults to left 'L'.
    """
    if not headers:
        return ""
        
    num_cols = len(headers)
    if col_align is None:
        col_align = ["L"] * num_cols
    elif len(col_align) != num_cols:
        raise ValueError("col_align length must match the number of columns.")

    # Calculate column widths based on maximum length of headers and values
    col_widths = [len(h) for h in headers]
    for row in rows:
        for idx in range(min(num_cols, len(row))):
            col_widths[idx] = max(col_widths[idx], len(str(row[idx])))

    # Formatter strings
    lines = []
    
    # Border strings
    border = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    
    # Header row
    header_parts = []
    for idx, header in enumerate(headers):
        w = col_widths[idx]
        header_parts.append(f" {header:<{w}} ")
    header_row = "|" + "|".join(header_parts) + "|"
    
    lines.append(border)
    lines.append(header_row)
    lines.append(border)
    
    # Data rows
    for row in rows:
        row_parts = []
        for idx in range(num_cols):
            val = str(row[idx]) if idx < len(row) else ""
            w = col_widths[idx]
            align = col_align[idx]
            if align == "R":
                row_parts.append(f" {val:>{w}} ")
            else:
                row_parts.append(f" {val:<{w}} ")
        lines.append("|" + "|".join(row_parts) + "|")
        
    lines.append(border)
    return "\n".join(lines)


def render_card(title: str, items: List[Tuple[str, str]], width: int = 40) -> str:
    """
    Renders a key-value metrics summary block with a clean double-line box layout.
    """
    border_char = "="
    divider = border_char * width
    
    lines = [
        divider,
        f" {title.upper()} ".center(width, " "),
        divider,
    ]
    
    for key, val in items:
        # Calculate spacing
        padding_len = width - len(key) - len(val) - 4
        if padding_len < 1:
            padding_len = 1
        lines.append(f"  {key}{'.' * padding_len}{val}  ")
        
    lines.append(divider)
    return "\n".join(lines)
