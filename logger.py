import os
from datetime import datetime, timezone

LOG_DIR = "log"


def ensure_log_directory():
    os.makedirs(LOG_DIR, exist_ok=True)


def initialize_log_file() -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S-%f")[:-3] + "Z"
    log_file_path = os.path.join(LOG_DIR, f"run-{timestamp}.txt")
    with open(log_file_path, "w") as f:
        f.write(f"--- Log started at {datetime.now(timezone.utc).isoformat()} ---\n\n")
    return log_file_path


def _safe_log_path(log_file_path: str) -> str:
    base = os.path.abspath(LOG_DIR)
    resolved = os.path.abspath(log_file_path)
    if not resolved.startswith(base + os.sep):
        raise ValueError(f"Invalid log path: {log_file_path!r} is outside the log directory.")
    return resolved


def log_message(log_file_path: str, agent_name: str, message: str):
    timestamp = datetime.now(timezone.utc).isoformat()
    safe_path = _safe_log_path(log_file_path)
    with open(safe_path, "a") as f:
        f.write(f"[{timestamp}] [{agent_name}] {message}\n")
