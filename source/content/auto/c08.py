from dsl import *

CITY = city(
    "au08",
    opener="Every machine in the Works runs at night now, which means every failure happens at night too. A script you cannot watch must be a script you can trust.",
    scene=r"""
    Dov arrives with a cold cup of tea and a short list of things the Night Sweeper deleted. It is supposed to clear out half-written `.tmp` files after the shift. Last night it also cleared out his notes, the belt log, and his patience.

    NIT reads the Sweeper's program. Predict what it prints, then run it:

    ```
    names = ["belt_log.csv", "~lock.tmp", "notes.txt", "old run.tmp"]
    kept = []
    for n in names:
        if n.endswith(".tmp") or ".txt":
            print("deleting", n)
        else:
            kept.append(n)
    print("kept", kept)
    ```

    NIT: "`or \".txt\"` does not mean 'or ends with .txt'. It means 'or the string .txt', and a non-empty string is always true, so every file goes. Two lessons in one line: say exactly what you mean, and never let a script delete anything until it has shown you its plan." """,
    jobs=[
        JOB("story", "retry", "Try again, politely",
            """
            The parcel scanner's link to the counting-house drops now and then, and a second try usually works. Write `retry(func, tries=3)` that calls `func()` and returns its result. If it raises `OSError`, call it again, up to `tries` calls in total. If every call fails, raise the last `OSError` again. Any other error is not retried: it goes straight up.
            """,
            "def retry(func, tries=3):\n    pass\n",
            """
            f = ns.get("retry")
            def flaky(fails, result="ok", err=OSError):
                n = {"calls": 0}
                def go():
                    n["calls"] += 1
                    if n["calls"] <= fails:
                        raise err("link down")
                    return result
                return go, n
            go, n = flaky(0)
            check_eq("works first time", lambda: (f(go), n["calls"]), ("ok", 1))
            go2, n2 = flaky(2)
            check_eq("third time lucky", lambda: (f(go2), n2["calls"]), ("ok", 3), "Loop up to tries times; return as soon as a call works.")
            go3, n3 = flaky(5)
            def gives_up():
                try:
                    f(go3, tries=4)
                except OSError as e:
                    return ("OSError", str(e), n3["calls"])
                return "no error"
            check_eq("gives up after tries, raising the error", gives_up, ("OSError", "link down", 4), "After the loop, raise the last error you caught.")
            go4, n4 = flaky(1, err=ValueError)
            def other():
                try:
                    f(go4)
                except ValueError:
                    return ("ValueError", n4["calls"])
                return "no error"
            check_eq("other errors are not retried", other, ("ValueError", 1), "Catch OSError only.")
            """,
            "for attempt in range(tries): try: return func() / except OSError as e: last = e. After the loop: raise last.",
            """
            def retry(func, tries=3):
                last = None
                for attempt in range(tries):
                    try:
                        return func()
                    except OSError as e:
                        last = e
                raise last
            """),
        JOB("repair", "append", "Repair the doubled report",
            """
            The night report is written every run. After two runs it should say `belts 3` once, so this should print `1`. It prints `2`. Repair it so it is safe to run any number of times.
            """,
            """
            from pathlib import Path

            for run in range(2):
                with open("reports/summary.txt", "a") as f:
                    f.write("belts 3\\n")
            print(Path("reports/summary.txt").read_text().count("belts"))
            """,
            """
            check_eq("prints 1", lambda: out.strip(), "1", "Mode 'a' adds to the end on every run. A report should be replaced, not added to.")
            """,
            "Open with 'w' (or use Path.write_text).",
            """
            from pathlib import Path

            for run in range(2):
                with open("reports/summary.txt", "w") as f:
                    f.write("belts 3\\n")
            print(Path("reports/summary.txt").read_text().count("belts"))
            """, kind="fix", files="jobs"),
    ],
    read=[
        READ("r1", "The Sweeper's lock",
             """
             from pathlib import Path
             lock = Path("belts/run.lock")
             def run():
                 if lock.exists():
                     return "already running"
                 lock.write_text("1")
                 try:
                     return "ran"
                 finally:
                     lock.unlink()
             print(run(), run(), lock.exists())
             """,
             "A lock file stops two copies running at once. `finally` runs even when the try returns, so the lock is removed after each run, the second run is allowed, and no lock is left behind.",
             files="jobs"),
    ],
    parsons=[
        PARSONS("p1", "Count without stopping",
                "Order the lines to add up the good counts and count the bad one: `215 1`. Indentation is set. One decoy catches the wrong kind of error.",
                ["rows = [\"120\", \"x\", \"95\"]",
                 "total, skipped = 0, 0",
                 "for r in rows:",
                 "    try:",
                 "        total += int(r)",
                 "    except ValueError:",
                 "        skipped += 1",
                 "print(total, skipped)"],
                """
                check("prints 215 1", lambda: out.strip() == "215 1")
                """,
                distractors=["    except TypeError:"]),
    ],
    teach=TEACH(
        "Explain what makes a script safe to run unattended every night, as if to a colleague writing their first one.",
        "It must not stop at the first bad item: the try goes inside the loop, catching only the errors bad data causes, and each skipped item is recorded with where it was and why. It must not hide anything: it writes a log and a short report saying how many were done and skipped. It must not do damage before you have checked it: anything that deletes or overwrites builds a plan first and only applies it when asked, which is a dry run. And it must be idempotent, giving the same result if it runs twice: overwrite reports instead of appending, and make folders with exist_ok. Errors it cannot handle should crash loudly, not be swallowed by a bare except.",
        points=[
            "try/except per item, so one bad row does not stop the run",
            "catch specific errors; let real bugs crash",
            "record skipped items with where and why, in a log and a report",
            "dry run: show the plan before deleting or overwriting",
            "idempotent: running twice gives the same result",
        ]),
    terms=[
        TERM("idempotent", "Gives the same result whether run once or many times.", "`Path(p).write_text(report)` (not appending)", "Appending to a report or adding to a total on every run.", q="What does idempotent mean, and why does it matter for scheduled scripts?", id="t0"),
        TERM("dry run", "A run that shows what would change without changing anything.", "`tidy(\"belts\")` with `apply=False`", "Making the destructive mode the default.", q="What is a dry run for?", id="t1"),
        TERM("log", "A record, in order, of what a program did and what went wrong, usually with levels like INFO and WARN.", "`INFO  done: 3 belts, 3 skipped`", "Printing to a screen nobody is watching instead of writing a file.", card=False, id="t2"),
        TERM("raise", "Start an error on purpose, with a type and a message, for the caller to handle.", "`raise ValueError(\"belt D: minutes is 0\")`", "Raising a bare Exception, which callers cannot catch selectively.", id="t3"),
        TERM("finally", "A block after try that runs whether or not an error happened, even after return: for clean-up.", "`finally: lock.unlink()`", "", card=False, id="t4"),
        TERM("retry", "Calling an operation again after a temporary failure, a limited number of times.", "`retry(upload, tries=3)`", "Retrying errors that will never fix themselves, like bad data.", card=False, id="t5"),
    ],
    nit_right=[
        "Correct. The Sweeper shows its plan, then sweeps only what it said. Dov's notes survive the night.",
        "Accepted. Three tries, then an honest error. Persistence with a limit is a virtue.",
        "Right. Run it once, run it five times: one line. That is what trust looks like in a file.",
    ],
)
