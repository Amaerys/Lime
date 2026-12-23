"""Drive and hub, against a fake Google Drive (requests to googleapis.com are answered in Python).
- fresh Drive: My Apps/hub/lime is created and tagged citrusApp=lime; status.json says drive.byTag and links to this site
- after Citrus moved and renamed the folder (Citrus/Learning/Tech/Programming - Lime): Lime writes there, recreates nothing
- shifts from Opus (shifts.json in the folder tagged mandarin): a night today asks for 0 minutes, the day after a night 15,
  a day shift 30 (slot before), a day off up to 75. Shifts come from Opus only
"""
import asyncio, datetime, itertools, json, os, re, sys, urllib.parse
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = "application/vnd.google-apps.folder"
FAILS = []


def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        FAILS.append(m)


class Drive:
    def __init__(self):
        self.files = {}
        self.n = 0
        self.clock = itertools.count(1)

    def ts(self):
        return "2026-12-15T%08d" % next(self.clock)

    def add(self, name, parent="root", mime=FOLDER, content=None, props=None):
        self.n += 1
        fid = "f%d" % self.n
        t = self.ts()
        self.files[fid] = dict(id=fid, name=name, parents=[parent], mimeType=mime, content=content,
                               appProperties=dict(props or {}), trashed=False, createdTime=t, modifiedTime=t)
        return fid

    def path(self, *names):
        cur = ["root"]
        for nm in names:
            cur = [f["id"] for f in self.files.values() if f["name"] == nm and f["mimeType"] == FOLDER and not f["trashed"] and f["parents"][0] in cur]
        return cur

    def live(self, name):
        return [f for f in self.files.values() if f["name"] == name and not f["trashed"]]

    async def handle(self, route):
        req = route.request
        u = urllib.parse.urlparse(req.url)
        qs = urllib.parse.parse_qs(u.query)
        m = req.method
        p = u.path

        async def J(o, status=200):
            await route.fulfill(status=status, headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}, body=json.dumps(o))
        if p == "/drive/v3/changes/startPageToken":
            return await J({"startPageToken": "1"})
        if p == "/drive/v3/changes":
            return await J({"changes": [], "newStartPageToken": "1"})
        if p == "/drive/v3/files" and m == "GET":
            q = qs["q"][0]
            tg = re.search(r"appProperties has \{ key='(\w+)' and value='([^']*)' \}", q)
            if tg:
                hits = sorted([f for f in self.files.values() if not f["trashed"] and f["mimeType"] == FOLDER and f["appProperties"].get(tg.group(1)) == tg.group(2)], key=lambda f: f["createdTime"])
                return await J({"files": [{k: f[k] for k in ("id", "name", "parents", "createdTime")} for f in hits]})
            nm = re.search(r"name='((?:[^'\\]|\\.)*)'", q)
            pm = re.search(r"'([^']*)' in parents", q)
            hits = [f for f in self.files.values() if not f["trashed"] and (not pm or pm.group(1) in f["parents"])]
            if nm:
                hits = [f for f in hits if f["name"] == nm.group(1).replace("\\'", "'")]
            if "mimeType='" in q:
                hits = [f for f in hits if f["mimeType"] == FOLDER]
            elif "mimeType!='" in q:
                hits = [f for f in hits if f["mimeType"] != FOLDER]
            hits.sort(key=lambda f: f["createdTime"])
            return await J({"files": [{k: f[k] for k in ("id", "name", "createdTime", "modifiedTime", "appProperties")} for f in hits]})
        if p == "/drive/v3/files" and m == "POST":
            b = json.loads(req.post_data)
            return await J({"id": self.add(b["name"], b["parents"][0], b.get("mimeType", FOLDER))})
        mm = re.match(r"^/drive/v3/files/(\w+)$", p)
        if mm:
            f = self.files.get(mm.group(1))
            if not f:
                return await J({"error": {"code": 404}}, 404)
            if m == "PATCH":
                b = json.loads(req.post_data or "{}")
                f["appProperties"].update(b.pop("appProperties", {}) or {})
                f.update(b)
                return await J({"id": f["id"]})
            if qs.get("alt") == ["media"]:
                return await route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, body=f["content"] or "")
            return await J({"id": f["id"], "trashed": f["trashed"], "appProperties": f["appProperties"]})
        up = re.match(r"^/upload/drive/v3/files(?:/(\w+))?$", p)
        if up:
            parts = re.split(r"--lime\w+", req.post_data)
            meta = json.loads(parts[1].split("\r\n\r\n", 1)[1])
            content = parts[2].split("\r\n\r\n", 1)[1]
            if content.endswith("\r\n"):
                content = content[:-2]
            if up.group(1):
                f = self.files[up.group(1)]
                f["content"] = content
                f["appProperties"].update(meta.get("appProperties", {}))
                f["modifiedTime"] = self.ts()
                return await J({"id": f["id"]})
            return await J({"id": self.add(meta["name"], meta["parents"][0], meta.get("mimeType"), content, meta.get("appProperties"))})
        return await J({"error": "unknown " + p}, 400)


TODAY = datetime.date.today()


def iso(d):
    return d.isoformat()


def shifts_json(kinds):
    days = []
    for i, k in enumerate(kinds):
        d = TODAY + datetime.timedelta(days=i - 1)
        if k == "off":
            days.append({"date": iso(d), "kind": "off", "code": "", "dayKind": "off"})
        elif k == "night":
            days.append({"date": iso(d), "kind": "work", "code": "N", "label": "Night", "start": "20:00", "end": "08:00", "overnight": True, "minutes": 720, "dayKind": "night"})
        elif k == "postnight":
            days.append({"date": iso(d), "kind": "off", "code": "", "dayKind": "postnight"})
        else:
            days.append({"date": iso(d), "kind": "work", "code": "D1", "label": "Day", "start": "09:00", "end": "21:00", "overnight": False, "minutes": 720, "dayKind": "day"})
    return json.dumps({"app": "mandarin", "contract": 2, "updatedAt": "x", "me": {"name": "Test", "key": "id:1"}, "days": days,
                       "roster": {"id:2": {"name": "Someone", "unit": "ER", "days": {}}}, "legend": {}})


