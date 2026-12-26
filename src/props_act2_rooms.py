"""Room 22, which belongs to Jhon and Christoph, and room 14, where everything is ready for a ball."""
from math import cos, pi, sin

import numpy as np

import props_act2_parts as q
import props_parts as p
from bl import text
from mats_pictures_act2 import is_own
from meshlib import arch, rect


def _pillow(k, mat, x, y, z, w, d, thick=0.16, sag=0.03, yaw=0.0):
    with k.at(x, y, z, yaw):
        k.cushion(mat, (-w / 2, -d / 2, 0), (w / 2, d / 2, thick), 3.0, sag, 16)


# ------------------------------------------------------------------------------------------------------- room 22

def beds_together(k, w, d, h):
    """Two beds with one quilt over the gap. One corner is made like in a good hotel, the other one is slept in."""
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.012, s * w / 2))
        k.box("oak", (x0, 0.0, 0.1), (x1, 0.05, 1.05), 0.012)
        k.box("oak", (x0 - 0.0, -0.0, 1.03), (x1, 0.07, 1.09), 0.018)
        p.panel(k, "oak", x0 + 0.08, 0.45, x1 - 0.08, 0.98, 0.05, 0.012, 0.045)
        k.box("oak", (x0, d - 0.05, 0.1), (x1, d, 0.56), 0.012)
        k.box("oak", (x0, d - 0.06, 0.54), (x1, d + 0.005, 0.585), 0.014)
        p.panel(k, "oak", x0 + 0.08, 0.18, x1 - 0.08, 0.48, d, 0.01, 0.04)
        for x in (x0 + 0.03, x1 - 0.03):
            for y in (0.04, d - 0.04):
                p.leg(k, "oak", x, y, 0.14, 0.03)
        k.box("oak", (x0 if s < 0 else x1 - 0.03, 0.05, 0.2), (x0 + 0.03 if s < 0 else x1, d - 0.05, 0.34), 0.008)
        k.cushion("sheet_white", (x0 + 0.02, 0.06, 0.26), (x1 - 0.02, d - 0.06, 0.50), 10)
        _pillow(k, "sheet_white", s * 0.5, 0.33, 0.49, 0.72, 0.46, 0.17, 0.05 if s > 0 else 0.015, 0.05 * s)
    _pillow(k, "wool_mustard", 0.42, 0.52, 0.55, 0.36, 0.36, 0.13, 0.02, 0.5)
    _pillow(k, "wool_teal", -0.36, 0.50, 0.55, 0.36, 0.36, 0.13, 0.02, -0.25)
    # the turned-down sheet, then the quilt
    u, v = np.meshgrid(np.linspace(-w / 2 - 0.02, w / 2 + 0.02, 70), np.linspace(0.60, 0.92, 14), indexing="ij")
    edge = np.maximum(np.abs(u) - w / 2 + 0.06, 0)
    k.sheet("linen", np.stack([u, v, 0.548 + 0.010 * np.sin(u * 13 + v * 9) + 0.012 * np.sin((v - 0.6) / 0.32 * pi) - edge * 2.4], -1))
    u, v = np.meshgrid(np.linspace(-1.24, 1.24, 130), np.linspace(0.80, d - 0.05, 90), indexing="ij")
    side = np.maximum(np.abs(u) - w / 2 + 0.03, 0)
    rumple = 0.022 * np.exp(-(((u - 0.55) / 0.35) ** 2 + ((v - 1.15) / 0.35) ** 2)) * (1 + np.sin(u * 21 + v * 13))
    wave = 0.006 * np.sin(u * 8 + v * 5) + 0.004 * np.sin(u * 15 - v * 11) - 0.012 * np.exp(-(u / 0.03) ** 2)
    hang = np.minimum(side * 5, 1) * 0.014 * np.sin(v * 17 + np.sign(u))
    k.sheet("picture:quilt", np.stack([np.clip(u, -w / 2 + 0.03, w / 2 - 0.03) + np.sign(u) * (np.minimum(side, 0.02) + hang), v,
                                       0.588 + wave + rumple - side * 0.95 - 0.02 * (v > d - 0.12)], -1), image=True)
    # fairy lights round the headboards: it is Christmas
    line = [(x, 0.085, 1.10 + 0.045 * sin(x * 9) - 0.10 * (1 - abs(x))) for x in np.linspace(-1.0, 1.0, 41)]
    k.tube("rubber", line, 0.0028, 5)
    for x, y, z in line[1::2]:
        k.ball("fairy", (x, y + 0.006, z - 0.012), (0.008, 0.008, 0.011), n=6)


def nightstand(k, w, d, h):
    k.box("oak", (-w / 2, 0, h - 0.03), (w / 2, d, h), 0.01)
    k.box("oak", (-w / 2 + 0.02, 0.01, 0.12), (w / 2 - 0.02, d - 0.03, h - 0.03), 0.008)
    p.legs(k, "oak", w, d - 0.02, 0.14, 0.022, 0.05)
    p.drawer(k, "oak", -w / 2 + 0.045, h - 0.17, w / 2 - 0.045, h - 0.05, d - 0.03)
    p.panel(k, "oak", -w / 2 + 0.045, 0.15, w / 2 - 0.045, h - 0.19, d - 0.03, 0.01, 0.035)
    k.lathe("glass", [(0, 0.004), (0.028, 0), (0.033, 0.10), (0.031, 0.10), (0.026, 0.006)], -0.16, 0.42, h, 18)
    for x in (0.045, 0.102):                                                                   # his spare glasses
        k.tube("ink", [(x + 0.024 * cos(a), 0.445 + 0.017 * sin(a), h + 0.006) for a in np.linspace(0, 2 * pi, 17)], 0.0024, 5)
    k.tube("ink", [(0.021, 0.445, h + 0.007), (0.03, 0.415, h + 0.007), (0.115, 0.41, h + 0.007)], 0.0022, 5)


