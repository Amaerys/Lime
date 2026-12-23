from dsl import *

CITY = city(
    "row01",
    opener="Tilda lights the lamps from dusk to dawn, and her pay slip says she worked minus eleven hours. Bring your fare box arithmetic.",
    scene="""
    Lamp Row is where the people of Calx live: a long street of front doors, each with a lamp and a small broken helper behind it. Tilda, who lights the lamps, holds up a pay slip.

    "Eighteen hundred to five," she says. "The slip says I owe the city eleven hours."

    NIT reads the pay clock's program. Predict what it prints, then run it:

    ```
    start = 18
    end = 5
    print("hours:", end - start)
    ```

    "minus thirteen, in fact," NIT says. "The printer cannot even copy its own mistake. A clock time without a day cannot know that five o'clock is tomorrow. You will have to tell it."
    """,
    jobs=[
        JOB("story", "round", "Tilda's week",
            """
            Tilda wants her week on one line. Write `week(shifts)` that takes a list of shifts like `"18:00-05:00"` and returns text in the form `"3 shifts, 33 h 00 min"`. An end at or before the start is the next day. With one shift it says `"1 shift, ..."`.
            """,
            "def minutes(clock):\n    h, m = clock.split(\":\")\n    return int(h) * 60 + int(m)\n\ndef week(shifts):\n    pass\n",
            """
            f = ns.get("week")
            check_eq("three nights", lambda: f(["18:00-05:00", "18:00-05:00", "18:00-05:00"]), "3 shifts, 33 h 00 min", "Each night is 5 * 60 - 18 * 60 + 24 * 60 minutes.")
            check_eq("one shift, one word", lambda: f(["17:30-22:15"]), "1 shift, 4 h 45 min", "Choose the word with an if: 1 shift, otherwise shifts.")
            check_eq("a week off", lambda: f([]), "0 shifts, 0 h 00 min")
            """,
            "Add up the lengths first. Then `word = \"shift\" if len(shifts) == 1 else \"shifts\"` and one f-string.",
            """
            def minutes(clock):
                h, m = clock.split(":")
                return int(h) * 60 + int(m)

            def week(shifts):
                total = 0
                for s in shifts:
                    start, end = s.split("-")
                    gap = minutes(end) - minutes(start)
                    if gap <= 0:
                        gap += 24 * 60
                    total += gap
                word = "shift" if len(shifts) == 1 else "shifts"
                return f"{len(shifts)} {word}, {total // 60} h {total % 60:02d} min"
            """),
        JOB("repair", "forgets", "Repair the counter that forgets",
            """
            This should print the total minutes of the list, `165`. It prints `30`. Find the line in the wrong place.
            """,
            """
            parts = [90, 45, 30]
            for p in parts:
                total = 0
                total += p
            print(total)
            """,
            """
            check_eq("prints the total", lambda: out.strip(), "165", "Step through it and watch `total`: which line sets it back every time round?")
            def other():
                n2, o2 = rerun("parts = [90, 45, 30]", "parts = [10, 20]")
                return o2.strip()
            check_eq("works for another list", other, "30")
            """,
            "A running total starts at 0 once, before the loop.",
            """
            parts = [90, 45, 30]
            total = 0
            for p in parts:
                total += p
            print(total)
            """, kind="fix"),
    ],
    read=[
        READ("r-clock", "The lamp timer",
             """
             on = 17 * 60 + 40
             for lamp in range(3):
                 t = on + lamp * 15
                 print(f"{t // 60:02d}:{t % 60:02d}")
             """,
             "Minutes since midnight make this easy: add 15 each time and turn it back into a clock. 17:40, 17:55, then 18:10: the hour rolls over by itself."),
    ],
    parsons=[
        PARSONS("p-longest", "The longest shift",
                "Order the lines so the program prints the longest shift in minutes: `720`. One line is a decoy.",
                ["shifts = [240, 720, 495]",
                 "longest = 0",
                 "for s in shifts:",
                 "    if s > longest:",
                 "        longest = s",
                 "print(longest)"],
                """
                check("prints 720", lambda: out.strip() == "720")
                """,
                distractors=["    if s < longest:"],
                hint="Start with the smallest possible record, then let every shift try to beat it."),
    ],
    teach=TEACH(
        "Explain to Tilda why the pay clock said minus thirteen, and what the repaired program does differently.",
        "The program subtracted 18 from 5 because it only saw two numbers, not two clock times. It had no idea that five o'clock was on the next morning. The repaired program turns both times into minutes since midnight and subtracts. When the result is zero or less, the end must be tomorrow, so it adds one day, 1440 minutes. Then 18:00 to 05:00 comes out as eleven hours.",
        points=[
            "the program only sees numbers, not days",
            "both times become minutes since midnight",
            "zero or less means the end is the next day",
            "add 24 * 60 minutes in that case",
        ]),
    terms=[
        TERM("minutes since midnight", "A clock time as one whole number: hours times 60 plus minutes. Easy to compare, subtract and add to.", "`20:30` is `1230`", "Subtracting the hours and the minutes separately, then borrowing by hand.", q="Why turn clock times into minutes since midnight?", id="t-msm"),
        TERM("running total", "A name that starts at 0 before the loop and grows by one item each time round.", "`total = 0`, then `total += x`", "Setting it to 0 inside the loop, so it forgets everything but the last item.", q="Where does the line `total = 0` go, and what happens if it is in the wrong place?", id="t-total"),
    ],
    nit_right=[
        "Correct. Eleven hours. Tilda has framed the old slip as a warning to other clocks.",
        "Accepted. Midnight is a place where many programs fall over. Yours stepped across it.",
    ],
)
