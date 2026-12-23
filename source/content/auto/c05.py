from dsl import *

CITY = city(
    "au05",
    opener="Mrs Pell's ledger is back. In the Workshop it was a Python list. Now it is a month of real sales, typed by real people, in a CSV. Expect spaces.",
    scene=r"""
    A crate arrives at the counting-house window, stamped PELL, MARKET ROW. Inside is a month of sales as a CSV file and a note: *Your machine says I sold 'BREAD' and 'bread' as two things and nobody bought milk. Please explain.*

    You met this ledger in the Workshop as a list you typed yourself. Now the data comes from a spreadsheet, and the counting-house reader splits it by hand.

    NIT reads the reader's program. Predict what it prints, then run it:

    ```
    lines = ["item,qty", "bread,12", "  Milk ,4", "BREAD,9"]
    counts = {}
    for line in lines[1:]:
        item, qty = line.split(",")
        counts[item] = counts.get(item, 0) + int(qty)
    print(counts)
    ```

    NIT: "Three items for two foods. `'  Milk '` keeps its spaces and `'BREAD'` its capitals, so the dict sees three different keys. Clean before you count: strip, lower, convert. And let the `csv` module do the splitting, because one day a customer will be called `Saleh, Omar`." """,
    jobs=[
        JOB("story", "daily", "Takings per day",
            """
            Mrs Pell wants to see which days were busy. Using the practice sales folder, write `daily(path)` that returns a dict of date → takings for that day (`qty * price` added up, rounded to 2 decimals), using `csv.DictReader` and the `clean_row` given in the code, skipping rows that cannot be cleaned.

            For `pell/november.csv` it returns `{"2026-11-01": 26.4, "2026-11-02": 2.4, "2026-11-03": 13.5, "2026-11-04": 15.3, "2026-11-05": 15.0}`.
            """,
            '''def clean_row(row):
    try:
        qty = int(row["qty"].strip())
        price = float(row["price"].strip())
    except (ValueError, AttributeError):
        return None
    return {"date": row["date"].strip(), "item": row["item"].strip().lower(), "qty": qty, "price": price}

import csv

def daily(path):
    pass
''',
            """
            f = ns.get("daily")
            check_eq("November by day", lambda: f("pell/november.csv"), {"2026-11-01": 26.4, "2026-11-02": 2.4, "2026-11-03": 13.5, "2026-11-04": 15.3, "2026-11-05": 15.0}, "The same pattern as totals, keyed by c['date'] instead of c['item'].")
            """,
            "Key the running totals by c['date'], then round each in a dict comprehension.",
            '''def clean_row(row):
    try:
        qty = int(row["qty"].strip())
        price = float(row["price"].strip())
    except (ValueError, AttributeError):
        return None
    return {"date": row["date"].strip(), "item": row["item"].strip().lower(), "qty": qty, "price": price}

import csv

def daily(path):
    days = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            c = clean_row(row)
            if c is None:
                continue
            days[c["date"]] = days.get(c["date"], 0) + c["qty"] * c["price"]
    return {d: round(v, 2) for d, v in days.items()}
''', files="sales"),
        JOB("repair", "twice", "Repair the stock count",
            """
            This should print `9 ['bread', 'cheese', 'eggs', 'milk']`: the number of sales lines and the items sold. It prints `9 []`. Repair it.
            """,
            """
            import csv

            with open("pell/november.csv", newline="") as f:
                reader = csv.DictReader(f)
                count = len(list(reader))
                items = {r["item"].strip().lower() for r in reader}
            print(count, sorted(items))
            """,
            """
            check_eq("prints the count and the items", lambda: out.strip(), "9 ['bread', 'cheese', 'eggs', 'milk']", "A reader is used up after one pass, like a file. Make a list of the rows once and use the list twice.")
            """,
            "rows = list(csv.DictReader(f)), then len(rows) and a set comprehension over rows.",
            """
            import csv

            with open("pell/november.csv", newline="") as f:
                rows = list(csv.DictReader(f))
            count = len(rows)
            items = {r["item"].strip().lower() for r in rows}
            print(count, sorted(items))
            """, kind="fix", files="sales"),
    ],
    read=[
        READ("r1", "The market crier's JSON",
             """
             import json
             data = json.loads('{"stall": "Pell", "days": [{"d": 1, "sold": {"bread": 12}}, {"d": 2, "sold": {}}], "open": true}')
             print(len(data["days"]), data["days"][0]["sold"].get("bread", 0), data["open"])
             print(sum(day["sold"].get("bread", 0) for day in data["days"]))
             """,
             "JSON objects become dicts and arrays become lists, so you index them in turn: `data['days'][0]['sold']`. `.get('bread', 0)` covers the day with nothing sold, and JSON `true` arrives as Python `True`."),
    ],
    parsons=[
        PARSONS("p1", "Write the top sellers",
                "Order the lines to write a two-row CSV with a header and print its lines: `['item,revenue', 'bread,46.5', 'milk,18.9']`. Indentation is set. One decoy writes all the rows as a single row.",
                ["import csv",
                 "from pathlib import Path",
                 "rows = [[\"bread\", 46.5], [\"milk\", 18.9]]",
                 "with open(\"pell/top.csv\", \"w\", newline=\"\") as f:",
                 "    w = csv.writer(f)",
                 "    w.writerow([\"item\", \"revenue\"])",
                 "    w.writerows(rows)",
                 "print(Path(\"pell/top.csv\").read_text().splitlines())"],
                """
                check("prints the CSV lines", lambda: out.strip() == "['item,revenue', 'bread,46.5', 'milk,18.9']")
                """,
                distractors=["    w.writerow(rows)"], files="sales"),
    ],
    teach=TEACH(
        "Explain how you would total a CSV of sales typed by people, and why each step is there.",
        "Open the file with newline='' and read it with csv.DictReader, so quoted commas are handled and each row is a dict keyed by column name. Every value is a string, and people type spaces, capitals, blanks and words, so a cleaning function strips and lower-cases the names and converts the numbers inside try/except ValueError, returning None for a row it cannot trust. The loop skips those rows but counts them, so nothing disappears silently. The totals are added per item with dict.get(item, 0), and rounded only when shown, because floats collect small errors.",
        points=[
            "csv.DictReader handles quotes and gives dicts by column name",
            "every CSV value is a string and must be converted",
            "clean names: strip and lower so BREAD and bread are one item",
            "convert numbers inside try/except ValueError and skip bad rows",
            "count the skipped rows instead of hiding them",
            "add per key with dict.get and round only for display",
        ]),
    terms=[
        TERM("CSV", "Comma-separated values: a table as plain text, one record per line, often with a header line. Quoted values may contain commas.", "`\"Saleh, Omar\",2`", "Splitting at commas yourself, which breaks on quoted values.", q="Why can't you always split a CSV line at commas?", id="t0"),
        TERM("JSON", "JavaScript Object Notation: nested data as text, with objects, arrays, strings, numbers, true, false and null.", "`{\"bread\": 1.5, \"open\": true}`", "Expecting non-string keys to survive: JSON keys are always strings.", q="What happens to a dict's integer keys when saved as JSON?", id="t1"),
        TERM("DictReader", "A csv reader that uses the header line to give each row as a dict.", "`for row in csv.DictReader(f): row[\"qty\"]`", "Reading it twice: like a file, it is used up after one pass.", id="t2"),
        TERM("serialise", "Turn data in memory into text or bytes that can be saved or sent; reading it back is deserialising (parsing).", "`json.dumps(report)`", "", card=False, id="t3"),
        TERM("data cleaning", "Fixing or rejecting what people typed before you trust it: spaces, case, blanks, words for numbers, duplicates.", "`row[\"item\"].strip().lower()`", "Silently dropping bad rows instead of counting them.", card=False, id="t4"),
    ],
    nit_right=[
        "Correct. One milk, one bread, one honest month. Mrs Pell may stop writing to us.",
        "Accepted. You read the file once and kept the rows. Readers, like belts, only go one way.",
        "Right. Strings in, numbers out, and the bad rows counted rather than lost.",
    ],
)
