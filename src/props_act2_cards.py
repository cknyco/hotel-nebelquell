"""The card room and the director's office."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_dining as dining
import props_parts as p
from bl import text
from meshlib import rect
from props_wall import GOLD_FRAME


def _rings(k, x, y, z, sizes, wide):
    """Flat brass rings, one inside the other, each with six fields and a mark for every field."""
    for i, r in enumerate(sizes):
        k.lathe("brass", [(r - wide, 0), (r - wide, 0.012), (r - wide + 0.004, 0.015), (r - 0.004, 0.015), (r, 0.012), (r, 0)], x, y, z, 60)
        for j in range(6):
            a = j * pi / 3 + 0.2 * i
            c, s = cos(a), sin(a)
            k.tube("ink", [(x + c * (r - wide + 0.008), y + s * (r - wide + 0.008), z + 0.0155), (x + c * (r - 0.008), y + s * (r - 0.008),
                                                                                                    z + 0.0155)], 0.0022, 5)
            b, mid = a + pi / 6, r - wide / 2
            k.ball(("enamel_red", "ink", "case_teal")[i], (x + mid * cos(b), y + mid * sin(b), z + 0.0155), (wide * 0.2, wide * 0.2, 0.004), n=8)


def midnight_table(k, w, d, h):
    """Round table under green cloth for the Midnight Game: three brass rings in the middle, six chairs, unfinished drinks."""
    cy, r = d / 2, 0.92
    k.lathe("walnut", [(0.42, 0), (0.40, 0.05), (0.16, 0.10), (0.12, 0.2), (0.17, 0.35), (0.10, 0.5), (0.14, 0.62), (0.40, h - 0.05)], 0, cy, 0, 32)
    k.lathe("walnut", [(0, h - 0.06), (r - 0.05, h - 0.06), (r, h - 0.04), (r + 0.01, h - 0.02), (r, h - 0.002), (r - 0.08, h - 0.002)], 0, cy, 0, 72)
    k.lathe("velvet_green", [(0, h), (r - 0.08, h), (r - 0.075, h - 0.004)][::-1], 0, cy, 0, 72)
    k.lathe("brass", [(r - 0.082, h - 0.002), (r - 0.080, h + 0.0015), (r - 0.072, h - 0.002)], 0, cy, 0, 72)
    _rings(k, 0, cy, h, (0.34, 0.255, 0.17), 0.065)
    k.lathe("ivory", [(0, 0.006), (0.085, 0.006), (0.09, 0)][::-1], 0, cy, h, 32)
    k.lathe("brass", [(0.02, 0.006), (0.012, 0.02), (0.016, 0.05), (0.004, 0.09), (0, 0.092)], 0, cy, h, 14)                    # pointer
    k.box("brass", (-0.004, cy, h + 0.018), (0.004, cy + 0.30, h + 0.024), 0.001)
    for i in range(6):
        a = i * pi / 3 + pi / 6
        dining._chair(k, 0.76 * cos(a), cy + 0.76 * sin(a), a + pi / 2, 0.98)
    for i, (a, far, kind) in enumerate(((0.62, 0.66, 1), (1.55, 0.70, 0), (2.7, 0.62, 1), (3.75, 0.68, 0), (4.7, 0.60, 1), (5.75, 0.70, 0))):
        x, y = far * cos(a), cy + far * sin(a)
        q.goblet(k, x, y, h, 0.16, 0.034, "wine" if kind else None)
        with k.at(x * 0.80 - 0.06 * sin(a), cy + (y - cy) * 0.80 + 0.06 * cos(a), h + 0.001, a + pi / 2 + k.rng.uniform(-0.4, 0.4)):    # score sheets
            q.flat_card(k, "picture:letter", 0, 0, 0.001, 0.10, 0.14)
            k.tube("case_mustard", [(0.03, -0.04, 0.006), (0.05, 0.06, 0.006)], 0.0032, 6)
    k.lathe("glass", [(0, 0), (0.055, 0), (0.062, 0.03), (0.05, 0.03), (0.042, 0.008), (0, 0.008)], -0.55, cy - 0.20, h, 20)
    k.tube("board", [(-0.55, cy - 0.22, h + 0.022), (-0.50, cy - 0.27, h + 0.036)], 0.007, 8)                                    # a cigar
    for i in range(7):
        k.lathe(("enamel_red", "ivory", "ink")[i % 3], [(0, 0), (0.017, 0), (0.017, 0.004), (0, 0.004)], 0.47 + 0.03 * (i % 2), cy - 0.46, h + 0.0042 * i, 16)
    q.mask(k, "beetle", -0.36, cy - 0.55, h + 0.05, 2.7, 1.15)


def lectern(k, w, d, h):
    """Oak stand with the house book open on its slope."""
    k.box("walnut", (-0.27, 0.08, 0), (0.27, d - 0.08, 0.07), 0.015)
    k.box("walnut", (-0.20, 0.15, 0.07), (0.20, d - 0.18, 0.13), 0.012)
    k.lathe("walnut", [(0.10, 0.13), (0.075, 0.18), (0.055, 0.35), (0.075, 0.55), (0.05, 0.62), (0.06, 0.80), (0.11, 0.92)], 0, d * 0.46, 0, 20)
    with k.at(0, d * 0.48, h - 0.10, lean=-0.30):
        k.box("walnut", (-0.34, -0.26, -0.035), (0.34, 0.27, 0.0), 0.012)
        k.box("walnut", (-0.34, 0.245, 0.0), (0.34, 0.27, 0.035), 0.008)
        k.box("leather", (-0.31, -0.215, 0.0), (0.31, 0.235, 0.014), 0.006)
        u, v = np.meshgrid(np.linspace(-1, 1, 41), (-0.20, 0.0, 0.22), indexing="ij")
        rise = 0.016 + 0.034 * np.sqrt(np.clip(np.abs(u) * 6, 0, 1)) * (1 - 0.55 * np.abs(u))
        k.sheet("paper", np.stack([u * 0.29, v, rise], -1))
        for s in (-1, 1):
            t = np.linspace(0.06, 0.93, 12)
            lift = 0.0165 + 0.034 * np.sqrt(np.clip(t * 6, 0, 1)) * (1 - 0.55 * t) + 0.0012
            order = t if s < 0 else t[::-1]
            k.sheet("picture:letter", [[(s * a * 0.29, y, np.interp(a, t, lift)) for y in (0.205, -0.185)] for a in order],
                    image=True)
        for y in (0.0, 0.22):
            k.box("paper", (-0.285, y - 0.004 if y else -0.204, 0.014), (0.285, y if y else -0.198, 0.02), 0.001)
        k.sheet("velvet_red", [[(0.012 + 0.012 * i, -0.2 + 0.05 * j, 0.022 if j < 9 else 0.022 - 0.05 * (j - 8)) for j in range(11)] for i in (0, 1)])


def drinks_cabinet(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.02, 0, 0.08), (w / 2 - 0.02, d - 0.04, h - 0.04), 0.008)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d - 0.02, 0.10), 0.014)
    k.box("marble_dark", (-w / 2, 0, h - 0.04), (w / 2, d, h), 0.012)
    k.tube("brass", [(-w / 2 + 0.05, d + 0.02, 0.16), (w / 2 - 0.05, d + 0.02, 0.16)], 0.013, 12)
    front = d - 0.04
    for i, x0 in enumerate(np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 5)[:-1]):
        x1 = x0 + (w - 0.10) / 4
        if i in (0, 3):
            p.panel(k, "walnut", x0 + 0.02, 0.14, x1 - 0.02, h - 0.08, front, 0.014)
            p.knob(k, "brass", x1 - 0.05 if i == 0 else x0 + 0.05, 0.62, front + 0.012)
        else:                                                                                  # glazed doors with bottles behind
            k.box("ink", (x0 + 0.02, front - 0.003, 0.14), (x1 - 0.02, front + 0.001, h - 0.08), 0.0)
            for z in (0.16, 0.60):
                k.box("walnut", (x0 + 0.03, front, z - 0.012), (x1 - 0.03, front + 0.05, z), 0.003)
                for x in np.linspace(x0 + 0.09, x1 - 0.09, 4):
                    p.bottle(k, x, front + 0.028, z, 0.30, 0.026, k.rng.choice(["glass_green", "glass_amber"]))
            k.rim("walnut", rect(x0 + 0.01, 0.12, x1 - 0.01, h - 0.06), [(0, front), (0, front + 0.06), (0.03, front + 0.065), (0.035, front + 0.055)])
            k.box("glass", (x0 + 0.04, front + 0.056, 0.15), (x1 - 0.04, front + 0.058, h - 0.09), 0.0)
    for x, y, tall, mat in ((0.12, 0.15, 0.30, "glass_green"), (0.23, 0.12, 0.27, "glass_amber"), (0.33, 0.19, 0.24, "glass"), (-0.07, 0.13, 0.32, "glass_green"),
                            (-0.17, 0.18, 0.22, "glass_amber"), (0.88, 0.15, 0.31, "glass_green"), (-0.90, 0.16, 0.28, "glass_amber")):
        p.bottle(k, x, y, h, tall, 0.037, mat)
    k.lathe("silver", [(0, 0), (0.10, 0), (0.13, 0.12), (0.14, 0.20), (0.145, 0.205), (0.13, 0.20)], 0.02, 0.33, h, 28)                       # ice bucket
    for _ in range(9):
        k.ball("snow", (0.02 + k.rng.uniform(-0.08, 0.08), 0.33 + k.rng.uniform(-0.08, 0.08), h + 0.19), 0.035, 0.5, 3, 6)
    for x in (-0.33, -0.42, 0.42):
        q.goblet(k, x, 0.36, h, 0.15, 0.034)
    p.crust_patch(k, w / 2 - 0.5, 0.05, w / 2, d, h, 0.5, 0.035)


def billiard_lamp(k, w, d, h):
    """Brass bar with two green glass shades; the bulbs are at x = -0.35 and 0.35, at the lower edge."""
    with k.at(0, d / 2):
        k.tube("brass", [(-w / 2, 0, 0.42), (w / 2, 0, 0.42)], 0.016, 12)
        for s in (-1, 1):
            k.ball("brass", (s * w / 2, 0, 0.42), 0.028, n=10)
            k.tube("brass", [(s * 0.35, 0, 0.42), (s * 0.35, 0, 0.27)], 0.012, 10)
            k.lathe("brass", [(0.05, 0.20), (0.055, 0.225), (0.03, 0.27), (0.012, 0.29)], s * 0.35, 0, 0, 20)
            k.lathe("shade_green", [(d / 2, 0.0), (d / 2 - 0.004, 0.03), (d * 0.36, 0.13), (0.05, 0.205)], s * 0.35, 0, 0, 40)
            k.lathe("lamp_dead", [(d / 2 - 0.004, 0.002), (d * 0.355, 0.125), (0.048, 0.20)][::-1], s * 0.35, 0, 0, 40)
            k.lathe("brass", [(d / 2 + 0.003, -0.004), (d / 2 + 0.005, 0.004), (d / 2 - 0.002, 0.008)], s * 0.35, 0, 0, 40)
            k.lathe("bulb", [(0, 0.03), (0.03, 0.055), (0.03, 0.09), (0.016, 0.16)], s * 0.35, 0, 0, 12)
            k.tube("brass", [(s * 0.55, 0, 0.42), (s * 0.30, 0, 0.72), (0, 0, h - 0.02)], 0.007, 8)
        k.tube("brass", [(0, 0, 0.42), (0, 0, 1.35)], 0.010, 8)
        k.lathe("brass", [(0.06, 1.31), (0.05, 1.34), (0.02, 1.35)], n=20)


def mask_wall(k, w, d, h):
    """Twelve hooks with the names of animals under them; eleven masks, and the hare's hook is empty."""
    kinds = (("heron", "REIHER"), ("badger", "DACHS"), ("trout", "FORELLE"), ("moth", "MOTTE"), ("stag", "HIRSCH"), ("ibex", "STEINBOCK"),
             (None, "HASE"), ("marmot", "MURMEL"), ("frog", "FROSCH"), ("boar", "KEILER"), ("beetle", "KÄFER"), ("hedgehog", "IGEL"))
    k.box("velvet_green", (-w / 2 + 0.03, 0, 0.03), (w / 2 - 0.03, 0.02, h - 0.03), 0.0)
    k.rim("walnut", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, 0.04), (0.02, 0.055), (0.045, 0.045), (0.05, 0.02)])
    for i, (kind, name) in enumerate(kinds):
        x, z = w / 2 - 0.05 - (w - 0.10) * (i % 4 + 0.5) / 4, h - 0.05 - (h - 0.10) * (i // 4 + 0.46) / 3
        k.tube("brass", [(x, 0.02, z + 0.10), (x, 0.05, z + 0.09), (x, 0.055, z + 0.115)], 0.006, 7, 4)
        k.box("enamel", (x - 0.09, 0.02, z - 0.215), (x + 0.09, 0.026, z - 0.165), 0.003)
        text(k, "ink", name, 0.026, x, 0.0265, z - 0.203, "sans", 0.0006)
        if kind:
            q.mask(k, kind, x, 0.03, z, roll=k.rng.uniform(-0.09, 0.09), size=1.12)
        else:
            k.tube("silk_white", [(x, 0.05, z + 0.10), (x + 0.02, 0.045, z + 0.02), (x - 0.01, 0.04, z - 0.09)], 0.004, 6, 6)          # its ribbon stayed


# --------------------------------------------------------------------------------------------------------- office

def director_desk(k, w, d, h):
    """Seen from its front; the drawers are on the other side. Leather top, a bill spike, unpaid bills."""
    k.box("walnut", (-w / 2, 0, h - 0.05), (w / 2, d, h - 0.004), 0.014)
    k.box("leather", (-w / 2 + 0.08, 0.08, h - 0.006), (w / 2 - 0.08, d - 0.08, h), 0.0015)
    for x0, y0, x1, y1 in ((-w / 2 + 0.1, 0.10, w / 2 - 0.1, 0.106), (-w / 2 + 0.1, d - 0.106, w / 2 - 0.1, d - 0.10),
                           (-w / 2 + 0.1, 0.10, -w / 2 + 0.106, d - 0.10), (w / 2 - 0.106, 0.10, w / 2 - 0.1, d - 0.10)):
        k.box("gilt", (x0, y0, h - 0.001), (x1, y1, h + 0.0006), 0.0)
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 - 0.04), s * (w / 2 - 0.58)))
        k.box("walnut", (x0, 0.05, 0.08), (x1, d - 0.05, h - 0.05), 0.01)
        k.box("walnut", (x0 - 0.015, 0.035, 0), (x1 + 0.015, d - 0.035, 0.10), 0.014)
        p.panel(k, "walnut", x0 + 0.04, 0.15, x1 - 0.04, h - 0.10, d - 0.05, 0.016, 0.055)
        with k.at(0, d, 0, pi):
            for i in range(4):
                a, b = sorted((-x0 - 0.03, -x1 + 0.03))
                p.drawer(k, "walnut", a, 0.12 + i * 0.155, b, 0.265 + i * 0.155, d - 0.05)
        with k.at(s * (w / 2 - 0.04), d / 2, 0, -s * pi / 2):
            p.panel(k, "walnut", -d / 2 + 0.10, 0.15, d / 2 - 0.10, h - 0.10, 0.0, 0.016, 0.055)
    p.panel(k, "walnut", -w / 2 + 0.62, 0.22, w / 2 - 0.62, h - 0.10, d - 0.16, 0.016, 0.055)
    k.box("walnut", (-w / 2 + 0.56, d - 0.19, 0.12), (w / 2 - 0.56, d - 0.15, h - 0.05), 0.006)
    with k.at(0.03, 0.30, h, 0.0):                                                             # blotter
        k.box("leather_black", (-0.30, -0.19, 0), (0.30, 0.19, 0.008), 0.003)
        k.box("wool_cream", (-0.27, -0.185, 0.008), (0.27, 0.185, 0.0105), 0.001)
    p.papers(k, 0.05, 0.28, h + 0.011, 4, 0.08, 0.2, "picture:notice")
    k.lathe("brass", [(0, 0), (0.045, 0), (0.045, 0.012), (0.004, 0.018), (0.002, 0.20), (0, 0.21)], 0.42, 0.66, h, 18)                       # bills on a spike
    for i in range(16):
        with k.at(0.42, 0.66, h + 0.022 + 0.0075 * i, k.rng.uniform(0, 6), k.rng.uniform(-0.08, 0.08)):
            q.flat_card(k, "picture:notice", k.rng.uniform(-0.015, 0.015), 0, 0, 0.09, 0.13)
    k.box("marble_dark", (-0.52, 0.22, h), (-0.30, 0.36, h + 0.025), 0.006)                                                                   # inkstand
    for x in (-0.47, -0.35):
        k.lathe("glass", [(0, 0), (0.022, 0), (0.022, 0.03), (0.014, 0.035), (0.014, 0.045)], x, 0.29, h + 0.025, 14)
        k.lathe("ink", [(0, 0.004), (0.018, 0.004), (0.018, 0.02), (0, 0.02)], x, 0.29, h + 0.025, 12)
    k.tube("ivory", [(-0.40, 0.27, h + 0.035), (-0.36, 0.20, h + 0.12), (-0.31, 0.17, h + 0.21)], [0.002, 0.008, 0.001], 6, 6)
    k.lathe("silver", [(0, 0), (0.05, 0), (0.05, 0.022), (0, 0.024)], -0.45, 0.72, h, 24)                                                     # watch case, ash tray
    k.tube("board", [(-0.47, 0.72, h + 0.028), (-0.39, 0.70, h + 0.034)], 0.0085, 8)
    p.book_pile(k, 0.88, 0.24, h, 3, 0.19)
    with k.at(0.0, 0.02, 0, pi):                                                                                                               # his chair, pushed in
        k.cushion("leather", (-0.25, -0.40, 0.40), (0.25, 0.02, 0.49), 6, 0.02)
        k.tube("walnut", [(0, -0.2, 0.1), (0, -0.2, 0.42)], 0.03, 10)


