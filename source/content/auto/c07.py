from dsl import *

CITY = city(
    "au07",
    opener="The Works trains its apprentices with cards: belt speeds, chute codes, which lever stops what. Somebody once typed them all by hand. Somebody once also lost the last one.",
    scene=r"""
    Up in the Training Loft, a card press turns Dov's safety notes into revision cards for new apprentices. This year's apprentices know the belt speed perfectly and have no idea where the stop button is.

    "The stop button is the last card," Dov says, a little pale. "It was in the notes. I checked."

    NIT reads the card press. Predict what it prints, then run it:

    ```
    lines = ["Q: Belt speed?", "A: 2 m/s", "Q: Stop button?", "A: red, by the chute"]
    cards, q, a = [], None, None
    for line in lines:
        if line.startswith("Q:"):
            if q:
                cards.append((q, a))
            q = line[3:]
        else:
            a = line[3:]
    print(cards)
    ```

    NIT: "The press stores a card only when the NEXT question arrives. The last question has no next one, so its card is never stored. Store a card when its answer arrives, and the state is simpler too. Also: perhaps teach the stop button first." """,
    jobs=[
        JOB("story", "decks", "One deck per section",
            """
            Dov's notes have headings: a line starting `# ` names the deck for the cards under it. Write `split_decks(text)` that returns a dict of deck name → list of `(question, answer)` pairs, in order. Cards before any heading go in a deck called `"General"`. Use the same Q:/A: rules as `parse_qa` (squash spaces, ignore an answer with no question). Decks with no cards are left out.

            `split_decks("Q: a?\\nA: 1\\n# Belts\\nQ: b?\\nA: 2\\n# Empty\\n")` is `{"General": [("a?", "1")], "Belts": [("b?", "2")]}`.
            """,
            "def split_decks(text):\n    pass\n",
            """
            f = ns.get("split_decks")
            check_eq("general and a section", lambda: f("Q: a?\\nA: 1\\n# Belts\\nQ: b?\\nA: 2\\n# Empty\\n"), {"General": [("a?", "1")], "Belts": [("b?", "2")]}, "Two pieces of state now: the current deck and the open question.")
            check_eq("two sections, spaces squashed", lambda: f("# Belts\\nQ: speed?\\nA:  2  m/s\\n#  Chutes \\nQ: chute 3?\\nA: parcels over 5 kg\\n"), {"Belts": [("speed?", "2 m/s")], "Chutes": [("chute 3?", "parcels over 5 kg")]})
            check_eq("nothing at all", lambda: f("just text\\n"), {})
            """,
            "Keep deck = 'General' and q = None. On '# ', set deck to the stripped name. On an answer, decks.setdefault(deck, []).append((q, a)).",
            """
            def split_decks(text):
                decks, deck, q = {}, "General", None
                for line in text.splitlines():
                    line = line.strip()
                    if line.startswith("# "):
                        deck = " ".join(line[2:].split())
                        q = None
                    elif line.startswith("Q:"):
                        q = " ".join(line[2:].split())
                    elif line.startswith("A:") and q is not None:
                        decks.setdefault(deck, []).append((q, " ".join(line[2:].split())))
                        q = None
                return decks
            """),
        JOB("repair", "counter", "Repair the gap counter",
            r"""
            This should print `{{c1::red}} button, {{c2::left}} of the chute`. It stops with an UnboundLocalError. Repair it.
            """,
            r"""
            import re

            n = 0
            def gap(m):
                n += 1
                return "{{c%d::%s}}" % (n, m.group(1))

            print(re.sub(r"\*\*(.+?)\*\*", gap, "**red** button, **left** of the chute"))
            """,
            r"""
            check_eq("prints the cloze", lambda: out.strip(), "{{c1::red}} button, {{c2::left}} of the chute", "n += 1 inside gap makes n a local name of gap. Tell Python which n you mean (global here, or nonlocal inside another function).")
            """,
            r"Add `global n` as the first line of gap (better still: put n and gap inside a cloze function and use nonlocal).",
            r"""
            import re

            n = 0
            def gap(m):
                global n
                n += 1
                return "{{c%d::%s}}" % (n, m.group(1))

            print(re.sub(r"\*\*(.+?)\*\*", gap, "**red** button, **left** of the chute"))
            """, kind="fix"),
    ],
    read=[
        READ("r1", "Why ids come from the words",
             r"""
             import re
             def slug(t):
                 return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
             old = ["Belt speed?", "Stop button?"]
             new = ["Belt speed?", "Emergency stop?", "Stop button?"]
             print([f"c{i}" for i in range(len(new))][2], slug(new[2]))
             print({slug(q) for q in new} - {slug(q) for q in old})
             """,
             "A new card in the middle moves every later card's position, so an id made from the position (`c2`) now names a different card. An id made from the words stays `stop-button`. The set difference finds the one genuinely new card."),
    ],
    parsons=[
        PARSONS("p1", "Dedupe in order",
                "Order the lines to keep the first card of each question (ignoring case) and print the fronts: `['Belt speed?', 'Stop button?']`. Indentation is set. One decoy forgets every question it has seen on each pass.",
                ["cards = [(\"Belt speed?\", \"2\"), (\"belt speed?\", \"2 m/s\"), (\"Stop button?\", \"red\")]",
                 "seen, keep = set(), []",
                 "for q, a in cards:",
                 "    if q.lower() not in seen:",
                 "        seen.add(q.lower())",
                 "        keep.append(q)",
                 "print(keep)"],
                """
                check("prints the two fronts", lambda: out.strip() == "['Belt speed?', 'Stop button?']")
                """,
                distractors=["    seen = set()"]),
    ],
    teach=TEACH(
        "Explain how you would turn revision notes with Q: and A: lines into flashcards without losing or repeating cards.",
        "Read the notes line by line and keep state: the open question. A Q: line sets it, and an A: line with an open question stores the pair and clears the state, so every card is stored when its answer arrives and the last one is never lost. Squash the spaces in both. Then remove duplicates by comparing a normalised key, lower case with single spaces and no question mark, keeping a set of keys already seen and a list of cards in their original order. Finally write the cards in a format the app imports, with ids made from the question's words so re-importing updates cards instead of copying them.",
        points=[
            "read line by line, keeping the open question as state",
            "store a card when its answer arrives, so the last card is not lost",
            "squash spaces in questions and answers",
            "compare a normalised key to catch near-duplicates",
            "a seen set for checking, a list to keep the order",
            "ids from the words stay stable when cards are added",
        ]),
    terms=[
        TERM("state", "What a program remembers between steps, such as the open question in a line-by-line parser.", "`q = None` until a `Q:` line arrives", "Storing a result only when the NEXT item arrives, which loses the last one.", q="What is state in a line-by-line parser, and how can it lose the last item?", id="t0"),
        TERM("normalise", "Put text into one standard form (case, spaces, punctuation) so equal things compare equal.", "`\" \".join(q.lower().split()).rstrip(\"?\")`", "Normalising the text you show instead of only the key you compare.", id="t1"),
        TERM("cloze", "A card that hides part of a sentence: `{{c1::135 to 145}}`.", "`Sodium is {{c1::135 to 145}} mmol/L`", "", card=False, id="t2"),
        TERM("stable id", "An identifier that stays the same for the same thing, so a re-import updates instead of duplicating.", "`electrolytes-normal-serum-sodium`", "Numbering cards by position, which changes when one is inserted.", q="Why make a card's id from its words rather than its position?", id="t3"),
        TERM("nonlocal / global", "Declare that assigning to a name changes the enclosing function's (nonlocal) or the module's (global) variable.", "`nonlocal n; n += 1`", "Assigning inside a function without it: Python makes a new local name and raises UnboundLocalError.", card=False, id="t4"),
    ],
    nit_right=[
        "Correct. Every card stored the moment its answer arrived. The stop button is back in the deck.",
        "Accepted. Two pieces of state, kept apart. The Loft has decks again.",
        "Right. One counter, one name, no surprises.",
    ],
)
