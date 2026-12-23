from dsl import *

CHECK = '''def check_row(row):
    """A belt_log row -> (belt, parcels, minutes), or ValueError with a clear message."""
    belt = row["belt"].strip()
    p, m = row["parcels"].strip(), row["minutes"].strip()
    if p == "":
        raise ValueError(f"belt {belt}: parcels is blank")
    if not p.isdigit():
        raise ValueError(f"belt {belt}: parcels is not a number ({p!r})")
    if not m.isdigit() or int(m) == 0:
        raise ValueError(f"belt {belt}: minutes must be a whole number above 0")
    return belt, int(p), int(m)
'''

LESSON = lesson(
    "au08", "auto", 8, "Scripts you can trust", 55,
    """
    An automation runs when nobody is watching. Make it survive bad data, say what it skipped, show its plan before it changes anything, and give the same result when run twice.
    """,
    [
        "Handle errors per item so one bad row does not stop the run",
        "Raise errors with messages that say what and where",
        "Keep a log and finish with a short report",
        "Separate planning from doing with a dry run",
        "Write scripts that are safe to run twice (idempotent)",
    ],
    [
        H("Nobody is watching at 3 a.m."),
        P("""
        A script you run by hand can crash and you fix it. An automation runs on a schedule, on files someone else made. Three failures matter: it **stops** at the first bad row and does nothing else; it **hides** bad rows, so the report looks complete and is wrong; or it **does damage**, deleting or overwriting before anyone has checked what it was about to do. This lesson is about avoiding all three.
        """),
        H("One bad row, not one bad run"),
        P("""
        Put the `try` **inside** the loop, around the work for one item. A bad row is caught, recorded with its line number, and the loop moves on. Catch the specific errors you expect (`ValueError` for bad numbers, `ZeroDivisionError`), so a real bug, like a misspelt key, still stops the program where you can see it.
        """),
        WALK("w-rows", "The belt log, row by row",
             '''import csv

good, errors = {}, []
with open("belts/belt_log.csv", newline="") as f:
    for line, row in enumerate(csv.DictReader(f), start=2):
        try:
            rate = int(row["parcels"]) / int(row["minutes"]) * 60
        except (ValueError, ZeroDivisionError) as e:
            errors.append(f"line {line}: {type(e).__name__}")
            continue
        good[row["belt"]] = round(rate, 1)
print(good)
print(errors)
''',
             {5: "enumerate(..., start=2) numbers rows as a spreadsheet does: line 1 is the header.",
              7: "Belt C has no parcels: int('') raises ValueError. Belt D ran 0 minutes: division by zero.",
              9: "The error is recorded with the line number a person can find, then the loop goes on.",
              11: "Only rows that survived the try reach this line."},
             ask=[(11, "good", "Third time line 11 is reached: what is in `good`?")],
             files="jobs"),
        NOTE("trap", """
        `except Exception:` or a bare `except:` catches everything, including your own mistakes: a misspelt `row["parcel"]` raises KeyError on every row, the handler swallows it, and the report says every row was bad data. Catch what you expect; let surprises crash.
        """),
        H("Errors that explain themselves"),
        P("""
        `int()` says `invalid literal for int() with base 10: 'abc'`, which does not say which belt. Check the row yourself and `raise ValueError(...)` with a message that names the item and the problem. The caller catches it like any other ValueError, and `str(e)` is your message.
        """),
        CODE(CHECK + '''
for row in [{"belt": "E", "parcels": "abc", "minutes": "30"}, {"belt": "A", "parcels": "120", "minutes": "60"}]:
    try:
        print(check_row(row))
    except ValueError as e:
        print("skipped:", e)
'''),
        H("A log and a report"),
        P("""
        A log is the script's diary: what it did, in order, with a level such as INFO or WARN, so you can find out later what happened. The report is the one-paragraph answer for a person: how many done, how many skipped, where the output went. Write both to files, because at 3 a.m. nobody reads the screen.
        """),
        CODE('''from pathlib import Path

log = []
def note(level, msg):
    log.append(f"{level:<5} {msg}")

note("INFO", "start: belts/belt_log.csv")
note("WARN", "line 4: belt C: parcels is blank")
note("INFO", "done: 3 belts, 3 skipped")
Path("reports/run.log").write_text("\\n".join(log) + "\\n")
print(Path("reports/run.log").read_text())
''', files="jobs"),
        NOTE("deep", """
        For bigger programs Python's `logging` module does this properly: levels (DEBUG, INFO, WARNING, ERROR), timestamps, and output to files or the screen, set up once with `logging.basicConfig(...)`. The idea is the same as the small `note` function: write down what happened as it happens.
        """),
        H("Plan first, then do: the dry run"),
        P("""
        Any script that deletes, moves or overwrites should be able to say what it **would** do without doing it. Make the plan a list of actions (data), print it, and apply it only when asked: `apply=False` by default. You read the plan, and if it says it will delete your thesis, nothing has happened yet.
        """),
        CODE('''from pathlib import Path

def tidy(folder, apply=False):
    plan = sorted(p for p in Path(folder).iterdir() if p.is_file() and p.suffix == ".tmp")
    for p in plan:
        print(("deleting " if apply else "would delete ") + p.name)
        if apply:
            p.unlink()
    return len(plan)

tidy("belts")
print(sorted(p.name for p in Path("belts").iterdir()))
''', files="jobs"),
        H("Safe to run twice"),
        P("""
        Schedules retry, people double-click. An **idempotent** script gives the same result whether it runs once or five times: it overwrites its report instead of appending to it, makes folders with `exist_ok=True`, and skips work that is already done. If running it twice would double a total or duplicate a line, it is not safe to automate yet.
        """),
        CODE('''from pathlib import Path

for run in range(2):
    Path("reports/daily").mkdir(parents=True, exist_ok=True)
    Path("reports/daily/total.txt").write_text("355 parcels\\n")
    with open("reports/daily/appended.txt", "a") as f:
        f.write("355 parcels\\n")
print(repr(Path("reports/daily/total.txt").read_text()))
print(repr(Path("reports/daily/appended.txt").read_text()))
''', files="jobs"),
        WORKED("k-script", "A belt report you can schedule",
               "Put it together: check every row, skip bad ones with clear messages, write the report and the log (overwriting both), and finish with a one-line summary.",
               [("Start from check_row: one place that decides what a good row is.", CHECK),
                ("Loop with a try per row. Keep good results and error messages separately.",
                 CHECK + '\nimport csv\n\ngood, errors = {}, []\nwith open("belts/belt_log.csv", newline="") as f:\n    for line, row in enumerate(csv.DictReader(f), start=2):\n        try:\n            belt, parcels, minutes = check_row(row)\n        except ValueError as e:\n            errors.append(f"line {line}: {e}")\n            continue\n        good[belt] = round(parcels / minutes * 60, 1)'),
                ("Write the report and the log with write_text, so a second run replaces them, and print the summary.",
                 CHECK + '\nimport csv\nfrom pathlib import Path\n\ngood, errors = {}, []\nwith open("belts/belt_log.csv", newline="") as f:\n    for line, row in enumerate(csv.DictReader(f), start=2):\n        try:\n            belt, parcels, minutes = check_row(row)\n        except ValueError as e:\n            errors.append(f"line {line}: {e}")\n            continue\n        good[belt] = round(parcels / minutes * 60, 1)\nPath("reports/rates.txt").write_text("".join(f"{b} {r}\\n" for b, r in good.items()))\nPath("reports/run.log").write_text("".join(e + "\\n" for e in errors))\nprint(f"{len(good)} belts done, {len(errors)} skipped, see reports/run.log")')],
               files="jobs"),
    ],
    [
        EX("check", "A row checker with clear errors",
           """
           Write `check_row(row)` for a belt log row (a dict of strings `belt`, `parcels`, `minutes`). Return `(belt, parcels, minutes)` with the numbers as ints. Otherwise raise `ValueError` with exactly one of these messages:

           - `belt C: parcels is blank` (parcels empty after stripping)
           - `belt E: parcels is not a number ('abc')` (not all digits; the value shown with `!r`)
           - `belt D: minutes must be a whole number above 0`
           """,
           "def check_row(row):\n    pass\n",
           """
           f = ns.get("check_row")
           def msg(row):
               try:
                   return f(row)
               except ValueError as e:
                   return str(e)
           check_eq("a good row", lambda: f({"belt": "A", "parcels": "120", "minutes": "60"}), ("A", 120, 60))
           check_eq("blank parcels", lambda: msg({"belt": "C", "parcels": " ", "minutes": "60"}), "belt C: parcels is blank")
           check_eq("a word", lambda: msg({"belt": "E", "parcels": "abc", "minutes": "30"}), "belt E: parcels is not a number ('abc')", "f\\"belt {belt}: parcels is not a number ({p!r})\\"")
           check_eq("zero minutes", lambda: msg({"belt": "D", "parcels": "80", "minutes": "0"}), "belt D: minutes must be a whole number above 0")
           check_eq("blank minutes", lambda: msg({"belt": "G", "parcels": "5", "minutes": ""}), "belt G: minutes must be a whole number above 0")
           """,
           "Strip the values, test each problem in turn with if, and raise ValueError(f'...') with the belt in the message.",
           CHECK.replace('    """A belt_log row -> (belt, parcels, minutes), or ValueError with a clear message."""\n', "")),
        EX("rates", "Rates without stopping",
           """
           Using the practice jobs folder, write `rates(path)` that reads the belt log with `csv.DictReader`, checks each row with the `check_row` given, and returns `(good, errors)`: `good` is a dict belt → parcels per hour rounded to 1 decimal, and `errors` is a list of `"line N: message"` strings, where the header is line 1.

           For `belts/belt_log.csv`, `good` is `{"A": 120.0, "B": 95.0, "F": 120.0}` and the first error is `"line 4: belt C: parcels is blank"`.
           """,
           CHECK + "\nimport csv\n\ndef rates(path):\n    pass\n",
           """
           f = ns.get("rates")
           check_eq("the good belts", lambda: f("belts/belt_log.csv")[0], {"A": 120.0, "B": 95.0, "F": 120.0}, "parcels / minutes * 60, rounded to 1.")
           check_eq("the errors, with line numbers", lambda: f("belts/belt_log.csv")[1], ["line 4: belt C: parcels is blank", "line 5: belt D: minutes must be a whole number above 0", "line 6: belt E: parcels is not a number ('abc')"], "enumerate(csv.DictReader(f), start=2); try check_row; except ValueError as e: errors.append(f'line {line}: {e}').")
           """,
           "Loop with enumerate starting at 2, put check_row in a try inside the loop, and continue after recording an error.",
           CHECK + '''
import csv

def rates(path):
    good, errors = {}, []
    with open(path, newline="") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            try:
                belt, parcels, minutes = check_row(row)
            except ValueError as e:
                errors.append(f"line {line}: {e}")
                continue
            good[belt] = round(parcels / minutes * 60, 1)
    return good, errors
''', files="jobs"),
        EX("dry", "Dry run first",
           """
           Using the practice jobs folder, write `tidy(folder, apply=False)` that finds the files directly in `folder` whose suffix is `.tmp` and returns the plan as a sorted list of `"delete NAME"` strings. Only when `apply` is `True` does it actually delete them.

           `tidy("belts")` is `["delete old run.tmp", "delete ~lock.tmp"]` and deletes nothing.
           """,
           "from pathlib import Path\n\ndef tidy(folder, apply=False):\n    pass\n",
           """
           f = ns.get("tidy")
           check_eq("the plan", lambda: f("belts"), ["delete old run.tmp", "delete ~lock.tmp"], "p.suffix == '.tmp' and p.is_file(); sorted names.")
           check("a dry run deletes nothing", lambda: "belts/~lock.tmp" in files and "belts/old run.tmp" in files, "Only unlink when apply is True.")
           check_eq("applying it", lambda: (f("belts", apply=True), sorted(k for k in files if k.startswith("belts/"))), (["delete old run.tmp", "delete ~lock.tmp"], ["belts/belt_log.csv", "belts/notes.txt"]))
           check_eq("a second run has nothing to do", lambda: f("belts", apply=True), [])
           """,
           "Build the sorted list of paths first; then, if apply, unlink each; return the strings.",
           """
           from pathlib import Path

           def tidy(folder, apply=False):
               doomed = sorted(p for p in Path(folder).iterdir() if p.is_file() and p.suffix == ".tmp")
               if apply:
                   for p in doomed:
                       p.unlink()
               return ["delete " + p.name for p in doomed]
           """, files="jobs"),
        EX("broad", "Repair the silent counter",
           """
           This should print `120 1`: the total of the good rows and the number of bad ones. It prints `0 2`, and never complains. Repair it, and make the `except` catch only the error that bad data causes, so a mistake like this one would crash instead of hiding.
           """,
           """
           rows = [{"belt": "A", "parcels": "120"}, {"belt": "B", "parcels": "x"}]
           total, bad = 0, 0
           for r in rows:
               try:
                   total += int(r["parcel"])
               except Exception:
                   bad += 1
           print(total, bad)
           """,
           """
           check_eq("prints 120 1", lambda: out.strip(), "120 1", "The key is misspelt, so every row raises KeyError, and except Exception hides it. Fix the key, and catch ValueError only.")
           """,
           "r['parcels'], and except ValueError.",
           """
           rows = [{"belt": "A", "parcels": "120"}, {"belt": "B", "parcels": "x"}]
           total, bad = 0, 0
           for r in rows:
               try:
                   total += int(r["parcels"])
               except ValueError:
                   bad += 1
           print(total, bad)
           """, kind="fix"),
        EX("twice", "Safe to run twice",
           """
           Using the practice jobs folder, write `daily_report(rates, folder)` that makes `folder` if needed (parents too), writes `summary.txt` in it with one line per belt, `"A 120.0"`, in belt order, then a last line `"belts 3"`, and returns the file's text. Running it twice must leave exactly the same file.

           `daily_report({"B": 95.0, "A": 120.0}, "reports/2026-12-15")` returns `"A 120.0\\nB 95.0\\nbelts 2\\n"`.
           """,
           "from pathlib import Path\n\ndef daily_report(rates, folder):\n    pass\n",
           """
           f = ns.get("daily_report")
           check_eq("the summary", lambda: f({"B": 95.0, "A": 120.0}, "reports/2026-12-15"), "A 120.0\\nB 95.0\\nbelts 2\\n")
           check_eq("run twice, same file", lambda: (f({"B": 95.0, "A": 120.0}, "reports/2026-12-15"), files.get("reports/2026-12-15/summary.txt")), ("A 120.0\\nB 95.0\\nbelts 2\\n", "A 120.0\\nB 95.0\\nbelts 2\\n"), "Overwrite with write_text; mkdir(parents=True, exist_ok=True).")
           check_eq("a nested folder", lambda: f({"F": 120.0}, "reports/2026/12/16"), "F 120.0\\nbelts 1\\n")
           """,
           "Path(folder).mkdir(parents=True, exist_ok=True); build the text from sorted(rates); write_text it; return it.",
           """
           from pathlib import Path

           def daily_report(rates, folder):
               d = Path(folder)
               d.mkdir(parents=True, exist_ok=True)
               text = "".join(f"{b} {rates[b]}\\n" for b in sorted(rates)) + f"belts {len(rates)}\\n"
               (d / "summary.txt").write_text(text)
               return text
           """, files="jobs"),
    ],
    [
        PRED("""
        for s in ["4", "x"]:
            try:
                n = int(s)
            except ValueError:
                print("bad", s)
            else:
                print("ok", n)
            finally:
                print("next")
        """, "else runs only when the try raised nothing; finally runs every time, error or not.", id="p0"),
        PRED("""
        for line, belt in enumerate(["A", "B", "C"], start=2):
            print(line, belt, end="; ")
        print()
        """, "enumerate counts from start, so the first item is numbered 2, as in a spreadsheet with a header row.", id="p1"),
        PRED("""
        try:
            try:
                int("x")
            except ZeroDivisionError:
                print("inner")
        except ValueError as e:
            print("outer:", type(e).__name__)
        """, "An except only catches the error types it names. The inner one names ZeroDivisionError, so the ValueError goes up to the outer try.", {"inner": "The inner handler only catches ZeroDivisionError."}, id="p2"),
        PRED("""
        def check(n):
            if n <= 0:
                raise ValueError(f"minutes must be above 0, got {n}")
            return n
        try:
            check(0)
        except ValueError as e:
            print(e)
        """, "raise sends your own ValueError up to the caller; str(e) is the message you gave it.", id="p3"),
        PRED("""
        total, log = 0, []
        for run in range(3):
            total = 355
            log.append(355)
        print(total, sum(log))
        """, "Setting a value is the same however often it runs (idempotent); adding to it is not.", id="p4"),
        PRED("""
        def plan(names, apply=False):
            doomed = [n for n in names if n.endswith(".tmp")]
            if apply:
                names[:] = [n for n in names if n not in doomed]
            return doomed
        files = ["a.tmp", "b.csv", "c.tmp"]
        print(plan(files), files)
        print(plan(files, apply=True), files)
        """, "The dry run returns the plan and changes nothing. Only apply=True changes the list (in place, through names[:]).", id="p5"),
    ],
    [
        CARD("Where does the try go when processing many rows?", "Inside the loop, around one row's work, so one bad row is skipped, not the whole run.", "c0"),
        CARD("Why not `except Exception:`?", "It also hides your own bugs (KeyError, NameError). Catch the errors you expect.", "c1"),
        CARD("Raise your own error with a message?", "`raise ValueError(f\"belt {b}: minutes is 0\")`", "c2"),
        CARD("Number rows like a spreadsheet with a header?", "`enumerate(reader, start=2)`", "c3"),
        CARD("What is a dry run?", "Showing the plan of what a script would change, without changing anything.", "c4"),
        CARD("What does idempotent mean?", "Running it twice gives the same result as running it once.", "c5"),
        CARD("try / except / else / finally: when does each run?", "else: only if no error. finally: always.", "c6"),
        CARD("Make a folder path safely, every run?", "`Path(p).mkdir(parents=True, exist_ok=True)`", "c7"),
    ],
    cheat=[
        ("for line, row in enumerate(reader, start=2):", "spreadsheet line numbers"),
        ("try: ... except (ValueError, ZeroDivisionError) as e:", "catch what you expect, per row"),
        ("errors.append(f\"line {line}: {e}\"); continue", "record and move on"),
        ("raise ValueError(f\"belt {b}: ...\")", "an error that explains itself"),
        ("else: / finally:", "no error / always"),
        ("def tidy(folder, apply=False):", "dry run by default"),
        ("Path(p).write_text(...)", "overwrite: safe to run twice"),
        ("mkdir(parents=True, exist_ok=True)", "make folders, every run"),
        ("import logging", "levels, timestamps, files for bigger scripts"),
    ],
)
