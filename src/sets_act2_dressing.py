"""What sixty winters and one ball have left in the eleven rooms of part two. Nothing here blocks the way: whatever lies where
people walk is flat. Also the light and the mist that only the pictures need."""
from math import cos, pi, sin

import numpy as np

import bl
import props_act2_parts as q
import props_parts as p
from meshlib import fbm, rect
from props_act2_ball import PARTY, _gilt_chair
from sets_dressing import cable, corner_crust, crumbs, picture_at, sconce, shards

# Denser haze over a spot: x, y, how far it spreads, how high it rises, how much
MIST = {"Chapel": [(2.05, 3.2, 1.0, 1.7, 0.55)], "Laundry": [(1.3, 7.9, 0.9, 3.4, 0.40), (3.1, 7.9, 0.9, 3.4, 0.40)],
        "Wine cellar": [(9.5, 1.6, 1.4, 0.8, 0.12)],
        "Ballroom": [(3.2, 8.6, 2.6, 0.45, 0.30), (10.6, 8.0, 2.4, 0.45, 0.26), (10.8, 3.2, 2.8, 0.35, 0.22), (2.8, 3.4, 2.4, 0.35, 0.18),
                     (7.0, 10.0, 2.2, 0.8, 0.16)]}

# The night in the pictures: how much of each of world.py's lamps is left (in its order) and of its even fill. 0 puts a lamp out.
MOOD = {"Ballroom": ((0.12, 0.24, 0.24, 0.12, 0.25, 0.6), 0.45), "Card room": ((0, 0, 0.8, 0.7, 0.3), 0.6),
        "Upper corridor": ((0.8, 0.55, 0.8, 0.3, 0.8, 0.6), 0.6), "Surgery": ((0.45,) * 8, 0.5), "Laundry": ((0.38, 0.45, 1.5, 1.5, 0.9, 0.7), 0.55),
        "Chapel": ((1.0, 1.0, 0.75, 0.6, 0.6), 0.75), "Room 14": ((0.85,) * 8, 0.75), "Bell tower": ((0.85,) * 8, 0.85)}
# The same for live figures, written into world.json by export.py. It differs where extra_light() brightens a picture: they get their share of it here
LIVE = MOOD | {"Ballroom": ((0.4, 0.35, 0.35, 0.2, 0.8, 0.8), 1.0), "Card room": ((0.22, 0.22, 0.8, 0.7, 0.7), 1.1), "Laundry": ((0.55, 0.65, 1.5, 1.5, 0.9, 0.8), 0.8)}


def loose(k, x0, y0, x1, y1, count, z=0.012):
    """Sheets of paper that lie on a rug or a runner."""
    for _ in range(count):
        p.papers(k, k.rng.uniform(x0, x1), k.rng.uniform(y0, y1), z, 2, 0.12, 0.17, k.rng.choice(["picture:letter", "picture:notice"]))


def confetti(k, x0, y0, x1, y1, count, size=0.011, z=0.003):
    for mat in PARTY:
        n = count // len(PARTY)
        c = np.stack([k.rng.uniform(x0, x1, n), k.rng.uniform(y0, y1, n), z + 0.004 * k.rng.random(n)], 1)
        a, r = k.rng.uniform(0, 6.3, (n, 1)) + np.arange(6) * pi / 3, size * k.rng.uniform(0.6, 1.1, (n, 1))
        verts = c[:, None] + np.stack([r * np.cos(a), r * np.sin(a), 0.002 * np.sin(a + c[:, :1] * 9)], -1)
        k.add(mat, verts, [np.arange(6)[None]])


def curls(k, x0, y0, x1, y1, count, z=0.0):
    """Paper streamers that lie on the floor."""
    for _ in range(count):
        with k.at(k.rng.uniform(x0, x1), k.rng.uniform(y0, y1), z, k.rng.uniform(0, 6)):
            t = np.linspace(0, k.rng.uniform(9, 26), 150)
            r = k.rng.uniform(0.07, 0.15) * (1 - 0.6 * t / t[-1])
            line = np.stack([r * np.cos(t) + k.rng.uniform(0.0, 0.055) * t, r * np.sin(t) + 0.05 * np.sin(t * 0.3), 0.004 + 0.007 * np.sin(t * 2.3) ** 2], 1)
            q.ribbon(k, k.rng.choice(PARTY[:4]), line, 0.032, 0.05, 0.0)


