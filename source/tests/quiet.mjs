// Google again without a tap (quiet.js): a stale key is renewed in a hidden frame at the start; a "no" from Google leaves the tap as before.
// Google is imitated; made-up address only. Run after a build: node <this file>   (DIST=<folder> to look at another build)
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
// (the flag only lets the imitated Google send its frame back to localhost)
const browser = await chromium.launch({ args: ["--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests"] });
const seed = (p) => p.addInitScript(() => { if (parent === window) localStorage.setItem("lime.gconn", "1"); });
const key = (p) => p.evaluate(() => window.__lime.G.token);
async function start(answer) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block", timezoneId: "Asia/Riyadh" }), p = await ctx.newPage(), errors = []; let asked = 0, last = null, api = 0;
  p.on("pageerror", (e) => errors.push(e.message));
  await ctx.route((u) => u.hostname !== "localhost", (r) => {
    const u = r.request().url();
    if (/accounts\.google\.com\/o\/oauth2\/v2\/auth/.test(u)) { asked++; last = new URL(u).searchParams; const back = answer(last); return r.fulfill({ status: 200, contentType: "text/html", body: `<script>location.replace(${JSON.stringify(last.get("redirect_uri") + "#" + back)})</script>` }); }
    if (/www\.googleapis\.com/.test(u)) { if (/Bearer fresh/.test(r.request().headers().authorization || "")) api++; return r.fulfill({ status: 200, contentType: "application/json", body: '{"files":[],"items":[],"user":{"emailAddress":"someone@example.com"},"email":"someone@example.com"}' }); }
    return /fonts/.test(u) ? r.fulfill({ status: 200, contentType: "text/css", body: "" }) : r.abort();
  });
  await seed(p); await p.goto(url); for (let i = 0; i < 40 && !asked; i++) await sleep(250); await sleep(2500);
  return { p, ctx, errors, asked: () => asked, last: () => last, api: () => api };
}
console.log("Google says yes");
{ const t = await start((q) => new URLSearchParams({ access_token: "fresh", expires_in: "3599", state: q.get("state"), scope: q.get("scope") }));
  check(t.asked() === 1 && t.last().get("prompt") === "none", `asked once, with no screen (${t.asked()})`);
  check(await key(t.p) === "fresh", "the new key is kept"); check(t.api() > 0, "and used: it syncs by itself");
  check(!t.p.frames().some((f) => /access_token/.test(f.url())) && !/access_token/.test(t.p.url()), "the hidden frame is gone and nothing is in the address");
  check(!t.errors.length, `no page errors ${t.errors.slice(0, 2).join(" | ")}`); await t.ctx.close(); }
console.log("Google says no");
{ const t = await start((q) => new URLSearchParams({ error: "interaction_required", state: q.get("state") }));
  check(await key(t.p) !== "fresh" && t.api() === 0, "no key, and nothing sent"); await sleep(3000); check(t.asked() === 1, "and it does not keep asking Google"); check(!t.errors.length, `no page errors ${t.errors.slice(0, 2).join(" | ")}`); await t.ctx.close(); }
console.log("an answer to somebody else's question");
{ const t = await start((q) => new URLSearchParams({ access_token: "evil", expires_in: "3599", state: "x", scope: q.get("scope") })); check(await key(t.p) !== "evil", "is refused"); await t.ctx.close(); }
await browser.close(); srv.close(); console.log(bad ? `\n${bad} FAILED` : "\nall passed"); process.exit(bad ? 1 : 0);
