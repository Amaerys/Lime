"""Lime 3.0 additions to the Python district (frozen in content/base-py.json): one guided walkthrough and one worked
example per lesson, inserted at the end of the named section, plus each lesson's cheat sheet."""
from dsl import *

EXTRAS = {
    "py01": {
        "insert": [
            ("Precedence: what Python calculates first", [
                WALK("w-precedence", "Watch Python work out a fare",
                     """
                     coins = 7 + 3 * 2
                     bags = coins // 4
                     loose = coins % 4
                     check = bags * 4 + loose
                     print(coins, bags, loose, check)
                     """,
                     {1: "Multiplication comes before addition: 3 * 2 is 6, then 7 + 6. Python works out the whole right-hand side first, and only then puts the name `coins` on the result.",
                      2: "`//` is floor division: how many whole 4s fit into 13. Watch `bags` appear in the table when this line has run.",
                      3: "`%` is what is left over after those whole 4s.",
                      4: "Bags of 4 plus the loose coins always add back up to the start: this is how you check // and % against each other.",
                      5: "print shows the four values with one space between them."},
                     ask=[(2, "coins", "Line 1 has run. What is `coins`?"),
                          (4, "loose", "Before line 4 runs: what is `loose`?")]),
            ]),
            ("Reading an error message", [
                WORKED("k-minutes", "Turn a shift length into hours and minutes",
                       """
                       A night shift lasts 725 minutes. Print it as `12 h 5 min`, with the numbers worked out by Python, so the same code works for any number of minutes.
                       """,
                       [("Start with the number, in a name, so the rest of the code can use it.",
                         "minutes = 725"),
                        ("The hours are the whole 60s in it: floor division.",
                         "minutes = 725\nhours = minutes // 60"),
                        ("The minutes left over are the remainder.",
                         "minutes = 725\nhours = minutes // 60\nleft = minutes % 60"),
                        ("print puts a space between values, so the words can go in as their own values.",
                         "minutes = 725\nhours = minutes // 60\nleft = minutes % 60\nprint(hours, \"h\", left, \"min\")")]),
            ]),
        ],
        "cheat": [
            ("print(a, b)", "show values, one space between, then a new line"),
            ("print(a, b, sep=\"/\")", "put / between the values instead of a space"),
            ("print(x, end=\" \")", "end with a space instead of a new line"),
            ("# note", "a comment: Python skips the rest of the line"),
            ("7 / 2", "true division: always a float, 3.5"),
            ("7 // 2", "floor division: whole part, rounded down, 3"),
            ("7 % 2", "remainder after floor division, 1"),
            ("2 ** 8", "power, 256"),
            ("( )  **  -x  * / // %  + -", "precedence, first to last; same rung goes left to right"),
            ("name = value", "assignment: work out the right side, then attach the name"),
            ("NameError", "a name used before it was given a value (or misspelled)"),
        ],
    },
    "py02": {
        "insert": [
            ("Names point at values", [
                WALK("w-names", "Two names, then one moves",
                     """
                     price = 20
                     old = price
                     price = price + 5
                     label = f"{old} -> {price}"
                     print(label)
                     """,
                     {2: "`old = price` points a second name at the same value 20. Nothing is copied and nothing is linked for the future.",
                      3: "The right side is worked out first using the current `price` (20), and then `price` is moved to the new value 25. `old` is not affected.",
                      4: "An f-string builds new text from the current values."},
                     ask=[(4, "old", "Line 3 changed `price`. What is `old` now?")]),
            ]),
            ("f-strings: building text from values", [
                WORKED("k-dose", "A dose line for a label",
                       """
                       Print `Paracetamol 1000 mg every 6 h (4 doses a day)` from three values: the drug name, the dose in mg and the hours between doses. The number of doses comes from 24 hours.
                       """,
                       [("Keep each value in a name: if one changes, the label follows.",
                         "drug = \"Paracetamol\"\nmg = 1000\nevery = 6"),
                        ("Doses in a day: how many whole `every`s fit in 24.",
                         "drug = \"Paracetamol\"\nmg = 1000\nevery = 6\ndoses = 24 // every"),
                        ("An f-string puts each value straight into the text, in its place.",
                         "drug = \"Paracetamol\"\nmg = 1000\nevery = 6\ndoses = 24 // every\nprint(f\"{drug} {mg} mg every {every} h ({doses} doses a day)\")")]),
            ]),
        ],
        "cheat": [
            ("type(x)", "the type of a value: int, float, str, bool, NoneType"),
            ("int(\"42\")  float(\"2.5\")  str(7)", "convert between types"),
            ("\"ab\" * 3  \"a\" + \"b\"", "text repeats and joins; mixing str and int is a TypeError"),
            ("round(2.675, 2)", "rounds to the nearest; floats may round the 'wrong' way"),
            ("int(3.9)", "cuts off towards zero: 3"),
            ("f\"{x}\"", "put a value into text"),
            ("f\"{x:.2f}\"  f\"{n:>5}\"  f\"{n:05d}\"", "2 decimals; right-align in 5; pad with zeros"),
            ("0.1 + 0.2 == 0.3", "False: floats are approximations; compare with a tolerance"),
            ("x += 1", "x = x + 1 (also -=, *=, /=, //=)"),
            ("a, b = b, a", "swap two names in one line"),
        ],
    },
    "py03": {
        "insert": [
            ("Repeating with for and range", [
                WALK("w-loop", "A running total and the biggest so far",
                     """
                     temps = [37.2, 38.4, 39.1, 38.0]
                     total = 0
                     highest = temps[0]
                     for t in temps:
                         total = total + t
                         if t > highest:
                             highest = t
                     print(round(total / len(temps), 2), highest)
                     """,
                     {2: "An accumulator starts empty before the loop.",
                      3: "A running maximum starts at the first value, never at 0 (that would be wrong if every value were negative).",
                      4: "Each pass points `t` at the next item. Watch the line come back here after every pass, and the loop end when the list runs out.",
                      6: "The condition is checked on every pass: only a bigger value replaces `highest`.",
                      8: "After the loop: the average (rounded to 2 places) and the maximum."},
                     ask=[(6, "total", "First pass, at line 6: what is `total` now?")]),
            ]),
            ("Patterns you will use constantly", [
                WORKED("k-fever", "Find the first fever",
                       """
                       A list holds temperatures taken every hour. Print the hour of the first one at 38.0 or above, or `no fever` if there is none.
                       """,
                       [("You need the position, so loop over the hour numbers with range(len(...)).",
                         "temps = [36.8, 37.5, 38.2, 39.0]\nfor hour in range(len(temps)):\n    pass"),
                        ("When a reading crosses 38.0, print its hour and stop looking: break leaves the loop.",
                         "temps = [36.8, 37.5, 38.2, 39.0]\nfor hour in range(len(temps)):\n    if temps[hour] >= 38.0:\n        print(hour)\n        break"),
                        ("A loop's else runs only when no break happened: exactly the 'none found' case.",
                         "temps = [36.8, 37.5, 38.2, 39.0]\nfor hour in range(len(temps)):\n    if temps[hour] >= 38.0:\n        print(hour)\n        break\nelse:\n    print(\"no fever\")")]),
            ]),
        ],
        "cheat": [
            ("== != < <= > >=", "comparisons give True or False; chain them: 0 < x < 10"),
            ("and  or  not", "and/or stop as soon as the answer is known and return one of the values"),
            ("if / elif / else", "only the first true branch runs"),
            ("while cond:", "repeat while cond is true; something inside must change it"),
            ("for x in items:", "once per item, x points at each in turn"),
            ("range(a, b, step)", "a up to but not including b"),
            ("break / continue", "leave the loop / skip to the next pass"),
            ("for ... else:", "else runs only if no break happened"),
            ("total = 0 ... total += x", "the accumulator pattern"),
            ("Falsy values", "0, 0.0, \"\", [], {}, None, False"),
        ],
    },
    "py04": {
        "insert": [
            ("Recursion: a function that calls itself", [
                WALK("w-recursion", "Watch the calls stack up and come back",
                     """
                     def fact(n):
                         if n <= 1:
                             return 1
                         smaller = fact(n - 1)
                         return n * smaller

                     print(fact(4))
                     """,
                     {7: "The first call. Watch the Variables panel: every call gets its own frame with its own `n`.",
                      2: "Every call checks the base case first. Without it the calls would never stop.",
                      4: "This call waits here while a smaller one runs. Count the frames stacked in the panel.",
                      3: "The base case: the deepest call returns straight away, and the waiting calls start to finish in reverse order.",
                      5: "Each waiting call multiplies by its own `n` and returns: 2, 6, 24."},
                     ask=[(5, "smaller", "The deepest calls have returned and a waiting call is back on line 5. What is `smaller` here?")]),
            ]),
            ("Defining and calling", [
                WORKED("k-bmi", "A function that returns, not prints",
                       """
                       Write `bmi(weight_kg, height_m)` that gives back the body-mass index rounded to 1 decimal, so the caller can use it: print it, compare it or store it.
                       """,
                       [("Name the function and its inputs. A body is needed: pass holds the place.",
                         "def bmi(weight_kg, height_m):\n    pass"),
                        ("Compute from the parameters: weight over height squared.",
                         "def bmi(weight_kg, height_m):\n    value = weight_kg / height_m ** 2"),
                        ("Hand the result back with return. Printing here would give the caller None.",
                         "def bmi(weight_kg, height_m):\n    value = weight_kg / height_m ** 2\n    return round(value, 1)"),
                        ("Now the caller decides what to do with it.",
                         "def bmi(weight_kg, height_m):\n    value = weight_kg / height_m ** 2\n    return round(value, 1)\n\nb = bmi(82, 1.78)\nprint(b, b >= 25)")]),
            ]),
        ],
        "cheat": [
            ("def f(a, b=2):", "define; b has a default"),
            ("return x", "hand a value back; without it the call gives None"),
            ("f(1, b=5)", "positional then keyword arguments"),
            ("return a, b  /  x, y = f()", "return several values as a tuple and unpack them"),
            ("Local names", "names assigned in a function live only in that call"),
            ("def f(items=None):", "never a list as a default; make a new one inside"),
            ("assert f(2) == 4", "a quick self-check: AssertionError if false"),
            ("key=len", "pass a function as a value (no brackets)"),
            ("Recursion", "a base case first, then a call on a smaller problem"),
            ("Pure function", "uses only its arguments, changes nothing, returns a result"),
        ],
    },
    "py05": {
        "insert": [
            ("Indexing and slicing", [
                WALK("w-slices", "Cut a ward code into pieces",
                     """
                     code = "ER-B12-night"
                     ward = code[:2]
                     bed = code[3:6]
                     shift = code[-5:]
                     parts = code.split("-")
                     print(ward, bed, shift, parts)
                     """,
                     {2: "A slice stops BEFORE its end index: [:2] is positions 0 and 1.",
                      3: "Positions 3, 4 and 5. Count from 0: E is 0, R is 1, the dash is 2.",
                      4: "Negative positions count from the end: the last 5 characters.",
                      5: "split gives a new list; the string itself never changes. Watch the list appear on the right."},
                     ask=[(4, "bed", "Line 3 has run. What is `bed`? (Strings show with quotes.)")]),
            ]),
            ("Splitting and joining", [
                WORKED("k-initials", "Initials from a full name",
                       """
                       Turn `"sara ahmed ali"` into `S.A.A.`: the first letter of each word, in capitals, each followed by a dot.
                       """,
                       [("split() with no argument breaks the text at any run of spaces.",
                         "name = \"sara ahmed ali\"\nwords = name.split()"),
                        ("Take the first character of each word, made upper case, in a list.",
                         "name = \"sara ahmed ali\"\nwords = name.split()\nletters = [w[0].upper() for w in words]"),
                        ("join glues a list of strings with a separator; one more dot finishes the last letter.",
                         "name = \"sara ahmed ali\"\nwords = name.split()\nletters = [w[0].upper() for w in words]\nprint(\".\".join(letters) + \".\")")]),
            ]),
        ],
        "cheat": [
            ("s[0]  s[-1]", "first and last character"),
            ("s[a:b]  s[::-1]", "a up to but not including b; reversed"),
            ("len(s)", "number of characters"),
            ("s.upper() .lower() .strip()", "new strings; s itself never changes"),
            ("s.replace(\"a\", \"b\")", "every a becomes b, in a new string"),
            ("s.split(\",\")  \"-\".join(items)", "text to list; list of strings to text"),
            ("\"ab\" in s   s.find(\"ab\")", "is it there; where (-1 if missing)"),
            ("s.startswith(\"x\")  s.isdigit()", "checks that give True or False"),
            ("repr(s)", "the programmer's view: quotes and escapes shown"),
            ("f\"{s:<10}|\"", "pad to 10 characters, left-aligned"),
            ("ord(\"A\")  chr(66)", "character to number and back"),
        ],
    },
    "py06": {
        "insert": [
            ("Names, aliases and copies", [
                WALK("w-alias", "One list, two names, then a real copy",
                     """
                     morning = ["paracetamol", "aspirin"]
                     evening = morning
                     evening.append("omeprazole")
                     spare = morning[:]
                     spare.append("vitamin D")
                     print(morning)
                     print(spare)
                     """,
                     {2: "No new list here: `evening` is a second name for the same list. Watch both arrows point at one box.",
                      3: "Appending through `evening` changes the one shared list, so `morning` shows it too.",
                      4: "A slice builds a new list: `spare` gets its own box.",
                      5: "Only the copy changes."},
                     ask=[(4, "morning", "`evening.append(...)` has run. What is `morning` now?")]),
            ]),
            ("Looping and comprehensions", [
                WORKED("k-stock", "Which drugs are running low?",
                       """
                       Two lists line up: drug names and boxes left. Print the names with fewer than 3 boxes, sorted alphabetically.
                       """,
                       [("zip walks both lists together, one pair at a time.",
                         "names = [\"insulin\", \"adrenaline\", \"amiodarone\", \"atropine\"]\nboxes = [5, 2, 1, 4]\nfor n, b in zip(names, boxes):\n    print(n, b)"),
                        ("A comprehension keeps only the pairs that pass the test, and only the name from each.",
                         "names = [\"insulin\", \"adrenaline\", \"amiodarone\", \"atropine\"]\nboxes = [5, 2, 1, 4]\nlow = [n for n, b in zip(names, boxes) if b < 3]"),
                        ("sorted() returns a new, sorted list.",
                         "names = [\"insulin\", \"adrenaline\", \"amiodarone\", \"atropine\"]\nboxes = [5, 2, 1, 4]\nlow = [n for n, b in zip(names, boxes) if b < 3]\nprint(sorted(low))")]),
            ]),
        ],
        "cheat": [
            ("a.append(x)  a.extend(b)", "add one item; add every item of b"),
            ("a.insert(i, x)  a.pop()  a.remove(x)", "insert at i; take the last off; remove the first x"),
            ("sorted(a)  a.sort()", "new sorted list; sort in place (returns None)"),
            ("sorted(a, key=len, reverse=True)", "sort by a key, biggest first"),
            ("b = a", "a second name for the SAME list"),
            ("a[:]  list(a)  a.copy()", "a shallow copy"),
            ("[f(x) for x in a if cond]", "build a new list in one expression"),
            ("t = (1, 2)  (5,)", "tuples cannot change; one item needs a comma"),
            ("zip(a, b)  enumerate(a)", "walk lists together; number the items"),
            ("x in a", "membership: checks every item (slow on long lists)"),
        ],
    },
    "py07": {
        "insert": [
            ("The counting pattern", [
                WALK("w-count", "Count complaints at triage",
                     """
                     seen = ["chest pain", "fever", "fever", "cut", "fever"]
                     counts = {}
                     for c in seen:
                         counts[c] = counts.get(c, 0) + 1
                     top = max(counts, key=counts.get)
                     print(counts, top)
                     """,
                     {2: "An empty dict, before the loop: the accumulator.",
                      4: "get gives 0 the first time a key is missing, so there is no KeyError. Watch the dict box grow, and a count go up when a complaint repeats.",
                      5: "max over a dict looks at its keys; key=counts.get compares them by their counts."},
                     ask=[(5, "counts", "The loop has finished. What is `counts`? (Keys in the order first seen.)")]),
            ]),
            ("Sets: unique items, fast membership", [
                WORKED("k-allergy", "Safe to give?",
                       """
                       A patient is allergic to some drugs. Given the drugs in a prescription, print the ones that clash, sorted, or `safe` if none do.
                       """,
                       [("Sets are made for this: membership and overlap are fast and simple.",
                         "allergies = {\"penicillin\", \"sulfa\"}\nprescribed = {\"amoxicillin\", \"penicillin\", \"ibuprofen\"}"),
                        ("& gives what both sets share.",
                         "allergies = {\"penicillin\", \"sulfa\"}\nprescribed = {\"amoxicillin\", \"penicillin\", \"ibuprofen\"}\nclash = allergies & prescribed"),
                        ("An empty set is falsy. Sets have no order, so sort before printing.",
                         "allergies = {\"penicillin\", \"sulfa\"}\nprescribed = {\"amoxicillin\", \"penicillin\", \"ibuprofen\"}\nclash = allergies & prescribed\nif clash:\n    print(sorted(clash))\nelse:\n    print(\"safe\")")]),
            ]),
        ],
        "cheat": [
            ("d[k]  d.get(k, default)", "look up; KeyError if missing / a default instead"),
            ("d[k] = v   del d[k]", "set or replace; remove"),
            ("for k, v in d.items():", "loop over keys and values together"),
            ("d[k] = d.get(k, 0) + 1", "the counting pattern"),
            ("d.setdefault(k, []).append(x)", "the grouping pattern"),
            ("{k: v for k, v in pairs}", "dict comprehension"),
            ("set(a)  x in s", "unique items; fast membership"),
            ("a | b  a & b  a - b  a ^ b", "union, both, only in a, in exactly one"),
            ("Keys", "must be immutable: str, int, tuple; not lists"),
            ("Order", "dicts keep insertion order; sets have no order"),
        ],
    },
    "py08": {
        "insert": [
            ("Exceptions travel up through the callers", [
                WALK("w-raise", "An error travels up and is caught",
                     """
                     def dose_per_kg(mg, kg):
                         if kg <= 0:
                             raise ValueError("weight must be positive")
                         return mg / kg

                     for w in [20, 0]:
                         try:
                             print(dose_per_kg(500, w))
                         except ValueError as e:
                             print("skipped:", e)
                     """,
                     {6: "Two weights: one fine, one impossible.",
                      8: "The call runs inside try. Watch the stack: dose_per_kg gets its own frame.",
                      3: "raise stops the function at once. No return happens: the error travels up to the caller.",
                      10: "The except in the caller catches it, and the loop carries on with the next weight."},
                     ask=[(4, "kg", "First call, just before the division: what is `kg`?")]),
            ]),
            ("A debugging method that works", [
                WORKED("k-debug", "Debug the average that is too high",
                       """
                       `average([2, 4, 6])` should be 4.0 but this gives 6.0. Work through it the way the lesson says: reproduce, look at the values, find the first wrong one, fix, re-check.
                       """,
                       [("Reproduce it with a tiny input and print what goes in and what comes out.",
                         "def average(xs):\n    total = 0\n    for x in xs:\n        total = x\n    return total / len(xs) * 3\n\nprint(average([2, 4, 6]))"),
                        ("Look at the values inside: print total after the loop. It is 6, the last item, not 12: the first wrong value.",
                         "def average(xs):\n    total = 0\n    for x in xs:\n        total = x\n    print(\"total\", total)\n    return total / len(xs) * 3\n\nprint(average([2, 4, 6]))"),
                        ("Fix the line that made it: add to total instead of replacing it. The * 3 was someone patching the symptom; take it out.",
                         "def average(xs):\n    total = 0\n    for x in xs:\n        total = total + x\n    return total / len(xs)\n\nprint(average([2, 4, 6]))"),
                        ("Re-check with more than one input, including one where the old bug would show.",
                         "def average(xs):\n    total = 0\n    for x in xs:\n        total = total + x\n    return total / len(xs)\n\nassert average([2, 4, 6]) == 4.0\nassert average([10]) == 10.0\nassert average([1, 2]) == 1.5\nprint(\"all good\")")]),
            ]),
        ],
        "cheat": [
            ("Traceback", "read the LAST line first: type and message; the line above shows where"),
            ("try: ... except ValueError as e:", "catch one kind of error by name"),
            ("except (KeyError, IndexError):", "catch several kinds"),
            ("else: / finally:", "runs if nothing was raised / runs always"),
            ("raise ValueError(\"why\")", "stop and report a problem"),
            ("bare except:", "avoid: it hides real bugs (even typos)"),
            ("ValueError TypeError KeyError IndexError ZeroDivisionError", "the common five"),
            ("Debugging", "reproduce, look at values, find the first wrong one, fix, re-check"),
            ("assert cond, \"msg\"", "a check that stops early with a message"),
            ("print(repr(x))", "see exactly what a value is, quotes and spaces included"),
        ],
    },
}
