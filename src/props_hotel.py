"""Furniture of the lobby and the porter's office. Every prop is drawn by f(kit, width, depth, height)."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from meshlib import arch, rect


def reception_counter(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.04, 0.05, 0.08), (w / 2 - 0.04, d - 0.07, h - 0.05), 0.01)
    k.box("walnut", (-w / 2 + 0.02, 0.03, 0), (w / 2 - 0.02, d - 0.04, 0.10), 0.015)
    k.box("marble_dark", (-w / 2, 0, h - 0.045), (w / 2, d, h), 0.012)
    k.box("walnut", (-w / 2 + 0.02, 0.02, h - 0.085), (w / 2 - 0.02, d - 0.03, h - 0.045), 0.014)
    count = round(w / 0.6)
    for i in range(count):
        x0 = -w / 2 + 0.07 + i * (w - 0.14) / count
        p.panel(k, "walnut", x0 + 0.03, 0.2, x0 + (w - 0.14) / count - 0.03, h - 0.16, d - 0.07)
    k.tube("brass", [(-w / 2 + 0.1, d - 0.015, 0.17), (w / 2 - 0.1, d - 0.015, 0.17)], 0.016)
    for x in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, 4):
        k.tube("brass", [(x, d - 0.08, 0.17), (x, d - 0.015, 0.17)], 0.01)
    k.box("leather", (-0.24, d * 0.32, h), (0.24, d * 0.32 + 0.34, h + 0.02), 0.006)          # guest book, open
    for s in (-1, 1):
        k.box("paper", (s * 0.225, d * 0.32 + 0.015, h + 0.02), (s * 0.004, d * 0.32 + 0.325, h + 0.042), 0.008)
        k.sheet("picture:letter", [[[s * 0.115 + 0.1, d * 0.34, h + 0.0435], [s * 0.115 + 0.1, d * 0.34 + 0.29, h + 0.0435]],
                                   [[s * 0.115 - 0.1, d * 0.34, h + 0.0435],
                                    [s * 0.115 - 0.1, d * 0.34 + 0.29, h + 0.0435]]], image=True)
    k.lathe("brass", [(0, 0), (0.05, 0), (0.055, 0.01), (0.045, 0.03), (0.03, 0.045), (0.006, 0.05), (0.006, 0.062), (0, 0.065)],
            -0.75, d * 0.6, h)
    k.lathe("glass", [(0, 0), (0.035, 0), (0.035, 0.05), (0.012, 0.055), (0.012, 0.07)], -0.48, d * 0.5, h, 16)
    k.tube("ink", [(-0.48, d * 0.5, h + 0.03), (-0.43, d * 0.5 - 0.03, h + 0.24)], 0.004, 6)
    p.papers(k, 1.25, d * 0.5, h, 4, 0.10)


def blocked_staircase(k, w, d, h):
    """Broad stairs that end under the fallen roof."""
    steps, rise, run = 9, 0.175, 0.155
    for i in range(steps):
        y = d - i * run
        k.box("walnut", (-w / 2, 0, i * rise), (w / 2, y - 0.03, (i + 1) * rise - 0.035), 0.004)
        k.box("oak", (-w / 2, y - run - 0.06, (i + 1) * rise - 0.035), (w / 2, y, (i + 1) * rise), 0.012)
    k.sheet("carpet", [[(x, d - j * run / 2 - (0.0 if j % 2 else 0.008) + 0.012,
                         ((j + 1) // 2) * rise + 0.012 * (j > 0)) for j in range(2 * steps + 1)]
                       for x in (-0.75, 0.75)])
    for i in range(1, steps):
        k.tube("brass", [(-0.8, d - i * run + 0.014, i * rise + 0.016), (0.8, d - i * run + 0.014, i * rise + 0.016)], 0.007, 8)
    top = steps * rise
    x = w / 2 - 0.09                                                                          # banister on the open side
    for i in range(steps):
        p.leg(k, "walnut", x, d - i * run - run / 2, 0.80, 0.022, (i + 1) * rise)
    k.tube("walnut", [(x, d - 0.06, 0.175 + 0.86), (x, d - steps * run, top + 0.86)], 0.035, 12)
    k.box("walnut", (x - 0.09, d - 0.18, 0), (x + 0.09, d, 1.25), 0.012)
    k.ball("walnut", (x, d - 0.09, 1.34), 0.085)
    p.panel(k, "walnut", x - 0.075, 0.3, x + 0.075, 1.15, d, 0.008, 0.025)
    with k.at(w / 2, 0, 0, yaw=-pi / 2):                                                       # closed side
        line = [(-d + 0.02, 0), (0, 0), (0, top), (-d + steps * run, top), (-d + 0.02, 0.16)]
        k.slab("walnut", line, -0.03, -0.005)
        for i in range(3):
            p.panel(k, "walnut", -d + 1.0 + i * 0.5, 0.12, -d + 1.42 + i * 0.5, 0.42 + i * 0.52, -0.005, 0.012, 0.04)
        k.tube("walnut", [(-d + 0.05, 0, 0.21), (-d + steps * run, 0, top + 0.03)], 0.035, 8)
    base = lambda y: np.minimum(top, (d - y) / run * rise)                                     # rubble lies on landing and steps
    pile = p.heap(-w / 2 - 0.9, -1.4, w / 2 + 0.25, d - 0.55, h - top, 3, 0.8)
    k.field("rubble", -w / 2, 0, w / 2 - 0.02, d - 0.6, lambda a, b: base(b) - 0.06 + pile(a, b), 0.06)
    p.rubble(k, -w / 2 + 0.1, 0.1, w / 2 - 0.25, d - 0.8, lambda a, b: base(b) + pile(a, b), 330, size=0.17)
    p.rubble(k, -w / 2 + 0.1, d - 0.9, w / 2 - 0.4, d - 0.2, lambda a, b: base(b) + 0.02, 30, size=0.06)
    snow = p.heap(-w / 2 - 0.9, -1.0, 0.7, d - 1.0, h - top + 0.12, 9, 0.9)
    k.field("snow", -w / 2, 0, 0.65, d - 1.05, lambda a, b: base(b) + snow(a, b) - 0.10, 0.05)
    for a, b, turn, lean, roll, size in ((-0.5, 0.9, 0.5, 0.35, 0.5, 2.7), (0.7, 0.75, -0.7, -0.2, -0.55, 2.5),
                                         (0.1, 0.5, 1.3, 0.3, 0.25, 2.2),
                                         (1.0, 0.9, 1.9, 0.1, 0.7, 1.7), (-1.1, 0.6, 0.2, 0.3, -0.3, 1.8)):
        with k.at(a, b, top + 0.85, turn, lean, roll):
            k.box("board", (-size / 2, -0.07, -0.09), (size / 2, 0.07, 0.09), 0.012)


def round_settee(k, w, d, h):
    r = w / 2
    with k.at(0, d / 2):
        k.lathe("walnut", [(r - 0.10, 0), (r - 0.05, 0.02), (r - 0.05, 0.12), (r - 0.09, 0.14)], n=48)
        k.lathe("velvet_red", [(r - 0.1, 0.13), (r - 0.02, 0.17), (r, 0.30), (r - 0.02, 0.40), (r - 0.10, 0.455), (r * 0.55, 0.44),
                               (0.3, 0.45)], n=48)
        k.lathe("velvet_red", [(0.46, 0.42), (0.45, 0.55), (0.37, 0.75), (0.33, 0.86), (0.35, 0.93), (0.31, 0.97), (0, 0.97)], n=48)
        for a in np.linspace(0, 2 * pi, 12, endpoint=False):
            k.tube("velvet_red", [(cos(a) * t, sin(a) * t, z) for t,
                                  z in ((r - 0.005, 0.2), (r - 0.0, 0.32), (r - 0.09, 0.46), (0.5, 0.455))], 0.012, 6, 4)
            for t, z in ((0.44, 0.62), (0.40, 0.74)):
                k.ball("brass", (cos(a + 0.26 * (z > 0.7)) * t, sin(a + 0.26 * (z > 0.7)) * t, z), 0.012, n=6)
        k.lathe("bronze", [(0.12, 0.96), (0.08, 0.985), (0.05, 1.01), (0.13, 1.06), (0.16, h), (0.14, h), (0, 1.04)], n=24)
        for _ in range(26):                                                                   # what is left of the plant
            a, out, up = k.rng.uniform(0, 2 * pi), k.rng.uniform(0.12, 0.34), k.rng.uniform(0.02, 0.26)
            k.tube("leaf_dead", [(0, 0, h - 0.04), (cos(a) * out * 0.5, sin(a) * out * 0.5, h + up),
                                 (cos(a) * out, sin(a) * out, h + up - 0.18)],
                   [0.004, 0.009, 0.002], 5, 5)


def pillar(k, w, d, h):
    r = w / 2
    k.box("marble", (-r, 0, 0), (r, d, 0.16), 0.012)
    k.box("walnut", (-r + 0.03, 0.03, 0.16), (r - 0.03, d - 0.03, 1.25), 0.01)
    for turn in range(4):
        with k.at(0, d / 2, yaw=turn * pi / 2):
            p.panel(k, "walnut", -r + 0.07, 0.26, r - 0.07, 1.15, r - 0.03, 0.01, 0.035)
    k.box("walnut", (-r, 0, 1.25), (r, d, 1.31), 0.02)
    k.lathe("marble", [(r - 0.04, 1.31), (r - 0.02, 1.35), (r - 0.05, 1.42), (r - 0.06, 1.5), (r - 0.075, h - 0.6),
                       (r - 0.05, h - 0.58), (r - 0.05, h - 0.52),
                       (r - 0.08, h - 0.5), (r - 0.03, h - 0.26), (r + 0.02, h - 0.2)], 0, d / 2, n=32)
    k.box("gilt", (-r + 0.03, 0.03, h - 0.52), (r - 0.03, d - 0.03, h - 0.5), 0.004)
    k.box("marble", (-r - 0.03, -0.03, h - 0.2), (r + 0.03, d + 0.03, h), 0.03)


def fireplace(k, w, d, h):
    shelf, half = 1.28, w * 0.29
    for s in (-1, 1):
        k.box("sandstone", (s * (half + 0.02), 0, 0), (s * (w / 2 - 0.04), d - 0.12, shelf - 0.12), 0.012)
        k.box("sandstone", (s * (half + 0.09), 0, 0), (s * (w / 2 - 0.10), d - 0.05, shelf - 0.16), 0.02)
        k.box("sandstone", (s * (half + 0.05), 0, 0), (s * (w / 2 - 0.05), d - 0.02, 0.14), 0.012)
        p.panel(k, "sandstone", *sorted((s * (half + 0.12), s * (w / 2 - 0.13)))[:1], 0.22,
                sorted((s * (half + 0.12), s * (w / 2 - 0.13)))[1], 1.0, d - 0.05, 0.014, 0.03)
    k.box("sandstone", (-w / 2 + 0.04, 0, 0.98), (w / 2 - 0.04, d - 0.1, shelf - 0.05), 0.012)
    k.slab("sandstone", np.vstack([rect(-half - 0.03, 0.7, half + 0.03, 1.0)[[3, 0]],
                                   arch(-half - 0.03, 0, half + 0.03, 0.98, 0.18)[2:][::-1], rect(-half - 0.03, 0.7, half + 0.03,
                                                            1.0)[[1, 2]]]), 0.2, d - 0.13)
    k.box("sandstone", (-w / 2, 0, shelf - 0.08), (w / 2, d, shelf), 0.02)
    k.box("sandstone", (-w / 2 + 0.03, 0, shelf - 0.13), (w / 2 - 0.03, d - 0.04, shelf - 0.08), 0.02)
    k.box("black_iron", (-half - 0.03, 0, 0), (half + 0.03, 0.03, 1.0), 0.002)                  # fire box
    for s in (-1, 1):
        k.box("brick", (s * half, 0.02, 0), (s * (half + 0.05), d - 0.13, 1.0), 0.002)
    k.box("slate", (-w / 2 + 0.02, d - 0.14, 0), (w / 2 - 0.02, d, 0.035), 0.01)
    k.box("coal", (-half, 0.02, 0), (half, d - 0.13, 0.05), 0.004)
    # chimney breast
    k.box("plaster", (-w / 2 + 0.16, 0, shelf), (w / 2 - 0.16, d - 0.2, h - 0.08), 0.01)
    k.box("sandstone", (-w / 2 + 0.12, 0, h - 0.10), (w / 2 - 0.12, d - 0.14, h), 0.02)
    # grate, logs, embers
    for x in np.linspace(-half * 0.6, half * 0.6, 7):
        k.tube("black_iron", [(x, 0.08, 0.12), (x, d - 0.2, 0.12), (x, d - 0.18, 0.24)], 0.008, 6)
    for s in (-1, 1):
        k.lathe("brass", [(0.03, 0), (0.02, 0.05), (0.014, 0.1), (0.014, 0.26), (0.035, 0.3), (0.03, 0.36), (0, 0.39)],
                s * half * 0.72, d - 0.17, 0.03, 12)
    k.field("embers", -half * 0.62, 0.08, half * 0.62, d - 0.21, lambda a,
            b: 0.13 + p.heap(-half * 0.65, 0.05, half * 0.65, d - 0.18, 0.11, 5)(a, b), 0.02)
    for a, b, turn, lift in ((-0.05, 0.2, 0.12, 0.05), (0.04, 0.29, -0.2, 0.07), (0.0, 0.25, 0.5, 0.14)):
        with k.at(a, b, 0.17 + lift, turn, roll=0.08):
            k.tube("coal", [(-half * 0.55, 0, 0), (0, 0.01, 0.01), (half * 0.5, 0, 0)], [0.045, 0.055, 0.04], 9, 5)
    # mantel shelf
    for s in (-1, 1):
        p.jar(k, s * (w / 2 - 0.2), d * 0.6, shelf, 0.26, 0.07)
    p.candle(k, 0.42, d * 0.6, shelf, 0.12)
    p.candle(k, 0.52, d * 0.55, shelf, 0.08, lit=False)
    k.slab("walnut", arch(-0.16, shelf, 0.16, shelf + 0.26, 0.15), d * 0.35, d * 0.35 + 0.12)
    p.dial(k, "clock_face", 0, shelf + 0.14, d * 0.35 + 0.115, 0.07, hands=((3.9, 0.55, 0.008), (0.7, 0.8, 0.005)))


def armchair(k, w, d, h):
    seat = 0.42
    for x in (-w / 2 + 0.08, w / 2 - 0.08):
        p.leg(k, "walnut", x, d - 0.09, 0.17, 0.03)
        p.leg(k, "walnut", x, 0.1, 0.17, 0.03)
    k.cushion("leather", (-w / 2 + 0.05, 0.10, 0.13), (w / 2 - 0.05, d - 0.04, 0.33), 8)
    k.cushion("leather", (-w / 2 + 0.17, 0.2, 0.29), (w / 2 - 0.17, d - 0.01, seat + 0.05), 6, 0.03)
    with k.at(0, 0.13, 0.22, lean=0.16):
        k.cushion("leather", (-w / 2 + 0.10, -0.08, 0), (w / 2 - 0.10, 0.11, h - 0.24), 6)
        for z in (0.36, 0.52, 0.66):
            for x in np.arange(-0.24, 0.25, 0.12) + (0.06 if z == 0.52 else 0):
                k.ball("leather", (x, 0.108, z), 0.012, n=6)
    for s in (-1, 1):
        k.cushion("leather", (s * (w / 2), 0.08, 0.17), (s * (w / 2 - 0.17), d - 0.03, 0.60), 7)
        k.tube("leather", [(s * (w / 2 - 0.085), 0.1, 0.59), (s * (w / 2 - 0.085), d - 0.03, 0.57)], 0.082, 14)
        k.cushion("leather", (s * (w / 2 - 0.02), 0.02, 0.5), (s * (w / 2 - 0.13), 0.32, h - 0.06), 4)
        for a in np.linspace(0, 2 * pi, 10, endpoint=False):
            k.ball("brass", (s * (w / 2 - 0.085) + 0.06 * cos(a), d - 0.028, 0.57 + 0.06 * sin(a)), 0.006, n=5)


def luggage_trolley(k, w, d, h):
    """Bird-cage trolley with old cases, and the couple's own two on top."""
    for x in (-w / 2 + 0.12, w / 2 - 0.12):
        for y in (0.12, d - 0.12):
            k.ball("rubber", (x, y, 0.06), (0.022, 0.06, 0.06), n=10)
            k.tube("brass", [(x, y, 0.1), (x, y, 0.2)], 0.016, 8)
    k.box("walnut", (-w / 2, 0.03, 0.19), (w / 2, d - 0.03, 0.225), 0.012)
    k.box("carpet", (-w / 2 + 0.03, 0.06, 0.22), (w / 2 - 0.03, d - 0.06, 0.235), 0.004)
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        k.tube("brass", [(x, 0.08, 0.22), (x, 0.08, 1.35), (x, d / 2, h - 0.03), (x, d - 0.08, 1.35), (x, d - 0.08, 0.22)], 0.017,
               10, 8)
    k.tube("brass", [(-w / 2 + 0.06, d / 2, h - 0.03), (w / 2 - 0.06, d / 2, h - 0.03)], 0.017, 10)
    for mat, x, y, z, turn, size in (("leather_tan", 0.02, 0.10, 0.235, 0.03, (1.02, 0.52, 0.24)),
                                     ("leather", -0.05, 0.12, 0.475, -0.05, (0.9, 0.48, 0.2)),
                                     ("case_teal", 0.13, 0.14, 0.675, 0.08, (0.62, 0.42, 0.25)), ("case_mustard", 0.10, 0.17, 0.925,
                                                            -0.1, (0.52, 0.36, 0.2))):
        with k.at(x, y, z, turn):
            p.suitcase(k, mat, *size)
    k.lathe("wool_grey", [(0.0, 0), (0.12, 0), (0.115, 0.13), (0.09, 0.15), (0, 0.15)], -0.43, d / 2, 0.68, 20)   # hat box


