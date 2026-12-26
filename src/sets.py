"""Builds one room in Blender: shell, doors, props, dressing, light and haze."""
from math import cos, pi, sin

import bpy
import numpy as np

import bl
import sets_act2 as act2
import sets_act2_dressing as act2_dressing
import sets_dressing as dressing
import sets_floors as floors
import props
import props_doors
import props_windows
import sets_shell as shell
from mats import material
from meshlib import Kit
from mats_graph import Graph
from world import ROOMS, SNOW, SPRING
from world_act2_ball import MOON

WINDOWS = ("tall_window", "arched_window", "broken_window", "small_window", "frosted_window", "round_window", "belfry_arch", "chapel_rose")

# foot: ("wood", material, height) or ("tile", material, height, tile size, top row). haze: share of light scattered per metre.
STYLES = {
    "lobby": dict(upper="paper_pine", foot=("wood", "walnut", 1.25), skirting="walnut", cornice="cream", ceiling="ceiling",
                  haze=0.008),
    "office": dict(upper="paper_leaf", foot=("wood", "oak", 1.0), skirting="oak", cornice="cream", ceiling="ceiling", haze=0.009),
    "dining": dict(upper="paper_drop", foot=("wood", "cream", 0.95), skirting="cream", cornice="cream", ceiling="ceiling",
                   haze=0.013),
    "kitchen": dict(upper="plaster", foot=("tile", "tile_kitchen", 1.8, 0.15, "tile_teal"), skirting=None, cornice=None,
                    ceiling="ceiling", haze=0.014),
    "gallery": dict(upper="plaster_cold", foot=("wood", "sage", 0.68), skirting="sage", cornice="cream", ceiling="ceiling",
                    haze=0.015),
    "library": dict(upper="paper_leaf", foot=("wood", "walnut", 1.1), skirting="walnut", cornice="walnut", ceiling="ceiling",
                    haze=0.012),
    "treatment": dict(upper="plaster_cold", foot=("tile", "tile_white", 2.1, 0.15, "tile_teal"), skirting=None, cornice=None,
                      ceiling="ceiling", haze=0.015),
    "boiler": dict(upper="plaster_soot", foot=("brick", "brick", 3.6, 0.25, 0.085), skirting=None, cornice=None, ceiling="plaster_soot",
                   haze=0.015),
    "baths": dict(upper="plaster_cold", foot=("tile", "tile_white", 2.85, 0.15, "tile_teal"), skirting="tile_deep", cornice="cream",
                  ceiling="ceiling", haze=0.015),
    "spring": dict(upper="rock", foot=("none",), skirting=None, cornice=None, ceiling="rock", haze=0.025),
    "station": dict(upper="plaster_cold", foot=("boards", "sage", 1.35), skirting=None, cornice=None, ceiling="board", haze=0.01),
} | act2.STYLES


def frames(size):
    """The four walls: name, middle, yaw, half length."""
    w, d, _ = size
    return (("s", (w / 2, 0), pi / 2, w / 2), ("e", (w, d / 2), pi, d / 2), ("n", (w / 2, d), -pi / 2, w / 2),
            ("w", (0, d / 2), 0.0, d / 2))


def old_doors(room):
    return [x for x in room["doors"] if x["id"] not in act2.NEW_DOORS]


def openings(room, middle, yaw):
    """Doors and windows on one wall, in the wall's own frame."""
    found = []
    for thing in [*old_doors(room), *(x for x in room["decor"] if x["prop"] in WINDOWS)]:
        dx, dy = thing["pos"][0] - middle[0], thing["pos"][1] - middle[1]
        if abs(dx * cos(yaw) + dy * sin(yaw)) > 0.01 or abs(cos(thing["yaw"] - yaw) - 1) > 0.01:
            continue
        x = dx * sin(yaw) - dy * cos(yaw)
        if "style" in thing:
            found.append(dict(x=x, z=0, w=thing["width"], h=props_doors.HEIGHT, outline=None))
        else:
            w, _, h = thing["size"]
            shape = props_windows.outline(thing["prop"], w, h, thing["pos"][2]) + (x, 0)
            found.append(dict(x=x, z=thing["pos"][2], w=w, h=h, outline=shape))
    return found


