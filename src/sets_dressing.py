"""The wear of sixty winters, room by room: rubble, papers, snow, crust, cables. Nothing here blocks the way."""
from math import cos, pi, sin

import numpy as np

import bl
import props
import props_parts as p
from meshlib import fbm


def crumbs(k, x0, y0, x1, y1, count, mats=("rubble",), size=0.02):
    """Flakes of plaster, splinters, dead leaves: flat enough to walk over."""
    for _ in range(count):
        s = size * k.rng.uniform(0.3, 1.4)
        with k.at(k.rng.uniform(x0, x1), k.rng.uniform(y0, y1), s * 0.15, k.rng.uniform(0, 6), k.rng.uniform(-0.2, 0.2)):
            k.box(k.rng.choice(mats), (-s, -s * k.rng.uniform(0.3, 1), -s * 0.12), (s, s * k.rng.uniform(0.3, 1), s * 0.12),
                  s * 0.1)


def shards(k, x0, y0, x1, y1, count, size=0.06):
    for _ in range(count):
        s, a = size * k.rng.uniform(0.3, 1.3), k.rng.uniform(0, 6)
        tri = [(s * cos(a + t) * r, s * sin(a + t) * r) for t,
               r in ((0, 1), (2.1, k.rng.uniform(0.4, 1)), (4.0, k.rng.uniform(0.3, 1)))]
        with k.at(k.rng.uniform(x0, x1), k.rng.uniform(y0, y1), 0.004, 0, k.rng.uniform(-0.05, 0.05)):
            k.plate("glass", tri, 0, 0.003)


def sheets_on_floor(k, x0, y0, x1, y1, count):
    for _ in range(count):
        p.papers(k, k.rng.uniform(x0, x1), k.rng.uniform(y0, y1), 0.003, 1, 0.05, 0.2,
                 k.rng.choice(["picture:letter", "picture:notice"]))


def picture_at(k, x, y, z, yaw, w, h, crooked=0.0, name="winter_landscape"):
    with k.at(x, y, z, yaw - pi / 2, roll=crooked):
        props.PROPS[name](k, w, 0.08, h)


def cable(k, points, r=0.008, mat="rubber"):
    k.tube(mat, points, r, 6, 8)


def corner_crust(k, x, y, amount=1.0, size=0.08):
    p.crust_patch(k, x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.0, amount, size)


def sconce(k, x, y, z, yaw):
    """Small wall light for lamps that world.py lists without a fitting."""
    with k.at(x, y, z, yaw - pi / 2):
        k.box("brass", (-0.05, 0, -0.12), (0.05, 0.02, 0.06), 0.01)
        k.tube("brass", [(0, 0.02, -0.05), (0, 0.12, -0.08), (0, 0.15, 0.0)], 0.009, 8, 5)
        k.lathe("shade_linen", [(0.095, 0.02), (0.055, 0.17)], 0, 0.15, 0, 20)
        k.lathe("bulb", [(0, 0.02), (0.022, 0.05), (0.022, 0.08), (0, 0.1)], 0, 0.15, 0, 10)


def lobby(k):
    crumbs(k, 9.0, 6.6, 12.8, 7.4, 110, ("rubble", "rubble", "board"), 0.03)
    crumbs(k, 0.2, 0.2, 12.8, 9.8, 90)
    sheets_on_floor(k, 1.8, 6.0, 5.0, 6.7, 6)
    sheets_on_floor(k, 6.0, 7.0, 8.5, 9.5, 4)
    sconce(k, 0, 6.35, 1.9, 0)
    picture_at(k, 13, 6.45, 1.7, pi, 1.0, 0.75, 0.05)
    picture_at(k, 0, 8.4, 1.75, 0, 0.9, 0.65)
    # blown in under the front door
    k.field("snow", 5.7, 0.0, 7.3, 0.35, lambda x, y: 0.05 * np.clip(1 - y / 0.33, 0, 1) * (0.7 + 0.3 * np.sin(x * 9)), 0.03)


def office(k):
    cable(k, [(0.3, 3.3, 0.9), (0.05, 3.5, 0.5), (0.05, 3.9, 0.02), (0.05, 4.9, 0.02), (1.9, 4.95, 0.02), (2.2, 4.95, 0.5)])
    sheets_on_floor(k, 1.0, 1.0, 4.4, 4.0, 3)
    for i, (a, b) in enumerate(((4.35, 3.75), (4.50, 3.86), (4.42, 3.8))):                    # firewood by the stove
        k.tube("board", [(a + 0.35, b + 0.05 * i, 0.05 + 0.075 * i), (a + 0.62, b + 0.05 * i, 0.05 + 0.075 * i)], 0.045, 9)


