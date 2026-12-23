from dsl import *

CITY = city(
    "row06",
    opener="The piano at number 33 is shared by two households and one stubborn wall calendar. Both have booked it for Thursday at five. Again.",
    scene="""
    From number 33 comes the sound of two people playing two different pieces on one piano. The wall calendar between them insists that there is no clash.

    NIT reads the calendar's rule. Predict what it prints, then run it:

    ```
    anna = (16, 18)
    felix = (17, 19)
    print("same start:", anna[0] == felix[0])
    print("clash:", anna[0] == felix[0] and anna[1] == felix[1])
    ```

    "It only complains when both times are *identical*," says NIT. "Two trams on one track do not have to leave at the same minute to meet. You need a better question."
    """,
    jobs=[
        JOB("story", "piano", "Who plays when?",
            """
            Write `first_clash(bookings)` that takes a list of tuples `(name, start, end)` in any order and returns the first pair of names, in order of time, whose bookings overlap, or `None` when all is well. Sorted by start, it is enough to compare each booking with the next one.

            `first_clash([("Felix", 17, 19), ("Anna", 16, 18)])` is `("Anna", "Felix")`.
            """,
            "def first_clash(bookings):\n    pass\n",
            """
            f = ns.get("first_clash")
            check_eq("the Thursday problem", lambda: f([("Felix", 17, 19), ("Anna", 16, 18)]), ("Anna", "Felix"), "sorted(bookings, key=lambda b: b[1]) puts them in time order.")
            check_eq("one after the other", lambda: f([("Anna", 16, 17), ("Felix", 17, 19)]), None, "Touching is fine: the next one must start before the previous one ends.")
            check_eq("the second and third", lambda: f([("Cy", 12, 14), ("Ada", 8, 9), ("Ben", 10, 13)]), ("Ben", "Cy"))
            check_eq("nobody plays", lambda: f([]), None)
            """,
            "`order = sorted(bookings, key=lambda b: b[1])`, then `for a, b in zip(order, order[1:])`: a clash is `b[1] < a[2]`.",
            """
            def first_clash(bookings):
                order = sorted(bookings, key=lambda b: b[1])
                for a, b in zip(order, order[1:]):
                    if b[1] < a[2]:
                        return (a[0], b[0])
                return None
            """),
        JOB("repair", "shrink", "Repair the shrinking booking",
            """
            Two busy times, `(8, 18)` and `(9, 10)`, should melt into `(8, 18)`. The program prints `(8, 10)`. Repair it.
            """,
            """
            a = (8, 18)
            b = (9, 10)
            if b[0] <= a[1]:
                a = (a[0], b[1])
            print(a)
            """,
            """
            check_eq("prints (8, 18)", lambda: out.strip(), "(8, 18)", "The second one lies inside the first. Which of the two ends is the right one?")
            def longer():
                n2, o2 = rerun("b = (9, 10)", "b = (17, 21)")
                return o2.strip()
            check_eq("and it can still grow", longer, "(8, 21)", "Take the later of the two ends.")
            """,
            "`max(a[1], b[1])`",
            """
            a = (8, 18)
            b = (9, 10)
            if b[0] <= a[1]:
                a = (a[0], max(a[1], b[1]))
            print(a)
            """, kind="fix"),
    ],
    read=[
        READ("r-busy", "How busy is the piano?",
             """
             slots = [(16, 18), (9, 10), (17, 19)]
             busy, last = 0, 0
             for start, end in sorted(slots):
                 start = max(start, last)
                 busy += max(0, end - start)
                 last = max(last, end)
             print(busy, "hours")
             """,
             "The two evening slots share the hour from 17 to 18. By starting each slot no earlier than the last end, that hour is counted only once: 1 + 2 + 1 = 4, not 5."),
    ],
    parsons=[
        PARSONS("p-next", "The next free hour",
                "Order the lines to print the first whole hour from 8 on that is not busy: `11`. One line is a decoy.",
                ["busy = [(8, 10), (10, 11), (13, 15)]",
                 "hour = 8",
                 "for start, end in busy:",
                 "    if start <= hour < end:",
                 "        hour = end",
                 "print(hour)"],
                """
                check("prints 11", lambda: out.strip() == "11")
                """,
                distractors=["        hour = start"]),
    ],
    teach=TEACH(
        "Explain the one-line overlap test to Anna and Felix, and why it is enough.",
        "Two bookings do not overlap only if one of them is over before the other begins. There are just two ways for that: mine ends before yours starts, or yours ends before mine starts. If neither is true, they must share some time. Turned round, the test is: mine starts before yours ends, and yours starts before mine ends. It covers every case, also when one booking lies inside the other.",
        points=[
            "ask first when they do NOT overlap",
            "that is when one ends before the other starts",
            "turned round: each starts before the other ends",
            "it also covers one inside the other",
        ]),
    terms=[
        TERM("interval", "A stretch from a start to an end, stored as a pair. Appointments, shifts and page ranges are all intervals.", "`(9, 12)`", "Forgetting to decide whether the end itself still belongs to it.", q="What is an interval, and what do you have to decide about its end?", id="t-interval"),
        TERM("nested loop", "A loop inside a loop. The inner one runs completely for every round of the outer one.", "every pair of mine and yours", "Using it on two long lists without noticing that the number of rounds is multiplied.", q="How many rounds do a loop of 30 and a loop of 40 inside it make?", id="t-nested"),
    ],
    nit_right=[
        "Correct. Anna plays until five, Felix from five. At five exactly there is one second of silence, which I enjoy.",
        "Accepted. One line, six cases. That is a good rate.",
    ],
)
