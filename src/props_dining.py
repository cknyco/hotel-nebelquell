"""Furniture of the dining hall and the kitchen."""
from math import cos, pi, sin

import numpy as np

import props_parts as p


def _chair(k, x, y, yaw, h):
    """Dining chair; the sitter looks along +y of its own frame."""
    with k.at(x, y, 0, yaw):
        for sx in (-0.19, 0.19):
            p.leg(k, "walnut", sx, 0.19, 0.44, 0.02)
            k.tube("walnut", [(sx, -0.17, 0), (sx, -0.19, 0.45), (sx * 0.95, -0.24, h)], [0.016, 0.02, 0.016], 10, 5)
        k.box("walnut", (-0.215, -0.205, 0.40), (0.215, 0.215, 0.445), 0.012)
        k.cushion("velvet_green", (-0.205, -0.19, 0.43), (0.205, 0.21, 0.49), 6, 0.012, 9)
        for z in (h - 0.07, h - 0.30):
            k.box("walnut", (-0.2, -0.245, z - 0.035), (0.2, -0.215, z + 0.035), 0.012)
        for sx in np.linspace(-0.11, 0.11, 4):
            k.tube("walnut", [(sx, -0.23, h - 0.3), (sx, -0.235, h - 0.08)], 0.008, 8)


def _setting(k, x, y, turn, z):
    with k.at(x, y, z, turn):
        k.lathe("china", [(0, 0.004), (0.08, 0.004), (0.125, 0.018), (0.128, 0.022), (0.08, 0.009), (0, 0.009)], n=28)
        if k.rng.random() < 0.6:
            k.lathe("china", [(0, 0.012), (0.055, 0.012), (0.09, 0.026), (0.055, 0.017), (0, 0.017)], n=24)
        for dx, long in ((-0.165, 0.19), (0.16, 0.21), (0.185, 0.19)):
            k.box("steel", (dx - 0.004, -long / 2, 0.002), (dx + 0.004, long / 2, 0.006), 0.002)
            k.box("steel", (dx - 0.011, long / 2 - 0.05, 0.002), (dx + 0.011, long / 2, 0.006), 0.003)
        tall = k.rng.random() < 0.8
        with k.at(-0.13, 0.2, 0 if tall else 0.03, roll=0 if tall else pi / 2):
            k.lathe("glass", [(0.032, 0), (0.005, 0.006), (0.005, 0.08), (0.03, 0.11), (0.036, 0.15), (0.03, 0.19)], n=18)
        if k.rng.random() < 0.5:
            k.lathe("linen", [(0.05, 0), (0.035, 0.06), (0.0, 0.15)], 0, 0, 0.02, 7)


