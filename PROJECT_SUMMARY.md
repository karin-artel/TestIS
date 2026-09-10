# TestIS — Toolbox AP Install Set Validation

## Overview

**TestIS** is a Windows-only QA automation toolkit for validating an **Install Set (IS)** of *Toolbox AP*, a suite of desktop applications (Planner, LoadData, SystemBuilder, etc.). Its purpose is to let a tester confirm that a freshly-built install set is correct — that all applications are present, versioned, dated, and iconed properly; that supporting directories match a known-good reference; and that database licensing behaves as expected when logging in through the Planner application.

The project is written in **Python 3** and is intended to be packaged (via PyInstaller — note the `sys.frozen` handling) into standalone executables that a tester runs on a Windows QA machine.

## What it does

The toolkit contains two independent, GUI-driven tools:

### 1. Install Set validation (`testIS/`)
A Tkinter app that runs a series of checks against the install set and writes results to log files.

- **Per-application checks** (`check_apps`) for every `.exe` listed in the config:
  - the file exists in the install directory,
  - its file version starts with the expected Toolbox version,
  - it contains an icon resource,
  - its compilation (file-modified) date matches the expected install-set creation date.
- **Directory comparisons** (`check_dirs`) between the install set and a reference "correct" install (`Help`, `ToolboxSystem`, `Texts\en-Us`, `CreateDBSql`, `ToolboxSystem\Data`) — flagging missing files, extra files, and size mismatches.
- Results stream live into an output window and are saved to `all_checks.log` (everything) and `failures.log` (failures only), which the user can open from the UI.

### 2. License / login test (`test_license/`)
A Tkinter app that verifies Planner's login behavior under different database license states.

- **Config rewriting** (`modify_configs`): patches `Databases.config` and `_ToolBoxUser.config` inside the install set to point at the test SQL Server, database, and install path.
- **Database restore** (`sql/restore_database.py`): connects to SQL Server via `pyodbc`, drops any existing copy of the test database, and restores it from a `.bak` backup, then reassigns the DB owner. It cycles through several backups representing different license states (no license, valid license, expired license).
- **UI automation** (`test_license/app_login.py`): launches `Planner.exe` and drives its native Win32 login dialog directly through the Windows API (`ctypes`/`user32`) — enumerating windows, locating fields by their label position, selecting the database in the combo box, pasting the login name and password, pressing Enter, and detecting whether a login-failure popup appears. Each backup is reported as "login succeeded" or "login failed".

## Main parts

| Path | Role |
|------|------|
| `app_config.py` / `app_config.json` | Central configuration loader. `app_config.json` is user-editable (paths, version, install date, app list, SQL/backup settings); `app_config.py` loads and validates it, showing a Tkinter error dialog on problems. |
| `testIS/testIS.py` | Entry point + logic for install-set checks. |
| `testIS/ui.py` | Tkinter UI for the validation tool (version/date/directory inputs, validation, Run/View-log buttons). |
| `test_license/test_license.py` | Entry point + orchestration for the license test loop. |
| `test_license/app_login.py` | Win32 API automation of Planner's login dialog. |
| `test_license/ui.py` | Tkinter output window for the license test. |
| `sql/restore_database.py` | SQL Server backup restore via pyodbc. |
| `build_planner.py` | Helper that parses a Visual Studio `.sln` to enumerate its projects (build-support utility, not part of the main flows). |
| `README.txt` | Short user notes on filling in the config. |

## Configuration

All runtime settings live in `app_config.json`, split into `general`, `testIS`, and `test_license` sections and merged into a single config dict at load time. Key fields include the install directory (`dir_IS`), reference directory (`dir_compareto`), logs directory, Toolbox version, install date, the list of apps to check, and — for the license test — the SQL server/database/credentials, backup share path, and list of backup files.

## Dependencies

- Python 3
- `pywin32` (`win32api`, `win32con`) — for reading exe version/icon info
- `pyodbc` + **ODBC Driver 17 for SQL Server** — for database restores
- `tkinter` — GUIs (bundled with standard Python)
- Native Windows `user32`/`kernel32` via `ctypes`

## Objective

Give a QA tester a repeatable, one-click way to answer two questions about a Toolbox AP install set:
1. *Is the install set structurally complete and correctly built?* (versions, dates, icons, file parity)
2. *Does licensing enforcement work?* (Planner logs in or is correctly rejected for each license state)

## Limitations & notes

- **Windows-only.** Relies on Win32 APIs, native window handles, `notepad`, and Windows path conventions throughout.
- **Brittle UI automation.** The login driver locates fields by geometric heuristics (label row position, control size, class name) and drives the dialog with simulated mouse/keyboard and clipboard paste. Changes to Planner's dialog layout, DPI scaling, or window focus can break it.
- **Compilation date == file-modified date.** `get_compilation_date` uses the filesystem mtime, not the PE header timestamp, so copying/extracting files can shift the "compilation date".
- **Environment-specific config.** The committed `app_config.json` contains real infrastructure values — a SQL Server host, a backup share (UNC path), and **plaintext SQL credentials** (`sa` / password). These are sensitive and should be treated as secrets rather than committed; a tester must adapt them to their own environment.
- **Destructive database operations.** The license test drops and restores the target database each run — it must only ever point at a disposable QA database.
- **No automated test suite / CI.** The "tests" here are the manual validation flows, not unit tests; there is no test runner, packaging script in-repo, or continuous integration.
- `build_planner.py` and `tries.py` appear to be supporting/scratch utilities rather than part of the two main tools.

---
*Generated as a project overview. Verify environment-specific paths and credentials before running.*
