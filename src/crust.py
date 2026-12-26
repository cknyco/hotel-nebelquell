"""Limescale and drowned skin: the look that all Steeped and Herr Glocke share.

Scale grows outwards from sources (shoulders, scalp, hands) and runs down from them. It is thick and stepped like a
spring terrace near its source and thins out to a powdery film. Its broken flakes and stalactites are in crust_pieces.py.
"""
import numpy as np

import sdf
from clothes import wrinkles
from heads import smooth
from sdf import value_noise

CHALK, BONE, VERDIGRIS, SKIN = (np.array(c) for c in
                                ((0.88, 0.865, 0.81), (0.69, 0.635, 0.53), (0.17, 0.285, 0.24), (0.50, 0.53, 0.485)))
TURNED = np.array(((0.80, -0.60, 0), (0.60, 0.80, 0), (0, 0, 1.0)))


def remember(f):
    """Keeps the last answer. Unlike sdf.remember it notices when the caller has moved the same points."""
    last = [None, None, None]

    def g(p):
        mark = p.sum()
        if last[0] is not p or last[1] != mark:
            last[:] = p, mark, f(p)
        return last[2]
    return g


class Growth:
    """Where scale has grown. Sources are (from, to, reach in metres, strength); seed changes the pattern, step is the
    height of one terrace in metres."""

    def __init__(self, sources, seed, step=0.0031):
        self.sources, self.seed, self.step = sources, seed, step

    def amount(self, p):
        """0 bare, up to 0.25 a film, 1 thick."""
        near = np.zeros(len(p))
        for a, b, reach, strength in self.sources:
            near = np.maximum(near, strength * (1 - sdf.norm(sdf.along(p, a, b)[1]) / reach))
        out = np.zeros(len(p))
        some = np.flatnonzero(near > 0.0)
        q, k = p[some], self.seed
        rough = (0.46 * value_noise(q * [1, 1, 0.28], 0.050, k) + 0.24 * value_noise(q * [1, 1, 0.5], 0.021, k + 1)
                 + 0.34 * value_noise(q, 0.15, k + 2))        # tongues that run downwards
        out[some] = np.clip(near[some] * 1.25 + rough * 0.42 - 0.24, 0, 1) * smooth(0, 0.12, near[some])
        return out

    def level(self, p, a):
        """Terraces as a number whose whole part counts the steps."""
        return a * 7 + 0.85 * value_noise(p * [1, 1, 1.5], 0.034, self.seed + 3) + 0.35 * value_noise(p, 0.012, self.seed + 4)

    def height(self, p, a):
        """Thickness in metres: flat steps with a raised lip and a sharp edge."""
        some = np.flatnonzero(a > 0.10)
        out = np.zeros(len(p))
        up = np.maximum(self.level(p[some], a[some]), 0)
        part = up % 1
        out[some] = self.step * (np.floor(up) + smooth(0, 0.16, part) + 0.35 * np.exp(-((part - 0.16) / 0.12) ** 2)
                            ) * smooth(0.10, 0.22, a[some]) * smooth(0.004, 0.030, p[some, 2])       # none under the soles
        return out

    def grown(self, layers):
        """The same layers, all thicker by the scale that sits on them."""
        layers = {k: remember(f) for k, f in layers.items()}

        @remember
        def thick(p):
            d = np.minimum.reduce([f(p) for f in layers.values()])
            out = np.zeros(len(p))
            near = np.flatnonzero(np.abs(d) < 0.035)
            out[near] = self.height(p[near], self.amount(p[near]))
            return out
        return {k: (lambda p, f=f: f(p) - thick(p)) for k, f in layers.items()}

    def paint(self, c, p, more=0.0):
        """Lays the scale over the colours c of the surface points p."""
        more = np.broadcast_to(more, len(p))
        a = np.clip(self.amount(p) + more, 0, 1)
        some = np.flatnonzero(a > 0.02)
        out = np.array(np.broadcast_to(c, p.shape), float)
        if not len(some):
            return out
        q, a, k = p[some], a[some], self.seed
        up = self.level(q, a)
        part = up % 1
        higher = q + (0, 0, 0.004)
        above = self.level(higher, np.clip(self.amount(higher) + more[some], 0, 1))
        faces_down = smooth(-0.15, 0.25, above - up)          # which side of a step this is
        edge = smooth(0.34, 0.02, part)
        near, second, own = shards(q * [1, 1, 1.35], 0.020, k)
        broken = smooth(-0.35, 0.45, value_noise(q, 0.040, k + 9))
        crack = smooth(0.075, 0.015, second - near) * smooth(0.32, 0.60, a) * broken * 0.6
        warm = np.clip(0.42 + 0.55 * value_noise(q, 0.06, k + 5) - 0.25 * a, 0, 1)
        lime = CHALK + (BONE - CHALK) * warm[:, None]
        lime = lime * (0.80 + 0.24 * own + 0.06 * value_noise(q, 0.0035, k + 6))[:, None]
        lime = lime * (1 - edge * (0.52 * faces_down - 0.16 * (1 - faces_down)))[:, None]
        rings = 0.5 + 0.5 * np.sin(part * 25)                 # yearly layers on the steps
        lime = lime * (1 - 0.07 * rings)[:, None]
        green = np.clip(crack + 0.55 * edge * faces_down + 0.40 * smooth(0.35, 0.8, value_noise(q, 0.045, k + 7)), 0, 0.9)
        lime = lime + (VERDIGRIS * (0.75 + 0.5 * own)[:, None] - lime) * green[:, None]
        grains = 0.5 + 0.5 * value_noise(q, 0.0042, k + 8)
        lime = lime * (0.60 + 0.40 * smooth(0.08, 0.50, a))[:, None]                      # a thin film shows the wet cloth beneath
        cover = smooth(0.02, 0.26, a) * 0.32 + 0.68 * smooth(0.11, 0.18, a + 0.22 * (grains - 0.55))
        out[some] += (lime - out[some]) * cover[:, None]
        return out


