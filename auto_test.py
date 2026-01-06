"""
auto_test.py

Cross-platform verification script that confirms all chore (non-functional)
issues identified in `report.json` have been resolved.

Exit codes:
 - 0 : all checks passed
 - 1 : one or more checks failed

Outputs written to: logs/test_run.log
"""
from __future__ import annotations
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).parent
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "test_run.log"


class CheckResult:
    def __init__(self, name: str, passed: bool, details: str = ""):
        self.name = name
        self.passed = passed
        self.details = details

    def __str__(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"[{status}] {self.name}: {self.details}"


def ensure_log_dir() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def check_requirements_no_pathlib() -> CheckResult:
    content = read_text(ROOT / "requirements.txt")
    if "pathlib" in content.lower():
        return CheckResult("requirements.txt: no stdlib deps", False, "found 'pathlib' in requirements.txt")
    return CheckResult("requirements.txt: no stdlib deps", True, "no stdlib entries found")


def check_config_marked_deprecated() -> CheckResult:
    content = read_text(ROOT / "config.py")
    if not content:
        return CheckResult("config.py: file present", False, "config.py is missing")
    if "DEPRECATED" in content or "LOG_DIR = None" in content:
        return CheckResult("config.py: deprecated marker", True, "config.py marked deprecated")
    return CheckResult("config.py: deprecated marker", False, "config.py not marked as deprecated")


def check_settings_json_deprecated() -> CheckResult:
    text = read_text(ROOT / "settings.json")
    if not text:
        return CheckResult("settings.json: file present", False, "settings.json is missing")
    try:
        data = json.loads(text)
    except Exception as e:
        return CheckResult("settings.json: valid JSON", False, f"invalid JSON: {e}")
    if "_deprecated" in data:
        return CheckResult("settings.json: deprecated marker", True, "settings.json marked deprecated")
    return CheckResult("settings.json: deprecated marker", False, "settings.json not marked as deprecated")


def check_old_script_deprecated() -> CheckResult:
    content = read_text(ROOT / "scripts" / "old_run.py")
    if not content:
        return CheckResult("scripts/old_run.py: file present", False, "file missing")
    if "DEPRECATED" in content:
        return CheckResult("scripts/old_run.py: deprecated marker", True, "old_run.py marked deprecated")
    return CheckResult("scripts/old_run.py: deprecated marker", False, "old_run.py not marked as deprecated")


def check_run_scripts_consistent() -> CheckResult:
    a = read_text(ROOT / "run.bat")
    b = read_text(ROOT / "run.sh")
    missing = []
    if "./logs" not in a:
        missing.append("run.bat")
    if "./logs" not in b:
        missing.append("run.sh")
    if missing:
        return CheckResult("run scripts: consistency", False, f"./logs missing in: {', '.join(missing)}")
    return CheckResult("run scripts: consistency", True, "both scripts use ./logs")


def check_report_json_consistent() -> CheckResult:
    text = read_text(ROOT / "report.json")
    if not text:
        return CheckResult("report.json: present and valid", False, "report.json missing")
    try:
        data = json.loads(text)
    except Exception as e:
        return CheckResult("report.json: present and valid", False, f"invalid JSON: {e}")
    summary = data.get("summary", {})
    details = data.get("details", [])
    total = summary.get("total_issues")
    if total != len(details):
        return CheckResult("report.json: summary consistency", False, f"total_issues ({total}) != len(details) ({len(details)})")
    return CheckResult("report.json: summary consistency", True, "summary matches details")


def check_readme_exists() -> CheckResult:
    text = read_text(ROOT / "README.md")
    if not text:
        return CheckResult("README.md: present", False, "README.md is missing or empty")
    if "auto_test.py" not in text:
        return CheckResult("README.md: contains auto_test instructions", False, "README.md does not reference auto_test.py")
    return CheckResult("README.md: present and instructive", True, "README.md references auto_test.py")


def run_all_checks() -> List[CheckResult]:
    checks = [
        check_requirements_no_pathlib,
        check_config_marked_deprecated,
        check_settings_json_deprecated,
        check_old_script_deprecated,
        check_run_scripts_consistent,
        check_report_json_consistent,
        check_readme_exists,
    ]
    results = [c() for c in checks]
    return results


def write_log(results: List[CheckResult]) -> int:
    ensure_log_dir()
    now = datetime.utcnow().isoformat() + "Z"
    passed_all = all(r.passed for r in results)
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"=== auto_test run: {now} ===\n")
        for r in results:
            fh.write(str(r) + "\n")
        fh.write("---\n")
        summary = f"TEST PASSED" if passed_all else "TEST FAILED"
        fh.write(summary + "\n\n")
    return 0 if passed_all else 1


def main() -> int:
    results = run_all_checks()
    return write_log(results)


if __name__ == "__main__":
    sys.exit(main())
