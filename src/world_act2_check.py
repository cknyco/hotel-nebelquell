"""Proofs for "The Night of the Masks", used by export.py: the case is fair, and no way through the house gets stuck. The dealing follows
web/js/sim/case.js. That "What now?" leads to the best ending is played in tests/act2.test.js."""
from math import hypot


def check_case(check, world, flags):
    """Three facts single out each of the six, the slips have their places, and every test in the notebook can come true."""
    case, rooms = world["case"], world["rooms"]
    for column in case["columns"]:
        facts = [f["id"] for f in case["facts"] if f["column"] == column["id"]]
        patterns = {tuple(o["facts"]) for o in column["options"]}
        check(len(facts) == 3 and len(column["options"]) == len(patterns) == 6, f"case: {column['id']} is not six by three facts")
    for f in case["facts"]:
        check(f["yes"].keys() == f["no"].keys() and f["yes"] != f["no"], f"case: fact {f['id']} lacks a wording")
    where = next(c for c in case["columns"] if c["id"] == "place")
    check(all(o["id"] in rooms for o in where["options"]), "case: a place is not a room")
    old = case["old"]
    for spot in case["spots"]:
        check(spot["room"] in rooms, f"{spot['id']}: no such room")
        check(spot["step"].startswith(rooms[spot["room"]]["name"] + ": "), f"{spot['id']}: its step does not begin with the room")
    in_old = [s for s in case["spots"] if s["room"] in old["rooms"]]
    always = [s for s in case["spots"] if s.get("always")]
    check(len(in_old) >= max(old["slips"]), "case: too few places in the old rooms")
    check(len(case["spots"]) - len(in_old) >= 9 - min(old["slips"]) and all(s not in in_old for s in always), "case: too few places")

    guests = world["endings"]["guests"]
    couple = [place[:2] for place in world["dialogue"][guests["dialogue"]]["stage"].values()]
    for i, (x, y) in enumerate(d["pos"] for d in guests["dancers"]):
        free = all(hypot(max(b[0] - x, x - b[2], 0), max(b[1] - y, y - b[3], 0)) > 0.35
                   for b in (s["box"] for s in rooms[guests["room"]]["solids"]))
        check(free and all(hypot(x - a, y - b) > 0.9 for a, b in couple), f"guests: dancer {i} has no room to dance")

    things = {"read": world["notes"].keys(), "visited": rooms.keys()}
    for line in world["notebook"]["journal"]:
        kind, _, id = line["id"].partition(":")
        check(id in things.get(kind, ()) if id else line["id"] in flags, f"notebook: {line['id']} can never hold")


def deal(case, dice):
    """The guilty three, and the place of each of the nine slips."""
    answer = {c["id"]: dice.choice(c["options"]) for c in case["columns"]}
    is_old = lambda s: s["room"] in case["old"]["rooms"]
    old, always = [s for s in case["spots"] if is_old(s)], [s for s in case["spots"] if s.get("always")]
    new = [s for s in case["spots"] if not is_old(s) and s not in always]
    count = dice.choice(case["old"]["slips"])
    places = always + dice.sample(old, count) + dice.sample(new, 9 - count - len(always))
    dice.shuffle(places)
    return answer, {f["id"]: place for f, place in zip(case["facts"], places)}


def night(base):
    """A walkthrough that also knows the lift, the slips, the Midnight Clock and the guest book."""

    class Night(base):
        def __init__(self, world, dice):
            super().__init__(world, dice)
            self.case = world["case"]
            self.answer, self.places = deal(self.case, dice)
            self.found, self.lit, self.wrong, self.upstairs = [], set(), 0, False

        def left(self, column):
            """Who of a column is still possible, after the slips found so far."""
            facts = [f["id"] for f in self.case["facts"] if f["column"] == column["id"]]
            told = [i for i, f in enumerate(facts) if f in self.found]
            return [o for o in column["options"] if all(o["facts"][i] == self.answer[column["id"]]["facts"][i] for i in told)]

        def options(self):
            yield from super().options()
            if "car_started" in self.flags:
                return
            self.upstairs |= self.room == "corridor"        # from there on he has the notebook and sees the slips
            for fact, place in self.places.items():
                if place["room"] == self.room and fact not in self.found and self.upstairs:
                    yield place["id"], lambda fact=fact: self.found.append(fact)
            for a in self.world["rooms"][self.room]["interact"]:
                if a["kind"] == "clock" and self.holds(a["when"]):
                    yield a["id"], self.accuse
                if a["kind"] == "sign" and self.holds(a["when"]):
                    yield a["id"], lambda: self.set("signed")

        def accuse(self):
            """He turns each ring that is not lit to one of the names that are left."""
            for column in self.case["columns"]:
                if column["id"] not in self.lit and self.dice.choice(self.left(column)) is self.answer[column["id"]]:
                    self.lit.add(column["id"])
            if len(self.lit) == len(self.case["columns"]):
                return self.apply(self.case["clock"]["right"])
            self.wrong += 1
            self.set(*self.case["clock"]["wakes"][self.wrong - 1:self.wrong])

        def ending(self):
            if "signed" in self.flags:
                return "guests"
            plain = super().ending()
            return {"ring": "midnight", "rescued": "peace"}.get(plain, plain) if "case_solved" in self.flags else plain

    return Night