def our_book(k, w, d, h):
    """El Laberinto del Olvido, lying flat. The cover is a picture of its own."""
    k.box("wool_cream", (-w / 2 + 0.003, 0.003, 0.003), (w / 2 - 0.003, d - 0.003, h - 0.003), 0.001)
    k.box("case_teal", (-w / 2, 0, 0), (w / 2, d, 0.003), 0.001)
    k.box("case_teal", (-w / 2, 0, h - 0.003), (w / 2, d, h), 0.001)
    k.box("case_teal", (w / 2 - 0.004, 0, 0), (w / 2, d, h), 0.0015)
    q.flat_card(k, "oil:book", 0, d / 2, h + 0.0006, min(w, d * 1292 / 2000), d)                 # the real cover keeps its shape
    if not is_own("book"):
        for line, size, back in (("EL LABERINTO", 0.0115, 0.036), ("DEL OLVIDO", 0.0115, 0.056)):
            with k.at(0, back, h + 0.0008, lean=pi / 2):
                text(k, "gilt", line, size, 0, 0, 0, "serif", 0.0004)


def iron_stove(k, w, d, h):
    k.box("slate", (-w / 2, 0, 0), (w / 2, d, 0.03), 0.008)
    cy = d * 0.46
    for x in (-0.19, 0.19):
        for y in (cy - 0.17, cy + 0.17):
            k.tube("black_iron", [(x, y, 0.20), (x * 1.12, y + (y - cy) * 0.12, 0.10), (x * 1.05, y, 0.03)], [0.026, 0.018, 0.024], 10, 4)
    k.box("black_iron", (-0.25, cy - 0.22, 0.17), (0.25, cy + 0.22, 0.22), 0.012)
    k.box("black_iron", (-0.225, cy - 0.20, 0.22), (0.225, cy + 0.20, 0.74), 0.02)
    k.box("black_iron", (-0.26, cy - 0.23, 0.74), (0.26, cy + 0.23, 0.78), 0.012)
    front = cy + 0.20
    p.panel(k, "black_iron", -0.18, 0.28, 0.18, 0.66, front, 0.012, 0.03)
    k.slab("steam_window", arch(-0.12, 0.36, 0.12, 0.58, 0.09), front + 0.008, front + 0.0135)
    k.rim("black_iron", arch(-0.12, 0.36, 0.12, 0.58, 0.09), [(-0.02, front), (-0.02, front + 0.02), (0.006, front + 0.022),
                                                              (0.006, front + 0.01)])
    for x in (-0.06, 0.0, 0.06):
        k.box("black_iron", (x - 0.005, front + 0.012, 0.36), (x + 0.005, front + 0.02, 0.575), 0.002)
    k.tube("chrome", [(0.155, front + 0.012, 0.46), (0.155, front + 0.05, 0.46), (0.155, front + 0.05, 0.40)], 0.008, 8, 4)
    k.box("embers", (-0.13, front - 0.004, 0.245), (0.13, front + 0.004, 0.262), 0.001)
    k.lathe("black_iron", [(0.10, 0), (0.10, 0.008), (0.085, 0.012), (0, 0.012)], 0.10, cy + 0.03, 0.78, 24)
    k.tube("black_iron", [(-0.08, cy - 0.10, 0.78), (-0.08, cy - 0.10, 2.10), (-0.08, 0.02, 2.30), (-0.08, -0.05, 2.30)], 0.062, 18, 5)
    for z in (0.80, 1.45):
        p.flange(k, "black_iron", (-0.08, cy - 0.10, z), 2, 0.045)
    k.lathe("enamel_red", [(0, 0), (0.085, 0), (0.10, 0.03), (0.095, 0.10), (0.055, 0.14), (0.03, 0.145), (0.012, 0.155), (0.018, 0.17),
                           (0, 0.175)], 0.10, cy + 0.03, 0.792, 26)                                                       # kettle
    k.tube("enamel_red", [(0.17, cy + 0.07, 0.86), (0.22, cy + 0.10, 0.90), (0.245, cy + 0.115, 0.95)], [0.02, 0.014, 0.010], 10, 5)
    k.tube("piano", [(0.03, cy + 0.0, 0.91), (0.05, cy + 0.01, 1.0), (0.10, cy + 0.03, 1.03), (0.15, cy + 0.05, 1.0), (0.17, cy + 0.06, 0.91)],
           0.007, 8, 5)
    for i, (x, z) in enumerate(((-0.33, 0.075), (-0.30, 0.15), (-0.335, 0.22))):                                           # firewood
        k.tube("board", [(x, 0.08, z), (x + 0.01, d - 0.12, z)], 0.042 - 0.004 * i, 9)


