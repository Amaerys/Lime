from dsl import *

ROOMS = '''ROOMS = {
    "hall": {"text": "A dusty hall.", "exits": {"north": "kitchen"}, "items": ["lamp"]},
    "kitchen": {"text": "A cold kitchen.", "exits": {"south": "hall", "down": "cellar"}, "items": []},
    "cellar": {"text": "A dark cellar.", "exits": {"up": "kitchen"}, "items": ["key"]},
}
'''

LESSON = lesson(
    "row08", "row", 8, "A tiny text adventure", 45,
    """
    A world in a dict, a player in another, and one function that turns a command into the next state. Small games, menus and robots are all built like this.
    """,
    [
        "Describe a world as data instead of a tower of ifs",
        "Keep everything that changes in one place, the state",
        "Turn typed text into a command, whatever people type",
        "Write a step function you can test without playing",
    ],
    [
        H("The world is data"),
        P("""
        You could write `if room == "hall"` a hundred times. Do not. Put the rooms in a dict: a text, the exits, the things that lie there. The code that walks through the world is then the same for three rooms or three hundred.
        """),
        CODE(ROOMS + '''
here = "hall"
print(ROOMS[here]["text"])
print("exits:", ", ".join(ROOMS[here]["exits"]))
here = ROOMS[here]["exits"]["north"]
print(ROOMS[here]["text"])
'''),
        P("""
        Read `ROOMS[here]["exits"]["north"]` from the left: the room, its exits, the one to the north. What you get is the **name** of the next room, which is all you need to be there.
        """),
        H("State: everything that can change"),
        P("""
        Where the player is and what the player carries: that is the **state**. Keep it in one dict. Then saving the game is saving one dict, and undo is keeping the old one.
        """),
        CODE("""
        state = {"room": "hall", "bag": []}
        before = {"room": state["room"], "bag": list(state["bag"])}
        state["bag"].append("lamp")
        state["room"] = "kitchen"
        print(state)
        print(before)
        """),
        NOTE("trap", """
        `before = dict(state)` copies the dict but not the list inside: both would share one bag. Copy the inner list too, with `list(...)`.
        """),
        H("What did they type?"),
        P("""
        People type `go north`, `North`, `n` or nothing. Cut the text into words, take the first as the verb and the rest as the object. A small dict translates short forms.
        """),
        WALK("w-command", "From typed text to a command",
             '''SHORT = {"n": "north", "s": "south", "u": "up", "d": "down"}
typed = "  Go N "
words = [SHORT.get(w, w) for w in typed.lower().split()]
if words and words[0] == "go":
    words = words[1:]
print(words)
''',
             {3: "split drops the spaces. SHORT.get(w, w) means: the long form if there is one, otherwise the word itself.",
              5: "`go` carries no information here, so drop it. north alone says the same.",
              6: "Whatever was typed, the rest of the program sees one form only."},
             ask=[(4, "words", "Line 3 just ran. What is `words` now?")]),
        H("One step"),
        P("""
        The heart of the game is one function: **old state and command in, new state and message out**. It does not print and it does not ask. So you can test it with a line of code, and play a whole game from a list of commands.
        """),
        CODE('''def step(state, command):
    if command == "wait":
        return {"turn": state["turn"] + 1}, "Time passes."
    return state, "I do not understand."

state = {"turn": 0}
for command in ["wait", "dance", "wait"]:
    state, message = step(state, command)
    print(message, state)
'''),
        NOTE("deep", """
        A thing that is always in one of a number of states and moves between them on certain signals is called a **state machine**. Lifts, washing machines and traffic lights are state machines. You will meet them again in the Cloister.
        """),
    ],
    [
        EX("look", "Describe a room",
           """
           Write `look(room)` that takes one room (a dict with `text`, `exits` and `items`) and returns one string:

           - the text
           - then ` You see: lamp, key.` if there are items
           - then ` Exits: north, down.`

           For a room with the text `A dusty hall.`, a lamp and one exit north: `"A dusty hall. You see: lamp. Exits: north."`
           """,
           "def look(room):\n    pass\n",
           """
           f = ns.get("look")
           check_eq("a room with a lamp", lambda: f({"text": "A dusty hall.", "exits": {"north": "kitchen"}, "items": ["lamp"]}), "A dusty hall. You see: lamp. Exits: north.", "\\", \\".join(...) puts commas between the names.")
           check_eq("an empty room", lambda: f({"text": "A cold kitchen.", "exits": {"south": "hall", "down": "cellar"}, "items": []}), "A cold kitchen. Exits: south, down.", "Only add the 'You see' part when the list is not empty.")
           """,
           "Start with `out = room[\"text\"]` and add the parts. Joining a dict joins its keys.",
           """
           def look(room):
               out = room["text"]
               if room["items"]:
                   out += " You see: " + ", ".join(room["items"]) + "."
               return out + " Exits: " + ", ".join(room["exits"]) + "."
           """),
        EX("command", "What did they mean?",
           """
           Write `command(typed)` that returns a pair `(verb, thing)`:

           - capitals and extra spaces do not matter
           - a direction, long or short (`north n south s up u down d`), with or without `go`, gives `("go", "north")` and so on
           - anything else gives the first word and the rest, joined with single spaces: `"Take  old lamp"` gives `("take", "old lamp")`
           - nothing typed gives `("", "")`
           """,
           "def command(typed):\n    pass\n",
           """
           f = ns.get("command")
           check_eq("go north", lambda: f("Go North"), ("go", "north"))
           check_eq("a single letter", lambda: f(" d "), ("go", "down"), "A direction alone means go. Translate the short forms with a dict.")
           check_eq("go with a letter", lambda: f("go u"), ("go", "up"))
           check_eq("take something", lambda: f("Take  old lamp"), ("take", "old lamp"), "words[0] and \\" \\".join(words[1:])")
           check_eq("one word", lambda: f("look"), ("look", ""))
           check_eq("nothing", lambda: f("   "), ("", ""), "Check for an empty list before you use words[0].")
           """,
           "Make `words`; return early when it is empty; drop a leading `go` if more follows; if the first word is in your dict of directions, return `(\"go\", that)`.",
           """
           DIRS = {"n": "north", "s": "south", "u": "up", "d": "down",
                   "north": "north", "south": "south", "up": "up", "down": "down"}

           def command(typed):
               words = typed.lower().split()
               if not words:
                   return ("", "")
               if words[0] == "go" and len(words) > 1:
                   words = words[1:]
               if words[0] in DIRS:
                   return ("go", DIRS[words[0]])
               return (words[0], " ".join(words[1:]))
           """),
        EX("sharedbag", "Repair the save game",
           """
           The save was made while the bag was empty, so this should print `[]` and then `['lamp']`. It prints the lamp twice. Repair the line that makes the save.
           """,
           """
           state = {"room": "hall", "bag": []}
           save = dict(state)
           state["bag"].append("lamp")
           print(save["bag"])
           print(state["bag"])
           """,
           """
           check_eq("the save stays empty", lambda: out.strip().split("\\n"), ["[]", "['lamp']"], "dict(state) copies the dict, but both dicts hold the same list. STEP shows it: two names, one box.")
           check_eq("the save knows the room", lambda: ns["save"]["room"], "hall")
           """,
           "`save = {\"room\": state[\"room\"], \"bag\": list(state[\"bag\"])}`",
           """
           state = {"room": "hall", "bag": []}
           save = {"room": state["room"], "bag": list(state["bag"])}
           state["bag"].append("lamp")
           print(save["bag"])
           print(state["bag"])
           """, kind="fix"),
        EX("path", "Walk a route",
           """
           The map is a dict from room to exits. Write `walk(world, start, route)` that follows a list of directions and returns the room you end in. A direction that does not exist there is ignored: you bump into the wall and stay.
           """,
           "def walk(world, start, route):\n    pass\n",
           """
           f = ns.get("walk")
           W = {"hall": {"north": "kitchen"}, "kitchen": {"south": "hall", "down": "cellar"}, "cellar": {"up": "kitchen"}}
           check_eq("two steps", lambda: f(W, "hall", ["north", "down"]), "cellar")
           check_eq("into the wall and on", lambda: f(W, "hall", ["down", "north"]), "kitchen", "world[here].get(direction, here) stays put when there is no such exit.")
           check_eq("no steps", lambda: f(W, "cellar", []), "cellar")
           """,
           "`here = start`; for each direction `here = world[here].get(direction, here)`.",
           """
           def walk(world, start, route):
               here = start
               for direction in route:
                   here = world[here].get(direction, here)
               return here
           """),
        EX("step", "THE TOOL: the game itself",
           """
           `ROOMS` is given. Write `step(state, verb, thing)` that returns a pair: the new state and a message. The state is `{"room": ..., "bag": [...], "taken": [...]}`. **Never change the state you were given**; build a new one.

           - `go`: if the room has that exit, move there; the message is the new room's text. Otherwise the message is `"No way."`
           - the cellar is dark: going there without `"lamp"` in the bag gives `"Too dark."` and you stay
           - `take`: if the thing lies in this room and is not in `taken`, it goes into `bag` and `taken`; message `"Taken."` Otherwise `"Not here."`
           - anything else: `"What?"`
           """,
           ROOMS + "\ndef step(state, verb, thing):\n    pass\n",
           """
           f = ns.get("step")
           def play(moves):
               s = {"room": "hall", "bag": [], "taken": []}
               said = []
               for v, t in moves:
                   s, m = f(s, v, t)
                   said.append(m)
               return (s["room"], s["bag"], said)
           check_eq("walk to the kitchen", lambda: play([("go", "north")]), ("kitchen", [], ["A cold kitchen."]))
           check_eq("no such exit", lambda: play([("go", "up")]), ("hall", [], ["No way."]))
           check_eq("the cellar needs the lamp", lambda: play([("go", "north"), ("go", "down")]), ("kitchen", [], ["A cold kitchen.", "Too dark."]), "Check for the cellar before you move.")
           check_eq("a whole game", lambda: play([("take", "lamp"), ("go", "north"), ("go", "down"), ("take", "key")]), ("cellar", ["lamp", "key"], ["Taken.", "A cold kitchen.", "A dark cellar.", "Taken."]))
           check_eq("only once", lambda: play([("take", "lamp"), ("take", "lamp")]), ("hall", ["lamp"], ["Taken.", "Not here."]), "Remember in state[\\"taken\\"] what is gone from its room.")
           check_eq("nonsense", lambda: play([("dance", "")]), ("hall", [], ["What?"]))
           def same():
               s = {"room": "hall", "bag": [], "taken": []}
               f(s, "take", "lamp")
               return s
           check_eq("the old state is untouched", same, {"room": "hall", "bag": [], "taken": []}, "state[\\"bag\\"] + [thing] makes a new list; append changes the old one.")
           """,
           "Make `new = {\"room\": state[\"room\"], \"bag\": list(state[\"bag\"]), \"taken\": list(state[\"taken\"])}` at the top. Change only `new`, and return `(new, message)`.",
           ROOMS + '''
def step(state, verb, thing):
    new = {"room": state["room"], "bag": list(state["bag"]), "taken": list(state["taken"])}
    room = ROOMS[state["room"]]
    if verb == "go":
        target = room["exits"].get(thing)
        if target is None:
            return new, "No way."
        if target == "cellar" and "lamp" not in new["bag"]:
            return new, "Too dark."
        new["room"] = target
        return new, ROOMS[target]["text"]
    if verb == "take":
        if thing in room["items"] and thing not in new["taken"]:
            new["bag"].append(thing)
            new["taken"].append(thing)
            return new, "Taken."
        return new, "Not here."
    return new, "What?"
'''),
    ],
    [
        PRED("""
        a = {"bag": ["key"]}
        b = dict(a)
        b["bag"].append("map")
        b["room"] = "hall"
        print(a)
        """, "`dict(a)` makes a new dict, so the room is only in b. But both hold the same list, so the map appears in a as well.", {"{'bag': ['key']}": "The dict was copied, the list inside was not."}, id="p-shallow"),
        PRED("""
        exits = {"north": "kitchen", "up": "attic"}
        print(exits.get("down", "wall"))
        print("up" in exits, "attic" in exits)
        """, "`get` returns the second value when the key is missing. `in` looks at the keys, not at the values.", {"wall\nTrue True": "`in` on a dict only looks at the keys."}, id="p-exits"),
        PRED("""
        words = "take the old lamp".split()
        verb, *rest = words
        print(verb, len(rest), rest[-1])
        """, "The star collects the three other words in a list; the last one is lamp.", id="p-verb"),
        PRED("""
        def step(n, c):
            if c == "+":
                return n + 1
            if c == "x":
                return n * 2
            return n

        n = 1
        for c in "+x?+":
            n = step(n, c)
        print(n)
        """, "1, then 2, then 4, the question mark changes nothing, then 5. The new state always goes in for the next command.", {"6": "The unknown command returns n unchanged."}, id="p-machine"),
        PRED("""
        world = {"a": {"next": "b"}, "b": {"next": "c"}, "c": {}}
        here = "a"
        while world[here]:
            here = world[here]["next"]
        print(here)
        """, "The loop runs as long as the room has exits. An empty dict is falsy, so it stops in c.", id="p-chain"),
    ],
    [
        CARD("What belongs in the **state** of a game?", "Everything that can change: where the player is, what is carried, what is gone. Nothing else.", "c-state"),
        CARD("Why put the rooms in a dict instead of writing ifs?", "The code stays the same however many rooms there are; a new room is new data.", "c-data"),
        CARD("`b = dict(a)` and `a` holds a list. What is shared?", "The list. Only the outer dict is new. Copy the inside too: `list(a[\"bag\"])`.", "c-shallow"),
        CARD("What should a step function take and return?", "Take the old state and a command; return the new state and a message. No print, no input.", "c-step"),
        CARD("Why should the step function not print?", "Then a test can call it and compare the result, and a whole game can be played from a list.", "c-pure"),
        CARD("`d.get(w, w)`: when is that useful?", "To translate a word if there is a translation, and keep it otherwise.", "c-getw"),
    ],
    cheat=[
        ("ROOMS[here][\"exits\"].get(way)", "the next room, or None"),
        ("here = exits.get(way, here)", "move, or stay"),
        ("verb, *rest = words", "first word, the others"),
        ("SHORT.get(w, w)", "translate if possible"),
        ("{\"room\": s[\"room\"], \"bag\": list(s[\"bag\"])}", "a real copy of the state"),
        ("state, message = step(state, command)", "one turn"),
    ],
)