def dining(k):
    crumbs(k, 0.2, 3.3, 12.8, 6.1, 70)
    shards(k, 3.0, 3.3, 9.0, 4.0, 26, 0.04)
    for _ in range(60):                                                                       # paper streamers from the last party
        with k.at(k.rng.uniform(1.0, 11.5), k.rng.uniform(3.3, 6.0), 0.004, k.rng.uniform(0, 6)):
            t = np.linspace(0, k.rng.uniform(2, 5), 30)
            curl = np.stack([0.05 * t * np.cos(t * 1.7), 0.05 * t * np.sin(t * 1.7), 0.004 + 0.003 * np.sin(t * 9)], 1)
            k.sheet(k.rng.choice(["case_teal", "enamel_red", "case_mustard"]), np.stack([curl, curl + (0.0, 0.013, 0.0)], 1))
    corner_crust(k, 0.35, 9.2, 1.2)
    p.crust_patch(k, 0, 6.3, 0.8, 8.3, 1.28, 1.3, 0.05)
    sconce(k, 13, 6.6, 1.45, pi)


def kitchen(k):
    shards(k, 1.0, 1.0, 7.4, 2.7, 30, 0.05)
    for _ in range(14):
        with k.at(k.rng.uniform(1.2, 7.2), k.rng.uniform(4.6, 6.8), 0.004, k.rng.uniform(0, 6), 0.1):
            a = k.rng.uniform(0, 4)
            k.lathe("china", [(0.02, 0), (0.06, 0.004), (0.11, 0.016), (0.115, 0.019)], n=14, arc=k.rng.uniform(1, 3.4))
    with k.at(5.95, 1.6, 0.0, 0.4, pi / 2):
        k.lathe("copper", [(0.0, 0), (0.12, 0), (0.13, 0.1), (0.125, 0.1)], 0, 0.13, 0, 24)
    corner_crust(k, 1.9, 0.5, 1.0, 0.05)
    cable(k, [(4.3, 3.6, 3.2), (4.3, 3.6, 3.05)], 0.01)


def gallery(k):
    shards(k, 4.6, 2.2, 7.4, 3.3, 70, 0.07)
    k.field("snow", 4.2, 2.3, 7.6, 4.19, lambda x, y: 0.055 * np.clip((y - 2.35 - 0.35 * fbm(np.stack([x.ravel() * 2, 0 * x.ravel(),
                                                            0 * x.ravel()], 1), 3, 2).reshape(x.shape)) / 0.9, 0, 1)
            * np.clip(1 - ((x - 5.9) / 1.65) ** 4, 0, 1) - 0.004, 0.05)
    for _ in range(55):
        k.box("leaf_dead", *(lambda x, y: ((x, y, 0.021), (x + 0.05, y + 0.02, 0.025)))(k.rng.uniform(4.8, 7.6),
                                                            k.rng.uniform(0.7, 1.7)), 0.001)
    for x, y in ((5.2, 3.05), (5.55, 3.12)):                                                  # bath slippers
        with k.at(x, y, 0.03, 1.2):
            k.cushion("sheet_white", (-0.045, -0.13, 0), (0.045, 0.13, 0.03), 3)
            k.cushion("sheet_white", (-0.047, 0.0, 0.01), (0.047, 0.12, 0.065), 2.5)
    crumbs(k, 0.3, 0.2, 21.8, 4.0, 130)
    for x, wide, tilt in ((3.3, 1.1, 0.0), (6.95, 0.7, 0.06), (17.0, 1.2, -0.04), (19.6, 0.9, 0.0)):
        picture_at(k, x, 0, 1.55, pi / 2, wide, wide * 0.62, tilt)
    picture_at(k, 10.35, 0, 1.35, pi / 2, 0.75, 0.98, 0.0, "oil_painting")
    corner_crust(k, 21.6, 0.4, 1.4)
    corner_crust(k, 21.6, 3.8, 1.0)


def library(k):
    for x, y in ((0.85, 3.2), (0.95, 5.6), (2.2, 5.2), (2.35, 1.6)):
        p.book_pile(k, x, y, 0, 2, 0.19) if y > 5.4 else p.book_pile(k, x, y, 0, 1, 0.2)
    sheets_on_floor(k, 1.0, 1.0, 6.5, 6.8, 9)
    sconce(k, 4.6 + 1.05, 8, 2.25, -pi / 2)
    sconce(k, 4.6 - 1.05, 8, 2.25, -pi / 2)


