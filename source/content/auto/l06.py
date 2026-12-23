from dsl import *

HOURS = '''from datetime import datetime, timedelta

def hours(start, end):
    """Shift length in hours from "HH:MM" strings. An end at or before the start is the next morning."""
    s = datetime.strptime(start, "%H:%M")
    e = datetime.strptime(end, "%H:%M")
    if e <= s:
        e += timedelta(days=1)
    return (e - s).total_seconds() / 3600
'''

LESSON = lesson(
    "au06", "auto", 6, "Dates and times", 50,
    """
    Rotas, clinics and timetables are all dates and times. Parse them, do arithmetic on them, and get night shifts right.
    """,
    [
        "Make dates and datetimes, and add or subtract timedeltas",
        "Parse text into dates with strptime and write it out with strftime",
        "Explain why ISO 8601 dates sort correctly as text",
        "Handle a shift that ends after midnight",
        "Read a rota file and turn its codes into real times",
    ],
    [
        H("Dates are not strings"),
        P("""
        `14/12/2026` looks like a date, but to Python it is ten characters. You cannot add a day to it, ask what weekday it is, or count the days to Christmas. The `datetime` module has real types: `date` (a day), `datetime` (a day and a time), and `timedelta` (a length of time).
        """),
        CODE("""
        from datetime import date, datetime, timedelta

        d = date(2026, 12, 31)
        print(d, d + timedelta(days=1))
        print(d.strftime("%A %d/%m/%Y"))
        start = datetime(2026, 12, 31, 20, 0)
        print(start + timedelta(hours=12))
        print((date(2027, 1, 2) - date(2026, 12, 28)).days, "days")
        """),
        NOTE("model", """
        date + timedelta → date. datetime + timedelta → datetime. date − date → timedelta. You cannot add two dates: "Christmas plus New Year" means nothing. A timedelta's `.days` gives whole days and `.total_seconds()` gives everything in seconds.
        """),
        H("Text to date and back"),
        P("""
        `datetime.strptime(text, format)` **parses** text into a datetime (p for parse). `d.strftime(format)` **formats** a date as text (f for format). The format uses codes: `%d` day, `%m` month, `%Y` four-digit year, `%H` hour (24h), `%M` minute, `%A` weekday name, `%a` short weekday, `%b` short month. `date.fromisoformat("2026-12-14")` reads the ISO form directly.
        """),
        CODE("""
        from datetime import datetime, date

        d = datetime.strptime("14/12/2026", "%d/%m/%Y").date()
        print(d, d.strftime("%a %d %b %Y"), d.weekday())
        print(date.fromisoformat("2026-12-14") == d)
        t = datetime.strptime("20:00", "%H:%M")
        print(t.hour, t.minute)
        """),
        NOTE("trap", """
        `%m` is the month and `%M` is minutes. Swap them and the program either fails with a ValueError (no month 45) or, worse, quietly reads the wrong date. When a date can be read both ways, like `03/04/2026`, test with a day above 12.
        """),
        H("Why ISO 8601 sorts"),
        P("""
        ISO 8601 writes dates largest unit first: `2026-12-14`. Text sorts character by character, so ISO dates sort into time order as plain strings, and so do ISO date-times. `14/12/2026` sorts by day first, which mixes the months up. Store and name files in ISO; show people whatever they like (this app shows dd/mm/yyyy).
        """),
        CODE("""
        print(sorted(["2026-12-09", "2026-11-30", "2027-01-01"]))
        print(sorted(["09/12/2026", "30/11/2026", "01/01/2027"]))
        """),
        H("Night shifts: the end is tomorrow"),
        P("""
        A night shift from `20:00` to `08:00` does not last minus twelve hours. When the end time is at or before the start time, the shift finishes the next day: add one day to the end. Build both ends as full datetimes on the real calendar date, and the arithmetic, the month ends and the year end all work by themselves.
        """),
        WALK("w-night", "A night shift over New Year",
             '''from datetime import datetime, timedelta

day = "2026-12-31"
start = datetime.fromisoformat(day + " 20:00")
end = datetime.fromisoformat(day + " 08:00")
if end <= start:
    end += timedelta(days=1)
length = end - start
print(start, "to", end)
print(length.total_seconds() / 3600, "hours")
''',
             {4: "Both ends are built on the shift's own date first.",
              6: "08:00 on the 31st is before 20:00 on the 31st, so this end cannot be right as it is.",
              7: "Adding one day moves the end to 1 January 2027. The month and the year roll over by themselves.",
              8: "end - start is a timedelta: a length, not a date."},
             ask=[(7, "end", "Line 7 is next. What is `end` now, before the fix?")]),
        H("A rota as data"),
        P("""
        Dov's rota is a CSV: a row per person, a column per date, a shift code in each cell. A separate legend (JSON) says what each code means: start and end times, or `null` for days with no work (`OFF`, `PN` for post-night, `AL` for annual leave). Joining the two turns codes into real datetimes.
        """),
        CODE('''import csv
import json

with open("rota/legend.json") as f:
    legend = json.load(f)
with open("rota/december.csv", newline="") as f:
    rows = list(csv.DictReader(f))
dov = rows[0]
for day in list(dov)[1:]:
    code = dov[day]
    times = legend[code]
    print(day, code, "-" if times is None else times["start"] + "-" + times["end"])
''', files="rota"),
        WORKED("k-hours", "Hours worked from a rota",
               "Add up the hours Dov works in this rota, night shifts included.",
               [("Start from a helper that turns a start and end time into hours, handling the night.",
                 HOURS),
                ("Read the legend and Dov's row. Skip codes whose legend entry is null.",
                 HOURS + '\nimport csv\nimport json\n\nwith open("rota/legend.json") as f:\n    legend = json.load(f)\nwith open("rota/december.csv", newline="") as f:\n    dov = list(csv.DictReader(f))[0]\nworked = [dov[d] for d in list(dov)[1:] if legend[dov[d]] is not None]\nprint(worked)'),
                ("Add the hours for every worked code.",
                 HOURS + '\nimport csv\nimport json\n\nwith open("rota/legend.json") as f:\n    legend = json.load(f)\nwith open("rota/december.csv", newline="") as f:\n    dov = list(csv.DictReader(f))[0]\nworked = [dov[d] for d in list(dov)[1:] if legend[dov[d]] is not None]\ntotal = sum(hours(legend[c]["start"], legend[c]["end"]) for c in worked)\nprint(worked, total)')],
               files="rota"),
    ],
    [
        EX("iso", "Day first to ISO",
           """
           Write `to_iso(text)` that turns a `dd/mm/yyyy` date into ISO `yyyy-mm-dd`, using `strptime` and `strftime` (or `.isoformat()`). It must raise a `ValueError` for a date that does not exist.

           `to_iso("05/01/2027")` is `"2027-01-05"`.
           """,
           "from datetime import datetime\n\ndef to_iso(text):\n    pass\n",
           """
           f = ns.get("to_iso")
           check_eq("a January date", lambda: f("05/01/2027"), "2027-01-05", "datetime.strptime(text, '%d/%m/%Y').strftime('%Y-%m-%d')")
           check_eq("a day above 12", lambda: f("31/12/2026"), "2026-12-31")
           def bad():
               try:
                   f("31/02/2027")
               except ValueError:
                   return "ValueError"
               return "no error"
           check_eq("31 February raises ValueError", bad, "ValueError", "strptime checks the date is real; don't catch the error.")
           """,
           "Parse with '%d/%m/%Y' and format with '%Y-%m-%d'.",
           """
           from datetime import datetime

           def to_iso(text):
               return datetime.strptime(text, "%d/%m/%Y").strftime("%Y-%m-%d")
           """),
        EX("hours", "How long is the shift?",
           """
           Write `hours(start, end)` that takes two `"HH:MM"` times and returns the shift length in hours as a float. If the end is at or before the start, the shift ends the next day.

           `hours("20:00", "08:00")` is `12.0`; `hours("14:00", "23:30")` is `9.5`.
           """,
           "from datetime import datetime, timedelta\n\ndef hours(start, end):\n    pass\n",
           """
           f = ns.get("hours")
           check_eq("a day shift", lambda: f("08:00", "20:00"), 12.0)
           check_eq("a half hour", lambda: f("14:00", "23:30"), 9.5)
           check_eq("a night shift", lambda: f("20:00", "08:00"), 12.0, "If end <= start, add timedelta(days=1) to the end.")
           check_eq("a 24-hour shift", lambda: f("08:00", "08:00"), 24.0, "Equal times mean a full day, not zero.")
           """,
           "strptime both with '%H:%M', add a day to the end when e <= s, then (e - s).total_seconds() / 3600.",
           HOURS.replace('    """Shift length in hours from "HH:MM" strings. An end at or before the start is the next morning."""\n', "")),
        EX("ends", "When does it really end?",
           """
           Write `shift_span(day, start, end)` that takes an ISO date and two `"HH:MM"` times and returns a pair of strings: the start and the end as `"yyyy-mm-dd HH:MM"`, with the end on the next day when needed.

           `shift_span("2026-12-31", "20:00", "08:00")` is `("2026-12-31 20:00", "2027-01-01 08:00")`.
           """,
           "from datetime import datetime, timedelta\n\ndef shift_span(day, start, end):\n    pass\n",
           """
           f = ns.get("shift_span")
           check_eq("a day shift", lambda: f("2026-12-28", "08:00", "20:00"), ("2026-12-28 08:00", "2026-12-28 20:00"))
           check_eq("a night over New Year", lambda: f("2026-12-31", "20:00", "08:00"), ("2026-12-31 20:00", "2027-01-01 08:00"), "Build full datetimes on the day, then add a day to the end if it is not after the start.")
           check_eq("a night at the end of February", lambda: f("2027-02-28", "21:00", "07:00"), ("2027-02-28 21:00", "2027-03-01 07:00"))
           """,
           "datetime.strptime(day + ' ' + start, '%Y-%m-%d %H:%M'), the same for the end, fix the end, then strftime both.",
           """
           from datetime import datetime, timedelta

           def shift_span(day, start, end):
               fmt = "%Y-%m-%d %H:%M"
               s = datetime.strptime(day + " " + start, fmt)
               e = datetime.strptime(day + " " + end, fmt)
               if e <= s:
                   e += timedelta(days=1)
               return (s.strftime(fmt), e.strftime(fmt))
           """),
        EX("swap", "Repair the date reader",
           """
           This should print `Thursday 31/12/2026` and stops with a ValueError. Repair the format.
           """,
           """
           from datetime import datetime

           d = datetime.strptime("31/12/2026", "%m/%d/%Y")
           print(d.strftime("%A %d/%m/%Y"))
           """,
           """
           check_eq("prints the day", lambda: out.strip(), "Thursday 31/12/2026", "The text is day first; the format says month first, and there is no month 31.")
           """,
           "The format must match the text: '%d/%m/%Y'.",
           """
           from datetime import datetime

           d = datetime.strptime("31/12/2026", "%d/%m/%Y")
           print(d.strftime("%A %d/%m/%Y"))
           """, kind="fix"),
        EX("rotahours", "Hours in the rota",
           """
           Using the practice rota folder, write `rota_hours(name)` that reads `rota/december.csv` and `rota/legend.json` and returns the total hours `name` works, using the `hours` helper given in the code. Codes whose legend entry is `null` count as no work. Return `None` if the name is not on the rota.

           `rota_hours("Dov")` is `48.0`.
           """,
           HOURS + "\nimport csv\nimport json\n\ndef rota_hours(name):\n    pass\n",
           """
           f = ns.get("rota_hours")
           check_eq("Dov (two days, two nights)", lambda: f("Dov"), 48.0, "Skip codes where legend[code] is None.")
           check_eq("Wren (evenings, a day, leave)", lambda: f("Wren"), 30.0)
           check_eq("Juno", lambda: f("Juno"), 36.0)
           check_eq("not on the rota", lambda: f("Pell"), None)
           """,
           "Find the row whose 'name' matches; for every other column, look up legend[code] and add hours(start, end) when it is not None.",
           HOURS + '''
import csv
import json

def rota_hours(name):
    with open("rota/legend.json") as f:
        legend = json.load(f)
    with open("rota/december.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["name"] != name:
                continue
            total = 0.0
            for day, code in row.items():
                if day == "name" or legend[code] is None:
                    continue
                total += hours(legend[code]["start"], legend[code]["end"])
            return total
    return None
''', files="rota"),
    ],
    [
        PRED("""
        from datetime import date, timedelta
        d = date(2026, 12, 31)
        print(d + timedelta(days=1), (d + timedelta(weeks=1)).month)
        """, "Adding a timedelta rolls over the month and the year: the day after 31/12/2026 is 2027-01-01, printed in ISO.", id="p0"),
        PRED("""
        from datetime import date
        gap = date(2027, 1, 2) - date(2026, 12, 28)
        print(gap.days, type(gap).__name__)
        """, "Subtracting dates gives a timedelta; .days is the whole number of days between them.", {"6 timedelta": "From the 28th to the 2nd is 5 days: count the steps, not the days on the list."}, id="p1"),
        PRED("""
        print(sorted(["09/12/2026", "30/11/2026", "01/01/2027"]))
        print(sorted(["2026-12-09", "2026-11-30", "2027-01-01"]))
        """, "Strings sort by their first character first. Day-first dates sort by day; ISO dates sort by year, then month, then day, which is time order.", id="p2"),
        PRED("""
        from datetime import datetime, timedelta
        start = datetime(2026, 12, 31, 20, 0)
        print(start + timedelta(hours=12))
        """, "Twelve hours after 20:00 on New Year's Eve is 08:00 on 1 January 2027.", id="p3"),
        PRED("""
        from datetime import date
        d = date(2026, 12, 14)
        print(d.weekday(), d.strftime("%a %d %b"))
        """, "weekday() counts Monday as 0. 14/12/2026 is a Monday.", {"1 Mon 14 Dec": "weekday() starts at 0 for Monday."}, id="p4"),
        PRED("""
        from datetime import datetime
        s = datetime.strptime("20:00", "%H:%M")
        e = datetime.strptime("08:00", "%H:%M")
        print((e - s).total_seconds() / 3600)
        """, "Without a date both times are on the same (default) day, so the end comes before the start and the length is negative.", {"12.0": "Nothing told Python the shift ended the next morning: you have to add the day yourself."}, id="p5"),
    ],
    [
        CARD("date + timedelta gives?", "A date. (date − date gives a timedelta.)", "c0"),
        CARD("strptime vs strftime?", "strptime parses text into a datetime; strftime formats a datetime as text.", "c1"),
        CARD("`%m` vs `%M`?", "%m is the month; %M is minutes.", "c2"),
        CARD("Why store dates as `2026-12-14`?", "ISO 8601 is largest unit first, so it sorts correctly as text.", "c3"),
        CARD("A shift 20:00 → 08:00: how to get its length?", "Add one day to the end when end <= start, then subtract.", "c4"),
        CARD("Hours in a timedelta `td`?", "`td.total_seconds() / 3600`", "c5"),
        CARD("What does `d.weekday()` give for a Monday?", "0 (Sunday is 6).", "c6"),
    ],
    cheat=[
        ("from datetime import date, datetime, timedelta", "the three types"),
        ("date(2026, 12, 31) + timedelta(days=1)", "date arithmetic"),
        ("(d2 - d1).days", "days between"),
        ("td.total_seconds() / 3600", "a length in hours"),
        ("datetime.strptime(s, \"%d/%m/%Y\")", "text → datetime"),
        ("d.strftime(\"%Y-%m-%d %H:%M\")", "datetime → text"),
        ("date.fromisoformat(\"2026-12-14\")", "read an ISO date"),
        ("%d %m %Y %H %M %A %a %b", "day month year hour minute weekday short-day short-month"),
        ("if end <= start: end += timedelta(days=1)", "the night shift fix"),
    ],
)
