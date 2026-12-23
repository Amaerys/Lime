"""Lime 3.0 build: merge the frozen Python district (content/base-py.json) with the DSL modules, validate every
runnable thing in CPython with the real runner, and write out/content.json + out/expected.json (for bt.py).

Checks: every solution passes its tests and every starter fails; predictions and exam/read/meridian answers are
computed (and, for the frozen base, must still match); no trap equals its answer; Parsons solutions pass and no decoy
can replace a real line; worked examples and walkthroughs run without error and their notes point at real lines;
ids are unique; files fixtures exist; no all()/any() over a generator (Brython swallows errors there).
"""
import ast, glob, json, os, re, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runner import run_code, trace_code  # noqa: E402

problems = []
expected = []
_GEN_IN_ALL = re.compile(r"\b(all|any)\(\s*(?!\[)[^\n]*?\sfor\s")

base = json.load(open(os.path.join(HERE, "content", "base-py.json")))
lessons = list(base["lessons"])
cities = dict(base["city"])
districts = dict(base["districts"])
tracks = list(base["tracks"])
fixtures = {}
frozen = {L["id"] for L in lessons}


def mods(pattern):
    return [runpy.run_path(p) for p in sorted(glob.glob(os.path.join(HERE, "content", pattern)))]


for m in mods("*/fixtures.py"):
    for k, v in m["FIXTURES"].items():
        assert k not in fixtures, k
        fixtures[k] = v
for m in mods("*/l*.py"):
    lessons.append(m["LESSON"])
for m in mods("*/c*.py"):
    C = m["CITY"]
    cities[C["lesson"]] = C
# every runnable item in a track that teaches files runs on a practice folder: its own, or an empty one ("blank"),
# so nothing a lesson does can touch the real disk (here at build time, or in the app)
FILE_TRACKS = {"auto"}
fixtures.setdefault("blank", {})


def default_files(L):
    if L["track"] not in FILE_TRACKS:
        return
    items = [b for b in L["blocks"] if b["t"] in ("code", "walk", "worked")] + L["exercises"] + L["predict"]
    C = cities.get(L["id"])
    if C:
        items += C["jobs"] + C["read"] + C["parsons"]
    for x in items:
        x.setdefault("files", "blank")


for m in mods("*/district.py"):
    D = m["DISTRICT"]
    districts[D["track"]] = D
for m in mods("tracks.py"):
    for tid, patch in m["TRACK_PATCH"].items():
        t = [x for x in tracks if x["id"] == tid][0]
        t.update(patch)
    for after, t in m.get("NEW_TRACKS", []):
        assert t["id"] not in [x["id"] for x in tracks], t["id"]
        tracks.insert([x["id"] for x in tracks].index(after) + 1, t)
for m in mods("*/extras.py"):
    # extras for existing lessons: blocks inserted after a heading, and cheat sheets
    for lid, ex in m["EXTRAS"].items():
        L = [x for x in lessons if x["id"] == lid][0]
        for after, blocks in ex.get("insert", []):
            idx = [i for i, b in enumerate(L["blocks"]) if b["t"] == "h" and b["x"] == after]
            if not idx:
                problems.append("EXTRAS %s: no heading %r" % (lid, after))
                continue
            i = idx[0] + 1
            while i < len(L["blocks"]) and L["blocks"][i]["t"] != "h":
                i += 1
            L["blocks"][i:i] = blocks
        if ex.get("cheat"):
            L["cheat"] = ex["cheat"]


for L in lessons:
    default_files(L)
for D in districts.values():
    if D["track"] in FILE_TRACKS:
        for x in D["quests"] + [D["project"]] + D["meridian"] + [it for s in D["exam"] for it in s["items"]]:
            x.setdefault("files", "blank")


def lint(key, code):
    if _GEN_IN_ALL.search(code or ""):
        problems.append("all()/any() over a generator in %s (Brython swallows errors there; use a list)" % key)


def files_of(key, item):
    f = item.get("files")
    if f is None:
        return None
    if isinstance(f, str):
        if f not in fixtures:
            problems.append("UNKNOWN FIXTURE %r in %s" % (f, key))
            return None
        return fixtures[f]
    return f


