"""Machinery of the boiler room."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import circle, rect


def boiler(k, w, d, h):
    """Riveted boiler lying along y; the fire doors are at the front."""
    r = w / 2 - 0.12
    cz = h - r - 0.12
    k.box("brick", (-w / 2, 0, 0), (w / 2, d - 0.35, cz * 0.62), 0.02)
    rows = int(cz * 0.62 / 0.085)
    for side, turn, long in ((-w / 2, pi / 2, d - 0.35), (w / 2, -pi / 2, d - 0.35)):
        with k.at(side, (d - 0.35) / 2, 0, turn):
            i, j = (q.ravel() for q in np.meshgrid(np.arange(int(long / 0.25)), np.arange(rows)))
            x0 = -long / 2 + i * 0.25 + (j % 2) * 0.12
            lo = np.stack([x0 + 0.005, 0 * x0 - 0.06, j * 0.085 + 0.005], 1)
            hi = np.minimum(lo + (0.24, 0.075, 0.075), [long / 2, 9, 9])
            k.box("brick", lo + np.stack([0 * x0, k.rng.uniform(-0.008, 0.0, len(x0)), 0 * x0], 1), hi, 0.006)
    n = 60
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    def ring(y, s=1.0):
        return np.stack([r * s * np.cos(a), 0 * a + y, cz + r * s * np.sin(a)], 1)
    shell = np.array([ring(0.05), *(ring(y, s) for y0 in np.linspace(0.05, d - 0.35, 5)[:-1] for y,
                                    s in ((y0 + 0.01, 1.0), (y0 + (d - 0.4) / 4 - 0.06, 1.0), (y0 + (d - 0.4) / 4 - 0.05, 1.014),
                                          (y0 + (d - 0.4) / 4 + 0.05, 1.014))), ring(d - 0.33)])
    k.sheet("iron", shell[:, list(range(n)) + [0]])
    for y in np.linspace(0.05, d - 0.35, 5)[1:]:                                                 # rivets
        for t in a[::2]:
            k.ball("iron", (r * 1.014 * cos(t), y - 0.03, cz + r * 1.014 * sin(t)), 0.016, n=5)
    with k.at(0, d - 0.34, cz):
        k.slab("iron", circle(0, 0, r + 0.05, 60), 0, 0.10)
        k.rim("iron", circle(0, 0, r + 0.06, 60), [(0, 0), (0, 0.14), (0.05, 0.16), (0.10, 0.10)])
        for t in np.linspace(0, 2 * pi, 36, endpoint=False):
            k.ball("iron", (r * cos(t), 0.115, r * sin(t)), 0.022, n=6)
        p.dial(k, "gauge_face", 0.32, 0.72, 0.10, 0.12, "brass", ((1.2, 0.8, 0.012),))
        p.dial(k, "gauge_face", -0.32, 0.72, 0.10, 0.12, "brass", ((0.4, 0.8, 0.012),))
        k.box("brass", (-0.24, 0.10, 0.93), (0.24, 0.115, 1.04), 0.004)
        text(k, "ink", "NEBELQUELL II" if w > 2.95 else "NEBELQUELL", 0.045, 0, 0.1155, 0.965, "caps", 0.001)
        for s in (-1, 1):
            k.box("black_iron", (s * 0.12, 0.09, -0.30), (s * 0.80, 0.17, 0.32), 0.02)               # fire doors
            k.rim("black_iron", rect(*sorted((s * 0.10, s * 0.82))[:1], -0.32, sorted((s * 0.10, s * 0.82))[1], 0.34),
                  [(0, 0.09), (0, 0.15), (0.03, 0.15)])
            for z in np.linspace(-0.2, 0.18, 7):
                k.box("embers", (s * 0.24, 0.168, z), (s * 0.68, 0.174, z + 0.022), 0.001)
            k.tube("steel", [(s * 0.16, 0.17, 0.0), (s * 0.16, 0.24, 0.0), (s * 0.16, 0.24, -0.16)], 0.014, 8)
            for z in (-0.2, 0.22):
                k.box("black_iron", (s * 0.66, 0.16, z - 0.025), (s * 0.86, 0.185, z + 0.025), 0.006)
        k.box("embers", (-0.70, 0.02, -0.72), (0.70, 0.105, -0.46), 0.004)
        for x in np.linspace(-0.7, 0.7, 13):
            k.box("black_iron", (x - 0.018, 0.08, -0.76), (x + 0.018, 0.13, -0.42), 0.004)
        k.box("black_iron", (-0.8, 0.0, -0.43), (0.8, 0.15, -0.38), 0.01)
    k.box("black_iron", (-w / 2 + 0.2, d - 0.36, 0), (w / 2 - 0.2, d - 0.20, 0.42), 0.012)
    for y, rad in ((d * 0.75, 0.15), (d * 0.35, 0.10)):
        k.tube("iron", [(0.2, y, h - 0.22), (0.2, y, 3.62)], rad, 20)
        p.flange(k, "iron", (0.2, y, h - 0.02), 2, rad * 0.95)
    k.tube("paint_red", [(-0.4, d * 0.6, h - 0.2), (-0.4, d * 0.6, h + 0.25), (-0.4, 0.1, h + 0.28)], 0.05, 12, 4)
    p.handwheel(k, "paint_red", -0.4, h + 0.1, d * 0.6 + 0.16, 0.11)


def coal_heap(k, w, d, h):
    pile = p.heap(-w / 2 - 0.5, -d * 0.9, w / 2 + 0.5, d, h * 1.12, 2, 0.8)
    k.field("coal", -w / 2, 0, w / 2, d, lambda x, y: np.minimum(pile(x, y), h) * np.clip((d - y) / 0.4, 0,
                                                            1) ** 0.5 * np.clip((w / 2 - np.abs(x)) / 0.3 + 0.6 * (x < 0), 0,
                                                            1) - 0.03, 0.05)
    for _ in range(420):
        x, y = k.rng.uniform(-w / 2 + 0.08, w / 2 - 0.08), k.rng.uniform(0.03, d - 0.08)
        s = k.rng.uniform(0.02, 0.075)
        z = float(np.minimum(pile(np.array(x), np.array(y)), h)) * min(1, (d - y) / 0.4) ** 0.5
        k.ball("coal", (x, y, z), (s, s * 0.8, s * 0.7), 0.7, 1.8, 5)


def workbench(k, w, d, h):
    k.box("board", (-w / 2, 0, h - 0.07), (w / 2, d, h), 0.012)
    for x in (-w / 2 + 0.08, w / 2 - 0.08):
        for y in (0.08, d - 0.10):
            k.box("board", (x - 0.05, y - 0.05, 0), (x + 0.05, y + 0.05, h - 0.07), 0.008)
    k.box("board", (-w / 2 + 0.05, 0.05, 0.18), (w / 2 - 0.05, d - 0.08, 0.215), 0.006)
    k.box("paint_green", (0.55, d - 0.45, 0.215), (1.1, d - 0.12, 0.46), 0.01)
    k.lathe("paint_red", [(0, 0), (0.11, 0), (0.11, 0.28), (0.03, 0.34), (0.03, 0.38)], -0.8, d * 0.5, 0.215, 20)
    with k.at(0.95, d - 0.12, h):                                                             # vice
        k.box("iron", (-0.08, -0.14, 0), (0.08, 0.06, 0.05), 0.01)
        k.box("iron", (-0.07, -0.10, 0.05), (0.07, -0.03, 0.17), 0.012)
        k.box("iron", (-0.07, 0.02, 0.05), (0.07, 0.07, 0.17), 0.012)
        k.tube("steel", [(0, 0.05, 0.08), (0, 0.17, 0.08)], 0.014, 8)
        k.tube("steel", [(-0.08, 0.16, 0.08), (0.08, 0.16, 0.08)], 0.007, 8)
    k.box("board", (-w / 2 + 0.1, 0, h + 0.35), (w / 2 - 0.1, 0.025, h + 1.05), 0.004)          # tool board
    for i, x in enumerate(np.linspace(-w / 2 + 0.3, w / 2 - 0.3, 9)):
        long = 0.22 + 0.12 * ((i * 3) % 4) / 3
        k.box("steel", (x - 0.012, 0.03, h + 0.95 - long), (x + 0.012, 0.045, h + 0.95), 0.004)
        k.box("steel" if i % 2 else "oak", (x - (0.03 if i % 2 else 0.018), 0.028, h + 0.90),
              (x + (0.03 if i % 2 else 0.018), 0.05, h + 0.985), 0.008)
    p.papers(k, 0.0, d * 0.55, h, 3, 0.05, 0.2)
    k.box("canvas", (-0.13, d * 0.4, h), (0.13, d * 0.4 + 0.3, h + 0.012), 0.004)
    for i in range(5):
        p.jar(k, -0.9 + i * 0.12, 0.14 + 0.03 * (i % 2), h, 0.11, 0.04, "steel", "steel")
    # oil can
    k.lathe("brass", [(0, 0), (0.07, 0), (0.08, 0.09), (0.03, 0.13), (0.012, 0.15), (0.006, 0.24)], 0.45, 0.25, h, 18)


def strainer_basin(k, w, d, h):
    """Tiled trough at the wall; grating over grey water."""
    t = 0.09
    for lo, hi in (((-w / 2, 0, 0), (w / 2, t, h)), ((-w / 2, d - t, 0), (w / 2, d, h)), ((-w / 2, 0, 0), (-w / 2 + t, d, h)),
                   ((w / 2 - t, 0, 0), (w / 2, d, h))):
        k.box("concrete", lo, hi, 0.015)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(round(w / 0.14)), np.arange(5)))
    lo = np.stack([-w / 2 + i * 0.14 + 0.003, 0 * i + d - 0.012, j * 0.14 + 0.04], 1)
    keep = k.rng.random(len(i)) > 0.08
    k.box("tile_white", lo[keep], lo[keep] + (0.134, 0.022, 0.134), 0.004)
    k.box("concrete", (-w / 2, 0, 0), (w / 2, d, 0.10), 0.0)
    k.box("murk", (-w / 2 + t, t, 0.1), (w / 2 - t, d - t, h - 0.18), 0.0)
    for x in np.arange(-w / 2 + 0.13, 0.12, 0.055):
        k.box("rust", (x - 0.008, 0.04, h - 0.05), (x + 0.008, d - 0.04, h - 0.02), 0.002)
    for y in (0.12, d - 0.12):
        k.box("rust", (-w / 2 + 0.05, y - 0.012, h - 0.045), (0.12, y + 0.012, h - 0.025), 0.002)
    k.tube("rust", [(0.3, 0.02, 2.6), (0.3, 0.16, 2.5), (0.3, 0.17, h + 0.25), (0.3, 0.30, h + 0.12)], 0.06, 14, 5)
    p.flange(k, "rust", (0.3, 0.17, 1.7), 2, 0.06)
    k.box("brass", (-0.35, d, h * 0.42), (0.10, d + 0.006, h * 0.62), 0.003)
    p.crust_patch(k, 0.05, 0.05, 0.6, d - 0.05, h - 0.03, 1.0, 0.045)
