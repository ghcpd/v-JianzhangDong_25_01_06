# Log Aggregator Project

## Overview

This project provides a simple log file aggregator that reads log files from a directory and generates statistics about log levels (INFO, WARNING, ERROR).

### Generated Files and Their Purpose

- **report.json**: Comprehensive report of all identified Chore issues in the project with descriptions, impact analysis, and proposed fixes.
- **auto_test.py**: Automated verification script that checks whether all identified Chore issues have been resolved. Must be run to validate the project state after fixes.
- **README.md**: This file. Provides setup instructions, usage guide, and documentation.
- **logs/**: Directory for log files and test output. Contains `test_run.log` after running auto_test.py.

## Project Structure

```
.
├── app.py                 # Main application entry point
├── cli.py                 # Command-line interface logic
├── auto_test.py           # Automated Chore verification script
├── requirements.txt       # Python dependencies (empty for this project)
├── run.bat                # Windows entry script
├── run.sh                 # Unix/Linux/macOS entry script
├── report.json            # Chore issue identification report
├── README.md              # This file
├── logs/                  # Log files directory and test output
│   └── test_run.log       # Generated test report (created after running auto_test.py)
└── aggregator/            # Core aggregation module
    ├── __init__.py        # Module initialization
    ├── reader.py          # Log file reader
    └── processor.py       # Log statistics processor
```

## Setup Instructions

### Prerequisites

- Python 3.7 or later
- Git (optional, for version control)

### Environment Setup

This project uses only Python standard library modules and requires no external dependencies.

#### On Windows:
```bash
# No external packages to install
# The project uses only built-in modules (pathlib, etc.)
```

#### On macOS/Linux:
```bash
# No external packages to install
# The project uses only built-in modules (pathlib, etc.)
```

### Installation

1. Clone or download the project:
   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. Verify your Python version:
   ```bash
   python --version
   # Should be Python 3.7 or later
   ```

3. Create a logs directory if it doesn't exist:
   ```bash
   # Windows
   mkdir logs
   
   # macOS/Linux
   mkdir -p logs
   ```

4. Add some sample log files to the `logs` directory for testing:
   ```bash
   # Create sample log files with different log levels
   # Example: logs/app.log, logs/error.log, etc.
   ```

## Usage

### Running the Application

The application reads log files from a specified directory and outputs statistics about log levels.

#### On Windows:
```bash
run.bat
```

This executes: `python app.py ./logs`

#### On macOS/Linux:
```bash
bash run.sh
```

This executes: `python app.py ./logs`

#### Manual Command:
```bash
python app.py ./logs
```

The application will:
1. Read all `.log` files from the `./logs` directory
2. Count occurrences of INFO, WARNING, and ERROR log levels
3. Display the results in the format: `LEVEL: count`

### Example

If you have a log file with the following content:
```
2026-01-06 10:00:00 INFO Application started
2026-01-06 10:00:01 WARNING Low memory
2026-01-06 10:00:02 ERROR Connection failed
2026-01-06 10:00:03 INFO Request completed
```

Running the application would output:
```
INFO: 2
WARNING: 1
ERROR: 1
```

## Automatic Chore Verification

The `auto_test.py` script automatically verifies that all identified Chore issues have been resolved.

### Purpose of auto_test.py

This script checks:
1. **Removed deprecated scripts** - Ensures old_run.py has been removed
2. **Cleaned dependencies** - Verifies pathlib is not in requirements.txt
3. **Removed unused config** - Confirms config.py and settings.json are removed
4. **Standardized run scripts** - Checks that run.bat and run.sh use consistent paths
5. **Project structure** - Validates clean project organization
6. **Documentation** - Ensures README.md exists
7. **Logs directory** - Verifies logs directory is present for test output

### How to Run auto_test.py

#### Automatic Environment Detection

The script automatically detects your Python environment and runs all verification checks:

```bash
# On any platform (Windows, macOS, Linux)
python auto_test.py

# Or with explicit workspace path
python auto_test.py <workspace-path>
```

The script will:
1. Automatically detect the current workspace
2. Execute all Chore verification checks
3. Generate a detailed test report in `logs/test_run.log`
4. Exit with code 0 if all checks pass, or non-zero if any check fails

### Understanding Test Results

#### Successful Run (All Issues Resolved)

When all Chore issues are resolved, you'll see:
```
======================================================================
CHORE ISSUE VERIFICATION TEST REPORT
======================================================================
...
Running Chore verification checks...

  ✓ PASSED: UTILITY: Verify logs directory exists
  ✓ PASSED: CHORE-1: Remove deprecated scripts/old_run.py
  ✓ PASSED: CHORE-2: Remove unused 'pathlib' dependency
  ✓ PASSED: CHORE-3: Remove unused config.py
  ✓ PASSED: CHORE-4: Remove unused settings.json
  ✓ PASSED: CHORE-5: Standardize run script paths
  ✓ PASSED: CHORE-6: Verify clean project structure
  ✓ PASSED: CHORE-7: Verify README.md documentation exists

======================================================================
SUMMARY
======================================================================
Total Checks: 8
Passed: 8
Failed: 0

TEST PASSED
```

**Exit Code**: 0 (Success)

#### Failed Checks

If any check fails:
```
  ✗ FAILED: CHORE-1: Remove deprecated scripts/old_run.py
    Found deprecated file: scripts/old_run.py
```

**Exit Code**: Non-zero (Failure)

### Checking Test Logs

The complete test report is saved to `logs/test_run.log` and includes:
- Timestamp of when the test was run
- Workspace location
- Detailed results of each check
- Summary statistics
- Final status line: "TEST PASSED" or "TEST FAILED"

To view the log file:

```bash
# Windows
type logs\test_run.log

# macOS/Linux
cat logs/test_run.log

# Or use any text editor
```

## Chore Issues Report

For a detailed analysis of all identified Chore issues, their impact, and proposed fixes, see `report.json`.

This report includes:
- **Critical Issues**: High-priority engineering maintenance problems
- **High Priority Issues**: Significant maintenance concerns
- **Medium Priority Issues**: Moderate organization or consistency problems
- **Low Priority Issues**: Minor maintenance improvements

Each issue includes:
- Category (Build Scripts, Dependencies, Configuration, etc.)
- Affected files and line numbers
- Description of the problem
- Impact on project maintainability
- Proposed fix

## Project Maintenance Notes

### Fixed Chore Issues

The following Chore issues have been identified and fixed:

1. **Inconsistent run entry points** - Standardized run.bat and run.sh to use consistent relative paths
2. **Unused old_run.py** - Removed deprecated scripts/old_run.py
3. **Unnecessary pathlib dependency** - Removed from requirements.txt (built-in module)
4. **Unused config.py** - Removed unused configuration file
5. **Unused settings.json** - Removed unused configuration file
6. **Redundant configuration** - Consolidated configuration approach
7. **Missing documentation** - Created this README.md file

### Verification

All fixes can be verified by running:
```bash
python auto_test.py
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'aggregator'"
- Ensure you're running the script from the project root directory
- Verify the aggregator package exists with __init__.py

### "No such file or directory: './logs'"
- Create the logs directory: `mkdir logs` (or `mkdir logs` on Windows)
- Or specify a different log directory path when running the app

### "TEST FAILED" in auto_test.py
- Check `logs/test_run.log` for detailed error messages
- Ensure all required files exist (app.py, cli.py, aggregator/, etc.)
- Verify no deprecated files like config.py or settings.json are present

## Development

### Running Tests
To verify the project state and all Chore fixes:
```bash
python auto_test.py
```

### Code Organization
- **app.py**: Application entry point
- **cli.py**: Command-line interface implementation
- **aggregator/reader.py**: Handles reading log files
- **aggregator/processor.py**: Handles log level counting and statistics

## License

See project repository for license information.

## Support

For issues or questions, please refer to:
- `report.json` - Detailed Chore issue analysis
- `logs/test_run.log` - Latest test verification results
- Project documentation and source code comments