def open_suitcases(k, w, d, h):
    """Their two cases, open on a folding rack; the clothes lie exactly 0.62 high."""
    for s in (-1, 1):
        x0 = s * w / 4
        for y in (0.06, d - 0.06):
            for t in (-1, 1):
                k.tube("oak", [(x0 - t * 0.30, y, 0), (x0 + t * 0.30, y, 0.42)], 0.016, 8)
        for t in (-0.30, 0.30):
            k.tube("oak", [(x0 + t, 0.03, 0.42), (x0 + t, d - 0.03, 0.42)], 0.016, 8)
        for y in np.linspace(0.12, d - 0.12, 3):
            k.box("leather", (x0 - 0.30, y - 0.025, 0.43), (x0 + 0.30, y + 0.025, 0.436), 0.002)
        mat, wide = ("case_mustard", 0.66) if s < 0 else ("case_teal", 0.70)
        a, b, z = x0 - wide / 2, x0 + wide / 2, 0.437
        k.box(mat, (a, 0.05, z), (b, d - 0.01, z + 0.012), 0.004)
        for lo, hi in (((a, 0.05), (b, 0.062)), ((a, d - 0.022), (b, d - 0.01)), ((a, 0.05), (a + 0.012, d - 0.01)),
                       ((b - 0.012, 0.05), (b, d - 0.01))):
            k.box(mat, (*lo, z), (*hi, z + 0.155), 0.004)
        for x in (a, b):
            for y in (0.05, d - 0.01):
                k.ball("leather", (x, y, z + 0.02), 0.022, n=8)
                k.ball("leather", (x, y, z + 0.14), 0.022, n=8)
        for x in (x0 - 0.18, x0 + 0.18):
            k.box("brass", (x - 0.016, d - 0.012, z + 0.10), (x + 0.016, d, z + 0.15), 0.003)
        p.handle(k, "leather", x0, z + 0.08, d - 0.01, 0.12, 0.03)
        k.box("linen", (a + 0.015, 0.064, z + 0.012), (b - 0.015, d - 0.024, z + 0.06), 0.01)
        with k.at(x0, 0.045, z + 0.15, lean=0.17):                                                # the lid leans against the wall
            k.box(mat, (-wide / 2, -0.09, 0), (wide / 2, -0.078, 0.44), 0.006)
            for lo, hi in (((-wide / 2, 0.0), (-wide / 2 + 0.012, 0.44)), ((wide / 2 - 0.012, 0.0), (wide / 2, 0.44)),
                           ((-wide / 2, 0.428), (wide / 2, 0.44))):
                k.box(mat, (lo[0], -0.09, lo[1]), (hi[0], 0.0, hi[1]), 0.004)
            k.box("linen", (-wide / 2 + 0.013, -0.078, 0.01), (wide / 2 - 0.013, -0.070, 0.427), 0.002)
            for x in (-0.16, 0.16):
                k.box("leather", (x - 0.012, -0.070, 0.01), (x + 0.012, -0.064, 0.427), 0.002)
    for mat, x, y, wide, deep in (("wool_cream", -0.50, 0.33, 0.27, 0.36), ("wool_mustard", -0.225, 0.33, 0.26, 0.36),
                                  ("wool_blue", 0.45, 0.33, 0.27, 0.36), ("sheet_white", 0.18, 0.40, 0.24, 0.20)):
        q.folded(k, mat, x, y, 0.49, wide, deep, 3, 0.0432)
    for i, mat in enumerate(("wool_red", "wool_cream", "wool_teal", "wool_red")):                   # the good socks, in pairs
        x, y = 0.12 + 0.078 * (i % 2), 0.16 + 0.085 * (i // 2)
        k.ball(mat, (x, y, 0.585), (0.036, 0.042, 0.034), 0.06, 3, 12)
        k.tube("wool_cream" if mat != "wool_cream" else "wool_red", [(x + 0.030 * cos(t), y + 0.036 * sin(t), 0.600) for t in
                                                                     np.linspace(0, 2 * pi, 17)], 0.0035, 5)
    k.tube("wool_teal", [(0.62, 0.36, 0.60), (0.64, 0.50, 0.615), (0.64, 0.575, 0.55), (0.635, 0.585, 0.38), (0.645, 0.58, 0.27)],
           [0.05, 0.05, 0.045, 0.042, 0.036], 12, 6)                                                # a teal sleeve over the edge
    k.lathe("wool_teal", [(0.034, 0), (0.038, 0.01), (0.036, 0.035)], 0.645, 0.58, 0.235, 16)


def coffee_table(k, w, d, h):
    """Round, with a small cloth, their own moka pot and two cups: one empty, one half full."""
    cy = d / 2
    k.lathe("oak", [(0.20, 0), (0.19, 0.03), (0.05, 0.07), (0.035, 0.14), (0.05, 0.30), (0.035, 0.44), (0.05, 0.60), (0.12, h - 0.05)],
            0, cy, 0, 24)
    k.lathe("oak", [(0, h - 0.05), (w / 2 - 0.03, h - 0.05), (w / 2, h - 0.03), (w / 2 - 0.005, h - 0.006), (0, h - 0.004)], 0, cy, 0, 56)
    u, v = np.meshgrid(np.linspace(-0.40, 0.40, 90), np.linspace(-0.40, 0.40, 90), indexing="ij")
    r, turn, rim = np.hypot(u, v), np.arctan2(v, u) + 0.4, w / 2 + 0.006
    over = np.maximum(r - rim, 0)
    flat = np.minimum(r, rim) + 0.05 * over
    k.sheet("linen", np.stack([flat * np.cos(turn), cy + flat * np.sin(turn), h + 0.0004 - over], -1))
    for i in range(4):                                                                             # a red stitch round the cloth
        c, s = cos(i * pi / 2 + 0.4), sin(i * pi / 2 + 0.4)
        for u in np.linspace(-0.27, 0.27, 28):
            x, y = 0.345 * c - u * s, cy + 0.345 * s + u * c
            k.box("sealing_wax", (x - 0.004, y - 0.0015, h + 0.0002), (x + 0.004, y + 0.0015, h + 0.0012), 0.0)
    q.cup(k, 0.13, 0.33, h, "china", 0.6)                                                            # his own, empty
    k.lathe("coffee", [(0, 0.014), (0.017, 0.0145), (0, 0.0148)], 0.13, 0.33, h, 14)
    q.cup(k, -0.20, 0.43, h, "china", 2.6, "coffee", 0.52)
    k.box("silver", (-0.275, 0.40, h + 0.013), (-0.267, 0.50, h + 0.016), 0.001)
    # moka pot
    x, y = -0.06, 0.22
    k.lathe("silver", [(0, 0), (0.052, 0), (0.050, 0.01), (0.040, 0.075), (0.034, 0.088), (0.042, 0.10), (0.054, 0.185), (0.050, 0.19),
                       (0.02, 0.205), (0.01, 0.208), (0, 0.208)], x, y, h, 8)
    k.lathe("piano", [(0.006, 0), (0.012, 0.012), (0, 0.022)], x, y, h + 0.206, 10)
    k.tube("piano", [(x + 0.045, y - 0.01, h + 0.18), (x + 0.095, y - 0.02, h + 0.175), (x + 0.10, y - 0.022, h + 0.12)], [0.008, 0.009, 0.007], 8, 5)
    k.lathe("china", [(0, 0), (0.03, 0), (0.038, 0.02), (0.034, 0.045), (0.036, 0.05)], 0.28, 0.50, h, 18)
    for _ in range(9):
        with k.at(0.28 + k.rng.uniform(-0.016, 0.016), 0.50 + k.rng.uniform(-0.016, 0.016), h + 0.044, k.rng.uniform(0, 3), 0.3):
            k.box("sheet_white", (-0.007, -0.007, 0), (0.007, 0.007, 0.012), 0.001)
    # a jam jar with a sprig of fir and one red ball
    k.lathe("glass", [(0, 0), (0.032, 0), (0.034, 0.07), (0.028, 0.085), (0.03, 0.09)], 0.20, 0.13, h, 18)
    for i in range(7):
        a = i * 0.9 + 0.3
        tip = np.array((0.20 + 0.10 * cos(a), 0.13 + 0.06 * sin(a), h + 0.20 + 0.04 * (i % 3)))
        foot = np.array((0.20, 0.13, h + 0.04))
        k.tube("board", [foot, tip], 0.0022, 5)
        for t in np.linspace(0.35, 1, 22):
            c = foot + (tip - foot) * t
            for s in (-1, 1):
                k.tube("fir", [c, c + (0.027 * s * sin(a) + 0.008 * cos(a), -0.027 * s * cos(a) + 0.008 * sin(a), 0.014)], [0.0018, 0.0010], 4)
    k.ball("enamel_red", (0.245, 0.165, h + 0.115), 0.017, n=12)


def travel_radio(k, w, d, h):
    """Leather and cloth, a lit scale, an aerial; a phone is charging beside it. It is of 2026."""
    k.cushion("leather_tan", (-w / 2, 0, 0.008), (w / 2, d, h - 0.03), 9, n=14)
    for s in (-1, 1):
        k.box("rubber", (s * (w / 2 - 0.05) - 0.02, 0.03, 0), (s * (w / 2 - 0.05) + 0.02, d - 0.03, 0.01), 0.003)
    k.box("wool_cream", (-w / 2 + 0.03, d - 0.012, 0.035), (0.06, d + 0.003, h - 0.06), 0.006)
    for z in np.linspace(0.05, h - 0.075, 11):
        k.box("wool_grey", (-w / 2 + 0.035, d + 0.002, z), (0.055, d + 0.0045, z + 0.004), 0.001)
    k.box("dial_glow", (0.08, d - 0.004, h - 0.13), (w / 2 - 0.025, d + 0.003, h - 0.065), 0.002)
    for i in range(12):
        x = 0.088 + i * (w / 2 - 0.121) / 11
        k.box("ink", (x - 0.0006, d + 0.003, h - 0.12), (x + 0.0006, d + 0.0035, h - (0.085 if i % 3 == 0 else 0.10)), 0.0)
    k.box("sealing_wax", (0.125, d + 0.003, h - 0.127), (0.1275, d + 0.004, h - 0.068), 0.0)
    for x, r in ((0.105, 0.017), (0.158, 0.024)):
        with k.at(x, d - 0.004, 0.085, lean=-pi / 2):
            k.lathe("chrome", [(r, 0), (r * 0.94, 0.018), (0, 0.019)], n=24)
    k.ball("led", (0.105, d + 0.004, 0.13), 0.004, n=6)
    k.tube("leather", [(-0.13, d / 2, h - 0.035), (-0.10, d / 2, h - 0.004), (0.10, d / 2, h - 0.004), (0.13, d / 2, h - 0.035)], 0.009, 8, 5)
    k.tube("chrome", [(-w / 2 + 0.03, 0.03, h - 0.04), (-w / 2 - 0.13, 0.02, h + 0.38)], 0.003, 6)
    k.box("piano", (-w / 2 - 0.16, 0.06, 0), (-w / 2 - 0.085, 0.21, 0.009), 0.004)
    k.tube("sheet_white", [(-w / 2 - 0.12, 0.06, 0.005), (-w / 2 - 0.08, 0.0, 0.006), (-w / 2 + 0.02, -0.02, 0.05)], 0.002, 5, 6)


def _drawing(k, w, h, name):
    k.rim("oak", rect(-w / 2, 0, w / 2, h), [(0, 0), (0, 0.022), (0.022, 0.022), (0.026, 0.008)])
    k.box("paper", (-w / 2 + 0.02, 0, 0.02), (w / 2 - 0.02, 0.006, h - 0.02), 0.0)
    k.card(f"picture:{name}", w / 2 - 0.055, 0.055, -w / 2 + 0.055, h - 0.055, 0.0075)


def drawing_mountains(k, w, d, h):
    _drawing(k, w, h, "drawing_1")


def drawing_cable_car(k, w, d, h):
    _drawing(k, w, h, "drawing_2")


def dog_blanket(k, w, d, h):
    """Olivia's place: a folded blanket, a hollow in it, brown hairs, and her bowl."""
    for z, mat, a in ((0.0, "wool_red", 0.0), (0.016, "wool_cream", 0.012)):
        u, v = np.meshgrid(np.linspace(-1, 1, 46), np.linspace(-1, 1, 36), indexing="ij")
        hollow = np.exp(-((u / 0.45) ** 2 + (v / 0.5) ** 2))
        edge = np.maximum(np.abs(u), np.abs(v))
        k.sheet(mat, np.stack([u * (w / 2 - a * 2), d / 2 + v * (d / 2 - a * 2),
                               (z + 0.022 + 0.006 * np.sin(u * 9 + v * 4) - 0.012 * hollow) * np.clip((1 - edge) / 0.05, 0, 1) + 0.004], -1))
    for _ in range(60):
        x, y, a = k.rng.normal(0, 0.11), d / 2 + k.rng.normal(0, 0.08), k.rng.uniform(0, 6)
        k.tube("mask_brown", [(x, y, 0.034), (x + 0.012 * cos(a), y + 0.012 * sin(a), 0.037), (x + 0.022 * cos(a + 0.6),
                                                                                                y + 0.022 * sin(a + 0.6), 0.035)], 0.0008, 3)
    olivia_bowl(k, 0.52, d * 0.45, 0.030)


def olivia_bowl(k, x, y, water, size=1.0):
    """Her enamel bowl with her name, the water so high."""
    with k.at(x, y, 0, 0, 0, 0, size):
        k.lathe("enamel_red", [(0, 0.004), (0.075, 0.0), (0.085, 0.004), (0.07, 0.045), (0.066, 0.045), (0.055, 0.012), (0, 0.010)], 0, 0, 0, 32)
        k.lathe("glass", [(0, water), (0.0635 if water < 0.035 else 0.0655, water), (0, water + 0.0002)], 0, 0, 0, 24)
        for a, r in ((0.4, 0.007), (2.3, 0.005), (4.4, 0.006)):                                   # chipped at the rim
            k.ball("black_iron", (0.069 * cos(a), 0.069 * sin(a), 0.0448), (r, r, 0.0016), n=6)
        with k.at(0, 0.0845, 0.011, lean=0.33):
            text(k, "white_letter", "OLIVIA", 0.022, 0, 0, 0, "sans", 0.0006)


# ------------------------------------------------------------------------------------------------------- room 14

def wardrobe(k, w, d, h):
    k.box("walnut", (-w / 2 + 0.03, 0, 0.08), (w / 2 - 0.03, d - 0.04, h - 0.12), 0.008)
    k.box("walnut", (-w / 2, 0, 0), (w / 2, d - 0.01, 0.11), 0.015)
    k.box("walnut", (-w / 2, 0, h - 0.14), (w / 2, d, h - 0.05), 0.02)
    k.slab("walnut", [(-w / 2 + 0.06, h - 0.05), (w / 2 - 0.06, h - 0.05), (0.3, h + 0.02), (0, h + 0.07), (-0.3, h + 0.02)], d - 0.09,
           d - 0.05)
    front = d - 0.04
    for x0, x1 in ((-w / 2 + 0.06, -0.012), (0.012, w / 2 - 0.06)):
        k.box("walnut", (x0, front - 0.01, 0.34), (x1, front + 0.012, h - 0.16), 0.006)
        p.panel(k, "walnut", x0 + 0.06, 0.40, x1 - 0.06, h - 0.22, front + 0.012, 0.012, 0.05)
        k.box("mirror", (x0 + 0.12, front + 0.012, 0.46), (x1 - 0.12, front + 0.022, h - 0.28), 0.0)
        p.drawer(k, "walnut", x0, 0.13, x1, 0.32, front)
        k.box("brass", ((x1 - 0.035) if x0 < 0 else x0 + 0.02, front + 0.012, 1.0),
              ((x1 - 0.02) if x0 < 0 else x0 + 0.035, front + 0.02, 1.12), 0.003)
        p.knob(k, "brass", (x1 - 0.0275) if x0 < 0 else x0 + 0.0275, 1.08, front + 0.018, 0.012)
    k.lathe("wool_grey", [(0, 0), (0.19, 0), (0.19, 0.16), (0.195, 0.16), (0.195, 0.2), (0, 0.205)], 0.35, 0.28, h - 0.05, 28)


def canopy_bed(k, w, d, h):
    """Made, with a crown on the wall and curtains at its head; gloves and an evening bag wait on it."""
    k.box("cream", (-w / 2, 0, 0.12), (w / 2, 0.06, 1.15), 0.015)
    k.slab("cream", arch(-w / 2, 1.1, w / 2, 1.42, 0.30, 24), 0, 0.06)
    k.rim("gilt", arch(-w / 2 + 0.07, 0.72, w / 2 - 0.07, 1.36, 0.27, 24), [(0, 0.06), (0, 0.075), (0.02, 0.08), (0.03, 0.06)])
    k.slab("velvet_rose", arch(-w / 2 + 0.10, 0.75, w / 2 - 0.10, 1.33, 0.25, 24), 0.055, 0.068)
    for x in np.linspace(-0.6, 0.6, 7):
        for z in (0.85, 1.02, 1.19):
            if z < 1.1 or abs(x) < 0.5:
                k.ball("gilt", (x + 0.1 * (z == 1.02), 0.07, z), 0.010, n=6)
    k.box("cream", (-w / 2, d - 0.05, 0.12), (w / 2, d, 0.58), 0.015)
    for x in (-w / 2 + 0.04, w / 2 - 0.04):
        for y in (0.04, d - 0.04):
            p.leg(k, "cream", x, y, 0.16, 0.035)
    k.cushion("sheet_white", (-w / 2 + 0.03, 0.05, 0.25), (w / 2 - 0.03, d - 0.05, h - 0.03), 10)
    u, v = np.meshgrid(np.linspace(-w / 2 - 0.45, w / 2 + 0.45, 110), np.linspace(0.62, d + 0.16, 90), indexing="ij")
    side, end = np.maximum(np.abs(u) - w / 2 + 0.02, 0), np.maximum(v - d - 0.008, 0)
    hang = np.minimum(side * 5, 1) * 0.016 * np.sin(v * 19 + np.sign(u))
    k.sheet("silk_white", np.stack([np.clip(u, -w / 2 + 0.02, w / 2 - 0.02) + np.sign(u) * (np.minimum(side, 0.02) + hang),
                                    np.minimum(v, d + 0.012) + 0.008 * np.sin(u * 23) * np.minimum(end * 8, 1),
                                    h - 0.004 + 0.003 * np.sin(u * 11) * np.sin(v * 9) - np.maximum(side, end)], -1))
    for s in (-1, 1):
        _pillow(k, "sheet_white", s * 0.40, 0.33, h - 0.05, 0.68, 0.42, 0.18, 0.01, 0.04 * s)
    k.lathe("gilt", [(0.40, 0), (0.42, 0.03), (0.40, 0.09), (0.37, 0.10), (0.37, 0.0)], 0, 0.02, 2.42, 40)                    # crown
    for s in (-1, 1):
        a, t = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 34), indexing="ij")
        waist = 0.42 + (w / 2 + 0.10 - 0.42) * np.clip(t * 1.9, 0, 1) ** 0.8
        wide = 0.42 * (1 - 0.72 * np.exp(-((t - 0.60) / 0.16) ** 2))
        x = s * (waist - wide * (1 - a) * (0.35 + 0.65 * np.clip(t * 2, 0, 1)))
        y = 0.08 + 0.30 * np.sin(np.clip(1 - a, 0, 1) * 1.4) * (1 - 0.65 * np.exp(-((t - 0.60) / 0.2) ** 2)) + 0.022 * np.sin(a * 42 + t * 3)
        k.sheet("velvet_rose", np.stack([x, y, 2.45 - 2.43 * t], -1))
        k.tube("gilt", [(s * (w / 2 + 0.12), 0.03, 1.08), (s * (w / 2 + 0.0), 0.20, 1.0), (s * (w / 2 - 0.08), 0.14, 1.04)], 0.014, 8, 6)
    # gloves, crossed; the bag; a feather
    for turn, dx in ((0.5, 0.0), (0.95, 0.05)):
        with k.at(0.08 + dx, 1.18, h + 0.012 + 0.012 * (turn > 0.6), turn):
            k.sheet("silk_white", [[(x * wide, y, 0.010 * cos(x * 1.5)) for x in np.linspace(-1, 1, 7)] for y, wide in
                                   ((-0.26, 0.052), (-0.12, 0.044), (0.02, 0.036), (0.07, 0.046), (0.11, 0.046))])
            for i in range(4):
                k.tube("silk_white", [(-0.033 + i * 0.022, 0.10, 0.004), (-0.036 + i * 0.024, 0.165 + 0.012 * (i in (1, 2)), 0.002)],
                       [0.011, 0.007], 8)
            k.tube("silk_white", [(0.04, 0.05, 0.004), (0.07, 0.09, 0.002)], [0.011, 0.007], 8)
    with k.at(-0.30, 1.35, h, 0.25):
        k.cushion("silk_ball", (-0.11, -0.055, 0), (0.11, 0.055, 0.12), 3, n=12)
        k.box("gilt", (-0.10, -0.012, 0.105), (0.10, 0.012, 0.122), 0.005)
        k.ball("gilt", (0, 0.012, 0.128), 0.010, n=8)
        k.tube("gilt", [(-0.095, 0, 0.11), (-0.12, 0.10, 0.02), (0.0, 0.16, 0.006), (0.12, 0.10, 0.02), (0.095, 0, 0.11)], 0.003, 5, 8)