def writing_desk(k, w, d, h):
    k.box("walnut", (-w / 2, 0, h - 0.035), (w / 2, d, h), 0.01)
    k.box("leather", (-w / 2 + 0.35, 0.14, h - 0.002), (w / 2 - 0.35, d - 0.06, h + 0.002), 0.001)
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 - 0.03), s * (w / 2 - 0.52)))
        k.box("walnut", (x0, 0.04, 0.06), (x1, d - 0.05, h - 0.035), 0.008)
        k.box("walnut", (x0 - 0.012, 0.03, 0), (x1 + 0.012, d - 0.035, 0.07), 0.01)
        for i in range(3):
            p.drawer(k, "walnut", x0 + 0.03, 0.1 + i * 0.205, x1 - 0.03, 0.29 + i * 0.205, d - 0.05)
    k.box("walnut", (-w / 2 + 0.5, 0.06, h - 0.13), (w / 2 - 0.5, d - 0.07, h - 0.03), 0.006)
    if k.room == "office":
        p.papers(k, 0.0, d * 0.5, h, 5, 0.10)
        k.box("leather", (-0.16, d * 0.35, h), (0.14, d * 0.35 + 0.22, h + 0.03), 0.006)
        p.book_pile(k, w / 2 - 0.22, 0.2, h, 4)
        k.lathe("china", [(0, 0), (0.03, 0), (0.04, 0.08), (0.036, 0.08), (0.03, 0.01), (0, 0.01)], -0.45, d * 0.62, h, 18)
    with k.at(-0.1, d - 0.02, 0, yaw=0.35):                                                   # chair pushed under the desk
        k.box("oak", (-0.2, -0.42, 0.43), (0.2, -0.02, 0.465), 0.012)
        for x in (-0.17, 0.17):
            p.leg(k, "oak", x, -0.38, 0.43, 0.018)


