"""Below the house: the laundry and the wine cellar."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
from bl import text
from meshlib import arch, circle, fbm, rect


# ------------------------------------------------------------------------------------------------------- laundry

def hanging_sheet(k, w, d, h):
    """Bed sheet over a line at 1.84 m, stiff, its hem 35 cm above the floor."""
    low, line = 0.35, h - 0.01
    phase = k.rng.uniform(0, 6)
    u, v = np.meshgrid(np.linspace(-1, 1, 120), np.linspace(0, 1, 60), indexing="ij")
    grip = 0.35 + 0.65 * (1 - v) ** 0.6
    wave = (0.046 * np.sin(u * 8.5 + phase + 1.3 * np.sin(v * 2.4)) + 0.018 * np.sin(u * 19 + v * 3 + phase) + 0.012 * np.sin(v * 9 + u * 4)
            + 0.007 * np.sin(u * 41 - v * 17))
    drop = 0.085 * np.abs(np.sin((u + 1) * pi * 3)) * v ** 5                                          # sags between the pegs
    hem = (0.050 * np.sin(u * 3.4 + phase) + 0.022 * np.sin(u * 13 + phase)) * (1 - v) ** 3
    k.sheet("sheet_hung", np.stack([u * (w / 2 - 0.03) + 0.012 * np.sin(v * 8 + phase), d / 2 + wave * grip, low + hem + (line - low) * v - drop], -1), image=True)
    back = np.linspace(0, 1, 9)
    k.sheet("sheet_hung", np.stack([np.stack([u[:, 0] * (w / 2 - 0.03), d / 2 - 0.012 - 0.004 * t + 0.5 * wave[:, -1], line - 0.13 * t - drop[:, -1]], -1) for t in back], 1),
            image=True)
    for i, x in enumerate(np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 7)):
        for s in (-1, 1):
            k.box("pine", (x - 0.006, d / 2 + s * 0.012 - 0.006, line - 0.055), (x + 0.006, d / 2 + s * 0.012 + 0.006, line + 0.045), 0.002)
        k.tube("steel", [(x - 0.008, d / 2 - 0.018, line), (x - 0.008, d / 2 + 0.018, line)], 0.003, 5)


def washing_line(k, w, d, h):
    """Rope from wall to wall with a few pegs left on it."""
    y = d / 2
    t = np.linspace(-w / 2, w / 2, 90)
    k.tube("canvas", np.stack([t, 0 * t + y, 0.004 - 0.05 * np.clip(1 - (np.abs(t) - 4.4) ** 2 / 1.2, 0, 1) * (np.abs(t) > 3.2)], 1), 0.006, 6)
    for s in (-1, 1):
        k.tube("rust", [(s * w / 2, y, 0.004), (s * (w / 2 - 0.05), y, 0.004), (s * (w / 2 - 0.065), y, 0.024), (s * (w / 2 - 0.05), y, 0.035)], 0.007, 7, 4)
        k.lathe("rust", [(0, 0), (0.03, 0), (0.03, 0.006)], s * w / 2, y, 0.0, 12)
    for x in (-4.7, -3.6, 0.2, 0.42, 4.1, 4.9):
        k.box("pine", (x - 0.006, y - 0.016, -0.05), (x + 0.006, y + 0.016, 0.05), 0.003)


def _robe(k, x, y, z, wide, long, yaw=0.0, mat="sheet_white"):
    """Bath robe hanging or lying in folds, from its collar down."""
    with k.at(x, y, z, yaw):
        a, t = np.meshgrid(np.linspace(0, 2 * pi, 60), np.linspace(0, 1, 14), indexing="ij")
        spread = 0.35 + 0.65 * np.clip(t * 4, 0, 1) ** 0.6
        k.sheet(mat, np.stack([np.cos(a) * wide / 2 * spread, np.sin(a) * 0.05 * (1 + 0.5 * np.sin(a * 7) * t), -long * t], -1))


def wash_copper(k, w, d, h):
    """Kettle in a block of glazed brick, a fire under it, robes on the boil since 1962."""
    k.box("grout", (-w / 2 + 0.01, 0, 0), (w / 2 - 0.01, d - 0.03, h - 0.08), 0.0)
    for cx, cy, turn, long in ((0, d - 0.03, 0, w), (-w / 2, d / 2 - 0.015, pi / 2, d - 0.03), (w / 2, d / 2 - 0.015, -pi / 2, d - 0.03)):
        with k.at(cx, cy, 0, turn):
            i, j = (a.ravel() for a in np.meshgrid(np.arange(int(long / 0.235) + 1), np.arange(13)))
            x0 = -long / 2 - 0.1175 * (j % 2) + i * 0.235
            lo = np.stack([np.maximum(x0, -long / 2) + 0.003, 0 * x0 - 0.01, j * 0.081 + 0.003], 1)
            hi = np.stack([np.minimum(x0 + 0.235, long / 2) - 0.003, 0 * x0 + 0.03, j * 0.081 + 0.078], 1)
            door = (turn == 0) & (np.abs((lo + hi)[:, 0] / 2) < 0.30) & (hi[:, 2] > 0.20) & (lo[:, 2] < 0.66)
            keep = (hi[:, 0] - lo[:, 0] > 0.03) & ~door & (k.rng.random(len(i)) > 0.01)
            k.box("tile_white", lo[keep], hi[keep], 0.006)
    k.box("black_iron", (-0.30, d - 0.06, 0.16), (0.30, d - 0.005, 0.70), 0.012)
    k.box("black_iron", (-0.21, d - 0.01, 0.34), (0.21, d + 0.018, 0.63), 0.014)                          # fire door over the ash door
    p.panel(k, "black_iron", -0.19, 0.36, 0.19, 0.61, d + 0.018, 0.006, 0.02)
    for z in (0.42, 0.46, 0.50, 0.54):
        k.box("embers", (-0.13, d + 0.016, z), (0.13, d + 0.0245, z + 0.016), 0.001)
    k.box("black_iron", (-0.21, d - 0.012, 0.19), (0.21, d + 0.012, 0.31), 0.01)
    k.box("embers", (-0.17, d + 0.010, 0.215), (0.17, d + 0.0135, 0.235), 0.001)
    k.tube("steel", [(-0.17, d + 0.02, 0.485), (-0.17, d + 0.07, 0.485), (-0.17, d + 0.07, 0.42)], 0.010, 8, 4)
    # rim, kettle, grey water, robes, a lid pushed half off
    cy, r = d / 2, 0.52
    hole = circle(0, cy, r, 48)
    ring = np.array([(np.clip(0.75 * w * cos(a) * 1.3, -w / 2, w / 2), np.clip(cy + 0.75 * d * sin(a) * 1.3, 0, d)) for a in np.linspace(0, 2 * pi, 48, endpoint=False)])
    for z in (h - 0.08, h - 0.012):
        k.sheet("marble", np.stack([np.insert(np.vstack([hole, hole[:1]]), 2, z, 1), np.insert(np.vstack([ring, ring[:1]]), 2, z, 1)]))
    k.box("marble", (-w / 2, d - 0.012, h - 0.08), (w / 2, d + 0.005, h - 0.010), 0.004)
    for s in (-1, 1):
        k.box("marble", (s * w / 2 - 0.006, 0, h - 0.08), (s * w / 2 + 0.006, d, h - 0.010), 0.004)
    k.lathe("copper", [(0, h - 0.62), (r * 0.7, h - 0.52), (r * 0.97, h - 0.25), (r, h - 0.02), (r + 0.045, h - 0.004), (r + 0.05, h + 0.008), (r + 0.005, h + 0.010),
                       (r - 0.012, h - 0.02)][::-1], 0, cy, 0, 56)
    k.lathe("murk", [(0, h - 0.13), (r - 0.012, h - 0.13)][::-1], 0, cy, 0, 40)
    for i in range(6):
        a = i * 1.1 + 0.4
        k.ball("sheet_white", (0.27 * cos(a), cy + 0.27 * sin(a), h - 0.135), (0.17, 0.12, 0.055), 0.55, 3.2, 14)
    with k.at(-0.30, cy - 0.16, h + 0.012, 0.3, 0.0, 0.05):
        k.lathe("pine", [(0, 0), (r + 0.03, 0), (r + 0.03, 0.028), (0, 0.028)], n=48, arc=pi)
        k.box("pine", (-0.35, 0.16, 0.028), (0.35, 0.22, 0.055), 0.006)
    k.tube("pine", [(0.45, cy + 0.30, h - 0.05), (0.18, cy - 0.1, h + 0.42)], 0.020, 10)                      # stirring pole


def mangle(k, w, d, h):
    """Iron, two rollers, a robe half way through. A table for what comes out."""
    for x in (-0.86, 0.38):
        k.box("paint_green", (x - 0.045, 0.28, 0.06), (x + 0.045, 0.40, h - 0.12), 0.015)
        k.box("paint_green", (x - 0.045, 0.62, 0.06), (x + 0.045, 0.74, h - 0.12), 0.015)
        k.box("paint_green", (x - 0.05, 0.12, 0.0), (x + 0.05, 0.92, 0.08), 0.02)
        with k.at(x, 0.51, 0, pi / 2):
            k.rim("paint_green", arch(-0.23, h - 0.45, 0.23, h - 0.04, 0.20, 16), [(0, -0.045), (0, 0.045), (0.10, 0.045), (0.10, -0.045)])
        k.tube("steel", [(x, 0.51, h - 0.10), (x, 0.51, h + 0.05)], 0.018, 10)                             # pressure screws
        with k.at(x, 0.51, h + 0.05):
            k.tube("steel", [(-0.10, 0, 0), (0.10, 0, 0)], 0.011, 8)
            for s in (-1, 1):
                k.ball("steel", (s * 0.10, 0, 0), 0.020, n=8)
    for z, r in ((0.86, 0.125), (1.115, 0.125)):
        k.tube("pine", [(-0.80, 0.51, z), (0.32, 0.51, z)], r, 32)
        for x in (-0.80, 0.32):
            k.tube("black_iron", [(x - 0.02, 0.51, z), (x + 0.02, 0.51, z)], r + 0.006, 28)
    p.wheel(k, "paint_red", 0.52, 0.51, 0.98, 0.36, 0.018, 6)                                              # flywheel and cogs
    k.tube("oak", [(0.53, 0.75, 1.24), (0.68, 0.75, 1.24)], 0.020, 10)
    for z, r in ((0.86, 0.12), (1.115, 0.12)):
        k.tube("black_iron", [(-0.945, 0.51, z), (-0.91, 0.51, z)], r, 24)
        for a in np.linspace(0, 2 * pi, 18, endpoint=False):
            k.box("black_iron", (-0.945, 0.51 + (r + 0.008) * cos(a) - 0.012, z + (r + 0.008) * sin(a) - 0.012),
                  (-0.91, 0.51 + (r + 0.008) * cos(a) + 0.012, z + (r + 0.008) * sin(a) + 0.012), 0.004)
    # feed board, robe, and the sleeve that comes towards the viewer
    k.box("pine", (-0.80, 0.66, 0.955), (0.32, 1.02, 0.978), 0.006)
    t = np.linspace(0, 1, 30)
    path = np.stack([np.interp(t, (0, 0.16, 0.45, 0.62, 1), (0.12, 0.30, 0.51, 0.74, 1.055)), np.interp(t, (0, 0.16, 0.45, 0.62, 0.93, 1),
                                                                                                  (0.55, 0.92, 0.987, 0.99, 0.985, 0.80))], 1)
    k.sheet("sheet_white", [[(x * (1 + 0.10 * tt), y, z + 0.012 * sin(x * 26 + tt * 6) * (tt > 0.5) * min(1, (tt - 0.5) * 6) + 0.003) for (y, z), tt in zip(path, t)]
                            for x in np.linspace(-0.40, 0.12, 40)])
    k.tube("sheet_white", [(0.10, 0.80, 1.0), (0.24, 0.92, 1.0), (0.27, 1.03, 0.97), (0.265, 1.06, 0.74)], [0.055, 0.05, 0.045, 0.05], 12, 6)
    k.box("enamel", (-0.74, 0.76, 1.262), (-0.26, 0.775, 1.40), 0.004)                                      # the sign, and what was scratched under it
    for x in (-0.70, -0.30):
        k.tube("steel", [(x, 0.765, 1.20), (x, 0.765, 1.27)], 0.006, 6)
    text(k, "sealing_wax", "FINGER WEG!", 0.045, -0.50, 0.7752, 1.338, "sans", 0.0008)
    text(k, "ink", "zu spät", 0.034, -0.52, 0.7752, 1.282, "hand", 0.0008)
    # table on the left: its top is exactly 0.90 high
    k.box("pine", (0.60, 0.50, 0.87), (w / 2, d - 0.04, 0.90), 0.006)
    for x in (0.65, w / 2 - 0.05):
        for y in (0.55, d - 0.09):
            k.box("pine", (x - 0.025, y - 0.025, 0), (x + 0.025, y + 0.025, 0.87), 0.005)
    q.folded(k, "sheet_white", 0.85, 0.60, 0.90, 0.24, 0.16, 3)
    p.crust_patch(k, -0.9, 0.1, 0.3, 0.9, 0.0, 0.9, 0.05)


def ironing_table(k, w, d, h):
    """Padded table with three flat irons, robes in a pile and the washing book, open."""
    for x in (-w / 2 + 0.12, w / 2 - 0.12):
        for y in (0.10, d - 0.10):
            p.leg(k, "pine", x, y, h - 0.09, 0.035)
    k.box("pine", (-w / 2 + 0.05, 0.05, h - 0.13), (w / 2 - 0.05, d - 0.05, h - 0.06), 0.006)
    k.box("pine", (-w / 2 + 0.08, 0.10, 0.20), (w / 2 - 0.08, d - 0.10, 0.225), 0.006)
    k.cushion("linen", (-w / 2, 0, h - 0.07), (w / 2, d, h), 14, n=20)
    k.sheet("wool_cream", [[(x, y, h - 0.0008 + 0.0006 * sin(x * 9)) for y in np.linspace(0.08, d - 0.08, 6)] for x in np.linspace(-1.02, 0.12, 30)])
    for x, y, turn, stands in ((-0.52, 0.30, 0.5, 0), (-0.33, 0.24, 0.2, 1), (0.02, 0.25, -0.3, 1)):               # flat irons
        with k.at(x, y, h, turn, -pi / 2 + 0.12 if stands else 0.0):
            with k.at(0, 0.065 if stands else 0, 0.0):
                k.plate("iron", [(-0.045, -0.06), (0.045, -0.06), (0.045, 0.02), (0.020, 0.09), (0, 0.105), (-0.020, 0.09), (-0.045, 0.02)], 0, 0.038)
                k.tube("black_iron", [(0, -0.045, 0.035), (0, -0.04, 0.085), (0, 0.045, 0.085), (0, 0.05, 0.035)], 0.007, 8, 4)
                k.tube("oak", [(0, -0.040, 0.087), (0, 0.045, 0.087)], 0.014, 10)
    top = q.folded(k, "sheet_white", 0.90, 0.40, h, 0.42, 0.50, 7, 0.045)
    k.tube("wool_blue", [(0.70, 0.30, top - 0.02), (0.9, 0.42, top + 0.012), (1.09, 0.50, top - 0.02)], 0.010, 7, 6)
    q.folded(k, "sheet_white", -1.03, 0.22, h, 0.24, 0.28, 3)
    with k.at(0.40, 0.52, h, 0.05):                                                                            # the washing book
        k.box("leather_black", (-0.19, -0.13, 0), (0.19, 0.13, 0.008), 0.003)
        for s in (-1, 1):
            k.box("paper", (s * 0.182, -0.122, 0.006), (s * 0.003, 0.122, 0.018), 0.004)
            q.flat_card(k, "picture:letter", s * 0.093, 0, 0.0185, 0.165, 0.235)
        k.tube("case_mustard", [(-0.02, 0.09, 0.023), (0.13, 0.05, 0.023)], 0.0036, 6)
    for i, x in enumerate((-0.7, 0.1, 0.75)):
        q.folded(k, "sheet_white" if i != 1 else "linen", x, d / 2, 0.225, 0.5, 0.45, 4 + i, 0.045)
    k.lathe("enamel", [(0, 0), (0.05, 0), (0.06, 0.12), (0.062, 0.125)], 0.17, 0.20, h, 20)                      # sprinkling bowl


def linen_shelf(k, w, d, h):
    levels = (0.10, 0.56, 1.02, 1.48)
    for x in (-w / 2 + 0.03, 0.0, w / 2 - 0.03):
        for y in (0.03, d - 0.03):
            k.box("pine", (x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, h), 0.005)
    for z in (*levels, h - 0.03):
        k.box("pine", (-w / 2, 0, z - 0.028), (w / 2, d, z), 0.005)
    for level, z in enumerate(levels):
        for i, x in enumerate(np.linspace(-w / 2 + 0.27, w / 2 - 0.27, 5)):
            if abs(x) < 0.06 or (level, i) in ((0, 1), (2, 3)):
                continue
            mat = ("sheet_white", "linen", "sheet_white", "wool_grey")[(level * 2 + i) % 4]
            q.folded(k, mat, x + (0.05 if x < 0 else -0.05), d / 2 + 0.02, z, 0.40, 0.46, k.rng.integers(5, 9), 0.042)
    p.jar(k, 0.42, 0.3, 1.02, 0.2, 0.06, "enamel", "steel")
    for i in range(3):
        k.box("paper", (-0.70 + 0.16 * i, 0.15, h), (-0.57 + 0.16 * i, 0.45, h + 0.17), 0.006)                 # washing powder
        k.box("enamel_red", (-0.70 + 0.16 * i, 0.4501, h + 0.05), (-0.57 + 0.16 * i, 0.4515, h + 0.12), 0.0)
    k.lathe("steel", [(0, 0), (0.17, 0), (0.21, 0.22), (0.215, 0.225), (0.205, 0.22)], 0.45, 0.30, h, 30)          # zinc tub


def linen_baskets(k, w, d, h):
    """Two laundry baskets: the one on the right is shut, its lid 0.75 high; the other one overflows."""
    def basket(cx, top):
        a = np.linspace(0, 2 * pi, 60)
        shape = lambda t: np.sign(t) * np.abs(t) ** 0.6
        rows = [np.stack([cx + (0.36 + 0.09 * t) * shape(np.cos(a)), d / 2 + (0.33 + 0.08 * t) * shape(np.sin(a)), 0 * a + 0.02 + (top - 0.02) * t], 1)
                for t in np.linspace(0, 1, 12)]
        k.sheet("wicker", np.array(rows))
        for i, row in enumerate(rows):
            k.tube("wicker", row, 0.017 if i in (0, 11) else 0.010, 6)
        for j in range(0, 60, 3):
            k.tube("wicker", [r[j] * (1, 1, 1) for r in rows], 0.008, 5)
        for s in (-1, 1):
            k.tube("canvas", [(cx + s * 0.44, d / 2 - 0.10, top - 0.08), (cx + s * 0.50, d / 2, top - 0.05), (cx + s * 0.44, d / 2 + 0.10, top - 0.08)], 0.013, 8, 5)
    basket(-w / 2 + 0.48, h - 0.045)
    a, r = np.meshgrid(np.linspace(0, 2 * pi, 61), np.linspace(0, 1, 14), indexing="ij")
    shape = lambda t: np.sign(t) * np.abs(t) ** 0.6
    k.sheet("wicker", np.stack([-w / 2 + 0.48 + 0.46 * r * shape(np.cos(a)), d / 2 + 0.42 * r * shape(np.sin(a)), h - 0.028 * r ** 8], -1)[::-1])
    for s in (0.35, 0.62, 0.88, 1.0):
        t = np.linspace(0, 2 * pi, 49)
        k.tube("wicker", np.stack([-w / 2 + 0.48 + 0.46 * s * shape(np.cos(t)), d / 2 + 0.42 * s * shape(np.sin(t)), 0 * t + h - 0.010 - 0.022 * (s == 1.0)], 1),
               0.009 if s < 1 else 0.016, 6)
    basket(w / 2 - 0.50, 0.56)
    for _ in range(15):
        x, y = w / 2 - 0.50 + k.rng.normal(0, 0.16), d / 2 + k.rng.normal(0, 0.14)
        k.ball(k.rng.choice(["sheet_white", "sheet_white", "linen"]), (x, y, 0.55 + 0.08 * k.rng.random()), (0.20, 0.16, 0.10), 0.5, 3, 14)
    b, t = np.meshgrid(np.linspace(-0.16, 0.16, 20), np.linspace(0, 1, 16), indexing="ij")
    k.sheet("sheet_white", np.stack([w / 2 - 0.55 + b + 0.02 * np.sin(t * 9), d / 2 + 0.30 + 0.17 * np.sin(np.clip(t * 1.4, 0, 1) * pi / 2) + 0.012 * np.sin(b * 45),
                                     0.60 - 0.45 * np.clip(t - 0.25, 0, 1) ** 1.2], -1))


# --------------------------------------------------------------------------------------------------- wine cellar

def _cask(k, r, long, mat="cask_oak", bung=True, tap=False):
    """Lying cask, its axis along y from 0 to `long`, centred on the origin's x and z."""
    n = 26
    t = np.linspace(0, 1, 15)
    belly = r * (0.82 + 0.18 * np.sin(np.clip(0.12 + t * 0.76, 0, 1) * pi) ** 1.0)
    for i in range(n):                                                                                       # staves, each a colour of its own
        a = np.linspace(i, i + 1, 3) * 2 * pi / n + 0.004
        a[-1] -= 0.008
        k.sheet(mat, [[(b * cos(x), y * long, b * sin(x)) for y, b in zip(t, belly)] for x in a])
    for y0, s in ((0.03 * long, -1), (long - 0.03 * long, 1)):
        rim = np.interp(y0 / long, t, belly)
        for i in range(7):
            x0, x1 = -rim + 2 * rim * i / 7, -rim + 2 * rim * (i + 1) / 7
            top = [np.sqrt(max(rim ** 2 - x ** 2, 0)) for x in np.linspace(x0 + 0.002, x1 - 0.002, 7)]
            xs = np.linspace(x0 + 0.002, x1 - 0.002, 7)
            line = np.vstack([np.stack([xs, -np.array(top)], 1), np.stack([xs, np.array(top)], 1)[::-1]])
            k.slab(mat, line, y0 - 0.012, y0 + 0.012)
    for at, wide in ((0.02, 0.05), (0.17, 0.05), (0.30, 0.04), (0.70, 0.04), (0.83, 0.05), (0.98, 0.05)):
        b0, b1 = (np.interp(np.clip(at + e * wide * 0.5 / long, 0, 1), t, belly) for e in (-1, 1))
        a = np.linspace(0, 2 * pi, 49)
        y = at * long
        k.sheet("rust", [[(b * cos(x), y + e * wide / 2, b * sin(x)) for x in a] for e, b in ((-1, b0), (-1, b0 + 0.006), (1, b1 + 0.006), (1, b1))])
    if bung:
        k.tube("pine", [(0, long / 2, r - 0.01), (0, long / 2, r + 0.025)], 0.028, 10)
    if tap:
        k.tube("pine", [(0, long - 0.05, -r * 0.55), (0, long + 0.12, -r * 0.55)], [0.024, 0.018], 10)
        k.tube("pine", [(0, long + 0.08, -r * 0.55 - 0.03), (0, long + 0.08, -r * 0.55 + 0.06)], 0.012, 8)
        k.tube("pine", [(-0.035, long + 0.08, -r * 0.55 + 0.06), (0.035, long + 0.08, -r * 0.55 + 0.06)], 0.010, 8)


