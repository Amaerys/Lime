"""Lime runner: runs student code and checks it. Works in Brython (browser) and CPython (build-time validation).

run_code(code, tests) -> JSON string with:
  out      what the program printed (str, capped at 20,000 chars)
  error    one line, "ErrorType: message  (line N)", or null      (stable: the UI's explainer parses it)
  etype    the error type name, e.g. "ZeroDivisionError", or null
  eline    the line number in the learner's code, or null
  trace    a short real-style traceback using only frames from the learner's code, or null
  notes    list of short notes (time.sleep skipped, sys.exit used, engine differences), may be empty
  results  list of {label, ok, hint, detail} from the tests

No `re` on learner source (Brython's re breaks on emoji); a small hand-written lexer does the source work.
"""
import sys, time, builtins
from io import StringIO

try:
    from browser import window
except Exception:
    window = None

BRYTHON = str(getattr(getattr(sys, "implementation", None), "name", "")).lower() == "brython" or sys.platform == "brython"
MAX_ITERS = 2000000
BUDGET = 6.0
FILENAME = "student"

# ---- captured at import, so learner code that reassigns builtins cannot change grading ----
_bool, _str, _repr, _isinstance, _type, _len = bool, str, repr, isinstance, type, len
_list, _dict, _tuple, _set, _int, _float = list, dict, tuple, set, int, float
_callable, _getattr, _setattr, _hasattr, _delattr = callable, getattr, setattr, hasattr, delattr
_exec, _compile, _iter, _next, _range, _sorted, _min = exec, compile, iter, next, range, sorted, min
_BaseException, _KeyError, _SyntaxError, _SystemExit = BaseException, KeyError, SyntaxError, SystemExit
_Exception, _RuntimeError, _StopIteration = Exception, RuntimeError, StopIteration
_time = time.time
_sleep = time.sleep
_StringIO = StringIO
_BUILTINS = _dict(builtins.__dict__)
_RLIMIT = sys.getrecursionlimit()
_STDOUT, _STDERR = sys.stdout, sys.stderr
_BLOCKED_MODS = ("browser", "javascript")


class _Note(Exception):
    """A plain message for the learner (shown without an 'ErrorType:' prefix)."""


def _safe_repr(v, limit=200):
    try:
        r = _repr(v)
        if _type(r) is not _str:
            r = "<unprintable value>"
    except _BaseException:
        r = "<unprintable value>"
    return r if _len(r) <= limit else r[:limit - 3] + "..."


# ================= JSON (own serializer: learner code cannot patch it) =================
def _jstr(s):
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    for c in _range(32):
        ch = chr(c)
        if ch in s:
            s = s.replace(ch, "\\u%04x" % c)
    for ch in ("\u2028", "\u2029"):
        if ch in s:
            s = s.replace(ch, "\\u%04x" % ord(ch))
    return '"' + s + '"'


def _jdump(v):
    t = _type(v)
    if v is None:
        return "null"
    if t is _bool:
        return "true" if v else "false"
    if t is _int:
        return _str(v)
    if t is _float:
        return _repr(v)
    if t is _str:
        return _jstr(v)
    if t is _list or t is _tuple:
        return "[" + ", ".join([_jdump(x) for x in v]) + "]"
    if t is _dict:
        return "{" + ", ".join([_jstr(_str(k)) + ": " + _jdump(x) for k, x in v.items()]) + "}"
    return _jstr(_safe_repr(v))


# ================= lexer (no re; handles strings, f-strings, comments, brackets) =================
_PREFIXES = ("r", "u", "b", "f", "t", "br", "rb", "fr", "rf", "tr", "rt")
_OPEN = "([{"
_CLOSE = ")]}"


def _is_name_char(ch):
    return ch == "_" or ch.isalnum() or (ord(ch) > 127 and ch.isidentifier())


class _Lex:
    """Tokens: (kind, start, end, line, text). kind: name, num, str, op, nl (logical line end at depth 0).
    Also: logical lines [(line, indent_str, first_tok, last_tok)], comments [(start, end)], error (cls, msg, line)."""

    def __init__(self, src):
        self.s = _list(src)
        self.toks = []
        self.lines = []
        self.comments = []
        self.error = None
        self.depth_open = []  # stack of (char, line)
        try:
            self._run()
        except _Note:
            pass

    def _err(self, cls, msg, line):
        if self.error is None:
            self.error = (cls, msg, line)
        raise _Note("lex")

    def _string(self, i, line, prefix):
        """i at the opening quote. Returns (end_index, end_line)."""
        s = self.s
        n = _len(s)
        q = s[i]
        triple = i + 2 < n and s[i + 1] == q and s[i + 2] == q
        start_line = line
        fmode = "f" in prefix or "t" in prefix
        j = i + (3 if triple else 1)
        while True:
            if j >= n:
                if triple:
                    end_line = line - 1 if n and s[n - 1] == "\n" else line
                    self._err("SyntaxError", "unterminated triple-quoted string literal (detected at line %d)" % end_line, start_line)
                self._err("SyntaxError", "unterminated string literal (detected at line %d)" % start_line, start_line)
            ch = s[j]
            if ch == "\\":
                if j + 1 < n and s[j + 1] == "\n":
                    line += 1
                j += 2
                continue
            if ch == "\n":
                if not triple:
                    self._err("SyntaxError", "unterminated string literal (detected at line %d)" % start_line, start_line)
                line += 1
                j += 1
                continue
            if ch == q:
                if not triple:
                    return j + 1, line
                if j + 2 < n and s[j + 1] == q and s[j + 2] == q:
                    return j + 3, line
                j += 1
                continue
            if fmode and ch == "{":
                if j + 1 < n and s[j + 1] == "{":
                    j += 2
                    continue
                j, line = self._fexpr(j + 1, line)
                continue
            j += 1

    def _fexpr(self, j, line):
        """Inside an f-string replacement field; returns index after the matching }."""
        s = self.s
        n = _len(s)
        depth = 1
        while j < n:
            ch = s[j]
            if ch in "'\"":
                j, line = self._string(j, line, "")
                continue
            if ch == "\n":
                line += 1
            elif ch in _OPEN:
                depth += 1
            elif ch in _CLOSE:
                depth -= 1
                if depth == 0:
                    return j + 1, line
            j += 1
        return j, line

    def _run(self):
        s = self.s
        n = _len(s)
        i = 0
        line = 1
        at_bol = True
        cont = False  # previous line ended with a backslash
        toks = self.toks
        while i < n:
            if at_bol:
                at_bol = False
                if not self.depth_open and not cont:
                    j = i
                    while j < n and s[j] in " \t\f":
                        j += 1
                    if j < n and s[j] not in "#\n\r":
                        self.lines.append([line, "".join(s[i:j]), _len(toks), -1])
                    i = j
                    continue
                cont = False
            ch = s[i]
            if ch == "\n":
                if not self.depth_open and self.lines and self.lines[-1][3] == -1 and _len(toks) > self.lines[-1][2]:
                    toks.append(("nl", i, i + 1, line, "\n"))
                    self.lines[-1][3] = _len(toks) - 1
                line += 1
                i += 1
                at_bol = True
                continue
            if ch in " \t\f\r":
                i += 1
                continue
            if ch == "#":
                j = i
                while j < n and s[j] != "\n":
                    j += 1
                self.comments.append((i, j))
                i = j
                continue
            if ch == "\\" and i + 1 < n and s[i + 1] in "\r\n":
                i += 2 if s[i + 1] == "\n" else 3
                line += 1
                at_bol = True
                cont = True
                continue
            if ch in "'\"":
                j, l2 = self._string(i, line, "")
                toks.append(("str", i, j, line, ""))
                i, line = j, l2
                continue
            if _is_name_char(ch):
                j = i
                while j < n and _is_name_char(s[j]):
                    j += 1
                word = "".join(s[i:j])
                if j < n and s[j] in "'\"" and word.lower() in _PREFIXES:
                    k, l2 = self._string(j, line, word.lower())
                    toks.append(("str", i, k, line, word.lower()))
                    i, line = k, l2
                    continue
                toks.append(("num" if ch.isdigit() else "name", i, j, line, word))
                i = j
                continue
            if ch == "." and i + 1 < n and s[i + 1].isdigit():
                j = i + 1
                while j < n and _is_name_char(s[j]):
                    j += 1
                toks.append(("num", i, j, line, "".join(s[i:j])))
                i = j
                continue
            if ch == ":" and i + 1 < n and s[i + 1] == "=":
                toks.append(("op", i, i + 2, line, ":="))
                i += 2
                continue
            if ch in _OPEN:
                self.depth_open.append((ch, line))
            elif ch in _CLOSE:
                if self.depth_open:
                    self.depth_open.pop()
            toks.append(("op", i, i + 1, line, ch))
            i += 1
        if self.lines and self.lines[-1][3] == -1 and not self.depth_open:
            toks.append(("nl", n, n, line, ""))
            self.lines[-1][3] = _len(toks) - 1
        if self.depth_open:
            ch, l0 = self.depth_open[0]
            self._err("SyntaxError", "'%s' was never closed" % ch, l0)