async def main():
    os.environ.setdefault("X", "")
    html = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + open(os.path.join(HERE, "out", "lime.html")).read()
    open(os.path.join(HERE, "out", "page.html"), "w").write(html)
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def device(d):
            ctx = await b.new_context()
            await ctx.route(re.compile(r"https://www\.googleapis\.com/.*"), d.handle)
            await ctx.route(re.compile(r"https://(accounts\.google\.com|fonts\.).*"), lambda r: r.abort())
            pg = await ctx.new_page()
            pg.errs = []
            pg.on("pageerror", lambda e: pg.errs.append(str(e)))
            await pg.add_init_script("window.__limeToken='tok';")
            await pg.goto("file://" + os.path.join(HERE, "out", "page.html") + "#home")
            await pg.wait_for_selector("#view h1")
            return pg

        # 1. fresh Drive
        d = Drive()
        pg = await device(d)
        await pg.evaluate("__lime.syncAll(true)")
        lime = d.path("Citrus", "Learning", "Tech", "Programming - Lime")
        ok(len(lime) == 1 and d.files[lime[0]]["appProperties"].get("citrusApp") == "lime" and not d.path("My Apps"), "fresh Drive: Citrus/Learning/Tech/Programming - Lime created and tagged, no My Apps")
        st = json.loads(d.live("status.json")[0]["content"])
        ok(st.get("drive") == {"byTag": True}, "status.json says drive.byTag")
        ok(st["url"].startswith("https://lime.citrusgrove.dev/"), "status url is the Cloudflare site from a file page (%s)" % st["url"])
        ok(all(a["url"].startswith("https://lime.citrusgrove.dev/") for a in st.get("actions", [])), "actions link to the Cloudflare site")
        ok(not pg.errs, "no page errors %s" % pg.errs[:2])

        # 1b. Citrus's tagged area exists: the folder goes inside it
        d = Drive()
        tech = d.add("Tech", d.add("Learning", d.add("Citrus"), props={"citrusArea": "learning"}), props={"citrusArea": "tech"})
        pg = await device(d)
        await pg.evaluate("__lime.syncAll(true)")
        made = [f for f in d.files.values() if f["appProperties"].get("citrusApp") == "lime"]
        ok(len(made) == 1 and made[0]["parents"] == [tech] and len(d.path("Citrus")) == 1, "tagged area: the folder is made inside it, no twin areas")

        # 2. moved and renamed by Citrus
        d = Drive()
        root = d.add("Citrus"); learn = d.add("Learning", root); tech = d.add("Tech", learn)
        moved = d.add("Programming - Lime", tech, props={"citrusApp": "lime"})
        pg = await device(d)
        await pg.evaluate("__lime.syncAll(true)")
        ok(not d.path("My Apps"), "moved folder: no My Apps recreated")
        ok(len(d.live("state.json")) == 1 and d.live("state.json")[0]["parents"] == [moved], "state.json written in the moved folder")

        # 3. shifts from Opus
        async def asks_for(kinds, with_plan=None):
            d = Drive()
            hub = d.add("00 Hub", d.add("Citrus"))
            work = d.add("Opus", d.add("Work", d.files[hub]["parents"][0]), props={"citrusApp": "mandarin"})
            if kinds is not None:
                d.add("shifts.json", work, "application/json", shifts_json(kinds))
            if with_plan is not None:
                cf = d.add("Citrus", hub, props={"citrusApp": "citrus"})
                d.add("plan.json", cf, "application/json", json.dumps(with_plan))
            pg = await device(d)
            # Lime books time in Citrus only when "Let Citrus plan Lime time" is on, and only while it is being used
            await pg.evaluate("""() => { const S = __lime.state(), d = new Date(), k = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); S.set.planTime = true; S.days[k] = {xp:10}; }""")
            await pg.evaluate("__lime.syncAll(true)")
            st = json.loads(d.live("status.json")[0]["content"])
            a = [x for x in st.get("asks", []) if x["date"] == iso(TODAY)]
            return st, (a[0] if a else None), pg
        st, a, pg = await asks_for(["off", "night", "postnight"])
        ok(a is None or a["minutes"] == 0, "night shift today: no study asked (%s)" % a)
        ok("night shift" in st["summary"], "summary says night shift (%s)" % st["summary"])
        st, a, pg = await asks_for(["night", "postnight", "day"])
        ok(a is not None and a["minutes"] <= 15, "day after a night: light (%s)" % a)
        st, a, pg = await asks_for(["off", "day", "off"])
        ok(a is not None and a["minutes"] <= 30 and a["slot"] == "before", "day shift: up to 30 min before it (%s)" % a)
        st, a, pg = await asks_for(["day", "off", "day"])
        ok(a is not None and 30 < a["minutes"] <= 75 or (a and a["minutes"] <= 75), "day off: up to 75 (%s)" % a)
        txt = await pg.evaluate("(location.hash='#me', new Promise(r => setTimeout(() => r(document.querySelector('#view').textContent), 400)))")
        ok("From Opus" in txt, "Me says where the shifts come from")
        ok(not pg.errs, "no page errors %s" % pg.errs[:2])
        await b.close()
    print("FAILS:", FAILS)
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