def wine_tuns(k, w, d, h):
    """Three great tuns with carved fronts: a bunch of grapes, a spring, a cable car."""
    k.box("oak", (-w / 2 + 0.05, 0.30, 0), (w / 2 - 0.05, 0.50, 0.16), 0.015)
    k.box("oak", (-w / 2 + 0.05, d - 0.36, 0), (w / 2 - 0.05, d - 0.16, 0.16), 0.015)
    r = 0.88
    for i in range(3):
        x, cz = (1 - i) * w / 3, 0.16 + r - 0.04
        with k.at(x, 0.10, cz):
            _cask(k, r, d - 0.24, tap=False)
        front = d - 0.14 - 0.03 * (d - 0.24)
        for s in (-1, 1):
            k.slab("oak", [(x + s * 0.42 - 0.12, 0.14), (x + s * 0.42 + 0.12, 0.14), (x + s * 0.42 + 0.10, 0.34), (x + s * 0.42 - 0.10, 0.40 - 0.05)], d - 0.36, d - 0.16)
        k.box("oak", (x - 0.60, front, cz - 0.42), (x + 0.60, front + 0.045, cz - 0.31), 0.012)                # beam across the head, and the little door
        k.slab("oak", arch(x - 0.16, cz - 0.72, x + 0.16, cz - 0.36, 0.12, 12), front, front + 0.055)
        k.tube("brass", [(x, front + 0.05, cz - 0.60), (x, front + 0.18, cz - 0.60), (x, front + 0.20, cz - 0.68)], [0.026, 0.020, 0.016], 10, 4)
        k.tube("brass", [(x, front + 0.12, cz - 0.60), (x, front + 0.12, cz - 0.53)], 0.010, 8)
        k.tube("brass", [(x - 0.04, front + 0.12, cz - 0.53), (x + 0.04, front + 0.12, cz - 0.53)], 0.009, 8)
        k.rim("oak", circle(x, cz + 0.17, 0.36, 40), [(0, front), (0, front + 0.035), (0.03, front + 0.045), (0.045, front + 0.012)])
        if i == 0:
            for row in range(5):
                for j in range(5 - row):
                    k.ball("cask_oak", (x + (j - (4 - row) / 2) * 0.072, front + 0.025, cz + 0.24 - row * 0.062), (0.038, 0.030, 0.038), n=9)
            for s in (-1, 1):
                k.ball("cask_oak", (x + s * 0.13, front + 0.018, cz + 0.35), (0.10, 0.018, 0.065), 0.45, 5, 12)
        elif i == 1:
            for j in range(5):
                a = (j - 2) * 0.36
                k.tube("cask_oak", [(x, front + 0.02, cz - 0.02), (x + 0.12 * sin(a), front + 0.03, cz + 0.26), (x + 0.27 * sin(a), front + 0.02, cz + 0.34 - 0.30 * abs(sin(a)))],
                       [0.024, 0.020, 0.010], 8, 6)
            for s in (-0.16, 0, 0.16):
                k.tube("cask_oak", [(x + s - 0.09, front + 0.02, cz - 0.05), (x + s, front + 0.025, cz - 0.02), (x + s + 0.09, front + 0.02, cz - 0.05)], 0.014, 7, 5)
        else:
            k.box("cask_oak", (x - 0.15, front, cz + 0.02), (x + 0.15, front + 0.04, cz + 0.22), 0.02)
            for a in (-0.09, 0.0, 0.09):
                k.box("oak", (x + a - 0.032, front + 0.03, cz + 0.10), (x + a + 0.032, front + 0.045, cz + 0.19), 0.004)
            k.tube("cask_oak", [(x, front + 0.02, cz + 0.22), (x + 0.02, front + 0.02, cz + 0.36)], 0.012, 7)
            k.tube("cask_oak", [(x + 0.30, front + 0.02, cz + 0.30), (x - 0.27, front + 0.02, cz + 0.42)], 0.010, 7)
        text(k, "white_letter", ("I", "II", "III")[i], 0.09, x - 0.56, front + 0.012, cz + 0.12, "serif", 0.002)
        text(k, "white_letter", ("1959", "1960", "1961")[i], 0.055, x + 0.55, front + 0.012, cz + 0.13, "serif", 0.002)
        for _ in range(26):                                                                                    # crust where it has leaked
            a = k.rng.normal(-pi / 2, 0.55)
            p.crust_lump(k, x + r * 0.86 * cos(a), front + 0.02, cz + r * 0.86 * sin(a), k.rng.uniform(0.015, 0.05), 0.9)
    p.crust_patch(k, -w / 2, d - 0.4, w / 2, d, 0.0, 1.4, 0.06)


