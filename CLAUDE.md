# Lime: repair guide

For a helper who has never seen this app.

## 1. What it is
Lime teaches programming and computer science inside a story, the clockwork city Calx. The learner's Python runs in the page itself (Brython), so there is no server and it works offline. One owner uses it, on a phone and a Steam Deck. It lives at https://lime.citrusgrove.dev/ (Cloudflare Worker `lime`, repo Amaerys/lime). The id is `lime` everywhere; it never had another. Older texts call it part of the "Citrus" family: Citrus is the owner's hub app.

## 2. Map of the code
**The page at the repo root is BUILT. Edit `source/`, then run `sh source/make.sh`.**
- Built, never by hand: `index.html`, `sw.js`, `manifest.webmanifest`, `_headers`, `icons/`.
- By hand: `wrangler.jsonc`, `.assetsignore` (what Cloudflare must not serve), `vendor/brython/` (Brython 3.14.3, copied as it came).
- `source/app.html`: the whole app, sections marked `/* ===== name ===== */`. The version is `var APP = {... version:'x.y.z'}` near the top of its script. Main parts: state and backups, progress, spaced repetition, Python engine, stepper, editor, pages, "Citrus / Drive hub", boot.
- `source/runner.py`: runs and checks the learner's code, in the build (CPython) and in the app (Brython).
- `source/content/base-py.json`: the first district, FROZEN. `source/content/auto/`: the second district (`l*.py` lessons, `c*.py` city jobs, `district.py`, `fixtures.py` practice folders). `source/content/py/extras.py` adds to frozen lessons; `tracks.py` patches the districts. `source/dsl.py` holds the helpers lessons are written with.
- `source/build.py` checks every lesson and writes `out/content.json`; `assemble.py` puts content and runner into the page; `build_pwa.py` adds manifest, icons, service worker and `_headers`.
- `source/TESTS.md`: how to write exercise checks. Read it before touching a lesson.

## 3. Run it, test it, release it
```
sh source/make.sh                    # Python 3.11+ and Pillow; takes seconds; must say "all solutions pass, all starters fail"
python3 -m http.server 8080          # look at it: http://localhost:8080/
node source/tests/release.mjs        # the check before a release, on the built page; needs Playwright for Node
python3 source/tests/drive.py        # deeper checks (drive, learning, district, stepper, pages, trace_parity); need Playwright for Python
python3 source/bt.py                 # every exercise in real Brython; slow; after changes to lessons or runner.py
```
Release: raise `version` in `source/app.html`, run `make.sh` and `release.mjs`, commit source AND built files together, push `main`. Cloudflare Workers Builds deploys every push (no build step there). Check: the commit on GitHub has a green "Workers Builds" check, and https://lime.citrusgrove.dev/sw.js shows the new `VERSION`. Changes are listed in the commit messages (`git log`).
With nothing changed, `make.sh` must leave `git status` clean. If it does not, someone edited the built page by hand: carry that edit into `source/` first.
Go back: Cloudflare > Worker `lime` > Deployments > Rollback, or `git revert` and push.

## 4. Data
- localStorage `lime.v1`: all progress, one object (`blank()` in `app.html`; inside it says `v:2`). `done` (solved, key `lessonId:itemId`), `pred` (predictions), `read`, `cards` (reviews), `days` (work per day and device), `teach`, `notes`, `redo`, `exam`, `examBy`, `quiz`, `snip` (snippets), `help`, `seen`, `set` (settings, this device only), `epoch` (moves on with a reset).
- `lime.drafts`: unfinished code. `lime.dev`: this device's id. `lime.shifts`: the last shifts read. `lime.gids`, `lime.gconn`: Drive folder ids, connected or not. `lime.exam`, `lime.resume`, `lime.lpos`, `lime.editor`, `lime.layout`: small device things.
- Safety copies: `lime.v1.corrupt-<date>` (unreadable text, kept aside), `lime.v1.before-reset`.
- Drive: the folder tagged `citrusApp=lime`, with `state.json` (progress, merged, never replaced) and `status.json`.
- Citrus reads `status.json` (`buildStatus()`: `summary`, `due`, `asks`, `metrics`, `progress`, `actions`, `extra`). No study time is asked for unless the switch in Me is on. After two weeks unused it reports that it is resting. Links: `?from=citrus&do=review|lesson|redo|bench|map|index|me`.
- Reads from others: Opus's `shifts.json` (folder tagged `mandarin`, own days only) and Citrus's `plan.json`.
- Me > backup saves and opens one file (`saveBackupFile`, `readBackup`). Opening adds to what is there.