def crust_foot(k, x0, y0, x1, y1, count, high=0.5, size=0.06):
    """Crust that has climbed a stretch of wall from the floor, in tongues."""
    long, seed = np.hypot(x1 - x0, y1 - y0), int(k.rng.integers(99))
    ts = k.rng.random(int(count * 1.7))
    tongue = np.clip(fbm(np.stack([ts * long * 2.2, 0 * ts, 0 * ts], 1), 4, seed) * 2.6 - 0.75, 0.07, 1.0)
    for t, reach in zip(ts, tongue):
        up = k.rng.random() ** 1.5
        p.crust_lump(k, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, high * reach * up, size * k.rng.uniform(0.45, 1.15) * (1.2 - 0.65 * up), 1.0)


def snow_heap(k, x0, y0, x1, y1, high, seed):
    """A drift thin enough to walk over."""
    def height(x, y):
        u, v = (x - x0) / (x1 - x0) * 2 - 1, (y - y0) / (y1 - y0) * 2 - 1
        n = fbm(np.stack([x.ravel() * 1.7, y.ravel() * 1.7, 0 * x.ravel()], 1), 5, seed).reshape(x.shape)
        return high * 1.7 * np.clip(1.05 - np.hypot(u, v) - 0.9 * (n - 0.35), -0.15, 0.6) - 0.004
    k.field("snow", x0, y0, x1, y1, height, 0.04)
    for _ in range(int(130 * (x1 - x0) * (y1 - y0))):                                             # flakes beyond its edge
        x, y = k.rng.uniform(x0 - 0.15, x1 + 0.15), k.rng.uniform(y0 - 0.15, y1 + 0.15)
        z = float(height(np.array([x]), np.array([y]))[0])
        if -0.055 * high / 0.04 < z < 0.004:
            r = k.rng.uniform(0.004, 0.02)
            k.ball("snow", (x, y, 0.0), (r, r, r * 0.6), 0.5, 3, 5)


def ceiling_lamp(k, x, y, h):
    """Small globe under a ceiling, round the light that world.py hangs there."""
    k.lathe("brass", [(0.075, h - 0.03), (0.06, h - 0.008), (0.03, h)], x, y, 0, 24)
    k.lathe("globe", [(0, h - 0.30), (0.09, h - 0.27), (0.125, h - 0.19), (0.10, h - 0.09), (0.06, h - 0.04)], x, y, 0, 28)


def corridor(k):
    snow_heap(k, 19.4, 0.55, 21.5, 2.95, 0.04, 3)
    snow_heap(k, 19.9, 1.0, 21.1, 2.3, 0.065, 21)                                               # it has drifted higher in the middle
    for x in (19.95, 20.4, 20.85):                                                              # what is left of the skylight
        k.box("black_iron", (x - 0.022, 1.15, 3.82), (x + 0.022, 2.45, 3.86), 0.004)
    k.box("black_iron", (19.5, 1.77, 3.82), (20.85, 1.81, 3.86), 0.004)
    shards(k, 19.5, 0.8, 21.4, 2.8, 34, 0.07)
    for x, y in k.rng.normal((20.45, 1.7), (0.42, 0.45), (260, 2)):                             # clods, so that it reads as snow
        r = k.rng.uniform(0.012, 0.05)
        k.ball("snow", (x, y, 0.025), (r, r * k.rng.uniform(0.6, 1), r * 0.7), 0.6, 4, 7)
    for a, b in (((19.75, 1.05, 0.075), (21.15, 2.15, 0.06)), ((19.9, 2.5, 0.05), (20.75, 1.35, 0.085)), ((20.5, 0.75, 0.04), (21.3, 1.3, 0.06))):
        k.tube("black_iron", [a, b], 0.02, 6)                                                   # bars that came down with the glass
    crumbs(k, 19.7, 0.9, 21.2, 2.6, 45, ("board", "rubble"), 0.035)
    crumbs(k, 0.3, 0.2, 23.8, 3.4, 170)
    crumbs(k, 7.6, 0.9, 9.4, 2.7, 60, ("rubble",), 0.028)                                       # plaster under the swinging lamp
    loose(k, 10.6, 1.2, 16.2, 2.4, 4)
    curls(k, 15.6, 1.2, 18.8, 2.4, 4, 0.010)
    curls(k, 15.8, 2.7, 18.6, 3.2, 3)
    confetti(k, 15.6, 1.05, 19.4, 2.55, 200, 0.018, 0.009)
    confetti(k, 15.6, 2.65, 19.6, 3.5, 200, 0.018)
    for x, y, a in ((23.7, 0.35, 1.5), (23.75, 3.3, 1.7), (0.3, 0.35, 0.9), (11.9, 3.35, 0.7)):
        corner_crust(k, x, y, a, 0.075)
    crust_foot(k, 22.4, 3.6, 24.0, 3.6, 120, 0.9)
    crust_foot(k, 24.0, 2.6, 24.0, 3.6, 70, 1.1)
    for i, x in enumerate((22.6, 22.9, 23.3, 23.7)):
        p.crust_drip(k, x, 3.52, 3.55, 0.35 + 0.1 * i, 0.03)
    q.mask(k, "moth", 16.35, 0.55, 0.045, 0.6, 1.35)
    ceiling_lamp(k, 1.6, 2.9, 3.6 - 0.5)
    k.tube("brass", [(1.6, 2.9, 3.0), (1.6, 2.9, 3.6)], 0.008, 8)


