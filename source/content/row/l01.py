from dsl import *

MIN = '''def minutes(clock):
    h, m = clock.split(":")
    return int(h) * 60 + int(m)
'''
LEN = MIN + '''
def length(shift):
    start, end = shift.split("-")
    gap = minutes(end) - minutes(start)
    if gap <= 0:
        gap += 24 * 60
    return gap
'''

LESSON = lesson(
    "row01", "row", 1, "Shift hours and pay", 35,
    """
    Turn a list of shifts like `20:00-08:00` into hours and pay you can trust. You end with a timesheet tool that takes your own list.
    """,
    [
        "Turn a clock time into minutes, and minutes back into hours",
        "Get the length of a shift right when it crosses midnight",
        "Keep money in whole cents, so the sums never drift",
        "Build one tool from three small functions",
    ],
    [
        H("One number per clock time"),
        P("""
        `"20:30"` is text. You cannot subtract text. The trick for every timetable is to turn each time into **one whole number: the minutes since midnight**. `20:30` is `20 * 60 + 30`, which is `1230`.
        """),
        CODE("""
        clock = "20:30"
        h, m = clock.split(":")
        print(h, m)
        print(int(h) * 60 + int(m))
        """),
        P("""
        `split(":")` cuts the text at the colon and gives a list of two pieces. `h, m =` puts one piece in each name. They are still text, so `int(...)` turns them into numbers.

        Going back is the pair you know from the fare box: `//` for the whole hours, `%` for the minutes left over.
        """),
        CODE("""
        total = 1230
        print(total // 60, "h", total % 60, "min")
        """),
        H("The night shift problem"),
        P("""
        From `08:00` to `20:00` is `1200 - 480`, so 720 minutes. From `20:00` to `08:00` is `480 - 1200`, so **minus** 720. Nobody works minus twelve hours. The end is on the next day, so add one day of minutes: `24 * 60`.
        """),
        WALK("w-night", "One night shift, step by step",
             '''start = 20 * 60
end = 8 * 60
gap = end - start
if gap <= 0:
    gap += 24 * 60
print(gap // 60, "hours")
''',
             {3: "480 minus 1200. Python does not know these are clock times, so it gives a negative number.",
              4: "A gap of zero or less can only mean one thing: the end is tomorrow.",
              5: "One day is 1440 minutes. Adding it moves the end to tomorrow.",
              6: "720 // 60 is 12."},
             ask=[(4, "gap", "Line 3 just ran. What is `gap` now?")]),
        NOTE("trap", """
        `if gap < 0` looks right and misses one case: a 24-hour duty from `08:00` to `08:00` has a gap of exactly 0. Use `<= 0`.
        """),
        H("Money: count the cents"),
        P("""
        Prices like `0.10` cannot be stored exactly as a float, so long sums drift by a tiny amount. Keep money as **whole cents** in an `int`, and divide by 100 only when you show it.
        """),
        CODE("""
        print(0.10 + 0.20)
        cents = 10 + 20
        print(cents / 100)
        print(f"{cents / 100:.2f}")
        """),
        NOTE("model", """
        A tool is a row of small functions: text → minutes, shift → length, list → total. Each one can be tested alone. When the total is wrong, you test the small ones and find the guilty one in a minute.
        """),
        WORKED("k-pay", "Pay for one long shift",
               "A shift lasts 750 minutes at 30.00 per hour. The first 8 hours are paid normally, the rest at one and a half times. What is the pay?",
               [("Work in minutes and cents. 30.00 per hour is 3000 cents for 60 minutes.",
                 "worked = 750\nrate = 3000\nnormal = 8 * 60"),
                ("Split the minutes: `min` gives the normal part, the rest is extra.",
                 "worked = 750\nrate = 3000\nnormal = 8 * 60\nplain = min(worked, normal)\nextra = worked - plain\nprint(plain, extra)"),
                ("Multiply first, divide last. Extra minutes count 3 / 2, so multiply by 3 and divide by 2 as well.",
                 "worked = 750\nrate = 3000\nnormal = 8 * 60\nplain = min(worked, normal)\nextra = worked - plain\npay = plain * rate // 60 + extra * rate * 3 // 120\nprint(plain, extra)\nprint(f\"{pay / 100:.2f}\")")]),
    ],
    [
        EX("minutes", "A clock time as minutes",
           """
           Write `minutes(clock)` that takes a time like `"08:30"` and returns the minutes since midnight as a whole number.

           `minutes("08:30")` is `510`.
           """,
           "def minutes(clock):\n    pass\n",
           """
           f = ns.get("minutes")
           check_eq("half past eight", lambda: f("08:30"), 510, "Hours times 60, plus the minutes.")
           check_eq("midnight", lambda: f("00:00"), 0)
           check_eq("one minute to midnight", lambda: f("23:59"), 1439, "split gives text: turn both pieces into int.")
           """,
           "`h, m = clock.split(\":\")`, then return `int(h) * 60 + int(m)`.",
           MIN),
        EX("length", "How long is the shift?",
           """
           `minutes` is given. Write `length(shift)` that takes a shift like `"08:00-20:00"` and returns its length in minutes. An end at or before the start is on the next day.

           `length("20:00-08:00")` is `720`.
           """,
           MIN + "\ndef length(shift):\n    pass\n",
           """
           f = ns.get("length")
           check_eq("a day shift", lambda: f("08:00-20:00"), 720, "Split at the dash, turn both ends into minutes, subtract.")
           check_eq("a night shift", lambda: f("20:00-08:00"), 720, "A negative gap means the end is tomorrow: add 24 * 60.")
           check_eq("a short evening", lambda: f("18:15-22:00"), 225)
           check_eq("a full day", lambda: f("08:00-08:00"), 1440, "A gap of exactly 0 is a whole day here: use <= 0.")
           """,
           "`start, end = shift.split(\"-\")`, then `gap = minutes(end) - minutes(start)`, and add a day when `gap <= 0`.",
           LEN),
        EX("show", "Minutes for people",
           """
           Write `show(total)` that turns minutes into text like `"12 h 05 min"`. The minutes always have two digits.

           `show(725)` is `"12 h 05 min"`.
           """,
           "def show(total):\n    pass\n",
           """
           f = ns.get("show")
           check_eq("twelve hours five", lambda: f(725), "12 h 05 min", "In an f-string, `{m:02d}` prints a whole number with two digits.")
           check_eq("a round number of hours", lambda: f(480), "8 h 00 min")
           check_eq("more than a day", lambda: f(3000), "50 h 00 min", "Do not use % 24: fifty hours of work are fifty hours.")
           """,
           "Hours are `total // 60`, minutes are `total % 60`. `:02d` adds the zero.",
           """
           def show(total):
               return f"{total // 60} h {total % 60:02d} min"
           """),
        EX("drift", "Repair the pay slip",
           """
           Three jobs pay 0.10, 0.20 and 0.30. The slip should print `0.60` and then `True`, but the sum has drifted. Repair it by keeping the amounts in whole cents.
           """,
           """
           pays = [0.10, 0.20, 0.30]
           total = sum(pays)
           print(total)
           print(total == 0.60)
           """,
           """
           check_eq("prints 0.60 and True", lambda: out.strip().split("\\n"), ["0.60", "True"], "Store 10, 20 and 30. Show total / 100 with :.2f, and compare total with 60.")
           """,
           "`pays = [10, 20, 30]`, then `print(f\"{total / 100:.2f}\")` and `print(total == 60)`.",
           """
           pays = [10, 20, 30]
           total = sum(pays)
           print(f"{total / 100:.2f}")
           print(total == 60)
           """, kind="fix"),
        EX("timesheet", "THE TOOL: a timesheet",
           """
           `minutes` and `length` are given. Write `timesheet(shifts, rate, normal)`:

           - `shifts` is a list like `["08:00-20:00", "20:00-08:00"]`
           - `rate` is the pay for one hour, in cents
           - `normal` is the number of **hours** per shift paid at the normal rate; minutes beyond that are paid one and a half times

           Return a pair: the total minutes, and the total pay in whole cents. For each shift, work out the pay as `plain * rate // 60 + extra * rate * 3 // 120`.

           `timesheet(["08:00-20:00"], 3000, 8)` is `(720, 42000)`: 8 hours at 30.00 and 4 hours at 45.00.
           """,
           LEN + "\ndef timesheet(shifts, rate, normal):\n    pass\n",
           """
           f = ns.get("timesheet")
           check_eq("one long day", lambda: f(["08:00-20:00"], 3000, 8), (720, 42000), "plain = min(worked, normal * 60), extra = worked - plain.")
           check_eq("a short shift has no extra", lambda: f(["09:00-13:30"], 3000, 8), (270, 13500), "min keeps plain at 270, so extra is 0.")
           check_eq("a day, a night and a short one", lambda: f(["08:00-20:00", "20:00-08:00", "09:00-13:30"], 3000, 8), (1710, 97500), "Add each shift to two running totals.")
           check_eq("no shifts", lambda: f([], 3000, 8), (0, 0))
           """,
           "Start two totals at 0. For each shift: `worked = length(s)`, `plain = min(worked, normal * 60)`, `extra = worked - plain`; add to both totals. Return them as a pair.",
           LEN + '''
def timesheet(shifts, rate, normal):
    total = 0
    pay = 0
    for s in shifts:
        worked = length(s)
        plain = min(worked, normal * 60)
        extra = worked - plain
        total += worked
        pay += plain * rate // 60 + extra * rate * 3 // 120
    return (total, pay)
'''),
    ],
    [
        PRED("""
        h, m = "07:45".split(":")
        print(h + m)
        print(int(h) + int(m))
        """, "The pieces are text, so `+` glues them: `0745`. After `int` they are numbers, and 7 + 45 is 52.",
             {"52\n52": "On the first line h and m are still text, so + joins them.", "745\n52": "Text keeps its leading zero: \"07\" + \"45\"."}, id="p-glue"),
        PRED("""
        gap = 6 * 60 - 22 * 60
        print(gap)
        if gap <= 0:
            gap += 24 * 60
        print(gap // 60)
        """, "360 - 1320 is -960. That is not above 0, so a day is added: 480 minutes, 8 hours.", {"960\n8": "360 - 1320 is negative."}, id="p-gap"),
        PRED("""
        total = 0
        for part in [90, 45, 30]:
            total += part
        print(total // 60, total % 60)
        """, "The loop adds up 165 minutes: 2 whole hours (120) and 45 left.", {"2.75 45": "// drops the fraction and gives a whole number."}, id="p-sum"),
        PRED("""
        cents = 1999
        print(cents // 100, cents % 100)
        print(f"{cents / 100:.1f}")
        """, "19 whole and 99 left. With one decimal, 19.99 is rounded up to 20.0.", {"19 99\n19.9": ":.1f rounds, it does not cut."}, id="p-cents"),
        PRED("""
        def pay(minutes, rate=3000):
            return minutes * rate // 60

        print(pay(90))
        print(pay(90, 2000))
        """, "90 minutes is one and a half hours: 4500 cents at 3000, and 3000 cents at 2000. The second call replaces the default rate.", id="p-default"),
    ],
    [
        CARD("How do you turn `\"20:30\"` into one number you can subtract?", "Minutes since midnight: split at `:`, then `int(h) * 60 + int(m)`.", "c-min"),
        CARD("A shift's end minus its start is negative or zero. What does it mean and what do you do?", "The end is on the next day. Add `24 * 60` minutes.", "c-night"),
        CARD("Why `gap <= 0` and not `gap < 0`?", "A 24-hour duty, 08:00 to 08:00, has a gap of exactly 0.", "c-zero"),
        CARD("How do you store money in a program?", "As whole cents in an int. Divide by 100 only when you show it.", "c-cents"),
        CARD("What does `f\"{5:02d}\"` print?", "`05`: a whole number, two digits wide, filled with zeros.", "c-02d"),
        CARD("How do you split hours into a normal part and an extra part without an `if`?", "`plain = min(worked, normal)`, `extra = worked - plain`.", "c-minmax"),
    ],
    cheat=[
        ("h, m = clock.split(\":\")", "cut a time in two pieces (still text)"),
        ("int(h) * 60 + int(m)", "minutes since midnight"),
        ("if gap <= 0: gap += 24 * 60", "the end is tomorrow"),
        ("total // 60, total % 60", "whole hours, minutes left"),
        ("f\"{m:02d}\"", "two digits"),
        ("f\"{cents / 100:.2f}\"", "show cents as money"),
        ("min(worked, normal)", "the part up to a limit"),
    ],
)
