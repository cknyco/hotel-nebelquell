"""Small pieces that many props share. Local frame of every prop: the width runs along x, the back is y = 0, the front
faces +y, z is up. Whoever stands in front of it sees +x on the left."""
from math import cos, pi, sin

import numpy as np

from meshlib import circle, fbm, rect


def leg(k, mat, x, y, h, r, z=0.0):
    """Turned leg."""
    shape = [(0.55, 0), (0.75, 0.02), (0.5, 0.06), (0.62, 0.3), (0.95, 0.62), (0.6, 0.72), (1.0, 0.76), (0.6, 0.80), (1, 0.84),
             (1, 1)]
    k.lathe(mat, [(a * r, b * h) for a, b in shape], x, y, z, 14)


def legs(k, mat, w, d, h, r, inset=0.05, y0=0.0):
    for x in (-w / 2 + inset, w / 2 - inset):
        for y in (y0 + inset, y0 + d - inset):
            leg(k, mat, x, y, h, r)


def panel(k, mat, x0, z0, x1, z1, y, out=0.012, border=0.05):
    """Raised field with a moulded edge on a front at depth y."""
    k.rim(mat, rect(x0, z0, x1, z1), [(0, y), (0, y + out), (border * 0.35, y + out * 1.5), (border * 0.7, y + out * 0.4),
                                      (border, y)])
    if min(x1 - x0, z1 - z0) > border * 3:
        k.box(mat, (x0 + border * 1.4, y - 0.01, z0 + border * 1.4), (x1 - border * 1.4, y + out * 0.8, z1 - border * 1.4), 0.008)


def knob(k, mat, x, z, y, r=0.014):
    with k.at(x, y, z, lean=-pi / 2):
        k.lathe(mat, [(r * 0.4, 0), (r * 0.4, r), (r, r * 1.5), (r * 0.9, r * 2.3), (0, r * 2.6)], n=12)


def disc(k, mat, x, z, y, r, thick=0.01, n=32):
    """Flat round plate facing +y."""
    k.slab(mat, circle(x, z, r, n), y, y + thick)


LATER = False       # set by render.py --later: the room after what happens in it, see web/js/view/loader.js


def dial(k, face, x, z, y, r, rim="brass", hands=()):
    """Round instrument: a printed face under a rim, with hands as (angle clockwise from the top, length, width)."""
    disc(k, rim, x, z, y, r * 1.08, 0.02)
    k.card(f"picture:{face}", x + r, z - r, x - r, z + r, y + 0.0205)
    k.rim(rim, circle(x, z, r * 1.12), [(0, y), (0, y + 0.03), (r * 0.06, y + 0.045), (r * 0.16, y + 0.03), (r * 0.17, y + 0.02)])
    for angle, length, wide in hands:
        with k.at(x, y + 0.03, z, roll=-angle):
            k.box("ink", (-wide / 2, -0.002, -r * 0.12), (wide / 2, 0.002, r * length), 0.001)


def handle(k, mat, x, z, y, wide=0.1, out=0.03):
    """Bow handle."""
    k.tube(mat, [(x - wide / 2, y, z), (x - wide / 2, y + out, z), (x + wide / 2, y + out, z), (x + wide / 2, y, z)], 0.006, 8, 4)


def drawer(k, mat, x0, z0, x1, z1, y, pull="brass"):
    k.box(mat, (x0, y - 0.01, z0), (x1, y + 0.012, z1), 0.006)
    knob(k, pull, (x0 + x1) / 2, (z0 + z1) / 2, y + 0.012)


def papers(k, x, y, z, count=3, spread=0.12, size=0.21, mat="picture:letter"):
    """Loose sheets on a table."""
    for i in range(count):
        dx, dy, turn = k.rng.uniform(-spread, spread), k.rng.uniform(-spread, spread), k.rng.uniform(-0.7, 0.7)
        with k.at(x + dx, y + dy, z + 0.002 + 0.0015 * i, yaw=turn):
            s = size / 2
            k.sheet(mat, [[[-s, -s * 1.4, 0], [-s, s * 1.4, 0]], [[s, -s * 1.4, 0], [s, s * 1.4, 0]]], image=True)


