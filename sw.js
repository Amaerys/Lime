/* Lime service worker: offline shell, cache-first; a new version waits until the user taps Update. */
const VERSION = '3.3.0-a125622b77';
const SHELL = 'lime-shell-' + VERSION;
const FONTS = 'lime-fonts';
/* every file and the start of its SHA-256. In the minute after a release a server may still hand out old files beside new ones:
   a release is taken whole or not at all. The page has no sum (a proxy may add to it), it must carry the release's name. */
const FILES = {"./": "has:content=\"dc305f3de3\"", "manifest.webmanifest": "7840b88aa3a813c3", "icons/icon-192.png": "52686e1ea54d0472", "icons/icon-512.png": "97c8cd04289ce64f", "icons/maskable-512.png": "5d5f2eb70134be85", "icons/apple-180.png": "f19dd37b6e37525f", "icons/favicon.png": "3e8b075f9f469514", "vendor/brython/brython.min.js": "b88fda42d3a33917", "vendor/brython/brython_stdlib.js": "6bb5a956509f16f6"};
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
