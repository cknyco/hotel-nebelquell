"""Bodies of the three Steeped: a guest in a bathrobe, a hotel porter, and a heavy bather in a costume and a bath sheet."""
import numpy as np

import body
import crust
import crust_pieces
import foe_hands
import foe_lining
import sdf
import steeped_head
from body import Limb
from clothes import Man, both, cloth, skirted, wrinkles
from heads import smooth
from outfits import boot_colour, rgb, ring
from rig import Rig, body_weights, spread
from sdf import blend, capsule, ellipsoid

HEIGHT = {"steeped_a": 1.76, "steeped_b": 1.80, "steeped_c": 1.90}
WIDE = {"steeped_a": 0.96, "steeped_b": 1.0, "steeped_c": 1.28}
SEED = {"steeped_a": 40, "steeped_b": 60, "steeped_c": 80}
ROBE, JACKET, COSTUME, SHEET = rgb(0.47, 0.225, 0.165), rgb(0.175, 0.290, 0.235), rgb(0.130, 0.185, 0.280), rgb(0.76, 0.73, 0.64)


class Outfit:
    """What one of them wears: distance layers, colours, where scale grows, the names of the layers that hang free,
    and how many metres the colours of upper garments run past their edges, to cover the steps there."""

    def __init__(self, man, layers, colour, sources, edges, hanging=(), waist=0.0, hem=0.0):
        self.man, self.layers, self.colour, self.sources, self.edges = man, layers, colour, sources, edges
        self.hanging, self.waist, self.hem = hanging, waist, hem


def bare_legs(m, p, out=0.0):
    q, s = both(p), m.s
    thigh = capsule(q, m.hip, m.knee, 0.080 * s * m.wide + out, 0.052 * s + out)
    shin = capsule(q, m.knee, m.ankle, 0.050 * s + out, 0.034 * s + out)
    calf = ellipsoid(q, m.knee + np.array((-0.024, 0, -0.12)) * s, np.array((0.048, 0.046, 0.11)) * s + out)
    cap = ellipsoid(q, m.knee + np.array((0.030, 0, 0.0)) * s, np.array((0.026, 0.030, 0.036)) * s + out)
    return blend(blend(thigh, blend(shin, calf, 0.03), 0.03), cap, 0.015)


def bare_feet(m, p):
    q, s = both(p), m.s
    a = np.array((m.ankle[0], m.ankle[1], 0.0))
    q = sdf.turn(q, a, (0, 0, 1), 7)
    at = lambda x, y, z: a + np.array((x, y, z)) * s
    d = capsule(q, at(-0.028, 0, 0.036), at(0.105, 0.004, 0.030), 0.034 * s, 0.031 * s)
    d = blend(d, capsule(q, at(0.0, 0, 0.09), at(0.085, 0, 0.045), 0.036 * s, 0.028 * s), 0.02)
    for k in range(4):
        d = blend(d, capsule(q, at(0.105, -0.026 + 0.020 * k, 0.020), at(0.158 - 0.010 * k, -0.028 + 0.021 * k, 0.014),
                             (0.0155 - 0.0013 * k) * s, 0.012 * s), 0.008)
    return np.maximum(d, 0.002 - q[:, 2])


def hanging(p, waist, hem, top, flare, folds, seed, low=0.0, deep=0.046):
    """Wet cloth that hangs from the waist: long uneven folds, pulled down by its weight. `low` drags one side down,
    `deep` is how far the folds stand out."""
    drop = hem - low * smooth(-0.05, 0.25, p[:, 1])
    t = np.clip((waist - p[:, 2]) / (waist - drop), 0, 1)
    ax, ay = top[0] + flare[0] * t, top[1] + flare[1] * t
    g = np.arctan2(p[:, 1] / ay, p[:, 0] / ax)
    bent = g + 0.10 * np.sin(p[:, 2] * 7 + g * 2) * t
    ridge = 1 - np.abs(np.sin(bent * folds / 2 + 0.9 * np.sin(g * 2 + seed))) ** 0.8              # narrow crests, wide hollows
    ridge = ridge * (0.65 + 0.35 * np.sin(g * 3 + seed)) + 0.35 * (1 - np.abs(np.sin(bent * folds * 0.83 + 1))) * smooth(0.3, 0.8, t)
    d = (np.hypot(p[:, 0] / ax, p[:, 1] / ay) - 1) * np.minimum(ax, ay) - deep * ridge * smooth(-0.05, 0.6, t)
    d = d - 0.005 * wrinkles(p, (0.2, 0.1, 0.97), 0.045, 1.6, seed)
    return np.maximum(d, drop + 0.012 * np.sin(g * 5) + 0.010 * np.sin(g * 11) - p[:, 2]), ridge


