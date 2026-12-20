import argparse
from recal.core import render_month, render_year, add_event, remove_events, list_events, edit_event, get_event
from recal.logs import add_log, list_logs, remove_logs
from datetime import date, datetime
import sys
import shutil
import textwrap
from itertools import groupby
import subprocess
import os


def emit_output(text: str, pager: bool = True) -> None:
    if not sys.stdout.isatty() or not pager:
        print(text)
        return

    pager_cmd = os.environ.get("PAGER") or shutil.which("less") or shutil.which("more")
    if not pager_cmd:
        print(text)
        return

    args = pager_cmd.split()
    if os.path.basename(args[0]) == "less" and "-R" not in args[1:] and "-r" not in args[1:]:
        args.append("-R")

    try:
        proc = subprocess.run(
            args,
            input=text,
            text=True,
            check=False
        )
        if proc.returncode != 0:
            print(text)
    except OSError:
        print(text)

def format_events_oneline(events: list[dict]) -> str:
    sorted_events = sorted(
        events,
        key=lambda event: (-int((event.get("date") or "0000-00-00").replace("-", "")) or "", event.get("time") or "", (event.get("title") or "").lower()),
    )
    lines = []

    for event in sorted_events:
        line = ""
        if "id" in event:
            line += event["id"] + "  "
        if "date" in event:
            line += event["date"] + "  "
        if "time" in event:
            line += (event["time"] or "--:--") + "  "
        if "title" in event:
            line += event["title"]
        if "notes" in event:
            if event.get("notes"):
                if line:
                    line += f" - {event['notes']}"
                else:
                    line = event["notes"]

        lines.append(line)

    return "\n".join(lines)