def _indent_problem(lx):
    """CPython's indentation rules on the lexer's logical lines. Returns (cls, msg_or_None, line) or None."""
    stack = [(0, 0)]
    prev_colon = False
    prev_line = 0
    prev_kw = ""

    def expected():
        what = {"def": "function definition", "class": "class definition"}.get(prev_kw)
        if not what and prev_kw in ("if", "elif", "else", "for", "while", "try", "except", "finally", "with", "match", "case"):
            what = "'%s' statement" % prev_kw
        return "expected an indented block after %s on line %d" % (what, prev_line) if what else None
    for ln, ind, first, last in lx.lines:
        col = alt = 0
        for ch in ind:
            if ch == "\t":
                col = (col // 8 + 1) * 8
                alt += 1
            elif ch == " ":
                col += 1
                alt += 1
            else:
                col = alt = 0
        tc, ta = stack[-1]
        if col > tc:
            if alt <= ta:
                return ("TabError", "inconsistent use of tabs and spaces in indentation", ln)
            if not prev_colon:
                return ("IndentationError", "unexpected indent", ln)
            stack.append((col, alt))
        elif col == tc:
            if alt != ta:
                return ("TabError", "inconsistent use of tabs and spaces in indentation", ln)
            if prev_colon:
                return ("IndentationError", expected(), ln)
        else:
            while _len(stack) > 1 and col < stack[-1][0]:
                stack.pop()
            if col != stack[-1][0]:
                return ("IndentationError", "unindent does not match any outer indentation level", ln)
            if alt != stack[-1][1]:
                return ("TabError", "inconsistent use of tabs and spaces in indentation", ln)
            if prev_colon:
                return ("IndentationError", expected(), ln)
        lt = lx.toks[last - 1] if last > 0 else None
        prev_colon = lt is not None and lt[0] == "op" and lt[4] == ":"
        prev_line = ln
        ft = lx.toks[first] if first < _len(lx.toks) else None
        prev_kw = ft[4] if ft and ft[0] == "name" else ""
        if prev_kw == "async" and first + 1 < _len(lx.toks):
            prev_kw = lx.toks[first + 1][4]
    return None


def _scan_problem(lx):
    """First tokenizer-level problem by line: (cls, msg, line) or None."""
    a = lx.error
    b = _indent_problem(lx)
    if a and b:
        return a if a[2] <= b[2] else b
    return a or b


def _strip_comments_src(src):
    """Source with comments removed (strings kept)."""
    lx = _Lex(src)
    if not lx.comments:
        return src
    s = lx.s
    out = []
    pos = 0
    for a, b in lx.comments:
        out.append("".join(s[pos:a]).rstrip(" \t\f"))
        pos = b
    out.append("".join(s[pos:]))
    return "".join(out)


# ================= loop guard (token-based rewrite; strings and comments untouched) =================
def _header_end(toks, k, depth, comp):
    """From token k, find where a while/for header (comp=False) or a comprehension iterable (comp=True) ends.
    Returns the index of the last token of the expression, or -1."""
    d = depth
    lambdas = 0
    last = -1
    n = _len(toks)
    while k < n:
        kind, a, b, ln, txt = toks[k]
        if kind == "nl":
            return -1
        if kind == "op":
            if txt in _OPEN:
                d += 1
            elif txt in _CLOSE:
                d -= 1
                if d < depth:
                    return last if comp else -1
            elif txt == ":" and d == depth:
                if lambdas:
                    lambdas -= 1
                elif not comp:
                    return last
            elif txt == ";" and d == depth:
                return -1
        elif kind == "name" and d == depth:
            if txt == "lambda":
                lambdas += 1
            elif comp and txt in ("if", "for", "async"):
                return last
        last = k
        k += 1
    return -1


def _escape_fix(text, prefix):
    """Brython misreads \\UXXXXXXXX escapes above U+FFFF: write those characters literally (same meaning)."""
    if "r" in prefix or "b" in prefix or "\\U" not in text:
        return text
    out = []
    i = 0
    n = _len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            if text[i + 1] == "U" and i + 10 <= n:
                h = text[i + 2:i + 10]
                try:
                    cp = _int(h, 16)
                except _BaseException:
                    cp = -1
                if 0xFFFF < cp <= 0x10FFFF:
                    out.append(chr(cp))
                    i += 10
                    continue
            out.append(text[i:i + 2])
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _rewrite(src, gname, wname, lx=None):
    """Guard every while (condition wrapped) and for (iterable wrapped), including comprehensions.
    Never adds lines, so line numbers stay the same."""
    lx = lx or _Lex(src)
    toks = lx.toks
    ins = []  # (index, text)
    depth = 0
    prev = None
    for k in _range(_len(toks)):
        kind, a, b, ln, txt = toks[k]
        if kind == "op":
            if txt in _OPEN:
                depth += 1
            elif txt in _CLOSE:
                depth -= 1
        elif kind == "name" and txt == "while" and depth == 0:
            e = _header_end(toks, k + 1, 0, False)
            if e >= k + 1:
                ins.append((b, " %s() and (" % gname))
                ins.append((toks[e][2], ")"))
        elif kind == "name" and txt == "for" and not (prev and prev[0] == "name" and prev[4] == "async"):
            d = depth
            m = k + 1
            dd = d
            while m < _len(toks):
                t = toks[m]
                if t[0] == "nl":
                    m = -1
                    break
                if t[0] == "op" and t[4] in _OPEN:
                    dd += 1
                elif t[0] == "op" and t[4] in _CLOSE:
                    dd -= 1
                    if dd < d:
                        m = -1
                        break
                elif t[0] == "name" and t[4] == "in" and dd == d:
                    break
                m += 1
            if 0 < m < _len(toks):
                e = _header_end(toks, m + 1, d, d > 0)
                if e >= m + 1:
                    ins.append((toks[m][2], " %s(" % wname))
                    ins.append((toks[e][2], ")"))
        prev = toks[k]
    s = lx.s
    fixes = []
    if BRYTHON:
        for t in toks:
            if t[0] == "str" and "\\U" in "".join(s[t[1]:t[2]]):
                fixes.append(t)
    if not ins and not fixes:
        return src
    ins = _sorted(ins, key=lambda x: x[0])
    out = []
    pos = 0
    fi = 0
    for idx, text in ins:
        while fi < _len(fixes) and fixes[fi][2] <= idx:
            f = fixes[fi]
            if f[1] >= pos:
                out.append("".join(s[pos:f[1]]))
                out.append(_escape_fix("".join(s[f[1]:f[2]]), f[4]))
                pos = f[2]
            fi += 1
        out.append("".join(s[pos:idx]))
        out.append(text)
        pos = idx
    while fi < _len(fixes):
        f = fixes[fi]
        if f[1] >= pos:
            out.append("".join(s[pos:f[1]]))
            out.append(_escape_fix("".join(s[f[1]:f[2]]), f[4]))
            pos = f[2]
        fi += 1
    out.append("".join(s[pos:]))
    return "".join(out)


_STOP_MSG = ("Lime stopped your program: a loop ran for too long (more than %s steps or %d seconds). "
             "Check that the loop's condition can become false, or that the range is not huge.")


def _make_guard():
    """Returns (state, tick, wrap). Closures only: nothing a learner can reach through a module."""
    st = {"n": 0, "left": 5000, "t": _time(), "max": MAX_ITERS, "budget": BUDGET, "tripped": False}

    def slow():
        st["n"] += 5000 - st["left"]
        st["left"] = 5000
        names = st.get("names")
        if names:  # put the guard back if learner code replaced it
            d = builtins.__dict__
            if d.get(names[0]) is not tick:
                d[names[0]] = tick
            if d.get(names[1]) is not wrap:
                d[names[1]] = wrap
        if st["n"] > st["max"] or _time() - st["t"] > st["budget"]:
            st["tripped"] = True
            st["left"] = 1
            raise _RuntimeError(_STOP_MSG % ("{:,}".format(st["max"]), int(st["budget"] + 0.5)))

    def tick():
        st["left"] -= 1
        if st["left"] <= 0:
            slow()
        return True

    def wrap(*args):
        it = args[0] if _len(args) == 1 else args
        if _type(it) is _list:
            lst = it
            i = 0
            while i < _len(lst):  # CPython list-iterator semantics (Brython differs when the list grows)
                st["left"] -= 1
                if st["left"] <= 0:
                    slow()
                yield lst[i]
                i += 1
            return
        for x in it:
            st["left"] -= 1
            if st["left"] <= 0:
                slow()
            yield x

    def reset():
        st["n"] = 0
        st["left"] = 5000
        st["t"] = _time()
        if st["tripped"]:  # after one runaway loop, later checks give up sooner
            st["max"] = 200000
            st["budget"] = 1.0

    return st, tick, wrap, reset


# ================= safe replacements while learner code runs =================
_DOCS = {
    "print": "print(*values, sep=' ', end='\\n')\n    Prints the values, separated by sep and followed by end.",
    "len": "len(obj, /)\n    Return the number of items in a container.",
    "range": "range(stop) or range(start, stop[, step])\n    A sequence of whole numbers from start (default 0) up to, but not including, stop.",
    "input": "input(prompt='')\n    Read a line of text typed by the user. (Not available in Lime: use a variable.)",
    "int": "int(x=0)\n    Convert a number or a string of digits to a whole number (int).",
    "float": "float(x=0.0)\n    Convert a number or a string to a floating-point number.",
    "str": "str(object='')\n    Return the text form of object.",
    "list": "list(iterable=())\n    Build a new list from the items of iterable.",
    "dict": "dict(**kwargs) or dict(iterable)\n    Build a new dictionary of key: value pairs.",
    "tuple": "tuple(iterable=())\n    Build a new tuple (an unchangeable list).",
    "set": "set(iterable=())\n    Build a new set: unordered, no duplicates.",
    "sorted": "sorted(iterable, /, *, key=None, reverse=False)\n    Return a new sorted list of the items.",
    "sum": "sum(iterable, /, start=0)\n    Add up the items (numbers), plus start.",
    "min": "min(iterable) or min(a, b, ...)\n    Return the smallest item.",
    "max": "max(iterable) or max(a, b, ...)\n    Return the largest item.",
    "abs": "abs(x, /)\n    Return the absolute value (distance from zero) of x.",
    "round": "round(number, ndigits=None)\n    Round to ndigits decimal places (to a whole number if ndigits is left out).",
    "type": "type(object)\n    Return the type of object, e.g. <class 'int'>.",
    "isinstance": "isinstance(obj, class_or_tuple, /)\n    True if obj is of that type (or a subclass of it).",
    "enumerate": "enumerate(iterable, start=0)\n    Give (index, item) pairs: for i, x in enumerate(items).",
    "zip": "zip(*iterables)\n    Pair up items: zip([1, 2], 'ab') gives (1, 'a'), (2, 'b').",
    "help": "help(thing)\n    Show the help text for a function, type or value.",
    "repr": "repr(obj, /)\n    Return the precise text form of obj (strings keep their quotes).",
    "map": "map(func, iterable)\n    Apply func to every item.",
    "filter": "filter(func, iterable)\n    Keep the items where func(item) is true.",
    "any": "any(iterable, /)\n    True if at least one item is true.",
    "all": "all(iterable, /)\n    True if every item is true (and for an empty iterable).",
    "divmod": "divmod(x, y, /)\n    Return the pair (x // y, x % y).",
    "pow": "pow(base, exp, mod=None)\n    base ** exp (optionally % mod).",
    "ord": "ord(c, /)\n    Return the Unicode code point of a one-character string.",
    "chr": "chr(i, /)\n    Return the one-character string for Unicode code point i.",
    "bool": "bool(x=False)\n    Return True if x is truthy, False otherwise.",
    "reversed": "reversed(sequence, /)\n    Go through a sequence backwards.",
}
_BAD_DOC = "The base class of the class hierarchy"


def _all(iterable):
    for x in iterable:
        if not x:
            return False
    return True


def _any(iterable):
    for x in iterable:
        if x:
            return True
    return False


# ---------------------------------------------------------------- virtual files (Lime 3.0, The Conveyor Works)
# Lessons about files run on a small in-memory folder tree, never on the device: open(), pathlib.Path and the
# common os functions are swapped for versions that work on it while learner code runs, and put back after.
# Text files only. Listings come back in alphabetical order (real Python does not promise an order).

def _vnorm(p):
    p = _str(p).replace("\\", "/")
    out = []
    for seg in p.split("/"):
        if seg in ("", "."):
            continue
        out.append(seg)
    return "/".join(out) or "."


def _verr(cls, num, msg, p):
    # one message argument (Brython's OSError(errno, msg, name) prints only the number), attributes set by hand
    e = cls("[Errno %d] %s: %s" % (num, msg, _repr(_str(p))))
    for k, v in (("errno", num), ("strerror", msg), ("filename", _str(p))):
        try:
            _setattr(e, k, v)
        except _BaseException:
            pass
    return e


class _VFS:
    def __init__(self, files):
        self.files = {}
        self.dirs = _set()
        for k, v in (files or {}).items():
            k = _str(k)
            if k.endswith("/"):
                self.dirs.add(_vnorm(k))
            else:
                self.files[_vnorm(k)] = _str(v)

    def is_dir(self, p):
        p = _vnorm(p)
        if p == "." or p in self.dirs:
            return True
        pre = p + "/"
        for k in self.files:
            if k.startswith(pre):
                return True
        for d in self.dirs:
            if d.startswith(pre):
                return True
        return False

    def is_file(self, p):
        return _vnorm(p) in self.files

    def exists(self, p):
        return self.is_file(p) or self.is_dir(p)

    def children(self, p):
        p = _vnorm(p)
        if not self.is_dir(p):
            raise _verr(FileNotFoundError, 2, "No such file or directory", p) if not self.is_file(p) else _verr(NotADirectoryError, 20, "Not a directory", p)
        pre = "" if p == "." else p + "/"
        names = _set()
        for k in _list(self.files) + _list(self.dirs):
            if k.startswith(pre) and k != p:
                rest = k[_len(pre):]
                if rest:
                    names.add(rest.split("/")[0])
        return _sorted(names)

    def parent_ok(self, p):
        p = _vnorm(p)
        if "/" not in p:
            return True
        return self.is_dir(p.rsplit("/", 1)[0])

    def total(self):
        return sum([_len(v) for v in self.files.values()])


class _VFile:
    """A practice-folder file: a StringIO underneath (wrapped, not subclassed: Brython recurses on that)."""

    def __init__(self, vfs, path, mode, text):
        self._b = _StringIO(text)
        self._v, self._p, self._m = vfs, path, mode
        self.name = path
        self.mode = mode
        self.closed = False
        if "a" in mode:
            self._b.seek(0, 2)

    def _live(self):
        if self.closed:
            raise ValueError("I/O operation on closed file.")

    def write(self, s):
        self._live()
        if "r" in self._m and "+" not in self._m:
            raise _verr(OSError, 9, "not writable", self._p)
        if not _isinstance(s, _str):
            raise TypeError("write() argument must be str, not %s" % _type(s).__name__)
        return self._b.write(s)

    def writelines(self, lines):
        for x in lines:
            self.write(x)

    def read(self, n=-1):
        self._live()
        if "r" not in self._m and "+" not in self._m:
            raise _verr(OSError, 9, "not readable", self._p)
        return self._b.read() if n is None or n < 0 else self._b.read(n)

    def readline(self, n=-1):
        self._live()
        return self._b.readline()

    def readlines(self):
        self._live()
        return self._b.readlines()

    def __iter__(self):
        self._live()
        return self

    def __next__(self):
        line = self._b.readline()
        if not line:
            raise StopIteration
        return line

    def seek(self, pos, whence=0):
        return self._b.seek(pos, whence)

    def tell(self):
        return self._b.tell()

    def flush(self):
        pass

    def getvalue(self):
        return self._b.getvalue()

    def close(self):
        if self.closed:
            return
        if "w" in self._m or "a" in self._m or "x" in self._m or "+" in self._m:
            self._v.files[self._p] = self._b.getvalue()
        self.closed = True
        if self._v.total() > 2000000:
            raise OSError(28, "No space left on device (Lime's practice folder holds 2 MB)")

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False


def _make_vopen(vfs):
    def vopen(file, mode="r", buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None):
        p = _vnorm(file)
        if "b" in mode:
            raise _Note("Lime's practice files are text only: open the file without 'b' in the mode.")
        if vfs.is_dir(p) and not vfs.is_file(p):
            raise _verr(IsADirectoryError, 21, "Is a directory", file)
        if "r" in mode:
            if p not in vfs.files:
                raise _verr(FileNotFoundError, 2, "No such file or directory", file)
            return _VFile(vfs, p, mode, vfs.files[p])
        if not vfs.parent_ok(p):
            raise _verr(FileNotFoundError, 2, "No such file or directory", file)
        if "x" in mode and p in vfs.files:
            raise _verr(FileExistsError, 17, "File exists", file)
        if "a" in mode:
            text = vfs.files.get(p, "")
        else:
            text = ""
            vfs.files[p] = ""
        return _VFile(vfs, p, mode, text)
    return vopen


def _make_pathlib(vfs, vopen):
    import fnmatch

    class _Stat:
        def __init__(self, size):
            self.st_size = size

    class PosixPath:
        def __init__(self, *parts):
            segs = []
            for x in parts:
                x = _str(x.p if _isinstance(x, PosixPath) else x)
                if x.startswith("/"):
                    segs = []
                segs.append(x)
            self.p = _vnorm("/".join(segs)) if segs else "."

        def __truediv__(self, other):
            return PosixPath(self.p, other)

        def __rtruediv__(self, other):
            return PosixPath(other, self.p)

        def __str__(self):
            return self.p

        def __fspath__(self):
            return self.p

        def __repr__(self):
            return "PosixPath(%s)" % _repr(self.p)

        def __eq__(self, o):
            return _isinstance(o, PosixPath) and o.p == self.p

        def __hash__(self):
            return hash(("vpath", self.p))

        def __lt__(self, o):
            return self.p < o.p

        def __le__(self, o):
            return self.p <= o.p

        def __gt__(self, o):
            return self.p > o.p

        @property
        def name(self):
            return "" if self.p == "." else self.p.rsplit("/", 1)[-1]

        @property
        def suffix(self):
            n = self.name
            i = n.rfind(".")
            return n[i:] if 0 < i < _len(n) - 1 else ""

        @property
        def suffixes(self):
            n = self.name
            if n.startswith("."):
                n = n[1:]
            bits = n.split(".")[1:]
            return ["." + b for b in bits if b]

        @property
        def stem(self):
            n, x = self.name, self.suffix
            return n[:-_len(x)] if x else n

        @property
        def parent(self):
            return PosixPath(self.p.rsplit("/", 1)[0]) if "/" in self.p else PosixPath(".")

        @property
        def parents(self):
            out = []
            q = self
            while q.p != ".":
                q = q.parent
                out.append(q)
            return out

        @property
        def parts(self):
            return () if self.p == "." else _tuple(self.p.split("/"))

        def joinpath(self, *o):
            return PosixPath(self.p, *o)

        def with_suffix(self, s):
            return self.parent / (self.stem + s) if self.parent.p != "." else PosixPath(self.stem + s)

        def with_name(self, n):
            return self.parent / n if self.parent.p != "." else PosixPath(n)

        def with_stem(self, st):
            return self.with_name(st + self.suffix)

        def relative_to(self, other):
            o = _vnorm(_str(other))
            if o == ".":
                return PosixPath(self.p)
            if self.p == o:
                return PosixPath(".")
            if not self.p.startswith(o + "/"):
                raise ValueError("%r is not in the subpath of %r" % (self.p, o))
            return PosixPath(self.p[_len(o) + 1:])

        def is_relative_to(self, other):
            try:
                self.relative_to(other)
                return True
            except ValueError:
                return False

        def is_absolute(self):
            return False

        def resolve(self):
            return PosixPath(self.p)

        absolute = resolve

        def exists(self):
            return vfs.exists(self.p)

        def is_file(self):
            return vfs.is_file(self.p)

        def is_dir(self):
            return vfs.is_dir(self.p) and not vfs.is_file(self.p)

        def iterdir(self):
            for n in vfs.children(self.p):
                yield self / n

        def glob(self, pattern):
            base = "" if self.p == "." else self.p + "/"
            rec = pattern.startswith("**/")
            pat = pattern[3:] if rec else pattern
            seen = _set()
            for k in _sorted(_list(vfs.files) + _list(vfs.dirs)):
                if not k.startswith(base):
                    continue
                rel = k[_len(base):]
                segs = rel.split("/")
                for i in _range(1, _len(segs) + 1):
                    sub = "/".join(segs[:i])
                    if sub in seen:
                        continue
                    if rec:
                        ok = fnmatch.fnmatchcase(segs[i - 1], pat) if "/" not in pat else fnmatch.fnmatchcase(sub, "*" + pat)
                    else:
                        ok = i == _len(pat.split("/")) and fnmatch.fnmatchcase(sub, pat)
                    if ok:
                        seen.add(sub)
            for sub in _sorted(seen):
                yield PosixPath(base + sub)

        def rglob(self, pattern):
            return self.glob("**/" + pattern)

        def read_text(self, encoding=None, errors=None):
            if vfs.is_dir(self.p) and not vfs.is_file(self.p):
                raise _verr(IsADirectoryError, 21, "Is a directory", self.p)
            if self.p not in vfs.files:
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)
            return vfs.files[self.p]

        def write_text(self, data, encoding=None, errors=None, newline=None):
            if not _isinstance(data, _str):
                raise TypeError("data must be str, not %s" % _type(data).__name__)
            f = vopen(self.p, "w")
            f.write(data)
            f.close()
            return _len(data)

        def open(self, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
            return vopen(self.p, mode)

        def touch(self, exist_ok=True):
            if self.p in vfs.files:
                if not exist_ok:
                    raise _verr(FileExistsError, 17, "File exists", self.p)
                return
            if not vfs.parent_ok(self.p):
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)
            vfs.files[self.p] = ""

        def mkdir(self, mode=511, parents=False, exist_ok=False):
            if vfs.exists(self.p):
                if exist_ok and vfs.is_dir(self.p) and not vfs.is_file(self.p):
                    return
                raise _verr(FileExistsError, 17, "File exists", self.p)
            if not parents and not vfs.parent_ok(self.p):
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)
            q = self.p
            while q != ".":
                vfs.dirs.add(q)
                q = q.rsplit("/", 1)[0] if "/" in q else "."

        def rename(self, target):
            t = _vnorm(_str(target))
            if not vfs.exists(self.p):
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)
            if not vfs.parent_ok(t):
                raise _verr(FileNotFoundError, 2, "No such file or directory", t)
            if self.p in vfs.files:
                if vfs.is_dir(t) and t not in vfs.files:
                    raise _verr(IsADirectoryError, 21, "Is a directory", t)
                vfs.files[t] = vfs.files.pop(self.p)
            else:
                pre = self.p + "/"
                for k in _list(vfs.files):
                    if k.startswith(pre):
                        vfs.files[t + "/" + k[_len(pre):]] = vfs.files.pop(k)
                for d in _list(vfs.dirs):
                    if d == self.p or d.startswith(pre):
                        vfs.dirs.discard(d)
                        vfs.dirs.add(t + d[_len(self.p):])
            return PosixPath(t)

        replace = rename

        def unlink(self, missing_ok=False):
            if self.p in vfs.files:
                del vfs.files[self.p]
            elif not missing_ok:
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)

        def rmdir(self):
            if vfs.children(self.p):
                raise _verr(OSError, 39, "Directory not empty", self.p)
            vfs.dirs.discard(self.p)

        def stat(self):
            if not vfs.exists(self.p):
                raise _verr(FileNotFoundError, 2, "No such file or directory", self.p)
            return _Stat(_len(vfs.files.get(self.p, "").encode("utf-8")))

        @classmethod
        def cwd(cls):
            return cls(".")

        @classmethod
        def home(cls):
            return cls(".")

    PosixPath.__name__ = "PosixPath"

    class _M:
        pass
    m = _M()
    m.Path = PosixPath
    m.PosixPath = PosixPath
    m.PurePath = PosixPath
    m.PurePosixPath = PosixPath
    return m


