from dsl import *

CITY = city(
    "au06",
    opener="Wren's tram again. In the Workshop you made it loop. Now it needs a real timetable, and the last tram leaves after midnight, which is where clocks start lying.",
    scene=r"""
    Wren is at the depot gate with a timetable that ends at 23:50 and a queue of night workers who say the last tram never came.

    "The board printer stops at midnight," Wren says. "The late trams are running. The board just refuses to show them."

    NIT reads the board printer. Predict what it prints, then run it:

    ```
    first, last, every = 23 * 60 + 10, 0 * 60 + 30, 20
    t = first
    while t <= last:
        print(f"{t // 60:02d}:{t % 60:02d}")
        t += every
    print("end of board")
    ```

    NIT: "Minutes since midnight were fine in the Workshop, when the trams went to bed at a sensible hour. Here the last tram is at 00:30, which as a number is smaller than 23:10, so the loop never starts. A time without a date cannot know it is tomorrow. Give it a date." """,
    jobs=[
        JOB("story", "board", "Wren's timetable",
            """
            Write `timetable(first, last, every)` that returns the departures as `"HH:MM"` strings, from `first` to `last` inclusive, every `every` minutes. If `last` is at or before `first`, the service runs past midnight.

            `timetable("22:50", "00:30", 20)` is `["22:50", "23:10", "23:30", "23:50", "00:10", "00:30"]`.
            """,
            "from datetime import datetime, timedelta\n\ndef timetable(first, last, every):\n    pass\n",
            """
            f = ns.get("timetable")
            check_eq("a morning", lambda: f("05:40", "06:30", 25), ["05:40", "06:05", "06:30"])
            check_eq("past midnight", lambda: f("22:50", "00:30", 20), ["22:50", "23:10", "23:30", "23:50", "00:10", "00:30"], "Parse both with '%H:%M'; if last <= first, add a day to last; then step with timedelta(minutes=every).")
            check_eq("last is not on the beat", lambda: f("10:00", "10:50", 20), ["10:00", "10:20", "10:40"])
            """,
            "Loop while t <= end, appending t.strftime('%H:%M') and adding timedelta(minutes=every).",
            """
            from datetime import datetime, timedelta

            def timetable(first, last, every):
                t = datetime.strptime(first, "%H:%M")
                end = datetime.strptime(last, "%H:%M")
                if end <= t:
                    end += timedelta(days=1)
                out = []
                while t <= end:
                    out.append(t.strftime("%H:%M"))
                    t += timedelta(minutes=every)
                return out
            """),
        JOB("repair", "latest", "Repair the last service date",
            """
            This should print the latest service date, `05/01/2027`. It prints `31/12/2026`. Repair it so it compares real dates (keep the list and the output as dd/mm/yyyy).
            """,
            """
            from datetime import datetime

            dates = ["28/12/2026", "31/12/2026", "05/01/2027"]
            print(max(dates))
            """,
            """
            check_eq("prints the latest date", lambda: out.strip(), "05/01/2027", "max compares the strings letter by letter, day first. Give it a key that parses each one.")
            """,
            "max(dates, key=lambda s: datetime.strptime(s, '%d/%m/%Y'))",
            """
            from datetime import datetime

            dates = ["28/12/2026", "31/12/2026", "05/01/2027"]
            print(max(dates, key=lambda s: datetime.strptime(s, "%d/%m/%Y")))
            """, kind="fix"),
    ],
    read=[
        READ("r1", "The depot clock",
             """
             from datetime import datetime, timedelta
             t = datetime(2026, 12, 31, 23, 40)
             for i in range(3):
                 t += timedelta(minutes=15)
                 print(t.strftime("%d/%m %H:%M"))
             print(t.year, (t - datetime(2026, 12, 31)).days)
             """,
             "Each pass adds 15 minutes. The second pass crosses midnight into 1 January 2027, so the date changes too. From midnight on the 31st, the last time is 1 day and 25 minutes later, and `.days` counts only the whole day."),
    ],
    parsons=[
        PARSONS("p1", "Minutes to the next tram",
                "Order the lines to print the next departure after 08:07 and how many minutes away it is: `08:20 13 min`. Indentation is set. One decoy picks a tram that has already left.",
                ["from datetime import datetime",
                 "now = datetime(2026, 12, 15, 8, 7)",
                 "for d in [\"08:00\", \"08:20\", \"08:40\"]:",
                 "    t = datetime.strptime(\"2026-12-15 \" + d, \"%Y-%m-%d %H:%M\")",
                 "    if t > now:",
                 "        print(d, int((t - now).total_seconds() // 60), \"min\")",
                 "        break"],
                """
                check("prints the next tram", lambda: out.strip() == "08:20 13 min")
                """,
                distractors=["    if t < now:"]),
    ],
    teach=TEACH(
        "Explain why a night shift from 20:00 to 08:00 gives a wrong length if you only use the times, and how you fix it.",
        "A time on its own has no date, so 08:00 is treated as earlier on the same day as 20:00, and the end minus the start comes out as minus twelve hours. The shift really ends the next morning. The fix is to build full datetimes on the shift's real date and, when the end is at or before the start, add one day to the end with a timedelta. Then subtraction gives twelve hours, and the month and year roll over correctly on the last day of a month or of the year.",
        points=[
            "a time without a date cannot know it is the next day",
            "08:00 minus 20:00 on the same day is negative twelve hours",
            "build datetimes on the shift's real date",
            "if end <= start, add timedelta(days=1) to the end",
            "datetime arithmetic then handles month and year ends",
        ]),
    terms=[
        TERM("ISO 8601", "The international date format, largest unit first: `2026-12-14`, `2026-12-14T20:00`. Sorts correctly as text.", "`date.fromisoformat(\"2026-12-14\")`", "Storing dd/mm/yyyy and sorting it as text.", q="Why do ISO 8601 dates sort correctly as plain text?", id="t0"),
        TERM("timedelta", "A length of time: days, seconds, microseconds (weeks, hours and minutes are converted).", "`timedelta(hours=12)`", "Reading `.seconds` instead of `.total_seconds()`: `.seconds` ignores the days.", q="What is the difference between td.seconds and td.total_seconds()?", id="t1"),
        TERM("strptime", "Parse text into a datetime using a format of % codes. The format must match the text exactly.", "`datetime.strptime(\"14/12/2026\", \"%d/%m/%Y\")`", "Mixing `%m` (month) and `%M` (minutes).", id="t2"),
        TERM("strftime", "Format a date or datetime as text using % codes.", "`d.strftime(\"%A %d/%m/%Y\")`", "", card=False, id="t3"),
        TERM("naive datetime", "A datetime with no time zone attached. Fine for one place's rota; a real calendar needs zones (`zoneinfo`).", "`datetime(2026, 12, 31, 20, 0)`", "Comparing naive times from two different places.", card=False, id="t4"),
    ],
    nit_right=[
        "Correct. The 00:30 tram exists again. The night workers have stopped glaring at the board.",
        "Accepted. You compared dates, not strings that happen to look like dates.",
        "Right. A day added at the right moment. Midnight is just another minute, if you tell Python which day it is.",
    ],
)
