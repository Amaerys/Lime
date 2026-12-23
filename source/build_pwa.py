"""Build the installable Lime (https://lime.citrusgrove.dev/) into pwa/dist from out/lime.html; make.sh then copies it to the repo root.

dist/
  index.html            the app, with manifest, icons, Brython from vendor/, service worker registration
  manifest.webmanifest
  sw.js                 offline shell, cache-first; an update waits for a tap
  icons/                pixel lime, 192/512 + maskable + apple
  vendor/brython/       Brython 3.14.3 (so Python works offline and without a CDN)
"""
import hashlib, json, os, re, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "pwa", "dist")
BRY = os.path.join(HERE, "..", "vendor", "brython")

app = open(os.path.join(HERE, "out", "lime.html"), encoding="utf-8").read()
version = re.search(r"version:'([\d.]+)'", app).group(1)

shutil.rmtree(DIST, ignore_errors=True)
os.makedirs(os.path.join(DIST, "icons"))
os.makedirs(os.path.join(DIST, "vendor", "brython"))
for f in ("brython.min.js", "brython_stdlib.js"):
    shutil.copy(os.path.join(BRY, f), os.path.join(DIST, "vendor", "brython", f))

# ---- icons: the logo (braces + clock slice, content/logo-marks.json "B") drawn pixel by pixel on a dark tile
MARK = json.load(open(os.path.join(HERE, "content", "logo-marks.json")))["B"]
PIX = []
for grp in re.finditer(r'<g class="lg-br[^"]*" fill="currentColor">(.*?)</g>', MARK):
    for m in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)" width="1" height="1"/>', grp.group(1)):
        PIX.append((float(m.group(1)), float(m.group(2)), "#E6F2D0"))
for m in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="(#[0-9a-fA-F]{6})"/>', MARK):
    x, y, w, hh, c = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)
    for yy in range(int(hh)):
        for xx in range(int(w)):
            PIX.append((x + xx, y + yy, c))
BG = (0x0B, 0x12, 0x06)


