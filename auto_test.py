"""auto_test.py

Cross-platform verification script that validates the repository-level chore fixes.
- Writes results to ./logs/test_run.log
- Exits 0 when all checks pass, non-zero otherwise

Designed to verify non-functional / maintenance concerns only.
"""
from __future__ import annotations
import sys
import json
from pathlib import Path
from datetime import datetime
import importlib.util
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "logs"
LOGS.mkdir(exist_ok=True)
LOGFILE = LOGS / "test_run.log"


def _log(msg: str) -> None:
    with LOGFILE.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def _header() -> None:
    ts = datetime.utcnow().isoformat() + "Z"
    _log(f"auto_test run: {ts}")


CheckResult = Tuple[str, bool, str]


def check_requirements() -> CheckResult:
    p = ROOT / "requirements.txt"
    if not p.exists():
        return ("requirements.txt present", False, "requirements.txt is missing")
    txt = p.read_text(encoding="utf-8").splitlines()
    entries = [l.strip() for l in txt if l.strip() and not l.strip().startswith("#")]
    # Fail if obvious stdlib-only modules are present (common false-positives)
    forbidden = {"pathlib", "typing"}
    found = [e for e in entries if any(f == e.split("==")[0].lower() for f in forbidden)]
    if found:
        return ("requirements.txt cleaned", False, f"Stdlib-only entries found: {found}")
    return ("requirements.txt cleaned", True, "No stdlib-only entries detected")


def check_settings_and_config() -> CheckResult:
    # settings.json validity
    s = ROOT / "settings.json"
    if not s.exists():
        return ("settings.json exists & normalized", False, "settings.json is missing")
    try:
        data = json.loads(s.read_text(encoding="utf-8"))
    except Exception as e:
        return ("settings.json valid JSON", False, f"Invalid JSON: {e}")
    log_dir = data.get("log_dir", "")
    if not log_dir or str(log_dir).startswith("/var/") or Path(log_dir).is_absolute():
        return ("settings.json log_dir is relative", False, f"log_dir appears absolute or invalid: {log_dir}")
    # config.py should expose LOG_DIR and not point to /var/log/myapp
    cfg = ROOT / "config.py"
    if not cfg.exists():
        return ("config.py presence & LOG_DIR", False, "config.py missing")
    # import safely
    spec = importlib.util.spec_from_file_location("project_config", str(cfg))
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)  # type: ignore
    except Exception as e:
        return ("config.py importable", False, f"Importing config.py failed: {e}")
    LOG_DIR = getattr(mod, "LOG_DIR", None)
    if LOG_DIR is None:
        return ("config.py exposes LOG_DIR", False, "LOG_DIR not found in config.py")
    # Ensure LOG_DIR does not point to the removed default
    if str(LOG_DIR).startswith("/var/log/myapp"):
        return ("config.py LOG_DIR normalized", False, "LOG_DIR still points to /var/log/myapp")
    # ensure resolved path is inside repo or relative
    try:
        LOG_DIR = Path(LOG_DIR)
        if LOG_DIR.is_absolute() and not str(LOG_DIR).startswith(str(ROOT)):
            return ("config.py LOG_DIR location", False, f"LOG_DIR resolves outside repo: {LOG_DIR}")
    except Exception:
        return ("config.py LOG_DIR validation", False, "LOG_DIR is not a valid path")

    return ("settings.json & config.py normalized", True, "settings.json is relative and config.py exposes normalized LOG_DIR")


