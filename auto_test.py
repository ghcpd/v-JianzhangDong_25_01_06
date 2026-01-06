#!/usr/bin/env python3
"""
auto_test.py - Automated Chore Issue Verification Script

This script verifies that all identified Chore issues in the project have been
properly resolved. It performs systematic checks on:
- Project structure and unused artifacts
- Dependency declarations
- Configuration hygiene
- Run script consistency
- Documentation completeness

Exit codes:
  0 = All Chore issues are resolved (TEST PASSED)
  1 = One or more Chore issues remain (TEST FAILED)
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime


class ChoreVerifier:
    """Verifies that all identified Chore issues have been resolved."""

    def __init__(self, workspace_root):
        self.workspace_root = Path(workspace_root)
        self.results = []
        self.passed = 0
        self.failed = 0
        self.log_path = self.workspace_root / "logs" / "test_run.log"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, message):
        """Write message to both console and log file."""
        print(message)
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(message + "\n")

    def verify_no_old_run_script(self):
        """Verify that scripts/old_run.py has been removed."""
        check_name = "CHORE-1: Remove deprecated scripts/old_run.py"
        old_run_path = self.workspace_root / "scripts" / "old_run.py"

        if old_run_path.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    Found deprecated file: {old_run_path}")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_no_unused_dependencies(self):
        """Verify that pathlib has been removed from requirements.txt."""
        check_name = "CHORE-2: Remove unused 'pathlib' dependency"
        req_file = self.workspace_root / "requirements.txt"

        if not req_file.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    requirements.txt not found")
            self.failed += 1
            return False

        content = req_file.read_text(encoding="utf-8")
        if "pathlib" in content:
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    'pathlib' still found in requirements.txt")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_no_unused_config_py(self):
        """Verify that unused config.py has been removed."""
        check_name = "CHORE-3: Remove unused config.py"
        config_file = self.workspace_root / "config.py"

        if config_file.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    Found unused config file: {config_file}")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_no_unused_settings_json(self):
        """Verify that unused settings.json has been removed."""
        check_name = "CHORE-4: Remove unused settings.json"
        settings_file = self.workspace_root / "settings.json"

        if settings_file.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    Found unused settings file: {settings_file}")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_consistent_run_scripts(self):
        """Verify that run.bat and run.sh use consistent path formats."""
        check_name = "CHORE-5: Standardize run script paths"
        run_bat = self.workspace_root / "run.bat"
        run_sh = self.workspace_root / "run.sh"

        if not run_bat.exists() or not run_sh.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    One or both run scripts missing")
            self.failed += 1
            return False

        bat_content = run_bat.read_text(encoding="utf-8").strip()
        sh_content = run_sh.read_text(encoding="utf-8").strip()

        # Both should reference ./logs consistently
        bat_has_logs = "./logs" in bat_content
        sh_has_logs = "./logs" in sh_content

        if bat_has_logs and sh_has_logs:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True
        else:
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    Inconsistent path formats in run scripts")
            self.log(f"    run.bat contains './logs': {bat_has_logs}")
            self.log(f"    run.sh contains './logs': {sh_has_logs}")
            self.failed += 1
            return False

    def verify_project_structure(self):
        """Verify that project structure is clean and organized."""
        check_name = "CHORE-6: Verify clean project structure"
        root_files = list(self.workspace_root.glob("*.py"))
        root_files += list(self.workspace_root.glob("*.bat"))
        root_files += list(self.workspace_root.glob("*.sh"))
        root_files += list(self.workspace_root.glob("*.txt"))
        root_files += list(self.workspace_root.glob("*.json"))

        # Should not contain unnecessary files like config.py or settings.json
        unnecessary = [f for f in root_files if f.name in ["config.py", "settings.json"]]

        if unnecessary:
            self.log(f"  ✗ FAILED: {check_name}")
            for f in unnecessary:
                self.log(f"    Found unnecessary file: {f.name}")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_readme_exists(self):
        """Verify that README.md documentation exists."""
        check_name = "CHORE-7: Verify README.md documentation exists"
        readme_file = self.workspace_root / "README.md"

        if not readme_file.exists():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    README.md not found")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def verify_logs_directory_exists(self):
        """Verify that logs directory exists for test output."""
        check_name = "UTILITY: Verify logs directory exists"
        logs_dir = self.workspace_root / "logs"

        if not logs_dir.is_dir():
            self.log(f"  ✗ FAILED: {check_name}")
            self.log(f"    logs directory not found")
            self.failed += 1
            return False
        else:
            self.log(f"  ✓ PASSED: {check_name}")
            self.passed += 1
            return True

    def run_all_checks(self):
        """Execute all verification checks."""
        # Clear previous log content
        if self.log_path.exists():
            self.log_path.unlink()

        # Write header
        self.log("=" * 70)
        self.log("CHORE ISSUE VERIFICATION TEST REPORT")
        self.log("=" * 70)
        self.log(f"Timestamp: {datetime.now().isoformat()}")
        self.log(f"Workspace: {self.workspace_root}")
        self.log("=" * 70)
        self.log("")

        # Run all verification checks
        self.log("Running Chore verification checks...")
        self.log("")

        self.verify_logs_directory_exists()
        self.verify_no_old_run_script()
        self.verify_no_unused_dependencies()
        self.verify_no_unused_config_py()
        self.verify_no_unused_settings_json()
        self.verify_consistent_run_scripts()
        self.verify_project_structure()
        self.verify_readme_exists()

        # Write summary
        self.log("")
        self.log("=" * 70)
        self.log("SUMMARY")
        self.log("=" * 70)
        self.log(f"Total Checks: {self.passed + self.failed}")
        self.log(f"Passed: {self.passed}")
        self.log(f"Failed: {self.failed}")
        self.log("")

        # Final status
        if self.failed == 0:
            self.log("TEST PASSED")
            return 0
        else:
            self.log("TEST FAILED")
            return 1


def main():
    """Main entry point for the verification script."""
    # Determine workspace root
    if len(sys.argv) > 1:
        workspace_root = Path(sys.argv[1])
    else:
        # Use current directory as workspace root
        workspace_root = Path.cwd()

    # Ensure workspace root is valid
    if not workspace_root.is_dir():
        print(f"Error: Workspace root not found: {workspace_root}")
        sys.exit(1)

    # Run verification
    verifier = ChoreVerifier(workspace_root)
    exit_code = verifier.run_all_checks()

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