def radio_table(k, w, d, h):
    k.box("oak", (-w / 2, 0, h - 0.03), (w / 2, d, h), 0.008)
    k.box("oak", (-w / 2 + 0.04, 0.03, h - 0.15), (w / 2 - 0.04, d - 0.04, h - 0.03), 0.004)
    p.drawer(k, "oak", -0.25, h - 0.14, 0.25, h - 0.045, d - 0.04)
    p.legs(k, "oak", w, d, h - 0.03, 0.03, 0.07)
    k.box("oak", (-w / 2 + 0.06, 0.05, 0.17), (w / 2 - 0.06, d - 0.05, 0.19), 0.004)
    k.box("paint_green", (-0.35, 0.08, 0.19), (0.12, d - 0.1, 0.44), 0.01)                      # battery box
    for x in (-0.25, 0.0):
        k.lathe("brass", [(0.014, 0), (0.014, 0.03), (0, 0.032)], x, d * 0.5, 0.44, 10)
    k.tube("rubber", [(-0.25, d * 0.5, 0.47), (-0.1, d * 0.6, 0.56), (0.32, d * 0.4, 0.62), (0.36, 0.04, 0.8),
                      (0.3, 0.03, h + 0.1)], 0.006, 6, 6)
    p.papers(k, -w / 2 + 0.16, d * 0.62, h, 2, 0.03, 0.15)


