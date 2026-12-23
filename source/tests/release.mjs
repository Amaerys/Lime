// The checks to run before a release, on the built site at the repo root, in real Chromium: node source/tests/release.mjs
// First hour, offline, shifts and status for Citrus, two devices over a fake Google Drive, backup file, coming back after a month.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createFakeGoogle } from './fake-google.mjs';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs').catch(() => import('playwright'));
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
let offline = false, bad = 0;
const server = http.createServer((q, r) => {
  if (offline) return q.socket.destroy();
  const u = new URL(q.url, 'http://x'); if (u.pathname.endsWith('/index.html')) { r.writeHead(308, { Location: './' }); return r.end(); }   // as Cloudflare does
  let p = path.join(root, decodeURIComponent(u.pathname)); if (u.pathname.endsWith('/')) p += 'index.html';
  if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
}).listen(0); await new Promise(f => server.on('listening', f));
const url = `http://localhost:${server.address().port}/`;
const ok = (c, m) => { if (!c) bad++; console.log(c ? '  ok  ' : '  FAIL', m); };
const b = await chromium.launch();
async function device({ time = '2026-12-23T21:15:00+03:00', ls = {}, google = null, sw = false, query = '' } = {}) {
  const ctx = await b.newContext({ viewport: { width: 384, height: 832 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: sw ? 'allow' : 'block', timezoneId: 'Asia/Riyadh', acceptDownloads: true });
  if (google) await google.attach(ctx); else await ctx.route(/^https:/, r => r.abort());
  const p = await ctx.newPage(); p.errors = []; p.on('pageerror', e => p.errors.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_|Failed to load/.test(m.text())) p.errors.push(m.text()); });
  if (time) await p.clock.install({ time: new Date(time) });
  await p.addInitScript(x => { for (const [k, v] of Object.entries(x)) if (localStorage.getItem(k) === null) localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); }, ls);
  await p.goto(url + query); await p.waitForSelector('#view h1'); await p.waitForTimeout(300);
  p.go = async (h) => { await p.evaluate(x => { location.hash = x; }, h); await p.waitForTimeout(350); };
  p.text = () => p.innerText('#view'); p.status = () => p.evaluate(() => __lime.buildStatus());
  p.end = async (what) => { ok(!p.errors.length, `${what}: no page errors ${p.errors.slice(0, 2)}`); await ctx.close(); };
  return p;
}
// n lessons done at a moment; the shape Lime 2.1 to 3.1 writes
const used = (n, when) => `(() => { const t = new Date('${when}').getTime(), S = JSON.parse(JSON.stringify(__lime.state()));
  __lime.LESSONS.slice(0, ${n}).forEach(L => { S.read[L.id] = t; L.exercises.forEach(e => S.done[L.id + ':' + e.id] = { t, n: 1 }); L.predict.forEach((p, i) => S.pred[L.id + ':' + (p.id || 'p' + i)] = { ok: true, t, n: 1 }); });
  __lime.cardList; S.seen['py:story'] = t; S.updatedAt = t; const k = '${when}'.slice(0, 10); S.days[k] = { xp: 50, ex: 5, pred: 3, cards: 0, newc: 0, jobs: 0 };
  const D = Math.floor(t / 864e5); __lime.setState(S); __lime.cardList().slice(0, 12).forEach(c => { __lime.state().cards[c.id || c.key] = { ease: 2.5, ivl: 3, reps: 2, lapses: 0, due: D + 3, last: t, first: D }; }); __lime.setState(__lime.state()); })()`;
const shifts = (days) => ({ at: 1, days: Object.fromEntries(Object.entries(days).map(([d, k]) => [d, { dayKind: k, shift: /off|leave|postnight/.test(k) ? null : { code: 'D', label: '', start: k === 'day' ? '09:00' : '21:00', end: k === 'day' ? '21:00' : '09:00', overnight: k !== 'day' } }])) });

