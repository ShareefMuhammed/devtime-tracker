"""
CLI command routing and interface presentation layer for Developer Time Tracker.
Uses standard library argparse to construct parsers and dispatch commands.
"""

import argparse
import sys
from datetime import datetime
from typing import List, Optional
from constants import APP_NAME, TIME_DISPLAY_FORMAT, DATE_DISPLAY_FORMAT, STATUS_RUNNING
from exceptions import TrackerError
from models import Session
from report import ReportGenerator
from tracker import TimeTracker
from utils import format_duration, render_card, render_table


class CLICommandDispatcher:
    """Configures parsers and routes commands to appropriate services."""

    def __init__(self, tracker: Optional[TimeTracker] = None, reporter: Optional[ReportGenerator] = None) -> None:
        self.tracker = tracker or TimeTracker()
        self.reporter = reporter or ReportGenerator()

    def handle_start(self, args: argparse.Namespace) -> None:
        """Starts a tracking session."""
        try:
            session = self.tracker.start(args.project)
            print(f"[*] Started tracking project '{session.project}' (ID: {session.id}) at {session.start.strftime(TIME_DISPLAY_FORMAT)}")
        except TrackerError as err:
            print(f"[!] Error: {err}", file=sys.stderr)
            sys.exit(1)

    def handle_stop(self, args: argparse.Namespace) -> None:
        """Stops the active tracking session."""
        try:
            session = self.tracker.stop()
            worked_str = format_duration(session.duration_seconds)
            print(f"[*] Stopped tracking project '{session.project}'.")
            print(f"Worked: {worked_str}")
        except TrackerError as err:
            print(f"[!] Error: {err}", file=sys.stderr)
            sys.exit(1)

    def handle_status(self, args: argparse.Namespace) -> None:
        """Displays the active tracking session, if any."""
        session = self.tracker.get_status()
        if not session:
            print("[*] No active tracker running.")
            return

        now = datetime.now().replace(microsecond=0)
        elapsed_seconds = int((now - session.start).total_seconds())
        elapsed_str = format_duration(elapsed_seconds)

        metrics = [
            ("Project", session.project),
            ("Started", session.start.strftime(TIME_DISPLAY_FORMAT)),
            ("Elapsed", elapsed_str),
        ]
        print(render_card("Currently Tracking", metrics, width=42))

    def handle_today(self, args: argparse.Namespace) -> None:
        """Displays today's tracking report."""
        projects, metrics = self.reporter.get_today_report()
        
        print("\n" + "=" * 44)
        print(f" TODAY'S REPORT ({datetime.now().strftime(DATE_DISPLAY_FORMAT)}) ".center(44, "="))
        print("=" * 44 + "\n")

        if not projects:
            print("No activity recorded for today.")
            return

        headers = ["Project", "Duration", "Sessions"]
        rows = [
            [p.project, format_duration(p.total_duration_seconds), str(p.session_count)]
            for p in projects
        ]
        print(render_table(headers, rows))
        print()

        kpis = [
            ("Total Time", format_duration(metrics["total_time"])),
            ("Longest Session", format_duration(metrics["longest_duration"]) + f" ({metrics['longest_project']})"),
            ("Average Session", format_duration(metrics["average_duration"])),
            ("Projects Worked", str(metrics["project_count"])),
        ]
        print(render_card("Summary Statistics", kpis, width=44))

    def handle_week(self, args: argparse.Namespace) -> None:
        """Displays weekly report summary."""
        day_totals, metrics = self.reporter.get_weekly_report()
        
        print("\n" + "=" * 44)
        print(" WEEKLY REPORT ".center(44, "="))
        print("=" * 44 + "\n")

        headers = ["Day of Week", "Duration"]
        rows = []
        for day, duration in day_totals.items():
            rows.append([day, format_duration(duration)])
            
        print(render_table(headers, rows))
        print()

        kpis = [
            ("Total Time", format_duration(metrics["total_time"])),
            ("Session Count", str(metrics["session_count"])),
            ("Average Session", format_duration(metrics["average_duration"])),
            ("Projects Worked", str(metrics["project_count"])),
        ]
        print(render_card("Weekly Metrics", kpis, width=44))

    def handle_month(self, args: argparse.Namespace) -> None:
        """Displays monthly report summary."""
        projects, metrics = self.reporter.get_monthly_report()
        
        print("\n" + "=" * 44)
        print(f" MONTHLY REPORT ({datetime.now().strftime('%B %Y')}) ".center(44, "="))
        print("=" * 44 + "\n")

        if not projects:
            print("No activity recorded for this month.")
            return

        headers = ["Project", "Duration", "Sessions"]
        rows = [
            [p.project, format_duration(p.total_duration_seconds), str(p.session_count)]
            for p in projects
        ]
        print(render_table(headers, rows))
        print()

        kpis = [
            ("Total Time", format_duration(metrics["total_time"])),
            ("Longest Session", format_duration(metrics["longest_duration"]) + f" ({metrics['longest_project']})"),
            ("Average Session", format_duration(metrics["average_duration"])),
            ("Projects Worked", str(metrics["project_count"])),
        ]
        print(render_card("Monthly Metrics", kpis, width=44))

    def handle_list(self, args: argparse.Namespace) -> None:
        """Lists all recorded sessions in detail."""
        sessions = self.tracker.get_all_sessions()
        if not sessions:
            print("[*] No tracking sessions found.")
            return

        # Sort sessions with newest first
        sessions = sorted(sessions, key=lambda x: x.start, reverse=True)

        headers = ["ID", "Project", "Start Time", "End Time", "Duration", "Status"]
        rows = []
        ref_now = datetime.now()
        
        for s in sessions:
            # Handle duration calculation for running session dynamically
            dur_secs = s.duration_seconds if s.status != STATUS_RUNNING else int((ref_now - s.start).total_seconds())
            dur_str = format_duration(dur_secs)
            
            start_str = s.start.strftime(f"{DATE_DISPLAY_FORMAT} {TIME_DISPLAY_FORMAT}")
            end_str = s.end.strftime(TIME_DISPLAY_FORMAT) if s.end else "RUNNING"
            
            rows.append([
                str(s.id),
                s.project,
                start_str,
                end_str,
                dur_str,
                s.status.upper()
            ])

        print(render_table(headers, rows))

    def handle_projects(self, args: argparse.Namespace) -> None:
        """Lists all unique project names tracked."""
        projects = self.tracker.get_all_projects()
        if not projects:
            print("[*] No projects found in tracking database.")
            return

        print("\n" + "=" * 32)
        print(" TRACKED PROJECTS ".center(32, "="))
        print("=" * 32 + "\n")
        for idx, project in enumerate(projects, 1):
            print(f" {idx:2d}. {project}")
        print("\n" + "=" * 32)

    def handle_delete(self, args: argparse.Namespace) -> None:
        """Deletes a tracker session with ID after validation confirmation."""
        try:
            # Show information about the session to be deleted first
            sessions = self.tracker.get_all_sessions()
            target = next((s for s in sessions if s.id == args.session_id), None)
            
            if not target:
                print(f"[!] Session ID {args.session_id} not found.")
                sys.exit(1)

            print(f"Found session to delete:\n"
                  f"  ID:       {target.id}\n"
                  f"  Project:  {target.project}\n"
                  f"  Started:  {target.start}\n"
                  f"  Duration: {format_duration(target.duration_seconds)}")

            confirm = input("Are you sure you want to delete this session? (y/N): ").strip().lower()
            if confirm in ("y", "yes"):
                self.tracker.delete(args.session_id)
                print(f"[*] Successfully deleted session {args.session_id}.")
            else:
                print("[*] Delete operation cancelled.")
        except TrackerError as err:
            print(f"[!] Error: {err}", file=sys.stderr)
            sys.exit(1)

    def handle_export(self, args: argparse.Namespace) -> None:
        """Exports report data to CSV formats."""
        if args.format != "csv":
            print(f"[!] Unsupported export format: {args.format}. Only 'csv' is supported in V1.", file=sys.stderr)
            sys.exit(1)

        try:
            file_path = self.reporter.export_csv()
            print(f"[*] Report successfully exported to: {file_path}")
        except Exception as err:
            print(f"[!] Export Error: {err}", file=sys.stderr)
            sys.exit(1)


