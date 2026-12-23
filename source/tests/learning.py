"""3.0 learning features in the app: a guided walkthrough with a predict-then-step question, a worked example revealed
step by step, cheat sheets in the lesson and in the Index, and a checkpoint quiz from start to result (state saved)."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
PORT = int(os.environ.get("LIME_PORT", "8842"))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
FAILS = []


def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        FAILS.append(m)


UNLOCK = """(n) => { const S = JSON.parse(JSON.stringify(__lime.state()));
  __lime.LESSONS.slice(0, n).forEach(L => { S.read[L.id] = Date.now(); L.exercises.forEach(e => S.done[L.id + ':' + e.id] = {t: 1, n: 1});
    L.predict.forEach((p, i) => S.pred[L.id + ':' + (p.id || 'p' + i)] = {ok: true, t: 1, n: 1}); });
  __lime.setState(S); }"""


async def main():
    html = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + open(os.path.join(HERE, "out", "lime.html")).read()
    open(os.path.join(HERE, "out", "page.html"), "w").write(html)
    content = json.loads(open(os.path.join(HERE, "out", "content.json")).read())
    answers = {}
    for L in content["lessons"]:
        for p in L["predict"]:
            answers[p["code"]] = p["ans"]
    for C in content["city"].values():
        for r in C["read"]:
            answers[r["code"]] = r["ans"]
    url = "http://127.0.0.1:%d/lime/out/page.html" % PORT
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 860})
        await ctx.route("https://fonts.*/**", lambda r: r.abort())
        await ctx.add_init_script("window.__LIME_BRYTHON_BASE='/node_modules/brython/';")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(url + "#lesson-py01"); await pg.wait_for_selector(".walk")
        # walkthrough
        await pg.locator(".walk button", has_text="START THE WALKTHROUGH").click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=90000)
        note = await pg.inner_text(".stp-note")
        ok("Multiplication comes before addition" in note, "walkthrough: NIT's note for line 1 shows (%r)" % note[:60])
        await pg.locator(".stp button", has_text="NEXT").click()
        await pg.wait_for_selector(".stp-ask input")
        hid = await pg.locator(".stp-v.hid").count()
        ok(hid == 1, "the asked value is hidden until answered")
        await pg.fill(".stp-ask input", "13"); await pg.keyboard.press("Enter")
        ans = await pg.inner_text(".stp-note")
        ok("Right" in ans, "predict-then-step: the right answer is accepted (%r)" % ans[:40])
        await pg.keyboard.press("Escape")
        # worked example
        w = pg.locator(".worked").first
        await w.scroll_into_view_if_needed()
        n0 = await w.locator(".wk-step").count()
        await w.locator("button", has_text="FIRST STEP").click()
        for i in range(6):
            btn = w.locator("button", has_text="NEXT STEP")
            if await btn.count() and await btn.is_visible():
                await btn.click()
        n1 = await w.locator(".wk-step").count()
        ok(n0 == 0 and n1 == 4, "worked example reveals its 4 steps one at a time (%d -> %d)" % (n0, n1))
        ok(await w.locator(".cell").count() == 1, "the finished worked example becomes a runnable cell")
        # cheat sheet
        ok(await pg.locator(".cheatcard .cheat tr").count() >= 8, "lesson shows its cheat sheet")
        await pg.goto(url + "#index"); await pg.wait_for_selector("h1.title")
        ok(await pg.locator("details.cheatcard").count() >= 1, "the Index lists cheat sheets of opened lessons")
        # quiz
        await pg.evaluate(UNLOCK, 3)
        await pg.goto(url + "#home"); await pg.wait_for_selector("h1.title")
        home = await pg.inner_text("#view")
        ok("TEN MINUTES" in home, "Home offers a mixed round once a lesson was read")
        await pg.goto(url + "#quiz"); await pg.wait_for_selector("h1.title")
        await pg.locator("button", has_text="START").click()
        lessons_seen = set()
        for i in range(8):
            await pg.wait_for_selector(".rnd .pred")
            if await pg.locator(".rnd button", has_text="COMPARE").count():   # an "explain it" question
                await pg.locator(".rnd button", has_text="COMPARE").click()
                await pg.locator(".rnd button", has_text="I HAD IT").click()
                continue
            a = await pg.evaluate("(() => { const r = __lime.round(), q = r.qs[r.i]; return q.code ? q.ans : __lime.qItem(q).item.ans; })()")
            await pg.fill(".pred textarea", a)
            await pg.locator(".pred button", has_text="CHECK").click()
            fb = await pg.inner_text(".pred .fb")
            lessons_seen.add(fb.split("lesson ")[-1][:2])
            await pg.locator(".pred .fb button").first.click()
        res = await pg.inner_text("#view")
        ok("8 OF 8 RIGHT AT ONCE" in res, "quiz: 8 questions, all answered right (%r)" % res[:60])
        ok(len(lessons_seen) >= 2, "questions came from several lessons (%s)" % sorted(lessons_seen))
        q = await pg.evaluate("Object.values(__lime.state().quiz)")
        ok(len(q) == 1 and q[0]["ok"] == 8, "the result is saved in the synced state (%s)" % q)
        await pg.goto(url + "#home"); await pg.wait_for_selector("h1.title")
        ok("TEN MINUTES" in await pg.inner_text("#view"), "another round is offered at once: as many as he wants")
        ok(not errs, "no page errors %s" % errs[:3])
        await b.close()
    print("FAILS:", FAILS)
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
