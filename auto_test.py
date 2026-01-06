"""auto_test.py

Cross-platform verification script that checks for the resolution of identified chore issues.
Writes a detailed run log to logs/test_run.log and exits with code 0 if all checks pass.
"""
from __future__ import annotations

import datetime
import os
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).parent.resolve()
LOGS_DIR = ROOT / "logs"
LOG_FILE = LOGS_DIR / "test_run.log"


def ensure_logs_dir() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def timestamp() -> str:
    return datetime.datetime.utcnow().isoformat() + "Z"


def write_log(lines: List[str]) -> None:
    ensure_logs_dir()
    with LOG_FILE.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def check_requirements() -> Tuple[bool, str]:
    """Verify requirements.txt has no stdlib-only package 'pathlib'."""
    req = ROOT / "requirements.txt"
    if not req.exists():
        return False, "requirements.txt is missing"
    lines = [l.strip() for l in req.read_text(encoding="utf-8").splitlines()]
    non_comment = [l for l in lines if l and not l.startswith("#")]
    if any("pathlib" == l.split("==")[0].strip() or "pathlib" == l for l in non_comment):
        return False, "requirements.txt must not list 'pathlib' (stdlib)"
    return True, "requirements.txt OK"


def check_run_sh() -> Tuple[bool, str]:
    f = ROOT / "run.sh"
    if not f.exists():
        return False, "run.sh missing"
    content = f.read_text(encoding="utf-8")
    if not content.startswith("#!"):
        return False, "run.sh missing shebang"
    if "mkdir -p logs" not in content:
        return False, "run.sh should ensure logs directory exists (mkdir -p logs)"
    if "python app.py logs" not in content:
        return False, "run.sh should call 'python app.py logs'"
    return True, "run.sh OK"


def check_run_bat() -> Tuple[bool, str]:
    f = ROOT / "run.bat"
    if not f.exists():
        return False, "run.bat missing"
    content = f.read_text(encoding="utf-8").lower()
    if "if not exist logs mkdir logs" not in content:
        return False, "run.bat should create 'logs' directory if missing"
    if "python app.py logs" not in content:
        return False, "run.bat should call 'python app.py logs'"
    return True, "run.bat OK"


def check_removed_files() -> Tuple[bool, str]:
    """Verify that files were removed from active use or replaced with an ARCHIVED stub.

    Accept either the file being absent OR the file existing but containing an
    ARCHIVED marker in the first line.
    """
    removed = ["config.py", "settings.json", os.path.join("scripts", "old_run.py")]
    bad = []
    for p in removed:
        path = ROOT / p
        if not path.exists():
            continue
        # If it exists, allow it only if it contains an ARCHIVED marker near the top
        try:
            head = path.read_text(encoding="utf-8")[:256].upper()
        except Exception:
            bad.append(p)
            continue
        if "ARCHIVED" not in head:
            bad.append(p)
    if bad:
        return False, f"Unexpected active files still present: {', '.join(bad)}"
    return True, "Unused config/scripts are archived or removed"


def check_gitignore() -> Tuple[bool, str]:
    gitignore = ROOT / ".gitignore"
    if not gitignore.exists():
        return False, ".gitignore is missing"
    content = gitignore.read_text(encoding="utf-8")
    if "logs/" not in content and "logs\\" not in content:
        return False, ".gitignore should ignore logs/"
    if "__pycache__/" not in content and "__pycache__\\" not in content:
        return False, ".gitignore should ignore __pycache__/"
    return True, ".gitignore OK"


def check_readme() -> Tuple[bool, str]:
    f = ROOT / "README.md"
    if not f.exists():
        return False, "README.md missing"
    text = f.read_text(encoding="utf-8")
    if "auto_test.py" not in text:
        return False, "README.md should document auto_test.py usage"
    return True, "README.md OK"


def run_all_checks() -> List[Tuple[str, bool, str]]:
    checks = [
        ("requirements.txt",) + check_requirements(),
        ("run.sh",) + check_run_sh(),
        ("run.bat",) + check_run_bat(),
        ("removed-files",) + check_removed_files(),
        (".gitignore",) + check_gitignore(),
        ("README.md",) + check_readme(),
    ]
    # Normalize to (name, success, message)
    return [(name, ok, msg) for (name, ok, msg) in checks]


def main() -> int:
    start = timestamp()
    lines = [f"Auto-test run: {start}", "Results:"]

    results = run_all_checks()
    all_ok = True
    for name, ok, msg in results:
        status = "PASS" if ok else "FAIL"
        lines.append(f"[{status}] {name}: {msg}")
        if not ok:
            all_ok = False

    summary = "TEST PASSED" if all_ok else "TEST FAILED"
    lines.append("")
    lines.append(f"Summary: {summary}")

    write_log(lines)

    # Also print to stdout for convenience
    for l in lines:
        print(l)

    return 0 if all_ok else 2


if __name__ == "__main__":
    sys.exit(main())
