from dsl import *

SHARES = '''def shares(total, people):
    base = total // people
    left = total % people
    return [base + 1 if i < left else base for i in range(people)]
'''

LESSON = lesson(
    "row04", "row", 4, "Splitting the bill", 35,
    """
    Share a bill so that the parts add up to the last cent, and work out who owes whom with as few payments as possible.
    """,
    [
        "Share an amount so the parts add up exactly",
        "Keep a balance per person in a dict",
        "Check your own answer with an invariant: the sum must be zero",
        "Settle a group with a simple greedy loop",
    ],
    [
        H("The cent nobody pays"),
        P("""
        10.00 for three people is 3.33 each, and that is 9.99. One cent is missing. With whole cents the leftover is easy to see, because `%` hands it to you.
        """),
        CODE("""
        total = 1000
        people = 3
        print(total // people, "each")
        print(total % people, "left over")
        """),
        P("""
        Give the leftover cents out one by one: the first person pays one cent more, then the second, until they are gone. The leftover is always smaller than the number of people, so one cent each is enough.
        """),
        CODE(SHARES + "\nparts = shares(1000, 3)\nprint(parts, sum(parts))\n"),
        NOTE("model", """
        An **invariant** is something that must stay true whatever the input. Here: *the parts add up to the total*. Write it as a check in your own program and it will catch mistakes you did not think of.
        """),
        H("Who paid, who owes"),
        P("""
        Keep one number per person. Paying for the group moves you **up**, eating moves you **down**. At the end, above zero means the group owes you, below zero means you owe the group.
        """),
        WALK("w-balance", "Two dinners, three friends",
             '''names = ["Ada", "Ben", "Cy"]
balance = {n: 0 for n in names}
for payer, cents in [("Ada", 900), ("Ben", 300)]:
    balance[payer] += cents
    for n in names:
        balance[n] -= cents // 3
print(balance)
print(sum(balance.values()))
''',
             {2: "Everyone starts at 0.",
              4: "The payer goes up by the whole bill.",
              6: "Everyone who ate goes down by a share, the payer too.",
              8: "The invariant: money only moved between friends, so the balances add up to 0."}),
        H("Settle with few payments"),
        P("""
        Take the person who owes the most and the person who is owed the most. Let the first pay the second as much as fits. At least one of them is now at zero and leaves the table. Repeat until nobody is left.

        Taking the biggest every time is called a **greedy** method. For three people it needs at most two payments, for ten people at most nine.
        """),
        CODE('''balance = {"Ada": 500, "Ben": -100, "Cy": -400}
debtor = min(balance, key=balance.get)
creditor = max(balance, key=balance.get)
pay = min(-balance[debtor], balance[creditor])
print(debtor, "pays", creditor, pay)
'''),
        NOTE("tip", """
        `min(balance, key=balance.get)` goes over the **names** but compares their **values**. It gives you the name with the smallest balance.
        """),
    ],
    [
        EX("shares", "Parts that add up",
           """
           Write `shares(total, people)` that splits `total` cents into a list of `people` whole amounts. They must add up to `total`, and the first ones pay the leftover cents, one each.

           `shares(1000, 3)` is `[334, 333, 333]`.
           """,
           "def shares(total, people):\n    pass\n",
           """
           f = ns.get("shares")
           check_eq("ten for three", lambda: f(1000, 3), [334, 333, 333], "total // people for everyone, and one more for the first total % people of them.")
           check_eq("no leftover", lambda: f(1200, 4), [300, 300, 300, 300])
           check_eq("two cents for five", lambda: f(2, 5), [1, 1, 0, 0, 0])
           check("always adds up", lambda: all([eq(sum(f(t, p)), t) for t in (1, 99, 1001, 7777) for p in (1, 2, 3, 7)]), "Add up your parts: sum(parts) must be the total.")
           """,
           "`base = total // people`, `left = total % people`. Person number `i` pays `base + 1` when `i < left`.",
           SHARES),
        EX("tip", "The tip, in whole cents",
           """
           Write `with_tip(cents, percent)` that returns the bill plus a tip of `percent` percent. The tip is rounded **up** to a whole cent. Use only whole-number arithmetic: the answer must be an `int`.

           `with_tip(1999, 10)` is `2199`: the tip is 199.9, so 200.
           """,
           "def with_tip(cents, percent):\n    pass\n",
           """
           f = ns.get("with_tip")
           check_eq("ten percent of 19.99", lambda: f(1999, 10), 2199, "Rounding up: (cents * percent + 99) // 100.")
           check_eq("an exact tip is not rounded", lambda: f(2000, 10), 2200, "+ 99 changes nothing when it divides evenly; + 100 would.")
           check_eq("no tip", lambda: f(1234, 0), 1234)
           """,
           "`tip = (cents * percent + 99) // 100`",
           """
           def with_tip(cents, percent):
               tip = (cents * percent + 99) // 100
               return cents + tip
           """),
        EX("balances", "Who is up, who is down",
           """
           `shares` is given. Write `balances(names, bills)`. `bills` is a list of pairs `(payer, cents)`, and every bill is shared by everyone in `names`. Return a dict from name to balance: what they paid minus what they ate. Use `shares(cents, len(names))` and give its parts out in the order of `names`.

           `balances(["Ada", "Ben"], [("Ada", 1000)])` is `{"Ada": 500, "Ben": -500}`.
           """,
           SHARES + "\ndef balances(names, bills):\n    pass\n",
           """
           f = ns.get("balances")
           check_eq("one bill for two", lambda: f(["Ada", "Ben"], [("Ada", 1000)]), {"Ada": 500, "Ben": -500}, "The payer goes up by the whole bill, then everyone goes down by a part.")
           check_eq("a leftover cent", lambda: f(["Ada", "Ben", "Cy"], [("Cy", 100)]), {"Ada": -34, "Ben": -33, "Cy": 67}, "zip(names, shares(...)) pairs each name with a part.")
           check("the balances add up to zero", lambda: eq(sum(f(["A", "B", "C"], [("A", 1001), ("B", 77), ("A", 5)]).values()), 0), "Money only moves between them, so the sum must be 0.")
           """,
           "Start with `{n: 0 for n in names}`. For each bill: add the cents to the payer, then `for n, part in zip(names, shares(cents, len(names)))` take away the part.",
           SHARES + '''
def balances(names, bills):
    out = {n: 0 for n in names}
    for payer, cents in bills:
        out[payer] += cents
        for n, part in zip(names, shares(cents, len(names))):
            out[n] -= part
    return out
'''),
        EX("lostcent", "Repair the lost cent",
           """
           Three friends share 100 cents. The program should print `100`, the sum of what they pay, but prints `99`. Repair the way the parts are made, so it also works for other amounts.
           """,
           """
           total = 100
           parts = [total // 3, total // 3, total // 3]
           print(sum(parts))
           """,
           """
           check_eq("prints 100", lambda: out.strip(), "100", "The last person can pay whatever is still missing.")
           def other():
               n2, o2 = rerun("total = 100", "total = 200")
               return (o2.strip(), max(n2["parts"]) - min(n2["parts"]) <= 2, len(n2["parts"]))
           check_eq("200 cents, three fair parts", other, ("200", True, 3), "Do not type the numbers: calculate the last part from the total.")
           """,
           "`total - 2 * (total // 3)` is what is left for the last one.",
           """
           total = 100
           parts = [total // 3, total // 3, total - 2 * (total // 3)]
           print(sum(parts))
           """, kind="fix"),
        EX("settle", "THE TOOL: who pays whom",
           """
           Write `settle(balance)` that takes a dict of balances in cents (they add up to 0) and returns a list of payments `(from, to, cents)`.

           Each time: the person with the **lowest** balance pays the person with the **highest**, as much as fits without either of them crossing zero. Stop when everyone is at 0. The dict you are given must not change.

           `settle({"Ada": 500, "Ben": -100, "Cy": -400})` is `[("Cy", "Ada", 400), ("Ben", "Ada", 100)]`.
           """,
           "def settle(balance):\n    pass\n",
           """
           f = ns.get("settle")
           check_eq("two pay one", lambda: f({"Ada": 500, "Ben": -100, "Cy": -400}), [("Cy", "Ada", 400), ("Ben", "Ada", 100)], "min(b, key=b.get) and max(b, key=b.get) give the two names.")
           check_eq("one pays two", lambda: f({"Ada": 300, "Ben": 200, "Cy": -500}), [("Cy", "Ada", 300), ("Cy", "Ben", 200)], "The payment is the smaller of the two amounts.")
           check_eq("already even", lambda: f({"Ada": 0, "Ben": 0}), [], "Check before the first payment: while the highest balance is above 0.")
           def same():
               b = {"Ada": 5, "Ben": -5}
               f(b)
               return b
           check_eq("your dict is not changed", same, {"Ada": 5, "Ben": -5}, "Work on a copy: b = dict(balance).")
           """,
           "`b = dict(balance)`; `while max(b.values()) > 0:` find both names, `pay = min(-b[low], b[high])`, change both, append the payment.",
           """
           def settle(balance):
               b = dict(balance)
               payments = []
               while max(b.values()) > 0:
                   low = min(b, key=b.get)
                   high = max(b, key=b.get)
                   pay = min(-b[low], b[high])
                   b[low] += pay
                   b[high] -= pay
                   payments.append((low, high, pay))
               return payments
           """),
    ],
    [
        PRED("""
        total, people = 1000, 7
        print(total // people, total % people)
        print(total // people * people)
        """, "142 each, 6 left over. 142 * 7 is 994: exactly the 6 leftover cents are missing.", {"142 6\n1000": "// has already thrown the 6 away. Multiplying does not bring them back."}, id="p-left"),
        PRED("""
        b = {"Ada": 20, "Ben": -50, "Cy": 30}
        print(min(b), min(b, key=b.get), min(b.values()))
        """, "`min(b)` compares the names, so Ada comes first in the alphabet. With `key=b.get` it compares the values and still gives a name: Ben. `min(b.values())` is the value itself.", {"Ben Ben -50": "Without a key, min compares the keys themselves."}, id="p-minkey"),
        PRED("""
        parts = [3 if i < 2 else 2 for i in range(4)]
        print(parts, sum(parts))
        """, "Positions 0 and 1 get 3, the others 2: together 10.", id="p-parts"),
        PRED("""
        def spend(b):
            b["Ada"] -= 5

        purse = {"Ada": 20}
        spend(purse)
        spend(dict(purse))
        print(purse)
        """, "The first call changes the real dict: 15. The second gets a copy, so its change is lost.", {"{'Ada': 10}": "dict(purse) is a copy: that change never reaches purse."}, id="p-copy"),
        PRED("""
        for name, part in zip(["Ada", "Ben", "Cy"], [34, 33, 33]):
            print(name[0], part, end="; ")
        """, "`zip` walks both lists side by side. `end=\"; \"` keeps everything on one line.", {"A 34;B 33;C 33;": "end is a semicolon and a space, and it comes after every print."}, id="p-zip"),
    ],
    [
        CARD("How do you split 1000 cents among 3 so nothing is lost?", "`base = 1000 // 3`, `left = 1000 % 3`; the first `left` people pay one cent more.", "c-shares"),
        CARD("What is an invariant?", "Something that must stay true whatever the input, such as: the parts add up to the total.", "c-inv"),
        CARD("`min(b, key=b.get)` for a dict `b`?", "The key whose value is smallest (not the value).", "c-minkey"),
        CARD("Round a division **up** with whole numbers only?", "`(a + b - 1) // b`; for percent: `(cents * p + 99) // 100`.", "c-up"),
        CARD("What is a greedy method?", "Take the best-looking step now, again and again, without looking back. Here: the biggest debtor pays the biggest creditor.", "c-greedy"),
        CARD("How do you walk two lists side by side?", "`for a, b in zip(xs, ys):`", "c-zip"),
    ],
    cheat=[
        ("total // n, total % n", "each part, and the leftover"),
        ("(a + b - 1) // b", "divide and round up"),
        ("{n: 0 for n in names}", "a counter per name"),
        ("for a, b in zip(xs, ys):", "two lists side by side"),
        ("min(d, key=d.get)", "the key with the smallest value"),
        ("dict(d)", "a copy you may change"),
        ("sum(d.values()) == 0", "the invariant of a shared purse"),
    ],
)
