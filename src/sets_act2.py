"""The eleven rooms of "The Night of the Masks": styles, floors and ceilings, and the two doors that they break into old rooms.
What lies about in them, and their extra light, is in sets_act2_dressing.py."""
import numpy as np

import props_doors
import sets_shell as shell
from props_act2_chapel import CRACK

BLOCKS = 0.47, 0.235        # masonry of the tower and the cellar

STYLES = {
    "corridor": dict(upper="paper_fan", foot=("wood", "walnut", 1.05), skirting="walnut", cornice="cream", ceiling="ceiling", haze=0.011),
    "room22": dict(upper="paper_meadow", foot=("wood", "oak", 0.95), skirting="oak", cornice="cream", ceiling="ceiling", haze=0.006),
    "room14": dict(upper="paper_rose", foot=("wood", "cream", 0.85), skirting="cream", cornice="cream", ceiling="ceiling", haze=0.012),
    "cardroom": dict(upper="paper_card", foot=("wood", "walnut", 1.15), skirting="walnut", cornice="walnut", ceiling="ceiling", haze=0.016),
    "ballroom": dict(upper="paper_ball", foot=("wood", "cream", 0.92), skirting="cream", cornice="cream", ceiling="ceiling", haze=0.010),
    "direction": dict(upper="paper_stripe", foot=("wood", "walnut", 1.30), skirting="walnut", cornice="walnut", ceiling="ceiling", haze=0.011),
    "surgery": dict(upper="plaster_cold", foot=("tile", "tile_white", 2.1, 0.15, "tile_teal"), skirting=None, cornice=None, ceiling="ceiling",
                    haze=0.009),
    "chapel": dict(upper="plaster_chapel", foot=("none",), skirting="sandstone", cornice="sandstone", ceiling="plaster_chapel", haze=0.012),
    "tower": dict(upper="grout", foot=("brick", "ashlar", 5.2, *BLOCKS), skirting=None, cornice=None, ceiling="board", haze=0.013),
    "laundry": dict(upper="plaster_cold", foot=("tile", "tile_kitchen", 2.4, 0.15, "tile_teal"), skirting=None, cornice=None, ceiling="ceiling",
                    haze=0.022),
    "winecellar": dict(upper="grout", foot=("brick", "cellar_stone", 3.4, *BLOCKS), skirting=None, cornice=None, ceiling="plaster_soot",
                       haze=0.016),
}

SKYLIGHT = [19.5, 1.15, 21.3, 2.45]                             # holes: in the corridor's ceiling, in the floors of chapel and wine cellar
CRACKED = [1.30, 2.55, 2.80, 3.85]
SUNKEN = [8.12, 0.12, 10.88, 3.08]
HOLES = {"chapel": [CRACKED], "winecellar": [SUNKEN]}

# Doors of part two in rooms of 24 December; sets.py builds these rooms as they were and breaks the doors in at the end
NEW_DOORS = "lobby_corridor", "kitchen_winecellar"


# --------------------------------------------------------------------------------------------------------- floors

def carpet(k, mat, w, d):
    """Fitted carpet, a little uneven, with the seams of its strips."""
    k.field(mat, -0.35, -0.35, w + 0.35, d + 0.35, lambda x, y: 0.0012 * np.sin(x * 4.1 + y) * np.sin(y * 3.3)
            - 0.004 * np.exp(-(((x + 0.35) % 1.4 - 0.7) / 0.012) ** 2), 0.05)


def cracked_floor(k):
    """The flags round the crack in the chapel, broken along its line."""
    x0, y0, x1, y1 = CRACKED
    mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    line = np.vstack([[-0.75, 0.03, 0.0], CRACK, [0.75, -0.06, 0.0]])
    line[:, :2] += mid
    for s, far in ((1, y1), (-1, y0)):
        cuts = [0, 3, 6, 8, len(line) - 1] if s > 0 else [0, 4, 7, len(line) - 1]
        for a, b in zip(cuts, cuts[1:]):
            edge = np.stack([line[a:b + 1, 0], line[a:b + 1, 1] + s * line[a:b + 1, 2] / 2], 1)
            edge[0, 0] += 0.005
            edge[-1, 0] -= 0.005
            slab = np.vstack([edge, [(edge[-1, 0], far - 0.005 * s), (edge[0, 0], far - 0.005 * s)]])
            lift = k.rng.uniform(-0.008, 0.006)
            k.plate("chapel_floor", slab if s > 0 else slab[::-1], -0.07 + lift, lift)


