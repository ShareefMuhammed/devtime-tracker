"""
Main entry point for the Developer Time Tracker application.
Handles global exceptions, OS interrupts, and sys exit codes.
"""

import sys
from cli import run_cli


def main() -> None:
    """Main execution wrapper."""
    try:
        run_cli()
    except KeyboardInterrupt:
        # Exit cleanly on user abort/interrupt (Ctrl+C)
        print("\n[!] Program interrupted by user. Exiting...", file=sys.stderr)
        sys.exit(130)
    except Exception as err:
        print(f"[!] Critical application error: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
