from dsl import *

BACK = '''from datetime import date, timedelta

def back_on(seen, days):
    """The day after the rest ends, as dd/mm/yyyy. (Dates get their own lesson: this is a ready-made helper.)"""
    d = date.fromisoformat(seen) + timedelta(days=int(days))
    return d.strftime("%d/%m/%Y")
'''

LESSON = lesson(
    "au04", "auto", 4, "Templates and paperwork", 45,
    """
    Paperwork is the same letter with different details. Fill templates from records, one file per person, wrapped and safely named.
    """,
    [
        "Format values in text with f-strings and format specs",
        "Fill a template from a dict with str.format(**d) and string.Template",
        "Turn the lines of a simple table into one dict per record",
        "Write one output file per record with a safe file name",
        "Wrap long paragraphs to a width with textwrap",
    ],
    [
        H("The same letter, different details"),
        P("""
        A sick note, a referral, a fitness certificate: the wording stays and the details change. Write the wording once as a **template** with gaps, keep the details as **data**, and let the program fill one copy per person. No copy-paste slips, and changing the wording means changing one file.
        """),
        H("Formatting values"),
        P("""
        You know f-strings from the Workshop. A **format spec** after a colon controls how a value looks: decimals, padding, alignment, thousands separators.
        """),
        CODE("""
        name, days, fee = "Omar Saleh", 2, 1250.5
        print(f"{name} rests {days} day(s)")
        print(f"|{name:<12}|{days:>3}|{fee:>10,.2f}|")
        print(f"Ref {7:04d}")
        """),
        NOTE("model", """
        Inside `{...:spec}`: `<` `>` `^` align left, right or centre in a width; `.2f` two decimals; `,` thousands separator; `04d` pad a whole number with zeros to 4 digits.
        """),
        H("Templates from data: str.format and **"),
        P("""
        A template written with `{name}` gaps can be filled later with `.format(...)`. When the details are already in a dict, `**record` unpacks it into named values: each key fills the gap of the same name.
        """),
        CODE("""
        letter = "Dear {name}, your review is on {date}."
        record = {"name": "Lina Haddad", "date": "21/12/2026"}
        print(letter.format(**record))
        print(letter.format(name="Yousef", date="today"))
        """),
        NOTE("trap", """
        `letter.format(record)` without the stars passes the whole dict as ONE value, so `{name}` has nothing to fill it and you get a KeyError. Templates that come from a file or from colleagues also may contain other braces `{ }`; for those, use `string.Template`.
        """),
        H("string.Template: $gaps"),
        P("""
        `string.Template` marks gaps with `$name` (or `${name}` when a letter follows straight after), so braces in the text are left alone. `substitute(record)` fills every gap and raises a KeyError if one is missing: good, because a certificate with a blank name should not be printed. `safe_substitute` leaves unfilled gaps as they are, for drafts.
        """),
        CODE("""
        from string import Template
        from pathlib import Path

        t = Template(Path("templates/sick_note.txt").read_text())
        rec = {"name": "Omar Saleh", "date": "14/12/2026", "reason": "acute gastroenteritis", "days": 2, "back": "16/12/2026"}
        print(t.substitute(rec))
        print(t.safe_substitute({"name": "Draft"})[:60])
        """, files="clinic"),
        H("Records from a simple table"),
        P("""
        The details come from a table: a header line, then one line per person. For a table with no commas inside the values, split each line at the commas and pair the header names with the values using `zip`: `dict(zip(header, values))` gives one dict per record. (Lesson 5 brings the `csv` module, which also handles commas and quotes inside values.)
        """),
        CODE("""
        from pathlib import Path

        lines = Path("records/sick_notes.csv").read_text().splitlines()
        header = lines[0].split(",")
        records = [dict(zip(header, line.split(","))) for line in lines[1:]]
        print(header)
        print(records[0])
        print([r["name"] for r in records])
        """, files="clinic"),
        H("One file per record, safely named"),
        P("""
        Each certificate gets its own file. A person's name makes a poor file name as it is: spaces, capitals and odd characters cause trouble on some systems. A **slug** keeps only lower-case letters, digits and dashes: `Omar Saleh` becomes `omar-saleh`.
        """),
        CODE(r"""
        import re

        def slug(text):
            text = text.lower().strip()
            text = re.sub(r"[^a-z0-9]+", "-", text)
            return text.strip("-")

        print(slug("Omar Saleh"), slug("  Dr. Lina  Haddad! "), slug("Yousef_Karim 2"))
        """),
        H("Wrapping long text"),
        P("""
        `textwrap.fill(text, width)` breaks a paragraph into lines no longer than `width`, at spaces. `textwrap.wrap` gives the lines as a list. Wrap each paragraph separately, or the blank lines between paragraphs are lost.
        """),
        CODE("""
        import textwrap

        p = "This is to certify that the patient was examined today and is advised to rest at home before returning to normal duties."
        print(textwrap.fill(p, 40))
        print(len(textwrap.wrap(p, 40)), "lines")
        """),
        WALK("w-notes", "From a table to three certificates",
             BACK + '''
from string import Template
from pathlib import Path

t = Template(Path("templates/sick_note.txt").read_text())
lines = Path("records/sick_notes.csv").read_text().splitlines()
header = lines[0].split(",")
for line in lines[1:]:
    rec = dict(zip(header, line.split(",")))
    rec["back"] = back_on(rec["date"], rec["days"])
    out = Path("out") / (rec["name"].lower().replace(" ", "-") + ".txt")
    out.write_text(t.substitute(rec))
print(sorted(p.name for p in Path("out").iterdir()))
''',
             {11: "The template is read once, before the loop.",
              13: "The header names the columns: name, date, days, reason.",
              15: "zip pairs each header name with the value in the same position; dict makes a record. Watch the dict box.",
              16: "The template has a $back gap that the table does not have: the program works it out and adds it to the record.",
              18: "One file per person. substitute fills every gap, or fails loudly if one is missing."},
             ask=[(16, "rec", "First pass, line 16 is next. What is `rec`?")],
             files="clinic"),
        WORKED("k-referral", "A referral letter with a wrapped reason",
               """
               Fill a short referral from a record and wrap its long reason to 50 characters, keeping the greeting and the signature on their own lines.
               """,
               [("Keep the fixed parts in a Template and the details in a dict.",
                 "from string import Template\n\nt = Template(\"Dear $to,\\n\\n$body\\n\\nRegards,\\n$doctor\")\nrec = {\"to\": \"Cardiology\", \"doctor\": \"Dr. Sara\", \"body\": \"I would be grateful if you could see Mr Omar Saleh, 54, with exertional chest tightness for two weeks and a borderline exercise test.\"}"),
                ("Wrap only the body, before filling: the template's own line breaks stay where they are.",
                 "import textwrap\nfrom string import Template\n\nt = Template(\"Dear $to,\\n\\n$body\\n\\nRegards,\\n$doctor\")\nrec = {\"to\": \"Cardiology\", \"doctor\": \"Dr. Sara\", \"body\": \"I would be grateful if you could see Mr Omar Saleh, 54, with exertional chest tightness for two weeks and a borderline exercise test.\"}\nrec[\"body\"] = textwrap.fill(rec[\"body\"], 50)"),
                ("Fill it. substitute would stop with a KeyError if any gap had no value.",
                 "import textwrap\nfrom string import Template\n\nt = Template(\"Dear $to,\\n\\n$body\\n\\nRegards,\\n$doctor\")\nrec = {\"to\": \"Cardiology\", \"doctor\": \"Dr. Sara\", \"body\": \"I would be grateful if you could see Mr Omar Saleh, 54, with exertional chest tightness for two weeks and a borderline exercise test.\"}\nrec[\"body\"] = textwrap.fill(rec[\"body\"], 50)\nprint(t.substitute(rec))")]),
    ],
    [
        EX("fill", "Fill a template",
           """
           Write `fill(template_text, record)` that fills a `$name`-style template from a dict and returns the text. If a gap has no value in the record, it must raise a `KeyError` (a certificate with a gap must never be printed).

           `fill("Rest $days day(s), $name.", {"name": "Lina", "days": 1})` is `"Rest 1 day(s), Lina."`.
           """,
           "from string import Template\n\ndef fill(template_text, record):\n    pass\n",
           """
           f = ns.get("fill")
           check_eq("small template", lambda: f("Rest $days day(s), $name.", {"name": "Lina", "days": 1}), "Rest 1 day(s), Lina.", "Template(template_text).substitute(record)")
           def missing():
               try:
                   f("Dear $name, $date", {"name": "x"})
               except KeyError:
                   return "KeyError"
               return "no error"
           check_eq("a missing value raises KeyError", missing, "KeyError", "Use substitute, not safe_substitute.")
           check_eq("braces in the text are left alone", lambda: f("{draft} $x", {"x": "ok"}), "{draft} ok")
           """,
           "return Template(template_text).substitute(record)",
           """
           from string import Template

           def fill(template_text, record):
               return Template(template_text).substitute(record)
           """),
        EX("slug", "A safe file name",
           r"""
           Write `slug(text)` that lowers the text, turns every run of characters that are not `a`-`z` or `0`-`9` into one `-`, and removes `-` from both ends.

           `slug("  Dr. Lina  Haddad! ")` is `"dr-lina-haddad"`.
           """,
           "import re\n\ndef slug(text):\n    pass\n",
           r"""
           f = ns.get("slug")
           check_eq("a name", lambda: f("Omar Saleh"), "omar-saleh")
           check_eq("punctuation and spaces", lambda: f("  Dr. Lina  Haddad! "), "dr-lina-haddad", "re.sub(r'[^a-z0-9]+', '-', text.lower()), then strip('-').")
           check_eq("underscores and digits", lambda: f("Yousef_Karim 2"), "yousef-karim-2")
           check_eq("nothing usable", lambda: f("!!!"), "")
           """,
           r"re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')",
           r"""
           import re

           def slug(text):
               return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
           """),
        EX("make", "Every certificate, one file each",
           """
           Using the practice clinic folder, write `make_notes()` that reads `records/sick_notes.csv` and `templates/sick_note.txt`, fills the template for every record (the `$back` gap comes from the `back_on` helper in the code), writes each certificate to `out/<slug of the name>.txt`, and returns the sorted list of file names written.

           It returns `["lina-haddad.txt", "omar-saleh.txt", "yousef-karim.txt"]`.
           """,
           BACK + "\nimport re\nfrom string import Template\nfrom pathlib import Path\n\ndef make_notes():\n    pass\n",
           """
           f = ns.get("make_notes")
           check_eq("three files", lambda: f(), ["lina-haddad.txt", "omar-saleh.txt", "yousef-karim.txt"], "One file per record, named by the slug of the name.")
           check("Omar's certificate is filled in", lambda: "Omar Saleh was seen on 2026-12-14 with acute gastroenteritis" in files.get("out/omar-saleh.txt", "") and "returning to work on 16/12/2026" in files.get("out/omar-saleh.txt", ""), "rec['back'] = back_on(rec['date'], rec['days']) before filling.")
           check("no gaps left anywhere", lambda: not [k for k in files if k.startswith("out/") and "$" in files[k]], "substitute fills every gap.")
           """,
           "Read the header, build each record with dict(zip(header, line.split(','))), add rec['back'], fill with Template(...).substitute(rec), write to Path('out') / (slug + '.txt').",
           BACK + '''
import re
from string import Template
from pathlib import Path

def make_notes():
    t = Template(Path("templates/sick_note.txt").read_text())
    lines = Path("records/sick_notes.csv").read_text().splitlines()
    header = lines[0].split(",")
    names = []
    for line in lines[1:]:
        rec = dict(zip(header, line.split(",")))
        rec["back"] = back_on(rec["date"], rec["days"])
        name = re.sub(r"[^a-z0-9]+", "-", rec["name"].lower()).strip("-") + ".txt"
        (Path("out") / name).write_text(t.substitute(rec))
        names.append(name)
    return sorted(names)
''', files="clinic"),
        EX("stars", "Repair the greeting",
           """
           This should print `Dear Lina Haddad, your review is on 21/12/2026.` and crashes with a KeyError. Repair it without changing the template or the dict.
           """,
           """
           letter = "Dear {name}, your review is on {date}."
           record = {"name": "Lina Haddad", "date": "21/12/2026"}
           print(letter.format(record))
           """,
           """
           check_eq("prints the letter", lambda: out.strip(), "Dear Lina Haddad, your review is on 21/12/2026.", "format(record) passes the dict as one value. Unpack it into named values.")
           """,
           "letter.format(**record)",
           """
           letter = "Dear {name}, your review is on {date}."
           record = {"name": "Lina Haddad", "date": "21/12/2026"}
           print(letter.format(**record))
           """, kind="fix"),
        EX("wrap", "Wrap every paragraph",
           """
           Write `wrap_paragraphs(text, width)` that wraps each paragraph of `text` to `width` with `textwrap.fill`, where paragraphs are separated by a blank line, and keeps exactly one blank line between them in the result.

           `wrap_paragraphs("aa bb cc\\n\\ndd ee", 5)` is `"aa bb\\ncc\\n\\ndd ee"`.
           """,
           "import textwrap\n\ndef wrap_paragraphs(text, width):\n    pass\n",
           """
           f = ns.get("wrap_paragraphs")
           check_eq("two paragraphs", lambda: f("aa bb cc\\n\\ndd ee", 5), "aa bb\\ncc\\n\\ndd ee", "text.split('\\n\\n'), fill each, join with '\\n\\n'.")
           check_eq("one long paragraph", lambda: f("one two three four", 9), "one two\\nthree\\nfour")
           check_eq("lines inside a paragraph are rejoined", lambda: f("a\\nb c\\n\\nd", 10), "a b c\\n\\nd", "fill treats single newlines as spaces.")
           """,
           "'\\n\\n'.join(textwrap.fill(p, width) for p in text.split('\\n\\n')): use a list comprehension inside join.",
           """
           import textwrap

           def wrap_paragraphs(text, width):
               parts = text.split("\\n\\n")
               return "\\n\\n".join([textwrap.fill(p, width) for p in parts])
           """),
    ],
    [
        PRED("""
        print(f"[{'ab':<4}][{'ab':>4}][{3.14159:.2f}][{42:05d}]")
        """, "`<4` pads on the right to width 4, `>4` on the left; `.2f` rounds to two decimals; `05d` pads with zeros to 5 digits.", id="p0"),
        PRED("""
        rec = {"name": "Lina", "days": 2}
        print("{name}: {days}".format(**rec))
        print("{days} days".format(**rec, ward="B2"))
        """, "`**rec` unpacks the dict into named values. Extra named values that the template does not use are ignored.", id="p1"),
        PRED("""
        from string import Template
        t = Template("$name owes ${amount}SAR")
        print(t.safe_substitute(name="Dov"))
        print(t.substitute(name="Dov", amount=12))
        """, "safe_substitute leaves a missing gap as written. `${amount}` lets letters follow the gap directly.",
             {"Dov owes SAR\nDov owes 12SAR": "safe_substitute keeps the unfilled gap as `${amount}`, it does not delete it."}, id="p2"),
        PRED("""
        header = ["name", "days"]
        row = "Omar,2".split(",")
        rec = dict(zip(header, row))
        print(rec, type(rec["days"]).__name__)
        """, "zip pairs header names with values in order. Values split from text are always strings until you convert them.",
             {"{'name': 'Omar', 'days': 2} int": "split gives strings: '2', not 2."}, id="p3"),
        PRED(r"""
        import re
        print(re.sub(r"[^a-z0-9]+", "-", "Dr. Sara A. Ali".lower()).strip("-"))
        """, "Each run of characters that are not letters or digits (here a dot and a space together) becomes ONE dash; strip removes any dash left at either end.", id="p4"),
        PRED("""
        import textwrap
        print(textwrap.wrap("one two three four five", 10))
        """, "wrap breaks at spaces so that no line is longer than 10 characters.", id="p5"),
    ],
    [
        CARD("What does `{x:>8.2f}` do in an f-string?", "Right-align in a width of 8, two decimals.", "c0"),
        CARD("Fill `\"Dear {name}\"` from a dict `rec`?", "`\"Dear {name}\".format(**rec)` (the stars unpack the dict).", "c1"),
        CARD("`Template.substitute` vs `safe_substitute`?", "substitute raises KeyError for a missing gap; safe_substitute leaves the gap as written.", "c2"),
        CARD("When is string.Template better than str.format?", "When the text may contain other braces, or comes from a file or another person.", "c3"),
        CARD("One dict per row of a simple table?", "`dict(zip(header, line.split(\",\")))`", "c4"),
        CARD("What is a slug?", "A safe name made of lower-case letters, digits and dashes: `Omar Saleh` → `omar-saleh`.", "c5"),
        CARD("Wrap a paragraph to 60 characters?", "`textwrap.fill(text, 60)` (or `textwrap.wrap` for a list of lines).", "c6"),
    ],
    cheat=[
        ("f\"{x:<10}\" f\"{x:>10}\" f\"{x:^10}\"", "align left, right, centre in 10"),
        ("f\"{x:.2f}\" f\"{n:,}\" f\"{n:04d}\"", "2 decimals; thousands commas; zero-pad"),
        ("\"Dear {name}\".format(**rec)", "fill named gaps from a dict"),
        ("from string import Template", "$name gaps; braces left alone"),
        ("Template(t).substitute(rec)", "fill every gap or raise KeyError"),
        ("Template(t).safe_substitute(rec)", "leave missing gaps as they are"),
        ("dict(zip(header, values))", "one record from a row"),
        ("re.sub(r\"[^a-z0-9]+\", \"-\", s.lower()).strip(\"-\")", "a slug for a file name"),
        ("textwrap.fill(p, 60)", "wrap a paragraph"),
    ],
)