def floor(k, name, w, d):
    if name == "corridor":
        shell.planks(k, "parquet", -0.2, -0.2, w + 0.2, d + 0.2, 0.15, 2.4, tilt=0.001)
    if name == "room22":
        shell.planks(k, "parquet", -0.2, 0, w + 0.2, d + 0.2, 0.17, 2.6, along_x=False, tilt=0.001)
    if name in ("room14", "cardroom", "direction"):
        carpet(k, {"room14": "carpet_rose", "cardroom": "carpet_green", "direction": "carpet_wine"}[name], w, d)
    if name == "ballroom":
        shell.herringbone(k, "parquet_ball", w + 0.5, d + 0.3, 0.64, 0.128)
    if name == "surgery":
        shell.tiles(k, 0, 0, w, d + 0.2, 0.2, lambda i, j: "tile_black" if (i + j) % 2 and min(i, 31 - i, j, 29 - j) == 1 else "tile_floor", missing=0.006)
    if name == "chapel":
        shell.flagstones(k, "chapel_floor", w + 0.2, d + 0.2, 0.72, [CRACKED])
        cracked_floor(k)
        shell.slabs(k, "sandstone", np.array([(0.0, 1.95, -0.02)]), np.array([(1.22, 4.45, 0.004)]), 0.003, 0, 0)
    if name == "tower":
        shell.planks(k, "board", 0, -0.2, w, d, 0.24, 3.0, tilt=0.002)
    if name == "laundry":
        shell.tiles(k, -0.2, 0, w + 0.2, d, 0.2, lambda i, j: "tile_teal" if j in (17, 18) else "tile_black" if i % 5 == 0 and j % 5 == 0 else "tile_floor",
                    missing=0.012)
    if name == "winecellar":
        shell.flagstones(k, "flag", w + 0.2, d + 0.2, 0.82, [SUNKEN])


# ------------------------------------------------------------------------------------------------------- ceilings

