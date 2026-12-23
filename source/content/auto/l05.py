from dsl import *

CLEAN = '''def clean_row(row):
    """A row from DictReader -> a clean dict, or None if qty or price is not a number."""
    try:
        qty = int(row["qty"].strip())
        price = float(row["price"].strip())
    except (ValueError, AttributeError):
        return None
    return {"date": row["date"].strip(), "item": row["item"].strip().lower(), "qty": qty, "price": price}
'''

LESSON = lesson(
    "au05", "auto", 5, "CSV and JSON", 50,
    """
    Most data you will automate arrives as a table or as JSON. Read both safely, clean what people typed, and write results other programs can read.
    """,
    [
        "Explain why splitting at commas breaks on quoted values",
        "Read a CSV file with csv.reader and csv.DictReader",
        "Clean typed values and skip bad rows without crashing",
        "Write a CSV file with csv.writer",
        "Read and write JSON with the json module, and know its types",
    ],
    [
        H("Two formats that run the world"),
        P("""
        A **CSV** (comma-separated values) file is a table as plain text: one record per line, fields separated by commas, usually a header line first. Every spreadsheet can save one. **JSON** (JavaScript Object Notation) is nested data as plain text: objects in `{}`, lists in `[]`, strings, numbers, `true`, `false` and `null`. Most web services and many apps (Citrus and Yuzu included) save their data as JSON.
        """),
        H("Why not split at commas?"),
        P("""
        Lesson 4 split simple lines at commas. Real CSV allows a comma inside a value if the value is in double quotes: `"Saleh, Omar",2`. Splitting that at commas gives three pieces instead of two. The `csv` module knows the rules (quotes, doubled quotes inside quotes, line breaks inside quotes), so use it for any CSV you did not write yourself.
        """),
        CODE("""
        import csv

        lines = ['name,days', '"Saleh, Omar",2']
        print(lines[1].split(","))
        for row in csv.reader(lines):
            print(row)
        """),
        NOTE("model", """
        `csv.reader` takes anything that gives lines: an open file, or a list of strings. Each row comes out as a **list of strings**. Every value is a string, even `2`, until you convert it.
        """),
        H("DictReader: rows by column name"),
        P("""
        `csv.DictReader` reads the header line for you and gives each row as a dict keyed by column name. Code that says `row["qty"]` keeps working when someone adds a column, where `row[2]` quietly picks the wrong one. Open the file with `newline=""`, as the `csv` documentation asks, so line endings inside quoted values survive.
        """),
        CODE("""
        import csv

        with open("pell/november.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        print(len(rows), "rows")
        print(rows[1])
        print([r["qty"] for r in rows])
        """, files="sales"),
        NOTE("trap", """
        Look at what people typed: `  Milk ` with spaces, `BREAD` in capitals, an empty quantity, `two` written as a word. A program that trusts the table will crash on `int("two")`, or count `BREAD` and `bread` as two items. DictReader skips completely blank lines, but nothing else is cleaned for you.
        """),
        H("Clean each row, skip the bad ones"),
        P("""
        Put the cleaning in one function: strip spaces, lower-case names, convert numbers, and return `None` for a row that cannot be trusted. The loop then counts the rows it skipped, so nothing disappears silently.
        """),
        CODE(CLEAN + '''
import csv

good, bad = [], 0
with open("pell/november.csv", newline="") as f:
    for row in csv.DictReader(f):
        c = clean_row(row)
        if c is None:
            bad += 1
        else:
            good.append(c)
print(len(good), "good,", bad, "skipped")
print(good[1])
''', files="sales"),
        WALK("w-totals", "Takings per item",
             CLEAN + '''
import csv

totals = {}
with open("pell/november.csv", newline="") as f:
    for row in csv.DictReader(f):
        c = clean_row(row)
        if c is None:
            continue
        totals[c["item"]] = totals.get(c["item"], 0) + c["qty"] * c["price"]
print({k: round(v, 2) for k, v in totals.items()})
''',
             {4: "int() refuses a blank or a word with a ValueError. Watch which rows reach line 8 and which return None.",
              14: "Each row is a dict of strings, keyed by the header names.",
              18: "dict.get(key, 0) starts a new item at 0, so the first sale of each item needs no special case.",
              19: "Rounding only at the end: money in floats collects tiny errors, so round when you show it."},
             ask=[(18, "c", "Second time line 18 is reached: what is `c`? (Look at the second line of the file.)")],
             files="sales"),
        H("Writing CSV"),
        P("""
        `csv.writer(f)` gives an object with `writerow(list)` and `writerows(list_of_lists)`. It adds quotes where a value needs them and numbers become text for you. Open the output with `"w"` and `newline=""`. The writer ends each row with `\\r\\n`, the line ending the CSV standard asks for; spreadsheets expect it.
        """),
        CODE("""
        import csv

        with open("pell/summary.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item", "revenue"])
            w.writerow(["bread", 46.5])
            w.writerow(["cheese, mature", 3.0])
        with open("pell/summary.csv", newline="") as f:
            print(f.read().splitlines())
        """, files="sales"),
        H("JSON: nested data as text"),
        P("""
        `json.dumps(value)` turns Python data into JSON text; `json.loads(text)` turns it back. With files, use `json.dump(value, f)` and `json.load(f)` (no `s`: they work on a file). `indent=2` makes the text readable by people.
        """),
        CODE("""
        import json

        with open("pell/prices.json") as f:
            prices = json.load(f)
        print(prices, type(prices["bread"]).__name__)
        report = {"month": "2026-11", "ok": True, "missing": None, "items": ["bread", "milk"]}
        print(json.dumps(report))
        print(json.dumps({"bread": 46.5}, indent=2))
        """, files="sales"),
        NOTE("model", """
        JSON has fewer types than Python. `True`/`False`/`None` are written `true`/`false`/`null`; tuples come back as lists; and **object keys are always strings**, so `{1: "a"}` comes back as `{"1": "a"}`.
        """),
        WORKED("k-report", "Totals to a JSON report",
               "Turn Pell's month into a JSON report another app can load: the totals per item, the number of rows skipped, and the best seller.",
               [("Compute the totals and count the skipped rows in one pass.",
                 CLEAN + '\nimport csv\n\ntotals, skipped = {}, 0\nwith open("pell/november.csv", newline="") as f:\n    for row in csv.DictReader(f):\n        c = clean_row(row)\n        if c is None:\n            skipped += 1\n            continue\n        totals[c["item"]] = totals.get(c["item"], 0) + c["qty"] * c["price"]'),
                ("Round for showing, and pick the best seller with max and a key.",
                 CLEAN + '\nimport csv\n\ntotals, skipped = {}, 0\nwith open("pell/november.csv", newline="") as f:\n    for row in csv.DictReader(f):\n        c = clean_row(row)\n        if c is None:\n            skipped += 1\n            continue\n        totals[c["item"]] = totals.get(c["item"], 0) + c["qty"] * c["price"]\nreport = {"totals": {k: round(v, 2) for k, v in totals.items()}, "skipped": skipped, "best": max(totals, key=totals.get)}'),
                ("Write it with json.dump and read it back to prove it loads.",
                 CLEAN + '\nimport csv\nimport json\n\ntotals, skipped = {}, 0\nwith open("pell/november.csv", newline="") as f:\n    for row in csv.DictReader(f):\n        c = clean_row(row)\n        if c is None:\n            skipped += 1\n            continue\n        totals[c["item"]] = totals.get(c["item"], 0) + c["qty"] * c["price"]\nreport = {"totals": {k: round(v, 2) for k, v in totals.items()}, "skipped": skipped, "best": max(totals, key=totals.get)}\nwith open("pell/report.json", "w") as f:\n    json.dump(report, f, indent=2)\nwith open("pell/report.json") as f:\n    print(json.load(f))')],
               files="sales"),
    ],
    [
        EX("clean", "Clean one row",
           """
           Write `clean_row(row)` that takes a dict of strings from DictReader (`date`, `item`, `qty`, `price`) and returns a clean dict: `date` stripped, `item` stripped and lower-case, `qty` an int, `price` a float. If `qty` or `price` is blank or not a number, return `None`.

           `clean_row({"date": "2026-11-01", "item": "  Milk ", "qty": "4", "price": "2.10"})` is `{"date": "2026-11-01", "item": "milk", "qty": 4, "price": 2.1}`.
           """,
           "def clean_row(row):\n    pass\n",
           """
           f = ns.get("clean_row")
           check_eq("spaces and capitals", lambda: f({"date": "2026-11-01", "item": "  Milk ", "qty": "4", "price": "2.10"}), {"date": "2026-11-01", "item": "milk", "qty": 4, "price": 2.1})
           check_eq("blank quantity", lambda: f({"date": "d", "item": "bread", "qty": "", "price": "1.50"}), None, "int('') raises ValueError: catch it and return None.")
           check_eq("a word for a number", lambda: f({"date": "d", "item": "cheese", "qty": "two", "price": "3"}), None)
           check_eq("a bad price", lambda: f({"date": "d", "item": "eggs", "qty": "6", "price": "n/a"}), None)
           """,
           "Do both conversions inside one try; except ValueError: return None.",
           CLEAN.replace('    """A row from DictReader -> a clean dict, or None if qty or price is not a number."""\n', "")),
        EX("totals", "Takings per item",
           """
           Using the practice sales folder, write `totals(path)` that reads the CSV at `path` with `csv.DictReader`, cleans every row with the `clean_row` given in the code, skips rows that come back `None`, and returns a dict of item → takings (`qty * price` added up), each rounded to 2 decimals.

           For `pell/november.csv` it returns `{"bread": 46.5, "milk": 18.9, "eggs": 7.2}`.
           """,
           CLEAN + "\nimport csv\n\ndef totals(path):\n    pass\n",
           """
           f = ns.get("totals")
           check_eq("November", lambda: f("pell/november.csv"), {"bread": 46.5, "milk": 18.9, "eggs": 7.2}, "Skip rows where clean_row gives None; add qty * price with dict.get(item, 0).")
           """,
           "Open with newline='', loop over csv.DictReader(f), add with totals.get(item, 0), then round in a dict comprehension.",
           CLEAN + '''
import csv

def totals(path):
    t = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            c = clean_row(row)
            if c is None:
                continue
            t[c["item"]] = t.get(c["item"], 0) + c["qty"] * c["price"]
    return {k: round(v, 2) for k, v in t.items()}
''', files="sales"),
        EX("writecsv", "Write the summary",
           """
           Write `write_summary(totals, path)` that writes a CSV to `path` with the header `item,revenue` and one row per item, the highest revenue first, using `csv.writer`. Return the number of items written.

           `write_summary({"milk": 18.9, "bread": 46.5}, "pell/summary.csv")` returns `2`, and the file's lines are `item,revenue`, `bread,46.5`, `milk,18.9`.
           """,
           "import csv\n\ndef write_summary(totals, path):\n    pass\n",
           """
           f = ns.get("write_summary")
           check_eq("returns the count", lambda: f({"milk": 18.9, "bread": 46.5, "eggs": 7.2}, "pell/summary.csv"), 3)
           check_eq("the lines, highest first", lambda: files.get("pell/summary.csv", "").splitlines(), ["item,revenue", "bread,46.5", "milk,18.9", "eggs,7.2"], "sorted(totals.items(), key=lambda kv: kv[1], reverse=True)")
           check("written by csv.writer (rows end in \\\\r\\\\n)", lambda: files.get("pell/summary.csv", "").endswith("\\r\\n"), "Use csv.writer(f) and writerow, not f.write.")
           """,
           "Open with 'w' and newline='', writerow the header, then writerows the sorted items.",
           """
           import csv

           def write_summary(totals, path):
               rows = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
               with open(path, "w", newline="") as f:
                   w = csv.writer(f)
                   w.writerow(["item", "revenue"])
                   w.writerows(rows)
               return len(rows)
           """, files="sales"),
        EX("keys", "Repair the stock lookup",
           """
           This saves the stock as JSON, loads it back and should print `0`. It stops with a KeyError. Repair the last line only.
           """,
           """
           import json

           stock = {101: 5, 207: 0}
           saved = json.dumps(stock)
           back = json.loads(saved)
           print(back[207])
           """,
           """
           check_eq("prints 0", lambda: out.strip(), "0", "JSON object keys are always strings: after the round trip, 207 is '207'.")
           """,
           "Look the key up as a string: back['207'] or back[str(207)].",
           """
           import json

           stock = {101: 5, 207: 0}
           saved = json.dumps(stock)
           back = json.loads(saved)
           print(back[str(207)])
           """, kind="fix"),
        EX("prices", "Update the price list",
           """
           Using the practice sales folder, write `update_prices(path, changes)` that loads the JSON price list at `path`, applies `changes` (a dict of item → new price, which may add new items), writes the whole list back to the same file with `indent=2` and `sort_keys=True`, and returns the new dict.

           `update_prices("pell/prices.json", {"milk": 2.25, "tea": 1.15})` returns `{"bread": 1.5, "milk": 2.25, "eggs": 0.4, "cheese": 3.25, "tea": 1.15}`.
           """,
           "import json\n\ndef update_prices(path, changes):\n    pass\n",
           """
           import json as _j
           f = ns.get("update_prices")
           check_eq("returns the new list", lambda: f("pell/prices.json", {"milk": 2.25, "tea": 1.15}), {"bread": 1.5, "milk": 2.25, "eggs": 0.4, "cheese": 3.25, "tea": 1.15}, "json.load, then prices.update(changes).")
           check_eq("the file holds it", lambda: _j.loads(files.get("pell/prices.json", "null")), {"bread": 1.5, "milk": 2.25, "eggs": 0.4, "cheese": 3.25, "tea": 1.15})
           check("written with indent=2 and sorted keys", lambda: files.get("pell/prices.json", "").startswith('{\\n  "bread"'), "json.dump(prices, f, indent=2, sort_keys=True)")
           """,
           "Read with json.load(f), update the dict, then open the file again with 'w' and json.dump(..., indent=2, sort_keys=True).",
           """
           import json

           def update_prices(path, changes):
               with open(path) as f:
                   prices = json.load(f)
               prices.update(changes)
               with open(path, "w") as f:
                   json.dump(prices, f, indent=2, sort_keys=True)
               return prices
           """, files="sales"),
    ],
    [
        PRED("""
        import csv
        print(list(csv.reader(['Saleh, Omar,2', '"Saleh, Omar",2'])))
        """, "Without quotes the comma after Saleh separates fields (and the space stays). Inside double quotes a comma is part of the value.", id="p0"),
        PRED("""
        import csv
        row = next(csv.DictReader(["a,b", "1,2"]))
        print(row, row["a"] + row["b"])
        """, "DictReader values are strings, so + joins them.", {"{'a': '1', 'b': '2'} 3": "CSV values are text until you convert them: '1' + '2' is '12'."}, id="p1"),
        PRED("""
        import json
        print(json.dumps({"ok": True, "n": None, "xs": (1, 2)}))
        """, "True becomes true, None becomes null, and a tuple is written as a JSON list.", id="p2"),
        PRED("""
        import json
        back = json.loads(json.dumps({1: "a", "b": [1, 2]}))
        print(back, list(back))
        """, "JSON keys are always strings, so the int key 1 comes back as '1'.", {"{1: 'a', 'b': [1, 2]} [1, 'b']": "The round trip turns the key 1 into the string '1'."}, id="p3"),
        PRED("""
        for s in [" 7 ", "2.10", "two", ""]:
            try:
                print(float(s))
            except ValueError:
                print("bad", repr(s))
        """, "float() ignores spaces around a number but refuses words and empty text with ValueError.", id="p4"),
        PRED("""
        import csv
        print(list(csv.DictReader(["a,b,c", "1,2", "", "4,5,6,7"])))
        """, "A short row fills missing columns with None. A blank line is skipped. Extra values go in a list under the key None.", id="p5"),
    ],
    [
        CARD("Why use the csv module instead of `line.split(\",\")`?", "Quoted values may contain commas (and quotes and line breaks); csv knows the rules.", "c0"),
        CARD("Read a CSV as one dict per row?", "`csv.DictReader(f)`, with the file opened using `newline=\"\"`.", "c1"),
        CARD("What type is every value csv gives you?", "A string. Convert with int() or float() yourself.", "c2"),
        CARD("Write rows to a CSV?", "`w = csv.writer(f)` then `w.writerow([...])`, file opened with `\"w\", newline=\"\"`.", "c3"),
        CARD("`json.load` vs `json.loads`?", "`load` reads from an open file; `loads` reads from a string (s for string).", "c4"),
        CARD("What happens to the dict key `1` after a JSON round trip?", "It becomes the string `\"1\"`: JSON object keys are always strings.", "c5"),
        CARD("How do you skip a bad row without hiding it?", "Return None from the cleaning function and count the skipped rows.", "c6"),
        CARD("Python `None`, `True` in JSON?", "`null`, `true`.", "c7"),
    ],
    cheat=[
        ("open(p, newline=\"\")", "how the csv docs want CSV files opened"),
        ("csv.reader(f)", "rows as lists of strings"),
        ("csv.DictReader(f)", "rows as dicts by header name"),
        ("w = csv.writer(f); w.writerow(row)", "write one row (quotes added when needed)"),
        ("try: int(s) except ValueError:", "convert typed numbers safely"),
        ("totals[k] = totals.get(k, 0) + x", "add up per key"),
        ("json.load(f) / json.dump(x, f, indent=2)", "JSON from / to a file"),
        ("json.loads(s) / json.dumps(x)", "JSON from / to a string"),
        ("true false null", "JSON spelling of True False None"),
    ],
)
