"""Models of the herbs, the tea and the Christmas food, one function per item as in items3d.py. They lie on z = 0.

Usage: python src/provisions3d.py     writes build/provisions/chars/items.* and build/provisions/items/<id>.webp
MODELS and LOOK are what items3d.py needs to build them and their pictures together with all other items.
"""
import pathlib

import numpy as np

import images
from parts import grid_faces, tube
from shapes3d import label, lathe, loop, material, plate

OUT = pathlib.Path(__file__).parent.parent / "build/provisions"

STALK = material((0.40, 0.38, 0.20), 0.20, 0.10, seed=21)
PETAL = material((0.93, 0.62, 0.08), 0.16, 0.18, seed=22)
HEART_OF_FLOWER = material((0.48, 0.25, 0.05), 0.35, seed=23)
SAGE = material((0.50, 0.58, 0.45), 0.16, 0.06, seed=24)
SAGE_PALE = material((0.70, 0.74, 0.62), 0.08, seed=25)
TWINE = material((0.74, 0.62, 0.42), 0.12, 0.25, seed=26)
RED = material((0.62, 0.10, 0.09), 0.08, 0.06, seed=27)
HONEY = material((0.44, 0.19, 0.03), 0.18, seed=28)
WOOD = material((0.62, 0.44, 0.25), 0.10, 0.25, seed=29)
FIR = material((0.12, 0.25, 0.13), 0.18, seed=30)
CHINA = material((0.90, 0.89, 0.84), 0.03, seed=31)
GREEN = material((0.14, 0.36, 0.30), 0.06, seed=32)
DOUGH = material((0.47, 0.25, 0.10), 0.18, 0.0, 0.10, seed=33)
ICING = material((0.96, 0.94, 0.89), 0.03, seed=34)
ALMOND = material((0.88, 0.74, 0.53), 0.10, 0.08, seed=35)
INK = (0.13, 0.13, 0.16)


def unit(d):
    return np.asarray(d, float) / np.linalg.norm(d)


def rounded(points, times=2):
    """Cuts the corners of an open line."""
    p = np.asarray(points, float)
    for _ in range(times if len(p) > 2 else 0):
        q = np.stack([p[:-1] * 0.75 + p[1:] * 0.25, p[:-1] * 0.25 + p[1:] * 0.75], 1).reshape(-1, p.shape[1])
        p = np.concatenate([p[:1], q[1:-1], p[-1:]])
    return p


def blade(at, way, length, width, bend=0.0, thick=0.0012, sides=6):
    """Leaf or petal: pointed at both ends, `bend` metres higher or lower at its tip."""
    t = np.linspace(0, 1, 6)
    path = np.asarray(at, float) + unit(way) * (length * t)[:, None] + (0, 0, bend) * (t ** 2)[:, None]
    return tube(path, width * np.array([0.25, 0.72, 1.0, 0.95, 0.62, 0.08]), thick, sides=sides)


def flower(at, way, size=0.017, petals=10, turn=0.0):
    """Arnica: a small dome and a ragged ring of narrow petals that hang a little. Returns (petals, dome)."""
    k = unit(way)
    x = unit(np.cross(k, (0, 1, 0) if abs(k[1]) < 0.9 else (1, 0, 0)))
    y = np.cross(k, x)
    ring = []
    for i in range(petals):
        a = turn + i / petals * 2 * np.pi
        out = x * np.cos(a) + y * np.sin(a)
        reach = size * (0.82 + 0.18 * np.cos(i * 2.4))
        path = np.asarray(at, float) + out * np.linspace(0.2, 1, 4)[:, None] * reach - k * (np.linspace(0, 1, 4) ** 2)[:,
                None] * size * 0.25
        ring.append(tube(path, size * np.array([0.20, 0.36, 0.44, 0.30]), 0.0011, up=k, sides=4))
    return ring, lathe([(size * 0.36, -0.002), (size * 0.36, 0.001), (size * 0.24, 0.0035), (0, 0.0045)], at, k, 10)


def bunch(tips, waist, foot, thick=0.0022):
    """Stalks that run from their tips through a tied waist to the cut ends."""
    rng, out = np.random.default_rng(4), []
    for tip in tips:
        off = np.array([0, *(rng.uniform(-1, 1, 2) * (0.006, 0.004))])
        end = np.asarray(foot) + off * 2.2 + (rng.uniform(-0.008, 0.008), 0, 0)
        out.append(tube(np.array([tip, (np.asarray(tip) + waist + off) / 2 + (0, 0, 0.002), waist + off, end]), thick, thick, sides=5))
    return out