class _VOS:
    """Swap the os functions that touch the disk for practice-folder versions while learner code runs."""
    NAMES = ("listdir", "makedirs", "mkdir", "rename", "replace", "remove", "unlink", "getcwd", "walk", "rmdir", "scandir")
    PNAMES = ("exists", "isfile", "isdir", "getsize")

    def __init__(self, vfs, P):
        import os
        self.os = os
        self.saved = {}
        self.psaved = {}
        v = vfs

        def listdir(p="."):
            return vfs.children(p)

        def makedirs(p, mode=511, exist_ok=False):
            P(p).mkdir(parents=True, exist_ok=exist_ok)

        def mkdir(p, mode=511):
            P(p).mkdir()

        def rename(a, b):
            P(a).rename(b)

        def remove(p):
            if vfs.is_dir(p) and not vfs.is_file(p):
                raise _verr(IsADirectoryError, 21, "Is a directory", p)
            P(p).unlink()

        def getcwd():
            return "."

        def walk(top="."):
            top = _vnorm(top)
            kids = vfs.children(top)
            dirs = [k for k in kids if vfs.is_dir((top + "/" + k) if top != "." else k) and not vfs.is_file((top + "/" + k) if top != "." else k)]
            fls = [k for k in kids if k not in dirs]
            yield top, dirs, fls
            for d in dirs:
                for x in walk((top + "/" + d) if top != "." else d):
                    yield x

        def rmdir(p):
            P(p).rmdir()

        def scandir(p="."):
            raise _Note("os.scandir is not available in Lime's practice folder: use os.listdir() or pathlib's iterdir().")

        def getsize(p):
            return P(p).stat().st_size
        self.fns = {"listdir": listdir, "makedirs": makedirs, "mkdir": mkdir, "rename": rename, "replace": rename,
                    "remove": remove, "unlink": remove, "getcwd": getcwd, "walk": walk, "rmdir": rmdir, "scandir": scandir}
        self.pfns = {"exists": lambda p: vfs.exists(p), "isfile": lambda p: vfs.is_file(p),
                     "isdir": lambda p: vfs.is_dir(p) and not vfs.is_file(p), "getsize": getsize}

    def enter(self):
        for k, f in self.fns.items():
            if k not in self.saved:
                self.saved[k] = _getattr(self.os, k, None)
            try:
                _setattr(self.os, k, f)
            except _BaseException:
                pass
        for k, f in self.pfns.items():
            if k not in self.psaved:
                self.psaved[k] = _getattr(self.os.path, k, None)
            try:
                _setattr(self.os.path, k, f)
            except _BaseException:
                pass

    def leave(self):
        for k, f in self.saved.items():
            try:
                _setattr(self.os, k, f)
            except _BaseException:
                pass
        for k, f in self.psaved.items():
            try:
                _setattr(self.os.path, k, f)
            except _BaseException:
                pass


