import calendar
from datetime import date


def render_month(year: int | None = None, month: Optional[int] = None) -> str:
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    return calendar.TextCalendar(firstweekday=5).formatmonth(target_year, target_month).rstrip()
