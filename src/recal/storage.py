import os
from pathlib import Path
import json


def get_events_path() -> Path:
    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    base_dir = (
        Path(xdg_data_home).expanduser()
        if xdg_data_home
        else Path.home() / ".local" / "share"
    )
    return base_dir / "recal" / "events.json"


def get_logs_path() -> Path:
    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    base_dir = (
        Path(xdg_data_home).expanduser()
        if xdg_data_home
        else Path.home() / ".local" / "share"
    )

    return base_dir / "recal" / "logs.json"



def load_events(path: Path | None = None) -> dict:
    target = path or get_events_path()
    if not target.exists():
        return {"version": 1, "events": []}
    with target.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_events(data: dict, path: Path | None = None) -> None:
    target = path or get_events_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(".tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    tmp_path.replace(target)


def load_logs(path: Path | None = None) -> dict:
    target = path or get_logs_path()
    if not target.exists():
        return {"version": 1, "logs": []}

    with target.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_logs(data: dict, path: Path | None = None) -> None:
    target = path or get_logs_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(".tmp")

    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    tmp_path.replace(target)

def all_ids(path: Path | None = None) -> set[str]:
    event_ids = {entry["id"] for entry in load_events() if "id" in entry}
    log_ids = {entry["id"] for entry in load_logs() if "id" in entry}
    
    return event_ids.union(log_ids)
