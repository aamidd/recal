import calendar
from datetime import date


def render_month(year: int | None = None, month: Optional[int] = None) -> str:
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    cal = calendar.TextCalendar(firstweekday=6).formatmonth(target_year, target_month).rstrip()

    if target_year == today.year and target_month == today.month:
        day_str = str(today.day)

        highlighted = f"\033[7m{day_str}\033[27m"
        lines = []
        for index, line in enumerate(cal.splitlines()):
            if index >= 2:
                import re
                line = re.sub(rf"(?<!\d){day_str}(?!\d)", highlighted, line)
            lines.append(line)
        cal = "\n".join(lines)

    return cal
