// What 3.2 added, in the built page: nothing locked, everything at a glance, rounds without end, line by line after a wrong answer, folds and half-typed
// answers that survive a refresh, Lamp Row's tools, and progress saved by an older Lime. Run after make.sh: node source/tests/depth.mjs
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs').catch(() => import('playwright'));
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => { let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html'; const f = path.join(root, p); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
await new Promise(f => srv.on('listening', f));
const url = `http://localhost:${srv.address().port}/`, b = await chromium.launch(); let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log(c ? '  ok  ' : '  FAIL', m); };
const content = JSON.parse(fs.readFileSync(path.join(root, 'source/out/content.json'), 'utf8'));
async function device({ w = 412, h = 915, time = '2026-12-23T21:15:00+03:00', ls = {} } = {}) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 900, hasTouch: w < 900, serviceWorkers: 'block', timezoneId: 'Asia/Riyadh' }); await ctx.route(/^https:/, r => r.abort());
  const p = await ctx.newPage(); p.errors = []; p.on('pageerror', e => p.errors.push(e.message)); await p.clock.install({ time: new Date(time) });
  await p.addInitScript(x => { for (const [k, v] of Object.entries(x)) if (localStorage.getItem(k) === null) localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); }, ls);
  await p.goto(url); await p.waitForSelector('#view h1'); await p.waitForTimeout(250);
  p.go = async x => { await p.evaluate(y => { location.hash = y; }, x); await p.waitForTimeout(350); }; p.text = () => p.innerText('#view');
  p.btn = (n, scope = p.locator('#view')) => scope.getByRole('button', { name: n, exact: typeof n === 'string' });
  p.again = async () => { await p.waitForTimeout(500); await p.reload(); await p.waitForSelector('#view h1'); await p.waitForTimeout(500); };
  p.end = async m => { ok(!p.errors.length, `${m}: no page errors ${p.errors.slice(0, 2)}`); await ctx.close(); }; return p;
}
// progress as Lime 3.1 wrote it: no `mix`, no 3.2 keys
const at = d => new Date(d + 'T19:00:00+03:00').getTime(), old = { v: 2, epoch: 0, updatedAt: at('2026-12-20'), done: {}, pred: {}, read: {}, cards: {}, days: { '2026-12-20': { xp: 90, ex: 5, pred: 3, cards: 2, newc: 2, jobs: 1 } }, teach: { py01: { text: 'print shows a value and a line break after it, and Python works out what is inside the brackets first of all things', shown: true, ticks: [true], self: 'full', t: at('2026-12-19') } },
  notes: { py02: { text: 'my note', t: at('2026-12-19') } }, redo: { 'py01:hello': { v: 2, t: at('2026-12-19'), at: at('2026-12-19'), lv: 1, n: 1, peek: 0, hint: 0 } }, exam: {}, seen: { 'py:story': at('2026-12-01'), 'py01:scene': at('2026-12-01') }, snip: { s1: { name: 'mine', code: 'print(1)', t: at('2026-12-19') } }, examBy: {}, help: {}, quiz: { q1: { t: at('2026-12-18'), n: 8, ok: 6, ls: 'py01,py02' } }, set: { theme: 'dark', newPerDay: 8, maxReviews: 60, goalXp: 40, showXp: false, cityMode: false, sound: false, appUrl: '' }, later: { keep: 1 } };
content.lessons.slice(0, 3).forEach((L, i) => { const t = at('2026-12-' + (17 + i)); old.read[L.id] = t; L.exercises.forEach(e => old.done[`${L.id}:${e.id}`] = { t, n: 1, peek: 0, h: 0 }); L.predict.forEach(q => old.pred[`${L.id}:${q.id}`] = { ok: true, t, n: 1 }); });
old.cards['py01:c0'] = { ease: 2.5, ivl: 3, reps: 2, lapses: 0, due: Math.floor(at('2026-12-22') / 864e5), last: at('2026-12-19'), first: Math.floor(at('2026-12-17') / 864e5) };