def format_events_tree(events: list[dict]) -> str:
    sorted_events = sorted(
        events,
        key=lambda event: (-int(event["date"].replace("-", "")), event.get("time") or "", event["title"].lower()),
    )

    blocks = []
    today_str = date.today().isoformat()
    for day, group in groupby(sorted_events, key=lambda event: event["date"]):
        day_events = list(group)
        weekday = date.fromisoformat(day).strftime("%a")
        if today_str == day:
            lines = [f"> {day} ({weekday})"]
        else:
            lines = [f"{day} ({weekday})"]

        for idx, event in enumerate(day_events):
            is_last = idx == len(day_events) - 1
            connector = "└─" if is_last else "├─"

            time_part = f"{event['time']}  " if event.get("time") else "  -    "
            note_part = f" - {event['notes']}" if event.get("notes") else ""
            id_part = f"[{event['id']}]─ "
            lines.append(f"{connector}{id_part}{time_part}{event['title']}{note_part}")

        blocks.append("\n".join(lines))

    return "\n\n".join(blocks)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recal",
        description="recal - display a calendar and manage events in the terminal",
    )

    subparsers = parser.add_subparsers(dest="command", required=False)

    common_parser = argparse.ArgumentParser(add_help=False)
    common_parser.add_argument("-P", "--no-pager", dest="pager", action="store_false", help="disable pager")

    # cal
    cal_parser = subparsers.add_parser(
        "cal",
        help="display a cal-like calendar",
    )
    cal_parser.add_argument("-m", "--month", type=int, help="month (1-12)")
    cal_parser.add_argument("-y", "--year", type=int, nargs="?", const=True, default=None, help="year (e.g. 2026)")
    cal_parser.add_argument(
        "-H",
        "--no-highlight",
        dest="highlight",
        action="store_false",
        default=True,
        help="Turns off highlighting of today",
    )

    # add
    add_parser = subparsers.add_parser("add", help="add an event to the agenda")
    add_parser.add_argument("title", nargs="*", help="event title")
    add_parser.add_argument(
        "-d", "--date", help="date in YYYY-MM-DD format (default: today)"
    )
    add_parser.add_argument("-t", "--time", help="time in HH:MM format (optional)")
    add_parser.add_argument("-n", "--notes", nargs="*", help="optional notes")

    # rm
    rm_parser = subparsers.add_parser("rm", help="remove an event from the agenda")
    rm_parser.add_argument("id", nargs="*", help="event ID(s) to remove")
    rm_parser.add_argument("-a", "--all", action="store_true", help="remove all events from the agenda")

    # ls
    ls_parser = subparsers.add_parser("ls", aliases=["list"], parents=[common_parser], help="list the events in the agenda")
    ls_parser.add_argument("--oneline", action="store_true", help="list the events in one line format")

    # edit
    edit_parser = subparsers.add_parser("edit", help="edit an existing event")
    edit_parser.add_argument("id", help="event ID or unique prefix")
    edit_parser.add_argument("-T", "--title", nargs="*", help="new event title")
    edit_parser.add_argument("-d", "--date", help="new event date (YYYY-MM-DD)")
    edit_parser.add_argument("-t", "--time", help="new event time (HH:MM)")
    edit_parser.add_argument("-n", "--notes", nargs="*", help="new notes")
    edit_parser.add_argument("--clear-time", action="store_true", help="remove the scheduled time")
    edit_parser.add_argument("--clear-notes", action="store_true", help="remove event notes")

    # log
    log_parser = subparsers.add_parser("log", help="add log")
    log_parser.add_argument("log_text", nargs="*", help="the log text")

    # logs
    logs_parser = subparsers.add_parser("logs", parents=[common_parser], help="list the logs")
    logs_parser.add_argument("-s", dest="include_seconds", action="store_true", default=False, help="Shows the seconds in the timestamps")

    # rmlog
    rmlog_parser = subparsers.add_parser("rmlog", help="remove logs from the recorded logs")
    rmlog_parser.add_argument("id", nargs="*", help="log ID(s) to remove")

    # get
    get_parser = subparsers.add_parser("get", aliases=["show"], help="get an event entry from event ID")
    get_parser.add_argument("id", help="event ID to get")
    get_parser.add_argument("-i", "--id", dest="show_id", action="store_true", help="show the event ID")
    get_parser.add_argument("-d", "--date", action="store_true", help="show the event date")
    get_parser.add_argument("-t", "--time", action="store_true", help="show the event time")
    get_parser.add_argument("-T", "--title", action="store_true", help="show the event title")
    get_parser.add_argument("-n", "--notes", action="store_true", help="show the event notes")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    command = args.command

    if not command:
        print(render_month())

    if command == "cal":
        if args.year is True:
            output = render_year(date.today().year)
        elif args.year is not None and args.month is None:
            output = render_year(args.year)
        else:
            output = render_month(
                year=args.year, month=args.month, highlight=args.highlight
            )
        print(output)
    elif command == "add":
        try:
            title = " ".join(args.title)
            notes = None
            if args.notes:
                notes = " ".join(args.notes)
            event = add_event(
                title=title,
                date_str=args.date,
                time_str=args.time,
                notes=notes,
            )
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Added [{event['id']}] {event['date']} {event['title']}")
    elif command == "rm":
        try:
            removed_events = remove_events(event_ids=args.id, all_events=args.all)
        except (KeyError, ValueError) as exc:
            parser.error(str(exc))

        for event in removed_events:
            print(f"Removed [{event['id']}] {event['title']}")
    elif command in ("ls", "list"):
        events = list_events()
        if not events:
            print("No events scheduled.")
            return 0
        if not args.oneline:
            emit_output(format_events_tree(events), pager=args.pager)
        else:
            emit_output(format_events_oneline(events), pager=args.pager)
    elif command == "edit":
        try:
            title = None
            if args.title:
                title = " ".join(args.title)
            notes = None
            if args.notes:
                notes = " ".join(args.notes)
            event = edit_event(
                event_id=args.id,
                title=title,
                event_date=args.date,
                event_time=args.time,
                notes=notes,
                clear_time=args.clear_time,
                clear_notes=args.clear_notes
            )
        except (KeyError, ValueError)  as exc:
            parser.error(str(exc))

        print(f"Updated [{event['id']}] {event['title']}")
    elif command == "log":
        if args.log_text:
            raw_text = " ".join(args.log_text)
        elif not sys.stdin.isatty():
            raw_text = sys.stdin.read()
        else:
            try:
                raw_text = sys.stdin.read()
            except KeyboardInterrupt:
                return 130

        try:
            entry = add_log(log=raw_text)
        except ValueError as exc:
            parser.error(str(exc))

        print(f"Added log {entry["id"]}")
    elif command == "logs":
        logs = list_logs()
        if not logs:
            print("No logs recoreded.")
            return 0
        cols = shutil.get_terminal_size().columns
        indent = "... "

        lines = []
        for entry in logs[::-1]:
            log_entry = []
            if args.include_seconds:
                ts = datetime.fromtimestamp(int(entry["time"])).strftime("%Y-%m-%d at %H:%M:%S")
            else:
                ts = datetime.fromtimestamp(int(entry["time"])).strftime("%Y-%m-%d at %H:%M")
            log_entry.append(f"[{entry["id"]}] {ts}")
            for line in entry["log"].splitlines():
                log_entry.append(
                    textwrap.fill(
                        line,
                        width=cols,
                        initial_indent=indent,
                        subsequent_indent=indent
                    )
                )

            lines.append("\n".join(log_entry))

        emit_output("\n\n".join(lines), pager=args.pager)
    elif command == "rmlog":
        try:
            removed_logs = remove_logs(log_ids=args.id)
        except (KeyError, ValueError) as exc:
            parser.error(str(exc))

        for log in removed_logs:
            print(f"Removed [{log['id']}]")
    elif command in ("get", "show"):
        try:
            event = get_event(
                args.id,
                event_id=args.show_id,
                event_date=args.date,
                event_time=args.time,
                event_title=args.title,
                event_notes=args.notes
            )
        except (KeyError, ValueError) as exc:
            parser.error(str(exc))
        print(format_events_oneline([event]))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