def check_ex(key, ex):
    fl = files_of(key, ex)
    fj = json.dumps(fl) if fl is not None else None
    lint(key, ex["solution"]); lint(key, ex["tests"])
    sol = json.loads(run_code(ex["solution"], ex["tests"], fj))
    if sol["error"] or not sol["results"] or not all([r["ok"] for r in sol["results"]]):
        problems.append("SOLUTION FAILS %s: %s" % (key, json.dumps(sol)[:700]))
    st = json.loads(run_code(ex["starter"], ex["tests"], fj))
    if not st["error"] and st["results"] and all([r["ok"] for r in st["results"]]):
        problems.append("STARTER ALREADY PASSES %s" % key)
    expected.append({"k": key, "kind": "ex", "code": ex["solution"], "tests": ex["tests"], "files": fl})


def run_pred(key, p, must_match=False):
    fl = files_of(key, p)
    lint(key, p["code"])
    r = json.loads(run_code(p["code"], "", json.dumps(fl) if fl is not None else None))
    if r["error"]:
        problems.append("PREDICT ERRORS %s %s" % (key, r["error"]))
    ans = r["out"].rstrip("\n")
    if must_match and p.get("ans") is not None and p["ans"] != ans:
        problems.append("FROZEN ANSWER CHANGED %s: %r -> %r" % (key, p["ans"], ans))
    p["ans"] = ans
    for t in (p.get("traps") or {}):
        if t.strip() == ans.strip():
            problems.append("TRAP EQUALS ANSWER %s" % key)
    expected.append({"k": key, "kind": "pred", "code": p["code"], "out": r["out"], "err": r["error"], "files": fl})


def ids_unique(where, items, field="id"):
    seen = set()
    for x in items:
        i = x.get(field)
        if not i:
            problems.append("MISSING ID in %s: %s" % (where, json.dumps(x)[:120]))
        elif i in seen:
            problems.append("DUPLICATE ID %s in %s" % (i, where))
        seen.add(i)


lesson_ids = set()
for L in lessons:
    lid = L["id"]
    if lid in lesson_ids:
        problems.append("DUPLICATE LESSON %s" % lid)
    lesson_ids.add(lid)
    keep = lid in frozen
    ids_unique(lid + " exercises", L["exercises"])
    ids_unique(lid + " predict", L["predict"])
    ids_unique(lid + " cards", L["cards"])
    for ex in L["exercises"]:
        check_ex("%s:%s" % (lid, ex["id"]), ex)
    bi = 0
    for b in L["blocks"]:
        if b["t"] == "code":
            fl = files_of(lid, b)
            lint(lid, b["x"])
            r = json.loads(run_code(b["x"], "", json.dumps(fl) if fl is not None else None))
            expected.append({"k": "%s:b%d" % (lid, bi), "kind": "block", "code": b["x"], "out": r["out"], "err": r["error"], "files": fl})
            bi += 1
        elif b["t"] == "worked":
            fl = files_of(lid, b)
            last = b["steps"][-1]["code"]
            r = json.loads(run_code(last, "", json.dumps(fl) if fl is not None else None))
            if r["error"]:
                problems.append("WORKED EXAMPLE ERRORS %s:%s %s" % (lid, b["id"], r["error"]))
            b["out"] = r["out"]
            expected.append({"k": "%s:%s" % (lid, b["id"]), "kind": "block", "code": last, "out": r["out"], "err": r["error"], "files": fl})
        elif b["t"] == "walk":
            fl = files_of(lid, b)
            r = json.loads(trace_code(b["x"], "", "", json.dumps(fl) if fl is not None else None))
            if r["error"] or not r["traced"]:
                problems.append("WALKTHROUGH FAILS %s:%s %s" % (lid, b["id"], r["error"]))
            lines = {s["l"] for s in r["steps"]}
            for ln in b["notes"]:
                if int(ln) not in lines:
                    problems.append("WALK NOTE ON A LINE THE STEPPER NEVER STOPS AT %s:%s line %s" % (lid, b["id"], ln))
            for a in b.get("ask", []):
                hits = [s for s in r["steps"] if s["l"] == a["line"]]
                if not hits or a["var"] not in hits[0]["f"][-1][2]:
                    problems.append("WALK ASK %s:%s line %d: %s is not set there yet" % (lid, b["id"], a["line"], a["var"]))
            expected.append({"k": "%s:%s" % (lid, b["id"]), "kind": "trace", "code": b["x"], "steps": len(r["steps"]), "files": fl})
    for p in L["predict"]:
        run_pred("%s:%s" % (lid, p["id"]), p, keep)

