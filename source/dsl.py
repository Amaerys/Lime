"""Lime content DSL (3.0). Produces the same JSON shapes the app reads (see content/base-py.json, the Python
district frozen from 2.2.1). Every item has a stable id: progress is stored under it, so never renumber.

Lesson blocks: H (heading), P (paragraph), CODE (runnable example), NOTE(kind, text) with kind model|trap|tip|deep,
WORKED (a worked example revealed one step at a time), WALK (a guided step-through with NIT's notes per line).
"""
import textwrap


def _t(x):
    return textwrap.dedent(x).strip("\n")


def H(x):
    return {"t": "h", "x": x.strip()}


def P(x):
    return {"t": "p", "x": _t(x)}


def CODE(x, files=None):
    b = {"t": "code", "x": _t(x)}
    if files:
        b["files"] = files
    return b


def NOTE(kind, x):
    assert kind in ("model", "trap", "tip", "deep"), kind
    return {"t": "note", "k": kind, "x": _t(x)}


def WORKED(id, title, problem, steps, files=None):
    """A worked example: the problem, then steps [(explanation, code_so_far)] revealed one at a time.
    The last step's code is the full solution and must run without error."""
    b = {"t": "worked", "id": id, "title": title, "x": _t(problem),
         "steps": [{"why": _t(w), "code": _t(c)} for w, c in steps]}
    if files:
        b["files"] = files
    return b


def WALK(id, title, code, notes, ask=None, files=None):
    """A guided step-through: NIT's note for a line is shown whenever the stepper stops on it.
    notes: {line_number: text}. ask: optional predict-then-step puzzles [(line, var, question)]:
    the stepper pauses the FIRST time it reaches `line` and asks for the value of `var` there."""
    b = {"t": "walk", "id": id, "title": title, "x": _t(code), "notes": {str(k): _t(v) for k, v in notes.items()}}
    if ask:
        b["ask"] = [{"line": l, "var": v, "q": _t(q)} for l, v, q in ask]
    if files:
        b["files"] = files
    return b


def EX(id, title, prompt, starter, tests, hint, solution, kind="write", files=None):
    assert kind in ("write", "fix")
    e = {"id": id, "title": title, "kind": kind, "prompt": _t(prompt),
         "starter": _t(starter) + "\n", "tests": _t(tests) + "\n",
         "hint": _t(hint), "solution": _t(solution) + "\n"}
    if files:
        e["files"] = files
    return e


def PRED(code, why, traps=None, id=None, files=None):
    p = {"code": _t(code), "why": _t(why), "id": id}
    if traps:
        p["traps"] = {k: _t(v) for k, v in traps.items()}
    if files:
        p["files"] = files
    return p


def CARD(front, back, id):
    return {"f": _t(front), "b": _t(back), "id": id}


def lesson(id, track, n, title, minutes, summary, goals, blocks, exercises, predict, cards, cheat=None):
    for i, p in enumerate(predict):
        p["id"] = p.get("id") or "p%d" % i
    L = {"id": id, "track": track, "n": n, "title": title, "minutes": minutes,
         "summary": _t(summary), "goals": goals, "blocks": blocks,
         "exercises": exercises, "predict": predict, "cards": cards}
    if cheat:
        L["cheat"] = [[_t(a), _t(b)] for a, b in cheat]
    return L


def JOB(role, *a, **k):
    assert role in ("story", "repair", "quest", "project")
    after = k.pop("after", None)
    e = EX(*a, **k)
    e["role"] = role
    if after:
        e["after"] = after
    return e


def READ(id, title, code, why, files=None):
    r = {"id": id, "title": title, "code": _t(code), "why": _t(why)}
    if files:
        r["files"] = files
    return r


def PARSONS(id, title, prompt, lines, tests, distractors=(), hint="", files=None):
    p = {"id": id, "title": title, "prompt": _t(prompt), "lines": list(lines),
         "distractors": list(distractors), "tests": _t(tests) + "\n", "hint": _t(hint)}
    if files:
        p["files"] = files
    return p


def TEACH(prompt, model, points):
    return {"prompt": _t(prompt), "model": _t(model), "points": list(points)}


def TERM(term, definition, ex="", mistake="", card=True, q=None, id=None):
    t = {"term": term, "def": _t(definition), "ex": _t(ex), "mistake": _t(mistake), "card": card, "id": id}
    if q:
        t["q"] = _t(q)
    return t


def city(lesson_id, opener, scene, jobs, read, parsons, teach, terms, nit_right):
    return {"lesson": lesson_id, "opener": _t(opener), "scene": _t(scene), "jobs": jobs, "read": read,
            "parsons": parsons, "teach": teach, "terms": terms, "nit_right": list(nit_right)}


def ARCHIVE(id, year, title, text, source, lesson):
    return {"id": id, "year": year, "title": title, "text": _t(text), "source": _t(source), "lesson": lesson}


def XITEM(id, code, why, files=None):
    x = {"code": _t(code), "why": _t(why), "id": id}
    if files:
        x["files"] = files
    return x


def EXAMSLOT(lesson, *items):
    assert len(items) >= 2
    return {"lesson": lesson, "items": list(items)}


def MERIDIAN(lesson, id, title, code, why):
    return {"id": id, "title": title, "code": _t(code), "why": _t(why), "lesson": lesson}


def district(track, opener, ending, archive, quests, exam, project, meridian):
    return {"track": track, "opener": [_t(x) for x in opener], "ending": [_t(x) for x in ending],
            "archive": archive, "quests": quests, "exam": exam, "project": project, "meridian": meridian}