def painting(k, x, y, z, size):
    """The cover of their song, framed in dark wood on the north wall, as if it had always hung there."""
    half, edge = size / 2, 0.045
    with k.at(x, y, z, pi):
        k.box("walnut", (-half + 0.01, 0, -half + 0.01), (half - 0.01, 0.018, half - 0.01), 0.0)
        k.rim("walnut", rect(-half, -half, half, half), [(0, 0), (0, 0.040), (edge * 0.45, 0.052), (edge, 0.034), (edge, 0.018)])
        k.card("hung_painting", half - edge, -half + edge, -half + edge, half - edge, 0.024)


def room22(k):
    painting(k, 1.30, 5.8, 1.83, 1.0)
    ceiling_lamp(k, 3.2, 2.9, 3.1)
    for i in (0, 1):                                                                              # boots dry by the stove
        q.shoe(k, "leather_tan", 0.98 + 0.13 * i, 0.32, 0.0, -0.3 + 0.12 * i, "boot", 1.12)
    k.lathe("wicker", [(0, 0), (0.15, 0), (0.19, 0.22), (0.195, 0.25), (0.185, 0.25), (0.14, 0.02), (0, 0.02)], 0.28, 1.17, 0, 24)      # kindling
    for _ in range(9):
        a = k.rng.uniform(0, 6)
        k.tube("board", [(0.28 + 0.06 * cos(a), 1.17 + 0.06 * sin(a), 0.05), (0.28 + 0.14 * cos(a), 1.17 + 0.14 * sin(a), 0.36)], 0.016, 6)
    with k.at(5.5, 0.0, 0.88):                                                                    # on the window sill: a paper star and fir
        star = [((0.10 if i % 2 == 0 else 0.042) * sin(i * pi / 5), 0.13 + (0.10 if i % 2 == 0 else 0.042) * cos(i * pi / 5)) for i in range(10)][::-1]
        k.slab("shade_linen", star, -0.02, 0.0)
    for s in (-1, 1):                                                                             # his slippers and his own, side by side
        for i in (0, 1):
            with k.at(2.42 + 0.115 * i, 2.5 + s * 0.42, 0, -pi / 2):
                mat = "wool_mustard" if s < 0 else "wool_teal"
                k.cushion(mat, (-0.05, -0.14, 0), (0.05, 0.14, 0.03), 3)
                k.cushion(mat, (-0.052, 0.0, 0.01), (0.052, 0.135, 0.07), 2.6)


def room14(k):
    ceiling_lamp(k, 2.8, 4.6, 3.1)
    crumbs(k, 0.2, 0.2, 5.6, 5.2, 60)
    q.rime(k, 0.4, 0.0, 2.6, 1.35, 0.010, 6)
    q.rime(k, 2.4, 0.5, 5.7, 1.7, 0.006, 4)
    crust_foot(k, 5.8, 0.1, 5.8, 1.6, 130, 1.0)
    crust_foot(k, 4.7, 0.0, 5.8, 0.0, 90, 0.8)
    corner_crust(k, 5.5, 0.3, 2.0, 0.09)
    corner_crust(k, 5.4, 5.05, 1.0, 0.06)
    for t in np.linspace(0, 1, 7):                                                                # rose leaves on the way to the door
        k.ball("velvet_rose", (3.0 + 0.5 * sin(t * 7), 2.6 + 2.2 * t, 0.012), (0.028, 0.022, 0.005), 0.4, 4, 7)
    for i in (0, 1):                                                                              # her walking shoes, she never came back for them
        q.shoe(k, "leather", 1.95 + 0.10 * i, 4.62, 0.0, 0.1 - 0.2 * i, "pump")
    picture_at(k, 5.8, 4.0, 1.6, pi, 0.7, 0.55, 0.05)


