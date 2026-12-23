"""The second live district: The Conveyor Works opens after the Workshop's lessons are at 60%, renders on the map,
the district page (lessons, quests, Meridian file, boss, archive), its story, a lesson with files, the practice
folder viewer, the Rota Loom project solved in the app, and the exam."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
PORT = int(os.environ.get("LIME_PORT", "8843"))
SHOTS = os.environ.get("LIME_SHOTS", os.path.join(HERE, "out", "shots"))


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


# mark the first n lessons of a track as fully read/solved
FILL = """([track, n]) => { const S = JSON.parse(JSON.stringify(__lime.state()));
  __lime.LESSONS.filter(L => L.track === track).slice(0, n).forEach(L => { S.read[L.id] = Date.now(); L.exercises.forEach(e => S.done[L.id + ':' + e.id] = {t: 1, n: 1});
    L.predict.forEach((p, i) => S.pred[L.id + ':' + (p.id || 'p' + i)] = {ok: true, t: 1, n: 1}); });
  __lime.setState(S); }"""


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    html = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + open(os.path.join(HERE, "out", "lime.html")).read()
    open(os.path.join(HERE, "out", "page.html"), "w").write(html)
    content = json.loads(open(os.path.join(HERE, "out", "content.json")).read())
    loom = content["districts"]["auto"]["project"]["solution"]
    url = "http://127.0.0.1:%d/lime/out/page.html" % PORT
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 860})
        await ctx.route("https://fonts.*/**", lambda r: r.abort())
        await ctx.add_init_script("window.__LIME_BRYTHON_BASE='/node_modules/brython/';")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(url + "#map"); await pg.wait_for_selector(".dtile")
        tile = pg.locator(".dtile", has_text="CONVEYOR WORKS")
        ok("LIT" in (await tile.inner_text()), "map: Conveyor Works open on a fresh start (nothing is locked since 3.2)")
        await pg.goto(url + "#d-auto"); await pg.wait_for_selector(".v-district, .card")
        ok(await pg.locator("a.mission").count() >= 8, "district: all 8 lessons open on a fresh start")
        # the Workshop at 100% -> the Works opens (exam and boss not needed)
        await pg.evaluate(FILL, ["py", 8])
        await pg.goto(url + "#map"); await pg.wait_for_timeout(300)
        t = await pg.locator(".dtile", has_text="CONVEYOR WORKS").inner_text()
        ok("LIT" in t, "map: Conveyor Works open once the Workshop's lessons are done (%r)" % t.split("\n")[-1])
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "map.png"))
        await pg.goto(url + "#d-auto"); await pg.wait_for_timeout(400)
        txt = await pg.inner_text("main") if await pg.locator("main").count() else await pg.inner_text("body")
        ok("Files and folders" in txt and "Scripts you can trust" in txt, "district: lesson list shows lesson 1 and lesson 8")
        ok("SIDE QUESTS" in txt and "THE MERIDIAN FILE" in txt and "ROTA LOOM" in txt.upper(), "district: quests, Meridian file and the boss")
        ok("Works Pass" in txt and "Loom Shuttle" in txt, "district: its own story items")
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "district.png"), full_page=True)
        # the story
        await pg.goto(url + "#story-auto"); await pg.wait_for_selector(".scene")
        st = await pg.inner_text(".scene")
        ok("Conveyor Works" in st, "story: the opener's first screen")
        spr = await pg.get_attribute(".scene svg", "data-key")
        ok(await pg.locator(".scene svg g.sprite").count() == 1, "story: the Loom sprite is drawn")
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "story.png"))
        # lesson 1 with a practice folder
        await pg.goto(url + "#lesson-au01"); await pg.wait_for_timeout(600)
        lt = await pg.inner_text("body")
        ok("Files and folders" in lt, "lesson au01 renders")
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "lesson-au01.png"))
        # the Rota Loom: open the boss (needs every auto lesson at 60%), paste the solution, run
        await pg.evaluate(FILL, ["auto", 8])
        await pg.goto(url + "#d-auto"); await pg.wait_for_timeout(500)
        dbg = await pg.inner_text("body")
        if "BOSS MACHINE" not in dbg:
            print("DEBUG", errs, dbg[:1500])
        boss = pg.locator(".card", has=pg.locator("h2", has_text="BOSS MACHINE")).last
        await boss.scroll_into_view_if_needed()
        ta = boss.locator("textarea").first
        ok(await ta.count() == 1, "boss: the Loom's editor is open once the lessons are done")
        await ta.fill(loom)
        await boss.locator("button", has_text="CHECK").first.click()
        await pg.wait_for_function("() => /checks? passed|no checks ran/.test(document.body.innerText)", timeout=180000)
        res = await boss.inner_text()
        ok("6 of 6 checks passed. Solved." in res, "boss: the Loom solution passes in the app (%r)" % res[-200:])
        st = await pg.evaluate("() => Object.keys(__lime.state().done).filter(k => k.startsWith('auto:project'))")
        ok(st == ["auto:project:loom"], "boss: solved state saved %r" % st)
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "boss.png"), full_page=False)
        # exam starts
        await pg.goto(url + "#exam-auto"); await pg.wait_for_timeout(500)
        et = await pg.inner_text("body")
        ok("16" in et, "exam: 16 questions offered")
        await pg.wait_for_timeout(900); await pg.screenshot(path=os.path.join(SHOTS, "exam.png"))
        # archive
        await pg.goto(url + "#archive-auto"); await pg.wait_for_timeout(300)
        ok(await pg.locator(".arch").count() == 11, "archive: 11 real history cards")
        # phone width district
        ph = await b.new_page(viewport={"width": 390, "height": 844})
        await ph.add_init_script("window.__LIME_BRYTHON_BASE='/node_modules/brython/';")
        await ph.goto(url + "#d-auto"); await ph.wait_for_timeout(500)
        sw = await ph.evaluate("document.documentElement.scrollWidth")
        ok(sw <= 392, "phone: no sideways scroll on the district (%d)" % sw)
        ok(not errs, "no page errors %r" % errs[:3])
        await b.close()
    print("FAILS", FAILS)
    srv.shutdown()


asyncio.run(main())
