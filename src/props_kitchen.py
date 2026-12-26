"""Furniture of the kitchen."""
from math import pi

import numpy as np

import props_parts as p


def prep_island(k, w, d, h):
    k.box("steel", (-w / 2, 0, h - 0.05), (w / 2, d, h), 0.012)
    for x in (-w / 2 + 0.06, 0, w / 2 - 0.06):
        for y in (0.06, d - 0.06):
            k.box("paint_cream", (x - 0.035, y - 0.035, 0), (x + 0.035, y + 0.035, h - 0.05), 0.008)
    k.box("paint_cream", (-w / 2 + 0.05, 0.05, h - 0.22), (w / 2 - 0.05, d - 0.05, h - 0.05), 0.006)
    for i in range(4):
        x = -w / 2 + 0.36 + i * (w - 0.72) / 3
        for y, turn in ((d - 0.05, 0), (0.05, pi)):
            with k.at(x, y, 0, turn):
                p.drawer(k, "paint_cream", -0.27, h - 0.21, 0.27, h - 0.07, 0, "steel")
    k.box("pine", (-w / 2 + 0.05, 0.05, 0.20), (w / 2 - 0.05, d - 0.05, 0.235), 0.006)
    for x, r, tall, mat in ((-0.9, 0.17, 0.28, "copper"), (-0.45, 0.14, 0.2, "iron"), (0.1, 0.19, 0.32, "steel"),
                            (0.75, 0.15, 0.22, "copper")):
        k.lathe(mat, [(0, 0), (r, 0), (r, tall), (r + 0.008, tall), (r + 0.004, tall + 0.012), (r * 0.3, tall + 0.03),
                      (0.02, tall + 0.03), (0.025, tall + 0.06), (0, tall + 0.065)],
                x, d / 2, 0.235, 28)
    # chopping block, knife, bread turned to stone
    k.box("pine", (-0.15, 0.35, h), (0.45, 0.78, h + 0.035), 0.012)
    k.box("steel", (0.05, 0.5, h + 0.036), (0.30, 0.545, h + 0.039), 0.001)
    k.box("walnut", (-0.08, 0.507, h + 0.035), (0.05, 0.537, h + 0.055), 0.008)
    k.ball("crust", (0.25, 0.67, h + 0.07), (0.13, 0.07, 0.055), 0.2, 3, 12)
    k.lathe("china", [(0, 0), (0.06, 0), (0.14, 0.09), (0.145, 0.095), (0.135, 0.09), (0.05, 0.012), (0, 0.012)], -0.7, d * 0.45, h,
            28)
    k.box("steel", (-1.12, 0.75, h), (-0.6, 1.1, h + 0.02), 0.008)
    p.papers(k, 0.95, d * 0.86, h, 2, 0.03, 0.16)
    for i in range(3):
        p.jar(k, 0.85 + i * 0.13, 0.25 + 0.05 * (i % 2), h, 0.17 - 0.02 * i, 0.05)


