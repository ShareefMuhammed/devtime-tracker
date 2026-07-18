# Architecture Guide: Developer Time Tracker

This document details the architectural patterns, data flow, and design choices of the Developer Time Tracker application.

---

## Architecture Blueprint

The application employs clean architecture and domain-driven design guidelines, structured as a flat modular layout:

```text
               +----------------------------------+
               |        cli.py / main.py          |  <-- Presentation Layer
               +----------------------------------+
                     |                     |
                     v                     v
        +------------------+         +------------------+
        |    tracker.py    |         |    report.py     |  <-- Domain Services
        +------------------+         +------------------+
                     |                     |
                     +----------+----------+
                                |
                                v
                     +------------------+
                     |    storage.py    |                    <-- Infrastructure
                     +------------------+
                                |
                                v
                     +------------------+
                     |   tracker.json   |                    <-- Database
                     +------------------+
```

### Components

1. **Presentation Layer (`main.py`, `cli.py`)**:
   - Parses terminal commands using `argparse`.
   - Handles application entry bootstraps.
   - Converts program exceptions to clean UI alerts.
   - Formats tabular grids and metric cards for stdout.

2. **Domain Service Layer (`tracker.py`, `report.py`)**:
   - Implements business logic rules.
   - Calculates dynamic elapsed metrics for currently running sessions.
   - Aggregates day-of-week counts, monthly projects, and averages.

3. **Infrastructure Layer (`storage.py`, `config.py`)**:
   - Manages physical file read and write operations.
   - Implements atomic backup writes to prevent database corruption.
   - Translates raw JSON schema maps to domain-level dataclass models.

4. **Data Entities Layer (`models.py`, `exceptions.py`, `constants.py`)**:
   - Holds raw schemas and types mapping (`Session`, `ProjectSummary`).
   - Declares common status keys (`running`, `completed`).
   - Centralizes program error classifications.

---

## Key Design Patterns

### 1. Repository Pattern (Decoupled Storage)
The storage logic in `JSONStorage` acts as an in-memory repository collection database. High-level business handlers (`TimeTracker`) do not depend on file I/O operations directly, allowing us to swap the JSON database with SQLite in the future without changing the tracker logic.

### 2. Transaction Safety (Atomic Writes)
To avoid corrupted data structures during unexpected process shutdowns or permission locks:
- Writes are first written to a temporary file (`tracker.tmp`).
- Once fully saved, `os.replace()` is called to overwrite `tracker.json` atomically.

### 3. Unified Error Formatting
A custom base exception `TrackerError` is used. The CLI layer catches this parent class to display user-friendly output and exit codes, preventing raw Python stacktraces from leaking to the terminal.
