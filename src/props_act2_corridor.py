"""The upper corridor: what stands, hangs and lies before the numbered doors."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
from bl import text
from meshlib import fbm


def _castors(k, w, d, inset=0.05, r=0.05):
    for x in (-w / 2 + inset, w / 2 - inset):
        for y in (inset, d - inset):
            k.ball("rubber", (x, y, r), (0.016, r, r), n=10)
            k.tube("brass", [(x, y, r), (x, y, r * 2.4)], 0.012, 8)


def room_service(k, w, d, h):
    top = 0.78
    _castors(k, w, d, 0.07)
    for x in (-w / 2 + 0.07, w / 2 - 0.07):
        k.tube("brass", [(x, 0.07, 0.1), (x, 0.07, top)], 0.012, 8)
        k.tube("brass", [(x, d - 0.07, 0.1), (x, d - 0.07, top)], 0.012, 8)
    k.tube("brass", [(-w / 2 + 0.07, 0.07, top), (-w / 2 + 0.01, 0.07, h), (-w / 2 + 0.01, d - 0.07, h), (-w / 2 + 0.07, d - 0.07, top)],
           0.012, 8, 6)
    k.box("walnut", (-w / 2 + 0.05, 0.05, 0.26), (w / 2 - 0.05, d - 0.05, 0.285), 0.006)
    k.box("walnut", (-w / 2 + 0.05, 0.05, top - 0.03), (w / 2 - 0.02, d - 0.05, top - 0.003), 0.006)
    q.draped(k, "linen", -w / 2 + 0.05, 0.05, w / 2 - 0.02, d - 0.05, top, (0.2, 0.2, 0.05, 0.24))
    for x, y in ((-0.22, 0.24), (0.30, 0.17)):
        k.lathe("china", [(0, 0.004), (0.09, 0.004), (0.135, 0.018), (0.138, 0.022), (0.09, 0.010), (0, 0.010)], x, y, top, 30)
    k.lathe("silver", [(0.125, 0.012), (0.128, 0.018), (0.124, 0.03), (0.118, 0.07), (0.09, 0.115), (0.045, 0.14), (0.010, 0.147),
                       (0.010, 0.160), (0.019, 0.168), (0.017, 0.182), (0, 0.187)], -0.22, 0.24, top, 36)                 # the dome
    for _ in range(7):
        k.ball("crust", (0.30 + k.rng.normal(0, 0.035), 0.17 + k.rng.normal(0, 0.035), top + 0.022), 0.028, 0.5, 3, 7)
    for x in (-0.40, -0.05, 0.455):
        k.box("silver", (x - 0.007, 0.13, top + 0.002), (x + 0.007, 0.33, top + 0.006), 0.002)
    k.lathe("silver", [(0, 0), (0.045, 0), (0.05, 0.02), (0.058, 0.08), (0.04, 0.14), (0.028, 0.17), (0.03, 0.18), (0.012, 0.20),
                       (0, 0.205)], 0.02, 0.13, top, 24)
    k.lathe("china", [(0, 0), (0.022, 0), (0.028, 0.03), (0.012, 0.09), (0.016, 0.11)], -0.02, 0.45, top, 14)
    k.tube("leaf_dead", [(-0.02, 0.45, top + 0.08), (-0.03, 0.46, top + 0.2), (-0.07, 0.49, top + 0.22)], 0.003, 5, 5)
    k.ball("velvet_red", (-0.075, 0.495, top + 0.215), 0.02, 0.6, 5, 8)
    q.folded(k, "sheet_white", 0.2, d / 2, 0.285, 0.36, 0.3, 4)
    p.bottle(k, -0.25, d / 2, 0.285, 0.3, 0.038)


def linen_cart(k, w, d, h):
    """Canvas sack on wheels, sheets in piles on the board over it."""
    _castors(k, w, d, 0.07, 0.06)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for y in (0.05, d - 0.05):
            k.tube("steel", [(x, y, 0.12), (x, y, 0.76)], 0.013, 8)
    a, z = np.meshgrid(np.linspace(0, 2 * pi, 80), np.linspace(0, 1, 14), indexing="ij")
    ring = lambda t: np.sign(t) * np.abs(t) ** 0.35
    swell = 1 - 0.05 * np.sin(z * pi) + 0.018 * np.sin(a * 17 + z * 6) * (1 - z)
    k.sheet("canvas", np.stack([(w / 2 - 0.06) * ring(np.cos(a)) * swell, d / 2 + (d / 2 - 0.05) * ring(np.sin(a)) * swell,
                                0.17 + 0.57 * z], -1))
    k.box("canvas", (-w / 2 + 0.08, 0.08, 0.165), (w / 2 - 0.08, d - 0.08, 0.18), 0.004)
    k.box("oak", (-w / 2, 0, 0.755), (w / 2, d, 0.785), 0.008)
    k.tube("steel", [(-w / 2 + 0.05, 0.05, 0.78), (-w / 2 + 0.02, 0.05, h), (-w / 2 + 0.02, d - 0.05, h), (-w / 2 + 0.05, d - 0.05, 0.78)],
           0.013, 8, 6)
    # where the flare lies the pile is exactly 0.95 high
    q.folded(k, "sheet_white", 0.42, d / 2, 0.785, 0.46, 0.44, 5, 0.033)
    q.folded(k, "sheet_white", -0.06, d / 2 - 0.02, 0.785, 0.44, 0.42, 8, 0.036)
    q.folded(k, "wool_grey", -0.49, d / 2, 0.785, 0.30, 0.40, 4, 0.05)
    q.draped(k, "linen", 0.52, d - 0.09, 0.70, d - 0.05, 0.80, (0.0, 0.0, 0.05, 0.36), 0.01)
    text(k, "ink", "WÄSCHE", 0.07, 0, d - 0.035, 0.46, "caps", 0.001)
    p.crust_patch(k, -w / 2, 0.1, -w / 2 + 0.5, d, 0.0, 0.35, 0.04)


def doorman(k, w, d, h):
    """Clockwork figure in livery: one hand raised, a blank enamel face, a plate on the chest."""
    cy = d * 0.45
    k.lathe("walnut", [(0.30, 0), (0.30, 0.05), (0.27, 0.07), (0.27, 0.13), (0.29, 0.15), (0.29, 0.17)], 0, cy, 0, 36)
    k.lathe("brass", [(0.302, 0.012), (0.306, 0.025), (0.302, 0.038)], 0, cy, 0, 36)
    for s in (-1, 1):
        k.tube("piano", [(s * 0.075, cy, 0.24), (s * 0.08, cy, 0.60), (s * 0.075, cy, 0.95)], [0.058, 0.066, 0.085], 14, 5)
        k.tube("livery", [(s * 0.115, cy + 0.052, 0.26), (s * 0.128, cy + 0.03, 0.9)], 0.007, 6)
        q.shoe(k, "piano", s * 0.08, cy + 0.045, 0.17, -s * 0.18, size=1.15)
    k.lathe("livery", [(0.20, 0.78), (0.185, 0.90), (0.165, 1.02), (0.185, 1.16), (0.215, 1.32), (0.205, 1.42), (0.12, 1.475),
                       (0.06, 1.49)], 0, cy, 0, 32)
    k.lathe("leather_black", [(0.172, 0.99), (0.176, 1.01), (0.172, 1.035)], 0, cy, 0, 32)
    k.box("brass", (-0.03, cy + 0.165, 0.985), (0.03, cy + 0.183, 1.04), 0.005)
    for s in (-1, 1):
        for z in (1.09, 1.17, 1.25, 1.33, 1.40):
            k.ball("brass", (s * 0.075, cy + np.interp(z, (1.02, 1.32, 1.42), (0.155, 0.202, 0.185)), z), 0.012, n=8)
        k.lathe("gilt", [(0.075, 0), (0.07, 0.018), (0.02, 0.025)], s * 0.215, cy, 1.405, 16)                               # epaulettes
        for a in np.linspace(0, 2 * pi, 15):
            k.tube("gilt", [(s * 0.215 + 0.07 * cos(a), cy + 0.07 * sin(a), 1.41), (s * 0.215 + 0.075 * cos(a), cy + 0.075 * sin(a),
                                                                                    1.36)], 0.006, 5)
    # the arm on the side of the door is raised, the other one lies on the back
    k.tube("livery", [(0.215, cy, 1.38), (0.275, cy + 0.05, 1.15), (0.27, cy + 0.20, 1.10), (0.255, cy + 0.27, 1.24)],
           [0.058, 0.050, 0.046, 0.040], 12, 6)
    k.lathe("gilt", [(0.046, 0), (0.046, 0.03)], 0.255, cy + 0.27, 1.22, 14)
    k.cushion("sheet_white", (0.21, cy + 0.255, 1.25), (0.30, cy + 0.29, 1.36), 4)
    for i, x in enumerate((0.222, 0.245, 0.268, 0.291)):
        k.tube("sheet_white", [(x, cy + 0.272, 1.33), (x, cy + 0.270, 1.42 + 0.012 * (i in (1, 2)))], 0.0105, 8)
    k.tube("sheet_white", [(0.215, cy + 0.275, 1.29), (0.185, cy + 0.28, 1.34)], 0.0115, 8)
    k.tube("livery", [(-0.215, cy, 1.38), (-0.27, cy - 0.06, 1.15), (-0.19, cy - 0.17, 1.02)], [0.058, 0.05, 0.042], 12, 6)
    k.box("brass", (-0.105, cy + 0.192, 1.20), (0.105, cy + 0.215, 1.30), 0.006)
    text(k, "ink", "NUR MIT", 0.024, 0, cy + 0.2155, 1.256, "caps", 0.0008)
    text(k, "ink", "MASKE", 0.024, 0, cy + 0.2155, 1.215, "caps", 0.0008)
    k.lathe("brass", [(0.045, 1.48), (0.04, 1.52), (0.046, 1.54)], 0, cy, 0, 18)
    k.ball("enamel", (0, cy, 1.66), (0.098, 0.105, 0.135), n=22)
    for s in (-1, 1):                                                                         # two slits, no mouth
        k.box("ink", (s * 0.040 - 0.019, cy + 0.088, 1.678), (s * 0.040 + 0.019, cy + 0.0995, 1.686), 0.001)
    k.tube("brass", [(0.0995 * cos(a), cy + 0.1065 * sin(a), 1.66) for a in np.linspace(-0.4, pi + 0.4, 30)], 0.003, 5)
    k.lathe("livery", [(0.103, 1.745), (0.108, 1.76), (0.112, 1.86), (0, 1.868)], 0, cy, 0, 28)
    k.lathe("gilt", [(0.110, 1.752), (0.114, 1.765), (0.111, 1.778)], 0, cy, 0, 28)
    k.lathe("brass", [(0.012, 1.865), (0.014, 1.885), (0, 1.895)], 0, cy, 0, 10)
    k.tube("brass", [(0, cy - 0.19, 1.22), (0, 0.03, 1.22)], 0.012, 8)                          # the key in his back
    for s in (-1, 1):
        k.tube("brass", [(s * 0.05 + 0.04 * cos(a), 0.035, 1.22 + 0.032 * sin(a)) for a in np.linspace(0, 2 * pi, 17)], 0.008, 6)
    for a in np.linspace(0, 2 * pi, 26, endpoint=False):                                          # the crust has reached his ankles
        k.ball("crust", (0.29 * cos(a), cy + 0.29 * sin(a), 0.0), k.rng.uniform(0.02, 0.05), 0.8, 3.4, 8)


def swinging_lamp(k, w, d, h):
    """Hangs askew on its chain, the shade dented on one side. Its bulb is at the lower edge."""
    foot, top = np.array((-0.02, d / 2, 0.25)), np.array((0.13, d / 2 + 0.04, h))
    k.lathe("brass", [(0.055, h - 0.03), (0.05, h - 0.01), (0.03, h)], *top[:2], 0, 18)
    for i, t in enumerate(np.arange(0.0, 1.0, 0.05)):
        c, turn = top + (foot - top) * t, i % 2 * pi / 2
        k.tube("black_iron", [c + (0.012 * cos(a) * cos(turn), 0.012 * cos(a) * sin(turn), 0.026 * sin(a)) for a in np.linspace(0, 2 * pi,
                                                            11)], 0.004, 5)
    with k.at(-0.03, d / 2, -0.05, 0.5, 0.10, 0.17):
        a, t = np.meshgrid(np.linspace(0, 2 * pi, 49), np.linspace(0, 1, 9), indexing="ij")
        dent = 1 - 0.22 * np.exp(-((a - 2.2) / 0.35) ** 2) * (1 - t)
        for mat, lift in (("paint_green", 0.004), ("enamel", 0.0)):
            r = np.interp(t, (0, 0.55, 0.8, 1), (w / 2, w * 0.36, 0.08, 0.05)) * dent + lift
            z = np.interp(t, (0, 0.55, 0.8, 1), (0.05, 0.14, 0.22, 0.27)) + lift
            grid = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
            k.sheet(mat, grid if lift else grid[::-1])
        k.lathe("brass", [(0.05, 0.26), (0.03, 0.30), (0.012, 0.32)], n=16)
        k.lathe("bulb", [(0, 0.055), (0.03, 0.08), (0.033, 0.11), (0.018, 0.18), (0.018, 0.22)], n=14)


def skylight(k, w, d, h):
    """Frame of a roof light whose panes are gone; the hole in the ceiling belongs to sets_act2.py."""
    with k.at(0, d / 2):
        for x in (-w / 2, w / 2):
            k.box("cream", (x - 0.05, -d / 2 - 0.05, -0.03), (x + 0.05, d / 2 + 0.05, 0.03), 0.01)
        for y in (-d / 2, d / 2):
            k.box("cream", (-w / 2, y - 0.05, -0.03), (w / 2, y + 0.05, 0.03), 0.01)
        for x in np.linspace(-w / 2, w / 2, 5):
            k.box("rust", (x - 0.015, -d / 2, 0.55), (x + 0.015, d / 2, 0.59), 0.003)
        for y in (-d / 2, 0, d / 2):
            k.box("rust", (-w / 2, y - 0.015, 0.55), (w / 2, y + 0.015, 0.59), 0.003)
        for i in range(8):                                                                    # what is left of the glass, and the snow on it
            x, y = -w / 2 + (i % 4 + 0.5) * w / 4, (-0.25 if i < 4 else 0.25) * d
            if i in (0, 5, 7):
                k.plate("pane", [(x - w / 8, y - d / 4), (x + w / 8 * 0.6, y - d / 4), (x - w / 8, y + d / 4)], 0.585, 0.589)
        for s in (-1, 1):
            k.field("snow", -w / 2 - 0.05, s * d / 2 - 0.10, w / 2 + 0.05, s * d / 2 + 0.10,
                    lambda x, y: 0.60 + 0.10 * np.clip(1 - np.abs(y - s * d / 2) / 0.10, 0, 1) ** 0.5 * (0.7 + 0.3 * np.sin(x * 7 + s)), 0.04)
        for _ in range(15):
            x = k.rng.uniform(-w / 2, w / 2)
            k.lathe("glass", [(0, -k.rng.uniform(0.08, 0.3)), (0.013, 0), (0, 0.01)], x, k.rng.choice([-1, 1]) * d / 2, 0.55, 7)


def shoe_marks(k, w, d, h):
    """A film of dust, and in it two clean soles, side by side."""
    n, step = 58, 0.0105
    x, y = (a.ravel() for a in np.meshgrid((np.arange(n) - n / 2) * step, d / 2 + 0.08 + (np.arange(n) - n / 2) * step, indexing="ij"))
    u, v = np.abs(x) - 0.066, y - d / 2 - 0.08
    sole = np.minimum(np.hypot(u / 0.046, (v + 0.055) / 0.100), np.hypot((u + 0.004) / 0.034, (v - 0.100) / 0.046))
    rough = fbm(np.stack([x * 14, y * 14, 0 * x], 1), 4, 5)
    keep = (sole > 1) & (np.hypot(x / 0.27, v / 0.25) + 0.9 * (rough - 0.5) < 0.95)
    corners = np.array([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)]) * step
    k.add("dust_film", np.stack([x, y, 0 * x + 0.0032], 1)[keep][:, None] + corners, [np.arange(4)[None]])
