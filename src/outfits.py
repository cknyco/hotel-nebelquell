"""What Jhon and Christoph wear."""
import numpy as np

import collars
import sdf
from clothes import TORSO, Man, both, cloth, grown, knit, near, wrinkles
from sdf import blend, carve, stack, value_noise

rgb = lambda *c: np.array(c, float)
SIZES = ((640, 768), (560, 288), (640, 336), (288, 288))


def ring(p, z0, z1, a0, a1, cx):
    """Open cone round the neck: half depth and half width at the bottom (a0) and at the top (a1)."""
    t = np.clip((p[:, 2] - z0) / (z1 - z0), 0, 1)
    ax, ay = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
    q = np.hypot((p[:, 0] - cx) / ax, p[:, 1] / ay)
    return np.maximum((q - 1) * np.minimum(ax, ay), np.maximum(z0 - p[:, 2], p[:, 2] - z1))


def jhon(rig, neck):
    """Mustard knit sweater, charcoal ski vest, slate trousers, brown boots. Collars are separate: collars.py."""
    m = Man(rig)
    s = m.s
    zip_top, hem = collars.VEST_V[0] * s, 0.945 * s

    def knitted(p):
        return blend(m.torso(p, 0.010), m.sleeve(p, 0.010, 0.985, 0.055 * s), 0.035)

    def sweater(p):
        d = knitted(p)
        return neck.cut(np.maximum(d, 0.99 * s - p[:, 2]), p, *collars.SWEATER)

    def whole(p):
        """The vest before armholes and opening are cut."""
        q = both(p)
        z = p[:, 2]
        baffle = np.abs((z / s - 0.945) / 0.073 % 1 - 0.5) * 2                 # 1 at the seams
        puff = 0.010 * np.sqrt(np.clip(1 - baffle ** 3, 0, 1)) * np.clip((1.52 * s - z) / (0.05 * s), 0.1, 1)     # flat at the neck
        d = m.torso(p, 0.016) - puff - 0.0025 * wrinkles(q, (0, 0, 1), 0.03, 1.4, 3)
        d = np.minimum(d, m.legs(p) - 0.010)                                   # hangs over the trousers
        return np.minimum(d, knitted(p) - 0.006)

    def armhole(p):
        """Negative where the sleeve needs room: a hand's breadth round the arm, but not further in than the shoulder."""
        return np.maximum(m.sleeve(p, 0.036), 0.132 * s - np.abs(p[:, 1]))

    def vest(p):
        z = p[:, 2]
        d = neck.cut(carve(whole(p), armhole(p), 0.008), p, 1.60, 1.53, 1.532, wider=0.023)
        open_v = np.where(p[:, 0] > 0, np.abs(p[:, 1]) - collars.half_width(collars.VEST_V, z, s), 1.0)
        thick = np.clip(m.torso(p, 0.010), 0, 0.03)
        d = np.maximum(d, 0.4 * thick - open_v)                                # the edge is bevelled
        d = d + 0.004 * np.exp(-(p[:, 1] / 0.006) ** 2) * (p[:, 0] > 0)         # the zip lies in a groove
        return np.maximum(d, hem - z)

    vest.armhole, vest.shoulder = armhole, m.shoulder
    vest.whole = lambda p: np.minimum(m.torso(p, 0.021), knitted(p) - 0.006)       # without baffles, for its edges
    upper, sole = (lambda p: m.boots(p)[0]), (lambda p: m.boots(p)[1])
    layers = {"sweater": sweater, "vest": vest, "trousers": m.legs, "boot": upper, "sole": sole}

    def under_vest(p, g):
        """Where the vest or its collar lies over the sweater: there not one thread of yellow may come through. In the hole for the
        neck the tile finds no cloth; the vest's edge takes its colour from there, except in front (g: angle round the trunk).
        The shoulders beside the vest stay yellow."""
        q = p - [neck.cx, 0, 0]
        ring_ = np.interp(np.abs(np.arctan2(q[:, 1], q[:, 0])), neck.around, neck.girth) + 0.009
        inside_v = (p[:, 0] > 0) & (np.abs(p[:, 1]) < collars.half_width(collars.VEST_V, p[:, 2], s) + 0.006)
        outside = (np.hypot(q[:, 0], q[:, 1]) > ring_) | (p[:, 2] < 1.49 * s)
        hole = (p[:, 2] > 1.485 * s) & (np.abs(g) > 0.62)
        return (hole | outside & ~inside_v) & (np.abs(p[:, 1]) < 0.128 * s)

    def colour(name, p, n, limb, t, g):
        if name == "sweater":
            base = rgb(0.80, 0.56, 0.16)
            if limb == "torso":
                c = knit(base, p, t, g, 110, 92)
            else:
                cuff = t > 0.985 - 0.060 / 0.54
                c = np.where(cuff[:, None], knit(base, p, t, g, 30, 0, True), knit(base, p, t, g, 44, 78))
            return np.where(under_vest(p, g)[:, None], cloth(rgb(0.175, 0.185, 0.205), p, 3, 0.03), c)
        if name == "vest":
            base = rgb(0.175, 0.185, 0.205)
            c = cloth(base, p, 3, 0.03)
            seam = np.abs(((p[:, 2] / s - 0.945) / 0.073 + 0.5) % 1 - 0.5) < 0.022
            c = np.where(seam[:, None], c * 0.60, c)
            c = c * (1 + 0.45 * np.clip(n[:, 2], 0, 1) ** 2)[:, None]            # nylon sheen on top of the baffles
            zipper = (np.abs(p[:, 1]) < 0.0045) & (p[:, 0] > 0)
            teeth = 0.45 + 0.25 * (np.sin(p[:, 2] * 1400) > 0)
            c = np.where(zipper[:, None], teeth[:, None] * rgb(0.95, 0.90, 0.80), c)
            badge = (np.abs(p[:, 1] - 0.095 * s) < 0.017) & (np.abs(p[:, 2] - 1.335 * s) < 0.011) & (p[:, 0] > 0)
            return np.where(badge[:, None], rgb(0.70, 0.30, 0.16), c)
        if name == "trousers":
            c = cloth(rgb(0.225, 0.245, 0.285), p, 7, 0.06)
            pocket = np.abs(np.abs(p[:, 1]) - (0.135 * s - (0.98 * s - p[:, 2]) * 0.25)) < 0.0022
            return np.where((pocket & (p[:, 0] > 0) & (p[:, 2] > 0.85 * s))[:, None], c * 0.55, c)
        return boot_colour(name, p, s, m, rgb(0.36, 0.21, 0.12))

    limbs, mirror = m.limbs(0.86 * s, 1.60 * s, SIZES)
    return layers, colour, limbs, mirror, m.label(layers)