def knot(at, r, wire=0.0022):
    """Three turns of twine round a bunch that lies along x, and two loose ends."""
    x, y, z = at
    ends = [tube(np.array([(x, y - r, z), (x + 0.010, y - r - 0.014, z * 0.5), (x + s, y - r - 0.030, wire / 2)]), wire * 0.8,
                 wire * 0.8, sides=5) for s in (0.002, 0.024)]
    return [loop((x + d, y, z), r, wire, (1, 0, 0), 14, 5, 0.75) for d in (-0.003, 0, 0.003)] + ends


def arnica():
    spread = [(0.072, -0.034, 0.012), (0.080, -0.010, 0.010), (0.076, 0.016, 0.011), (0.064, 0.038, 0.012), (0.055, -0.016,
            0.026), (0.058, 0.012, 0.028), (0.042, 0.000, 0.036)]
    heads = [flower(p, (0.55 + 0.1 * i % 0.3, p[1] * 9, 0.9), 0.019, 10, i) for i, p in enumerate(spread)]
    leaves = [blade((-0.012, 0.004 * s, 0.010), (0.8, 0.75 * s, 0), 0.052, 0.013, -0.006) for s in (-1, 1)]
    return [(STALK, bunch(spread, np.array((-0.026, 0, 0.011)), (-0.075, 0, 0.007)) + leaves),
            (PETAL, [petal for ring, _ in heads for petal in ring]), (HEART_OF_FLOWER, [dome for _, dome in heads]),
            (TWINE, knot((-0.028, 0, 0.011), 0.0125))]


def sage():
    rng = np.random.default_rng(7)
    leaves, ribs, tips = [], [], []
    for i, a in enumerate(np.linspace(-0.62, 0.62, 7)):
        for row, (start, long, high) in enumerate(((0.000, 0.078, 0.006), (0.006, 0.060, 0.016), (0.002, 0.042, 0.025))):
            if row == 2 and i % 2:
                continue
            turn = a * (1 - 0.18 * row) + rng.uniform(-0.05, 0.05)
            way, at = (np.cos(turn), np.sin(turn), 0.05), (start - 0.018, 0.010 * np.sin(turn), high)
            wide, bend = 0.021 - 0.003 * row, rng.uniform(-0.004, 0.004)
            leaves.append(blade(at, way, long, wide, bend, 0.0022))
            ribs.append(blade(np.add(at, (0, 0, 0.0009)), way, long * 0.94, 0.0024, bend, 0.0016, 4))
            tips.append(at)
    return [(SAGE, leaves), (SAGE_PALE, ribs), (STALK, bunch(tips[::2], np.array((-0.034, 0, 0.011)), (-0.080, 0, 0.007), 0.0028)),
            (RED, knot((-0.036, 0, 0.011), 0.0130))]


def twig(at, way, length=0.040, needles=9):
    """A sprig of fir, flat like a feather. Returns (stem and needles)."""
    k = unit(way)
    side = unit(np.cross((0, 0, 1), k)) if abs(k[2]) < 0.9 else np.array((0.0, 1, 0))
    out = [tube(np.array([np.asarray(at, float), np.asarray(at) + k * length]), 0.0016, 0.0016, sides=4)]
    for i in range(needles):
        for s in (-1, 1):
            base = np.asarray(at) + k * length * (0.15 + 0.85 * i / needles)
            out.append(tube(np.array([base, base + (k * 0.7 + side * s) * 0.012 * (1 - 0.35 * i / needles)]), (0.0018, 0.0006), 0.0012,
                            sides=4))
    return out


