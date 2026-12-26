"""The chapel, and the bell tower above it, where Herr Glocke lives."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
import props_windows as windows
from bl import text
from meshlib import arch, circle, fbm, rect
from props_act2_rooms import olivia_bowl


def altar(k, w, d, h):
    """Stone block under a white cloth that has gone stiff; six candlesticks, dried flowers."""
    k.box("sandstone", (-w / 2 + 0.10, 0.06, 0), (w / 2 - 0.10, d - 0.10, h - 0.10), 0.015)
    k.box("sandstone", (-w / 2 + 0.03, 0.0, 0), (w / 2 - 0.03, d - 0.03, 0.12), 0.02)
    k.box("sandstone", (-w / 2, 0, h - 0.10), (w / 2, d, h - 0.004), 0.015)
    for x in (-0.40, 0.0, 0.40):
        k.rim("sandstone", arch(x - 0.15, 0.20, x + 0.15, 0.78, 0.15), [(0, d - 0.10), (0, d - 0.075), (0.02, d - 0.07), (0.03, d - 0.10)])
    u, v = np.meshgrid(np.linspace(-w / 2 - 0.30, w / 2 + 0.30, 90), np.linspace(0.05, d + 0.20, 40), indexing="ij")
    ox, oy = np.maximum(np.abs(u) - w / 2, 0), np.maximum(v - d, 0)
    k.sheet("sheet_white", np.stack([np.clip(u, -w / 2 - 0.004, w / 2 + 0.004) + np.sign(u) * 0.010 * np.sin(v * 22) * np.minimum(ox * 8, 1), np.minimum(v, d + 0.005)
                                     + 0.010 * np.sin(u * 24) * np.minimum(oy * 8, 1), h - np.maximum(ox, oy) - 0.03 * np.abs(np.sin(u * 13)) * (oy > 0.18)], -1))
    for s in (-1, 1):
        for i in range(3):
            x, tall = s * (0.27 + 0.19 * i), 0.20 + 0.06 * i
            k.lathe("brass", [(0, 0), (0.045, 0), (0.04, 0.012), (0.014, 0.03), (0.022, 0.07), (0.010, 0.10), (0.012, tall - 0.02), (0.036, tall - 0.01), (0.034, tall)],
                    x, 0.16, h, 20)
            p.candle(k, x, 0.16, h + tall, k.rng.uniform(0.07, 0.17), 0.013)
        k.lathe("china", [(0, 0), (0.035, 0), (0.055, 0.07), (0.03, 0.14), (0.04, 0.17)], s * 0.16, 0.30, h, 20)
        for _ in range(11):
            a, far = k.rng.uniform(0, 2 * pi), k.rng.uniform(0.03, 0.11)
            tip = (s * 0.16 + far * cos(a), 0.30 + far * sin(a), h + 0.20 + k.rng.uniform(0.0, 0.12))
            k.tube("leaf_dead", [(s * 0.16, 0.30, h + 0.12), tip], 0.0022, 4)
            k.ball("snow" if k.rng.random() < 0.4 else "leaf_dead", tip, 0.017, 0.6, 5, 6)
    k.box("walnut", (-0.013, 0.09, h), (0.013, 0.115, h + 0.52), 0.004)                               # plain wooden cross
    k.box("walnut", (-0.13, 0.09, h + 0.34), (0.13, 0.115, h + 0.366), 0.004)
    k.lathe("walnut", [(0.06, 0), (0.05, 0.02), (0.02, 0.03)], 0, 0.10, h, 16)
    p.crust_patch(k, -w / 2, d - 0.16, w / 2, d + 0.02, 0.0, 0.9, 0.05)


def pew(k, w, d, h):
    """Bench whose seat is 0.46 high; its back is at y = 0."""
    for s in (-1, 1):
        x0, x1 = sorted((s * w / 2, s * (w / 2 - 0.045)))
        with k.at(0, 0, 0):
            side = np.array([(0.01, 0.0), (d - 0.02, 0.0), (d - 0.02, 0.46), (d - 0.10, 0.56), (0.16, 0.60), (0.11, h - 0.03), (0.055, h), (0.01, h - 0.03)])
            o = np.vstack([np.column_stack([np.full(8, x0), side]), np.column_stack([np.full(8, x1), side])])
            i = np.arange(8)
            k.add("oak", o, [np.stack([i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8], 1), i[None, ::-1], i[None] + 8])
    k.box("oak", (-w / 2 + 0.04, 0.06, 0.425), (w / 2 - 0.04, d - 0.03, 0.46), 0.010)
    k.box("oak", (-w / 2 + 0.04, 0.03, 0.42), (w / 2 - 0.04, 0.055, h - 0.05), 0.006)
    k.box("oak", (-w / 2 + 0.04, 0.01, h - 0.07), (w / 2 - 0.04, 0.09, h - 0.03), 0.012)
    k.box("oak", (-w / 2 + 0.04, 0.06, 0.30), (w / 2 - 0.04, 0.09, 0.42), 0.006)
    k.box("oak", (-w / 2 + 0.04, -0.0, 0.60), (w / 2 - 0.04, 0.03, 0.62), 0.004)                          # shelf for the hymn books of the row behind
    if k.rng.random() < 0.6:
        x = k.rng.uniform(-0.6, -0.42)
        with k.at(x, 0.32, 0.46, k.rng.uniform(-0.4, 0.4)):
            k.box("leather_black", (-0.055, -0.08, 0), (0.055, 0.08, 0.03), 0.004)
            k.box("paper", (-0.052, -0.077, 0.004), (0.057, 0.082, 0.026), 0.001)


def candle_stand(k, w, d, h):
    """Iron stand in three steps with forty-one small candles, and every one of them burns."""
    rows = ((0.10, h - 0.06, 14), (0.24, h - 0.20, 14), (0.38, h - 0.34, 13))
    for x in (-w / 2 + 0.08, w / 2 - 0.08):
        k.tube("black_iron", [(x, 0.05, 0), (x, 0.05, h - 0.06), (x, 0.24, h - 0.20), (x, 0.42, h - 0.34), (x, 0.44, 0)], 0.013, 8)
        k.tube("black_iron", [(x, 0.05, 0.15), (x, 0.44, 0.15)], 0.010, 8)
    k.tube("black_iron", [(-w / 2 + 0.08, 0.24, 0.15), (w / 2 - 0.08, 0.24, 0.15)], 0.010, 8)
    for y, z, count in rows:
        k.box("black_iron", (-w / 2 + 0.03, y - 0.055, z - 0.012), (w / 2 - 0.03, y + 0.055, z), 0.003)
        k.box("black_iron", (-w / 2 + 0.03, y + 0.05, z - 0.02), (w / 2 - 0.03, y + 0.058, z + 0.022), 0.002)
        for x in np.linspace(-w / 2 + 0.10, w / 2 - 0.10, count):
            tall = k.rng.uniform(0.05, 0.12)
            k.lathe("sealing_wax" if k.rng.random() < 0.3 else "wax", [(0.024, 0), (0.018, 0.008), (0.014, 0.02), (0.0135, tall), (0, tall - 0.004)], x, y, z, 10)
            k.lathe("flame", [(0, 0), (0.007, 0.011), (0.0055, 0.024), (0, 0.047)], x, y, z + tall + 0.004, 8)
        for _ in range(16):                                                                        # wax that ran over the edge
            x = k.rng.uniform(-w / 2 + 0.08, w / 2 - 0.08)
            k.tube("wax", [(x, y + 0.057, z + 0.004), (x, y + 0.062, z - 0.03), (x, y + 0.061, z - 0.03 - k.rng.uniform(0.01, 0.08))], [0.006, 0.006, 0.008], 6)
    for _ in range(26):
        k.lathe("wax", [(0, 0), (k.rng.uniform(0.01, 0.03), 0), (0, 0.004)], k.rng.uniform(-w / 2, w / 2), k.rng.uniform(0.1, d + 0.1), 0.001, 8)


def holy_water_font(k, w, d, h):
    cy = d * 0.52
    k.lathe("sandstone", [(0.22, 0), (0.22, 0.06), (0.17, 0.09), (0.10, 0.14), (0.085, 0.5), (0.11, 0.60), (0.20, 0.68), (0.27, h - 0.10), (0.28, h - 0.02), (0.27, h),
                          (0.22, h), (0.20, h - 0.06)], 0, cy, 0, 8)
    k.lathe("glass", [(0.21, h - 0.03), (0, h - 0.025)], 0, cy, 0, 30)
    k.lathe("snow", [(0.205, h - 0.04), (0.12, h - 0.032), (0, h - 0.036)], 0, cy, 0, 24)
    for a in np.linspace(0, 2 * pi, 17):
        k.lathe("glass", [(0, -k.rng.uniform(0.05, 0.24)), (0.013, 0), (0, 0.004)], 0.275 * cos(a), cy + 0.275 * sin(a), h - 0.03, 6)
    p.crust_patch(k, -w / 2, 0.0, w / 2, d, 0.0, 0.7, 0.05)


def collection_box(k, w, d, h):
    k.box("oak", (-w / 2, 0, 0), (w / 2, d * 0.8, h - 0.04), 0.01)
    k.box("oak", (-w / 2 - 0.012, 0, h - 0.04), (w / 2 + 0.012, d * 0.86, h - 0.01), 0.008)
    k.box("brass", (-0.05, 0.05, h - 0.011), (0.05, 0.075, h - 0.007), 0.001)
    for z in (0.05, h - 0.10):
        k.box("black_iron", (-w / 2 - 0.003, 0, z), (w / 2 + 0.003, d * 0.8 + 0.004, z + 0.022), 0.002)
    k.box("black_iron", (-0.025, d * 0.8, h * 0.40), (0.025, d * 0.8 + 0.02, h * 0.60), 0.004)
    k.box("enamel", (-0.10, d * 0.8, h * 0.18), (0.10, d * 0.8 + 0.004, h * 0.34), 0.002)
    text(k, "ink", "FÜR DIE GLOCKE", 0.014, 0, d * 0.8 + 0.0045, h * 0.24, "caps", 0.0004)


def floor_crack(k, w, d, h):
    """A jagged crack, a hand wide; the hole in the floor belongs to sets_act2.py. Light and white crust come up from below."""
    line = CRACK
    left, right = line[:, :2] + (0, 1) * line[:, 2:] / 2, line[:, :2] - (0, 1) * line[:, 2:] / 2
    depth = np.linspace(0, 1, 7)
    with k.at(0, d / 2, 0, pi / 2):                                                                  # along the wall frame's y, seen from the altar
        for edge, out in ((left, 1), (right, -1)):
            wall = [[(x + 0.02 * sin(9 * t + x * 20), y - out * 0.05 * t + out * 0.025 * sin(t * 11 + x * 13), -0.9 * t) for t in depth] for x, y in edge]
            k.sheet("rock", wall)
        k.sheet("crack_light", [[(x, y, -0.62) for y in (y0 - 0.03, y1 + 0.03)] for (x, y0), (_, y1) in zip(right, left)])
        for (x, y0), (_, y1) in zip(np.vstack([(a + b) / 2 for a, b in zip(right, right[1:])] + list(right)),
                                    np.vstack([(a + b) / 2 for a, b in zip(left, left[1:])] + list(left))):
            for y, out in ((y0, -1), (y1, 1)):
                for _ in range(4):
                    s = k.rng.uniform(0.008, 0.026)
                    p.crust_lump(k, x + k.rng.normal(0, 0.05), y + out * (0.4 * s + abs(k.rng.normal(0, 0.022))), -0.003, s, 0.6)
        for i in range(9):                                                                          # splinters of the flags
            x, y0, wide = line[1 + i % (len(line) - 2)]
            with k.at(x + k.rng.uniform(-0.1, 0.1), y0 + (1 if i % 2 else -1) * (wide / 2 + 0.12), 0.012, k.rng.uniform(0, 6), k.rng.uniform(-0.2, 0.2)):
                s = k.rng.uniform(0.03, 0.08)
                k.plate("chapel_floor", [(-s, -s * 0.5), (s, -s * 0.4), (s * 0.3, s * 0.7)], -0.01, 0.015)


# x along the crack from the altar steps to the first pews, y across, and how wide it is there
CRACK = np.array([(-0.68, 0.02, 0.0), (-0.55, 0.09, 0.06), (-0.40, 0.00, 0.11), (-0.24, 0.10, 0.10), (-0.10, -0.03, 0.15), (0.08, 0.05, 0.13), (0.22, -0.09, 0.16),
                  (0.38, -0.02, 0.10), (0.52, -0.12, 0.08), (0.66, -0.06, 0.0)]) * (1, 1.6, 1.3)


def chapel_rose(k, w, d, h):
    """Round window of coloured glass in stone tracery: a spring that rises under stars."""
    edge = circle(0, h / 2, w / 2, 56)
    k.rim("sandstone", edge, [(-0.17, 0), (-0.17, 0.05), (-0.12, 0.08), (-0.05, 0.05), (0, 0.06), (0.03, -0.02), (0.03, -0.20)])
    k.card("scene:rose", w / 2, 0, -w / 2, h, -windows.REVEAL)
    for a in np.arange(16) * pi / 8:
        k.tube("sandstone", [(cos(a) * w * 0.36, -0.15, h / 2 + sin(a) * w * 0.36), (cos(a) * w * 0.5, -0.15, h / 2 + sin(a) * w * 0.5)], 0.020, 8)
    k.rim("sandstone", circle(0, h / 2, w * 0.375, 48), [(0, -0.17), (0, -0.12), (0.03, -0.12), (0.03, -0.17)])
    for _ in range(50):
        a = k.rng.normal(-pi / 2, 0.75)
        k.ball("snow", (cos(a) * w * 0.48, -0.08, h / 2 + sin(a) * w * 0.48), k.rng.uniform(0.02, 0.06), 0.4, 3, 7)


# ---------------------------------------------------------------------------------------------------------- tower

def short_bed(k, w, d, h):
    """A child's bed of 1.4 m, made to the last corner; the head is at -x. At its foot a trunk, and on that a folded blanket."""
    a, b = -w / 2, w / 2 - 0.68                                                                       # the bed itself
    for x, tall in ((a + 0.03, 1.0), (b - 0.03, 0.78)):
        for y in (0.05, d - 0.05):
            k.tube("paint_cream", [(x, y, 0), (x, y, tall)], 0.018, 10)
            k.ball("brass", (x, y, tall + 0.02), 0.028, n=10)
        k.tube("paint_cream", [(x, 0.05, tall - 0.05), (x, d - 0.05, tall - 0.05)], 0.014, 8)
        k.tube("paint_cream", [(x, 0.05, 0.36), (x, d - 0.05, 0.36)], 0.014, 8)
        for y in np.linspace(0.20, d - 0.20, 6):
            k.tube("paint_cream", [(x, y, 0.36), (x, y, tall - 0.05)], 0.007, 7)
    k.box("paint_cream", (a, 0.04, 0.26), (b, d - 0.04, 0.32), 0.01)
    k.cushion("sheet_white", (a + 0.05, 0.05, 0.30), (b - 0.05, d - 0.05, h - 0.03), 11, n=14)
    u, v = np.meshgrid(np.linspace(a + 0.46, b - 0.05, 40), np.linspace(-0.26, d + 0.26, 60), indexing="ij")
    side = np.maximum(np.maximum(0.05 - v, v - d + 0.05), 0)
    k.sheet("wool_grey", np.stack([u, np.clip(v, 0.045, d - 0.045) - np.sign(d / 2 - v) * np.minimum(side, 0.012),
                                   h - 0.012 + 0.002 * np.sin(u * 13) - side * 0.95], -1))
    k.sheet("sheet_white", [[(x, y, h - 0.004 + 0.004 * sin(y * 7)) for y in np.linspace(0.05, d - 0.05, 12)] for x in (a + 0.44, a + 0.55, a + 0.62)])
    k.cushion("sheet_white", (a + 0.09, 0.18, h - 0.06), (a + 0.42, d - 0.18, h + 0.09), 3.4, 0.01, 14)
    k.box("leather_black", (b + 0.03, 0.12, 0), (w / 2, d - 0.12, h - 0.13), 0.02)                      # trunk and blanket, together 0.55 high
    for y in (0.30, d - 0.30):
        k.box("leather_tan", (b + 0.026, y - 0.025, 0), (w / 2 + 0.004, y + 0.025, h - 0.125), 0.004)
    for x in (b + 0.03, w / 2):
        for y in (0.12, d - 0.12):
            k.ball("brass", (x, y, h - 0.14), 0.024, n=8)
    q.folded(k, "wool_blue", (b + w / 2) / 2 + 0.015, d / 2, h - 0.13, 0.56, 0.66, 3, 0.0433)
    olivia_bowl(k, 0.50, d + 0.22, 0.040, 1.5)                                                              # full, every day
    for s in (0, 1):                                                                                    # his slippers, side by side
        x = -0.10 + 0.19 * s
        k.cushion("wool_grey", (x, d - 0.06, 0), (x + 0.16, d + 0.36, 0.035), 3)
        k.cushion("wool_grey", (x - 0.005, d + 0.14, 0.01), (x + 0.165, d + 0.36, 0.11), 2.6)


