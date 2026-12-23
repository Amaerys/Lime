from dsl import *

CITY = city(
    "au02",
    opener="A sorter is only as good as its rules, and its rules are only as good as their order. I keep mine alphabetical. That is a different problem.",
    scene="""
    The chute room is a wall of brass mouths, each with a painted sign: MUSIC, BOOKS, ROTAS, PHOTOS. Most are empty. One, marked UNSORTED, is buried under a heap of parcels taller than Dov.

    "Somebody rewrote the chute rules last spring," Dov says. "Since then half the parcels end up in Unsorted, and the ringtones go in with the sound effects."

    NIT reads the rule card on the wall. Predict where the three parcels go, then run it:

    ```
    from fnmatch import fnmatch
    rules = [("*", "Unsorted"),
             ("ringtone*", "Music/Ringtones"),
             ("*.mp3", "Music/Sound-Effects")]
    for name in ["Ringtone - Bell.mp3", "click.mp3", "Dune.epub"]:
        for pattern, chute in rules:
            if fnmatch(name.lower(), pattern):
                print(name, "->", chute)
                break
    ```

    NIT: "The catch-all rule sits at the top, so it wins every time and the careful rules below it never get a turn. Fallbacks go last. Learn to read a rule table, then we can empty that heap without losing a single parcel." """,
    jobs=[
        JOB("story", "sortbelt", "Empty the heap, with a log",
            """
            Write `sort_belt(folder, rules)` that moves every file directly in `folder` into the folder of the first matching rule (names compared in lower case; no match means `"Unsorted"`), making folders as needed, and never overwriting: a file whose destination exists stays put. It returns the log: a list of `"from -> to"` strings, in name order, one per file moved.

            With the practice Drive and the rules in the code, the first log line is `"unsorted/CV 2026.docx -> Documents/Career/CV/CV 2026.docx"`.
            """,
            """
            from fnmatch import fnmatch
            from pathlib import Path

            RULES = [
                ("ringtone*", "Music/Ringtones"),
                ("notify*", "Music/Notifications"),
                ("*.mp3", "Music/Sound-Effects"),
                ("*.epub", "Documents/Books/Fiction"),
                ("rota-*", "Work/Rotas"),
                ("cv*", "Documents/Career/CV"),
                ("*.docx", "Documents/Letters"),
                ("*.jpg", "Pictures/Photos"),
            ]

            def sort_belt(folder, rules):
                pass
            """,
            """
            f = ns.get("sort_belt")
            R = ns["RULES"]
            def run():
                return f("unsorted", R)
            log = []
            def first():
                log.extend(run())
                return log[0]
            check_eq("the first log line", first, "unsorted/CV 2026.docx -> Documents/Career/CV/CV 2026.docx", "Sort the files by name; log as str(src) + ' -> ' + str(dst).")
            check_eq("every file moved", lambda: len(log), 11, "Unmatched files go to Unsorted/ (a folder at the top), not left behind.")
            check("the heap is empty", lambda: not [k for k in files if k.startswith("unsorted/")], "Every file in the folder must move.")
            check("the ringtone found its own folder", lambda: "Music/Ringtones/Ringtone - Morning Bell.mp3" in files)
            def clash():
                from pathlib import Path
                Path("in2").mkdir()
                Path("in2/IMG_2041.jpg").write_text("second copy")
                return f("in2", R), files["Pictures/Photos/IMG_2041.jpg"]
            check_eq("a name clash moves nothing and overwrites nothing", clash, ([], "(photo)"), "Skip a file when its destination already exists.")
            """,
            "For each file in sorted(Path(folder).iterdir()): find the rule folder, dst = Path(chute) / p.name; skip if dst.exists(); mkdir the parent; rename; append the log line.",
            """
            from fnmatch import fnmatch
            from pathlib import Path

            RULES = [
                ("ringtone*", "Music/Ringtones"),
                ("notify*", "Music/Notifications"),
                ("*.mp3", "Music/Sound-Effects"),
                ("*.epub", "Documents/Books/Fiction"),
                ("rota-*", "Work/Rotas"),
                ("cv*", "Documents/Career/CV"),
                ("*.docx", "Documents/Letters"),
                ("*.jpg", "Pictures/Photos"),
            ]

            def sort_belt(folder, rules):
                log = []
                for p in sorted(Path(folder).iterdir()):
                    if not p.is_file():
                        continue
                    chute = "Unsorted"
                    for pattern, target in rules:
                        if fnmatch(p.name.lower(), pattern):
                            chute = target
                            break
                    dst = Path(chute) / p.name
                    if dst.exists():
                        continue
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    p.rename(dst)
                    log.append(str(p) + " -> " + str(dst))
                return log
            """, files="drive"),
        JOB("repair", "clobber", "Repair the chute that eats parcels",
            """
            This moves two rota files into `Work/Rotas`, but the second one replaces the first, and a rota is lost. Repair `file_it` so that when the destination is taken, the file is saved as `name (2).ext` instead (then `(3)`, and so on). The program should then print `['rota (2).xlsx', 'rota.xlsx']`.
            """,
            """
            from pathlib import Path

            def file_it(src, folder):
                dst = Path(folder) / "rota.xlsx"
                dst.parent.mkdir(parents=True, exist_ok=True)
                Path(src).rename(dst)

            file_it("unsorted/rota-january.xlsx", "Work/Rotas")
            file_it("unsorted/rota-february.xlsx", "Work/Rotas")
            print(sorted(p.name for p in Path("Work/Rotas").iterdir()))
            """,
            """
            check_eq("prints both rotas", lambda: out.strip(), "['rota (2).xlsx', 'rota.xlsx']", "Before renaming, check dst.exists() and count up a number until the name is free.")
            check("nothing was lost", lambda: files.get("Work/Rotas/rota.xlsx") == "(spreadsheet)" and files.get("Work/Rotas/rota (2).xlsx") == "(spreadsheet)")
            """,
            "Keep the stem `rota` and the suffix `.xlsx`; while the name exists, try `rota (n).xlsx` with n from 2 up.",
            """
            from pathlib import Path

            def file_it(src, folder):
                dst = Path(folder) / "rota.xlsx"
                n = 2
                while dst.exists():
                    dst = Path(folder) / f"rota ({n}).xlsx"
                    n += 1
                dst.parent.mkdir(parents=True, exist_ok=True)
                Path(src).rename(dst)

            file_it("unsorted/rota-january.xlsx", "Work/Rotas")
            file_it("unsorted/rota-february.xlsx", "Work/Rotas")
            print(sorted(p.name for p in Path("Work/Rotas").iterdir()))
            """, kind="fix", files="drive"),
    ],
    read=[
        READ("r1", "The rule card's self-test",
             """
             from fnmatch import fnmatch
             rules = [("ringtone*", "Ringtones"), ("*.mp3", "Sounds"), ("*", "Unsorted")]
             tests = {"Ringtone.MP3": "Ringtones", "beep.mp3": "Sounds", "x.mp3.txt": "Sounds"}
             for name, want in tests.items():
                 got = next(f for p, f in rules if fnmatch(name.lower(), p))
                 print(name, got, "ok" if got == want else "WRONG")
             """,
             "`next(...)` takes the first rule that matches, exactly like the loop with break. The card tests itself: `x.mp3.txt` ends in `.txt`, so only the catch-all matches, and the test that expected `Sounds` reports WRONG. Testing rules on names, before touching files, is how you find that."),
    ],
    parsons=[
        PARSONS("p1", "A dry run",
                "Order the lines to print the plan for the two mp3 files without moving anything: `Ringtone - Morning Bell.mp3 -> Music/Ringtones`, then `notify ding.mp3 -> Music/Notifications` (capital letters sort before small ones). Indentation is set. One decoy would move the files.",
                ["from pathlib import Path", "rules = {\"notify\": \"Music/Notifications\", \"ringtone\": \"Music/Ringtones\"}", "for p in sorted(Path(\"unsorted\").glob(\"*.mp3\")):", "    key = p.name.lower().split()[0]", "    print(p.name, \"->\", rules[key])"],
                """
                check_eq("prints the plan", lambda: out.strip().split("\\n"), ["Ringtone - Morning Bell.mp3 -> Music/Ringtones", "notify ding.mp3 -> Music/Notifications"])
                check("nothing moved", lambda: "unsorted/notify ding.mp3" in files)
                """,
                distractors=["    p.rename(Path(rules[key]) / p.name)"], files="drive"),
    ],
    teach=TEACH(
        "Why should a file-sorting script build a plan and show it before it moves anything, and what should it do when the destination already exists?",
        "Moves are hard to undo and a wrong rule can scatter hundreds of files, so the script first builds a plan, a list of (from, to) moves, without touching anything, and shows it: a dry run. Reading the plan catches wrong rules and wrong order before any damage. When a destination already exists, rename would replace it and lose a file, so the script skips that file or picks a free name like `name (2).ext`. Logging every real move makes the whole run undoable.",
        points=[
            "a plan (from, to) is built and shown before anything moves: a dry run",
            "reading the plan catches wrong rules or rule order before damage",
            "rename onto an existing file replaces it, so check exists() first",
            "skip or pick a free name like `name (2).ext`",
            "log every move so the run can be undone",
        ]),
    terms=[
        TERM("rule table", "Rules kept as data, here a list of (pattern, folder) pairs, read in order by one small loop.", "`RULES = [(\"*.mp3\", \"Music\"), ...]`", "Hiding the rules in a long if/elif chain, where reordering them means rewriting code.", id="t0"),
        TERM("first match wins", "When several rules fit, the first in the list is used and the rest are never checked.", "A ringtone rule above the `*.mp3` rule.", "Putting a catch-all rule first.", q="Two rules match a file name. Which one is used?", id="t1"),
        TERM("fnmatch", "Glob-style matching of a single name against a pattern with `*` and `?`.", "`fnmatch(\"dune.epub\", \"*.epub\")` is True.", "Forgetting to lower the name first.", card=False, id="t2"),
        TERM("dry run", "Running a script so it only reports what it would do, changing nothing.", "Printing the plan of moves.", "", q="What is a dry run, and why do one?", id="t3"),
        TERM("fallback", "Where something goes when no rule matches, so nothing is lost or silently skipped.", "`return \"Unsorted\"` after the loop.", "", card=False, id="t4"),
        TERM("name collision", "Two files that would end up with the same path. A move or write would replace one of them.", "Two `rota.xlsx` into one folder.", "Trusting rename not to overwrite.", id="t5"),
        TERM("undo log", "A record of each change (here `from -> to`), so the changes can be reversed, last first.", "`moves.log`", "Undoing in the original order, which breaks files that moved twice.", card=False, id="t6"),
        TERM("next()", "Takes the next item from an iterator; with a generator expression, the first item that passes a test.", "`next(f for p, f in rules if fnmatch(n, p))`", "Calling it when nothing matches, which raises StopIteration (give a default: `next(..., \"Unsorted\")`).", card=False, id="t7"),
    ],
    nit_right=[
        "Correct. Specific rules above general ones. The catch-all goes last, where catch-alls belong.",
        "Accepted. You read the plan before you moved a single file. That is what separates a script from an accident.",
        "Right. `rota (2).xlsx` is an ugly name and a surviving file. I prefer survival.",
    ],
)
