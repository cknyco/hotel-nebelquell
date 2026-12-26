"""Writes web/data/world.json from world.py, after checking that the world can be walked, seen and finished. The night of
24 December is checked and played by itself first, then the whole game with The Night of the Masks (world_act2_check.py)."""
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

from render import EXPOSURE
from sets import STYLES
from sets_act2_dressing import LIVE
from world import PART_ONE, WORLD
import world_act2 as act2
import world_act2_check as act2_check

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web/data/world.json"
HAZE = 0.014        # of a room that sets.py has no style for yet
CELL = 0.1          # grid for all floor checks
WIDE = 0.549        # half of the 1.1 m clearance every route must have
ASPECT = 16 / 9
problems = []


def check(ok, message):
    if not ok:
        problems.append(message)


# ---------------------------------------------------------------------------------------------------- floor grid

def grid(room):
    w, d, _ = room["size"]
    xs, ys = np.arange(CELL / 2, w, CELL), np.arange(CELL / 2, d, CELL)
    return np.stack(np.meshgrid(xs, ys, indexing="ij"), -1)


def box_distance(points, box):
    low, high = np.array(box[:2]), np.array(box[2:])
    return np.linalg.norm(np.maximum(np.maximum(low - points, points - high), 0), axis=-1)


def free_floor(room, radius):
    """Cells where a disc of this radius touches neither walls nor solids."""
    points = grid(room)
    w, d, _ = room["size"]
    edge = np.minimum(points, np.array([w, d]) - points).min(-1)
    clear = edge >= radius
    for s in room["solids"]:
        clear &= box_distance(points, s["box"]) >= radius
    return clear


def flood(clear, seed):
    """Cells of `clear` connected to `seed`."""
    reached = seed & clear
    while True:
        grown = reached.copy()
        grown[1:] |= reached[:-1]
        grown[:-1] |= reached[1:]
        grown[:, 1:] |= reached[:, :-1]
        grown[:, :-1] |= reached[:, 1:]
        grown &= clear
        if (grown == reached).all():
            return reached
        reached = grown


def arrival(door):
    return np.array(door["pos"]) + 0.9 * np.array([np.cos(door["yaw"]), np.sin(door["yaw"])])


def reachable(room, radius):
    points = grid(room)
    seed = np.linalg.norm(points - arrival(room["doors"][0]), axis=-1) < 2 * CELL
    return flood(free_floor(room, radius), seed)


def near(points, pos):
    return np.linalg.norm(points - np.array(pos[:2]), axis=-1)


def check_floor(name, room, slips=()):
    """slips: places in this room where a black slip can lie; they are taken like items."""
    points, player, wide = grid(room), reachable(room, WORLD["player"]["radius"]), reachable(room, WIDE)
    walk, wide_points = points[player], points[wide]
    gap = np.array([np.linalg.norm(wide_points - p, axis=1).min() for p in walk])
    if gap.max() > 0.45:
        check(False, f"{name}: passage narrower than 1.1 m near {walk[gap.argmax()].round(1).tolist()}")
    for door in room["doors"]:
        check(near(wide_points, arrival(door)).min() < 0.15, f"{door['id']}: no clear floor behind the door")
    for spawn in room["enemies"]:
        check(near(wide_points, spawn["pos"]).min() < 0.15, f"{spawn['id']}: does not stand on open floor")
        for door in room["doors"]:
            away = np.linalg.norm(arrival(door) - spawn["pos"])
            check(away > 2.2, f"{spawn['id']}: only {away:.1f} m from where {door['id']} lets people in")
    targets = [(i["id"], i["pos"], 1.1) for i in [*room["items"], *slips]]
    targets += [(a["id"], a["pos"], a["radius"]) for a in room["interact"] if a["kind"] != "trigger"]
    targets += [(d["id"], d["pos"], 1.1) for d in room["doors"]]
    for id, pos, reach in targets:
        mine = near(walk, pos)
        rivals = [np.where(near(walk, p) <= r, near(walk, p), np.inf) for other, p, r in targets if other != id and p[:2] != pos[:2]]
        nearest = mine < np.min(rivals, axis=0) if rivals else np.full(len(mine), True)
        check((nearest & (mine <= reach)).sum() >= 4, f"{id}: cannot be reached or singled out")
    for a in room["interact"]:
        check(near(walk, a["pos"]).min() <= a["radius"], f"{a['id']}: out of reach")


# -------------------------------------------------------------------------------------------------------- cameras