def steamer_trunk(k, w, d, h):
    k.box("leather_tan", (-w / 2 + 0.01, 0.01, 0.02), (w / 2 - 0.01, d - 0.02, h - 0.01), 0.02)
    k.box("black_iron", (-w / 2, 0.0, h * 0.62), (w / 2, d - 0.01, h * 0.62 + 0.03), 0.004)
    for x in np.linspace(-w / 2 + 0.03, w / 2 - 0.03, 6):
        k.box("oak", (x - 0.028, 0.0, h - 0.012), (x + 0.028, d - 0.008, h), 0.005)
        k.box("oak", (x - 0.028, d - 0.022, 0.02), (x + 0.028, d - 0.004, h), 0.005)
        k.box("brass", (x - 0.032, d - 0.03, h - 0.05), (x + 0.032, d - 0.002, h + 0.003), 0.004)
        k.box("brass", (x - 0.032, d - 0.03, 0.0), (x + 0.032, d - 0.002, 0.06), 0.004)
    k.box("brass", (-0.07, d - 0.02, h * 0.5), (0.07, d + 0.0, h * 0.78), 0.006)
    for s in (-1, 1):
        k.box("brass", (s * 0.38 - 0.02, d - 0.02, h * 0.55), (s * 0.38 + 0.02, d, h * 0.74), 0.004)
        with k.at(s * w / 2, d / 2, h * 0.45, yaw=-s * pi / 2):
            p.handle(k, "leather", 0, 0, 0, 0.2, 0.025)
    with k.at(0.35, d * 0.45, h, 0.4):
        k.sheet("picture:notice", [[[0.09, 0.12, 0.001], [0.09, -0.12, 0.001]],
                                   [[-0.09, 0.12, 0.001], [-0.09, -0.12, 0.001]]][::-1], image=True)


