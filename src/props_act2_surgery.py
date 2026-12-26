"""The surgery of Dr. Tobler."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
from bl import text
from meshlib import rect


def examination_table(k, w, d, h):
    """Steel, a thin black pad, and four leather straps, all of them undone."""
    for x in (-w / 2 + 0.22, w / 2 - 0.22):
        for y in (0.10, d - 0.10):
            k.tube("enamel", [(x, y, 0.05), (x, y, h - 0.10)], 0.022, 12)
            k.ball("rubber", (x, y, 0.045), (0.018, 0.045, 0.045), n=10)
        k.tube("enamel", [(x, 0.10, 0.28), (x, d - 0.10, 0.28)], 0.016, 10)
    k.tube("enamel", [(-w / 2 + 0.22, d / 2, 0.28), (w / 2 - 0.22, d / 2, 0.28)], 0.016, 10)
    k.box("steel", (-w / 2, 0, h - 0.11), (w / 2, d, h - 0.075), 0.012)
    k.tube("chrome", [(-w / 2 + 0.02, -0.0, h - 0.09), (w / 2 - 0.02, 0.0, h - 0.09)], 0.012, 8)
    k.tube("chrome", [(-w / 2 + 0.02, d, h - 0.09), (w / 2 - 0.02, d, h - 0.09)], 0.012, 8)
    k.cushion("leather_black", (-w / 2 + 0.03, 0.03, h - 0.08), (w / 2 - 0.03, d - 0.03, h), 14, n=20)
    u, v = np.meshgrid(np.linspace(-0.52, 0.12, 40), np.linspace(-0.62, 0.62, 46), indexing="ij")    # a sheet pushed aside
    over = np.maximum(np.abs(v) - d / 2 + 0.03, 0)
    k.sheet("sheet_white", np.stack([u * 0.42 - 0.06 + 0.05 * np.sin(v * 5), d / 2 + np.clip(v, -d / 2 + 0.02, d / 2 - 0.02) + np.sign(v) * (np.minimum(over, 0.025)
                                    + 0.012 * np.sin(u * 40) * np.minimum(over * 8, 1)),
                                    h + 0.010 + 0.014 * np.sin(u * 34 + v * 3) * np.cos(v * 3) - over], -1))
    for x, turn in ((-0.42, 1), (0.30, -1), (0.80, 1)):
        for s in (-1, 1):
            y = d / 2 + s * d / 2
            k.sheet("leather", [[(x + c, y - s * 0.10, h + 0.006), (x + c + 0.01, y + s * 0.004, h - 0.004), (x + c + 0.02 * turn, y + s * 0.022, h - 0.16),
                                 (x + c + 0.05 * turn, y + s * 0.016, h - 0.34 - 0.05 * s)] for c in (-0.024, 0.024)])
            k.box("chrome", (x - 0.032 + 0.05 * turn, y + s * 0.012 - 0.004, h - 0.36 - 0.05 * s), (x + 0.032 + 0.05 * turn, y + s * 0.012 + 0.010,
                                                                                                  h - 0.32 - 0.05 * s), 0.003)
    k.lathe("enamel", [(0, 0), (0.12, 0), (0.15, 0.16), (0.155, 0.165), (0.145, 0.16), (0.115, 0.01), (0, 0.01)], 0.1, d / 2, 0.30, 26)
    k.box("enamel", (-0.62, 0.2, 0.0), (-0.25, 0.55, 0.17), 0.02)                                     # step


def glass_cabinet(k, w, d, h):
    """Enamel and glass: bottles, plaster hands, and rows of name tags."""
    k.box("enamel", (-w / 2, 0, 0.12), (w / 2, d - 0.02, 0.62), 0.012)
    k.box("enamel", (-w / 2 + 0.03, 0.03, 0), (w / 2 - 0.03, d - 0.06, 0.12), 0.0)
    k.box("enamel", (-w / 2, 0, 0.62), (w / 2, 0.02, h), 0.004)
    k.box("enamel", (-w / 2 - 0.01, 0, h - 0.05), (w / 2 + 0.01, d, h), 0.012)
    bays = round(w / 0.62)
    for i in range(bays + 1):
        x = -w / 2 + w * i / bays
        a, b = max(x - 0.014, -w / 2), min(x + 0.014, w / 2)
        k.box("enamel", (a, d - 0.045, 0.62), (b, d - 0.015, h - 0.04), 0.003)
        if i in (0, bays):
            k.box("glass", (a + 0.006, 0.03, 0.64), (b - 0.006, d - 0.05, h - 0.06), 0.0)
    levels = np.linspace(0.63, h - 0.36, 4)
    for level, z in enumerate(levels):
        k.box("enamel" if level == 0 else "glass", (-w / 2 + 0.015, 0.02, z - 0.012), (w / 2 - 0.015, d - 0.06, z), 0.002)
    for i in range(bays):
        x0, x1 = -w / 2 + w * i / bays + 0.02, -w / 2 + w * (i + 1) / bays - 0.02
        for z0, z1 in ((0.15, 0.37), (0.39, 0.60)):
            k.box("enamel", (x0, d - 0.03, z0), (x1, d - 0.008, z1), 0.008)
            k.box("chrome", ((x0 + x1) / 2 - 0.05, d - 0.008, z1 - 0.06), ((x0 + x1) / 2 + 0.05, d + 0.004, z1 - 0.045), 0.004)
        k.rim("enamel", rect(x0, 0.65, x1, h - 0.07), [(0, d - 0.03), (0, d - 0.012), (0.022, d - 0.012), (0.022, d - 0.03)])
        k.box("glass", (x0 + 0.02, d - 0.024, 0.67), (x1 - 0.02, d - 0.021, h - 0.09), 0.0)
        k.ball("chrome", (x1 - 0.012 if i % 2 == 0 else x0 + 0.012, d - 0.004, 1.15), 0.011, n=8)
        for level, z in enumerate(levels):
            kind = (i * 3 + level * 2 + bays) % 5
            if kind == 0:                                                                           # plaster hands
                for x in (x0 + 0.15, x1 - 0.17):
                    k.lathe("mask_white", [(0.045, 0), (0.045, 0.012), (0.030, 0.02), (0.027, 0.09)], x, 0.22, z, 16)
                    k.cushion("mask_white", (x - 0.040, 0.205, z + 0.08), (x + 0.040, 0.235, z + 0.165), 4)
                    for f in range(4):
                        k.tube("mask_white", [(x - 0.029 + 0.0195 * f, 0.22, z + 0.15), (x - 0.034 + 0.0225 * f, 0.225, z + 0.232 + 0.012 * (f in (1, 2)))],
                               [0.0105, 0.0075], 8)
                    k.tube("mask_white", [(x + 0.034, 0.22, z + 0.11), (x + 0.066, 0.23, z + 0.165)], [0.0115, 0.008], 8)
            elif kind == 1:                                                                         # name tags on a rail, one for each guest
                k.tube("brass", [(x0 + 0.02, 0.16, z + 0.27), (x1 - 0.02, 0.16, z + 0.27)], 0.004, 6)
                for x in np.arange(x0 + 0.05, x1 - 0.03, 0.044):
                    k.tube("linen", [(x, 0.16, z + 0.27), (x, 0.165, z + 0.19)], 0.0012, 4)
                    with k.at(x, 0.165, z + 0.115, roll=k.rng.uniform(-0.12, 0.12)):
                        k.box("paper", (-0.017, -0.001, 0), (0.017, 0.001, 0.078), 0.001)
                        for line in (0.028, 0.040, 0.052):
                            k.box("ink", (-0.011, 0.001, line), (0.011, 0.0016, line + 0.003), 0.0)
            else:
                x = x0 + 0.055
                while x < x1 - 0.04:
                    y, tall = k.rng.uniform(0.12, 0.30), k.rng.uniform(0.11, 0.26)
                    if kind == 2 and k.rng.random() < 0.7:
                        p.jar(k, x, y, z, tall * 0.7, 0.037, "china", "steel")
                    elif k.rng.random() < 0.85:
                        p.bottle(k, x, y, z, tall, k.rng.uniform(0.022, 0.034), k.rng.choice(["glass_amber", "glass_green", "glass", "glass_amber"]))
                        k.box("paper", (x - 0.016, y + 0.028, z + tall * 0.15), (x + 0.016, y + 0.0355, z + tall * 0.42), 0.001)
                    x += k.rng.uniform(0.072, 0.11)


def wash_stand(k, w, d, h):
    k.box("porcelain", (-w / 2, 0, h - 0.045), (0.02, d, h), 0.012)
    k.box("porcelain", (0.62, 0, h - 0.045), (w / 2, d, h), 0.012)
    k.box("porcelain", (0.0, 0, h - 0.045), (0.64, 0.10, h), 0.008)
    k.box("porcelain", (0.0, d - 0.06, h - 0.20), (0.64, d, h), 0.014)
    cx, cy = 0.32, d * 0.53
    a = np.linspace(0, 2 * pi, 41)
    sq = lambda t: np.sign(t) * np.abs(t) ** 0.55
    k.sheet("porcelain", np.array([np.stack([cx + sx * sq(np.cos(a)), cy + sy * sq(np.sin(a)), 0 * a + z], 1) for sx, sy, z in
                                   ((0.325, 0.215, h - 0.004), (0.30, 0.19, h - 0.012), (0.28, 0.17, h - 0.09), (0.20, 0.12, h - 0.16), (0.02, 0.02, h - 0.17))]))
    k.box("porcelain", (-w / 2, 0, h), (w / 2, 0.025, h + 0.16), 0.008)
    for s in (-1, 1):
        k.tube("chrome", [(cx + s * 0.10, 0.02, h + 0.10), (cx + s * 0.10, 0.075, h + 0.10)], 0.014, 10)
        p.handwheel(k, "chrome", cx + s * 0.10, h + 0.10, 0.09, 0.030, 4)
    k.tube("chrome", [(cx, 0.02, h + 0.11), (cx, 0.10, h + 0.20), (cx, 0.19, h + 0.19), (cx, 0.21, h + 0.08)], 0.013, 10, 6)
    k.tube("chrome", [(cx, cy, h - 0.17), (cx, cy, 0.40), (cx, 0.04, 0.34)], 0.022, 10, 4)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        k.tube("enamel", [(x, d - 0.07, 0), (x, d - 0.07, h - 0.04)], 0.020, 10)
        k.tube("enamel", [(x, 0.06, 0), (x, 0.06, h - 0.04)], 0.020, 10)
    k.tube("chrome", [(-w / 2 + 0.05, d - 0.02, h - 0.12), (-0.05, d - 0.02, h - 0.12)], 0.008, 8)
    q.draped(k, "sheet_white", -0.42, d - 0.03, -0.14, d - 0.012, h - 0.112, (0, 0, 0.3, 0.44), 0.010)
    k.lathe("enamel", [(0, 0), (0.07, 0), (0.15, 0.045), (0.155, 0.05), (0.145, 0.046), (0.07, 0.01), (0, 0.01)], -0.18, 0.22, h, 30)       # kidney dish, bowl
    for i, mat in enumerate(("glass_green", "glass_amber", "glass")):
        p.bottle(k, -0.70 + 0.075 * i, 0.09, h, 0.20 - 0.03 * i, 0.03, mat)
    k.box("bone", (0.67, 0.30, h + 0.004), (0.73, 0.39, h + 0.024), 0.010)
    p.crust_patch(k, 0.05, 0.10, 0.6, 0.35, h - 0.02, 0.6, 0.028)
    p.crust_drip(k, cx, 0.21, h + 0.085, 0.10, 0.012)


def doctor_desk(k, w, d, h):
    """Card index with drawers, a blotter, the patient's card, a bell for the nurse; the chair stands behind it."""
    k.box("oak", (-w / 2, 0, h - 0.035), (w / 2, d, h), 0.012)
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 - 0.03), s * (w / 2 - 0.47)))
        k.box("oak", (x0, 0.25, 0.05), (x1, d - 0.05, h - 0.035), 0.008)
        with k.at(0, d - 0.05, 0):
            p.panel(k, "oak", x0 + 0.03, 0.12, x1 - 0.03, h - 0.08, 0.0, 0.014, 0.05)
    k.box("oak", (-w / 2 + 0.5, d - 0.12, 0.25), (w / 2 - 0.5, d - 0.09, h - 0.035), 0.004)
    with k.at(0.02, 0.24, h):                                                                      # card index, one drawer pulled out
        k.box("oak", (-0.24, -0.20, 0), (0.24, 0.17, 0.30), 0.008)
        for i in range(3):
            for j in range(2):
                x, z, out = -0.155 + 0.155 * i, 0.015 + 0.14 * j, 0.14 if (i, j) == (0, 0) else 0.0
                k.box("oak", (x - 0.072, 0.155 + out, z), (x + 0.072, 0.18 + out, z + 0.128), 0.005)
                k.box("ivory", (x - 0.030, 0.18 + out, z + 0.075), (x + 0.030, 0.183 + out, z + 0.105), 0.001)
                p.knob(k, "brass", x, z + 0.04, 0.18 + out, 0.008)
                if out:
                    k.box("oak", (x - 0.068, 0.02, z), (x + 0.068, 0.17 + out, z + 0.02), 0.002)
                    for c in range(13):
                        k.box("paper", (x - 0.058, 0.18 + 0.010 * c, z + 0.02), (x + 0.058, 0.182 + 0.010 * c, z + 0.115 + 0.012 * (c % 4 == 0)), 0.0)
    with k.at(0.0, 0.72, h, 0.0):
        k.box("leather_black", (-0.24, -0.17, 0), (0.24, 0.17, 0.007), 0.003)
    with k.at(0.0, 0.80, h + 0.009, 0.10):                                                         # the card he reads
        k.box("ivory", (-0.075, -0.105, 0), (0.075, 0.105, 0.002), 0.0)
        q.flat_card(k, "picture:letter", 0, 0, 0.0026, 0.14, 0.20)
    k.lathe("walnut", [(0.045, 0), (0.045, 0.012), (0.03, 0.02)], -0.42, 0.88, h, 20)                                       # bell
    k.lathe("chrome", [(0.042, 0.018), (0.040, 0.035), (0.022, 0.052), (0.006, 0.056), (0.006, 0.068), (0, 0.070)], -0.42, 0.88, h, 22)
    k.lathe("china", [(0, 0), (0.032, 0), (0.036, 0.08), (0.032, 0.08), (0.028, 0.01), (0, 0.01)], -0.36, 0.45, h, 16)
    for i in range(4):
        k.tube(("case_mustard", "ink", "enamel_red", "case_mustard")[i], [(-0.36, 0.45, h + 0.02), (-0.36 + 0.03 * cos(i * 1.7), 0.45 + 0.03 * sin(i * 1.7), h + 0.17)],
               0.0036, 6)
    with k.at(-0.62, 0.30, h, 0.5):                                                                # stethoscope
        t = np.linspace(0, 2 * pi, 40)
        k.tube("rubber", np.stack([0.11 * np.cos(t * 0.93), 0.09 * np.sin(t * 0.93) + 0.02 * np.sin(3 * t), 0 * t + 0.006], 1), 0.0045, 6)
        k.lathe("chrome", [(0, 0), (0.024, 0), (0.024, 0.008), (0.010, 0.014), (0, 0.015)], 0.11, 0.0, 0.004, 18)
    p.book_pile(k, 0.68, 0.80, h, 3, 0.18)
    with k.at(0.02, 0.14, 0, 0.0):                                                                 # revolving stool
        k.lathe("enamel", [(0.16, 0.42), (0.17, 0.44), (0.16, 0.455), (0, 0.46)], 0, 0, 0, 28)
        k.tube("chrome", [(0, 0, 0.08), (0, 0, 0.43)], 0.018, 10)
        for a in np.arange(4) * pi / 2 + 0.4:
            k.tube("enamel", [(0, 0, 0.14), (0.11 * cos(a), 0.11 * sin(a), 0.05), (0.135 * cos(a), 0.135 * sin(a), 0.0)], 0.013, 8, 4)