def inside(points, polygon):
    x, y = points[..., 0], points[..., 1]
    result = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        if y0 != y1:
            result ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return result


def project(camera, points):
    """Image coordinates in -1..1 and the depth of 3D points."""
    eye = np.array(camera["pos"])
    forward = np.array(camera["target"]) - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    offset = points - eye
    depth = offset @ forward
    half = np.tan(np.radians(camera["fov"]) / 2)
    return offset @ right / (depth * half * ASPECT), offset @ np.cross(right, forward) / (depth * half), depth


def bulk(room):
    """Low and high corners of everything big enough to hide a man: solids, and what hangs from the ceiling. One with a
    floor is open at the front, and people stand in it."""
    boxes = [([*s["box"][:2], 0], [*s["box"][2:], s["h"]]) for s in room["solids"] if "floor" not in s]
    for piece in room["decor"]:
        (x, y, z), (w, d, h) = piece["pos"], piece["size"]
        if z > 1.8 and min(w, d) >= 0.4:
            boxes.append(([x - w / 2, y - d / 2, z], [x + w / 2, y + d / 2, z + h]))
    return np.array(boxes, float)


def unobstructed(room, eye, points):
    """True where the straight line from the eye to the point misses every bulky thing."""
    clear = np.ones(len(points), bool)
    ray = points - eye
    ray[ray == 0] = 1e-9
    for low, high in bulk(room):
        a, b = (low - eye) / ray, (high - eye) / ray
        enter, leave = np.minimum(a, b).max(1), np.maximum(a, b).min(1)
        clear &= ~((enter < leave) & (leave > 0) & (enter < 1))
    return clear


def view(room, camera, floor):
    """Per floor point: is the whole man in the picture, is his head or chest visible, his height in 720p pixels."""
    at = lambda z: np.column_stack([floor, np.full(len(floor), z)])
    framed = np.ones(len(floor), bool)
    for z, limit in ((0.1, 1.0), (1.1, 0.96), (1.8, 0.98)):
        u, v, depth = project(camera, at(z))
        framed &= (abs(u) < 0.96) & (abs(v) < limit) & (depth > camera["near"])
    eye = np.array(camera["pos"])
    visible = unobstructed(room, eye, at(1.1)) | unobstructed(room, eye, at(1.65))
    height = 1.8 * 360 / (np.linalg.norm(at(0.9) - eye, axis=1) * np.tan(np.radians(camera["fov"]) / 2))
    return framed, visible, height


def check_cameras(name, room):
    floor = grid(room)[reachable(room, WORLD["player"]["radius"])]
    covered = np.zeros(len(floor), bool)
    for camera in room["cameras"]:
        if not camera["zone"]:
            continue
        w, d, h = room["size"]
        x, y, z = camera["pos"]
        inner = 0.15 < x < w - 0.15 and 0.15 < y < d - 0.15 and z < h - 0.1
        free = all(box_distance(np.array([x, y]), s["box"]) > 0.05 or z > s["h"] + 0.05 for s in room["solids"])
        check(inner and free, f"{name} {camera['id']}: the camera is inside a wall or a prop")
        zone = inside(floor, camera["zone"])
        covered |= zone
        framed, visible, height = view(room, camera, floor[zone])
        lost = floor[zone][~framed]
        check(framed.mean() > 0.98, f"{name} {camera['id']}: {1 - framed.mean():.0%} of its zone is out of the "
              f"picture, around {lost.mean(0).round(1).tolist() if len(lost) else ''}")
        check(visible.mean() > 0.94, f"{name} {camera['id']}: {1 - visible.mean():.0%} of its zone is hidden")
        check(height.min() > 72, f"{name} {camera['id']}: Jhon is only {height.min():.0f} pixels tall")
    check(covered.all(), f"{name}: {(~covered).sum()} floor cells have no camera, "
          f"near {floor[~covered][0].round(1).tolist() if not covered.all() else ''}")


def check_in_sight(name, room, slips=()):
    """Everything that can be taken shows in a picture of the room, apart from what lies on the far side of a tall thing."""
    for thing in [*room["items"], *slips, *room.get("things", [])]:
        spot = np.array([thing["pos"]], float) + [0, 0, 0.04]
        seen = False
        for camera in room["cameras"]:
            u, v, depth = project(camera, spot)
            rest = room | {"solids": [s for s in room["solids"] if box_distance(spot[0, :2], s["box"]) > 0]}
            seen |= bool(depth > 0 and abs(u) < 0.97 and abs(v) < 0.97
                         and unobstructed(rest, np.array(camera["pos"]), spot.copy())[0])
        check(seen, f"{thing['id']}: no camera of the room shows it")


