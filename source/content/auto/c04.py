from dsl import *

CITY = city(
    "au04",
    opener="Paperwork is the same letter with different details. I can fill a thousand of them without one typo, provided someone keeps the template and the data apart.",
    scene=r"""
    Behind the weighbridge is the Stamp Room: a press that prints a rest certificate for every belt worker who is off sick. Today it printed two certificates, and both of them are for Ari. Bel is not pleased.

    "It is the same machine as last year," Dov says. "Except somebody tidied the program."

    NIT reads the tidied program. Predict what it prints, then run it:

    ```
    template = "Certificate for {name}: rest {days} day(s)."
    people = [{"name": "Ari", "days": 2}, {"name": "Bel", "days": 1}]
    note = template
    for p in people:
        note = note.format(**p)
        print(note)
    ```

    NIT: "The first pass fills the template and keeps the result in `note`. The second pass fills `note` again, but it has no gaps left, so `format` changes nothing and Ari gets a second certificate. Fill the template, never the last letter. Keep the wording and the details apart, and the press stays honest." """,
    jobs=[
        JOB("story", "board", "The belt board",
            """
            The Stamp Room also prints a board for the foreman's wall. Write `board(rows)` that takes a list of dicts with `name`, `parcels` and `kg` and returns the board as one string, one line per row, lines joined with `"\\n"`:

            - a header line `Name      Parcels      kg`
            - for each row: the name left-aligned in 8, the parcels right-aligned in 9, the kg right-aligned in 8 with one decimal.

            So `{"name": "Dov", "parcels": 120, "kg": 340.25}` gives `Dov           120   340.2`. (Python rounds 340.25 to the even neighbour, 340.2.)
            """,
            "def board(rows):\n    pass\n",
            """
            f = ns.get("board")
            rows = [{"name": "Dov", "parcels": 120, "kg": 340.25}, {"name": "Bel", "parcels": 95, "kg": 88.0}]
            check_eq("the header line", lambda: f([]), "Name      Parcels      kg", "Return just the header when there are no rows.")
            check_eq("two rows", lambda: f(rows), "Name      Parcels      kg\\nDov           120   340.2\\nBel            95    88.0", "f'{r[\\"name\\"]:<8}{r[\\"parcels\\"]:>9}{r[\\"kg\\"]:>8.1f}'")
            check("every line is the same width", lambda: len(set(len(l) for l in f(rows).split("\\n"))) == 1)
            """,
            "Start a list with the header, append one f-string per row using :<8, :>9 and :>8.1f, then join with \\n.",
            """
            def board(rows):
                lines = ["Name      Parcels      kg"]
                for r in rows:
                    lines.append(f"{r['name']:<8}{r['parcels']:>9}{r['kg']:>8.1f}")
                return "\\n".join(lines)
            """),
        JOB("repair", "dollar", "Repair the overtime slip",
            """
            This should print `Bel: 3days of overtime, paid at 1.5 times.` It stops with a KeyError. Repair the template (the data is right).
            """,
            """
            from string import Template

            slip = Template("$name: $daysdays of overtime, paid at $rate times.")
            print(slip.substitute(name="Bel", days=3, rate=1.5))
            """,
            """
            check_eq("prints the slip", lambda: out.strip(), "Bel: 3days of overtime, paid at 1.5 times.", "A $name gap runs on for as long as there are letters: $daysdays asks for a value called daysdays. Use ${days} to end the gap.")
            """,
            "Write ${days}days so the gap's name stops after days.",
            """
            from string import Template

            slip = Template("$name: ${days}days of overtime, paid at $rate times.")
            print(slip.substitute(name="Bel", days=3, rate=1.5))
            """, kind="fix"),
    ],
    read=[
        READ("r1", "The Stamp Room log",
             """
             from string import Template
             t = Template("$who rests $days day(s) [$ward]")
             recs = [{"who": "Ari", "days": 1}, {"who": "Bel", "days": 2, "ward": "B2"}]
             for r in recs:
                 print(t.safe_substitute(r))
             print(f"{len(recs):03d} certificates, {sum(r['days'] for r in recs):.1f} days")
             """,
             "`safe_substitute` leaves Ari's missing `$ward` as written instead of failing. `03d` pads the count to three digits, and `.1f` shows the total days with one decimal: 3.0."),
    ],
    parsons=[
        PARSONS("p1", "One letter per worker",
                "Order the lines to print one letter per worker, filled from the SAME template each time: `Dear Ari, 2 day(s).` then `Dear Bel, 1 day(s).` Indentation is set. One decoy passes the dict without unpacking it.",
                ["template = \"Dear {name}, {days} day(s).\"",
                 "people = [{\"name\": \"Ari\", \"days\": 2}, {\"name\": \"Bel\", \"days\": 1}]",
                 "for p in people:",
                 "    letter = template.format(**p)",
                 "    print(letter)"],
                """
                check("prints both letters", lambda: out.strip() == "Dear Ari, 2 day(s).\\nDear Bel, 1 day(s).")
                """,
                distractors=["    letter = template.format(p)"]),
    ],
    teach=TEACH(
        "Explain why a program that prints medical certificates should use `Template.substitute` rather than `safe_substitute`, and what a template is for.",
        "A template keeps the fixed wording in one place with named gaps, and the details for each person come from data, so the wording is written once and each copy is filled the same way. `substitute` raises a KeyError if any gap has no value, so a record with a missing name or date stops the program instead of producing a certificate with a hole in it. `safe_substitute` would leave the gap text in place and print it anyway, which is fine for a draft but wrong for a document someone will rely on. Failing loudly on missing data is safer than printing a wrong certificate.",
        points=[
            "a template keeps the wording once, with named gaps filled from data",
            "substitute raises KeyError when a gap has no value",
            "safe_substitute leaves the gap in the text and carries on",
            "a certificate with a hole in it must never be printed",
            "failing loudly on missing data is the safer choice for real documents",
        ]),
    terms=[
        TERM("template", "Fixed text with named gaps, filled from data to make each copy.", "`Template(\"Dear $name\")`", "Filling the last filled copy instead of the template, so every copy is the first.", q="What is a template, and why keep it apart from the data?", id="t0"),
        TERM("format spec", "The part after the colon in `{value:spec}` that sets width, alignment, decimals and padding.", "`f\"{kg:>8.1f}\"`", "Expecting `.1f` to round 0.25 up: Python rounds halves to the even neighbour when the float allows.", id="t1"),
        TERM("dict unpacking", "`**d` in a call passes each key of a dict as a named value.", "`\"{name}\".format(**rec)`", "Passing `rec` without the stars, which gives one value and a KeyError.", q="What does `**rec` do inside `.format(...)`?", id="t2"),
        TERM("string.Template", "A template class with `$name` gaps; `substitute` fills all or raises KeyError, `safe_substitute` leaves missing gaps.", "`Template(\"$a and ${b}s\").substitute(a=1, b=2)`", "Writing `$namesuffix` when you mean `${name}suffix`.", id="t3"),
        TERM("slug", "A safe, readable name made of lower-case letters, digits and dashes, for files and web addresses.", "`omar-saleh.txt`", "", card=False, id="t4"),
        TERM("textwrap", "The module that wraps paragraphs to a width at spaces: `fill` gives a string, `wrap` a list of lines.", "`textwrap.fill(p, 60)`", "Wrapping a whole document at once, which merges its paragraphs.", card=False, id="t5"),
    ],
    nit_right=[
        "Correct. Same template, fresh details, every time. Ari has only the one certificate now.",
        "Accepted. You used `${days}`, which shows respect for where a name ends.",
        "Right. Every column lines up. The foreman may stop squinting.",
    ],
)