def banquet_table(k, w, d, h):
    """Table 1 m wide with the chairs pushed in on both sides, still laid."""
    top, half = 0.78, d / 2
    y0, y1 = half - 0.5, half + 0.5
    for x in (-w / 2 + 0.35, 0, w / 2 - 0.35):
        for y in (y0 + 0.12, y1 - 0.12):
            p.leg(k, "walnut", x, y, top - 0.04, 0.04)
    k.box("walnut", (-w / 2 + 0.02, y0, top - 0.05), (w / 2 - 0.02, y1, top - 0.006), 0.008)
    # cloth: flat on top, hanging in folds
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, 260), np.linspace(-0.80, 0.80, 46), indexing="ij")
    over = np.maximum(np.abs(v) - 0.5, 0)
    fold = np.minimum(over * 5, 1) * (0.018 * np.sin(u * 14 + np.sign(v)) + 0.010 * np.sin(u * 37))
    z = top + 0.002 - over * 0.97 + 0.0015 * np.sin(u * 5) * np.sin(v * 9)
    k.sheet("linen", np.stack([u, half + np.clip(v, -0.505, 0.505) + np.sign(v) * fold, z], -1))
    for s in (-1, 1):
        a, b = np.meshgrid(np.linspace(-0.5, 0.5, 40), np.linspace(0, 0.3, 8), indexing="ij")
        k.sheet("linen", np.stack([s * (w / 2 + 0.002 + 0.012 * np.sin(a * 20) * b * 3), half + a, top - b], -1))
    seats = round((w - 0.5) / 0.75)
    for i in range(seats):
        x = -w / 2 + 0.6 + i * (w - 1.2) / (seats - 1)
        for s in (-1, 1):
            if k.rng.random() < 0.9:
                _chair(k, x + k.rng.uniform(-0.05, 0.05), half + s * (d / 2 - 0.26),
                       (0 if s < 0 else pi) + k.rng.uniform(-0.12, 0.12), h - 0.01)
            _setting(k, x, half + s * 0.33, 0 if s < 0 else pi, top + 0.004)
    for i, x in enumerate(np.linspace(-w / 2 + 0.7, w / 2 - 0.7, 6)):
        if abs(x) < 0.3:
            continue
        if i % 2:
            p.bottle(k, x + 0.12, half + 0.08, top, 0.31, 0.04)
            # flowers that dried up
            k.lathe("china", [(0, 0), (0.03, 0), (0.05, 0.06), (0.03, 0.12), (0.035, 0.17)], x - 0.1, half, top, 18)
            for _ in range(9):
                a, out = k.rng.uniform(0, 6.3), k.rng.uniform(0.05, 0.16)
                tip = (x - 0.1 + cos(a) * out, half + sin(a) * out, top + 0.17 + k.rng.uniform(0.02, 0.18))
                k.tube("leaf_dead", [(x - 0.1, half, top + 0.12), tip], 0.0025, 4)
                k.ball("leaf_dead", tip, 0.018, 0.6, 5, 6)
        else:
            k.lathe("steel", [(0.07, 0), (0.02, 0.02), (0.02, 0.05), (0.17, 0.08), (0.18, 0.09)], x, half, top, 28)
            for _ in range(7):
                k.ball("crust", (x + k.rng.normal(0, 0.06), half + k.rng.normal(0, 0.06), top + 0.10), 0.035, 0.4, 3, 7)
    for _ in range(3):                                                                        # party hats
        x = k.rng.uniform(-w / 2 + 0.5, w / 2 - 0.5)
        k.lathe(k.rng.choice(["case_teal", "enamel_red", "case_mustard"]), [(0.06, 0), (0.0, 0.19)], x,
                half + k.rng.uniform(-0.15, 0.15), top + 0.004, 20)
    p.crust_patch(k, -w / 2, half - 0.45, -w / 2 + 1.3, half + 0.45, top, 1.1, 0.035)


def upright_piano(k, w, d, h):
    k.box("piano", (-w / 2, 0, 0.06), (w / 2, d * 0.55, h - 0.03), 0.01)
    k.box("piano", (-w / 2 - 0.0, 0, h - 0.03), (w / 2, d * 0.6, h), 0.012)
    k.box("piano", (-w / 2, 0, 0), (w / 2, d * 0.6, 0.08), 0.01)
    k.box("piano", (-w / 2, 0, 0.60), (w / 2, d - 0.05, 0.69), 0.012)
    for s in (-1, 1):
        k.box("piano", (s * (w / 2 - 0.09), 0.2, 0.06), (s * w / 2, d * 0.6, h - 0.03), 0.01)
        k.box("piano", (s * (w / 2 - 0.09), 0.2, 0.60), (s * w / 2, d - 0.03, 0.80), 0.02)
        p.leg(k, "piano", s * (w / 2 - 0.05), d - 0.10, 0.60, 0.04)
        k.tube("brass", [(s * 0.45, d * 0.56, 0.98), (s * 0.45, d * 0.56 + 0.10, 0.98)], 0.008, 8)      # candle arms
        k.lathe("brass", [(0.01, 0), (0.03, 0.01), (0.012, 0.03)], s * 0.45, d * 0.56 + 0.10, 0.98, 14)
        p.candle(k, s * 0.45, d * 0.56 + 0.10, 1.0, 0.08, lit=False)
    n = 45
    wide = (w - 0.22) / n
    x = -w / 2 + 0.11 + np.arange(n) * wide
    lo = np.stack([x + 0.0008, 0 * x + d - 0.20, 0 * x + 0.68], 1)
    k.box("china", lo, lo + (wide - 0.0016, 0.145, 0.022), 0.002)
    black = np.array([i for i in range(n) if i % 7 not in (2, 6)])
    lo = np.stack([x[black] + wide * 0.68, 0 * black + d - 0.20, 0 * black + 0.70], 1)
    k.box("piano", lo, lo + (wide * 0.62, 0.09, 0.014), 0.002)
    k.box("piano", (-w / 2 + 0.1, d - 0.225, 0.69), (w / 2 - 0.1, d - 0.20, 0.82), 0.006)
    for x0, x1 in ((-w / 2 + 0.12, -0.05), (0.05, w / 2 - 0.12)):
        p.panel(k, "piano", x0, 0.86, x1, h - 0.09, d * 0.55, 0.008, 0.03)
        p.panel(k, "piano", x0, 0.14, x1, 0.55, d * 0.55, 0.008, 0.03)
    k.box("paper", (-0.2, d * 0.56, 0.85), (0.2, d * 0.58, 1.10), 0.002)
    k.box("brass", (-0.03, d * 0.55, 0.05), (0.03, d * 0.55 + 0.12, 0.06), 0.004)
    p.crust_patch(k, -w / 2 + 0.05, d - 0.30, w / 2 - 0.3, d - 0.02, 0.70, 2.2, 0.035)