def check_stages(world):
    """Whoever a staged dialogue puts somewhere must be in its picture."""
    text = {name: json.dumps(room) for name, room in world["rooms"].items()}
    for ending in world["endings"].values():
        text[ending.get("room", world["finale"]["room"])] += json.dumps(ending)
    if "case" in world:
        text["ballroom"] += json.dumps(world["case"])
    for id, dialogue in world["dialogue"].items():
        if "camera" not in dialogue:
            continue
        name = next(n for n in text if f'"dialogue": "{id}"' in text[n])
        shot = next(c for c in world["rooms"][name]["cameras"] if c["id"] == dialogue["camera"])
        places = [*dialogue.get("stage", {}).values()]
        if places:
            framed, visible, _ = view(world["rooms"][name], shot, np.array([place[:2] for place in places]))
            check(framed.all() and visible.all(), f"dialogue {id}: somebody is out of the picture")


# --------------------------------------------------------------------------------------------- references and plan

def check_names(world):
    """All ids are unique, and every id that is mentioned exists. Returns all flags that anything sets."""
    rooms, vocabulary = world["rooms"], (ROOT / "web/js/sim/types.js").read_text()
    known = lambda word: re.search(rf"['\s]{word}\b", vocabulary)
    ids = [x["id"] for r in rooms.values() for part in ("doors", "items", "enemies", "interact") for x in r[part]]
    check(len(ids) == len(set(ids)), "duplicate ids: " + ", ".join({i for i in ids if ids.count(i) > 1}))
    used = {"note": set(), "puzzle": set(), "dialogue": set(), "type": set(), "item": set()}
    given = {"escaped", "car_ready", "boarded"}         # by the rules themselves, see SIM_FLAGS in types.js
    if "case" in world:
        given |= {*world["case"]["clock"]["wakes"], "bell_down"}
        given |= {"done:" + a["id"] for r in rooms.values() for a in r["interact"] if a["kind"] in ("talk", "trigger", "use_item")}
    wanted = {g["until"] for g in world["goals"]}

    def walk(node):
        if isinstance(node, dict):
            for key in used.keys() & node.keys():
                if isinstance(node[key], str):
                    used[key].add(node[key])
            given.update(node.get("sets", []))
            for key in ("when", "wake", "drainedWhen"):
                wanted.update(f.lstrip("!") for f in node.get(key, []))
            wanted.update([node["flag"]] if "flag" in node else [])
            for key in ("sound", "reloadSound", "music", "ambience", "portrait"):
                check(not node.get(key) or known(node[key]), f"{node.get(key)} is not listed in types.js")
        for child in node.values() if isinstance(node, dict) else node if isinstance(node, list) else []:
            walk(child)

    walk(world)
    check(used["note"] == world["notes"].keys(), f"notes: {used['note'] ^ world['notes'].keys()}")
    check(used["puzzle"] == world["puzzles"].keys(), f"puzzles: {used['puzzle'] ^ world['puzzles'].keys()}")
    check(used["dialogue"] == world["dialogue"].keys(), f"dialogue: {used['dialogue'] ^ world['dialogue'].keys()}")
    check(used["item"] <= world["items"].keys(), "unknown item")
    check(used["type"] <= world["items"].keys() | world["enemyTypes"].keys(), "unknown type")
    check(wanted <= given, f"flags never set: {wanted - given}")
    for item in world["items"]:
        check(known(item), f"item {item} is not listed in types.js")
    return given


