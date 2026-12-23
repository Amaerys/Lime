from dsl import *

CITY = city(
    "au03",
    opener="Labels are written by people, and people abbreviate, misspell and add colons wherever they like. A pattern can be more forgiving than I am. Only slightly.",
    scene=r"""
    At the weighbridge a label reader is supposed to read each parcel's tag, `CW-` and three digits, then a weight and a destination. It has been reading nothing at all since Thursday. Dov holds up a tag: `cw-207  4.5kg -> Chute 3`.

    "It worked when the tags were neat," he says. "Then the new clerk started writing them in lower case, with any number of spaces."

    NIT reads the reader's program. Predict what it prints, then run it:

    ```
    import re
    tag = "cw-207  4.5kg -> Chute 3"
    print(re.findall("\bCW-\d{3}\b", tag))
    print(re.findall(r"\bCW-\d{3}\b", tag))
    print(re.findall(r"\bcw-\d{3}\b", tag, re.I))
    ```

    NIT: "Three faults in two characters. Without the `r`, `\b` is a backspace, not a word boundary. With the `r`, upper-case `CW` meets a lower-case tag. Only the third line asks properly." """,
    jobs=[
        JOB("story", "label", "Read a parcel label",
            r"""
            Write `read_label(tag)` that returns a dict `{"code": ..., "kg": ..., "chute": ...}` from a tag like `"cw-207  4.5kg -> Chute 3"`: the code in upper case (`"CW-207"`), the weight as a float (`4.5`), the chute as an int (`3`). Spaces vary, case varies, the `kg` may be `KG`, and the weight may have no decimals. Return `None` if any part is missing.
            """,
            "import re\n\ndef read_label(tag):\n    pass\n",
            r"""
            f = ns.get("read_label")
            check_eq("a neat tag", lambda: f("CW-101 2.0kg -> Chute 1"), {"code": "CW-101", "kg": 2.0, "chute": 1})
            check_eq("a messy tag", lambda: f("cw-207  4.5KG->chute   3"), {"code": "CW-207", "kg": 4.5, "chute": 3}, "Allow any spaces: \\s* around the arrow, and re.I for the case.")
            check_eq("a whole-number weight", lambda: f("CW-300 12kg -> Chute 4"), {"code": "CW-300", "kg": 12.0, "chute": 4}, "Make the decimal part optional: \\d+(\\.\\d+)?")
            check_eq("no chute: None", lambda: f("CW-300 12kg"), None, "If re.search gives None, return None.")
            """,
            r"One pattern with three groups: r'(cw-\d{3})\s+(\d+(?:\.\d+)?)\s*kg\s*->\s*chute\s*(\d+)' and re.I.",
            r"""
            import re

            def read_label(tag):
                m = re.search(r"(cw-\d{3})\s+(\d+(?:\.\d+)?)\s*kg\s*->\s*chute\s*(\d+)", tag, re.I)
                if not m:
                    return None
                return {"code": m.group(1).upper(), "kg": float(m.group(2)), "chute": int(m.group(3))}
            """),
        JOB("repair", "rawfix", "Repair the code counter",
            r"""
            This should count the parcel codes on the manifest and print `3`. It prints `0`. Repair it (the pattern is right in every way but one).
            """,
            r"""
            import re

            manifest = "CW-101 in, CW-207 in, CW-3000 rejected, CW-300 in"
            codes = re.findall("\bCW-\d{3}\b", manifest)
            print(len(codes))
            """,
            r"""
            check_eq("prints 3", lambda: out.strip(), "3", "In a normal string \\b is a backspace character. Make the pattern a raw string.")
            """,
            r"Add r in front of the pattern's quotes.",
            r"""
            import re

            manifest = "CW-101 in, CW-207 in, CW-3000 rejected, CW-300 in"
            codes = re.findall(r"\bCW-\d{3}\b", manifest)
            print(len(codes))
            """, kind="fix"),
    ],
    read=[
        READ("r1", "The weighbridge report",
             r"""
             import re
             tags = ["CW-101 2kg", "cw-207 4.5kg", "CW-12 1kg", "CW-300 12KG"]
             good = [t for t in tags if re.match(r"cw-\d{3}\b", t, re.I)]
             kgs = [float(re.search(r"([\d.]+)kg", t, re.I).group(1)) for t in good]
             print(len(good), sum(kgs))
             print(re.sub(r"(?i)cw-(\d+)", r"#\1", tags[1]))
             """,
             "`re.match` only matches at the start. `CW-12` has two digits, so it fails `\\d{3}`. The three good weights add to 18.5. `(?i)` inside a pattern switches on ignore-case, and the replacement keeps only the number after a #."),
    ],
    parsons=[
        PARSONS("p1", "A cleaning pipeline",
                "Order the lines to tidy every tag (squash spaces, upper case) and print the list: `['CW-101 2KG', 'CW-207 4.5KG']`. Indentation is set. One decoy throws the cleaned text away.",
                ["tags = [\"  cw-101   2kg \", \"CW-207\\t4.5kg\"]", "clean = []", "for t in tags:", "    t = \" \".join(t.split()).upper()", "    clean.append(t)", "print(clean)"],
                """
                check("prints the cleaned tags", lambda: out.strip() == "['CW-101 2KG', 'CW-207 4.5KG']")
                """,
                distractors=["    \" \".join(t.split()).upper()"]),
    ],
    teach=TEACH(
        "Explain what a group in a regular expression is and how you would use groups to turn `2026-12-14` into `14/12/2026`.",
        "Brackets in a pattern make a group: when the pattern matches, each group remembers the part of the text that its piece matched. `(\\d{4})-(\\d{2})-(\\d{2})` has three groups: the year, the month and the day. In `re.sub`, the replacement can put the groups back in any order with `\\1`, `\\2`, `\\3`, so `r\"\\3/\\2/\\1\"` writes day, month, year. In Python code, `m.group(1)` gives a group's text after `re.search`.",
        points=[
            "brackets make a group; each remembers the text its part matched",
            "the date pattern has three groups: year, month, day",
            "in re.sub the replacement refers to groups as \\1, \\2, \\3",
            "\\3/\\2/\\1 reorders them to day/month/year",
            "after re.search, m.group(n) gives a group's text",
        ]),
    terms=[
        TERM("regular expression", "A pattern that describes the shape of text, used to search, extract and replace. In Python, the `re` module.", "`r\"QX-\\d{4}\"`", "Using a regex where `in` or `startswith` would be clearer.", id="t0"),
        TERM("raw string", "A string literal with `r` in front, where backslashes are kept as typed. Every regex pattern should be one.", "`r\"\\bCW-\\d{3}\\b\"`", "Writing `\"\\b\"`, which is a backspace character.", q="Why should a regex pattern be a raw string?", id="t1"),
        TERM("character class", "A set of characters that one position may be: `[0-9]`, `[A-Z]`, `[^ ]`, or a shorthand like `\\d`, `\\w`, `\\s`.", "`[A-Z]{2}\\d{4}`", "", card=False, id="t2"),
        TERM("quantifier", "Says how many of the previous piece: `+` one or more, `*` zero or more, `?` optional, `{n}` exactly n.", "`\\d+`", "Forgetting that `*` also matches nothing at all.", card=False, id="t3"),
        TERM("group", "A part of a pattern in brackets; the match remembers what it matched.", "`m.group(1)` after `re.search(r\"(\\d+)/(\\d+)\", s)`", "Counting groups from 0: group(0) is the whole match.", q="What does m.group(0) give, and what does m.group(1) give?", id="t4"),
        TERM("anchor", "A position, not a character: `^` start, `$` end, `\\b` word boundary.", "`^\\d{4}$` is exactly four digits.", "", card=False, id="t5"),
        TERM("greedy", "Quantifiers take as many characters as they can, then give back only what is needed to match. `*?` and `+?` are the lazy versions.", "`<.*>` on `<b>x</b>` matches all of it.", "Using `.*` between two markers and capturing far too much.", id="t6"),
        TERM("re.IGNORECASE", "A flag that makes letters match in either case. Short name `re.I`; inline `(?i)`.", "`re.findall(r\"qx\", s, re.I)`", "", card=False, id="t7"),
    ],
    nit_right=[
        "Correct. A raw string: every backslash means what you typed. I have filed that under relief.",
        "Accepted. `\\d+` instead of `.*`: you asked for digits and got digits.",
        "Right. Four groups would have been showing off. Three was exactly enough.",
    ],
)
