# Usage Guide — File Integrity Monitor (FIM) v2

This document provides a comprehensive guide on how to install, configure, and use
the **File Integrity Monitor** tool.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Detailed Usage](#detailed-usage)
   - [Option 1 — Create a Baseline](#option-1--create-a-baseline)
   - [Option 2 — Run an Integrity Check](#option-2--run-an-integrity-check)
   - [Option 3 — Generate a Final Text Report](#option-3--generate-a-final-text-report)
5. [Configuration Options](#configuration-options)
6. [Output Files](#output-files)
7. [Understanding the Report](#understanding-the-report)
8. [Examples](#examples)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

| Requirement   | Details                                           |
|---------------|---------------------------------------------------|
| **Python**    | Version 3.8 or higher                             |
| **OS**        | Linux / macOS (uses POSIX-specific modules)       |
| **Libraries** | No external dependencies — stdlib only             |
| **Privileges**| Root/sudo recommended for scanning system paths   |

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/EsmailAlansi/File_Integrity_Monitor.git

# 2. Navigate to the project directory
cd File-Integrity-Monitor

# 3. (Optional) Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Verify Python version
python3 --version   # Must be 3.8+
```

> **Note:** No `pip install` is required — the tool uses only Python standard libraries.

---

## Quick Start

```bash
# Launch the interactive menu
python3 main.py
```

You will see the following menu:

```
==============================================
  File Integrity Monitor (Python) — v2
==============================================

[1] Create Baseline JSON
[2] Run Check and Generate Intermediate Report
[3] Generate Final Text Report
[q] Quit
```

---

## Detailed Usage

### Option 1 — Create a Baseline

A **baseline** is a snapshot of the current state of all files and directories
under a given root path. It records metadata such as file type, permissions,
ownership, size, modification time, inode number, and optionally SHA-256 hashes.

**Steps:**

1. Select option `1` from the menu.
2. Enter the full path of the directory you want to monitor.
   - Example: `/var/www` or `/etc`
3. The tool scans the directory recursively and saves a JSON baseline file in
   the `Baselines/` folder.

**Output:**
- `Baselines/<dirname>_baseline.json`

**Example:**
```
Enter the full path of the root to monitor (e.g., /var/www): /var/www
- Will be saved to: Baselines/www_baseline.json
- SHA256 enabled? No (you can export ENABLE_HASH=1 to enable it)
✔ Baseline saved: Baselines/www_baseline.json  (items: 1284)
```

### Option 2 — Run an Integrity Check

This option takes a **live snapshot** of the monitored directory and compares it
against the previously created baseline. It detects:

- **New files/directories** — items that exist now but were not in the baseline.
- **Deleted files/directories** — items that were in the baseline but no longer exist.
- **Changed files/directories** — items whose metadata has changed, with severity
  levels assigned to each change.

**Steps:**

1. Select option `2` from the menu.
2. Enter the same root path used when creating the baseline.
3. The tool generates two JSON files in the `Reports/` folder.

**Output:**
- `Reports/temp_snapshot.json` — the current state snapshot.
- `Reports/temp_report.json` — the intermediate comparison report (JSON).

### Option 3 — Generate a Final Text Report

Converts the intermediate JSON report into a human-readable, priority-sorted
text report.

**Steps:**

1. Select option `3` from the menu.
2. Enter a filename for the output report (or press Enter for `final_report.txt`).
3. The report is saved in the `Reports/` folder.

**Output:**
- `Reports/<your_report_name>.txt`

---

## Configuration Options

### Enable SHA-256 Hashing

By default, SHA-256 hashing is **disabled** for performance reasons. When enabled,
the tool computes a cryptographic hash for every regular file, providing the highest
level of integrity verification.

```bash
# Linux / macOS
export ENABLE_HASH=1
python3 main.py

# Windows (PowerShell)
$env:ENABLE_HASH = "1"
python main.py
```

> **Warning:** Enabling SHA-256 significantly increases scan time on directories
> with many or large files.

### Auto-Excluded Paths

When scanning from the root `/`, the following virtual filesystems are
automatically excluded to avoid noise and performance issues:

- `/proc`
- `/sys`
- `/dev`
- `/run`

---

## Output Files

| File                              | Format | Description                                    |
|-----------------------------------|--------|------------------------------------------------|
| `Baselines/<name>_baseline.json`  | JSON   | Reference snapshot of the monitored directory   |
| `Reports/temp_snapshot.json`      | JSON   | Current state snapshot taken during a check     |
| `Reports/temp_report.json`       | JSON   | Intermediate comparison results (machine-readable) |
| `Reports/final_report.txt`        | Text   | Human-readable report sorted by severity        |

---

## Understanding the Report

### Severity Levels

Changes are classified into three severity levels:

| Severity   | Fields Triggering It                                    | Meaning                                    |
|------------|--------------------------------------------------------|---------------------------------------------|
| **High**   | `type`, `inode`, `mode`, `user`, `group`, `sha256`      | Critical change — possible tampering        |
| **Medium** | `nlink`, `size`, `mtime`, `symlink_target`              | Noteworthy change — review recommended      |
| **Low**    | Any other field                                         | Informational — likely benign               |

### Report Sections

The final text report is organized as follows:

1. **New Items (NEW)** — Files/directories that appeared since the baseline.
2. **Deleted Items (DELETED)** — Files/directories that were removed.
3. **High Priority Changes** — Critical metadata or content changes.
4. **Medium Priority Changes** — Size, modification time, or link changes.
5. **Low Priority / Informational** — Minor or benign changes.

---

## Examples

### Example 1: Monitor a Web Server Directory

```bash
# Step 1: Create a baseline of /var/www
python3 main.py
# Select [1], enter: /var/www

# Step 2: (Later) Check for changes
python3 main.py
# Select [2], enter: /var/www

# Step 3: Generate a readable report
python3 main.py
# Select [3], enter: webserver_report.txt

# View the report
cat Reports/webserver_report.txt
```

### Example 2: Full System Scan with SHA-256

```bash
export ENABLE_HASH=1
sudo python3 main.py
# Select [1], enter: /
# This will scan the entire filesystem (excluding /proc, /sys, /dev, /run)
```

### Example 3: Monitor Configuration Files

```bash
python3 main.py
# Select [1], enter: /etc
# Later, run [2] then [3] to check for unauthorized config changes
```

---

## Troubleshooting

| Problem                              | Solution                                                  |
|--------------------------------------|-----------------------------------------------------------|
| `PermissionError` on some paths      | Run with `sudo` or appropriate privileges                 |
| Baseline file not found              | Ensure you created a baseline (Option 1) before checking  |
| Intermediate report not found        | Run an integrity check (Option 2) before generating report|
| Scan takes too long                  | Disable SHA-256 (`unset ENABLE_HASH`) or scan a subdirectory |
| `ModuleNotFoundError: pwd`           | This tool requires a POSIX system (Linux/macOS)           |
| Rename detected as DELETE + NEW      | This is expected behavior; inode-based rename detection can be added |

---

## Support

For issues, suggestions, or contributions, please open an issue on the
[GitHub repository](https://github.com/EsmailAlansi/File_Integrity_Monitor).

---

*File Integrity Monitor v2 — Developed by Esmail AL-ansi*