## 5. What must never change
- The keys and tag above, and the id of every lesson, exercise, prediction, card and term. Progress hangs on them. New items get new ids; a deleted id is never used again.
- `base-py.json`. The build reports "FROZEN ANSWER CHANGED" if one of its answers moves.
- The Google client id (`G.clientId`, shared by the family). Signing in is a full page: Google comes back to `https://lime.citrusgrove.dev/`, which must be under "Authorized redirect URIs". Never change the id: the Drive folders belong to it.
- The Google token stays in memory. The learner's own Python could read localStorage.
- No streaks or points sent to Citrus unless the owner switched them on; no nagging after time away.
- This repo is public: no personal data.

- The day's number of cards is a suggestion, never a wall: when the plan is done, `startReview(true)` gives ten more for as long as there are cards. `node source/tests/more.mjs`.

## 6. Known traps
- **`all(...)` and `any(...)` over a generator hide errors in Brython.** The build rejects them; write `all([...])`. Never compare a learner's value with `==` in a check; use `check_eq` or `eq`.
- **Cloudflare answers `/index.html` with a redirect.** A cached redirect cannot open a page, so the worker stores `./` only. Do not add `index.html` to `FILES` in `build_pwa.py`.
- A failed check stops `make.sh` (since 3.1.1; before that it went on without an error). The whole output of the check is in `source/out/build.log`.
- **The hub icon must be one simple emoji.** Citrus cuts icons after four units, and the lime emoji is longer (`HUB_ICON`).
- **A day Opus does not list is unknown, not free** (`dayLoad`).
- **Twin Drive folders**: the oldest folder and the newest file are the real ones; others are merged, then binned. A create is never sent twice blindly (`createOnce`).
- **The same page also runs as a claude.ai artifact** with its own store (`Cloud`); Google sign-in does not work there.
- The original lesson files of the first district are only in history, at commit 5e8827f.

## 7. If X breaks, look at Y
- **Will not sync:** the line on Home and in Me says why (`syncHealth`, `syncMessage`). Then `gSyncState`, `putJson`.
- **Asks for Google again:** the token is only in memory. Since 3.2.0 one sign-in counts for the whole family: `quiet.js` (inside `source/app.html` as `Quiet`, the same code in every app: change it everywhere or nowhere) asks the small service at `yuzu.citrusgrove.dev/api/google/suite` (Yuzu repo, `worker/suite.ts`) for the next hour's token, at each start and before the hour ends. If the service is away it tries a hidden frame, then the SIGN IN button at the top, as before. The one-line script in the head (`build_pwa.py`) hands the frame's answer over. `node --experimental-strip-types source/tests/signin.mjs` (needs jsdom, the hand-over folder and the Yuzu repo); `quiet.mjs` tests only the hidden frame.
- **Old version showing:** the yellow "UPDATE READY" button waits for a tap; it looks again each time the app is opened.
- **White page:** run `make.sh` and `release.mjs`; the browser console names the line in the built `index.html`, find the same text in `source/app.html`.
- **Python does not run:** `vendor/brython/` missing from the site, or `BRYTHON_BASE`. A loop that never ends is stopped by the runner on purpose.
- **Lost progress:** `lime.v1.corrupt-...` and `lime.v1.before-reset` on the device, then `state.json` in Drive (Drive keeps older versions for a while), then the backup file. Me > backup opens a backup file, copied progress text or a `state.json`.
- **Citrus shows nothing:** `gPushStatus`; it writes only after a good sync, at most every five minutes.