def camp_bed(k, w, d, h):
    mat_z = h - 0.10
    for y in (0.05, d - 0.05):
        k.tube("paint_green", [(-w / 2 + 0.03, y, 0.32), (w / 2 - 0.03, y, 0.32)], 0.018)
    for s in (-1, 1):
        k.tube("paint_green", [(s * (w / 2 - 0.03), 0.05, 0), (s * (w / 2 - 0.03), 0.05, 0.62), (s * (w / 2 - 0.03), 0.16, 0.72),
                               (s * (w / 2 - 0.03), d - 0.16, 0.72), (s * (w / 2 - 0.03), d - 0.05, 0.62), (s * (w / 2 - 0.03),
                                                            d - 0.05, 0)], 0.017, 10, 5)
        for y in np.linspace(0.25, d - 0.25, 4):
            k.tube("paint_green", [(s * (w / 2 - 0.03), y, 0.32), (s * (w / 2 - 0.03), y, 0.72)], 0.008, 8)
    k.cushion("linen", (-w / 2 + 0.05, 0.05, 0.31), (w / 2 - 0.05, d - 0.05, mat_z), 9)
    k.cushion("sheet_white", (w / 2 - 0.55, 0.14, mat_z - 0.03), (w / 2 - 0.09, d - 0.14, mat_z + 0.12), 3.2, 0.03, 14)
    x, y = np.meshgrid(np.linspace(-w / 2 + 0.03, w / 2 - 0.62, 50), np.linspace(-0.01, d + 0.02, 40), indexing="ij")
    fold = 0.012 * np.sin(x * 9 + y * 7) + 0.010 * np.sin(x * 21 - y * 12) + 0.02 * np.exp(-((x - 0.25) / 0.05) ** 2)
    side = np.maximum(np.abs(y - d / 2) - (d / 2 - 0.05), 0)
    k.sheet("wool_blue", np.stack([x, np.clip(y, 0.02, d - 0.004), mat_z + 0.034 + fold - side * 3.4], -1))


