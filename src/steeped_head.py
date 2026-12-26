"""Heads of the Steeped: gaunt or swollen, with sunken eyes, a jaw that hangs open and limescale over the scalp.

Sculpted as distance shapes in millimetres round a point between the ears at the height of the eyes; x forward.
"""
import numpy as np

import body
import crust
import foe_lining
import steeped_hair
import steeped_mouth
from clothes import both
from heads import smooth
from parts import Part, grid_faces
from sdf import along, blend, capsule, carve, ellipsoid, turn, value_noise

EYE = np.array((65.0, 31.0, -1.0))                            # middle of the left eyeball
BALL = 13.5
MOUTH = np.array((74.0, 0.0, -80.0))
FACES = {   # lean 0..1.4 hollow cheeks, bulk in mm, gape of the mouth, slide of the jaw to his left, droop of one side
    "steeped_a": dict(lean=1.25, bulk=-2.0, gape=1.15, slide=5.0, droop=3.5, nose=1.0, hair=((0.30, 0.27, 0.22), 130, 0.235)),
    "steeped_b": dict(lean=1.0, bulk=0.0, gape=0.95, slide=-7.0, droop=-4.0, nose=0.85, hair=((0.12, 0.105, 0.09), 90, 0.080)),
    "steeped_c": dict(lean=0.25, bulk=6.0, gape=1.0, slide=3.0, droop=3.0, nose=1.2, hair=((0.35, 0.33, 0.28), 22, 0.17)),
}


class Tears(crust.Growth):
    """Narrow runs of lime on the face. They are seen from the front, so depth hardly counts for their width."""

    def amount(self, p):
        flat = np.array((0.30, 1, 1))
        near = np.zeros(len(p))
        for a, b, reach, strength in self.sources:
            near = np.maximum(near, strength * (1 - np.linalg.norm(along(p * flat, a * flat, b * flat)[1], axis=1) / reach))
        near = near * (p[:, 0] > min(a[0] for a, *_ in self.sources) - 0.03)                 # not through to the back of the head
        return np.clip(near * (1.25 + 0.55 * value_noise(p * [1, 1, 0.5], 0.009, self.seed)), 0, 1)


