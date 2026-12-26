"""The guilty one of "The Night of the Masks": tall and thin, in a black evening cloak and long white gloves, with a mask that
has grown into the white crust. The figure is the same for all six and does not tell whether it is a man or a woman.

Usage: python src/masked.py            -> web/assets/chars/guilty.json, .bin and .webp
The file holds the body first and then one range of triangles for every mask, see `masks` in its json and masked_faces.py.
"""
import numpy as np

import body
import charfile
import crust
import crust_pieces
import foe_hands
import foe_lining
import hands
import masked_faces
import sdf
from body import Limb, Yoke
from clothes import Man, both, cloth, wrinkles
from heads import smooth
from outfits import rgb
from rig import Rig, body_weights, spread
from sdf import blend, capsule, ellipsoid, smooth_interp

HEIGHT, WIDE, ARMS = 1.94, 0.86, 1.05                         # without the ears of the masks
HAND = 1.04
VELVET, SATIN, SILK, GLOVE = rgb(0.105, 0.100, 0.125), rgb(0.085, 0.092, 0.110), rgb(0.27, 0.27, 0.30), rgb(0.84, 0.82, 0.76)
# All heights and widths below are those of a man of 1.80 m. The cloak: height, middle, half depth, half width
CLOAK = np.array([(0.00, -0.105, 0.285, 0.335), (0.20, -0.085, 0.250, 0.300), (0.50, -0.062, 0.205, 0.252), (0.80, -0.045, 0.168, 0.216),
                  (1.05, -0.036, 0.143, 0.192), (1.25, -0.030, 0.133, 0.196), (1.36, -0.026, 0.124, 0.197), (1.42, -0.024, 0.112, 0.180),
                  (1.47, -0.022, 0.092, 0.132), (1.52, -0.022, 0.080, 0.098), (1.58, -0.022, 0.078, 0.092)])
# and how far it stands open to each side of the front, in degrees: closed at the throat, thrown back from the arms
OPEN = np.array([(0.00, 22), (0.30, 25), (0.60, 32), (0.85, 50), (1.02, 80), (1.20, 98), (1.33, 90), (1.42, 58), (1.47, 24), (1.52, 0)])
# What is under it could be a gown or a buttoned evening coat: straight, narrow, down to the floor
COAT = np.array([(0.00, 0.000, 0.158, 0.186), (0.20, -0.002, 0.142, 0.172), (0.50, -0.006, 0.124, 0.156), (0.80, -0.010, 0.111, 0.144),
                 (1.05, -0.012, 0.104, 0.136), (1.20, -0.008, 0.104, 0.140), (1.34, -0.006, 0.100, 0.146), (1.42, -0.012, 0.082, 0.130),
                 (1.48, -0.016, 0.062, 0.078), (1.54, -0.014, 0.052, 0.056)])
WAIST, HEAD = 1.06, 1.684                                     # height of the waist, and of the eyes behind the mask


def pleats(p, table, many, deep, seed):
    """Upright body with folds that open towards the floor. Returns distance and how far out each fold stands, 0..1."""
    z = np.clip(p[:, 2], table[0, 0], table[-1, 0])
    cx, ax, ay = (smooth_interp(z, table[:, 0], table[:, k]) for k in (1, 2, 3))
    x, y = (p[:, 0] - cx) / ax, p[:, 1] / ay
    g, low = np.arctan2(y, x), smooth(1.15, 0.25, p[:, 2])
    bent = g + 0.05 * np.sin(p[:, 2] * 5 + g * 2 + seed)
    ridge = (0.5 + 0.5 * np.cos(bent * many + 1.6 * np.sin(g * 2 + seed))) ** 1.4 * (0.72 + 0.28 * np.sin(g * 3 + seed))
    d = (np.hypot(x, y) - 1) * np.minimum(ax, ay) - deep * ridge * low
    top = p[:, 2] - table[-1, 0]
    return np.maximum(d, np.maximum(top, -p[:, 2])), ridge, g