console.log('1. progress from an older Lime');
{
  const p = await device({ ls: { 'lime.v1': old, 'lime.drafts': { 'py04:cube': 'def cube(x): # half' } } });
  const s = await p.evaluate(() => JSON.parse(JSON.stringify(__lime.state())));
  for (const k of ['done', 'pred', 'read', 'cards', 'notes', 'redo', 'seen', 'snip', 'quiz', 'teach', 'later']) ok(JSON.stringify(s[k]) === JSON.stringify(old[k]), `${k} is exactly as it was`);
  ok(s.set.theme === 'dark' && s.days['2026-12-20'].xp === 90 && s.mix && !Object.keys(s.mix).length, 'settings and days too; the new map starts empty');
  await p.go('#lesson-py04'); ok(/half/.test(await p.locator('.ex textarea').evaluateAll(a => a.map(x => x.value).join('|'))), 'unfinished code opens'); await p.again();
  ok(await p.evaluate(n => Object.keys(__lime.state().done).length === n, Object.keys(old.done).length), 'and after closing Lime');
  const m = await p.evaluate(o => { const a = JSON.parse(JSON.stringify(__lime.state())), x = JSON.parse(JSON.stringify(o)); a.quiz = { qa: { t: 5, n: 8, ok: 8 } }; a.mix = { k: { t: 9, ok: 1, r: 2 }, z: { t: 1, ok: 0, r: 0 } }; x.mix = { k: { t: 7, ok: 0, r: 0 }, y: { t: 3, ok: 1, r: 1 } }; const r1 = __lime.mergeState(a, x), r2 = __lime.mergeState(x, a); return [Object.keys(r1.quiz).sort().join(), Object.keys(r2.quiz).sort().join(), r1.mix.k.t, r2.mix.k.t, Object.keys(r2.mix).sort().join()]; }, old);
  ok(m.join('|') === 'q1,qa|q1,qa|9|9|k,y,z', 'two devices: rounds and memory are added up, the newest wins (' + m.join('|') + ')'); await p.end('older progress');
}
console.log('2. no locked doors');
{
  const p = await device(); ok(await p.getByRole('link', { name: /BEGIN: ARRIVE/ }).count() === 1 && !(await p.getByRole('link', { name: /AN HOUR|TEN MINUTES/ }).count()), 'a beginner gets one clear first step');
  for (const L of content.lessons) { await p.go('#lesson-' + L.id); if (!(await p.locator('.secnav').count())) ok(false, L.id + ' does not open on the first day'); } ok(true, `all ${content.lessons.length} lessons open on the first day`);
  for (const t of ['py', 'auto', 'row']) { await p.go('#d-' + t); const x = await p.text(); ok(!/LOCKED|Opens (at|with)|Readable once/.test(x) && /START/.test(x), `district ${t}: exam, boss, quests and fragments are open`); await p.go('#exam-' + t); ok(await p.btn('BEGIN').count() === 1, `exam ${t} can be started`); }
  await p.end('first day');
}
console.log('3. ten minutes, an hour');
{
  const p = await device({ ls: { 'lime.v1': old } }); let t = await p.text(); ok(/TEN MINUTES/.test(t) && /AN HOUR: GO ON/.test(t) && /3\. Decisions and loops/.test(t), 'Home: both ways in, and the lesson he was in, not the first unfinished one');
  await p.getByRole('link', { name: /TEN MINUTES/ }).tap(); await p.waitForSelector('.rnd .pred'); let news = 0, seen = 0, tale = false;
  for (let i = 0; i < 8; i++) {
    await p.waitForFunction(n => new RegExp('QUESTION ' + n + ' OF 8').test(document.querySelector('.rnd').innerText), i + 1, { timeout: 40000 }); const q = await p.evaluate(() => { const r = __lime.round(), q = r.qs[r.i]; return { ty: q.ty, code: q.code, ans: q.code ? q.ans : q.ty === 'x' ? '' : __lime.qItem(q).item.ans }; }); seen++;
    if (q.ty === 'x') { await p.btn('COMPARE').tap(); await p.btn('I HAD IT').tap(); continue; }
    if (q.code) news++;
    if (!tale) { await p.fill('.rnd textarea', 'nonsense'); await p.btn('CHECK').tap(); await p.btn('LINE BY LINE').tap(); await p.waitForSelector('.tale li', { timeout: 40000 }); const said = await p.innerText('.talebox'); ok(/Then it prints/.test(said) && !/Prints /.test(said), 'a wrong prediction: the lines are told, the output is not', said.slice(0, 900)); tale = true; }
    await p.fill('.rnd textarea', q.ans); if (i === 4) { await p.again(); ok(await p.locator('.rnd textarea').inputValue() === q.ans, 'a refresh in the middle: same question, same half-typed answer'); }
    await p.btn('CHECK').tap(); await p.locator('.fb').getByRole('button', { name: /NEXT|SEE THE RESULT/ }).tap(); await p.waitForTimeout(150);
  }
  t = await p.text(); ok(/7 OF 8 RIGHT AT ONCE/.test(t) && /8 MORE/.test(t), 'the round ends with a result and eight more: ' + t.split('\n')[1]); ok(news > 0, `${news} of ${seen} were old programs with new numbers, answered by Python`);
  const s = await p.evaluate(() => [Object.keys(__lime.state().quiz).length, Object.keys(__lime.state().mix).length]); ok(s[0] === 2 && s[1] >= 6, 'kept in the progress: ' + s); await p.btn('8 MORE').tap(); await p.waitForSelector('.rnd .pred'); ok(true, 'and the next round starts'); 
  await p.go('#home'); await p.getByRole('link', { name: /AN HOUR/ }).tap(); await p.waitForTimeout(600); ok(/#lesson-py03$/.test(p.url()), 'an hour: into the lesson'); await p.end('ways in');
}
console.log('4. everything at a glance');
{
  const p = await device({ ls: { 'lime.v1': old } }); await p.go('#map'); ok(await p.locator('.gname').count() === content.lessons.length, 'every lesson is on it'); const small = await p.locator('.gcell:not(.off),.gname').evaluateAll(a => a.filter(x => x.getBoundingClientRect().height < 44).length); ok(!small, 'lines are 44 px high');
  await p.locator('.gcell[data-l="py02"][data-c="jobs"]').tap(); await p.waitForTimeout(200); ok(await p.locator('.gtask').count() === content.city.py02.jobs.length + content.city.py02.read.length, 'a press shows what is in it'); await p.again(); ok(await p.locator('.gcell.sel[data-l="py02"][data-c="jobs"]').count() === 1, 'and it is still open after a refresh');
  await p.locator('.gtask').first().tap(); await p.waitForTimeout(500); ok(/#lesson-py02$/.test(p.url()) && await p.locator('.pred.here,.ex.here').count() === 1, 'a task on it opens the lesson at that task');
  await p.go('#map'); await p.locator('.gname[data-l="py01"]').dispatchEvent('contextmenu'); await p.waitForTimeout(200); ok(await p.locator('#modal .menu button').count() === 4, 'hold or right click: the same four actions'); await p.locator('#modal .menu button', { hasText: 'CARDS' }).click(); await p.waitForTimeout(300); ok(/#cards$/.test(p.url()) && /LEFT/.test(await p.text()), 'its cards, all of them, any time');
  await p.go('#map'); await p.btn('SKILLS').tap(); ok(await p.locator('.gskill').count() === content.skills.length, 'the skills tab'); await p.locator('[data-k="for"]').tap(); await p.waitForTimeout(150); await p.btn('MIXED ROUND').tap(); await p.waitForSelector('.rnd .pred');
  ok(await p.evaluate(sk => __lime.round().qs.every(q => sk[q.k].includes('for')), content.sk), 'a round from one skill has only that skill'); await p.end('glance');
}
console.log('5. after a wrong answer');
{
  const p = await device({ ls: { 'lime.v1': old } }); await p.go('#lesson-py01'); const ex = p.locator('#ex-py01-average'); await ex.locator('textarea').fill('a = 4\nb = 8\nc = 15\nprint(a + b + c / 3)\n'); await p.btn('CHECK', ex).tap(); await p.waitForFunction(() => /checks? passed/.test(document.querySelector('#ex-py01-average').innerText), null, { timeout: 40000 });
  await p.btn('LINE BY LINE', ex).first().tap(); await p.waitForFunction(() => document.querySelectorAll('#ex-py01-average .tale li').length === 4, null, { timeout: 40000 }); const t = (await ex.innerText()).replace(/\s+/g, ' ');
  ok(/4 \+ 8 → 12/.test(t) && /15 \/ 3 → 5\.0/.test(t) && /12 \+ 5\.0 → 17\.0/.test(t), 'the sum is told in the order Python does it'); ok(!/\(a \+ b \+ c\) \/ 3/.test(t), 'the answer is not given away');
  await p.go('#lesson-py04'); const f = p.locator('#ex-py04-is-even'); await f.locator('textarea').fill('def is_even(n):\n    r = n % 2 == 0\n'); await p.btn('CHECK', f).tap(); await p.waitForFunction(() => /checks? passed/.test(document.querySelector('#ex-py04-is-even').innerText), null, { timeout: 40000 }); ok(/missing return/.test(await f.innerText()), 'a function without return is named as that');
  const w = await p.evaluate(() => ["Expected 3, got 3.0.", "Expected '3', got 3.", "Expected [1, 2, 3], got [1, 2].", "Expected 5, got 4.", "Expected 'Ab', got 'ab'.", "Expected [1, 2], got [2, 1]."].map(__lime.whyDiff)); ok(w.every(Boolean) && new Set(w).size === 6, 'six kinds of wrong get six different sentences'); 
  await p.locator('.prose .cell .stepbtn').first().tap(); await p.waitForSelector('.stp-code li.cur', { timeout: 40000 }); await p.locator('.stp button', { hasText: 'NEXT' }).tap(); ok(/just ran/.test(await p.innerText('.stp-note')), 'the step-through says in words what the last line did');
  await p.evaluate(() => history.back()); await p.waitForTimeout(500); ok(/#lesson-py04$/.test(p.url()) && await p.evaluate(() => document.getElementById('modal').hidden), 'the Back button closes the step-through and stays in the lesson'); await p.evaluate(() => history.back()); await p.waitForTimeout(500); ok(/#lesson-py01$/.test(p.url()), 'the next Back goes back'); await p.end('wrong answers');
}
console.log('6. what a refresh keeps');
{
  const p = await device({ ls: { 'lime.v1': old } }); await p.go('#lesson-py04'); const q = p.locator('.pred').first(); await q.locator('textarea').fill('half an answ'); await p.locator('.prose .cell textarea').first().fill('print("mine")');
  await p.locator('.pz .zone:not(.ans) .ln').first().tap(); const line = await p.locator('.pz .zone.ans .ln').first().innerText(); await p.locator('.worked button').first().tap(); const fold = p.locator('h2.sec', { hasText: 'PRACTICE' }); await fold.locator('.foldb').tap(); await p.again();
  ok(await p.locator('.pred').first().locator('textarea').inputValue() === 'half an answ', 'a half-typed prediction'); ok(await p.locator('.prose .cell textarea').first().inputValue() === 'print("mine")', 'an edited example'); ok(await p.locator('.pz .zone.ans .ln').first().innerText() === line, 'a half-ordered program'); ok(await p.locator('.wk-step').count() === 1, 'the step of a worked example');
  ok(await p.locator('h2.sec.shut', { hasText: 'PRACTICE' }).count() === 1 && !(await p.locator('.ex').first().isVisible()), 'a folded section'); await p.locator('.secnav button', { hasText: 'PRACTICE' }).tap(); await p.waitForTimeout(250); ok(true, 'its menu button still works'); await p.go('#index'); await p.fill('#view input[type=search]', 'loop'); await p.btn(/^ALL \d+/).tap(); await p.again(); ok(await p.inputValue('#view input[type=search]') === 'loop' && await p.locator('.seg [aria-pressed=true]', { hasText: 'ALL' }).count() === 1, 'the search and the filter in the Index'); await p.end('refresh');
}
console.log('7. a blank page whenever he wants');
{
  const p = await device({ time: '2026-12-20T10:00:00+03:00', ls: { 'lime.v1': { ...old, redo: {}, done: Object.fromEntries(Object.keys(old.done).map(k => [k, { t: at('2026-12-19'), n: 1 }])) } } }); await p.go('#redo'); await p.btn('ONE ANYWAY').tap(); await p.waitForTimeout(300); ok(await p.locator('.ex textarea').count() === 1, 'nothing due, one anyway'); const k = await p.locator('.ex').getAttribute('id'); await p.btn('A DIFFERENT ONE').tap(); await p.waitForTimeout(300); ok(await p.locator('.ex').getAttribute('id') !== k, 'or a different one'); await p.end('re-do');
}
console.log('8. Lamp Row');
{
  const p = await device(); await p.go('#lesson-row04'); const sol = content.lessons.find(L => L.id === 'row04').exercises.find(e => e.id === 'settle').solution, ex = p.locator('#ex-row04-settle'); await ex.locator('textarea').fill(sol); await p.btn('CHECK', ex).tap(); await p.waitForFunction(() => /Solved\./.test(document.querySelector('#ex-row04-settle').innerText), null, { timeout: 40000 }); ok(true, 'a tool is solved in the app');
  await p.btn('TO BENCH', ex).tap(); await p.waitForTimeout(500); ok(/#bench$/.test(p.url()) && (await p.locator('textarea.ta').first().inputValue()) === sol, 'and goes to the bench, to keep'); 
  await p.go('#d-row'); await p.locator('.qrow').first().locator('summary').tap(); await p.waitForTimeout(300); ok(await p.locator('.qrow .ex').count() === 1, 'a side quest opens under its line');
  const boss = p.locator('.ex', { hasText: 'Kitchen Almanac' }); await boss.locator('textarea').fill(content.districts.row.project.solution); await p.btn('CHECK', boss).tap(); await p.waitForFunction(() => /6 of 6 checks passed/.test(document.querySelector('#view').innerText), null, { timeout: 40000 }); ok(true, 'the Kitchen Almanac runs again'); await p.go('#archive-row'); ok(await p.locator('.arch').count() === 9, 'nine cards of real history'); await p.end('Lamp Row');
}
console.log('9. widths');
for (const [w, h] of [[360, 780], [412, 915], [1280, 800], [1920, 1080]]) { const p = await device({ w, h, ls: { 'lime.v1': old, 'lime.ui': { gsel: 'py02', gcol: 'practice' } } }); for (const r of ['#home', '#map', '#d-row', '#lesson-row07', '#quiz', '#redo', '#cards', '#index', '#me']) { await p.go(r); const x = await p.evaluate(() => document.documentElement.scrollWidth); if (x > w) ok(false, `${r} is ${x}px wide on ${w}`); } await p.end(w + ' px'); }
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); await b.close(); srv.close(); process.exit(bad ? 1 : 0);