def shards(p, size, seed=0):
    """Broken plates: distance to the nearest and second nearest of scattered points, and a value 0..1 for each plate."""
    q = np.asarray(p, float) / size + 100.0
    i = np.floor(q).astype(np.int64)
    first, second, own = np.full(len(q), 9.0), np.full(len(q), 9.0), np.zeros(len(q))
    for d in np.ndindex(3, 3, 3):
        c = i + np.array(d) - 1
        h = c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ seed * 2654435761
        h = (h ^ (h >> 13)) * 1274126177
        r = sdf.norm(q - c - np.stack([(h >> s & 0x3FF) / 1023 for s in (0, 8, 17)], 1))
        closer = r < first
        second = np.where(closer, first, np.minimum(second, r))
        own = np.where(closer, (h >> 5 & 0xFF) / 255, own)
        first = np.where(closer, r, first)
    return first, second, own


def drowned_skin(p, seed=0, tone=1.0):
    """Skin after years in mineral water: grey-green, blotched, with faint veins deep under it."""
    blotch = value_noise(p, 0.055, seed)
    c = SKIN * tone * (1 + 0.13 * blotch + 0.07 * value_noise(p, 0.016, seed + 2) + 0.04 * value_noise(p, 0.004, seed + 3))[:, None]
    c = c + (np.array((0.36, 0.33, 0.40)) * tone - c) * (0.45 * smooth(0.15, 0.8, value_noise(p, 0.085, seed + 4)))[:, None]
    bend = p + 0.010 * np.stack([value_noise(p, 0.03, seed + j) for j in (6, 7, 8)], 1)
    line = np.abs(value_noise(bend, 0.070, seed + 5) + 0.35 * value_noise(bend, 0.028, seed + 9))
    vein = smooth(0.050, 0.008, line) * smooth(-0.1, 0.5, value_noise(p, 0.12, seed + 10))
    return c + (np.array((0.17, 0.29, 0.28)) - c) * (0.42 * vein)[:, None]


def creased(c, p, seed=0, size=0.036, deep=0.30, lean=(0.30, 0.25, 0.92)):
    """Small wet folds, gathered in places, as painted light from above and shade beneath."""
    lean = np.asarray(lean)
    ridge = lambda q: (1 - np.abs(wrinkles(q, lean, size, 3.0, seed))) ** 2 + 0.5 * (1 - np.abs(wrinkles(q, lean * [-1, 1, 1], size * 0.6, 2.6, seed + 1))) ** 2
    light = np.clip((ridge(p) - ridge(p + (0, 0, 0.004))) * 2.4, -1, 1)
    return c * (1 + deep * light * smooth(-0.45, 0.35, value_noise(p, 0.11, seed + 2)))[:, None]


def soaked(c, p, seed=0, low=0.0, high=1.0):
    """Wet cloth: dark, with runs of water down it, and darkest towards its lower edge (between heights low and high)."""
    bent = p @ TURNED + 0.018 * np.stack([value_noise(p, 0.07, seed + j) for j in (4, 5, 6)], 1)   # no lattice may show in cloth
    runs = value_noise(bent * [1, 1, 0.12], 0.030, seed)
    deep = 0.67 + 0.11 * runs + 0.10 * value_noise(bent, 0.11, seed + 1) - 0.20 * smooth(high, low, p[:, 2])
    salt = smooth(0.45, 0.85, value_noise(bent * [1, 1, 0.4], 0.075, seed + 2) + 0.25 * value_noise(p, 0.012, seed + 3))
    c = c * deep[:, None]
    return c + (BONE * 0.62 - c) * (0.22 * salt)[:, None]
