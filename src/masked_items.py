"""Models of "The Night of the Masks" for items3d.py, one function each: the hare mask that is lent to guests, the key of the
bell tower, and the things that only lie or stand in a room: a black slip, the guest book, Herr Glocke's bell.

They lie on z = 0. MODELS, THINGS and LOOK are what items3d.py needs; THINGS have no picture for the pockets.
"""
import numpy as np

import glocke_bell
import images
import masked_faces
import masked_paper
import sdf
from clothes import both
from parts import grid_faces, tube
from provisions3d import rounded
from shapes3d import block, label, lathe, loop, material, plate, rod

IRON = material((0.40, 0.36, 0.32), 0.18, 0.10, 0.6, seed=41)
STRING = material((0.62, 0.52, 0.36), 0.12, 0.25, seed=43)
BLACK = material((0.055, 0.055, 0.065), 0.10, seed=44)
SILVER = material((0.76, 0.78, 0.82), 0.06, 0.05, 0.3, seed=45)
LEATHER = material((0.30, 0.105, 0.09), 0.18, 0.0, 0.15, seed=46)
EDGES = material((0.78, 0.72, 0.60), 0.04, 0.35, seed=47)
BRASS = material((0.70, 0.52, 0.22), 0.12, 0.0, 0.4, seed=48)
INK = (0.13, 0.13, 0.16)


class Lent(masked_faces.Hare):
    """The mask that the hotel lends: the same hare with shorter ears, cleaner, without crust, and somebody has sat on one ear."""
    count, low, high = 2600, (-60, -170, -140), (170, 130, 350)
    tiles = masked_faces.Hare.tiles[:1]

    def sources(self):
        return []

    def ears(self, q, q0):
        whole, q = super().ears, np.column_stack([q[:, :2], q[:, 2] + 0.35 * np.maximum(q[:, 2] - 88, 0)])
        d, t, cup = whole(q, q0)
        fallen = sdf.turn(q, np.array((-4, 66, 236)), (0, 1, 0.12), 118)                     # the upper half hangs forward
        d2, _, cup2 = whole(fallen, q0)
        low, high, bent = np.maximum(d, q[:, 2] - 238), np.maximum(d2, 234 - fallen[:, 2]), q0[:, 1] < 0
        return np.where(bent, np.minimum(low, high), d), t, np.where(bent & (high < low), cup2, cup)

    def colour(self, q0, n):
        """It lay in a safe: dusty, not drowned."""
        old, new = super().colour(q0, n), self.paint(both(q0), q0, n)
        hole = self.shape(q0)[1]
        return np.where(hole[:, None] < 1.5, old, 0.65 * new + 0.35 * old)


def hare_mask():
    """On its back, looking up."""
    parts = masked_paper.sculpt(Lent(), "lent", np.zeros(3), 390)[0]
    turn = np.array([[0, 0, -1.0], [0, 1, 0], [1, 0, 0]])
    low = min((p.v @ turn.T)[:, 2].min() for p in parts)
    for p in parts:
        p.v, p.n = p.v @ turn.T - (0, 0, low), p.n @ turn.T
    return parts


