from dsl import *

TIDY = '''def tidy(text):
    text = " ".join(text.split()).casefold()
    for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        text = text.replace(a, b)
    return text
'''

LESSON = lesson(
    "row05", "row", 5, "A German word drill", 40,
    """
    Store words with their article and plural, forgive a missing umlaut key but not a wrong article, and let the drill bring back what you miss.
    """,
    [
        "Choose a shape for your data before you write any code",
        "Compare answers fairly: capitals, spaces and umlauts",
        "Group words by article",
        "Pick what to ask next from what went wrong",
    ],
    [
        H("What is a word?"),
        P("""
        A German noun is more than one string: it has an article (`der`, `die`, `das`), the word, a plural and a meaning. Pick one shape and use it everywhere. A list of tuples is enough here.
        """),
        CODE("""
        WORDS = [
            ("die", "Lampe", "Lampen", "lamp"),
            ("der", "Schlüssel", "Schlüssel", "key"),
            ("das", "Fenster", "Fenster", "window"),
        ]
        for article, noun, plural, english in WORDS:
            print(f"{english}: {article} {noun}, die {plural}")
        """),
        P("""
        In the plural every noun takes `die`, whatever its article was. So the plural article need not be stored: a rule is better than a column.
        """),
        H("A fair comparison"),
        P("""
        Someone types `Der  Schluessel`. That is right: a capital, a double space and `ue` for `ü` are not mistakes, only a different keyboard. So **tidy both sides the same way** and then compare. Never tidy only one.
        """),
        CODE(TIDY + '''
print(tidy("Der  Schluessel"))
print(tidy("der Schlüssel"))
print(tidy("Der  Schluessel") == tidy("der Schlüssel"))
print(tidy("die Schlüssel") == tidy("der Schlüssel"))
'''),
        P("""
        `text.split()` with nothing in the brackets cuts at any run of spaces, and `" ".join(...)` puts single ones back. `casefold()` is `lower()` for comparing text in any language.
        """),
        NOTE("trap", """
        Forgive the keyboard, not the knowledge. If you also removed the article before comparing, the drill would never teach you `der`, `die` and `das`.
        """),
        H("Sort them into boxes"),
        P("""
        To see which articles you know, group the words. `setdefault` gives you the list for a key and makes an empty one the first time.
        """),
        WALK("w-group", "Three words, two boxes",
             '''words = [("die", "Lampe"), ("der", "Abend"), ("die", "Uhr")]
boxes = {}
for article, noun in words:
    boxes.setdefault(article, []).append(noun)
print(boxes)
''',
             {4: "If the key is new, setdefault stores an empty list under it. Either way it gives you the list, and append adds to it.",
              5: "Two keys, three words."}),
        H("What next?"),
        P("""
        A good drill asks the words you miss more often than the ones you know. Give every word a score: up by one when right, back to **0** when wrong. Then always ask the word with the lowest score.
        """),
        CODE("""
        score = {"Lampe": 3, "Schlüssel": 0, "Fenster": 1}
        order = sorted(score, key=score.get)
        print(order)
        print("ask:", order[0])
        """),
    ],
    [
        EX("line", "Show a word",
           """
           Write `show(word)` that takes a tuple `(article, noun, plural, english)` and returns a line like `"der Abend, die Abende (evening)"`.
           """,
           "def show(word):\n    pass\n",
           """
           f = ns.get("show")
           check_eq("evening", lambda: f(("der", "Abend", "Abende", "evening")), "der Abend, die Abende (evening)", "Unpack the tuple into four names, then one f-string.")
           check_eq("bread", lambda: f(("das", "Brot", "Brote", "bread")), "das Brot, die Brote (bread)", "The plural article is always die.")
           """,
           "`article, noun, plural, english = word`",
           """
           def show(word):
               article, noun, plural, english = word
               return f"{article} {noun}, die {plural} ({english})"
           """),
        EX("tidy", "Forgive the keyboard",
           """
           Write `tidy(text)` that makes answers comparable: no spaces at the ends, single spaces inside, small letters, and `ä ö ü ß` written as `ae oe ue ss`.

           `tidy("  Die   STRASSE ")` and `tidy("die Straße")` are both `"die strasse"`.
           """,
           "def tidy(text):\n    pass\n",
           """
           f = ns.get("tidy")
           check_eq("spaces and capitals", lambda: f("  Die   STRASSE "), "die strasse", "\\" \\".join(text.split()) tidies the spaces, then lower or casefold.")
           check_eq("sharp s", lambda: f("die Straße"), "die strasse")
           check_eq("umlauts", lambda: f("Schlüssel, schön, Käse"), "schluessel, schoen, kaese", "Loop over pairs like (\\"ü\\", \\"ue\\") and replace.")
           check_eq("a capital umlaut", lambda: f("Übung"), "uebung", "Make the letters small before you replace the umlauts.")
           """,
           "First the spaces, then `casefold()`, then a loop of `replace`.",
           TIDY),
        EX("group", "Boxes by article",
           """
           Write `by_article(words)` that takes a list of tuples `(article, noun, plural, english)` and returns a dict from article to the **sorted** list of its nouns.
           """,
           "def by_article(words):\n    pass\n",
           """
           f = ns.get("by_article")
           W = [("die", "Uhr", "Uhren", "clock"), ("der", "Abend", "Abende", "evening"), ("die", "Lampe", "Lampen", "lamp")]
           check_eq("three words", lambda: f(W), {"die": ["Lampe", "Uhr"], "der": ["Abend"]}, "Group with setdefault, then sort each list.")
           check_eq("no words", lambda: f([]), {})
           """,
           "`boxes.setdefault(article, []).append(noun)` in the loop; after it, sort every list in `boxes.values()`.",
           """
           def by_article(words):
               boxes = {}
               for article, noun, plural, english in words:
                   boxes.setdefault(article, []).append(noun)
               for nouns in boxes.values():
                   nouns.sort()
               return boxes
           """),
        EX("strict", "Repair the strict marker",
           """
           This marks `das Fenster` as wrong because of one extra space. It should print `right`. Repair the comparison so that spaces and capitals do not matter.
           """,
           """
           answer = "Das  fenster "
           wanted = "das Fenster"
           if answer == wanted:
               print("right")
           else:
               print("wrong")
           """,
           """
           check_eq("spaces and capitals are forgiven", lambda: out.strip(), "right", "Tidy BOTH sides: .split(), join, .lower().")
           def bad():
               n2, o2 = rerun('answer = "Das  fenster "', 'answer = "der Fenster"')
               return o2.strip()
           check_eq("a wrong article is still wrong", bad, "wrong", "Forgive the spaces, not the article.")
           """,
           "`\" \".join(answer.lower().split())`, and `wanted.lower()` on the other side.",
           """
           answer = "Das  fenster "
           wanted = "das Fenster"
           if " ".join(answer.lower().split()) == wanted.lower():
               print("right")
           else:
               print("wrong")
           """, kind="fix"),
        EX("drill", "THE TOOL: one round of the drill",
           """
           `tidy` is given. Write `round_of(words, answers, score)`.

           - `words` is a list of tuples `(article, noun, plural, english)`
           - `answers` is a dict from the English word to what was typed, such as `{"key": "der schluessel"}`
           - `score` is a dict from the English word to a number; a missing word counts as 0

           For every word in `answers`: if the answer is article and noun (compared with `tidy`), its score goes up by one, otherwise it goes to 0. Then return the list of **all** the English words in `words`, lowest score first; equal scores keep the order of `words`. Change `score` itself, so the next round goes on from here.
           """,
           TIDY + "\ndef round_of(words, answers, score):\n    pass\n",
           """
           f = ns.get("round_of")
           W = [("die", "Lampe", "Lampen", "lamp"), ("der", "Schlüssel", "Schlüssel", "key"), ("das", "Fenster", "Fenster", "window")]
           def first():
               s = {}
               return (f(W, {"lamp": "die Lampe", "key": "die Schlüssel"}, s), s.get("lamp"), s.get("key"))
           check_eq("one right, one wrong article", first, (["key", "window", "lamp"], 1, 0), "Compare tidy(answer) with tidy(article + ' ' + noun). A word not asked keeps its score, 0 if it has none.")
           def later():
               s = {"lamp": 4, "key": 2, "window": 3}
               return (f(W, {"lamp": "der Lampe", "key": "DER  schluessel"}, s), s)
           check_eq("a miss goes back to 0", later, (["lamp", "key", "window"], {"lamp": 0, "key": 3, "window": 3}), "Wrong means 0, not minus one.")
           check_eq("nothing answered", lambda: f(W, {}, {}), ["lamp", "key", "window"], "sorted keeps the order of equal ones, so sort the words in their own order.")
           """,
           "Loop over `words`; skip those whose English is not in `answers`. At the end: `sorted([w[3] for w in words], key=lambda e: score.get(e, 0))`.",
           TIDY + '''
def round_of(words, answers, score):
    for article, noun, plural, english in words:
        if english not in answers:
            continue
        if tidy(answers[english]) == tidy(article + " " + noun):
            score[english] = score.get(english, 0) + 1
        else:
            score[english] = 0
    return sorted([w[3] for w in words], key=lambda e: score.get(e, 0))
'''),
    ],
    [
        PRED("""
        text = "  das   Brot "
        print(text.split())
        print("-".join(text.split()))
        """, "`split()` without anything in the brackets cuts at any run of spaces and drops the empty pieces.", {"['', '', 'das', '', '', 'Brot', '']\n---das---Brot-": "That is what split(\" \") would do. split() treats a run of spaces as one cut."}, id="p-split"),
        PRED("""
        print("Straße".upper(), len("Straße"), len("Straße".upper()))
        """, "`upper()` writes a capital ß as SS, so the word gets one letter longer.", {"STRAßE 6 6": "upper() turns ß into SS."}, id="p-sz"),
        PRED("""
        score = {"a": 2, "b": 0, "c": 2, "d": 1}
        print(sorted(score, key=score.get))
        """, "Sorted by the values. `a` and `c` are equal, and `sorted` keeps equal items in their first order.", {"[0, 1, 2, 2]": "Sorting a dict gives its keys; the key function only decides the order."}, id="p-sort"),
        PRED("""
        boxes = {}
        for w in ["ab", "cd", "ae"]:
            boxes.setdefault(w[0], []).append(w)
        print(len(boxes), boxes["a"])
        """, "Two first letters, so two boxes. `ab` and `ae` share one.", id="p-default"),
        PRED("""
        word = ("der", "Abend", "Abende", "evening")
        article, noun, *rest = word
        print(noun, rest)
        """, "The star collects everything that is left over in a **list**, even though the word is a tuple.", {"Abend ('Abende', 'evening')": "A starred name always gets a list."}, id="p-star"),
    ],
    [
        CARD("How do you compare a typed answer fairly?", "Tidy BOTH sides the same way (spaces, capitals, umlauts), then `==`.", "c-tidy"),
        CARD("`split()` and `split(\" \")`: what is the difference?", "`split()` cuts at any run of spaces and drops empty pieces. `split(\" \")` cuts at every single space.", "c-split"),
        CARD("What does `d.setdefault(k, []).append(x)` do?", "Makes an empty list under `k` if there is none, then adds `x` to that list.", "c-setdef"),
        CARD("What is the article of every German plural (nominative)?", "`die`: der Abend, die Abende.", "c-plural"),
        CARD("Why `casefold()` rather than `lower()` for comparing?", "It is made for comparing text in any language: `\"Straße\".casefold()` is `\"strasse\"`.", "c-fold"),
        CARD("In a drill, what happens to a word's score after a wrong answer?", "Back to 0, so it comes up again soon. A right answer adds one.", "c-score"),
    ],
    cheat=[
        ("\" \".join(text.split())", "tidy the spaces"),
        ("text.casefold()", "small letters, for comparing"),
        ("text.replace(\"ü\", \"ue\")", "swap a letter"),
        ("a, b, *rest = items", "unpack, collect the rest in a list"),
        ("d.setdefault(k, []).append(x)", "group"),
        ("sorted(d, key=d.get)", "keys, lowest value first"),
        ("d.get(k, 0) + 1", "count from nothing"),
    ],
)