class _Session:
    """Everything that is patched while learner code (or a check calling it) runs, and restored after."""

    def __init__(self, code, notes):
        self.code = code
        self.notes = notes
        self.docs = None
        self.gname = "_lime_g%d" % (int(_time() * 1000) % 1000003)
        self.wname = self.gname + "w"
        self.st, self.tick, self.wrap, self.reset = _make_guard()
        self.st["names"] = (self.gname, self.wname)
        self.sink = _StringIO()
        self.saved_mods = {}
        self.pre = _dict(builtins.__dict__)
        self.tracer = None
        self.vfs = None

    def set_files(self, files):
        self.vfs = _VFS(files)
        self.vopen = _make_vopen(self.vfs)
        self.vpath = _make_pathlib(self.vfs, self.vopen)
        self.vos = _VOS(self.vfs, self.vpath.Path)

    def _note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)

    def _input(self, prompt=""):
        raise _RuntimeError("input() is not available in Lime. Put the value in a variable instead.")

    def _sleep(self, secs=0):
        self._note("time.sleep() does not pause in Lime: the program carried straight on.")

    def _exit(self, code=None):
        raise _SystemExit(code)

    def _doc_map(self):
        if self.docs is None:
            self.docs = {}
            try:
                import ast
                tree = ast.parse(self.code)
                lines = self.code.split("\n")
                for node in _walk_nodes(tree, []):
                    if _type(node).__name__ in ("FunctionDef", "ClassDef"):
                        body = _getattr(node, "body", []) or []
                        doc = None
                        if body and _type(body[0]).__name__ == "Expr":
                            v = _getattr(body[0], "value", None)
                            if _type(v).__name__ in ("Constant", "Str") and _isinstance(_getattr(v, "value", _getattr(v, "s", None)), _str):
                                doc = _getattr(v, "value", _getattr(v, "s", None))
                        head = lines[node.lineno - 1].strip() if 0 < node.lineno <= _len(lines) else node.name
                        if head.startswith("def "):
                            head = head[4:]
                        if head.endswith(":"):
                            head = head[:-1]
                        self.docs[node.name] = (head, doc)
            except _BaseException:
                pass
        return self.docs

    def _help(self, *args):
        if not args:
            print("help(thing) shows what a function or type does, for example help(len) or help(str.upper).")
            return
        obj = args[0]
        name = _getattr(obj, "__name__", None)
        if _isinstance(obj, _str):
            name = obj
        dm = self._doc_map()
        kind = "function" if _callable(obj) and not _isinstance(obj, _type) else "class"
        if name in dm and (_getattr(obj, "__module__", None) in (None, "__main__") or _isinstance(obj, _str)):
            head, doc = dm[name]
            print("Help on %s %s:\n\n%s\n    %s\n" % (kind, name, head, (doc or "(no docstring)").strip().replace("\n", "\n    ")))
            return
        if name in _DOCS and _getattr(builtins, name, None) is obj or (_isinstance(obj, _str) and obj in _DOCS):
            print("Help on built-in %s:\n\n%s\n" % (name, _DOCS[name]))
            return
        doc = _getattr(obj, "__doc__", None)
        if doc and _isinstance(doc, _str) and _BAD_DOC not in doc:
            print("Help on %s:\n\n%s\n" % (name or _type(obj).__name__, doc.strip()))
            return
        print("No help text is available for %s in Lime. Search the web for 'python %s'." % (name or _safe_repr(obj), name or _type(obj).__name__))

    def enter(self):
        self.pre = _dict(builtins.__dict__)
        sys.stdout = sys.stderr = self.sink
        _setattr(builtins, self.gname, self.tick)
        _setattr(builtins, self.wname, self.wrap)
        if self.tracer is not None:
            st_, it_, rt_ = self.tracer.hooks()
            _setattr(builtins, self.gname + "s", st_)
            _setattr(builtins, self.gname + "i", it_)
            _setattr(builtins, self.gname + "r", rt_)
        builtins.input = self._input
        builtins.help = self._help
        builtins.exit = builtins.quit = self._exit
        if BRYTHON:
            builtins.all = _all  # Brython's all() swallows errors raised inside the iterable
            builtins.any = _any
            try:
                sys.setrecursionlimit(1000)
            except _BaseException:
                pass
        time.sleep = self._sleep
        if self.vfs is not None:
            builtins.open = self.vopen
            if "pathlib" not in self.saved_mods:
                self.saved_mods["pathlib"] = sys.modules.get("pathlib", "__absent__")
            sys.modules["pathlib"] = self.vpath
            self.vos.enter()
        for m in _BLOCKED_MODS:
            if m not in self.saved_mods:
                self.saved_mods[m] = sys.modules.get(m, "__absent__")
            sys.modules[m] = None

    def leave(self):
        """Undo everything learner code may have changed. Returns True if the loop guard had been tampered with."""
        tampered = builtins.__dict__.get(self.gname) is not self.tick or builtins.__dict__.get(self.wname) is not self.wrap
        sys.stdout, sys.stderr = _STDOUT, _STDERR
        d = builtins.__dict__
        want = _dict(self.pre)
        for k, v in _BUILTINS.items():
            want[k] = v  # import-time originals win over anything changed since
        for k in _list(d.keys()):
            if k not in want:
                try:
                    _delattr(builtins, k)
                except _BaseException:
                    pass
        for k, v in want.items():
            if d.get(k, None) is not v:
                try:
                    _setattr(builtins, k, v)
                except _BaseException:
                    pass
        time.sleep = _sleep
        if self.vfs is not None:
            self.vos.leave()
        for m, v in self.saved_mods.items():
            if v == "__absent__":
                sys.modules.pop(m, None)
            else:
                sys.modules[m] = v
        try:
            if sys.getrecursionlimit() != _RLIMIT:
                sys.setrecursionlimit(_RLIMIT)
        except _BaseException:
            pass
        _restore_self()
        return tampered


