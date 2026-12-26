"""The world of NEBELQUELL as plain data: rooms, props, cameras, lights, items, enemies, puzzles and all text.

`WORLD` has the shape of web/data/world.json; the fields are described in web/js/sim/types.js. Only `haze` and `exposure`
are added by export.py, from the settings of the renderer.
Metres, z up, floors at z = 0. Each room's origin is its south-west inner corner. Yaw 0 faces +x (east).
"""
from math import pi

import provisions

E, N, W, S = 0.0, pi / 2, pi, -pi / 2

# Light colours, linear RGB
LAMP, SNOW, EMBER = [1.0, 0.62, 0.30], [0.42, 0.60, 1.0], [1.0, 0.30, 0.07]
BULB, SPRING, EXIT = [1.0, 0.78, 0.52], [0.25, 0.95, 0.75], [0.20, 1.0, 0.45]


def solid(id, prop, box, h, yaw=S, **more):
    return {"id": id, "prop": prop, "box": box, "h": h, "yaw": yaw} | more


def decor(id, prop, pos, size, yaw=S):
    return {"id": id, "prop": prop, "pos": pos, "size": size, "yaw": yaw}


def door(id, pos, yaw, style="wood", width=1.1, lock=None):
    """`id` is "<room>_<other room>", so the matching door is the same name turned round."""
    here, there = id.split("_")
    to = None if there == "front" else there
    return {"id": id, "to": to, "toDoor": to and f"{there}_{here}", "pos": pos, "yaw": yaw, "width": width,
            "style": style, "lock": lock}


def camera(id, pos, target, fov, zone, **more):
    """An empty zone marks a close shot that only dialogues cut to."""
    return {"id": id, "pos": pos, "target": target, "fov": fov, "near": 0.1, "far": 40.0, "zone": zone} | more


