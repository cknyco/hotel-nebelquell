"""Fittings of Hydrotherapy and the boiler room."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import rect


def claw_tub(k, w, d, h):
    """Porcelain tub, its long side along y, taps at the back."""
    n, half = 44, d / 2
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    def ring(scale, z, lift=0.0):
        x, y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.75, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.75
        return np.stack([x * (w / 2 - 0.03) * scale, half + y * (half - 0.03) * (1 - (1 - scale) * 0.6),
                         z + lift * np.clip(y, 0, 1) ** 2], 1)
    rings = [ring(0.55, 0.16), ring(0.80, 0.20), ring(0.93, 0.34), ring(0.97, h - 0.05, 0.04), ring(1.0, h - 0.03, 0.05),
             ring(1.02, h - 0.01, 0.05), ring(0.99, h + 0.005, 0.05),
             ring(0.93, h - 0.01, 0.05), ring(0.89, h - 0.08, 0.04), ring(0.84, 0.36), ring(0.70, 0.25), ring(0.45,
                                                            0.22), ring(0.01, 0.215)]
    k.sheet("porcelain", np.array(rings + [])[:, list(range(n)) + [0]])
    for x in (-w * 0.33, w * 0.33):
        for y in (0.32, d - 0.32):
            k.tube("brass", [(x * 0.8, y, 0.24), (x * 1.05, y, 0.17), (x * 1.0, y, 0.06), (x * 1.12, y, 0.02)],
                   [0.04, 0.032, 0.02, 0.03], 10, 5)
    for s in (-1, 1):
        k.tube("copper", [(s * 0.08, 0.05, 0), (s * 0.08, 0.05, h + 0.06), (s * 0.08, 0.14, h + 0.10)], 0.013, 8, 5)
        p.handwheel(k, "brass", s * 0.08, h + 0.10, 0.02, 0.028, 4)
    k.tube("brass", [(-0.08, 0.10, h + 0.1), (0.08, 0.10, h + 0.1)], 0.015, 10)
    k.tube("brass", [(0, 0.10, h + 0.1), (0, 0.22, h + 0.11), (0, 0.24, h + 0.03)], 0.014, 10, 5)
    for _ in range(3):
        side = k.rng.choice([-1, 1])
        p.crust_patch(k, side * w * 0.44 - 0.06, k.rng.uniform(0.3, d - 0.6), side * w * 0.44 + 0.06, d - 0.2, h - 0.02, 0.45,
                      0.032)
    b, t = np.meshgrid(np.linspace(0.5, 0.95, 24), np.linspace(0, 1, 20), indexing="ij")       # towel over the rim
    k.sheet("sheet_white", np.stack([-w / 2 + 0.02 + 0.10 * np.sin(np.clip(t - 0.5, -0.5,
                                                            0.5) * pi) - 0.03 + 0.01 * np.sin(b * 30) * np.abs(t - 0.5), b,
                                     h + 0.015 - 0.75 * np.abs(t - 0.5) ** 1.3 + 0.01 * np.sin(b * 18)], -1))


def needle_shower(k, w, d, h):
    """Cage of nickel rings with jets on every side, open towards the front."""
    k.box("tile_white", (-w / 2, 0, 0), (w / 2, d, 0.10), 0.015)
    r, cy = w / 2 - 0.12, d / 2
    k.lathe("tile_black", [(0, 0.102), (r, 0.102), (r, 0.106), (0, 0.106)], 0, cy, 0, 36)
    k.lathe("brass", [(0, 0), (0.05, 0), (0.05, 0.004), (0, 0.004)], 0, cy, 0.106, 16)
    a = np.linspace(pi / 2 + 0.75, pi / 2 + 2 * pi - 0.75, 44)
    for z in np.linspace(0.4, h - 0.32, 8):
        k.tube("chrome", [(r * cos(t), cy + r * sin(t), z) for t in a], 0.013, 8)
        for t in a[2:-2:4]:
            k.tube("brass", [(r * cos(t), cy + r * sin(t), z), ((r - 0.035) * cos(t), cy + (r - 0.035) * sin(t), z)],
                   [0.009, 0.005], 6)
    for t in (a[0], a[14], a[29], a[-1]):
        k.tube("chrome", [(r * cos(t), cy + r * sin(t), 0.1), (r * cos(t), cy + r * sin(t), h - 0.12)], 0.021, 10)
        k.lathe("chrome", [(0.045, 0), (0.045, 0.02), (0.022, 0.03)], r * cos(t), cy + r * sin(t), 0.1, 14)
    k.tube("chrome", [(r * cos(t), cy + r * sin(t), h - 0.13) for t in np.linspace(0, 2 * pi, 40)], 0.018, 8)
    k.lathe("chrome", [(0.16, 0), (0.15, 0.02), (0.03, 0.05), (0.02, 0.09)], 0, cy, h - 0.17, 28)
    k.tube("chrome", [(0, cy, h - 0.09), (0, cy, h - 0.01), (0, 0.02, h - 0.01)], 0.02, 10, 4)
    for z in (0.95, 1.12):
        p.handwheel(k, "brass", r + 0.06, z, cy - 0.05, 0.05, 5)
    p.crust_patch(k, -w / 2 + 0.05, 0.05, w / 2 - 0.05, d * 0.5, 0.1, 1.2, 0.05)


def instrument_table(k, w, d, h):
    for z in (0.28, h - 0.02):
        k.box("enamel", (-w / 2 + 0.02, 0.02, z), (w / 2 - 0.02, d - 0.02, z + 0.02), 0.008)
    for x in (-w / 2 + 0.04, w / 2 - 0.04):
        for y in (0.04, d - 0.04):
            k.tube("chrome", [(x, y, 0.07), (x, y, h + 0.0)], 0.013, 10)
            k.ball("rubber", (x, y, 0.045), (0.016, 0.045, 0.045), n=10)
    k.tube("chrome", [(-w / 2 + 0.04, 0.04, h + 0.06), (-w / 2 + 0.04, d - 0.04, h + 0.06)], 0.009, 8)
    for x0, y0, wide in ((-0.62, 0.12, 0.42), (0.05, 0.36, 0.5)):                                 # trays, thermometers, brushes
        k.box("steel", (x0, y0, h), (x0 + wide, y0 + 0.28, h + 0.006), 0.003)
        for i in range(6):
            x = x0 + 0.05 + i * (wide - 0.1) / 5
            k.tube(["steel", "glass", "brass"][i % 3], [(x, y0 + 0.05, h + 0.012), (x + 0.02, y0 + 0.23, h + 0.012)], 0.005, 7)
    k.lathe("enamel", [(0, 0), (0.05, 0), (0.15, 0.07), (0.155, 0.075), (0.145, 0.07), (0.05, 0.01), (0, 0.01)], 0.45, 0.2, h, 28)
    for i, (x, y) in enumerate(((-0.05, 0.15), (0.08, 0.13), (-0.1, 0.27), (0.68, 0.5))):
        p.bottle(k, x, y, h, 0.17 + 0.03 * (i % 2), 0.03, "glass_amber" if i % 2 else "glass_green")
    for i in range(5):
        k.cushion("sheet_white", (-0.6, 0.12, 0.30 + i * 0.035), (-0.12, 0.55, 0.336 + i * 0.035), 8, n=8)
    k.lathe("enamel", [(0, 0), (0.13, 0), (0.15, 0.24), (0.155, 0.245)], 0.35, d / 2, 0.30, 24)


def massage_table(k, w, d, h):
    for x in (-w / 2 + 0.12, w / 2 - 0.12):
        for y in (0.08, d - 0.08):
            p.leg(k, "cream", x, y, h - 0.18, 0.03)
    k.box("cream", (-w / 2 + 0.05, 0.03, h - 0.20), (w / 2 - 0.05, d - 0.03, h - 0.10), 0.012)
    k.cushion("leather_black", (-w / 2, 0.0, h - 0.11), (w / 2, d, h), 10)
    u, v = np.meshgrid(np.linspace(-0.55, 0.35, 40), np.linspace(-0.55, 0.55, 40), indexing="ij")
    over = np.maximum(np.abs(v) - d / 2 + 0.02, 0)
    k.sheet("sheet_white", np.stack([u + 0.06 * np.sin(v * 5),
                                     d / 2 + np.clip(v, -d / 2 - 0.004,
                                                     d / 2 + 0.004) + 0.012 * np.sin(u * 25) * np.minimum(over * 9,
                                                            1), h + 0.006 - over + 0.004 * np.sin(u * 23 + v * 9)], -1))
    k.cushion("sheet_white", (w / 2 - 0.48, 0.12, h - 0.02), (w / 2 - 0.08, d - 0.12, h + 0.09), 3)
    k.box("board", (-w / 2 + 0.68, d * 0.35, h + 0.008), (-w / 2 + 0.92, d * 0.35 + 0.33, h + 0.016), 0.002)
    with k.at(-w / 2 + 0.80, d * 0.35 + 0.16, h + 0.0175):
        k.sheet("picture:letter", [[[-0.10, -0.145, 0], [-0.10, 0.145, 0]], [[0.10, -0.145, 0], [0.10, 0.145, 0]]], image=True)


def valve_panel(k, w, d, h):
    """Three supplies, three wheels, one spout and a gauge on a marble slab."""
    k.box("tile_white", (-w / 2, 0, 0), (w / 2, d * 0.8, 0.42), 0.012)
    k.box("marble", (-w / 2, 0, 0.42), (w / 2, d * 0.45, h), 0.015)
    k.box("porcelain", (-w / 2, 0.0, 0.40), (w / 2, d, 0.46), 0.012)
    y = d * 0.45
    colours = ("paint_red", "paint_yellow", "case_teal")
    for i, colour in enumerate(colours):
        x = (1 - i) * w * 0.30
        k.tube("copper", [(x, y + 0.07, 0.46), (x, y + 0.07, 1.45)], 0.032, 14)
        k.tube("copper", [(x, y + 0.07, 1.45), (x, y + 0.07, h + 0.35)], 0.022, 12)
        for z in (0.72, 1.45):
            p.flange(k, "brass", (x, y + 0.07, z), 2, 0.034)
        k.lathe("brass", [(0.05, -0.06), (0.06, -0.03), (0.06, 0.03), (0.05, 0.06)], x, y + 0.07, 1.10, 18)
        p.handwheel(k, colour, x, 1.10, y + 0.19, 0.12, 5, 0.3 * i)
        k.box("enamel", (x - 0.12, y, 1.60), (x + 0.12, y + 0.012, 1.69), 0.004)
        text(k, "ink", ("60°", "40°", "10°")[i], 0.05, x, y + 0.0125, 1.62, "sans", 0.0008)
    k.tube("copper", [(-w * 0.30, y + 0.07, 0.72), (w * 0.30, y + 0.07, 0.72)], 0.028, 12)
    k.tube("brass", [(0.0, y + 0.07, 0.72), (0.0, y + 0.17, 0.74), (0.0, y + 0.19, 0.62)], 0.02, 12, 5)
    p.dial(k, "gauge_face", w * 0.15, 1.42, y, 0.11, "brass", ((-1.7, 0.82, 0.008),))
    k.tube("copper", [(w * 0.15, y + 0.03, 1.30), (w * 0.15, y + 0.05, 0.74)], 0.008, 8)
    # the flask
    k.lathe("copper", [(0, 0), (0.055, 0), (0.065, 0.03), (0.06, 0.13), (0.025, 0.17), (0.025, 0.20), (0.03, 0.205), (0, 0.21)],
            -0.02, y + 0.20, 0.46, 24)
    k.tube("brass", [(-0.02, y + 0.20, 0.66), (-0.10, y + 0.1, 0.60), (-0.14, y + 0.03, 0.80)], 0.004, 6, 6)
    p.crust_patch(k, -0.35, y + 0.05, 0.35, d - 0.02, 0.46, 0.9, 0.035)


def medicine_cabinet(k, w, d, h):
    k.box("enamel", (-w / 2, 0, 0.10), (w / 2, d * 0.95, 0.82), 0.015)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for y in (0.06, d - 0.10):
            k.tube("enamel", [(x, y, 0), (x, y, 0.12)], 0.02, 10)
    k.box("marble", (-w / 2 - 0.0, 0, 0.82), (w / 2 + 0.0, d, 0.86), 0.01)
    for i in range(3):
        x0 = -w / 2 + 0.03 + i * (w - 0.06) / 3
        x1 = x0 + (w - 0.06) / 3 - 0.02
        for z0, z1 in ((0.14, 0.44), (0.47, 0.79)):
            k.box("enamel", (x0, d * 0.95 - 0.01, z0), (x1, d * 0.95 + 0.012, z1), 0.008)
            k.box("chrome", ((x0 + x1) / 2 - 0.06, d * 0.95 + 0.012, z1 - 0.07),
                  ((x0 + x1) / 2 + 0.06, d * 0.95 + 0.026, z1 - 0.05), 0.005)
    deep = d * 0.55
    k.box("enamel", (-w / 2, 0, 0.95), (w / 2, 0.02, h), 0.004)
    for x in (-w / 2, -0.012, w / 2 - 0.024):
        k.box("enamel", (x, 0, 0.86), (x + 0.024, deep, h), 0.004)
    k.box("enamel", (-w / 2, 0, h - 0.04), (w / 2, deep + 0.02, h), 0.008)
    for z in (0.98, 1.27, 1.56):
        k.box("enamel" if z < 1 else "glass", (-w / 2, 0, z), (w / 2, deep, z + 0.012), 0.002)
        x = -w / 2 + 0.08
        while x < w / 2 - 0.06:
            if k.rng.random() < 0.8 and abs(x) > 0.04:
                kind = k.rng.random()
                if kind < 0.6:
                    p.bottle(k, x, deep * k.rng.uniform(0.35, 0.7), z + 0.012, k.rng.uniform(0.13, 0.23),
                             k.rng.uniform(0.022, 0.036), k.rng.choice(["glass_amber", "glass_green", "glass"]))
                else:
                    p.jar(k, x, deep * 0.5, z + 0.012, k.rng.uniform(0.08, 0.15), 0.035, "china", "steel")
            x += k.rng.uniform(0.07, 0.11)
    for s in (-1, 1):
        k.box("glass", (s * 0.03, deep, 0.99), (s * (w / 2 - 0.03), deep + 0.004, h - 0.05), 0.0)
        k.rim("enamel", rect(*sorted((s * 0.02, s * (w / 2 - 0.01)))[:1], 0.97, sorted((s * 0.02, s * (w / 2 - 0.01)))[1],
                             h - 0.04), [(0, deep), (0, deep + 0.015), (0.03, deep + 0.015), (0.03, deep)])
    for x in np.arange(-0.6, 0.7, 0.24):
        k.cushion("sheet_white", (x - 0.1, deep + 0.06, 0.86), (x + 0.1, d - 0.04, 0.90), 7, n=6)
