#!/usr/bin/env python3
"""
Cross-platform verification script for chore fixes.

This script performs structural checks (dependencies, configuration, helper scripts)
and writes a detailed run log to `logs/test_run.log`.

Exit code: 0 on success, non-zero if any check fails.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import sys

ROOT = Path(__file__).parent
LOGS_DIR = ROOT / "logs"
LOG_FILE = LOGS_DIR / "test_run.log"


def _stamp() -> str:
    return datetime.utcnow().isoformat() + "Z"


def ensure_logs_dir() -> None:
    LOGS_DIR.mkdir(exist_ok=True)


def check_requirements_no_pathlib() -> tuple[bool, str]:
    path = ROOT / "requirements.txt"
    if not path.exists():
        return False, "requirements.txt is missing"
    content = path.read_text(encoding="utf-8").splitlines()
    entries = [ln.strip() for ln in content if ln.strip() and not ln.strip().startswith("#")]
    if "pathlib" in entries:
        return False, "requirements.txt contains the standard-library module 'pathlib'"
    if entries:
        return True, f"requirements.txt has {len(entries)} external entries"
    return True, "requirements.txt is empty (no third-party deps)"


def check_config_default_logs() -> tuple[bool, str]:
    path = ROOT / "config.py"
    if not path.exists():
        return False, "config.py is missing"
    content = path.read_text(encoding="utf-8")
    if 'LOG_DIR = "logs"' in content:
        return True, "config.py defines a conservative, cross-platform default: 'logs'"
    return False, "config.py does not set LOG_DIR to 'logs'"


def check_settings_json_local_logs() -> tuple[bool, str]:
    path = ROOT / "settings.json"
    if not path.exists():
        return False, "settings.json is missing"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - simple runtime guard
        return False, f"settings.json is not valid JSON: {exc}"
    log_dir = data.get("log_dir")
    if log_dir == "logs":
        return True, "settings.json uses local 'logs' as the default"
    return False, f"settings.json has log_dir={log_dir!r}, expected 'logs'"


def check_run_scripts_consistent() -> tuple[bool, str]:
    expected = "python app.py ./logs"
    sh = (ROOT / "run.sh").read_text(encoding="utf-8") if (ROOT / "run.sh").exists() else ""
    bat = (ROOT / "run.bat").read_text(encoding="utf-8") if (ROOT / "run.bat").exists() else ""
    issues = []
    if expected not in sh:
        issues.append("run.sh does not contain the standardized helper command")
    if expected not in bat:
        issues.append("run.bat does not contain the standardized helper command")
    if issues:
        return False, "; ".join(issues)
    return True, "Both run.sh and run.bat contain the standardized command 'python app.py ./logs'"


def check_old_script_deprecated() -> tuple[bool, str]:
    path = ROOT / "scripts" / "old_run.py"
    if not path.exists():
        return True, "No legacy helper script found (ok)"
    content = path.read_text(encoding="utf-8")
    if "DEPRECATED" in content and "os.system" not in content:
        return True, "Legacy script is marked DEPRECATED and does not execute the app"
    if "os.system" in content:
        return False, "Legacy script still invokes os.system; it should be non-executing or removed"
    return False, "Legacy script exists but is not clearly marked as deprecated"


def run_all_checks() -> tuple[bool, list[tuple[str, bool, str]]]:
    checks = [
        ("requirements: no stdlib entries", check_requirements_no_pathlib),
        ("config.py: default logs path", check_config_default_logs),
        ("settings.json: local logs", check_settings_json_local_logs),
        ("run scripts: consistent helpers", check_run_scripts_consistent),
        ("legacy script: deprecated", check_old_script_deprecated),
    ]

    results: list[tuple[str, bool, str]] = []
    all_ok = True
    for name, fn in checks:
        ok, message = fn()
        results.append((name, ok, message))
        if not ok:
            all_ok = False
    return all_ok, results


def write_log(all_ok: bool, results: list[tuple[str, bool, str]]) -> None:
    ensure_logs_dir()
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"=== auto_test run: {_stamp()} ===\n")
        for name, ok, message in results:
            status = "PASS" if ok else "FAIL"
            fh.write(f"[{status}] {name}: {message}\n")
        fh.write("\n")
        final = "TEST PASSED" if all_ok else "TEST FAILED"
        fh.write(f"{final}\n")
        fh.write("\n")


def main() -> int:
    all_ok, results = run_all_checks()
    write_log(all_ok, results)
    # Echo results to stdout as well for convenience
    for name, ok, message in results:
        print(("PASS" if ok else "FAIL"), "-", name, "->", message)
    if all_ok:
        print("\nTEST PASSED: all chore issues verified as resolved")
        return 0
    print("\nTEST FAILED: one or more chore checks failed; see logs/test_run.log for details")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
