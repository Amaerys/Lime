from dsl import *

LOOM_SOL = '''import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

def loom(name):
    with open("rota/legend.json") as f:
        legend = json.load(f)
    with open("rota/december.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["name"] == name]
    if not rows:
        raise ValueError(f"{name} is not on the rota")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Calx//Rota Loom//EN"]
    count = 0
    for day, code in rows[0].items():
        if day == "name" or legend[code] is None:
            continue
        shift = legend[code]
        start = datetime.strptime(day + " " + shift["start"], "%Y-%m-%d %H:%M")
        end = datetime.strptime(day + " " + shift["end"], "%Y-%m-%d %H:%M")
        if end <= start:
            end += timedelta(days=1)
        lines += ["BEGIN:VEVENT",
                  f"UID:{day}-{code}-{name.lower()}@calx",
                  "DTSTAMP:20261215T060000Z",
                  "DTSTART:" + start.strftime("%Y%m%dT%H%M%S"),
                  "DTEND:" + end.strftime("%Y%m%dT%H%M%S"),
                  f"SUMMARY:{shift['label']} ({code})",
                  "END:VEVENT"]
        count += 1
    lines.append("END:VCALENDAR")
    Path("calendar").mkdir(exist_ok=True)
    Path("calendar", name.lower() + ".ics").write_text("".join(l + "\\r\\n" for l in lines))
    return count
'''

DOV_ICS = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Calx//Rota Loom//EN\r\n"
    "BEGIN:VEVENT\r\nUID:2026-12-28-D1-dov@calx\r\nDTSTAMP:20261215T060000Z\r\nDTSTART:20261228T080000\r\nDTEND:20261228T200000\r\nSUMMARY:Day (D1)\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:2026-12-29-D1-dov@calx\r\nDTSTAMP:20261215T060000Z\r\nDTSTART:20261229T080000\r\nDTEND:20261229T200000\r\nSUMMARY:Day (D1)\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:2026-12-31-N-dov@calx\r\nDTSTAMP:20261215T060000Z\r\nDTSTART:20261231T200000\r\nDTEND:20270101T080000\r\nSUMMARY:Night (N)\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:2027-01-01-N-dov@calx\r\nDTSTAMP:20261215T060000Z\r\nDTSTART:20270101T200000\r\nDTEND:20270102T080000\r\nSUMMARY:Night (N)\r\nEND:VEVENT\r\n"
    "END:VCALENDAR\r\n"
)