def treatment(k):
    corner_crust(k, 9.7, 6.7, 2.4, 0.09)
    corner_crust(k, 9.75, 4.35, 2.0, 0.09)
    gone = 5.0 if p.LATER else 0.0          # opened: the same crust far below the floor, so that every random number stays the same
    for y in (4.5, 6.5):                                                                      # the bathhouse door is grown shut
        for _ in range(330):
            z = min(abs(k.rng.normal(0, 1.05)), 2.65)
            p.crust_lump(k, 9.99 + k.rng.normal(0, 0.02), y + k.rng.normal(0, 0.11 + 0.10 * np.exp(-z * 2)), z - gone,
                         k.rng.uniform(0.025, 0.085) * (1.35 - 0.3 * z), 1.0)
    for _ in range(330):
        y, z = k.rng.uniform(4.5, 6.5), 2.52 - abs(k.rng.normal(0, 0.20))
        p.crust_lump(k, 10.02 + (2.5 - z) * 0.16, y, z - gone, k.rng.uniform(0.02, 0.075), 1.2)
    for _ in range(90):                                                                       # thin skin over the leaves
        y, z = k.rng.uniform(4.65, 6.35), k.rng.uniform(0.0, 2.35)
        if min(y - 4.6, 6.4 - y, abs(y - 5.5) + 0.1, z + 0.15) < k.rng.uniform(0, 0.22):
            p.crust_lump(k, 10.12, y, z - gone, k.rng.uniform(0.02, 0.06), 1.1)
    for _ in range(22):
        p.crust_drip(k, 9.97, k.rng.uniform(4.6, 6.4), 2.5 - gone, k.rng.uniform(0.15, 0.65), k.rng.uniform(0.02, 0.045))
    for x in (1.65, 3.75, 5.85):
        k.lathe("brass", [(0, 0), (0.055, 0), (0.055, 0.004), (0, 0.005)], x, 6.2, 0, 18)      # floor drains
    k.tube("rubber", [(4.9, 0.4, 0.5), (4.9, 0.75, 0.02), (4.3, 1.0, 0.018), (3.6, 0.85, 0.018), (3.4, 1.2, 0.018),
                      (4.0, 1.4, 0.018)], 0.016, 8, 8)
    with k.at(6.95, 7.7, 0, 0.5):                                                             # towel dropped by the tubs
        k.field("sheet_white", -0.3, -0.2, 0.3, 0.2, lambda x, y: 0.03 * (1 + np.sin(x * 19 + y * 8) * np.cos(y * 17)) + 0.004,
                0.02)


def boiler(k):
    crumbs(k, 0.2, 1.4, 3.0, 4.0, 120, ("coal",), 0.022)
    crumbs(k, 3.0, 5.4, 9.3, 6.4, 90, ("coal", "coal", "rubble"), 0.02)
    with k.at(2.55, 2.3, 0.0, 1.9):                                                           # shovel against the boiler
        k.tube("board", [(0.0, 0.0, 0.25), (0.0, -0.33, 1.25)], 0.016, 8)
        k.sheet("iron", [[(x, 0.03 - 0.02 * z / 0.3 + 0.25 * x * x, z) for z in (0.0, 0.15, 0.32)] for x in np.linspace(-0.12, 0.12,
                                                            7)])
    for y in (5.9, 6.6):
        k.tube("rust", [(0.12, y, 0.0), (0.12, y, 3.6)], 0.05, 12)
        p.flange(k, "rust", (0.12, y, 1.3), 2, 0.05)
    cable(k, [(1.4, 6.0, 3.6), (1.4, 6.0, 3.05)], 0.01)
    bulb(k, 1.4, 6.0, 3.02)
    cable(k, [(1.9, 2.6, 3.6), (1.9, 2.6, 3.15)], 0.01)
    bulb(k, 1.9, 2.6, 3.12)
    corner_crust(k, 0.5, 5.5, 1.2, 0.06)


def bulb(k, x, y, z):
    """Bare bulb in a wire cage, hanging."""
    k.lathe("black_iron", [(0.03, 0), (0.035, 0.05), (0.012, 0.09), (0, 0.09)], x, y, z - 0.05, 14)
    k.lathe("bulb", [(0, -0.11), (0.026, -0.085), (0.03, -0.055), (0.016, 0)], x, y, z - 0.05, 14)
    for a in np.arange(6) * pi / 3:
        k.tube("steel", [(x + cos(a) * r, y + sin(a) * r, z - 0.05 + h) for r,
                         h in ((0.035, 0), (0.06, -0.06), (0.045, -0.13), (0.0, -0.15))], 0.002, 4, 4)


