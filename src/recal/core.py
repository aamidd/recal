from datetime import date
import calendar
import re


def _highlight_day(text: str, day: int) -> str:
        day_str = str(day)
        highlighted = f"\033[7m{day_str}\033[27m"
        lines = []
        for index, line in enumerate(text.splitlines()):
            if index >= 2:
                line = re.sub(rf"(?<!\d){day_str}(?!\d)", highlighted, line)
            lines.append(line)
        return "\n".join(lines)

def render_month(year: int | None = None, month: int | None = None, highlight: bool = True) -> str:
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    text = calendar.TextCalendar(firstweekday=5).formatmonth(target_year, target_month).rstrip()

    if highlight and target_year == today.year and target_month == today.month:
        text = _highlight_day(text, today.day)
    return text

def render_year(year: int) -> str:
    cal = calendar.TextCalendar(firstweekday=5)
    return cal.formatyear(year).rstrip()
