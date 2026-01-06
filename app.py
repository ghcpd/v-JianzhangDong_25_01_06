import sys
from cli import run

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python app.py <log_dir>")
        sys.exit(1)

    run(sys.argv[1])
