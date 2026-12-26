"""Floors and ceilings, room by room."""

import numpy as np

import sets_act2 as act2
import sets_shell as shell
from meshlib import fbm
from world import ROOMS

POOL = [3.65, 3.05, 11.35, 8.95]        # hole in the floor under the great pool
SPRING = [3.96, 4.76, 7.04, 7.04]         # and under the spring basin


def lay_base(k, w, d, holes=(), mat="grout"):
    """Concrete under the floor, and through the doorways."""
    c = shell.cells(-0.4, -0.4, w + 0.4, d + 0.4, holes)
    k.box(mat, np.insert(c[:, :2], 2, -0.3, 1), np.insert(c[:, 2:], 2, -0.012, 1), 0.0)


def floor(k, name, w, d):
    checker = lambda a, b: lambda i, j: a if (i + j) % 2 else b
    holes = ({"baths": [POOL], "spring": [SPRING]} | act2.HOLES).get(name, [])
    if name != "station":
        lay_base(k, w, d, holes)
    act2.floor(k, name, w, d)
    if name == "lobby":
        shell.tiles(k, -0.25, -0.25, w + 0.25, d + 0.25, 0.5, checker("floor_light", "floor_dark"))
    if name == "office":
        shell.planks(k, "parquet", -0.2, 0, w + 0.2, d, 0.14)
    if name == "dining":
        shell.herringbone(k, "parquet", w + 0.5, d)
    if name == "kitchen":
        shell.tiles(k, -0.2, 0, w, d + 0.2, 0.2, lambda i, j: "tile_black" if (i % 4 == 0 and j % 4 == 0) else "tile_floor",
                    missing=0.012)
    if name == "gallery":
        shell.planks(k, "parquet", -0.2, -0.2, w + 0.2, d + 0.2, 0.16, 2.6)
    if name == "library":
        shell.herringbone(k, "parquet", w + 0.5, d, 0.48, 0.096)
    if name == "treatment":
        shell.tiles(k, -0.2, -0.2, w + 0.2, d, 0.15, lambda i,
                    j: "tile_teal" if i in (4, 5) or j in (4, 5) or i in (62, 63) or j in (54, 55) else "tile_floor", missing=0.01)
    if name == "boiler":
        shell.flagstones(k, "flag", w + 0.2, d + 0.2)
    if name == "baths":
        def pick(i, j):
            if min(abs(i - 18), abs(i - 58), abs(j - 15), abs(j - 45)) < 1:
                return "tile_teal"
            return "tile_black" if i % 6 == 0 and j % 6 == 0 else "tile_floor"
        shell.tiles(k, -0.2, 0, w, d + 0.2, 0.2, pick, holes, 0.006)
    if name == "spring":
        shell.flagstones(k, "flag", w, d, 0.95, holes)
        k.box("bronze", (4.3, -0.3, -0.03), (5.9, 0.0, 0.002), 0.004)
    if name == "station":
        deck = 8.42
        k.box("concrete", (-0.3, -0.4, -0.9), (w + 0.3, deck, -0.012), 0.02)
        nx, ny = 12, 7
        i, j = (a.ravel() for a in np.meshgrid(np.arange(nx), np.arange(ny)))
        lo = np.stack([i * w / nx + 0.004, j * deck / ny + 0.004, 0 * i - 0.012], 1)
        shell.slabs(k, "tread", lo, lo + (w / nx - 0.008, deck / ny - 0.008, 0.012), 0.002, 0.0008, 0.0015)
        for a, b in zip(lo[:, 0], lo[:, 1]):
            for dx in (0.05, w / nx - 0.06):
                for dy in (0.05, deck / ny - 0.06):
                    k.ball("steel", (a + dx, b + dy, 0), (0.013, 0.013, 0.005), n=5)
        k.box("paint_yellow", (0, deck - 0.36, -0.002), (w, deck - 0.24, 0.0025), 0.001)


