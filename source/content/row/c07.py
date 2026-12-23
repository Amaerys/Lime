from dsl import *

CITY = city(
    "row07",
    opener="Grandmother Pim keeps the whole street's address book in a flour tin, on the backs of envelopes. The parcel boy would like a table, please.",
    scene="""
    The flour tin at number 38 holds forty years of envelopes. Some use commas, some use slashes, one is mostly jam. The parcel boy has tried to feed them to the sorting helper.

    Predict what the helper prints, then run it:

    ```
    line = "Pim ; 38; blue door"
    print(line.split(","))
    print(len(line.split(",")))
    ```

    "One part," says the boy. "It thinks the whole envelope is a name."

    "It split at commas, and there are none," says NIT. "Nothing went wrong, so nothing complained. That is the most dangerous kind of wrong. First make the separators agree, then split, then *count the parts*."
    """,
    jobs=[
        JOB("story", "envelopes", "The street list",
            """
            Write `street(envelopes)` that reads lines of name, house number and door colour, separated by `,` or `;`, and returns the names **in order of house number**. Lines that do not have exactly three parts, or whose number is not a whole number, are left out.

            `street(["Pim ; 38; blue", "Orla, 9, red", "jam"])` is `["Orla", "Pim"]`.
            """,
            "def street(envelopes):\n    pass\n",
            """
            f = ns.get("street")
            check_eq("two good envelopes", lambda: f(["Pim ; 38; blue", "Orla, 9, red", "jam"]), ["Orla", "Pim"], "Make ; into a comma, split, strip, check for three parts.")
            check_eq("9 comes before 14 and 101", lambda: f(["A,101,red", "B,14,red", "C,9,red"]), ["C", "B", "A"], "Sorted as text, '101' comes before '14' and '9' comes last. Turn the number into an int.")
            check_eq("a number that is not one", lambda: f(["Eva, ten, green"]), [])
            """,
            "Collect pairs `(int(number), name)`, sort them, then keep the names.",
            """
            def street(envelopes):
                found = []
                for line in envelopes:
                    parts = [p.strip() for p in line.replace(";", ",").split(",")]
                    if len(parts) != 3 or not parts[1].isdigit():
                        continue
                    found.append((int(parts[1]), parts[0]))
                return [name for number, name in sorted(found)]
            """),
        JOB("repair", "crooked", "Repair the crooked table",
            """
            The columns should line up. The program should print:

            ```
            ink      5
            pencil  12
            ```

            It guesses the width instead of measuring it. Repair it.
            """,
            """
            rows = [("ink", 5), ("pencil", 12)]
            for name, n in rows:
                print(name + "    " + str(n))
            """,
            """
            check_eq("two straight columns", lambda: out.rstrip("\\n").split("\\n"), ["ink      5", "pencil  12"], "Longest name plus two spaces, then the number right-aligned in 2 characters.")
            def longer():
                n2, o2 = rerun('rows = [("ink", 5), ("pencil", 12)]', 'rows = [("cup", 7), ("teaspoon", 10)]')
                return o2.rstrip("\\n").split("\\n")
            check_eq("also with a longer name", longer, ["cup        7", "teaspoon  10"], "Measure the longest name with max(len(...)).")
            """,
            "`w = max(len(name) for name, n in rows)`, then `name.ljust(w) + \"  \" + str(n).rjust(2)`.",
            """
            rows = [("ink", 5), ("pencil", 12)]
            w = max(len(name) for name, n in rows)
            for name, n in rows:
                print(name.ljust(w) + "  " + str(n).rjust(2))
            """, kind="fix"),
    ],
    read=[
        READ("r-count", "Counting what is there",
             """
             text = "red; blue , red|green;blue;red"
             for mark in ";|":
                 text = text.replace(mark, ",")
             count = {}
             for c in text.split(","):
                 c = c.strip()
                 count[c] = count.get(c, 0) + 1
             print(sorted(count.items(), key=lambda p: -p[1]))
             """,
             "A string can be looped over too, so `\";|\"` gives the two marks. After cleaning there are 3 red, 2 blue and 1 green. The minus sign in the key puts the biggest count first."),
    ],
    parsons=[
        PARSONS("p-column", "Just the second column",
                "Order the lines to print the numbers as a list of ints: `[38, 9]`. One line is a decoy that keeps them as text.",
                ["text = \"Pim, 38\\nOrla, 9\"",
                 "numbers = []",
                 "for line in text.split(\"\\n\"):",
                 "    name, number = line.split(\",\")",
                 "    numbers.append(int(number))",
                 "print(numbers)"],
                """
                check("prints [38, 9]", lambda: out.strip() == "[38, 9]")
                """,
                distractors=["    numbers.append(number)"]),
    ],
    teach=TEACH(
        "Explain to the parcel boy why the helper did not complain about the envelope, and why that is worse than an error.",
        "The helper split the line at commas. There was no comma, so split gave back one part: the whole line. That is allowed, so there was no error, and the wrong name travelled on into the list. An error would have stopped at the right place and said so. The repair is to make all separators the same, split, and then check that there are exactly three parts. Lines that fail the check go into a separate list with their line number, so a person can look at them.",
        points=[
            "split without a match returns the whole line as one part",
            "no error is raised, so the mistake travels on",
            "make the separators agree, then split, then count the parts",
            "keep the bad lines aside with their numbers",
        ]),
    terms=[
        TERM("separator", "The character that stands between the fields of a line.", "`,` in `tea,12`", "Trusting that everybody used the same one.", card=False, id="t-sep"),
        TERM("silent failure", "The program goes on with a wrong value and says nothing. Harder to find than an error, because the damage shows up somewhere else.", "`\"a;b\".split(\",\")` gives one part", "Catching every exception and doing nothing with it.", q="What is a silent failure, and why is it worse than an error?", id="t-silent"),
    ],
    nit_right=[
        "Correct. Forty years of envelopes, in one straight table. The jam has been filed separately, with its line number.",
        "Accepted. You counted the parts before you trusted them. I do the same with biscuits.",
    ],
)