def iron_safe(k, w, d, h):
    front = d - 0.03
    k.box("safe_paint", (-w / 2, 0, 0.06), (w / 2, front, h), 0.02)
    for x in (-w / 2 + 0.10, w / 2 - 0.10):
        for y in (0.1, front - 0.10):
            k.lathe("black_iron", [(0.05, 0), (0.05, 0.03), (0.03, 0.07)], x, y, 0, 14)
    k.box("safe_paint", (-w / 2 + 0.06, front, 0.13), (w / 2 - 0.06, front + 0.025, h - 0.07), 0.01)
    k.rim("brass", rect(-w / 2 + 0.10, 0.17, w / 2 - 0.10, h - 0.11), [(0, front + 0.025), (0, front + 0.028), (0.008, front + 0.028), (0.008, front + 0.025)])
    for z in (0.26, h - 0.20):
        k.tube("steel", [(-w / 2 + 0.055, front + 0.02, z - 0.07), (-w / 2 + 0.055, front + 0.02, z + 0.07)], 0.022, 12)
    k.box("brass", (-0.17, front + 0.025, h - 0.27), (0.17, front + 0.031, h - 0.20), 0.002)
    text(k, "ink", "DIREKTION", 0.028, 0, front + 0.0313, h - 0.249, "caps", 0.0006)
    for i in range(3):                                                                         # three number dials in a row
        x = (1 - i) * 0.19
        with k.at(x, front + 0.025, 0.84, lean=-pi / 2):
            k.lathe("brass", [(0.080, 0), (0.080, 0.008), (0.072, 0.012), (0, 0.012)], n=36)
            k.lathe("ivory", [(0.068, 0.0122), (0.040, 0.0125), (0, 0.0125)], n=36)
            k.lathe("steel", [(0.036, 0.012), (0.034, 0.034), (0.028, 0.040), (0, 0.040)], n=20)
        for j in range(10):
            a = j * 2 * pi / 10
            text(k, "ink", str(j), 0.013, x - 0.054 * sin(a), front + 0.0378, 0.8335 + 0.054 * cos(a), "sans", 0.0004)
        k.box("enamel_red", (x - 0.004, front + 0.026, 0.924), (x + 0.004, front + 0.031, 0.945), 0.001)
    p.handwheel(k, "brass", 0.0, 0.48, front + 0.10, 0.115, 5, 0.3)
    k.ball("brass", (0, front + 0.105, 0.48), 0.028, n=10)
    p.papers(k, -0.15, 0.30, h, 3, 0.05, 0.2)
    p.jar(k, 0.25, 0.28, h, 0.2, 0.06)
    p.crust_patch(k, -w / 2 - 0.05, front - 0.1, w / 2, front + 0.03, 0.0, 0.5, 0.045)


