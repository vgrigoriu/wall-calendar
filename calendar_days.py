# print calendar for a year, to be rendered in typst.app

import calendar
import sys
from datetime import date
from pathlib import Path

from calendar_parser import parse_calendar

header = '''#set page(paper: "a4", flipped: true, margin: 11pt, columns: 3)

#show table.cell.where(y: 0): strong

#set table(
  columns: (auto, 1fr, auto),
  align: (right, left, right),
  stroke: (x: none, y: 0.5pt + gray),
)

#let day(dayOfMonth, dayOfWeek, label: "", background: none, isAdobe: false) = (
  table.cell([#dayOfMonth], fill: background),
  table.cell([#dayOfWeek], fill: background),
  table.cell([#if isAdobe [#box(image("Adobe_icon_RGB_red.svg", height: 7pt))#if label != "" [#h(2pt)]]#text([#label], style: "italic", size: 9pt)], fill: background),
)
#let endOfWeek = table.hline(stroke: 3pt + red)
'''

year = int(sys.argv[1])
calendar_file = Path(f'{year}.calendar')
data = parse_calendar(calendar_file.read_text(encoding='utf-8'), source=str(calendar_file))

print(header)

romanian_days = {
    'Monday':    'L',
    'Tuesday':   'M',
    'Wednesday': 'M',
    'Thursday':  'J',
    'Friday':    'V',
    'Saturday':  'S',
    'Sunday':    'D'
}

romanian_months = {
    1:  'Ianuarie',
    2:  'Februarie',
    3:  'Martie',
    4:  'Aprilie',
    5:  'Mai',
    6:  'Iunie',
    7:  'Iulie',
    8:  'August',
    9:  'Septembrie',
    10: 'Octombrie',
    11: 'Noiembrie',
    12: 'Decembrie'
}

for month in range(1, 13):
    month_name = romanian_months[month]
    print("#table(")
    print(f"  table.header[][{month_name}][],")

    days_in_month = calendar.monthrange(year, month)[1]

    for day in range(1, days_in_month + 1):
        current_date = date(year, month, day)
        day_of_week = current_date.strftime("%A")
        romanian_initial = romanian_days[day_of_week]

        adobe = data.adobe_days.get(month, {}).get(day)
        holiday = data.holidays.get(month, {}).get(day)
        note = data.notes.get(month, {}).get(day)
        is_vacation = day in data.vacation_days.get(month, [])
        is_weekend = day_of_week in ['Saturday', 'Sunday']

        label = ' / '.join(filter(None, (adobe, holiday, note)))

        if is_weekend or holiday:
            background = 'rgb("ffdddd")'
        elif is_vacation:
            background = 'rgb("ddffdd")'
        else:
            background = None

        label_argument = f',label: "{label}"' if label else ''
        background_argument = f',background: {background}' if background else ''
        adobe_argument = ',isAdobe: true' if adobe is not None else ''
        print(f'  ..day({day:>2},"{romanian_initial}"{label_argument}{background_argument}{adobe_argument}),')

        if day_of_week == 'Sunday':
            print("  endOfWeek,")

    print(")")

    if month < 12:
        print()
        print("#colbreak()")
        print()