def _walk_nodes(n, acc):
    """Own AST walker (Brython's ast.walk/iter_child_nodes are broken)."""
    acc.append(n)
    try:
        d = vars(n)
    except TypeError:
        d = {}
    if not d and hasattr(n, "_fields"):
        d = {k: getattr(n, k, None) for k in n._fields}
    for k, v in list(d.items()):
        if k.startswith("_"):
            continue
        if isinstance(v, list):
            for x in v:
                if type(x).__module__ == "ast" or hasattr(x, "_fields"):
                    _walk_nodes(x, acc)
        elif type(v).__module__ == "ast" or hasattr(v, "_fields"):
            _walk_nodes(v, acc)
    return acc


# ================= errors =================
def _clean_msg(name, msg):
    """Remove Brython debug junk and use CPython's wording where Brython differs."""
    msg = msg.rstrip()
    if msg.endswith(" VVV"):
        msg = msg[:-4].rstrip()
    k = msg.rfind("during iteration ")
    if k >= 0 and msg[k + 17:].strip().isdigit():
        msg = msg[:k + 16]
    if name == "TypeError" and msg.startswith("unsupported operand type(s) for +: 'str' and '") and msg.endswith("'"):
        other = msg[len("unsupported operand type(s) for +: 'str' and '"):-1]
        msg = 'can only concatenate str (not "%s") to str' % other
    if name == "TypeError" and msg.startswith("Can't multiply sequence"):
        msg = "c" + msg[1:]
    if name == "ZeroDivisionError" and msg == "float modulo":
        msg = "float modulo by zero"
    return msg


def _frames(e):
    """[(line, funcname)] for the learner's own frames, outermost first."""
    fr = []
    try:
        tb = e.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == FILENAME:
                fr.append((tb.tb_lineno, tb.tb_frame.f_code.co_name))
            tb = tb.tb_next
    except _BaseException:
        pass
    return fr


def _error_info(e, code, syntax_override=None):
    """-> dict(etype, msg, line, trace, text)."""
    name = _type(e).__name__
    try:
        msg = _str(e)
    except _BaseException:
        msg = ""
    if _isinstance(e, _Note):
        return {"etype": None, "msg": msg, "line": None, "trace": None, "text": msg}
    is_syn = _isinstance(e, _SyntaxError)
    if is_syn:
        msg = _getattr(e, "msg", None) or msg
    if name in ("JavascriptError", "InternalError") or "call stack size" in msg or "too much recursion" in msg:
        name, msg = "RecursionError", "maximum recursion depth exceeded"
    msg = _clean_msg(name, msg)
    lines = code.split("\n")
    nlines = _len(lines)
    while nlines > 1 and not lines[nlines - 1].strip():
        nlines -= 1
    fr = [] if is_syn else _frames(e)
    line = fr[-1][0] if fr else None
    if is_syn:
        line = _getattr(e, "lineno", None)
        if syntax_override:
            name, m2, line = syntax_override
            if m2:
                msg = m2
        if line and line > nlines:
            line = nlines
        if name == "SyntaxError" and msg in ("unexpected indent", "unindent does not match any outer indentation level"):
            name = "IndentationError"
    head = name + (": " + msg if msg else "")
    text = head + ("  (line %s)" % line if line else "")

    def src(n):
        return lines[n - 1].strip() if n and 0 < n <= _len(lines) else ""

    if is_syn:
        tr = ['  File "your code", line %s' % line] if line else []
        if src(line):
            tr.append("    " + src(line))
        trace = "\n".join(tr + [head])
    elif fr:
        tr = ["Traceback (most recent call last):"]
        shown = []
        i = 0
        while i < _len(fr):  # collapse runaway recursion like CPython does
            j = i
            while j + 1 < _len(fr) and fr[j + 1] == fr[i]:
                j += 1
            reps = j - i + 1
            for r in _range(_min(reps, 3)):
                shown.append(fr[i])
            if reps > 3:
                shown.append(("rep", reps - 3))
            i = j + 1
        if _len(shown) > 12:
            shown = shown[:3] + [("cut", _len(shown) - 9)] + shown[-6:]
        for f in shown:
            if f[0] == "rep":
                tr.append("  [Previous line repeated %d more times]" % f[1])
            elif f[0] == "cut":
                tr.append("  ... (%d more lines)" % f[1])
            else:
                fn = f[1] if f[1] and f[1] != "<module>" else "<module>"
                tr.append('  File "your code", line %s, in %s' % (f[0], fn))
                if src(f[0]):
                    tr.append("    " + src(f[0]))
        trace = "\n".join(tr + [head])
    else:
        trace = head
    return {"etype": name, "msg": msg, "line": line, "trace": trace, "text": text}


def _fmt_error(e, code=""):
    return _error_info(e, code)["text"]


# ================= running =================
def _compile_learner(code, sess, notes):
    """Compile with the loop guard. Raises SyntaxError (with a corrected line in Brython)."""
    lx = _Lex(code)
    if BRYTHON and "\t" in code:
        p = _scan_problem(lx)
        if p and p[0] == "TabError":
            raise _SyntaxErrorWith(p)
    try:
        _compile(code, FILENAME, "exec")
    except _SyntaxError as e:
        if BRYTHON:
            p = _scan_problem(lx)
            bl = _getattr(e, "lineno", None) or 10 ** 9
            if p and p[2] <= bl:
                try:
                    e._lime_override = p
                except _BaseException:
                    raise _SyntaxErrorWith(p)
        raise
    guarded = _rewrite(code, sess.gname, sess.wname, lx)
    try:
        return _compile(guarded, FILENAME, "exec")
    except _SyntaxError:
        notes.append("Lime could not add its loop guard to this code, so a runaway loop will not be stopped early.")
        return _compile(code, FILENAME, "exec")


class _SyntaxErrorWith(SyntaxError):
    def __init__(self, p):
        SyntaxError.__init__(self, p[1] or "invalid syntax")
        self.msg = p[1] or "invalid syntax"
        self.lineno = p[2]
        self._lime_override = p