def pine_honey():
    jar = lathe([(0, 0.002), (0.026, 0), (0.0305, 0.004), (0.0315, 0.012), (0.0315, 0.046), (0.028, 0.054), (0.0255, 0.057), (0.0255,
            0.062)], segs=22)
    cloth = lathe([(0.0350, 0.0530), (0.0300, 0.0580), (0.0282, 0.0600), (0.0290, 0.0665), (0.0255, 0.0705), (0, 0.0720)], segs=18)
    yy, xx = np.mgrid[0:64, 0:64] // 8 % 2
    checks = np.where((yy + xx)[..., None] == 2, (0.56, 0.09, 0.08), np.where((yy + xx)[..., None] == 1, (0.78, 0.45, 0.42),
            (0.93, 0.90, 0.83))).astype(float)

    def draw(x, y):                                           # a fir cone, drawn with a pen
        cone = (x / 0.27) ** 2 + ((y + 0.02) / 0.58) ** 2 < 1
        scales = np.abs(np.sin((y * 9 + 2.2 * np.abs(x) * 5) * 1.6)) < 0.30
        stem = (np.abs(x) < 0.035) & (y < -0.55) & (y > -0.80)
        return [(cone, (0.42, 0.24, 0.10)), (cone & scales, (0.18, 0.10, 0.05)), (stem, INK)]
    a = np.linspace(-0.85, 0.85, 9)
    front = np.concatenate([np.stack([0.0319 * np.cos(a), 0.0319 * np.sin(a), 0 * a + z], 1) for z in (0.044, 0.012)])
    f = np.concatenate([[[k, 9 + k, 10 + k], [k, 10 + k, k + 1]] for k in range(8)])
    uv = np.stack([np.tile(np.linspace(0, 1, 9), 2), np.repeat([0.0, 1.0], 9)], 1)
    return [(HONEY, [jar]), (checks, [cloth]), (TWINE, [loop((0, 0, 0.0592), 0.0288, 0.0022, (0, 0, 1), 20, 5)]),
            (label((0.88, 0.83, 0.68), draw, (96, 96)), [(front, f, uv)]), (FIR, twig((0.030, -0.004, 0.0610), (0.12, 1, 0.10), 0.034))]


def cup(tea, herbs, ribbon=False):
    """The office cup with one kind of tea in it, and beside or on it the herbs that went in."""
    bowl = lathe([(0.0225, 0.010), (0.0225, 0.014), (0.0330, 0.026), (0.0390, 0.046), (0.0405, 0.066), (0.0385, 0.066), (0.0370,
            0.048), (0.0310, 0.028), (0, 0.020)], segs=28)
    saucer = lathe([(0, 0.004), (0.030, 0.004), (0.034, 0), (0.040, 0), (0.066, 0.011), (0.068, 0.013), (0.065, 0.0135), (0.040,
            0.005), (0.026, 0.009), (0, 0.009)], segs=30)
    lines = [lathe([(0.0405, 0.0575), (0.0408, 0.0580), (0.0410, 0.0610), (0.0406, 0.0615)], segs=28), lathe([(0.0600, 0.0098),
            (0.0600, 0.0112), (0.0632, 0.0126), (0.0632, 0.0112)], segs=30)]
    handle = tube(rounded([(0, 0.038, 0.057), (0, 0.056, 0.060), (0, 0.065, 0.046), (0, 0.055, 0.031), (0, 0.035, 0.030)]), 0.0085,
                  0.0055, up=(1, 0, 0), sides=8)
    drink = lathe([(0, 0.0585), (0.0384, 0.0585), (0.0384, 0.0570)], segs=24)
    parts = [(CHINA, [bowl, saucer, handle]), (GREEN, lines), (tea, [drink])]
    if "arnica" in herbs:
        petals, dome = flower((0.010, -0.014, 0.0610), (0.1, -0.1, 1), 0.0150, 10)
        parts += [(PETAL, petals), (HEART_OF_FLOWER, [dome])]
    if "sage" in herbs:
        way, at = (-0.55, 0.85, 0.0), (0.006, 0.000, 0.0600)
        parts += [(SAGE, [blade(at, way, 0.036, 0.0170, 0.001, 0.0022)]), (SAGE_PALE, [blade((*at[:2], 0.0609), way, 0.034, 0.0022, 0.001,
                0.0016, 4)])]
    if "pine_honey" in herbs:                                 # a honey dipper across the saucer
        foot, k = np.array((0.052, -0.044, 0.0175)), unit((-0.25, 1.0, 0.0))
        grooves = [(0.0030 + 0.0045 * np.sin(np.pi * min(i + 0.5, 7) / 7.5) * (0.62 if i % 2 else 1), 0.0026 * i) for i in range(8)]
        parts += [(WOOD, [lathe([(0, 0)] + grooves + [(0.0022, 0.0200), (0.0022, 0.085), (0, 0.086)], foot, k, 10)])]
    if ribbon:
        bow = [loop((s * 0.0085, 0.0625, 0.044), 0.0085, 0.0032, (0, 1, 0), 12, 5, 0.6) for s in (-1, 1)]
        tails = [tube(np.array([(0, 0.0635, 0.043), (s * 0.006, 0.0655, 0.030), (s * 0.010, 0.0640, 0.018)]), 0.0050, 0.0012, sides=4)
                 for s in (-1, 1)]
        parts += [(RED, bow + tails + [loop((0, 0.0610, 0.044), 0.0060, 0.0030, (0, 0, 1), 10, 5)])]
    return parts


