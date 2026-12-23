from dsl import *

CITY = city(
    "row02",
    opener="The baker at number 9 follows a recipe from the hill country, where nothing is measured the way it is here. Her oven has opinions about it.",
    scene="""
    Number 9 smells of burnt sugar. Orla the baker has a recipe from the hills: ounces, pounds, a tin measured in feet. Her kitchen helper converts it, and the bread comes out like a roof tile.

    NIT opens the helper. Predict what it prints, then run it:

    ```
    per_ounce = round(28.35)
    print(per_ounce * 100, "g")
    print(round(28.35 * 100), "g")
    ```

    "Thirty-five grams gone," NIT says, "because it rounded an ounce before it needed to. It then did this for every ingredient. Rounding is like salt. Once, at the end."
    """,
    jobs=[
        JOB("story", "recipe", "Orla's recipe, for any number of people",
            """
            Write `scale(recipe, people, wanted)` that takes a dict of ingredient to grams for `people` people, and returns a new dict for `wanted` people, each amount rounded to the nearest whole gram. The old recipe must not change.

            `scale({"flour": 500, "salt": 9}, 4, 6)` is `{"flour": 750, "salt": 14}` (13.5 goes to the even neighbour, 14).
            """,
            "def scale(recipe, people, wanted):\n    pass\n",
            """
            f = ns.get("scale")
            check_eq("four people to six", lambda: f({"flour": 500, "salt": 9}, 4, 6), {"flour": 750, "salt": 14}, "grams * wanted / people, then round.")
            check_eq("down to one", lambda: f({"butter": 250, "sugar": 100}, 3, 1), {"butter": 83, "sugar": 33}, "Divide last and round last: rounding grams per person first gives a different answer for bigger groups.")
            check_eq("no early rounding", lambda: f({"rice": 100}, 3, 30), {"rice": 1000}, "round(100 / 3) * 30 is 990. Multiply first.")
            def same():
                r = {"flour": 500}
                f(r, 1, 2)
                return r
            check_eq("the old recipe is untouched", same, {"flour": 500}, "Build a new dict.")
            """,
            "Start with an empty dict. Loop over `recipe.items()` and store `round(grams * wanted / people)`.",
            """
            def scale(recipe, people, wanted):
                new = {}
                for name, grams in recipe.items():
                    new[name] = round(grams * wanted / people)
                return new
            """),
        JOB("repair", "upside", "Repair the upside-down conversion",
            """
            This should say that 10 km is about 6.21 miles. It prints `16.09`. Repair it.
            """,
            """
            KM_PER_MILE = 1.609344
            km = 10
            miles = km * KM_PER_MILE
            print(f"{miles:.2f}")
            """,
            """
            check_eq("prints 6.21", lambda: out.strip(), "6.21", "A mile is longer than a kilometre, so there must be fewer miles than kilometres.")
            def other():
                n2, o2 = rerun("km = 10", "km = 42.195")
                return o2.strip()
            check_eq("a marathon", other, "26.22")
            """,
            "To leave the base unit, divide.",
            """
            KM_PER_MILE = 1.609344
            km = 10
            miles = km / KM_PER_MILE
            print(f"{miles:.2f}")
            """, kind="fix"),
    ],
    read=[
        READ("r-oven", "The oven dial",
             """
             for f in [32, 212, 392]:
                 c = (f - 32) * 5 / 9
                 print(f, "F is", round(c), "C")
             """,
             "Temperatures need a shift as well as a scale, because the two zeros are in different places. Take away 32 first, then scale. 32 F is 0 C, 212 F is 100 C, 392 F is 200 C."),
    ],
    parsons=[
        PARSONS("p-pace", "Walking pace",
                "Order the lines to print how long 7 km take at 5 km per hour: `1 h 24 min`. One line is a decoy that rounds too early.",
                ["km = 7",
                 "speed = 5",
                 "minutes = round(km / speed * 60)",
                 "print(minutes // 60, \"h\", minutes % 60, \"min\")"],
                """
                check("prints 1 h 24 min", lambda: out.strip() == "1 h 24 min")
                """,
                distractors=["minutes = round(km / speed) * 60"]),
    ],
    teach=TEACH(
        "Explain to Orla why the helper's amounts were wrong although every number it used was only a tiny bit off.",
        "The helper rounded an ounce to 28 grams before multiplying. The error per ounce is small, about a third of a gram, but it is multiplied by the number of ounces, so for 100 ounces it is 35 grams. If you multiply the exact number first and round only the final amount, the error is never more than half a gram.",
        points=[
            "the rounding happened before the multiplication",
            "the small error is multiplied by the amount",
            "multiply first, round the final answer once",
        ]),
    terms=[
        TERM("base unit", "The one unit every other unit is measured in inside your table, such as the metre. Every conversion goes through it.", "`{\"m\": 1, \"km\": 1000}`", "Writing a separate formula for every pair of units.", q="What is a base unit in a conversion table, and why use one?", id="t-base"),
        TERM("round half to even", "Python's rule for a number exactly in the middle: go to the even neighbour, so long sums do not creep upward.", "`round(2.5)` is `2`", "Expecting `round(2.5)` to be 3.", q="What is `round(4.5)`, and what is the rule?", id="t-half"),
    ],
    nit_right=[
        "Correct. The bread is now a bread. I have refiled it, from Roofing to Baking.",
        "Accepted. You rounded once, at the end. I would like to shake your hand, if I had one.",
    ],
)