def guest(rig):
    """Long rust-red spa robe, soaked and slipping, with a cord; bare shins and felt slippers."""
    m = Man(rig, WIDE["steeped_a"])
    s = m.s
    waist, hem = 1.045 * s, 0.36 * s
    skirt = crust.remember(lambda p: hanging(p, waist, hem, (0.126 * s, 0.170 * s), (0.050 * s, 0.070 * s), 11, 3, 0.05 * s))
    opening = lambda p: np.where(p[:, 0] > 0, 0.35 * (p[:, 2] - 1.11 * s) - np.abs(p[:, 1] - 0.014 - 0.05 * (p[:, 2] - 1.11 * s)), -1.0)

    def robe(p):
        z = p[:, 2]
        d = blend(m.torso(p, 0.020), m.sleeve(p, 0.026, 0.90, 0, 11), 0.04)
        d = d - 0.010 * wrinkles(p, (0.12, 0.25, 0.95), 0.045, 2.6, 13) - 0.012 * np.exp(-((z - waist - 0.07) / 0.05) ** 2)      # bags over the cord
        d = np.maximum(d, waist - 0.04 - z)
        d = blend(d, np.maximum(skirt(p)[0], z - waist - 0.03), 0.025)
        v = opening(p)
        d = np.maximum(d, v)
        neck = ring(p, 1.40 * s, 1.60 * s, (0.082 * s, 0.086 * s), (0.082 * s, 0.090 * s), -0.016 * s)
        collar = np.maximum(np.exp(-((v + 0.030) / 0.024) ** 2) * (p[:, 0] > 0), 0)
        return np.maximum(d, -neck) - 0.010 * collar

    def cord(p):
        z = p[:, 2] - waist + 0.010 * s + 0.018 * p[:, 1]
        r = np.hypot(p[:, 0] / 0.140, p[:, 1] / 0.184) / s
        belt = np.hypot((r - 1) * 0.15 * s, z) - 0.012
        at = lambda x, y, down: np.array((x * s, y, waist - down))
        ends = [np.minimum(capsule(p, at(0.143, 0.02, 0.01), at(0.180, 0.035, 0.14), 0.010), capsule(p, at(0.180, 0.035, 0.14), at(0.196, 0.04, 0.36), 0.010, 0.013)),
                capsule(p, at(0.143, 0.0, 0.01), at(0.186, -0.03, 0.27), 0.010, 0.013)]
        return np.minimum.reduce([belt] + ends)

    layers = {"skin": lambda p: np.minimum(m.torso(p, -0.004), bare_legs(m, p, -0.004)), "robe": robe, "cord": cord,
              "boot": lambda p: np.minimum(bare_feet(m, p) - 0.007, m.boots(p)[1]), "sole": lambda p: m.boots(p)[1] + 0.002}

    def colour(name, p, n, limb, t, g):
        if name == "robe":
            loops = 0.90 + 0.16 * sdf.value_noise(p, 0.006, 45)                            # terry cloth
            v = opening(p)
            collar = smooth(-0.064, -0.056, v) * (p[:, 0] > 0) * (p[:, 2] > 1.06 * s)
            c = ROBE * (loops * (1 + 0.22 * collar))[:, None]
            c = crust.soaked(cloth(c, p, 41, 0.10), p, 40, 0.35, 1.25)
            c = np.where(p[:, 2:] > waist, crust.creased(c, p, 46), c)
            deep = np.where(p[:, 2] < waist, skirt(p)[1], 0.5)
            return c * (0.62 + 0.62 * np.clip(deep, 0, 1))[:, None]
        if name == "cord":
            return rgb(0.42, 0.37, 0.28) * (0.75 + 0.3 * (np.sin((p[:, 1] + p[:, 2]) * 700) > 0))[:, None]
        if name in ("boot", "sole"):
            return crust.soaked(cloth(rgb(0.26, 0.19, 0.18), p, 42, 0.1), p, 44)
        return crust.drowned_skin(p, 40)
    r, l = m.shoulder * [1, -1, 1], m.shoulder
    sources = [((-0.05, -0.03, 1.50 * s), r + (0, -0.02, 0.05), 0.17, 1.05), (r, m.elbow * [1, -1, 1], 0.10, 0.62), ((-0.06, 0.05, 1.50 * s), l, 0.085, 0.70),
               ((-0.11, -0.10, 1.40 * s), (-0.12, -0.05, 1.22 * s), 0.12, 0.72), ((0.17, 0.19, hem - 0.05), (0.05, 0.25, hem - 0.05), 0.11, 0.55), ((0.19, -0.12, hem - 0.02), (0.10, -0.24, hem - 0.02), 0.07, 0.48),
               ((-0.17, -0.12, hem - 0.02), (-0.17, 0.10, hem - 0.02), 0.07, 0.48),
               (m.ankle, m.knee, 0.075, 0.55), (m.ankle * [1, -1, 0.2], m.ankle * [1, -1, 0.2] + (0.1, 0, 0), 0.09, 0.8)]
    return Outfit(m, layers, colour, sources, {"robe": 0.009, "cord": 0.010}, ("robe", "cord"), waist, hem - 0.05 * s)


