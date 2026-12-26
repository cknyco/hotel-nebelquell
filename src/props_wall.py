"""Things on walls, tables and floors of the hotel: pictures, clocks, telephones, rugs, decorations."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import arch, circle, rect

GOLD_FRAME = [(0, 0), (0, 0.03), (0.02, 0.06), (0.045, 0.045), (0.06, 0.055), (0.085, 0.025), (0.10, 0.03), (0.105, 0.012)]


def key_rack(k, w, d, h):
    k.box("walnut", (-w / 2, 0, 0), (w / 2, 0.03, h), 0.008)
    k.rim("walnut", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, d * 0.7), (0.03, d * 0.75), (0.04, 0.03)])
    k.box("walnut", (-w / 2 - 0.04, 0, h), (w / 2 + 0.04, d, h + 0.05), 0.015)
    cols, rows = 13, 4
    for i in range(cols):
        for j in range(rows):
            x, z = -w / 2 + 0.11 + i * (w - 0.22) / (cols - 1), 0.17 + j * 0.25
            k.box("brass", (x - 0.022, 0.03, z + 0.055), (x + 0.022, 0.033, z + 0.08), 0.001)
            k.tube("brass", [(x, 0.03, z + 0.03), (x, 0.055, z + 0.028), (x, 0.06, z + 0.04)], 0.003, 6)
            if k.rng.random() < 0.6:
                k.tube("brass", [(x, 0.052, z + 0.028), (x, 0.045, z - 0.02)], 0.0035, 6)
                k.lathe("enamel_red" if (i + j) % 5 == 0 else "brass", [(0, 0), (0.02, 0.01), (0.017, 0.05), (0, 0.055)], x, 0.052,
                        z - 0.08, 10)


def wall_clock(k, w, d, h):
    r = w * 0.42
    k.slab("walnut", circle(0, h / 2, w / 2, 40), 0, 0.07)
    k.rim("walnut", circle(0, h / 2, w / 2, 40), [(0, 0), (0, 0.09), (0.03, 0.12), (0.05, 0.08)])
    p.dial(k, "clock_face", 0, h / 2, 0.06, r - 0.04, hands=((0.61, 0.52, 0.03), (1.05, 0.80, 0.018)))
    k.box("walnut", (-0.10, 0, -0.34), (0.10, 0.08, 0.05), 0.012)
    k.box("glass", (-0.07, 0.08, -0.31), (0.07, 0.083, 0.0), 0.001)
    k.tube("brass", [(0.0, 0.082, 0.02), (0.03, 0.082, -0.22)], 0.003, 6)
    p.disc(k, "brass", 0.033, -0.25, 0.08, 0.04, 0.006)


def _painting(k, w, h, name, frame):
    k.rim(frame, rect(-w / 2, 0, w / 2, h), GOLD_FRAME)
    k.card(name, w / 2 - 0.10, 0.10, -w / 2 + 0.10, h - 0.10, 0.012)
    for s in (-1, 1):
        for z in (0.05, h - 0.05):
            k.ball(frame, (s * (w / 2 - 0.05), 0.045, z), (0.07, 0.02, 0.07), 0.35, 4, 10)


def oil_painting(k, w, d, h):
    _painting(k, w, h, "oil:founder", "gilt")


def winter_landscape(k, w, d, h):
    _painting(k, w, h, "oil:landscape", "gilt")


def wall_mirror(k, w, d, h):
    k.rim("gilt", rect(-w / 2, 0, w / 2, h), GOLD_FRAME)
    k.box("mirror", (-w / 2 + 0.09, 0, 0.09), (w / 2 - 0.09, 0.015, h - 0.09), 0.0)
    k.slab("gilt", [(-0.5, h - 0.02), (0.5, h - 0.02), (0.28, h + 0.12), (0, h + 0.2), (-0.28, h + 0.12)], 0, 0.04)
    for x in np.linspace(-0.3, 0.3, 5):
        k.ball("gilt", (x, 0.04, h + 0.06), (0.05, 0.03, 0.05), 0.3, 4, 8)
    p.crust_patch(k, -w / 2, 0.0, -w / 2 + 0.7, 0.06, 0.02, 0.9, 0.05)


RUGS = {"cardroom": "rug_card", "room14": "rug_rose", "direction": "rug_office", "room22": "rug_ours"}     # one of its own for every room


def rug(k, w, d, h):
    long_x = w > d
    u, v = np.meshgrid(np.linspace(-0.5, 0.5, 60), np.linspace(-0.5, 0.5, 60), indexing="ij")
    x, y = (u * w, d / 2 + v * d) if long_x else (v * w, d / 2 + u * d)
    lift = 0.008 + 0.0025 * np.sin(x * 5 + y * 3) + 0.0025 * np.sin(y * 7 - x * 2)
    grid = np.stack([x, y, lift], -1)
    k.sheet("picture:" + RUGS.get(k.room, "rug"), grid if long_x else grid[:, ::-1], image=True)
    for s in (-1, 1):                                                                         # fringe
        for t in np.linspace(-0.49, 0.49, int(min(w, d) * 60)):
            a = np.array([s * w / 2, d / 2 + t * d, 0.004] if long_x else [t * w, d / 2 + s * d / 2, 0.004])
            out = np.array([s * 0.05, k.rng.uniform(-0.01, 0.01), -0.002] if long_x else [k.rng.uniform(-0.01, 0.01), s * 0.05,
                                                            -0.002])
            k.tube("linen", [a, a + out], 0.0022, 4)


def carpet_runner(k, w, d, h):
    u, v = np.meshgrid(np.linspace(-0.5, 0.5, 240), np.linspace(-0.5, 0.5, 24), indexing="ij")
    x, y = u * w, d / 2 + v * d
    waves, crease = np.sin(x * 3.1 + y) * np.sin(y * 5 + x * 0.7), np.exp(-((x + 5 + y * 0.4) / 0.08) ** 2)
    k.sheet("picture:runner_fan" if k.room == "corridor" else "picture:runner", np.stack([x, y, 0.005 + 0.003 * waves + 0.004 * crease], -1), image=True)


def desk_lamp(k, w, d, h):
    with k.at(0, d / 2):
        k.lathe("brass", [(0, 0), (0.085, 0), (0.08, 0.012), (0.03, 0.025), (0.012, 0.05), (0.018, 0.12), (0.009, 0.16),
                          (0.009, h - 0.17)], n=24)
        k.lathe("shade_linen", [(w / 2, h - 0.20), (w * 0.30, h - 0.01)], n=32)
        k.lathe("bulb", [(0, h - 0.17), (0.025, h - 0.14), (0.02, h - 0.09), (0, h - 0.08)], n=12)
        k.lathe("brass", [(w * 0.30, h - 0.012), (w * 0.30, h - 0.006), (0.004, h - 0.004), (0.006, h + 0.015), (0, h + 0.02)],
                n=24)


def green_desk_lamp(k, w, d, h):
    with k.at(0, d / 2):
        k.lathe("brass", [(0, 0), (0.09, 0), (0.09, 0.015), (0.04, 0.025), (0.011, 0.04), (0.011, h - 0.13)], n=24)
        k.tube("brass", [(-0.12, 0, h - 0.10), (0, 0, h - 0.13), (0.12, 0, h - 0.10)], 0.007, 8, 5)
        a = np.linspace(-0.15, pi + 0.15, 16)
        k.sheet("shade_green", [[(x, 0.085 * cos(t), h - 0.10 + 0.085 * sin(t)) for t in a] for x in (-0.15, 0.15)])
        k.tube("bulb", [(-0.07, 0, h - 0.075), (0.07, 0, h - 0.075)], 0.014, 10)


def _handset(k, x, y, z):
    k.tube("piano", [(x - 0.10, y, z - 0.012), (x - 0.075, y, z + 0.02), (x, y, z + 0.032), (x + 0.075, y, z + 0.02),
                     (x + 0.10, y, z - 0.012)],
           [0.024, 0.015, 0.012, 0.015, 0.024], 12, 5)


def house_telephone(k, w, d, h):
    k.cushion("piano", (-0.10, 0.04, 0), (0.10, d - 0.02, 0.11), 4)
    with k.at(0, d - 0.05, 0.075, lean=-0.6):
        p.dial(k, "gauge_face", 0, 0, 0, 0.045, "chrome")
    for s in (-1, 1):
        k.box("piano", (s * 0.05 - 0.012, 0.09, 0.10), (s * 0.05 + 0.012, 0.15, 0.15), 0.005)
    _handset(k, 0, 0.12, 0.155)
    t = np.linspace(0, 1, 60)
    k.tube("rubber", np.stack([0.11 + 0.10 * t, 0.12 + 0.02 * np.sin(t * 70), 0.012 + 0.10 * (1 - t) ** 3 + 0.01 * np.cos(t * 70)],
                              1), 0.004, 5)


def wall_telephone(k, w, d, h):
    k.box("walnut", (-w / 2, 0, 0), (w / 2, 0.09, h), 0.012)
    k.box("piano", (-w * 0.36, 0.09, h * 0.30), (w * 0.36, 0.12, h * 0.95), 0.01)
    for s in (-1, 1):
        k.ball("brass", (s * 0.05, 0.125, h * 0.86), (0.036, 0.022, 0.036), n=12)
    k.tube("piano", [(0, 0.12, h * 0.55), (0, 0.19, h * 0.57)], [0.016, 0.03], 12)
    k.tube("brass", [(w / 2, 0.06, h * 0.68), (w / 2 + 0.05, 0.08, h * 0.68)], 0.007, 8)
    with k.at(w / 2 + 0.045, 0.09, h * 0.5, roll=pi / 2):
        _handset(k, 0, 0, 0)
    k.tube("rubber", [(w / 2 + 0.05, 0.09, h * 0.28), (w / 2 + 0.03, 0.12, -0.12), (0.05, 0.09, -0.15), (0.0, 0.05, 0.0)], 0.005, 6,
           8)
    k.box("brass", (-0.05, 0.09, 0.04), (0.05, 0.093, 0.09), 0.001)


def notice_board(k, w, d, h):
    k.box("canvas", (-w / 2, 0, 0), (w / 2, 0.02, h), 0.0)
    k.rim("oak", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, 0.035), (0.035, 0.03), (0.04, 0.02)])
    if w / h < 1.35:
        k.card("picture:timetable", w / 2 - 0.06, 0.05, -w / 2 + 0.06, h - 0.05, 0.023)
        return
    for i in range(7):
        x, z = -w / 2 + 0.17 + (i % 4) * (w - 0.34) / 3, h * (0.3 if i > 3 else 0.68)
        with k.at(x, 0.022 + 0.001 * i, z, roll=k.rng.uniform(-0.12, 0.12)):
            k.card(k.rng.choice(["picture:letter", "picture:notice"]), 0.07, -0.1, -0.07, 0.1, 0)
            k.ball("enamel_red", (0, 0.004, 0.09), 0.006, n=6)


def framed_notice(k, w, d, h):
    k.rim("walnut", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, 0.035), (0.04, 0.025), (0.045, 0.01)])
    k.card("picture:notice", w / 2 - 0.04, 0.04, -w / 2 + 0.04, h - 0.04, 0.012)
    k.box("glass", (-w / 2 + 0.04, 0.018, 0.04), (w / 2 - 0.04, 0.020, h - 0.04), 0.0)


def shortwave_radio(k, w, d, h):
    k.box("paint_green", (-w / 2, 0, 0.015), (w / 2, d - 0.03, h - 0.03), 0.015)
    k.box("black_iron", (-w / 2 + 0.02, d - 0.04, 0.035), (w / 2 - 0.02, d - 0.015, h - 0.05), 0.006)
    k.box("dial_glow", (-0.04, d - 0.018, h * 0.52), (0.24, d - 0.011, h * 0.76), 0.003)
    for i in range(24):
        x = -0.03 + 0.26 * i / 23
        k.box("ink", (x - 0.001, d - 0.0112, h * 0.55), (x + 0.001, d - 0.010, h * (0.70 if i % 4 == 0 else 0.62)), 0.0)
    k.box("lamp_red", (0.12, d - 0.0112, h * 0.53), (0.123, d - 0.009, h * 0.75), 0.0)
    for x, r in ((0.2, 0.03), (0.09, 0.02), (0.02, 0.02)):
        with k.at(x, d - 0.015, h * 0.28, lean=-pi / 2):
            k.lathe("rubber", [(r, 0), (r * 0.92, 0.025), (0, 0.026)], n=20)
    for i in range(9):                                                                        # loudspeaker slots
        k.box("rubber", (-0.25, d - 0.016, 0.07 + i * 0.027), (-0.09, d - 0.011, 0.083 + i * 0.027), 0.002)
    k.box("lamp_red", (-0.05, d - 0.014, h * 0.27), (-0.035, d - 0.006, h * 0.31), 0.002)
    p.handle(k, "leather", 0, h - 0.03, d * 0.4, 0.2, 0.0)
    k.lathe("chrome", [(0, 0), (0.045, 0), (0.04, 0.012), (0.008, 0.02), (0.008, 0.13), (0.024, 0.14), (0.028, 0.18),
                       (0.018, 0.215), (0, 0.22)], -0.42, d * 0.7, 0, 18)
    k.tube("rubber", [(-0.42, d * 0.7, 0.01), (-0.38, d * 0.4, 0.004), (-0.3, d * 0.3, 0.05)], 0.005, 6, 5)
    k.tube("chrome", [(-0.22, 0.03, h - 0.03), (-0.34, -0.0, h + 0.75)], 0.004, 6)


def coat_hooks(k, w, d, h):
    k.box("oak", (-w / 2, 0, h * 0.55), (w / 2, 0.025, h * 0.95), 0.008)
    for i in range(4):
        x = -w / 2 + 0.1 + i * (w - 0.2) / 3
        k.tube("brass", [(x, 0.02, h * 0.8), (x, 0.09, h * 0.72), (x, 0.12, h * 0.86)], 0.008, 8, 4)
        k.tube("brass", [(x, 0.02, h * 0.65), (x, 0.06, h * 0.58), (x, 0.075, h * 0.68)], 0.007, 8, 4)
    def garment(x, mat, wide, long, swing):
        """Coat on a hook: body in deep folds, sleeves hanging at the sides."""
        a, z = np.meshgrid(np.linspace(0, 2 * pi, 90), np.linspace(0, 1, 18), indexing="ij")
        spread = 0.30 + 0.70 * np.clip(z * 4.5, 0, 1) ** 0.6 + 0.10 * z
        ripple = 1 + 0.30 * np.sin(a * 7 + x * 9 + z) * np.clip(z * 1.5, 0, 1)
        k.sheet(mat, np.stack([x + np.cos(a) * wide / 2 * spread + swing * z, 0.085 + np.sin(a) * 0.07 * (0.5 + 0.5 * z) * ripple,
                               h * 0.74 - long * z], -1))
        for s in (-1, 1):
            k.tube(mat, [(x + s * wide * 0.32, 0.09, h * 0.66), (x + s * wide * 0.50, 0.10, h * 0.45),
                         (x + s * wide * 0.56, 0.11, h * 0.45 - long * 0.32), (x + s * wide * 0.52, 0.12,
                                                            h * 0.45 - long * 0.58)], [0.045, 0.055, 0.05, 0.045], 12, 6)
        k.tube(mat, [(x - 0.07, 0.10, h * 0.70), (x, 0.15, h * 0.62), (x + 0.07, 0.10, h * 0.70)], 0.022, 8, 5)
    if k.room == "tower":                                                                     # his waxed aprons, very large
        garment(-w / 2 + 0.2, "apron", 0.46, 1.12, 0.02)
        garment(w / 2 - 0.15, "apron", 0.42, 1.05, -0.02)
        return
    garment(-w / 2 + 0.12, "wool_blue", 0.38, 0.98, 0.02)
    garment(w / 2 - 0.15, "canvas", 0.34, 0.8, -0.02)
    k.lathe("wool_blue", [(0.11, 0), (0.12, 0.03), (0.13, 0.07), (0, 0.08)], 0.05, 0.13, h * 0.82, 20)


def candelabra(k, w, d, h):
    with k.at(0, d / 2):
        k.lathe("brass", [(0, 0), (0.08, 0), (0.075, 0.015), (0.03, 0.03), (0.014, 0.06), (0.026, 0.12), (0.012, 0.16),
                          (0.012, h * 0.52), (0.022, h * 0.56), (0.008, h * 0.62)], n=20)
        for i in range(5):
            a, r = i * 2 * pi / 4, 0.0 if i == 4 else w / 2 - 0.02
            top = h * (0.62 if i == 4 else 0.52)
            if i < 4:
                k.tube("brass", [(0, 0, h * 0.42), (cos(a) * r * 0.6, sin(a) * r * 0.6, h * 0.34), (cos(a) * r, sin(a) * r, top)],
                       0.007, 8, 6)
            k.lathe("brass", [(0.006, 0), (0.028, 0.006), (0.03, 0.012), (0.013, 0.014), (0.013, 0.03)], cos(a) * r, sin(a) * r,
                    top, 14)
            p.candle(k, cos(a) * r, sin(a) * r, top + 0.02, k.rng.uniform(0.03, 0.10), 0.010, lit=i not in (1,))


def new_year_garland(k, w, d, h):
    """Paper flags with letters on a string across the hall, and swags of gold paper."""
    words = "PROSIT NEUJAHR 1963"
    t = np.linspace(-0.5, 0.5, 60)
    sag = lambda u: h - 0.32 * (1 - 4 * u * u)
    k.tube("linen", np.stack([-t * w, 0 * t + d / 2, sag(t)], 1), 0.004, 5)
    for i, letter in enumerate(words):
        u = -0.36 + 0.72 * i / (len(words) - 1)
        if letter == " " or i in (4, 12):
            continue
        with k.at(-u * w, d / 2, sag(u), roll=k.rng.uniform(-0.1, 0.1) + (0.5 if i == 8 else 0)):
            k.slab("enamel_red" if i % 2 else "paper", [(-0.12, 0), (-0.12, -0.24), (0, -0.33), (0.12, -0.24), (0.12, 0)], -0.002,
                   0.002)
            text(k, "gilt" if i % 2 else "ink", letter, 0.13, 0, 0.003, -0.20, "serif", 0.001)
    for s in (-1, 1):
        for j in range(3):
            a, b = 0.36 + j * 0.05, 0.41 + j * 0.05
            u = np.linspace(a, min(b, 0.5), 30)
            v = (u - a) / 0.05
            k.sheet("gilt", np.stack([np.stack([s * u * w, d / 2 + e * np.cos(v * 25),
                                                sag(u) - 0.16 * np.sin(np.clip(v, 0,
                                                            1) * pi) - 0.02 * np.sin(v * 40)], -1) for e in (-0.03, 0.03)], 1))


def barometer(k, w, d, h):
    r = w * 0.40
    k.slab("walnut", arch(-w * 0.30, 0, w * 0.30, h * 0.35, 0.08), 0, 0.04)
    k.slab("walnut", circle(0, h * 0.55, w / 2, 36), 0, 0.045)
    k.slab("walnut", [(-0.07, h * 0.86), (0.07, h * 0.86), (0.05, h * 0.96), (0, h), (-0.05, h * 0.96)], 0, 0.04)
    k.glasses = getattr(k, "glasses", 0) + 1
    hand = {1: 1.0, 2: -1.0, 3: -2.0}[k.glasses] if p.LATER else 0.0        # valley, house, summit: Fair, Rain, Storm
    p.dial(k, "barometer_face", 0, h * 0.55, 0.04, r - 0.02, hands=((hand, 0.85, 0.012), (0.5, 0.6, 0.006)))
    k.box("brass", (-0.075, 0.04, 0.03), (0.075, 0.044, 0.075), 0.002)
    p.knob(k, "brass", 0, h * 0.24, 0.04, 0.012)


def wall_shelf(k, w, d, h):
    for z in (0, h * 0.5, h - 0.02):
        k.box("walnut", (-w / 2, 0, z), (w / 2, d, z + 0.024), 0.005)
    for x in (-w / 2, 0, w / 2 - 0.022):
        k.box("walnut", (x, 0, 0), (x + 0.022, d, h), 0.005)
    for x0, x1 in ((-w / 2 + 0.025, -0.01), (0.025, w / 2 - 0.03)):
        for z in (0.024, h * 0.5 + 0.024):
            p.book_row(k, x0, x1, 0.02, z, h * 0.45, d * 0.85)
    p.jar(k, 0.5, d / 2, h, 0.2, 0.06)