def create_parser() -> argparse.ArgumentParser:
    """Configures the argparse options, commands, descriptions, and help menus."""
    parser = argparse.ArgumentParser(
        prog="tracker",
        description=f"{APP_NAME}: CLI Developer Productivity Time Tracking Tool",
        epilog="Empower your daily flow. Track. Measure. Improve."
    )
    
    subparsers = parser.add_subparsers(dest="command", title="Commands", help="Available subcommands")

    # Command: start
    p_start = subparsers.add_parser("start", help="Start recording a timing session for a project")
    p_start.add_argument("project", type=str, help="Name of the project to track")

    # Command: stop
    subparsers.add_parser("stop", help="Stop tracking the currently running project session")

    # Command: status
    subparsers.add_parser("status", help="Query the active tracking timer state")

    # Command: today
    subparsers.add_parser("today", help="Display today's metrics and project breakdowns")

    # Command: week
    subparsers.add_parser("week", help="Display weekly day-by-day habit summary")

    # Command: month
    subparsers.add_parser("month", help="Display calendar month aggregate statistics")

    # Command: list
    subparsers.add_parser("list", help="List all tracked sessions details in reverse order")

    # Command: projects
    subparsers.add_parser("projects", help="List names of all unique project keys registered")

    # Command: delete
    p_delete = subparsers.add_parser("delete", help="Delete a session row by its unique ID")
    p_delete.add_argument("session_id", type=int, help="Numerical ID of the session to destroy")

    # Command: export
    p_export = subparsers.add_parser("export", help="Export reports to static document files")
    p_export.add_argument("format", choices=["csv"], help="Target file format. Currently supported: csv")

    return parser


def run_cli() -> None:
    """Bootstraps parsing and commands routing."""
    parser = create_parser()
    
    # Handle help page cleanly if no arguments supplied
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()
    dispatcher = CLICommandDispatcher()

    # Route parser commands to functions
    commands_map = {
        "start": dispatcher.handle_start,
        "stop": dispatcher.handle_stop,
        "status": dispatcher.handle_status,
        "today": dispatcher.handle_today,
        "week": dispatcher.handle_week,
        "month": dispatcher.handle_month,
        "list": dispatcher.handle_list,
        "projects": dispatcher.handle_projects,
        "delete": dispatcher.handle_delete,
        "export": dispatcher.handle_export,
    }

    handler = commands_map.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()
        sys.exit(0)
