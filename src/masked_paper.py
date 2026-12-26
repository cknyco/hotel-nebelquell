"""What the masks of the guilty one share: old papier-mâché, its varnish and its crust, ears and feathers. The masks themselves are
in masked_faces.py.

Sculpted as distance shapes in millimetres round a point between the eyes: x forward, y to the wearer's left, z up.
"""
import numpy as np

import body
import crust
import foe_lining
from clothes import both
from heads import smooth
from outfits import rgb
from sdf import blend, carve, ellipsoid, turn, value_noise

SIZE = 1.25                                                   # of the masks, against a head
PAPER, GOLD, INK, ROSE = rgb(0.86, 0.82, 0.73), rgb(0.70, 0.52, 0.22), rgb(0.07, 0.065, 0.075), rgb(0.74, 0.47, 0.42)


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def leaf(q, a, b, wide, thick, face=(1, 0, 0), full=0.45, sharp=False):
    """Flat ear or feather from a to b, broadest at the share `full` of its length. Returns distance, the place along it 0..1
    and across it -1..1."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = unit(b - a)
    n = unit(np.asarray(face, float) - u * (np.asarray(face, float) @ u))
    r, long = q - a, np.linalg.norm(b - a)
    t = np.clip(r @ u / long, 0, 1)
    low, up = 0.30 + 0.70 * (1 - (1 - t / full) ** 2), np.clip((t - full) / (1 - full), 0, 1)
    w = wide * np.sqrt(np.clip(np.where(t < full, low, (1 - up) ** 1.7 if sharp else 1 - up ** 2.2), 0.004, 1))
    x = (r @ np.cross(n, u)) / w
    d = (np.hypot(x, (r @ n) / thick) - 1) * np.minimum(w, thick)
    return np.maximum(d, np.maximum(-r @ u, r @ u - long)), t, x


def eyes(d, q, at, size, tilt, rim=7.0):
    """Cuts the holes for the eyes, with a raised rim. The holes go deep, and nothing shows in them."""
    at = np.asarray(at, float)
    e = turn(q, at, (1, 0, 0), tilt)
    d = blend(d, ellipsoid(e, at - (12, 0, 0), np.asarray(size) + (0, rim, rim)), 7)
    hole = ellipsoid(e, at + (12, 0, 0), (28, *size[1:]))
    return carve(d, hole, 2.5), hole


def plumage(q, size=13.0):
    """Small feathers that lie over each other like tiles: brightness 0..1, darkest under the edge of the next."""
    u, v = np.arctan2(q[:, 1], q[:, 0] + 45) * 78 / size, -q[:, 2] / size + 40
    row = np.floor(v)
    out = np.zeros(len(q))
    for r in (row, row - 1):                                  # the upper row lies on top
        x, y = (u + 0.5 * (r % 2)) % 1 - 0.5, (v - r) / 1.75
        edge = 1 - np.hypot(x / 0.62, y)
        out = np.where(edge > 0, smooth(0.0, 0.30, edge) * (0.55 + 0.45 * y) * (1 - 0.35 * smooth(0.05, 0.0, np.abs(x))), out)
    return out


def aged(c, q, n):
    """Sixty years under the water and in the smoke, the same for all: the colour has sunk into the plaster like into old velvet, the
    varnish has burst, whole flakes are gone, soot lies on what looks up, and the lime has left its lines."""
    grey = c.mean(1, keepdims=True)
    c = (grey + (c - grey) * 0.92) * 0.92
    w = q @ crust.TURNED
    broad, fine = value_noise(w, 47.0, 12), value_noise(w, 5.0, 13)
    c = c * (0.90 + 0.26 * broad + 0.12 * fine + 0.05 * value_noise(w, 1.7, 14))[:, None]                           # the nap, rubbed one way and the other
    near, second, own = crust.shards(q * (1, 1, 1.2), 17.0, 7)
    gap, gone = second - near, 0.62 * own + 0.55 * value_noise(w, 38.0, 9) + 0.16 * value_noise(w, 7.0, 10)          # plate by plate
    bare = smooth(0.66, 0.70, gone - 0.10 * smooth(0.10, 0.0, gap))
    plaster = PAPER * 0.66 * (0.86 + 0.16 * value_noise(w, 11.0, 15) + 0.10 * fine)[:, None]
    lip = smooth(0.57, 0.66, gone) * (1 - bare)                                                                     # the colour stands up round the hole
    c = c * (1 + 0.35 * lip)[:, None]
    c = c + (plaster - c) * bare[:, None]
    c = c * (1 - 0.50 * smooth(0.64, 0.68, gone) * smooth(0.74, 0.69, gone))[:, None]
    small = crust.shards(q * (1, 1, 1.1), 6.5, 8)
    c = c * (1 - 0.72 * smooth(0.085, 0.015, gap) * smooth(-0.55, 0.1, broad))[:, None]
    c = c * (1 - 0.42 * smooth(0.10, 0.02, small[1] - small[0]) * smooth(-0.05, 0.45, value_noise(w, 29.0, 16)))[:, None]
    soot = np.clip(0.55 * smooth(0.10, 0.85, n[:, 2]) + 0.55 * smooth(0.0, 0.6, value_noise(w * (1, 1, 0.45), 33.0, 17)), 0, 1)
    c = c * (1 - 0.40 * soot)[:, None]
    tide = q[:, 2] + 9 * value_noise(q, 45.0, 18)
    line = np.max([np.exp(-((tide - z) / 1.6) ** 2) * k for z, k in ((-62, 1.0), (-47, 0.6), (22, 0.5))], 0) + 0.45 * smooth(-40, -120, tide)
    dust = line * smooth(-0.35, 0.35, value_noise(w, 15.0, 19) + 0.6 * fine)
    return np.clip(c + (crust.CHALK * 0.80 - c) * (0.45 * dust)[:, None], 0, 1)


class Mask:
    """What the masks share: the shell of the face, the paint and its cracks, the crust."""
    tiles = ()                                                # more limbs than the face: a, b, zero, size, test of a point
    low, high = (-60, -100, -140), (125, 100, 140)
    count = 2800
    egg = (10, 0, -6), (56, 68, 104)
    crusts = ()                                               # sources beside those along the rim
    lost = ()                                                 # what has broken off ears and feathers, each side by itself: middle, size

    def shell(self, q):
        return ellipsoid(q, *self.egg)

    def shape(self, q0):
        """Distance to the mask, and to its eye holes."""
        q = both(q0)
        dent = 1.3 * value_noise(q0, 34.0, 23) + 0.7 * value_noise(q0, 15.0, 24)
        d, hole = self.eye(self.front(q, q0) + dent, q)
        back = self.behind(q, q0)
        for middle, size in self.lost:
            back = np.maximum(back, 3.5 * value_noise(q0, 7.0, 25) - ellipsoid(q0, middle, size))
        return np.minimum(np.maximum(d, -4 - q[:, 0]), back), hole

    def behind(self, q, q0):
        """What stands up behind the rim: ears and feathers."""
        return np.full(len(q), 99.0)

    def colour(self, q0, n):
        q = both(q0)
        c = aged(self.paint(q, q0, n), q0, n)
        hole = self.shape(q0)[1]
        under = np.maximum(-16 - q[:, 2], 0)                                                                        # below the eyes, where the water ran out
        run = smooth(0.05, 0.45, value_noise(q0 * (0.15, 1, 0.10), 5.0, 21)) * np.exp(-((q[:, 1] - 36) / 15) ** 2) * smooth(0, 7, under) * smooth(95, 25, under)
        c = c * (1 - 0.62 * run * (q[:, 0] > 14))[:, None]
        c = c * (1 - 0.66 * np.exp(-np.maximum(hole, 0) / 8))[:, None]
        worn = smooth(-0.35, 0.25, value_noise(q0, 9.0, 22))
        c = c + (GOLD * 0.62 - c) * (0.75 * worn * smooth(4.2, 3.0, hole) * smooth(0.6, 1.4, hole))[:, None]        # what is left of a gilded line round each eye
        return np.where(hole[:, None] < 1.0, 0.012, c)

    def sources(self):
        rim = [((26, 60, -38), (30, 46, -84), 25, 0.95), ((30, 46, -84), (44, 8, -108), 30, 1.05), ((26, -60, -30), (30, -44, -88), 23, 0.85),
               ((30, -44, -88), (44, 8, -108), 27, 0.95), ((22, 60, 42), (24, 66, -38), 21, 0.90), ((30, 26, 90), (22, 60, 42), 23, 0.95),
               ((22, -62, 30), (30, -20, 92), 17, 0.70)]
        return rim + list(self.crusts)


def sculpt(mask, name, middle, seed):
    """Painted parts of one mask, the mesh they come from, and its crust. `middle` is the point between the eyes in model space."""
    k = SIZE / 1000
    world, local = lambda q: np.asarray(q, float) * k + middle, lambda p: (p - middle) / k
    growth = crust.Growth([(world(a), world(b), r * k, s) for a, b, r, s in mask.sources()], seed, 0.0021)
    layers = growth.grown({"mask": lambda p: mask.shape(local(p))[0] * k})
    colour = lambda _layer, p, n, *more: growth.paint(mask.colour(local(p), n), p)
    limbs = [body.Limb("face", world((14, 0, -128)), world((14, 0, 116)), (1, 0, 0), (256, 224))]
    limbs += [body.Limb(name, world(a), world(b), zero, size, (-0.04, 1.04)) for a, b, zero, size, _ in mask.tiles]

    def label(p):
        q, out = local(p), np.zeros(len(p), int)
        for i, (*_, test) in enumerate(mask.tiles):
            out[test(q)] = i + 1
        return out
    parts, v, f = body.build(layers, colour, limbs, label, world(mask.low), world(mask.high), 0.0027, mask.count, loose=0.007)
    foe_lining.bake(parts, layers, colour)
    if getattr(mask, "more", None):
        extra = mask.more()
        extra.v = world(extra.v)
        parts.append(extra)
    return parts, (v, f), growth