def dressing_table(k, w, d, h):
    """Kidney-shaped, with a skirt of cloth; powder, comb, scent, a dried corsage and the dance card."""
    a = np.linspace(0, pi, 40)
    line = np.stack([w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.6, d * 0.22 + (d * 0.76) * np.abs(np.sin(a)) ** 0.45], 1)
    line[:, 1] -= 0.07 * np.exp(-(line[:, 0] / 0.22) ** 2)
    edge = np.vstack([[(w / 2, 0)], line, [(-w / 2, 0)]])
    k.plate("cream", edge, h - 0.03, h - 0.004)
    k.plate("glass", edge * (0.985, 0.985), h - 0.004, h)
    s = np.linspace(0, 1, 170)
    path = np.stack([np.interp(s, np.linspace(0, 1, len(edge)), edge[:, i]) for i in (0, 1)], 1)
    fold = 0.012 * np.sin(s * 2 * pi * 26)
    k.sheet("silk_rose", np.stack([np.stack([path[:, 0] * (0.97 + 0.03 * t) + fold * t * np.sign(path[:, 0]), (path[:, 1] - 0.01) * (0.97 + 0.03 * t)
                                             + fold * t, 0 * s + (h - 0.03) * (1 - t) + 0.012], -1) for t in np.linspace(0, 1, 6)], 1))
    k.lathe("china", [(0, 0), (0.05, 0), (0.06, 0.02), (0.058, 0.05), (0.03, 0.06), (0, 0.062)], 0.18, 0.18, h, 24)
    k.ball("wool_cream", (0.27, 0.27, h + 0.018), (0.035, 0.035, 0.018), 0.1, 6, 12)
    for x, y, tall, mat in ((-0.27, 0.13, 0.12, "glass_amber"), (-0.36, 0.17, 0.09, "glass"), (-0.19, 0.11, 0.15, "glass")):
        k.lathe(mat, [(0, 0), (0.028, 0), (0.032, tall * 0.35), (0.010, tall * 0.62), (0.010, tall * 0.7)], x, y, h, 14)
        k.ball("gilt" if mat == "glass_amber" else "glass", (x, y, h + tall * 0.82), (0.013, 0.013, tall * 0.14), n=8)
    with k.at(0.12, 0.44, h, 0.4):
        k.box("ivory", (-0.075, -0.012, 0), (0.075, 0.0, 0.006), 0.002)
        for x in np.linspace(-0.072, 0.072, 26):
            k.box("ivory", (x - 0.0013, 0.0, 0.0015), (x + 0.0013, 0.024, 0.0045), 0.0)
    with k.at(0.42, 0.47, h, -0.5):                                                                                           # brush
        k.ball("silver", (0, 0, 0.012), (0.034, 0.055, 0.011), n=12)
        k.tube("silver", [(0, 0.05, 0.010), (0, 0.15, 0.008)], [0.010, 0.007], 8)
    for i in range(9):                                                                                                        # corsage
        t = i * 0.75
        k.ball("leaf_dead" if i % 3 else "velvet_rose", (-0.30 + 0.028 * cos(t), 0.47 + 0.028 * sin(t), h + 0.018), (0.019, 0.019, 0.013), 0.6, 4, 7)
    k.sheet("silk_white", [[(-0.31 + 0.02 * s_, 0.50, h + 0.012), (-0.33 + 0.05 * s_, 0.555, h + 0.006), (-0.34 + 0.07 * s_, 0.575, h - 0.05)]
                           for s_ in (-0.5, 0.5)])
    with k.at(-0.05, 0.36, h + 0.0015, 0.12):                                                                                 # dance card
        k.box("paper", (-0.055, -0.08, 0), (0.055, 0.08, 0.004), 0.001)
        q.flat_card(k, "picture:letter", 0, 0, 0.0046, 0.10, 0.15)
        k.tube("silk_rose", [(0.055, -0.07, 0.003), (0.10, -0.03, 0.003), (0.09, 0.05, 0.004), (0.12, 0.09, 0.003)], 0.0022, 5, 6)
    q.rime(k, -w / 2 + 0.05, 0.0, w / 2 - 0.05, 0.16, 0.012, 8, h)