def icon(size, pad_frac, name):
    img = Image.new("RGB", (size, size), BG)
    cell = max(1, int(size * (1 - 2 * pad_frac)) // 32)
    ox, oy = (size - cell * 32) // 2, (size - cell * 20) // 2
    for x, y, c in PIX:
        col = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        x0, y0 = ox + int(x * cell), oy + int(y * cell)
        for yy in range(cell):
            for xx in range(cell):
                img.putpixel((x0 + xx, y0 + yy), col)
    img.save(os.path.join(DIST, "icons", name))


icon(192, 0.06, "icon-192.png")
icon(512, 0.06, "icon-512.png")
icon(512, 0.16, "maskable-512.png")
icon(180, 0.08, "apple-180.png")
icon(64, 0.0, "favicon.png")

manifest = {
    "id": "./", "name": "Lime", "short_name": "Lime",
    "description": "Learn programming and computer science in Calx, the Clockwork City.",
    "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any",
    "background_color": "#0B1206", "theme_color": "#8BD122",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
json.dump(manifest, open(os.path.join(DIST, "manifest.webmanifest"), "w"), indent=2)

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>/* quiet.js: Google's answer lands here in a hidden frame; hand it over and stop */if(parent!==window&&/[#&](access_token|error)=/.test(location.hash)){parent.postMessage({quiet:location.hash.slice(1)},location.origin);window.stop()}</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#F7F6F2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#030604" media="(prefers-color-scheme: dark)">
<meta name="description" content="Learn programming and computer science in Calx, the Clockwork City.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" href="icons/favicon.png">
<link rel="apple-touch-icon" href="icons/apple-180.png">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}
#upd{position:fixed;top:calc(8px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%);z-index:80;font:10px/1.6 'Press Start 2P',monospace;background:#FFD75E;color:#17230E;border:2px solid #17230E;box-shadow:3px 3px 0 #17230E;padding:10px 14px;cursor:pointer}</style>
<script>window.__LIME_BRYTHON_BASE = 'vendor/brython/';</script>
</head>
<body>
"""
TAIL = """
<button id="upd" type="button" hidden>UPDATE READY: TAP TO RELOAD</button>
<script>
(function(){
  if (!('serviceWorker' in navigator)) return;
  var btn = document.getElementById('upd'), waiting = null, reloading = false;
  function offer(w){ waiting = w; btn.hidden = false; }
  btn.addEventListener('click', function(){ if (waiting) waiting.postMessage('skip'); });
  navigator.serviceWorker.addEventListener('controllerchange', function(){ if (reloading) return; reloading = true; location.reload(); });
  navigator.serviceWorker.register('sw.js').then(function(reg){
    if (reg.waiting && navigator.serviceWorker.controller) offer(reg.waiting);
    reg.addEventListener('updatefound', function(){
      var nw = reg.installing; if (!nw) return;
      nw.addEventListener('statechange', function(){ if (nw.state === 'installed' && navigator.serviceWorker.controller) offer(nw); });
    });
    reg.update().catch(function(){});   /* look at every start */
    setInterval(function(){ reg.update().catch(function(){}); }, 60 * 60 * 1000);
    document.addEventListener('visibilitychange', function(){ if (document.visibilityState === 'visible') reg.update().catch(function(){}); });
  }).catch(function(){});
})();
</script>
</body>
</html>
"""
# the page carries its release's name, so the service worker can tell a new page from an old one a server still hands out
index = HEAD + app + TAIL
mark = hashlib.sha256(index.encode("utf-8")).hexdigest()[:10]
index = index.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="lime-release" content="%s">' % mark, 1)
open(os.path.join(DIST, "index.html"), "w", encoding="utf-8").write(index)

files = ["./", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-512.png",
         "icons/apple-180.png", "icons/favicon.png", "vendor/brython/brython.min.js", "vendor/brython/brython_stdlib.js"]
h = hashlib.sha256()
h.update(index.encode("utf-8"))
for f in files[1:]:
    h.update(open(os.path.join(DIST, f), "rb").read())
tag = version + "-" + h.hexdigest()[:10]
sums = {"./": 'has:content="%s"' % mark}
for f in files[1:]:
    sums[f] = hashlib.sha256(open(os.path.join(DIST, f), "rb").read()).hexdigest()[:16]

# Cloudflare Pages answers /index.html with a 308 to / ("clean URLs"). A worker that stores a redirected response
# cannot serve a page from it (net::ERR_FAILED once it controls the page), so the shell is cached as ./ only, and
# any redirected response is stored as a plain copy (claude/cloudflare-move.md).
SW = """/* Lime service worker: offline shell, cache-first; a new version waits until the user taps Update. */
const VERSION = '%s';
const SHELL = 'lime-shell-' + VERSION;
const FONTS = 'lime-fonts';
/* every file and the start of its SHA-256. In the minute after a release a server may still hand out old files beside new ones:
   a release is taken whole or not at all. The page has no sum (a proxy may add to it), it must carry the release's name. */
const FILES = %s;
const TRIES = 6, PAUSE = 1500;
async function right(res, want){
  if (want.startsWith('has:')) return (await res.clone().text()).includes(want.slice(4));
  const d = new Uint8Array(await crypto.subtle.digest('SHA-256', await res.clone().arrayBuffer()));
  return [...d].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 16) === want;
}
/* one file of this release: from the last release's cache when it did not change, else from the network until it is the right one */
async function get(f, want){
  const had = await caches.match(f); if (had && await right(had, want)) return had;
  for (let i = 1; ; i++){
    try { const res = await fetch(f, {cache: 'reload'}); if (res.ok && await right(res, want)) return plain(res); } catch (e) {}
    if (i >= TRIES) throw new Error('This release is not complete yet: ' + f);
    await new Promise(go => setTimeout(go, PAUSE * i));
  }
}
async function plain(res){
  if (!res.redirected) return res;
  return new Response(await res.blob(), {status: res.status, statusText: res.statusText, headers: res.headers});
}
self.addEventListener('install', e => {
  e.waitUntil(Promise.all(Object.entries(FILES).map(async ([f, want]) => [f, await get(f, want)])).then(async all => {
    const c = await caches.open(SHELL); for (const [f, res] of all) await c.put(f, res);
  }));
});
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('lime-shell-') && k !== SHELL).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin){
    if (req.mode === 'navigate'){
      /* every page load is the app shell: ./ from this version's cache, the network only if it is missing */
      e.respondWith(caches.open(SHELL).then(c => c.match('./')).then(hit => hit || fetch(req).then(plain)));
      return;
    }
    if (url.pathname.endsWith('manifest.webmanifest')){
      e.respondWith(fetch(req).then(plain).then(r => { const copy = r.clone(); caches.open(SHELL).then(c => c.put('manifest.webmanifest', copy)); return r; }).catch(() => caches.match('manifest.webmanifest')));
      return;
    }
    e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req).then(plain)));
    return;
  }
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com'){
    e.respondWith(caches.open(FONTS).then(c => c.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r; }))));
  }
  /* everything else (Google sign-in, Drive) goes straight to the network */
});
""" % (tag, json.dumps(sums))
open(os.path.join(DIST, "sw.js"), "w").write(SW)
open(os.path.join(DIST, "_headers"), "w").write("""# Cloudflare headers. The shell is not content-hashed, so the browser asks for it fresh; the service worker
# keeps the offline copy and serves it until you tap Update.
/sw.js
  Cache-Control: no-cache
/
  Cache-Control: no-cache
/index.html
  Cache-Control: no-cache
/manifest.webmanifest
  Content-Type: application/manifest+json
  Cache-Control: no-cache
/vendor/*
  Cache-Control: public, max-age=86400
/icons/*
  Cache-Control: public, max-age=604800
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
""")
print("built", tag, sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(DIST) for f in fs) // 1024, "KB")
