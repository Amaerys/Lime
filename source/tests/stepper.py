"""Step-through visualiser in the real app (worker Python): STEP on a code cell, aliasing drawn as two names on one
box, recursion shown as a stack, a failed check stepped into, GUESS mode, keyboard, phone width. Screenshots to out/."""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
PORT = int(os.environ.get("LIME_PORT", "8841"))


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


async def main():
    html = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + open(os.path.join(HERE, "out", "lime.html")).read()
    open(os.path.join(HERE, "out", "page.html"), "w").write(html)
    url = "http://127.0.0.1:%d/lime/out/page.html" % PORT
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1366, "height": 860})
        await ctx.route("https://fonts.*/**", lambda r: r.abort())
        await ctx.add_init_script("window.__LIME_BRYTHON_BASE='/node_modules/brython/';")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(url + "#lesson-py01")
        await pg.wait_for_selector(".prose .cell")
        await pg.locator(".prose .cell .stepbtn").first.click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=90000)
        pos = await pg.inner_text(".stp-pos")
        ok("Step 1 of" in pos, "STEP opens the stepper on step 1 (%s)" % pos)
        await pg.keyboard.press("ArrowRight")
        pos2 = await pg.inner_text(".stp-pos")
        ok("Step 2 of" in pos2, "Right arrow steps forward (%s)" % pos2)
        out = await pg.inner_text(".stp-out")
        ok("Hello" in out, "output so far shows what printed (%r)" % out[:40])
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(200)
        ok(await pg.evaluate("document.getElementById('modal').hidden"), "Escape closes the stepper")

        # aliasing + recursion on the bench
        await pg.goto(url + "#bench"); await pg.wait_for_selector(".cell .ta")
        code = "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\na = [1, 2]\nb = a\nb.append(fact(3))\nprint(a)\n"
        await pg.evaluate("(c) => { const ta = document.querySelector('.cell .ta'); ta.value = c; ta.dispatchEvent(new Event('input')); }", code)
        await pg.locator(".cell .stepbtn").first.click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=60000)
        n = await pg.evaluate("__limeStep().steps.length")
        deep = await pg.evaluate("Math.max(...__limeStep().steps.map(s => s.f.length))")
        ok(deep >= 4, "recursion: the stack gets %d frames deep" % deep)
        await pg.evaluate("__limeStep().to(__limeStep().steps.findIndex(s => s.f.length === 4))")
        frames = await pg.locator(".stp-frame").count()
        ok(frames == 4, "deepest step shows 4 frames (%d)" % frames)
        await pg.screenshot(path=os.path.join(HERE, "out", "s_step_stack.png"))
        await pg.evaluate("__limeStep().to(1e9)")
        shared = await pg.inner_text(".stp-heap")
        ok("a and b share this one list" in shared, "aliasing named on the box (%r)" % shared[:80])
        arrows = await pg.evaluate("document.querySelectorAll('.stp-arrows path').length")
        ok(arrows >= 2, "arrows drawn from both names (%d)" % arrows)
        await pg.screenshot(path=os.path.join(HERE, "out", "s_step_alias.png"))
        await pg.keyboard.press("Escape")

        # a failed check, stepped into
        await pg.evaluate("""() => { const S = JSON.parse(JSON.stringify(__lime.state()));
          __lime.LESSONS.slice(0, 7).forEach(L => { L.exercises.forEach(e => S.done[L.id + ':' + e.id] = {t: 1, n: 1});
            L.predict.forEach((p, i) => S.pred[L.id + ':' + (p.id || 'p' + i)] = {ok: true, t: 1, n: 1}); });
          __lime.setState(S); }""")
        await pg.goto(url + "#lesson-py04"); await pg.wait_for_selector(".ex .ta")
        ex = pg.locator(".ex").first
        await ex.locator(".ta").evaluate("(ta) => { ta.value = 'def is_even(n):\\n    r = n % 2\\n    return r == 1\\n'; ta.dispatchEvent(new Event('input')); }")
        await ex.locator("button", has_text="CHECK").click()
        await ex.locator(".res .stepbtn").first.wait_for(timeout=60000)
        await ex.locator(".res .stepbtn").first.click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=60000)
        segs = await pg.evaluate("[...new Set(__limeStep().steps.map(s => s.s))]")
        ok("check" in segs, "failed check: steps inside the check recorded (%s)" % segs)
        await pg.evaluate("__limeStep().to(1e9)")
        seg = await pg.inner_text(".stp-seg")
        note = await pg.inner_text(".stp-note")
        ok("inside the check" in seg.lower() and "Expected" in note, "last step names the check and shows Expected/got (%r)" % note[:90])
        await pg.keyboard.press("Escape")

        # guess mode
        await pg.goto(url + "#bench"); await pg.wait_for_selector(".cell .ta")
        await pg.evaluate("(c) => { const ta = document.querySelector('.cell .ta'); ta.value = c; ta.dispatchEvent(new Event('input')); }", "x = 2\nx = x * 5\ny = 'ab' + 'c'\n")
        await pg.locator(".cell .stepbtn").first.click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=60000)
        await pg.locator(".stp button", has_text="GUESS").click()
        await pg.locator(".stp button", has_text="NEXT").click()
        await pg.wait_for_selector(".stp-ask input")
        await pg.fill(".stp-ask input", "2")
        await pg.keyboard.press("Enter")
        await pg.locator(".stp button", has_text="NEXT").click()
        await pg.wait_for_selector(".stp-ask input")
        await pg.fill(".stp-ask input", "11")
        await pg.keyboard.press("Enter")
        pos = await pg.inner_text(".stp-pos")
        ok("guesses 1/2" in pos, "guess mode scores answers (%s)" % pos)
        await pg.locator(".stp button", has_text="NEXT").click()
        await pg.wait_for_selector(".stp-ask input")
        await pg.fill(".stp-ask input", "abc")
        await pg.keyboard.press("Enter")
        ok("guesses 2/3" in await pg.inner_text(".stp-pos"), "a string typed without quotes counts")
        await pg.keyboard.press("Escape")

        # phone
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.goto(url + "#lesson-py06"); await pg.wait_for_selector(".prose .cell")
        await pg.locator(".prose .cell .stepbtn").first.click()
        await pg.wait_for_selector(".stp-code li.cur", timeout=60000)
        await pg.evaluate("__limeStep().to(4)")
        w = await pg.evaluate("document.documentElement.scrollWidth")
        ok(w <= 390, "phone: no sideways scroll (%d)" % w)
        await pg.screenshot(path=os.path.join(HERE, "out", "s_step_phone.png"))
        ok(not errs, "no page errors %s" % errs[:3])
        await b.close()
    print("FAILS:", FAILS)
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