def ball_gown(k, w, d, h):
    """On a stand with a blank wooden head, white with frost from the hem up."""
    cy = d / 2
    a, z = np.meshgrid(np.linspace(0, 2 * pi, 181), np.linspace(0.02, 1.06, 40), indexing="ij")
    t = 1 - (z - 0.02) / 1.04
    r = 0.125 + 0.20 * t ** 0.75 + 0.018 * t
    fold = 1 + (0.10 * np.sin(a * 9 + 1.5 * np.sin(z * 3)) + 0.05 * np.sin(a * 23)) * np.clip(t * 1.4, 0, 1)
    k.sheet("silk_ball", np.stack([r * fold * np.cos(a), cy + r * fold * np.sin(a), z], -1))
    for low, wide in ((0.42, 0.018), (0.72, 0.012)):                                                                          # flounces
        zz = low + 0.05 * np.sin(a[:, :6] * 6)
        rr = np.interp(low, (0.02, 1.06), (0.352, 0.128))
        v = np.linspace(0, 1, 6)[None]
        k.sheet("silk_white", np.stack([(rr * fold[:, :6] + wide * (1 - v)) * np.cos(a[:, :6]), cy + (rr * fold[:, :6] + wide * (1 - v))
                                        * np.sin(a[:, :6]), zz + 0.09 * v], -1))
    b, u = np.meshgrid(np.linspace(0, 2 * pi, 49), np.linspace(0, 1, 14), indexing="ij")
    wx = np.interp(u, (0, 0.5, 0.85, 1), (0.125, 0.150, 0.160, 0.150))
    wy = np.interp(u, (0, 0.5, 0.75, 1), (0.095, 0.110, 0.130, 0.105)) * np.where(np.sin(b) > 0, 1.05, 0.9)
    k.sheet("silk_ball", np.stack([wx * np.cos(b), cy + wy * np.sin(b), 1.05 + 0.30 * u + 0.025 * u * np.abs(np.cos(b))], -1))
    k.tube("silk_white", [(0.130 * cos(x), cy + 0.10 * sin(x), 1.06) for x in np.linspace(0, 2 * pi, 33)], 0.014, 8)
    for s in (-1, 1):
        k.tube("silk_white", [(s * 0.115, cy + 0.10, 1.35), (s * 0.13, cy + 0.02, 1.43), (s * 0.115, cy - 0.08, 1.35)], 0.010, 7, 5)
        k.sheet("silk_white", [[(s * (0.02 + 0.05 * j), cy - 0.12 - 0.02 * i, 1.06 - 0.17 * i) for j in (0, 1)] for i in range(5)])      # sash ends
    k.lathe("linen", [(0.145, 1.30), (0.15, 1.36), (0.10, 1.42), (0.048, 1.46), (0.045, 1.50)], 0, cy, 0, 26)                 # the stand
    k.ball("ivory", (0, cy + 0.012, 1.615), (0.078, 0.092, 0.115), n=20)
    k.ball("ivory", (0, cy + 0.10, 1.605), (0.012, 0.016, 0.022), n=8)
    for x in np.linspace(-1.25, 1.25, 15):
        k.lathe("gilt", [(0.004, 0), (0.0025, 0.03 + 0.03 * cos(x)), (0, 0.036 + 0.036 * cos(x))], 0.080 * sin(x), cy + 0.055 * cos(x), 1.675, 6)
        k.ball("glass", (0.080 * sin(x), cy + 0.055 * cos(x), 1.712 + 0.034 * cos(x)), 0.006, n=6)
    k.lathe("oak", [(0.28, 0.0), (0.26, 0.02), (0.05, 0.05)], 0, cy, 0, 20)
    for _ in range(70):
        t = k.rng.uniform(0, 2 * pi)
        k.ball("crust", (0.335 * cos(t), cy + 0.335 * sin(t), abs(k.rng.normal(0, 0.03))), k.rng.uniform(0.010, 0.034), 0.8, 3.4, 7)


