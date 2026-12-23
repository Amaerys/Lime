from dsl import *

CITY = city(
    "row08",
    opener="The last house on the row has no number and a door that asks questions. Whoever built it liked games, and forgot to finish this one.",
    scene="""
    At the end of the row stands a narrow house. Its door has a brass grille and a slot of paper. Tilda says her grandmother used to play with it.

    Type something, says the paper. Predict what the door answers, then run it:

    ```
    state = {"door": "shut"}
    for word in ["Open", "open "]:
        if word == "open":
            state["door"] = "open"
        print(repr(word), "->", state["door"])
    ```

    "It heard you twice and understood you never," says NIT. "A capital, and a space. It is a door that wants to be a game. It needs to learn what people type, and to remember where they are. I will hold the lamp."
    """,
    jobs=[
        JOB("story", "door", "The door remembers",
            """
            The door is a small state machine. Write `door(state, word)` that returns the new state as a string. Spaces and capitals in `word` do not matter.

            - `"locked"` and `unlock` gives `"shut"`
            - `"shut"` and `open` gives `"open"`; `"shut"` and `lock` gives `"locked"`
            - `"open"` and `close` gives `"shut"`
            - every other word leaves the state as it is
            """,
            "def door(state, word):\n    pass\n",
            """
            f = ns.get("door")
            check_eq("unlock", lambda: f("locked", " Unlock "), "shut", "Tidy the word with .strip().lower() first.")
            check_eq("a locked door does not open", lambda: f("locked", "open"), "locked", "Only the pairs in the list do anything.")
            def night():
                s = "open"
                for w in ["close", "lock", "open", "unlock", "OPEN"]:
                    s = f(s, w)
                return s
            check_eq("five words in a row", night, "open")
            check_eq("nonsense", lambda: f("shut", "sing"), "shut")
            """,
            "A dict with pairs as keys is the shortest way: `{(\"locked\", \"unlock\"): \"shut\", ...}.get((state, word), state)`.",
            """
            MOVES = {("locked", "unlock"): "shut", ("shut", "open"): "open",
                     ("shut", "lock"): "locked", ("open", "close"): "shut"}

            def door(state, word):
                return MOVES.get((state, word.strip().lower()), state)
            """),
        JOB("repair", "wall", "Repair the walk through the wall",
            """
            Walking into a wall stops the program with a `KeyError`. It should print `hall`: no exit, no move. Repair the line that walks.
            """,
            """
            world = {"hall": {"north": "kitchen"}, "kitchen": {"south": "hall"}}
            here = "hall"
            for way in ["up", "north", "south"]:
                here = world[here][way]
            print(here)
            """,
            """
            check_eq("ends in the hall", lambda: out.strip(), "hall", "There is no key 'up' in the hall. dict.get can give you a default instead of an error.")
            def other():
                n2, o2 = rerun('for way in ["up", "north", "south"]:', 'for way in ["north", "north"]:')
                return o2.strip()
            check_eq("bump in the kitchen", other, "kitchen")
            """,
            "`world[here].get(way, here)`",
            """
            world = {"hall": {"north": "kitchen"}, "kitchen": {"south": "hall"}}
            here = "hall"
            for way in ["up", "north", "south"]:
                here = world[here].get(way, here)
            print(here)
            """, kind="fix"),
    ],
    read=[
        READ("r-undo", "The way back",
             """
             past = []
             here = "hall"
             for word in ["kitchen", "cellar", "undo", "garden", "undo", "undo"]:
                 if word == "undo":
                     if past:
                         here = past.pop()
                 else:
                     past.append(here)
                     here = word
                 print(here, end=" ")
             """,
             "Every move first puts the old room on the pile; undo takes the top one back. So after the cellar we are in the kitchen again, then the garden, then back twice: kitchen, hall. A list used like this is called a stack."),
    ],
    parsons=[
        PARSONS("p-light", "The traffic light",
                "Order the lines so the light goes through four changes from red and prints `red green amber red green`. One line is a decoy.",
                ["after = {\"red\": \"green\", \"green\": \"amber\", \"amber\": \"red\"}",
                 "light = \"red\"",
                 "seen = [light]",
                 "for turn in range(4):",
                 "    light = after[light]",
                 "    seen.append(light)",
                 "print(\" \".join(seen))"],
                """
                check("five lights", lambda: out.strip() == "red green amber red green")
                """,
                distractors=["    light = after[\"red\"]"]),
    ],
    teach=TEACH(
        "Explain to Tilda how the door can remember anything, and why the program is easier to trust when one function makes every move.",
        "Everything that can change is kept in one place, the state: which room, what is in the bag. A function takes the old state and one command and gives back the new state with a message. It does not print and does not change the old state. So the program is always the same small move, repeated. You can test the function with a single line, replay a whole game from a list of commands, and go back by keeping the old states.",
        points=[
            "the state holds everything that can change",
            "old state and command in, new state and message out",
            "the function neither prints nor changes the old state",
            "that makes it easy to test, to replay and to undo",
        ]),
    terms=[
        TERM("state", "Everything a program must remember to carry on: here the room and the bag.", "`{\"room\": \"hall\", \"bag\": []}`", "Spreading it over many separate names, so that saving it forgets one.", q="What is the state of a program? Give an example.", id="t-state"),
        TERM("state machine", "Something that is always in one of a few states and moves between them on certain signals.", "a traffic light, a door, a washing machine", "Allowing a move from every state, such as opening a locked door.", q="What is a state machine?", id="t-machine"),
        TERM("shallow copy", "A copy of the outside only: a new dict or list that still holds the same inner objects.", "`dict(state)`, `list(rows)`", "Believing that the inner list was copied too.", q="What does a shallow copy share with the original?", id="t-shallow"),
    ],
    nit_right=[
        "Correct. The door has let you in, and says *mind the step*. I believe that was a joke about your function.",
        "Accepted. It remembers where you are and nothing it does not need. An example to us all, except me.",
    ],
)