console.log('1. first hour on a new phone, offline');
{
  const p = await device({ sw: true, time: null }); await p.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 20000 });
  offline = true; await p.reload(); await p.waitForSelector('#view h1');
  await p.getByRole('link', { name: /BEGIN: ARRIVE/ }).tap(); for (let i = 0; i < 3; i++) await p.getByRole('button', { name: 'NEXT >' }).tap();
  await p.getByRole('button', { name: 'RUN', exact: true }).tap(); await p.waitForFunction(() => /06:00\s*$/.test(document.querySelector('#view .out:not([hidden])')?.innerText || ''), null, { timeout: 30000 }); ok(true, 'the story program runs with no connection');
  await p.getByRole('button', { name: 'START LESSON 1' }).tap(); await p.waitForTimeout(400); ok(/#lesson-py01$/.test(p.url()), 'the story leads straight into lesson 1');
  const ex = p.locator('.ex').first(); await ex.locator('textarea').fill('Print("Hello, Lime!")'); await ex.getByRole('button', { name: 'CHECK' }).tap();
  await p.waitForFunction(() => /NIT EXPLAINS/.test(document.querySelector('.ex').innerText), null, { timeout: 30000 }); ok(/only print exists/.test((await ex.innerText()).replace(/`/g, '')), 'Print with a capital is explained as a capital');
  await ex.locator('textarea').fill('print("Hello, Lime!")'); await ex.getByRole('button', { name: 'CHECK' }).tap(); await p.waitForFunction(() => /Solved\./.test(document.querySelector('.ex').innerText), null, { timeout: 30000 });
  for (let i = 0; i < 6; i++) { await ex.getByRole('button', { name: 'CHECK' }).tap(); await p.waitForTimeout(250); await p.waitForFunction(() => /Solved\./.test(document.querySelector('.ex').innerText), null, { timeout: 30000 }); const t = await ex.innerText(); if (/float|rounded down|commas/.test(t.split('SOLVED').pop())) ok(false, 'NIT praises something the code did not do: ' + t.slice(-120)); }
  await p.goto(url + '?from=citrus&do=bench'); await p.waitForTimeout(500); ok(/#bench$/.test(p.url()), 'a deep link from Citrus opens offline'); offline = false; await p.end('first hour');
}
console.log('2. what Citrus reads');
{
  const day = { '2026-12-22': 'day', '2026-12-23': 'off', '2026-12-24': 'day', '2026-12-25': 'off' };
  const p = await device({ time: '2026-12-23T11:00:00+03:00', ls: { 'lime.shifts': shifts(day) } });
  let s = await p.status(); ok(s.summary === 'Not started yet' && !s.asks.length && !s.pending.length && s.due === 0, 'never started: nothing asked');
  await p.evaluate(used(3, '2026-12-22T19:00:00+03:00')); s = await p.status();
  ok(!s.asks.length && !s.next && s.estimatedMinutes === undefined && s.extra.minutesNeeded > 0, 'in use: Lime books no time unless told to');
  ok(s.actions.length >= 3 && s.actions.every(a => a.url.endsWith('?do=' + a.id)), 'each action opens its own page');
  await p.evaluate(() => { __lime.state().set.planTime = true; }); s = await p.status();
  ok(s.asks.map(a => a.date.slice(8) + ':' + a.minutes + ':' + a.slot).join(' ').match(/^23:\d+:free 24:30:before 25:45:free$/), 'told to: free days and shift days only, nothing on days the rota does not cover (' + s.asks.map(a => a.date + ' ' + a.minutes) + ')'); await p.end('status');
}
console.log('3. shifts on Home');
for (const [kind, re] of [['day', /Shift today, 09:00 to 21:00/], ['night', /Night shift tonight/], ['postnight', /You need oiling/], ['off', null]]) {
  const p = await device({ time: '2027-01-06T15:30:00+03:00', ls: { 'lime.shifts': shifts({ '2027-01-06': kind }) } }); const n = await p.locator('.shiftline').count(); ok(re ? n && re.test(await p.locator('.shiftline').innerText()) : !n, kind); await p.end(kind);
}
console.log('4. back after a month');
{
  const p = await device(); await p.evaluate(used(3, '2026-11-20T19:00:00+03:00')); await p.go('#cards'); await p.go('#home'); const t = await p.text(), s = await p.status();
  ok(!/33 days|overdue|0 new/.test(t.replace(/Last solved 33 days ago/, '')) && /Review \d+ cards/.test(t), 'no pile, no counting the days'); ok(/^Resting since 20\/11\/2026/.test(s.summary) && s.due === 0 && !s.pending.length, 'Citrus sees Lime resting'); await p.end('away');
}
console.log('5. backup file, then a new phone');
{
  const a = await device(); await a.evaluate(used(2, '2026-12-22T19:00:00+03:00')); await a.go('#lesson-py03'); await a.locator('.ex textarea').first().fill('half = "done"'); await a.waitForTimeout(600); await a.go('#home');
  ok(await a.locator('.onlyhere').count() === 1, 'Home says the progress is on this device only'); await a.go('#me');
  const [d] = await Promise.all([a.waitForEvent('download'), a.getByRole('button', { name: 'SAVE A FILE' }).tap()]); const f = path.join('/tmp', 'lime-test-' + process.pid + '.json'); await d.saveAs(f);
  ok(d.suggestedFilename() === 'lime-backup-2026-12-23.json', 'file name'); await a.go('#home'); ok(await a.locator('.onlyhere').count() === 0, 'the reminder goes away'); const want = await a.evaluate(() => Object.keys(__lime.state().done).length); await a.end('save');
  const c = await device(); await c.go('#me'); await c.setInputFiles('#backup-file', f); await c.waitForTimeout(500);
  ok(await c.evaluate(() => Object.keys(__lime.state().done).length) === want && want > 5, `the new phone has all ${want} solved exercises`); ok((await c.evaluate(() => localStorage.getItem('lime.drafts'))).includes('half ='), 'unfinished code too');
  fs.writeFileSync(f, 'not json'); await c.setInputFiles('#backup-file', f); await c.waitForTimeout(300); ok(await c.evaluate(() => Object.keys(__lime.state().done).length) === want && /not a Lime backup/i.test(await c.innerText('body')), 'a wrong file changes nothing'); fs.unlinkSync(f); await c.end('open');
}
console.log('6. Google Drive: a phone, then a clean second device');
{
  const g = createFakeGoogle(); const opus = g.path(['Citrus', 'Work', 'Rota - Opus']); g.files.get(opus).appProperties = { citrusApp: 'mandarin' };
  g.put('shifts.json', opus, { app: 'mandarin', contract: 2, days: [{ date: '2026-12-23', kind: 'work', dayKind: 'day', code: 'D1', start: '09:00', end: '21:00', overnight: false }] });
  const a = await device({ google: g }); await a.evaluate(used(2, '2026-12-22T19:00:00+03:00')); await a.go('#me'); await a.getByRole('button', { name: 'SIGN IN WITH GOOGLE' }).tap(); await a.waitForFunction(() => window.__lime && (__lime.G.last > 0 || __lime.G.lastErr), null, { timeout: 20000 });
  const dir = [...g.files.values()].filter(f => f.appProperties?.citrusApp === 'lime'); ok(dir.length === 1, 'one tagged folder'); const names = [...g.files.values()].filter(f => f.parents.includes(dir[0]?.id) && !f.trashed).map(f => f.name).sort().join(); ok(names === 'state.json,status.json', 'state.json and status.json are there: ' + names);
  await a.go('#home'); ok(/Shift today, 09:00/.test(await a.text()), 'the shift from Opus is on Home'); await a.reload(); await a.waitForSelector('#view h1'); ok(/Shift today, 09:00/.test(await a.text()), 'and still there after closing Lime');
  const want = await a.evaluate(() => Object.keys(__lime.state().done).length); await a.end('phone');
  const c = await device({ google: g }); await c.go('#me'); await c.getByRole('button', { name: 'SIGN IN WITH GOOGLE' }).tap(); await c.waitForFunction(() => window.__lime && (__lime.G.last > 0 || __lime.G.lastErr), null, { timeout: 20000 });
  ok(await c.evaluate(() => Object.keys(__lime.state().done).length) === want, 'the clean device pulls everything back'); ok([...g.files.values()].filter(f => f.name === 'state.json' && !f.trashed).length === 1, 'no twin files'); await c.end('second device');
}
console.log('7. text size and width');
{
  const p = await device(); const size = () => p.evaluate(() => parseFloat(getComputedStyle(document.querySelector('.btn')).fontSize)); const s1 = await size(); await p.evaluate(() => { document.documentElement.dataset.text = '130'; }); const s2 = await size(); ok(s1 >= 10 && s2 >= 12.5, `buttons ${s1}px, ${s2}px at 130%`);
  for (const h of ['#home', '#map', '#d-py', '#story-py', '#lesson-py01', '#cards', '#index', '#bench', '#me']) for (const t of ['', '130']) { await p.evaluate(x => { if (x) document.documentElement.dataset.text = x; else delete document.documentElement.dataset.text; }, t); await p.go(h); const w = await p.evaluate(() => document.documentElement.scrollWidth); if (w > 384) ok(false, `${h} at ${t || 100}% is ${w}px wide`); } ok(true, 'pages checked for sideways scroll'); await p.end('sizes');
}
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); await b.close(); server.close(); process.exit(bad ? 1 : 0);