def porter(rig):
    """Bottle-green hotel jacket with tarnished buttons, dark trousers, one sleeve torn away."""
    m = Man(rig, WIDE["steeped_b"])
    s = m.s
    waist, hem = 1.00 * s, 0.80 * s
    tails = crust.remember(lambda p: hanging(p, waist, hem, (0.128 * s, 0.186 * s), (0.010 * s, 0.006 * s), 7, 7, 0.05 * s, 0.020))
    opening = lambda p: np.where(p[:, 0] > 0, 0.34 * (p[:, 2] - 1.27 * s) - np.abs(p[:, 1] + 0.012), -1.0)

    def shirt(p):
        d = blend(m.torso(p, 0.006), m.sleeve(p, 0.004, 0.98, 0.04 * s, 22), 0.035)
        return np.minimum(np.maximum(d, 0.99 * s - p[:, 2]),
                          ring(p, 1.44 * s, 1.528 * s, (0.090 * s, 0.088 * s), (0.070 * s, 0.068 * s), -0.014 * s))

    def jacket(p):
        z = p[:, 2]
        d = np.maximum(m.torso(p, 0.019), 0.97 * s - z)
        whole, torn = m.sleeve(p, 0.015, 1.00, 0, 23), m.sleeve(p, 0.017, 0.30, 0, 24)
        shred = 0.030 * sdf.value_noise(p * [1, 1, 0.6], 0.030, 26)
        d = blend(d, np.where(p[:, 1] < 0, np.maximum(torn, (np.abs(p[:, 1]) - 0.40 * s) * 0.8 + shred), whole), 0.035)
        d = d - 0.011 * wrinkles(p, (0.15, 0.3, 0.94), 0.042, 2.4, 25)
        neck = ring(p, 1.30 * s, 1.60 * s, (0.088 * s, 0.086 * s), (0.088 * s, 0.088 * s), -0.016 * s)
        v = opening(p)
        d = np.maximum(np.maximum(d, -neck), v) - 0.007 * np.exp(-((v + 0.024) / 0.018) ** 2) * (p[:, 0] > 0)
        open_ = np.where(p[:, 0] > 0, 0.30 * (0.93 * s - z) - np.abs(p[:, 1] + 0.012), -1.0)       # the tails part below the last button
        low = np.maximum(tails(p)[0] - 0.012 * sdf.value_noise(p * [1, 1, 0], 0.045, 27), np.maximum(z - waist, open_))
        return blend(d, low, 0.025)

    layers = {"shirt": shirt, "jacket": jacket, "trousers": lambda p: m.legs(p) - 0.005 * wrinkles(p, (0.1, 0.1, 1), 0.05, 2.0, 28),
              "boot": lambda p: m.boots(p)[0], "sole": lambda p: m.boots(p)[1]}

    def colour(name, p, n, limb, t, g):
        z = p[:, 2]
        if name == "jacket":
            c = crust.creased(crust.soaked(cloth(JACKET, p, 61, 0.07), p, 60, 0.8, 1.45), p, 67)
            c = c * np.where(z < waist - 0.02, 0.70 + 0.55 * np.clip(tails(p)[1], 0, 1), 1.0)[:, None]
            k = (z / s - 0.90) / 0.080
            near = np.hypot(np.abs(p[:, 1] + 0.012) - 0.060 * s, (k % 1 - 0.5) * 0.080)
            here = (p[:, 0] > 0) & (z < 1.30 * s) & (limb == "torso") & (np.floor(k) != 2)              # one has come off
            seam = (limb == "torso") & (np.abs(p[:, 1] + 0.012) < 0.0018) & (p[:, 0] > 0) & (z < 1.27 * s)
            c = np.where((here & (near < 0.0115))[:, None], c * 0.45, c)
            c = np.where((here & (near < 0.0095))[:, None], rgb(0.44, 0.37, 0.20) * (1.25 - near / 0.0095 * 0.6)[:, None], c)
            return np.where(seam[:, None], c * 0.4, c)
        if name == "shirt":
            return crust.creased(crust.soaked(cloth(rgb(0.60, 0.575, 0.49), p, 62, 0.05), p, 63, 1.0, 1.5), p, 68, 0.026)
        if name == "trousers":
            return crust.creased(crust.soaked(cloth(rgb(0.19, 0.180, 0.180), p, 64, 0.08), p, 65, 0.1, 0.9), p, 69, 0.040, 0.36)
        return crust.soaked(boot_colour(name, p, s, m, rgb(0.14, 0.115, 0.10)), p, 66)
    r, l = m.shoulder * [1, -1, 1], m.shoulder
    sources = [((-0.05, 0.03, 1.50 * s), l + (0, 0.01, 0.04), 0.145, 1.0), (m.elbow * [1, -1, 1], m.wrist * [1, -1, 1], 0.105, 0.95),
               ((-0.10, 0.09, 1.42 * s), (-0.12, 0.04, 1.15 * s), 0.11, 0.80), (r, r + (0, 0, 0.03), 0.075, 0.70), (l, m.elbow, 0.07, 0.45),
               (m.knee * [1, -1, 1] + (0.04, 0, 0), m.ankle * [1, -1, 1], 0.075, 0.68), (m.ankle * [1, 1, 0.2], m.ankle * [1, 1, 0.2] + (0.1, 0, 0), 0.09, 0.75)]
    return Outfit(m, layers, colour, sources, {"jacket": 0.009}, ("jacket",), waist, hem - 0.05 * s)


