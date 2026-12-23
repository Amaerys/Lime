from dsl import *

PARSE = '''def parse(line):
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    for mark in [";", "|"]:
        line = line.replace(mark, ",")
    return [part.strip() for part in line.split(",")]
'''

LESSON = lesson(
    "row07", "row", 7, "Messy text into a table", 40,
    """
    Notes typed in a hurry, three kinds of separator, empty lines and stray spaces: turn them into rows you can sort and a table that lines up.
    """,
    [
        "Clean one line at a time, and skip what is not data",
        "Turn rows into dicts, so the code says what it means",
        "Keep the bad lines aside instead of crashing or hiding them",
        "Measure the columns, then print a table that lines up",
    ],
    [
        H("One line at a time"),
        P("""
        A page of messy text looks hopeless. One line of it does not. So write a function for **one line**, get it right, and then let a loop do the page.
        """),
        CODE(PARSE + '''
print(parse("  tea ; 12 |shelf 2 "))
print(parse("# old stock"))
print(parse("   "))
'''),
        P("""
        Different separators? Turn them all into one, then split once. Empty lines and comments return `None`, which says: nothing here.
        """),
        H("Give the columns names"),
        P("""
        `row[1]` means nothing three weeks later. `row["count"]` still does. `zip` puts names and values together, and `dict` makes the row.
        """),
        CODE("""
        names = ["item", "count", "place"]
        parts = ["tea", "12", "shelf 2"]
        row = dict(zip(names, parts))
        print(row)
        print(row["count"] * 2)
        """),
        NOTE("trap", """
        Everything that comes out of text is text. `"12" * 2` is `"1212"`. Turn numbers into numbers at the door, once, and never think about it again.
        """),
        H("Bad lines go in a tray"),
        P("""
        Some line will say `12x`. If the program crashes, you lose the good lines too. If it skips the line silently, you never find out. Do neither: put it in a **second list** together with its line number, and show that list at the end.
        """),
        WALK("w-tray", "Good rows and a tray for the rest",
             '''lines = ["tea,12", "sugar,x", "salt,3"]
good, bad = [], []
for n, line in enumerate(lines, start=1):
    item, count = line.split(",")
    try:
        good.append((item, int(count)))
    except ValueError:
        bad.append((n, line))
print(good)
print(bad)
''',
             {3: "enumerate counts for you. People count lines from 1, so start=1.",
              6: "int is called before append. If int fails, nothing is appended.",
              8: "The line number goes along, so a person can find and mend it."}),
        H("Columns that line up"),
        P("""
        Measure first, print later. The width of a column is the length of its longest entry, the heading included. `ljust(w)` fills up with spaces on the right, which suits words; `rjust(w)` fills on the left, which suits numbers.
        """),
        CODE("""
        rows = [["tea", "12"], ["sugar", "3"], ["cinnamon", "105"]]
        w0 = max(len(r[0]) for r in rows)
        w1 = max(len(r[1]) for r in rows)
        for r in rows:
            print(r[0].ljust(w0), r[1].rjust(w1))
        """),
        P("""
        With many columns, `zip(*rows)` turns the table on its side: it hands you the columns one by one. The star gives every row to `zip` as its own argument.
        """),
        CODE("""
        rows = [["tea", "12"], ["sugar", "3"]]
        for column in zip(*rows):
            print(column, max(len(x) for x in column))
        """),
    ],
    [
        EX("parse", "One messy line",
           """
           Write `parse(line)` that returns a list of clean parts. The separators `;` and `|` count as a comma. Every part loses the spaces at its ends. An empty line, or one that starts with `#`, gives `None`.

           `parse("  tea ; 12 |shelf 2 ")` is `["tea", "12", "shelf 2"]`.
           """,
           "def parse(line):\n    pass\n",
           """
           f = ns.get("parse")
           check_eq("mixed separators", lambda: f("  tea ; 12 |shelf 2 "), ["tea", "12", "shelf 2"], "Replace ; and | by a comma, split at the comma, strip each part.")
           check_eq("only spaces", lambda: f("   "), None, "strip() first; an empty string is falsy.")
           check_eq("a comment with spaces before it", lambda: f("  # old, stock"), None)
           check_eq("an empty cell is kept", lambda: f("tea,,shelf"), ["tea", "", "shelf"], "An empty cell still holds its place in the row.")
           """,
           "`line = line.strip()`, the two early returns, two `replace`, then a list comprehension over `line.split(\",\")`.",
           PARSE),
        EX("rows", "Named columns and a tray",
           """
           Write `read(lines)` for lines of the form `item, count`. Return a pair of lists:

           - the good rows, as dicts `{"item": "tea", "count": 12}` with a real number
           - the bad lines, as pairs `(line_number, line)`, counted from 1

           A line is bad when it does not have exactly two parts or its count is not a whole number. Empty lines are skipped and are not bad, but they do count for the numbering.
           """,
           "def read(lines):\n    pass\n",
           """
           f = ns.get("read")
           check_eq("one good, one bad", lambda: f(["tea, 12", "sugar, x"]), ([{"item": "tea", "count": 12}], [(2, "sugar, x")]), "Try int(...); on a ValueError put (n, line) into the tray.")
           check_eq("empty lines count, but are not bad", lambda: f(["", "salt,3", "  ", "pepper"]), ([{"item": "salt", "count": 3}], [(4, "pepper")]), "enumerate(lines, start=1) counts every line.")
           check_eq("too many parts", lambda: f(["a,1,2"]), ([], [(1, "a,1,2")]), "Unpacking three parts into two names raises a ValueError too.")
           """,
           "`for n, line in enumerate(lines, start=1)`, skip when `not line.strip()`, then try: `item, count = line.split(\",\")` and `int(count)`.",
           """
           def read(lines):
               good, bad = [], []
               for n, line in enumerate(lines, start=1):
                   if not line.strip():
                       continue
                   try:
                       item, count = line.split(",")
                       good.append({"item": item.strip(), "count": int(count)})
                   except ValueError:
                       bad.append((n, line))
               return good, bad
           """),
        EX("widths", "How wide is each column?",
           """
           Write `widths(rows)` that takes a list of rows (each a list of strings, all the same length) and returns a list with the length of the longest entry in each column.

           `widths([["tea", "12"], ["sugar", "3"]])` is `[5, 2]`.
           """,
           "def widths(rows):\n    pass\n",
           """
           f = ns.get("widths")
           check_eq("two columns", lambda: f([["tea", "12"], ["sugar", "3"]]), [5, 2], "zip(*rows) gives the columns.")
           check_eq("three columns, one row", lambda: f([["a", "", "abc"]]), [1, 0, 3])
           """,
           "`[max(len(x) for x in column) for column in zip(*rows)]`",
           """
           def widths(rows):
               return [max(len(x) for x in column) for column in zip(*rows)]
           """),
        EX("textmath", "Repair the stock count",
           """
           This should print `17`, the sum of the counts. It prints `125`. Repair it.
           """,
           """
           lines = ["tea, 12", "salt, 5"]
           total = ""
           for line in lines:
               total += line.split(",")[1].strip()
           print(total)
           """,
           """
           check_eq("prints 17", lambda: out.strip(), "17", "+ glues text and adds numbers. What is in total at the start, and what is added to it?")
           def other():
               n2, o2 = rerun('lines = ["tea, 12", "salt, 5"]', 'lines = ["a, 1", "b, 2", "c, 30"]')
               return o2.strip()
           check_eq("another list", other, "33")
           """,
           "`total = 0`, and `int(...)` around the piece of text.",
           """
           lines = ["tea, 12", "salt, 5"]
           total = 0
           for line in lines:
               total += int(line.split(",")[1].strip())
           print(total)
           """, kind="fix"),
        EX("table", "THE TOOL: paste mess, get a table",
           """
           `parse` is given. Write `table(text, headings)` that takes a whole page of messy text and a list of headings and returns the table as **one string**:

           - first the headings, then a line of dashes, then the rows in the order of the page
           - columns are as wide as their longest entry, headings included, and separated by two spaces
           - the line of dashes has as many dashes as the column is wide, again with two spaces between
           - a column whose entries (without the heading) are all whole numbers is right-aligned, heading too; the others are left-aligned
           - rows with the wrong number of parts are left out
           - no spaces at the end of any line

           `print(table("tea;12\\nsugar | 3", ["item", "count"]))` shows:

           ```
           item   count
           -----  -----
           tea       12
           sugar      3
           ```
           """,
           PARSE + "\ndef table(text, headings):\n    pass\n",
           """
           f = ns.get("table")
           check_eq("the example", lambda: f("tea;12\\nsugar | 3", ["item", "count"]), "item   count\\n-----  -----\\ntea       12\\nsugar      3", "Measure with zip(*all_rows), then ljust or rjust every cell and join with two spaces.")
           check_eq("comments, gaps and a broken row", lambda: f("# stock\\n\\npen, red\\nink\\ncap, blue", ["what", "colour"]), "what  colour\\n----  ------\\npen   red\\ncap   blue", "parse gives None for lines without data; skip rows whose length is not len(headings).")
           check_eq("a number column with a long number", lambda: f("a,5\\nb,12345", ["x", "n"]), "x      n\\n-  -----\\na      5\\nb  12345", "isdigit() tells whether a cell is a whole number.")
           """,
           "Collect the rows first. For each column of `zip(headings, *rows)` find the width and whether all cells after the heading satisfy `isdigit()`. A small helper `line(cells)` formats one row and ends with `.rstrip()`.",
           PARSE + '''
def table(text, headings):
    rows = []
    for raw in text.split("\\n"):
        parts = parse(raw)
        if parts is not None and len(parts) == len(headings):
            rows.append(parts)
    columns = list(zip(headings, *rows))
    wide = [max([len(x) for x in c]) for c in columns]
    right = [len(c) > 1 and all([x.isdigit() for x in c[1:]]) for c in columns]

    def line(cells):
        out = []
        for cell, w, r in zip(cells, wide, right):
            out.append(cell.rjust(w) if r else cell.ljust(w))
        return "  ".join(out).rstrip()

    lines = [line(headings), line(["-" * w for w in wide])]
    lines += [line(r) for r in rows]
    return "\\n".join(lines)
'''),
    ],
    [
        PRED("""
        parts = "tea, 12".split(",")
        print(parts)
        print(parts[1] * 2, int(parts[1]) * 2)
        """, "The space after the comma stays in the text, so `\" 12\" * 2` is two copies with their spaces. `int` ignores spaces at the ends: 24.", {"['tea', '12']\n1212 24": "split does not remove the space after the comma."}, id="p-space"),
        PRED("""
        rows = [["a", "b"], ["c", "d"], ["e", "f"]]
        print(list(zip(*rows)))
        """, "The star hands the three rows to zip, which takes the first of each, then the second of each: rows become columns, as tuples.", {"[('a', 'b'), ('c', 'd'), ('e', 'f')]": "That is still the rows. zip(*rows) turns the table on its side."}, id="p-star"),
        PRED("""
        for n, word in enumerate(["ink", "pen"], start=1):
            print(n, word.rjust(5) + "|" + word.ljust(5) + "|")
        """, "`rjust` puts the spaces on the left, `ljust` on the right. Counting starts at 1 because we asked for it.", {"0   ink|ink  |\n1   pen|pen  |": "start=1 sets the first number."}, id="p-just"),
        PRED("""
        names = ["item", "count", "place"]
        print(dict(zip(names, ["tea", 12])))
        """, "`zip` stops at the shorter list, and it does not complain. A missing column simply disappears, so check the length first.", id="p-short"),
        PRED("""
        cells = ["12", "-3", "4.5", "7"]
        print([c for c in cells if c.isdigit()])
        """, "`isdigit` is True only when every character is a digit. A minus sign and a point are not.", {"['12', '-3', '7']": "The minus sign is not a digit."}, id="p-digit"),
    ],
    [
        CARD("How do you clean a page of messy text?", "Write a function for one line, get it right, then loop over the lines.", "c-one"),
        CARD("Three different separators in one file: what do you do?", "Replace them all with one of them, then split once.", "c-sep"),
        CARD("A line cannot be read. What does a good program do with it?", "Keeps it in a second list with its line number, goes on, and shows that list at the end.", "c-tray"),
        CARD("What does `zip(*rows)` give?", "The columns of the table, one tuple each.", "c-star"),
        CARD("Width of a column in a printed table?", "The length of its longest entry, heading included.", "c-width"),
        CARD("`ljust` or `rjust` for numbers?", "`rjust`: the digits line up on the right.", "c-just"),
    ],
    cheat=[
        ("line.strip()", "no spaces at the ends"),
        ("dict(zip(names, parts))", "a row with named columns"),
        ("for n, line in enumerate(lines, start=1):", "with line numbers"),
        ("zip(*rows)", "rows → columns"),
        ("cell.ljust(w), cell.rjust(w)", "fill to width w"),
        ("text.isdigit()", "only digits?"),
        ("\"\\n\".join(lines)", "lines → one text"),
    ],
)