class Head:
    def __init__(self, name, middle):
        self.k, self.middle = FACES[name], np.asarray(middle, float)
        k = self.k
        self.seed = 200 + 10 * list(FACES).index(name)
        self.gape = MOUTH + (0, k["slide"] * 0.6, 0), np.array((46, 21, 17.5 * k["gape"]))
        spots = lambda *pts: [self.world(p) for p in pts]
        side = np.sign(k["slide"])                            # the scale has taken one side of the skull more than the other
        a, b, c, d = spots((-30, side * 28, 96), (38, side * 30, 66), (-60, -side * 26, 74), (-52, side * 58, 10))
        self.scale = crust.Growth([(a, b, 0.052, 1.05), (a, c, 0.050, 0.95), (a, d, 0.040, 0.8)], self.seed, 0.0016)
        tears = []
        for m in (1, -1):
            way = spots((82, m * 26, -7), (86, m * 28, -30), (81, m * 33, -58), (70, m * 35, -88), (62, m * 37, -116), (74, m * 41, -8), (62, m * 46, -52))
            tears += [(way[i], way[j], reach, strength) for i, j, reach, strength in
                      ((0, 1, 0.0050, 1.0), (1, 2, 0.0044, 1.0), (2, 3, 0.0038, 0.9), (3, 4, 0.0032, 0.8), (5, 6, 0.0036, 0.8))]
        chin = (*spots((78, k["slide"], -124), (66, k["slide"], -128)), 0.012, 0.6)
        self.tears = Tears(tears + [chin], self.seed + 5, 0.00025)

    def world(self, p):
        return np.asarray(p, float) / 1000 + self.middle

    def local(self, p):
        """Millimetres, with one half of the face sagging and the jaw pushed aside."""
        k, q = self.k, (p - self.middle) * 1000
        low = smooth(-55, -100, q[:, 2]) * smooth(-175, -130, q[:, 2])
        front = smooth(-20, 40, q[:, 0])
        return q - np.stack([0 * low, k["slide"] * low, 0 * low], 1) + np.stack(
            [0 * low, 0 * low, k["droop"] * smooth(5, 30, q[:, 1]) * front], 1)

    def shape(self, p):
        """Distance to the bare head and neck."""
        k, q0 = self.k, self.local(p)
        q, lean, bulk = both(q0), k["lean"], k["bulk"]
        d = ellipsoid(q, (-10, 0, 26), (88, 69, 82))
        d = blend(d, ellipsoid(q, (28, 0, -28), (52, 49 + bulk, 72)), 22)
        d = blend(d, ellipsoid(q, (62, 0, -54), (32, 31, 24)), 14)
        d = blend(d, capsule(q, (74, 8, 15), (62, 44, 10), 9.5, 9), 9)                    # brow
        d = blend(d, ellipsoid(q, (55, 42 + bulk * 0.4, -24), (20, 16, 10)), 16)        # cheekbone
        chin, drop = np.array((64, 0, -113)), 10 * (k["gape"] - 1)
        chin = chin - (0, 0, drop)
        d = blend(d, capsule(q, (-4, 55 + bulk, -58), (30, 40 + bulk, -100 - drop), 11, 12), 14)
        d = blend(d, capsule(q, (30, 40 + bulk, -100 - drop), chin + (0, 9, 0), 12, 12.5), 11)
        d = blend(d, ellipsoid(q, chin + (6, 0, 0), (15, 17, 13)), 8)
        d = blend(d, ellipsoid(q, (44, 0, -80), (39, 35 + bulk * 0.6, 32)), 16)            # flesh round the mouth
        neck = capsule(q0, (-14, 0, -50), (-30, 0, -205), 50 + bulk, 53 + bulk * 1.6)
        cords = capsule(q, (0, 34, -72), (8, 13, -190), 6.5, 7.5)
        d = blend(d, blend(neck, cords, 9), 16)
        if bulk > 3:                                          # swollen: a double chin and jowls
            d = blend(d, ellipsoid(q, (26, 0, -128), (42, 44, 22)), 20)
            d = blend(d, ellipsoid(q, (40, 40, -86), (24, 18, 26)), 14)
        d = carve(d, ellipsoid(q, (48, 63 + bulk, -60), (27, 13 + 3.2 * lean, 24)), 15)      # cheeks
        d = carve(d, ellipsoid(q, (34, 78 + bulk, 20), (34, 13 + 3 * lean, 26)), 12)      # temples
        d = carve(d, ellipsoid(q, EYE + (18, 0, -2), (19, 20, 14.5)), 7)                  # sockets
        lids = ellipsoid(q, EYE, (BALL + 3.0, BALL + 4.0, BALL + 2.4))
        d = blend(d, lids, 6)
        slot = np.hypot((q[:, 1] - EYE[1]) / 12.5, (q[:, 2] - EYE[2] + 1.0 + 0.10 * (q[:, 1] - EYE[1])) / 5.2) - 1
        d = carve(d, np.maximum(slot * 5.0, EYE[0] - 3 - q[:, 0]), 1.6)
        n = k["nose"]
        nose = capsule(q0, (80, 0, 6), (99, 0, -31), 7.0, 7.5 * n)
        nose = blend(nose, ellipsoid(q0, (97, 0, -36), (10, 8.5 * n, 7.5)), 5)
        nose = blend(nose, ellipsoid(q, (87, 9.5 * n, -39), (11, 6.5 * n, 6.5)), 4)
        d = blend(d, nose, 6)
        d = carve(d, ellipsoid(q, (93, 5.8 * n, -45), (7, 3.4 * n, 6)), 2)                # nostrils
        c, r = self.gape
        c = c - (0, c[1], 0)
        d = blend(d, ellipsoid(q0, c + (8, 0, 0), r * [0.42, 1.24, 1.30]), 7)             # lips
        d = carve(d, ellipsoid(q0, c, r), 4)
        ear = turn(q, np.array((-8, 70, -10)), (0, 0, 1), 24)
        ear = turn(ear, np.array((-8, 70, -10)), (0, 1, 0), -14)
        shell = blend(ellipsoid(ear, (-8, 72, -4), (17, 6.0, 25)), ellipsoid(ear, (-3, 71, -28), (9, 5.5, 11)), 6)
        shell = carve(shell, ellipsoid(ear, (-4, 78, -7), (10, 6.5, 17)), 3)
        d = blend(d, shell, 5)
        folds = 0.9 * value_noise(p * [1, 1, 0.6], 0.024, self.seed) + 0.5 * value_noise(p * [1, 1, 1.8], 0.010, self.seed + 1)
        return (d - folds * (1 + 0.6 * smooth(-40, -90, q[:, 2]))) / 1000

    def grown(self, p):
        """The head with its scale."""
        d = self.shape(p)
        near = np.flatnonzero(np.abs(d) < 0.02)
        q = p[near]
        d[near] -= np.maximum(self.scale.height(q, self.scale.amount(q)), self.tears.height(q, self.tears.amount(q)))
        return d

    def colour(self, _name, p, n, limb, t, g):
        q0 = self.local(p)
        q, bulk = both(q0), self.k["bulk"]
        c = crust.drowned_skin(p, self.seed + 20, 1.04)
        dark = lambda c, mask, tone: c + (np.array(tone) - c) * mask[:, None]
        front = smooth(20, 50, q[:, 0])
        e = q - EYE
        socket = np.exp(-((e[:, 1] / 19) ** 2 + ((e[:, 2] - 1) / 14.5) ** 2) ** 1.5) * front
        c = dark(c, 0.55 * np.exp(-((e[:, 1] / 27) ** 2 + ((e[:, 2] + 4) / 21) ** 2)) * front, (0.30, 0.25, 0.30))
        c = dark(c, 0.93 * socket, (0.055, 0.060, 0.070))
        lid = np.abs(np.hypot(e[:, 1] / 12.5, (e[:, 2] + 0.5) / 5.6) - 1.08) < 0.13
        c = dark(c, 0.6 * (lid & (front > 0.5)), (0.42, 0.40, 0.38))
        c = dark(c, 0.55 * np.exp(-(((q[:, 1] - 48 - bulk) / 16) ** 2 + ((q[:, 2] + 60) / 20) ** 2)) * smooth(-10, 30, q[:, 0]), (0.16, 0.19, 0.19))
        m, r = self.gape
        inside = ellipsoid(q0, m - (0, m[1], 0), r)
        c = dark(c, 0.85 * smooth(9, 1, inside) * front, (0.165, 0.150, 0.185))              # bloodless lips
        inward = ((m - (0, m[1], 0) - q0) / r * n).sum(1) / np.maximum(np.linalg.norm((m - (0, m[1], 0) - q0) / r, axis=1), 1e-6)
        deep = smooth(8.0, 3.0, np.abs(inside)) * smooth(-0.30, 0.10, inward) * front
        wet = np.array((0.17, 0.125, 0.135)) * (1.0 - 0.93 * smooth(80, 48, q[:, 0]))[:, None] + 0.004
        c = c + (wet - c) * np.clip(deep * 1.2, 0, 1)[:, None]
        nostril = np.exp(-(((q[:, 1] - 6) / 4.2) ** 2 + ((q[:, 2] + 46) / 4) ** 2)) * smooth(84, 90, q[:, 0])
        c = dark(c, 0.9 * nostril, (0.03, 0.03, 0.035))
        c = dark(c, 0.5 * np.exp(-(((q[:, 0] + 4) / 9) ** 2 + ((q[:, 2] + 7) / 15) ** 2)) * smooth(64, 70, q[:, 1]), (0.12, 0.13, 0.13))
        if self.k["hair"]:
            c = steeped_hair.scalp(c, q0, p, self.k["hair"], self.seed)
        return self.weep(self.scale.paint(c, p), p)

    def weep(self, c, p):
        """Tears that have dried to thin chalky runs, each with a wet dark border."""
        a = self.tears.amount(p)
        run, wet = smooth(0.12, 0.62, a), smooth(0.0, 0.15, a)
        chalk = crust.CHALK * (0.90 + 0.10 * value_noise(p * [1, 1, 0.3], 0.004, self.seed + 6))[:, None]
        c = c * (1 - 0.28 * wet * (1 - run))[:, None]
        return c + (chalk - c) * (0.86 * run)[:, None]