def plan_chest(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.02, 0, 0.10), (w / 2 - 0.02, d - 0.03, h - 0.04), 0.008)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d - 0.01, 0.12), 0.014)
    k.box("walnut", (-w / 2, 0, h - 0.04), (w / 2, d, h), 0.014)
    for i in range(7):
        z = 0.14 + i * (h - 0.20) / 7
        out = 0.10 if i == 4 else 0.0                                                          # one stands open
        k.box("walnut", (-w / 2 + 0.05, d - 0.04 if not out else d - 0.2, z), (w / 2 - 0.05, d - 0.015 + out, z + (h - 0.20) / 7 - 0.012), 0.006)
        if out:
            k.box("paper", (-w / 2 + 0.08, d - 0.05, z + 0.085), (w / 2 - 0.10, d + out - 0.03, z + (h - 0.2) / 7 - 0.008), 0.002)
        for x in (-w * 0.27, w * 0.27):
            p.handle(k, "brass", x, z + 0.045, d - 0.015 + out, 0.09, 0.022)
        k.box("ivory", (-0.05, d - 0.015 + out, z + 0.03), (0.05, d - 0.012 + out, z + 0.065), 0.001)
    q.flat_card(k, "picture:spring_map", -0.24, 0.50, h + 0.003, 0.93, 0.62, 0.06)
    q.flat_card(k, "picture:blueprint", 0.40, 0.36, h + 0.0015, 0.72, 0.48, -0.22)
    for x, y in ((-0.67, 0.25), (0.18, 0.78), (-0.68, 0.76)):                                  # brass weights on the corners
        k.lathe("brass", [(0, 0), (0.026, 0), (0.026, 0.016), (0.008, 0.022), (0.013, 0.036), (0, 0.040)], x, y, h + 0.003, 18)
    for i, (x, y, long) in enumerate(((0.62, 0.12, 0.62), (0.58, 0.19, 0.55))):
        k.tube("paper", [(x - long / 2, y, h + 0.032), (x + long / 2, y + 0.02, h + 0.032)], 0.030, 14)
    k.box("brass", (-0.10, 0.17, h + 0.004), (0.26, 0.195, h + 0.007), 0.001)


def _framed(k, w, h, name):
    k.rim("gilt", rect(-w / 2, 0, w / 2, h), GOLD_FRAME)
    k.card(name, w / 2 - 0.10, 0.10, -w / 2 + 0.10, h - 0.10, 0.012)
    for s in (-1, 1):
        for z in (0.05, h - 0.05):
            k.ball("gilt", (s * (w / 2 - 0.05), 0.045, z), (0.08, 0.022, 0.08), 0.35, 4, 10)


def director_portrait(k, w, d, h):
    _framed(k, w, h, "oil:director")
    k.box("brass", (-0.13, 0.05, 0.025), (0.13, 0.064, 0.065), 0.002)
    text(k, "ink", "LEOPOLD QUELL", 0.018, 0, 0.0645, 0.036, "caps", 0.0004)


def spring_map(k, w, d, h):
    k.rim("walnut", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, 0.035), (0.035, 0.03), (0.04, 0.012)])
    k.card("picture:spring_map", w / 2 - 0.035, 0.035, -w / 2 + 0.035, h - 0.035, 0.012)
    text(k, "ink", "NEBELQUELL  1891", 0.034, 0, 0.0125, h - 0.105, "caps", 0.0004)