def mender_tea():
    return cup(material((0.72, 0.38, 0.07), 0.10, seed=41), ("arnica", "pine_honey"))


def steady_tea():
    return cup(material((0.62, 0.62, 0.24), 0.10, seed=42), ("sage", "pine_honey"))


def breath_tea():
    return cup(material((0.34, 0.36, 0.13), 0.10, seed=43), ("arnica", "sage"))


def holy_tea():
    return cup(material((0.55, 0.13, 0.05), 0.10, seed=44), ("arnica", "sage", "pine_honey"), ribbon=True)


def star(r, points=6, inner=0.62, n=6):
    """Rounded biscuit star."""
    a = np.arange(points * n) / (points * n) * 2 * np.pi
    k = r * (inner + (1 - inner) * (0.5 + 0.5 * np.cos(a * points)) ** 0.8)
    return np.stack([k * np.cos(a), k * np.sin(a)], 1)


def gingerbread():
    rounds = [lathe([(0, 0), (0.034, 0), (0.0375, 0.003), (0.0370, 0.008), (0.0330, 0.0120), (0, 0.0135)], at, axis, 22)
              for at, axis in (((-0.020, 0.012, 0), (0, 0, 1)), ((-0.014, 0.004, 0.0132), (0.05, -0.04, 1)))]
    nuts = []
    for i in range(5):
        a = i / 5 * 2 * np.pi + 0.3
        x, y = -0.0135 + 0.019 * np.cos(a), 0.0035 + 0.019 * np.sin(a)
        nuts.append(tube(np.array([(x, y, 0.0270), (x + 0.005 * np.cos(a), y + 0.005 * np.sin(a), 0.0276), (x + 0.012 * np.cos(a),
                y + 0.012 * np.sin(a), 0.0258)]), np.array([0.0030, 0.0085, 0.0020]), np.array([0.002, 0.0045, 0.001]), sides=6))
    place = np.array((0.044, -0.030))
    biscuit = plate(star(0.034), 0.0095, 0.0025, "z", (*place, 0.00475))
    edge = np.column_stack([star(0.0285) + place, np.full(36, 0.0098)])
    dots = [lathe([(0.0030, 0), (0.0026, 0.0018), (0, 0.0024)], (*(place + 0.012 * np.array((np.cos(a), np.sin(a)))), 0.0094), segs=8)
            for a in np.arange(6) / 6 * 2 * np.pi] + [lathe([(0.0042, 0), (0.0034, 0.0022), (0, 0.0030)], (*place, 0.0094), segs=8)]
    return [(DOUGH, rounds + [biscuit]), (ALMOND, nuts), (ICING, [tube(edge, 0.0026, 0.0026, sides=6, closed=True)] + dots)]


def crumb(size=128):
    """Cut face of a stollen: pale crumb, raisins, candied peel and a core of marzipan."""
    rng = np.random.default_rng(12)
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    c = material((0.86, 0.70, 0.44), 0.14, seed=36, size=size)
    c = np.where((np.hypot(xx + 0.05, (yy - 0.25) * 1.5) < 0.24)[..., None], (0.94, 0.86, 0.62), c)
    for i in range(46):
        x, y, r = *rng.uniform(-0.9, 0.9, 2), rng.uniform(0.045, 0.085)
        if np.hypot(x + 0.05, (y - 0.25) * 1.5) > 0.30:
            spot = np.hypot((xx - x) * rng.uniform(0.7, 1.2), yy - y) < r
            c = np.where(spot[..., None], [(0.20, 0.08, 0.05), (0.20, 0.08, 0.05), (0.80, 0.42, 0.10), (0.40, 0.50, 0.18)][i % 4], c)
    return images.blur(c.astype(np.float32), 0.6)


