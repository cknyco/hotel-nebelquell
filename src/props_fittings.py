"""Lamps, signs and technical things on walls and ceilings."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import rect


def chandelier(k, w, d, h):
    r = w / 2
    with k.at(0, d / 2):
        k.tube("brass", [(0, 0, h - 0.05), (0, 0, h + 0.2)], 0.012, 8)
        for z in np.arange(h, h + 0.2, 0.045):
            k.tube("black_iron", [(0.018, 0, z), (0, 0, z + 0.03), (-0.018, 0, z), (0, 0, z - 0.012), (0.018, 0, z)], 0.005, 5)
        k.lathe("brass", [(0, 0.05), (0.05, 0.08), (0.07, 0.14), (0.03, 0.2), (0.045, 0.32), (0.022, 0.42), (0.03, 0.6),
                          (0.06, 0.66), (0.02, 0.75), (0.02, h)], n=20)
        for ring, z in ((r * 0.96, 0.30), (r * 0.5, 0.62)):
            k.tube("brass", [(ring * cos(a), ring * sin(a), z) for a in np.linspace(0, 2 * pi, 41)], 0.012, 8)
        for i in range(10):
            a = i * pi / 5
            c, s = cos(a), sin(a)
            k.tube("brass", [(0.03 * c, 0.03 * s, 0.30), (0.35 * r * c, 0.35 * r * s, 0.16), (0.8 * r * c, 0.8 * r * s, 0.2),
                             (r * c, r * s, 0.33)], 0.010, 8, 5)
            k.lathe("brass", [(0.008, 0), (0.035, 0.01), (0.036, 0.018), (0.014, 0.022)], r * c, r * s, 0.33, 14)
            k.lathe("wax", [(0.012, 0), (0.012, 0.08), (0, 0.08)], r * c, r * s, 0.35, 10)
            k.lathe("bulb" if i not in (2, 7) else "lamp_dead", [(0, 0), (0.012, 0.015), (0.011, 0.03), (0, 0.065)], r * c, r * s,
                    0.43, 10)
            for t in np.linspace(0.15, 0.95, 6):                                              # strings of glass drops
                x, y = (0.5 + 0.46 * t) * r * c, (0.5 + 0.46 * t) * r * s
                k.ball("glass", (x, y, 0.62 - 0.32 * t - 0.13 * sin(pi * t)), 0.014, n=6)
            k.lathe("glass", [(0, -0.09), (0.014, -0.055), (0.004, 0)], r * c * 0.96, r * s * 0.96, 0.28, 6)


def wall_lamp(k, w, d, h):
    k.box("brass", (-0.045, 0, h * 0.25), (0.045, 0.018, h * 0.75), 0.012)
    k.tube("brass", [(0, 0.01, h * 0.45), (0, d * 0.5, h * 0.28), (0, d * 0.62, h * 0.42)], 0.009, 8, 6)
    k.lathe("brass", [(0.01, 0), (0.05, 0.02), (0.052, 0.03)], 0, d * 0.62, h * 0.42, 18)
    k.lathe("globe", [(0.045, h * 0.48), (0.085, h * 0.62), (0.085, h * 0.76), (0.05, h * 0.93), (0.035, h * 0.94)], 0, d * 0.62, 0,
            24)


def enamel_lamp(k, w, d, h):
    with k.at(0, d / 2):
        k.tube("rubber", [(0, 0, h - 0.05), (0, 0, h + 0.9)], 0.007, 6)
        k.lathe("paint_green", [(w / 2, 0.02), (w / 2 - 0.01, 0.045), (w * 0.33, h * 0.42), (0.06, h * 0.62), (0.05, h - 0.06),
                                (0.015, h)], n=36)
        k.lathe("enamel", [(w / 2 - 0.004, 0.02), (w * 0.32, h * 0.40), (0.055, h * 0.60)][::-1], n=36)
        k.lathe("bulb", [(0, 0.03), (0.035, 0.065), (0.038, 0.10), (0.018, 0.19), (0.018, 0.24)], n=16)


def exit_sign(k, w, d, h):
    k.box("paint_cream", (-w / 2, 0, 0), (w / 2, d, h), 0.012)
    k.box("exit_glow", (-w / 2 + 0.02, d - 0.002, 0.02), (w / 2 - 0.02, d + 0.002, h - 0.02), 0.001)
    text(k, "ink", "AUSGANG", h * 0.33, 0, d + 0.003, h * 0.34, "sans", 0.0008)
    for z in (0.045, h - 0.05):
        k.box("ink", (-w / 2 + 0.05, d, z), (w / 2 - 0.05, d + 0.003, z + 0.006), 0.0)


def emergency_box(k, w, d, h):
    k.box("paint_red", (-w / 2, 0, 0), (w / 2, 0.012, h), 0.004)
    for x0, z0, x1, z1 in ((-w / 2, 0, w / 2, 0.012), (-w / 2, h - 0.012, w / 2, h), (-w / 2, 0, -w / 2 + 0.012, h),
                           (w / 2 - 0.012, 0, w / 2, h)):
        k.box("paint_red", (x0, 0, z0), (x1, d - 0.02, z1), 0.003)
    with k.at(w / 2, d - 0.02, 0, yaw=-1.9):                                                  # the lid stands open
        k.box("paint_red", (-w, -0.01, 0), (0, 0.006, h), 0.004)
    k.box("velvet_red", (-w / 2 + 0.02, 0.012, 0.02), (w / 2 - 0.02, 0.05, h * 0.16), 0.01)
    text(k, "white_letter", "NOTFALL", 0.05, 0, 0.013, h * 0.80, "sans", 0.001)
    text(k, "white_letter", "BERGWACHT", 0.03, 0, 0.013, h * 0.70, "sans", 0.001)


def hanging_pans(k, w, d, h):
    top = h - 0.05
    for y in (0.06, d - 0.06):
        k.tube("black_iron", [(-w / 2, y, top), (w / 2, y, top)], 0.012, 8)
        for x in (-w / 2 + 0.05, w / 2 - 0.05):
            k.tube("black_iron", [(x, y, top), (x * 0.92, d / 2, top + 0.32)], 0.006, 6)
    for x in (-w / 2, 0, w / 2):
        k.tube("black_iron", [(x, 0.06, top), (x, d - 0.06, top)], 0.010, 8)
    for i, x in enumerate(np.linspace(-w / 2 + 0.15, w / 2 - 0.15, 8)):
        y, r = (0.06 if i % 2 else d - 0.06), 0.085 + 0.035 * ((i * 5) % 4) / 3
        with k.at(x, y, top - 0.02, k.rng.uniform(-0.4, 0.4), roll=k.rng.uniform(-0.05, 0.05)):
            k.tube("black_iron", [(0, 0, 0.03), (0.012, 0, 0.045), (0.012, 0, 0.0), (0, 0, -0.02)], 0.003, 5)
            k.tube("steel", [(0, 0, -0.01), (0, 0, -0.2)], 0.007, 6)
            with k.at(0, 0.03, -0.2 - r, lean=pi / 2):
                deep = 0.05 + 0.06 * (i % 3 == 0)
                k.lathe("copper" if i % 3 else "iron", [(0, 0), (r * 0.94, 0), (r, 0.012), (r, deep), (r - 0.004, deep),
                                                        (r - 0.006, 0.014), (0, 0.006)], n=28)


def hook_rail(k, w, d, h):
    k.box("oak", (-w / 2, 0, h * 0.4), (w / 2, 0.022, h * 0.75), 0.006)
    for x in np.linspace(-w / 2 + 0.07, w / 2 - 0.07, round((w - 0.14) / 0.152) + 1):
        k.tube("steel", [(x, 0.02, h * 0.6), (x, 0.055, h * 0.52), (x, 0.06, h * 0.66)], 0.005, 6, 4)
    for x, long in ((-0.38, 0.32), (-0.23, 0.25), (0.23, 0.30)) if k.room == "kitchen" else ():   # ladle, whisk, skimmer
        k.tube("steel", [(x, 0.055, h * 0.55), (x, 0.05, h * 0.55 - long)], 0.005, 6)
        k.ball("steel", (x, 0.06, h * 0.55 - long - 0.03), (0.035, 0.02, 0.04), n=10)


def pump_panel(k, w, d, h):
    k.box("paint_grey", (-w / 2, 0, 0), (w / 2, d - 0.03, h), 0.012)
    p.panel(k, "paint_grey", -w / 2 + 0.02, 0.02, w / 2 - 0.02, h - 0.02, d - 0.03, 0.006, 0.02)
    for x in (-0.2, 0.2):
        p.dial(k, "gauge_face", x, h * 0.76, d - 0.03, 0.10, "black_iron", ((-1.9, 0.8, 0.01),))
    k.box("slate", (-0.28, d - 0.03, h * 0.30), (0.10, d - 0.015, h * 0.55), 0.004)
    for x in (-0.2, -0.09, 0.02):
        for z in (h * 0.34, h * 0.51):
            k.box("brass", (x - 0.018, d - 0.015, z - 0.012), (x + 0.018, d + 0.005, z + 0.012), 0.003)
        if x < 0:
            k.tube("china", [(x, d + 0.0, h * 0.35), (x, d + 0.0, h * 0.50)], 0.015, 12)
    k.box("coal", (0.0, d - 0.015, h * 0.36), (0.05, d - 0.012, h * 0.5), 0.0)                # burnt-out holder
    k.tube("black_iron", [(0.24, d - 0.03, h * 0.40), (0.24, d + 0.06, h * 0.52)], 0.012, 8)
    k.ball("enamel_red", (0.24, d + 0.07, h * 0.535), 0.026, n=10)
    k.lathe("lamp_dead", [(0, 0), (0.02, 0.0), (0.016, 0.02), (0, 0.025)], 0.0, d - 0.03, h * 0.62, 12)
    k.box("paint_yellow", (-0.25, d - 0.024, 0.08), (0.25, d - 0.021, 0.18), 0.001)
    text(k, "ink", "UMWÄLZPUMPE", 0.035, 0, d - 0.0205, 0.112, "sans", 0.0008)
    for x in (-0.25, 0.0, 0.25):
        k.tube("steel", [(x, 0.05, h), (x, 0.05, h + 1.4)], 0.018, 8)


def pipe_run(k, w, d, h):
    pipes = (("paint_cream", 0.10, 0.085, h * 0.18), ("copper", 0.06, 0.035, h * 0.45), ("paint_red", 0.09, 0.055, h * 0.68),
             ("copper", 0.05, 0.022, h * 0.88))
    for mat, y, r, z in pipes:
        k.tube(mat, [(-w / 2, y, z), (w / 2, y, z)], r, 16)
        for x in np.arange(-w / 2 + 0.5, w / 2, 1.9) + 10 * r:
            if x < w / 2:
                p.flange(k, mat, (x, y, z), 0, r)
    for x in np.arange(-w / 2 + 0.3, w / 2, 1.6):
        k.box("rust", (x - 0.015, 0, 0.0), (x + 0.015, 0.02, h), 0.003)
        k.box("rust", (x - 0.015, 0, h * 0.02), (x + 0.015, 0.2, h * 0.02 + 0.015), 0.003)
    for x in (-w * 0.22, w * 0.31):
        p.handwheel(k, "paint_red", x, h * 0.68 + 0.14, 0.17, 0.08)
        k.tube("steel", [(x, 0.09, h * 0.68), (x, 0.09, h * 0.68 + 0.14)], 0.025, 10)
    k.tube("copper", [(-w * 0.35, 0.05, h * 0.88), (-w * 0.35, 0.05, h + 0.6)], 0.022, 10)


def pressure_gauge(k, w, d, h):
    p.dial(k, "gauge_face", 0, h * 0.55, 0.05, w * 0.42, "brass", ((1.5, 0.82, 0.014),))
    k.tube("copper", [(0, 0.05, h * 0.1), (0, 0.05, -0.3), (0.0, 0.02, -0.4)], 0.016, 8, 4)
    k.tube("brass", [(0, 0.05, 0.02), (0, 0.05, 0.10)], 0.03, 8)


def mosaic_frieze(k, w, d, h):
    k.card("picture:mosaic", w / 2, 0, -w / 2, h, 0.02)
    k.rim("bronze", rect(-w / 2, 0, w / 2, h), [(-0.05, 0), (-0.05, 0.04), (0, 0.045), (0.01, 0.02)])


def crust_curtain(k, w, d, h):
    """Organ pipes of mineral hanging down a wall."""
    for _ in range(150):
        x = k.rng.uniform(-w / 2, w / 2)
        long = h * k.rng.uniform(0.25, 1.0) * (0.55 + 0.45 * abs(sin(x * 1.7)))
        p.crust_drip(k, x, k.rng.uniform(-0.05, d * 0.8), h + 0.15, long, k.rng.uniform(0.05, 0.13),
                     k.rng.choice(["crust", "crust", "rock"]))


def cable_wheel(k, w, d, h):
    r = w / 2
    with k.at(0, d / 2):
        k.lathe("paint_green", [(r - 0.10, 0.05), (r, 0.05), (r - 0.05, 0.13), (r, 0.21), (r - 0.10, 0.21), (r - 0.10, 0.05)], n=48)
        for i in range(8):
            a = i * pi / 4 + 0.2
            k.tube("paint_green", [(0.1 * cos(a), 0.1 * sin(a), 0.13), ((r - 0.1) * cos(a), (r - 0.1) * sin(a), 0.13)], 0.045, 8)
        k.lathe("black_iron", [(0.16, 0.0), (0.18, 0.05), (0.18, 0.22), (0.1, 0.26), (0.1, 1.4)], n=20)
        k.tube("black_iron", [(cos(a) * (r - 0.02), sin(a) * (r - 0.02), 0.13) for a in np.linspace(-pi, 0, 24)], 0.03, 8)
        k.box("paint_green", (-r - 0.4, -0.12, 0.62), (r + 0.4, 0.12, 0.86), 0.015)


def station_sign(k, w, d, h):
    k.box("enamel", (-w / 2, 0, 0), (w / 2, 0.035, h), 0.01)
    k.rim("case_teal", rect(-w / 2 + 0.03, 0.03, w / 2 - 0.03, h - 0.03), [(0, 0.035), (0, 0.038), (0.03, 0.038), (0.03, 0.035)])
    text(k, "case_teal", "NEBELQUELL", h * 0.36, 0, 0.0365, h * 0.42, "sans", 0.002)
    text(k, "case_teal", "BERGSTATION  1640 m", h * 0.12, 0, 0.0365, h * 0.17, "sans", 0.002)
    for x in (-w * 0.4, w * 0.4):
        k.tube("black_iron", [(x, 0.02, h), (x, 0.02, h + 1.6)], 0.012, 6)
