"""Furniture of the reading room and the winter gallery."""
from math import cos, pi, sin

import numpy as np

import props_parts as p


def tall_bookcase(k, w, d, h):
    bays, shelves = round(w / 1.0), 6
    k.box("walnut", (-w / 2, 0, 0), (w / 2, 0.02, h - 0.06), 0.0)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d, 0.12), 0.012)
    k.box("walnut", (-w / 2, 0, h - 0.14), (w / 2, d, h - 0.05), 0.01)
    k.box("walnut", (-w / 2 - 0.0, 0, h - 0.05), (w / 2 + 0.0, d + 0.03, h), 0.02)
    wide = w / bays
    for i in range(bays + 1):
        x = -w / 2 + i * wide
        k.box("walnut", (max(x - 0.025, -w / 2), 0, 0.1), (min(x + 0.025, w / 2), d - 0.01, h - 0.1), 0.006)
        k.box("walnut", (max(x - 0.035, -w / 2), d - 0.02, 0.1), (min(x + 0.035, w / 2), d + 0.0, h - 0.1), 0.008)
    for i in range(bays):
        x0, x1 = -w / 2 + i * wide + 0.03, -w / 2 + (i + 1) * wide - 0.03
        for j in range(shelves):
            z = 0.12 + j * (h - 0.28) / shelves
            k.box("walnut", (x0, 0.02, z - 0.024), (x1, d - 0.03, z), 0.004)
            tall = (h - 0.28) / shelves - 0.03
            p.book_row(k, x0 + 0.005, x1 - 0.005, 0.05, z, tall, d - 0.14)
            if k.rng.random() < 0.25:
                p.book_pile(k, k.rng.uniform(x0 + 0.15, x1 - 0.15), d * 0.62, z, 2, 0.13)
    x = -w * 0.18                                                                             # library ladder
    for s in (-0.19, 0.19):
        k.tube("oak", [(x + s, d + 0.09, 0.0), (x + s, d + 0.01, h - 0.35)], 0.018, 10)
    for t in np.linspace(0.08, 0.95, 9):
        k.tube("oak", [(x - 0.19, d + 0.09 - 0.08 * t, t * (h - 0.35)), (x + 0.19, d + 0.09 - 0.08 * t, t * (h - 0.35))], 0.013, 8)


def barometer_cabinet(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.03, 0, 0.08), (w / 2 - 0.03, d - 0.05, h - 0.04), 0.008)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d - 0.03, 0.1), 0.015)
    k.box("walnut", (-w / 2, 0, h - 0.04), (w / 2, d, h), 0.014)
    for i in range(3):
        x = (i - 1) * w / 3.15
        p.panel(k, "walnut", x - w * 0.14, 0.17, x + w * 0.14, h - 0.33, d - 0.05, 0.016)
        p.drawer(k, "walnut", x - w * 0.14, h - 0.28, x + w * 0.14, h - 0.08, d - 0.05)
        k.box("brass", (x - 0.05, d - 0.037, h - 0.31), (x + 0.05, d - 0.033, h - 0.288), 0.001)
    for s in (-1, 1):
        k.lathe("walnut", [(0.03, 0.1), (0.022, 0.16), (0.03, 0.22), (0.022, 0.5), (0.03, h - 0.2), (0.022, h - 0.12),
                           (0.03, h - 0.05)], s * (w / 2 - 0.04), d - 0.045, 0, 14)
    k.box("brass", (-0.42, d * 0.70, h), (0.42, d * 0.92, h + 0.012), 0.004)                    # the plate with the riddle
    p.book_pile(k, 0.95, d * 0.5, h, 3)
    p.jar(k, -0.95, d * 0.45, h, 0.24, 0.07)