def check_doors_and_plan(world):
    rooms = world["rooms"]
    doors = {d["id"]: (name, d) for name, r in rooms.items() for d in r["doors"]}
    for id, (name, door) in doors.items():
        w, d, _ = rooms[name]["size"]
        x, y = door["pos"]
        wall = {0: x == 0, 1: y == 0, 2: x == w, 3: y == d}[round(door["yaw"] / (np.pi / 2)) % 4]
        check(wall, f"{id}: not on the wall it faces away from")
        if door["to"] is None:
            continue
        other_name, other = doors[door["toDoor"]]
        check(other_name == door["to"] and other["toDoor"] == id and other["to"] == name, f"{id}: the pair is broken")
        check((door["lock"] is None) == (other["lock"] is None), f"{id}: only one side has a lock")
        level = rooms[name]["plan"]["floor"] == rooms[other_name]["plan"]["floor"]      # stairs may turn
        turned = round(np.cos(door["yaw"] - other["yaw"])) == -1
        check(turned or not level, f"{id}: the pair does not face opposite ways")
        here, there = (np.array(rooms[n]["plan"]["at"]) + e["pos"] for n, e in ((name, door), (other_name, other)))
        check(np.linalg.norm(here - there) < 8, f"{id}: {np.linalg.norm(here - there):.1f} m from its pair on the plan")
    names = list(rooms)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pa, pb = rooms[a], rooms[b]
            overlap = all(pa["plan"]["at"][k] < pb["plan"]["at"][k] + pb["size"][k]
                          and pb["plan"]["at"][k] < pa["plan"]["at"][k] + pa["size"][k] for k in (0, 1))
            check(not overlap or pa["plan"]["floor"] != pb["plan"]["floor"], f"{a} and {b} overlap on the plan")


# --------------------------------------------------------------------------------------------------------- solver

class Walkthrough:
    """Plays the lock-and-key graph only: which rooms, items and interactions are open, and what they lead to."""

    def __init__(self, world, dice):
        self.world, self.dice = world, dice
        self.room, self.flags, self.keys, self.done = world["start"]["room"], set(), set(), set()
        self.open = {d["id"] for r in world["rooms"].values() for d in r["doors"] if d["lock"] is None}
        self.log = []       # flags in the order they were set

    def holds(self, condition):
        return all((f[1:] not in self.flags) if f[0] == "!" else f in self.flags for f in condition)

    def apply(self, effect):
        self.keys -= set(effect.get("takes", []))
        self.keys |= {g["type"] for g in effect.get("gives", []) if self.world["items"][g["type"]]["kind"] == "key"}
        self.set(*effect.get("sets", []))

    def set(self, *flags):
        self.log += [f for f in flags if f not in self.flags]
        self.flags.update(flags)

    def unlocks(self, door):
        lock = door["lock"]
        return door["id"] in self.open or lock["kind"] == "bolt" or lock.get("item") in self.keys \
            or lock.get("flag") in self.flags or (lock["kind"] == "lift" and self.holds(lock["when"]))

    def options(self):
        """Everything Jhon can do from this room, as (name, action)."""
        room = self.world["rooms"][self.room]
        if "car_ready" in self.flags:
            yield "wait", lambda: self.set("too_late")
        for door in room["doors"]:
            leaving = "car_started" in self.flags
            if door["to"] and not leaving and self.unlocks(door):
                yield door["id"], lambda door=door: self.go(door)
        for item in room["items"]:
            if item["id"] not in self.done:
                yield item["id"], lambda item=item: self.pick(item)
        for a in room["interact"]:
            data = a["data"]
            usable = a["id"] not in self.done and self.holds(a["when"]) and data.get("item", "") in self.keys | {""}
            if usable and a["kind"] == "puzzle":
                puzzle = self.world["puzzles"][data["puzzle"]]
                if set(puzzle["clues"]) <= self.done:
                    yield a["id"], lambda a=a, puzzle=puzzle: self.finish(a["id"], puzzle["effect"])
            elif usable and a["kind"] == "note":
                yield a["id"], lambda a=a: self.done.update([a["id"], a["data"]["note"]])
            elif usable and a["kind"] in ("talk", "trigger", "use_item", "board"):
                yield a["id"], lambda a=a: self.finish(a["id"], a["data"].get("effect", {}))

    def go(self, door):
        lock = door["lock"] or {}
        if door["id"] not in self.open and lock.get("takes"):
            self.keys.discard(lock["item"])
        self.open |= {door["id"], door["toDoor"]}
        if self.room == "boiler" and "fuse_taken" in self.flags:
            self.set("escaped")
        self.room = door["to"]

    def pick(self, item):
        self.done.add(item["id"])
        self.apply({"gives": [item]})
        self.apply(item.get("effect", {}))

    def finish(self, id, effect):
        self.done.add(id)
        self.apply(effect)
        if "car_started" in self.flags:
            self.set("car_ready")
        if id == "station_board":
            self.set("boarded")

    def ending(self):
        """None while the night goes on."""
        if "too_late" in self.flags:
            return "late"
        if "boarded" in self.flags:
            return "ring" if "ring" in self.keys else "rescued"
        return None


