from dsl import *

CITY = city(
    "row03",
    opener="Mr Abbas at number 14 is growing a pumpkin for the winter fair. His scale swears it lost half its weight on Tuesday. Pumpkins do not do that.",
    scene="""
    The pumpkin sits on a weighbridge in the front garden of number 14, under its own lamp. Mr Abbas weighs it every evening and writes the number down, except on the evenings he forgets.

    "On Tuesday it halved," he says, pale. "By Wednesday it had recovered."

    NIT reads the scale's program. Predict what it prints, then run it:

    ```
    log = [40, 0, 44]
    print("average:", sum(log) / len(log))
    print("lowest:", min(log))
    ```

    "He forgot Tuesday," NIT says, "and the scale wrote a zero. Zero is a number. It means a pumpkin that weighs nothing. *Not known* is a different thing, and Python has a word for it: `None`."
    """,
    jobs=[
        JOB("story", "gaps", "Fill in the forgotten evenings",
            """
            Write `fill(log)` that returns a new list where each `None` is replaced by the last known value before it. Gaps at the very start have nothing before them, so they stay `None`.

            `fill([40, None, None, 46])` is `[40, 40, 40, 46]`.
            """,
            "def fill(log):\n    pass\n",
            """
            f = ns.get("fill")
            check_eq("two evenings missed", lambda: f([40, None, None, 46]), [40, 40, 40, 46], "Keep the last known value in a name as you go.")
            check_eq("a gap at the start stays", lambda: f([None, 12, None]), [None, 12, 12], "Start with last = None.")
            check_eq("zero is known", lambda: f([5, 0, None]), [5, 0, 0], "Test with `is not None`, not with `if x`.")
            def same():
                v = [1, None]
                f(v)
                return v
            check_eq("the old list is untouched", same, [1, None])
            """,
            "`last = None`, then for each x: if it is known, `last = x`; append `last`.",
            """
            def fill(log):
                last = None
                out = []
                for x in log:
                    if x is not None:
                        last = x
                    out.append(last)
                return out
            """),
        JOB("repair", "record", "Repair the record finder",
            """
            This should print the day with the biggest pumpkin so far, `Thu 58`. It prints `Mon 40`. Repair it.
            """,
            """
            log = [("Mon", 40), ("Tue", 44), ("Thu", 58), ("Fri", 57)]
            best = log[0]
            for entry in log:
                if entry[1] < best[1]:
                    best = entry
            print(best[0], best[1])
            """,
            """
            check_eq("prints Thu 58", lambda: out.strip(), "Thu 58", "When should a new entry replace the best one?")
            def other():
                n2, o2 = rerun('log = [("Mon", 40), ("Tue", 44), ("Thu", 58), ("Fri", 57)]', 'log = [("Sat", 3), ("Sun", 9)]')
                return o2.strip()
            check_eq("another week", other, "Sun 9")
            """,
            "The comparison points the wrong way.",
            """
            log = [("Mon", 40), ("Tue", 44), ("Thu", 58), ("Fri", 57)]
            best = log[0]
            for entry in log:
                if entry[1] > best[1]:
                    best = entry
            print(best[0], best[1])
            """, kind="fix"),
    ],
    read=[
        READ("r-growth", "What the scale should say",
             """
             log = [40, 44, 43, 50]
             for a, b in zip(log, log[1:]):
                 print(f"{b - a:+d}", end=" ")
             print("| total", log[-1] - log[0])
             """,
             "`zip(log, log[1:])` pairs each day with the next one. The changes are +4, -1 and +7, and together they make the total, 10. `end=\" \"` keeps them on one line."),
    ],
    parsons=[
        PARSONS("p-streak", "The longest run of evenings",
                "Order the lines to print the longest run of evenings without a gap: `3`. One line is a decoy.",
                ["log = [40, 41, 43, None, 44, 46]",
                 "run = best = 0",
                 "for x in log:",
                 "    run = 0 if x is None else run + 1",
                 "    best = max(best, run)",
                 "print(best)"],
                """
                check("prints 3", lambda: out.strip() == "3")
                """,
                distractors=["    best = run"],
                hint="`run` starts again at each gap. `best` only ever grows."),
    ],
    teach=TEACH(
        "Explain to Mr Abbas why writing 0 for a forgotten evening is wrong, and what the program does instead.",
        "A zero says the pumpkin was weighed and weighed nothing. The program believes it, so the average drops and the lowest value is 0. A forgotten evening is not a weight at all, so it is stored as None. The program leaves None out of the sum and also out of the count, and then the average describes only the evenings that were really weighed.",
        points=[
            "0 is a real reading, None means not known",
            "a false 0 pulls the average and the minimum down",
            "leave None out of the sum and out of the count",
        ]),
    terms=[
        TERM("moving average", "The average of the last few values, worked out again for each new day. It calms the jumps and shows the direction.", "`sum(window) / len(window)`", "Dividing by n on the first days, when the window is still shorter than n.", q="What is a moving average good for?", id="t-moving"),
        TERM("median", "The middle value of the sorted list; with an even count, the average of the two in the middle.", "median of 3, 5, 100 is 5", "Taking the middle of the list without sorting it first.", q="How do you find the median, and when is it better than the average?", id="t-median"),
    ],
    nit_right=[
        "Correct. The pumpkin never shrank. It has asked me to put that in writing.",
        "Accepted. You told nothing apart from zero. Many expensive systems do not.",
    ],
)
