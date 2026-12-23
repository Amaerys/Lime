/* Lime service worker: offline shell, cache-first; a new version waits until the user taps Update. */
const VERSION = '3.2.0-41332f53ab';
const SHELL = 'lime-shell-' + VERSION;
const FONTS = 'lime-fonts';
const FILES = ["./", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-512.png", "icons/apple-180.png", "icons/favicon.png", "vendor/brython/brython.min.js", "vendor/brython/brython_stdlib.js"];
async function plain(res){
  if (!res.redirected) return res;
  return new Response(await res.blob(), {status: res.status, statusText: res.statusText, headers: res.headers});
}
self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => Promise.all(FILES.map(async f => {
    const res = await fetch(f, {cache: 'reload'});
    if (!res.ok) throw new Error('Could not cache ' + f);
    await c.put(f, await plain(res));
  }))));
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
