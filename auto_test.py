#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
auto_test.py - Automated verification of Chore issues resolution

This script verifies that all identified engineering maintenance (Chore) issues
have been properly resolved in the project. It checks for:
- Absence of unused files/directories
- Consistency of run scripts
- Proper dependency declarations
- Portable configuration (no hard-coded paths)
- Overall project structure health
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime


class ChoreVerifier:
    """Verifies the resolution of identified Chore issues."""

    def __init__(self, project_root: Path, log_file: Path):
        """Initialize the verifier with project root and log file paths."""
        self.project_root = project_root
        self.log_file = log_file
        self.log_lines = []
        self.passed_checks = 0
        self.failed_checks = 0

    def log(self, message: str):
        """Log a message to both console and log file."""
        print(message)
        self.log_lines.append(message)

    def check_unused_files_removed(self) -> bool:
        """Verify that old_run.py and scripts/ directory have been removed."""
        self.log("\n[CHECK 1] Verifying removal of unused old_run.py and scripts/ directory...")
        
        old_run_path = self.project_root / "scripts" / "old_run.py"
        scripts_dir = self.project_root / "scripts"
        
        if old_run_path.exists():
            self.log(f"  [FAIL] scripts/old_run.py still exists")
            self.failed_checks += 1
            return False
        
        if scripts_dir.exists():
            self.log(f"  [FAIL] scripts/ directory still exists")
            self.failed_checks += 1
            return False
        
        self.log(f"  [PASS] old_run.py and scripts/ directory successfully removed")
        self.passed_checks += 1
        return True

    def check_run_scripts_consistency(self) -> bool:
        """Verify that run scripts are consistent."""
        self.log("\n[CHECK 2] Verifying run scripts consistency...")
        
        run_bat = self.project_root / "run.bat"
        run_sh = self.project_root / "run.sh"
        
        if not run_bat.exists():
            self.log(f"  [FAIL] run.bat not found")
            self.failed_checks += 1
            return False
        
        if not run_sh.exists():
            self.log(f"  [FAIL] run.sh not found")
            self.failed_checks += 1
            return False
        
        bat_content = run_bat.read_text().strip()
        sh_content = run_sh.read_text().strip()
        
        # Both should reference the same path (logs, not ./logs)
        bat_uses_logs = "python app.py logs" in bat_content
        sh_uses_logs = "python app.py logs" in sh_content
        
        if not bat_uses_logs:
            self.log(f"  [FAIL] run.bat does not use 'logs' path")
            self.failed_checks += 1
            return False
        
        if not sh_uses_logs:
            self.log(f"  [FAIL] run.sh does not use 'logs' path")
            self.failed_checks += 1
            return False
        
        self.log(f"  [PASS] Both run scripts consistently use 'python app.py logs'")
        self.passed_checks += 1
        return True

    def check_requirements_no_pathlib(self) -> bool:
        """Verify that pathlib is not listed in requirements.txt."""
        self.log("\n[CHECK 3] Verifying pathlib removed from requirements.txt...")
        
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            self.log(f"  [FAIL] requirements.txt not found")
            self.failed_checks += 1
            return False
        
        content = requirements_file.read_text()
        
        # Check that pathlib is not listed as a dependency
        if "pathlib" in content:
            for line in content.split("\n"):
                if line.strip() and not line.strip().startswith("#"):
                    if "pathlib" in line:
                        self.log(f"  [FAIL] pathlib is still listed in requirements.txt")
                        self.failed_checks += 1
                        return False
        
        self.log(f"  [PASS] pathlib has been removed from requirements.txt")
        self.passed_checks += 1
        return True

    def check_config_portability(self) -> bool:
        """Verify that config.py uses environment variables instead of hard-coded paths."""
        self.log("\n[CHECK 4] Verifying config.py is portable...")
        
        config_file = self.project_root / "config.py"
        
        if not config_file.exists():
            self.log(f"  [FAIL] config.py not found")
            self.failed_checks += 1
            return False
        
        content = config_file.read_text()
        
        # Check that hard-coded Unix path is gone
        if "/var/log/myapp" in content:
            self.log(f"  [FAIL] Hard-coded path /var/log/myapp still present in config.py")
            self.failed_checks += 1
            return False
        
        # Check that environment variable is used
        if "os.getenv" not in content and "os.environ" not in content:
            self.log(f"  [FAIL] config.py does not use environment variables")
            self.failed_checks += 1
            return False
        
        self.log(f"  [PASS] config.py uses environment variables for portability")
        self.passed_checks += 1
        return True

    def check_settings_json_portability(self) -> bool:
        """Verify that settings.json uses relative paths instead of hard-coded paths."""
        self.log("\n[CHECK 5] Verifying settings.json is portable...")
        
        settings_file = self.project_root / "settings.json"
        
        if not settings_file.exists():
            self.log(f"  [FAIL] settings.json not found")
            self.failed_checks += 1
            return False
        
        try:
            with open(settings_file, 'r') as f:
                settings = json.load(f)
        except json.JSONDecodeError:
            self.log(f"  [FAIL] settings.json is not valid JSON")
            self.failed_checks += 1
            return False
        
        # Check that hard-coded Unix path is gone
        if "log_dir" in settings:
            log_dir = settings["log_dir"]
            if "/var/log/myapp" in str(log_dir):
                self.log(f"  [FAIL] Hard-coded path /var/log/myapp still present in settings.json")
                self.failed_checks += 1
                return False
            
            # Ensure it's a relative path
            if not log_dir.startswith("./") and not log_dir.startswith("."):
                if "/" in log_dir or "\\" in log_dir:
                    if log_dir.startswith("/"):
                        self.log(f"  [FAIL] settings.json contains absolute Unix path: {log_dir}")
                        self.failed_checks += 1
                        return False
        
        self.log(f"  [PASS] settings.json uses portable relative paths")
        self.passed_checks += 1
        return True

    def check_project_structure(self) -> bool:
        """Verify that project structure is clean and organized."""
        self.log("\n[CHECK 6] Verifying project structure health...")
        
        # Check that main entry points exist
        required_files = ["app.py", "cli.py", "config.py"]
        for filename in required_files:
            if not (self.project_root / filename).exists():
                self.log(f"  [FAIL] Required file {filename} not found")
                self.failed_checks += 1
                return False
        
        # Check that aggregator module exists
        if not (self.project_root / "aggregator").exists():
            self.log(f"  [FAIL] aggregator/ module directory not found")
            self.failed_checks += 1
            return False
        
        if not (self.project_root / "aggregator" / "__init__.py").exists():
            self.log(f"  [FAIL] aggregator/__init__.py not found")
            self.failed_checks += 1
            return False
        
        # Check that no unnecessary directories exist
        scripts_dir = self.project_root / "scripts"
        if scripts_dir.exists():
            if not any(scripts_dir.iterdir()):
                self.log(f"  [FAIL] Empty scripts/ directory should be removed")
                self.failed_checks += 1
                return False
        
        self.log(f"  [PASS] Project structure is clean and organized")
        self.passed_checks += 1
        return True

    def run_all_checks(self) -> bool:
        """Execute all verification checks."""
        self.log("=" * 70)
        self.log(f"Chore Issue Verification Report")
        self.log(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log("=" * 70)
        
        all_passed = True
        
        # Run all checks
        all_passed &= self.check_unused_files_removed()
        all_passed &= self.check_run_scripts_consistency()
        all_passed &= self.check_requirements_no_pathlib()
        all_passed &= self.check_config_portability()
        all_passed &= self.check_settings_json_portability()
        all_passed &= self.check_project_structure()
        
        # Add summary
        self.log("\n" + "=" * 70)
        self.log(f"Test Summary:")
        self.log(f"  Checks Passed: {self.passed_checks}")
        self.log(f"  Checks Failed: {self.failed_checks}")
        self.log("=" * 70)
        
        if all_passed:
            self.log("\nTEST PASSED")
            self.log("All Chore issues have been successfully resolved.")
        else:
            self.log("\nTEST FAILED")
            self.log("Some Chore issues remain unresolved.")
        
        self.log("=" * 70)
        
        return all_passed

    def save_log(self):
        """Save log output to file."""
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(self.log_lines))
        print(f"\nLog saved to: {self.log_file}")


def main():
    """Main entry point for the verification script."""
    # Determine project root
    if len(sys.argv) > 1:
        project_root = Path(sys.argv[1])
    else:
        project_root = Path(__file__).parent
    
    # Setup log file
    log_dir = project_root / "logs"
    log_file = log_dir / "test_run.log"
    
    # Run verification
    verifier = ChoreVerifier(project_root, log_file)
    success = verifier.run_all_checks()
    
    # Save log
    verifier.save_log()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
