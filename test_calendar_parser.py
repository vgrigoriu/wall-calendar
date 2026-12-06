import unittest
from textwrap import dedent

from calendar_parser import CalendarData, parse_calendar


class CalendarParserTest(unittest.TestCase):
    def test_calendar(self):
        text = dedent("""\
            [holidays]
            January 1: Anul nou
            April 30: Vinerea mare

            [adobe]
            August 16: Sf. Maria
            # Notes are optional here
            August 17
            August 19: GWD

            [notes]
            January 16: Dan & Phil
            April 3: Wicked
            # A label can contain a colon
            June 24: EN: mate
            # February 29 is valid without a specific year
            February 29: Note

            [vacation]
            # Lists, inclusive ranges, and mixtures of both
            January: 4, 5, 8
            February: 22-26, 28-29
            April: 26-29
            May: 4
            June: 23-25, 27

            # Repeated sections add to existing entries
            [vacation]
            January: 9

            [notes]
            January 17: Another note
        """)

        self.assertEqual(parse_calendar(text), CalendarData(
            holidays={1: {1: 'Anul nou'}, 4: {30: 'Vinerea mare'}},
            adobe_days={8: {16: 'Sf. Maria', 17: '', 19: 'GWD'}},
            notes={
                1: {16: 'Dan & Phil', 17: 'Another note'},
                2: {29: 'Note'},
                4: {3: 'Wicked'},
                6: {24: 'EN: mate'},
            },
            vacation_days={
                1: [4, 5, 8, 9],
                2: [22, 23, 24, 25, 26, 28, 29],
                4: [26, 27, 28, 29],
                5: [4],
                6: [23, 24, 25, 27],
            },
        ))

    def test_invalid_entries_are_rejected(self):
        for content, message in (
            ("""
                [notes]
                january 16: Note
            """, 'calendar:2: unknown month: january'),
            ("""
                [notes]
                January 16
            """, 'calendar:2: missing colon'),
            ("""
                [adobe]
                August 18:
            """, 'calendar:2: missing label after colon'),
            ("""
                [notes]
                January 16:
            """, 'calendar:2: missing label after colon'),
            ("""
                [notes]
                April 31: Note
            """, 'calendar:2: invalid day of month'),
            ("""
                [vacation]
                February: 28-30
            """, 'calendar:2: invalid day of month'),
            ("""
                [vacation]
                April: 29-26
            """, 'calendar:2: range starts after it ends'),
            ("""
                [unknown]
            """, 'calendar:1: unknown section: unknown'),
            ("""
                January 1: Note
            """, 'calendar:1: entry outside a section'),
            ("""
                [notes]
                January 1: Note
                [vacation]
                February: 30
            """, 'calendar:4: invalid day of month'),
        ):
            with self.subTest(content=content), self.assertRaises(ValueError) as error:
                parse_calendar(dedent(content).strip(), source='calendar')
            self.assertTrue(str(error.exception).endswith(message), str(error.exception))

if __name__ == '__main__':
    unittest.main()
