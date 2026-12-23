from dsl import *

CITY = city(
    "au01",
    opener="Every parcel on these belts is a file, and every belt is a folder. The program that sorted them assumed nothing would ever change. Something changed.",
    scene="""
    The Conveyor Works is louder than the Workshop: rollers, chutes, a bell every time a parcel drops. Foreman Dov meets you at the intake with a clipboard and a face like a stalled belt.

    "Parcels come in at the top," he says. "The sorter reads each label and sends it down the right chute. This morning it sent everything into Chute 4, including my lunch."

    NIT reads the sorter's program from its brass plate. Predict what it prints, then run it:

    ```
    from pathlib import Path
    for p in sorted(Path("inbox").iterdir()):
        if p.suffix == ".pdf":
            print("chute 1:", p.name)
        else:
            print("chute 4:", p.name)
    ```

    NIT: "Only one rule, and an else that catches everything the Founders forgot: notes, rotas, photos and a folder. It also trusts that every camera writes `.pdf` in lower case, which is optimistic. Before we fix the rules, learn how a program sees a folder at all." """,
    jobs=[
        JOB("story", "manifest", "The belt manifest",
            """
            Dov wants a manifest of the intake: write `manifest(folder)` that returns a list of strings `"name (N characters)"`, one for each **file** directly in `folder`, largest file first. Files of the same size go in name order. Use `p.stat().st_size` for the size.

            For the practice inbox the first two are `"scan_0041.pdf (38 characters)"` and `"notes 2026-11-02.txt (37 characters)"`.
            """,
            "from pathlib import Path\n\ndef manifest(folder):\n    pass\n",
            """
            f = ns.get("manifest")
            check("defines manifest", lambda: callable(f), "Keep def manifest(folder):")
            got = None
            check_eq("first two lines", lambda: f("inbox")[:2], ["scan_0041.pdf (38 characters)", "notes 2026-11-02.txt (37 characters)"], "Sort by size, biggest first: key=lambda p: (-p.stat().st_size, p.name).")
            check_eq("only files, not folders", lambda: len(f("inbox")), 6, "Skip anything that is not is_file(): the `old` folder is not a parcel.")
            def ties():
                from pathlib import Path
                Path("t").mkdir()
                for n in ["b.txt", "a.txt", "c.txt"]:
                    Path("t/" + n).write_text("same" if n != "c.txt" else "longer")
                return f("t")
            check_eq("ties go in name order", ties, ["c.txt (6 characters)", "a.txt (4 characters)", "b.txt (4 characters)"], "Two keys: the size (negated, for biggest first), then the name.")
            """,
            "Collect the files, then sorted(files, key=lambda p: (-p.stat().st_size, p.name)), then build each line with an f-string.",
            """
            from pathlib import Path

            def manifest(folder):
                files = [p for p in Path(folder).iterdir() if p.is_file()]
                files = sorted(files, key=lambda p: (-p.stat().st_size, p.name))
                return [f"{p.name} ({p.stat().st_size} characters)" for p in files]
            """, files="inbox"),
        JOB("repair", "photos", "Repair the photo chute",
            """
            The photo counter should count every photo in the inbox: names ending `.jpg`, `.jpeg` or `.png` in any case. It prints `0`. Repair it so it prints `1`, and so it would count `A.PNG` and `b.jpeg` too.
            """,
            """
            from pathlib import Path

            def count_photos(folder):
                n = 0
                for p in Path(folder).iterdir():
                    if p.suffix in [".jpg", ".jpeg", ".png"]:
                        n += 1
                return n

            print(count_photos("inbox"))
            """,
            """
            check_eq("prints 1", lambda: out.strip(), "1", "`Photo 3.JPG` has the suffix `.JPG`. Compare in lower case.")
            def more():
                from pathlib import Path
                Path("pics").mkdir()
                for n in ["A.PNG", "b.jpeg", "c.Jpg", "d.txt"]:
                    Path("pics/" + n).write_text("x")
                return ns["count_photos"]("pics")
            check_eq("A.PNG, b.jpeg and c.Jpg all count", more, 3, "p.suffix.lower() in [...]")
            """,
            "Lower the suffix before comparing: p.suffix.lower().",
            """
            from pathlib import Path

            def count_photos(folder):
                n = 0
                for p in Path(folder).iterdir():
                    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]:
                        n += 1
                return n

            print(count_photos("inbox"))
            """, kind="fix", files="inbox"),
    ],
    read=[
        READ("r1", "The intake log",
             """
             from pathlib import Path
             p = Path("inbox") / "rota-december.csv"
             print(p.stem.split("-"), p.suffix)
             text = p.read_text()
             rows = text.splitlines()
             print(len(rows), rows[1].split(","))
             print(p.parent / "old" / p.name)
             print(sorted([q.suffix for q in Path("inbox").glob("scan_*")]))
             """,
             "The stem `rota-december` splits at the dash. The file has two lines; the second splits into four cells. Joining the parent, `old` and the name builds a new path without touching the disk. Both scans end in `.pdf`.",
             files="inbox"),
    ],
    parsons=[
        PARSONS("p1", "Archive the old notes",
                "Order the lines to move every notes file into `inbox/old`, then print what is left in `inbox` that starts with `notes` (nothing: `[]`). Indentation is set. One decoy would copy the text instead of moving the file.",
                ["from pathlib import Path", "old = Path(\"inbox/old\")", "for p in sorted(Path(\"inbox\").glob(\"notes *.txt\")):", "    p.rename(old / p.name)", "print([p.name for p in Path(\"inbox\").glob(\"notes *\")])"],
                """
                check("prints []", lambda: out.strip() == "[]")
                check("both notes are in inbox/old", lambda: "inbox/old/notes 2026-11-02.txt" in files and "inbox/old/notes 2026-11-09.txt" in files)
                """,
                distractors=["    (old / p.name).write_text(p.read_text())"], files="inbox"),
    ],
    teach=TEACH(
        "Explain the difference between opening a file with `\"w\"` and with `\"a\"`, and why the sorter's log kept only one line when it opened the log with `\"w\"` inside the loop.",
        "Mode `w` creates the file or, if it exists, empties it first; mode `a` keeps what is there and adds to the end. Opening with `w` inside a loop empties the log on every pass, so only the line written on the last pass survives. Either append with `a`, or open the file once, before the loop, and write every line through that one open file.",
        points=[
            "`w` empties an existing file before writing",
            "`a` keeps the contents and writes at the end",
            "opening with `w` inside the loop wipes it on every pass, so only the last line survives",
            "fix: use `a`, or open once before the loop",
        ]),
    terms=[
        TERM("path", "The location of a file or folder, written as names separated by `/`.", "`inbox/notes.txt`", "Building paths by gluing strings with `+`: a missing `/` silently makes a different name.", id="t0"),
        TERM("pathlib", "Python's module for paths as objects: join with `/`, ask for name, stem, suffix and parent, and read or write files.", "`from pathlib import Path`", "", card=False, id="t1"),
        TERM("relative path", "A path that starts from the current folder, like `inbox/x.txt`. An absolute path starts from the top of the disk, like `/home/dov/inbox/x.txt`.", "`Path(\"inbox\")` is relative.", "Running a script from a different folder and finding that its relative paths now point somewhere else.", q="What is the difference between a relative and an absolute path?", id="t2"),
        TERM("suffix", "The last dot and what follows it in a file name, case kept: the file's type by convention.", "`Path(\"a.JPG\").suffix` is `\".JPG\"`.", "Comparing suffixes without lowering them.", id="t3"),
        TERM("file mode", "The second argument to `open`: `r` read, `w` write (empties first), `a` append, `x` create only.", "`open(\"log.txt\", \"a\")`", "Using `w` for a log and losing the old lines.", q="What do the modes r, w, a and x do?", id="t4"),
        TERM("context manager", "An object used with `with`: it sets something up and always cleans up at the end of the block, even after an error. An open file closes itself.", "`with open(p) as f:`", "", card=False, id="t5"),
        TERM("glob pattern", "A name pattern: `*` matches any characters, `?` matches one, `[abc]` one of those.", "`Path(\"inbox\").glob(\"scan_*.pdf\")`", "Expecting `*.txt` to search subfolders: that is `rglob`.", id="t6"),
        TERM("encoding", "The rule that turns text into bytes on disk. UTF-8 handles every language.", "`p.read_text(encoding=\"utf-8\")`", "Leaving it out on Windows and getting mangled Arabic or accented letters.", card=False, id="t7"),
        TERM("idempotent", "Safe to run twice: the second run changes nothing more. `mkdir(exist_ok=True)` makes a folder step idempotent.", "`Path(\"out\").mkdir(exist_ok=True)`", "", q="What makes a script safe to run twice?", id="t8"),
    ],
    nit_right=[
        "Correct. A folder promises no order; you sorted it anyway. I approve of suspicion.",
        "Accepted. `.JPG` and `.jpg` are the same file type and different strings. You handled both.",
        "Right. `with` closed the file for you. Open files left lying about are how logs go missing.",
    ],
)