def book_row(k, x0, x1, y, z, tallest, deep):
    """Upright books along x, some leaning, some missing."""
    x = x0
    while x < x1 - 0.03:
        thick, tall = k.rng.uniform(0.018, 0.055), tallest * k.rng.uniform(0.68, 0.97)
        if k.rng.random() < 0.06:
            x += k.rng.uniform(0.05, 0.16)
            continue
        with k.at(min(x, x1 - thick), y, z, roll=k.rng.choice([0, 0, 0, 0, 0.07, -0.05])):
            k.box("book", (0, 0.01, 0), (thick, deep * k.rng.uniform(0.75, 0.95), tall), 0.004)
        x += thick + 0.001


def book_pile(k, x, y, z, count, size=0.2):
    for _ in range(count):
        thick = k.rng.uniform(0.02, 0.045)
        with k.at(x, y, z, yaw=k.rng.uniform(-0.6, 0.6)):
            k.box("book", (-size / 2, -size * 0.7, 0), (size / 2, size * 0.7, thick), 0.004)
            k.box("paper", (-size / 2 + 0.006, -size * 0.7 - 0.0015, 0.004),
                  (size / 2 + 0.0015, size * 0.7 + 0.0015, thick - 0.004), 0.001)
        z += thick


def bottle(k, x, y, z, h=0.28, r=0.036, mat="glass_green"):
    k.lathe(mat, [(0, 0), (r, 0), (r, h * 0.58), (r * 0.8, h * 0.68), (r * 0.32, h * 0.78), (r * 0.32, h), (0, h)], x, y, z, 16)


def jar(k, x, y, z, h=0.16, r=0.045, mat="china", lid="brass"):
    k.lathe(mat, [(0, 0), (r, 0), (r, h * 0.85), (r * 0.8, h * 0.92)], x, y, z, 18)
    k.lathe(lid, [(r * 0.85, h * 0.9), (r * 0.85, h), (r * 0.2, h * 1.03), (r * 0.2, h * 1.12), (0, h * 1.14)], x, y, z, 18)


def candle(k, x, y, z, h, r=0.011, lit=True):
    k.lathe("wax", [(r * 1.5, 0), (r * 1.1, 0.012), (r, h * 0.6), (r * 0.9, h), (0, h - 0.004)], x, y, z, 10)
    if lit:
        k.lathe("flame", [(0, 0), (0.0055, 0.010), (0.0045, 0.02), (0, 0.04)], x, y, z + h + 0.004, 8)


def suitcase(k, mat, w, d, h, trim="brass"):
    """Lying on its base: w along x, d deep, h high."""
    k.box(mat, (-w / 2, 0, 0), (w / 2, d, h), 0.02)
    for x in (-w * 0.27, w * 0.27):
        k.box("leather", (x - 0.018, -0.004, -0.003), (x + 0.018, d + 0.004, h + 0.004), 0.004)
        k.box(trim, (x - 0.014, d + 0.003, h * 0.52), (x + 0.014, d + 0.012, h * 0.66), 0.003)
    for sx in (-1, 1):
        for z in (0.0, h - 0.05):
            k.box("leather", (sx * (w / 2 - 0.047), d - 0.045, z), (sx * (w / 2 + 0.003), d + 0.003, z + 0.05), 0.01)
    handle(k, "leather", 0, h * 0.6, d, 0.12, 0.035)


def wheel(k, mat, x, y, z, r, thick, spokes=8, tyre=None):
    """Wheel in the yz plane, its axle along x."""
    ring = np.linspace(0, 2 * pi, 29)
    k.tube(mat, [(x, y + r * cos(a), z + r * sin(a)) for a in ring], thick, 8)
    if tyre:
        k.tube(tyre, [(x, y + (r + thick) * cos(a), z + (r + thick) * sin(a)) for a in ring], thick * 0.9, 8)
    for a in np.linspace(0, 2 * pi, spokes, endpoint=False):
        k.tube(mat, [(x, y, z), (x, y + r * cos(a), z + r * sin(a))], thick * 0.4, 6)
    k.tube(mat, [(x - thick * 2.5, y, z), (x + thick * 2.5, y, z)], thick * 1.8, 12)