def kitchen_range(k, w, d, h):
    k.box("black_iron", (-w / 2 + 0.02, 0, 0.12), (w / 2 - 0.02, d - 0.08, h - 0.05), 0.01)
    k.box("black_iron", (-w / 2, 0, h - 0.05), (w / 2, d - 0.02, h), 0.012)
    k.box("black_iron", (-w / 2 + 0.05, 0.05, 0), (w / 2 - 0.05, d - 0.16, 0.12), 0.0)
    k.tube("brass", [(-w / 2 + 0.05, d - 0.015, h - 0.09), (w / 2 - 0.05, d - 0.015, h - 0.09)], 0.015, 12)
    n = 5
    for i in range(n):
        x0 = -w / 2 + 0.07 + i * (w - 0.14) / n
        x1 = x0 + (w - 0.14) / n - 0.04
        k.tube("brass", [(x0 + 0.02, d - 0.08, h - 0.09), (x0 + 0.02, d - 0.015, h - 0.09)], 0.009, 8)
        k.box("paint_cream", (x0, d - 0.085, 0.2), (x1, d - 0.055, h - 0.18), 0.012)
        k.tube("brass", [(x0 + 0.12, d - 0.02, h - 0.28), (x1 - 0.12, d - 0.02, h - 0.28)], 0.010, 8)
        if i in (1, 3):
            for z in np.arange(0.3, 0.46, 0.035):
                k.box("embers", (x0 + 0.14, d - 0.056, z), (x1 - 0.14, d - 0.050, z + 0.012), 0.001)
        k.lathe("iron", [(0, 0), (0.17, 0), (0.17, 0.007), (0.12, 0.007), (0.115, 0.004), (0.06, 0.004), (0.055, 0.008),
                         (0, 0.008)], (x0 + x1) / 2, d * 0.36, h, 28)
    for x, r, tall, mat, lid in ((0.68, 0.20, 0.30, "steel", True), (-0.65, 0.16, 0.20, "copper", False),
                                 (1.3, 0.13, 0.17, "iron", True)):
        k.lathe(mat, [(0, 0), (r, 0), (r, tall), (r + 0.01, tall + 0.004), (r - 0.006, tall), (r - 0.008, 0.02), (0, 0.02)], x,
                d * 0.36, h + 0.008, 28)
        if lid:
            k.lathe(mat, [(r, tall + 0.006), (r * 0.4, tall + 0.03), (0.015, tall + 0.03), (0.022, tall + 0.055), (0, tall + 0.06)],
                    x, d * 0.36, h + 0.008, 28)
        else:
            # the soup, set like marble
            k.ball("crust", (x, d * 0.36, h + tall - 0.03), (r - 0.012, r - 0.012, 0.035), 0.35, 4, 12)
    k.box("paint_cream", (-w / 2, 0, h + 0.62), (w / 2, d * 0.5, h + 0.65), 0.008)                   # plate rack and flue
    k.box("paint_cream", (-w / 2, 0, h), (w / 2, 0.03, h + 0.65), 0.004)
    for x in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, 9):
        if k.rng.random() < 0.7:
            p.jar(k, x, d * 0.25, h + 0.65, k.rng.uniform(0.1, 0.2), 0.05, k.rng.choice(["china", "copper", "steel"]))
    k.tube("black_iron", [(0.05, 0.16, h), (0.05, 0.16, 3.2)], 0.09, 20)
    for z in (h + 0.9, h + 1.7):
        p.flange(k, "black_iron", (0.05, 0.16, z), 2, 0.07)


def sink_counter(k, w, d, h):
    k.box("tile_kitchen", (-w / 2, 0, 0.0), (w / 2, d - 0.12, 0.10), 0.004)
    for x in np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 6):
        k.box("paint_cream", (x - 0.03, 0.02, 0.0), (x + 0.03, d - 0.05, h - 0.05), 0.006)
    c = [(-w / 2, 0, -1.55, d), (-0.85, 0, -0.35, d), (0.35, 0, w / 2, d), (-1.55, 0, -0.85, 0.12), (-1.55, d - 0.08, -0.85, d),
         (-0.35, 0, 0.35, 0.12), (-0.35, d - 0.08, 0.35, d)]
    c = np.array(c)
    k.box("marble", np.insert(c[:, :2], 2, h - 0.045, 1), np.insert(c[:, 2:], 2, h, 1), 0.004)
    for x0 in (-1.55, -0.35):
        x1 = x0 + 0.7
        k.box("porcelain", (x0, d - 0.09, h - 0.30), (x1, d - 0.01, h - 0.02), 0.012)
        for lo, hi in (((x0, 0.11, h - 0.27), (x1, d - 0.08, h - 0.25)), ((x0, 0.10, h - 0.27), (x1, 0.13, h - 0.01)),
                       ((x0 - 0.01, 0.1, h - 0.27), (x0 + 0.02, d - 0.08, h - 0.01)), ((x1 - 0.02, 0.1, h - 0.27),
                                                            (x1 + 0.01, d - 0.08, h - 0.01))):
            k.box("porcelain", lo, hi, 0.004)
        mid = (x0 + x1) / 2
        k.tube("brass", [(mid, 0.02, h + 0.22), (mid, 0.12, h + 0.25), (mid, 0.24, h + 0.24), (mid, 0.25, h + 0.16)], 0.013, 10, 6)
        for s in (-1, 1):
            k.tube("brass", [(mid + s * 0.1, 0.0, h + 0.22), (mid + s * 0.1, 0.06, h + 0.22)], 0.014, 10)
            p.handwheel(k, "brass", mid + s * 0.1, h + 0.22, 0.08, 0.03, 4)
        k.tube("steel", [(mid, 0.3, h - 0.27), (mid, 0.3, 0.3), (mid, 0.05, 0.25)], 0.025, 10, 4)
    k.box("linen", (0.42, d - 0.03, h - 0.32), (0.85, d + 0.005, h + 0.006), 0.004)
    for i in range(7):
        k.lathe("china", [(0.03, 0), (0.09, 0.01), (0.125, 0.02), (0.09, 0.012), (0, 0.006)], -1.95, d * 0.5, h + i * 0.012, 26)
    for i, x in enumerate((0.65, 0.95, 1.15, 1.3)):
        p.jar(k, x, 0.18 + 0.03 * i, h, 0.13 + 0.03 * (i % 3), 0.045 + 0.01 * (i % 2), "china" if i % 2 else "steel")
    k.lathe("steel", [(0, 0), (0.12, 0), (0.16, 0.16), (0.165, 0.165), (0.155, 0.16), (0.115, 0.01), (0, 0.01)], 1.75, d * 0.45, h,
            28)
    p.crust_patch(k, -1.6, 0.1, 0.4, 0.3, h, 0.8, 0.03)


