from dsl import *

PARSE = '''def parse_qa(text):
    """Q:/A: lines -> a list of (question, answer) pairs, spaces squashed."""
    pairs, q = [], None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Q:"):
            q = " ".join(line[2:].split())
        elif line.startswith("A:") and q is not None:
            pairs.append((q, " ".join(line[2:].split())))
            q = None
    return pairs
'''

LESSON = lesson(
    "au07", "auto", 7, "Study notes to flashcards", 50,
    """
    Revision notes already hold the questions. Pull them out, throw away the duplicates, and write a card pack a flashcard app can import.
    """,
    [
        "Parse a text format line by line, remembering state between lines",
        "Normalise text so that near-duplicates compare equal",
        "Remove duplicates while keeping the original order",
        "Use re.sub with a function to number replacements",
        "Write cards as a JSON pack and as a front,back CSV",
    ],
    [
        H("Notes are data in disguise"),
        P("""
        Many people write revision notes as question and answer pairs: a line starting `Q:` and the next one starting `A:`. That is a small file format. A program can read it, clean it and turn every pair into a flashcard, so the hour spent typing cards goes into learning them instead.
        """),
        CODE("""
        from pathlib import Path

        text = Path("study/electrolytes.md").read_text()
        print(text)
        """, files="study"),
        H("Parsing with state"),
        P("""
        A question and its answer are on different lines, so the loop has to **remember** something between lines: the question it is waiting to answer. That memory is called **state**. Here the state is one variable, `q`: `None` when no question is open, the question's text when one is. An `A:` line with no open question is ignored instead of crashing.
        """),
        WALK("w-parse", "Reading Q: and A: lines",
             PARSE + '''
from pathlib import Path

pairs = parse_qa(Path("study/electrolytes.md").read_text())
print(len(pairs))
print(pairs[2])
''',
             {3: "pairs collects the results; q is the state: the question waiting for its answer.",
              7: "A question opens. line[2:] drops the 'Q:'; split and join squash any run of spaces.",
              8: "An answer only counts if a question is open.",
              10: "The pair is stored and the state goes back to None, ready for the next question."},
             ask=[(10, "pairs", "First time line 10 is reached: what is in `pairs`?")],
             files="study"),
        NOTE("model", """
        `" ".join(s.split())` is the classic tidy-up: `split()` with no argument splits on any run of spaces, tabs or newlines and drops the empty pieces, so joining with one space leaves single spaces and no spaces at the ends.
        """),
        H("Duplicates that do not look like duplicates"),
        P("""
        The same question typed twice rarely matches exactly: a capital here, a missing question mark there. Compare a **normalised key** instead: lower-case, single spaces, no question mark at the end. Keep the first card for each key, and remember the keys in a set, which answers `in` quickly however many cards there are.
        """),
        CODE("""
        def key(q):
            return " ".join(q.lower().split()).rstrip("?").strip()

        qs = ["Normal serum sodium?", "normal  serum sodium", "Normal serum potassium?"]
        seen, keep = set(), []
        for q in qs:
            if key(q) not in seen:
                seen.add(key(q))
                keep.append(q)
        print(keep)
        """),
        NOTE("trap", """
        `list(set(items))` removes duplicates but scrambles the order, and the order of revision cards usually means something. Keep a set for checking and a list for the result.
        """),
        H("Cloze cards with re.sub and a function"),
        P("""
        A **cloze** card hides part of a sentence: `Normal sodium is {{c1::135 to 145}} mmol/L`. If your notes mark the important bits with `**bold**`, a regex can turn each one into a gap. Each gap needs its own number, so give `re.sub` a **function** instead of a replacement string: it is called once per match, in order, and returns the text to put in.
        """),
        CODE(r"""
        import re

        def cloze(text):
            n = 0
            def gap(m):
                nonlocal n
                n += 1
                return "{{c%d::%s}}" % (n, m.group(1))
            return re.sub(r"\*\*(.+?)\*\*", gap, text)

        print(cloze("Sodium is **135 to 145** and potassium **3.5 to 5.0** mmol/L."))
        """),
        NOTE("deep", """
        `nonlocal n` lets the inner function change the `n` of the function around it. Without it, `n += 1` would make a new local `n` and fail with UnboundLocalError. The lazy `+?` stops at the first closing `**`, so two bold parts on one line stay two gaps.
        """),
        H("A card pack Yuzu can import"),
        P("""
        A flashcard app needs the cards in a file it understands. Yuzu, the citrus family's flashcard app, imports a JSON **card pack**: `{"yuzu_pack": 1, "id": ..., "name": ..., "cards": [...]}`, where a basic card is `{"id": ..., "type": "basic", "front": ..., "back": ...}`. The `id` should be **stable**: made from the card's content, not its position, so importing a corrected pack updates the same cards instead of adding copies.
        """),
        CODE(PARSE + r'''
import json
import re
from pathlib import Path

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

pairs = parse_qa(Path("study/electrolytes.md").read_text())
pack = {"yuzu_pack": 1, "id": "electrolytes", "name": "Electrolytes",
        "cards": [{"id": "electrolytes-" + slug(q)[:40], "type": "basic", "front": q, "back": a} for q, a in pairs[:2]]}
Path("study/out/electrolytes.yuzu.json").write_text(json.dumps(pack, indent=2))
print(Path("study/out/electrolytes.yuzu.json").read_text()[:200])
''', files="study"),
        WORKED("k-csv", "Cards for any app: a front,back CSV",
               "Most flashcard apps (Anki included) import a two-column CSV. Write the parsed cards as `front,back`, letting csv quote anything with a comma.",
               [("Parse the pairs as before.", PARSE + '\nfrom pathlib import Path\n\npairs = parse_qa(Path("study/electrolytes.md").read_text())'),
                ("Write them with csv.writer: one row per card, no header (most importers treat every line as a card).",
                 PARSE + '\nimport csv\nfrom pathlib import Path\n\npairs = parse_qa(Path("study/electrolytes.md").read_text())\nwith open("study/out/electrolytes.csv", "w", newline="") as f:\n    csv.writer(f).writerows(pairs)'),
                ("Read it back with csv.reader to check it round-trips, quoted commas included.",
                 PARSE + '\nimport csv\nfrom pathlib import Path\n\npairs = parse_qa(Path("study/electrolytes.md").read_text())\nwith open("study/out/electrolytes.csv", "w", newline="") as f:\n    csv.writer(f).writerows(pairs)\nwith open("study/out/electrolytes.csv", newline="") as f:\n    back = [tuple(r) for r in csv.reader(f)]\nprint(back == pairs, len(back))')],
               files="study"),
    ],
    [
        EX("parse", "Read the Q: and A: lines",
           """
           Write `parse_qa(text)` that returns a list of `(question, answer)` pairs from lines starting `Q:` and `A:` (after any leading spaces). Squash runs of spaces in both. An `A:` with no open question is ignored, and a `Q:` that never gets an answer is dropped. Other lines are ignored.

           `parse_qa("# T\\nQ: Na?\\nA:  135  to 145\\n")` is `[("Na?", "135 to 145")]`.
           """,
           "def parse_qa(text):\n    pass\n",
           """
           f = ns.get("parse_qa")
           check_eq("one pair", lambda: f("# T\\nQ: Na?\\nA:  135  to 145\\n"), [("Na?", "135 to 145")], "Remember the open question in a variable; store the pair when its answer arrives.")
           check_eq("an answer with no question", lambda: f("A: stray\\nQ: K?\\nA: 3.5\\n"), [("K?", "3.5")])
           check_eq("a question with no answer", lambda: f("Q: lost?\\nQ: Ca?\\nA: 2.2\\n"), [("Ca?", "2.2")], "A new Q: replaces an unanswered one.")
           check_eq("indented lines", lambda: f("  Q:   Mg?  \\n   A: 0.7 \\n"), [("Mg?", "0.7")])
           """,
           "Keep q = None; on 'Q:' set q; on 'A:' with q not None append (q, answer) and set q back to None.",
           PARSE.replace('    """Q:/A: lines -> a list of (question, answer) pairs, spaces squashed."""\n', "")),
        EX("dedupe", "Drop the repeats",
           """
           Write `dedupe(pairs)` that keeps the first pair for each question and drops later ones whose question is the same after lower-casing, squashing spaces and removing a `?` at the end. Keep the original order.

           `dedupe([("Na?", "1"), ("na", "2"), ("K?", "3")])` is `[("Na?", "1"), ("K?", "3")]`.
           """,
           "def dedupe(pairs):\n    pass\n",
           """
           f = ns.get("dedupe")
           check_eq("case and ?", lambda: f([("Na?", "1"), ("na", "2"), ("K?", "3")]), [("Na?", "1"), ("K?", "3")], "Compare a normalised key; remember seen keys in a set.")
           check_eq("spaces", lambda: f([("Normal  serum sodium?", "a"), ("normal serum sodium ?", "b")]), [("Normal  serum sodium?", "a")])
           check_eq("order kept", lambda: f([("c", 1), ("a", 2), ("b", 3), ("A?", 4)]), [("c", 1), ("a", 2), ("b", 3)], "Build a list in order; don't use list(set(...)).")
           """,
           "key = ' '.join(q.lower().split()).rstrip('?').strip(); skip a pair if its key is in seen.",
           """
           def dedupe(pairs):
               seen, keep = set(), []
               for q, a in pairs:
                   k = " ".join(q.lower().split()).rstrip("?").strip()
                   if k in seen:
                       continue
                   seen.add(k)
                   keep.append((q, a))
               return keep
           """),
        EX("cloze", "Bold to cloze",
           r"""
           Write `cloze(text)` that turns every `**bold**` part into a numbered cloze gap, `{{c1::bold}}`, `{{c2::...}}` and so on, in order.

           `cloze("**Peaked T waves** in **hyperkalaemia**")` is `"{{c1::Peaked T waves}} in {{c2::hyperkalaemia}}"`.
           """,
           "import re\n\ndef cloze(text):\n    pass\n",
           r"""
           f = ns.get("cloze")
           check_eq("two gaps", lambda: f("**Peaked T waves** in **hyperkalaemia**"), "{{c1::Peaked T waves}} in {{c2::hyperkalaemia}}", "Use a lazy pattern r'\\*\\*(.+?)\\*\\*' so each bold part is its own match.")
           check_eq("no bold", lambda: f("plain"), "plain")
           check_eq("counting starts again each call", lambda: (f("**a**"), f("**b**")), ("{{c1::a}}", "{{c1::b}}"), "Keep the counter inside cloze, not at module level.")
           """,
           r"Define an inner function that adds 1 to a nonlocal counter and returns '{{c%d::%s}}' % (n, m.group(1)); pass it to re.sub.",
           r"""
           import re

           def cloze(text):
               n = 0
               def gap(m):
                   nonlocal n
                   n += 1
                   return "{{c%d::%s}}" % (n, m.group(1))
               return re.sub(r"\*\*(.+?)\*\*", gap, text)
           """),
        EX("alias", "Repair the card builder",
           """
           This should print `['Na?', 'K?']`: one card per question. It prints `['K?', 'K?']`. Repair it. (Press STEP to watch the boxes and arrows.)
           """,
           """
           pairs = [("Na?", "135-145"), ("K?", "3.5-5.0")]
           cards = []
           card = {"type": "basic"}
           for q, a in pairs:
               card["front"] = q
               card["back"] = a
               cards.append(card)
           print([c["front"] for c in cards])
           """,
           """
           check_eq("two different cards", lambda: out.strip(), "['Na?', 'K?']", "Both list items point at the SAME dict. Make a new dict on every pass of the loop.")
           """,
           "Move card = {...} inside the loop (or append a fresh dict built from q and a).",
           """
           pairs = [("Na?", "135-145"), ("K?", "3.5-5.0")]
           cards = []
           for q, a in pairs:
               card = {"type": "basic", "front": q, "back": a}
               cards.append(card)
           print([c["front"] for c in cards])
           """, kind="fix"),
        EX("pack", "Make the pack",
           """
           Using the practice study folder, write `make_pack(src, dest, name)` that parses the notes at `src` with `parse_qa`, drops duplicates with `dedupe` (both given), and writes a Yuzu card pack to `dest` as JSON:

           `{"yuzu_pack": 1, "id": slug(name), "name": name, "cards": [...]}` with each card `{"id": slug(name) + "-" + slug(question)[:40], "type": "basic", "front": question, "back": answer}`.

           Return the number of cards. `make_pack("study/electrolytes.md", "study/out/e.yuzu.json", "Electrolytes")` returns `4`.
           """,
           PARSE + '''
def dedupe(pairs):
    seen, keep = set(), []
    for q, a in pairs:
        k = " ".join(q.lower().split()).rstrip("?").strip()
        if k not in seen:
            seen.add(k)
            keep.append((q, a))
    return keep

import json
import re
from pathlib import Path

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def make_pack(src, dest, name):
    pass
''',
           """
           import json as _j
           f = ns.get("make_pack")
           check_eq("four cards", lambda: f("study/electrolytes.md", "study/out/e.yuzu.json", "Electrolytes"), 4, "Five questions, one repeated.")
           def pack():
               return _j.loads(files.get("study/out/e.yuzu.json", "{}"))
           check_eq("the pack header", lambda: {k: v for k, v in pack().items() if k != "cards"}, {"yuzu_pack": 1, "id": "electrolytes", "name": "Electrolytes"})
           check_eq("the first card", lambda: pack()["cards"][0], {"id": "electrolytes-normal-serum-sodium", "type": "basic", "front": "Normal serum sodium?", "back": "135 to 145 mmol/L"})
           check_eq("the potassium card is tidy", lambda: pack()["cards"][2]["front"], "Normal serum potassium?")
           """,
           "pairs = dedupe(parse_qa(Path(src).read_text())); build the dict; Path(dest).write_text(json.dumps(pack, indent=2)); return len(pack['cards']).",
           PARSE + '''
def dedupe(pairs):
    seen, keep = set(), []
    for q, a in pairs:
        k = " ".join(q.lower().split()).rstrip("?").strip()
        if k not in seen:
            seen.add(k)
            keep.append((q, a))
    return keep

import json
import re
from pathlib import Path

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def make_pack(src, dest, name):
    pairs = dedupe(parse_qa(Path(src).read_text()))
    sid = slug(name)
    cards = [{"id": sid + "-" + slug(q)[:40], "type": "basic", "front": q, "back": a} for q, a in pairs]
    pack = {"yuzu_pack": 1, "id": sid, "name": name, "cards": cards}
    Path(dest).write_text(json.dumps(pack, indent=2))
    return len(cards)
''', files="study"),
    ],
    [
        PRED("""
        s = "  Normal   serum\\tpotassium? "
        print(repr(" ".join(s.split())), len(s.split()))
        """, "split() with no argument splits on any run of whitespace, tabs included, and drops empty pieces.", id="p0"),
        PRED("""
        q, out = None, []
        for line in ["A: x", "Q: one", "Q: two", "A: 2", "A: 3"]:
            if line.startswith("Q:"):
                q = line[3:]
            elif q is not None:
                out.append((q, line[3:]))
                q = None
        print(out)
        """, "The first answer has no open question. 'one' is replaced by 'two' before any answer arrives. After an answer the state resets, so the last answer is ignored.", id="p1"),
        PRED("""
        print(list(dict.fromkeys(["b", "a", "b", "c", "a"])))
        print(sorted(set(["b", "a", "b", "c", "a"])))
        """, "dict keys keep the order they were first added, so dict.fromkeys removes repeats in order. A set has no order, so it is sorted here to print it.", id="p2"),
        PRED(r"""
        import re
        n = [0]
        def gap(m):
            n[0] += 1
            return f"[{n[0]}:{m.group(1)}]"
        print(re.sub(r"\*\*(.+?)\*\*", gap, "**a** and **b**"))
        print(re.sub(r"\*\*(.+)\*\*", gap, "**a** and **b**"))
        """, "The function runs once per match, in order. The greedy `.+` in the second line matches from the first ** to the last, so it is one match, and the counter has already reached 2.", id="p3"),
        PRED("""
        card = {"front": "?"}
        cards = [card, card]
        cards[0]["front"] = "Na"
        print(cards, cards[0] is cards[1])
        """, "Both list items are the same dict object, so a change through one shows through the other.", {"[{'front': 'Na'}, {'front': '?'}] False": "The list holds two arrows to one dict, not two dicts."}, id="p4"),
        PRED("""
        import json
        print(json.dumps({"front": "Na?", "tags": ["renal"]}, indent=1))
        """, "indent=1 puts each key and list item on its own line, indented one space per level.", id="p5"),
    ],
    [
        CARD("What is \"state\" in a line-by-line parser?", "What the loop remembers between lines, e.g. the open question waiting for its answer.", "c0"),
        CARD("Squash all runs of whitespace in `s`?", "`\" \".join(s.split())`", "c1"),
        CARD("Remove duplicates but keep order?", "Keep a `seen` set for checking and a list for the result (or `list(dict.fromkeys(xs))`).", "c2"),
        CARD("Why compare a normalised key for duplicates?", "Near-duplicates differ in case, spaces or a ?; the key makes them equal.", "c3"),
        CARD("What can `re.sub` take instead of a replacement string?", "A function, called with each match object, returning the replacement text.", "c4"),
        CARD("What does `nonlocal n` do?", "Lets an inner function change `n` in the enclosing function.", "c5"),
        CARD("Why should a card's id come from its content?", "So re-importing a corrected pack updates the same card instead of adding a copy.", "c6"),
        CARD("A cloze gap in Yuzu or Anki looks like?", "`{{c1::hidden text}}`", "c7"),
    ],
    cheat=[
        ("q = None ... if line.startswith(\"Q:\")", "a parser with state"),
        ("\" \".join(s.split())", "squash whitespace"),
        ("k = \" \".join(q.lower().split()).rstrip(\"?\")", "a normalised key"),
        ("if k not in seen: seen.add(k); keep.append(x)", "dedupe in order"),
        ("re.sub(pat, func, text)", "a function makes each replacement"),
        ("nonlocal n", "change the outer function's variable"),
        ("{\"yuzu_pack\": 1, \"id\", \"name\", \"cards\": [...]}", "a Yuzu card pack"),
        ("{\"id\", \"type\": \"basic\", \"front\", \"back\"}", "a basic card"),
        ("csv.writer(f).writerows(pairs)", "a front,back CSV"),
    ],
)