def cask_stack(k, w, d, h):
    """Lying casks in a pyramid; on the left two that stand, the front one exactly 0.90 high."""
    r, long = 0.335, 0.98
    k.box("oak", (-w / 2 + 0.02, 0.24, 0), (0.70, 0.34, 0.09), 0.012)
    k.box("oak", (-w / 2 + 0.02, 0.86, 0), (0.70, 0.96, 0.09), 0.012)
    step = 2 * r + 0.012
    for row, count in enumerate((3, 2, 1)):
        for i in range(count):
            x = -w / 2 + r + 0.02 + (i + row / 2) * step
            with k.at(x, 0.08 + 0.02 * k.rng.random(), 0.09 + r - 0.03 + row * step * 0.866, roll=k.rng.uniform(0, 3)):
                _cask(k, r, long, bung=False)
    for y, tall in ((0.32, 0.90), (0.97, 0.90)):
        with k.at(1.07, y, tall, lean=-pi / 2):                                                                # stands on its head
            _cask(k, 0.315, tall, bung=False)
        k.lathe("cask_oak", [(0, tall - 0.004), (0.255, tall - 0.004)][::-1], 1.07, y, 0, 40)
    for x in (-1.32, 0.60):
        k.slab("oak", [(x - 0.10, 0.08), (x + 0.10, 0.08), (x, 0.22)], 0.86, 0.96)
    text(k, "white_letter", "Q", 0.16, -w / 2 + r + 0.02 + step / 2, 0.08 + long, 0.86, "serif", 0.003)
    p.crust_patch(k, -w / 2, 0.8, 0.7, d, 0.0, 0.9, 0.05)