for lid, C in cities.items():
    if lid not in lesson_ids:
        problems.append("CITY FOR UNKNOWN LESSON %s" % lid)
        continue
    L = [x for x in lessons if x["id"] == lid][0]
    core = {e["id"] for e in L["exercises"]}
    keep = lid in frozen
    ids_unique(lid + " jobs", C["jobs"])
    ids_unique(lid + " terms", C["terms"])
    for j in C["jobs"]:
        if j["id"] in core:
            problems.append("JOB ID CLASHES WITH EXERCISE %s:%s" % (lid, j["id"]))
        check_ex("%s:%s" % (lid, j["id"]), j)
    for r in C["read"]:
        run_pred("%s:%s" % (lid, r["id"]), r, keep)
    for p in C["parsons"]:
        fl = files_of(lid, p)
        fj = json.dumps(fl) if fl is not None else None
        sol = "\n".join(p["lines"]) + "\n"
        r = json.loads(run_code(sol, p["tests"], fj))
        if r["error"] or not r["results"] or not all([x["ok"] for x in r["results"]]):
            problems.append("PARSONS FAILS %s:%s %s" % (lid, p["id"], json.dumps(r)[:400]))
        for d in p["distractors"]:
            for i in range(len(p["lines"])):
                alt = p["lines"][:i] + [d] + p["lines"][i + 1:]
                r2 = json.loads(run_code("\n".join(alt) + "\n", p["tests"], fj))
                if not r2["error"] and r2["results"] and all([x["ok"] for x in r2["results"]]):
                    problems.append("PARSONS DECOY WORKS %s:%s %r at %d" % (lid, p["id"], d, i))
        expected.append({"k": "%s:%s" % (lid, p["id"]), "kind": "ex", "code": sol, "tests": p["tests"], "files": fl})

for t, D in districts.items():
    keep = t == "py"
    ids_unique(t + " quests", D["quests"])
    ids_unique(t + " archive", D["archive"])
    ids_unique(t + " meridian", D["meridian"])
    for q in D["quests"]:
        if q.get("after") and q["after"] not in lesson_ids:
            problems.append("QUEST AFTER UNKNOWN LESSON %s:%s" % (t, q["id"]))
        check_ex("%s:%s" % (t, q["id"]), q)
    check_ex("%s:%s" % (t, D["project"]["id"]), D["project"])
    xids = []
    for slot in D["exam"]:
        if slot["lesson"] not in lesson_ids:
            problems.append("EXAM SLOT FOR UNKNOWN LESSON %s %s" % (t, slot["lesson"]))
        for it in slot["items"]:
            xids.append({"id": it["id"]})
            run_pred("%s:%s" % (t, it["id"]), it, keep)
    ids_unique(t + " exam", xids)
    for mm in D["meridian"]:
        run_pred("%s:%s" % (t, mm["id"]), mm, keep)
    for a in D["archive"]:
        if a.get("lesson") and a["lesson"] not in lesson_ids:
            problems.append("ARCHIVE FOR UNKNOWN LESSON %s:%s" % (t, a["id"]))


