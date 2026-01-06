# Project maintenance & chore fixes ✅

This repository contains small tooling to process logs. The recent maintenance changes focused on removing confusing artifacts and improving developer experience.

## Files added/updated 🔧
- `report.json` — Structured list of chore issues identified and proposed fixes.
- `auto_test.py` — Cross-platform verification script that checks chore fixes and writes `logs/test_run.log`.
- `README.md` — This file.
- `requirements.txt` — Cleaned up to avoid listing standard-library packages and documents Python >=3.9 requirement.
- `run.bat` / `run.sh` — Unified to use `./logs` as the default example path.
- `config.py`, `settings.json` — Marked as **DEPRECATED** (kept temporarily for compatibility); prefer CLI args.
- `scripts/old_run.py` — Marked as **DEPRECATED** with a clear message.

## Environment setup (cross-platform) 🧰
1. Install Python 3.9+.
2. (Optional) Create and activate a virtual environment:
   - Windows PowerShell: `python -m venv .venv; .\.venv\Scripts\Activate.ps1`
   - Unix/macOS: `python -m venv .venv; source .venv/bin/activate`
3. Install dependencies (this project only uses the standard library):
   - `pip install -r requirements.txt` (no runtime packages expected)

## How to run the app
- Example: `python app.py ./logs` (the project expects a directory of `*.log` files).
- Use `run.bat` (Windows) or `run.sh` (Unix) for convenience.

## Automatic verification with `auto_test.py` ✅
To run the automated chore checks:

1. Ensure Python 3.9+ is available.
2. Run: `python auto_test.py`
3. Results are saved to `logs/test_run.log`.

Log interpretation:
- Each verification check is logged with `PASS` or `FAIL` and a short message.
- The final line will be `TEST PASSED` if all checks succeeded, otherwise `TEST FAILED`.

Exit codes:
- `0` — All chore issues verified as resolved.
- Non-zero — One or more checks failed.

## Notes
- The changes made are strictly non-functional maintenance edits (chore scope only).
- If you want any of the deprecated files removed instead of flagged, I can remove them in a follow-up change. 
