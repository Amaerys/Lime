// The logo at the top plays, the name goes home; and what SYNC says without a connection. On the built page: node source/tests/logo.mjs [folder for pictures]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs').catch(() => import('playwright'));
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'), shots = process.argv[2];
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.png': 'image/png' };
const server = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); const p = path.join(root, u.endsWith('/') ? u + 'index.html' : u); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
await new Promise(f => server.on('listening', f));
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log(c ? '  ok  ' : '  FAIL', m); }, url = `http://localhost:${server.address().port}/`, b = await chromium.launch();
const stage = 'html > svg[aria-hidden]';
for (const [w, h, touch, scheme] of [[360, 740, true, 'dark'], [412, 915, true, 'light'], [1280, 800, false, 'dark']]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, colorScheme: scheme, serviceWorkers: 'block', timezoneId: 'Asia/Riyadh' }); await c.route(/^https:/, r => r.abort());
  const p = await c.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => /^logo/.test(m.text()) && errs.push(m.text()));
  await p.goto(url); await p.waitForSelector('#view h1'); await p.waitForTimeout(400); console.log(`${w} px, ${scheme}`);
  const logo = p.locator('[data-lp="logo"]:visible').first(), name = p.locator('[data-lp="name"]:visible').first(), press = (l) => touch ? l.tap() : l.click();
  const tall = await p.evaluate(() => [...document.querySelectorAll('[data-lp]')].map(e => parseFloat(getComputedStyle(e, '::after').height))); ok(tall.every(x => x >= 44), 'both buttons are 44 px to press');
  await p.evaluate(() => { location.hash = '#map'; }); await p.waitForTimeout(400); const y = await p.evaluate(() => { scrollTo(0, 0); return document.querySelector('#view').getBoundingClientRect().top; });
  await press(logo); await p.waitForTimeout(250); ok(await p.locator(stage).count() === 1, 'it plays'); ok(/#map$/.test(p.url()), 'and stays on the page');
  await press(logo); await p.waitForTimeout(650); ok(await p.locator(stage).count() === 1, 'pressed twice: one act, from the start'); if (shots) await p.screenshot({ path: `${shots}/lime-${w}.png`, clip: { x: 0, y: 0, width: Math.min(w, 420), height: 150 } });
  ok(await p.evaluate((y) => document.querySelector('#view').getBoundingClientRect().top === y && document.documentElement.scrollWidth <= innerWidth, y), 'nothing on the page moves, nothing sideways');
  await p.waitForTimeout(1700); ok(await p.locator(stage).count() === 0 && await p.evaluate(() => getComputedStyle(document.querySelector('[data-lp="logo"] svg')).opacity) === '1', 'it ends, the logo is back');
  await press(logo); await p.waitForTimeout(100); await press(logo); await p.waitForTimeout(900); ok(await p.locator(stage).count() === 1, 'the fourth press plays too'); if (shots) await p.screenshot({ path: `${shots}/lime-${w}-4.png`, clip: { x: 0, y: 0, width: Math.min(w, 420), height: 150 } });
  await press(name); await p.waitForTimeout(400); ok(/#home$/.test(p.url()) && await p.locator(stage).count() === 0, 'the name goes home and ends the act');
  await p.evaluate(() => scrollTo(0, 400)); await p.waitForTimeout(200); await press(name); await p.waitForTimeout(1200); ok(await p.evaluate(() => scrollY) === 0, 'at home already: to the top');
  // half-typed answer
  await p.evaluate(() => { location.hash = '#lesson-py01'; }); await p.waitForTimeout(700); const box = p.locator('.ex textarea').first(); await box.scrollIntoViewIfNeeded(); await box.fill('print("half'); await p.waitForTimeout(150);
  await press(name); await p.waitForTimeout(400); ok(/#home$/.test(p.url()), 'from a lesson: home'); await p.goBack(); await p.waitForTimeout(800); ok(await p.locator('.ex textarea').first().inputValue() === 'print("half', 'the half-typed answer is still there');
  await p.emulateMedia({ reducedMotion: 'reduce' }); await p.evaluate(() => scrollTo(0, 0)); await press(logo); await p.waitForTimeout(80); ok(await p.locator(stage).count() === 0, 'reduced motion: nothing moves');
  ok(!errs.length, 'no errors ' + errs.slice(0, 2)); await c.close();
}
for (const on of [true, false]) {
  const c = await b.newContext({ viewport: { width: 390, height: 800 }, serviceWorkers: 'block' }); if (on) await c.addInitScript(() => localStorage.setItem('lime.gconn', '1')); const p = await c.newPage(); await p.goto(url); await p.waitForSelector('#chips button'); await p.waitForTimeout(1200);
  await c.setOffline(true); await p.waitForTimeout(300); await p.evaluate(() => document.querySelector('#chips button').click()); await p.waitForTimeout(400); const t = await p.evaluate(() => document.body.innerText);
  ok(on ? /syncs when you are back online/.test(t) : /Sign in when you are back online/.test(t), on ? 'offline with sync on: it says that it will sync' : 'offline and never signed in: it says to sign in later'); await c.close();
}
await b.close(); server.close(); console.log(bad ? `${bad} FAILED` : 'all fine'); process.exit(bad ? 1 : 0);