def reading_table(k, w, d, h):
    k.box("walnut", (-w / 2, 0, h - 0.045), (w / 2, d, h), 0.014)
    k.box("velvet_green", (-w / 2 + 0.12, 0.12, h - 0.002), (w / 2 - 0.12, d - 0.12, h + 0.0015), 0.001)
    k.box("walnut", (-w / 2 + 0.12, 0.12, h - 0.15), (w / 2 - 0.12, d - 0.12, h - 0.04), 0.008)
    for x in (-w / 2 + 0.2, w / 2 - 0.2):
        for y in (0.2, d - 0.2):
            k.lathe("walnut", [(0.03, 0), (0.05, 0.02), (0.035, 0.07), (0.05, 0.12), (0.075, 0.26), (0.06, 0.40), (0.035, 0.46),
                               (0.055, 0.5), (0.05, h - 0.1)], x, y, 0, 18)
    k.box("walnut", (-w / 2 + 0.2, d / 2 - 0.03, 0.10), (w / 2 - 0.2, d / 2 + 0.03, 0.15), 0.012)
    with k.at(-0.3, d * 0.66, h, 0.3):                                                        # the diary, open
        k.box("leather", (-0.17, -0.12, 0), (0.17, 0.12, 0.012), 0.004)
        for s in (-1, 1):
            k.box("paper", (s * 0.16, -0.11, 0.01), (s * 0.004, 0.11, 0.026), 0.006)
            k.sheet("picture:letter", [[[s * 0.082 - 0.07, -0.10, 0.0275], [s * 0.082 - 0.07, 0.10, 0.0275]],
                                       [[s * 0.082 + 0.07, -0.10, 0.0275], [s * 0.082 + 0.07, 0.10, 0.0275]]], image=True)
    p.book_pile(k, 0.75, d * 0.75, h, 5, 0.2)
    p.book_pile(k, -0.8, d * 0.3, h, 3, 0.19)
    p.papers(k, 0.1, d * 0.35, h, 5, 0.13)
    k.lathe("glass", [(0.03, 0), (0.005, 0.006), (0.005, 0.06), (0.032, 0.09), (0.034, 0.14)], 0.42, d * 0.62, h, 18)


def floor_globe(k, w, d, h):
    r = w * 0.40
    with k.at(0, d / 2):
        for i in range(3):
            a = i * 2 * pi / 3 + 0.5
            k.tube("walnut", [(0.05 * cos(a), 0.05 * sin(a), 0.32), (0.18 * cos(a), 0.18 * sin(a), 0.22),
                              (0.34 * cos(a), 0.34 * sin(a), 0.03), (0.38 * cos(a), 0.38 * sin(a), 0.02)], [0.03, 0.028, 0.02,
                                                            0.024], 10, 5)
        k.lathe("walnut", [(0.05, 0.22), (0.06, 0.3), (0.03, 0.36), (0.035, 0.40)], n=16)
        for turn in (0.4, 0.4 + pi / 2):
            with k.at(yaw=turn):
                k.tube("walnut", [(cos(a) * (r + 0.05), 0, h - r - 0.05 + sin(a) * (r + 0.05)) for a in np.linspace(pi, 2 * pi,
                                                            17)], 0.02, 8)
        k.lathe("walnut", [(r + 0.02, 0), (r + 0.06, 0), (r + 0.06, 0.03), (r + 0.02, 0.03), (r + 0.02, 0)], z=h - r - 0.065, n=40)
        with k.at(0, 0, h - r - 0.05, 0.4, roll=0.41):
            k.ball("sandstone", (0, 0, 0), r, n=26)
            k.tube("brass", [(0, 0, -r - 0.03), (0, 0, r + 0.03)], 0.008, 8)
            for t in (0.0, 0.4, 0.75, -0.4, -0.75):
                k.tube("ink", [(r * 1.002 * sqrt1(t) * cos(a), r * 1.002 * sqrt1(t) * sin(a), r * 1.002 * t) for a in np.linspace(0,
                                                            2 * pi, 41)], 0.0018, 4)
            for land, size in (((0.6, 0.5, 0.6), 0.42), ((-0.7, 0.4, 0.3), 0.36), ((-0.2, -0.9, 0.3), 0.40),
                               ((0.75, -0.55, -0.2), 0.34)):
                n = np.array(land) / np.linalg.norm(land)
                k.ball("oak", n * r * (1.03 - size), r * size, 0.05, 2.2, 20)
            k.tube("brass", [(0, cos(a) * (r + 0.02), sin(a) * (r + 0.02)) for a in np.linspace(-pi / 2, pi / 2, 21)], 0.008, 8)


