"""Windows. The wall opening behind them is cut by sets.py; y = 0 is the inner face of the wall, the outside is at y < 0."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from meshlib import arch, circle, rect

REVEAL = 0.18       # how far the glass sits back in the wall


def outline(name, w, h, z=0.0):
    """Shape of the opening; sets.py uses it too."""
    if name in ("arched_window", "broken_window", "belfry_arch"):
        return arch(-w / 2, z, w / 2, z + h, w * 0.42, 22)
    if name in ("round_window", "chapel_rose"):
        return circle(0, z + h / 2, w / 2, 40)
    return rect(-w / 2, z, w / 2, z + h)


def _outside(k, w, h):
    """The view, and snow piled on the outer sill."""
    k.card("scene:night", w * 1.6 + 1.2, -h * 0.55, -w * 1.6 - 1.2, h * 1.5, -1.6)


def _snowy_sill(k, w, deep=0.16, high=0.13):
    def height(x, y):
        drifted = (0.5 + 0.5 * np.abs(x / (w / 2)) ** 1.5) * (0.8 + 0.2 * np.sin(x * 9))
        return high * drifted * np.clip(1.2 - (-REVEAL - y) / deep, 0, 1)
    k.field("snow", -w / 2, -REVEAL - deep, w / 2, -REVEAL - 0.02, height, 0.03)


def _bars(k, mat, w, h, columns, rows, line, thick=0.024, top=None):
    """Glazing bars; `line(x)` gives the height of the head above x."""
    for i in range(1, columns):
        x = -w / 2 + w * i / columns
        k.box(mat, (x - thick / 2, -REVEAL - 0.015, 0), (x + thick / 2, -REVEAL + 0.02, line(x)), 0.005)
    for j in range(1, rows):
        z = (top or h) * j / rows
        k.box(mat, (-w / 2, -REVEAL - 0.015, z - thick / 2), (w / 2, -REVEAL + 0.02, z + thick / 2), 0.005)


def _sill(k, mat, w, out=0.07):
    k.box(mat, (-w / 2 - 0.08, -REVEAL, -0.05), (w / 2 + 0.08, out, 0.0), 0.012)
    k.box(mat, (-w / 2 - 0.04, -0.02, -0.12), (w / 2 + 0.04, out * 0.5, -0.05), 0.012)


CASING = [(-0.11, 0), (-0.11, 0.022), (-0.09, 0.035), (-0.045, 0.026), (-0.012, 0.03), (0, 0.018), (0, -REVEAL)]
SASH = [(0, -REVEAL - 0.03), (0, -REVEAL + 0.03), (0.045, -REVEAL + 0.03), (0.05, -REVEAL + 0.015), (0.05, -REVEAL - 0.03)]


def _curtain(k, mat, x0, x1, z0, z1, y=0.09, tie=True):
    """Heavy curtain, gathered at x1 (towards the wall) when tied."""
    u, v = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, 1, 30), indexing="ij")
    waist = 1 - 0.55 * np.exp(-((v - 0.38) / 0.22) ** 2) if tie else 1 + 0 * v
    x = x1 + (x0 - x1) * u * waist
    fold = 0.034 * np.sin(u * 2 * pi * 6.5 + np.sin(v * 5) * 0.5) * (0.6 + 0.4 * v)
    k.sheet(mat, np.stack([x, y + fold, z0 + (z1 - z0) * v + 0.01 * np.sin(u * 40) * (v < 0.02)], -1))


def tall_window(k, w, d, h):
    _outside(k, w, h)
    k.rim("cream", rect(-w / 2, 0, w / 2, h), CASING)
    k.rim("cream", rect(-w / 2, 0, w / 2, h), SASH)
    k.box("pane", (-w / 2 + 0.03, -REVEAL - 0.004, 0.03), (w / 2 - 0.03, -REVEAL, h - 0.03), 0.001)
    _bars(k, "cream", w, h, 4, 5, lambda x: h)
    k.box("cream", (-0.035, -REVEAL - 0.02, 0), (0.035, -REVEAL + 0.045, h), 0.008)
    k.box("cream", (-w / 2, -REVEAL - 0.02, h * 0.76), (w / 2, -REVEAL + 0.045, h * 0.76 + 0.07), 0.008)
    _sill(k, "cream", w)
    _snowy_sill(k, w)
    k.tube("brass", [(-w / 2 - 0.32, 0.10, h + 0.17), (w / 2 + 0.32, 0.10, h + 0.17)], 0.018)
    for s in (-1, 1):
        k.ball("brass", (s * (w / 2 + 0.34), 0.10, h + 0.17), 0.035, n=10)
        k.tube("brass", [(s * (w / 2 + 0.25), 0, h + 0.17), (s * (w / 2 + 0.25), 0.10, h + 0.17)], 0.01, 8)
        _curtain(k, "velvet_red", s * (w / 2 - 0.2), s * (w / 2 + 0.3), -0.78, h + 0.16)
        k.tube("gilt", [(s * (w / 2 + 0.31), 0.02, 0.3), (s * (w / 2 + 0.2), 0.16, 0.24), (s * (w / 2 + 0.07), 0.10, 0.31)], 0.012,
               8, 6)


def _shards(k, x0, z0, x1, z1):
    """What is left of one pane in the putty: a ragged hole with some of its rim missing too."""
    a = np.sort(k.rng.uniform(0, 2 * pi, 11))
    c, s = np.cos(a), np.sin(a)
    out = np.minimum((x1 - x0) / 2 / np.abs(c).clip(1e-3), (z1 - z0) / 2 / np.abs(s).clip(1e-3))
    middle, inner = np.array([(x0 + x1) / 2, (z0 + z1) / 2]), out * k.rng.uniform(0.35, 1.0, 11)
    edge = lambda i, r: tuple(middle + r[i % 11] * np.array([c[i % 11], s[i % 11]]))
    for i in range(11):
        if k.rng.random() < 0.6 and (a[(i + 1) % 11] - a[i]) % (2 * pi) < 1.4:
            k.slab("pane", [edge(i, out), edge(i + 1, out), edge(i + 1, inner), edge(i, inner)], -REVEAL - 0.004, -REVEAL)


def _arched(k, w, h, broken):
    _outside(k, w, h)
    edge = arch(-w / 2, 0, w / 2, h, w * 0.42, 22)
    k.rim("cream", edge, CASING)
    k.rim("cream", edge, SASH)
    spring, rise = h - w * 0.42, w * 0.42

    def line(x):
        return spring + rise * np.sqrt(max(0.0, 1 - (x / (w / 2)) ** 2))
    columns, rows = 6, 4
    _bars(k, "cream", w, h, columns, rows, line, 0.026, spring)
    k.box("cream", (-w / 2, -REVEAL - 0.02, spring - 0.03), (w / 2, -REVEAL + 0.045, spring + 0.03), 0.008)
    for s in (-1, 1):
        k.box("cream", (s * w / 6 - 0.03, -REVEAL - 0.02, 0), (s * w / 6 + 0.03, -REVEAL + 0.045, line(w / 6)), 0.008)
    if not broken:
        k.slab("pane", arch(-w / 2 + 0.02, 0.02, w / 2 - 0.02, h - 0.02, rise, 22), -REVEAL - 0.004, -REVEAL)
    else:
        for i in range(columns):
            for j in range(rows + 1):
                x0, x1 = -w / 2 + w * i / columns, -w / 2 + w * (i + 1) / columns
                z0, z1 = spring * j / rows, min(spring * (j + 1) / rows, line((x0 + x1) / 2)) if j < rows else line((x0 + x1) / 2)
                hole = k.rng.random() < 0.72 - 0.12 * j
                if not hole:
                    k.slab("pane", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], -REVEAL - 0.004, -REVEAL)
                else:
                    _shards(k, x0, z0, x1, z1)
    _sill(k, "cream", w, 0.1)
    _snowy_sill(k, w)


def arched_window(k, w, d, h):
    _arched(k, w, h, False)


def broken_window(k, w, d, h):
    _arched(k, w, h, True)
    k.field("snow", -w / 2, -REVEAL - 0.1, w / 2, 0.12, lambda x,
            y: 0.16 * np.exp(-(x / (w * 0.42)) ** 4) * np.clip((0.12 - y) / 0.12, 0, 1) ** 0.5
            * (0.9 + 0.2 * np.sin(x * 7)), 0.03)


def small_window(k, w, d, h):
    _outside(k, w, h)
    k.rim("sage", rect(-w / 2, 0, w / 2, h), CASING)
    k.rim("sage", rect(-w / 2, 0, w / 2, h), SASH)
    k.box("pane", (-w / 2 + 0.03, -REVEAL - 0.004, 0.03), (w / 2 - 0.03, -REVEAL, h - 0.03), 0.001)
    _bars(k, "sage", w, h, 4, 2, lambda x: h)
    k.box("sage", (-0.035, -REVEAL - 0.02, 0), (0.035, -REVEAL + 0.045, h), 0.008)
    _sill(k, "tile_kitchen", w, 0.05)
    _snowy_sill(k, w, high=0.2)
    p.bottle(k, 0.55, 0.0, 0, 0.2, 0.03, "glass_amber")
    p.jar(k, 0.35, -0.02, 0, 0.13)


def frosted_window(k, w, d, h):
    _outside(k, w, h)
    k.rim("paint_cream", rect(-w / 2, 0, w / 2, h), [(-0.03, 0), (-0.03, 0.012), (0, 0.012), (0, -REVEAL)])
    k.rim("paint_cream", rect(-w / 2, 0, w / 2, h), SASH)
    k.box("pane_frosted", (-w / 2 + 0.03, -REVEAL - 0.004, 0.03), (w / 2 - 0.03, -REVEAL, h - 0.03), 0.001)
    _bars(k, "paint_cream", w, h, 5, 3, lambda x: h, 0.02)
    k.box("tile_white", (-w / 2 - 0.02, -REVEAL, -0.03), (w / 2 + 0.02, 0.04, 0), 0.008)
    p.handle(k, "brass", 0.0, h * 0.5, -REVEAL + 0.03, 0.12, 0.03)


def round_window(k, w, d, h):
    _outside(k, w, h)
    edge = circle(0, h / 2, w / 2, 40)
    k.rim("bronze", edge, [(-0.10, 0), (-0.10, 0.03), (-0.06, 0.05), (0, 0.03), (0, -REVEAL)])
    k.rim("bronze", edge, SASH)
    k.slab("pane", circle(0, h / 2, w / 2 - 0.03, 40), -REVEAL - 0.004, -REVEAL)
    k.rim("bronze", circle(0, h / 2, w * 0.2, 28), [(0, -REVEAL - 0.02), (0, -REVEAL + 0.02), (0.03, -REVEAL + 0.02),
                                                    (0.03, -REVEAL - 0.02)])
    for a in np.arange(8) * pi / 4:
        k.tube("bronze", [(cos(a) * w * 0.2, -REVEAL, h / 2 + sin(a) * w * 0.2),
                          (cos(a) * w * 0.48, -REVEAL, h / 2 + sin(a) * w * 0.48)], 0.014, 8)
    for a in np.arange(16) * pi / 8 + 0.2:
        k.ball("bronze", (cos(a) * (w / 2 + 0.075), 0.035, h / 2 + sin(a) * (w / 2 + 0.075)), 0.013, n=6)


def glass_dome(k, w, d, h):
    """Shallow glass roof over an opening in the ceiling; z = 0 is just under the ceiling."""
    rise, n, m = 1.5, 12, 5
    def shell(u, v, lift=0.0):
        a, r = u * 2 * pi, v
        return np.stack([np.cos(a) * r * w / 2, d / 2 + np.sin(a) * r * d / 2, h + 0.15 + (rise + lift) * (1 - r ** 2) + 0 * a], -1)
    u, v = np.meshgrid(np.linspace(0, 1, 49), np.linspace(0, 1, 9), indexing="ij")
    k.sheet("pane", shell(u, v))
    for a in np.linspace(0, 1, 2 * n, endpoint=False):
        k.tube("paint_cream", shell(np.full(9, a), np.linspace(0.12, 1, 9)), 0.028, 6)
    for r in np.linspace(0.12, 1, m):
        k.tube("paint_cream", shell(np.linspace(0, 1, 49), np.full(49, r)), 0.03 if r < 1 else 0.08, 6)
    top = shell(u, v, 0.05)
    keep = np.sin(u * 2 * pi * 2 + 1.1) * 0.2 + v
    top[..., 2] += np.where(keep > 0.62, 0.05, -0.3)                                          # snow lies on parts of the glass
    k.sheet("snow", top)