def roof(k, name, mat, w, d, h):
    dome = ROOMS["baths"]["decor"][0]
    x, y = dome["pos"][:2]
    hole = [x - dome["size"][0] / 2 + 0.05, y - dome["size"][1] / 2 + 0.05, x + dome["size"][0] / 2 - 0.05,
            y + dome["size"][1] / 2 - 0.05]
    if name == "spring":
        u, v = np.meshgrid(np.arange(-0.5, w + 0.6, 0.12), np.arange(-0.5, d + 0.6, 0.12), indexing="ij")
        bump = fbm(np.stack([u.ravel(), v.ravel(), 0 * u.ravel()], 1) * 0.7, 5, 4).reshape(u.shape)
        k.sheet("rock", np.stack([u, v, h - 0.35 + 1.0 * bump], -1)[::-1])
        return
    if name == "station":
        k.box("board", np.array([[i * 0.25 - 0.3, -0.3, h] for i in range(59)]),
              np.array([[i * 0.25 - 0.056, 10.6, h + 0.04] for i in range(59)]), 0.004)
        for a in np.linspace(0.6, w - 0.6, 5):                                               # roof trusses
            k.box("paint_green", (a - 0.06, 0, h - 0.42), (a + 0.06, 10.4, h - 0.34), 0.01)
            k.box("paint_green", (a - 0.06, 0, h - 0.10), (a + 0.06, 10.4, h - 0.02), 0.01)
            for i in range(10):
                k.tube("paint_green", [(a, i * 1.04, h - 0.38 + 0.3 * (i % 2)), (a, (i + 1) * 1.04, h - 0.08 - 0.3 * (i % 2))],
                       0.022, 6)
        return
    if name in act2.STYLES:
        act2.roof(k, name, mat, w, d, h)
        return
    shell.ceiling(k, mat, w, d, h, hole if name == "baths" else None)
    if name == "lobby":
        shell.beams(k, "walnut", w, d, h, 4, 3, 0.24, 0.24)
        shell.rosette(k, "cream", 6.5, 4.3, h, 0.7)
    if name == "dining":
        for a in (3.2, 6.1, 9.0):
            shell.rosette(k, "cream", a, 4.75, h, 0.75)
        shell.beams(k, "cream", w, d, h, 4, 1, 0.26, 0.16)
    if name == "gallery":
        for a in (4.25, 7.55, 10.75, 13.35, 15.9, 18.0, 21.0):
            k.box("cream", (a - 0.11, 0, h - 0.16), (a + 0.11, d, h), 0.02)
            for y0, y1 in ((0, 0.05), (d - 0.05, d)):
                k.box("cream", (a - 0.11, y0, 0), (a + 0.11, y1, h), 0.015)
    if name == "library":
        shell.beams(k, "walnut", w, d, h, 4, 4, 0.16, 0.18)
    if name == "office":
        shell.beams(k, "oak", w, d, h, 4, 1, 0.14, 0.14)
    if name == "boiler":
        for a in np.linspace(1.5, w - 1.5, 4):
            k.box("rust", (a - 0.09, 0, h - 0.03), (a + 0.09, d, h - 0.005), 0.003)
            k.box("rust", (a - 0.012, 0, h - 0.24), (a + 0.012, d, h - 0.02), 0.002)
            k.box("rust", (a - 0.09, 0, h - 0.26), (a + 0.09, d, h - 0.235), 0.003)
    if name in ("kitchen", "treatment"):
        for a in (w * 0.3, w * 0.72):
            k.box("ceiling", (a - 0.14, 0, h - 0.2), (a + 0.14, d, h), 0.02)
        k.tube("paint_cream", [(0.0, d * 0.8, h - 0.28), (w, d * 0.8, h - 0.28)], 0.045)
        k.tube("copper", [(0.0, d * 0.8 + 0.13, h - 0.25), (w, d * 0.8 + 0.13, h - 0.25)], 0.02)
        for a in np.linspace(0.8, w - 0.8, 5):
            k.box("steel", (a - 0.012, d * 0.8 - 0.08, h - 0.33), (a + 0.012, d * 0.8 + 0.18, h - 0.2), 0.003)