def cold_locker(k, w, d, h):
    k.box("enamel", (-w / 2, 0, 0.10), (w / 2, d - 0.06, h), 0.03)
    k.box("black_iron", (-w / 2 + 0.05, 0.05, 0), (w / 2 - 0.05, d - 0.12, 0.10), 0.0)
    for i, (x0, x1) in enumerate(((-w / 2 + 0.05, -0.02), (0.02, w / 2 - 0.05))):
        k.box("enamel", (x0, d - 0.07, 0.17), (x1, d - 0.0, h - 0.30), 0.03)
        k.box("rubber", (x0 - 0.01, d - 0.075, 0.16), (x1 + 0.01, d - 0.055, h - 0.29), 0.004)
        inner = x1 - 0.12 if i == 0 else x0 + 0.12
        k.box("chrome", (inner - 0.035, d - 0.01, 0.95), (inner + 0.035, d + 0.012, 1.25), 0.012)
        k.tube("chrome", [(inner, d + 0.01, 1.18), (inner, d + 0.05, 1.17),
                          (inner - 0.16 * (1 if i == 0 else -1), d + 0.045, 1.14)], [0.014, 0.016, 0.012], 10, 5)
        outer = x0 + 0.03 if i == 0 else x1 - 0.03
        for z in (0.4, h - 0.55):
            k.box("chrome", (outer - 0.05, d - 0.01, z - 0.05), (outer + 0.05, d + 0.01, z + 0.05), 0.012)
    k.lathe("brass", [(0, 0), (0.014, 0), (0.014, 0.004)], 0, 0, 0, 8)
    k.box("black_iron", (-w / 2 + 0.1, d - 0.065, h - 0.24), (w / 2 - 0.1, d - 0.052, h - 0.06), 0.004)
    for z in np.arange(h - 0.22, h - 0.07, 0.03):
        k.box("enamel", (-w / 2 + 0.12, d - 0.056, z), (w / 2 - 0.12, d - 0.045, z + 0.014), 0.003)
    p.dial(k, "gauge_face", w / 2 - 0.25, h - 0.15, d - 0.055, 0.05, "chrome", ((-1.2, 0.8, 0.006),))
    # frost at the seal
    k.field("snow", -w / 2 + 0.05, d - 0.07, w / 2 - 0.05, d + 0.01, lambda x, y: 0.165 + 0.012 * np.sin(x * 13), 0.03)
    for i in range(3):
        k.box("pine", (-0.8 + i * 0.52, 0.15, h), (-0.36 + i * 0.52, 0.5, h + 0.24), 0.006)


def pan_shelf(k, w, d, h):
    for x in (-w / 2 + 0.03, 0, w / 2 - 0.03):
        for y in (0.03, d - 0.03):
            k.box("steel", (x - 0.018, y - 0.018, 0), (x + 0.018, y + 0.018, h), 0.003)
    for z in (0.15, 0.62, 1.09, 1.56, h - 0.03):
        k.box("steel", (-w / 2, 0, z), (w / 2, d, z + 0.02), 0.004)
    for z in (0.17, 0.64, 1.11, 1.58):
        x = -w / 2 + 0.2
        while x < w / 2 - 0.18:
            r, tall = k.rng.uniform(0.09, 0.17), k.rng.uniform(0.10, 0.27)
            mat = k.rng.choice(["copper", "steel", "iron", "china", "enamel"])
            if k.rng.random() < 0.82 and x + 2 * r < w / 2:
                k.lathe(mat, [(0, 0), (r * 0.95, 0), (r, 0.02), (r, tall), (r + 0.006, tall + 0.004), (r - 0.006, tall),
                              (r - 0.01, 0.02), (0, 0.012)], x + r, d / 2 + k.rng.uniform(-0.06, 0.06), z, 24)
                k.tube(mat, [(x + r, d / 2 + r, z + tall * 0.8), (x + r, min(d / 2 + r + 0.14, d + 0.02), z + tall * 0.85)], 0.008,
                       8)
            x += 2 * r + 0.03