def bather(rig):
    """Broad man in an old navy bathing costume, a wet bath sheet knotted round his hips, his shoulders one slab of scale."""
    m = Man(rig, WIDE["steeped_c"])
    s = m.s
    waist, hem = 1.00 * s, 0.33 * s
    sheet_ = crust.remember(lambda p: hanging(p, waist, hem, (0.160 * s, 0.224 * s), (0.040 * s, 0.046 * s), 11, 5, -0.06 * s))

    @crust.remember
    def flesh(p):
        q = both(p)
        belly = ellipsoid(p, np.array((0.055, 0.01, 1.085)) * s, np.array((0.160, 0.190, 0.165)) * s)
        d = blend(m.torso(p, 0.008), belly, 0.06)
        breast = ellipsoid(q, np.array((0.085, 0.085, 1.285)) * s, np.array((0.070, 0.085, 0.060)) * s)
        d = blend(d, breast, 0.03)
        hump = ellipsoid(p, np.array((-0.085, -0.03, 1.42)) * s, np.array((0.085, 0.16, 0.13)) * s)
        d = blend(d, hump, 0.05)
        arm = blend(capsule(q, m.shoulder, m.elbow, 0.070 * s, 0.054 * s), capsule(q, m.elbow, m.wrist, 0.054 * s, 0.037 * s), 0.02)
        return blend(blend(d, arm, 0.045), bare_legs(m, p, 0.010), 0.05)

    def costume(p):
        z, q = p[:, 2], both(p)
        d = flesh(p) - 0.007 - 0.004 * wrinkles(p, (0.1, 0.2, 1), 0.035, 2.2, 86)
        scoop = ellipsoid(q, np.array((0.06, 0, 1.52)) * s, np.array((0.22, 0.120, 0.17)) * s)
        d = np.maximum(np.maximum(d, -scoop), (q[:, 1] - 0.170 * s - 0.9 * np.maximum(1.34 * s - z, 0)) * 0.74)            # cut out round the arms, whole at the flanks
        thigh = np.maximum(flesh(p) - 0.008, z - 0.95 * s)
        return np.maximum(np.minimum(d, thigh), 0.90 * s - z)          # the rest is under the sheet

    def sheet(p):
        """Clings to belly and hips, falls in folds below them; its edge is rolled over and tied at his left hip."""
        z = p[:, 2] - waist - 0.02 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 2 + 0.6)
        snug = np.maximum(flesh(p) - 0.016 - 0.005 * wrinkles(p, (0.3, 0.2, 0.93), 0.030, 2.5, 88), 0.84 * s - p[:, 2])
        d = np.maximum(blend(snug, np.maximum(sheet_(p)[0], z + 0.07 * s), 0.04), z)
        roll = np.hypot(flesh(p) - 0.012, z + 0.010) - 0.017 - 0.004 * wrinkles(p, (0, 0, 1), 0.022, 1.0, 87)
        at = np.array((0.158, 0.140, 0.985)) * s
        tail = lambda turn, long: ellipsoid(sdf.turn(p, at, (1, 0, 0), turn), at + (0.012, 0, -long), (0.015, 0.030, long))
        knot = blend(ellipsoid(p, at, (0.030, 0.038, 0.027)), np.minimum(tail(14, 0.095), tail(-17, 0.070)), 0.012)
        return blend(blend(d, roll, 0.010), knot - 0.004 * wrinkles(p, (0, 0.3, 0.95), 0.020, 1.5, 89), 0.010)

    layers = {"skin": flesh, "costume": costume, "sheet": sheet, "boot": lambda p: bare_feet(m, p), "sole": lambda p: bare_feet(m, p) + 0.01}

    def colour(name, p, n, limb, t, g):
        if name == "costume":
            return crust.creased(crust.soaked(cloth(COSTUME, p, 81, 0.08), p, 80, 0.8, 1.4), p, 91, 0.028, 0.25)
        if name == "sheet":
            c = crust.creased(crust.soaked(cloth(SHEET, p, 82, 0.10), p, 83, 0.3, 1.1), p, 90, 0.050, 0.14, (0.50, 0.60, 0.62))
            deep = np.where(p[:, 2] < waist - 0.02, sheet_(p)[1], 0.6)
            return c * (0.82 + 0.55 * np.clip(deep, 0, 1))[:, None]
        return crust.drowned_skin(p, 80, 0.97)
    r, l = m.shoulder * [1, -1, 1], m.shoulder
    sources = [((-0.08, -0.06, 1.52 * s), r + (0, -0.01, 0.05), 0.24, 1.15), ((-0.08, 0.06, 1.52 * s), l + (0, 0.01, 0.05), 0.19, 1.05),
               ((-0.17, -0.08, 1.40 * s), (-0.16, 0.02, 1.15 * s), 0.17, 0.90), (r, m.elbow * [1, -1, 1], 0.13, 0.85), (m.elbow, m.wrist, 0.10, 0.80),
               ((0.08, -0.17, 1.45 * s), (0.17, -0.09, 1.20 * s), 0.10, 0.80), (m.elbow * [1, -1, 1], m.wrist * [1, -1, 1], 0.085, 0.70),
               ((0.17, 0.10, hem), (0.10, 0.22, hem), 0.09, 0.65), (m.ankle, m.ankle + (0, 0, 0.14), 0.085, 0.80),
               (m.ankle * [1, -1, 1], m.ankle * [1, -1, 1] + (0.1, 0, -0.05), 0.085, 0.75)]
    return Outfit(m, layers, colour, sources, {"costume": 0.007, "sheet": 0.020}, ("sheet",), waist, hem)