def dress(rig):
    """Layers, colours and scale of the clothed body."""
    m = Man(rig, WIDE)
    s = m.s
    cloak_ = crust.remember(lambda p: pleats(p / s, CLOAK, 17, 0.040, 2.0))
    coat_ = crust.remember(lambda p: pleats(p / s, COAT, 11, 0.012, 0.7))
    opening = lambda p, g: (np.radians(np.interp(p[:, 2] / s, OPEN[:, 0], OPEN[:, 1])) - np.abs(g)) * 0.17      # above 0 where it stands open

    def hood(q):
        """Drawn up over the head, with a soft point at the back."""
        d = ellipsoid(q, (-0.022, 0, HEAD + 0.020), (0.112, 0.099, 0.146))
        d = blend(d, capsule(q, (-0.050, 0, HEAD + 0.080), (-0.140, 0, HEAD + 0.030), 0.066, 0.036), 0.07)
        d = blend(d, capsule(q, (-0.024, 0, 1.45), (-0.030, 0, 1.60), 0.088, 0.080), 0.05)
        d = d - 0.008 * wrinkles(q, (0.75, 0.1, 0.65), 0.045, 2.6, 31) * smooth(0.06, -0.04, q[:, 0])
        hole = ellipsoid(q, (0.105, 0, HEAD - 0.012), (0.075, 0.080, 0.132))
        return np.maximum(np.maximum(d, 1.44 - q[:, 2]), -hole)

    @crust.remember
    def cloak(p):
        d, _, g = cloak_(p)
        d = np.maximum(d, opening(p, g) + 0.004 * sdf.value_noise(p, 0.09, 33))
        q = both(p) / s
        cap = np.maximum(ellipsoid(q, (-0.018, 0.150, 1.418), (0.074, 0.066, 0.064)), q[:, 0] - 0.050)          # it lies over the shoulders
        return blend(blend(d, cap, 0.035), hood(p / s), 0.022) * s

    def arm(p, out, start, end):
        """Arm between two places, 0 at the shoulder and 1 at the wrist."""
        q = both(p)
        d = blend(capsule(q, m.shoulder, m.elbow, 0.044 * s + out, 0.034 * s + out), capsule(q, m.elbow, m.wrist, 0.0335 * s + out, 0.0255 * s + out), 0.02)
        t = ((q - m.shoulder) @ m.arm_axis) / np.linalg.norm(m.wrist - m.shoulder)
        return np.maximum(d, np.maximum(start - t, t - end) * 0.5 * s), t

    def coat(p):
        d = blend(coat_(p)[0] * s, arm(p, 0.002, -1, 0.42)[0], 0.030)
        return d - 0.0030 * wrinkles(p, (0.2, 0.2, 0.96), 0.036, 2.4, 34) * smooth(0.95, 1.10, p[:, 2] / s)

    def glove(p):
        """To above the elbow, gathered there and at the wrist."""
        d, t = arm(p, 0.0085, 0.36, 1.03)
        gather = 0.35 + 1.2 * np.exp(-((t - 0.53) / 0.07) ** 2) + 1.3 * np.exp(-((t - 0.93) / 0.08) ** 2)
        return d + 0.0050 * smooth(0.60, 1.0, t) - 0.0040 * gather * wrinkles(both(p), m.arm_axis, 0.014, 3.0, 35) - 0.0030 * np.exp(-((t - 0.375) / 0.010) ** 2)

    def shoe(p):
        """Only the tips of two black dancing shoes show under the hem."""
        q = sdf.turn(both(p) / s, np.array((0, m.ankle[1] / s, 0)), (0, 0, 1), 7)
        return capsule(q, (0.02, 0.080, 0.030), (0.182, 0.080, 0.014), 0.030, 0.010) * s

    dark = lambda p: ellipsoid(p / s, (0.006, 0, HEAD - 0.008), (0.066, 0.074, 0.112)) * s
    layers = {"coat": coat, "cloak": cloak, "glove": glove, "shoe": shoe, "dark": dark}

    def colour(name, p, n, limb, t, g):
        z = p[:, 2] / s
        if name == "dark":
            return np.full(p.shape, 0.012)
        if name == "shoe":
            return SATIN * (0.55 + 1.6 * smooth(0.35, 0.95, n[:, 2]) * (0.6 + 0.4 * sdf.value_noise(p, 0.02, 41)))[:, None]
        if name == "glove":
            return crust.creased(cloth(GLOVE, p, 44, 0.03), p, 45, 0.016, 0.34, m.arm_axis)
        if name == "coat":
            deep, near = coat_(p)[1], np.hypot(p[:, 1] / s, ((z - 0.03) / 0.046 % 1 - 0.5) * 0.046)
            c = crust.creased(cloth(SATIN, p, 46, 0.05), p, 47, 0.040, 0.45)
            sheen = smooth(0.45, 0.95, 0.4 + (deep - 0.4) * smooth(1.15, 0.75, z)) * (0.75 + 0.35 * sdf.value_noise(p * [1, 1, 0.12], 0.030, 48))
            c = c * (0.70 + 1.35 * sheen)[:, None]
            button = (p[:, 0] > 0) & (z > 0.30) & (z < 1.44) & (near < 0.0066)                         # a row of small jet buttons
            return np.where(button[:, None], 0.32 * (1.3 - near / 0.0066)[:, None], c)
        d, deep, g = cloak_(p)
        deep = 0.4 + (deep - 0.4) * smooth(1.20, 0.75, z)
        c = crust.creased(cloth(VELVET, p, 49, 0.07), p, 50, 0.055, 0.30)
        c = c * (0.55 + 1.15 * np.clip(deep, 0, 1) ** 1.5)[:, None] * (1 - 0.35 * smooth(0.25, 0.0, z))[:, None]      # the hem is wet
        inside = smooth(-0.004, -0.012, d) * smooth(-0.020, -0.012, opening(p, g)) * (z < 1.44)          # its silk lining
        return c + (crust.soaked(cloth(SILK, p, 42, 0.05), p, 43, -0.1, 1.0) - c) * inside[:, None]
    at = lambda x, y, z: (x * s, y * s, z * s)
    ring = [at(0.062, 0.080 * np.sin(a), HEAD - 0.012 + 0.128 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 11)]
    l, r = m.shoulder / s, m.shoulder * [1, -1, 1] / s
    sources = [(a, b, 0.032 * s, k) for a, b, k in zip(ring, ring[1:], (0.95, 1.05, 1.0, 1.1, 1.1, 1.1, 1.0, 0.75, 0.55, 0.75))]
    # from the chin over the breast it has run like wax: broad at the throat, then in tongues of different length
    sources += [(at(0.075, 0.05, 1.525), at(0.075, -0.05, 1.525), 0.070 * s, 1.15), (at(0.080, 0.03, 1.48), at(0.070, 0.125, 1.43), 0.066 * s, 1.0),
                (at(0.080, -0.03, 1.48), at(0.070, -0.090, 1.445), 0.050 * s, 0.85)]
    for y, lean, low, wide, k in ((0.075, 0.012, 1.13, 0.034, 0.85), (0.030, -0.006, 1.24, 0.040, 1.0), (-0.014, 0.004, 1.00, 0.026, 0.80),
                                  (-0.055, -0.010, 1.29, 0.034, 0.90), (0.112, 0.010, 1.24, 0.028, 0.80)):
        deep = lambda y, z: at(np.interp(z, (1.24, 1.34, 1.42, 1.48), (0.098, 0.092, 0.070, 0.056)) - 1.6 * y * y, y, z)
        sources += [(deep(y, 1.48), deep(y + lean * 0.5, 1.36), wide * 1.15 * s, k + 0.1), (deep(y + lean * 0.5, 1.36), deep(y + lean, low), wide * s, k)]
    sources += [(at(-0.02, 0.09, 1.50), at(l[0], l[1] + 0.02, l[2] + 0.02), 0.088 * s, 1.05), (at(-0.05, 0.10, 1.44), at(-0.12, 0.09, 1.20), 0.075 * s, 0.80),
                (at(r[0], r[1], r[2] + 0.03), at(-0.06, -0.12, 1.40), 0.045 * s, 0.55), (at(-0.12, 0.0, HEAD + 0.02), at(-0.13, -0.02, 1.50), 0.040 * s, 0.55)]
    # out of the wet floor it climbs up the hem: a film all round, and tongues that are high in some folds
    hem = lambda a, z: at(-0.105 + 0.02 * z + (0.285 - 0.13 * z) * np.cos(a), (0.335 - 0.12 * z) * np.sin(a), z)
    sources += [(hem(a, 0.0), hem(a + 0.55, 0.0), 0.075 * s, 0.42) for a in np.arange(0.45, 5.6, 0.55)]
    for a, high, wide, k in ((0.62, 0.20, 0.050, 0.80), (1.15, 0.50, 0.062, 0.85), (1.72, 0.13, 0.060, 0.70), (2.5, 0.34, 0.055, 0.75), (3.0, 0.16, 0.085, 0.85),
                             (3.8, 0.62, 0.055, 0.75), (4.3, 0.12, 0.060, 0.75), (5.0, 0.30, 0.070, 0.85), (5.7, 0.12, 0.045, 0.70)):
        sources += [(hem(a, 0.0), hem(a, high * 0.45), wide * s, k), (hem(a, high * 0.45), hem(a + 0.03, high), wide * 0.55 * s, k * 0.9)]
    sources += [(at(0.155, 0.06, 0.0), at(0.135, 0.05, 0.22), 0.042 * s, 0.70), (at(0.155, -0.09, 0.0), at(0.15, -0.10, 0.09), 0.050 * s, 0.75)]
    sources = [(np.array(a), np.array(b), reach, k) for a, b, reach, k in sources]
    return m, layers, colour, crust.Growth(sources, 120)


