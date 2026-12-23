from dsl import *

ALM = '''def minutes(clock):
    h, m = clock.split(":")
    return int(h) * 60 + int(m)

def almanac(text):
    entries, bad = [], []
    for n, line in enumerate(text.split("\\n"), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            when, who, what = [p.strip() for p in line.replace("|", ";").split(";")]
            day, span = when.split()
            start, end = [minutes(c) for c in span.split("-")]
        except ValueError:
            bad.append(n)
            continue
        if end <= start:
            end += 24 * 60
        entries.append((day, start, end, who, what))
    hours = {}
    for day, start, end, who, what in entries:
        hours[who] = hours.get(who, 0) + end - start
    clashes = []
    for i, a in enumerate(entries):
        for b in entries[i + 1:]:
            if a[0] == b[0] and a[3] == b[3] and a[1] < b[2] and b[1] < a[2]:
                clashes.append(f"{a[3]} {a[0]}: {a[4]} / {b[4]}")
    return {"hours": {w: f"{t // 60}:{t % 60:02d}" for w, t in sorted(hours.items())}, "clashes": clashes, "bad": bad}
'''

DISTRICT = district(
    "row",
    opener=[
        """
        Behind the Conveyor Works a narrow street runs downhill. No factories here, no belts: just front doors, forty of them, each with a lamp. **Lamp Row** is where the people of Calx go home.

        "You repair the big machines," says Tilda, the lamplighter, and holds up her ladder like a flag. "Who repairs the small ones?"
        """,
        """
        Behind every door on the row there is a small helper made of brass: one works out hours, one splits the bill, one teaches German to a hat. The Founders' children built them for fun. Since the clock stopped, each is wrong in its own way.

        "Small programs," says NIT, and almost sounds fond of them. "One job each. Those are the ones people actually use. **Every lesson here ends in a tool you can keep**: when it works, press TO BENCH, put your own numbers in and save it."
        """,
        """
        On the wall of the last house hangs the biggest of them, the **Kitchen Almanac**. It used to read the week's notes and tell everybody where they had to be. Predict what is left of it, then run it.

        ```
        note = "Mon 08:00-12:00; Tilda; ladder shop"
        when, who, what = note.split(";")
        print(who, "has to be at the", what)
        ```

        "It still reads one note," says Tilda, "but look at the gaps. It never learned about spaces." NIT is already oiling the first hinge. Pick any door. They are all open.
        """,
    ],
    ending=[
        """
        The Almanac rattles, swallows a week of notes and prints one clean page. Tilda: 47 hours, no clashes. Anna and Felix: one clash, Thursday, piano. Everybody reads it aloud at the same time.
        """,
        """
        That evening all forty lamps are lit by ten past five. It has not happened since the clock stopped.

        "Eight small tools," says NIT, "and one that uses them all. That is what big programs are. I have told nobody, because nobody asked."
        """,
        """
        At the bottom of the Almanac's page there is one more line, in a type nobody on the row has ever seen. Predict what this prints, then run it.

        ```
        note = "Every day 06:00-06:00; MERIDIAN; wait for the bell"
        when, who, what = [p.strip() for p in note.split(";")]
        start, end = when.split()[-1].split("-")
        print(who, "-", what, "-", "all day" if start == end else "part of the day")
        ```

        The lamps end where the road bends, and past the bend you can see the first roofs of **Signal Bazaar**, and above them a tower with a bell that does not ring.
        """,
    ],
    archive=[
        ARCHIVE("midnight", "1884", "A day that begins at midnight",
                "In October 1884 delegates of 25 countries met in Washington to agree on a prime meridian. They chose Greenwich, and they also recommended a *universal day* that begins at midnight there and is counted from zero up to twenty-four hours. A clock counted from 0 to 24 is what makes `hours * 60 + minutes` work.",
                "International Conference Held at Washington for the Purpose of Fixing a Prime Meridian and a Universal Day. Protocols of the Proceedings (1884)", "row01"),
        ARCHIVE("orbiter", "1999", "The spacecraft lost to a unit",
                "NASA's Mars Climate Orbiter was lost on 23 September 1999 as it arrived at Mars. One piece of ground software gave its thruster figures in pound-force seconds, and the software that read them expected newton-seconds. The investigation named that missing conversion as the root cause.",
                "Mars Climate Orbiter Mishap Investigation Board, Phase I Report (November 1999)", "row02"),
        ARCHIVE("ieee754", "1985", "The rule for the middle",
                "Before 1985 different computers rounded in different ways, and the same program gave different answers. The standard IEEE 754 fixed that for floating point numbers. Its default rule is *round to nearest, ties to even*, which is why Python's `round(2.5)` is 2.",
                "IEEE Standard for Binary Floating-Point Arithmetic, ANSI/IEEE Std 754-1985", "row02"),
        ARCHIVE("playfair", "1786", "The first bar chart",
                "The Scottish engineer William Playfair wanted readers to see trade figures at a glance. His *Commercial and Political Atlas* of 1786 drew them as lines over time, and, for one year of Scotland's trade, as bars. It is usually named as the first bar chart of statistics in print.",
                "W. Playfair, \"The Commercial and Political Atlas\" (London, 1786)", "row03"),
        ARCHIVE("pacioli", "1494", "Two sides that must agree",
                "The friar and mathematician Luca Pacioli printed a description of the bookkeeping used by the merchants of Venice: every amount is written twice, once as a debit and once as a credit. If the two sides do not add up to the same, there is a mistake somewhere. It is an invariant, five hundred years before the word was used for programs.",
                "L. Pacioli, \"Summa de arithmetica, geometria, proportioni et proportionalita\" (Venice, 1494)", "row04"),
        ARCHIVE("duden", "1880", "One spelling for German",
                "In 1880 the headmaster Konrad Duden published his complete spelling dictionary of the German language, with about 27,000 entries on fewer than 200 pages. It gave schools and printers one form to agree on, and his name is still on the standard dictionary.",
                "K. Duden, \"Vollständiges Orthographisches Wörterbuch der deutschen Sprache\" (Leipzig, 1880)", "row05"),
        ARCHIVE("allen", "1983", "Thirteen ways to meet",
                "James F. Allen listed every way two stretches of time can lie next to each other: before, meets, overlaps, during, starts, finishes, the reverse of each, and equal. That makes thirteen. Calendar and planning programs still use his names.",
                "J. F. Allen, \"Maintaining Knowledge about Temporal Intervals\", Communications of the ACM 26(11), 1983", "row06"),
        ARCHIVE("visicalc", "1979", "VisiCalc: a table that calculates",
                "Dan Bricklin had the idea as a student at Harvard Business School, watching a table on a blackboard being corrected by hand, and wrote VisiCalc with Bob Frankston. It came out for the Apple II in 1979. It was the first spreadsheet program for a personal computer, and for many offices the reason to buy one.",
                "D. Bricklin, \"Bricklin on Technology\" (2009)", "row07"),
        ARCHIVE("adventure", "1977", "You are standing at the end of a road",
                "Will Crowther, a programmer and cave explorer, wrote *Colossal Cave Adventure* around 1976, partly for his daughters. Don Woods at Stanford found it, asked for permission and extended it in 1977. It understood commands of one or two words, such as `go north` and `take lamp`, and gave the adventure game its name.",
                "D. G. Jerz, \"Somewhere Nearby is Colossal Cave\", Digital Humanities Quarterly 1(2), 2007", "row08"),
    ],
    quests=[
        JOB("quest", "restgap", "Side quest: enough rest?",
            """
            Write `short_rests(shifts, need)`. `shifts` is a list of tuples `(day, start, end)` in time order: `day` counts from 0, and the times are texts such as `"08:00"`. An end at or before its start is on the next day. Return the list of rests **shorter than** `need` hours, each as a pair `(day_of_the_next_shift, minutes_of_rest)`.

            `short_rests([(0, "08:00", "20:00"), (1, "06:00", "14:00")], 11)` is `[(1, 600)]`: ten hours.
            """,
            "def short_rests(shifts, need):\n    pass\n",
            """
            f = ns.get("short_rests")
            check_eq("ten hours are not eleven", lambda: f([(0, "08:00", "20:00"), (1, "06:00", "14:00")], 11), [(1, 600)], "Put everything on one line of time: day * 1440 + minutes.")
            check_eq("exactly enough", lambda: f([(0, "08:00", "20:00"), (1, "07:00", "14:00")], 11), [])
            check_eq("after a night", lambda: f([(0, "20:00", "08:00"), (1, "14:00", "22:00"), (3, "08:00", "09:00")], 11), [(1, 360)], "The night ends on day 1 at 08:00.")
            check_eq("one shift has no rest", lambda: f([(0, "08:00", "20:00")], 11), [])
            """,
            "Turn each shift into `(day, start, end)` in minutes since the start of day 0. Then compare each start with the end before it, using `zip(xs, xs[1:])`.",
            """
            def minutes(clock):
                h, m = clock.split(":")
                return int(h) * 60 + int(m)

            def short_rests(shifts, need):
                line = []
                for day, start, end in shifts:
                    a = day * 1440 + minutes(start)
                    b = day * 1440 + minutes(end)
                    if b <= a:
                        b += 1440
                    line.append((day, a, b))
                out = []
                for one, two in zip(line, line[1:]):
                    rest = two[1] - one[2]
                    if rest < need * 60:
                        out.append((two[0], rest))
                return out
            """, after="row01"),
        JOB("quest", "coins", "Side quest: the fewest coins",
            """
            Write `change(cents, coins)` that returns a dict from coin to how many you hand out, using the biggest coin that still fits every time. Coins you do not use are left out. `coins` may be in any order, and always contains a 1.

            `change(87, [1, 5, 10, 25, 50])` is `{50: 1, 25: 1, 10: 1, 1: 2}`.
            """,
            "def change(cents, coins):\n    pass\n",
            """
            f = ns.get("change")
            check_eq("87 cents", lambda: f(87, [1, 5, 10, 25, 50]), {50: 1, 25: 1, 10: 1, 1: 2}, "Go through the coins from big to small: how many fit (//), what is left (%)?")
            check_eq("nothing to pay", lambda: f(0, [1, 5]), {})
            check_eq("the greedy way is not always the best", lambda: f(6, [1, 3, 4]), {4: 1, 1: 2}, "3 + 3 would be only two coins. This function is asked for the greedy answer: biggest first.")
            """,
            "`for c in sorted(coins, reverse=True)`: `n, cents = divmod(cents, c)`; store `n` if it is not 0.",
            """
            def change(cents, coins):
                out = {}
                for c in sorted(coins, reverse=True):
                    n, cents = divmod(cents, c)
                    if n:
                        out[c] = n
                return out
            """, after="row04"),
        JOB("quest", "nearly", "Side quest: nearly right",
            """
            A drill is kinder when it can say *nearly*. Write `nearly(a, b)` that returns `True` when the two words are equal or differ by exactly **one** letter: one swapped for another, one missing, or one too many.

            `nearly("Fenster", "Fnster")` and `nearly("Lampe", "Lumpe")` are `True`; `nearly("Uhr", "Ruh")` is `False`.
            """,
            "def nearly(a, b):\n    pass\n",
            """
            f = ns.get("nearly")
            check_eq("one missing", lambda: f("Fenster", "Fnster"), True, "Find the first place where they differ. Then the rest must match after leaving one letter out.")
            check_eq("one too many", lambda: f("Uhr", "Uhrr"), True)
            check_eq("one swapped", lambda: f("Lampe", "Lumpe"), True)
            check_eq("equal", lambda: f("Brot", "Brot"), True)
            check_eq("two wrong", lambda: f("Uhr", "Ruh"), False)
            check_eq("two missing", lambda: f("Abend", "Abe"), False)
            check_eq("an empty answer", lambda: f("", "ab"), False)
            """,
            "Let `i` run while the letters are equal. Then compare the rests: `a[i+1:] == b[i+1:]` (swapped), `a[i+1:] == b[i:]` or `a[i:] == b[i+1:]` (one too many).",
            """
            def nearly(a, b):
                if a == b:
                    return True
                i = 0
                while i < len(a) and i < len(b) and a[i] == b[i]:
                    i += 1
                return a[i + 1:] == b[i + 1:] or a[i + 1:] == b[i:] or a[i:] == b[i + 1:]
            """, after="row05"),
        JOB("quest", "shortest", "Side quest: the shortest way",
            """
            Write `route(world, start, goal)` that returns the shortest list of directions from one room to another, or `None` when there is no way. `world` is a dict from room to exits, as in lesson 8. Take the exits in the order in which they are written.

            Look at all rooms one step away, then all rooms two steps away, and so on. The first time you meet the goal, that is the shortest way.
            """,
            "def route(world, start, goal):\n    pass\n",
            """
            f = ns.get("route")
            W = {"hall": {"north": "kitchen", "east": "yard"}, "kitchen": {"down": "cellar"}, "yard": {"north": "shed"}, "shed": {"west": "cellar"}, "cellar": {}}
            check_eq("two steps, not three", lambda: f(W, "hall", "cellar"), ["north", "down"], "Keep a list of (room, way so far). Always take the oldest entry from the front.")
            check_eq("already there", lambda: f(W, "shed", "shed"), [])
            check_eq("no way back", lambda: f(W, "cellar", "hall"), None)
            check_eq("a circle does not trap it", lambda: f({"a": {"n": "b"}, "b": {"s": "a"}, "c": {}}, "a", "c"), None, "Remember the rooms you have seen in a set.")
            """,
            "`queue = [(start, [])]`, `seen = {start}`. While the queue is not empty: `room, way = queue.pop(0)`; if it is the goal, return the way; else add every unseen neighbour with `way + [direction]`.",
            """
            def route(world, start, goal):
                queue = [(start, [])]
                seen = {start}
                while queue:
                    room, way = queue.pop(0)
                    if room == goal:
                        return way
                    for direction, target in world[room].items():
                        if target not in seen:
                            seen.add(target)
                            queue.append((target, way + [direction]))
                return None
            """, after="row08"),
    ],
    exam=[
        EXAMSLOT("row01",
                 XITEM("rx-time-a", """
                 start, end = 22 * 60, 6 * 60 + 30
                 gap = end - start
                 if gap <= 0:
                     gap += 1440
                 print(gap // 60, gap % 60)
                 """, "390 - 1320 is -930; with a day added it is 510 minutes: 8 hours 30."),
                 XITEM("rx-time-b", """
                 total = 0
                 for s in ["0:50", "1:20"]:
                     h, m = s.split(":")
                     total += int(h) * 60 + int(m)
                 print(f"{total // 60}:{total % 60:02d}")
                 """, "50 + 80 is 130 minutes: 2:10.")),
        EXAMSLOT("row02",
                 XITEM("rx-round-a", """
                 print(round(6.5), round(7.5), int(-3.9), -3.9 // 1)
                 """, "Both halves go to the even neighbour: 6 and 8. int cuts toward zero, // goes down and stays a float."),
                 XITEM("rx-round-b", """
                 G = {"g": 1, "kg": 1000, "t": 1000000}
                 print(2.5 * G["t"] / G["kg"])
                 print(17 // 5 + (1 if 17 % 5 else 0))
                 """, "2.5 tonnes are 2500.0 kg. 17 items need 4 boxes of 5: three full ones and one for the rest.")),
        EXAMSLOT("row03",
                 XITEM("rx-log-a", """
                 log = [4, None, 0, 8]
                 k = [x for x in log if x is not None]
                 print(sum(k) / len(k), len([x for x in log if x]))
                 """, "Three known values, 0 included: 12 / 3 is 4.0. `if x` drops 0 as well as None, so 2 are left."),
                 XITEM("rx-log-b", """
                 v = [1, 2, 3, 4, 5]
                 i, n = 3, 3
                 w = v[max(0, i - n + 1):i + 1]
                 print(w, sum(w) / len(w))
                 """, "From position 1 up to and including position 3: [2, 3, 4], average 3.0.")),
        EXAMSLOT("row04",
                 XITEM("rx-bill-a", """
                 total, n = 1003, 4
                 parts = [total // n + (1 if i < total % n else 0) for i in range(n)]
                 print(parts, sum(parts) == total)
                 """, "250 each and 3 left over, so three people pay one more. The parts add up."),
                 XITEM("rx-bill-b", """
                 b = {"Ada": -20, "Ben": 50, "Cy": -30}
                 print(min(b, key=b.get), max(b, key=b.get), sum(b.values()))
                 """, "With key=b.get the names are compared by their values: Cy owes most, Ben is owed most. The sum is 0, as it must be.")),
        EXAMSLOT("row05",
                 XITEM("rx-word-a", """
                 boxes = {}
                 for a, w in [("die", "Uhr"), ("das", "Brot"), ("die", "Lampe")]:
                     boxes.setdefault(a, []).append(w)
                 print(boxes["die"], len(boxes))
                 """, "Two words share the box die, and there are two boxes."),
                 XITEM("rx-word-b", """
                 print(" ".join("  Der   Hut ".lower().split()) == "der hut")
                 s = {"x": 2, "y": 0, "z": 1}
                 print(sorted(s, key=s.get))
                 """, "After tidying both are der hut. The keys are sorted by their values.")),
        EXAMSLOT("row06",
                 XITEM("rx-slot-a", """
                 a, b = (9, 12), (12, 15)
                 print(a[0] < b[1] and b[0] < a[1])
                 print(max(9, 11), min(12, 14))
                 """, "They only touch, and 12 < 12 is False. The common part of (9, 12) and (11, 14) runs from 11 to 12."),
                 XITEM("rx-slot-b", """
                 out = []
                 for s, e in sorted([(5, 6), (1, 3), (2, 4)]):
                     if out and s <= out[-1][1]:
                         out[-1] = (out[-1][0], max(out[-1][1], e))
                     else:
                         out.append((s, e))
                 print(out)
                 """, "Sorted: (1, 3), (2, 4), (5, 6). The first two melt into (1, 4); 5 is after 4, so a new slot begins.")),
        EXAMSLOT("row07",
                 XITEM("rx-table-a", """
                 parts = [p.strip() for p in "ink ; 5|red".replace("|", ";").split(";")]
                 print(parts, parts[1] * 2)
                 """, "One kind of separator, then split and strip. The 5 is still text, so * 2 repeats it: 55."),
                 XITEM("rx-table-b", """
                 rows = [["a", "10"], ["bcd", "7"]]
                 print([max(len(x) for x in c) for c in zip(*rows)])
                 print("7".rjust(3) + "|" + "a".ljust(3) + "|")
                 """, "zip(*rows) gives the columns; their longest entries are 3 and 2. rjust fills on the left, ljust on the right.")),
        EXAMSLOT("row08",
                 XITEM("rx-game-a", """
                 state = {"room": "hall", "bag": ["key"]}
                 copy = dict(state)
                 copy["room"] = "attic"
                 copy["bag"].append("map")
                 print(state)
                 """, "The outer dict was copied, so the room stays. The list inside is shared, so the map shows up in both."),
                 XITEM("rx-game-b", """
                 world = {"a": {"n": "b"}, "b": {"n": "c", "s": "a"}, "c": {}}
                 here = "a"
                 for way in "nsnnn":
                     here = world[here].get(way, here)
                 print(here)
                 """, "b, a, b, c, and then the wall: get gives back where you already are.")),
    ],
    project=JOB("project", "almanac", "Boss machine: the Kitchen Almanac",
                """
                Rebuild the Almanac. It reads the notes of the week, one per line, and tells the household what matters. Write `almanac(text)`.

                A note looks like this: `Mon 08:00-12:00; Tilda; ladder shop`. The parts are the day and the time, who, and what. `|` may be used in place of `;`. Spaces around the parts do not matter. Empty lines and lines that start with `#` are skipped. An end at or before the start is on the next day.

                Return a dict with three keys:

                - `"hours"`: a dict from person (in alphabetical order) to their total time, such as `"12:30"`
                - `"clashes"`: a list of texts like `"Anna Thu: piano / dentist"`, for every two notes of the **same person on the same day** that overlap, in the order of the notes. Touching is not a clash.
                - `"bad"`: the numbers of the lines that could not be read, counted from 1

                Build it from small functions. You have written most of them already on this street.
                """,
                "def almanac(text):\n    pass\n",
                """
                f = ns.get("almanac")
                check("defines almanac", lambda: callable(f), "Start with def almanac(text):")
                WEEK = "# our week\\nMon 08:00-12:00; Tilda; ladder shop\\n\\nThu 16:00-18:00 | Anna | piano\\nThu 17:30-18:15; Anna; dentist\\nThu 17:00-19:00; Felix; piano\\nsomething about jam\\nFri 18:00-05:00; Tilda; lamps"
                check_eq("a normal week", lambda: f(WEEK), {"hours": {"Anna": "2:45", "Felix": "2:00", "Tilda": "15:00"}, "clashes": ["Anna Thu: piano / dentist"], "bad": [7]}, "Read every line into (day, start, end, who, what) first. Then hours and clashes are two separate loops.")
                check_eq("the people are in order", lambda: list(f(WEEK)["hours"]), ["Anna", "Felix", "Tilda"], "sorted(hours.items())")
                check_eq("touching is no clash, other days neither", lambda: f("Mon 08:00-09:00; A; x\\nMon 09:00-10:00; A; y\\nTue 08:30-09:30; A; z")["clashes"], [])
                check_eq("a time that is not one", lambda: f("Mon 08.00-12.00; A; x\\nMon 8-9; B; y"), {"hours": {}, "clashes": [], "bad": [1, 2]}, "Splitting or int raises a ValueError. Catch it and note the line number.")
                check_eq("an empty page", lambda: f(""), {"hours": {}, "clashes": [], "bad": []})
                """,
                "Loop with `enumerate(..., start=1)`. In a `try`: replace `|`, split into three parts, split the first at the space and at the dash, `minutes` for both ends. `except ValueError` adds the number to `bad`. Then one loop for the hours, and a loop inside a loop for the clashes.",
                ALM),
    meridian=[
        MERIDIAN("row01", "rm-wait", "MERIDIAN log, page 17: a very long shift",
                 """
                 start = end = 6 * 60
                 gap = end - start
                 if gap <= 0:
                     gap += 1440
                 print("waited", gap // 60, "hours today")
                 """,
                 "From 06:00 to 06:00 is a full day. MERIDIAN writes the same line every morning, as if each day were its first."),
        MERIDIAN("row04", "rm-share", "MERIDIAN log, page 18: shared work",
                 """
                 ticks, towers = 86400, 7
                 print(ticks // towers, "each,", ticks % towers, "left for the Bell Tower")
                 """,
                 "Once, seven towers shared the seconds of the day. They do not divide evenly. Somebody had to take the last six, and somebody no longer does."),
        MERIDIAN("row06", "rm-overlap", "MERIDIAN log, page 19: they must overlap",
                 """
                 ask, listen = (360, 361), (361, 362)
                 print("heard:", ask[0] < listen[1] and listen[0] < ask[1])
                 """,
                 "MERIDIAN asks at minute 360. The Bell Tower listens from minute 361. The two only touch, so nobody has heard the question in eleven years."),
        MERIDIAN("row08", "rm-state", "MERIDIAN log, page 20: one missing move",
                 """
                 moves = {("waiting", "bell"): "ticking", ("ticking", "stop"): "waiting"}
                 state = "waiting"
                 for signal in ["tick?", "tick?", "bell"]:
                     state = moves.get((state, signal), state)
                     print(signal, "->", state)
                 """,
                 "MERIDIAN is a state machine with two states. Only one signal wakes it, and it is not one it can send itself: the bell."),
    ],
)
