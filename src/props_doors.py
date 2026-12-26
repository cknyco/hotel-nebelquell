"""Doors: style, leaf and casing. Same frame as the windows; the opening is cut by sets.py and is always 2.4 m high."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import rect

HEIGHT = 2.4
BACK = -0.13        # front of the closed leaf, behind the face of the wall


def _casing(k, mat, w, head=True):
    k.rim(mat, rect(-w / 2, 0, w / 2, HEIGHT)[[1, 2, 3, 0]], [(-0.13, 0), (-0.13, 0.03), (-0.10, 0.045), (-0.05, 0.03),
                                                            (-0.015, 0.035), (0, 0.02), (0, BACK - 0.05)], closed=False)
    for s in (-1, 1):
        k.box(mat, (s * (w / 2 + 0.005), 0, 0), (s * (w / 2 + 0.15), 0.05, 0.22), 0.01)
    if head:
        k.box(mat, (-w / 2 - 0.17, 0, HEIGHT + 0.13), (w / 2 + 0.17, 0.06, HEIGHT + 0.22), 0.012)
        k.box(mat, (-w / 2 - 0.20, 0, HEIGHT + 0.22), (w / 2 + 0.20, 0.09, HEIGHT + 0.26), 0.012)


def _leaf(k, mat, x0, x1, knob_x, fields=((0.18, 0.88), (1.02, 1.5), (1.62, 2.22))):
    k.box(mat, (x0 + 0.004, BACK - 0.05, 0.008), (x1 - 0.004, BACK, HEIGHT - 0.006), 0.006)
    for z0, z1 in fields:
        p.panel(k, mat, x0 + 0.12, z0, x1 - 0.12, z1, BACK, 0.014, 0.055)
    k.box("brass", (x0 + 0.05, BACK, 0.03), (x1 - 0.05, BACK + 0.004, 0.14), 0.002)
    if knob_x is not None:
        k.box("brass", (knob_x - 0.028, BACK, 0.92), (knob_x + 0.028, BACK + 0.008, 1.16), 0.006)
        k.tube("brass", [(knob_x, BACK, 1.08), (knob_x, BACK + 0.055, 1.08),
                         (knob_x + 0.12 * np.sign(x0 + x1 - 2 * knob_x), BACK + 0.06, 1.075)], [0.011, 0.012, 0.009], 10, 5)
        k.box("ink", (knob_x - 0.004, BACK + 0.006, 0.965), (knob_x + 0.004, BACK + 0.0095, 0.99), 0.001)


def wood(k, w):
    _casing(k, "walnut", w)
    _leaf(k, "walnut", -w / 2, w / 2, -w / 2 + 0.07)


def double(k, w):
    _casing(k, "walnut", w)
    _leaf(k, "walnut", 0, w / 2, 0.06)
    _leaf(k, "walnut", -w / 2, 0, -0.06)
    k.box("walnut", (-0.02, BACK - 0.01, 0), (0.02, BACK + 0.02, HEIGHT), 0.006)
    k.slab("walnut", [(-0.45, HEIGHT + 0.26), (0.45, HEIGHT + 0.26), (0, HEIGHT + 0.42)], 0, 0.06)
    p.crust_patch(k, -w / 2, -0.1, w / 2, -0.02, 0.0, 0.25, 0.03)


def metal(k, w):
    k.rim("paint_grey", rect(-w / 2, 0, w / 2, HEIGHT)[[1, 2, 3, 0]], [(-0.09, 0), (-0.09, 0.02), (0, 0.02), (0, BACK - 0.05)],
          closed=False)
    k.box("paint_green", (-w / 2 + 0.005, BACK - 0.05, 0.01), (w / 2 - 0.005, BACK, HEIGHT - 0.008), 0.008)
    for z in (0.10, 0.85, 1.55, 2.27):
        k.box("paint_green", (-w / 2 + 0.03, BACK, z - 0.04), (w / 2 - 0.03, BACK + 0.012, z + 0.04), 0.004)
    for x in (-w / 2 + 0.07, w / 2 - 0.07):
        k.box("paint_green", (x - 0.04, BACK, 0.06), (x + 0.04, BACK + 0.010, HEIGHT - 0.06), 0.004)
    xs, zs = np.meshgrid(np.linspace(-w / 2 + 0.07, w / 2 - 0.07, 7), (0.10, 0.85, 1.55, 2.27))
    for x, z in zip(xs.ravel(), zs.ravel()):
        k.ball("paint_green", (x, BACK + 0.012, z), 0.011, n=6)
    for z in (0.35, 1.2, 2.05):                                                               # hinges
        k.tube("steel", [(w / 2 - 0.01, BACK + 0.015, z - 0.09), (w / 2 - 0.01, BACK + 0.015, z + 0.09)], 0.018, 10)
    k.box("steel", (-w / 2 + 0.05, BACK + 0.01, 1.0), (-w / 2 + 0.13, BACK + 0.03, 1.24), 0.006)
    k.tube("steel", [(-w / 2 + 0.09, BACK + 0.02, 1.13), (-w / 2 + 0.09, BACK + 0.075, 1.13), (-w / 2 + 0.25, BACK + 0.075, 1.13)],
           0.013, 10)
    k.tube("steel", [(-w / 2 - 0.05, BACK + 0.035, 1.62), (-w / 2 + 0.36, BACK + 0.035, 1.62)], 0.014, 10)          # bolt
    for x in (-w / 2 + 0.08, -w / 2 + 0.3):
        k.box("steel", (x - 0.02, BACK + 0.01, 1.585), (x + 0.02, BACK + 0.05, 1.655), 0.004)
    k.box("paint_yellow", (-w / 2 + 0.12, BACK + 0.001, 1.84), (w / 2 - 0.12, BACK + 0.003, 1.92), 0.001)


def sluice(k, w):
    """Bronze water gate with a big wheel, half grown over."""
    k.rim("bronze", rect(-w / 2, 0, w / 2, HEIGHT)[[1, 2, 3, 0]],
          [(-0.18, 0), (-0.18, 0.07), (-0.14, 0.09), (-0.04, 0.09), (0, 0.05), (0, BACK - 0.05)], closed=False)
    for x in (-w / 2 - 0.09, w / 2 + 0.09):
        for z in np.arange(0.15, 2.4, 0.25):
            k.ball("bronze", (x, 0.09, z), 0.022, n=8)
    for x in np.linspace(-w / 2, w / 2, 7):
        k.ball("bronze", (x, 0.09, HEIGHT + 0.09), 0.022, n=8)
    k.box("bronze", (-w / 2 + 0.005, BACK - 0.08, 0.01), (w / 2 - 0.005, BACK, HEIGHT - 0.01), 0.02)
    for z in (0.3, 0.8, 1.7, 2.15):
        k.box("bronze", (-w / 2 + 0.04, BACK, z - 0.05), (w / 2 - 0.04, BACK + 0.04, z + 0.05), 0.012)
    p.disc(k, "bronze", 0, 1.25, BACK, 0.24, 0.045, 36)
    p.handwheel(k, "brass", 0, 1.25, BACK + 0.15, 0.27, 6)
    for a in np.arange(12) * pi / 6:
        k.ball("bronze", (0.2 * cos(a), BACK + 0.045, 1.25 + 0.2 * sin(a)), 0.016, n=6)
    for s in (-1, 1):
        for _ in range(110):
            z = min(abs(k.rng.normal(0, 0.6)), 2.4)
            p.crust_lump(k, s * (w / 2 + k.rng.normal(0.05, 0.06)), k.rng.uniform(-0.06, 0.08), z,
                         k.rng.uniform(0.02, 0.075) * (1.3 - 0.35 * z), 1.0)


def oak(k, w):
    """Planks with iron bands and a ring, in a frame of old beams: chapel, tower, wine cellar."""
    for s in (-1, 1):
        k.box("oak", (s * w / 2, -0.18, 0), (s * (w / 2 + 0.15), 0.045, HEIGHT + 0.02), 0.014)
        k.box("sandstone", (s * (w / 2 - 0.005), -0.2, 0), (s * (w / 2 + 0.17), 0.055, 0.20), 0.014)
    k.box("oak", (-w / 2 - 0.20, -0.18, HEIGHT), (w / 2 + 0.20, 0.055, HEIGHT + 0.18), 0.016)
    k.box("black_iron", (-w / 2, BACK - 0.06, 0), (w / 2, BACK - 0.05, HEIGHT), 0.0)
    n = 6
    for i in range(n):
        x0 = -w / 2 + i * w / n
        k.box("oak", (x0 + 0.003, BACK - 0.05, 0.012), (x0 + w / n - 0.003, BACK + k.rng.uniform(-0.004, 0.002), HEIGHT - 0.006), 0.008)
    for z in (0.34, 1.22, 2.06):
        k.box("black_iron", (-w / 2 + 0.16, BACK, z - 0.035), (w / 2 - 0.01, BACK + 0.012, z + 0.035), 0.004)
        k.slab("black_iron", [(-w / 2 + 0.17, z - 0.03), (-w / 2 + 0.17, z + 0.03), (-w / 2 + 0.10, z + 0.055), (-w / 2 + 0.05, z), (-w / 2 + 0.10, z - 0.055)],
               BACK, BACK + 0.012)
        for x in np.arange(-w / 2 + 0.22, w / 2 - 0.03, w / n):
            k.ball("black_iron", (x, BACK + 0.014, z), (0.016, 0.010, 0.016), n=7)
    p.disc(k, "black_iron", -w / 2 + 0.13, 1.03, BACK, 0.055, 0.010, 20)
    k.tube("black_iron", [(-w / 2 + 0.13 + 0.058 * sin(a), BACK + 0.030 + 0.008 * cos(a), 0.99 - 0.058 * cos(a)) for a in np.linspace(0, 2 * pi, 25)], 0.0085, 8)
    k.box("black_iron", (-w / 2 + 0.05, BACK, 0.76), (-w / 2 + 0.20, BACK + 0.014, 0.89), 0.006)
    k.box("ink", (-w / 2 + 0.121, BACK + 0.012, 0.79), (-w / 2 + 0.139, BACK + 0.0155, 0.85), 0.001)


def lift(k, w):
    """Lift that runs on water pressure: a slim brass frame, a folding gate, and the lit cabin behind it."""
    top = HEIGHT
    k.rim("brass", rect(-w / 2, 0, w / 2, top)[[1, 2, 3, 0]], [(-0.045, 0), (-0.045, 0.03), (-0.03, 0.042), (-0.012, 0.03), (0, 0.02), (0, -0.32)], closed=False)
    crown = np.vstack([[(w / 2 + 0.045, top + 0.02)], [(x, top + 0.30 + 0.20 * np.sqrt(1 - (x / (w / 2 + 0.045)) ** 2)) for x in np.linspace(w / 2 + 0.045, -w / 2 - 0.045,
                                                            25)], [(-w / 2 - 0.045, top + 0.02)]])
    k.slab("walnut", crown, 0, 0.035)
    k.rim("brass", crown, [(0, 0), (0, 0.05), (0.018, 0.055), (0.026, 0.035)])
    k.box("enamel", (-0.37, 0.035, top + 0.065), (0.37, 0.048, top + 0.235), 0.004)
    k.rim("case_teal", rect(-0.358, top + 0.077, 0.358, top + 0.223), [(0, 0.048), (0, 0.050), (0.008, 0.050), (0.008, 0.048)])
    text(k, "case_teal", "AUFZUG", 0.085, 0, 0.0485, top + 0.108, "sans", 0.001)
    for i, a in enumerate(np.linspace(-1.1, 1.1, 5)):                                          # which floor it is on
        k.ball("ivory" if i != 1 else "dial_glow", (0.13 * sin(a), 0.037, top + 0.27 + 0.13 * cos(a)), (0.017, 0.008, 0.017), n=8)
    k.slab("brass", [(-0.008, top + 0.27), (0.008, top + 0.27), (0.075, top + 0.355), (0.062, top + 0.362)], 0.036, 0.044)
    # the cabin: walnut and mirror, a globe under its ceiling, a chequered floor
    x0, back = w / 2 + 0.02, -1.62
    k.box("walnut", (-x0 - 0.04, back - 0.04, 0), (x0 + 0.04, back, top + 0.02), 0.0)
    for s in (-1, 1):
        k.box("walnut", (s * x0, back, 0), (s * (x0 + 0.04), -0.30, top + 0.02), 0.0)
        with k.at(s * x0, (back - 0.36) / 2, 0, s * pi / 2):
            half = (-0.36 - back) / 2 - 0.05
            p.panel(k, "walnut", -half, 0.14, half, 0.92, 0.0, 0.014)
            p.panel(k, "walnut", -half, 1.02, half, 2.2, 0.0, 0.014)
    k.box("cream", (-x0, back, top - 0.02), (x0, -0.30, top + 0.02), 0.0)
    n = 6
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n), np.arange(n)))
    lo = np.stack([-x0 + i * 2 * x0 / n + 0.001, back + j * (-back) / n + 0.001, 0 * i - 0.02], 1)
    for mat, odd in (("floor_light", 0), ("floor_dark", 1)):
        pick = (i + j) % 2 == odd
        k.box(mat, lo[pick], lo[pick] + (2 * x0 / n - 0.002, -back / n - 0.002, 0.020), 0.002)
    p.panel(k, "walnut", -x0 + 0.08, 0.14, x0 - 0.08, 0.92, back, 0.014)
    k.rim("brass", rect(-x0 + 0.14, 1.04, x0 - 0.14, 2.12), [(0, back), (0, back + 0.03), (0.025, back + 0.02)])
    k.box("mirror", (-x0 + 0.16, back, 1.06), (x0 - 0.16, back + 0.010, 2.10), 0.0)
    k.tube("brass", [(-x0 + 0.05, back + 0.07, 0.97), (x0 - 0.05, back + 0.07, 0.97)], 0.016, 10)
    k.lathe("globe", [(0.05, -0.02), (0.12, -0.06), (0.13, -0.12), (0.08, -0.19), (0, -0.21)][::-1], 0, back / 2 - 0.15, top - 0.03, 24)
    k.lathe("brass", [(0.09, -0.03), (0.07, 0.0)], 0, back / 2 - 0.15, top - 0.02, 24)
    # folding gate, pulled almost shut
    a, b, bars, y = -w / 2 + 0.015, w / 2 - 0.05, 9, -0.13
    xs = np.linspace(a, b, bars)
    for x in xs:
        k.box("brass", (x - 0.007, y - 0.008, 0.02), (x + 0.007, y + 0.008, top - 0.03), 0.002)
    zs = np.linspace(0.12, top - 0.12, 7)
    for x, x2 in zip(xs, xs[1:]):
        for z, z2 in zip(zs, zs[1:]):
            for u, v, dy in ((z, z2, 0.010), (z2, z, -0.010)):
                k.tube("brass", [(x, y + dy, u), (x2, y + dy, v)], 0.0048, 5)
    k.box("brass", (b - 0.012, y - 0.02, 0.02), (b + 0.022, y + 0.02, top - 0.03), 0.005)
    p.handle(k, "brass", b + 0.005, 1.08, y + 0.018, 0.0001, 0.045)
    k.tube("brass", [(b + 0.005, y + 0.05, 0.96), (b + 0.005, y + 0.05, 1.20)], 0.010, 8)
    for z in (0.012, top - 0.02):
        k.box("brass", (-w / 2, y - 0.022, z - 0.012), (w / 2, y + 0.022, z + 0.008), 0.003)
    for s in (-1, 1):
        for _ in range(26):
            p.crust_lump(k, s * (w / 2 + k.rng.normal(0.02, 0.03)), k.rng.uniform(-0.05, 0.05), min(abs(k.rng.normal(0, 0.16)), 0.8), k.rng.uniform(0.010, 0.034), 0.9)


# The house signs are German in every language version of the game; the interface names the rooms in the player's language.
SIGNS = {"lobby": "Empfangshalle", "office": "Portier", "dining": "Speisesaal", "kitchen": "Küche",
         "gallery": "Wintergalerie", "library": "Lesesaal", "treatment": "Hydrotherapie", "boiler": "Kesselraum",
         "baths": "Badehaus", "spring": "Quellkammer", "station": "Seilbahn",
         "corridor": "Obergeschoss", "room22": "Zimmer 22", "room14": "Zimmer 14", "cardroom": "Spielzimmer", "ballroom": "Ballsaal",
         "direction": "Direktion", "surgery": "Ordination", "chapel": "Kapelle", "tower": "Glockenturm", "laundry": "Wäscherei",
         "winecellar": "Weinkeller"}


def plate(k, label, style):
    """Enamel plate with the name of the room behind, above the door."""
    z, half = {"wood": 2.71, "double": 2.86, "oak": 2.63}.get(style, 2.62), 0.041 * len(label) + 0.09
    k.box("enamel", (-half, 0, z), (half, 0.02, z + 0.17), 0.006)
    k.rim("case_teal", rect(-half + 0.012, z + 0.012, half - 0.012, z + 0.158),
          [(0, 0.02), (0, 0.022), (0.008, 0.022), (0.008, 0.02)])
    text(k, "case_teal", label.upper(), 0.075, 0, 0.021, z + 0.048, "sans", 0.001)


def sign(k, door):
    """The lift has its own sign."""
    if door["to"] and door["style"] != "lift":
        plate(k, SIGNS[door["to"]], door["style"])


STYLES = {"wood": wood, "double": double, "metal": metal, "sluice": sluice, "oak": oak, "lift": lift}
CASINGS = {"oak": 0.15, "lift": 0.03}       # how far the frames reach over the wall; sets_act2.py cuts the panelling there