def roof(k, name, mat, w, d, h):
    shell.ceiling(k, mat, w, d, h, SKYLIGHT if name == "corridor" else None)
    if name == "corridor":
        for a in (5.9, 10.5, 14.3, 22.3):                                                      # arches between the doors
            k.box("cream", (a - 0.11, 0, h - 0.16), (a + 0.11, d, h), 0.02)
            for y0, y1 in ((0, 0.05), (d - 0.05, d)):
                k.box("cream", (a - 0.11, y0, 0), (a + 0.11, y1, h), 0.015)
        x0, y0, x1, y1 = SKYLIGHT
        for lo, hi in (((x0 - 0.1, y0 - 0.1), (x0, y1 + 0.1)), ((x1, y0 - 0.1), (x1 + 0.1, y1 + 0.1)), ((x0, y0 - 0.1), (x1, y0)), ((x0, y1), (x1, y1 + 0.1))):
            k.box("cream", (*lo, h), (*hi, h + 0.58), 0.01)
        k.sheet("view:night", [[(x0 - 3, y0 - 2, h + 2.2), (x0 - 3, y1 + 2, h + 2.2)], [(x1 + 3, y0 - 2, h + 2.2), (x1 + 3, y1 + 2, h + 2.2)]], image=True)
    if name == "room22":
        shell.beams(k, "oak", w, d, h, 4, 1, 0.14, 0.14)
        shell.rosette(k, "cream", 3.2, 2.9, h, 0.35)
    if name == "room14":
        shell.rosette(k, "cream", 2.8, 2.7, h, 0.6)
    if name in ("cardroom", "direction"):
        shell.beams(k, "walnut", w, d, h, 4, 4, 0.15, 0.16)
    if name == "ballroom":
        ballroom_stucco(k, w, d, h)
    if name == "surgery":
        k.tube("paint_cream", [(0.0, 5.4, h - 0.16), (w, 5.4, h - 0.16)], 0.04)
        k.tube("copper", [(0.0, 5.53, h - 0.12), (w, 5.53, h - 0.12)], 0.018)
    if name == "chapel":
        for a in (1.9, 3.8, 5.7):                                                              # timber trusses
            k.box("oak", (a - 0.09, 0, h - 0.62), (a + 0.09, d, h - 0.44), 0.015)
            k.box("oak", (a - 0.07, d / 2 - 0.07, h - 0.5), (a + 0.07, d / 2 + 0.07, h), 0.012)
            for s in (-1, 1):
                k.tube("oak", [(a, d / 2 + s * d / 2, h - 1.35), (a, d / 2 + s * (d / 2 - 0.75), h - 0.55)], 0.055, 6)
                k.tube("oak", [(a, d / 2 + s * 1.5, h - 0.5), (a, d / 2, h - 0.03)], 0.05, 6)
    if name == "tower":
        k.box("oak", (3.25 - 1.32, 0, 3.72), (3.25 - 1.08, d, 3.98), 0.02)                         # the frame that carries the bell
        k.box("oak", (3.25 + 1.08, 0, 3.72), (3.25 + 1.32, d, 3.98), 0.02)
        for a in np.linspace(0.6, d - 0.6, 6):
            k.box("oak", (0, a - 0.07, h - 0.22), (w, a + 0.07, h), 0.012)
        k.tube("canvas", [(4.42, 4.4, 3.98), (4.75, 4.45, 3.2), (4.82, 4.5, 2.0), (4.80, 4.5, 1.1)], 0.014, 7, 8)     # bell rope
        k.lathe("wool_red", [(0.014, 0), (0.028, 0.03), (0.028, 0.34), (0.014, 0.37)], 4.80, 4.5, 1.0, 12)
    if name == "laundry":
        for a in (2.9, 5.75, 8.6):
            k.box("paint_green", (a - 0.08, 0, h - 0.03), (a + 0.08, d, h - 0.005), 0.003)
            k.box("paint_green", (a - 0.012, 0, h - 0.24), (a + 0.012, d, h - 0.02), 0.002)
            k.box("paint_green", (a - 0.08, 0, h - 0.26), (a + 0.08, d, h - 0.235), 0.003)


def ballroom_stucco(k, w, d, h):
    """Gilt fields on the walls between doors, windows and mirrors, half columns, and a great oval in the ceiling."""
    def field(side, a, b, z0, z1):
        x, y, yaw = {"s": (0, 0, 0.0), "e": (w, 0, np.pi / 2), "n": (w, d, np.pi), "w": (0, d, -np.pi / 2)}[side]
        with k.at(x, y, 0, yaw):
            k.rim("gilt", np.array([(a, z0), (b, z0), (b, z1), (a, z1)]), [(0, 0.002), (0, 0.022), (0.02, 0.03), (0.035, 0.012), (0.04, 0.002)])
            for cx, cz in ((a, z0), (b, z0), (a, z1), (b, z1)):
                k.ball("gilt", (cx + (0.04 if cx == a else -0.04), 0.012, cz + (0.04 if cz == z0 else -0.04)), (0.07, 0.02, 0.07), 0.4, 4, 9)
    # along the wall from its left end as sets.py counts it: south from the west, east from the south, north from the east, west from the north
    for side, a, b in (("s", 0.35, 1.75), ("s", 4.55, 5.65), ("s", 8.35, 9.5), ("s", 11.6, 13.6), ("e", 0.35, 1.35), ("e", 3.9, 4.9), ("e", 7.5, 8.4),
                       ("n", 0.45, 2.6), ("n", 12.95, 13.7), ("w", 0.4, 2.4), ("w", 4.05, 6.2), ("w", 7.95, 10.1)):
        field(side, a, b, 1.15, h - 0.95)
    for y in (0.0, d):
        for x in (0.12, 6.0 if y else 5.85, 8.0 if y else 8.15, w - 0.12):
            s = 1 if y == 0 else -1
            k.box("cream", (x - 0.13, y, 0), (x + 0.13, y + s * 0.06, h - 0.62), 0.012)
            k.box("gilt", (x - 0.17, y, h - 0.62), (x + 0.17, y + s * 0.10, h - 0.50), 0.02)
            for i in (-0.06, 0.0, 0.06):
                k.box("gilt", (x + i - 0.006, y, 1.0), (x + i + 0.006, y + s * 0.066, h - 0.75), 0.002)
    a = np.linspace(0, 2 * np.pi, 97)[:-1]
    for r, drop, mat in ((1.0, 0.10, "cream"), (0.90, 0.05, "gilt"), (0.45, 0.07, "cream")):
        k.tube(mat, np.stack([w / 2 + 4.3 * r * np.cos(np.r_[a, 0]), d / 2 + 3.2 * r * np.sin(np.r_[a, 0]), 0 * np.r_[a, 0] + h - drop * 0.3], 1), drop, 8)