def handwheel(k, mat, x, z, y, r=0.09, spokes=5, turn=0.2):
    """Valve wheel facing +y, with its spindle."""
    k.tube(mat, [(x + r * cos(a), y, z + r * sin(a)) for a in np.linspace(0, 2 * pi, 25)], r * 0.12, 8)
    for a in np.linspace(0, 2 * pi, spokes, endpoint=False) + turn:
        k.tube(mat, [(x, y, z), (x + r * cos(a), y, z + r * sin(a))], r * 0.075, 6)
    k.tube("steel", [(x, y - 0.12, z), (x, y + 0.02, z)], r * 0.14, 10)


def flange(k, mat, p, axis, r):
    """Bolted collar on a pipe; axis 0, 1 or 2."""
    a, b = np.array(p, float), np.array(p, float)
    a[axis] -= 0.014
    b[axis] += 0.014
    k.tube(mat, [a, b], r * 1.55, 16)


def crust_lump(k, x, y, z, s, flat=0.75, mat="crust"):
    """One knobbly lump."""
    k.ball(mat, (x, y, z), (s * k.rng.uniform(0.8, 1.2), s * k.rng.uniform(0.8, 1.2), s * flat), 0.85, 3.4, 9)


def crust_patch(k, x0, y0, x1, y1, z, amount=1.0, size=0.07, mat="crust"):
    """Lumps of mineral crust strewn over an area, thicker in the middle."""
    for _ in range(int(70 * amount * max(0.25, (x1 - x0) * (y1 - y0)) ** 0.5)):
        u, v = k.rng.normal(0.5, 0.24, 2).clip(0, 1)
        s = size * k.rng.uniform(0.35, 1.2) * (1.2 - abs(u - 0.5) - abs(v - 0.5))
        crust_lump(k, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z, s, k.rng.uniform(0.4, 0.9), mat)


def crust_drip(k, x, y, z, length, r, mat="crust"):
    """One stalactite hanging from z."""
    bends = k.rng.uniform(-0.02, 0.02, (5, 2)) * length
    radii = r * np.array([1.5, 0.95, 0.6, 0.32, 0.05]) * k.rng.uniform(0.85, 1.15, 5)
    k.tube(mat, [(x + bx, y + by, z - length * t) for (bx, by), t in zip(bends, (0, 0.2, 0.45, 0.75, 1))], radii, 9, 3)


def rubble(k, x0, y0, x1, y1, height, count, mats=("rubble", "rubble", "board"), size=0.12):
    """Heap of broken plaster and wood; height(x, y) gives the surface."""
    for _ in range(count):
        x, y = k.rng.uniform(x0, x1), k.rng.uniform(y0, y1)
        s, mat = size * k.rng.uniform(0.3, 1.3), k.rng.choice(mats)
        with k.at(x, y, float(height(x, y)), k.rng.uniform(0, 6), k.rng.uniform(-0.7, 0.7), k.rng.uniform(-0.7, 0.7)):
            if mat == "board":
                k.box(mat, (-s * 2.5, -s * 0.3, -0.012), (s * 2.5, s * 0.3, 0.012), 0.003)
            else:
                k.ball(mat, (0, 0, 0), (s, s * 0.8, s * 0.45), 0.6, 2.2, 6)


def heap(x0, y0, x1, y1, top, seed=0, sharp=0.8):
    """Height function of a loose pile over a rectangle: 0 at the edge, about `top` in the middle."""
    def height(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        u, v = np.clip((x - x0) / (x1 - x0), 0, 1), np.clip((y - y0) / (y1 - y0), 0, 1)
        rise = (np.sin(pi * u) * np.sin(pi * v)).clip(0) ** sharp
        rough = fbm(np.stack([x.ravel() * 3, y.ravel() * 3, 0 * x.ravel()], 1), 4, seed).reshape(x.shape)
        return top * rise * (0.62 + 0.7 * rough)
    return height