def limbs(m):
    s = m.s
    arm = lambda k: Limb("sleeve", m.shoulder * k, m.wrist * k, np.array([0, 0.743, 0.669]) * k, (448, 192), (-0.12, 1.06))
    foot = lambda k: Limb("shoe", (0.02 * s, m.ankle[1] * k, 0.02 * s), (0.24 * s, m.ankle[1] * k * 1.2, 0.015 * s), (0, 0, 1), (64, 64))
    left, right = np.ones(3), np.array([1, -1, 1.0])
    return [Limb("torso", (-0.010, 0, 0.98 * s), (-0.010, 0, 1.50 * s), (1, 0, 0), (384, 512)), arm(left), arm(right),
            Limb("skirt", (-0.030 * s, 0, -0.01), (-0.030 * s, 0, 1.02 * s), (1, 0, 0), (576, 704), outside=True),
            Limb("hood", (-0.020 * s, 0, 1.48 * s), (-0.020 * s, 0, 1.87 * s), (1, 0, 0), (272, 320)), foot(1), foot(-1),
            Yoke("torso", 0.16 * s, -0.19 * s, 0.25 * s, 1.56 * s, (224, 320))]


def label(m, layers):
    """Which limb a point belongs to, in the order of limbs()."""
    s = m.s

    def f(p):
        z, q = p[:, 2] / s, both(p)
        out = np.zeros(len(p), int)
        out[z < 1.0], out[z > 1.50] = 3, 4
        out[(layers["shoe"](p) < 0.004) & (z < 0.12)] = 5
        t = (q - m.shoulder) @ m.arm_axis
        far = sdf.norm(q - m.shoulder - t[:, None] * m.arm_axis)
        out[(t > 0.02 * s) & (far < 0.085 * s) & (np.minimum(layers["glove"](p), layers["coat"](p)) < layers["cloak"](p)) & (q[:, 1] > 0.150 * s)] = 1
        return np.where(np.isin(out, (1, 5)) & (p[:, 1] < 0), out + 1, out)
    return f


