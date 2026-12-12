import argparse
from recal.core import render_month, render_year, add_event, remove_event, list_events
from datetime import date


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recal",
        description="recal - display a calendar and manage events in the terminal",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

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
    add_parser.add_argument("title", help="event title")
    add_parser.add_argument(
        "-d", "--date", help="date in YYYY-MM-DD format (default: today)"
    )
    add_parser.add_argument("-t", "--time", help="time in HH:MM format (optional)")
    add_parser.add_argument("-n", "--notes", help="optional notes")

    # rm
    rm_parser = subparsers.add_parser("rm", help="remove an event from the agenda")
    rm_parser.add_argument("id", help="event ID to remove")

    # ls
    ls_parser = subparsers.add_parser("ls", help="list the events in the agenda")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "cal":
        if args.year is True:
            output = render_year(date.today().year)
        elif args.year is not None and args.month is None:
            output = render_year(args.year)
        else:
            output = render_month(
                year=args.year, month=args.month, highlight=args.highlight
            )
        print(output)
    elif args.command == "add":
        try:
            event = add_event(
                title=args.title,
                date_str=args.date,
                time_str=args.time,
                notes=args.notes,
            )
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Added [{event['id']}] {event['date']} {event['title']}")
    elif args.command == "rm":
        try:
            event = remove_event(event_id=args.id)
        except ValueError as exc:
            parser.error(str(exc))
        except KeyError as exc:
            parser.error(str(exc))

        print(f"Removed [{event['id']}] {event['title']}")
    elif args.command == "ls":
        events = list_events()
        if not events:
            print("No events scheduled.")
            return 0
        for event in events:
            time_col = event.get("time") or "--:--"
            line = f"{event['date']}  [{event['id']}]  {time_col}  {event['title']}"
            if event.get("notes"):
                line += f" - {event['notes']}"

            print(line)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
