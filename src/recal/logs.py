import time
from pathlib import Path
from recal.storage import save_logs, load_logs
import secrets


def _resolve_log_id(logs: list[dict], prefix: str) -> dict:
    matches = [log for log in logs if log["id"].startswith(prefix)]

    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise KeyError(f"No log found matching ID '{prefix}'")
    raise ValueError(f"Ambigous ID '{prefix}'; matches: {', '.join(matches)}")

def add_log(log: str, path: Path | None = None):
    clean_log = log.strip()
    if not clean_log:
        raise ValueError("Log cannot be empty.")

    t = time.time()

    store = load_logs(path=path)
    logs = store.setdefault("logs", [])
    existing_ids = {item.get("id") for item in logs}

    log_id = secrets.token_hex(3)
    while log_id in existing_ids:
        log_id = secrets.token_hex(3)

    log_entry = {
        "id": log_id,
        "log": clean_log,
        "time": t
    }

    logs.append(log_entry)
    logs.sort(key=lambda item: item.get("time"))
    save_logs(store, path=path)
    return log_entry


def list_logs(path: Path | None = None) -> list[dict]:
    store = load_logs(path=path)
    logs = store.get("logs", [])
    return sorted(logs, key=lambda item: item.get("time"))

def remove_logs(log_ids: str, path: Path | None = None) -> list[dict]:
    store = load_logs(path=path)
    logs = store.setdefault("logs", [])

    removed_targets = []
    seen_ids = set()

    for raw_id in log_ids:
        clean_id = raw_id.strip()
        if not clean_id:
            raise ValueError("Log ID cannot be empty.")

        target = _resolve_log_id(logs, clean_id)
        target_id = target["id"]
        if target_id not in seen_ids:
            seen_ids.add(target_id)
            removed_targets.append(target)

    remaining = [item for item in logs if item.get("id") not in seen_ids]
    store["logs"] = remaining
    save_logs(store, path=path)
    return removed_targets