def eyeballs(head):
    """Clouded eyes: the pupil is only a grey shadow under the milk."""
    rings, segs = 6, 16
    a = np.linspace(0, np.radians(78), rings)[:, None]
    b = np.arange(segs)[None] / segs * 2 * np.pi
    d = np.stack(np.broadcast_arrays(np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)), -1).reshape(-1, 3)
    yy, xx = (np.mgrid[0:96, 0:96] + 0.5) / 48 - 1
    out = []
    for m, look in ((1, (0.05, 0.10)), (-1, (-0.16, -0.04))):                              # they do not look the same way
        r = np.hypot(xx - look[0], yy - look[1])
        cloud = 0.5 + 0.5 * np.sin(5 * xx + 3 * np.sin(4 * yy + m)) * np.cos(6 * yy + 2 * xx)
        milk = np.array((0.70, 0.74, 0.69)) * (0.86 + 0.14 * cloud)[..., None]
        milk = milk + (np.array((0.42, 0.52, 0.50)) - milk) * (0.28 * np.exp(-((r - 0.42) / 0.12) ** 2))[..., None]
        milk = milk + (np.array((0.30, 0.37, 0.37)) - milk) * (0.42 * smooth(0.30, 0.08, r))[..., None]
        milk = milk * (1 - 0.70 * smooth(0.05, -0.45, yy) - 0.35 * smooth(0.55, 1.0, np.abs(xx)))[..., None]
        glint = smooth(0.10, 0.05, np.hypot(xx - 0.12, yy + 0.13))[..., None]
        droop = head.k["droop"] if m > 0 else 0
        at = head.world(EYE * [1, m, 1] - (0, 0, droop))
        uv = np.stack([d[:, 1], -d[:, 2]], 1) * 0.5 + 0.5
        out.append(Part("eye", d * BALL / 1000 + at, grid_faces(rings, segs, wrap=True), uv, np.clip(milk + glint, 0, 1)))
    return out


