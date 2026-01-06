#!/usr/bin/env python3
"""auto_test.py
Cross-platform verification script to confirm chore fixes have been applied.
Writes results to logs/test_run.log and exits with 0 on success, non-zero on failure.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"

checks = []


def write_log(lines: list[str]) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def timestamp() -> str:
    return datetime.utcnow().isoformat() + "Z"


def check_requirements_no_stdlib() -> tuple[bool, str]:
    """Ensure requirements.txt does not list stdlib 'pathlib' and documents Python 3.9+."""
    p = ROOT / "requirements.txt"
    if not p.exists():
        return False, "requirements.txt missing"
    txt = p.read_text(encoding="utf-8")
    if "pathlib" in txt:
        return False, "requirements.txt contains 'pathlib' which is a standard library module"
    if re.search(r"3\.[9-9]\+?|Python 3\.9", txt, re.I) is None:
        return False, "requirements.txt does not document Python 3.9+ requirement"
    return True, "requirements.txt OK"


def check_run_scripts_consistent() -> tuple[bool, str]:
    """Check run.bat and run.sh both use './logs' for consistency."""
    p1 = ROOT / "run.bat"
    p2 = ROOT / "run.sh"
    missing = []
    for p in (p1, p2):
        if not p.exists():
            missing.append(str(p.name))
    if missing:
        return False, f"Missing run scripts: {', '.join(missing)}"
    t1 = p1.read_text(encoding="utf-8")
    t2 = p2.read_text(encoding="utf-8")
    if "./logs" not in t1 or "./logs" not in t2:
        return False, "One or both run scripts do not use './logs'"
    return True, "run scripts are consistent"


def check_old_script_deprecated() -> tuple[bool, str]:
    p = ROOT / "scripts" / "old_run.py"
    if not p.exists():
        return True, "old_run.py removed (ok)"
    txt = p.read_text(encoding="utf-8")
    if "DEPRECATED" in txt.upper():
        return True, "old_run.py marked as DEPRECATED"
    return False, "old_run.py exists and is not marked DEPRECATED"


def check_config_deprecated() -> tuple[bool, str]:
    results = []
    for name in ("config.py", "settings.json"):
        p = ROOT / name
        if not p.exists():
            results.append((True, f"{name} removed (ok)"))
            continue
        txt = p.read_text(encoding="utf-8")
        if "DEPRECATED" in txt.upper():
            results.append((True, f"{name} marked as DEPRECATED"))
        else:
            results.append((False, f"{name} exists and is not marked DEPRECATED"))
    ok = all(r[0] for r in results)
    msg = "; ".join(r[1] for r in results)
    return ok, msg


def check_readme_exists() -> tuple[bool, str]:
    p = ROOT / "README.md"
    if not p.exists():
        return False, "README.md is missing"
    return True, "README.md exists"


def check_report_json_consistency() -> tuple[bool, str]:
    p = ROOT / "report.json"
    if not p.exists():
        return False, "report.json missing"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return False, f"report.json invalid JSON: {e}"
    total = data.get("summary", {}).get("total_issues")
    details = data.get("details", [])
    if total != len(details):
        return False, f"report.json 'total_issues' ({total}) does not match length of details ({len(details)})"
    return True, "report.json is consistent"


def run_all_checks() -> dict[str, tuple[bool, str]]:
    return {
        "requirements_check": check_requirements_no_stdlib(),
        "run_scripts_check": check_run_scripts_consistent(),
        "old_script_check": check_old_script_deprecated(),
        "config_files_check": check_config_deprecated(),
        "readme_check": check_readme_exists(),
        "report_json_check": check_report_json_consistency(),
    }


def main() -> None:
    results = run_all_checks()
    ts = timestamp()

    lines = [f"Timestamp: {ts}", "Auto-test results:"]
    all_ok = True
    for name, (ok, msg) in results.items():
        status = "PASS" if ok else "FAIL"
        lines.append(f"{status} - {name}: {msg}")
        if not ok:
            all_ok = False

    final = "TEST PASSED" if all_ok else "TEST FAILED"
    lines.append("")
    lines.append(final)

    write_log(lines)

    # Print a compact summary to stdout too
    for line in lines:
        print(line)

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
