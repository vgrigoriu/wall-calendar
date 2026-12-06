# print calendar for a year, to be rendered in typst.app

import calendar
import sys
from datetime import date

header = '''#set page(paper: "a4", flipped: true, margin: 11pt, columns: 3)

#show table.cell.where(y: 0): strong

#set table(
  columns: (auto, 1fr, auto),
  align: (right, left, right),
  stroke: (x: none, y: 0.5pt + gray),
)

#let day(dayOfMonth, dayOfWeek, label, background, isAdobe) = (
  table.cell([#dayOfMonth], fill: background),
  table.cell([#dayOfWeek], fill: background),
  table.cell([#text([#label], style: "italic", size: 9pt)#if isAdobe [#h(2pt)#box(image("Adobe_icon_RGB_red.svg", height: 7pt))]], fill: background),
)
#let endOfWeek = table.hline(stroke: 3pt + red)
'''

print(header)

year = int(sys.argv[1])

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

holidays = {
    2026: {
        1: {
            1: "Anul nou",
            2: "Anul nou",
            6: "Boboteaza",
            7: "Sf. Ioan Botezătorul",
            24: "Unirea Principatelor",
        },
        4: {
            10: "Vinerea mare",
            12: "Paște",
            13: "Paște",
        },
        5: {
            1: "Ziua muncii",
            31: "Rusalii"
        },
        6: {
            1: "Ziua copilului",
        },
        8: {
            15: "Sf. Maria",
        },
        11: {
            30: "Sf. Andrei",
        },
        12: {
            1: "Ziua națională",
            25: "Crăciun",
        },
    },
    2027: {
        1: {
            1: "Anul nou",
            2: "Anul nou",
            6: "Boboteaza",
            7: "Sf. Ioan Botezătorul",
            24: "Unirea Principatelor",
        },
        4: {
            30: "Vinerea mare",
        },
        5: {
            1: "Ziua muncii",
            2: "Paște",
            3: "Paște"
        },
        6: {
            1: "Ziua copilului",
            20: "Rusalii",
            21: "Rusalii",
        },
        8: {
            15: "Sf. Maria",
        },
        11: {
            30: "Sf. Andrei",
        },
        12: {
            1: "Ziua națională",
            25: "Crăciun",
            26: "Crăciun",
        },
    }
}

vacation_days = {
    2026: {
        2: [16, 17, 18, 19, 20],
        4: [6, 7, 8, 9, 14],
    },
    2027: {
        1: [4, 5, 8],
        2: [22, 23, 24, 25, 26],
        4: [26, 27, 28, 29],
        5: [4],
    }
}

adobe_days = {
    2026: {
        1: {
            23: "Unirea Principatelor",
        },
        3: {
            20: "GWD",
        },
        6: {
            2: "Rusalii",
            29: "GWD",
        },
        8: {
            14: "Sf. Maria",
            21: "GWD",
        },
        10: {
            30: "GWD",
        },
        12: {
            28: "Crăciun",
            29: "Winter break",
            30: "Winter break",
            31: "Winter break",
        },
    },
    2027: {
        8: {
            16: "Sf. Maria",
        }
    }
}

notes = {
    2026: {
        6: {
            12: "ultima zi de școală",
            22: "EN: română",
            24: "EN: mate",
        },
        7: {
            1: "EN: rezultate",
            8: "MCR",
            22: "Repartizare"
        },
        9: {
            7: "prima zi de școală",
        },
    },
    2027: {
        1: {
            16: "Dan & Phil",
        },
        4: {
            3: "Wicked",
        },
        5: {
            21: "Fall Out Boy"
        },
        6: {
            18: "Ultima zi de școală",
            25: "JitP",
            26: "JitP",
            27: "JitP",
        },
        9: {
            6: "Prima zi de școală",
        }
    }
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

        adobe = adobe_days.get(year, {}).get(month, {}).get(day)
        holiday = holidays.get(year, {}).get(month, {}).get(day)
        note = notes.get(year, {}).get(month, {}).get(day)
        is_vacation = day in vacation_days.get(year, {}).get(month, [])
        is_weekend = day_of_week in ['Saturday', 'Sunday']

        label = ' / '.join(filter(None, (adobe, holiday, note)))

        if is_weekend or holiday:
            background = 'rgb("ffdddd")'
        elif is_vacation:
            background = 'rgb("ddffdd")'
        else:
            background = 'none'

        typst_is_adobe = str(bool(adobe)).lower()
        print(f'  ..day({day:>2},"{romanian_initial}","{label}",{background},{typst_is_adobe}),')

        if day_of_week == 'Sunday':
            print("  endOfWeek,")

    print(")")

    if month < 12:
        print()
        print("#colbreak()")
        print()