def skeleton(k, w, d, h):
    """The teaching skeleton on its stand, with a paper party hat."""
    cy = d * 0.52
    bone = lambda points, r, smooth=0: k.tube("bone", points, r, 8, smooth)
    k.lathe("black_iron", [(0.20, 0), (0.20, 0.015), (0.05, 0.035)], 0, cy, 0, 24)
    k.tube("steel", [(0, cy - 0.06, 0.02), (0, cy - 0.06, 1.62), (0, cy, 1.70)], 0.009, 8)
    zero = 0.04                                                                                    # his soles
    for s in (-1, 1):
        knee, hip, foot = (s * 0.082, cy + 0.015, zero + 0.44), (s * 0.085, cy, zero + 0.86), (s * 0.075, cy, zero + 0.06)
        bone([hip, knee], [0.017, 0.015])
        bone([(knee[0] - 0.008, knee[1], knee[2] - 0.02), (foot[0] - 0.006, foot[1], foot[2])], [0.014, 0.010])
        bone([(knee[0] + s * 0.018, knee[1] - 0.012, knee[2] - 0.04), (foot[0] + s * 0.014, foot[1] - 0.008, foot[2])], [0.006, 0.005])
        for at, r in ((knee, 0.027), (hip, 0.026), (foot, 0.020)):
            k.ball("bone", at, r, 0.12, 4, 9)
        k.ball("bone", (foot[0], cy - 0.03, zero + 0.022), (0.018, 0.028, 0.020), n=8)
        for toe in range(4):
            bone([(foot[0], cy, zero + 0.035), (foot[0] + s * (toe - 1.2) * 0.012, cy + 0.12, zero + 0.008)], [0.009, 0.005])
        elbow, hand = (s * 0.215, cy + 0.01, zero + 1.10), (s * 0.225, cy + 0.05, zero + 0.86)
        bone([(s * 0.175, cy, zero + 1.38), elbow], [0.013, 0.012])
        bone([elbow, hand], [0.010, 0.008])
        bone([(elbow[0] + s * 0.012, elbow[1] + 0.012, elbow[2]), (hand[0] + s * 0.010, hand[1] + 0.012, hand[2])], [0.007, 0.006])
        k.ball("bone", elbow, 0.018, 0.15, 4, 8)
        k.ball("bone", (hand[0], hand[1] + 0.004, hand[2] - 0.02), (0.016, 0.010, 0.020), n=8)
        for f in range(4):
            bone([(hand[0] + (f - 1.5) * 0.010, hand[1] + 0.004, hand[2] - 0.03), (hand[0] + (f - 1.5) * 0.014, hand[1] + 0.02, hand[2] - 0.13 + 0.01 * abs(f - 1.4))],
                 [0.0052, 0.0034])
        bone([(0.02 * s, cy + 0.075, zero + 1.40), (s * 0.10, cy + 0.06, zero + 1.42), (s * 0.18, cy, zero + 1.40)], 0.008, 5)
        k.ball("bone", (s * 0.12, cy - 0.055, zero + 1.31), (0.045, 0.012, 0.07), 0.1, 3, 9)
        k.ball("bone", (s * 0.075, cy - 0.01, zero + 0.925), (0.062, 0.026, 0.058), 0.25, 3, 11)         # pelvis
        for i in range(9):                                                                         # ribs
            z, wide = zero + 1.385 - 0.034 * i, 0.075 + 0.055 * sin((i + 1.2) / 10 * pi)
            bone([(0, cy - 0.045, z), (s * wide * 0.75, cy - 0.045, z - 0.008), (s * wide, cy + 0.02, z - 0.032),
                  (s * wide * 0.65, cy + 0.075, z - 0.055), (s * (0.012 if i < 7 else 0.05), cy + 0.086, z - 0.050)], 0.0062, 5)
    for i in range(20):
        z = zero + 0.95 + 0.0265 * i
        k.ball("bone", (0, cy - 0.042 + 0.018 * sin((z - 0.9) * 6), z), (0.019, 0.017, 0.0105), n=7)
    k.box("bone", (-0.015, cy + 0.078, zero + 1.17), (0.015, cy + 0.090, zero + 1.40), 0.005)
    top = zero + 1.585
    k.ball("bone", (0, cy - 0.008, top + 0.012), (0.070, 0.088, 0.072), n=18)
    k.ball("bone", (0, cy + 0.040, top - 0.045), (0.050, 0.042, 0.048), 0.06, 3, 12)
    bone([(-0.052, cy - 0.005, top - 0.055), (-0.045, cy + 0.03, top - 0.098), (0, cy + 0.072, top - 0.108), (0.045, cy + 0.03, top - 0.098),
          (0.052, cy - 0.005, top - 0.055)], 0.0125, 5)
    for s in (-1, 1):
        k.ball("ink", (s * 0.027, cy + 0.070, top - 0.004), (0.0175, 0.012, 0.0155), n=10)
        k.ball("ink", (s * 0.0065, cy + 0.082, top - 0.036), (0.005, 0.006, 0.010), n=7)
        bone([(s * 0.012, cy + 0.082, top + 0.014), (s * 0.03, cy + 0.080, top + 0.020), (s * 0.052, cy + 0.058, top + 0.008)], 0.006, 5)
    for i in range(9):
        x = (i - 4) * 0.0078
        for z in (-0.070, -0.083):
            k.box("ivory", (x - 0.0033, cy + 0.079 - 7 * x * x, top + z), (x + 0.0033, cy + 0.087 - 7 * x * x, top + z + 0.011), 0.0015)
    q.paper_hat(k, 0.012, cy - 0.012, top + 0.068, "enamel_red", 0.17, -0.12)