# ---- which skills each item trains (content/skills.py), read from the program itself ----
class Uses:
    def __init__(self, code):
        self.t = ast.parse(code)
        self.n = list(ast.walk(self.t))
        self.kinds = {type(x).__name__ for x in self.n}
        self.calls = set()
        for x in self.n:
            if isinstance(x, ast.Call):
                self.calls.add(x.func.id if isinstance(x.func, ast.Name) else getattr(x.func, "attr", ""))

    def node(self, *k):
        return bool(self.kinds & set(k))

    op = node

    def call(self, *k):
        return bool(self.calls & set(k))

    def name(self, *k):
        return any([isinstance(x, ast.Name) and x.id in k for x in self.n])

    def kw(self, fn, arg):
        return any([isinstance(x, ast.Call) and getattr(x.func, "id", "") == fn and arg in [w.arg for w in x.keywords] for x in self.n])

    def only(self, fn):
        return self.calls == {fn} and not self.node("For", "While", "If", "BinOp", "FunctionDef", "JoinedStr", "Subscript")

    def spec(self, mark):
        return any([isinstance(x, ast.FormattedValue) and x.format_spec and mark in ast.unparse(x.format_spec) for x in self.n])

    def index(self):
        return any([isinstance(x, ast.Subscript) and isinstance(x.slice, (ast.Constant, ast.UnaryOp)) and isinstance(getattr(x.slice, "value", 0), int) for x in self.n])

    def recursive(self):
        return any([isinstance(f, ast.FunctionDef) and any([isinstance(c, ast.Call) and getattr(c.func, "id", "") == f.name for c in ast.walk(f)]) for f in self.n])

    def unpack(self):
        return any([isinstance(x, ast.Tuple) and isinstance(x.ctx, ast.Store) for x in self.n])

    def alias(self):
        names = {x.targets[0].id for x in self.n if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name) and isinstance(x.value, (ast.List, ast.Dict))}
        return any([isinstance(x, ast.Assign) and isinstance(x.value, ast.Name) and x.value.id in names for x in self.n])


SK = runpy.run_path(os.path.join(HERE, "content", "skills.py"))["SKILLS"]
sk = {}


def mark(key, code):
    u = Uses(code)
    sk[key] = [s[0] for s in SK if s[4](u)]


for L in lessons:
    lid, C = L["id"], cities.get(L["id"], {})
    for e in L["exercises"]:
        mark("%s:%s" % (lid, e["id"]), e["solution"])
    for p in L["predict"]:
        mark("%s:%s" % (lid, p["id"]), p["code"])
    for j in C.get("jobs", []):
        mark("%s:job:%s" % (lid, j["id"]), j["solution"])
    for r in C.get("read", []):
        mark("%s:read:%s" % (lid, r["id"]), r["code"])
    for z in C.get("parsons", []):
        mark("%s:par:%s" % (lid, z["id"]), "\n".join(z["lines"]))
for t, D in districts.items():
    for q in D["quests"]:
        mark("%s:quest:%s" % (t, q["id"]), q["solution"])
    for mm in D["meridian"]:
        mark("%s:meridian:%s" % (t, mm["id"]), mm["code"])
for s in SK:
    if s[2] not in lesson_ids:
        problems.append("SKILL %s: unknown lesson %s" % (s[0], s[2]))
    if len([k for k in sk if s[0] in sk[k]]) < 3:
        problems.append("SKILL %s: fewer than 3 items train it" % s[0])
skills = [{"id": s[0], "name": s[1], "lesson": s[2], "x": s[3]} for s in SK]

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
with open(os.path.join(HERE, "out", "content.json"), "w") as f:
    json.dump({"skills": skills, "sk": sk, "lessons": lessons, "tracks": tracks, "city": cities, "districts": districts, "fixtures": fixtures}, f, ensure_ascii=False)
with open(os.path.join(HERE, "out", "expected.json"), "w") as f:
    json.dump(expected, f, ensure_ascii=False)

by = {}
for L in lessons:
    by.setdefault(L["track"], []).append(L)
for t, ls in by.items():
    print("%-5s lessons %d  exercises %d  predictions %d  cards %d  city jobs %d  terms %d" % (
        t, len(ls), sum(len(L["exercises"]) for L in ls), sum(len(L["predict"]) for L in ls), sum(len(L["cards"]) for L in ls),
        sum(len(cities[L["id"]]["jobs"]) for L in ls if L["id"] in cities), sum(len(cities[L["id"]]["terms"]) for L in ls if L["id"] in cities)))
print("skills:", ", ".join("%s %d" % (s[0], len([k for k in sk if s[0] in sk[k]])) for s in SK))
print("checked items:", len(expected))
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("all solutions pass, all starters fail, predictions computed")