def shoe_rows(k, w, d, h):
    """Forty-one pairs in four rows, by size, dry and polished, on strips of linen."""
    mats = ("leather", "leather_black", "leather_tan", "piano", "sealing_wax", "silver", "leather_black", "leather", "velvet_green", "leather_tan", "ivory")
    kinds = ("oxford", "pump", "oxford", "boot", "pump", "pump", "oxford", "boot", "pump", "oxford", "pump")
    counts, n = (11, 10, 10, 10), 0
    for row, count in enumerate(counts):
        y = 0.20 + row * (d - 0.36) / 3
        k.sheet("linen", [[(x, y + dy, 0.004 + 0.001 * sin(x * 30)) for dy in (-0.165, 0.165)] for x in np.linspace(-w / 2, w / 2, 60)])
        for i in range(count):
            x = -w / 2 + 0.12 + i * (w - 0.24) / (count - 1)
            size, pick = 0.72 + 0.115 * row + 0.004 * i, (n * 7 + row * 3) % len(mats)
            for s in (-1, 1):
                q.shoe(k, mats[pick], x + s * 0.043 * size ** 0.5, y, 0.005, k.rng.uniform(-0.03, 0.03), kinds[pick], size)
            n += 1


def cobbler_bench(k, w, d, h):
    """Low bench: brushes, rags, polish, one shoe on the last, and a list in large careful letters."""
    k.box("board", (-w / 2, 0, h - 0.05), (w / 2, d, h), 0.012)
    for x in (-w / 2 + 0.10, w / 2 - 0.10):
        for y in (0.10, d - 0.10):
            k.box("board", (x - 0.04, y - 0.04, 0), (x + 0.04, y + 0.04, h - 0.05), 0.008)
    k.box("board", (-w / 2 + 0.06, 0.08, 0.18), (w / 2 - 0.06, d - 0.08, 0.205), 0.006)
    for i, x in enumerate((-0.55, -0.32, -0.08, 0.18, 0.45)):
        if i % 2:
            k.box("oak", (x - 0.10, 0.18, 0.205), (x + 0.10, 0.48, 0.34), 0.008)
        else:
            q.shoe(k, "leather", x - 0.05, 0.34, 0.205, 0.2)
            q.shoe(k, "leather", x + 0.05, 0.34, 0.205, 0.05)
    with k.at(-0.10, 0.54, h + 0.001, 0.08):                                                          # the list
        k.box("paper", (-0.10, -0.14, 0), (0.10, 0.14, 0.002), 0.0)
        for i in range(7):
            k.box("ink", (0.08 - k.rng.uniform(0.09, 0.15), 0.10 - 0.034 * i, 0.002), (0.08, 0.108 - 0.034 * i, 0.0026), 0.0)
    k.lathe("black_iron", [(0.07, 0), (0.06, 0.02), (0.018, 0.035), (0.018, 0.14)], -0.71, 0.18, h, 16)                          # iron last with a shoe on it
    with k.at(-0.71, 0.21, h + 0.235, 0.4, 0.0, pi):
        q.shoe(k, "sealing_wax", 0, 0, 0, 0, "pump", 1.0)
    for x, y, turn in ((-0.28, 0.17, 0.3), (0.32, 0.60, 1.4), (0.02, 0.14, -0.2)):                                                # brushes
        with k.at(x, y, h, turn):
            k.box("oak", (-0.085, -0.027, 0.022), (0.085, 0.027, 0.045), 0.010)
            k.box("leather_black", (-0.078, -0.022, 0.0), (0.078, 0.022, 0.024), 0.002)
    for i, (x, mat) in enumerate(((0.70, "case_teal"), (0.74, "enamel_red"), (0.71, "ink"))):
        k.lathe(mat, [(0, 0), (0.038, 0), (0.038, 0.022), (0, 0.023)], x, 0.18 + 0.085 * i, h, 20)
    k.field("linen", 0.24, 0.05, 0.46, 0.20, lambda x, y: h + 0.012 * (1 + np.sin(x * 40 + y * 13) * np.cos(y * 45)) + 0.002, 0.015)