def baths(k):
    for x, y, a in ((0.4, 0.4, 1.6), (14.6, 0.5, 1.8), (0.4, 11.7, 1.4), (11.6, 11.6, 1.5), (14.6, 9.9, 1.2)):
        corner_crust(k, x, y, a, 0.10)
    for x0, y0, x1, y1 in ((3.6, 8.7, 5.6, 9.1), (10.4, 2.9, 11.5, 3.3), (3.5, 3.2, 3.8, 5.2), (11.2, 6.8, 11.5, 9.0)):
        p.crust_patch(k, x0, y0, x1, y1, 0.44, 1.3, 0.055)
    for x, y in ((2.4, 10.7), (12.2, 2.2)):
        with k.at(x, y, 0, x):
            k.field("sheet_white", -0.35, -0.25, 0.35, 0.25, lambda a,
                    b: 0.03 * (1 + np.sin(a * 17 + b * 8) * np.cos(b * 15)) + 0.004, 0.02)
    for x in (2.6, 12.4):
        k.tube("bronze", [(x, 0.03, 0.0), (x, 0.03, 3.6)], 0.03, 10)


def spring(k):
    for x, y, a, s in ((0.6, 0.5, 2.0, 0.12), (10.3, 8.9, 3.0, 0.14), (0.7, 8.8, 2.0, 0.13), (10.4, 0.6, 2.2, 0.14),
                       (8.9, 8.8, 2.0, 0.12), (2.6, 9.0, 2.0, 0.12)):
        corner_crust(k, x, y, a, s)
    for _ in range(170):                                                                      # spill round the basin
        a, r = k.rng.uniform(0, 2 * pi), 1 + abs(k.rng.normal(0, 0.16))
        s = k.rng.uniform(0.015, 0.075) * (1.5 - 0.5 * r)
        k.ball("crust", (5.5 + 1.92 * r * np.sign(cos(a)) * abs(cos(a)) ** 0.42,
                         5.9 + 1.52 * r * np.sign(sin(a)) * abs(sin(a)) ** 0.42, 0), (s, s, s * 0.6), 0.8, 3.4, 9)
    for a in np.linspace(0, 2 * pi, 40, endpoint=False):                                      # what held Christoph's boots
        r = k.rng.uniform(0.15, 0.75) if p.LATER else k.rng.uniform(0.27, 0.42)               # later: broken and scattered
        s = k.rng.uniform(0.03, 0.055)
        k.ball("crust", (9.0 + r * cos(a), 5.4 + r * sin(a), 0), (s * 1.3, s * 1.3, s * 0.8), 0.8, 3.4, 9)
    for _ in range(70):
        p.crust_drip(k, k.rng.uniform(0.5, 10.5), k.rng.uniform(0.6, 9.2), 4.7, k.rng.uniform(0.3, 1.1), k.rng.uniform(0.03, 0.08),
                     "rock")