def cardroom(k):
    with k.at(6.4, 1.9, 2.78, pi / 2):                                                              # a lamp over the masks
        k.tube("brass", [(0, 0.0, 0.0), (0, 0.16, 0.14), (0, 0.34, 0.13)], 0.010, 8, 6)
        k.lathe("brass", [(0.05, 0), (0.04, 0.012), (0, 0.014)], 0, 0.0, 0.0, 14)
        k.tube("brass", [(-0.34, 0.36, 0.13), (0.34, 0.36, 0.13)], 0.034, 14)
        k.tube("bulb", [(-0.30, 0.362, 0.110), (0.30, 0.362, 0.110)], 0.020, 10)
    k.box("walnut", (0, 5.54, 1.465), (0.27, 5.86, 1.497), 0.008)                                  # the shelf under the lamp beside the book
    for y in (5.58, 5.82):
        k.tube("walnut", [(0.01, y, 1.30), (0.06, y, 1.42), (0.22, y, 1.465)], 0.014, 7, 5)
    crumbs(k, 0.6, 0.3, 6.2, 6.0, 50)
    for x, y, a in ((1.0, 2.9, 0.3), (4.9, 3.2, 1.0), (4.7, 4.6, 2.2)):
        p.papers(k, x, y, 0.014, 2, 0.16, 0.13)
    with k.at(5.05, 2.55, 0.03, 0.8, pi / 2 - 0.06):                                              # a glass that rolled off the table
        q.goblet(k, 0, 0, -0.08, 0.16, 0.034)
    with k.at(5.0, 2.4, 0.0035):
        k.plate("wine", [(0.16 * cos(a) * (1 + 0.25 * sin(3 * a)), 0.10 * sin(a) * (1 + 0.2 * cos(4 * a))) for a in np.linspace(0, 2 * pi, 40)[:-1]], -0.001, 0.0005)
    corner_crust(k, 6.1, 0.35, 1.7, 0.08)
    crust_foot(k, 6.4, 0.0, 6.4, 0.8, 90, 1.0)
    crust_foot(k, 5.6, 0.0, 6.4, 0.0, 70, 0.7)
    corner_crust(k, 0.3, 0.4, 1.0, 0.06)
    picture_at(k, 0, 4.4, 1.65, 0, 0.8, 0.6, -0.04)
    picture_at(k, 4.95, 0, 1.6, pi / 2, 1.0, 0.7)
    q.rime(k, 4.5, 5.9, 5.4, 6.6, 0.010, 2)


