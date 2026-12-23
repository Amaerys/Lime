from dsl import *
import textwrap

RULES_CODE = '''RULES = [
    ("ringtone*", "Music/Ringtones"),
    ("notify*", "Music/Notifications"),
    ("*.mp3", "Music/Sound-Effects"),
    ("*pharmacology*", "Documents/Books/Medicine"),
    ("*.epub", "Documents/Books/Fiction"),
    ("rota-*", "Work/Rotas"),
    ("cv*", "Documents/Career/CV"),
    ("*.docx", "Documents/Letters"),
    ("screenshot*", "Pictures/Screenshots"),
    ("*.jpg", "Pictures/Photos"),
]'''

LESSON = lesson(
    "au02", "auto", 2, "Sorting files by rules", 45,
    """
    Rules as data, the first rule that matches, a plan you can read before anything moves, nested folders, name clashes and an undo log.
    """,
    [
        "Write sorting rules as data, not as a pile of if statements",
        "Match names with fnmatch patterns, in lower case, first rule wins",
        "Make a plan (a list of moves) and check it before touching any file",
        "Move files into deeply nested folders, creating them as needed, without overwriting",
        "Keep a log of every move so it can be undone",
    ],
    [
        H("Rules are data"),
        P("""
        A sorting script is mostly rules: *this kind of file goes there*. Write them as a list of pairs, a pattern and a folder, instead of a long chain of `if`s. Then changing the rules never means changing the program, and the rules read like a table.
        """),
        CODE(RULES_CODE + '''

for pattern, folder in RULES[:3]:
    print(pattern.ljust(12), "->", folder)
print(len(RULES), "rules")
'''),
        NOTE("tip", """
        Specific folders beat general ones: `Music/Ringtones` and `Music/Notifications` say more than one big `Music`. Deep, specific folders are only work if a person files by hand. A program does it for free.
        """),
        H("Matching a name: fnmatch"),
        P("""
        `fnmatch(name, pattern)` from the `fnmatch` module answers "does this name fit this pattern?" with the same `*` and `?` you used in `glob`. Lower the name first, and write patterns in lower case, so `Ringtone - Morning Bell.mp3` and `ringtone.MP3` are treated alike.
        """),
        CODE("""
        from fnmatch import fnmatch

        name = "Ringtone - Morning Bell.mp3"
        print(fnmatch(name.lower(), "ringtone*"))
        print(fnmatch(name.lower(), "*.mp3"))
        print(fnmatch(name.lower(), "*.epub"))
        print(fnmatch("IMG_2041.JPG".lower(), "*.jpg"))
        """),
        H("The first rule that matches wins"),
        P("""
        A ringtone is also an `.mp3`, so two rules match it. The order of the list decides: go through the rules from the top and stop at the first match. Put the specific rules above the general ones. A name that matches nothing goes to a fallback folder instead of being lost.
        """),
        CODE(RULES_CODE + '''
from fnmatch import fnmatch

def folder_for(name):
    for pattern, folder in RULES:
        if fnmatch(name.lower(), pattern):
            return folder
    return "Unsorted"

for n in ["Ringtone - Morning Bell.mp3", "click.mp3", "Dune.epub", "setup.exe"]:
    print(n, "->", folder_for(n))
'''),
        NOTE("trap", """
        A general rule above a specific one hides it for ever: with `*.mp3` first, no ringtone would ever reach `Music/Ringtones`. When a rule seems to do nothing, look at what is above it.
        """),
        H("Plan first, then move"),
        P("""
        Moving files is hard to undo, so split the job in two. First build a **plan**: a list of `(from, to)` pairs, without touching anything. Print it and read it (this is called a **dry run**). Only then carry it out. Most real mistakes are caught by reading the plan.
        """),
        CODE(RULES_CODE + '''
from fnmatch import fnmatch
from pathlib import Path

def folder_for(name):
    for pattern, folder in RULES:
        if fnmatch(name.lower(), pattern):
            return folder
    return "Unsorted"

plan = []
for p in sorted(Path("unsorted").iterdir()):
    if p.is_file():
        plan.append((p, Path(folder_for(p.name)) / p.name))
for src, dst in plan[:4]:
    print(src.name, "->", dst.parent)
print(len(plan), "moves planned, nothing moved yet")
''', files="drive"),
        H("Carrying out the plan"),
        P("""
        `src.rename(dst)` moves a file. The folder it goes into must exist, so make it first with `mkdir(parents=True, exist_ok=True)`. And never move onto a file that is already there: `rename` would quietly replace it. Check `dst.exists()` and pick a free name instead (lesson 1's `free_name`).
        """),
        CODE("""
        from pathlib import Path

        src = Path("unsorted/Ringtone - Morning Bell.mp3")
        dst = Path("Music/Ringtones") / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        print(dst.exists())
        src.rename(dst)
        print(src.exists(), dst.exists())
        print(sorted(p.name for p in Path("Music/Ringtones").iterdir()))
        """, files="drive"),
        NOTE("deep", """
        On a real disk, `rename` only works inside one drive. To move between drives (or into a synced cloud folder on some systems) use `shutil.move(src, dst)`, which copies and then deletes. It has the same overwrite danger.
        """),
        H("An undo log"),
        P("""
        Write each move to a log as it happens, one line per move: `from -> to`. To undo, read the log backwards and move each file from `to` back to `from`. Backwards matters: undoing in reverse order restores any file that was moved twice.
        """),
        WALK("w-sort", "Plan, move, log",
             """
             from pathlib import Path

             moves = [("unsorted/Dune.epub", "Documents/Books/Fiction"),
                      ("unsorted/notify ding.mp3", "Music/Notifications")]
             log = []
             for src, folder in moves:
                 dst = Path(folder) / Path(src).name
                 dst.parent.mkdir(parents=True, exist_ok=True)
                 Path(src).rename(dst)
                 log.append(src + " -> " + str(dst))
             Path("moves.log").write_text("\\n".join(log) + "\\n")
             print(Path("moves.log").read_text())
             """,
             {3: "The plan: pairs of (file, folder). A list of tuples, built before anything moves.",
              6: "Unpacking: each pair is split into `src` and `folder` on every pass.",
              7: "The destination is the folder plus the file's own name.",
              8: "Make the folder and any missing folders above it. Safe if they exist.",
              9: "The move itself: the only line that changes the disk.",
              10: "Record it, so it can be undone later."},
             ask=[(9, "dst", "First pass, line 9 is next. What is `dst`? (A path shows as PosixPath('...').)")],
             files="drive"),
        WORKED("k-payslip", "A folder per month, built from the date",
               """
               Payslips arrive named like `payslip 2026-12.pdf`. File each into `Documents/Payslips/<year>/<month>/`, so December 2026 goes into `Documents/Payslips/2026/12/`.
               """,
               [("The date is in the stem after the space. split gives the two parts.",
                 "name = \"payslip 2026-12.pdf\"\nstem = name.rsplit(\".\", 1)[0]\ndate = stem.split(\" \")[1]"),
                ("The year and month are the two parts of the date.",
                 "name = \"payslip 2026-12.pdf\"\nstem = name.rsplit(\".\", 1)[0]\ndate = stem.split(\" \")[1]\nyear, month = date.split(\"-\")"),
                ("Path parts joined with / give the nested folder. It works the same for any month.",
                 "from pathlib import Path\n\nname = \"payslip 2026-12.pdf\"\nstem = name.rsplit(\".\", 1)[0]\ndate = stem.split(\" \")[1]\nyear, month = date.split(\"-\")\nfolder = Path(\"Documents\") / \"Payslips\" / year / month\nprint(folder / name)")]),
    ],
    [
        EX("folder", "The first rule that matches",
           """
           Write `folder_for(name, rules)` that returns the folder of the first rule whose pattern matches `name` (compared in lower case), or `"Unsorted"` if none does. `rules` is a list of `(pattern, folder)` pairs with lower-case patterns.
           """,
           "from fnmatch import fnmatch\n\ndef folder_for(name, rules):\n    pass\n",
           """
           f = ns.get("folder_for")
           R = [("ringtone*", "Music/Ringtones"), ("*.mp3", "Music/Sound-Effects"), ("*.epub", "Documents/Books/Fiction")]
           check_eq("a ringtone", lambda: f("Ringtone - Morning Bell.mp3", R), "Music/Ringtones", "Go through the rules in order and return at the first match.")
           check_eq("any other mp3", lambda: f("click.MP3", R), "Music/Sound-Effects", "Lower the name: fnmatch(name.lower(), pattern).")
           check_eq("no rule matches", lambda: f("setup.exe", R), "Unsorted", "After the loop, return the fallback.")
           check_eq("order decides", lambda: f("ringtone.mp3", list(reversed(R))), "Music/Sound-Effects", "First match wins, so the order of the list matters.")
           """,
           "for pattern, folder in rules: if fnmatch(name.lower(), pattern): return folder. After the loop: return \"Unsorted\".",
           """
           from fnmatch import fnmatch

           def folder_for(name, rules):
               for pattern, folder in rules:
                   if fnmatch(name.lower(), pattern):
                       return folder
               return "Unsorted"
           """),
        EX("plan", "Make the plan",
           """
           Write `make_plan(folder, rules)` that returns a list of `(name, destination)` string pairs for every **file** directly in `folder`, sorted by name, where `destination` is the rule's folder plus `/` plus the file's name. Nothing may move.

           With the practice Drive and the rules below, the first pair is `("CV 2026.docx", "Documents/Career/CV/CV 2026.docx")`.
           """,
           RULES_CODE + "\nfrom fnmatch import fnmatch\nfrom pathlib import Path\n\ndef make_plan(folder, rules):\n    pass\n",
           """
           f = ns.get("make_plan")
           R = ns["RULES"]
           check_eq("the first pair", lambda: f("unsorted", R)[0], ("CV 2026.docx", "Documents/Career/CV/CV 2026.docx"), "Sort the files by name, then pair each name with folder + '/' + name.")
           check_eq("eleven files planned", lambda: len(f("unsorted", R)), 11, "Only files, all of them, unmatched ones going to Unsorted.")
           check_eq("the unmatched file", lambda: dict(f("unsorted", R))["setup.exe"], "Unsorted/setup.exe", "No rule matches setup.exe.")
           check_eq("the textbook", lambda: dict(f("unsorted", R))["Clinical Pharmacology 6th ed.pdf"], "Documents/Books/Medicine/Clinical Pharmacology 6th ed.pdf")
           def untouched():
               f("unsorted", R)
               return sorted(k for k in files if k.startswith("unsorted/"))
           check_eq("nothing moved", lambda: len(untouched()), 11, "A plan only describes the moves.")
           """,
           "Loop over sorted(Path(folder).iterdir()), keep is_file(), find the rule folder like folder_for, and append (p.name, folder + '/' + p.name).",
           RULES_CODE + "\n" + textwrap.dedent("""
           from fnmatch import fnmatch
           from pathlib import Path

           def make_plan(folder, rules):
               plan = []
               for p in sorted(Path(folder).iterdir()):
                   if not p.is_file():
                       continue
                   dest = "Unsorted"
                   for pattern, target in rules:
                       if fnmatch(p.name.lower(), pattern):
                           dest = target
                           break
                   plan.append((p.name, dest + "/" + p.name))
               return plan
           """), files="drive"),
        EX("apply", "Carry out a plan, safely",
           """
           Write `apply_plan(folder, plan)` that moves each `folder/name` to its destination from `(name, destination)` pairs, making any missing folders. If the destination already exists, leave that file where it is and do not overwrite anything. Return the number of files moved.
           """,
           "from pathlib import Path\n\ndef apply_plan(folder, plan):\n    pass\n",
           """
           f = ns.get("apply_plan")
           plan = [("Dune.epub", "Documents/Books/Fiction/Dune.epub"), ("Ringtone - Morning Bell.mp3", "Music/Ringtones/Ringtone - Morning Bell.mp3")]
           check_eq("two moves", lambda: f("unsorted", plan), 2, "Return how many files moved.")
           check("the book arrived", lambda: "Documents/Books/Fiction/Dune.epub" in files and "unsorted/Dune.epub" not in files, "src.rename(dst) after dst.parent.mkdir(parents=True, exist_ok=True).")
           def clash():
               from pathlib import Path
               Path("Pictures/Photos").mkdir(parents=True)
               Path("Pictures/Photos/IMG_2041.jpg").write_text("older photo")
               n = f("unsorted", [("IMG_2041.jpg", "Pictures/Photos/IMG_2041.jpg")])
               return n, files["Pictures/Photos/IMG_2041.jpg"], "unsorted/IMG_2041.jpg" in files
           check_eq("a clash is skipped, nothing overwritten", clash, (0, "older photo", True), "Check dst.exists() before renaming.")
           """,
           "For each pair: src = Path(folder) / name, dst = Path(destination). Skip if dst.exists(). Make dst.parent, rename, count.",
           """
           from pathlib import Path

           def apply_plan(folder, plan):
               moved = 0
               for name, destination in plan:
                   src, dst = Path(folder) / name, Path(destination)
                   if dst.exists():
                       continue
                   dst.parent.mkdir(parents=True, exist_ok=True)
                   src.rename(dst)
                   moved += 1
               return moved
           """, files="drive"),
        EX("order", "Repair the ringtone rule",
           """
           Ringtones should land in `Music/Ringtones`, and other mp3s in `Music/Sound-Effects`. This prints `Music/Sound-Effects` for the ringtone. Repair the rules, not the function, so it prints `Music/Ringtones` and then `Music/Sound-Effects`.
           """,
           """
           from fnmatch import fnmatch

           RULES = [
               ("*.mp3", "Music/Sound-Effects"),
               ("ringtone*", "Music/Ringtones"),
           ]

           def folder_for(name):
               for pattern, folder in RULES:
                   if fnmatch(name.lower(), pattern):
                       return folder
               return "Unsorted"

           print(folder_for("Ringtone - Morning Bell.mp3"))
           print(folder_for("click.mp3"))
           """,
           """
           check_eq("prints the two folders", lambda: out.strip().split("\\n"), ["Music/Ringtones", "Music/Sound-Effects"], "The first matching rule wins. Which rule should be checked first?")
           """,
           "Swap the two rules: specific above general.",
           """
           from fnmatch import fnmatch

           RULES = [
               ("ringtone*", "Music/Ringtones"),
               ("*.mp3", "Music/Sound-Effects"),
           ]

           def folder_for(name):
               for pattern, folder in RULES:
                   if fnmatch(name.lower(), pattern):
                       return folder
               return "Unsorted"

           print(folder_for("Ringtone - Morning Bell.mp3"))
           print(folder_for("click.mp3"))
           """, kind="fix"),
        EX("undo", "Undo from the log",
           """
           A sort wrote `moves.log`, one line per move: `from -> to`. Write `undo(log_path)` that moves every file back, working from the **last** line to the first, and returns how many it moved back. Skip blank lines.
           """,
           "from pathlib import Path\n\ndef undo(log_path):\n    pass\n",
           """
           f = ns.get("undo")
           def run():
               from pathlib import Path
               Path("Music/Ringtones").mkdir(parents=True, exist_ok=True)
               Path("unsorted/Ringtone - Morning Bell.mp3").rename("Music/Ringtones/Ringtone - Morning Bell.mp3")
               Path("Documents").mkdir()
               Path("unsorted/Dune.epub").rename("Documents/Dune.epub")
               Path("Documents/Dune.epub").rename("Documents/Dune (book).epub")
               Path("moves.log").write_text("unsorted/Ringtone - Morning Bell.mp3 -> Music/Ringtones/Ringtone - Morning Bell.mp3\\nunsorted/Dune.epub -> Documents/Dune.epub\\nDocuments/Dune.epub -> Documents/Dune (book).epub\\n\\n")
               n = f("moves.log")
               return n, "unsorted/Dune.epub" in files, "unsorted/Ringtone - Morning Bell.mp3" in files
           check_eq("three moves undone, the book moved twice comes home", run, (3, True, True), "reversed(lines): undo the last move first. Split each line at ' -> '.")
           """,
           "lines = [l for l in Path(log_path).read_text().splitlines() if l.strip()]; for line in reversed(lines): a, b = line.split(' -> '); Path(b).rename(a).",
           """
           from pathlib import Path

           def undo(log_path):
               lines = [l for l in Path(log_path).read_text().splitlines() if l.strip()]
               n = 0
               for line in reversed(lines):
                   a, b = line.split(" -> ")
                   Path(b).rename(a)
                   n += 1
               return n
           """, files="drive"),
    ],
    [
        PRED("""
        from fnmatch import fnmatch
        print(fnmatch("dune.epub", "*.epub"), fnmatch("Dune.EPUB", "*.epub"), fnmatch("dune.epub.part", "*.epub"))
        """, "`*` matches any run of characters, but the rest must match exactly. `Dune.EPUB` was not lowered, and `.part` comes after `.epub`.",
             {"True True False": "fnmatch is case-sensitive here: lower the name before matching."}, id="p0"),
        PRED("""
        rules = [("*.mp3", "Sounds"), ("ring*", "Ringtones")]
        name = "ringtone.mp3"
        for pattern, folder in rules:
            if name.endswith(pattern[1:]) or name.startswith(pattern[:-1]):
                print(folder)
                break
        """, "The loop stops at the first match. `ringtone.mp3` ends with `.mp3`, so the first rule wins before the second is ever tried.",
             {"Ringtones": "The rules are checked in order; the mp3 rule is first.", "Sounds\nRingtones": "break stops the loop after the first match."}, id="p1"),
        PRED("""
        from pathlib import Path
        dst = Path("Music") / "Ringtones" / "bell.mp3"
        print(dst.parent, dst.parent.parent, len(dst.parts))
        """, "Each parent goes up one folder. The parts are `Music`, `Ringtones` and `bell.mp3`.", id="p2"),
        PRED("""
        plan = [("a.mp3", "Music/a.mp3"), ("b.pdf", "Docs/b.pdf")]
        for name, dest in plan:
            print(name, "->", dest.split("/")[0])
        print(dict(plan)["b.pdf"])
        """, "Each pair unpacks into two names. `dict()` turns the list of pairs into a lookup from name to destination.", id="p3"),
        PRED("""
        from pathlib import Path
        Path("x").mkdir()
        Path("x/a.txt").write_text("1")
        Path("x/a.txt").rename("x/b.txt")
        print(sorted(p.name for p in Path("x").iterdir()))
        """, "rename moves the file to its new name; the old name no longer exists.", id="p4"),
        PRED("""
        log = ["a -> b", "b -> c"]
        for line in reversed(log):
            old, new = line.split(" -> ")
            print("move", new, "back to", old)
        """, "Undo goes from the last move to the first: c back to b, then b back to a.",
             {"move b back to a\nmove c back to b": "reversed() walks the log from the end."}, id="p5"),
    ],
    [
        CARD("Why write sorting rules as a list of (pattern, folder) pairs?", "The rules become data: changing them never changes the program, and they read like a table.", "c0"),
        CARD("What does `fnmatch(name, pattern)` do?", "True if the name fits the glob-style pattern (`*`, `?`). Lower the name first.", "c1"),
        CARD("Two rules match a name. Which wins?", "The first one in the list. Put specific rules above general ones.", "c2"),
        CARD("What is a dry run?", "Building and showing the plan (every move) without changing anything, so you can read it first.", "c3"),
        CARD("Before `src.rename(dst)`, what two checks?", "The folder exists (`dst.parent.mkdir(parents=True, exist_ok=True)`) and `dst` does not exist (or you overwrite it).", "c4"),
        CARD("Why undo moves in reverse order?", "A file moved twice must go back through each step, last move first.", "c5"),
        CARD("Where should a name that matches no rule go?", "A fallback folder (like `Unsorted`), never silently skipped or lost.", "c6"),
    ],
    cheat=[
        ("RULES = [(pattern, folder), ...]", "rules as data, specific first"),
        ("from fnmatch import fnmatch", "glob-style matching for names"),
        ("fnmatch(name.lower(), \"*.mp3\")", "does the name fit? (lower it first)"),
        ("for p, f in RULES: if ...: return f", "first match wins; return a fallback after the loop"),
        ("plan.append((src, dst))", "build the plan; touch nothing"),
        ("dst.parent.mkdir(parents=True, exist_ok=True)", "make the nested folders"),
        ("if dst.exists(): skip or pick a free name", "never overwrite"),
        ("src.rename(dst)", "move (same drive); shutil.move across drives"),
        ("log: \"from -> to\"; undo reversed(lines)", "an undo log, undone last move first"),
    ],
)