def tower_key():
    """Hand-forged, a span long. The bow is a bell, and on a string hangs a tag with a bell on it."""
    bell = [(0.000, 0.021), (0.007, 0.021), (0.012, 0.015), (0.021, 0.0115), (0.034, 0.0105), (0.042, 0.0070), (0.045, 0.0)]
    line = rounded([(0.010 - x, y) for x, y in bell] + [(0.010 - x, -y) for x, y in bell[-2::-1]], 1)
    bow = tube(np.column_stack([line, np.full(len(line), 0.0055)]), 0.0056, 0.0056, sides=8, closed=True)
    clapper = [rod(0.0017, 0.026, (-0.030, 0, 0.0055), (1, 0, 0), 8), lathe([(0, 0), (0.0040, 0.0025), (0.0040, 0.0055), (0, 0.008)], (-0.008, 0, 0.0055), (1, 0, 0), 10)]
    stem = [rod(0.0050, 0.124, (0.008, 0, 0.0055), segs=12)] + [lathe([(0.0050, 0), (0.0076, 0.0012), (0.0076, 0.0045), (0.0050, 0.0057)], (x, 0, 0.0055), (1, 0, 0), 12)
                                                                for x in (0.014, 0.022)]
    bit = [block((0.120, 0.016, 0.0055), (0.020, 0.030, 0.0046), 0.0006), block((0.108, 0.023, 0.0055), (0.008, 0.016, 0.0046), 0.0006)]
    ward = [block((0.120, 0.021, 0.0055), (0.0050, 0.022, 0.0060), 0.0002)]                  # a slot filed into it

    def draw(x, y):
        z = (0.62 - y) / 1.12                                                               # height over the rim, 0..1
        wide = np.interp(z, (0, 0.08, 0.25, 0.5, 0.8, 0.93, 1.0), (0.62, 0.58, 0.40, 0.31, 0.27, 0.16, 0))
        inside = (np.abs(x) * 1.0 < wide) & (z > 0) & (z < 1)
        return [(inside, INK), ((np.hypot(x, y - 0.70) < 0.10), INK), (inside & (np.abs(z - 0.13) < 0.025), (0.80, 0.71, 0.52))]
    up, right, middle = np.array((0.616, 0.788)), np.array((0.788, -0.616)), np.array((0.028, -0.050))        # upright in its picture
    at = np.array([middle + right * x * 0.025 + up * y * 0.027 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    face = (np.column_stack([at, np.full(4, 0.0033)]), np.array([[0, 1, 2], [0, 2, 3]]), np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))
    card = plate(at, 0.0030, 0.0004, "z", (0, 0, 0.0017))
    hole = middle + up * 0.020
    string = tube(rounded([(-0.030, -0.006, 0.0100), (-0.016, -0.026, 0.0070), (0.016, -0.030, 0.0050), (*hole, 0.0036)]), 0.0017, 0.0017, sides=5)
    return [(IRON, [bow, *clapper, *stem, *bit]), (BLACK, ward), (material((0.80, 0.71, 0.52), 0.10, seed=42), [card]), (label((0.80, 0.71, 0.52), draw, (96, 96)), [face]),
            (STRING, [string, loop((-0.032, -0.003, 0.0055), 0.0062, 0.0017, (0.7, 0.7, 0), 12, 5)])]


def slip():
    """Black envelope with a silver edge, face down: one sees the flap and a drop of silver wax."""
    w, h, high = 0.080, 0.055, 0.0035
    yy, xx = (np.mgrid[0:96, 0:128] + 0.5) / [[[96]], [[128]]] * 2 - 1
    c = np.tile(np.array((0.060, 0.060, 0.072)), (96, 128, 1)) * (1 + 0.10 * sdf.value_noise(np.stack([xx, yy, 0 * xx], -1).reshape(-1, 3), 0.2, 5)).reshape(96, 128, 1)
    flap = np.abs(yy - 0.18 + 1.05 * np.abs(xx))
    c = c * np.where((flap < 0.05) & (yy < 0.22), 0.45, 1.0)[..., None]
    edge = np.maximum(np.abs(xx) * 0.080 / 0.055 - (0.080 / 0.055 - 1), np.abs(yy)) > 0.88
    c = np.where(edge[..., None], np.array((0.76, 0.78, 0.82)) * (0.92 + 0.10 * np.sin(xx * 40 + yy * 30))[..., None], c)
    top = (np.array([(-w, -h, high), (w, -h, high), (w, h, high), (-w, h, high)]), np.array([[0, 1, 2], [0, 2, 3]]), np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))
    wax = lathe([(0.0088, 0), (0.0084, 0.0016), (0.0062, 0.0021), (0.0056, 0.0015), (0, 0.0015)], (0, -0.006, high - 0.0004), segs=14)
    return [(SILVER, [block((0, 0, high / 2 - 0.0001), (2 * w, 2 * h, high - 0.0004), 0.0005), wax]), (np.clip(c, 0, 1), [top])]


