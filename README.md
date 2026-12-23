# Lime

Learn programming and computer science in Calx, the Clockwork City.

Installable app: https://lime.citrusgrove.dev/ (Cloudflare Worker `lime`; every push to main goes live).

A static app with no server. Python runs in the page with Brython 3.14.3 (`vendor/brython`). Progress syncs through Google Drive, in the folder tagged `citrusApp = lime`, following the Citrus hub contract. Google sign-in opens a small window, so the shared Google client needs `https://lime.citrusgrove.dev` under "Authorized JavaScript origins", and `https://lime.citrusgrove.dev/` under "Authorized redirect URIs" (the hidden renewal, 3.1.1).

## Changing it

The site at the repo root is built. Change the files in `source/`, then:

```
sh source/make.sh     # checks every exercise and prediction, builds the page, copies it here
```

- `source/app.html`: the app itself, and its version number.
- `source/content/`: the lessons. `auto/` is the Conveyor Works (district 2). The first district is frozen in `base-py.json`; its original lesson files are in the history, at commit 5e8827f.
- `source/runner.py`: runs and checks the learner's code.
- `source/TESTS.md`: how to write exercise checks. `node source/tests/release.mjs` checks the built site before a release (first hour, offline, Drive, backup file, status for Citrus); it needs Playwright. The `.py` tests next to it need Playwright for Python.

Linked to Cloudflare on 23/12/2026. To check a release, open the latest commit on GitHub and look for the "Workers Builds" check.