# --------------------------------------------------------------------------------------------- doors in old rooms

def break_in(k, wall, door):
    """Opens a finished wall for a door that part two adds. Every piece in its way is cut into what is left of it at the
    left, at the right and above; nothing is drawn again, so the rest of the room keeps every random number it had."""
    middle, yaw = wall
    slim = props_doors.CASINGS[door["style"]]
    k.rng = np.random.default_rng(22)
    x = (door["pos"][0] - middle[0]) * np.sin(yaw) - (door["pos"][1] - middle[1]) * np.cos(yaw)
    with k.at(*middle, 0, yaw - np.pi / 2):
        turn, shift = k.frame[:3, :3], k.frame[:3, 3]
        pieces, k.parts = k.parts, {mat: [] for mat in k.parts}
        for mat, parts in pieces.items():
            for world, tex, rnd, faces in parts:
                count = int(np.argmax(rnd != rnd[0])) or len(rnd)
                here, tex = ((world - shift) @ turn).reshape(-1, count, 3), tex.reshape(-1, count, 3)
                lo, hi = here.min(1), here.max(1)
                room = slim * (hi[:, 1] > 0.001)                                               # whatever stands out ends at the casing
                a, b, top = x - door["width"] / 2 - room, x + door["width"] / 2 + room, props_doors.HEIGHT + room
                cut = (hi[:, 0] > a) & (lo[:, 0] < b) & (lo[:, 2] < top) & (hi[:, 2] > 0.03) & (lo[:, 1] > -0.4) & (hi[:, 1] < 0.09)
                faces = [f.reshape(len(here), -1, f.shape[-1]) - (np.arange(len(here)) * count)[:, None, None] for f in faces]
                keep = np.flatnonzero(~cut)
                k.parts[mat].append((here[keep].reshape(-1, 3) @ turn.T + shift, tex[keep].reshape(-1, 3), np.repeat(rnd[::count][keep], count),
                                     [(f[keep] + (np.arange(len(keep)) * count)[:, None, None]).reshape(-1, f.shape[-1]) for f in faces]))
                for i in np.flatnonzero(cut):
                    for low, high in (((-99, -99), (a[i], 99)), ((b[i], -99), (99, 99)), ((a[i], top[i]), (b[i], 99))):
                        part = here[i].copy()
                        part[:, [0, 2]] = np.clip(part[:, [0, 2]], low, high)
                        if np.ptp(part[:, 0]) > 0.004 and np.ptp(part[:, 2]) > 0.004:
                            order = np.argsort(-np.ptp(here[i], axis=0), kind="stable")
                            k.parts[mat].append((part @ turn.T + shift, tex[i] + (part - here[i])[:, order], np.full(count, rnd[i * count]), [f[i] for f in faces]))
        k.parts = {mat: parts for mat, parts in k.parts.items() if sum(len(q[0]) for q in parts)}
        with k.at(x, 0):
            props_doors.STYLES[door["style"]](k, door["width"])
            if door["id"] == "kitchen_winecellar":                  # pots hang before the usual place: the plate is on the door
                with k.at(0, props_doors.BACK + 0.016, -0.97):
                    props_doors.sign(k, door)
            else:
                props_doors.sign(k, door)