def rect(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def light(pos, color, power, radius=0.08, flicker=0.0):
    return {"pos": pos, "color": color, "power": power, "radius": radius, "flicker": flicker}


def item(id, type, count, pos, effect=None, **more):
    """`pos` is a real surface in the depth pictures. hangs=W: it hangs on a hook of the wall that faces west."""
    return {"id": id, "type": type, "count": count, "pos": pos} | ({"effect": effect} if effect else {}) | more


def enemy(id, type, pos, yaw, when=(), pose="stand", wake=(), delay=0.0):
    spawn = {"id": id, "type": type, "pos": pos, "yaw": yaw, "when": list(when), "pose": pose}
    return spawn | ({"wake": list(wake), "delay": delay} if pose == "down" else {})


def act(id, kind, label, pos, radius=1.2, when=(), **data):
    return {"id": id, "kind": kind, "label": label, "pos": pos, "radius": radius, "when": list(when), "data": data}


def room(name, size, at, floor=0, **parts):
    w, d, _ = size
    walls = [[0, 0, w, 0], [w, 0, w, d], [w, d, 0, d], [0, d, 0, 0]]
    return {"name": name, "size": size, "plan": {"at": at, "floor": floor}, "walls": walls, "water": []} | parts


# --------------------------------------------------------------------------------------------------------- rooms

LOBBY = room(
    "Grand lobby", [13, 10, 5.2], [0, 0],
    surface="stone", music="mus_hall", ambience="amb_hall", ambient=[0.020, 0.024, 0.036],
    solids=[
        solid("counter", "reception_counter", [1.6, 6.8, 5.2, 7.6], 1.15, S),
        solid("stairs", "blocked_staircase", [9.6, 7.4, 13, 10], 3.2, S),
        solid("settee", "round_settee", [5.6, 3.4, 7.4, 5.2], 1.1, S),
        solid("pillar_w", "pillar", [3.2, 3.6, 3.7, 4.1], 5.2),
        solid("pillar_e", "pillar", [8.7, 3.6, 9.2, 4.1], 5.2),
        solid("fireplace", "fireplace", [12.4, 0.55, 13, 2.75], 2.6, W),
        solid("chair_s", "armchair", [10.4, 0.4, 11.3, 1.3], 1.0, E),
        solid("chair_n", "armchair", [10.4, 2.4, 11.3, 3.3], 1.0, E),
        solid("trolley", "luggage_trolley", [0, 1.2, 0.8, 2.6], 1.7, E),
    ],
    decor=[
        decor("chandelier", "chandelier", [6.5, 4.3, 4.0], [1.4, 1.4, 1.0]),
        decor("keys", "key_rack", [3.2, 10, 1.2], [2.6, 0.15, 1.1], S),
        decor("clock", "wall_clock", [5.9, 10, 2.4], [0.7, 0.2, 0.7], S),
        decor("window_w", "tall_window", [3.4, 0, 0.9], [1.3, 0.2, 2.8], N),
        decor("window_e", "tall_window", [9.4, 0, 0.9], [1.3, 0.2, 2.8], N),
        decor("rug", "rug", [6.5, 1.7, 0], [2.6, 3.0, 0.02]),
        decor("founder", "oil_painting", [0, 3.4, 1.7], [1.1, 0.08, 1.4], E),
        decor("desk_lamp", "desk_lamp", [2.2, 7.2, 1.15], [0.3, 0.3, 0.45]),
    ],
    doors=[
        door("lobby_front", [6.5, 0], N, "double", 1.8,
             {"kind": "blocked", "text": "Two metres of snow on the other side. Nobody is leaving this way."}),
        door("lobby_office", [0, 5.5], E),
        door("lobby_dining", [13, 4.5], W, "double", 1.8),
        door("lobby_gallery", [7.6, 10], S, "double", 1.8,
             {"kind": "key", "item": "gallery_key", "text": "The winter gallery. Locked, and the lock is a good one.",
              "openText": "The gallery key turns. The air behind the door is freezing.", "sound": "door_unlock",
              "takes": True}),
    ],
    cameras=[
        camera("c1", [5.7, 9.7, 4.1], [7.7, 2.8, 1.1], 50, rect(3.8, 0, 13, 5.4)),
        camera("c2", [4.0, 2.6, 3.4], [6.9, 6.0, 0.7], 50, rect(4.6, 4.6, 13, 10)),
        camera("c3", [9.0, 2.8, 3.8], [1.2, 5.3, 0.1], 58, rect(0, 0, 5.4, 10)),
    ],
    lights=[
        light([6.5, 4.3, 3.9], BULB, 110, 0.35, 0.25),
        light([2.2, 7.2, 1.55], LAMP, 30, 0.08),
        light([3.4, 0.4, 2.4], SNOW, 70, 0.6),
        light([9.4, 0.4, 2.4], SNOW, 70, 0.6),
        light([12.1, 1.65, 0.5], EMBER, 28, 0.25, 0.5),
        light([0.5, 5.5, 2.4], LAMP, 14, 0.08),
    ],
    items=[
        item("lobby_ammo", "pistol_ammo", 8, [4.7, 7.4, 1.15]),
    ],
    enemies=[
        enemy("lobby_1", "steeped_a", [7.6, 6.4], S, ["gallery_key_taken"]),
        enemy("lobby_2", "steeped_c", [4.4, 2.2], N, ["rescued"]),
    ],
    interact=[
        act("lobby_start", "trigger", "", [6.5, 1.8, 0], 2.5, effect={"sets": ["awake"], "dialogue": "opening"}),
        act("lobby_packing", "note", "Our luggage", [0.5, 1.9, 1.0], 1.3, note="packing_list"),
        act("lobby_guestbook", "look", "Guest book", [3.4, 7.1, 1.2], 1.1,
            text="The last entry is from New Year's Eve 1962. \"Water excellent. Staff attentive.\""),
        act("lobby_clock", "look", "Wall clock", [5.9, 9.8, 2.4], 1.2,
            text="It runs, and it runs on time. Somebody has kept winding it."),
        act("lobby_stairs", "look", "Staircase", [10.8, 7.4, 1.0], 1.2,
            text="The roof has come down on the landing. Nobody is going upstairs again."),
        act("lobby_fire", "look", "Fireplace", [12.5, 1.65, 0.6], 1.2,
            text="Embers, after sixty years. This house does not like to go out."),
        act("lobby_shaken", "trigger", "", [10.5, 5.2, 0], 3.0, ["escaped", "!rescued"],
            effect={"dialogue": "shaken"}),
        act("lobby_walk", "trigger", "", [7.6, 8.6, 0], 2.5, ["rescued"], effect={"dialogue": "walk_lobby"}),
    ],
)

OFFICE = room(
    "Porter's office", [5.5, 5, 2.9], [-5.8, 3],
    surface="wood", music="mus_safe", ambience="amb_small", ambient=[0.050, 0.036, 0.024],
    solids=[
        solid("desk", "writing_desk", [2.0, 4.2, 4.2, 5.0], 0.78, S),
        solid("radio_table", "radio_table", [0, 2.2, 0.6, 3.4], 0.9, E),
        solid("trunk", "steamer_trunk", [0.4, 0, 1.8, 0.7], 0.7, N),
        solid("cot", "camp_bed", [2.9, 0, 4.9, 0.9], 0.5, N),
        solid("stove", "tiled_stove", [4.6, 4.2, 5.5, 5.0], 1.9, S),
    ],
    decor=[
        decor("telephone", "house_telephone", [2.5, 4.7, 0.78], [0.25, 0.25, 0.3], S),
        decor("lamp", "desk_lamp", [3.9, 4.7, 0.78], [0.3, 0.3, 0.45], S),
        decor("keylist", "notice_board", [3.1, 5.0, 1.3], [1.0, 0.06, 0.7], S),
        decor("radio", "shortwave_radio", [0.3, 2.8, 0.9], [0.6, 0.35, 0.4], E),
        decor("coats", "coat_hooks", [5.5, 1.2, 1.5], [0.8, 0.15, 0.4], W),
        decor("rug", "rug", [2.8, 2.4, 0], [2.4, 1.6, 0.02]),
    ],
    doors=[door("office_lobby", [5.5, 2.5], W)],
    cameras=[
        camera("c1", [5.2, 0.3, 2.4], [2.4, 3.8, -0.2], 51, rect(0, 1.9, 5.5, 5)),
        camera("c2", [0.4, 4.6, 2.6], [3.3, 0.9, 0.4], 50, rect(0, 0, 5.5, 2.4)),
    ],
    lights=[
        light([3.9, 4.6, 1.2], LAMP, 32, 0.08),
        light([4.7, 3.9, 0.6], EMBER, 16, 0.2, 0.4),
        light([0.5, 2.8, 1.5], LAMP, 9, 0.05),
        light([2.8, 2.2, 2.6], BULB, 14, 0.15),
    ],
    items=[
        item("office_pistol", "pistol", 1, [3.6, 4.4, 0.78]),
        item("office_ammo", "pistol_ammo", 8, [4.4, 0.6, 0.5]),
    ],
    enemies=[],
    interact=[
        act("office_call_1", "talk", "House telephone", [2.5, 4.6, 0.9], 1.1, ["!gallery_key_taken"], rings=True, dials={"dialogue": "office_22"},
            effect={"sets": ["call_1"], "dialogue": "call_1"}),
        act("office_call_3", "talk", "House telephone", [2.5, 4.6, 0.9], 1.1, ["escaped", "!pump_on"], rings=True,
            effect={"sets": ["call_3"], "dialogue": "call_3"}),
        act("office_quiet_line", "look", "House telephone", [2.5, 4.6, 0.9], 1.1, ["rescued"],
            text="Nobody left to ring. He's standing right behind me."),
        act("office_log", "note", "Porter's log", [3.1, 4.4, 0.8], 1.1, note="porter_log"),
        act("office_radio", "save", "Radio", [0.3, 2.8, 1.0], 1.2),
        act("office_trunk", "storage", "Trunk", [1.1, 0.4, 0.7], 1.2),
        act("office_stove", "stove", "Stove", [4.9, 4.2, 1.0], 1.1),
    ],
)

DINING = room(
    "Dining hall", [13, 9.5, 4.2], [13.3, 0],
    surface="wood", music="mus_dread", ambience="amb_hall", ambient=[0.016, 0.022, 0.038],
    solids=[
        solid("table_s", "banquet_table", [2.8, 1.3, 9.4, 3.1], 1.0, N),
        solid("table_n", "banquet_table", [2.8, 6.2, 9.4, 8.0], 1.0, S),
        solid("piano", "upright_piano", [0, 6.4, 0.8, 8.2], 1.3, E),
        solid("sideboard", "sideboard", [12.4, 5.2, 13, 8.2], 1.0, W),
        solid("trolley", "serving_trolley", [11.8, 0, 13, 0.6], 0.9, N),
    ],
    decor=[
        decor("window_1", "tall_window", [2.4, 0, 0.8], [1.3, 0.2, 2.6], N),
        decor("window_2", "tall_window", [6.1, 0, 0.8], [1.3, 0.2, 2.6], N),
        decor("window_3", "tall_window", [9.8, 0, 0.8], [1.3, 0.2, 2.6], N),
        decor("candles_s", "candelabra", [6.1, 2.2, 0.78], [0.4, 0.4, 0.5]),
        decor("candles_n", "candelabra", [6.1, 7.1, 0.78], [0.4, 0.4, 0.5]),
        decor("mirror", "wall_mirror", [6.1, 9.5, 1.2], [2.6, 0.1, 1.8], S),
        decor("banner", "new_year_garland", [6.1, 4.7, 3.4], [9.0, 0.1, 0.5]),
    ],
    doors=[
        door("dining_lobby", [0, 4.5], E, "double", 1.8),
        door("dining_kitchen", [13, 3.4], W),
    ],
    cameras=[
        camera("c1", [12.6, 9.1, 3.8], [5.0, 3.4, 0.4], 50, rect(0, 0, 8.6, 9.5)),
        camera("c2", [0.4, 0.4, 3.6], [9.6, 5.0, 0.5], 50, rect(7.4, 0, 13, 9.5)),
    ],
    lights=[
        light([2.4, 0.4, 2.2], SNOW, 80, 0.6),
        light([6.1, 0.4, 2.2], SNOW, 80, 0.6),
        light([9.8, 0.4, 2.2], SNOW, 80, 0.6),
        light([6.1, 7.1, 1.5], LAMP, 34, 0.1, 0.35),
        light([12.2, 6.6, 1.5], LAMP, 20, 0.08),
    ],
    items=[
        item("dining_ammo", "pistol_ammo", 6, [12.55, 7.3, 1.0]),
    ],
    enemies=[
        enemy("dining_1", "steeped_a", [8.2, 4.6], W),
        enemy("dining_2", "steeped_b", [10.2, 4.7], S, pose="down"),
        enemy("dining_3", "steeped_a", [6.0, 4.6], E, ["fuse_taken"]),
    ],
    interact=[
        act("dining_menu", "note", "Menu card", [4.0, 2.9, 0.8], 1.1, note="menu"),
        act("dining_piano", "look", "Piano", [0.5, 7.3, 1.0], 1.2,
            text="Every key is grown over with white crust. One still plays. It's a sad one."),
        act("dining_mirror", "look", "Mirror", [6.1, 9.4, 1.6], 1.2,
            text="I look tired. Christoph would say \"distinguished\"."),
    ],
)

KITCHEN = room(
    "Kitchen", [8.5, 8, 3.2], [26.6, 0.4],
    surface="tile", music="mus_dread", ambience="amb_kitchen", ambient=[0.020, 0.026, 0.028],
    solids=[
        solid("island", "prep_island", [3.0, 2.9, 5.6, 4.3], 0.9, S),
        solid("range", "kitchen_range", [7.7, 1.2, 8.5, 4.6], 1.0, W),
        solid("sinks", "sink_counter", [2.0, 0, 6.6, 0.7], 0.9, N),
        solid("cold_locker", "cold_locker", [2.0, 7.1, 4.2, 8.0], 2.1, S),
        solid("shelf", "pan_shelf", [0, 5.2, 0.6, 7.6], 2.0, E),
    ],
    decor=[
        decor("pans", "hanging_pans", [4.3, 3.6, 2.4], [2.0, 0.6, 0.6]),
        decor("hooks", "hook_rail", [8.5, 5.6, 1.4], [0.9, 0.1, 0.3], W),
        decor("window", "small_window", [4.3, 0, 1.4], [1.6, 0.2, 1.1], N),
        decor("exit", "exit_sign", [6.6, 8, 2.35], [0.5, 0.1, 0.25], S),
    ],
    doors=[
        door("kitchen_dining", [0, 3.0], E),
        door("kitchen_boiler", [6.6, 8], S, "metal", 1.1,
             {"kind": "blocked", "text": "Service stairs. Bolted from below, and warm to the touch."}),
    ],
    cameras=[
        camera("c1", [8.2, 7.5, 2.9], [2.6, 3.6, -0.9], 49, rect(0, 0, 5.8, 8)),
        camera("c2", [0.4, 0.3, 2.7], [6.4, 4.8, 0.1], 50, rect(5.0, 0, 8.5, 8)),
    ],
    lights=[
        light([4.3, 3.6, 2.9], BULB, 45, 0.12, 0.6),
        light([4.3, 0.4, 1.9], SNOW, 45, 0.5),
        light([8.0, 3.0, 1.4], EMBER, 10, 0.2, 0.3),
        light([6.6, 7.6, 2.3], EXIT, 9, 0.1),
    ],
    items=[
        item("kitchen_freezer_key", "freezer_key", 1, [8.44, 5.524, 1.53], hangs=W),
        item("kitchen_shells", "shells", 3, [0.48, 6.6, 1.11]),
        item("kitchen_ammo", "pistol_ammo", 8, [5.4, 0.5, 0.9]),
    ],
    enemies=[
        enemy("kitchen_1", "steeped_b", [6.6, 4.7], W),
        enemy("kitchen_2", "steeped_b", [2.9, 1.7], E, pose="down", wake=["gallery_key_taken"], delay=1.5),
    ],
    interact=[
        act("kitchen_cook", "note", "Cook's note", [3.4, 3.1, 0.9], 1.1, note="cook_note"),
        act("kitchen_locker", "use_item", "Cold locker", [3.1, 7.2, 1.2], 1.2, item="freezer_key",
            text="A cold locker, still humming. It has its own little key.",
            effect={"takes": ["freezer_key"], "gives": [{"type": "gallery_key", "count": 1}],
                    "sets": ["gallery_key_taken"], "sound": "freezer_open", "dialogue": "locker"}),
        act("kitchen_locker_empty", "look", "Cold locker", [3.1, 7.2, 1.2], 1.2, ["gallery_key_taken"],
            text="Only butter now. A great deal of butter."),
        act("kitchen_range", "look", "Range", [7.8, 3.6, 1.0], 1.1,
            text="The soup from the last evening. It has set like marble."),
    ],
)

GALLERY = room(
    "Winter gallery", [22, 4.2, 3.8], [-1, 10.3],
    surface="carpet", music="mus_hall", ambience="amb_wind", ambient=[0.018, 0.026, 0.046],
    solids=[
        solid("bench_w", "gallery_bench", [2.6, 0, 4.4, 0.6], 0.9, N),
        solid("palm", "dead_palm", [5.8, 0, 6.6, 0.8], 2.2, N),
        solid("snowdrift", "snowdrift", [4.8, 3.3, 7.0, 4.2], 0.6, S),
        solid("gun_case", "hunting_case", [11.4, 0, 13.0, 0.6], 1.9, N),
        solid("bench_e", "gallery_bench", [16.6, 0, 18.4, 0.6], 0.9, N),
        solid("bath_chair", "bath_chair", [18.8, 3.2, 19.6, 4.2], 1.2, S),
    ],
    decor=[
        decor("window_1", "arched_window", [2.6, 4.2, 0.7], [2.4, 0.2, 2.6], S),
        decor("window_2", "broken_window", [5.9, 4.2, 0.7], [2.4, 0.2, 2.6], S),
        decor("window_3", "arched_window", [9.2, 4.2, 0.7], [2.4, 0.2, 2.6], S),
        decor("window_4", "arched_window", [12.2, 4.2, 0.7], [2.0, 0.2, 2.6], S),
        decor("window_5", "arched_window", [19.2, 4.2, 0.7], [2.4, 0.2, 2.6], S),
        decor("runner", "carpet_runner", [11, 2.1, 0], [20.0, 1.6, 0.02]),
        decor("emergency_box", "emergency_box", [16.6, 4.2, 1.1], [0.5, 0.2, 0.5], S),
        decor("lamp_w", "wall_lamp", [0, 3.4, 1.9], [0.25, 0.25, 0.4], E),
        decor("lamp_e", "wall_lamp", [14.6, 0, 1.9], [0.25, 0.25, 0.4], N),
    ],
    doors=[
        door("gallery_lobby", [8.6, 0], N, "double", 1.8, {"kind": "blocked", "text": "Locked."}),
        door("gallery_library", [0, 2.1], E),
        door("gallery_treatment", [22, 2.1], W, "wood", 1.1,
             {"kind": "key", "item": "treatment_key", "openText": "Hydrotherapy is open.", "sound": "door_unlock",
              "text": "Hydrotherapy, locked. A card on the handle: \"Doctor's key is kept with the three glasses, "
                      "reading room.\"", "takes": True}),
        door("gallery_station", [14.4, 4.2], S, "metal", 1.4,
             {"kind": "key", "item": "station_key", "openText": "The bridge door opens. The wind comes in first.",
              "text": "The bridge to the cable car. Whoever locked it took the key along.", "sound": "door_unlock",
              "takes": True}),
    ],
    cameras=[
        camera("c1", [9.8, 0.8, 3.4], [2.7, 2.1, -0.5], 49, rect(0, 0, 7.2, 4.2)),
        camera("c2", [2.4, 0.7, 3.5], [10.8, 2.5, 0.7], 47, rect(6.2, 0, 14.6, 4.2)),
        camera("c3", [10.3, 2.7, 3.4], [18.2, 2.1, -0.4], 46, rect(13.6, 0, 22, 4.2)),
    ],
    lights=[
        light([2.6, 3.8, 2.2], SNOW, 70, 0.7),
        light([5.9, 3.8, 2.2], SNOW, 95, 0.7),
        light([9.2, 3.8, 2.2], SNOW, 70, 0.7),
        light([12.2, 3.8, 2.2], SNOW, 60, 0.7),
        light([19.2, 3.8, 2.2], SNOW, 80, 0.7),
        light([0.3, 3.4, 2.1], LAMP, 14, 0.08, 0.2),
        light([14.6, 0.3, 2.1], LAMP, 20, 0.08, 0.2),
    ],
    items=[
        item("gallery_shotgun", "shotgun", 1, [12.35, 0.4, 1.9]),
        item("gallery_flare_gun", "flare_gun", 1, [16.55, 4.05, 1.6]),
        item("gallery_ammo", "pistol_ammo", 6, [19.2, 3.6, 0.6]),
    ],
    enemies=[
        enemy("gallery_1", "steeped_a", [4.6, 2.0], E),
        enemy("gallery_2", "steeped_b", [17.6, 2.2], W),
        enemy("gallery_3", "steeped_c", [10.8, 2.2], E, ["rescued"]),
        enemy("gallery_4", "steeped_a", [3.4, 2.2], E, ["rescued"]),
    ],
    interact=[
        act("gallery_page", "note", "Torn page", [3.6, 0.4, 0.5], 1.2, note="diary_page"),
        act("gallery_drift", "look", "Snowdrift", [5.9, 3.5, 0.5], 1.1,
            text="The window gave in years ago. There's a pair of bath slippers in the snow."),
        act("gallery_case", "look", "Hunting case", [12.35, 0.4, 1.0], 1.1, ["shotgun_taken"],
            text="Empty now. The stuffed marmot looks disappointed in me."),
        act("gallery_walk", "trigger", "", [19.5, 2.1, 0], 3.0, ["rescued"], effect={"dialogue": "walk_gallery"}),
    ],
)
GALLERY["items"][0]["effect"] = {"sets": ["shotgun_taken"]}

LIBRARY = room(
    "Reading room", [9, 8, 3.6], [-10.3, 8.5],
    surface="carpet", music="mus_hall", ambience="amb_fire", ambient=[0.030, 0.024, 0.020],
    solids=[
        solid("shelf_w", "tall_bookcase", [0, 0.6, 0.5, 7.4], 2.8, E),
        solid("cabinet", "barometer_cabinet", [3.4, 7.4, 5.8, 8.0], 1.1, S),
        solid("table", "reading_table", [2.8, 2.6, 5.0, 4.2], 0.78, S),
        solid("fireplace", "fireplace", [3.4, 0, 5.4, 0.6], 2.4, N),
        solid("armchair", "armchair", [6.7, 0.4, 7.6, 1.3], 1.0, W),
        solid("globe", "floor_globe", [7.8, 6.9, 8.6, 7.7], 1.2, S),
    ],
    decor=[
        decor("glass_valley", "barometer", [4.0, 8, 1.5], [0.42, 0.12, 0.6], S),
        decor("glass_house", "barometer", [4.6, 8, 1.5], [0.42, 0.12, 0.6], S),
        decor("glass_summit", "barometer", [5.2, 8, 1.5], [0.42, 0.12, 0.6], S),
        decor("window", "tall_window", [9, 6.0, 0.9], [1.2, 0.2, 2.2], W),
        decor("shelf_n", "wall_shelf", [1.9, 8, 1.4], [1.8, 0.3, 1.2], S),
        decor("lamp", "green_desk_lamp", [3.2, 3.4, 0.78], [0.3, 0.3, 0.45], S),
        decor("rug", "rug", [4.4, 2.6, 0], [4.4, 3.6, 0.02]),
        decor("stag", "winter_landscape", [4.4, 0, 2.5], [1.6, 0.08, 0.8], N),
    ],
    doors=[door("library_gallery", [9, 3.9], W)],
    cameras=[
        camera("c1", [8.7, 0.3, 3.1], [5.5, 4.4, 0.0], 50, rect(0, 2.2, 9, 8)),
        camera("c2", [1.0, 7.6, 3.2], [5.6, 1.6, 0.4], 50, rect(0, 0, 9, 3.0)),
    ],
    lights=[
        light([4.4, 0.9, 0.6], EMBER, 60, 0.3, 0.45),
        light([3.2, 3.4, 1.15], LAMP, 34, 0.07),
        light([8.6, 6.0, 2.0], SNOW, 50, 0.5),
        light([4.6, 7.3, 2.6], LAMP, 34, 0.08),
    ],
    items=[
        item("library_shells", "shells", 3, [8.2, 7.28, 1.14]),
        item("library_ammo", "pistol_ammo", 8, [0.42, 5.0, 0.96]),
    ],
    enemies=[
        enemy("library_1", "steeped_c", [6.0, 5.2], W, pose="down", wake=["cabinet_open"], delay=2.0),
    ],
    interact=[
        act("library_diary", "note", "Guest's diary", [4.2, 3.0, 0.8], 1.2, note="diary"),
        act("library_glasses", "puzzle", "Three barometers", [4.6, 7.6, 1.5], 1.2, puzzle="barometers"),
        act("library_glasses_done", "look", "Three barometers", [4.6, 7.6, 1.5], 1.2, ["cabinet_open"],
            text="Fair in the valley, rain at the house, storm on the summit. Sounds about right."),
        act("library_books", "look", "Bookcase", [0.4, 2.4, 1.4], 1.1,
            text="Six hundred books on the healing power of water. Not one on how to stop it."),
        act("library_picture", "look", "Fireplace", [4.4, 0.5, 1.4], 1.1,
            text="Someone laid the fire neatly before they went down to the bath."),
    ],
)

TREATMENT = room(
    "Hydrotherapy", [10, 9, 3.3], [21.3, 10.3],
    surface="tile", music="mus_depths", ambience="amb_water", ambient=[0.022, 0.032, 0.034],
    solids=[
        solid("tub_1", "claw_tub", [1.2, 6.6, 2.1, 8.6], 0.65, S),
        solid("tub_2", "claw_tub", [3.3, 6.6, 4.2, 8.6], 0.65, S),
        solid("tub_3", "claw_tub", [5.4, 6.6, 6.3, 8.6], 0.65, S),
        solid("shower", "needle_shower", [8.8, 0, 10, 1.2], 2.3, N),
        solid("instruments", "instrument_table", [3.4, 3.2, 5.0, 4.0], 0.85, S),
        solid("couch", "massage_table", [1.1, 0, 3.1, 0.75], 0.8, N),
        solid("valves", "valve_panel", [3.6, 0, 5.6, 0.5], 2.0, N),
        solid("medicine", "medicine_cabinet", [8.0, 8.4, 9.8, 9.0], 1.9, S),
    ],
    decor=[
        decor("telephone", "wall_telephone", [0, 4.4, 1.3], [0.3, 0.2, 0.45], E),
        decor("pump_panel", "pump_panel", [10, 2.6, 1.0], [0.8, 0.2, 1.1], W),
        decor("house_rule", "framed_notice", [10, 7.4, 1.3], [0.6, 0.05, 0.8], W),
        decor("window_1", "frosted_window", [2.7, 9, 1.5], [1.4, 0.2, 1.3], S),
        decor("window_2", "frosted_window", [6.0, 9, 1.5], [1.4, 0.2, 1.3], S),
        decor("pipes", "pipe_run", [4.6, 0, 2.4], [8.6, 0.3, 0.6], N),
        decor("ceiling_lamp", "enamel_lamp", [6.6, 4.4, 2.7], [0.5, 0.5, 0.4]),
    ],
    doors=[
        door("treatment_gallery", [0, 2.1], E, "wood", 1.1, {"kind": "blocked", "text": "Locked."}),
        door("treatment_boiler", [7.6, 0], N, "metal"),
        door("treatment_baths", [10, 5.5], W, "double", 1.8,
             {"kind": "key", "item": "flask", "openText": "The warm water runs down the frame, and the crust lets go.",
              "text": "The bathhouse door is grown shut with white crust. It's as hard as stone.",
              "sound": "door_crust", "takes": False}),
    ],
    cameras=[
        camera("c1", [9.7, 1.7, 3.0], [3.6, 4.4, 0.2], 53, rect(0, 0, 6.8, 9)),
        camera("c2", [0.4, 8.6, 3.0], [7.6, 3.4, 0.6], 48, rect(5.6, 0, 10, 9)),
    ],
    lights=[
        light([6.6, 4.4, 2.6], BULB, 60, 0.15, 0.15),
        light([2.7, 8.6, 2.2], SNOW, 40, 0.5),
        light([6.0, 8.6, 2.2], SNOW, 40, 0.5),
        light([4.6, 0.8, 2.3], LAMP, 18, 0.08),
        light([9.6, 5.5, 2.7], SPRING, 12, 0.15, 0.1),
    ],
    items=[
        item("treatment_bandages", "bandage", 2, [8.4, 8.5, 0.9]),
        item("treatment_flare", "flares", 1, [9.4, 8.5, 0.9]),
        item("treatment_ammo", "pistol_ammo", 8, [1.65, 6.42, 0]),
    ],
    enemies=[
        enemy("treatment_1", "steeped_c", [6.4, 5.6], W),
        enemy("treatment_2", "steeped_b", [7.2, 7.4], S),
        enemy("treatment_3", "steeped_a", [2.2, 5.4], E, ["rescued"]),
    ],
    interact=[
        act("treatment_call", "talk", "Wall telephone", [0.2, 4.4, 1.3], 1.2, ["!fuse_taken"], rings=True,
            effect={"sets": ["call_2"], "dialogue": "call_2"}),
        act("treatment_order", "note", "Doctor's standing order", [2.3, 0.4, 0.8], 1.2, note="standing_order"),
        act("treatment_no_pressure", "look", "Three valves", [4.6, 0.5, 1.2], 1.2, ["!pump_on"],
            text="Three valves and one copper flask on a chain. No pressure. The pump panel is by the stairs door."),
        act("treatment_valves", "puzzle", "Three valves", [4.6, 0.5, 1.2], 1.2, ["pump_on"], puzzle="valves"),
        act("treatment_pump", "use_item", "Pump panel", [9.8, 2.6, 1.2], 1.2, item="fuse",
            text="Circulation pump. The fuse is burnt out. A label says spares are in the boiler room.",
            effect={"takes": ["fuse"], "sets": ["pump_on"], "sound": "pump_start", "dialogue": "pump_on"}),
        act("treatment_rule", "note", "House rule", [9.9, 7.4, 1.4], 1.2, note="bell_rule"),
        act("treatment_shower", "look", "Needle shower", [9.2, 1.1, 1.2], 1.1,
            text="Forty jets of cold water from every side. People paid extra for this."),
    ],
)

BOILER = room(
    "Boiler room", [12, 9, 3.6], [22, 1], floor=-1,
    surface="stone", music="mus_depths", ambience="amb_boiler", ambient=[0.030, 0.020, 0.014],
    solids=[
        solid("boiler_w", "boiler", [3.2, 0, 6.1, 5.2], 2.9, N),
        solid("boiler_e", "boiler", [6.3, 0, 9.2, 5.2], 2.9, N),
        solid("coal", "coal_heap", [0, 0, 2.0, 1.3], 0.9, N),
        solid("bench", "workbench", [9.0, 8.2, 11.6, 9.0], 0.9, S),
        solid("strainer", "strainer_basin", [0, 3.8, 0.9, 5.2], 0.8, E),
    ],
    decor=[
        decor("pipes_n", "pipe_run", [6.2, 9, 2.7], [11.0, 0.4, 0.7], S),
        decor("gauge", "pressure_gauge", [12, 5.0, 1.4], [0.5, 0.15, 0.5], W),
        decor("exit", "exit_sign", [12, 1.6, 2.35], [0.5, 0.1, 0.25], W),
        decor("lamp", "enamel_lamp", [10.2, 7.8, 2.8], [0.5, 0.5, 0.4]),
    ],
    doors=[
        door("boiler_treatment", [2.0, 9], S, "metal"),
        door("boiler_kitchen", [12, 1.6], W, "metal", 1.1,
             {"kind": "bolt", "text": "", "openText": "The bolt slides back. Stairs lead up to the kitchen.",
              "sound": "door_bolt"}),
    ],
    cameras=[
        camera("c1", [0.3, 0.3, 3.1], [3.8, 5.1, -1.2], 58, rect(0, 0, 3.6, 9), grade=0.6),
        camera("c2", [0.3, 8.2, 2.8], [8.9, 7.3, -1.1], 42, rect(3.0, 5.0, 12, 9)),
        camera("c3", [9.8, 8.6, 2.45], [10.9, 1.6, -0.5], 50, rect(8.8, 0, 12, 6.2)),
    ],
    lights=[
        light([4.6, 5.6, 0.8], EMBER, 40, 0.3, 0.35),
        light([7.7, 5.6, 0.8], EMBER, 40, 0.3, 0.35),
        light([10.2, 7.8, 2.7], BULB, 45, 0.12, 0.2),
        light([1.4, 6.0, 2.9], BULB, 60, 0.12, 0.35),
        light([1.9, 2.6, 3.0], BULB, 45, 0.12, 0.6),
        light([11.6, 1.6, 2.3], EXIT, 26, 0.1),
    ],
    items=[
        item("boiler_fuse", "fuse", 1, [11.0, 8.4, 0.9], {"sets": ["fuse_taken"], "dialogue": "glocke"}),
        item("boiler_shells", "shells", 3, [9.4, 8.5, 0.9]),
        item("boiler_flare", "flares", 1, [1.6, 1.1, 0.27]),
        item("boiler_tonic", "tonic", 1, [0.4, 4.0, 0.8]),
    ],
    enemies=[
        enemy("boiler_1", "steeped_b", [6.2, 7.4], W),
    ],
    interact=[
        act("boiler_file", "note", "Personnel file", [10.2, 8.4, 0.9], 1.1, note="attendant_file"),
        act("boiler_strainer_full", "look", "Strainer", [0.5, 4.8, 0.8], 1.2, ["!pool_drained"],
            text="A plate: \"Catches what the great pool loses. Clears when the pool is drained.\" "
                 "Under a metre of grey water, something small glints."),
        act("boiler_ring", "talk", "Strainer", [0.5, 4.8, 0.8], 1.2, ["pool_drained", "!rescued", "!ring_found"],
            effect={"gives": [{"type": "ring", "count": 1}], "sets": ["ring_found"], "dialogue": "ring_alone"}),
        act("boiler_ring_together", "talk", "Strainer", [0.5, 4.8, 0.8], 1.2, ["rescued", "!ring_found"],
            effect={"gives": [{"type": "ring", "count": 1}], "sets": ["ring_found"], "dialogue": "ring_together"}),
        act("boiler_fire", "look", "Boiler", [7.7, 5.1, 1.0], 1.1,
            text="Nobody has shovelled coal in here for decades. It burns anyway."),
    ],
)

BATHS = room(
    "Bathhouse", [15, 12, 5.5], [31.6, 10.3],
    surface="tile", music="mus_depths", ambience="amb_water", ambient=[0.018, 0.032, 0.036],
    solids=[
        # The basin is modelled empty and 1.8 m deep: the water is live, see `water` below.
        solid("pool", "great_pool", [3.6, 3.0, 11.4, 9.0], 0.45, S),
        solid("pillar_w", "tiled_pillar", [5.4, 5.8, 5.8, 6.2], 5.5),
        solid("pillar_e", "tiled_pillar", [9.2, 5.8, 9.6, 6.2], 5.5),
        solid("bells", "bell_frame", [14.2, 4.2, 15, 7.8], 2.6, W),
        solid("lounger_1", "lounger", [4.8, 0, 5.6, 1.8], 0.7, N),
        solid("lounger_2", "lounger", [7.1, 0, 7.9, 1.8], 0.7, N),
        solid("lounger_3", "lounger", [9.4, 0, 10.2, 1.8], 0.7, N),
        solid("cabins", "changing_cabins", [12.0, 10.6, 15, 12], 2.3, S),
        solid("towels", "towel_shelf", [0, 9.4, 0.6, 11.4], 1.9, E),
    ],
    decor=[
        decor("dome", "glass_dome", [7.5, 6.0, 5.4], [6.0, 5.0, 0.1]),
        decor("window_1", "round_window", [5.2, 0, 2.4], [1.4, 0.2, 1.4], N),
        decor("window_2", "round_window", [9.8, 0, 2.4], [1.4, 0.2, 1.4], N),
        decor("lamp_w", "wall_lamp", [0, 7.4, 2.1], [0.25, 0.25, 0.4], E),
        decor("lamp_n", "wall_lamp", [9.4, 12, 2.1], [0.25, 0.25, 0.4], S),
        decor("mosaic", "mosaic_frieze", [7.5, 12, 3.2], [10.0, 0.05, 0.9], S),
    ],
    doors=[
        door("baths_treatment", [0, 5.5], E, "double", 1.8,
             {"kind": "blocked", "text": "The crust has not given way yet."}),
        door("baths_spring", [7.5, 12], S, "sluice", 1.4,
             {"kind": "flag", "flag": "pool_drained", "openText": "With the pool empty, the sluice door swings freely.",
              "text": "A bronze sluice door. The weight of the pool holds it shut."}),
    ],
    cameras=[
        camera("c1", [12.9, 11.5, 4.1], [5.3, 7.6, -1.1], 50,
               [[0, 3.0], [4.2, 3.0], [4.2, 8.6], [10.6, 8.6], [10.6, 12], [0, 12]]),
        camera("c2", [5.6, 0.3, 4.1], [12.5, 5.9, 0.1], 49,
               [[10.8, 0], [15, 0], [15, 12], [9.6, 12], [9.6, 8.6], [10.8, 8.6]]),
        camera("c3", [14.7, 1.5, 4.3], [4.6, 2.6, -1.0], 52, rect(0, 0, 11.4, 3.6)),
    ],
    lights=[
        light([7.5, 6.0, 5.0], SNOW, 190, 1.2),
        light([7.5, 6.0, 0.7], SPRING, 60, 1.0, 0.08),
        light([0.4, 7.4, 2.3], LAMP, 24, 0.08, 0.15),
        light([9.4, 11.6, 2.3], LAMP, 26, 0.08, 0.15),
        light([13.6, 6.0, 2.9], LAMP, 26, 0.1),
    ],
    water=[{"box": [4.0, 3.4, 11.0, 8.6], "z": 0.30, "drainedZ": -1.5, "drainedWhen": ["pool_drained"]}],
    items=[
        item("baths_ammo", "pistol_ammo", 8, [0.45, 10.7, 1.9]),
        item("baths_shells", "shells", 3, [14.2, 10.72, 0.625]),
        item("baths_flare", "flares", 1, [5.2, 1.4, 0.4]),
    ],
    enemies=[
        enemy("baths_1", "steeped_a", [7.6, 2.4], W),
        enemy("baths_2", "steeped_c", [12.8, 7.6], S, pose="down"),
        enemy("baths_3", "steeped_a", [2.0, 10.4], E, pose="down", wake=["pool_drained"], delay=6.0),
        enemy("baths_4", "steeped_b", [2.0, 8.0], S, ["rescued"]),
    ],
    interact=[
        act("baths_enter", "trigger", "", [1.4, 5.5, 0], 2.5, effect={"dialogue": "baths_enter"}),
        act("baths_bells", "puzzle", "Four bells", [14.3, 6.0, 1.6], 1.3, puzzle="bells"),
        act("baths_bells_done", "look", "Four bells", [14.3, 6.0, 1.6], 1.3, ["pool_drained"],
            text="Lark, Stag, Blackbird, Ox. They're still humming."),
        act("baths_cabins", "look", "Changing cabins", [12.8, 10.6, 1.2], 1.1,
            text="Forty-one sets of clothes, all neatly folded."),
        act("baths_walk", "trigger", "", [7.5, 10.8, 0], 2.5, ["rescued"], effect={"dialogue": "walk_baths"}),
    ],
)

SPRING_CHAMBER = room(
    "Spring Chamber", [11, 9.5, 4.6], [34, 22.8], floor=-1,
    surface="stone", music="mus_spring", ambience="amb_cave", ambient=[0.018, 0.040, 0.036],
    solids=[
        solid("basin", "spring_basin", [3.6, 4.4, 7.4, 7.4], 0.5, S),
        solid("crust_w", "crust_column", [1.4, 5.4, 2.2, 6.2], 2.6),
        solid("crust_e", "crust_mound", [9.4, 1.6, 11, 3.2], 1.2, W),
        solid("bell_rack", "diving_rack", [0, 1.4, 0.7, 3.4], 2.0, E),
    ],
    decor=[
        decor("telephone", "wall_telephone", [11, 5.4, 1.2], [0.3, 0.2, 0.45], W),
        decor("lamp", "wall_lamp", [11, 6.8, 2.1], [0.25, 0.25, 0.4], W),
        decor("stalactites", "crust_curtain", [5.5, 9.5, 2.2], [8.0, 0.6, 2.2], S),
    ],
    doors=[door("spring_baths", [5.1, 0], N, "sluice", 1.4, {"kind": "blocked", "text": "Held shut by the water."})],
    cameras=[
        camera("c1", [0.3, 8.6, 3.9], [6.6, 4.3, -0.8], 50, rect(3.0, 0, 11, 9.5)),
        camera("c2", [10.7, 2.9, 3.8], [2.4, 5.4, 0.4], 47, rect(0, 0, 4.2, 9.5)),
        camera("c3", [6.5, 7.4, 1.7], [8.6, 5.0, 1.05], 40, []),
    ],
    lights=[
        light([5.5, 5.9, 1.4], SPRING, 150, 0.9, 0.12),
        light([10.6, 6.8, 2.3], LAMP, 40, 0.08, 0.1),
        light([5.1, 0.5, 3.0], SNOW, 24, 0.4),
    ],
    water=[{"box": [3.9, 4.7, 7.1, 7.1], "z": 0.38, "drainedZ": 0.38, "drainedWhen": []}],
    items=[
        item("spring_shells", "shells", 2, [9.7, 2.4, 0.36]),
    ],
    enemies=[],
    interact=[
        act("spring_found", "trigger", "", [5.1, 1.2, 0], 1.6, effect={"dialogue": "found"}),
        act("spring_christoph", "use_item", "Christoph", [9.0, 5.4, 1.0], 1.4, item="flask",
            text="The crust holds his boots like stone.",
            effect={"takes": ["flask"], "gives": [{"type": "station_key", "count": 1}], "sets": ["rescued"],
                    "sound": "crust_break", "dialogue": "rescue"}),
        act("spring_basin", "look", "The spring", [5.5, 4.4, 0.5], 1.1,
            text="It goes down a long way, and it's looking back."),
        act("spring_rack", "look", "Diving gear", [0.6, 2.9, 1.0], 1.1,
            text="A rack for a bronze diving bell. Empty. He wears it now."),
    ],
)

STATION = room(
    "Cable-car station", [14, 11, 5], [3, 20],
    surface="metal", music="mus_station", ambience="amb_station", ambient=[0.024, 0.030, 0.048],
    solids=[
        solid("car", "cable_car", [4.6, 8.2, 9.4, 10.8], 2.9, S, floor=0.22),
        solid("rail_w", "platform_rail", [0, 8.2, 4.6, 8.4], 1.1, S),
        solid("rail_e", "platform_rail", [9.4, 8.2, 14, 8.4], 1.1, S),
        solid("desk", "control_desk", [0, 3.4, 0.9, 5.6], 1.1, E),
        solid("booth", "ticket_booth", [0, 0, 2.4, 2.0], 2.5, E),
        solid("bench", "waiting_bench", [4.6, 3.4, 7.0, 4.4], 0.9, S),
        solid("winch", "winch_motor", [11.4, 5.8, 14, 8.2], 1.8, W),
        solid("luggage", "luggage_heap", [12.5, 0.4, 14, 2.4], 1.1, W),
    ],
    decor=[
        decor("cable", "cable_wheel", [7.0, 9.5, 3.6], [2.2, 2.2, 0.5]),
        decor("sign", "station_sign", [7.0, 8.1, 3.2], [3.2, 0.1, 0.6], S),
        decor("car_lamp", "wall_lamp", [7.0, 8.1, 2.3], [0.25, 0.25, 0.4], S),
        decor("lamp_1", "enamel_lamp", [5.8, 6.0, 4.0], [0.5, 0.5, 0.4]),
        decor("lamp_2", "enamel_lamp", [11.0, 3.4, 4.0], [0.5, 0.5, 0.4]),
        decor("timetable", "notice_board", [5.0, 0, 1.3], [1.0, 0.06, 0.8], N),
    ],
    doors=[door("station_gallery", [10.5, 0], N, "metal", 1.4, {"kind": "blocked", "text": "Locked."})],
    cameras=[
        camera("c1", [11.8, 0.4, 4.3], [4.8, 4.9, -0.4], 50, rect(0, 0, 8.8, 8.2)),
        camera("c2", [2.2, 2.6, 4.3], [11.4, 3.0, 0.2], 50, rect(7.6, 0, 14, 8.2)),
        camera("c3", [9.1, 4.7, 1.6], [6.9, 7.5, 1.1], 38, []),
    ],
    lights=[
        light([5.8, 6.0, 3.9], BULB, 120, 0.15, 0.1),
        light([11.0, 3.4, 3.9], BULB, 120, 0.15, 0.3),
        light([7.0, 10.6, 4.4], SNOW, 170, 1.2),
        light([0.8, 4.5, 1.7], LAMP, 18, 0.08),
        light([7.0, 7.9, 2.5], LAMP, 26, 0.08),
        light([1.6, 1.6, 2.2], LAMP, 14, 0.08, 0.4),
    ],
    items=[
        item("station_ammo", "pistol_ammo", 10, [5.0, 3.7, 0.46]),
        item("station_shells", "shells", 3, [12.9, 1.8, 0.24]),
    ],
    enemies=[
        enemy("station_1", "steeped_a", [3.4, 6.6], E, pose="down", wake=["car_started"], delay=3.0),
        enemy("station_2", "steeped_b", [10.2, 6.6], W, pose="down", wake=["car_started"], delay=12.0),
        enemy("station_3", "steeped_a", [4.0, 1.4], N, pose="down", wake=["car_started"], delay=30.0),
        enemy("station_4", "steeped_c", [10.6, 3.6], W, pose="down", wake=["car_started"], delay=45.0),
        enemy("station_5", "steeped_b", [7.8, 5.8], S, pose="down", wake=["car_started"], delay=65.0),
    ],
    interact=[
        act("station_enter", "trigger", "", [10.5, 1.2, 0], 1.6, effect={"dialogue": "station_enter"}),
        act("station_notice", "note", "Notice to staff", [5.0, 0.1, 1.5], 1.2, note="car_notice"),
        act("station_desk", "talk", "Control desk", [0.8, 4.5, 1.1], 1.2, ["rescued"],
            effect={"sets": ["car_started"], "sound": "car_power", "dialogue": "start_car"}),
        act("station_car", "look", "Cable car", [7.0, 8.0, 1.0], 1.3, ["!car_ready"],
            text="No power yet. The desk on the left wall runs it."),
        act("station_board", "board", "Get in, both of us", [7.0, 8.0, 1.0], 1.5, ["car_ready"]),
    ],
)

ROOMS = {"lobby": LOBBY, "office": OFFICE, "dining": DINING, "kitchen": KITCHEN, "gallery": GALLERY,
         "library": LIBRARY, "treatment": TREATMENT, "boiler": BOILER, "baths": BATHS, "spring": SPRING_CHAMBER,
         "station": STATION}

# --------------------------------------------------------------------------------------------- items and fighting

def weapon(ammo, mag, damage, range, spread, cooldown, reload, sound, reload_sound, stuns=False):
    return {"ammo": ammo, "mag": mag, "damage": damage, "range": range, "spread": spread, "cooldown": cooldown,
            "reload": reload, "stuns": stuns, "sound": sound, "reloadSound": reload_sound}


def thing(kind, name, text, stack=1, **more):
    return {"kind": kind, "name": name, "text": text, "stack": stack} | more


ITEMS = {
    "knife": thing("weapon", "Pocket knife", "For cheese, mostly. It works on crust if you are patient.",
                   weapon=weapon(None, 0, 14, 1.2, 0.7, 0.7, 0, "knife_swing", None)),
    "pistol": thing("weapon", "Porter's pistol", "Old, oiled and accurate. Holds eight.",
                    weapon=weapon("pistol_ammo", 8, 25, 14.0, 0.12, 0.45, 1.6, "pistol_shot", "pistol_reload")),
    "shotgun": thing("weapon", "Hunting gun", "Two barrels, walnut stock. Convincing at close range.",
                     weapon=weapon("shells", 2, 100, 7.0, 0.35, 0.9, 2.2, "shotgun_shot", "shotgun_reload")),
    "flare_gun": thing("weapon", "Signal pistol", "For calling the mountain rescue. One flare at a time.",
                       weapon=weapon("flares", 1, 60, 10.0, 0.2, 0.8, 1.8, "flare_shot", "flare_reload", True)),
    "pistol_ammo": thing("ammo", "Pistol rounds", "Fit the porter's pistol.", 40),
    "shells": thing("ammo", "Shells", "Fit the hunting gun. The box says \"chamois\".", 16),
    "flares": thing("ammo", "Signal flares", "Bright, hot and very dry. The tall one can't stand them.", 5),
    "bandage": thing("heal", "Bandage", "Hotel first aid, still sterile. Patches up a good part of the damage.", 3,
                     heal=35),
    "tonic": thing("heal", "Gentian bitters", "Tastes like a wet forest. Gets you fully back on your feet.", 2,
                   heal=100),
    "freezer_key": thing("key", "Cold locker key", "Small, and it smells of butter. For the cold locker in the kitchen."),
    "gallery_key": thing("key", "Gallery key", "Ice cold. Opens the winter gallery, north of the lobby."),
    "treatment_key": thing("key", "Doctor's key", "Opens Hydrotherapy, at the east end of the winter gallery."),
    "fuse": thing("key", "Ceramic fuse", "Fits the pump panel in Hydrotherapy."),
    "flask": thing("key", "Warm copper flask", "Thermal water at exactly 38 degrees. Dissolves the white crust."),
    "station_key": thing("key", "Bridge key", "Christoph took it off Herr Glocke's belt. Opens the bridge to the cable car."),
    "ring": thing("key", "Gold ring", "Christoph's wedding ring. It goes back where it belongs."),
}

PLAYER = {"hp": 100, "walk": 1.6, "run": 3.4, "back": 1.0, "limp": 1.1, "turn": 2.6, "radius": 0.3, "limpBelow": 30}


def steeped(name, hp, walk, bite):
    return {"name": name, "hp": hp, "walk": walk, "lunge": 2.4, "reach": 1.3, "bite": bite, "sight": 7.0, "radius": 0.3}


ENEMY_TYPES = {
    "steeped_a": steeped("Steeped guest", 90, 0.75, 14),
    "steeped_b": steeped("Steeped staff", 100, 0.85, 14),
    "steeped_c": steeped("Steeped bather", 150, 0.6, 20),
}

STALKER = {
    "radius": 0.45, "walk": 1.45, "damage": 30, "reach": 1.6, "stunDamage": 300, "stunSeconds": 25, "roomSeconds": 14,
    "safeRooms": ["office", "library", "spring", "station"],
    "intro": {"room": "boiler", "flag": "fuse_taken", "door": "boiler_treatment"},
}

COMPANION = {"room": "spring", "pos": [9.0, 5.4], "yaw": -2.6, "radius": 0.3, "walk": 1.6, "run": 3.4,
             "followDistance": 1.2}

FINALE = {
    "room": "station", "powerSeconds": 90, "boardSeconds": 40, "stalkerAt": 40, "stalkerDoor": "station_gallery",
    "panelPos": [1.3, 4.5], "panelYaw": W, "doorText": "Not now. The car, and both of us in it.",
    "beats": [
        {"at": 25, "effect": {"dialogue": "finale_quarter"}},
        {"at": 41, "effect": {"dialogue": "finale_bell"}},
        {"at": 50, "effect": {"gives": [{"type": "flares", "count": 1}, {"type": "shells", "count": 2}],
                              "dialogue": "finale_flare"}},
        {"at": 75, "effect": {"dialogue": "finale_soon"}},
    ],
    "readyEffect": {"sound": "car_ready", "dialogue": "finale_ready"},
}

# ------------------------------------------------------------------------------------------------------- puzzles

PUZZLES = {
    "barometers": {
        "kind": "dials", "title": "Three barometers",
        "prompt": "A brass plate on the cabinet: \"Set the glasses as they stood on the last night of the year.\"",
        "labels": ["Valley", "House", "Summit"], "marks": ["Storm", "Rain", "Change", "Fair", "Dry"],
        "start": [2, 2, 2], "solution": [3, 1, 0], "clues": ["diary", "diary_page"],
        "wrong": "Something clicks in the cabinet, and clicks back.",
        "effect": {"gives": [{"type": "treatment_key", "count": 1}], "sets": ["cabinet_open"], "dialogue": "cabinet"},
    },
    "valves": {
        "kind": "valves", "title": "Three valves",
        "prompt": "Three supplies, one spout, one copper flask. The gauge shows the temperature of the mix.",
        "labels": ["Spring main, 60", "Tepid return, 40", "Snowmelt, 10"], "temps": [60, 40, 10], "max": 4,
        "start": [0, 0, 0], "solution": [1, 3, 1], "target": 38, "total": 5, "clues": ["standing_order"],
        "wrong": "The pipes knock and the flask drains. That was not the mix.",
        "effect": {"gives": [{"type": "flask", "count": 1}], "sets": ["flask_filled"], "dialogue": "flask"},
    },
    "bells": {
        "kind": "bells", "title": "Four bells",
        "prompt": "Four bells on an oak frame, each with an animal cast into it. The cords run down into the floor.",
        "labels": ["Lark", "Ox", "Blackbird", "Stag"], "sounds": ["bell_lark", "bell_ox", "bell_blackbird", "bell_stag"],
        "start": [], "solution": [0, 3, 2, 1], "clues": ["bell_rule"],
        "wrong": "The last note hangs in the air. The water does not move.",
        "effect": {"sets": ["pool_drained"], "sound": "pool_drain", "dialogue": "drained"},
    },
}

# --------------------------------------------------------------------------------------------------------- notes

NOTES = {
    "packing_list": {"title": "Packing list, in Christoph's handwriting", "pages": [
        "Good socks, 4 pairs (J. packed one)\n"
        "Teal cardigan. The other teal cardigan\n"
        "Glasses, spare glasses\n"
        "Coffee. Ours, not the hotel's\n"
        "J.'s ski vest, which he will say he doesn't need\n"
        "Ring: stays on. In the water too. Especially in the water.\n\n"
        "J. says a snowed-in spa hotel is romantic. The brochure says \"closed since 1963\". We'll see who is right."]},
    "porter_log": {"title": "Porter's log", "pages": [
        "30 December 1962. Snow up to the sills. The cable car still runs, but nobody wants to leave before the New "
        "Year's bath. Forty-one guests, nine staff.",
        "31 December. At midnight they all went down to the great pool, as every year. This time the spring came up to "
        "meet them, white and thick as milk. They climbed out slowly and did not answer to their names. We call them "
        "the Steeped. They lie down when the spring is low, and they get up when it rises.",
        "They are slow and hard of hearing. Stand still, aim level, take your time. My pistol is on the desk. I never "
        "liked it.\n\nThe radio still reaches the valley. Leave a report whenever you pass, so somebody knows how far "
        "you got.",
        "The tall attendant is another matter. You hear his bell first. A signal flare stopped him for about as long "
        "as it takes to climb a flight of stairs. He gets up again. He always gets up again.\n\nHe has never come into "
        "this office. I keep the stove going. I think he can't stand dry heat."]},
    "menu": {"title": "Menu card, New Year's Eve 1962", "pages": [
        "Clear broth with semolina dumplings\nLake char in brown butter\nVeal with bread dumplings\nBaked apple\n\n"
        "At a quarter to midnight our guests are invited to the great pool. Robes are provided. Please leave your "
        "valuables with the attendant.\n\n"
        "In pencil, underneath: Table six did not touch the wine. They only wanted water, and then more water."]},
    "cook_note": {"title": "To whoever cooks here after me", "pages": [
        "At night the tall attendant goes through every drawer in the house, looking for keys. I've watched him do it. "
        "The one thing he never opens is the cold locker. So whatever he shouldn't find, I put on ice.\n\n"
        "The gallery key is in there, behind the butter. The key to the locker hangs on the hook rail, next to the "
        "range.\n\nClose the door after you. That butter is older than you are."]},
    "diary": {"title": "Diary of Adele Wimmer, room 14", "pages": [
        "28 December. Arrived with wet feet and a good appetite. There are three barometers in the reading room. One "
        "is wired to the valley, one to the house, one to the summit. The porter taps them every morning. Today all "
        "three stood at Fair. He says that is as rare as a quiet cook.",
        "30 December. The weather is turning. Since the 28th the valley glass has dropped one mark, the house glass "
        "two, the summit glass three. The terrace is closed.\n\nThe doctor keeps the key to his bath wing in the "
        "cabinet under the glasses. It opens, he says, for people who pay attention.",
        "The page for the 31st has been torn out. Someone has written in the margin: \"Gallery. The bench by the "
        "window. I wanted to see the snow.\""]},
    "diary_page": {"title": "Page torn from a diary", "pages": [
        "31 December, late. I tore this out to have something to hold on to.\n\nI passed the glasses on the way down. "
        "The valley glass had climbed back the one mark it lost. The house glass had not moved since yesterday. The "
        "summit glass had nowhere left to fall.\n\nThe doctor saw me looking. \"Remember this night,\" he said. They "
        "are calling us to the water now."]},
    "standing_order": {"title": "Standing order, Dr. Tobler", "pages": [
        "The white crust that grows on tile, wood and skin softens at 38 degrees. At 37 it stays as it is. At 39 it "
        "sets like stone. I can't explain it, and I have stopped trying.\n\nThe bathhouse door is overgrown again. "
        "Fill the copper flask at 38 and pour it along the frame.",
        "On mixing. The spring main comes in at 60 degrees, the tepid return at 40, the snowmelt at 10. Open five "
        "turns in all, no more and no fewer, or the old pipes knock.\n\nExample: two turns of 60 and three of 10 make "
        "30 degrees. If that surprises you, ask the cook to do it."]},
    "bell_rule": {"title": "House rule no. 9: emptying the great pool", "pages": [
        "The four bells beside the pool work the drain. Strike each of them once.\n\n"
        "The Lark is up before anyone.\n"
        "The Blackbird never sings straight after the Lark.\n"
        "The Ox is the last one in from the field.\n\n"
        "In any other order you will only wake the guests."]},
    "attendant_file": {"title": "Personnel file: bath attendant G.", "pages": [
        "Engaged 1949. Two metres tall when hired, and has grown since. Speaks little. Guests call him Herr Glocke, "
        "after the bronze diving bell he wears to clear the spring mouth. He answers to it.",
        "New Year's Eve 1962. Went down in the bell to see what the spring was pushing up. Came back after four hours, "
        "without his air hose, and went straight on with his work. He won't take the bell off.\n\nHe looks for people "
        "who are still dry and carries them to the water. I believe he thinks he is helping."]},
    "car_notice": {"title": "Notice to station staff", "pages": [
        "From cold, the motor needs a minute and a half. Somebody has to stay at the desk the whole time.\n\nTwo "
        "strokes of the departure bell: the car is ready. It waits for forty seconds.\n\nAt first light the brake "
        "drops by itself, and the line stays shut until dusk. This was the insurance company's idea."]},
}

# ------------------------------------------------------------------------------------------------------ dialogue

FACES = {"jhon": "jhon_three_quarter", "christoph": "christoph_three_quarter", "": None}


def says(who, text, face=None, **anims):
    line = {"who": who, "portrait": f"{who}_{face}" if face else FACES[who], "text": text}
    return line | ({"anims": anims} if anims else {})


def scene(*lines, **staging):
    """A dialogue that stops the game. `staging` may hold `camera` and `stage`."""
    return {"pause": True, "lines": list(lines)} | staging


def aside(*lines):
    """Lines that run as subtitles while the game goes on."""
    return {"pause": False, "lines": list(lines)}


J, C = "jhon", "christoph"

DIALOGUE = {
    "opening": scene(
        says("", "Kurhaus Nebelquell. Ten past one in the morning."),
        says(J, "Christoph?", "grave"),
        says(J, "First that bell. Then the lights. Then something very tall walked off with my husband, and he was "
                "complaining to it the whole way down the corridor."),
        says(J, "The front doors are snowed in. Fine. I'm not leaving without him anyway."),
        says(J, "There's a light on in the porter's office.", "side")),
    "call_1": scene(
        says(C, "Front desk? I'd like to complain about my room."),
        says(J, "Christoph! Are you hurt?", "grave"),
        says(C, "Cold feet. The rest of me is fine. They've put me by a spring underneath the bathhouse and wandered "
                "off. There's a house telephone on the wall, so I've been ringing everybody."),
        says(J, "Stay there. I'm coming."),
        says(C, "My boots are set in white stone. Staying is the one thing I can promise.", "front"),
        says(C, "The way to the bathhouse is through the winter gallery. It's locked. According to the list here, the "
                "cook has the key. Kitchen, on the far side of the dining hall."),
        says(J, "And the people in the bathrobes?"),
        says(C, "Slow. Don't let them hold your hand."),
        says(C, "Jhon? Take the porter's pistol. And take your time. I'd rather have you late than brave.", "front")),
    "locker": aside(
        says(J, "Behind the butter. Thank you, cook."),
        says(J, "Now the winter gallery. North side of the lobby.")),
    "cabinet": aside(
        says(J, "The doctor's key. East end of the gallery."),
        says(J, "And I'm not the only one who heard that click.")),
    "call_2": scene(
        says(C, "Hydrotherapy, good evening."),
        says(J, "How did you know it was me?"),
        says(C, "You're the only guest who picks up."),
        says(C, "Listen. The door from there to the bathhouse is grown shut. Warm water opens it, but the pump needs a "
                "fuse. Spares are down in the boiler room, on the workbench."),
        says(J, "How are your feet?"),
        says(C, "Still complaining, so still mine. One more thing.", "front"),
        says(C, "My ring is gone. It came off when he carried me through the bathhouse. I heard it go down the drain."),
        says(J, "I'll find it.", "front"),
        says(C, "First the fuse. Then me. The ring comes third."),
        says(C, "But it does come.", "front")),
    "glocke": scene(
        says(J, "One fuse. That was almost too easy."),
        says("", "A bell tolls. Close by, and then closer."),
        says(J, "You're the one who took him.", "grave"),
        says(J, "He's between me and the stairs. There's a second door, over by the green light.", "side"),
        camera="c1", stage={"glocke": [2.0, 7.6, S]}),
    # Somebody in room 22 has picked up the telephone; see web/js/sim/dial.js
    "office_22": aside(says(J, "That was Olivia. She doesn't wish to be disturbed.")),
    "shaken": aside(
        says(J, "He just keeps walking. As if I were a towel somebody dropped."),
        says(J, "The office. The stove. One minute, and then back to that pump.")),
    "call_3": scene(
        says(C, "I heard the bell. Are you there?"),
        says(J, "I'm here. I met him.", "front"),
        says(C, "And?"),
        says(J, "He's very tall."),
        says(C, "He hums, you know. When he thinks nobody is listening. I told him he's flat."),
        says(C, "A flare slows him down. A lot of buckshot does too. Don't try to win, Jhon. Just be somewhere else.",
             "front"),
        says(J, "I have the fuse. I'm nearly there."),
        says(C, "Good. I'm not going anywhere. Literally.")),
    "pump_on": aside(says(J, "The pipes are awake. So is the lift in the lobby, by the sound of it. Now the valves.")),
    "flask": aside(
        says(J, "Thirty-eight degrees exactly."),
        says(J, "Hold on, Christoph. I'm bringing you a foot bath.")),
    "baths_enter": aside(
        says(J, "There's a sluice door on the north side, and the whole pool is leaning on it."),
        says(J, "Four bells. The house rule next door said something about bells.")),
    "drained": aside(
        says(J, "There it goes. The sluice door is free."),
        says(J, "Whatever went down this drain is in the strainer in the boiler room by now.")),
    "found": scene(
        says(C, "You're late."),
        says(J, "You said late was fine.", "front"),
        says(C, "I did. I've had time to reconsider. Come here, and mind the edge.", "front"),
        camera="c1"),
    "rescue": scene(
        says("", "The warm water runs over the crust. It cracks, and falls away like eggshell."),
        says(C, "Oh, that's good. Thirty-eight?", christoph="idle"),
        says(J, "Exactly thirty-eight."),
        says(C, "I married a professional.", "front"),
        says(J, "Can you walk?"),
        says(C, "I can walk, I can run, and I can open the cable car. When he set me down here, I took this off his "
                "belt. He was humming. He never noticed."),
        says(J, "Christoph.", "front"),
        says(C, "If you hug me now I'll cry, and then we'll both get caught. In the cable car. Promise?", "front"),
        says(J, "Promise.", "front"),
        camera="c3", stage={"jhon": [8.2, 4.7, 0.72], "christoph": [9.0, 5.4, -2.42]}),
    "ring_alone": scene(
        says("", "The basin has run dry. Between hairpins and a room key lies a plain gold ring."),
        says(J, "There you are.", "front"),
        says(J, "He'll say he never doubted it.")),
    "ring_together": scene(
        says("", "The basin has run dry. Between hairpins and a room key lies a plain gold ring."),
        says(C, "What was that?"),
        says(J, "A washer.", "side"),
        says(C, "You have never once managed to lie to me.", "front"),
        says(J, "It's a very nice washer.", "front")),
    "walk_baths": aside(
        says(C, "They've got up again."),
        says(J, "Stay behind me."),
        says(C, "I'm behind you. Same arrangement as with spiders.")),
    "walk_gallery": aside(
        says(C, "Look at that snow. On any other night I'd call it romantic."),
        says(J, "Next year we go to the sea.")),
    "walk_lobby": aside(
        says(C, "Is the stove in the office still going? Sit down for a minute. I'll watch the door.")),
    "station_enter": aside(
        says(C, "There she is. The desk is on the left wall. Give me a minute with her."),
        says(J, "The ones on the platform aren't moving."),
        says(C, "Let's have a good look round before I make any noise.")),
    "start_car": scene(
        says(C, "An old motor with an old motor's temper. I have to stay at the desk. You keep them off us."),
        says(J, "How long?"),
        says(C, "A minute and a half. Less, if I'm polite to it."),
        says(C, "Jhon! They're moving now.", "front")),
    "finale_quarter": aside(says(C, "It's turning over! It likes me!")),
    "finale_bell": aside(says(C, "That's his bell. I think he wants his key back.")),
    "finale_flare": aside(says(C, "There's an emergency kit under the desk. Catch!")),
    "finale_soon": aside(says(C, "Nearly there! Start walking towards the car!")),
    "finale_ready": aside(says(C, "That's it! In, in, in!")),
    "end_ring": scene(
        says("", "The brake lets go. The car swings free of the platform, out over the snow."),
        says(J, "Give me your hand. No, the other one.", "front"),
        says(C, "Jhon."),
        says(J, "It took the long way round. So did I.", "front"),
        says(C, "In the dark, in this house, with him behind you. And you stopped to look for it.", "front"),
        says(J, "You said it came third."),
        says(C, "Come here.", "front", jhon="hug", christoph="hug"),
        says("", "Far below them the bell tolls once, and then not again.", jhon="hug", christoph="hug"),
        camera="c3", stage={"jhon": [6.3, 8.9, E], "christoph": [6.75, 8.9, W]}),
    "end_rescued": scene(
        says("", "The brake lets go. The car swings free of the platform, out over the snow."),
        says(C, "My hand feels wrong without it."),
        says(J, "We'll find you another one.", "front"),
        says(C, "It won't have been to the bottom of a spa hotel."),
        says(J, "No. But you're here. You're what I came for.", "front"),
        says(C, "Move over. I'm cold, and you're warm.", "front"),
        camera="c3", stage={"jhon": [6.08, 8.9, E], "christoph": [6.8, 8.9, W]}),
    "end_late": scene(
        says("", "First light touches the cable. Somewhere above, the brake drops."),
        says(J, "No. No, no, no.", "grave"),
        says(C, "Shut until dusk. The insurance company's idea."),
        says(J, "I'm sorry. I was too slow.", "grave"),
        says(C, "You came through all of that to sit next to me on a bench. I've had much worse mornings.", "front"),
        camera="c3", stage={"jhon": [6.4, 7.4, E], "christoph": [7.3, 7.4, W]}),
}

ENDINGS = {
    "ring": {"title": "Where it belongs", "dialogue": "end_ring", "text": [
        "The sun came over the ridge when they were halfway down, and the whole valley turned pink.",
        "At the bottom somebody asked them how the hotel was. Christoph thought about it. \"Quiet,\" he said, \"apart "
        "from the staff.\"",
        "He held Jhon's hand all the way home. The ring stayed on."]},
    "rescued": {"title": "Home by morning", "dialogue": "end_rescued", "text": [
        "They watched the Kurhaus get smaller until it was only a dark window in the snow.",
        "Jhon fell asleep on Christoph's shoulder before they reached the valley.",
        "In the boiler room, in a strainer that had long run dry, lay a plain gold ring."]},
    "late": {"title": "Until dusk", "dialogue": "end_late", "text": [
        "The sun came up. Down in the house the bells went quiet, one after the other.",
        "They barred the station door, shared the last of the good coffee and sat down close together to wait.",
        "At dusk the car would run again. So would he."]},
}

GOALS = [{"until": until, "clock": clock, "text": text} for until, clock, text in [
    ("call_1", "01:10", "There is light in the porter's office, west of the lobby. Look there first."),
    ("gallery_key_taken", "01:30", "The cook has the gallery key. The kitchen is past the dining hall."),
    ("cabinet_open", "02:20", "The doctor's key is in the reading room, at the west end of the winter gallery. "
                              "Set the three barometers."),
    ("fuse_taken", "03:10", "Hydrotherapy is at the east end of the gallery. Its pump needs a fuse from the boiler room "
                            "below."),
    ("escaped", "03:40", "Get away from Herr Glocke. There is a second door by the green light."),
    ("pump_on", "03:50", "Fit the fuse in the pump panel in Hydrotherapy."),
    ("flask_filled", "04:20", "Mix water at exactly 38 degrees at the three valves."),
    ("pool_drained", "04:50", "Pour the warm water on the bathhouse door. Then drain the great pool with the four bells."),
    ("rescued", "05:20", "The sluice door in the bathhouse leads down to Christoph."),
    ("car_started", "06:00", "Take Christoph to the cable car: through the gallery, over the bridge."),
    ("car_ready", "06:40", "Hold out until the car has power."),
    ("boarded", "06:50", "Get into the car, both of you, before first light."),
]]

# Herbs, tea and Christmas food
ITEMS |= provisions.ITEMS
DIALOGUE |= provisions.DIALOGUE
NOTES["cook_note"]["pages"] += provisions.COOK_NOTE_PAGES
for name, things in provisions.PLACEMENTS.items():
    ROOMS[name]["items"] += things

START = {"room": "lobby", "pos": [6.5, 1.6], "yaw": N, "inventory": [{"type": "knife", "count": 1}]}

# The night of 24 December by itself; export.py proves that it needs nothing else
PART_ONE = {
    "start": START, "rooms": ROOMS, "items": ITEMS, "notes": NOTES, "puzzles": PUZZLES, "dialogue": DIALOGUE,
    "goals": GOALS, "endings": ENDINGS, "player": PLAYER, "enemyTypes": ENEMY_TYPES, "stalker": STALKER,
    "companion": COMPANION, "finale": FINALE,
}

# The Night of the Masks. Imported down here because it is written with the helpers above
import world_act2  # noqa: E402

WORLD = world_act2.join(PART_ONE)
ROOMS = WORLD["rooms"]
