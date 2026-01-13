from pathlib import Path
from datetime import datetime
import json

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "run.jsonl"   # JSON Lines format

def ensure_logs():
    LOG_DIR.mkdir(exist_ok=True)

def log_event(event: dict):
    ensure_logs()
    event = event.copy()
    event["timestamp"] = datetime.utcnow().isoformat() + "Z"

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")