def boot_colour(name, p, s, m, base):
    if name == "sole":
        return cloth(rgb(0.10, 0.085, 0.075), p, 11, 0.08) * np.where(p[:, 2:] > 0.018 * s, 1.5, 1.0)
    c = cloth(base, p, 12, 0.05)
    q = both(p)
    x, y = q[:, 0] - m.ankle[0], q[:, 1] - m.ankle[1] - 0.12 * (q[:, 0] - m.ankle[0])
    lace = (np.abs(y) < 0.020 * s) & (x > 0.035 * s) & (x < 0.115 * s)
    stripe = np.sin((x * 1.0 + np.abs(y) * 0.5) / s * 420) > 0.1
    c = np.where(lace[:, None], c * 0.55, c)
    c = np.where((lace & stripe)[:, None], rgb(0.62, 0.50, 0.34), c)
    toe = x > 0.142 * s
    return np.where(toe[:, None], c * 0.80, c)


def christoph(rig, neck):
    """Teal cardigan over a white shirt, dark trousers, brown boots. Collars are separate: collars.py."""
    m = Man(rig, 1.02)
    s = m.s
    button_top, hem = collars.CARDIGAN_V[0] * s, 0.875 * s

    def shirt(p):
        d = blend(m.torso(p, 0.007), m.sleeve(p, 0.003, 1.03, 0.045 * s, 2), 0.035)
        d = np.maximum(d, 0.99 * s - p[:, 2])
        return neck.cut(d, p, *collars.SHIRT)

    def whole(p):
        """The cardigan before its opening is cut."""
        z = p[:, 2]
        fold = 0.0035 * wrinkles(p, (0.25, 0.1, 0.96), 0.035, 2.0, 8) * np.clip((1.30 * s - z) / 0.2, 0, 1)
        d = np.minimum(m.torso(p, 0.017), m.legs(p) - 0.010) - fold
        return blend(d, m.sleeve(p, 0.014, 0.965, 0.05 * s, 4), 0.035)

    def cardigan(p):
        z = p[:, 2]
        d = neck.cut(whole(p), p, 1.60, 1.53, 1.546)
        v = np.where(p[:, 0] > 0, collars.half_width(collars.CARDIGAN_V, z, s) - np.abs(p[:, 1]), -1.0)
        d = np.maximum(d, v + 0.4 * np.clip(m.torso(p, 0.007), 0, 0.02) * (z > button_top - 0.02))
        band = np.clip((hem + 0.055 * s - z) / 0.004, 0, 1)
        return np.maximum(d + 0.004 * band, hem - z)

    cardigan.whole = lambda p: blend(m.torso(p, 0.017), m.sleeve(p, 0.014, 0.965, 0.05 * s, 4), 0.035)
    layers = {"shirt": shirt, "cardigan": cardigan, "trousers": m.legs,
              "boot": lambda p: m.boots(p)[0], "sole": lambda p: m.boots(p)[1]}

    def colour(name, p, n, limb, t, g):
        z = p[:, 2]
        if name == "shirt":
            c = cloth(rgb(0.90, 0.89, 0.86), p, 21, 0.025)
            placket = (np.abs(np.abs(p[:, 1]) - 0.015) < 0.0012) & (p[:, 0] > 0) & (z < 1.52 * s)
            button = np.hypot(p[:, 1], (z / s / 0.075 % 1 - 0.5) * 0.075) < 0.0055
            c = np.where(placket[:, None], c * 0.80, c)
            return np.where((button & (p[:, 0] > 0) & (z < 1.52 * s))[:, None], rgb(0.72, 0.70, 0.66), c)
        if name == "cardigan":
            base = rgb(0.06, 0.37, 0.39)
            if limb != "torso":
                cuff = t > 0.965 - 0.055 / 0.54
                return np.where(cuff[:, None], knit(base, p, t, g, 30, 0, True), knit(base, p, t, g, 46, 84))
            c = np.where((z < hem + 0.055 * s)[:, None], knit(base, p, t, g, 120, 0, True), knit(base, p, t, g, 120, 105))
            c = np.where((np.abs(p[:, 1]) < 0.0015)[:, None] & (z < button_top)[:, None] & (p[:, :1] > 0), c * 0.4, c)
            k = (z / s - 0.905) / 0.088
            button = (np.hypot(p[:, 1] - 0.012, (k % 1 - 0.5) * 0.088) < 0.0085) & (p[:, 0] > 0) & (z < button_top)
            return np.where(button[:, None], rgb(0.30, 0.18, 0.10), c)
        if name == "trousers":
            return cloth(rgb(0.235, 0.205, 0.185), p, 27, 0.08)
        return boot_colour(name, p, s, m, rgb(0.27, 0.16, 0.10))

    limbs, mirror = m.limbs(0.84 * s, 1.61 * s, SIZES)
    return layers, colour, limbs, mirror, m.label(layers)