def _run(code, ns, sess, traced=None):
    """Run learner code in ns. Returns (printed, error_info_or_None)."""
    buf = _StringIO()
    err = None
    sess.reset()
    sess.enter()
    sys.stdout = sys.stderr = buf
    try:
        try:
            c = _compile_learner(traced or code, sess, sess.notes)
        except _SyntaxError as e:
            err = _error_info(e, code, _getattr(e, "_lime_override", None))
            c = None
        if c is not None:
            _exec(c, ns)
    except _BaseException as e:
        if _isinstance(e, _SystemExit) or e is _SystemExit:
            fr = _frames(e) if _isinstance(e, _BaseException) else []
            sess._note("Your program stopped early at sys.exit()%s. That is not an error." % (" (line %d)" % fr[-1][0] if fr else ""))
        else:
            err = _error_info(e, code)
    finally:
        tampered = sess.leave()
    if tampered and err is None:
        err = {"etype": "RuntimeError", "msg": "Your code changed Lime's loop guard, so the result cannot be trusted.", "line": None,
               "trace": None, "text": "RuntimeError: Your code changed Lime's loop guard, so the result cannot be trusted."}
    if BRYTHON and "__doc__" in code:
        sess._note("Lime's Python (Brython) drops docstrings, so f.__doc__ is None here; real Python shows the text. help(f) does show it.")
    if BRYTHON:
        try:
            for name, val in _list(ns.items()):
                if _callable(val) and _getattr(val, "__doc__", None) is None:
                    dm = sess._doc_map()
                    if name in dm and dm[name][1]:
                        try:
                            val.__doc__ = dm[name][1]
                        except _BaseException:
                            pass
        except _BaseException:
            pass
    return buf.getvalue(), err


def _new_ns():
    return {"__name__": "__main__"}


def _files_arg(files):
    """None (or "") = no practice folder: code sees the real file system (only in the build's CPython; in the app's
    worker there is none to see). A dict, even an empty one, = a practice folder holding exactly those files."""
    if files is None or files == "":
        return None
    if _isinstance(files, _str):
        import json
        files = json.loads(files)
    if files is None:
        return None
    return _dict(files)


def run_code(code, tests_src="", files=None):
    _restore_self()
    code = _str(code).replace("\r\n", "\n")
    notes = []
    sess = _Session(code, notes)
    files = _files_arg(files)
    if files is not None:
        sess.set_files(files)
    sess.files0 = files
    ns = _new_ns()
    out, err = _run(code, ns, sess)
    if _len(out) > 20000:
        out = out[:20000] + "\n... output cut ..."
    results = []
    if tests_src and err is None:
        _run_tests(code, tests_src, ns, out, sess, results)
    e = err or {}
    return _jdump({"out": out, "error": e.get("text"), "results": results, "etype": e.get("etype"),
                   "eline": e.get("line"), "trace": e.get("trace"), "notes": notes})


def _run_tests(code, tests_src, ns, out, sess, results):
    guard_reset = sess.reset

    def detail_of(e):
        if _isinstance(e, _KeyError) and _len(e.args) == 1 and _isinstance(e.args[0], _str) and e.args[0] not in ns and not _frames(e):
            return "Your code no longer defines `%s`, and the checker needs it. Keep that name, spelled exactly, and give it a value." % e.args[0]
        return _error_info(e, code)["text"]

    def recheck():
        sess.leave()
        sess.enter()
        sys.stdout = sys.stderr = sess.sink

    def check(label, cond, hint=""):
        guard_reset()
        ok = False
        detail = ""
        tr = sess.tracer
        if tr is not None and tr.focus and _str(label) == tr.focus:
            tr.on, tr.seg = True, "check"
        try:
            v = cond() if _callable(cond) else cond
            if tr is not None:
                tr.on = False
            recheck()
            ok = _bool(v) is True
        except _BaseException as e:
            if tr is not None:
                tr.on = False
            recheck()
            detail = detail_of(e)
        results.append({"label": _str(label), "ok": ok, "hint": _str(hint), "detail": _str(detail)})

    def rerun(old, new):
        if old not in code:
            raise _Note("Keep the line `%s` exactly as it is, so the checker can try other values." % old)
        ns2 = _new_ns()
        sub = _Session(code.replace(old, new), sess.notes)
        if _getattr(sess, "files0", None) is not None:
            sub.set_files(sess.files0)
        sub.st["max"], sub.st["budget"] = sess.st["max"], sess.st["budget"]
        sess.leave()
        out2, err2 = _run(code.replace(old, new), ns2, sub)
        sess.enter()
        sys.stdout = sys.stderr = sess.sink
        if sub.st["tripped"]:
            sess.st["tripped"] = True
        if err2:
            raise _Note("With another starting value your code failed: " + err2["text"])
        return ns2, out2

    _tree = {}

    def all_nodes():
        if "n" not in _tree:
            import ast
            try:
                _tree["n"] = _walk_nodes(ast.parse(code), [])
            except _BaseException:
                _tree["n"] = []
        return _tree["n"]

    def has_node(*names):
        """True if the student's code contains any AST node type named, e.g. has_node("For", "While"), has_node("FloorDiv")."""
        got = _set([_type(n).__name__ for n in all_nodes()])
        return _any([x in got for x in names])

    def uses_call(fname):
        """True if the code calls fname(...) or something.fname(...)."""
        for n in all_nodes():
            if _type(n).__name__ == "Call":
                f = _getattr(n, "func", None)
                if _getattr(f, "id", None) == fname or _getattr(f, "attr", None) == fname:
                    return True
        return False

    def silent(fn, *a, **k):
        """Call fn and capture what it prints: returns (result, printed_text)."""
        buf = _StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            r = fn(*a, **k)
        finally:
            sys.stdout = old
        return r, buf.getvalue()

    class _Spy:
        def __init__(self, name):
            if name not in ns:
                raise _Note("Your code no longer defines `%s`, and the checker needs it. Keep that name, spelled exactly." % name)
            self.name = name
            self.calls = 0
            self.orig = ns[name]
            spy_self = self

            def wrapper(*a, **k):
                spy_self.calls += 1
                return spy_self.orig(*a, **k)
            ns[name] = wrapper

        def reset(self):
            self.calls = 0

    def spy(name):
        """Wrap ns[name] so calls (including recursive ones through the global name) are counted: s = spy("fact"); ns["fact"](5); s.calls"""
        return _Spy(name)

    def check_eq(label, fn, expected, hint=""):
        """Like check, but compares with == and the same types (1 vs 1.0, list vs tuple) and reports expected vs got."""
        guard_reset()
        ok = False
        detail = ""
        tr = sess.tracer
        if tr is not None and tr.focus and _str(label) == tr.focus:
            tr.on, tr.seg = True, "check"
        try:
            got = fn() if _callable(fn) else fn
            if tr is not None:
                tr.on = False
            recheck()
            ok = _same(got, expected)
            if not ok:
                detail = "Expected %s, got %s." % (_safe_repr(expected), _safe_repr(got))
        except _BaseException as e:
            if tr is not None:
                tr.on = False
            recheck()
            detail = detail_of(e)
        results.append({"label": _str(label), "ok": ok, "hint": "" if ok else _str(hint), "detail": _str(detail)})

    vf = sess.vfs
    tns = {"ns": ns, "out": out, "code": code, "check": check, "rerun": rerun,
           "files": vf.files if vf is not None else {}, "dirs": vf.dirs if vf is not None else _set(),
           "check_eq": check_eq, "eq": _same, "has_node": has_node, "uses_call": uses_call, "silent": silent,
           "spy": spy, "code_bare": _strip_comments_src(code)}
    sess.enter()
    sys.stdout = sys.stderr = sess.sink
    try:
        _exec(_compile(tests_src, "tests", "exec"), tns)
    except _BaseException as e:
        recheck()
        results.append({"label": "checker", "ok": False, "hint": "", "detail": detail_of(e)})
    finally:
        sess.leave()


def _same(a, b):
    """Strict equality: same types all the way down (1 vs 1.0, list vs tuple, True vs 1 differ), so objects
    whose __eq__ always says True cannot pass. Available to tests as eq(a, b)."""
    ta, tb = _type(a), _type(b)
    if ta is not tb:
        return False
    if ta is _list or ta is _tuple:
        return _len(a) == _len(b) and _all([_same(x, y) for x, y in zip(a, b)])
    if ta is _dict:
        return _len(a) == _len(b) and _all([(k in b) and _same(a[k], b[k]) for k in a])
    if ta in (_int, _float, _str, _bool, _set, frozenset, _type(None), bytes, complex, range):
        return _bool(a == b) is True
    return _bool(a == b) is True and _bool(b == a) is True


# ---------------------------------------------------------------- step-through (Lime 3.0)
# trace_code(code, tests, focus) runs the program like run_code but records a snapshot before every line:
# the call stack with each frame's variables, the lists/dicts/tuples/sets they reach (as a small heap), and
# how much output had been printed. Lines are found by our own lexer and a hook call is placed in front of each
# statement on the SAME line (so line numbers never move); if/elif/while conditions and for-iterables are wrapped.
# Works the same in CPython (build-time tests) and Brython (sys._getframe; no reliance on settrace line events).

MAX_STEPS = 1500
_SKIP_HEAD = ("else", "try", "except", "finally", "with", "def", "class", "async", "match", "case")