def weights(head, v):
    """Head, jaw, neck and chest by place."""
    q = head.local(v)
    under = smooth(-74, -88, q[:, 2]) * smooth(-30, 25, q[:, 0] + 0.35 * (q[:, 2] + 100))   # below the mouth, before the ears
    corner = smooth(20, 30, np.abs(q[:, 1])) * smooth(-60, -112, q[:, 2])
    jaw = under * (1 - corner) + np.minimum(under, corner)
    throat = smooth(-112, -165, q[:, 2] + 0.45 * np.clip(q[:, 0], 0, 90)) * smooth(74, 40, q[:, 0])
    neck = np.maximum(throat, smooth(-60, -140, q[:, 2]) * smooth(20, -10, q[:, 0]))
    low = smooth(-150, -200, q[:, 2])
    jaw = jaw * (1 - neck)
    return {"jaw": jaw, "neck": neck * (1 - 0.6 * low), "chest": neck * 0.6 * low, "head": 1 - neck - jaw}


def build(name, rig, eyes_z):
    """(parts, surfaces) of the head. Surfaces are (vertices, faces, weights, growth) on which scale can sit."""
    middle = np.array((0.012, 0, eyes_z))
    head = Head(name, middle)
    low, high = head.world((0, 0, -185)), head.world((0, 0, 118))
    layers = {"skin": head.grown}
    limbs = [body.Limb("face", low, high, (1, 0, 0), (560, 624)), body.Yoke("face", middle[0] + 0.10, middle[0] - 0.11, 0.085, high[2] + 0.02, (224, 192))]
    label = lambda p: np.zeros(len(p), int)
    parts, v, f = body.build(layers, head.colour, limbs, label, head.world((-112, -98, -198)), head.world((122, 98, 132)),
                             0.0026, 5400, loose=0.011)
    foe_lining.bake(parts, layers, head.colour)
    w = weights(head, v)
    for p in parts:
        p.weights = {k: x[p.ids] for k, x in w.items()}
    for e in eyeballs(head):
        e.weights = {"head": np.ones(len(e.v))}
        parts.append(e)
    parts += steeped_mouth.build(head)
    if head.k["hair"]:
        parts.append(steeped_hair.build(head))
    return parts, [(v, f, w, head.scale), (v, f, w, head.tears)]
