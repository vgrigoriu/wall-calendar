import calendar
from dataclasses import dataclass

__all__ = ['CalendarData', 'parse_calendar']

@dataclass(frozen=True)
class CalendarData:
    # month -> day -> holiday name
    holidays: dict[int, dict[int, str]]
    # month -> day -> note (optional)
    adobe_days: dict[int, dict[int, str]]
    # month -> day -> note
    notes: dict[int, dict[int, str]]
    vacation_days: dict[int, list[int]]


def parse_calendar(text: str, *, source: str = '<string>') -> CalendarData:
    """Parse calendar text.

    Example sections:

        [holidays]
        January 1: Anul nou
        [adobe]
        August 16: Sf. Maria
        June 19
        [notes]
        June 24: EN: mate
        June 25-27: JitP
        [vacation]
        February: 22-26
        April: 6, 7, 9-10
    """
    sections = {'holidays': [], 'adobe': [], 'notes': [], 'vacation': []}
    section = None

    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue

        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
            if section not in sections:
                raise ValueError(f'{source}:{line_number}: unknown section: {section}')
            continue

        if section is None:
            raise ValueError(f'{source}:{line_number}: entry outside a section')
        sections[section].append((line_number, line))

    try:
        return CalendarData(
            holidays=_parse_day_entries(sections['holidays']),
            adobe_days=_parse_day_entries(sections['adobe'], label_optional=True),
            notes=_parse_day_entries(sections['notes'], allow_ranges=True),
            vacation_days=_parse_vacation(sections['vacation']),
        )
    except ValueError as error:
        raise ValueError(f'{source}:{error}') from error


_MONTHS = {
    name: number
    for number, name in enumerate(
        (
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December',
        ),
        1,
    )
}


def _parse_vacation(lines: list[tuple[int, str]]) -> dict[int, list[int]]:
    vacation_days = {}
    try:
        for line_number, line in lines:
            key, separator, value = line.partition(':')
            if not separator:
                raise ValueError('missing colon')
            month = _MONTHS[key.strip()]
            days = vacation_days.setdefault(month, [])
            for item in value.split(','):
                days.extend(_parse_day_range(item.strip(), month))
    except KeyError as error:
        raise ValueError(f'{line_number}: unknown month: {error.args[0]}') from error
    except ValueError as error:
        raise ValueError(f'{line_number}: {error}') from error
    return vacation_days


def _parse_day_entries(
    lines: list[tuple[int, str]], *, label_optional: bool = False,
    allow_ranges: bool = False,
) -> dict[int, dict[int, str]]:
    days = {}
    try:
        for line_number, line in lines:
            key, separator, value = line.partition(':')
            if not separator and not label_optional:
                raise ValueError('missing colon')
            if separator and not value.strip():
                raise ValueError('missing label after colon')
            month_name, day_text = key.split()
            month = _MONTHS[month_name]
            day_range = _parse_day_range(day_text, month, allow_ranges=allow_ranges)
            month_days = days.setdefault(month, {})
            for day in day_range:
                month_days[day] = ' / '.join(
                    filter(None, (month_days.get(day), value.strip()))
                )
    except KeyError as error:
        raise ValueError(f'{line_number}: unknown month: {error.args[0]}') from error
    except ValueError as error:
        raise ValueError(f'{line_number}: {error}') from error
    return days


def _parse_day_range(
    text: str, month: int, *, allow_ranges: bool = True
) -> range:
    start, separator, end = text.partition('-') if allow_ranges else (text, '', '')
    first = int(start)
    last = int(end) if separator else first
    if first > last:
        raise ValueError('range starts after it ends')
    if first < 1 or last > _max_day(month):
        raise ValueError('invalid day of month')
    return range(first, last + 1)


def _max_day(month: int) -> int:
    """Return the largest possible day in a month, allowing February 29."""
    return calendar.monthrange(2000, month)[1]