DISTRICT = district(
    "auto",
    opener=[
        """
        The tram from the Workshop Quarter runs again, thanks to you, and it carries you east to where the city gets louder. **The Conveyor Works** is a hall the size of a cathedral: belts, chutes, sorting arms, a weighbridge, a stamp press, and in the middle a great frame of threads and shuttles that nobody has touched in years.
        """,
        """
        Foreman Dov meets you at the intake with a clipboard. "The Founders built the Works to do the boring part," he says. "Sort the parcels, read the labels, print the certificates, weave the rota. Since the clock stopped, we do it all by hand. Badly. With a lot of tea."

        Every machine here works on **files**: folders of parcels, labels, tables, notes. That is what this district teaches: programs that read, sort, clean and write files, so a person does not have to.
        """,
        """
        "A rule before you touch anything," NIT says. "Every job here runs in a **practice folder**: realistic files built into Lime, on a pretend disk. Nothing you write can reach your own computer, so break things freely. When you write scripts for real, the habits from lesson 8 are what keep your own files safe."
        """,
        """
        Dov leads you to the great frame. A brass plate names it **The Rota Loom**: it once wove the monthly rota into a calendar for every worker. Its last log is pinned beside it. Predict what it prints, then run it.

        ```
        log = ["rota read: 3 workers", "legend read: 7 codes",
               "calendar written: 0 events", "waiting for MERIDIAN"]
        woven = [x for x in log if x.startswith("calendar")]
        print(woven[0].split(": ")[1], "events woven")
        print(log[-1])
        ```

        The Loom read the rota and the codes, then wove nothing at all, and the last line is the same one you saw in the Workshop. NIT's pigeonholes rattle. "Eight lessons," it says, "and you will rebuild it yourself."
        """,
    ],
    ending=[
        """
        The Rota Loom's shuttles move. Thread by thread it weaves Dov's December into a calendar file: two days, two nights over New Year, the post-night day left blank. Wren's evenings follow, then Juno's. Workers queue at the window with their phones out, and the calendars open on every one of them.
        """,
        """
        "I have not known my shifts this far ahead in eleven years," Dov says, and for once his tea is still warm.

        NIT slides the Loom's new log from its slot. Every line is fine, except the last, which is longer than it used to be:

        `loom idle. waiting for MERIDIAN: no answer from BELL TOWER (3 tries)`
        """,
        """
        "So MERIDIAN is not broken," NIT says slowly. "It asked a question, and it is still waiting for the answer. The Bell Tower stands in **Signal Bazaar**, where things happen when something happens. Or rather, they used to."

        Count the Loom's attempts, as your night scripts do. Predict, then run.

        ```
        import re
        log = ["06:00 ask BELL TOWER: tick?", "06:00 retry 1", "06:00 retry 2",
               "06:00 gave up: no answer from BELL TOWER"]
        tries = 1 + len([x for x in log if re.search(r"retry \\d", x)])
        print(tries, "tries, all at", sorted(set(x[:5] for x in log)))
        ```

        Three tries, all at the same minute: 06:00, the moment every clock in Calx stopped. Somewhere in the Bazaar, a bell never rang.
        """,
    ],
    archive=[
        ARCHIVE("pathlib", "2014", "Paths as objects",
                "Python first handled file paths as plain strings, with helper functions in `os.path`. PEP 428, written by Antoine Pitrou in 2012, proposed treating a path as an object with parts, a parent, a suffix and the `/` operator. It became the `pathlib` module in Python 3.4, released in March 2014.",
                "PEP 428, \"The pathlib module: object-oriented filesystem paths\"; Python 3.4 release notes", "au01"),
        ARCHIVE("pipes", "1973", "Unix pipes: small tools in a row",
                "Doug McIlroy had argued since the 1960s that programs should connect like garden hoses, the output of one becoming the input of the next. Ken Thompson added pipes to Unix in 1973 (Version 3), and the `|` became the way to build a job from small tools that each do one thing, like a chain of sorting rules.",
                "M. D. McIlroy, \"A Research Unix Reader\" (1987); Dennis M. Ritchie, \"The Evolution of the Unix Time-sharing System\" (1984)", "au02"),
        ARCHIVE("regex", "1951", "Regular expressions, from neurons to grep",
                "The mathematician Stephen Kleene described \"regular events\" in a 1951 RAND report on models of nerve nets, published in 1956, with the notation that became the star `*`. In 1968 Ken Thompson published an algorithm that compiled regular expressions into fast matchers and built it into the QED editor; it went on into `ed` and then `grep` in early Unix.",
                "S. C. Kleene, \"Representation of Events in Nerve Nets and Finite Automata\" (1951/1956); K. Thompson, \"Regular Expression Search Algorithm\", Communications of the ACM (1968)", "au03"),
        ARCHIVE("pep292", "2004", "Simpler string substitutions",
                "Python's `%` formatting was powerful and easy to get wrong for text written by non-programmers. PEP 292 (Barry Warsaw, 2002) proposed `string.Template` with plain `$name` gaps, aimed at things like translated messages and form letters. It shipped in Python 2.4 in 2004.",
                "PEP 292, \"Simpler String Substitutions\"", "au04"),
        ARCHIVE("csv", "2005", "CSV gets a rulebook",
                "Comma-separated values were in use by the early 1970s, and for decades every program had its own idea of quotes and line breaks. RFC 4180, published in October 2005, finally wrote down the common format: CRLF line endings, an optional header, and double quotes around fields that contain commas, quotes or line breaks.",
                "Y. Shafranovich, RFC 4180, \"Common Format and MIME Type for Comma-Separated Values (CSV) Files\" (2005)", "au05"),
        ARCHIVE("json", "2006", "JSON: a format discovered",
                "Douglas Crockford popularised JSON in the early 2000s, saying he had discovered rather than invented it: it is the notation JavaScript already used for objects and arrays. It was described in RFC 4627 in July 2006 and standardised as ECMA-404 in 2013. Its small set of types is why Python's tuples come back as lists and dict keys as strings.",
                "D. Crockford, RFC 4627 (2006); ECMA-404, \"The JSON Data Interchange Syntax\" (2013)", "au05"),
        ARCHIVE("iso8601", "1988", "ISO 8601: biggest unit first",
                "Countries wrote dates in different orders, so 03/04 meant March or April depending on who wrote it. ISO 8601, first published in 1988, set one order: year, month, day, then hours, minutes, seconds. Because the biggest unit comes first, dates in this form sort correctly as plain text.",
                "International Organization for Standardization, ISO 8601 (first edition 1988)", "au06"),
        ARCHIVE("icalendar", "1998", "iCalendar: one format for every calendar",
                "RFC 2445, published in November 1998, defined iCalendar: plain text with BEGIN and END blocks, one VEVENT per event, and times in a compact ISO 8601 form like 20261231T200000. It was revised as RFC 5545 in 2009 and is still how calendar apps exchange events, including the .ics files the Rota Loom weaves.",
                "F. Dawson and D. Stenerson, RFC 2445 (1998); B. Desruisseaux, RFC 5545 (2009)", "au06"),
        ARCHIVE("leitner", "1972", "The Leitner box",
                "In 1972 the German science journalist Sebastian Leitner published \"So lernt man lernen\" (\"How to learn to learn\"), describing a box of flashcards in compartments: a card you know moves to a compartment reviewed less often; a card you miss goes back to the first. It is the paper ancestor of the spaced-repetition schedules in apps like Yuzu and Anki.",
                "S. Leitner, \"So lernt man lernen\" (1972)", "au07"),
        ARCHIVE("runcom", "1964", "RUNCOM: the first scripts",
                "On MIT's CTSS time-sharing system, Louis Pouzin wrote RUNCOM in 1963 to 1964: a program that ran a file of commands, with arguments filled in, so a job could be repeated without typing it again. He later sketched a \"shell\" for Multics. The `rc` in Unix files like `.bashrc` still stands for run commands.",
                "L. Pouzin, \"The Origin of the Shell\" (2000); Multics history archive", "au08"),
        ARCHIVE("cron", "1979", "cron: jobs that run on their own",
                "By Version 7 Unix in 1979, a small program called cron woke every minute, read a table of times and commands, and ran whatever was due: the first everyday scheduler for automated jobs. Paul Vixie's rewrite in 1987 is the ancestor of the cron on most Linux systems today, which is why night scripts must cope with nobody watching.",
                "Version 7 Unix manual, cron(8); P. Vixie, cron (1987)", "au08"),
    ],
    quests=[
        JOB("quest", "twins", "Side quest: identical twins",
            """
            The drive is full of copies: the same file saved under different names. Using the practice drive folder, write `twins(folder)` that finds files directly in `folder` with exactly the same contents and returns them as a list of groups. Each group is a sorted list of names with the same text, only groups of two or more are kept, and the groups are sorted by their first name.

            For `unsorted`, the first group is `["CV 2026.docx", "sick note template.docx"]`.
            """,
            "from pathlib import Path\n\ndef twins(folder):\n    pass\n",
            """
            f = ns.get("twins")
            check_eq("the drive's copies", lambda: f("unsorted"), [["CV 2026.docx", "sick note template.docx"], ["Clinical Pharmacology 6th ed.pdf", "Dune.epub"], ["Ringtone - Morning Bell.mp3", "notify ding.mp3"], ["rota-february.xlsx", "rota-january.xlsx"]], "Group names in a dict keyed by p.read_text(); keep groups with len >= 2; sort each group, then the list of groups.")
            check_eq("an empty folder", lambda: f("Music/Ringtones"), [])
            """,
            "groups.setdefault(p.read_text(), []).append(p.name) for each file, then sorted([sorted(g) for g in groups.values() if len(g) > 1]).",
            """
            from pathlib import Path

            def twins(folder):
                groups = {}
                for p in Path(folder).iterdir():
                    if p.is_file():
                        groups.setdefault(p.read_text(), []).append(p.name)
                return sorted([sorted(g) for g in groups.values() if len(g) > 1])
            """, files="drive", after="au02"),
        JOB("quest", "redact", "Side quest: hide the patient IDs",
            r"""
            Before triage notes leave the clinic, every patient ID must be hidden. Write `redact(text)` that replaces each ID, `QX-` and four digits in any case, with `QX-****`, and returns the new text along with the number of IDs hidden, as a pair. An ID with more than four digits, like `QX-10431`, is not an ID and is left alone.

            `redact("ID qx-1051 and QX-1043")` is `("ID QX-**** and QX-****", 2)`.
            """,
            "import re\n\ndef redact(text):\n    pass\n",
            r"""
            f = ns.get("redact")
            check_eq("two IDs", lambda: f("ID qx-1051 and QX-1043"), ("ID QX-**** and QX-****", 2), "re.subn returns the new text and the count.")
            check_eq("not an ID", lambda: f("QX-10431 and xQX-1043"), ("QX-10431 and xQX-1043", 0), r"Use \b on both sides.")
            from pathlib import Path as _P
            check_eq("the triage notes", lambda: f(_P("notes/triage.txt").read_text())[1], 4)
            """,
            r"re.subn(r'\bQX-\d{4}\b', 'QX-****', text, flags=re.I)",
            r"""
            import re

            def redact(text):
                return re.subn(r"\bQX-\d{4}\b", "QX-****", text, flags=re.I)
            """, files="notes", after="au03"),
        JOB("quest", "pricecheck", "Side quest: Mrs Pell's price check",
            """
            Mrs Pell suspects the till charges old prices. Using the practice sales folder, write `price_check()` that compares each row of `pell/november.csv` with `pell/prices.json` and returns a sorted list of `(item, till_price, list_price)` for every item whose till price differs from the list. Clean the item names (strip, lower case); skip rows whose price is not a number; list each mismatching item and till price only once. The quantity does not matter here.

            It returns `[("cheese", 3.0, 3.25)]`.
            """,
            "import csv\nimport json\n\ndef price_check():\n    pass\n",
            """
            f = ns.get("price_check")
            check_eq("one stale price", lambda: f(), [("cheese", 3.0, 3.25)], "Collect mismatches in a set of tuples, then return sorted(...). Compare floats, not strings: '1.5' and '1.50' are the same price.")
            """,
            "Load the prices; for each row, item = row['item'].strip().lower(), price = float(row['price']); if price != prices[item], add the tuple to a set.",
            """
            import csv
            import json

            def price_check():
                with open("pell/prices.json") as f:
                    prices = json.load(f)
                odd = set()
                with open("pell/november.csv", newline="") as f:
                    for row in csv.DictReader(f):
                        item = row["item"].strip().lower()
                        try:
                            price = float(row["price"])
                        except ValueError:
                            continue
                        if item in prices and price != prices[item]:
                            odd.add((item, price, prices[item]))
                return sorted(odd)
            """, files="sales", after="au05"),
        JOB("quest", "freeday", "Side quest: the next day off",
            """
            Using the practice rota folder, write `next_free(name, after)` that returns the first date (ISO text) strictly after the ISO date `after` on which `name` has no shift (the legend says `null`: OFF, PN or AL). Return `None` if there is no such day in the rota or the name is not on it.

            `next_free("Dov", "2026-12-28")` is `"2026-12-30"`.
            """,
            "import csv\nimport json\n\ndef next_free(name, after):\n    pass\n",
            """
            f = ns.get("next_free")
            check_eq("Dov after the 28th", lambda: f("Dov", "2026-12-28"), "2026-12-30")
            check_eq("Dov after the 30th (nights, then post-night)", lambda: f("Dov", "2026-12-30"), "2027-01-02", "ISO dates compare correctly as text: day > after.")
            check_eq("Wren over New Year", lambda: f("Wren", "2026-12-31"), "2027-01-01")
            check_eq("nothing left", lambda: f("Dov", "2027-01-02"), None)
            check_eq("not on the rota", lambda: f("Pell", "2026-12-28"), None)
            """,
            "Find the person's row; loop over its other columns in order and return the first day > after whose legend entry is None.",
            """
            import csv
            import json

            def next_free(name, after):
                with open("rota/legend.json") as f:
                    legend = json.load(f)
                with open("rota/december.csv", newline="") as f:
                    for row in csv.DictReader(f):
                        if row["name"] != name:
                            continue
                        for day, code in row.items():
                            if day != "name" and day > after and legend[code] is None:
                                return day
                return None
            """, files="rota", after="au06"),
        JOB("quest", "leitner", "Side quest: Leitner's box",
            """
            In a Leitner box, a card in box 1 is reviewed every day, box 2 every 2 days, box 3 every 4 days: box `n` every `2 ** (n - 1)` days. Write `due(cards, today)` that takes a list of dicts with `front`, `box` and `last` (the ISO date it was last reviewed) and returns the fronts of the cards due on the ISO date `today`, in the original order. A card is due when at least its box's number of days have passed since `last`.

            With `today = "2026-12-15"`, a box-3 card last seen on `"2026-12-11"` is due (4 days), and one seen on `"2026-12-12"` is not.
            """,
            "from datetime import date\n\ndef due(cards, today):\n    pass\n",
            """
            f = ns.get("due")
            cards = [{"front": "Na?", "box": 1, "last": "2026-12-14"},
                     {"front": "K?", "box": 3, "last": "2026-12-11"},
                     {"front": "Ca?", "box": 3, "last": "2026-12-12"},
                     {"front": "Mg?", "box": 2, "last": "2026-12-15"},
                     {"front": "PO4?", "box": 5, "last": "2026-11-29"}]
            check_eq("the due cards", lambda: f(cards, "2026-12-15"), ["Na?", "K?", "PO4?"], "(date.fromisoformat(today) - date.fromisoformat(c['last'])).days >= 2 ** (c['box'] - 1)")
            check_eq("nothing due", lambda: f(cards[3:4], "2026-12-16"), [])
            """,
            "Turn both dates into date objects, subtract, compare .days with 2 ** (box - 1).",
            """
            from datetime import date

            def due(cards, today):
                t = date.fromisoformat(today)
                return [c["front"] for c in cards if (t - date.fromisoformat(c["last"])).days >= 2 ** (c["box"] - 1)]
            """, after="au07"),
    ],
    exam=[
        EXAMSLOT("au01",
                 XITEM("ax-path-a", """
                 from pathlib import Path
                 p = Path("inbox/old/notes 2026-11-02.txt")
                 print(p.name, p.suffix, p.parent.name)
                 """, "`.name` is the last part, `.suffix` the extension from the last dot, `.parent` the folder that holds it."),
                 XITEM("ax-path-b", """
                 from pathlib import Path
                 p = Path("rota") / "2026" / "december.csv"
                 print(p, p.stem, len(p.parts))
                 """, "`/` joins path parts. `.stem` is the name without its suffix; the path has three parts."),
                 XITEM("ax-path-c", """
                 from pathlib import Path
                 p = Path("archive.tar.gz")
                 print(p.suffix, p.suffixes, p.with_suffix(".zip"))
                 """, "`.suffix` is only the last extension; `.suffixes` lists them all; `with_suffix` replaces the last one.")),
        EXAMSLOT("au01",
                 XITEM("ax-dir-a", """
                 from pathlib import Path
                 names = sorted(p.name for p in Path("inbox").iterdir() if p.is_file())
                 print(len(names), names[0])
                 """, "Six files sit directly in the inbox (the `old` folder is not a file). Sorting puts capitals before lower case, so `Photo 3.JPG` is first.", files="inbox"),
                 XITEM("ax-dir-b", """
                 from pathlib import Path
                 print(sorted(p.name for p in Path("inbox").glob("*.pdf")))
                 print(Path("inbox/old").exists(), Path("inbox/new").exists())
                 """, "`glob(\"*.pdf\")` matches names ending in .pdf in that folder. `exists()` is True for the folder that is there.", files="inbox"),
                 XITEM("ax-dir-c", """
                 from pathlib import Path
                 Path("inbox/2026/12").mkdir(parents=True, exist_ok=True)
                 Path("inbox/2026/12").mkdir(parents=True, exist_ok=True)
                 print(Path("inbox/2026").is_dir(), Path("README.txt").read_text().split()[0])
                 """, "`parents=True` makes the missing middle folder, and `exist_ok=True` makes the second call harmless.", files="inbox")),
        EXAMSLOT("au02",
                 XITEM("ax-rule-a", """
                 rules = [(".mp3", "Music"), (".pdf", "Books"), ("", "Unsorted")]
                 def where(name):
                     for end, folder in rules:
                         if name.lower().endswith(end):
                             return folder
                 print(where("Dune.PDF"), where("ding.mp3"), where("setup.exe"))
                 """, "The first matching rule wins. Every name ends with the empty string, so the last rule catches everything else."),
                 XITEM("ax-rule-b", """
                 rules = [("", "Unsorted"), (".mp3", "Music")]
                 def where(name):
                     for end, folder in rules:
                         if name.endswith(end):
                             return folder
                 print(where("ding.mp3"))
                 """, "A catch-all at the top wins every time, so the careful rules below never run. Fallbacks go last."),
                 XITEM("ax-rule-c", """
                 names = ["b.txt", "a.txt", "A.txt"]
                 print(sorted(names), sorted(names, key=str.lower))
                 """, "Plain sorting puts capitals first. With `key=str.lower`, a and A compare equal, so they keep their original order: the sort is stable.")),
        EXAMSLOT("au02",
                 XITEM("ax-move-a", """
                 from pathlib import Path
                 Path("Music/Ringtones/bell.mp3").write_text("x")
                 Path("Music/Ringtones/bell.mp3").rename("Music/bell.mp3")
                 print(sorted(str(p) for p in Path("Music").rglob("*")))
                 """, "`rename` moves the file; `rglob(\"*\")` lists everything below Music, folders included.", files="drive"),
                 XITEM("ax-move-b", """
                 from pathlib import Path
                 target = Path("Music/Ringtones/ding.mp3")
                 n = 1
                 while target.exists() or n == 1:
                     target = target.with_stem(f"ding ({n})")
                     n += 1
                 print(target.name)
                 """, "The loop runs once on the first pass (n == 1) and stops as soon as the new name is free: `ding (1).mp3`.", files="drive"),
                 XITEM("ax-move-c", """
                 plan = [("a.mp3", "Music"), ("b.pdf", "Books"), ("c.mp3", "Music")]
                 counts = {}
                 for name, folder in plan:
                     counts[folder] = counts.get(folder, 0) + 1
                 print(counts)
                 """, "A plan is just data: counting it before moving anything is a free check.")),
        EXAMSLOT("au03",
                 XITEM("ax-re-a", r"""
                 import re
                 print(re.findall(r"\d+", "BP 128/84 HR 76"))
                 print(re.findall(r"\d", "HR 76"))
                 """, r"`\d+` takes runs of digits; `\d` takes one digit at a time."),
                 XITEM("ax-re-b", r"""
                 import re
                 m = re.search(r"(\d{2}):(\d{2})", "onset 07:30, seen 08:05")
                 print(m.group(0), m.group(2), m.start())
                 """, "search finds the first match only. group(0) is the whole match, group(2) the minutes; start() is where it begins."),
                 XITEM("ax-re-c", r"""
                 import re
                 print(re.sub(r"\s+", " ", "  a \t b  "), re.match(r"b", "ab"))
                 """, "Runs of whitespace become one space (the ends too). `re.match` only looks at the start, so it finds nothing in `ab`.")),
        EXAMSLOT("au03",
                 XITEM("ax-re-d", r"""
                 import re
                 print(re.findall(r"<.+>", "<b>x</b>"), re.findall(r"<.+?>", "<b>x</b>"))
                 """, "Greedy `.+` runs to the last `>`; lazy `.+?` stops at the first."),
                 XITEM("ax-re-e", r"""
                 import re
                 print(re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", "due 2026-12-31"))
                 """, r"Each bracketed group is remembered; `\3/\2/\1` writes them back in day-month-year order."),
                 XITEM("ax-re-f", r"""
                 import re
                 print(len(re.findall(r"qx-\d{4}", "QX-1043 qx-1051", re.I)), bool(re.fullmatch(r"\d{4}", "12345")))
                 """, "`re.I` ignores case, so both IDs match. `fullmatch` needs the whole text to match, and five digits is not four.")),
        EXAMSLOT("au04",
                 XITEM("ax-fmt-a", """
                 print(f"[{'Dov':>5}][{7:03d}][{2/3:.3f}][{1234567:,}]")
                 """, "`>5` right-aligns in 5; `03d` pads with zeros; `.3f` rounds to three decimals; `,` adds thousands separators."),
                 XITEM("ax-fmt-b", """
                 rec = {"name": "Bel", "days": 1, "ward": "B2"}
                 print("{name} rests {days} day(s)".format(**rec))
                 """, "`**rec` passes every key as a named value; the unused `ward` is ignored."),
                 XITEM("ax-fmt-c", """
                 from string import Template
                 t = Template("$who: ${n}x, $$5 each")
                 print(t.substitute(who="Ari", n=3))
                 """, "`${n}` ends the gap before the x, and `$$` writes a single dollar sign.")),
        EXAMSLOT("au04",
                 XITEM("ax-tpl-a", """
                 from string import Template
                 print(Template("$a and $b").safe_substitute(a=1))
                 """, "safe_substitute leaves the missing `$b` as written."),
                 XITEM("ax-tpl-b", """
                 import textwrap
                 lines = textwrap.wrap("rest at home for two days", 10)
                 print(lines, len(lines))
                 """, "Lines break at spaces and are never longer than 10 characters."),
                 XITEM("ax-tpl-c", r"""
                 import re
                 for n in ["Omar Saleh", "  Dr. Lina  Haddad! "]:
                     print(re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-"))
                 """, "A slug: every run of other characters becomes one dash, and dashes at the ends are stripped.")),
        EXAMSLOT("au05",
                 XITEM("ax-csv-a", """
                 import csv
                 print(next(csv.reader(['a,"b, c",d'])))
                 """, "The comma inside the quotes belongs to the value, so there are three fields."),
                 XITEM("ax-csv-b", """
                 import csv
                 rows = list(csv.DictReader(["qty,price", "2,1.5", ",3"]))
                 print(rows[0]["qty"] * 2, repr(rows[1]["qty"]))
                 """, "Values are strings: '2' * 2 is '22'. An empty field is the empty string."),
                 XITEM("ax-csv-c", """
                 totals = {}
                 for item, x in [("bread", 3), ("milk", 1), ("bread", 2)]:
                     totals[item] = totals.get(item, 0) + x
                 print(totals, max(totals, key=totals.get))
                 """, "`get(item, 0)` starts each key at 0. `max` with `key=totals.get` gives the key with the biggest value.")),
        EXAMSLOT("au05",
                 XITEM("ax-json-a", """
                 import json
                 print(json.dumps([True, None, "x", 1.5]))
                 """, "JSON spells them true, null; strings use double quotes."),
                 XITEM("ax-json-b", """
                 import json
                 d = json.loads('{"a": {"b": [10, 20]}, "ok": false}')
                 print(d["a"]["b"][1], d["ok"], type(d["a"]).__name__)
                 """, "Objects become dicts and arrays lists; false becomes False."),
                 XITEM("ax-json-c", """
                 import json
                 back = json.loads(json.dumps({2: "x", "y": (1,)}))
                 print(back)
                 """, "Keys come back as strings and tuples as lists.")),
        EXAMSLOT("au06",
                 XITEM("ax-date-a", """
                 from datetime import date, timedelta
                 d = date(2027, 2, 28)
                 print(d + timedelta(days=1), (date(2027, 3, 1) - date(2026, 12, 31)).days)
                 """, "2027 is not a leap year, so the day after 28 February is 1 March. From 31 December to 1 March is 31 + 28 + 1 = 60 days."),
                 XITEM("ax-date-b", """
                 from datetime import datetime
                 d = datetime.strptime("05/01/2027 20:30", "%d/%m/%Y %H:%M")
                 print(d.strftime("%a %d %b, %H:%M"), d.month)
                 """, "strptime reads the text with the format; strftime writes it out. %b is the short month name."),
                 XITEM("ax-date-c", """
                 print(sorted(["2027-01-02", "2026-12-30", "2026-12-31T20:00"]))
                 """, "ISO dates and date-times sort into time order as plain text.")),
        EXAMSLOT("au06",
                 XITEM("ax-shift-a", """
                 from datetime import datetime, timedelta
                 s = datetime(2026, 12, 31, 20)
                 e = datetime(2026, 12, 31, 8)
                 if e <= s:
                     e += timedelta(days=1)
                 print(e, (e - s).total_seconds() / 3600)
                 """, "The end is before the start, so it moves to the next day: 08:00 on 1 January, twelve hours later."),
                 XITEM("ax-shift-b", """
                 from datetime import timedelta
                 td = timedelta(days=1, hours=3)
                 print(td.seconds, td.total_seconds(), td.days)
                 """, "`.seconds` is only the part below a day (3 hours); `.total_seconds()` counts everything."),
                 XITEM("ax-shift-c", """
                 import json
                 legend = json.loads('{"N": {"start": "20:00"}, "OFF": null}')
                 print([c for c in ["N", "OFF", "N"] if legend[c] is not None])
                 """, "Codes whose legend entry is null are days with no work.")),
        EXAMSLOT("au07",
                 XITEM("ax-card-a", """
                 q, pairs = None, []
                 for line in ["Q: a", "A: 1", "A: 2", "Q: b", "Q: c", "A: 3"]:
                     if line.startswith("Q:"):
                         q = line[3:]
                     elif q is not None:
                         pairs.append((q, line[3:]))
                         q = None
                 print(pairs)
                 """, "After an answer the state resets, so the second answer is ignored; `b` is replaced by `c` before an answer arrives."),
                 XITEM("ax-card-b", """
                 seen, keep = set(), []
                 for q in ["Na?", "na", "K?", "NA ?"]:
                     k = "".join(q.lower().split()).rstrip("?")
                     if k not in seen:
                         seen.add(k)
                         keep.append(q)
                 print(keep)
                 """, "All the sodium questions share the key `na`, so only the first is kept, in order."),
                 XITEM("ax-card-c", r"""
                 import re
                 n = 0
                 def gap(m):
                     global n
                     n += 1
                     return "{{c%d::%s}}" % (n, m.group(1))
                 print(re.sub(r"\*\*(.+?)\*\*", gap, "**x** y **z**"))
                 """, "The function runs once per match, in order, so the gaps are numbered 1 and 2.")),
        EXAMSLOT("au07",
                 XITEM("ax-pack-a", """
                 a = {"front": "?"}
                 cards = [a, dict(a)]
                 a["front"] = "Na"
                 print([c["front"] for c in cards])
                 """, "`dict(a)` is a new copy; the first item is the same dict as `a`, so only it changes."),
                 XITEM("ax-pack-b", """
                 print(list(dict.fromkeys("banana")), " ".join("  a   b ".split()))
                 """, "dict keys keep first-seen order, so repeats vanish in order. split and join squash the spaces."),
                 XITEM("ax-pack-c", """
                 import json
                 pack = {"yuzu_pack": 1, "cards": [{"front": "Na?"}]}
                 text = json.dumps(pack, sort_keys=True)
                 print(text, json.loads(text) == pack)
                 """, "sort_keys orders the keys in the text; reading it back gives an equal dict.")),
        EXAMSLOT("au08",
                 XITEM("ax-err-a", """
                 out = []
                 for s in ["3", "x", "0"]:
                     try:
                         out.append(6 // int(s))
                     except ValueError:
                         out.append("bad")
                     except ZeroDivisionError:
                         out.append("zero")
                 print(out)
                 """, "Each row is handled on its own; each error type goes to its own except."),
                 XITEM("ax-err-b", """
                 def f():
                     try:
                         return "try"
                     finally:
                         print("finally")
                 print(f())
                 """, "finally runs before the function actually returns, so its print comes first."),
                 XITEM("ax-err-c", """
                 try:
                     raise ValueError("belt D: minutes is 0")
                 except ValueError as e:
                     print(type(e).__name__, "-", e)
                 """, "`str(e)` is the message you raised it with.")),
        EXAMSLOT("au08",
                 XITEM("ax-safe-a", """
                 log = []
                 for run in range(3):
                     report = "355 parcels"
                     log.append("355 parcels")
                 print(report, len(log))
                 """, "Setting is the same however often it runs; appending grows every run."),
                 XITEM("ax-safe-b", """
                 for line, x in enumerate(["a", "b"], start=2):
                     print(f"line {line}: {x}")
                 """, "enumerate counts from start: spreadsheet line numbers after a header."),
                 XITEM("ax-safe-c", """
                 def tidy(names, apply=False):
                     doomed = [n for n in names if n.endswith(".tmp")]
                     return ("deleted " if apply else "would delete ") + str(len(doomed))
                 print(tidy(["a.tmp", "b.csv"]), "|", tidy(["a.tmp"], apply=True))
                 """, "A dry run reports the plan; only apply=True claims to act.")),
    ],
    project=JOB("project", "loom", "Boss machine: the Rota Loom",
                """
                Rebuild the Rota Loom. Using the practice rota folder (`rota/december.csv` and `rota/legend.json`), write `loom(name)` that weaves that person's shifts into an iCalendar file, `calendar/<name in lower case>.ics`, and returns the number of events.

                - Every line of the file ends with `\\r\\n` (the iCalendar standard asks for it), the last one included.
                - The file starts with `BEGIN:VCALENDAR`, `VERSION:2.0`, `PRODID:-//Calx//Rota Loom//EN` and ends with `END:VCALENDAR`.
                - One event per working day, in rota order. Codes whose legend entry is `null` (OFF, PN, AL) get no event.
                - Each event is these seven lines:

                ```
                BEGIN:VEVENT
                UID:2026-12-31-N-dov@calx
                DTSTAMP:20261215T060000Z
                DTSTART:20261231T200000
                DTEND:20270101T080000
                SUMMARY:Night (N)
                END:VEVENT
                ```

                The UID is the ISO date, the code and the lower-case name, then `@calx`. DTSTART and DTEND are local times written `YYYYMMDDTHHMMSS`; an end at or before the start is the next day. SUMMARY is the legend's label and the code in brackets.

                If `name` is not on the rota, raise `ValueError` and write nothing.

                (On a real computer this file opens in any calendar app. You could weave your own rota the same way.)
                """,
                "import csv\nimport json\nfrom datetime import datetime, timedelta\nfrom pathlib import Path\n\ndef loom(name):\n    pass\n",
                """
                f = ns.get("loom")
                check("defines loom", lambda: callable(f), "Start with def loom(name):")
                check_eq("Dov has four shifts", lambda: f("Dov"), 4, "Skip codes whose legend entry is None.")
                check_eq("Dov's calendar, exactly", lambda: files.get("calendar/dov.ics"), %r, "Compare your file line by line: CRLF endings, the night shifts ending the next morning, the UID in lower case.")
                check_eq("Wren: evenings and a day, no leave", lambda: (f("Wren"), [l for l in files.get("calendar/wren.ics", "").split("\\r\\n") if l.startswith("SUMMARY")]), (3, ["SUMMARY:Evening (E)", "SUMMARY:Evening (E)", "SUMMARY:Day (D1)"]))
                check_eq("Juno's first night ends on the 29th", lambda: (f("Juno"), [l for l in files.get("calendar/juno.ics", "").split("\\r\\n") if l.startswith("DTEND")][0]), (3, "DTEND:20261229T080000"))
                def stranger():
                    try:
                        f("Pell")
                    except ValueError:
                        return ("ValueError", "calendar/pell.ics" in files)
                    return "no error"
                check_eq("a stranger is refused", stranger, ("ValueError", False), "Check the name before writing anything.")
                """ % DOV_ICS,
                "Read the legend and the person's row; build a list of lines; for each working day make start and end datetimes (fix the night), add the seven event lines; join with \\r\\n after every line; write_text.",
                LOOM_SOL, files="rota"),
    meridian=[
        MERIDIAN("au01", "am-path", "MERIDIAN log, page 9: where it was kept",
                 """
                 from pathlib import Path
                 p = Path("tower/meridian/logs/2015-12-15.log")
                 print(p.stem, p.parent.parent.name, len(p.parts))
                 """,
                 "The Loom kept a path to MERIDIAN's own log: a file named by its date, two folders below the tower. The date in its name is eleven years ago today."),
        MERIDIAN("au02", "am-rule", "MERIDIAN log, page 10: the forgotten rule",
                 """
                 rules = [("tick", "clock"), ("parcel", "belts"), ("", "MERIDIAN")]
                 msgs = ["parcel 207", "tick?", "anyone?"]
                 for m in msgs:
                     print(m, "->", [f for k, f in rules if m.startswith(k)][0])
                 """,
                 "The Works' message router sent anything it did not recognise to MERIDIAN. The catch-all was last, as it should be, so only the strange messages went to the clock. One of them was a question."),
        MERIDIAN("au03", "am-since", "MERIDIAN log, page 11: since when",
                 r"""
                 import re
                 line = "06:00 waiting for MERIDIAN since 2015-12-15T06:00:00"
                 m = re.search(r"since (\d{4})-(\d{2})-(\d{2})T(\d{2}:\d{2})", line)
                 print(m.group(3) + "/" + m.group(2) + "/" + m.group(1), m.group(4))
                 """,
                 "The waiting lines carry a timestamp in ISO 8601. Read with groups, it says 15/12/2015 at 06:00: the minute every clock in Calx stopped."),
        MERIDIAN("au04", "am-letter", "MERIDIAN log, page 12: an unsigned order",
                 """
                 from string import Template
                 t = Template("Wind the $part every $days days. Signed, $founder")
                 print(t.safe_substitute(part="escapement", days=8))
                 """,
                 "A Founders' work order, filled from a record that was missing one field. safe_substitute printed it anyway, so the gap is still there: nobody knows who signed it."),
        MERIDIAN("au05", "am-state", "MERIDIAN log, page 13: what it is waiting on",
                 """
                 import json
                 s = json.loads('{"state": "waiting", "on": "BELL TOWER", "answer": null, "ticks": 0}')
                 print(s["state"], "on", s["on"], "| answer:", s["answer"], "| ticks:", s["ticks"])
                 """,
                 "MERIDIAN's last saved state, in JSON. It is waiting on the Bell Tower, the answer is null, and it has not ticked since."),
        MERIDIAN("au06", "am-leap", "MERIDIAN log, page 14: three missing days",
                 """
                 from datetime import date
                 days = (date(2026, 12, 15) - date(2015, 12, 15)).days
                 print(days, "days;", days - 11 * 365, "more than the log said")
                 """,
                 "In the Workshop, the log claimed 4015 days: eleven years of 365. Real dates count the leap days of 2016, 2020 and 2024, so it has been 4018. MERIDIAN ignores the calendar. Clocks that do drift."),
        MERIDIAN("au07", "am-dedupe", "MERIDIAN log, page 15: only two messages",
                 """
                 log = ["tick?", "TICK?", "tick ?", "waiting", "Waiting", "tick?"]
                 keep = list(dict.fromkeys("".join(x.lower().split()) for x in log))
                 print(len(log), "lines,", len(keep), "messages:", keep)
                 """,
                 "Thousands of log lines, normalised and deduplicated, say only two things. MERIDIAN asks one question, over and over, and waits."),
        MERIDIAN("au08", "am-retry", "MERIDIAN log, page 16: three tries",
                 """
                 tries, answer = 0, None
                 while answer is None and tries < 3:
                     tries += 1
                 print(f"asked BELL TOWER {tries} times; answer: {answer}")
                 """,
                 "MERIDIAN retries the way your night scripts do: a limited number of times, then it gives up and waits. The question goes to the Bell Tower in Signal Bazaar, and the answer has never come."),
    ],
)
