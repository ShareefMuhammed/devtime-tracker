"""Enables `python -m developer_time_tracker` execution."""

import sys

from developer_time_tracker.cli import main

try:
    main()
except KeyboardInterrupt:
    print("\nInterrupted.", file=sys.stderr)
    sys.exit(130)
except Exception as err:
    print(f"Unexpected error: {err}", file=sys.stderr)
    sys.exit(1)