KINDS = {"steeped_a": guest, "steeped_b": porter, "steeped_c": bather}


def skirt_weights(w, v, f, outfit, s):
    """Hanging cloth follows both legs softly instead of splitting between them."""
    over = np.minimum.reduce([outfit.layers[k](v) for k in outfit.hanging])
    rest = np.minimum.reduce([d(v) for k, d in outfit.layers.items() if k not in outfit.hanging])
    on = spread(((over < rest + 0.004) & (v[:, 2] < outfit.waist + 0.02) & (np.abs(v[:, 1]) < 0.42 * s)).astype(float)[:, None], f, len(v), 3)[:, 0]
    on = on * smooth(outfit.waist + 0.02, outfit.waist - 0.05, v[:, 2])
    t = np.clip((outfit.waist - v[:, 2]) / (outfit.waist - outfit.hem), 0, 1)
    side, low = smooth(-0.14, 0.14, v[:, 1]), 0.45 * smooth(0.45, 1.0, t)
    stiff = 0.12 if outfit.waist - outfit.hem > 0.4 * s else 0.55            # a short coat stays with the hips
    hip = stiff + (0.90 - stiff) * smooth(0.80, 0.05, t)
    want = {"hips": hip, "thigh_l": (1 - hip) * side * (1 - low), "thigh_r": (1 - hip) * (1 - side) * (1 - low),
            "shin_l": (1 - hip) * side * low, "shin_r": (1 - hip) * (1 - side) * low}
    return {k: x * (1 - on) + want.get(k, 0) * on for k, x in w.items()}


