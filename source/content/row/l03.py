from dsl import *

LESSON = lesson(
    "row03", "row", 3, "A log with averages", 40,
    """
    A number a day, with days missing: averages that ignore the gaps, a weekly average that calms the jumps, and a small chart made of text. Works for anything you write down: study minutes, steps, a growing pumpkin.
    """,
    [
        "Skip missing days instead of counting them as zero",
        "Smooth a jumpy list with a moving average",
        "Tell the average from the middle value",
        "Draw a bar chart with nothing but text",
    ],
    [
        H("A missing day is not a zero"),
        P("""
        Real logs have holes. Store a missed day as `None`, which means "nothing here". Then leave it out of the sum **and** out of the count.
        """),
        CODE("""
        log = [52, None, 58, 61, None, 64]
        known = [x for x in log if x is not None]
        print(known)
        print(sum(known) / len(known))
        print(sum(known) / len(log))
        """),
        P("""
        The last line is the common mistake: it divides by six days although only four were written down, so the answer is far too low.
        """),
        NOTE("trap", """
        `if x` is not the same as `if x is not None`. A real reading of `0` is falsy, so `if x` would throw it away.
        """),
        H("The moving average"),
        P("""
        One day jumps about. The average of the last few days moves slowly and shows the direction. Take a **window** of the last `n` values and slide it along.
        """),
        WALK("w-slide", "A window of three days",
             '''log = [50, 56, 53, 59]
n = 3
for i in range(len(log)):
    window = log[max(0, i - n + 1):i + 1]
    print(window, sum(window) / len(window))
''',
             {4: "The slice ends just after day i. It starts n - 1 days earlier, but never before day 0: that is what max(0, ...) is for.",
              5: "The first windows are short, so divide by the window's own length, not by n."},
             ask=[(5, "window", "Line 4 just ran for the first time, with `i` at 0. What is `window`?")]),
        H("Average or middle?"),
        P("""
        One strange value pulls the average toward it. The **median**, the middle value of the sorted list, does not care. If the two are far apart, look for an odd value: a slip of the finger, or a truly odd day.
        """),
        CODE("""
        log = [52, 53, 55, 56, 540]
        print(sum(log) / len(log))
        print(sorted(log)[len(log) // 2])
        """),
        H("A chart from text"),
        P("""
        `"#" * 5` is `"#####"`. That is all you need for a chart. Scale the values first, so the longest bar fits the screen.
        """),
        CODE("""
        days = {"Mon": 20, "Tue": 45, "Wed": 0, "Thu": 30}
        top = max(days.values())
        for name, value in days.items():
            bar = "#" * round(value / top * 15)
            print(f"{name} {value:>3} {bar}")
        """),
        WORKED("k-change", "How much did it change this week?",
               "Given a week of readings with gaps, print the change from the first real reading to the last one, with a sign: `+12`.",
               [("Drop the gaps first. Then first and last are easy.",
                 "log = [None, 52, 55, None, 60, 64, None]\nknown = [x for x in log if x is not None]"),
                ("Index 0 is the first, index -1 the last.",
                 "log = [None, 52, 55, None, 60, 64, None]\nknown = [x for x in log if x is not None]\nchange = known[-1] - known[0]"),
                ("`:+d` prints a whole number with its sign, plus included.",
                 "log = [None, 52, 55, None, 60, 64, None]\nknown = [x for x in log if x is not None]\nchange = known[-1] - known[0]\nprint(f\"{change:+d}\")")]),
    ],
    [
        EX("mean", "An average that skips the gaps",
           """
           Write `mean(log)` that returns the average of the values that are not `None`. If there are none at all, return `None`.

           `mean([50, None, 60])` is `55.0`.
           """,
           "def mean(log):\n    pass\n",
           """
           f = ns.get("mean")
           check_eq("one gap", lambda: f([50, None, 60]), 55.0, "Collect the real values first, then divide by how many there are.")
           check_eq("a zero is a real value", lambda: f([0, 10, None]), 5.0, "`if x` drops the 0. Use `if x is not None`.")
           check_eq("only gaps", lambda: f([None, None]), None, "An empty list has length 0, and you cannot divide by 0. Check first.")
           check_eq("an empty log", lambda: f([]), None)
           """,
           "`known = [x for x in log if x is not None]`; if `known` is empty return None; else `sum(known) / len(known)`.",
           """
           def mean(log):
               known = [x for x in log if x is not None]
               if not known:
                   return None
               return sum(known) / len(known)
           """),
        EX("moving", "The moving average",
           """
           Write `moving(log, n)` that returns a list as long as `log`. Each entry is the average of that day and up to `n - 1` days before it, rounded to 1 decimal. There are no gaps in this log.

           `moving([50, 56, 53, 59], 3)` is `[50.0, 53.0, 53.0, 56.0]`.
           """,
           "def moving(log, n):\n    pass\n",
           """
           f = ns.get("moving")
           check_eq("a window of 3", lambda: f([50, 56, 53, 59], 3), [50.0, 53.0, 53.0, 56.0], "window = log[max(0, i - n + 1):i + 1]; divide by len(window).")
           check_eq("a window of 1 changes nothing", lambda: f([4, 7, 1], 1), [4.0, 7.0, 1.0])
           check_eq("rounding", lambda: f([1, 2, 2], 3), [1.0, 1.5, 1.7], "round(..., 1)")
           check_eq("a window longer than the log", lambda: f([10, 20], 7), [10.0, 15.0], "Without max(0, ...) the start goes negative, and a negative start counts from the end.")
           """,
           "Loop `for i in range(len(log))`, cut the window with a slice, append `round(sum(window) / len(window), 1)`.",
           """
           def moving(log, n):
               out = []
               for i in range(len(log)):
                   window = log[max(0, i - n + 1):i + 1]
                   out.append(round(sum(window) / len(window), 1))
               return out
           """),
        EX("median", "The middle value",
           """
           Write `middle(values)` that returns the median: the middle value after sorting. With an even number of values, it is the average of the two in the middle. The list you are given must stay in its order.

           `middle([3, 100, 5])` is `5`; `middle([1, 2, 3, 10])` is `2.5`.
           """,
           "def middle(values):\n    pass\n",
           """
           f = ns.get("middle")
           check_eq("three values", lambda: f([3, 100, 5]), 5, "sorted(values), then the item at len // 2.")
           check_eq("four values", lambda: f([1, 2, 3, 10]), 2.5, "Two middles: positions half - 1 and half.")
           def same():
               v = [9, 1, 5]
               f(v)
               return v
           check_eq("the list keeps its order", same, [9, 1, 5], "sorted() makes a new list; .sort() changes the one you were given.")
           """,
           "`s = sorted(values)`, `half = len(s) // 2`. If `len(s) % 2` is 1 return `s[half]`, else the average of `s[half - 1]` and `s[half]`.",
           """
           def middle(values):
               s = sorted(values)
               half = len(s) // 2
               if len(s) % 2 == 1:
                   return s[half]
               return (s[half - 1] + s[half]) / 2
           """),
        EX("offbyone", "Repair the window",
           """
           This should print the average of the **last three** readings, `57.0`. It prints `54.0`. Repair the slice.
           """,
           """
           log = [48, 51, 54, 57, 60]
           last = log[1:4]
           print(sum(last) / len(last))
           """,
           """
           check_eq("prints 57.0", lambda: out.strip(), "57.0", "A slice stops before its end. Which positions hold the last three?")
           def longer():
               n2, o2 = rerun("log = [48, 51, 54, 57, 60]", "log = [48, 51, 54, 57, 60, 63, 66]")
               return o2.strip()
           check_eq("also when the log grows", longer, "63.0", "Count from the end: log[-3:] works for any length.")
           """,
           "`log[-3:]` starts three from the end and runs to the end.",
           """
           log = [48, 51, 54, 57, 60]
           last = log[-3:]
           print(sum(last) / len(last))
           """, kind="fix"),
        EX("chart", "THE TOOL: a log report",
           """
           Write `report(log, width)` that takes a dict of day to value (`None` for a missed day) and returns a list of lines, one per day:

           - the day's name, a space, the value right-aligned in 4 characters, a space, then a bar of `#`
           - the biggest value has a bar of `width` characters; the others are `round(value / biggest * width)` long
           - a missed day shows `-` in place of the value, and no bar, so its line ends after `-`

           Every line has no spaces at its end. The last line is `average 45.0` with one decimal. If every day is missed, that last line is `average -`.

           `report({"Mon": 60, "Tue": None, "Wed": 30}, 10)` is `["Mon   60 ##########", "Tue    -", "Wed   30 #####", "average 45.0"]`.
           """,
           "def report(log, width):\n    pass\n",
           """
           f = ns.get("report")
           check_eq("three days", lambda: f({"Mon": 60, "Tue": None, "Wed": 30}, 10), ["Mon   60 ##########", "Tue    -", "Wed   30 #####", "average 45.0"], "f\\"{day} {value:>4} {bar}\\" and .rstrip() for the ends.")
           check_eq("a zero is a real day", lambda: f({"Sat": 0, "Sun": 8}, 4), ["Sat    0", "Sun    8 ####", "average 4.0"], "Only None is a missed day.")
           check_eq("nothing written down", lambda: f({"Mon": None}, 10), ["Mon    -", "average -"], "max() of an empty list is an error: only look for the biggest value when there is one.")
           check_eq("all zeros", lambda: f({"Mon": 0}, 10), ["Mon    0", "average 0.0"], "Dividing by a biggest value of 0 is an error. `top = max(known) or 1` avoids it.")
           """,
           "Get `known` first and `top = (max(known) if known else 1) or 1`. In the loop, `continue` after a missed day.",
           """
           def report(log, width):
               known = [v for v in log.values() if v is not None]
               top = (max(known) if known else 1) or 1
               lines = []
               for day, value in log.items():
                   if value is None:
                       lines.append(f"{day} {'-':>4}")
                       continue
                   bar = "#" * round(value / top * width)
                   lines.append(f"{day} {value:>4} {bar}".rstrip())
               if known:
                   lines.append(f"average {sum(known) / len(known):.1f}")
               else:
                   lines.append("average -")
               return lines
           """),
    ],
    [
        PRED("""
        log = [3, None, 0, 5]
        print(len([x for x in log if x]))
        print(len([x for x in log if x is not None]))
        """, "`if x` drops both None and 0, because both are falsy: 2 left. `is not None` drops only the gap: 3 left.", {"3\n3": "0 is falsy too, so `if x` drops it."}, id="p-falsy"),
        PRED("""
        v = [10, 20, 30, 40]
        print(v[-2:], v[1:3], v[:1])
        """, "The last two; positions 1 and 2 (3 is not included); the first one, still in a list.", {"[30, 40] [20, 30, 40] [10]": "A slice stops before its end position."}, id="p-slice"),
        PRED("""
        i, n = 1, 5
        v = [7, 8, 9]
        print(v[i - n + 1:i + 1])
        print(v[max(0, i - n + 1):i + 1])
        """, "`1 - 5 + 1` is -3, and -3 counts from the end: here it happens to reach position 0. With max the start is 0 for certain. Both print [7, 8], but with a longer list only the second is right.", id="p-window"),
        PRED("""
        values = [2, 4, 900]
        print(sum(values) // 3)
        print(sorted(values)[1])
        """, "906 // 3 is 302: one odd value pulls the average far away. The middle value is still 4.", id="p-median"),
        PRED("""
        for n in [1, 3]:
            print(f"{n:>3}|" + "=" * n)
        """, "`:>3` puts the number at the right of 3 characters, so two spaces come first.", {"1|=\n3|===": ":>3 fills with spaces on the left."}, id="p-bar"),
    ],
    [
        CARD("How do you store a day with no reading, and why not 0?", "As `None`. A 0 is a real reading and would pull the average down.", "c-none"),
        CARD("Why `if x is not None` and not `if x`?", "`if x` also throws away 0 and empty text, which can be real values.", "c-isnot"),
        CARD("The window of the last `n` values up to position `i`?", "`log[max(0, i - n + 1):i + 1]`", "c-window"),
        CARD("Average or median: which one is fooled by one mad value?", "The average. The median is the middle of the sorted list and hardly moves.", "c-median"),
        CARD("The last three items of any list?", "`v[-3:]`", "c-last"),
        CARD("How do you scale bars so the biggest is `width` long?", "`round(value / top * width)`, with `top` the biggest value (and never 0).", "c-scale"),
    ],
    cheat=[
        ("[x for x in log if x is not None]", "only the real readings"),
        ("sum(v) / len(v)", "average (v must not be empty)"),
        ("log[max(0, i - n + 1):i + 1]", "the last n values up to i"),
        ("sorted(v)[len(v) // 2]", "the middle value (odd length)"),
        ("v[-3:]", "the last three"),
        ("\"#\" * round(x / top * width)", "a bar"),
        ("f\"{x:>4}\"", "right-aligned in 4 characters"),
        ("f\"{x:+d}\"", "with its sign"),
    ],
)