def _bins(k, x0, x1, z0, z1, y, deep, full=0.86):
    """Crossed boards with bottles between them, their necks to the viewer."""
    size = 0.30
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    sx, sz = (x1 - x0) / nx, (z1 - z0) / nz
    turn = np.arctan2(sz, sx)
    long = np.hypot(sx, sz)
    for i in range(nx):
        for j in range(nz):
            cx, cz = x0 + (i + 0.5) * sx, z0 + (j + 0.5) * sz
            for s in (-1, 1):
                with k.at(cx, y, cz, roll=-s * turn):
                    k.box("pine", (-long / 2, -deep, -0.007), (long / 2, 0, 0.007), 0.002)
            for dx, dz in ((0, sz * 0.30), (0, -sz * 0.30), (sx * 0.30, 0), (-sx * 0.30, 0)):
                for ex, ez in ((-0.040, -0.012), (0.040, -0.012), (0.0, 0.046)):
                    if k.rng.random() > full:
                        continue
                    with k.at(cx + dx * 1.02 + ex * 0.9, y - 0.30, cz + dz * 1.02 + ez * 0.8, lean=-pi / 2):
                        k.lathe(k.rng.choice(["glass_green", "glass_green", "glass_amber"]), [(0.036, 0), (0.036, 0.17), (0.029, 0.20), (0.013, 0.225),
                                                                                              (0.013, 0.285), (0, 0.286)], n=10)
                        k.lathe(k.rng.choice(["sealing_wax", "ink", "gilt"]), [(0.0145, 0.245), (0.0145, 0.287), (0, 0.289)], n=9)