def ballroom(k):
    confetti(k, 0.8, 0.4, 13.3, 10.2, 2600, 0.022)
    confetti(k, 4.5, 3.2, 9.5, 8.0, 1100, 0.022)
    curls(k, 1.2, 1.0, 12.8, 9.6, 58)
    shards(k, 5.9, 4.4, 8.2, 6.6, 60, 0.045)                                                       # under the broken side of the chandelier
    for _ in range(90):
        a, r = k.rng.uniform(0, 2 * pi), abs(k.rng.normal(0, 0.75))
        k.ball("glass", (7.35 + r * cos(a), 5.1 + r * sin(a), 0.012), 0.0115, n=5)
    for x, y, yaw, roll in ((5.0, 0.30, 1.4, 1.5), (12.5, 0.34, -1.7, 1.45), (0.34, 6.1, 0.2, -1.5), (3.4, 9.12, 1.7, 1.5),
                            (10.55, 9.14, -1.3, -1.45), (0.36, 0.34, 2.3, 1.5), (13.6, 0.62, 0.3, 1.5), (13.55, 8.15, 2.9, -1.5)):
        with k.at(x, y, 0.2, yaw, roll=roll):
            _gilt_chair(k, 0, 0, 0, 0.92)
    for kind, x, y, yaw in (("moth", 6.3, 9.6, 0.4), ("trout", 7.8, 9.3, -0.7), ("marmot", 5.2, 7.7, 2.4), ("heron", 9.6, 6.9, 0.9),
                            ("badger", 11.9, 5.3, -2.0), ("stag", 12.6, 3.0, 1.7), ("frog", 3.1, 2.3, -0.4), ("ibex", 1.7, 6.4, 2.8),
                            ("moth", 8.2, 1.7, -2.6), ("trout", 12.9, 7.0, 0.1)):
        q.mask(k, kind, x, y, 0.045, yaw, 1.4)
    q.rime(k, 12.2, 1.2, 14.0, 4.1, 0.010, 1)
    q.rime(k, 12.3, 5.0, 14.0, 7.4, 0.010, 5)
    q.rime(k, 1.8, 0.0, 4.3, 1.5, 0.010, 8)
    q.rime(k, 1.2, 9.2, 5.6, 11.0, 0.010, 2)
    q.rime(k, 8.2, 9.5, 11.8, 11.0, 0.010, 7)
    q.rime(k, 10.9, 7.3, 13.9, 8.8, 0.008, 9)
    for x, y, a, s in ((0.4, 10.6, 2.6, 0.12), (13.6, 8.3, 1.5, 0.09), (0.35, 0.3, 1.4, 0.09), (13.65, 0.4, 1.8, 0.10), (5.95, 10.75, 1.2, 0.08),
                       (8.2, 10.7, 1.6, 0.09), (11.55, 10.8, 1.4, 0.09)):
        corner_crust(k, x, y, a, s)
    crust_foot(k, 0.0, 8.4, 0.0, 11.0, 260, 1.7, 0.08)
    crust_foot(k, 0.0, 11.0, 1.1, 11.0, 150, 1.9, 0.08)
    crust_foot(k, 14.0, 7.5, 14.0, 8.6, 110, 1.3, 0.07)
    for kind, x, y, yaw, lean in (("stag", 4.2, 6.7, 0.5, 1.3), ("heron", 8.7, 4.0, -1.0, 1.4), ("frog", 10.4, 5.6, 2.2, 1.35), ("ibex", 6.1, 2.2, 0.2, 1.3),
                                  ("badger", 2.6, 4.2, -0.6, 1.4)):
        q.mask(k, kind, x, y, 0.05, yaw, lean)                                                       # masks that fell while people ran
    for x, y, mat, a in ((3.4, 7.6, "enamel_red", 1.0), (11.3, 4.4, "case_teal", 2.0), (7.9, 7.7, "case_mustard", 0.2)):
        with k.at(x, y, 0.062, a, pi / 2):
            k.lathe(mat, [(0.062, -0.09), (0.0, 0.10)], n=20)
    with k.at(9.5, 8.2, 0, 0.6):                                                                       # a fan, open
        for i in range(13):
            a = 0.35 + i * 0.19
            k.plate("silk_white" if i % 2 else "ivory", [(0, 0), (0.21 * cos(a), 0.21 * sin(a)), (0.21 * cos(a + 0.19), 0.21 * sin(a + 0.19))], 0.003, 0.0045 + 0.0008 * (i % 2))
    for x, y, yaw in ((5.85, 0.06, pi / 2), (8.15, 0.06, pi / 2), (13.88, 0.06, pi / 2), (0.12, 0.06, pi / 2), (6.0, 10.94, -pi / 2), (8.0, 10.94, -pi / 2),
                      (0.12, 10.94, -pi / 2)):
        sconce(k, x, y, 2.25, yaw)


def direction(k):
    ceiling_lamp(k, 3.2, 4.4, 3.1)
    loose(k, 1.2, 3.0, 5.0, 4.9, 15, 0.014)
    crumbs(k, 0.3, 1.0, 6.2, 5.4, 50)
    crust_foot(k, 0.0, 1.2, 0.0, 2.9, 60, 0.45, 0.05)
    corner_crust(k, 6.1, 0.4, 1.8, 0.08)
    crust_foot(k, 6.4, 0.0, 6.4, 1.3, 100, 0.9)
    q.rime(k, 5.2, 3.2, 6.4, 4.7, 0.010, 4)
    k.lathe("copper", [(0, 0), (0.12, 0), (0.15, 0.30), (0.155, 0.31), (0.145, 0.30), (0.115, 0.01), (0, 0.01)], 1.75, 2.0, 0, 24)       # waste paper
    for _ in range(8):
        k.ball("paper", (1.75 + k.rng.uniform(-0.07, 0.07), 2.0 + k.rng.uniform(-0.07, 0.07), 0.26 + 0.05 * k.rng.random()), 0.05, 0.5, 5, 8)