def storm_lantern(k, w, d, h):
    with k.at(0, d / 2):
        k.lathe("black_iron", [(0, 0), (0.075, 0), (0.08, 0.02), (0.07, 0.05), (0.035, 0.065), (0.045, 0.075)], n=24)
        k.lathe("glass", [(0.042, 0.075), (0.060, 0.12), (0.052, 0.18), (0.036, 0.21)], n=24)
        k.lathe("flame", [(0, 0), (0.012, 0.018), (0.010, 0.036), (0, 0.075)], 0, 0, 0.09, 10)
        k.lathe("black_iron", [(0.038, 0.208), (0.045, 0.22), (0.030, 0.245), (0.035, 0.26), (0, 0.275)], n=20)
        for s in (-1, 1):
            k.tube("black_iron", [(s * 0.055, 0, 0.05), (s * 0.085, 0, 0.12), (s * 0.075, 0, 0.21), (s * 0.03, 0, 0.255)], 0.006, 7, 5)
        k.tube("black_iron", [(-0.075, 0, 0.21), (-0.06, 0.05, 0.31), (0, 0.07, h), (0.06, 0.05, 0.31), (0.075, 0, 0.21)], 0.003, 5, 6)


def tower_bell(k, w, d, h):
    """The big bell in its oak yoke; its clapper is wrapped in a towel."""
    r = w / 2
    with k.at(0, d / 2):
        shape = [(r * 0.86, 0.02), (r, 0.0), (r * 0.985, 0.06), (r * 0.86, 0.22), (r * 0.72, 0.48), (r * 0.62, 0.82), (r * 0.57, 1.02), (r * 0.44, 1.16),
                 (r * 0.18, 1.22), (0, 1.23)]
        k.lathe("bronze", shape, n=72)
        k.lathe("bronze", [(r * 0.54, 1.0), (r * 0.60, 0.80), (r * 0.70, 0.46), (r * 0.83, 0.20), (r * 0.86, 0.02)], n=72)
        for z, wide in ((0.10, 0.955), (0.14, 0.925), (0.90, 0.605), (0.96, 0.59)):
            k.tube("bronze", [(r * wide * cos(a), r * wide * sin(a), z) for a in np.linspace(0, 2 * pi, 73)], 0.013, 7)
        for i, letter in enumerate("NEBELQUELL MDCCCXCI "):
            if letter == " ":
                continue
            a = pi / 2 - 0.5 - i * 2 * pi / 20
            with k.at(r * 0.598 * cos(a), r * 0.598 * sin(a), 0.905 - 0.04, a - pi / 2):
                text(k, "bronze", letter, 0.052, 0, 0.004, 0.0, "caps", 0.008)
        k.tube("black_iron", [(0, 0, 1.0), (0.04, 0.02, 0.05)], 0.022, 10)
        k.ball("sheet_white", (0.045, 0.02, -0.02), (0.13, 0.13, 0.15), 0.22, 4, 16)                    # the towel, tied with string
        for z in (0.06, 0.10):
            k.tube("canvas", [(0.045 + 0.085 * cos(a), 0.02 + 0.085 * sin(a), z) for a in np.linspace(0, 2 * pi, 21)], 0.007, 6)
        k.sheet("sheet_white", [[(0.045 + 0.10 * s + 0.02 * t, 0.12 + 0.01 * sin(9 * t), -0.10 - 0.20 * t) for t in np.linspace(0, 1, 6)] for s in np.linspace(-0.6, 0.6, 7)])
        k.box("oak", (-0.98, -0.12, 1.22), (0.98, 0.12, 1.50), 0.02)                                    # yoke, straps, bearings
        for x in (-0.28, 0.28):
            k.box("black_iron", (x - 0.03, -0.128, 1.10), (x + 0.03, 0.128, 1.53), 0.006)
        for s in (-1, 1):
            k.tube("steel", [(s * 0.95, 0, 1.36), (s * 1.14, 0, 1.36)], 0.035, 12)
        for _ in range(30):
            a = k.rng.uniform(0, 2 * pi)
            k.lathe("glass", [(0, -k.rng.uniform(0.05, 0.22)), (0.011, 0), (0, 0.005)], r * 0.985 * cos(a), r * 0.985 * sin(a), 0.01, 6)
        k.field("snow", -0.96, -0.11, 0.96, 0.11, lambda x, y: 1.50 + 0.05 * np.clip(1 - np.abs(y) / 0.11, 0, 1) ** 0.5 * (0.6 + 0.4 * np.sin(x * 6)), 0.03)