def bottle_bin(k, w, d, h):
    """Low rack with bottles on both sides and a broad board on top."""
    k.box("oak", (-w / 2, 0, h - 0.045), (w / 2, d, h), 0.012)
    k.box("oak", (-w / 2 + 0.02, 0.02, 0), (w / 2 - 0.02, d - 0.02, 0.09), 0.012)
    k.box("board", (-w / 2 + 0.03, d / 2 - 0.01, 0.09), (w / 2 - 0.03, d / 2 + 0.01, h - 0.045), 0.0)
    bays = 3
    for i in range(bays + 1):
        x = -w / 2 + 0.03 + i * (w - 0.06) / bays
        k.box("oak", (x - 0.028, 0.01, 0.08), (x + 0.028, d - 0.01, h - 0.04), 0.006)
    for i in range(bays):
        a, b = -w / 2 + 0.06 + i * (w - 0.06) / bays, -w / 2 + (i + 1) * (w - 0.06) / bays
        _bins(k, a, b, 0.09, h - 0.045, d - 0.02, 0.30)
        with k.at(0, 0, 0, pi):
            _bins(k, -b, -a, 0.09, h - 0.045, -0.02, 0.30)
    for x, y in ((-0.75, 0.3), (-0.66, 0.4), (0.9, 0.35)):
        p.bottle(k, x, y, h, 0.30, 0.037)
    k.box("pine", (0.15, 0.14, h), (0.62, 0.52, h + 0.17), 0.006)                                                # a case of wine
    text(k, "ink", "NEBELQUELL", 0.032, 0.385, 0.5201, h + 0.07, "caps", 0.0008)
    k.lathe("wax", [(0.03, 0), (0.014, 0.01), (0.012, 0.09), (0, 0.092)], -0.32, 0.44, h, 10)
    p.crust_patch(k, -w / 2, 0.05, -0.8, d - 0.05, h, 0.45, 0.04)