def scales(k, w, d, h):
    """Doctor's scales with a sliding weight."""
    k.box("enamel", (-0.21, 0.06, 0), (0.21, d - 0.0, 0.07), 0.02)
    k.box("rubber", (-0.17, 0.16, 0.07), (0.17, d - 0.03, 0.078), 0.004)
    k.box("enamel", (-0.05, 0.04, 0.05), (0.05, 0.12, h - 0.18), 0.012)
    k.tube("chrome", [(0.09, 0.08, h - 0.55), (0.09, 0.08, h + 0.12), (0.09, 0.30, h + 0.12)], 0.008, 8)
    k.box("enamel", (-0.24, 0.05, h - 0.18), (0.24, 0.11, h - 0.15), 0.006)
    for z, r in ((h - 0.10, 0.009), (h - 0.05, 0.007)):
        k.box("chrome", (-0.23, 0.075, z - r), (0.23, 0.085, z + r), 0.002)
        for x in np.linspace(-0.21, 0.21, 22):
            k.box("ink", (x - 0.0008, 0.085, z - r * 0.8), (x + 0.0008, 0.0858, z + r * 0.8), 0.0)
    k.box("black_iron", (0.03, 0.06, h - 0.145), (0.075, 0.10, h - 0.085), 0.006)
    k.box("brass", (-0.12, 0.065, h - 0.068), (-0.095, 0.097, h - 0.032), 0.004)
    for s in (-1, 1):
        k.box("enamel", (s * 0.235 - 0.012, 0.05, h - 0.18), (s * 0.235 + 0.012, 0.11, h), 0.005)