def surgery(k):
    ceiling_lamp(k, 1.4, 5.0, 3.1)
    shards(k, 0.7, 0.8, 2.8, 2.2, 26, 0.045)
    crumbs(k, 0.4, 0.6, 6.2, 5.8, 60)
    crust_foot(k, 6.4, 0.6, 6.4, 1.3, 70, 0.9)
    crust_foot(k, 5.4, 0.0, 6.4, 0.0, 60, 0.6)
    corner_crust(k, 6.1, 0.85, 1.7, 0.08)
    corner_crust(k, 0.35, 3.3, 1.0, 0.06)
    k.lathe("brass", [(0, 0), (0.055, 0), (0.055, 0.004), (0, 0.005)], 3.6, 3.7, 0, 18)
    with k.at(2.3, 3.75, 0, 0.7):
        k.field("sheet_white", -0.32, -0.22, 0.32, 0.22, lambda x, y: 0.026 * (1 + np.sin(x * 19 + y * 8) * np.cos(y * 17)) + 0.004, 0.02)
    p.papers(k, 4.6, 5.0, 0.004, 3, 0.25, 0.2)


def chapel(k):
    crumbs(k, 0.3, 0.3, 7.4, 6.2, 90)
    q.rime(k, 1.2, 0.3, 3.4, 2.2, 0.010, 3)
    q.rime(k, 4.0, 0.1, 7.4, 1.1, 0.010, 5)
    for x, y, a, s in ((0.35, 6.05, 1.8, 0.10), (7.3, 0.4, 1.6, 0.09), (0.3, 4.5, 1.2, 0.08), (2.4, 6.15, 0.8, 0.07)):
        corner_crust(k, x, y, a, s)
    crust_foot(k, 0.0, 4.2, 0.0, 6.4, 170, 1.5, 0.075)
    crust_foot(k, 0.0, 6.4, 0.8, 6.4, 70, 1.3, 0.07)
    with k.at(7.6, 1.9, 1.5, pi / 2):                                                                    # numbers of the hymns
        k.box("walnut", (-0.20, 0, 0), (0.20, 0.03, 0.62), 0.008)
        for i, number in enumerate(("41", "62", "7")):
            bl.text(k, "white_letter", number, 0.11, 0, 0.031, 0.44 - 0.19 * i, "serif", 0.002)