def bottle_rack(k, w, d, h):
    """Rack at the wall; in the middle a shelf 1.0 high on which things are put down."""
    for x in np.linspace(-w / 2 + 0.03, w / 2 - 0.03, 4):
        k.box("oak", (x - 0.03, 0, 0), (x + 0.03, d - 0.02, h), 0.006)
    for z in (0.06, 0.70, 1.0, 1.32, h - 0.02):
        k.box("oak", (-w / 2, 0, z - 0.035), (w / 2, d, z), 0.008)
    third = (w - 0.06) / 3
    for i in range(3):
        a, b = -w / 2 + 0.06 + i * third, -w / 2 + (i + 1) * third
        _bins(k, a, b, 0.06, 0.665, d - 0.04, 0.34, 0.82)
        _bins(k, a, b, 1.32, h - 0.055, d - 0.04, 0.34, 0.72)
        x = a + 0.06
        while x < b - 0.05:                                                                                       # low row under the shelf
            with k.at(x, 0.14, 0.742, lean=-pi / 2):
                k.lathe("glass_green", [(0.036, 0), (0.036, 0.17), (0.029, 0.20), (0.013, 0.225), (0.013, 0.285), (0, 0.286)], n=10)
            x += 0.082
    for x, tall in ((-1.12, 0.30), (-1.03, 0.27), (0.16, 0.30), (0.98, 0.29), (1.10, 0.24)):
        p.bottle(k, x, 0.26, 1.0, tall, 0.037, "glass_green" if tall > 0.27 else "glass_amber")
    q.goblet(k, -0.10, 0.36, 1.0, 0.15, 0.033)
    k.lathe("silver", [(0.02, 0), (0.05, 0.03), (0.055, 0.05)], 0.55, 0.30, 1.0, 18)
    k.lathe("wax", [(0.028, 0), (0.014, 0.008), (0.013, 0.07), (0, 0.072)], 0.40, 0.42, 1.0, 10)
    for x in (-0.86, 0.0, 0.86):
        k.box("enamel", (x - 0.06, d, 0.975), (x + 0.06, d + 0.004, 0.996), 0.001)


