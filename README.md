# Developer Time Tracker


A local-first CLI for tracking coding time across projects. Zero runtime dependencies — built entirely on the Python standard library.

```
$ tracker start Portfolio
Started tracking "Portfolio" at 09:20 AM

$ tracker stop
Stopped tracking "Portfolio"
Worked: 2h 30m
```

## Features

- Track time per project with simple `start` / `stop` commands
- Daily, weekly, and monthly reports
- CSV export
- Works from any directory once installed — no `cd` required
- Data stored locally in JSON, no database, no network calls

## Installation

```bash
git clone https://github.com/<your-username>/developer-time-tracker.git
cd developer-time-tracker
pip install -e .
```

This registers `tracker` as a global command via the `[project.scripts]` entry in `pyproject.toml`, so it works from any terminal directory afterward.

Data is stored at `~/.devtracker/tracker.json`, independent of your current working directory.

## Usage

| Command | Description |
|---|---|
| `tracker start <project>` | Start tracking a project |
| `tracker stop` | Stop the active session |
| `tracker status` | Show the current running session |
| `tracker today` | Today's report by project |
| `tracker week` | This week's report |
| `tracker month` | This month's report |
| `tracker list` | List all recorded sessions |
| `tracker projects` | List all tracked projects |
| `tracker delete <id>` | Delete a session (with confirmation) |
| `tracker export csv [--output PATH]` | Export a report to CSV |
| `tracker help` | Show help |

**Example — today's report:**
```
$ tracker today
Today's Report — 2026-07-19
----------------------------------------
Portfolio          2h 30m
Python Practice    1h 15m
Open Source        45m
----------------------------------------
Total Time         4h 30m
Longest Session    2h 30m
Projects Worked    3
```

## Project Structure

```
developer-time-tracker/
├── pyproject.toml
├── src/developer_time_tracker/
│   ├── cli.py          # argparse + command dispatch
│   ├── tracker.py      # start/stop/status business logic
│   ├── storage.py       # atomic JSON read/write
│   ├── report.py        # today/week/month/export logic
│   ├── models.py        # Session, ProjectSummary, DailyReport
│   ├── utils.py         # formatting & date helpers
│   ├── config.py        # storage paths
│   ├── constants.py
│   └── exceptions.py
└── tests/
```

## Testing

```bash
pytest tests/
```

## Roadmap

SQLite backend, colored terminal output, charts, Git integration, Pomodoro mode, tags, cloud sync — see [open issues](../../issues) for details.

## Contributing

1. Fork the repo and create a branch: `git checkout -b feature/my-feature`
2. Commit your changes and open a Pull Request

## License

MIT — see [LICENSE](LICENSE).