def check_run_scripts() -> CheckResult:
    sh = ROOT / "run.sh"
    bat = ROOT / "run.bat"
    missing = [str(p.name) for p in (sh, bat) if not p.exists()]
    if missing:
        return ("run scripts presence", False, f"Missing run scripts: {missing}")
    sh_text = sh.read_text(encoding="utf-8")
    bat_text = bat.read_text(encoding="utf-8")
    # Check both create logs dir and call app.py with ./logs
    sh_ok = ("mkdir -p" in sh_text or "mkdir -p \"./logs\"" in sh_text) and "python app.py ./logs" in sh_text
    bat_ok = ("mkdir" in bat_text or "if not exist" in bat_text) and ("app.py" in bat_text and ".\\logs" in bat_text)
    if not sh_ok or not bat_ok:
        details = []
        if not sh_ok:
            details.append("run.sh does not create ./logs or does not call app.py ./logs")
        if not bat_ok:
            details.append("run.bat does not create logs or does not call app.py .\\logs")
        return ("run scripts robust", False, "; ".join(details))
    # Ensure the two scripts use the same target path
    if "./logs" not in sh_text or "./logs" not in bat_text.replace("\\", "/"):
        return ("run scripts consistent", False, "run.sh and run.bat are inconsistent about the logs path")
    return ("run scripts robust & consistent", True, "Both run.sh and run.bat create logs and call app.py ./logs")


def check_deprecated_artifacts() -> CheckResult:
    old = ROOT / "scripts" / "old_run.py"
    if not old.exists():
        return ("legacy script removed or deprecated", True, "scripts/old_run.py not present")
    txt = old.read_text(encoding="utf-8")
    if "DEPRECATED" in txt or "deprecated" in txt.lower():
        return ("legacy script deprecated", True, "scripts/old_run.py contains deprecation notice")
    return ("legacy script deprecated", False, "scripts/old_run.py still contains an active implementation")


def check_gitignore() -> CheckResult:
    g = ROOT / ".gitignore"
    if not g.exists():
        return (".gitignore present", False, ".gitignore is missing")
    txt = g.read_text(encoding="utf-8")
    required = ["__pycache__", "logs/"]
    missing = [r for r in required if r not in txt]
    if missing:
        return (".gitignore entries", False, f".gitignore missing entries: {missing}")
    return (".gitignore contains common ignores", True, ".gitignore includes common patterns")


def check_readme_and_report() -> CheckResult:
    r = ROOT / "README.md"
    rep = ROOT / "report.json"
    if not r.exists():
        return ("README.md present", False, "README.md is missing")
    txt = r.read_text(encoding="utf-8").lower()
    if "auto_test.py" not in txt or "logs/test_run.log" not in txt:
        return ("README.md documents new artifacts", False, "README.md does not mention auto_test.py or logs/test_run.log")
    if not rep.exists():
        return ("report.json present", False, "report.json is missing")
    try:
        j = json.loads(rep.read_text(encoding="utf-8"))
        summary = j.get("summary", {})
        details = j.get("details", [])
        if not isinstance(details, list) or not isinstance(summary, dict):
            return ("report.json structure", False, "report.json missing required keys or has wrong types")
        if summary.get("total_issues", 0) != len(details):
            return ("report.json counts match", False, "report.json.summary.total_issues does not match details length")
    except Exception as e:
        return ("report.json valid JSON", False, f"report.json is invalid JSON: {e}")
    return ("README.md & report.json present and adequate", True, "README.md documents artifacts and report.json is structurally valid")


def run_all_checks() -> int:
    _header()
    checks = [
        check_requirements,
        check_settings_and_config,
        check_run_scripts,
        check_deprecated_artifacts,
        check_gitignore,
        check_readme_and_report,
    ]
    results: List[CheckResult] = []
    all_passed = True
    for chk in checks:
        name, passed, msg = chk()
        results.append((name, passed, msg))
        status = "PASS" if passed else "FAIL"
        _log(f"[{status}] {name} - {msg}")
        if not passed:
            all_passed = False
    # Summary
    _log("---")
    _log(f"FINAL: {'TEST PASSED' if all_passed else 'TEST FAILED'}")
    _log("")
    return 0 if all_passed else 2


if __name__ == "__main__":
    rc = run_all_checks()
    sys.exit(rc)