def frame(name):
    """(rig, size of the hands, height of the eyes)"""
    rig = Rig(HEIGHT[name], WIDE[name] ** 0.6)
    size, eyes = 1.06 * WIDE[name] ** 0.4, HEIGHT[name] - 0.125
    rig.add("jaw", "head", (-0.030, 0, eyes - 0.030))
    foe_hands.enlarge(rig, size)
    return rig, size, eyes


def mesh(name, stance):
    """(rig, parts) of one Steeped."""
    rig, size, eyes = frame(name)
    s, seed = rig.scale, SEED[name]
    outfit = KINDS[name](rig)
    m, layers = outfit.man, outfit.layers
    growth = crust.Growth([(np.asarray(a, float), np.asarray(b, float), r, k) for a, b, r, k in outfit.sources], seed)
    grown = growth.grown(layers)
    colour = lambda layer, p, *more: growth.paint(outfit.colour(layer, p, *more), p)
    limbs, _ = m.limbs(0.86 * s, 1.60 * s, ((640, 768), (448, 256), (480, 256), (224, 224)))
    label = m.label(grown)
    if outfit.hanging:
        limbs.append(Limb("skirt", (-0.005, 0, outfit.hem - 0.06), (-0.005, 0, outfit.waist), (1, 0, 0), (448, 640), outside=True))
        under = [k for k in layers if k not in outfit.hanging]
        label = skirted(label, grown, outfit.hanging, under, outfit.waist - 0.10 * s, len(limbs) - 1)
    pieces, v, f = body.build(grown, colour, limbs, label, np.array((-0.32, -0.80, -0.01)) * s, np.array((0.36, 0.80, 1.62)) * s,
                              0.0078, 10000, loose=0.012, spread=outfit.edges)
    foe_lining.bake(pieces, grown, colour, outfit.edges)
    w = body_weights(rig, v, f)
    if outfit.hanging:
        w = skirt_weights(w, v, f, outfit, s)
    for p in pieces:
        p.weights = {k: x[p.ids] for k, x in w.items()}
    head, scalp = steeped_head.build(name, rig, eyes)
    palms = foe_hands.build(rig, size, seed + 9, 0.85, 700)
    fists = foe_hands.mirrored(foe_hands.growth(rig, size, seed + 9, 0.85))
    big = WIDE[name]
    extra = []
    for k, (surfaces, where, many, wide, hang, long) in enumerate((
            ([(v, f, w)], growth, int(110 * big ** 2), 0.028, int(30 * big), 0.095), ([(p.v, p.f, p.weights) for p in palms], fists, 24, 0.014, 12, 0.035),
            ([scalp[0][:3]], scalp[0][3], 28, 0.015, 9, 0.032), ([scalp[1][:3]], scalp[1][3], 0, 0, 5, 0.016))):
        on = crust_pieces.Surface(rig, stance)
        for one in surfaces:
            on.add(*one)
        if many:
            extra.append(crust_pieces.flakes(on, where, many, wide, seed + k))
        extra.append(crust_pieces.stalactites(on, where, hang, long, seed + 20 + k, 0.0016 if k == 0 else 0.0010))
    return rig, head + palms + pieces + extra