def sqrt1(t):
    return max(0.0, 1 - t * t) ** 0.5


# ------------------------------------------------------------------------------------------------------- gallery

def gallery_bench(k, w, d, h):
    for x in (-w / 2 + 0.04, 0, w / 2 - 0.04):
        k.tube("black_iron", [(x, d - 0.06, 0), (x, d - 0.10, 0.22), (x, d - 0.05, 0.40), (x, 0.12, 0.42), (x, 0.08, 0.6),
                              (x, 0.03, h)], 0.018, 10, 6)
        k.tube("black_iron", [(x, 0.08, 0), (x, 0.12, 0.2), (x, 0.12, 0.42)], 0.018, 10, 6)
        k.tube("black_iron", [(x, d - 0.14, 0.20), (x, d - 0.24, 0.29), (x, 0.2, 0.2), (x, 0.13, 0.28)], 0.011, 8, 6)
        if x:
            k.tube("black_iron", [(x, d - 0.06, 0.42), (x, d - 0.04, 0.6), (x, d - 0.12, 0.66), (x, 0.08, 0.66)], 0.016, 10, 6)
    for y in np.linspace(0.14, d - 0.06, 6):
        k.box("sage", (-w / 2, y - 0.032, 0.425), (w / 2, y + 0.032, 0.45), 0.008)
    for z, y in ((0.55, 0.085), (0.66, 0.065), (0.77, 0.05), (0.87, 0.035)):
        k.box("sage", (-w / 2, y - 0.012, z - 0.04), (w / 2, y + 0.012, z + 0.03), 0.008)
    k.cushion("velvet_green", (-w / 2 + 0.1, 0.12, 0.44), (-w / 2 + 0.75, d - 0.06, 0.52), 5, 0.02)
    p.papers(k, 0.3, d * 0.5, 0.45, 1, 0.02, 0.18)


def dead_palm(k, w, d, h):
    with k.at(0, d / 2):
        k.lathe("copper", [(0, 0), (0.24, 0), (0.27, 0.04), (0.25, 0.1), (0.34, 0.42), (0.37, 0.46), (0.36, 0.50), (0.33, 0.49),
                           (0.31, 0.42), (0, 0.42)], n=32)
        k.ball("soil", (0, 0, 0.42), (0.31, 0.31, 0.04), 0.4, 4, 12)
        trunk = [(0, 0, 0.42), (0.03, 0.02, 0.8), (0.02, 0.05, 1.2), (-0.03, 0.03, 1.55)]
        k.tube("board", trunk, [0.07, 0.055, 0.05, 0.045], 12, 8)
        for i in range(24):
            t = i / 24
            k.lathe("board", [(0.062 - 0.012 * t, 0), (0.072 - 0.014 * t, 0.03)], 0.02 * sin(t * 4), 0.04 * t, 0.46 + 1.05 * t, 9)
        for i in range(15):                                                                   # fronds, hanging dead
            a, out, rise = i * 2.4, k.rng.uniform(0.28, 0.37), k.rng.uniform(0.15, h - 1.62)
            c, s = cos(a), sin(a)
            tip = 0.4 + k.rng.uniform(0, 0.5)
            line = np.array([(-0.03, 0.03, 1.52), (c * out * 0.4, s * out * 0.4, 1.55 + rise),
                             (c * out * 0.85, s * out * 0.85, 1.5 + rise * 0.5), (c * out, s * out, 1.55 - tip)])
            k.tube("leaf_dead", line, [0.012, 0.009, 0.006, 0.003], 6, 6)
            for t in np.linspace(0.25, 1, 17):
                q = np.array([np.interp(t * 3, range(4), line[:, n]) for n in range(3)])
                long = 0.20 * sin(pi * min(t * 0.9 + 0.1, 1)) + 0.05
                for side in (-1, 1):
                    end = q + (-s * side * long * 0.35, c * side * long * 0.35, -long)
                    k.sheet("leaf_dead", [[q, q + (0, 0, -0.012)],
                                          [(q + end) / 2 + (0, 0, 0.02), (q + end) / 2 + (c * 0.012, s * 0.012, 0.01)], [end,
                                                            end + (0.001, 0, 0)]])