def tiled_stove(k, w, d, h):
    """Green stove, warm, with a bench-high fire door."""
    k.box("slate", (-w / 2, 0, 0), (w / 2, d, 0.08), 0.01)
    def course(x0, x1, y1, z0, z1, nx, ny, nz):
        k.box("grout", (x0 + 0.01, 0, z0), (x1 - 0.01, y1 - 0.01, z1), 0.002)
        for size, turn, cx, cy, count in ((x1 - x0, 0, (x0 + x1) / 2, y1, nx), (y1, pi / 2, x0, y1 / 2, ny),
                                          (y1, -pi / 2, x1, y1 / 2, ny)):
            with k.at(cx, cy, z0, turn):
                step, up = size / count, (z1 - z0) / nz
                i, j = np.meshgrid(np.arange(count), np.arange(nz))
                lo = np.stack([-size / 2 + i.ravel() * step + 0.003, 0 * i.ravel() - 0.03, j.ravel() * up + 0.003], 1)
                k.box("stove_green", lo, lo + (step - 0.006, 0.032, up - 0.006), 0.01)
                k.box("stove_green", lo + (step * 0.22, 0, up * 0.22), lo + (step * 0.78 - 0.006, 0.042, up * 0.78 - 0.006), 0.012)
    course(-w / 2 + 0.02, w / 2 - 0.02, d - 0.03, 0.08, 0.92, 4, 3, 4)
    k.box("stove_green", (-w / 2, 0, 0.92), (w / 2, d, 0.98), 0.025)
    course(-w / 2 + 0.10, w / 2 - 0.10, d - 0.12, 0.98, h - 0.10, 3, 3, 4)
    k.box("stove_green", (-w / 2 + 0.05, 0, h - 0.10), (w / 2 - 0.05, d - 0.06, h), 0.03)
    k.box("black_iron", (-0.17, d - 0.04, 0.28), (0.17, d - 0.002, 0.66), 0.01)
    p.panel(k, "black_iron", -0.13, 0.33, 0.13, 0.61, d - 0.004, 0.006, 0.02)
    for z in (0.40, 0.44, 0.48, 0.52):
        k.box("embers", (-0.09, d - 0.006, z), (0.09, d + 0.004, z + 0.014), 0.001)
    p.knob(k, "brass", -0.145, 0.47, d - 0.004, 0.013)
    k.lathe("copper", [(0, 0), (0.09, 0), (0.105, 0.05), (0.09, 0.12), (0.04, 0.15), (0.015, 0.155), (0.015, 0.175), (0, 0.18)],
            0.1, d - 0.2, 0.98)