def cloth_weights(w, v, f, m):
    """Cloak and coat hang from shoulders and hips and follow the legs that nobody sees softly, both sides together."""
    s, z = m.s, v[:, 2] / m.s
    t = (both(v) - m.shoulder) @ m.arm_axis
    far = sdf.norm(both(v) - m.shoulder - t[:, None] * m.arm_axis)
    on = spread(((z < WAIST) & ~((far < 0.075 * s) & (t > 0.18 * s))).astype(float)[:, None], f, len(v), 3)[:, 0] * smooth(WAIST + 0.02, WAIST - 0.10, z)
    down = np.clip((WAIST - z) / WAIST, 0, 1)
    side, low = smooth(-0.17, 0.17, v[:, 1]), smooth(0.42, 0.95, down)
    hip = 0.10 + 0.90 * smooth(0.62, 0.05, down)
    want = {"hips": hip, "thigh_l": (1 - hip) * side * (1 - low), "thigh_r": (1 - hip) * (1 - side) * (1 - low),
            "shin_l": (1 - hip) * side * low, "shin_r": (1 - hip) * (1 - side) * low}
    out = {k: x * (1 - on) + want.get(k, 0) * on for k, x in w.items()}
    head = smooth(1.52, 1.60, z) * (np.abs(v[:, 1]) < 0.16 * s)                                        # the hood goes with the head
    out = {k: x * (1 - head) for k, x in out.items()}
    out["head"] = out.get("head", 0) + head
    return out