def sideboard(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.03, 0, 0.10), (w / 2 - 0.03, d - 0.05, h - 0.04), 0.008)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d - 0.03, 0.12), 0.015)
    k.box("marble", (-w / 2, 0, h - 0.04), (w / 2, d, h), 0.012)
    n = 5
    for i in range(n):
        x0 = -w / 2 + 0.06 + i * (w - 0.12) / n
        x1 = x0 + (w - 0.12) / n - 0.03
        p.drawer(k, "walnut", x0 + 0.01, h - 0.24, x1, h - 0.08, d - 0.05)
        p.panel(k, "walnut", x0 + 0.01, 0.16, x1, h - 0.27, d - 0.05)
        p.knob(k, "brass", x0 + 0.06, h * 0.45, d - 0.04)
    k.lathe("steel", [(0, 0), (0.22, 0), (0.23, 0.02), (0.18, 0.025), (0.19, 0.06), (0.16, 0.16), (0.08, 0.23), (0.02, 0.25),
                      (0.03, 0.29), (0, 0.30)], -0.3, d * 0.5, h, 32)
    for i in range(6):
        k.lathe("glass", [(0.03, 0), (0.005, 0.006), (0.005, 0.07), (0.028, 0.10), (0.03, 0.16)], -1.0 - (i % 3) * 0.08,
                d * 0.4 + (i // 3) * 0.1, h, 16)
    for i in range(3):
        p.bottle(k, 0.35 + i * 0.1, d * 0.4 + 0.05 * (i % 2), h, 0.3, 0.038, "glass_green" if i else "glass_amber")
    k.lathe("china", [(0, z) if r == 0 else (r, z) for r, z in ((0.0, 0), (0.07, 0), (0.125, 0.02), (0.13, 0.12), (0.125, 0.125))],
            0.8, d * 0.5, h, 28)
    k.lathe("brass", [(0, 0), (0.07, 0), (0.02, 0.03), (0.012, 0.18), (0.02, 0.2)], 1.1, d * 0.45, h, 18)
    k.lathe("globe", [(0.05, 0.22), (0.085, 0.30), (0.06, 0.40), (0.045, 0.41)], 1.1, d * 0.45, h, 24)


def serving_trolley(k, w, d, h):
    for z in (0.22, h - 0.10):
        k.box("walnut", (-w / 2 + 0.04, 0.04, z), (w / 2 - 0.04, d - 0.04, z + 0.022), 0.006)
        k.tube("brass", [(-w / 2 + 0.04, 0.04, z + 0.09), (w / 2 - 0.04, 0.04, z + 0.09), (w / 2 - 0.04, d - 0.04, z + 0.09),
                         (-w / 2 + 0.04, d - 0.04, z + 0.09),
                         (-w / 2 + 0.04, 0.04, z + 0.09)], 0.007, 8)
    for x in (-w / 2 + 0.04, w / 2 - 0.04):
        for y in (0.04, d - 0.04):
            k.tube("brass", [(x, y, 0.06), (x, y, h - 0.01)], 0.012, 10)
            k.ball("rubber", (x, y, 0.05), (0.014, 0.05, 0.05), n=10)
    for x, y in ((0.35, 0.2), (0.32, 0.38), (0.12, 0.25)):
        p.bottle(k, x, y, h - 0.078, 0.29, 0.038, k.rng.choice(["glass_green", "glass_amber"]))
    for i in range(5):
        k.lathe("china", [(0, i * 0.012), (0.09, i * 0.012), (0.12, 0.012 + i * 0.012), (0.09, 0.006 + i * 0.012),
                          (0, 0.006 + i * 0.012)], -0.35, d / 2, 0.245, 24)
    k.lathe("steel", [(0, 0), (0.09, 0), (0.12, 0.09), (0.125, 0.18), (0.13, 0.185)], 0.15, d / 2, 0.245, 24)
