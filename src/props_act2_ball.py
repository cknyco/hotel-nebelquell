"""The ballroom, where they stopped in the middle of a dance."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
from bl import text
from meshlib import arch, circle, fbm, rect

EYES = np.array([(1.0, 0.8, 4.6), (13.4, 7.4, 4.4), (2.3, 8.2, 3.9)])     # where the ballroom's three cameras stand
PARTY = ("crepe_red", "crepe_gold", "crepe_teal", "crepe_white", "gilt")


def midnight_clock(k, w, d, h):
    """Twice as tall as a man: three brass rings at hand height, a lit dial that stopped at a quarter to twelve, stars above."""
    front = d - 0.22
    k.box("marble_dark", (-w / 2, 0, 0), (w / 2, d, 0.16), 0.02)
    k.box("marble_dark", (-w / 2 + 0.05, 0, 0.16), (w / 2 - 0.05, d - 0.06, 0.26), 0.02)
    k.box("walnut", (-w / 2 + 0.16, 0, 0.26), (w / 2 - 0.16, front, 2.02), 0.012)
    for s in (-1, 1):                                                                           # columns with gilt feet and heads
        x, y = s * (w / 2 - 0.16), front + 0.03
        k.lathe("marble_dark", [(0.085, 0.38), (0.075, 0.42), (0.068, 1.1), (0.062, 1.78)], x, y, 0, 24)
        k.lathe("gilt", [(0.11, 0.26), (0.11, 0.30), (0.085, 0.33), (0.10, 0.36), (0.086, 0.39)], x, y, 0, 24)
        k.lathe("gilt", [(0.064, 1.77), (0.075, 1.80), (0.07, 1.84), (0.10, 1.92), (0.12, 1.95), (0.12, 2.0)], x, y, 0, 24)
        for a in np.arange(8) * pi / 4:
            k.ball("gilt", (x + 0.085 * cos(a), y + 0.085 * sin(a), 1.88), (0.022, 0.022, 0.04), n=6)
        k.box("walnut", (x - 0.10, 0, 0.26), (x + 0.10, front - 0.04, 2.0), 0.01)
    k.box("midnight", (-0.36, front - 0.01, 0.42), (0.36, front + 0.012, 1.90), 0.004)
    k.rim("gilt", rect(-0.38, 0.40, 0.38, 1.92), [(0, front), (0, front + 0.03), (0.018, front + 0.038), (0.03, front + 0.015)])
    for i, (label, colour) in enumerate((("WER", "enamel_red"), ("WOMIT", "ink"), ("WO", "case_teal"))):
        z = 1.66 - 0.48 * i
        with k.at(0, front + 0.012, z, lean=-pi / 2):
            k.lathe("walnut", [(0.225, 0), (0.22, 0.012), (0.205, 0.018), (0, 0.018)], n=48)
            k.lathe("brass", [(0.195, 0.018), (0.195, 0.045), (0.185, 0.055), (0.135, 0.055), (0.125, 0.045), (0.125, 0.018)], n=60)
            k.lathe("ivory", [(0.118, 0.018), (0.118, 0.024), (0, 0.026)], n=36)
            for j in range(6):
                a = j * pi / 3 + 0.18 * i
                k.tube("ink", [(0.130 * cos(a), 0.130 * sin(a), 0.056), (0.188 * cos(a), 0.188 * sin(a), 0.056)], 0.003, 5)
                k.ball(colour, (0.160 * cos(a + pi / 6), 0.160 * sin(a + pi / 6), 0.056), (0.017, 0.017, 0.005), n=8)
                k.lathe("brass", [(0.010, 0.02), (0.012, 0.075), (0, 0.085)], 0.205 * cos(a + pi / 6), 0.205 * sin(a + pi / 6), 0, 10)
        text(k, "ink", label, 0.045, 0, front + 0.0385, z - 0.022, "serif", 0.001)
        k.slab("gilt", [(-0.022, z + 0.232), (0.022, z + 0.232), (0, z + 0.196)], front + 0.012, front + 0.075)
    k.box("walnut", (-w / 2 + 0.03, 0, 2.0), (w / 2 - 0.03, d - 0.08, 2.09), 0.018)
    k.box("walnut", (-w / 2 + 0.07, 0, 2.09), (w / 2 - 0.07, d - 0.13, 2.14), 0.012)
    # the head: a round case with the lit dial between two scrolls
    cz, r = 2.74, 0.60
    k.slab("walnut", circle(0, cz, r + 0.12, 72), 0, front - 0.08)
    k.box("walnut", (-0.62, 0, 2.12), (0.62, front - 0.09, 2.5), 0.02)
    k.rim("gilt", circle(0, cz, r + 0.13, 72), [(0, front - 0.10), (0, front - 0.04), (0.03, front), (0.07, front - 0.02), (0.10, front + 0.02),
                                                (0.13, front - 0.02), (0.135, front - 0.06)])
    k.slab("midnight", circle(0, cz, r, 72), front - 0.07, front - 0.055)
    for i in range(60):
        a, long = i * pi / 30, 0.05 if i % 5 == 0 else 0.022
        k.tube("gilt", [((r - 0.03) * sin(a), front - 0.052, cz + (r - 0.03) * cos(a)), ((r - 0.03 - long) * sin(a), front - 0.052,
                                                                                         cz + (r - 0.03 - long) * cos(a))], 0.006 if i % 5 == 0 else 0.003, 5)
    for i, numeral in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = i * pi / 6
        text(k, "gilt", numeral, 0.085, -(r - 0.15) * sin(a), front - 0.054, cz + (r - 0.15) * cos(a) - 0.042, "serif", 0.002)
    for angle, long, wide in ((-pi / 2, 0.47, 0.020), (2 * pi * 11.75 / 12, 0.32, 0.028)):         # a quarter to twelve
        with k.at(0, front - 0.045, cz, roll=-angle):
            k.slab("gilt", [(-wide, -0.08), (wide, -0.08), (wide * 0.7, long * 0.75), (wide * 1.8, long * 0.8), (0, long), (-wide * 1.8, long * 0.8),
                           (-wide * 0.7, long * 0.75)], -0.004, 0.004)
    k.ball("gilt", (0, front - 0.04, cz), (0.035, 0.014, 0.035), n=12)
    for i in range(26):                                                                          # small stars in the enamel
        a, far = i * 2.4, 0.06 + 0.32 * (i / 26) ** 0.5
        k.ball("gilt", (far * cos(a), front - 0.054, cz + far * sin(a)), 0.004 + 0.003 * (i % 3), n=5)
    for s in (-1, 1):
        t = np.linspace(0, 1, 40)
        k.tube("gilt", np.stack([s * (0.80 - 0.16 * t + 0.13 * (1 - t) * np.cos(t * 9)), 0 * t + front - 0.10, 2.20 + 0.34 * t + 0.13 * (1 - t)
                                 * np.sin(t * 9)], 1), 0.030 * (1.1 - 0.6 * t), 10)
        for i in range(5):
            k.ball("gilt", (s * (0.70 + 0.03 * sin(i * 2)), front - 0.10, 2.50 + 0.085 * i), (0.05 - 0.005 * i, 0.03, 0.055), 0.3, 4, 8)
    k.slab("walnut", [(-0.34, cz + r + 0.08), (0.34, cz + r + 0.08), (0.12, h - 0.06), (-0.12, h - 0.06)], 0.05, front - 0.12)
    crescent = np.vstack([circle(0, 0, 0.10, 30)[3:28], circle(0.042, 0.0, 0.082, 30)[4:27][::-1]])
    k.slab("gilt", crescent + (0, h - 0.10), front - 0.10, front - 0.07)
    for x, z, s in ((-0.30, 3.44, 0.05), (0.30, 3.44, 0.05), (0.13, h - 0.03, 0.035)):
        star = [(x + s * (1 if i % 2 == 0 else 0.42) * sin(i * pi / 5), z + s * (1 if i % 2 == 0 else 0.42) * cos(i * pi / 5)) for i in range(10)][::-1]
        k.slab("gilt", star, front - 0.10, front - 0.07)
    # crust climbs up one side
    for _ in range(210):
        z = min(abs(k.rng.normal(0, 0.62)), 2.1)
        s = k.rng.uniform(0.02, 0.075) * (1.25 - 0.4 * z)
        x = w / 2 - 0.12 - abs(k.rng.normal(0, 0.14)) * (1.3 - 0.4 * z)
        p.crust_lump(k, x, k.rng.uniform(front - 0.12, front + 0.10) if z > 0.3 else k.rng.uniform(front, d), z, s, 0.9)
    p.crust_patch(k, -w / 2, d - 0.3, -w / 2 + 0.5, d, 0.02, 0.8, 0.05)


def mirror_pillar(k, w, d, h):
    """Clad in strips of mirror between gilt battens; some strips have fallen out and lie at its foot."""
    k.box("marble_dark", (-w / 2, 0, 0), (w / 2, d, 0.22), 0.015)
    k.box("walnut", (-w / 2 + 0.035, 0.035, 0.22), (w / 2 - 0.035, d - 0.035, h), 0.004)
    half = w / 2 - 0.035
    for turn in range(4):
        with k.at(0, d / 2, 0, turn * pi / 2):
            for i in range(3):
                x0, x1 = -half + i * 2 * half / 3, -half + (i + 1) * 2 * half / 3
                z = 0.26
                while z < h - 0.7:
                    tall = k.rng.uniform(0.62, 0.95)
                    top = min(z + tall, h - 0.62)
                    if k.rng.random() > 0.10:
                        with k.at(0, half, 0, roll=0.0, lean=k.rng.uniform(-0.012, 0.004)):
                            k.box("mirror", (x0 + 0.004, 0.0, z + 0.003), (x1 - 0.004, 0.006, top - 0.003), 0.002)
                    z = top
            for x in (-half, half):
                k.box("gilt", (x - 0.012, half - 0.012, 0.22), (x + 0.012, half + 0.012, h - 0.6), 0.004)
    k.box("gilt", (-w / 2, 0, h - 0.62), (w / 2, d, h - 0.56), 0.01)
    k.box("cream", (-w / 2 - 0.06, -0.06, h - 0.56), (w / 2 + 0.06, d + 0.06, h - 0.30), 0.04)
    k.box("cream", (-w / 2 - 0.14, -0.14, h - 0.30), (w / 2 + 0.14, d + 0.14, h), 0.05)
    for _ in range(9):
        x, y, s = k.rng.uniform(-0.42, 0.42), k.rng.uniform(-0.2, d + 0.2), k.rng.uniform(0.03, 0.09)
        with k.at(x, y, 0.004, k.rng.uniform(0, 6)):
            k.plate("mirror", [(-s, -s * 0.4), (s * 0.8, -s * 0.5), (s * 0.3, s * 0.7)], 0, 0.004)


def ball_chandelier(k, w, d, h):
    """Crystal in three tiers. One side has come down: its ring hangs askew and the strings trail. It is still lit."""
    r = w / 2
    with k.at(0, d / 2):
        k.tube("brass", [(0, 0, h - 0.1), (0, 0, h + 0.72)], 0.016, 8)
        k.lathe("gilt", [(0.16, h + 0.62), (0.13, h + 0.67), (0.04, h + 0.70)], n=28)
        k.lathe("gilt", [(0, 0.10), (0.05, 0.13), (0.10, 0.22), (0.05, 0.32), (0.035, 0.5), (0.07, 0.62), (0.03, 0.74), (0.03, 1.2), (0.09, 1.32),
                         (0.04, 1.42), (0.03, 1.75), (0.10, 1.84), (0.12, 1.9), (0.02, h)], n=24)
        k.ball("glass", (0, 0, 0.05), 0.075, n=12)
        tiers = ((r * 0.96, 0.42, 16, 0.12), (r * 0.62, 0.98, 10, 0.0), (r * 0.36, 1.50, 6, 0.0))
        for level, (ring, z, count, tilt) in enumerate(tiers):
            with k.at(0.05 * (tilt > 0), 0, z, 0.6, lean=tilt * 1.5):
                for lift in (-0.022, 0.022):
                    k.tube("gilt", [(ring * cos(a), ring * sin(a), lift) for a in np.linspace(0, 2 * pi, 65)], 0.009, 7)
                for i in range(count):
                    a = i * 2 * pi / count
                    c, s = cos(a), sin(a)
                    torn = level == 0 and i in (3, 4, 5)
                    k.tube("gilt", [(0.05 * c, 0.05 * s, 0.02), (ring * 0.45 * c, ring * 0.45 * s, -0.16), (ring * c, ring * s, 0.0)], 0.009, 7, 6)
                    k.lathe("glass", [(0.006, 0), (0.042, 0.012), (0.05, 0.03)], ring * c, ring * s, 0.02, 14)
                    if not torn:
                        k.lathe("wax", [(0.013, 0.02), (0.012, 0.11), (0, 0.112)], ring * c, ring * s, 0.02, 9)
                        k.lathe("flame" if (i * 5 + level) % 7 else "lamp_dead", [(0, 0), (0.013, 0.018), (0.011, 0.035), (0, 0.075)], ring * c, ring * s,
                                0.132, 9)
                    for j, (off, long) in enumerate(((0.0, 0.17), (0.5, 0.11))):                          # drops round the ring
                        b = a + off * 2 * pi / count
                        x, y = ring * cos(b), ring * sin(b)
                        for t in np.arange(0.03, long, 0.026):
                            k.ball("glass", (x, y, -t - 0.02), 0.0095, n=5)
                        k.lathe("glass", [(0, -0.075), (0.017, -0.045), (0.005, 0)], x, y, -long - 0.02, 6)
            up, inner = (tiers[level + 1][1], tiers[level + 1][0]) if level < 2 else (1.86, 0.10)
            for i in range(count * 2):                                                           # strings of beads up to the next ring
                a = (i + 0.5) * pi / count + 0.6
                broken = level == 0 and 5 < i < 13
                for t in np.linspace(0, 1, 17 if level == 0 else 13):
                    far, z0 = ring + (inner - ring) * t, z + (up - z) * t - 0.20 * sin(pi * t) * (1 - 0.4 * t)
                    if broken:
                        far, z0 = inner + 0.05 * sin(i) * (1 - t), up - (1 - t) * (0.55 + 0.09 * (i % 3))
                    k.ball("glass", (far * cos(a), far * sin(a), z0), 0.0115, n=5)


def paper_streamers(k, w, d, h):
    """From the chandelier to the walls, sixty winters old and stiff with white crust. None of them passes near a camera."""
    foot = np.array((7.0, 5.5, 5.15))                                                             # this prop hangs in the middle of the room
    reach = ((0.12, 2.9, 4.9), (0.3, 10.7, 4.9), (4.6, 10.86, 4.7), (7.0, 10.86, 5.0), (9.4, 10.86, 4.7), (13.7, 10.6, 4.9), (13.88, 4.4, 4.7),
             (13.6, 0.3, 4.9), (10.6, 0.14, 4.6), (7.0, 0.14, 4.9))
    with k.at(0, d / 2, 0, pi):
        for i, end in enumerate(np.array(reach) - foot):
            a = np.arctan2(end[1], end[0])
            line = q.sag((0.95 * cos(a), 0.95 * sin(a), -1.15 - 0.25 * (i % 2)), end, 0.60 + 0.16 * (i % 3), 110)
            if i in (4, 7):                                                                       # these two have let go of the wall
                fall = line[78] - np.stack([0.12 * np.sin(np.linspace(0, 5, 34)), 0 * np.arange(34), np.linspace(0, 1.35, 34)], 1)
                line = np.vstack([line[:79], fall[1:]])
            world = line + (7.0, 5.5, 5.15)
            if min(np.linalg.norm(world - eye, axis=1).min() for eye in EYES) < 2.3:
                continue
            q.ribbon(k, PARTY[i % 4], line, 0.085, 6 + i % 4, i)
            for t in k.rng.uniform(0.08, 0.95, 26):                                               # crust on them, and what hangs from it
                b = line[int(t * (len(line) - 1))]
                p.crust_lump(k, *b, k.rng.uniform(0.014, 0.036), 0.7)
                if k.rng.random() < 0.6:
                    p.crust_drip(k, *b, k.rng.uniform(0.06, 0.26), k.rng.uniform(0.010, 0.018))
        for a, b, drop in (((0.2, 10.84, 4.5), (6.0, 10.84, 4.7), 0.45), ((8.0, 10.84, 4.7), (13.8, 10.84, 4.5), 0.45), ((0.14, 0.4, 4.4), (0.14, 6.6, 4.5), 0.5),
                           ((13.86, 0.4, 4.6), (13.86, 8.2, 4.6), 0.35)):                          # and along the walls
            q.ribbon(k, "crepe_gold", q.sag(np.array(a) - foot, np.array(b) - foot, drop, 90), 0.10, 9)


def bandstand(k, w, d, h):
    k.box("walnut", (-w / 2, 0, 0.05), (w / 2, d - 0.02, h - 0.03), 0.01)
    k.box("parquet_ball", (-w / 2, 0, h - 0.03), (w / 2, d, h), 0.008)
    for i in range(4):
        x0 = -w / 2 + 0.04 + i * (w - 0.08) / 4
        p.panel(k, "walnut", x0 + 0.02, 0.08, x0 + (w - 0.08) / 4 - 0.02, h - 0.06, d - 0.02, 0.012, 0.04)
    with k.at(w / 2, d / 2, 0, -pi / 2):
        for i in range(4):
            x0 = -d / 2 + 0.04 + i * (d - 0.08) / 4
            p.panel(k, "walnut", x0 + 0.02, 0.08, x0 + (d - 0.08) / 4 - 0.02, h - 0.06, 0.0, 0.012, 0.04)
    k.tube("brass", [(-w / 2 + 0.02, d - 0.005, h + 0.005), (w / 2 - 0.02, d - 0.005, h + 0.005)], 0.010, 8)
    for x, y, yaw in ((-0.62, 0.98, 0.2), (0.05, 0.62, 0.0), (0.66, 0.95, -0.35)):
        with k.at(0, 0, h):
            _gilt_chair(k, x, y, yaw, 0.92)
        with k.at(x - 0.52 * sin(yaw), y + 0.52 * cos(yaw), h, yaw):                               # music stand
            for a in np.arange(3) * 2 * pi / 3:
                k.tube("black_iron", [(0, 0, 0.25), (0.2 * cos(a), 0.2 * sin(a), 0.01)], 0.007, 6)
            k.tube("black_iron", [(0, 0, 0.2), (0, 0, 1.0)], 0.009, 8)
            with k.at(0, 0, 1.0, lean=0.35):
                k.box("black_iron", (-0.21, -0.006, 0), (0.21, 0.0, 0.29), 0.004)
                k.box("black_iron", (-0.21, -0.05, 0), (0.21, 0.0, 0.008), 0.002)
                with k.at(0, -0.007, 0, pi):
                    for s in (-1, 1):
                        k.card("picture:letter", s * 0.10 + 0.095, 0.01, s * 0.10 - 0.095, 0.27, 0.002)
    # the cello on its side
    with k.at(-0.55, 2.08, h + 0.10, 1.45, lean=pi / 2):
        t = np.linspace(0, 1, 60)
        half = 0.17 + 0.05 * np.cos(t * 2 * pi) * (1 - 0.2 * t) - 0.055 * np.exp(-((t - 0.52) / 0.12) ** 2)
        half *= np.clip(np.sqrt(np.sin(np.clip(t, 0.004, 0.996) * pi) * 3.2), 0, 1)
        side = np.stack([half, 0.72 * t], 1)
        body = np.vstack([side, side[::-1] * (-1, 1)])
        with k.at(0, 0, -0.36):
            k.slab("cask_oak", body, -0.085, 0.085)
            k.rim("walnut", body, [(-0.006, 0.070), (-0.006, 0.090), (0.008, 0.090)])
            k.box("piano", (-0.018, 0.09, 0.48), (0.018, 0.115, 1.10), 0.006)
            k.box("walnut", (-0.02, 0.02, 0.70), (0.02, 0.09, 1.10), 0.01)
            k.ball("walnut", (0, 0.055, 1.17), (0.03, 0.045, 0.05), 0.2, 5, 10)
            k.box("ivory", (-0.045, 0.085, 0.33), (0.045, 0.125, 0.338), 0.002)
            k.slab("piano", [(-0.014, 0.04), (0.014, 0.04), (0.024, 0.22), (-0.024, 0.22)], 0.09, 0.115)
            for x in (-0.012, -0.004, 0.004, 0.012):
                k.tube("steel", [(x, 0.115, 0.20), (x * 1.4, 0.128, 0.336), (x * 0.8, 0.118, 1.10)], 0.0012, 4)
            for s in (-1, 1):
                k.tube("ink", [(s * 0.075, 0.086, 0.27), (s * 0.06, 0.086, 0.33), (s * 0.075, 0.086, 0.40)], 0.005, 5, 5)
                for z in (1.13, 1.17):
                    k.tube("piano", [(0, 0.06, z), (s * 0.075, 0.06, z)], 0.007, 7)
    k.tube("walnut", [(-0.10, 1.80, h + 0.01), (0.52, 1.66, h + 0.012)], 0.005, 6)                   # its bow
    for x, y in ((0.3, 1.5), (-0.1, 1.7), (0.85, 1.4), (-0.85, 0.5)):
        p.papers(k, x, y, h, 2, 0.08, 0.22)
    p.crust_patch(k, -w / 2, 0.05, -w / 2 + 0.9, 0.9, h, 1.0, 0.05)
    p.crust_patch(k, 0.4, 0.05, w / 2, 0.5, h, 0.7, 0.045)


def _gilt_chair(k, x, y, yaw, h):
    """Small ballroom chair; whoever sits on it looks along +y of its own frame."""
    with k.at(x, y, 0, yaw):
        for s in (-1, 1):
            k.tube("gilt", [(s * 0.17, 0.18, 0), (s * 0.18, 0.17, 0.44)], [0.011, 0.017], 8)
            k.tube("gilt", [(s * 0.15, -0.20, 0), (s * 0.165, -0.17, 0.44), (s * 0.16, -0.22, h)], [0.011, 0.016, 0.012], 8, 5)
            k.tube("gilt", [(s * 0.175, 0.17, 0.2), (s * 0.158, -0.185, 0.2)], 0.008, 6)
        k.box("gilt", (-0.195, -0.185, 0.415), (0.195, 0.195, 0.445), 0.010)
        k.cushion("velvet_red", (-0.18, -0.17, 0.435), (0.18, 0.185, 0.485), 6, 0.010, 9)
        for z in (h - 0.02, h - 0.20):
            k.tube("gilt", [(-0.16, -0.215, z - 0.01), (0, -0.222, z + 0.015), (0.16, -0.215, z - 0.01)], 0.013, 8, 5)
        for c in (-0.09, -0.03, 0.03, 0.09):
            k.tube("gilt", [(c, -0.215, h - 0.20), (c, -0.218, h - 0.02)], 0.006, 6)


def gramophone_table(k, w, d, h):
    k.box("walnut", (-w / 2, 0, h - 0.035), (w / 2, d, h), 0.012)
    k.box("walnut", (-w / 2 + 0.05, 0.05, h - 0.14), (w / 2 - 0.05, d - 0.05, h - 0.035), 0.008)
    p.legs(k, "walnut", w, d, h - 0.03, 0.034, 0.08)
    k.box("walnut", (-w / 2 + 0.07, 0.07, 0.20), (w / 2 - 0.07, d - 0.07, 0.225), 0.006)
    for i in range(24):                                                                          # records upright below, some on the table
        with k.at(-0.36 + i * 0.027, d / 2, 0.225, roll=0.04 * sin(i * 3)):
            k.box("paper" if i % 3 else "case_teal", (0, -0.15, 0), (0.004, 0.15, 0.30), 0.001)
    for i in range(3):
        k.lathe("piano", [(0, 0), (0.15, 0), (0.15, 0.003), (0.055, 0.003), (0.05, 0.0035), (0, 0.0035)], -0.41 + 0.01 * i, 0.26 - 0.008 * i, h + 0.0036 * i, 40)
    k.lathe("sealing_wax", [(0, 0), (0.05, 0), (0, 0.0005)], -0.39, 0.244, h + 0.0110, 24)
    q.goblet(k, -0.38, 0.62, h, 0.16, 0.033, "champagne")
    p.crust_patch(k, 0.1, 0.02, w / 2, 0.2, h, 0.35, 0.03)


def gramophone(k, w, d, h):
    """Oak box, a turning record and a big brass horn."""
    k.box("walnut", (-w / 2 + 0.04, 0.02, 0.02), (w / 2 - 0.04, d - 0.04, 0.17), 0.012)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d, 0.035), 0.012)
    k.box("walnut", (-w / 2 + 0.02, 0.0, 0.165), (w / 2 - 0.02, d - 0.02, 0.19), 0.01)
    p.panel(k, "walnut", -w / 2 + 0.07, 0.05, w / 2 - 0.07, 0.15, d - 0.04, 0.008, 0.02)
    cy = d * 0.54
    k.lathe("piano", [(0, 0.196), (0.15, 0.196), (0.152, 0.200), (0.15, 0.203), (0.05, 0.203)], 0, cy, 0, 48)
    k.lathe("sealing_wax", [(0, 0.2035), (0.05, 0.2035), (0, 0.204)], 0, cy, 0, 24)
    k.tube("brass", [(w / 2 - 0.05, d * 0.3, 0.1), (w / 2 + 0.07, d * 0.3, 0.1), (w / 2 + 0.08, d * 0.3, 0.02)], 0.008, 8, 4)
    k.ball("walnut", (w / 2 + 0.08, d * 0.3, 0.0), 0.018, n=8)
    k.tube("brass", [(0.10, cy + 0.03, 0.225), (0.13, 0.10, 0.24), (0.08, 0.04, 0.26), (0.0, 0.03, 0.30)], [0.011, 0.014, 0.018, 0.022], 10, 6)
    k.lathe("brass", [(0.028, 0), (0.028, 0.022), (0, 0.024)], 0.10, cy + 0.035, 0.205, 16)
    t = np.linspace(0, 1, 22)
    axis = np.stack([0.02 * t, 0.03 + 0.30 * t ** 1.5, 0.30 + 0.30 * np.sin(t * 1.35)], 1)
    a = np.linspace(0, 2 * pi, 73)
    tangent = np.gradient(axis, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    rows = []
    for c, along, u in zip(axis, tangent, t):
        side = np.cross(along, (1.0, 0, 0))
        side /= np.linalg.norm(side)
        r = (0.022 + 0.05 * u + 0.19 * u ** 4) * (1 + 0.045 * u ** 3 * np.cos(9 * a))
        rows.append(c + r[:, None] * (np.cos(a)[:, None] * np.array((1.0, 0, 0)) + np.sin(a)[:, None] * side))
    k.sheet("brass", np.array(rows))
    k.tube("brass", rows[-1], 0.005, 6)


def ball_chairs(k, w, d, h):
    """The supper table along the windows, still laid, its candles burning; the chairs have been pushed back and over."""
    half, top = w / 2 - 0.75, 0.76
    q.draped(k, "linen", -half, 0.03, half, d - 0.03, top, (top - 0.02, top - 0.02, 0.05, top - 0.03), 0.022)
    k.box("walnut", (-half + 0.03, 0.05, top - 0.05), (half - 0.03, d - 0.05, top - 0.008), 0.006)
    for x in (-1.5, 0.0, 1.5):                                                                  # candlesticks
        k.lathe("silver", [(0, 0), (0.075, 0), (0.06, 0.015), (0.014, 0.04), (0.012, 0.22), (0.02, 0.24), (0.01, 0.26)], x, 0.30, top, 18)
        for dx, dz in ((-0.13, 0.27), (0.0, 0.33), (0.13, 0.27)):
            if dx:
                k.tube("silver", [(x, 0.30, top + 0.18), (x + dx * 0.8, 0.30, top + 0.18), (x + dx, 0.30, top + dz - 0.03)], 0.008, 8, 4)
            k.lathe("wax", [(0.014, 0), (0.012, 0.11), (0, 0.112)], x + dx, 0.30, top + dz - 0.03, 9)
            k.lathe("flame", [(0, 0), (0.012, 0.018), (0.010, 0.035), (0, 0.07)], x + dx, 0.30, top + dz + 0.082, 9)
    for i, x in enumerate(np.linspace(-half + 0.3, half - 0.3, 10)):
        y = 0.45 if i % 2 else 0.16
        k.lathe("china", [(0, 0), (0.075, 0), (0.11, 0.012), (0.105, 0.014), (0.07, 0.006), (0, 0.006)], x, y, top + 0.002, 24)
        if i % 3 != 1:
            q.goblet(k, x + 0.14, y, top, 0.17, 0.035, "champagne" if i % 2 else "wine")
        else:
            with k.at(x + 0.15, y, top + 0.036, i, pi / 2 - 0.05):
                q.goblet(k, 0, 0, -0.08, 0.17, 0.034)
    for x, y in ((-0.75, 0.34), (0.8, 0.22), (1.9, 0.38)):
        p.bottle(k, x, y, top, 0.32, 0.042)
    for kind, x, y, yaw in (("stag", -1.95, 0.30, 0.5), ("moth", -0.35, 0.40, -0.3), ("heron", 0.45, 0.28, 2.4), ("frog", 1.15, 0.42, 0.9)):
        q.mask(k, kind, x, y, top + 0.05, yaw, 1.35)
    for s in (-1, 1):                                                                           # one at each end, gone over backwards
        with k.at(s * (half + 0.36), 0.28, 0.2, s * 0.3, roll=s * 1.5):
            _gilt_chair(k, 0, 0, 0, h - 0.01)
    for x, yaw, roll in ((-0.9, 1.3, 1.5), (1.35, -1.8, -1.5)):                                  # and two against the cloth
        with k.at(x, d + 0.02, 0.2, yaw, roll=roll):
            _gilt_chair(k, 0, 0, 0, h - 0.01)
    for x, mat, a in ((-1.2, "crepe_red", 0.4), (0.15, "crepe_teal", 1.8), (1.55, "crepe_gold", 3.0)):
        q.paper_hat(k, x, 0.22, top + 0.04, mat, 0.18, pi / 2 - 0.2, a)
    q.rime(k, -half + 0.1, 0.06, -half + 1.1, d - 0.08, 0.012, 3, top)
    for _ in range(90):
        x, z = k.rng.normal(-half + 0.35, 0.26), abs(k.rng.normal(0.0, 0.30))
        p.crust_lump(k, x, k.rng.uniform(0.05, 0.5), min(z, 0.9), k.rng.uniform(0.02, 0.07), 0.9)


def champagne_table(k, w, d, h):
    """White cloth; a pyramid of full glasses, one half of which has come down."""
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        for y in (0.1, d - 0.1):
            p.leg(k, "walnut", x, y, h - 0.03, 0.03)
    k.box("walnut", (-w / 2 + 0.02, 0.02, h - 0.04), (w / 2 - 0.02, d - 0.02, h - 0.004), 0.006)
    q.draped(k, "linen", -w / 2 + 0.02, 0.02, w / 2 - 0.02, d - 0.02, h, (0.55, 0.55, 0.02, 0.6), 0.014)
    glass = [(0.030, 0), (0.004, 0.006), (0.004, 0.072), (0.030, 0.086), (0.046, 0.104), (0.047, 0.118), (0.0455, 0.118)]
    step, x0 = 0.097, 0.24
    for level in range(5):
        n = 5 - level
        for i in range(n):
            for j in range(n - i):
                x, y = x0 + (i + j / 2 + level / 2 - 2) * step, d * 0.40 + (j + level / 3 - 1.3) * step * 0.866
                if x < x0 - 0.05 - 0.05 * level and (level or i + j < 1):                             # the fallen half
                    continue
                k.lathe("glass", glass, x, y, h + 0.119 * level, 12)
                k.lathe("champagne", [(0, 0.080), (0.028, 0.0865), (0.043, 0.104), (0, 0.105)], x, y, h + 0.119 * level, 10)
    for i in range(7):
        with k.at(-0.02 - 0.05 * i + 0.02 * sin(i * 5), 0.20 + 0.35 * ((i * 3) % 7) / 7, h + 0.045, i * 1.3, pi / 2 - 0.05):
            k.lathe("glass", glass, 0, 0, -0.05, 12, 2 * pi if i % 3 else 4.2)
    for _ in range(46):
        x, y, s = k.rng.uniform(-0.45, 0.20), k.rng.uniform(0.06, d - 0.06), k.rng.uniform(0.006, 0.02)
        with k.at(x, y, h + 0.003, k.rng.uniform(0, 6), k.rng.uniform(-0.4, 0.4)):
            k.plate("glass", [(-s, -s * 0.4), (s, -s * 0.3), (0, s)], 0, 0.0015)
    for x, y in ((0.70, 0.20), (0.80, 0.30), (0.72, 0.42)):
        p.bottle(k, x, y, h, 0.32, 0.044)
        k.lathe("gilt", [(0.0150, 0.245), (0.0165, 0.255), (0.0165, 0.322), (0, 0.324)], x, y, h, 14)
    k.lathe("silver", [(0, 0), (0.09, 0), (0.12, 0.14), (0.13, 0.20), (0.135, 0.205), (0.12, 0.20)], -0.76, 0.34, h, 28)
    p.bottle(k, -0.75, 0.33, h + 0.05, 0.32, 0.044)
    q.rime(k, -0.5, 0.03, 0.12, d - 0.1, 0.010, 6, h)


def ball_mirror(k, w, d, h):
    """Tall mirror in a gilt arch, blind at the edges, with frost and crust growing up from below."""
    edge = arch(-w / 2, 0, w / 2, h, w * 0.32, 40)
    k.rim("gilt", edge, [(0, 0), (0, 0.06), (0.03, 0.095), (0.06, 0.06), (0.09, 0.075), (0.12, 0.05), (0.135, 0.06), (0.15, 0.02)])
    k.slab("mirror", arch(-w / 2 + 0.13, 0.13, w / 2 - 0.13, h - 0.13, w * 0.32 - 0.13, 40), 0.0, 0.022)
    for a in np.linspace(0.12, pi - 0.12, 15):                                                        # leaves round the arch
        x, z = w / 2 * cos(a), h - w * 0.32 + w * 0.32 * sin(a)
        with k.at(x * 0.965, 0.075, z - 0.04 * sin(a), roll=pi / 2 - a):
            k.ball("gilt", (0, 0, 0.02), (0.045, 0.02, 0.085), 0.25, 5, 8)
    k.ball("gilt", (0, 0.07, h + 0.02), (0.20, 0.05, 0.13), 0.5, 5, 14)
    for s in (-1, 1):
        k.box("gilt", (s * w / 2 - 0.10 * (s > 0), 0, 0), (s * w / 2 + 0.10 * (s < 0), 0.12, 0.26), 0.015)
    k.box("marble", (-w / 2 - 0.05, 0, -0.08), (w / 2 + 0.05, 0.20, 0.0), 0.015)
    for _ in range(int(60 * w)):
        x = k.rng.uniform(-w / 2 + 0.15, w / 2 - 0.15)
        z = 0.12 + abs(k.rng.normal(0, 0.16 + 0.22 * (abs(x) / (w / 2)) ** 2))
        p.crust_lump(k, x, 0.026, z, k.rng.uniform(0.012, 0.05), 0.9)
    u, v = np.meshgrid(np.linspace(-w / 2 + 0.14, w / 2 - 0.14, 70), np.linspace(0.13, 1.3, 50), indexing="ij")
    n = fbm(np.stack([u.ravel() * 3, v.ravel() * 3, 0 * u.ravel()], 1), 5, 4).reshape(u.shape)
    k.sheet("snow", np.stack([u, 0.018 + 0.03 * np.clip(n - 0.30 - 0.42 * (v - 0.13), -0.2, 0.3), v], -1)[::-1])
