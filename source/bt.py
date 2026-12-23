"""Run every checked item from build.py again in real Brython (headless Chromium) and compare with CPython:
exercises must pass, code blocks and predictions must print the same, walkthroughs must trace the same number of steps."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8766), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
expected = json.load(open(os.path.join(HERE, "out", "expected.json")))
only = sys.argv[1] if len(sys.argv) > 1 else ""


async def main():
    bad = 0
    n = 0
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto("http://127.0.0.1:8766/source/bt.html")
        await pg.wait_for_function("window.pyReady === true || window.__err", timeout=90000)
        err = await pg.evaluate("window.__err || null")
        if err:
            print("load error:", err)
            sys.exit(1)
        for e in expected:
            if only and not e["k"].startswith(only):
                continue
            n += 1
            fj = json.dumps(e["files"]) if e.get("files") is not None else ""
            try:
                if e["kind"] == "trace":
                    r = json.loads(await pg.evaluate("([c,f]) => window.pyTrace(c,'','',f)", [e["code"], fj]))
                else:
                    r = json.loads(await pg.evaluate("([c,t,f]) => window.pyRun(c,t,f)", [e["code"], e.get("tests", ""), fj]))
            except Exception as ex:
                print("CRASH", e["k"], str(ex)[:200])
                bad += 1
                continue
            if e["kind"] == "ex":
                fails = [x for x in r["results"] if not x["ok"]]
                if r["error"] or fails or not r["results"]:
                    bad += 1
                    print("EX FAIL in Brython:", e["k"], r["error"], json.dumps(fails)[:400])
            elif e["kind"] == "trace":
                if r["error"] or len(r["steps"]) != e["steps"]:
                    bad += 1
                    print("TRACE DIFF:", e["k"], r["error"], len(r["steps"]), "vs", e["steps"])
            else:
                if r["out"] != e["out"] or (r["error"] is None) != (e["err"] is None):
                    bad += 1
                    print("DIFF:", e["k"], "\n  cpython:", repr(e["out"])[:300], e["err"], "\n  brython:", repr(r["out"])[:300], r["error"])
        await b.close()
    print("checked %d items; problems: %d" % (n, bad))
    sys.exit(1 if bad else 0)


asyncio.run(main())
