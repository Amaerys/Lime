// Cards: the day's plan is a suggestion, never a wall. When it is done, ten more at a time, for as long as there are cards.
// Run after make.sh: node source/tests/more.mjs
const { chromium } = await import("/opt/npm-tools/node_modules/playwright/index.mjs").catch(() => import("playwright"));
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const dist = path.resolve(path.dirname(fileURLToPath(import.meta.url)), process.env.DIST ? process.cwd() : ".", process.env.DIST || "../..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".webmanifest": "application/manifest+json" };
const srv = http.createServer((q, r) => { let p = decodeURIComponent(new URL(q.url, "http://x").pathname); if (p.endsWith("/")) p += "index.html"; const f = path.join(dist, p); if (!f.startsWith(dist) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0);
const url = `http://localhost:${srv.address().port}/`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let bad = 0; const check = (ok, name) => { if (!ok) bad++; console.log(`  ${ok ? "✓" : "✗"} ${name}`); };
const browser = await chromium.launch(), p = await (await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" })).newPage(), errs = [];
p.on("pageerror", (e) => errs.push(e.message)); await p.route((u) => u.hostname !== "localhost", (r) => r.abort()); await p.goto(url); await p.waitForFunction(() => window.__lime);
const n = await p.evaluate(() => { const L = __lime.LESSONS[0], s = __lime.state(); s.read[L.id] = Date.now(); s.set.newPerDay = 2; for (const e of L.exercises) s.done[`${L.id}:${e.id}`] = { at: Date.now() }; L.predict.forEach((x, i) => { s.pred[`${L.id}:${x.id || 'p' + i}`] = { ok: true, at: Date.now() }; }); const c = __lime.CITY?.[L.id] || {}; for (const x of c.jobs || []) s.done[`${L.id}:job:${x.id}`] = { at: Date.now() }; s.cards = {}; __lime.setState(s); return __lime.cardList().length; });
console.log("  cards unlocked:", n);
await p.evaluate(() => { location.hash = "#cards"; }); await sleep(500);
const rateAll = async () => { let k = 0; while (k < 40) { const f = p.locator("main button", { hasText: /^(FLIP|SHOW ANSWER|SHOW)/ }).first(); if (!(await f.count())) break; await f.click(); await p.locator("main button", { hasText: /^GOOD/ }).first().click(); k++; await sleep(60); } return k; };
if (n > 12) {
  await p.getByRole("button", { name: "START REVIEW" }).click(); check(await rateAll() === 2, "today's plan: two new cards");
  const more = p.getByRole("button", { name: /MORE$/ }); check(await more.count() === 1, "then it offers ten more"); await more.click(); check(await rateAll() === 10, "ten more cards"); check(await p.getByRole("button", { name: /MORE$/ }).count() === 1, "and ten more after that");
  await p.evaluate(() => { location.hash = "#home"; }); await sleep(300); await p.evaluate(() => { location.hash = "#cards"; }); await sleep(300); check(await p.getByRole("button", { name: /MORE$/ }).count() === 1, "also when you come back later the same day");
} else check(false, "the made-up progress unlocks cards");
check(!errs.length, `no page errors ${errs.join(" | ")}`);
await browser.close(); srv.close(); console.log(bad ? `\n${bad} FAILED` : "\nall passed"); process.exit(bad ? 1 : 0);
