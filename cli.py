from pathlib import Path
from aggregator.reader import read_logs
from aggregator.processor import aggregate

def run(log_dir: str) -> None:
    lines = read_logs(Path(log_dir))
    stats = aggregate(lines)
    for k, v in stats.items():
        print(f"{k}: {v}")