def sunken_corner(k, w, d, h):
    """The floor has given way. Mineral water has built a rim of white sinter round the hole; the water itself is live."""
    a = np.linspace(0, 1, 60)
    inner = 0.20
    # bottom: sunken flags on dark rubble
    k.field("rock", -w / 2 + 0.05, 0.05, w / 2 - 0.10, d - 0.10, lambda x, y: -0.62 + 0.62 * np.clip(np.maximum(np.abs(x) / (w / 2 - 0.12), np.abs(y - d / 2)
            / (d / 2 - 0.12)), 0, 1) ** 5 + 0.10 * fbm(np.stack([x.ravel() * 3, y.ravel() * 3, 0 * x.ravel()], 1), 4, 3).reshape(x.shape), 0.06)
    for _ in range(15):
        with k.at(k.rng.uniform(-w / 2 + 0.45, w / 2 - 0.5), k.rng.uniform(0.45, d - 0.5), k.rng.uniform(-0.46, -0.24), k.rng.uniform(0, 6), k.rng.uniform(-0.35, 0.35),
                  k.rng.uniform(-0.35, 0.35)):
            s, t = k.rng.uniform(0.16, 0.36), k.rng.uniform(0.5, 1)
            k.plate("flag", [(-s, -s * t), (s * 0.8, -s * t), (s, s * t * 0.7), (-s * 0.6, s * t)], -0.035, 0.035)
    # the rim, on the two open sides
    def ridge(points, out):
        points = np.asarray(points)
        n = fbm(np.insert(points * 2.5, 2, 0, 1), 4, 9)
        prof = ((-0.17, -0.22), (-0.11, 0.09), (-0.04, h - 0.035), (0.02, h - 0.02), (0.07, h * 0.62), (0.13, 0.03), (0.17, -0.02))
        k.sheet("crust", [[(x + out[0] * o * (0.75 + 0.6 * m), y + out[1] * o * (0.75 + 0.6 * m), z * (0.72 + 0.55 * m if z > 0 else 1)) for o, z in prof]
                          for (x, y), m in zip(points, n)])
        for (x, y), m in zip(points, n):
            for _ in range(5):
                o = k.rng.uniform(-0.12, 0.13)
                p.crust_lump(k, x + out[0] * o + k.rng.normal(0, 0.02), y + out[1] * o + k.rng.normal(0, 0.02), (h - 0.05) * (1 - abs(o) / 0.17) * (0.8 + 0.4 * m),
                             k.rng.uniform(0.018, 0.055), 0.7)
    ridge([(-w / 2 + (w - inner + 0.07) * t, d - inner / 2 - 0.01 + 0.03 * sin(t * 13)) for t in a], (0, 1))
    ridge([(w / 2 - inner / 2 - 0.01 + 0.03 * sin(t * 11), d * t) for t in a], (1, 0))
    for side in (0, 1):                                                                                          # and thin along the walls
        for t in np.linspace(0.02, 0.98, 46):
            x, y = (-w / 2 + 0.05 + k.rng.uniform(0, 0.10), d * t) if side else (-w / 2 + w * t, 0.05 + k.rng.uniform(0, 0.10))
            p.crust_lump(k, x, y, k.rng.uniform(0.02, 0.13), k.rng.uniform(0.03, 0.085), 0.8)
            if k.rng.random() < 0.4:
                p.crust_lump(k, x, y - 0.02, k.rng.uniform(0.15, 0.6), k.rng.uniform(0.015, 0.04), 0.8)
    with k.at(-0.28, 1.05, 0.02, 0.85, 0.24, 0.5):                                                                  # the drowned cask
        with k.at(0, -0.45, 0):
            _cask(k, 0.33, 0.9, bung=False)
    for _ in range(80):
        t = k.rng.uniform(0, 2 * pi)
        p.crust_lump(k, -0.28 + 0.50 * cos(t) * k.rng.uniform(0.75, 1.15), 1.05 + 0.46 * sin(t) * k.rng.uniform(0.75, 1.15), k.rng.uniform(0.05, 0.15), k.rng.uniform(0.02, 0.06), 0.6)