def loaf_outline(n=20):
    """Cross-section of a stollen: flat below, and folded over so that one side is higher."""
    a = np.linspace(0, np.pi, n)
    high = 0.040 + 0.013 * np.exp(-((a - 1.15) / 0.42) ** 2) - 0.006 * np.exp(-((a - 1.95) / 0.22) ** 2)
    return np.stack([0.050 * np.cos(a), high * np.sin(a) ** 0.72], 1)


def loaf(x0, x1):
    """The outer skin from x0 to the round end at x1, which has the smaller x."""
    ring, n = loaf_outline(), 9
    t = np.linspace(0, 1, n)
    size = np.sqrt(np.clip(1 - (t * 0.985) ** 5, 0.02, 1))
    v = np.concatenate([np.column_stack([np.full(len(ring), x0 + (x1 - x0) * k), ring * s]) for k, s in zip(t, size)])
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, len(ring))[None], t[:, None]), -1).reshape(-1, 2)
    return v, grid_faces(n, len(ring)), uv


def stollen():
    """A loaf under sugar with the first slice cut off and lying in front of it, on its paper."""
    yy, xx = np.mgrid[0:64, 0:64] / 63
    bare = np.clip(np.abs(xx - 0.5) * 3.1 - 0.92 + 0.22 * np.sin(yy * 23 + xx * 9), 0, 1)[..., None]
    skin = material((0.86, 0.85, 0.82), 0.10, seed=37) * (1 - bare) + material((0.66, 0.40, 0.16), 0.2, seed=38) * bare
    ring = loaf_outline()
    across = lambda outline, thick, bevel=0: plate(outline, thick, bevel, "y")
    upright = lambda v: np.column_stack([-v[:, 1], v[:, 0], v[:, 2]])                         # from facing y to facing -x
    tilt = np.array([[0.30, 0.0, 0.954], [0.0, 1.0, 0.0], [-0.954, 0.0, 0.30]])               # and almost flat on its face
    (rind, rind_f, rind_uv), (cut, cut_f, cut_uv) = across(ring, 0.016, 0.001), across(ring * 0.93 + (0, 0.0016), 0.0170)
    rind, cut = upright(rind) @ tilt.T, upright(cut) @ tilt.T
    down = np.array((0.056, -0.006, 0.0015)) - (rind[:, 0].min(), 0, rind[:, 2].min())
    face, face_f, face_uv = across(ring, 0.0016)
    paper = plate([(-0.108, -0.056), (0.116, -0.060), (0.119, 0.055), (-0.105, 0.060)], 0.0010, 0, "z", (0, 0, 0.0005))
    return [(skin, [loaf(0.040, -0.110), (rind + down, rind_f, rind_uv)]),
            (crumb(), [(upright(face) + (0.040, 0, 0.0008), face_f, face_uv), (cut + down, cut_f, cut_uv)]),
            (material((0.80, 0.74, 0.62), 0.06, seed=39), [paper])]


# Letters as strokes of an icing bag, in a square of one unit each; y up
LETTERS = {
    "F": [[(0.72, 0.98), (0.30, 0.95), (0.18, 0.90)], [(0.42, 0.95), (0.36, 0.50), (0.26, 0.02)], [(0.14, 0.52), (0.58, 0.56)]],
    "ü": [[(0.16, 0.56), (0.13, 0.20), (0.26, 0.02), (0.46, 0.14), (0.56, 0.56), (0.55, 0.10), (0.66, 0.02)]],
    "r": [[(0.14, 0.54), (0.20, 0.40), (0.18, 0.02)], [(0.20, 0.36), (0.34, 0.54), (0.50, 0.52)]],
    "J": [[(0.34, 0.95), (0.72, 0.98)], [(0.56, 0.96), (0.52, 0.30), (0.40, 0.02), (0.20, 0.04), (0.10, 0.22)]],
    "h": [[(0.22, 1.00), (0.18, 0.50), (0.15, 0.02)], [(0.17, 0.34), (0.34, 0.56), (0.50, 0.46), (0.50, 0.12), (0.60, 0.02)]],
    "o": [[(0.36, 0.56), (0.16, 0.44), (0.14, 0.14), (0.34, 0.00), (0.54, 0.16), (0.54, 0.42), (0.36, 0.56)]],
    "n": [[(0.14, 0.54), (0.18, 0.40), (0.16, 0.02)], [(0.18, 0.34), (0.34, 0.56), (0.50, 0.46), (0.50, 0.12), (0.60, 0.02)]],
}


