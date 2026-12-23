from dsl import *

CITY = city(
    "row05",
    opener="Lotte at number 27 teaches the whole street German, with a talking coat stand that corrects everyone. Lately it corrects people who are right.",
    scene="""
    The coat stand has a brass mouth and a slot for answers. Lotte hangs up her hat, and it says, in a bored voice: *Falsch.*

    "That was a hat," says Lotte. "It says *falsch* to everything since the clock stopped."

    NIT opens its back. Predict what it prints, then run it:

    ```
    wanted = "der Hut"
    for answer in ["der Hut", "Der Hut", "der  Hut"]:
        print(answer == wanted)
    ```

    "It wants every letter and every space to match," says NIT. "I admire that. But a capital at the start is manners, not a mistake. Teach it what to forgive, and be precise about it."
    """,
    jobs=[
        JOB("story", "stand", "What exactly was wrong?",
            """
            *Falsch* teaches nobody anything. Write `mark(answer, article, noun)` that returns:

            - `"richtig"` if article and noun are right
            - `"Artikel"` if only the article is wrong
            - `"Wort"` if the article is right but the noun is not
            - `"falsch"` otherwise, also when the answer is not exactly two words

            Capitals and extra spaces do not matter.
            """,
            "def mark(answer, article, noun):\n    pass\n",
            """
            f = ns.get("mark")
            check_eq("right", lambda: f(" Der  hut", "der", "Hut"), "richtig", "Tidy first: answer.lower().split() gives the words.")
            check_eq("the wrong article", lambda: f("die Hut", "der", "Hut"), "Artikel")
            check_eq("the wrong noun", lambda: f("der Hund", "der", "Hut"), "Wort")
            check_eq("both wrong", lambda: f("das Haus", "der", "Hut"), "falsch")
            check_eq("no article at all", lambda: f("Hut", "der", "Hut"), "falsch", "Check that there are exactly two words before you unpack them.")
            """,
            "`words = answer.lower().split()`; if `len(words) != 2` return falsch. Then two booleans: is the article right, is the noun right?",
            """
            def mark(answer, article, noun):
                words = answer.lower().split()
                if len(words) != 2:
                    return "falsch"
                a_ok = words[0] == article.lower()
                n_ok = words[1] == noun.lower()
                if a_ok and n_ok:
                    return "richtig"
                if n_ok:
                    return "Artikel"
                if a_ok:
                    return "Wort"
                return "falsch"
            """),
        JOB("repair", "onebox", "Repair the box that swallows words",
            """
            This should print `['Lampe', 'Uhr']`, the two `die` words. It prints only `['Uhr']`. Repair the line that forgets.
            """,
            """
            boxes = {}
            for article, noun in [("die", "Lampe"), ("der", "Hut"), ("die", "Uhr")]:
                boxes[article] = [noun]
            print(boxes["die"])
            """,
            """
            check_eq("both die words", lambda: out.strip(), "['Lampe', 'Uhr']", "= puts a brand new list there each time. You want to add to the old one.")
            check_eq("the der box too", lambda: ns["boxes"]["der"], ["Hut"])
            """,
            "`boxes.setdefault(article, []).append(noun)`",
            """
            boxes = {}
            for article, noun in [("die", "Lampe"), ("der", "Hut"), ("die", "Uhr")]:
                boxes.setdefault(article, []).append(noun)
            print(boxes["die"])
            """, kind="fix"),
    ],
    read=[
        READ("r-ending", "A rule that nearly always works",
             """
             for noun in ["Zeitung", "Wohnung", "Mädchen", "Freiheit"]:
                 if noun.endswith(("ung", "heit", "keit")):
                     print("die", noun)
                 elif noun.endswith("chen"):
                     print("das", noun)
             """,
             "`endswith` takes a tuple of endings and is True if any of them fits. German nouns in -ung, -heit and -keit are feminine, and those with the ending -chen are neuter: das Mädchen."),
    ],
    parsons=[
        PARSONS("p-hint", "A hint with holes",
                "Order the lines to print a hint for `Fenster` that shows the first letter only: `F______`. One line is a decoy.",
                ["noun = \"Fenster\"",
                 "hint = noun[0]",
                 "for letter in noun[1:]:",
                 "    hint += \"_\"",
                 "print(hint)"],
                """
                check("prints the hint", lambda: out.strip() == "F______")
                """,
                distractors=["for letter in noun:"]),
    ],
    teach=TEACH(
        "Explain why the drill tidies both the typed answer and the stored word, and what it must never tidy away.",
        "Two texts can mean the same and still differ in capitals, spaces or the way an umlaut is typed. If both sides go through the same tidy function, only real differences are left, and == works. Tidying only one side would make even perfect answers fail. The article must stay in the comparison, because der, die and das are the thing being learned.",
        points=[
            "same meaning, different spelling: capitals, spaces, ue for ü",
            "both sides go through the same function",
            "tidying one side breaks right answers",
            "the article is knowledge, so it stays strict",
        ]),
    terms=[
        TERM("normalise", "To bring different spellings of the same thing into one form before comparing them.", "`tidy(\"Der  Hut\") == tidy(\"der hut\")`", "Normalising only one side of the comparison.", q="What does it mean to normalise text, and on which side do you do it?", id="t-norm"),
        TERM("data shape", "The decision how one thing is stored: which parts, in which order, in what kind of container.", "`(article, noun, plural, english)`", "Changing the shape in the middle of the program, so half of it expects the old one.", card=False, id="t-shape"),
    ],
    nit_right=[
        "Correct. The coat stand has said *richtig* for the first time in years. It is considering a smile.",
        "Accepted. You forgave the keyboard and not the article. Lotte approves of both halves.",
    ],
)