def belfry_arch(k, w, d, h):
    """Opening without glass: storm and night behind it, two louvres left, snow blown over the sill."""
    windows._outside(k, w, h)
    edge = arch(-w / 2, 0, w / 2, h, w * 0.42, 26)
    k.rim("ashlar", edge, [(-0.20, -0.01), (-0.20, 0.035), (-0.03, 0.05), (0, 0.03), (0.0, -0.32)])
    n = 9
    for i in range(1, n):                                                                           # joints between the stones of the arch
        a = pi * i / n
        k.tube("grout", [((w / 2 + 0.02) * cos(a), 0.046, h - w * 0.42 + (w * 0.42 + 0.02) * sin(a)), ((w / 2 + 0.19) * cos(a), 0.038, h - w * 0.42
                                                                                                  + (w * 0.42 + 0.19) * sin(a))], 0.006, 5)
    for z, lean, x0, x1 in ((h - 0.50, 0.5, -0.42, 0.42), (h - 0.78, 0.55, -0.48, 0.30), (h - 1.10, 0.9, -0.48, 0.05)):
        with k.at(0, -0.20, z, lean=lean, roll=0.0 if x1 > 0.1 else 0.22):
            k.box("board", (x0 * w, -0.09, -0.012), (x1 * w, 0.09, 0.012), 0.005)
    for s in (-1, 1):
        k.box("board", (s * (w / 2 - 0.0), -0.27, h * 0.42), (s * (w / 2 - 0.05), -0.13, h - w * 0.40), 0.006)
    k.box("ashlar", (-w / 2 - 0.12, -0.33, -0.12), (w / 2 + 0.12, 0.10, 0.0), 0.02)

    def height(x, y):
        n = fbm(np.stack([x.ravel() * 2.2, y.ravel() * 2.2, 0 * x.ravel()], 1), 4, 6).reshape(x.shape)
        return 0.17 * (0.55 + 0.9 * np.abs(x / (w / 2)) ** 1.5 * 0.6 + 0.5 * n) * np.clip((0.115 - y) / 0.16, 0, 1) ** 0.5
    k.field("snow", -w / 2 - 0.02, -0.34, w / 2 + 0.02, 0.115, height, 0.025)
    for _ in range(int(16 * w)):
        a = k.rng.uniform(0.25, pi - 0.25)
        k.lathe("glass", [(0, -k.rng.uniform(0.10, 0.42)), (0.017, 0), (0, 0.008)], w / 2 * cos(a), k.rng.uniform(-0.24, 0.0), h - w * 0.42 + w * 0.42 * sin(a), 7)