def station(k):
    crumbs(k, 0.2, 0.2, 13.8, 8.0, 60, ("rubble", "board"), 0.02)
    k.field("snow", 0, 6.6, 14, 8.42, lambda x, y: 0.09 * np.clip((y - 7.3 - 0.9 * fbm(np.stack([x.ravel() * 1.3, y.ravel(),
                                                            0 * x.ravel()], 1), 4, 5).reshape(x.shape)) / 0.8, 0, 1)
            * np.clip((np.abs(x - 7.0) - 0.7) / 0.8, 0, 1) - 0.006, 0.035)
    for x, yaw, ys in ((0, 0, (0.15, 2.7, 6.3, 8.2)), (14, pi, (0.15, 2.9, 5.5, 8.2))):        # timber posts and struts
        for y in ys:
            with k.at(x, y, 0, yaw - pi / 2):
                k.box("oak", (-0.09, 0, 0), (0.09, 0.14, 4.6), 0.012)
                with k.at(0, 0.14, 3.75, lean=-0.8):
                    k.box("oak", (-0.06, -0.06, 0), (0.06, 0.06, 1.1), 0.01)
    for x in (2.6, 6.2, 9.4, 13.8):
        k.box("oak", (x - 0.09, 0, 0), (x + 0.09, 0.14, 4.6), 0.012)
    for x, z, name, wide, tall in ((3.6, 1.55, "picture:notice", 0.42, 0.56), (7.2, 1.5, "oil:landscape", 1.3, 0.7),
                                   (8.6, 1.6, "picture:notice", 0.4, 0.5)):
        k.box("oak", (x - wide / 2 - 0.03, 0, z - 0.03), (x + wide / 2 + 0.03, 0.025, z + tall + 0.03), 0.006)
        k.card(name, x + wide / 2, z, x - wide / 2, z + tall, 0.027)
    with k.at(14, 4.3, 0, pi / 2):                                                            # fuse boxes and conduits
        k.box("paint_grey", (-0.5, 0.02, 1.5), (0.15, 0.24, 2.3), 0.012)
        k.box("paint_yellow", (-0.35, 0.241, 1.85), (0.0, 0.243, 2.05), 0.001)
        for x in (-0.4, -0.2, 0.0):
            k.tube("steel", [(x, 0.10, 2.3), (x, 0.10, 4.7)], 0.02, 8)
    k.tube("rubber", [(0.2, 5.0, 4.6), (3.0, 5.6, 4.35), (5.8, 6.0, 4.62), (8.4, 4.6, 4.3), (11.0, 3.4, 4.62)], 0.012, 6, 8)
    # outside: the drop, the far slope, the first pylon and the ropes
    k.sheet("view:night", [[(x, 34, z) for z in (-14, 20)] for x in (46, -32)], image=True)
    k.field("snow", -20, 12, 34, 33, lambda x, y: -9 + 0.25 * (y - 12) + 2.2 * fbm(np.stack([x.ravel() * 0.2, y.ravel() * 0.2,
                                                            0 * x.ravel()], 1), 4, 8).reshape(x.shape), 0.8)
    k.field("snow", -0.4, 10.6, 14.4, 11.4, lambda x, y: 5.06 + 0.12 * np.sin(x * 0.9) ** 2 + 0.05 * np.cos(y * 5), 0.1)
    for x in (0.12, 13.88):
        k.box("paint_green", (x - 0.12, 10.2, -1.5), (x + 0.12, 10.45, 5.0), 0.01)
    k.box("paint_green", (0, 10.2, 4.55), (14, 10.45, 4.85), 0.01)
    for s in (-1, 1):
        k.tube("black_iron", [(7.0 + s * 0.95, 9.5, 3.95), (7.0 + s * 0.95, 33, 11.5)], 0.03, 6)
        k.box("rust", (7.0 + s * 1.2 - 0.12, 23.9, -7), (7.0 + s * 1.2 + 0.12, 24.1, 8.4), 0.01)
    k.box("rust", (5.2, 23.9, 8.2), (8.8, 24.1, 8.5), 0.01)
    for _ in range(26):                                                                       # icicles under the eaves
        x = k.rng.uniform(0.3, 13.7)
        k.lathe("glass", [(0, -k.rng.uniform(0.15, 0.6)), (0.02, 0), (0, 0.01)], x, 10.47, 4.56, 7)
    cable(k, [(0.4, 5.4, 0.9), (0.08, 6.2, 0.3), (0.06, 7.4, 0.05), (2.0, 8.1, 0.03), (4.4, 8.15, 0.03), (4.7, 8.3, 0.4)], 0.022)
    k.tube("steel", [(0.06, 0, 2.9), (0.06, 8.4, 2.9)], 0.025, 8)
    k.tube("steel", [(13.94, 0, 3.1), (13.94, 8.4, 3.1)], 0.04, 8)


def dress(k, name):
    (globals().get(name) or getattr(act2, name))(k)


def extra_light(room):
    """Light that only the backgrounds need: it fills places no character can stand in."""
    for x in room["water"]:
        x0, y0, x1, y1 = x["box"]
        if room["name"] == "Bathhouse":
            for a in (x0 + 1.4, x1 - 1.4):
                bl.point((a, (y0 + y1) / 2, -0.7), (0.25, 0.95, 0.75), 22, 0.4)
        elif room["name"] == "Spring Chamber":
            bl.point(((x0 + x1) / 2, (y0 + y1) / 2, -1.9), (0.1, 1.0, 0.7), 22, 0.3)
            bl.area(((x0 + x1) / 2, (y0 + y1) / 2, 0.6), ((x0 + x1) / 2, (y0 + y1) / 2 + 0.01, 3), (0.2, 1.0, 0.75), 40, 2.4, 1.6)
    if room["name"] == "Cable-car station":
        bl.area((7, 20, 16), (7, 14, 0), (0.42, 0.60, 1.0), 2600, 26, 12)
        bl.area((7, 13, 7), (7, 5, 0), (0.42, 0.60, 1.0), 150, 12, 3)
    act2.extra_light(room)


import sets_act2_dressing as act2  # noqa: E402  down here because it uses the helpers above