def written(word, centre, size, z, wire, slope=0.12):
    """A word in raised icing."""
    advance = {"F": 0.72, "J": 0.80, "r": 0.52}
    wide, out = sum(advance.get(c, 0.70) for c in word), []
    x = -wide / 2
    place = lambda px, py: np.array((px + x + slope * py, py - 0.45)) * size + centre
    for c in word:
        for line in LETTERS[c]:
            p = rounded(line)
            out.append(tube(np.array([(*place(*q), z) for q in p]), wire, wire, sides=6))
        x += advance.get(c, 0.70)
    return out


def evenly(points, n):
    """The same closed line with n points at equal distances."""
    p = np.concatenate([points, points[:1]])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, way[-1], n, endpoint=False)
    return np.stack([np.interp(at, way, p[:, k]) for k in (0, 1)], 1)


def gingerbread_heart():
    t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    shape = evenly(np.stack([np.sin(t) ** 3 * 1.06, (12.4 * np.cos(t) - 4.2 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16
                             + 0.10], 1), 130)
    bites = [((0.52, -0.58), 0.27), ((0.80, -0.26), 0.27)]    # someone was hungry
    eaten = shape.copy()
    for middle, r in bites:
        d = eaten - middle
        off = np.linalg.norm(d, axis=1, keepdims=True)
        eaten = np.where(off < r, middle + d / off * r, eaten)
    left = np.min([np.linalg.norm(shape - c, axis=1) / r for c, r in bites], 0) > 1.05
    size, high = 0.062, 0.012
    first = int(np.argmin(left))                              # the icing border starts and ends at the bite
    order = np.roll(np.arange(len(shape)), -first)
    border = shape[order[left[order]]] * 0.86 * size
    waves = border * (1 + 0.026 * np.sin(np.linspace(0, 44 * np.pi, len(border))))[:, None]
    spots = np.array([(-0.02, -0.56), (-0.70, 0.40), (0.70, 0.40)])
    dots = [lathe([(0.0026, 0), (0.0022, 0.0016), (0, 0.0022)], (x, y, high - 0.0004), segs=8) for x, y in spots * size]
    umlaut = [lathe([(0.0018, 0), (0.0014, 0.0016), (0, 0.0020)], (x, 0.0190, high), segs=8) for x in (-0.0012, 0.0046)]
    band = tube(rounded([(-0.030, 0.050, high), (-0.044, 0.078, 0.008), (-0.018, 0.102, 0.003), (0.018, 0.102, 0.003), (0.044, 0.078,
            0.008), (0.030, 0.050, high)]), 0.0060, 0.0012, sides=4)
    return [(DOUGH, [plate(evenly(eaten, 110) * size, high, 0.0018, "z", (0, 0, high / 2))]),
            (ICING, [tube(np.column_stack([waves, np.full(len(waves), high + 0.0006)]), 0.0032, 0.0032, sides=6)] + dots + umlaut
             + written("Für", (-0.002, 0.0100), 0.0185, high + 0.0008, 0.0028)
             + written("Jhon", (-0.004, -0.0130), 0.0185, high + 0.0008, 0.0028)), (RED, [band])]


MODELS = {f.__name__: f for f in (arnica, sage, pine_honey, mender_tea, steady_tea, breath_tea, holy_tea, gingerbread, stollen,
                                  gingerbread_heart)}
CUP_LOOK = (-28, 40, 0)
# direction the camera looks from (degrees round and up) and how the item is turned in the picture, as in icons.py
LOOK = {"arnica": (-70, 52, 24), "sage": (-74, 56, 24), "pine_honey": (-14, 16, 0), "mender_tea": CUP_LOOK, "steady_tea": CUP_LOOK,
        "breath_tea": CUP_LOOK, "holy_tea": CUP_LOOK, "gingerbread": (-66, 46, 0), "stollen": (-38, 30, 0),
        "gingerbread_heart": (-90, 66, 7)}


def main():
    """Builds these items alone, with the machinery of items3d.py, into build/provisions."""
    import charfile
    charfile.OUT = OUT / "chars"
    import icons
    import items3d
    icons.BUILD = OUT
    (OUT / "chars").mkdir(parents=True, exist_ok=True)
    items3d.ORDER = list(MODELS)
    items3d.main()
    (OUT / "chars/_icon.png").unlink()


if __name__ == "__main__":
    main()