def snowdrift(k, w, d, h):
    """Drift under the broken window, up to its full height at the wall."""
    def height(x, y):
        from_wall = np.clip(y / d, 0, 1)
        side = np.clip(1 - np.abs(x / (w / 2)) ** 2.4, 0, 1)
        wave = 0.5 + 0.5 * np.sin(x * 3.1 + 0.6) * np.cos(y * 4)
        return h * side ** 0.7 * (1 - from_wall ** 1.7) * (0.80 + 0.2 * wave) - 0.01
    k.field("snow", -w / 2, 0, w / 2, d, height, 0.04)
    for _ in range(60):
        x, y = k.rng.uniform(-w / 2, w / 2) * 0.9, k.rng.uniform(0.1, d) * 0.95
        s = k.rng.uniform(0.01, 0.05)
        k.ball("snow", (x, y, float(height(np.array(x), np.array(y)))), s, 0.4, 3, 7)
    for _ in range(9):
        x, y = k.rng.uniform(-0.8, 0.8), k.rng.uniform(0.15, 0.6)
        with k.at(x, y, float(height(np.array(x), np.array(y))), k.rng.uniform(0, 6), 1.2):
            k.plate("glass", [(-0.08, 0), (0.07, -0.02), (0.02, 0.16)], 0, 0.004)


def hunting_case(k, w, d, h):
    """Glass case for the hunting guns; one place is lit, and a stuffed marmot looks on."""
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d, 0.10), 0.015)
    k.box("walnut", (-w / 2 + 0.02, 0, 0.1), (w / 2 - 0.02, d - 0.03, 0.62), 0.008)
    for x0, x1 in ((-w / 2 + 0.06, -0.02), (0.02, w / 2 - 0.06)):
        p.panel(k, "walnut", x0, 0.15, x1, 0.57, d - 0.03, 0.014)
        p.knob(k, "brass", x1 - 0.05 if x0 < 0 else x0 + 0.05, 0.36, d - 0.02)
    k.box("velvet_green", (-w / 2 + 0.03, 0, 0.62), (w / 2 - 0.03, 0.02, h - 0.08), 0.0)
    k.box("velvet_green", (-w / 2 + 0.03, 0, 0.60), (w / 2 - 0.03, d - 0.06, 0.63), 0.0)
    for x in (-w / 2 + 0.03, 0, w / 2 - 0.03):
        k.box("walnut", (x - 0.03, d - 0.07, 0.62), (x + 0.03, d - 0.02, h - 0.08), 0.01)
    for s in (-1, 1):
        k.box("walnut", (s * (w / 2 - 0.03), 0, 0.62), (s * w / 2, d - 0.03, h - 0.08), 0.008)
        k.box("glass", (s * 0.04, d - 0.05, 0.66), (s * (w / 2 - 0.06), d - 0.046, h - 0.12), 0.0)
    k.box("walnut", (-w / 2 - 0.0, 0, h - 0.10), (w / 2 + 0.0, d, h - 0.04), 0.015)
    k.box("walnut", (-w / 2 - 0.03, 0, h - 0.04), (w / 2 + 0.03, d + 0.02, h), 0.015)
    k.box("walnut", (-w / 2 + 0.04, 0.02, 1.35), (w / 2 - 0.04, 0.16, 1.40), 0.01)
    for x in (0.55, 0.36):                                                                    # guns that stayed: stocks down
        with k.at(x, 0.20, 0.63, lean=0.10):
            k.sheet("walnut", [[(0.018 * s, -0.05, 0.0), (0.018 * s, 0.05, 0.0), (0.014 * s, 0.03, 0.3),
                                (0.012 * s, 0.015, 0.42)] for s in (-1, 1)])
            k.box("walnut", (-0.018, -0.045, 0), (0.018, 0.045, 0.26), 0.016)
            k.box("walnut", (-0.014, -0.02, 0.24), (0.014, 0.03, 0.62), 0.012)
            k.tube("black_iron", [(0, 0.025, 0.40), (0, 0.02, 1.08)], 0.011, 10)
    with k.at(-0.42, 0.24, 1.40):                                                             # marmot
        k.ball("leather_tan", (0, 0, 0.12), (0.075, 0.075, 0.12), 0.12, 5, 14)
        k.ball("leather_tan", (0, 0.035, 0.26), (0.05, 0.062, 0.05), 0.1, 5, 14)
        for s in (-1, 1):
            k.ball("piano", (s * 0.028, 0.082, 0.275), 0.008, n=8)
            k.ball("leather_tan", (s * 0.04, 0.0, 0.30), 0.014, n=8)
            k.tube("leather_tan", [(s * 0.05, 0.05, 0.16), (s * 0.02, 0.09, 0.15)], 0.016, 8)
        k.ball("piano", (0, 0.098, 0.262), 0.009, n=8)
    k.box("bulb", (-0.5, 0.05, h - 0.105), (0.5, 0.08, h - 0.10), 0.0)


