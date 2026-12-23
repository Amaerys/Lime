from dsl import *

CITY = city(
    "row04",
    opener="Three neighbours, one dinner, and a brass calculator that has kept the peace on this street for forty years. Tonight it is one cent short.",
    scene="""
    The long table at number 21 is cleared, the tea is poured, and nobody is speaking. In the middle stands the Settler, a brass box that works out who owes what.

    Predict what it prints for tonight's bill, then run it:

    ```
    bill = 10.00
    each = round(bill / 3, 2)
    print(each, "each")
    print("collected:", each * 3)
    ```

    "It says we are short," says Ada. "By one cent," says Ben. "It is the principle," says Cy.

    "The box is right, and the method is wrong," says NIT. "Ten does not divide by three. Somebody pays 3.34. Decide who, write it down, and drink your tea."
    """,
    jobs=[
        JOB("story", "table", "The bill by dish",
            """
            Not everyone ate everything. Write `by_dish(dishes)` where each dish is a pair `(cents, eaters)` and `eaters` is a list of names. Every dish is shared by its eaters; leftover cents go to the first eaters in the list, one each. Return a dict from name to total cents.

            `by_dish([(1000, ["Ada", "Ben", "Cy"]), (300, ["Ben"])])` is `{"Ada": 334, "Ben": 633, "Cy": 333}`.
            """,
            "def by_dish(dishes):\n    pass\n",
            """
            f = ns.get("by_dish")
            check_eq("two dishes", lambda: f([(1000, ["Ada", "Ben", "Cy"]), (300, ["Ben"])]), {"Ada": 334, "Ben": 633, "Cy": 333}, "For each dish: base = cents // len(eaters), and one more cent for the first cents % len(eaters).")
            check_eq("nothing eaten", lambda: f([]), {})
            check("adds up to the bill", lambda: eq(sum(f([(101, ["Ada", "Ben"]), (50, ["Cy", "Ada", "Ben"])]).values()), 151), "Your parts must add up to all the dishes.")
            """,
            "`for i, name in enumerate(eaters)` gives the position too. Add with `out[name] = out.get(name, 0) + part`.",
            """
            def by_dish(dishes):
                out = {}
                for cents, eaters in dishes:
                    base = cents // len(eaters)
                    left = cents % len(eaters)
                    for i, name in enumerate(eaters):
                        part = base + (1 if i < left else 0)
                        out[name] = out.get(name, 0) + part
                return out
            """),
        JOB("repair", "endless", "Repair the settler that never stops",
            """
            The box should print `Ben pays 40` once and stop. Instead it runs until Lime stops it. Find what the loop forgets to change.
            """,
            """
            owes = {"Ben": 40, "Cy": 0}
            while max(owes.values()) > 0:
                name = max(owes, key=owes.get)
                print(name, "pays", owes[name])
            """,
            """
            check_eq("prints one line", lambda: out.strip().split("\\n"), ["Ben pays 40"], "The condition looks at owes. What inside the loop changes owes?")
            def two():
                n2, o2 = rerun('owes = {"Ben": 40, "Cy": 0}', 'owes = {"Ben": 40, "Cy": 55}')
                return o2.strip().split("\\n")
            check_eq("two people owe", two, ["Cy pays 55", "Ben pays 40"])
            """,
            "After the payment, that person owes nothing: `owes[name] = 0`.",
            """
            owes = {"Ben": 40, "Cy": 0}
            while max(owes.values()) > 0:
                name = max(owes, key=owes.get)
                print(name, "pays", owes[name])
                owes[name] = 0
            """, kind="fix"),
    ],
    read=[
        READ("r-purse", "The shared purse",
             """
             purse = {"Ada": 0, "Ben": 0}
             for who, cents in [("Ada", 600), ("Ben", 200), ("Ada", 100)]:
                 purse[who] += cents
             fair = sum(purse.values()) // len(purse)
             for who, paid in purse.items():
                 print(who, paid - fair)
             """,
             "Together they paid 900, so 450 each is fair. Ada paid 700, which is 250 above it; Ben paid 200, 250 below. The two numbers cancel out, as they must."),
    ],
    parsons=[
        PARSONS("p-round", "Everyone pays in full coins",
                "Order the lines to print what each of 4 people pays for 1010 cents if only coins of 5 are used and nobody pays too little: `255`. One line is a decoy that rounds down.",
                ["total = 1010",
                 "people = 4",
                 "coins = (total + people * 5 - 1) // (people * 5)",
                 "print(coins * 5)"],
                """
                check("prints 255", lambda: out.strip() == "255")
                """,
                distractors=["coins = total // (people * 5)"],
                hint="Adding one less than the divisor before // turns rounding down into rounding up."),
    ],
    teach=TEACH(
        "Explain to the table why 3.33 each is not a correct answer for 10.00, and how the repaired box shares it.",
        "Three times 3.33 is 9.99, so one cent is not paid by anybody. The box now counts whole cents. 1000 divided by 3 is 333 with 1 left over. Everyone pays 333, and the leftover cent goes to the first person, who pays 334. The parts add up to exactly 1000, and the box checks that itself.",
        points=[
            "3 times 3.33 is only 9.99",
            "count in whole cents: // for the part, % for the leftover",
            "the leftover cents go to the first people, one each",
            "check: the parts must add up to the total",
        ]),
    terms=[
        TERM("invariant", "A fact that must hold for every input, before and after each step. It is the cheapest test you can write.", "`sum(parts) == total`", "Testing one example and believing the rest.", q="What is an invariant? Give one for sharing a bill.", id="t-inv"),
        TERM("greedy", "A method that always takes the best step it can see right now.", "the biggest debtor pays the biggest creditor", "Expecting it to be the best possible answer for every problem. For some it is only a good one.", q="What makes a method greedy?", id="t-greedy"),
    ],
    nit_right=[
        "Correct to the last cent. Peace on the row. Ada paid the 334 and mentioned it twice.",
        "Accepted. The balances add up to zero, which is the only number all three agree on.",
    ],
)
