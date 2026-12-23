// The same check as bt.py (every exercise, example, prediction and walkthrough in real Brython, compared with CPython), for a machine without Playwright for Python.
// Run after make.sh: node source/tests/bt.mjs [start of a key, such as row or au03]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs').catch(() => import('playwright'));
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'), only = process.argv[2] || '';
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html; charset=utf-8' }); fs.createReadStream(f).pipe(r); }).listen(0);
await new Promise(f => srv.on('listening', f));
const items = JSON.parse(fs.readFileSync(path.join(root, 'source/out/expected.json'), 'utf8')).filter(e => e.k.startsWith(only));
const b = await chromium.launch(), p = await b.newPage(); await p.goto(`http://127.0.0.1:${srv.address().port}/source/bt.html`);
await p.waitForFunction('window.pyReady === true || window.__err', null, { timeout: 90000 }); const err = await p.evaluate('window.__err || null'); if (err) { console.log('load error:', err); process.exit(1); }
let n = 0, bad = 0;
for (const e of items) {
  n++; if (n % 50 === 0) console.log('...', n, 'of', items.length);
  const fj = e.files != null ? JSON.stringify(e.files) : ''; let r;
  try { r = JSON.parse(await p.evaluate(([k, c, t, f]) => k === 'trace' ? window.pyTrace(c, '', '', f) : window.pyRun(c, t, f), [e.kind, e.code, e.tests || '', fj])); }
  catch (x) { bad++; console.log('CRASH', e.k, String(x).slice(0, 200)); continue; }
  if (e.kind === 'ex') { const fails = r.results.filter(x => !x.ok); if (r.error || fails.length || !r.results.length) { bad++; console.log('EX FAIL in Brython:', e.k, r.error, JSON.stringify(fails).slice(0, 400)); } }
  else if (e.kind === 'trace') { if (r.error || r.steps.length !== e.steps || r.terrs.length) { bad++; console.log('TRACE DIFF:', e.k, r.error, r.steps.length, 'vs', e.steps, r.terrs); } }
  else if (r.out !== e.out || (r.error === null) !== (e.err === null)) { bad++; console.log('DIFF:', e.k, '\n  cpython:', JSON.stringify(e.out).slice(0, 300), e.err, '\n  brython:', JSON.stringify(r.out).slice(0, 300), r.error); }
}
await b.close(); srv.close(); console.log(`checked ${n} items; problems: ${bad}`); process.exit(bad ? 1 : 0);