def build_shell(k, name, room):
    w, d, h = room["size"]
    style = STYLES[name]
    floors.floor(k, name, w, d)
    for side, middle, yaw, half in frames(room["size"]):
        if name == "station" and side == "n":
            continue
        holes = openings(room, middle, yaw)
        with k.at(*middle, 0, yaw - pi / 2):
            if name == "spring":
                fixed = [((x["pos"][0] - middle[0]) * sin(yaw) - (x["pos"][1] - middle[1]) * cos(yaw), x["pos"][2] + 0.2)
                         for x in room["decor"] if x["prop"] != "crust_curtain" and abs(cos(x["yaw"] - yaw) - 1) < 0.01]
                shell.rock_wall(k, half, h, holes, fixed)
            else:
                shell.wall(k, style, half, h, holes)
    for x in old_doors(room):
        with k.at(*x["pos"], 0, x["yaw"] - pi / 2):
            props_doors.STYLES[x["style"]](k, x["width"])
            lit = any(q["prop"] == "exit_sign" and np.hypot(q["pos"][0] - x["pos"][0], q["pos"][1] - x["pos"][1]) < 1
                      for q in room["decor"])
            if h > 3.1 and not lit:
                props_doors.sign(k, x)
    floors.roof(k, name, style["ceiling"], w, d, h)


def light(room):
    """Lamps are points as in world.py. Snowlight comes through the window it belongs to, with the same strength inside."""
    panes = [x for x in room["decor"] if x["prop"] in WINDOWS]
    scales = act2_dressing.MOOD.get(room["name"], ((), 1))[0]
    for i, x in enumerate(room["lights"]):
        if i < len(scales):
            x = x | {"power": x["power"] * scales[i]}
        if not x["power"]:
            continue
        px, py, pz = x["pos"]
        near = [q for q in panes if np.hypot(q["pos"][0] - px, q["pos"][1] - py) < 0.8]
        if x["color"] in (SNOW, MOON) and near:
            q = near[0]
            wide, _, high = q["size"]
            nx, ny, mid = cos(q["yaw"]), sin(q["yaw"]), q["pos"][2] + high / 2
            cx, cy = q["pos"][:2]
            bl.area((cx - nx * 0.10, cy - ny * 0.10, mid), (cx + nx * 2, cy + ny * 2, mid), x["color"], x["power"] * 0.45,
                    wide * 0.9, high * 0.9)
            bl.spot((cx - nx * 4.2 - ny * 1.6, cy - ny * 4.2 + nx * 1.6, mid + 3.4), (cx, cy, mid), x["color"], x["power"] * 9, 0.75,
                    0.10)
        else:                       # the glow over the spring hangs higher here, or it would burn out the rim
            lift, share = (1.1, 0.6) if room["name"] == "Spring Chamber" and x["color"] == SPRING else (0, 1)
            bl.point((px, py, pz + lift), x["color"], x["power"] * share, x["radius"])
    dressing.extra_light(room)


def ambient(room):
    """The even fill from world.py, darker in corners."""
    world = bpy.context.scene.world
    world.use_nodes = True
    dim = act2_dressing.MOOD.get(room["name"], ((), 1))[1]
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*(c * dim for c in room["ambient"]), 1.0)
    world.light_settings.distance, world.light_settings.ao_factor = 1.5, 0.045


def haze(room, amount):
    w, d, h = room["size"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(w / 2, d / 2, h / 2 - 1))
    box = bpy.context.object
    box.name, box.scale = "haze", (w - 0.02, d - 0.02, h + 1.98)
    g = Graph("haze")
    for x, y, wide, high, much in act2_dressing.MIST.get(room["name"], ()):
        px, py, pz = g.pos.xyz()
        away = ((px - x) * (px - x) + (py - y) * (py - y)) * (1 / wide ** 2) + pz.abs() * (1 / high)
        amount = away.step(0.05, 1.0, 1, 0) * g.noise(g.wobble(g.pos, 1.5, 0.5), 1.4, 4, 0.6).step(0.38, 0.72) * much + amount
    g.surface(g.node("VolumeScatter", 0, {}, Color=(0.9, 0.93, 1.0), Density=amount, Anisotropy=0.45), volume=True)
    box.data.materials.append(g.mat)
    return box


def build(name):
    """Everything in the room, ready to render. Returns the haze box, which the depth pass must leave out."""
    room = ROOMS[name]
    k = Kit(seed=sum(map(ord, name)))
    k.room = name
    build_shell(k, name, room)
    for x in room["solids"]:
        props.solid(k, x)
    for x in room["decor"]:
        props.decor(k, x, room["size"])
    dressing.dress(k, name)
    for x in room["doors"]:
        if x["id"] in act2.NEW_DOORS:
            act2.break_in(k, next((middle, yaw) for _, middle, yaw, _ in frames(room["size"]) if yaw == x["yaw"]), x)
    bl.add_kit(k, material)
    light(room)
    ambient(room)
    return haze(room, STYLES[name]["haze"])
