# Project maintenance notes and automated checks

This repository received a small set of non-functional (chore) fixes to improve maintenance and onboarding. The changes are limited to housekeeping — no business logic or behavior was modified.

## What changed (new/updated files)

- `report.json` — Structured list of identified chore issues and proposed fixes.
- `auto_test.py` — Cross-platform verification script that checks the repository for the resolved chore issues and writes results to `logs/test_run.log`.
- `README.md` — (this file) explains the changes and how to run the verification.
- `config.py` — updated to use a conservative, cross-platform default `LOG_DIR = "logs"` and includes a brief explanatory comment.
- `settings.json` — updated to use `"log_dir": "logs"` so defaults are aligned.
- `requirements.txt` — cleared to remove the mistaken `pathlib` entry (it is part of the Python standard library).
- `run.bat` — standardized to use the same helper command as `run.sh` (`python app.py ./logs`).
- `scripts/old_run.py` — marked as deprecated and made non-executing to avoid encouraging shell-out patterns.

## Environment setup

1. Install Python 3.8 or newer (Windows/macOS/Linux).
2. (Optional) Create and activate a virtual environment:
   - python -m venv .venv
   - (Windows) .\.venv\Scripts\activate
   - (macOS/Linux) source .venv/bin/activate
3. Install third-party dependencies (if you add any later):
   - pip install -r requirements.txt
   The current `requirements.txt` is intentionally empty after removing standard-library entries.

## Run the project locally

- Unix: ./run.sh
- Windows: run.bat
- Or run directly: python app.py <log_dir>

The application expects a directory of `*.log` files; the helper scripts use `./logs` by default.

## Run the automated chore verification

1. From the project root run:
   - python auto_test.py
2. The script will print each check's result and write a detailed run to `logs/test_run.log`.

Interpretation:
- `TEST PASSED` in the log means all chore checks passed.
- `TEST FAILED` means one or more checks still need attention; open `logs/test_run.log` for details.

If you have questions about any of the reported items, see `report.json` for the original findings and suggested remediation.