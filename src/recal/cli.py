import argparse
from recal.core import render_month, render_year


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recal",
        description="recal - display a calendar and manage events in the terminal",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    cal_parser = subparsers.add_parser(
        "cal",
        help="display a cal-like calendar",
    )
    cal_parser.add_argument("-m", "--month", type=int, help="month (1-12)")
    cal_parser.add_argument("-y", "--year", type=int, help="year (e.g. 2026)")
    cal_parser.add_argument("-H", "--no-highlight", dest="highlight", action="store_false", default=True, help="Turns off highlighting of today")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.year is not None and args.month is None:
        output = render_year(args.year)
    else:
        output = render_month(year=args.year, month=args.month, highlight=args.highlight)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