def guest_book():
    """Open in the middle, its lower edge towards +x, a steel pen across it. One line is still free."""
    half, tall, cols = 0.215, 0.145, 9
    y = np.linspace(0, half, cols)
    rise = 0.012 + 0.020 * np.sqrt(np.clip(np.sin(np.pi * np.clip(y / half * 0.96 + 0.04, 0, 1)), 0, 1)) * (1 - 0.35 * y / half)     # the pages arch

    def page(m):
        v = np.stack([np.stack([np.full(cols, x), m * y, rise], 1) for x in (-tall, tall)]).reshape(-1, 3)
        f, u = grid_faces(2, cols), 0.5 + 0.5 * m * y / half
        f = f if np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])[2] > 0 else f[:, ::-1]
        return v, f, np.stack([np.tile(u, 2), np.repeat((0.0, 1.0), cols)], 1)
    h, w = 160, 240
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5) / [[[h]], [[w]]]
    c = np.tile(np.array((0.86, 0.81, 0.69)), (h, w, 1)) * (1 - 0.55 * np.exp(-((xx - 0.5) / 0.030) ** 2))[..., None]
    c = c * np.where((np.abs(yy * 11 % 1 - 0.5) < 0.035) & (yy > 0.18) & (np.abs(xx - 0.5) > 0.04), 0.78, 1.0)[..., None]
    rng, ink = np.random.default_rng(22), np.zeros((h, w), bool)
    for side in (0, 1):
        x0 = 0.06 + 0.49 * side
        ink |= images.stroke((h, w), [((x0 + 0.07 + 0.25 * t) * w, (0.10 + 0.016 * np.sin(t * 55) * (0.5 + 0.5 * np.sin(t * 9))) * h) for t in np.linspace(0, 1, 60)], 2.6)
        for row in range(2, 11 - 2 * side):                                                 # names, each in another hand
            long, lean, tight = rng.uniform(0.16, 0.34), rng.uniform(0.010, 0.022), rng.uniform(26, 48)
            t = np.linspace(0, 1, 70)
            ink |= images.stroke((h, w), list(zip((x0 + long * t) * w, ((row + 0.36) / 11 + lean * np.sin(t * tight) * (0.45 + 0.55 * np.sin(t * 7 + row))) * h)), 1.3)
    c = c + (np.array((0.10, 0.11, 0.20)) - c) * (0.85 * images.blur(ink[..., None].astype(np.float32), 0.4))
    pages = [block((0, m * half / 2, 0.0095), (2 * tall, half, 0.013), 0.001) for m in (1, -1)]
    skirt = [(np.concatenate([np.stack([np.full(cols, x), m * y, rise], 1), np.stack([np.full(cols, x), m * y, 0 * y + 0.012], 1)]), g, np.zeros((2 * cols, 2)) + 0.5)
             for x in (-tall, tall) for m in (1, -1) for g in (grid_faces(2, cols) if (x > 0) == (m > 0) else grid_faces(2, cols)[:, ::-1],)]
    cover = [block((0, m * (half / 2 + 0.004), 0.0022), (2 * tall + 0.024, half + 0.010, 0.0044), 0.001) for m in (1, -1)]
    way = np.array((0.75, -0.66, 0)) / np.hypot(0.75, 0.66)
    pen = lambda r, a, b, at: lathe([(0, a), (r, a), (r * 0.82, b), (0, b)], at, way, 10)
    at = np.array((-0.070, 0.155, 0.0385))
    return [(LEATHER, cover), (EDGES, pages + skirt), (np.clip(c, 0, 1), [page(1), page(-1)]),
            (BLACK, [pen(0.0045, 0, 0.125, at)]), (BRASS, [pen(0.0050, 0.125, 0.140, at)]), (SILVER, [lathe([(0.0034, 0.140), (0.0036, 0.150), (0, 0.170)], at, way, 8)])]


def glocke_bell_():
    """The bell of his figure, as he sets it down: upright on its rim, the cracked side in front, and it still glows."""
    parts = glocke_bell.wall() + glocke_bell.inside() + [glocke_bell.crown()]
    for p in parts:
        p.v = p.v + (0, 0, 0.004)
        if p.tex.shape[0] > 256:                              # the pictures of all things share one small atlas
            h, w = (n // 2 for n in p.tex.shape[:2])
            p.tex = p.tex[:h * 2, :w * 2].reshape(h, 2, w, 2, 3).mean((1, 3))
    return parts


MODELS = {"hare_mask": hare_mask, "tower_key": tower_key}
THINGS = {"slip": slip, "guest_book": guest_book, "glocke_bell": glocke_bell_}
LOOK = {"hare_mask": (14, 74, 0), "tower_key": (-90, 62, 38)}
