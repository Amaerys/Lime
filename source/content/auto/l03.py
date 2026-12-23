from dsl import *

LESSON = lesson(
    "au03", "auto", 3, "Text and regular expressions", 50,
    """
    Cleaning messy text with string methods, then finding patterns with regular expressions: IDs, readings, times and dates in notes typed in a hurry.
    """,
    [
        "Clean text with strip, lower, split and join before you search it",
        "Write regular expressions with character classes, quantifiers and anchors",
        "Use re.search, re.findall and re.sub, and pull out parts with groups",
        "Make a pattern case-insensitive, and know why patterns are raw strings",
        "Know when a plain string method is clearer than a regular expression",
    ],
    [
        H("Text typed in a hurry"),
        P("""
        Triage notes are written fast: two spaces here, `BP:` there, an ID in lower case. Before a program can pull facts out, the text usually needs cleaning, and plain string methods do most of it.
        """),
        CODE("""
        from pathlib import Path

        lines = Path("notes/triage.txt").read_text().splitlines()
        print(lines[1])
        clean = " ".join(lines[1].split())
        print(clean)
        print(clean.lower().replace("bp ", "BP "))
        """, files="notes"),
        NOTE("model", """
        `" ".join(text.split())` is the classic way to squash any run of spaces, tabs and newlines into single spaces: `split()` with no argument splits on runs of whitespace and drops the ends.
        """),
        H("When string methods run out: regular expressions"),
        P("""
        "Find every patient ID" is easy to say and awkward with `find`: IDs are `QX-` and four digits, written in any case, anywhere on the line. A **regular expression** (regex) is a small pattern language for exactly this. Python's is in the `re` module.
        """),
        CODE(r"""
        import re

        line = "08:05  Patient ID: QX-1043  BP 150/95  HR 102"
        m = re.search(r"QX-\d{4}", line)
        print(m.group())
        print(re.findall(r"\d+", line))
        """),
        P(r"""
        `re.search(pattern, text)` finds the first match, or gives `None`. `.group()` is the text it matched. `re.findall` gives every match as a list of strings.

        The pattern pieces:

        - `\d` a digit, `\w` a letter, digit or `_`, `\s` a space, tab or newline; `.` any character except a newline
        - `[A-Z]` one character from a set; `[^0-9]` one character not in it
        - after a piece: `+` one or more, `*` zero or more, `?` optional, `{4}` exactly four, `{2,3}` two or three
        - `^` start of the text, `$` end; `\b` a word boundary
        """),
        NOTE("trap", r"""
        Write patterns as **raw strings**: `r"\d+"`. In a normal string, `"\b"` is a backspace character, not a word boundary, and the pattern silently matches nothing. The `r` keeps every backslash as typed.
        """),
        H("Groups: pulling out the parts"),
        P(r"""
        Brackets in a pattern make a **group**: the match remembers what each group matched. `m.group(1)` is the first, `m.groups()` all of them. A named group `(?P<sys>\d+)` can be fetched by name.
        """),
        CODE(r"""
        import re

        m = re.search(r"BP:? (\d+)/(\d+)", "09:12  ID QX-1060 BP: 160/100  HR 96")
        print(m.group(1), m.group(2), m.groups())
        print(int(m.group(1)) >= 140)
        m2 = re.search(r"(?P<hh>\d\d):(?P<mm>\d\d)", "at 09:12")
        print(m2.group("hh"), m2["mm"])
        """),
        P("""
        With groups in the pattern, `findall` returns the groups instead of the whole match: one tuple per match when there are several groups.
        """),
        CODE(r"""
        import re

        text = "BP 150/95 then BP 138/88"
        print(re.findall(r"BP (\d+)/(\d+)", text))
        """),
        H("Ignoring case"),
        P("""
        Pass `re.IGNORECASE` (or its short name `re.I`) and `QX` also matches `qx`. Normalise what you found with `.upper()` so the same ID always looks the same.
        """),
        CODE(r"""
        import re
        from pathlib import Path

        text = Path("notes/triage.txt").read_text()
        ids = re.findall(r"\bqx-\d{4}\b", text, re.IGNORECASE)
        print(ids)
        print(sorted(set(i.upper() for i in ids)))
        """, files="notes"),
        H("Replacing with re.sub"),
        P(r"""
        `re.sub(pattern, replacement, text)` replaces every match. In the replacement, `\1`, `\2` put back what the groups matched, so you can reorder parts: turning a year-month-day date into day/month/year is one line.
        """),
        CODE(r"""
        import re

        print(re.sub(r"\s+", " ", "too    many   spaces"))
        print(re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", "seen 2026-12-14, back 2026-12-16"))
        """),
        NOTE("trap", r"""
        `*` and `+` are **greedy**: they take as much as they can. `r"ID (.*) BP"` on `ID QX-1 BP 1 ID QX-2 BP 2` grabs from the first ID to the LAST BP. Say exactly what you want instead (`\S+`, `\d+`, `[^ ]+`), or add `?` to make it lazy: `.*?`.
        """),
        H("A regex is not always the answer"),
        P("""
        Use the plainest tool that does the job. `line.startswith("#")`, `"fever" in line` and `text.split(",")` are clearer than any pattern. Reach for a regex when the text has a *shape* (digits, then a slash, then digits) rather than a fixed word.
        """),
        WALK("w-triage", "Pull the facts out of a triage line",
             r"""
             import re

             line = "08:05  Patient ID: QX-1043  BP 150/95  HR 102"
             time = line[:5]
             pid = re.search(r"qx-\d{4}", line, re.I)
             bp = re.search(r"BP:? (\d+)/(\d+)", line)
             high = int(bp.group(1)) >= 140
             print(time, pid.group().upper(), bp.groups(), high)
             """,
             {4: "Plain slicing is enough here: every note starts with a five-character time.",
              5: "A search gives a match object (shown in the table), or None if nothing matches. re.I ignores case.",
              6: "Two groups: one for each number of the blood pressure. `:?` allows an optional colon after BP.",
              7: "Groups give text. int() turns it into a number before comparing."},
             ask=[(7, "time", "Line 7 is next. What is `time`?")]),
        WORKED("k-dates", "Every date on a letter in day/month/year",
               """
               Letters must show dates as `dd/mm/yyyy`, but the clinic system writes `yyyy-mm-dd`. Rewrite every date in a text, and leave everything else alone.
               """,
               [(r"Describe the shape: four digits, a dash, two digits, a dash, two digits. Test it with findall first.",
                 "import re\n\ntext = \"Seen 2026-12-14. Review on 2026-12-21, not 2026-12-2.\"\nprint(re.findall(r\"\\d{4}-\\d{2}-\\d{2}\", text))"),
                (r"Put each part in a group, so the replacement can use them.",
                 "import re\n\ntext = \"Seen 2026-12-14. Review on 2026-12-21, not 2026-12-2.\"\nprint(re.findall(r\"(\\d{4})-(\\d{2})-(\\d{2})\", text))"),
                (r"re.sub with \3/\2/\1 swaps the parts. The broken date (one digit) does not fit the shape, so it is left for a person to check.",
                 "import re\n\ntext = \"Seen 2026-12-14. Review on 2026-12-21, not 2026-12-2.\"\nprint(re.sub(r\"(\\d{4})-(\\d{2})-(\\d{2})\", r\"\\3/\\2/\\1\", text))")]),
    ],
    [
        EX("ids", "Every patient ID, once",
           r"""
           Write `patient_ids(text)` that returns the patient IDs in `text`, each written `QX-` and four digits (in any case in the text), in upper case, without duplicates, sorted.

           For the triage notes it is `["QX-1043", "QX-1051", "QX-1060"]`.
           """,
           "import re\nfrom pathlib import Path\n\ndef patient_ids(text):\n    pass\n",
           r"""
           f = ns.get("patient_ids")
           from pathlib import Path
           T = Path("notes/triage.txt").read_text()
           check_eq("the triage notes", lambda: f(T), ["QX-1043", "QX-1051", "QX-1060"], "re.findall(r'qx-\\d{4}', text, re.I), then upper(), set(), sorted().")
           check_eq("no IDs", lambda: f("no id here"), [])
           check_eq("five digits is not an ID", lambda: f("QX-12345 and qx-0001"), ["QX-0001"], "Use \\b at both ends so QX-12345 does not count as QX-1234.")
           """,
           r"Pattern r'\bqx-\d{4}\b' with re.IGNORECASE; then sorted(set(x.upper() for x in found)).",
           r"""
           import re
           from pathlib import Path

           def patient_ids(text):
               found = re.findall(r"\bqx-\d{4}\b", text, re.IGNORECASE)
               return sorted(set([x.upper() for x in found]))
           """, files="notes"),
        EX("bp", "Read every blood pressure",
           r"""
           Write `bp_readings(text)` that returns every blood pressure in `text` as a list of `(systolic, diastolic)` pairs of **ints**, in order. Readings are written `BP 150/95`, `bp 118/76` or `BP: 160/100`.

           For the triage notes it is `[(150, 95), (118, 76), (160, 100), (138, 88)]`.
           """,
           "import re\nfrom pathlib import Path\n\ndef bp_readings(text):\n    pass\n",
           r"""
           f = ns.get("bp_readings")
           from pathlib import Path
           T = Path("notes/triage.txt").read_text()
           check_eq("the triage notes", lambda: f(T), [(150, 95), (118, 76), (160, 100), (138, 88)], "Two groups for the two numbers, re.I for 'bp', ':?' for the optional colon; convert with int().")
           check_eq("none", lambda: f("HR 70"), [])
           """,
           r"re.findall(r'bp:? (\d+)/(\d+)', text, re.I) gives string pairs; convert each with int().",
           r"""
           import re
           from pathlib import Path

           def bp_readings(text):
               pairs = re.findall(r"bp:? (\d+)/(\d+)", text, re.IGNORECASE)
               return [(int(a), int(b)) for a, b in pairs]
           """, files="notes"),
        EX("squash", "Tidy the notes",
           """
           Write `tidy(text)` that returns the text with every line stripped, every run of spaces inside a line turned into one space, and blank lines removed; lines joined by `\\n`, with no newline at the end.

           `tidy("  a   b \\n\\n c  ")` is `"a b\\nc"`.
           """,
           "def tidy(text):\n    pass\n",
           r"""
           f = ns.get("tidy")
           check_eq("small example", lambda: f("  a   b \n\n c  "), "a b\nc", "For each line: ' '.join(line.split()). Keep it only if it is not empty.")
           check_eq("tabs count as spaces", lambda: f("x\t\ty\n"), "x y")
           check_eq("empty", lambda: f(""), "")
           """,
           "lines = [' '.join(l.split()) for l in text.splitlines()]; then '\\n'.join of the non-empty ones.",
           """
           def tidy(text):
               lines = [" ".join(l.split()) for l in text.splitlines()]
               return "\\n".join([l for l in lines if l])
           """),
        EX("greedy", "Repair the greedy pattern",
           r"""
           This should print the diastolic number of each reading: `[95, 76, 100, 88]`. It crashes instead, because the second group swallows the rest of the line. Repair the pattern so it prints `[95, 76, 100, 88]`.
           """,
           r"""
           import re
           from pathlib import Path

           text = Path("notes/triage.txt").read_text()
           dia = [int(m.group(2)) for m in re.finditer(r"BP:? (\d+)/(.*)", text, re.I)]
           print(dia)
           """,
           r"""
           check_eq("prints the four diastolic numbers", lambda: out.strip(), "[95, 76, 100, 88]", "`.*` is greedy and takes everything to the end of the line. Ask for digits only.")
           """,
           r"Replace (.*) with (\d+).",
           r"""
           import re
           from pathlib import Path

           text = Path("notes/triage.txt").read_text()
           dia = [int(m.group(2)) for m in re.finditer(r"BP:? (\d+)/(\d+)", text, re.I)]
           print(dia)
           """, kind="fix", files="notes"),
        EX("flag", "Flag the high readings",
           r"""
           Write `high_bp(text)` that returns, for each line with a systolic of 140 or more, a string `"time ID sys/dia"`: the time is the first 5 characters, the ID in upper case or `"no ID"` when the line has none.

           For the triage notes it is `["08:05 QX-1043 150/95", "09:12 QX-1060 160/100"]`.
           """,
           "import re\nfrom pathlib import Path\n\ndef high_bp(text):\n    pass\n",
           r"""
           f = ns.get("high_bp")
           from pathlib import Path
           T = Path("notes/triage.txt").read_text()
           check_eq("the triage notes", lambda: f(T), ["08:05 QX-1043 150/95", "09:12 QX-1060 160/100"], "Line by line: search for the BP; skip lines without one or below 140; search for an ID.")
           check_eq("a high reading without an ID", lambda: f("11:00  BP 170/100  HR 80\n"), ["11:00 no ID 170/100"], "When the ID search gives None, use 'no ID'.")
           """,
           "For each line: bp = re.search(...); if not bp or int(bp.group(1)) < 140: continue. pid = re.search(...); label = pid.group().upper() if pid else 'no ID'.",
           r"""
           import re
           from pathlib import Path

           def high_bp(text):
               out = []
               for line in text.splitlines():
                   bp = re.search(r"bp:? (\d+)/(\d+)", line, re.I)
                   if not bp or int(bp.group(1)) < 140:
                       continue
                   pid = re.search(r"\bqx-\d{4}\b", line, re.I)
                   label = pid.group().upper() if pid else "no ID"
                   out.append(f"{line[:5]} {label} {bp.group(1)}/{bp.group(2)}")
               return out
           """, files="notes"),
    ],
    [
        PRED(r"""
        import re
        print(re.findall(r"\d+", "BP 150/95 HR 102"))
        """, "`\\d+` matches each run of digits. findall returns strings, not numbers.",
             {"[150, 95, 102]": "findall returns the matched TEXT: strings.", "['150/95', '102']": "`/` is not a digit, so it splits the runs."}, id="p0"),
        PRED(r"""
        import re
        m = re.search(r"(\d+)/(\d+)", "BP 150/95")
        print(m.group(), m.group(1), m.groups())
        """, "group() with no number is the whole match; group(1) the first bracket; groups() all of them as a tuple.", id="p1"),
        PRED(r"""
        import re
        print(re.search(r"qx", "QX-1043"))
        print(re.search(r"qx", "QX-1043", re.I).group())
        """, "Without re.I the lower-case pattern finds nothing: search returns None. With it, the match is the text as written in the line.",
             {"None\nqx": "group() gives the text that was matched, as it appears: QX."}, id="p2"),
        PRED(r"""
        import re
        print(re.sub(r"(\w+) (\w+)", r"\2 \1", "Saleh Omar"))
        """, "Two groups, swapped in the replacement.", id="p3"),
        PRED(r"""
        import re
        print(re.findall(r"<.*>", "<b>bold</b>"))
        print(re.findall(r"<.*?>", "<b>bold</b>"))
        """, "Greedy `.*` takes as much as it can: the whole text. Lazy `.*?` stops at the first `>`.",
             {"['<b>', '</b>']\n['<b>', '</b>']": "`.*` is greedy: the first pattern matches from the first < to the LAST >."}, id="p4"),
        PRED("""
        print(" ".join("  a\\t b \\n c ".split()))
        print("a,,b".split(","))
        """, "split() with no argument splits on runs of any whitespace and drops the ends. split(',') splits at every comma, so two commas leave an empty string between.",
             {"a b c\n['a', 'b']": "split(',') keeps the empty piece between two commas."}, id="p5"),
        PRED(r"""
        import re
        print(bool(re.search(r"^\d{4}$", "2026")), bool(re.search(r"^\d{4}$", "20261")))
        """, "^ and $ pin the pattern to the start and end: exactly four digits and nothing else.", id="p6"),
    ],
    [
        CARD("`re.search` vs `re.findall`?", "search: the first match object, or None. findall: a list of every match (the groups, if the pattern has any).", "c0"),
        CARD("What do `\\d`, `\\w`, `\\s` and `.` match?", "A digit; a letter, digit or underscore; whitespace; any character except a newline.", "c1"),
        CARD("What do `+`, `*`, `?` and `{4}` mean after a piece?", "One or more; zero or more; optional; exactly four.", "c2"),
        CARD("Why write patterns as `r\"...\"`?", "A raw string keeps every backslash. In a normal string `\\b` is a backspace, not a word boundary.", "c3"),
        CARD("How do you get the parts of a match?", "Brackets make groups: `m.group(1)`, `m.groups()`, or named: `(?P<name>...)` then `m[\"name\"]`.", "c4"),
        CARD("Greedy vs lazy?", "`.*` takes as much as it can; `.*?` as little. Better: say exactly what you want, like `\\d+`.", "c5"),
        CARD("Swap year-month-day to day/month/year?", "`re.sub(r\"(\\d{4})-(\\d{2})-(\\d{2})\", r\"\\3/\\2/\\1\", text)`", "c6"),
        CARD("Squash all runs of whitespace into single spaces?", "`\" \".join(text.split())`", "c7"),
    ],
    cheat=[
        ("\" \".join(s.split())", "squash whitespace"),
        ("import re", "regular expressions"),
        ("re.search(p, s)  re.findall(p, s)", "first match (or None); every match as a list"),
        ("re.sub(p, repl, s)", "replace every match; \\1 \\2 put groups back"),
        ("re.finditer(p, s)", "match objects, one by one"),
        ("\\d \\w \\s .  [A-Z] [^0-9]", "digit, word char, space, any; a set; not in a set"),
        ("+ * ? {4} {2,3}", "one+, zero+, optional, exactly 4, 2 to 3"),
        ("^ $ \\b", "start, end, word boundary"),
        ("( ) (?P<n> )  m.group(1)  m[\"n\"]", "groups and named groups"),
        ("re.I", "ignore case"),
        ("r\"...\"", "always write patterns as raw strings"),
    ],
)