def examination_lamp(k, w, d, h):
    """Big enamel dish on an arm from the ceiling; its lower edge is at z = 0."""
    with k.at(0, d / 2, 0, 0.5):
        r = w / 2
        tilt = 0.10
        with k.at(0, 0, 0.03, lean=tilt):
            k.lathe("enamel", [(r, 0), (r + 0.012, 0.015), (r * 0.92, 0.09), (r * 0.62, 0.17), (0.09, 0.21), (0.06, 0.25), (0, 0.25)], n=56)
            k.lathe("chrome", [(r - 0.012, 0.004), (r * 0.88, 0.08), (r * 0.58, 0.155), (0, 0.18)][::-1], n=56)
            k.lathe("chrome", [(r + 0.004, -0.008), (r + 0.014, 0.004), (r + 0.004, 0.016)], n=56)
            for i in range(6):
                a = i * pi / 3
                k.lathe("lamp_white", [(0, 0), (0.055, 0.004), (0.06, 0.02), (0.045, 0.05), (0, 0.055)], 0.20 * cos(a), 0.20 * sin(a), 0.045, 16)
            k.lathe("lamp_white", [(0, 0), (0.055, 0.004), (0.06, 0.02), (0.045, 0.05), (0, 0.055)], 0, 0, 0.06, 16)
            k.tube("chrome", [(0, 0, 0.0), (0, 0, -0.10)], [0.012, 0.016], 10)
        k.ball("chrome", (0, 0, 0.29), 0.045, n=12)
        k.tube("enamel", [(0, 0, 0.29), (0.0, -0.30, 0.44), (0.0, -0.42, 0.62), (0, -0.42, h)], 0.024, 12, 6)
        k.lathe("enamel", [(0.09, h - 0.04), (0.07, h - 0.01), (0.03, h)], 0, -0.42, 0, 24)
        k.tube("rubber", [(0.03, -0.05, 0.30), (0.05, -0.32, 0.40), (0.03, -0.44, 0.7), (0.02, -0.44, h)], 0.007, 6, 6)


def eye_chart(k, w, d, h):
    """Rows of letters that grow smaller. Whoever can read the last one gets some advice."""
    k.box("enamel", (-w / 2, 0, 0), (w / 2, 0.012, h), 0.006)
    k.rim("steel", rect(-w / 2, 0, w / 2, h), [(0, 0.0), (0, 0.018), (0.012, 0.018), (0.014, 0.012)])
    rows = (("W", 0.15), ("E R", 0.105), ("W A R", 0.080), ("E S  U M", 0.060), ("M I T T E R", 0.044), ("N A C H T", 0.032), ("TRINKEN SIE", 0.022),
            ("DAS WASSER NICHT", 0.0145))
    z = h - 0.05
    for line, size in rows:
        z -= size + 0.026
        text(k, "ink", line, size, 0, 0.0122, z, "sans", 0.0008)
    k.box("sealing_wax", (-0.12, 0.012, z - 0.028), (0.12, 0.0135, z - 0.022), 0.0)