def tasting_table(k, w, d, h):
    """The end of a great cask on two trestles; four glasses, one bottle, somebody's notes."""
    a = np.linspace(0, 2 * pi, 72, endpoint=False)
    line = np.stack([w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.62, d / 2 + d / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.62], 1)
    for i in range(6):
        y0, y1 = d * i / 6 + 0.002, d * (i + 1) / 6 - 0.002
        part = line[(line[:, 1] >= y0) & (line[:, 1] <= y1)]
        edge = lambda y: w / 2 * (1 - abs((y - d / 2) / (d / 2)) ** (1 / 0.62 * 1.0)) ** 0.62 if abs(y - d / 2) < d / 2 else 0.12
        right = sorted([(edge(y), y) for y in np.linspace(y0, y1, 7)], key=lambda c: c[1])
        k.plate("cask_oak", [*right, *[(-x, y) for x, y in right[::-1]]], h - 0.055, h)
    band = np.vstack([line, line[:1]])
    k.sheet("rust", [np.insert(band * (1.0, 1.0), 2, z, 1) for z in (h - 0.05, h - 0.012)])
    for x in (-0.48, 0.48):
        k.box("oak", (x - 0.05, 0.10, h - 0.13), (x + 0.05, d - 0.10, h - 0.055), 0.008)
        for s in (-1, 1):
            for t in (-1, 1):
                k.tube("oak", [(x + t * 0.03, d / 2 + s * 0.20, h - 0.10), (x + t * 0.14, d / 2 + s * 0.33, 0)], 0.028, 8)
        k.box("oak", (x - 0.02, 0.18, 0.28), (x + 0.02, d - 0.18, 0.33), 0.004)
    for x, y, fill in ((-0.35, 0.62, "wine"), (-0.52, 0.42, None), (0.36, 0.66, "wine"), (-0.22, 0.24, None)):
        q.goblet(k, x, y, h, 0.17, 0.037, fill)
    p.bottle(k, -0.42, 0.22, h, 0.31, 0.038)
    p.papers(k, -0.12, 0.60, h, 1, 0.01, 0.15)
    k.tube("steel", [(0.28, 0.25, h + 0.006), (0.35, 0.21, h + 0.006)], 0.004, 6)                                       # corkscrew
    k.tube("oak", [(0.33, 0.17, h + 0.012), (0.37, 0.25, h + 0.012)], 0.011, 8)
    for _ in range(6):
        k.lathe("wax", [(0, 0), (k.rng.uniform(0.008, 0.02), 0), (0, 0.003)], 0.05 + k.rng.normal(0, 0.09), 0.40 + k.rng.normal(0, 0.07), h, 8)


def cellar_vault(k, w, d, h):
    """Two ribs of brick across the room, sprung from stone corbels."""
    for x in (-1.9, 1.9):
        n = 64
        t = np.linspace(0, 1, n + 1)
        low = lambda u: -0.62 + 0.80 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) ** 0.9
        for i in range(n):
            y0, y1, z0, z1 = d * t[i], d * t[i + 1], low(t[i]), low(t[i + 1])
            lean = np.arctan2(z1 - z0, y1 - y0)
            with k.at(x, (y0 + y1) / 2, (z0 + z1) / 2, lean=lean):
                long = np.hypot(y1 - y0, z1 - z0) / 2 - 0.005
                k.box("brick", np.array([(-0.21, -long, 0.0), (-0.21, -long, 0.125), (-0.068, -long, 0.0), (0.073, -long, 0.0), (0.005, -long, 0.125)]),
                      np.array([(-0.073, long, 0.12), (-0.005, long, 0.245), (0.068, long, 0.12), (0.21, long, 0.12), (0.21, long, 0.245)]), 0.006)
        u = np.linspace(0, 1, 40)
        for s in (-0.19, 0.19):
            k.sheet("grout", [[(x + s, d * a, z) for z in (low(a) + 0.02, h)] for a in u])
        k.sheet("grout", [[(x + e, d * a, low(a) + 0.012) for e in (-0.2, 0.2)] for a in u])
        for s in (0, 1):
            y = 0.0 if s == 0 else d
            e = 1 if s == 0 else -1
            k.box("cellar_stone", (x - 0.24, y, -0.80), (x + 0.24, y + e * 0.24, -0.60), 0.02)
            k.box("cellar_stone", (x - 0.18, y, -0.98), (x + 0.18, y + e * 0.14, -0.80), 0.02)
