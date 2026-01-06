from pathlib import Path
import json

# Load canonical configuration from settings.json when present (non-invasive, does not change runtime behavior
# unless other modules import this config). Default is a relative ./logs directory so the project is cross-platform.
_settings_path = Path(__file__).with_name("settings.json")
if _settings_path.exists():
    try:
        _data = json.loads(_settings_path.read_text(encoding="utf-8"))
        LOG_DIR = Path(_data.get("log_dir", "./logs"))
    except Exception:
        LOG_DIR = Path("./logs")
else:
    LOG_DIR = Path("./logs")

# Expose as a resolved Path for consumers
LOG_DIR = LOG_DIR.expanduser().resolve()