def tower(k):
    for x0, y0, x1, y1, high, seed in ((2.0, 5.5, 5.0, 6.75, 0.045, 2), (5.5, 2.9, 6.75, 5.4, 0.045, 5), (-0.15, 4.7, 0.95, 6.5, 0.035, 8), (3.4, 5.3, 6.7, 6.8, 0.05, 11)):
        snow_heap(k, x0, y0, x1, y1, high, seed)
    crumbs(k, 0.4, 0.4, 6.2, 6.2, 50, ("board", "rubble"), 0.018)
    crust_foot(k, 0.0, 0.2, 0.0, 1.4, 60, 0.6)
    k.box("board", (2.62, 0.18, 0.0), (3.55, 0.52, 0.035), 0.006)                                        # a mat for whoever comes up
    k.field("wool_grey", 1.25, 0.12, 2.35, 0.75, lambda x, y: 0.010 + 0.003 * np.sin(x * 19) * np.sin(y * 23), 0.03)
    with k.at(4.2, 0.0, 1.2, 0.0):                                                                       # names under nails: one for each pair
        k.box("board", (-0.55, 0, 0), (0.55, 0.02, 0.85), 0.004)
        for i in range(41):
            with k.at(0.46 - 0.115 * (i % 9), 0.021, 0.70 - 0.155 * (i // 9), roll=k.rng.uniform(-0.12, 0.12)):
                k.box("paper", (-0.040, 0, -0.05), (0.040, 0.0015, 0.05), 0.0)
                k.box("ink", (-0.028, 0.0015, 0.0), (0.028, 0.002, 0.006), 0.0)
                k.box("ink", (-0.028, 0.0015, -0.018), (0.012, 0.002, -0.012), 0.0)


def laundry(k):
    for x, y in ((9.3, 1.3), (6.9, 5.9), (1.2, 5.6)):
        with k.at(x, y, 0, x):
            k.field("sheet_white", -0.42, -0.30, 0.42, 0.30, lambda a, b: 0.028 * (1 + np.sin(a * 15 + b * 8) * np.cos(b * 13)) + 0.004, 0.02)
    corner_crust(k, 11.2, 8.3, 2.0, 0.09)
    corner_crust(k, 0.3, 0.4, 1.2, 0.07)
    crust_foot(k, 7.5, 8.6, 9.4, 8.6, 130, 0.9)
    crust_foot(k, 11.5, 7.3, 11.5, 8.6, 110, 1.2)
    crust_foot(k, 0.0, 2.6, 0.0, 5.0, 90, 0.5)
    for x, y in ((5.7, 3.8), (5.7, 6.6), (9.9, 5.6)):
        k.lathe("brass", [(0, 0), (0.07, 0), (0.07, 0.004), (0, 0.005)], x, y, 0, 18)
    crumbs(k, 0.4, 0.3, 11.2, 7.0, 50)
    with k.at(10.25, 0.0, 0, 0.0):                                                                        # brooms and a wooden paddle in the corner
        for x, a in ((0.0, 0.10), (0.18, 0.13), (0.34, 0.08)):
            k.tube("pine", [(x, 0.36, 0.1), (x + 0.03, 0.04, 1.55)], 0.014, 8)
            k.box("board", (x - 0.12, 0.33, 0.0), (x + 0.12, 0.40, 0.12), 0.01)


def winecellar(k):
    crumbs(k, 0.4, 0.4, 7.6, 8.2, 120, ("rubble",), 0.02)
    crumbs(k, 6.6, 2.6, 9.0, 4.8, 90, ("rubble", "rubble"), 0.03)
    shards(k, 2.7, 1.0, 4.4, 2.6, 22, 0.05)
    p.crust_patch(k, 7.2, 0.3, 8.1, 3.2, 0.0, 1.0, 0.05)
    p.crust_patch(k, 8.0, 3.1, 10.9, 3.9, 0.0, 1.1, 0.05)
    crust_foot(k, 11.0, 0.0, 11.0, 4.4, 240, 1.3, 0.08)
    crust_foot(k, 7.0, 0.0, 11.0, 0.0, 190, 1.0, 0.08)
    for _ in range(46):
        x, y = k.rng.uniform(7.6, 10.9), k.rng.uniform(0.1, 3.6)
        p.crust_drip(k, x, y, 3.42, k.rng.uniform(0.12, 0.62), k.rng.uniform(0.015, 0.04), k.rng.choice(["crust", "crust", "cellar_stone"]))
    corner_crust(k, 0.3, 0.35, 1.2, 0.07)
    corner_crust(k, 10.7, 8.2, 1.8, 0.09)
    for i, (x, y) in enumerate(((9.1, 7.6), (9.6, 7.9), (9.3, 8.1))):                                       # empty crates
        with k.at(x, y, 0.30 * (i == 2), 0.3 * i):
            for z in (0.02, 0.11, 0.20):
                for s in (-1, 1):
                    k.box("pine", (-0.26, s * 0.18 - 0.007, z), (0.26, s * 0.18 + 0.007, z + 0.07), 0.003)
                    k.box("pine", (s * 0.26 - 0.007, -0.18, z), (s * 0.26 + 0.007, 0.18, z + 0.07), 0.003)
            k.box("pine", (-0.26, -0.18, 0.0), (0.26, 0.18, 0.015), 0.003)
    k.tube("black_iron", [(5.6, 5.6, 3.4), (5.6, 5.6, 2.98)], 0.007, 6)                                        # a lantern over the aisle
    k.lathe("black_iron", [(0.0, 0.30), (0.03, 0.27), (0.11, 0.21), (0.10, 0.20)][::-1], 5.6, 5.6, 2.68, 6)
    k.lathe("shade_linen", [(0.085, 0.0), (0.095, 0.20)], 5.6, 5.6, 2.68, 6)
    k.lathe("black_iron", [(0, -0.02), (0.10, -0.015), (0.09, 0.0)], 5.6, 5.6, 2.68, 6)
    for a in np.arange(6) * pi / 3:
        k.tube("black_iron", [(5.6 + 0.087 * cos(a), 5.6 + 0.087 * sin(a), 2.68), (5.6 + 0.098 * cos(a), 5.6 + 0.098 * sin(a), 2.89)], 0.006, 5)


LONG_TABLE_LIGHTS = 2.9, 4.4, 5.9                        # y of the three candlesticks on the supper table


def lift_light(x, y, yaw):
    """The lamp in the cabin behind a lift gate."""
    bl.point((x - cos(yaw) * 0.95, y - sin(yaw) * 0.95, 2.05), (1.0, 0.74, 0.44), 20, 0.05)


def extra_light(room):
    name = room["name"]
    for x in room["doors"]:
        if x["style"] == "lift":
            lift_light(*x["pos"], x["yaw"])
    if name == "Upper corridor":
        bl.area((20.4, 1.8, 4.6), (20.4, 1.8, 0), (0.42, 0.60, 1.0), 22, 1.7, 1.2)
        bl.spot((20.9, 1.2, 6.4), (20.3, 1.9, 0), (0.42, 0.60, 1.0), 420, 0.55, 0.02)          # moonlight through the bars of the skylight
        bl.area((11.0, 1.8, 3.4), (11.0, 1.9, 0), (1.0, 0.82, 0.58), 30, 17.0, 1.6)
    if name == "Chapel":
        for x, y in ((1.75, 3.25), (2.3, 3.2)):
            bl.point((x, y, -0.35), (0.35, 1.0, 0.65), 26, 0.10)
        bl.area((5.4, 4.4, 4.0), (5.2, 4.2, 0), (0.62, 0.74, 1.0), 28, 3.5, 3.0)
    if name == "Wine cellar":
        bl.point((9.5, 1.6, -0.25), (0.2, 1.0, 0.75), 24, 0.35)
        bl.area((4.5, 5.6, 3.3), (4.2, 5.4, 0), (1.0, 0.74, 0.45), 60, 6.0, 2.2)
        bl.area((3.0, 1.7, 3.3), (3.0, 1.9, 0), (0.95, 0.85, 0.6), 24, 3.0, 1.6)
    if name == "Card room":
        for x in (2.85, 3.55):                                                          # two green shades: a pool on the cloth, night round it
            bl.spot((x, 3.4, 2.12), (x, 3.4, 0), (0.80, 1.0, 0.72), 120, 2.0, 0.08)
        bl.area((3.2, 1.2, 3.4), (3.2, 1.0, 0), (1.0, 0.76, 0.50), 16, 4.5, 1.2)
        bl.area((5.4, 4.6, 3.4), (5.8, 4.4, 0), (1.0, 0.76, 0.50), 14, 1.2, 2.6)
    if name == "Director's office":
        bl.area((3.2, 4.3, 3.05), (3.2, 4.0, 0), (1.0, 0.78, 0.50), 42, 4.0, 1.6)
    if name == "Surgery":
        bl.spot((3.6, 2.7, 2.27), (3.6, 2.7, 0), (0.92, 0.97, 1.0), 330, 1.35, 0.16)
        for x, y in ((0.24, 0.8), (0.24, 2.0), (1.6, 0.24), (2.8, 0.24)):                                    # in the cabinets
            bl.point((x, y + 0.02, 1.80), (0.75, 0.95, 1.0), 5, 0.05)
    if name == "Laundry":                                                                                      # shadows on the linen from behind
        for x, y in ((3.9, 3.8), (7.4, 3.8)):
            bl.point((x, y, 0.9), (1.0, 0.66, 0.36), 34, 0.12)
    if name == "Ballroom":
        bl.spot((7.0, 5.5, 3.05), (7.0, 5.3, 0), (1.0, 0.72, 0.42), 180, 1.4, 0.35)          # the pool under the chandelier
        bl.spot((7.0, 7.6, 4.9), (7.0, 10.7, 1.9), (1.0, 0.76, 0.46), 1600, 0.68, 0.08)       # the Midnight Clock is what one sees
        bl.point((7.0, 10.35, 2.76), (1.0, 0.70, 0.36), 18, 0.05)
        for y in LONG_TABLE_LIGHTS:                                                           # candles that are still burning
            bl.point((13.68, y, 1.22), (1.0, 0.60, 0.24), 8, 0.04)
        for x, y in ((0.35, 4.0), (6.0, 0.3), (8.0, 0.3)):                                    # so that the two doors are found
            bl.point((x, y, 2.55), (1.0, 0.66, 0.34), 7, 0.06)
