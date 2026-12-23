"""The skills the lessons train, for the map of everything learned and for practice by skill (app.html, "skills").
Each: (id, name, the lesson that teaches it first, one plain line, the test on a program's syntax tree).
build.py marks every exercise, prediction, reading and job with the skills its solution really uses, so nothing has to be
tagged by hand and new lessons join by themselves. The order here is the order on screen, from the first lesson to the last.
The test gets a helper `u`: u.node("For") any such node, u.call("len") a call of that name or method, u.op("Mod") an operator, u.name("x") a name.
"""

SKILLS = [
    ("print", "Printing", "py01", "`print`, with `sep` and `end`", lambda u: u.kw("print", "sep") or u.kw("print", "end") or u.only("print")),
    ("maths", "Calculating", "py01", "`+ - * / **` and what is worked out first", lambda u: u.op("Mult", "Div", "Pow", "Add", "Sub") and not u.node("For", "While", "FunctionDef")),
    ("divmod", "Whole and left over", "py01", "`//` and `%`", lambda u: u.op("FloorDiv", "Mod") or u.call("divmod")),
    ("convert", "Text to number", "py02", "`int`, `float`, `str`", lambda u: u.call("int", "float", "str")),
    ("round", "Rounding", "py02", "`round`, `:.2f`, and why decimals drift", lambda u: u.call("round", "isclose") or u.spec(".")),
    ("fstring", "f-strings", "py02", "values inside text: `f\"{x}\"`", lambda u: u.node("JoinedStr")),
    ("if", "Decisions", "py03", "`if`, `elif`, `else`", lambda u: u.node("If", "IfExp")),
    ("logic", "and, or, not", "py03", "conditions with several parts, truthy and falsy", lambda u: u.node("BoolOp") or u.op("Not")),
    ("for", "for loops", "py03", "the same steps for every item", lambda u: u.node("For")),
    ("while", "while loops", "py03", "repeat until something changes", lambda u: u.node("While")),
    ("range", "Counting with range", "py03", "`range(stop)`, `range(start, stop, step)`", lambda u: u.call("range")),
    ("def", "Functions", "py04", "`def`, parameters, `return`", lambda u: u.node("FunctionDef")),
    ("recursion", "Recursion", "py04", "a function that calls itself", lambda u: u.recursive()),
    ("slice", "Positions and slices", "py05", "`x[0]`, `x[-1]`, `x[1:3]`", lambda u: u.node("Slice") or u.index()),
    ("strings", "Text methods", "py05", "`upper`, `strip`, `replace`, `startswith`", lambda u: u.call("upper", "lower", "casefold", "strip", "lstrip", "rstrip", "replace", "startswith", "endswith", "title", "find", "isdigit", "isalpha", "ljust", "rjust", "center", "zfill")),
    ("split", "Cut and join text", "py05", "`split`, `join`, `partition`", lambda u: u.call("split", "join", "partition", "splitlines")),
    ("lists", "Building lists", "py06", "`append`, `pop`, `+=` on lists", lambda u: u.call("append", "extend", "insert", "pop", "remove")),
    ("comp", "Lists in one line", "py06", "`[x for x in xs if ...]`", lambda u: u.node("ListComp", "GeneratorExp", "DictComp", "SetComp")),
    ("sort", "Sorting and best of", "py06", "`sorted`, `key=`, `max`, `min`", lambda u: u.call("sorted", "sort", "max", "min", "reversed")),
    ("unpack", "Tuples and unpacking", "py06", "`a, b = b, a`, `zip`, `enumerate`", lambda u: u.unpack() or u.call("zip", "enumerate")),
    ("copy", "Same list or a copy", "py06", "two names, one list; what a copy shares", lambda u: u.call("copy", "deepcopy") or u.call("dict", "list") and u.call("append") or u.alias()),
    ("dict", "Dictionaries", "py07", "look things up by name", lambda u: u.node("Dict", "DictComp") or u.call("items", "keys", "values", "setdefault")),
    ("group", "Counting and grouping", "py07", "`d.get(k, 0) + 1`, `setdefault(k, [])`", lambda u: u.call("setdefault", "Counter", "defaultdict") or u.call("get") and u.op("Add")),
    ("set", "Sets", "py07", "unique things, `&`, `|`, `-`", lambda u: u.node("Set", "SetComp") or u.call("set")),
    ("errors", "Errors", "py08", "`try`, `except`, `raise`", lambda u: u.node("Try", "Raise")),
    ("files", "Files and folders", "au01", "`Path`, `open`, `read_text`", lambda u: u.call("Path", "open", "read_text", "write_text", "iterdir", "glob", "mkdir")),
    ("regex", "Patterns", "au03", "`re.search`, `re.sub`, groups", lambda u: u.name("re")),
    ("template", "Templates", "au04", "one letter, many names", lambda u: u.call("Template", "substitute", "safe_substitute", "fill", "wrap")),
    ("tables", "CSV and JSON", "au05", "tables and data other programs read", lambda u: u.name("csv", "json")),
    ("dates", "Dates and times", "au06", "`date`, `datetime`, `timedelta`", lambda u: u.name("date", "datetime", "timedelta")),
]
