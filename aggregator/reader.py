from pathlib import Path

def read_logs(log_dir: Path) -> list[str]:
    lines = []
    for file in log_dir.glob("*.log"):
        with file.open(encoding="utf-8") as f:
            lines.extend(f.readlines())
    return lines
