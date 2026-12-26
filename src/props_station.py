"""The cable-car station."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import rect


def cable_car(k, w, d, h):
    """Rounded cabin with a sliding door open towards the platform."""
    r, z0 = 0.35, 0.22
    y0, y1 = 0.05, d - 0.05
    half = w / 2 - 0.05
    sill, top, roof = 1.05, 2.15, h - 0.28
    turn = np.linspace(0, pi / 2, 7)
    corners = [(half - r, y1 - r, 0), (-half + r, y1 - r, pi / 2), (-half + r, y0 + r, pi), (half - r, y0 + r, 3 * pi / 2)]
    plan = np.array([(cx + r * cos(a0 + t), cy + r * sin(a0 + t)) for cx, cy, a0 in corners for t in turn])
    closed = np.vstack([plan, plan[:1]])
    lens = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    door = (-0.62, 0.62)

    def skin(mat, a, b, out=0.0, gap=True):
        """Ring of body panels between two heights, left open at the door."""
        for q0, q1 in zip(closed, closed[1:]):
            front = q0[1] > y1 - 0.01 and q1[1] > y1 - 0.01
            pieces = [(q0, q1)]
            if front and gap:
                pieces = [((q0[0], q0[1]), (door[1], q0[1])), ((door[0], q1[1]), (q1[0], q1[1]))]
            for u, v in pieces:
                n = np.array([v[1] - u[1], u[0] - v[0]]) / (np.hypot(v[1] - u[1], u[0] - v[0]) + 1e-9)
                u2, v2 = np.array(u) + n * out, np.array(v) + n * out
                k.sheet(mat, [[(*u2, a), (*u2, b)], [(*v2, a), (*v2, b)]][::-1])
    skin("case_teal", z0, sill)
    skin("paint_cream", sill, sill + 0.10, 0.006)
    skin("case_teal", top, roof)
    skin("paint_cream", z0 + 0.32, z0 + 0.38, 0.005)
    skin("glass", sill + 0.10, top, -0.01)
    for t in np.linspace(0, lens[-1], 27)[:-1]:                                               # window posts
        q = [np.interp(t, lens, closed[:, n]) for n in (0, 1)]
        if not (q[1] > y1 - 0.02 and door[0] < q[0] < door[1]):
            k.tube("case_teal", [(*q, sill), (*q, top + 0.02)], 0.028, 8)
    for x in door:
        k.box("chrome", (x - 0.03, y1 - 0.05, z0), (x + 0.03, y1 + 0.02, top + 0.08), 0.008)
    k.box("chrome", (door[0], y1 - 0.04, top + 0.05), (door[1] + 1.25, y1 + 0.045, top + 0.11), 0.008)
    with k.at(door[1] + 0.66, y1 + 0.03):                                                     # door slid to the side
        k.rim("case_teal", rect(-0.60, z0 + 0.03, 0.60, top + 0.04), [(0, 0), (0, 0.035), (0.09, 0.035), (0.09, 0)])
        k.box("case_teal", (-0.55, 0.0, z0 + 0.05), (0.55, 0.028, sill), 0.006)
        k.box("glass", (-0.52, 0.012, sill), (0.52, 0.017, top - 0.04), 0.0)
        p.handle(k, "chrome", -0.5, 1.2, 0.03, 0.02, 0.03)
    # floor, inside, roof
    k.plate("tread", plan, z0 - 0.06, z0)
    k.plate("black_iron", plan * (0.97, 1) - (0, 0), z0 - 0.16, z0 - 0.06)
    k.plate("paint_cream", plan, roof - 0.02, roof)
    k.sheet("paint_cream", [[(x * (1 - 0.10 * s), d / 2 + (y - d / 2) * (1 - 0.16 * s),
                              roof + 0.20 * sin(s * pi / 2)) for s in np.linspace(0, 1, 7)] for x, y in closed])
    k.plate("snow", [(x * 0.9, d / 2 + (y - d / 2) * 0.84) for x, y in plan], roof + 0.18, roof + 0.24)
    k.box("oak", (-half + 0.12, y0 + 0.05, 0.62), (half - 0.12, y0 + 0.50, 0.67), 0.012)
    k.box("oak", (-half + 0.12, y0 + 0.04, 0.72), (half - 0.12, y0 + 0.08, 1.02), 0.012)
    for x in np.linspace(-half + 0.4, half - 0.4, 4):
        k.box("black_iron", (x - 0.02, y0 + 0.1, z0), (x + 0.02, y0 + 0.45, 0.62), 0.004)
    for s in (-1, 1):
        k.tube("chrome", [(s * 1.1, d / 2, z0), (s * 1.1, d / 2, roof)], 0.02, 10)
    k.box("globe", (-0.5, d / 2 - 0.10, roof - 0.07), (0.5, d / 2 + 0.10, roof - 0.03), 0.01)
    text(k, "white_letter", "NEBELQUELL", 0.13, -1.45, y1 + 0.002, 0.70, "sans", 0.002)
    text(k, "white_letter", "1", 0.22, 1.25, y1 + 0.066, 0.66, "sans", 0.002)
    k.box("concrete", (-w / 2, d - 0.03, -0.35), (w / 2, d + 0.24, -0.005), 0.01)                 # edge of the platform
    k.box("tread", (door[0], y1 - 0.02, z0 - 0.21), (door[1], d + 0.22, z0 - 0.17), 0.006)       # boarding plate
    # hanger
    for s in (-1, 1):
        k.box("paint_green", (s * 0.95 - 0.05, d / 2 - 0.35, roof + 0.15), (s * 0.95 + 0.05, d / 2 + 0.35, roof + 0.28), 0.012)
        k.tube("paint_green", [(s * 0.95, d / 2, roof + 0.2), (s * 0.95, d / 2, h + 1.05)], 0.05, 10)


def platform_rail(k, w, d, h):
    """Railing along the drop, with a wire field and a yellow foot board."""
    y, posts = d / 2, max(2, round(w / 1.15) + 1)
    for x in np.linspace(-w / 2 + 0.04, w / 2 - 0.04, posts):
        k.box("paint_green", (x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, h - 0.03), 0.006)
        k.box("steel", (x - 0.07, y - 0.07, 0), (x + 0.07, y + 0.07, 0.012), 0.002)
    k.tube("paint_yellow", [(-w / 2, y, h - 0.025), (w / 2, y, h - 0.025)], 0.028, 12)
    k.tube("paint_green", [(-w / 2, y, h * 0.55), (w / 2, y, h * 0.55)], 0.018, 10)
    k.box("paint_yellow", (-w / 2, y - 0.012, 0.02), (w / 2, y + 0.012, 0.16), 0.004)
    n = round(w / 0.085)
    x = np.linspace(-w / 2 + 0.05, w / 2 - 0.05, n)
    lo = np.stack([x - 0.0022, 0 * x + y - 0.0022, 0 * x + 0.16], 1)
    k.box("steel", lo, lo + (0.0044, 0.0044, h - 0.2), 0.0)
    z = np.arange(0.24, h - 0.08, 0.085)
    lo = np.stack([0 * z - w / 2 + 0.04, 0 * z + y - 0.0022, z], 1)
    k.box("steel", lo, lo + (w - 0.08, 0.0044, 0.0044), 0.0)
    for x0 in k.rng.uniform(-w / 2 + 0.2, w / 2 - 0.2, 7):                                     # snow on the top bar
        k.ball("snow", (x0, y, h + 0.005), (0.16, 0.035, 0.03), 0.3, 4, 8)


def control_desk(k, w, d, h):
    """Sloped console: levers, gauges, lamps, a big key switch."""
    top = 0.88
    side = [(0.02, 0.0), (d - 0.12, 0.0), (d - 0.05, top - 0.08), (d - 0.02, top - 0.03), (d * 0.36, h - 0.10), (d * 0.34, h),
            (0.02, h)]
    pts = np.array(side)
    n = len(pts)
    body = np.array([[(x, y, z) for y, z in side] for x in (-w / 2 + 0.03, w / 2 - 0.03)])
    k.sheet("paint_green", np.concatenate([body, body[:, :1]], 1))
    for s in (-1, 1):
        with k.at(s * (w / 2 - 0.03), 0, 0, yaw=-pi / 2):
            k.slab("paint_green", np.stack([-pts[:, 0], pts[:, 1]], 1)[::-1], -0.02, 0.02)
    k.box("black_iron", (-w / 2 + 0.06, 0.05, 0), (w / 2 - 0.06, d - 0.10, 0.08), 0.0)
    lean = np.arctan2(h - 0.10 - (top - 0.03), d - 0.02 - d * 0.36)
    with k.at(0, d - 0.02, top - 0.03, lean=pi / 2 - lean):                                  # local xz plane = the sloped panel
        long = np.hypot(d - 0.02 - d * 0.36, h - 0.10 - top + 0.03)
        k.box("steel", (-w / 2 + 0.08, -0.004, 0.03), (w / 2 - 0.08, 0.004, long - 0.03), 0.004)
        for x in (0.82, 0.56):
            p.dial(k, "gauge_face", x, long * 0.60, 0.004, 0.10, "black_iron", ((-1.4, 0.8, 0.008),))
        for i, x in enumerate((0.28, 0.12, -0.04)):                                           # levers in slots
            k.box("rubber", (x - 0.012, 0.004, 0.10), (x + 0.012, 0.008, long - 0.10), 0.0)
            z = long * (0.35 + 0.15 * i)
            k.tube("chrome", [(x, 0.0, z), (x, 0.13, z - 0.03)], 0.009, 8)
            k.ball(("enamel_red", "piano", "piano")[i], (x, 0.145, z - 0.034), 0.022, n=10)
        for i in range(4):
            for j in range(2):
                p.disc(k, "chrome", -0.25 - i * 0.09, 0.15 + j * 0.12, 0.004, 0.026, 0.006, 16)
                k.ball("lamp_red" if (i, j) in ((0, 1), (3, 0)) else "lamp_dead", (-0.25 - i * 0.09, 0.012, 0.15 + j * 0.12),
                       (0.018, 0.012, 0.018), n=8)
        k.box("paint_yellow", (-0.92, 0.004, 0.08), (-0.66, 0.008, long - 0.08), 0.002)
        with k.at(-0.79, 0.008, long / 2, lean=-pi / 2):
            k.lathe("enamel_red", [(0.02, 0), (0.02, 0.03), (0.05, 0.035), (0.05, 0.05), (0, 0.06)], n=20)
    k.box("paper", (0.30, 0.05, h), (0.62, 0.28, h + 0.01), 0.002)
    p.panel(k, "paint_green", -w / 2 + 0.15, 0.15, -0.05, top - 0.18, d - 0.085, 0.01, 0.03)
    p.panel(k, "paint_green", 0.05, 0.15, w / 2 - 0.15, top - 0.18, d - 0.085, 0.01, 0.03)
    k.tube("steel", [(-w / 2 + 0.15, 0.06, h), (-w / 2 + 0.15, 0.06, 2.9)], 0.02, 8)
    k.tube("black_iron", [(-0.65, 0.12, h), (-0.65, 0.16, h + 0.22), (-0.62, 0.3, h + 0.28)], 0.008, 8, 5)      # microphone
    k.ball("black_iron", (-0.62, 0.32, h + 0.28), 0.028, n=10)


def ticket_booth(k, w, d, h):
    """Wooden booth with a window to the platform side; its lamp still flickers."""
    k.box("cream", (-w / 2, 0, h - 0.10), (w / 2, d, h), 0.02)
    k.box("cream", (-w / 2 - 0.0, 0, h - 0.17), (w / 2 + 0.0, d - 0.02, h - 0.10), 0.012)
    def side(half, y):
        k.box("cream", (-half, y - 0.05, 0), (half, y, 0.98), 0.004)
        count = round(half * 2 / 0.12)
        for i in range(count):
            x = -half + (i + 0.5) * 2 * half / count
            k.box("cream", (x - half / count + 0.003, y - 0.01, 0.10), (x + half / count - 0.003, y + 0.012, 0.96), 0.005)
        k.box("walnut", (-half, y - 0.05, 0), (half, y + 0.02, 0.10), 0.006)
        k.box("walnut", (-half, y - 0.06, 0.96), (half, y + 0.03, 1.03), 0.010)
        k.box("cream", (-half, y - 0.05, 2.12), (half, y, h - 0.12), 0.004)
        panes = max(2, round(half * 2 / 0.6))
        for i in range(panes + 1):
            x = -half + i * 2 * half / panes
            k.box("cream", (max(x - 0.035, -half), y - 0.05, 1.0), (min(x + 0.035, half), y + 0.004, 2.15), 0.006)
        for i in range(panes):
            x0, x1 = -half + i * 2 * half / panes + 0.035, -half + (i + 1) * 2 * half / panes - 0.035
            if k.rng.random() < 0.8:
                k.box("pane", (x0, y - 0.03, 1.03), (x1, y - 0.026, 2.12), 0.0)
    with k.at(0, d - 0.03):
        side(w / 2, 0)
    with k.at(w / 2 - 0.03, d / 2, 0, yaw=-pi / 2):
        side(d / 2, 0)
    k.box("walnut", (-0.45, d - 0.05, 1.0), (0.45, d + 0.0, 1.05), 0.01)
    k.lathe("brass", [(0.09, 0), (0.09, 0.008), (0.0, 0.01)], 0, d - 0.04, 1.05, 24)
    k.box("board", (-w / 2 + 0.05, 0.05, 0.78), (w / 2 - 0.06, d - 0.1, 0.82), 0.006)               # counter inside
    p.papers(k, 0.1, d - 0.4, 0.82, 5, 0.15)
    k.box("brass", (0.35, d - 0.62, 0.82), (0.65, d - 0.32, 1.02), 0.02)                           # ticket machine
    k.box("enamel", (-0.6, d - 0.028, h - 0.36), (0.6, d - 0.015, h - 0.20), 0.004)
    text(k, "ink", "FAHRKARTEN", 0.085, 0, d - 0.0145, h - 0.325, "sans", 0.001)
    k.tube("rubber", [(0, d * 0.4, h - 0.1), (0, d * 0.4, h - 0.28)], 0.006, 6)
    k.lathe("bulb", [(0, -0.09), (0.028, -0.06), (0.02, 0)], 0, d * 0.4, h - 0.28, 12)


def waiting_bench(k, w, d, h):
    """Double bench, back to back, with a forgotten scarf."""
    mid = d / 2
    for x in (-w / 2 + 0.08, 0, w / 2 - 0.08):
        k.box("black_iron", (x - 0.025, 0.06, 0), (x + 0.025, 0.12, 0.42), 0.008)
        k.box("black_iron", (x - 0.025, d - 0.12, 0), (x + 0.025, d - 0.06, 0.42), 0.008)
        k.box("black_iron", (x - 0.025, 0.05, 0.38), (x + 0.025, d - 0.05, 0.43), 0.008)
        k.box("black_iron", (x - 0.025, mid - 0.03, 0), (x + 0.025, mid + 0.03, h - 0.02), 0.008)
    for s in (-1, 1):
        for i in range(5):
            y = mid + s * (0.08 + i * 0.085)
            k.box("oak", (-w / 2, y - 0.036, 0.43), (w / 2, y + 0.036, 0.465), 0.008)
        for i in range(4):
            z = 0.55 + i * 0.095
            k.box("oak", (-w / 2, mid + s * (0.055 - i * 0.008) - 0.012, z - 0.036),
                  (w / 2, mid + s * (0.055 - i * 0.008) + 0.012, z + 0.036), 0.007)
    k.box("oak", (-w / 2, mid - 0.05, h - 0.03), (w / 2, mid + 0.05, h), 0.010)
    t = np.linspace(0, 1, 30)
    line = np.stack([0.55 + 0.05 * np.sin(t * 5), mid + 0.52 - 0.55 * t, 0.475 + 0.44 * np.clip(t * 1.6 - 0.6, 0, 1)], 1)
    k.sheet("velvet_red", np.stack([line + (e, 0.01 * np.sin(e * 60), 0.01 * np.cos(e * 40)) for e in np.linspace(-0.09, 0.09, 8)]))
    p.papers(k, -0.5, mid + 0.3, 0.468, 2, 0.06, 0.2)


def winch_motor(k, w, d, h):
    """Drive of the cable car: motor, gearbox, spoked wheel and brake, on a concrete bed."""
    k.box("concrete", (-w / 2, 0, 0), (w / 2, d, 0.28), 0.03)
    k.box("paint_green", (-w / 2 + 0.15, d * 0.18, 0.28), (w / 2 - 0.15, d * 0.95, 0.38), 0.012)
    with k.at(-0.55, d * 0.42, 0.85, roll=pi / 2):                                            # motor drum, axis along x
        k.lathe("paint_green", [(0, -0.45), (0.36, -0.45), (0.42, -0.38), (0.42, 0.38), (0.36, 0.45), (0, 0.45)], n=40)
        for a in np.linspace(0, 2 * pi, 28, endpoint=False):
            k.box("paint_green", *((lambda c, s: ((0.425 * c - 0.012, 0.425 * s - 0.012, -0.34),
                                                  (0.45 * c + 0.012, 0.45 * s + 0.012, 0.34)))(cos(a), sin(a))), 0.003)
    for x in (-0.9, -0.2):
        k.box("paint_green", (x - 0.08, d * 0.25, 0.38), (x + 0.08, d * 0.60, 0.62), 0.02)
    k.box("paint_grey", (-0.02, d * 0.22, 0.38), (0.42, d * 0.68, 1.25), 0.05)
    for y in np.linspace(d * 0.26, d * 0.64, 5):
        for z in (0.48, 1.16):
            k.ball("steel", (-0.02, y, z), 0.022, n=6)
            k.ball("steel", (0.42, y, z), 0.022, n=6)
    k.tube("steel", [(-0.1, d * 0.42, 0.85), (0.95, d * 0.42, 0.85)], 0.05, 14)
    x = 0.72
    with k.at(x, d * 0.42, 0.95, roll=pi / 2):                                                # rope wheel
        k.lathe("paint_red", [(0.66, -0.08), (0.80, -0.08), (0.72, 0), (0.80, 0.08), (0.66, 0.08), (0.66, -0.08)], n=48)
        k.lathe("paint_red", [(0.12, -0.10), (0.16, -0.10), (0.16, 0.10), (0.12, 0.10)], n=20)
    for a in np.arange(6) * pi / 3 + 0.3:
        k.tube("paint_red", [(x, d * 0.42 + 0.14 * cos(a), 0.95 + 0.14 * sin(a)),
                             (x, d * 0.42 + 0.68 * cos(a), 0.95 + 0.68 * sin(a))], 0.045, 8)
    ring = np.linspace(0.3, pi + 0.5, 24)
    k.tube("black_iron", [(x, d * 0.42 + 0.755 * cos(a), 0.95 + 0.755 * sin(a)) for a in ring] + [(x, d * 0.42 - 0.9, 1.4),
                                                            (x, 0.05, h)], 0.03, 8)
    k.box("paint_yellow", (0.98, d * 0.1, 0.28), (1.02, d * 0.9, 0.30), 0.0)
    for y in (d * 0.08, d * 0.92):
        k.tube("paint_yellow", [(1.05, y, 0.28), (1.05, y, 1.15)], 0.022, 8)
    k.tube("paint_yellow", [(1.05, d * 0.08, 1.15), (1.05, d * 0.92, 1.15)], 0.022, 8)
    k.tube("rubber", [(-0.55, d * 0.65, 0.7), (-0.6, d * 0.85, 0.35), (-1.0, d * 0.9, 0.3), (-1.1, d * 0.5, 0.3)], 0.025, 8, 6)
    k.box("paint_grey", (-w / 2 + 0.05, d - 0.45, 0.28), (-w / 2 + 0.45, d - 0.12, 1.2), 0.012)
    k.box("paint_yellow", (-w / 2 + 0.15, d - 0.121, 0.85), (-w / 2 + 0.35, d - 0.117, 1.03), 0.002)
    k.lathe("steel", [(0, 0), (0.13, 0), (0.13, 0.26), (0.135, 0.265)], 0.2, d - 0.22, 0.28, 20)


def luggage_heap(k, w, d, h):
    for mat, x, y, z, turn, size in (("leather_tan", -0.42, 0.10, 0.0, 0.05, (0.95, 0.55, 0.30)),
                                     ("leather", 0.52, 0.12, 0.0, -0.08, (0.85, 0.60, 0.26)), ("wool_grey", 0.5, 0.86, 0.0, 0.2,
                                                            (0.70, 0.40, 0.24)),
                                     ("leather_black", -0.40, 0.14, 0.30, -0.12, (0.85, 0.50, 0.22)), ("leather_tan", 0.48, 0.16,
                                                            0.26, 0.14, (0.75, 0.48, 0.24)), ("canvas", -0.36, 0.16, 0.52, 0.10,
                                                            (0.70, 0.45, 0.24)),
                                     ("leather", 0.44, 0.18, 0.50, -0.05, (0.62, 0.42, 0.22)), ("leather_black", -0.30, 0.22, 0.76,
                                                            -0.1, (0.52, 0.36, 0.18))):
        with k.at(x, y, z, turn):
            p.suitcase(k, mat, *size)
    # skis and poles leaning in, a rucksack
    with k.at(-0.55, 0.95, 0, 0.3):
        k.cushion("canvas", (-0.24, 0, 0), (0.24, 0.32, 0.52), 4, n=12)
        k.cushion("canvas", (-0.15, 0.24, 0.08), (0.15, 0.38, 0.30), 4, n=9)
        for s in (-1, 1):
            k.box("leather", (s * 0.10 - 0.015, 0.29, 0.02), (s * 0.10 + 0.015, 0.335, 0.50), 0.004)
    k.lathe("velvet_green", [(0, 0), (0.17, 0), (0.165, 0.15), (0.12, 0.17), (0, 0.17)], 0.46, 0.40, 0.72, 28)
    for x in (0.86, 0.94):
        with k.at(x, 0.12, 0, lean=0.05, roll=-0.04):
            k.box("oak", (-0.035, -0.008, 0), (0.035, 0.008, 1.9), 0.004)