def _step_rewrite(src, sname, iname, lx=None, rname=None):
    lx = lx or _Lex(src)
    if lx.error:
        return None
    toks = lx.toks
    ins = []
    for ln in lx.lines:
        line, ft, lt = ln[0], ln[2], ln[3]
        if ft >= _len(toks) or lt < 0:
            continue
        kind, a, b, tl, txt = toks[ft]
        last = toks[lt - 1] if lt - 1 >= ft else None
        header = last is not None and last[0] == "op" and last[4] == ":"
        if kind == "name" and txt in ("if", "elif", "while"):
            e = _header_end(toks, ft + 1, 0, False)
            if e >= ft + 1:
                ins.append((b, " %s(%d) or (" % (sname, line)))
                ins.append((toks[e][2], ")"))
            continue
        if kind == "name" and txt == "for":
            m = ft + 1
            d = 0
            while m < _len(toks):
                t = toks[m]
                if t[0] == "nl":
                    m = -1
                    break
                if t[0] == "op" and t[4] in _OPEN:
                    d += 1
                elif t[0] == "op" and t[4] in _CLOSE:
                    d -= 1
                elif t[0] == "name" and t[4] == "in" and d == 0:
                    break
                m += 1
            if 0 < m < _len(toks):
                e = _header_end(toks, m + 1, 0, False)
                if e >= m + 1:
                    ins.append((toks[m][2], " %s(%d, " % (iname, line)))
                    ins.append((toks[e][2], ")"))
            continue
        if kind == "name" and txt in _SKIP_HEAD and (header or txt in ("else", "try", "finally", "def", "class", "async")):
            continue
        if header:
            continue
        if kind == "op" and txt == "@":
            continue
        if kind == "str" and lt == ft + 1:
            continue
        if kind == "name" and txt == "from" and ft + 1 < _len(toks) and toks[ft + 1][4] == "__future__":
            continue
        ins.append((a, "%s(%d); " % (sname, line)))
        if rname and kind == "name" and txt == "return":
            semi = [k for k in _range(ft + 1, lt) if toks[k][0] == "op" and toks[k][4] == ";"]
            if not semi:
                if lt == ft + 1:
                    ins.append((b, " %s(%d, None)" % (rname, line)))
                else:
                    ins.append((b, " %s(%d, (" % (rname, line)))
                    ins.append((toks[lt - 1][2], "))"))
    if not ins:
        return src
    ins = _sorted(ins, key=lambda x: x[0])
    s = lx.s
    out = []
    pos = 0
    for idx, text in ins:
        out.append("".join(s[pos:idx]))
        out.append(text)
        pos = idx
    out.append("".join(s[pos:]))
    return "".join(out)