def folding_screen(k, w, d, h):
    """Four painted leaves in a zigzag."""
    n = 4
    xs, ys = np.linspace(w / 2, -w / 2, n + 1), np.array([0.05, d - 0.06] * n)[:n + 1]
    for i in range(n):
        (x0, y0), (x1, y1) = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        long, turn = np.hypot(x1 - x0, y1 - y0), np.arctan2(y0 - y1, x0 - x1)
        with k.at((x0 + x1) / 2, (y0 + y1) / 2, 0.06, turn):
            half = long / 2 - 0.006
            k.rim("piano", rect(-half, 0, half, h - 0.08), [(0, -0.014), (0, 0.014), (0.035, 0.014), (0.038, 0.004)])
            k.rim("piano", rect(-half, 0, half, h - 0.08), [(0.038, -0.004), (0.035, -0.014), (0, -0.014)])
            k.box("canvas", (-half + 0.03, -0.004, 0.03), (half - 0.03, 0.002, h - 0.11), 0.0)
            q.upright_card(k, "picture:screen", half - 0.036, 0.036, -half + 0.036, h - 0.116, 0.0045, (i / n, (i + 1) / n))
            for x in (-half + 0.02, half - 0.02):
                k.box("piano", (x - 0.014, -0.014, -0.06), (x + 0.014, 0.014, 0.0), 0.004)