def gloves(rig, growth):
    """Four parts as hands.build() gives them, in white kid leather with three stitched lines on the back."""
    parts, hand = hands.build(rig, GLOVE, HAND, 760), hands.Hand(rig, HAND)
    for side, pair in ((-1, parts[:2]), (1, parts[2:])):
        p = foe_hands.texels(hand, side)
        h, w = pair[0].tex.shape[:2]
        n = sdf.gradient(hand.shape, p, 0.0008)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        c = cloth(GLOVE, p, 44, 0.03) * (0.55 + 0.45 * sdf.occlusion(hand.shape, p, n, 0.022))[:, None]
        q = np.stack([(p - hand.o) @ k for k in (hand.u, hand.x)], 1) / hand.s
        if side < 0:
            lines = np.min([np.abs(q[:, 1] - y - 0.10 * y * q[:, 0] / 0.1) for y in (-0.016, 0.0, 0.016)], 0)
            c = c * (1 - 0.42 * smooth(0.0016, 0.0007, lines) * (q[:, 0] > 0.012) * (q[:, 0] < 0.082))[:, None]
        tex = np.clip(growth.paint(c, p), 0, 1).reshape(h, w, 3)
        for one, k in zip(pair, (1, -1)):
            at = one.v * np.array([1, k, 1.0])
            one.v = one.v + one.n * growth.height(at, growth.amount(at))[:, None]
            one.tex = tex
    return parts


def figure(stance, masks=masked_faces.NAMES):
    """(rig, parts of the body, parts of each mask)."""
    rig = Rig(HEIGHT, WIDE, ARMS)
    foe_hands.enlarge(rig, HAND)
    m, layers, colour_, growth = dress(rig)
    s = m.s
    grown = growth.grown(layers)
    for bare in ("dark", "shoe"):
        grown[bare] = layers[bare]
    colour = lambda layer, p, *more: colour_(layer, p, *more) if layer in ("dark", "shoe") else growth.paint(colour_(layer, p, *more), p) * 0.84
    pieces, v, f = body.build(grown, colour, limbs(m), label(m, layers), np.array((-0.44, -0.78, -0.01)) * s, np.array((0.32, 0.78, 1.90)) * s,
                              0.0076, 11500, loose=0.012)
    foe_lining.bake(pieces, grown, colour)
    w = cloth_weights(body_weights(rig, v, f), v, f, m)
    for p in pieces:
        p.weights = {k: x[p.ids] for k, x in w.items()}
    on_hands = foe_hands.growth(rig, HAND, 131, 0.36)
    palms = gloves(rig, on_hands)
    extra = []
    for k, (surfaces, where, many, wide, hang, long) in enumerate((([(v, f, w)], growth, 130, 0.027, 40, 0.085),
                                                                  ([(p.v, p.f, p.weights) for p in palms], foe_hands.mirrored(on_hands), 8, 0.010, 6, 0.026))):
        on = crust_pieces.Surface(rig, stance)
        for one in surfaces:
            on.add(*one)
        extra += [crust_pieces.flakes(on, where, many, wide, 140 + k), crust_pieces.stalactites(on, where, hang, long, 150 + k, 0.0014)]
    faces = {name: masked_faces.build(name, rig, stance, np.array((0.046, 0, HEAD * s))) for name in masks}
    return rig, palms + pieces + extra, faces


def write():
    import masked_anims
    rig, parts, faces = figure(masked_anims.STAND)
    joined, first = list(parts), {}
    for name, own in faces.items():
        first[name] = (len(joined), len(joined) + len(own))
        joined += own

    def ranges(_at, parts):
        starts = np.cumsum([0] + [p.f.size for p in parts])
        return {"masks": {n: {"indexStart": int(starts[a]), "indexCount": int(starts[b] - starts[a])} for n, (a, b) in first.items()}}
    charfile.write("guilty", rig, joined, masked_anims.build(rig), extra=ranges)


if __name__ == "__main__":
    write()
