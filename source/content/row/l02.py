from dsl import *

LESSON = lesson(
    "row02", "row", 2, "Units and rounding traps", 35,
    """
    Convert between units with one small table instead of twenty formulas, and learn when rounding lies. You end with a converter you can extend by adding one line.
    """,
    [
        "Convert any unit to any other through one base unit",
        "Round once, at the end, and explain why",
        "Say what `round`, `//` and `int` each do to 2.5 and to -2.5",
        "Compare decimal numbers safely",
    ],
    [
        H("One table, no formulas"),
        P("""
        You could write a formula for miles to metres, another for feet to miles, and so on. With ten units that is ninety formulas. Instead, write down **how big each unit is in one base unit**, here the metre.
        """),
        CODE("""
        METRES = {"m": 1, "km": 1000, "cm": 0.01, "ft": 0.3048, "mi": 1609.344}
        value = 5
        in_metres = value * METRES["km"]
        print(in_metres)
        print(in_metres / METRES["mi"])
        """),
        P("""
        Every conversion is the same two steps: **multiply** to get to the base unit, **divide** to leave it. A new unit is one new line in the table.
        """),
        NOTE("tip", """
        Check with common sense: a mile is longer than a kilometre, so the number of miles must be smaller than the number of kilometres. If it grew, you multiplied where you should divide.
        """),
        H("Three ways to lose a fraction"),
        P("""
        `round(x)` goes to the nearest whole number. `x // 1` always goes **down**. `int(x)` cuts the fraction off, so it goes **toward zero**. For positive numbers `//` and `int` agree. For negative ones they do not.
        """),
        CODE("""
        for x in [2.7, -2.7]:
            print(x, round(x), x // 1, int(x))
        """),
        NOTE("trap", """
        `round(2.5)` is `2`, and `round(3.5)` is `4`. When a number is exactly in the middle, Python goes to the **even** neighbour. Always rounding halves up would make long sums slowly too big.
        """),
        CODE("""
        print(round(0.5), round(1.5), round(2.5), round(3.5))
        print(2.675 * 100)
        """),
        P("""
        The last line shows another trap. The float nearest to 2.675 is a hair below it, so a number that looks as if it were exactly in the middle often is not.
        """),
        H("Round once, at the end"),
        P("""
        Each rounding throws a little away. Round in the middle of a calculation and the loss is multiplied by everything that follows.
        """),
        WALK("w-late", "Rounding early against rounding late",
             '''mile = 1.609344
early = round(mile, 1) * 26
late = round(mile * 26, 1)
print(early)
print(late)
''',
             {2: "1.609344 becomes 1.6 first. That is 9 metres lost per mile, 26 times over.",
              3: "Multiply first, round the answer. Only the last digit is approximate.",
              5: "The two answers differ by more than 200 metres."},
             ask=[(3, "early", "Line 2 just ran. What is `early` now?")]),
        H("Are these two the same?"),
        P("""
        Decimal fractions are stored approximately, so `==` between two calculated floats often says `False` for numbers that look equal. Ask instead whether they are **close enough**: `abs(a - b) < 0.001`, or `math.isclose(a, b)`.
        """),
        CODE("""
        import math
        a = 0.1 * 3
        print(a, a == 0.3)
        print(abs(a - 0.3) < 0.001, math.isclose(a, 0.3))
        """),
    ],
    [
        EX("tometres", "Into the base unit",
           """
           The table is given. Write `to_metres(value, unit)` that returns how many metres that is.

           `to_metres(5, "km")` is `5000`.
           """,
           "METRES = {\"m\": 1, \"km\": 1000, \"cm\": 0.01, \"ft\": 0.3048}\n\ndef to_metres(value, unit):\n    pass\n",
           """
           f = ns.get("to_metres")
           check_eq("five kilometres", lambda: f(5, "km"), 5000, "Multiply the value by the size of its unit.")
           check_eq("already metres", lambda: f(12, "m"), 12)
           check("ten feet", lambda: abs(f(10, "ft") - 3.048) < 1e-9, "10 * 0.3048")
           """,
           "`return value * METRES[unit]`",
           """
           METRES = {"m": 1, "km": 1000, "cm": 0.01, "ft": 0.3048}

           def to_metres(value, unit):
               return value * METRES[unit]
           """),
        EX("convert", "Any unit to any other",
           """
           Write `convert(value, a, b, table)` that converts `value` from unit `a` to unit `b`. `table` says how big each unit is in the base unit. Do not round.

           `convert(3, "h", "min", {"s": 1, "min": 60, "h": 3600})` is `180.0`.
           """,
           "def convert(value, a, b, table):\n    pass\n",
           """
           f = ns.get("convert")
           T = {"s": 1, "min": 60, "h": 3600}
           check_eq("hours to minutes", lambda: f(3, "h", "min", T), 180.0, "Multiply by table[a], then divide by table[b].")
           check_eq("seconds to minutes", lambda: f(90, "s", "min", T), 1.5)
           check_eq("a table of kitchen measures", lambda: f(2, "cup", "tbsp", {"ml": 1, "tbsp": 15, "cup": 240}), 32.0, "Use the table you were given, not one of your own.")
           """,
           "`value * table[a] / table[b]`",
           """
           def convert(value, a, b, table):
               return value * table[a] / table[b]
           """),
        EX("late", "Repair the early rounding",
           """
           A walk is 26 miles. The program should print the distance in kilometres with one decimal, `41.8`, but prints `41.6`. Repair it.
           """,
           """
           miles = 26
           per_mile = round(1.609344, 1)
           print(round(miles * per_mile, 1))
           """,
           """
           check_eq("prints 41.8", lambda: out.strip(), "41.8", "Which rounding happens before the multiplication?")
           def other():
               n2, o2 = rerun("miles = 26", "miles = 100")
               return o2.strip()
           check_eq("100 miles", other, "160.9", "Round only the final answer.")
           """,
           "Keep `per_mile` exact and round only in the print.",
           """
           miles = 26
           per_mile = 1.609344
           print(round(miles * per_mile, 1))
           """, kind="fix"),
        EX("boxes", "Always enough boxes",
           """
           Eggs come in boxes of `size`. Write `boxes(eggs, size)` that returns how many boxes you must buy to have at least that many eggs. Only whole boxes are sold. Use whole-number arithmetic, not `round`.

           `boxes(13, 6)` is `3`.
           """,
           "def boxes(eggs, size):\n    pass\n",
           """
           f = ns.get("boxes")
           check_eq("13 eggs", lambda: f(13, 6), 3, "13 // 6 is 2, and one egg is left over. A leftover needs one more box.")
           check_eq("exactly two boxes", lambda: f(12, 6), 2, "No leftover: no extra box.")
           check_eq("no eggs", lambda: f(0, 6), 0)
           check_eq("a big order", lambda: f(1001, 10), 101)
           """,
           "`full = eggs // size`; if `eggs % size` is above 0, add 1.",
           """
           def boxes(eggs, size):
               full = eggs // size
               if eggs % size > 0:
                   full += 1
               return full
           """),
        EX("converter", "THE TOOL: a converter that reads a sentence",
           """
           Write `ask(text)` that answers questions like `"5 km in mi"`. It returns text with the answer rounded to 2 decimals: `"5 km = 3.11 mi"`. Lengths and weights are in separate tables (given). If a unit is unknown, or the two units are not in the same table, return `"cannot convert X to Y"` with the two units.

           - `ask("5 km in mi")` is `"5 km = 3.11 mi"`
           - `ask("2 kg in km")` is `"cannot convert kg to km"`
           """,
           "TABLES = [\n    {\"m\": 1, \"km\": 1000, \"cm\": 0.01, \"mi\": 1609.344, \"ft\": 0.3048},\n    {\"g\": 1, \"kg\": 1000, \"lb\": 453.59237, \"oz\": 28.349523125},\n]\n\ndef ask(text):\n    pass\n",
           """
           f = ns.get("ask")
           check_eq("kilometres to miles", lambda: f("5 km in mi"), "5 km = 3.11 mi", "text.split() gives four words: the number, a unit, in, a unit.")
           check_eq("a decimal number", lambda: f("2.5 kg in g"), "2.5 kg = 2500.00 g", "Use float() for the sum, but show the number as it was typed. :.2f always shows two decimals.")
           check_eq("pounds to kilos", lambda: f("150 lb in kg"), "150 lb = 68.04 kg")
           check_eq("different kinds", lambda: f("2 kg in km"), "cannot convert kg to km", "Look for one table that holds BOTH units.")
           check_eq("an unknown unit", lambda: f("7 parsec in m"), "cannot convert parsec to m")
           """,
           "`number, a, word, b = text.split()`. Loop over the tables; if `a in t and b in t`, return the answer. After the loop, return the refusal.",
           """
           TABLES = [
               {"m": 1, "km": 1000, "cm": 0.01, "mi": 1609.344, "ft": 0.3048},
               {"g": 1, "kg": 1000, "lb": 453.59237, "oz": 28.349523125},
           ]

           def ask(text):
               number, a, word, b = text.split()
               for t in TABLES:
                   if a in t and b in t:
                       result = float(number) * t[a] / t[b]
                       return f"{number} {a} = {result:.2f} {b}"
               return f"cannot convert {a} to {b}"
           """),
    ],
    [
        PRED("""
        print(round(2.5), round(3.5), round(4.5))
        """, "Exactly in the middle, Python goes to the even neighbour: 2, 4, 4.", {"3 4 5": "Python does not always round halves up. It goes to the even neighbour."}, id="p-even"),
        PRED("""
        x = -7.9
        print(int(x), x // 1, round(x))
        """, "`int` cuts toward zero: -7. `//` goes down: -8.0, and it stays a float. `round` goes to the nearest: -8.", {"-7 -7.0 -8": "// always goes down, and down from -7.9 is -8.", "-7 -8 -8": "Floor division of a float gives a float: -8.0."}, id="p-neg"),
        PRED("""
        size = {"mm": 1, "cm": 10, "m": 1000}
        print(3 * size["m"] / size["cm"])
        """, "3 metres are 3000 mm, and 3000 / 10 is 300.0. `/` always gives a float.", {"300": "/ gives a float, so the .0 is printed."}, id="p-table"),
        PRED("""
        print(0.1 + 0.2 == 0.3)
        print(round(0.1 + 0.2, 2) == 0.3)
        """, "The sum is 0.30000000000000004. After rounding to two decimals it is the same float as 0.3.", {"True\nTrue": "0.1 and 0.2 are stored approximately, and the errors add up."}, id="p-eq"),
        PRED("""
        price = 19.996
        print(f"{price:.2f}", round(price, 2), int(price))
        """, "Both `:.2f` and `round` go to 20, but the f-string always shows two decimals: `20.00`. `int` cuts: 19.", {"20.0 20.0 19": ":.2f always shows two decimals, zeros included."}, id="p-show"),
    ],
    [
        CARD("How do you convert between many units without many formulas?", "One table with the size of each unit in a base unit. Multiply by the first, divide by the second.", "c-table"),
        CARD("`round(2.5)` and `round(3.5)`?", "2 and 4. Exactly in the middle, Python goes to the even neighbour.", "c-even"),
        CARD("`int(-2.7)` and `-2.7 // 1`?", "-2 (cuts toward zero) and -3.0 (goes down).", "c-int"),
        CARD("When in a calculation do you round?", "Once, at the end. An early rounding error is multiplied by everything after it.", "c-late"),
        CARD("How do you compare two calculated floats?", "`abs(a - b) < 0.001` or `math.isclose(a, b)`, not `==`.", "c-close"),
        CARD("How many boxes of `size` hold `n` items, whole boxes only?", "`n // size`, plus 1 if `n % size` is not 0.", "c-ceil"),
    ],
    cheat=[
        ("value * table[a] / table[b]", "unit a → base → unit b"),
        ("round(x, 2)", "nearest, 2 decimals (a number)"),
        ("f\"{x:.2f}\"", "always show 2 decimals (text)"),
        ("int(x)", "cut the fraction, toward zero"),
        ("x // 1", "down to a whole number"),
        ("math.isclose(a, b)", "equal enough"),
        ("n // size + (1 if n % size else 0)", "whole boxes needed"),
    ],
)
