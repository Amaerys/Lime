from dsl import *

MERGE = '''def merge(slots):
    out = []
    for start, end in sorted(slots):
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((start, end))
    return out
'''

LESSON = lesson(
    "row06", "row", 6, "Two calendars, one clash", 40,
    """
    Tell whether two appointments overlap with one short test, find every clash between two calendars, and then the free time that suits both.
    """,
    [
        "Store an appointment as a start and an end",
        "Test for an overlap with one line, touching ends included",
        "Merge a messy list of busy times into a clean one",
        "Turn busy time into free time",
    ],
    [
        H("One line decides"),
        P("""
        An appointment is a pair of numbers, `(start, end)`. To keep it easy we use whole hours here; minutes since midnight work the same way.

        There are six ways two appointments can lie next to each other. Do not test for six. Ask when they do **not** overlap: when one ends before the other starts. Turn that round and you get the whole rule: **each one starts before the other ends**.
        """),
        CODE("""
        def overlap(a, b):
            return a[0] < b[1] and b[0] < a[1]

        print(overlap((9, 12), (11, 14)))
        print(overlap((9, 12), (13, 14)))
        print(overlap((9, 17), (11, 12)))
        """),
        NOTE("trap", """
        `(9, 12)` and `(12, 14)` only touch. With `<` they do not clash, and you can walk from one to the other. With `<=` they would. Decide which one you mean and test it.
        """),
        H("Every clash"),
        P("""
        To compare two calendars, look at every pair: a loop inside a loop. The size of the clash runs from the **later start** to the **earlier end**.
        """),
        WALK("w-pairs", "Every pair, once",
             '''mine = [(8, 12), (15, 18)]
yours = [(11, 13), (17, 19)]
for a in mine:
    for b in yours:
        start = max(a[0], b[0])
        end = min(a[1], b[1])
        if start < end:
            print("clash", start, "to", end)
''',
             {5: "The clash cannot begin before both have begun: the later of the two starts.",
              6: "It is over as soon as one of them is over: the earlier of the two ends.",
              7: "If the start is not before the end, there is no common time at all."},
             ask=[(6, "start", "Line 5 just ran for the first pair, (8, 12) and (11, 13). What is `start`?")]),
        H("Clean up the busy list"),
        P("""
        Before you look for free time, melt overlapping entries together. **Sort first.** After sorting, a new entry can only overlap the last one you kept, so one look back is enough.
        """),
        CODE(MERGE + "\nprint(merge([(13, 15), (9, 11), (10, 12), (15, 16)]))\n"),
        NOTE("tip", """
        Sorting is the most useful first step there is. Many tangled problems with pairs become a single loop once the list is in order.
        """),
        H("Free is what is left"),
        P("""
        Walk through the clean busy list and keep a finger on the end of the last entry. Whenever the next one starts later than your finger, the gap between is free.
        """),
        WORKED("k-free", "Free time in one day",
               "The day runs from 8 to 20 and the busy list is clean and sorted. Print the free slots.",
               [("The finger starts at the beginning of the day.",
                 "busy = [(9, 12), (14, 16)]\nfinger = 8\nfree = []"),
                ("A gap before the next entry is free. Then move the finger to its end.",
                 "busy = [(9, 12), (14, 16)]\nfinger = 8\nfree = []\nfor start, end in busy:\n    if start > finger:\n        free.append((finger, start))\n    finger = end"),
                ("Do not forget the time after the last entry.",
                 "busy = [(9, 12), (14, 16)]\nfinger = 8\nfree = []\nfor start, end in busy:\n    if start > finger:\n        free.append((finger, start))\n    finger = end\nif finger < 20:\n    free.append((finger, 20))\nprint(free)")]),
    ],
    [
        EX("overlap", "Do they clash?",
           """
           Write `overlap(a, b)` for two pairs `(start, end)`. It returns `True` when they share some time. Touching ends do not count.

           `overlap((9, 12), (11, 14))` is `True`; `overlap((9, 12), (12, 14))` is `False`.
           """,
           "def overlap(a, b):\n    pass\n",
           """
           f = ns.get("overlap")
           check_eq("a real clash", lambda: f((9, 12), (11, 14)), True, "Each one starts before the other ends.")
           check_eq("the other way round", lambda: f((11, 14), (9, 12)), True, "The answer must not depend on the order.")
           check_eq("only touching", lambda: f((9, 12), (12, 14)), False, "Use <, not <=.")
           check_eq("one inside the other", lambda: f((9, 17), (11, 12)), True)
           check_eq("far apart", lambda: f((1, 2), (8, 9)), False)
           """,
           "`return a[0] < b[1] and b[0] < a[1]`",
           """
           def overlap(a, b):
               return a[0] < b[1] and b[0] < a[1]
           """),
        EX("clashes", "Every clash between two calendars",
           """
           Write `clashes(mine, yours)` that returns a list of the common times `(start, end)`, for every pair that overlaps, in the order of `mine` and then `yours`.

           `clashes([(8, 12), (15, 18)], [(11, 13), (17, 19)])` is `[(11, 12), (17, 18)]`.
           """,
           "def clashes(mine, yours):\n    pass\n",
           """
           f = ns.get("clashes")
           check_eq("two clashes", lambda: f([(8, 12), (15, 18)], [(11, 13), (17, 19)]), [(11, 12), (17, 18)], "The later start to the earlier end, when the start is before the end.")
           check_eq("none", lambda: f([(8, 9)], [(9, 10)]), [], "Touching is not a clash.")
           check_eq("one long day against two visits", lambda: f([(8, 20)], [(9, 10), (19, 22)]), [(9, 10), (19, 20)])
           """,
           "Two loops, `start = max(a[0], b[0])`, `end = min(a[1], b[1])`, append when `start < end`.",
           """
           def clashes(mine, yours):
               out = []
               for a in mine:
                   for b in yours:
                       start = max(a[0], b[0])
                       end = min(a[1], b[1])
                       if start < end:
                           out.append((start, end))
               return out
           """),
        EX("merge", "One clean busy list",
           """
           Write `merge(slots)` that melts overlapping **or touching** slots together and returns them sorted. The list may be in any order.

           `merge([(13, 15), (9, 11), (10, 12), (15, 16)])` is `[(9, 12), (13, 16)]`.
           """,
           "def merge(slots):\n    pass\n",
           """
           f = ns.get("merge")
           check_eq("two groups", lambda: f([(13, 15), (9, 11), (10, 12), (15, 16)]), [(9, 12), (13, 16)], "Sort first. Then compare each slot with the last one you kept.")
           check_eq("a small one inside a big one", lambda: f([(8, 18), (9, 10)]), [(8, 18)], "The end of the melted slot is the LATER of the two ends: use max.")
           check_eq("nothing to melt", lambda: f([(1, 2), (5, 6)]), [(1, 2), (5, 6)])
           check_eq("an empty day", lambda: f([]), [])
           """,
           "`for start, end in sorted(slots)`: if `out` is not empty and `start <= out[-1][1]`, replace the last one with a longer one, else append.",
           MERGE),
        EX("touch", "Repair the over-careful calendar",
           """
           This warns about a clash between a visit that ends at 12 and one that starts at 12. It should print `fine`. Repair the test, but real clashes must still be found.
           """,
           """
           a = (9, 12)
           b = (12, 14)
           if a[0] <= b[1] and b[0] <= a[1]:
               print("clash")
           else:
               print("fine")
           """,
           """
           check_eq("touching is fine", lambda: out.strip(), "fine", "12 <= 12 is True. Which comparison says strictly before?")
           def real():
               n2, o2 = rerun("b = (12, 14)", "b = (11, 14)")
               return o2.strip()
           check_eq("a real clash is still found", real, "clash")
           """,
           "`<` in place of `<=`.",
           """
           a = (9, 12)
           b = (12, 14)
           if a[0] < b[1] and b[0] < a[1]:
               print("clash")
           else:
               print("fine")
           """, kind="fix"),
        EX("meet", "THE TOOL: when are we both free?",
           """
           `merge` is given. Write `both_free(mine, yours, day, need)`.

           - `mine` and `yours` are lists of busy slots `(start, end)`, in any order
           - `day` is a pair such as `(8, 20)`; ignore everything outside it
           - `need` is the shortest slot you want

           Return the list of free slots that suit both, in order.

           `both_free([(9, 12)], [(11, 14), (17, 19)], (8, 20), 2)` is `[(14, 17)]`: the hours from 8 to 9 and 19 to 20 are too short.
           """,
           MERGE + "\ndef both_free(mine, yours, day, need):\n    pass\n",
           """
           f = ns.get("both_free")
           check_eq("one long gap", lambda: f([(9, 12)], [(11, 14), (17, 19)], (8, 20), 2), [(14, 17)], "Put both lists together and merge them. Then walk with a finger.")
           check_eq("one hour is enough", lambda: f([(9, 12)], [(11, 14), (17, 19)], (8, 20), 1), [(8, 9), (14, 17), (19, 20)])
           check_eq("nobody is busy", lambda: f([], [], (8, 20), 3), [(8, 20)])
           check_eq("busy from before until after the day", lambda: f([(5, 10)], [(18, 23)], (8, 20), 1), [(10, 18)], "The finger must never go back: finger = max(finger, end). And no gap may run past the end of the day: min(start, day[1]).")
           check_eq("no room at all", lambda: f([(6, 14)], [(13, 22)], (8, 20), 1), [])
           """,
           "`finger = day[0]`. For each `(start, end)` in `merge(mine + yours)`: the gap ends at `min(start, day[1])`; keep it if it is long enough; then `finger = max(finger, end)`. At the end, check the gap up to `day[1]`.",
           MERGE + '''
def both_free(mine, yours, day, need):
    finger = day[0]
    free = []
    for start, end in merge(mine + yours):
        gap_end = min(start, day[1])
        if gap_end - finger >= need:
            free.append((finger, gap_end))
        finger = max(finger, end)
    if day[1] - finger >= need:
        free.append((finger, day[1]))
    return free
'''),
    ],
    [
        PRED("""
        a, b = (8, 10), (10, 12)
        print(a[0] < b[1] and b[0] < a[1])
        print(a[0] <= b[1] and b[0] <= a[1])
        """, "They only touch at 10. `10 < 10` is False, `10 <= 10` is True: one character decides whether that is a clash.", id="p-touch"),
        PRED("""
        slots = [(9, 11), (8, 10), (9, 10)]
        print(sorted(slots))
        print(max(slots))
        """, "Tuples are compared from the left: first the starts, and when those are equal the ends.", {"[(8, 10), (9, 11), (9, 10)]\n(9, 11)": "Equal starts are decided by the second number: 10 comes before 11."}, id="p-tuples"),
        PRED("""
        out = [(1, 4)]
        out[-1] = (out[-1][0], max(out[-1][1], 3))
        print(out)
        out[-1] = (out[-1][0], max(out[-1][1], 9))
        print(out)
        """, "The later end wins: 3 changes nothing, 9 stretches the slot.", {"[(1, 3)]\n[(1, 9)]": "max keeps the later end, 4."}, id="p-stretch"),
        PRED("""
        n = 0
        for a in range(3):
            for b in range(4):
                n += 1
        print(n)
        """, "The inner loop runs completely for every round of the outer one: 3 times 4 pairs.", {"7": "The rounds are multiplied, not added."}, id="p-nested"),
        PRED("""
        try:
            slot = (9, 12)
            slot[1] = 13
        except TypeError:
            slot = (slot[0], 13)
        print(slot)
        """, "A tuple cannot be changed, so the assignment raises a TypeError. The except block builds a new tuple instead.", id="p-tuple"),
    ],
    [
        CARD("When do `(a0, a1)` and `(b0, b1)` overlap?", "When each starts before the other ends: `a0 < b1 and b0 < a1`.", "c-over"),
        CARD("From when to when do two overlapping slots clash?", "From the later start to the earlier end: `max(a0, b0)` to `min(a1, b1)`.", "c-common"),
        CARD("First step when you merge a list of slots?", "Sort it. Then each slot can only touch the last one you kept.", "c-sort"),
        CARD("Merging `(8, 18)` and `(9, 10)`: why `max` of the ends?", "The second may lie inside the first. Taking its end would cut the first one short.", "c-max"),
        CARD("How do tuples compare?", "From the left: the first items, and only when they are equal the next ones.", "c-tuple"),
        CARD("How do you find the free time in a sorted busy list?", "Keep a finger on the latest end so far. A start after the finger means a free gap.", "c-finger"),
    ],
    cheat=[
        ("a[0] < b[1] and b[0] < a[1]", "do they overlap?"),
        ("max(a[0], b[0]), min(a[1], b[1])", "the common time"),
        ("for start, end in sorted(slots):", "in time order"),
        ("out[-1]", "the last one kept"),
        ("finger = max(finger, end)", "never go back"),
        ("mine + yours", "both lists as one"),
    ],
)
