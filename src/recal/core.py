from datetime import date, time, timedelta, datetime
import calendar
import re
from recal.storage import load_events, save_events
import secrets
from pathlib import Path


def _validate_date(value: str) -> str:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid date '{value}'; expected YYYY-MM-DD.") from exc
    return parsed.isoformat()

def _validate_time(value: str) -> str:
    if value.isdigit():
        normalized = f"{value.zfill(2)}:00"
        try:
            parsed = time.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError(f"Invalid time '{value}'.")
        return parsed.strftime("%H:%M")

    clean = value.strip()
    parts = clean.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time '{value}'. Expected HH:MM.")

    hour_part, minute_part = parts
    if not (1 <= len(hour_part) <= 2 and hour_part.isdigit()):
        raise ValueError(f"Invalid hour in '{value}'. Expected 1 or 2 digits.")
    if not (len(minute_part) == 2 and minute_part.isdigit()):
        raise ValueError(f"Invalid minutes in '{value}'. Expected 2 digits.")

    normalized = f"{hour_part.zfill(2)}:{minute_part}"
    try:
        parsed = time.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(f"Invalid time '{value}'; expected HH:MM.") from exc
    if len(normalized) != 5 or normalized[2] != ":":
        raise ValueError(f"Invalid time '{value}'; expected HH:MM.")

    return parsed.strftime("%H:%M")

def _resolve_event_id(events: list[dict], prefix: str) -> dict:
    matches = [event for event in events if event["id"].startswith(prefix)]

    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise KeyError(f"No event found matching ID '{prefix}'")
    matched_ids = ", ".join(event.get("id") for event in matches)
    raise ValueError(f"Ambigous ID '{prefix}'; matches: {matched_ids}")

def _highlight_day(text: str, day: int) -> str:
    day_str = str(day)
    highlighted = f"\033[7m{day_str}\033[27m"
    lines = []
    for index, line in enumerate(text.splitlines()):
        if index >= 2:
            line = re.sub(rf"(?<!\d){day_str}(?!\d)", highlighted, line)
        lines.append(line)
    return "\n".join(lines)


def render_month(
    year: int | None = None, month: int | None = None, highlight: bool = True
) -> str:
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    text = (
        calendar.TextCalendar(firstweekday=5)
        .formatmonth(target_year, target_month)
        .rstrip()
    )

    if highlight and target_year == today.year and target_month == today.month:
        text = _highlight_day(text, today.day)
    return text


def render_year(year: int) -> str:
    cal = calendar.TextCalendar(firstweekday=5)
    return cal.formatyear(year).rstrip()


def add_event(
    title: str,
    date_str: str | None = None,
    time_str: str | None = None,
    notes: str | None = None,
    path: Path | None = None,
) -> dict:
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Event title cannot be empty.")

    clean_time: str | None = None
    if time_str is not None:
        parsed_time = time.fromisoformat(_validate_time(time_str))
        clean_time = parsed_time.strftime("%H:%M")

    if date_str is not None and date_str.lower() == "tomorrow" or date_str == "t":
        target_date = (date.today() + timedelta(days=1)).isoformat()
    elif date_str is not None and date_str.lower() == "today":
        target_date = date.today().isoformat()
    elif date_str is None and time_str is not None:
        now = datetime.now().time()
        event_time = datetime.strptime(clean_time, "%H:%M").time()
        if now > event_time:
            target_date = (date.today() + timedelta(days=1)).isoformat()
        else:
            target_date = date.today().isoformat()
    else:
        target_date = (
            date.today().isoformat()
            if date_str is None
            else date.fromisoformat(date_str).isoformat()
        )


    clean_notes = notes.strip() if notes and notes.strip() else None

    store = load_events(path=path)
    events = store.setdefault("events", [])
    existing_ids = {item.get("id") for item in events}

    event_id = secrets.token_hex(3)
    while event_id in existing_ids:
        event_id = secrets.token_hex(3)

    event = {
        "id": event_id,
        "title": clean_title,
        "date": target_date,
        "time": clean_time,
        "notes": clean_notes,
    }

    events.append(event)
    events.sort(key=lambda item: (item.get("date", ""), item.get("time") or ""))
    save_events(store, path=path)
    return event


def remove_events(event_ids: list[str], *, all_events: bool = False, path: Path | None = None) -> list[dict]:
    if not event_ids and not all_events:
        raise ValueError("At least one event ID is required.")

    store = load_events(path=path)
    events = store.setdefault("events", [])

    if all_events:
        removed_targets = list(events)
        store["events"] = []
        save_events(store, path=path)
        return removed_targets

    removed_targets = []
    seen_ids = set()

    for raw_id in event_ids:
        clean_id = raw_id.strip()
        if not clean_id:
            raise ValueError("Event ID cannot be empty.")

        target = _resolve_event_id(events, clean_id)
        target_id = target["id"]
        if target_id not in seen_ids:
            seen_ids.add(target_id)
            removed_targets.append(target)

    remaining = [item for item in events if item.get("id") not in seen_ids]
    store["events"] = remaining
    save_events(store, path=path)
    return removed_targets


def list_events(path: Path | None = None) -> list[dict]:
    store = load_events(path=path)
    events = store.get("events", [])
    return sorted(
        events, key=lambda item: (item.get("date", ""), item.get("time") or "")
    )

def edit_event(
    event_id: str,
    *,
    title: str | None = None,
    event_date: str | None = None,
    event_time: str | None = None,
    notes: str | None = None,
    clear_time: bool = False,
    clear_notes: bool = False,
    path: Path | None = None
) -> dict:
    if event_time is not None and clear_time:
        raise ValueError("Cannot both specify a new time and clear the time.")
    if notes is not None and clear_notes:
        raise ValueError("Cannot both specify new notes and clear the notes.")

    has_change = any(
        (
            title is not None,
            event_date is not None,
            event_time is not None, notes is not None,
            clear_time,
            clear_notes
        )
    )
    if not has_change:
        raise ValueError("No changes specified.")

    validated_date = _validate_date(event_date) if event_date is not None else None
    validated_time = _validate_time(event_time) if event_time is not None else None

    if title is not None and not title.strip():
        raise ValueError("Event title cannot be empty.")

    store = load_events(path=path)
    events = store.get("events", [])
    target = _resolve_event_id(events, event_id)

    if title is not None:
        target["title"] = title
    if validated_date is not None:
        target["date"] = validated_date

    if clear_time:
        target["time"] = None
    elif validated_time is not None:
        target["time"] = validated_time

    if clear_notes:
        target["notes"] = None
    elif notes is not None:
        target["notes"] = notes

    save_events(store, path=path)
    return target

def get_event(
    prefix: str,
    event_id: bool = False,
    event_date: bool = False,
    event_time: bool = False,
    event_title: bool = False,
    event_notes: bool = False,
    path: Path | None = None
) -> dict:
    store = load_events(path=path)
    events = store.get("events", [])

    target = _resolve_event_id(events, prefix)

    flags = [event_id, event_date, event_time, event_title, event_notes]
    if not any(flags) or all(flags):
        return target

    entry = {}

    if event_id:
        entry["id"] = target["id"]
    if event_date:
        entry["date"] = target["date"]
    if event_time:
        entry["time"] = target["time"]
    if event_title:
        entry["title"] = target["title"]
    if event_notes:
        entry["notes"] = target["notes"]

    return entry
