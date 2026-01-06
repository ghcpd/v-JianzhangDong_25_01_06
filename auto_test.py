#!/usr/bin/env python3
import os
import sys
from datetime import datetime
import json

def log_message(message, log_file):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, 'a') as f:
        f.write(f"[{timestamp}] {message}\n")

def check_requirements_txt():
    """Check that requirements.txt does not contain redundant 'pathlib'."""
    req_file = "requirements.txt"
    if not os.path.exists(req_file):
        return False, f"{req_file} does not exist."
    with open(req_file, 'r') as f:
        content = f.read()
    if "pathlib" in content:
        return False, "requirements.txt contains 'pathlib', which is redundant."
    return True, "requirements.txt does not contain redundant dependencies."

def check_unused_configs():
    """Check that unused config files are removed."""
    config_py = "config.py"
    settings_json = "settings.json"
    issues = []
    if os.path.exists(config_py):
        issues.append(f"{config_py} exists but should be removed.")
    if os.path.exists(settings_json):
        issues.append(f"{settings_json} exists but should be removed.")
    if issues:
        return False, " ".join(issues)
    return True, "Unused configuration files are removed."

def check_run_scripts_consistency():
    """Check that run.bat and run.sh use consistent paths."""
    bat_file = "run.bat"
    sh_file = "run.sh"
    if not os.path.exists(bat_file):
        return False, f"{bat_file} does not exist."
    if not os.path.exists(sh_file):
        return False, f"{sh_file} does not exist."
    with open(bat_file, 'r') as f:
        bat_content = f.read()
    with open(sh_file, 'r') as f:
        sh_content = f.read()
    if "./logs" not in bat_content:
        return False, f"{bat_file} does not use './logs'."
    if "./logs" not in sh_content:
        return False, f"{sh_file} does not use './logs'."
    return True, "Run scripts use consistent paths."

def check_unused_script():
    """Check that unused old_run.py is removed."""
    old_script = os.path.join("scripts", "old_run.py")
    if os.path.exists(old_script):
        return False, f"{old_script} exists but should be removed."
    return True, "Unused script is removed."

def main():
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = os.path.join(log_dir, "test_run.log")

    # Clear previous log
    if os.path.exists(log_file):
        os.remove(log_file)

    log_message("Starting Chore issue verification.", log_file)

    checks = [
        ("Requirements.txt redundancy", check_requirements_txt),
        ("Unused configuration files", check_unused_configs),
        ("Run scripts consistency", check_run_scripts_consistency),
        ("Unused script removal", check_unused_script),
    ]

    all_passed = True
    for name, check_func in checks:
        passed, message = check_func()
        status = "PASSED" if passed else "FAILED"
        log_message(f"{name}: {status} - {message}", log_file)
        if not passed:
            all_passed = False

    final_status = "TEST PASSED" if all_passed else "TEST FAILED"
    log_message(final_status, log_file)

    sys.exit(0 if all_passed else 1)

if __name__ == "__main__":
    main()