def random_walks(play, world, count):
    """Players who do things in any order must all reach an ending, and meet the goals in order. Returns the endings.
    play: the class that knows what can be done, Walkthrough or one that knows more."""
    endings, goals = set(), [g["until"] for g in world["goals"]]
    for seed in range(count):
        dice = random.Random(seed)
        game = play(world, dice)
        for _ in range(20000):
            options = dict(game.options())
            if not options or game.ending():
                break
            options[dice.choice(list(options))]()
        if not game.ending():
            check(False, f"walk {seed} got stuck in {game.room} with {sorted(game.keys)}")
            break
        met = [goals.index(f) for f in game.log if f in goals and f != "call_1"]
        check(met == sorted(met), f"walk {seed} met the goals out of order: {game.log}")
        endings.add(game.ending())
    return endings


STAGES = [["lobby", "office", "dining", "kitchen"], ["gallery", "library", "treatment", "boiler"], ["baths", "spring"], ["station"]]


def check_balance(stage_rooms):
    """Aimed shots that miss one time in five must still be enough for every Steeped, at every stage."""
    items = WORLD["items"]
    beats = {"items": [g for b in WORLD["finale"]["beats"] for g in b["effect"].get("gives", [])], "enemies": []}
    damage = health = 0
    for names in stage_rooms:
        for room in [WORLD["rooms"][n] for n in names] + ([beats] if "station" in names else []):
            for found in room["items"]:
                item = items[found["type"]]
                loaded = [w["weapon"] for w in items.values() if w["kind"] == "weapon" and w["weapon"]["ammo"]]
                for w in loaded:
                    if w["ammo"] == found["type"] and not w["stuns"]:
                        damage += w["damage"] * found["count"]
                    if item.get("weapon") is w and not w["stuns"]:
                        damage += w["damage"] * w["mag"]
            health += sum(WORLD["enemyTypes"][e["type"]]["hp"] for e in room["enemies"])
        check(damage * 0.8 >= health, f"not enough ammunition by {names}: {damage} * 0.8 for {health}")
    check(damage * 0.8 <= health * 1.35, f"too much ammunition: {damage} * 0.8 for {health}")
    return damage, health


def live_light(room):
    """The lamps and the fill as strong as the picture shows them."""
    scales, dim = LIVE.get(room["name"], ((), 1))
    lights = [x | {"power": round(x["power"] * k, 2)} for x, k in zip(room["lights"], [*scales] + [1] * len(room["lights"]))]
    return {"lights": lights, "ambient": [round(c * dim, 5) for c in room["ambient"]]}


def main():
    for world in (PART_ONE, WORLD):
        flags = check_names(world)
        check_doors_and_plan(world)
        check_stages(world)
    for name, room in WORLD["rooms"].items():
        slips = [s for s in WORLD["case"]["spots"] if s["room"] == name]
        check_floor(name, room, slips)
        check_cameras(name, room)
        check_in_sight(name, room, slips)
    damage, health = check_balance(STAGES)
    more = check_balance([list(act2.ROOMS)])            # The Night of the Masks lives on what it brings itself
    act2_check.check_case(check, WORLD, flags)
    before = random_walks(Walkthrough, PART_ONE, 300)
    check(before == set(PART_ONE["endings"]), f"endings reached without the second part: {before}")
    after = random_walks(act2_check.night(Walkthrough), WORLD, 600)
    check(after == set(WORLD["endings"]), f"endings reached: {after}")
    if problems:
        sys.exit("\n".join(["world.py is not valid:"] + problems))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # how the pictures are rendered, so that live characters get the same light and air
    rooms = {name: room | live_light(room) | {"haze": STYLES[name]["haze"] if name in STYLES else HAZE} for name, room in WORLD["rooms"].items()}
    world = WORLD | {"rooms": rooms, "exposure": EXPOSURE}
    OUT.write_text(json.dumps(world, ensure_ascii=False, separators=(",", ":")) + "\n")
    cameras = sum(len(r["cameras"]) for r in WORLD["rooms"].values())
    print(f"world.json: {len(WORLD['rooms'])} rooms, {cameras} cameras, ammunition {damage} for {health} hit points, "
          f"and {more[0]} for {more[1]} in The Night of the Masks")
    bare = [name for name in WORLD["rooms"] if name not in STYLES]
    if bare:
        print("no style in sets.py yet: " + ", ".join(bare))


if __name__ == "__main__":
    main()
