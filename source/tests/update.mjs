// A new release while the server still hands out some old files: Lime stays whole, and takes the release when all of it is there.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), read = (f) => fs.readFileSync(path.join(root, f)), type = { '.js': 'text/javascript', '.html': 'text/html', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
let page = 'new', worker = 'new', bad = 0; const ok = (c, m, x = '') => { if (!c) bad++; console.log(c ? '  ok  ' : '  FAIL', m, c ? '' : x); }, sleep = (t) => new Promise(r => setTimeout(r, t));
const html = read('index.html').toString(), sw = read('sw.js').toString(), mark = /lime-release" content="(\w+)"/.exec(html)[1];
const older = { html: html.replace(mark, 'aaaaaaaaaa').replace('</title>', ' old</title>'), sw: sw.replace(mark, 'aaaaaaaaaa').replace(/VERSION = '([^']+)'/, "VERSION = '0.0.1-old'") };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? 'index.html' : u.slice(1), body = f === 'index.html' ? (page === 'new' ? html : older.html) : f === 'sw.js' ? (worker === 'new' ? sw : older.sw) : fs.existsSync(path.join(root, f)) ? read(f) : null;
  if (body === null) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': type[path.extname(f)] || 'text/plain' }); r.end(body); }).listen(0);
await new Promise(r => srv.on('listening', r)); const url = `http://localhost:${srv.address().port}/`, b = await chromium.launch(), ctx = await b.newContext({ viewport: { width: 412, height: 900 } }); await ctx.route(/^https/, r => r.abort());
const p = await ctx.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); const rel = () => p.evaluate(() => document.querySelector('meta[name=lime-release]').content), offered = () => p.evaluate(() => !document.getElementById('upd').hidden);
page = worker = 'old'; await p.goto(url); await p.evaluate(() => navigator.serviceWorker.ready); await sleep(500); await p.reload(); ok(await rel() === 'aaaaaaaaaa', 'the older release runs');
await p.evaluate(() => localStorage.setItem('lime.keepme', 'yes'));
worker = 'new'; await p.reload(); await sleep(5000); ok(!(await offered()) && await rel() === 'aaaaaaaaaa', 'new worker, old page still served: nothing is offered'); await p.reload(); await p.waitForSelector('#view h1'); ok(await rel() === 'aaaaaaaaaa', 'and Lime opens whole');
page = 'new'; for (let i = 0; i < 40 && !(await offered()); i++) await sleep(500); ok(await offered(), 'all of it there: the update is offered');
await Promise.all([p.waitForNavigation(), p.click('#upd')]); await p.waitForSelector('#view h1'); ok(await rel() === mark, 'one tap and it is the new one'); ok(await p.evaluate(() => localStorage.getItem('lime.keepme')) === 'yes', 'nothing saved is touched');
await sleep(1500); srv.closeAllConnections(); srv.close(); await p.goto(url); await p.waitForSelector('#view h1'); ok(await rel() === mark, 'and it opens without a connection'); ok(!errs.length, 'no errors', errs.join());
console.log(bad ? `\n${bad} FAILED` : '\nall passed'); await b.close(); srv.close(); process.exit(bad ? 1 : 0);
