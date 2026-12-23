from dsl import *

LESSON = lesson(
    "au01", "auto", 1, "Files and folders", 45,
    """
    Programs that read and write files: paths, listing a folder, reading and writing text, and checking before you act.
    """,
    [
        "Build paths with pathlib and take them apart: name, stem, suffix, parent",
        "List a folder and find files by pattern with glob and rglob",
        "Read and write text files with read_text, write_text and open()",
        "Use with so a file is always closed, and choose the right mode",
        "Check before acting: exists, is_file, is_dir, mkdir",
    ],
    [
        H("Programs that touch files"),
        P("""
        Most boring work is about files: a folder of scans to rename, a spreadsheet exported every month, a log to read. A program can do that work in a second, every time, without getting bored.

        In this district your code runs on a small **practice folder** kept inside Lime, never on your device. Press **FILES** on any code box to see what is in it. Every run starts from the same files, so you cannot break anything.
        """),
        CODE("""
        from pathlib import Path

        for p in sorted(Path("inbox").iterdir()):
            print(p.name)
        """, files="inbox"),
        P("""
        `from pathlib import Path` brings in Python's tool for paths. `Path("inbox")` names a folder; `.iterdir()` gives each thing inside it, one at a time. `sorted(...)` puts them in order: real folders do not promise any order, so sort whenever order matters.
        """),
        NOTE("tip", """
        On your own computer the same code works on real folders. That is the point: you learn here on practice files, then point the program at real ones.
        """),
        H("Paths are objects, not just text"),
        P("""
        A `Path` knows its parts. Join paths with `/` (it works on every system, even Windows, which uses backslashes), and ask a path for its pieces instead of cutting the text yourself.
        """),
        CODE("""
        from pathlib import Path

        p = Path("inbox") / "notes 2026-11-02.txt"
        print(p)
        print(p.name)
        print(p.stem)
        print(p.suffix)
        print(p.parent)
        print(p.with_suffix(".md"))
        """, files="inbox"),
        NOTE("model", """
        `name` is the last part. `suffix` is the extension, dot included; `stem` is the name without it. `parent` is the folder that holds it. None of these touch the disk: they only work on the text of the path.
        """),
        NOTE("trap", """
        Suffixes keep their case: `Photo 3.JPG` has the suffix `.JPG`, not `.jpg`. Compare with `p.suffix.lower()` so a camera's capital letters do not slip past your rules.
        """),
        H("Reading a file"),
        P("""
        `read_text()` gives the whole file as one string. `splitlines()` cuts it into lines without the line endings.
        """),
        CODE("""
        from pathlib import Path

        text = Path("inbox/notes 2026-11-09.txt").read_text()
        print(repr(text))
        lines = text.splitlines()
        print(lines)
        print(lines[0])
        """, files="inbox"),
        H("Writing a file"),
        P("""
        `write_text(text)` creates the file, or **replaces everything in it** if it exists. It returns the number of characters written.
        """),
        CODE("""
        from pathlib import Path

        out = Path("inbox/summary.txt")
        out.write_text("2 notes\\n1 rota\\n")
        print(out.exists(), out.read_text())
        """, files="inbox"),
        NOTE("trap", """
        `write_text` never asks. Writing to a name that already exists wipes the old contents. Check with `.exists()` first when the old file matters.
        """),
        H("open() and with"),
        P("""
        For more control, `open(path, mode)` gives a file object. The mode says what you want:

        - `"r"` read (the default); the file must exist
        - `"w"` write: create, or empty an existing file
        - `"a"` append: add to the end
        - `"x"` create, but fail if the file already exists

        `with` closes the file when the block ends, even if an error happens inside it. A file object can be looped over line by line.
        """),
        CODE("""
        with open("inbox/notes 2026-11-02.txt") as f:
            for line in f:
                print(line.strip())

        with open("inbox/log.txt", "a") as f:
            f.write("sorted the inbox\\n")
            print("checked", file=f)
        print(open("inbox/log.txt").read())
        """, files="inbox"),
        NOTE("deep", """
        On a real computer, give the encoding when you read or write text you did not make yourself: `open(p, encoding="utf-8")`, `p.read_text(encoding="utf-8")`. Without it, Windows may guess a different encoding and Arabic or accented letters come out wrong. Lime's practice folder is always UTF-8.
        """),
        H("Finding files: glob"),
        P("""
        `glob(pattern)` finds names that match a pattern in one folder: `*` matches any run of characters, `?` one character. `rglob` searches every folder below as well.
        """),
        CODE("""
        from pathlib import Path

        inbox = Path("inbox")
        print([p.name for p in inbox.glob("*.pdf")])
        print([p.name for p in inbox.glob("notes *")])
        print([str(p) for p in Path(".").rglob("*.txt")])
        """, files="inbox"),
        H("Checking before acting"),
        P("""
        `exists()`, `is_file()` and `is_dir()` answer questions about the disk. `mkdir()` makes a folder: `parents=True` also makes any missing folders above it, and `exist_ok=True` means "no error if it is already there". Together they make a script safe to run twice.
        """),
        CODE("""
        from pathlib import Path

        target = Path("archive/2026/november")
        print(target.exists())
        target.mkdir(parents=True, exist_ok=True)
        target.mkdir(parents=True, exist_ok=True)
        print(target.is_dir(), Path("README.txt").is_file())
        """, files="inbox"),
        WALK("w-inbox", "Collect the blood pressures from the notes",
             """
             from pathlib import Path

             readings = []
             for p in sorted(Path("inbox").glob("notes *.txt")):
                 first = p.read_text().splitlines()[0]
                 day = p.stem[-10:]
                 readings.append(day + " " + first)
             Path("inbox/bp.txt").write_text("\\n".join(readings) + "\\n")
             print(Path("inbox/bp.txt").read_text())
             """,
             {3: "An empty list to collect into: the accumulator pattern from the Workshop.",
              4: "glob finds the two notes files; sorted puts them in date order, because the dates are written year first.",
              5: "The whole file as text, cut into lines, and the first line taken: the BP line.",
              6: "The stem is the name without .txt; its last 10 characters are the date.",
              8: "One write at the end, with the lines joined by newlines. Watch FILES change only here."},
             ask=[(6, "first", "First file, line 6 is next. What is `first`?")],
             files="inbox"),
        WORKED("k-report", "A one-file report of the inbox",
               """
               Write `inbox/report.txt` with one line per file directly inside `inbox` (not inside its subfolders): the name and its suffix in lower case, sorted by name. Then print the report.
               """,
               [("List the inbox and keep only files: `is_file()` drops the `old` folder.",
                 "from pathlib import Path\n\nfiles = [p for p in sorted(Path(\"inbox\").iterdir()) if p.is_file()]"),
                ("Build one line per file. `suffix.lower()` makes `.JPG` and `.jpg` the same.",
                 "from pathlib import Path\n\nfiles = [p for p in sorted(Path(\"inbox\").iterdir()) if p.is_file()]\nlines = [p.name + \" \" + p.suffix.lower() for p in files]"),
                ("Write it in one go, then read it back to check.",
                 "from pathlib import Path\n\nfiles = [p for p in sorted(Path(\"inbox\").iterdir()) if p.is_file()]\nlines = [p.name + \" \" + p.suffix.lower() for p in files]\nreport = Path(\"inbox/report.txt\")\nreport.write_text(\"\\n\".join(lines) + \"\\n\")\nprint(report.read_text())")],
               files="inbox"),
    ],
    [
        EX("count", "Count the inbox by type",
           """
           Write `count_by_suffix(folder)` that returns a dict from each suffix, in lower case, to how many files directly inside `folder` have it. Folders are not counted.

           With the practice inbox, `count_by_suffix("inbox")` is `{".csv": 1, ".jpg": 1, ".pdf": 2, ".txt": 2}` (the order of the keys does not matter).
           """,
           "from pathlib import Path\n\ndef count_by_suffix(folder):\n    pass\n",
           """
           f = ns.get("count_by_suffix")
           check("defines count_by_suffix", lambda: callable(f), "Keep the line def count_by_suffix(folder):")
           check_eq("the inbox", lambda: f("inbox"), {".csv": 1, ".jpg": 1, ".pdf": 2, ".txt": 2}, "Loop over Path(folder).iterdir(), skip what is not a file, and count p.suffix.lower() with the counting pattern.")
           check_eq("a folder with only a subfolder", lambda: f("inbox/old"), {}, "An empty folder gives an empty dict.")
           def made():
               from pathlib import Path
               Path("t").mkdir()
               Path("t/A.TXT").write_text("x")
               Path("t/b.txt").write_text("y")
               Path("t/sub").mkdir()
               return f("t")
           check_eq("case does not matter", made, {".txt": 2}, "Use .suffix.lower().")
           """,
           "counts[s] = counts.get(s, 0) + 1, with s = p.suffix.lower(), for each p that is_file().",
           """
           from pathlib import Path

           def count_by_suffix(folder):
               counts = {}
               for p in Path(folder).iterdir():
                   if p.is_file():
                       s = p.suffix.lower()
                       counts[s] = counts.get(s, 0) + 1
               return counts
           """, files="inbox"),
        EX("lines", "Read the useful lines",
           """
           Write `useful_lines(path)` that returns the lines of a text file as a list, each stripped of spaces at both ends, leaving out blank lines.

           `useful_lines("inbox/notes 2026-11-02.txt")` is `["BP 128/84", "HR 76", "follow up in 2 weeks"]`.
           """,
           "from pathlib import Path\n\ndef useful_lines(path):\n    pass\n",
           """
           f = ns.get("useful_lines")
           check_eq("a notes file", lambda: f("inbox/notes 2026-11-02.txt"), ["BP 128/84", "HR 76", "follow up in 2 weeks"], "read_text(), then splitlines(), then strip each line.")
           def messy():
               from pathlib import Path
               Path("m.txt").write_text("  one  \\n\\n   \\ntwo\\n")
               return f("m.txt")
           check_eq("blank and space-only lines are dropped", messy, ["one", "two"], "Keep a line only if line.strip() is not empty.")
           """,
           "[line.strip() for line in Path(path).read_text().splitlines() if line.strip()]",
           """
           from pathlib import Path

           def useful_lines(path):
               return [line.strip() for line in Path(path).read_text().splitlines() if line.strip()]
           """, files="inbox"),
        EX("summary", "Write a summary file",
           """
           Write `inbox/summary.txt` with one line per `.txt` file directly in `inbox`, sorted by name, in the form `name: N lines`. Count every line, blank or not. The checker reads the file you wrote.

           For the practice inbox the first line is `notes 2026-11-02.txt: 3 lines`. (`README.txt` sits outside `inbox`, so it is not listed: press FILES to see.)
           """,
           "from pathlib import Path\n\n# write inbox/summary.txt\n",
           """
           want = "notes 2026-11-02.txt: 3 lines\\nnotes 2026-11-09.txt: 3 lines\\n"
           check_eq("inbox/summary.txt", lambda: files.get("inbox/summary.txt"), want, "One line per .txt file in inbox, sorted, each ending with a newline.")
           """,
           "Loop over sorted(Path('inbox').glob('*.txt')), build each line with len(p.read_text().splitlines()), join with newlines and add a final one.",
           """
           from pathlib import Path

           lines = []
           for p in sorted(Path("inbox").glob("*.txt")):
               n = len(p.read_text().splitlines())
               lines.append(f"{p.name}: {n} lines")
           Path("inbox/summary.txt").write_text("\\n".join(lines) + "\\n")
           """, files="inbox"),
        EX("logfix", "Repair the log that forgets",
           """
           This should add one line to `inbox/log.txt` for each PDF, so the log ends up with two lines. It ends up with only the last one. Repair it.
           """,
           """
           from pathlib import Path

           for p in sorted(Path("inbox").glob("*.pdf")):
               with open("inbox/log.txt", "w") as f:
                   f.write("filed " + p.name + "\\n")
           print(open("inbox/log.txt").read())
           """,
           """
           check_eq("the log has both lines", lambda: files.get("inbox/log.txt"), "filed scan_0041.pdf\\nfiled scan_0042.pdf\\n", "Mode 'w' empties the file every time it is opened. Append with 'a', or open it once before the loop.")
           """,
           "\"w\" empties the file each time it opens. Use \"a\" (append), or move the with line above the loop.",
           """
           from pathlib import Path

           with open("inbox/log.txt", "w") as f:
               for p in sorted(Path("inbox").glob("*.pdf")):
                   f.write("filed " + p.name + "\\n")
           print(open("inbox/log.txt").read())
           """, kind="fix", files="inbox"),
        EX("unique", "A name that is not taken",
           """
           Saving a file must never overwrite one that is already there. Write `free_name(folder, name)` that returns `name` if no file of that name is in `folder`, otherwise the first of `stem (2).suffix`, `stem (3).suffix`, ... that is free.

           In the practice inbox, `free_name("inbox", "scan_0041.pdf")` is `"scan_0041 (2).pdf"` and `free_name("inbox", "new.pdf")` is `"new.pdf"`.
           """,
           "from pathlib import Path\n\ndef free_name(folder, name):\n    pass\n",
           """
           f = ns.get("free_name")
           check_eq("a free name stays", lambda: f("inbox", "new.pdf"), "new.pdf")
           check_eq("a taken name gets (2)", lambda: f("inbox", "scan_0041.pdf"), "scan_0041 (2).pdf", "Path(name).stem and .suffix give the two halves.")
           def twice():
               from pathlib import Path
               Path("inbox/scan_0041 (2).pdf").write_text("x")
               return f("inbox", "scan_0041.pdf")
           check_eq("(2) taken too: (3)", twice, "scan_0041 (3).pdf", "Keep counting up while the candidate exists.")
           """,
           "Start n at 2 and use a while loop: while (Path(folder) / candidate).exists(): n += 1.",
           """
           from pathlib import Path

           def free_name(folder, name):
               if not (Path(folder) / name).exists():
                   return name
               stem, suffix = Path(name).stem, Path(name).suffix
               n = 2
               while (Path(folder) / f"{stem} ({n}){suffix}").exists():
                   n += 1
               return f"{stem} ({n}){suffix}"
           """, files="inbox"),
    ],
    [
        PRED("""
        from pathlib import Path
        p = Path("inbox") / "scan_0041.pdf"
        print(p.stem, p.suffix, p.parent)
        """, "`stem` is the name without its suffix, `suffix` keeps the dot, and `parent` is the folder part.",
             {"scan_0041.pdf .pdf inbox": "stem drops the suffix: scan_0041.", "scan_0041 pdf inbox": "suffix keeps its dot: .pdf."}, id="p0", files="inbox"),
        PRED("""
        from pathlib import Path
        p = Path("archive/2026/report.final.txt")
        print(p.name, p.suffix, p.stem)
        """, "The suffix is only the LAST dot's part. The stem is everything before it, other dots included.",
             {"report.final.txt .final.txt report": "suffix is only the last part; suffixes (plural) gives both."}, id="p1"),
        PRED("""
        from pathlib import Path
        print(len(list(Path("inbox").iterdir())))
        print(len(list(Path("inbox").glob("*.*"))))
        """, "iterdir lists the 6 files and the `old` folder: 7. The pattern `*.*` needs a dot in the name, and `old` has none: 6.",
             {"6\n6": "iterdir lists folders too: `old` is in the inbox."}, id="p2", files="inbox"),
        PRED("""
        from pathlib import Path
        f = Path("t.txt")
        f.write_text("one\\n")
        f.write_text("two\\n")
        print(f.read_text().splitlines())
        """, "Each write_text replaces the whole file. Only the second text is left.",
             {"['one', 'two']": "write_text does not append: it replaces."}, id="p3"),
        PRED("""
        with open("t.txt", "w") as f:
            f.write("a")
            f.write("b\\n")
        with open("t.txt", "a") as f:
            print("c", file=f)
        print(open("t.txt").read().splitlines())
        """, "write adds exactly what you give it, with no newline of its own, so `a` and `b` share the first line. print adds a newline. Mode `a` keeps what was there.",
             {"['a', 'b', 'c']": "write() adds no newline: a and b are on one line."}, id="p4"),
        PRED("""
        from pathlib import Path
        print(Path("Photo 3.JPG").suffix == ".jpg", Path("Photo 3.JPG").suffix.lower() == ".jpg")
        """, "Suffixes keep their case. Lower it before comparing.",
             {"True True": "`.JPG` is not equal to `.jpg` until you lower it."}, id="p5"),
        PRED("""
        from pathlib import Path
        Path("a/b").mkdir(parents=True)
        print(Path("a").is_dir(), Path("a/b").exists(), Path("a/c").exists())
        """, "parents=True makes `a` too. Nothing made `a/c`.", id="p6"),
    ],
    [
        CARD("What does `Path(\"inbox\") / \"x.txt\"` give?", "A new Path, `inbox/x.txt`. The / joins path parts on every system.", "c0"),
        CARD("`p.stem`, `p.suffix`, `p.name` for `notes.final.txt`?", "`notes.final`, `.txt`, `notes.final.txt`.", "c1"),
        CARD("What does `write_text` do to an existing file?", "Replaces everything in it. It never asks.", "c2"),
        CARD("The four modes of `open()`?", "`r` read, `w` write (empties first), `a` append, `x` create but fail if it exists.", "c3"),
        CARD("Why `with open(...) as f:`?", "The file is closed when the block ends, even if an error happens inside.", "c4"),
        CARD("`glob` vs `rglob`?", "glob matches in one folder; rglob searches every folder below as well.", "c5"),
        CARD("Make `a/b/c`, no error if it exists?", "`Path(\"a/b/c\").mkdir(parents=True, exist_ok=True)`", "c6"),
        CARD("Why sort the result of `iterdir()`?", "Folders do not promise any order. Sort whenever order matters.", "c7"),
    ],
    cheat=[
        ("from pathlib import Path", "the path toolkit"),
        ("Path(\"a\") / \"b.txt\"", "join parts (works on every system)"),
        ("p.name  p.stem  p.suffix  p.parent", "pieces of a path (no disk access)"),
        ("p.iterdir()  p.glob(\"*.pdf\")  p.rglob(\"*.txt\")", "list a folder; match a pattern; search below too"),
        ("p.read_text()  p.write_text(s)", "whole file in / out (write replaces!)"),
        ("with open(p, \"a\") as f:", "r read · w write (empties) · a append · x create only"),
        ("for line in f:", "read a file line by line (each ends with \\n)"),
        ("p.exists()  p.is_file()  p.is_dir()", "ask before acting"),
        ("p.mkdir(parents=True, exist_ok=True)", "make folders, safe to run twice"),
        ("p.suffix.lower()", "compare extensions without caring about case"),
    ],
)