def frost_mirror(k, w, d, h):
    edge = arch(-w / 2, 0, w / 2, h, w * 0.42, 26)
    k.rim("gilt", edge, [(0, 0), (0, 0.05), (0.02, 0.075), (0.045, 0.055), (0.06, 0.065), (0.075, 0.03)])
    n, half = 26, w / 2 - 0.07
    head = lambda x: h - w * 0.42 + (w * 0.42 - 0.07) * np.sqrt(np.maximum(0.0, 1 - (x / half) ** 2))
    xs = np.linspace(half, -half, n)
    k.add("frost_mirror", np.array([[(x, 0.03, 0.07), (x, 0.03, head(x))] for x in xs]).reshape(-1, 3),
          [np.array([[2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i] for i in range(n - 1)])],
          np.array([[((half - x) / (2 * half), 0, 0), ((half - x) / (2 * half), (head(x) - 0.07) / (h - 0.14), 0)] for x in xs]).reshape(1, -1, 3))
    for x, z, s in ((0, h + 0.02, 0.10), (-0.10, h - 0.0, 0.07), (0.10, h - 0.0, 0.07)):
        k.ball("gilt", (x, 0.045, z), (s, 0.025, s * 0.8), 0.5, 5, 10)
    for x in np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 22):
        k.lathe("glass", [(0, -k.rng.uniform(0.02, 0.09)), (0.006, 0), (0, 0.004)], x, 0.06, 0.02, 6)
