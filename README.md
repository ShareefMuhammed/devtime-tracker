# Developer Time Tracker

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Tests Status](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#unit-tests)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](#contribution-guide)

A professional, offline, local-first command-line application that allows developers to track their coding sessions across projects, aggregate habit metrics, analyze productivity logs, and export performance reports.

Designed as a lightweight, clean-architecture alternative to tools like WakaTime CLI, Toggl CLI, and Clockify CLI. Built entirely with the **Python Standard Library** (zero external dependencies).

---

## Key Features

- ⏱️ **Timer Workflows**: Start, stop, and query live elapsed status on projects seamlessly.
- 📊 **Period Reports**: Dynamic summaries for Today, current Week, and current Month that automatically calculate metrics for active and completed sessions.
- 📋 **Database Auditing**: Detailed logs printing all historical tracking sessions in sorted grids.
- 📁 **Safety-First persistence**: Atomic local JSON database writing to prevent data corruptions.
- 🧹 **Input Validation**: Rejects malformed project naming conventions, illegal characters, and commands.
- 🚀 **Global CLI Access**: Run the tracker commands from any folder or terminal on your system.
- 📥 **Exports**: Export tracking session history to clean spreadsheets (`CSV` format).

---

## Folder Structure

The code is organized according to clean architecture guidelines to decouple core business logic from interface presentation and physical file storage:

```text
developer-time-tracker/
├── .gitignore          # Git exclusion specifications
├── LICENSE             # MIT License terms
├── README.md           # Product documentation
├── requirements.txt    # Optional developer dependencies (e.g. testing)
├── tracker             # CLI Bash wrapper script (Linux/macOS)
├── tracker.bat         # CLI Batch wrapper script (Windows)
├── main.py             # Entry point bootstrap launcher
├── config.py           # Configuration manager and directory mappings
├── constants.py        # Centralized static configuration constants
├── exceptions.py       # Custom domain-level exceptions
├── models.py           # Domain dataclasses (Session, ProjectSummary)
├── storage.py          # Atomic JSON serialization engine
├── tracker.py          # Tracker state machines and core business logic
├── report.py           # Metrics aggregation and analytics reporting
├── utils.py            # Console layout builders and date computations
├── cli.py              # CLI ArgumentParser configurations
├── data/
│   └── tracker.json    # JSON Database file (created on runtime)
├── docs/
│   └── architecture.md # Architecture guides
├── screenshots/        # Application usage visual assets
└── tests/              # Comprehensive pytest/unittest suites
```



## Usage Guide

Once global path variables or wrapper access is configured, you can run all commands directly using `tracker`:

### 1. Start a Session
Record when you begin working on a project:
```bash
tracker start Portfolio
```
*Expected Output:*
```text
[*] Started tracking project 'Portfolio' (ID: 1) at 09:10 AM
```

### 2. Check Live Status
Retrieve details on the currently running timer:
```bash
tracker status
```
*Expected Output:*
```text
==========================================
            CURRENTLY TRACKING            
==========================================
  Project........................Portfolio  
  Started.........................09:10 AM  
  Elapsed...........................1h 14m  
==========================================
```

### 3. Stop Live Session
Conclude tracking and save worked seconds to database:
```bash
tracker stop
```
*Expected Output:*
```text
[*] Stopped tracking project 'Portfolio'.
Worked: 2h 15m
```

### 4. Fetch Today's Productivity Metrics
Get a breakdown of all work completed today:
```bash
tracker today
```
*Expected Output:*
```text
============================================
           TODAY'S REPORT (2026-07-18)      
============================================

+------------------+----------+----------+
| Project          | Duration | Sessions |
+------------------+----------+----------+
| Portfolio        | 2h 30m   | 2        |
| Python Practice  | 1h 15m   | 1        |
| Open Source      | 45m      | 1        |
+------------------+----------+----------+

============================================
             SUMMARY STATISTICS             
============================================
  Total Time........................4h 30m  
  Longest Session..........2h 15m (Portfolio)  
  Average Session.................1h 7m 30s  
  Projects Worked........................3  
============================================
```

### 5. Fetch Weekly Habits
View daily aggregates starting from Monday:
```bash
tracker week
```
*Expected Output:*
```text
============================================
               WEEKLY REPORT                
============================================

+-------------+----------+
| Day of Week | Duration |
+-------------+----------+
| Monday      | 3h       |
| Tuesday     | 5h       |
| Wednesday   | 0s       |
| Thursday    | 2h 15m   |
| Friday      | 4h 30m   |
| Saturday    | 0s       |
| Sunday      | 0s       |
+-------------+----------+

============================================
               WEEKLY METRICS               
============================================
  Total Time.......................14h 45m  
  Session Count..........................6  
  Average Session.................2h 27m 30s  
  Projects Worked........................3  
============================================
```

### 6. View All Sessions
List every session log:
```bash
tracker list
```
*Expected Output:*
```text
+----+-----------------+---------------------+-------------+----------+-----------+
| ID | Project         | Start Time          | End Time    | Duration | Status    |
+----+-----------------+---------------------+-------------+----------+-----------+
| 2  | Python Practice | 2026-07-17 11:20 AM | 12:35 PM    | 1h 15m   | COMPLETED |
| 1  | Portfolio       | 2026-07-17 09:10 AM | 11:20 AM    | 2h 10m   | COMPLETED |
+----+-----------------+---------------------+-------------+----------+-----------+
```

### 7. Delete a Log Session
```bash
tracker delete 1
```
*Expected Output:*
```text
Found session to delete:
  ID:       1
  Project:  Portfolio
  Started:  2026-07-17 09:10:00
  Duration: 2h 10m
Are you sure you want to delete this session? (y/N): y
[*] Successfully deleted session 1.
```

### 8. Export to CSV Spreadsheet
Create a CSV file in reports directory:
```bash
tracker export csv
```
*Expected Output:*
```text
[*] Report successfully exported to: C:\path\to\developer-time-tracker\reports\report-2026-07-18.csv
```



## Contribution Guide

1. Fork the Project Repository.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more details.
