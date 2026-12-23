"""The installed app on a Cloudflare-Pages-like host: /index.html answers 308 to / (clean URLs), _headers is ignored.
Checks: first load, the worker takes control, reload works, then offline reload works and Python runs offline,
a deep link (?from=citrus&do=review) opens straight on Review with the CITRUS chip, and the chip points at Citrus 3.0."""
import asyncio, http.server, os, socketserver, sys, threading
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(HERE, "pwa", "dist")
PORT = int(os.environ.get("LIME_PORT", "8833"))
up = {"on": True}


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=DIST, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if not up["on"]:
            self.connection.close()
            return
        path = self.path.split("?")[0]
        if path.endswith("/index.html") or (path.endswith(".html") and path != "/"):
            self.send_response(308)
            self.send_header("Location", path[:-len("index.html")] if path.endswith("index.html") else path[:-5])
            self.end_headers()
            return
        return super().do_GET()


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


srv = S(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
FAILS = []


def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        FAILS.append(m)


async def main():
    base = "http://localhost:%d/" % PORT
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 800})
        await ctx.route("https://fonts.*/**", lambda r: r.abort())
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(base + "index.html")
        await pg.wait_for_selector("#view h1", timeout=20000)
        ok(pg.url == base, "index.html redirected to / (%s)" % pg.url)
        await pg.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller", timeout=30000)
        ok(True, "service worker controls the page")
        await pg.reload(); await pg.wait_for_selector("#view h1", timeout=20000)
        ok(True, "reload after the worker took over opens the app")
        up["on"] = False
        await ctx.set_offline(True)
        await pg.reload(); await pg.wait_for_selector("#view h1", timeout=20000)
        ok(True, "offline reload opens the app")
        await pg.goto(base + "#lesson-py01"); await pg.wait_for_selector(".prose .cell .ta", timeout=20000)
        cell = pg.locator(".prose .cell").first
        await cell.locator("button", has_text="RUN").first.click()
        await pg.wait_for_function("() => { const o = document.querySelector('.prose .cell .out'); return o && !o.hidden && /Hello, world/.test(o.textContent); }", timeout=90000)
        ok(True, "Python runs offline")
        await ctx.set_offline(False); up["on"] = True
        await pg.goto(base + "?from=citrus&do=review"); await pg.wait_for_selector("#view h1", timeout=20000)
        await pg.wait_for_timeout(500)
        h = await pg.evaluate("location.hash")
        ok(h in ("#review", "#cards"), "deep link do=review opens review (%s)" % h)
        href = await pg.evaluate("(() => { const a = [...document.querySelectorAll('#chips a')].find(x => /CITRUS/.test(x.textContent)); return a ? a.href : ''; })()")
        ok(href.startswith("https://citrus.citrusgrove.dev/") and "from=lime" in href, "CITRUS chip goes to Citrus 3.0 (%s)" % href)
        st = await pg.evaluate("__lime.buildStatus()")
        ok(st["url"].startswith(base), "status url is this site (%s)" % st["url"])
        ok(not errs, "no page errors %s" % errs[:2])
        await b.close()
    print("FAILS:", FAILS)
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