# ================= working a line out, one small sum at a time =================
# While stepping, the expression on the line about to run is worked out part by part from the real values, so the app
# can say "c / 3 is 15 / 3, which is 5.0". Only plain built-in values and calls that change nothing are touched;
# anything else (the learner's own functions, files, iterators) is left alone and simply not shown.
_WORK_FNS = ("len", "int", "float", "str", "bool", "round", "abs", "min", "max", "sum", "sorted", "divmod", "repr", "ord", "chr")
_WORK_METHODS = {
    "str": ("upper", "lower", "strip", "lstrip", "rstrip", "split", "join", "replace", "startswith", "endswith", "count",
            "find", "title", "capitalize", "isdigit", "isalpha", "isalnum", "zfill", "partition", "ljust", "rjust", "center", "casefold", "removeprefix", "removesuffix", "isspace"),
    "list": ("count", "index"), "tuple": ("count", "index"), "dict": ("get",),
}
_WORK_OPS = {
    "Add": ("+", lambda a, b: a + b), "Sub": ("-", lambda a, b: a - b), "Mult": ("*", lambda a, b: a * b),
    "Div": ("/", lambda a, b: a / b), "FloorDiv": ("//", lambda a, b: a // b), "Mod": ("%", lambda a, b: a % b),
    "Pow": ("**", lambda a, b: a ** b), "BitOr": ("|", lambda a, b: a | b), "BitAnd": ("&", lambda a, b: a & b),
    "Eq": ("==", lambda a, b: a == b), "NotEq": ("!=", lambda a, b: a != b), "Lt": ("<", lambda a, b: a < b),
    "LtE": ("<=", lambda a, b: a <= b), "Gt": (">", lambda a, b: a > b), "GtE": (">=", lambda a, b: a >= b),
    "In": ("in", lambda a, b: a in b), "NotIn": ("not in", lambda a, b: a not in b),
    "Is": ("is", lambda a, b: a is b), "IsNot": ("is not", lambda a, b: a is not b),
}


class _NoWork(Exception):
    pass


def _plain(v, depth=0):
    t = _type(v)
    if v is None or t in (_bool, _int, _float):
        return True
    if t is _str:
        return _len(v) <= 2000
    if depth > 3 or t not in (_list, _tuple, _dict, _set) or _len(v) > 200:
        return False
    if t is _dict:
        for k in v:
            if not _plain(k, depth + 1) or not _plain(v[k], depth + 1):
                return False
        return True
    for x in v:
        if not _plain(x, depth + 1):
            return False
    return True


def _work_lines(code):
    """{line: (kind, the expression to work out, extra)} for every statement of the program."""
    import ast
    out = {}
    try:
        tree = ast.parse(code)
    except _BaseException:
        return out
    for n in _walk_nodes(tree, []):
        k = _type(n).__name__
        ln = _getattr(n, "lineno", None)
        if k in ("If", "While"):
            e = n.test
        elif k == "For":
            e = None
        elif k in ("Assign", "Return", "Expr", "AugAssign", "AnnAssign"):
            e = n.value
            if k == "Expr" and _type(e).__name__ == "Call" and _type(e.func).__name__ == "Name" and e.func.id == "print":
                k = "Print"
        elif k in ("Import", "ImportFrom", "Assert", "Raise", "Break", "Continue", "Pass", "Delete"):
            e = None
        else:
            continue
        if ln is not None and ln not in out:
            out[ln] = (k, e, n)
    return out


class _Work:
    def __init__(self, src_lines, frame):
        self.lines = src_lines
        self.loc = frame.f_locals
        self.glo = frame.f_globals
        self.rows = []

    def src(self, n):
        a, b = _getattr(n, "lineno", 0), _getattr(n, "end_lineno", 0)
        if a != b or not a:
            raise _NoWork()
        return self.lines[a - 1].encode("utf-8")[n.col_offset:n.end_col_offset].decode("utf-8") if not BRYTHON else self.lines[a - 1][n.col_offset:n.end_col_offset]

    def add(self, n, sub, v):
        if _len(self.rows) < 12:
            try:
                s = self.src(n)
            except _NoWork:
                return
            r = _safe_repr(v, 60)
            if s != r:
                self.rows.append([s, sub if sub != s and sub != r else "", r])

    def name(self, x):
        for d in (self.loc, self.glo):
            if x in d:
                v = d[x]
                if _plain(v):
                    return v
                raise _NoWork()
        raise _NoWork()

    def some(self, n):
        """Work out n if possible; parts that cannot be worked out are skipped."""
        try:
            return self.val(n)
        except _BaseException:
            return _NoWork

    def val(self, n):
        k = _type(n).__name__
        if k == "Constant":
            if _type(n.value) is _str:
                q = self.src(n)
                if "\\" in q:   # Brython's ast keeps the backslashes of a string as they were typed
                    return _BUILTINS["eval"](q, {})
            return n.value
        if k == "Name":
            return self.name(n.id)
        if k in ("List", "Tuple"):
            xs = [self.some(x) for x in n.elts]
            if _NoWork in xs:
                raise _NoWork()
            return xs if k == "List" else _tuple(xs)
        if k == "UnaryOp":
            v = self.val(n.operand)
            o = _type(n.op).__name__
            r = (not v) if o == "Not" else -v if o == "USub" else +v
            if o == "Not":
                self.add(n, "not " + _safe_repr(v, 40), r)
            return r
        if k == "BinOp":
            a, b = self.some(n.left), self.some(n.right)
            if a is _NoWork or b is _NoWork:
                raise _NoWork()
            o = _type(n.op).__name__
            sym, fn = _WORK_OPS[o]
            if o == "Pow" and (_type(b) not in (_int, _float) or abs(b) > 64 or abs(a) > 1000000):
                raise _NoWork()
            if o == "Mult" and (_type(a) in (_str, _list, _tuple) or _type(b) in (_str, _list, _tuple)) and max(a if _type(a) is _int else 0, b if _type(b) is _int else 0) > 200:
                raise _NoWork()
            r = fn(a, b)
            self.add(n, _safe_repr(a, 40) + " " + sym + " " + _safe_repr(b, 40), r)
            return r
        if k == "Compare":
            vs = [self.some(n.left)] + [self.some(c) for c in n.comparators]
            if _NoWork in vs:
                raise _NoWork()
            ok = True
            txt = _safe_repr(vs[0], 40)
            for i, op in enumerate(n.ops):
                sym, fn = _WORK_OPS[_type(op).__name__]
                txt += " " + sym + " " + _safe_repr(vs[i + 1], 40)
                ok = ok and fn(vs[i], vs[i + 1])
            self.add(n, txt, ok)
            return ok
        if k == "BoolOp":
            is_and = _type(n.op).__name__ == "And"
            r = None
            for x in n.values:
                r = self.val(x)
                if (is_and and not r) or (not is_and and r):
                    break
            self.add(n, "", r)
            return r
        if k == "IfExp":
            r = self.val(n.body if self.val(n.test) else n.orelse)
            return r
        if k == "Subscript":
            v = self.val(n.value)
            s = n.slice
            if _type(s).__name__ == "Slice":
                r = v[slice(*[None if p is None else self.val(p) for p in (s.lower, s.upper, s.step)])]
            else:
                r = v[self.val(s)]
            if not _plain(r):
                raise _NoWork()
            self.add(n, "", r)
            return r
        if k == "JoinedStr":
            for p in n.values:
                if _type(p).__name__ == "FormattedValue":
                    self.some(p.value)
            raise _NoWork()
        if k == "Call":
            args = [self.some(a) for a in n.args]
            if n.keywords or _NoWork in args:
                raise _NoWork()
            f = n.func
            if _type(f).__name__ == "Name" and f.id in _WORK_FNS and f.id not in self.loc and f.id not in self.glo:
                r = _BUILTINS[f.id](*args)
                txt = f.id + "(" + ", ".join([_safe_repr(a, 40) for a in args]) + ")"
            elif _type(f).__name__ == "Attribute":
                v = self.val(f.value)
                if f.attr not in _WORK_METHODS.get(_type(v).__name__, ()):
                    raise _NoWork()
                r = _getattr(v, f.attr)(*args)
                txt = _safe_repr(v, 40) + "." + f.attr + "(" + ", ".join([_safe_repr(a, 40) for a in args]) + ")"
            else:
                raise _NoWork()
            if not _plain(r):
                raise _NoWork()
            self.add(n, txt, r)
            return r
        raise _NoWork()


def _back(f):
    """The calling frame. In Brython a generator expression's frame is its own caller, which would never end."""
    b = f.f_back
    return None if b is f else b


class _Tracer:
    def __init__(self, sess):
        self.sess = sess
        self.steps = []
        self.on = True
        self.seg = "program"
        self.full = False
        self.ids = {}
        self.keep = []
        self.hidden = _set([sess.gname, sess.wname, sess.gname + "s", sess.gname + "i", sess.gname + "r"])
        self.focus = ""
        self.errs = []
        self.lines = {}
        self.src_lines = []
        self.worked = {}

    def work(self, line, f):
        """What the expression on this line comes to, part by part (see _Work); None when there is nothing to show."""
        k = self.lines.get(line)
        if k is None or self.worked.get(line, 0) >= 12 or _len(self.steps) > 400:
            return None
        self.worked[line] = self.worked.get(line, 0) + 1
        w = _Work(self.src_lines, f)
        e = {"k": k[0]}
        v = _NoWork
        if k[0] == "AugAssign":
            a = w.some(k[2].target)
            b = w.some(k[1])
            sym, fn = _WORK_OPS.get(_type(k[2].op).__name__, (None, None))
            if sym and a is not _NoWork and b is not _NoWork and _type(a) in (_int, _float, _str) and _type(b) in (_int, _float, _str) and sym != "**" and not (sym == "*" and _type(a) is not _type(b)):
                w.rows.append([w.src(k[2].target) + " " + sym + " " + w.src(k[1]), _safe_repr(a, 40) + " " + sym + " " + _safe_repr(b, 40), _safe_repr(fn(a, b), 60)])
        elif k[0] == "Print":
            for x in k[1].args:
                w.some(x)
        elif k[1] is not None:
            v = w.some(k[1])
        if k[0] in ("If", "While") and v is not _NoWork:
            e["t"] = 1 if v else 0
        if w.rows:
            e["w"] = w.rows
        return e

    def hid(self, v):
        k = id(v)
        h = self.ids.get(k)
        if h is None:
            h = _len(self.ids) + 1
            self.ids[k] = h
            self.keep.append(v)
        return h

    def enc(self, v, heap, depth):
        t = _type(v)
        if v is None or t in (_bool, _int, _float, complex):
            return ["v", _safe_repr(v, 60)]
        if t is _str:
            return ["v", _safe_repr(v, 80)]
        if t in (_list, _tuple, _dict, _set, frozenset):
            h = self.hid(v)
            if _str(h) not in heap and depth < 4:
                heap[_str(h)] = None
                items = []
                n = 0
                if t is _dict:
                    for k in _list(v.keys()):
                        if n >= 25:
                            break
                        items.append([self.enc(k, heap, depth + 1), self.enc(v[k], heap, depth + 1)])
                        n += 1
                else:
                    seq = _list(v)
                    if t in (_set, frozenset):
                        try:
                            seq = _sorted(seq, key=_repr)
                        except _BaseException:
                            pass
                    for x in seq[:25]:
                        items.append(self.enc(x, heap, depth + 1))
                heap[_str(h)] = [t.__name__, items, _len(v)]
            return ["r", h]
        if t.__name__ in ("function", "builtin_function_or_method", "method"):
            return ["fn", _getattr(v, "__name__", "?")]
        if t is _type:
            return ["v", "<class %s>" % _getattr(v, "__name__", "?")]
        if t.__name__ == "module":
            return None
        if t is range:
            return ["v", _repr(v)]
        return ["v", _safe_repr(v, 80)]

    def vars_of(self, d, heap, module):
        out = {}
        n = 0
        for k in _list(d):
            if n >= 40:
                break
            if not _isinstance(k, _str) or k.startswith("__") or k.startswith("$") or k in self.hidden or k.startswith("_lime") or k == "_":
                continue
            v = d[k]
            if module and _type(v).__name__ == "module":
                continue
            e = self.enc(v, heap, 0)
            if e is not None:
                out[k] = e
                n += 1
        return out

    def snap(self, line, f, extra=None):
        if not self.on or self.full:
            return
        if _len(self.steps) >= MAX_STEPS:
            self.full = True
            return
        while f is not None and f.f_code.co_filename != FILENAME:
            f = _back(f)
        chain = []
        while f is not None and f.f_code.co_filename == FILENAME:
            chain.append(f)
            f = _back(f)
        chain.reverse()
        if _len(chain) > 1:   # the frame of a generator expression only confuses: leave it out
            chain = [x for x in chain if x.f_code.co_name != "<genexpr>"] or chain
        heap = {}
        frames = []
        wk = None
        if chain and not (extra and ("ret" in extra or "end" in extra)):
            try:
                wk = self.work(line, chain[-1])
            except _BaseException as e:
                self.errs.append("work: " + _repr(e))
        for i, fr in enumerate(chain):
            name = fr.f_code.co_name
            module = name == "<module>"
            ln = line if i == _len(chain) - 1 else fr.f_lineno
            frames.append([name, ln, self.vars_of(fr.f_globals if module else fr.f_locals, heap, module)])
        try:
            olen = _len(sys.stdout.getvalue())
        except _BaseException:
            olen = 0
        st = {"l": line, "s": self.seg, "f": frames, "h": heap, "o": olen}
        if wk:
            st["k"] = wk["k"]
            if "w" in wk:
                st["w"] = wk["w"]
            if "t" in wk:
                st["t"] = wk["t"]
        if extra:
            st.update(extra)
        self.steps.append(st)

    def hooks(self):
        tr = self

        def step(n):
            try:
                tr.snap(n, sys._getframe(1))
            except _BaseException as e:
                tr.errs.append(_repr(e))
            return False

        def step_iter(n, it):
            fr = sys._getframe(1)
            for x in it:
                try:
                    tr.snap(n, fr)
                except _BaseException:
                    pass
                yield x
            try:
                tr.snap(n, fr, {"end": 1})
            except _BaseException:
                pass
        def step_ret(n, v):
            try:
                if tr.on and not tr.full and tr.steps:
                    heap = {}
                    e = tr.enc(v, heap, 0)
                    tr.snap(n, sys._getframe(1), {"ret": e, "rh": heap})
            except _BaseException:
                pass
            return v
        return step, step_iter, step_ret

    def final(self, ns, out):
        if self.full or not self.steps:
            return
        heap = {}
        self.steps.append({"l": 0, "s": "program", "f": [["<module>", 0, self.vars_of(ns, heap, True)]], "h": heap,
                           "o": _len(out), "done": 1})


def trace_code(code, tests_src="", focus="", files=None):
    """Like run_code, plus "steps": a snapshot before every line. With focus = a check's label, the program's own run
    is recorded and then the steps inside that one check (seg "check"), so a wrong answer can be stepped through."""
    _restore_self()
    code = _str(code).replace("\r\n", "\n")
    notes = []
    sess = _Session(code, notes)
    files = _files_arg(files)
    if files is not None:
        sess.set_files(files)
    sess.files0 = files
    tr = _Tracer(sess)
    sess.tracer = tr
    lx = _Lex(code)
    try:
        _compile(code, FILENAME, "exec")
        traced = _step_rewrite(code, sess.gname + "s", sess.gname + "i", lx, sess.gname + "r")
    except _SyntaxError:
        traced = None
    if traced is not None:
        tr.lines = _work_lines(code)
        tr.src_lines = code.split("\n")
        try:
            _compile(traced, FILENAME, "exec")
        except _SyntaxError:
            traced = None
            notes.append("Lime could not step through this code, so it ran it normally.")
    ns = _new_ns()
    out, err = _run(code, ns, sess, traced)
    if err is None:
        tr.final(ns, out)
    elif tr.steps:
        tr.steps[-1]["err"] = 1
    if _len(out) > 20000:
        out = out[:20000] + "\n... output cut ..."
    results = []
    if tests_src and err is None:
        tr.on = False
        tr.focus = _str(focus or "")
        _run_tests(code, tests_src, ns, out, sess, results)
    if tr.full:
        notes.append("Step-through keeps the first %d steps; the program went on after that." % MAX_STEPS)
    e = err or {}
    return _jdump({"out": out, "error": e.get("text"), "results": results, "etype": e.get("etype"),
                   "eline": e.get("line"), "trace": e.get("trace"), "notes": notes, "steps": tr.steps,
                   "traced": traced is not None, "terrs": tr.errs[:3]})



_SELF = None


def _restore_self():
    """Put back this module's own names if learner code reached them (e.g. via sys.modules)."""
    if _SELF is None:
        return
    g = globals()
    for k, v in _SELF.items():
        if g.get(k) is not v:
            g[k] = v


_SELF = dict(globals())


if window is not None:
    window.pyRun = run_code
    window.pyTrace = trace_code
    window.pyReady = True
else:
    # Web Worker entry point: app.html runs learner code in a worker, where there is no window.
    # The worker's JS takes pyRun once at start-up and then deletes it from the worker's globals.
    try:
        import browser as _browser
        if getattr(_browser, "is_webworker", False):
            _browser.self.pyRun = run_code
            _browser.self.pyTrace = trace_code
            _browser.self.pyReady = True
    except Exception:
        pass