def bath_chair(k, w, d, h):
    """Wicker wheelchair of the spa, with a folded blanket."""
    for s in (-1, 1):
        p.wheel(k, "black_iron", s * (w / 2 - 0.05), 0.42, 0.34, 0.32, 0.011, 14, "rubber")
    p.wheel(k, "black_iron", 0, d - 0.12, 0.13, 0.11, 0.009, 7, "rubber")
    k.tube("black_iron", [(0, d - 0.12, 0.13), (0, d - 0.08, 0.32), (0, d - 0.2, 0.40)], 0.012, 8, 4)
    k.tube("black_iron", [(-w / 2 + 0.05, 0.42, 0.34), (w / 2 - 0.05, 0.42, 0.34)], 0.012, 8)
    k.box("wicker", (-w / 2 + 0.11, 0.18, 0.36), (w / 2 - 0.11, d - 0.28, 0.44), 0.02)
    a = np.linspace(pi * 0.98, 2 * pi + 0.02 * pi, 26)
    rows = np.linspace(0, 1, 16)
    back = [[((w / 2 - 0.10) * cos(t) * (1 + 0.08 * z), 0.42 + 0.33 * sin(t) * (1 + 0.12 * z),
              0.40 + z * (0.30 + (h - 0.72) * max(0, -sin(t)) ** 0.7)) for z in rows] for t in a]
    k.sheet("wicker", back)
    for row in (0, 5, 10, 15):
        k.tube("wicker", [line[row] for line in back], 0.013 if row in (0, 15) else 0.007, 7)
    for line in back[::3]:
        k.tube("wicker", line, 0.006, 6)
    k.cushion("wool_grey", (-w / 2 + 0.13, 0.2, 0.43), (w / 2 - 0.13, d - 0.30, 0.52), 5, 0.02)
    for i in range(3):
        k.cushion("wool_blue", (-0.2, 0.27 + 0.01 * i, 0.51 + i * 0.035), (0.2, 0.60, 0.55 + i * 0.035), 7)
    k.box("board", (-0.18, d - 0.30, 0.14), (0.18, d - 0.10, 0.16), 0.006)
    for s in (-1, 1):
        k.tube("black_iron", [(s * 0.16, d - 0.32, 0.38), (s * 0.16, d - 0.24, 0.16)], 0.009, 8)
        k.tube("black_iron", [(s * (w / 2 - 0.12), 0.14, h - 0.32), (s * (w / 2 - 0.12), 0.02, h - 0.25)], 0.013, 8)
