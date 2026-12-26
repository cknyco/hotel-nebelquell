"""The masks of the guilty one: painted papier-mâché of 1962 that the crust has grown over. The figure wears one of them, see
masked.py: they belong to the six persons of the case, in their colours (world_act2_case.py). The hare is the one that the hotel lends,
see masked_items.py.

What one has to know them by, ears, beaks and feathers, is larger than in nature: they are seen from above and from far away.
Shapes and colours take points q with the right side folded on to the left, and the points q0 as they are; see masked_paper.py.
"""
import numpy as np

import crust_pieces
from heads import smooth
from masked_paper import GOLD, INK, PAPER, ROSE, Mask, eyes, leaf, plumage, sculpt
from outfits import rgb
from parts import Part, merge, tube
from sdf import blend, capsule, carve, ellipsoid, norm, turn, value_noise

VIOLET, WHITE, AMBER = rgb(0.56, 0.42, 0.90), rgb(0.93, 0.91, 0.86), rgb(0.85, 0.60, 0.20)
GREEN, BLUE, RED = rgb(0.34, 0.62, 0.37), rgb(0.20, 0.50, 0.82), rgb(0.80, 0.30, 0.18)


class Hare(Mask):
    high = (125, 125, 420)
    count = 3600
    crusts = [((16, 40, 104), (14, 30, 150), 24, 0.90), ((16, -40, 104), (16, -36, 126), 22, 0.80), ((70, 26, -52), (56, 40, -80), 17, 0.80)]
    tiles = [((6, m * 33, 92), (-22, m * 92, 400), (1, 0, 0), (288, 112), lambda q, m=m: (q[:, 2] > 104) & (q[:, 1] * m > 0)) for m in (1, -1)]

    def bent(self, q):
        """The ears lean out and back like the arms of a lyre."""
        k = np.clip((q[:, 2] - 90) / 310, 0, 1.1) ** 2
        return q + np.stack([24 * k, -14 * k + 13 * np.sin(np.pi * np.clip((q[:, 2] - 90) / 310, 0, 1)), 0 * k], 1)

    def ears(self, q, q0):
        e = self.bent(q)
        d, t, x = leaf(e, (10, 32, 84), (4, 84, 400), 33, 9.0, (1, 0.32, 0), 0.42)
        cup, _, _ = leaf(e, (20, 36, 112), (13, 82, 384), 21, 9.0, (1, 0.32, 0), 0.42)
        return carve(d, cup, 3), t, cup

    def front(self, q, q0):
        d = self.shell(q)
        d = blend(d, capsule(q, (46, 0, -18), (90, 0, -60), 34, 21), 20)
        d = blend(d, capsule(q, (50, 0, 52), (84, 0, -36), 20, 15), 18)
        d = blend(d, ellipsoid(q, (42, 40, -34), (25, 23, 30)), 15)
        d = blend(d, ellipsoid(q, (102, 0, -48), (9, 12, 7.5)), 5)
        d = carve(d, ellipsoid(q, (110, 6.5, -50), (6, 3.0, 2.6)), 1.5)
        d = carve(d, capsule(q, (113, 0, -58), (102, 0, -80), 4.0, 5.0), 3)                                         # the split lip
        return carve(d, capsule(q, (100, 5, -80), (68, 38, -76), 2.4, 1.6), 2.5)

    def eye(self, d, q):
        return eyes(d, q, (59, 34, 11), (22, 19.5, 13.5), 20)

    def behind(self, q, q0):
        d = self.ears(q, q0)[0]
        torn = ellipsoid(q0, (-6, 112, 262), (40, 17, 13))
        return np.maximum(d, -torn)

    def paint(self, q, q0, n):
        c = np.tile(PAPER, (len(q), 1)) * (1 + 0.05 * value_noise(q0, 30.0, 3))[:, None]
        _, _, cup = self.ears(q, q0)
        up = q[:, 2] > 96
        c = np.where((up & (cup < 4))[:, None], ROSE * (0.95 - 0.35 * smooth(150, 360, q[:, 2]))[:, None], c)
        c = c + (GOLD - c) * (0.8 * up * smooth(3.4, 1.0, np.abs(cup - 5.5)))[:, None]
        c = c + (INK * 2.2 - c) * (0.60 * smooth(355, 400, q[:, 2]))[:, None]                                       # black tips
        nose = smooth(3, 0, ellipsoid(q, (102, 0, -48), (10, 13, 8.5)))
        c = c + (ROSE * 0.42 - c) * nose[:, None]
        line = np.minimum(capsule(q, (100, 5, -80), (68, 38, -76), 2.4, 1.6), capsule(q, (113, 0, -58), (102, 0, -80), 4.0, 5.0))
        c = c * (1 - 0.72 * smooth(2.2, 0.2, line))[:, None]
        dots = np.min([norm((q - (88, 16 + 7 * i, -58 - 8 * j))[:, 1:]) for i in range(3) for j in range(2)], 0)     # where the whiskers were
        c = c * (1 - 0.6 * smooth(2.2, 1.0, dots) * (q[:, 0] > 60))[:, None]
        blush = np.exp(-(norm((q - (0, 46, -34)) * (0, 1, 1)) / 17) ** 2)
        return c + (ROSE - c) * (0.22 * blush * (q[:, 0] > 20))[:, None]


class Raven(Mask):
    egg = (8, 0, 0), (56, 63, 100)
    low, high = (-125, -145, -140), (240, 145, 240)
    count = 4200
    lost = [((-104, 98, 178), (40, 26, 34)), ((-70, -138, 74), (34, 30, 30))]
    crusts = [((60, 0, 32), (140, 0, 18), 20, 0.95), ((150, 0, 5), (190, 0, -22), 11, 0.70)]
    tiles = [((58, 0, -8), (222, 0, -60), (0, 0, 1), (224, 128), lambda q: q[:, 0] > 74),
             ((40, 0, 74), (-112, 0, 214), (1, 0, 1), (192, 64), lambda q: (np.abs(q[:, 1]) < 22) & (q[:, 2] > 106))]
    PLUMES = [((40, 0, 74), (-112, 0, 214), 23), ((38, 24, 68), (-108, 48, 196), 22), ((32, 44, 50), (-98, 92, 164), 22), ((26, 56, 24), (-84, 122, 118), 20),
              ((22, 60, -8), (-62, 130, 66), 19), ((22, 56, -38), (-40, 122, 12), 17)]

    def beak(self, q):
        k = q * (1, 1.30, 1)
        d = blend(capsule(k, (46, 0, 8), (122, 0, -2), 31, 21), capsule(k, (122, 0, -2), (184, 0, -30), 21, 12), 7)
        d = blend(d, capsule(k, (184, 0, -30), (218, 0, -78), 12, 2.5), 7)
        low = blend(capsule(k, (48, 0, -34), (150, 0, -36), 17, 9), capsule(k, (150, 0, -36), (180, 0, -50), 9, 4), 5)
        return np.minimum(d, low), d - low

    def front(self, q, q0):
        d = blend(self.shell(q), ellipsoid(q, (42, 38, 34), (24, 24, 13)), 12)
        return blend(d, self.beak(q)[0], 9)

    def eye(self, d, q):
        return eyes(d, q, (56, 33, 12), (22, 14, 13), 12)

    def plumes(self, q):
        all_ = [leaf(q, a, b, w, 5.5, (0.75, 0.25, 0.60), 0.55) for a, b, w in self.PLUMES]
        d = np.stack([x[0] for x in all_])
        i, k = d.argmin(0), np.arange(len(q))
        return d.min(0), np.stack([x[1] for x in all_])[i, k], np.stack([x[2] for x in all_])[i, k], i

    def behind(self, q, q0):
        return self.plumes(q)[0]

    def feathers(self, c, q, tone):
        d, t, x, i = self.plumes(q)
        barbs = 0.90 + 0.07 * np.sin(t * 90 - np.abs(x) * 9) + 0.06 * (i % 3 - 1)
        c_ = tone * barbs[:, None] * (0.50 + 0.55 * t)[:, None] * (1 - 0.35 * np.abs(x) ** 3)[:, None]
        c_ = c_ * (1 - 0.55 * smooth(0.10, 0.03, np.abs(x)))[:, None]
        on = (d < 2.0) & (self.front(q, q) > 1.5)
        return np.where(on[:, None], c_, c)

    def paint(self, q, q0, n):
        c = np.tile(VIOLET * 0.86, (len(q), 1))
        c = c * (0.50 + 0.65 * plumage(q0))[:, None]
        beak, seam = self.beak(q)
        on = smooth(5, 0, beak) * smooth(58, 70, q[:, 0])
        horn = INK * (1.6 + 1.2 * smooth(0.4, 0.95, n[:, 2]))[:, None]
        c = c + (horn - c) * on[:, None]
        c = c + (GOLD - c) * (0.7 * on * smooth(3.0, 0.8, np.abs(seam)))[:, None]
        return self.feathers(c, q, VIOLET)


class Swan(Raven):
    egg = (8, 0, 0), (54, 62, 100)
    low, high = (-60, -215, -150), (172, 215, 300)
    count = 4400
    lost = [((-36, 64, 290), (40, 20, 44)), ((-20, -196, 186), (40, 36, 40))]
    crusts = [((30, 50, 20), (0, 110, 90), 18, 0.70), ((30, -50, 20), (0, -90, 70), 15, 0.60)]
    tiles = [((58, 0, -10), (160, 0, -44), (0, 0, 1), (144, 128), lambda q: (q[:, 0] > 70) & (np.abs(q[:, 1]) < 40))]
    PLUMES = [((26, 40, 40), (-34, 62, 278), 24), ((24, 50, 32), (-32, 112, 262), 25), ((22, 56, 20), (-28, 158, 226), 25), ((20, 60, 6), (-22, 188, 172), 24),
              ((20, 62, -10), (-16, 196, 110), 22), ((20, 62, -28), (-8, 184, 50), 20), ((22, 58, -46), (0, 158, -4), 18)]

    def beak(self, q):
        k = q * (1, 1.05, 1.45)
        d = blend(capsule(k, (48, 0, -8), (112, 0, -44), 27, 17), capsule(k, (112, 0, -44), (150, 0, -64), 17, 13), 8)
        knob = ellipsoid(q, (70, 0, 20), (17, 13, 15))
        return blend(d, knob, 6), np.full(len(q), 9.0)

    def eye(self, d, q):
        return eyes(d, q, (54, 34, 16), (22, 16, 9.5), 20)

    def paint(self, q, q0, n):
        c = np.tile(WHITE, (len(q), 1)) * (1 + 0.03 * value_noise(q0, 25.0, 3))[:, None]
        beak, _ = self.beak(q)
        black = smooth(12, 7, ellipsoid(q, (60, 18, 12), (30, 24, 13)) + 8) + smooth(3, 0, ellipsoid(q, (70, 0, 20), (18, 14, 16)))
        c = c + (INK * 1.4 - c) * np.clip(black, 0, 1)[:, None]
        on = smooth(4, 0, beak) * smooth(62, 76, q[:, 0]) * smooth(18, 6, q[:, 2])
        c = c + (rgb(0.74, 0.33, 0.12) - c) * on[:, None]
        c = c * (1 - 0.6 * on * smooth(2.0, 0.6, np.abs(q[:, 2] + 0.55 * (q[:, 0] - 60) + 18)))[:, None]
        return self.feathers(c, q, WHITE * 1.02)


class Owl(Raven):
    egg = (12, 0, 0), (44, 92, 104)
    low, high = (-40, -140, -185), (110, 140, 235)
    count = 4000
    lost = [((-14, -140, 200), (40, 34, 34))]
    crusts = [((30, 70, 20), (30, 60, -60), 16, 0.6)]
    tiles = ()
    PLUMES = [((24, 46, 60), (-12, 132, 186), 30), ((28, 0, -78), (12, 0, -176), 20), ((28, 30, -74), (12, 40, -168), 20), ((26, 56, -62), (8, 78, -146), 19),
              ((24, 76, -38), (4, 110, -108), 18)]

    def beak(self, q):
        d = blend(capsule(q, (52, 0, 14), (74, 0, -8), 13, 12), capsule(q, (74, 0, -8), (78, 0, -38), 12, 4), 5)
        return d, np.full(len(q), 9.0)

    def front(self, q, q0):
        d = blend(self.shell(q), ellipsoid(turn(q, (36, 40, 8), (0, 0, 1), 16), (36, 40, 8), (18, 46, 50)), 8)
        d = carve(d, ellipsoid(q, (78, 40, 8), (30, 38, 40)), 7)                                                    # hollow discs round the eyes
        d = blend(d, capsule(q, (50, 8, 26), (30, 54, 74), 8, 7), 8)                                               # brows that rise into the tufts
        return blend(d, self.beak(q)[0], 6)

    def eye(self, d, q):
        return eyes(d, q, (44, 38, 8), (18, 17, 17), 0, 5)

    def paint(self, q, q0, n):
        r, a = np.hypot(q[:, 1] - 38, q[:, 2] - 8), np.arctan2(q[:, 2] - 8, q[:, 1] - 38)
        rays = 0.86 + 0.30 * np.abs(np.sin(a * 15 + 0.8 * np.sin(r * 0.25)))
        c = AMBER * np.where(r < 47, rays, 0.45 + 0.65 * plumage(q0))[:, None] * (1.05 - 0.30 * smooth(18, 44, r))[:, None]
        c = c + (AMBER * 0.32 - c) * smooth(5, 1, np.abs(r - 47))[:, None]
        c = c + (WHITE - c) * (0.75 * smooth(26, 14, np.abs(q[:, 1])) * smooth(-20, 24, q[:, 2]) * smooth(18, 26, r))[:, None]
        c = c + (INK * 1.5 - c) * smooth(3, 0, self.beak(q)[0])[:, None]
        return self.feathers(c, q, AMBER * 0.92)


class Cat(Mask):
    egg = (8, 0, -2), (54, 74, 88)
    high = (125, 130, 205)
    count = 3000
    lost = [((0, 104, 150), (40, 16, 13)), ((-4, -86, 206), (40, 30, 22))]
    crusts = [((18, 58, 62), (14, 66, 100), 20, 0.85), ((70, -22, -48), (54, -44, -66), 15, 0.7)]
    tiles = [((8, m * 50, 62), (-2, m * 80, 190), (1, 0, 0), (144, 128), lambda q, m=m: (q[:, 2] > 82) & (q[:, 1] * m > 0)) for m in (1, -1)]
    EAR = ((12, 46, 48), (-4, 84, 200), 46, 9.0, (1, 0.35, 0), 0.10, True)
    INNER = ((22, 49, 68), (6, 78, 172), 29, 9.0, (1, 0.35, 0), 0.10, True)

    def ears(self, q):
        cup = leaf(q, *self.INNER)[0]
        return carve(leaf(q, *self.EAR)[0], cup, 3), cup

    def front(self, q, q0):
        d = blend(self.shell(q), ellipsoid(q, (40, 42, -30), (26, 24, 26)), 14)
        d = blend(d, ellipsoid(q, (66, 15, -44), (23, 20, 16)), 9)
        d = blend(d, ellipsoid(q, (56, 0, -66), (20, 17, 13)), 9)
        d = blend(d, capsule(q, (52, 0, 40), (80, 0, -26), 17, 9), 14)
        d = blend(d, ellipsoid(q, (86, 0, -30), (8, 10, 6)), 4)
        return carve(d, capsule(q, (92, 0, -38), (86, 0, -56), 2.2, 2.6), 2.5)

    def eye(self, d, q):
        return eyes(d, q, (56, 35, 8), (22, 20, 11), 24)

    def behind(self, q, q0):
        return self.ears(q)[0]

    def paint(self, q, q0, n):
        c = np.tile(GREEN, (len(q), 1)) * (1 + 0.06 * value_noise(q0, 28.0, 3))[:, None]
        stripes = np.sin(q[:, 2] * 0.16 + np.abs(q[:, 1]) * 0.10) * smooth(24, 46, q[:, 2]) + np.sin(q[:, 1] * 0.13 - q[:, 2] * 0.12) * smooth(44, 58, q[:, 1]) * (q[:, 2] < 40)
        c = c + (GREEN * 0.26 - c) * (0.80 * smooth(0.45, 0.75, stripes) * (q[:, 2] < 92))[:, None]
        pale = np.maximum(smooth(3, -2, ellipsoid(q, (68, 15, -44), (26, 22, 18))), smooth(4, -2, ellipsoid(q, (56, 0, -66), (24, 20, 16))))
        c = c + (PAPER - c) * (0.92 * pale)[:, None]
        c = c + (INK * 1.6 - c) * smooth(2, 0, ellipsoid(q, (86, 0, -30), (9, 11, 7)))[:, None]
        cup = self.ears(q)[1]
        up = q[:, 2] > 66
        c = np.where((up & (cup < 3))[:, None], ROSE * 0.9, c)
        return c + (GOLD - c) * (0.8 * up * smooth(3, 1, np.abs(cup - 4.5)))[:, None]

    def more(self):
        wires = [tube(np.array([(76, m * 20, -40 - 5 * i), (70, m * 70, -30 - 13 * i), (52, m * 134, -28 - 22 * i)]), 2.6, 2.6, sides=4) for m in (1, -1) for i in range(3)]
        return Part("whiskers", *merge(wires), np.full((8, 8, 3), 0.80))


class Fox(Cat):
    egg = (6, 0, 2), (54, 72, 86)
    low, high = (-30, -140, -140), (140, 140, 235)
    count = 3800
    lost = [((-10, -114, 240), (40, 26, 34)), ((0, 128, 170), (40, 15, 12))]
    crusts = [((18, 56, 60), (10, 74, 116), 20, 0.85), ((90, 0, -20), (60, 0, 10), 12, 0.55)]
    tiles = Cat.tiles + [((50, 0, -24), (134, 0, -48), (0, 0, 1), (144, 128), lambda q: (q[:, 0] > 74) & (np.abs(q[:, 1]) < 40))]
    EAR = ((12, 48, 48), (-10, 112, 236), 48, 9.5, (1, 0.35, 0), 0.22, True)
    INNER = ((22, 53, 74), (1, 102, 206), 31, 9.0, (1, 0.35, 0), 0.22, True)
    RUFF = [((26, 46, 8), (-8, 142, -36), 30), ((28, 44, -18), (-2, 122, -88), 28), ((34, 30, -42), (10, 82, -128), 26)]

    def front(self, q, q0):
        d = blend(self.shell(q), ellipsoid(q, (36, 42, -22), (28, 26, 28)), 14)
        d = blend(d, capsule(q * (1, 1.12, 1), (40, 0, -20), (114, 0, -46), 33, 12), 14)
        d = blend(d, ellipsoid(q, (122, 0, -42), (10, 10.5, 8)), 4)
        return carve(d, capsule(q, (124, 3, -56), (66, 31, -52), 2.2, 1.4), 2.5)

    def eye(self, d, q):
        return eyes(d, q, (54, 35, 12), (22, 20, 8.5), 28)

    def ruff(self, q):
        return np.min([leaf(q, a, b, w, 7, (1, 0.4, 0), 0.30, True)[0] for a, b, w in self.RUFF], 0)

    def behind(self, q, q0):
        return np.minimum(self.ears(q)[0], self.ruff(q))

    def paint(self, q, q0, n):
        c = np.tile(RED, (len(q), 1)) * (1 + 0.08 * value_noise(q0 * (1, 1, 0.4), 12.0, 3))[:, None]
        white = smooth(-22, -36, q[:, 2] + 0.42 * np.maximum(q[:, 0] - 50, 0) * 0.55 - 0.30 * np.maximum(q[:, 1] - 20, 0))
        c = c + (WHITE - c) * (0.95 * white)[:, None]
        c = c + (INK * 1.6 - c) * smooth(2, 0, ellipsoid(q, (122, 0, -42), (11, 11.5, 9)))[:, None]
        c = c * (1 - 0.7 * smooth(1.8, 0.2, capsule(q, (124, 3, -56), (66, 31, -52), 2.2, 1.4)))[:, None]
        cup, up = self.ears(q)[1], q[:, 2] > 66
        c = c + (INK * 1.8 - c) * (0.9 * up * smooth(150, 182, q[:, 2]))[:, None]
        c = np.where((up & (cup < 3))[:, None], PAPER * 0.82, c)
        return c + (GOLD - c) * (0.8 * up * smooth(3, 1, np.abs(cup - 4.5)))[:, None]

    more = None


class Peacock(Raven):
    egg = (8, 0, -4), (52, 60, 98)
    low, high = (-60, -240, -150), (125, 240, 345)
    count = 5200
    lost = [((-28, 168, 262), (40, 40, 50)), ((-28, -245, 97), (40, 34, 30))]
    crusts = [((26, 0, 84), (6, 0, 140), 22, 0.75), ((10, 60, 120), (4, 90, 180), 18, 0.6)]
    tiles = [((-2, 0, 104), (-26, 0, 308), (1, 0, 0), (224, 80), lambda q: (np.abs(q[:, 1]) < 24) & (q[:, 2] > 110))]
    FAN = [(np.sin(a), np.cos(a)) for a in np.radians((0, 21, 42, 63, 84))]
    PLUMES = [((24, 8 * x, 62 + 8 * z), (-26, 236 * x, 72 + 236 * z), 24) for x, z in FAN]

    def beak(self, q):
        d = blend(capsule(q * (1, 1.1, 1), (46, 0, -4), (86, 0, -22), 20, 12), capsule(q, (86, 0, -22), (104, 0, -44), 12, 3), 6)
        return d, np.full(len(q), 9.0)

    def plumes(self, q):
        all_ = [leaf(q, a, b, w, 5.0, (1, 0, 0.2), 0.80) for a, b, w in self.PLUMES]
        d = np.stack([x[0] for x in all_])
        i, k = d.argmin(0), np.arange(len(q))
        return d.min(0), np.stack([x[1] for x in all_])[i, k], np.stack([x[2] for x in all_])[i, k], i

    def eye(self, d, q):
        return eyes(d, q, (52, 33, 10), (22, 16, 10), 18)

    def paint(self, q, q0, n):
        c = np.tile(BLUE, (len(q), 1)) * (0.50 + 0.65 * plumage(q0))[:, None]
        stripe = np.minimum(np.abs(q[:, 2] - 30 - 0.2 * q[:, 1]), np.abs(q[:, 2] + 12 + 0.15 * q[:, 1]))
        c = c + (WHITE - c) * (0.9 * smooth(5.5, 3.5, stripe) * smooth(12, 22, q[:, 1]) * (q[:, 0] > 14))[:, None]
        c = c + (GOLD * 0.9 - c) * (smooth(3, 0, self.beak(q)[0]) * smooth(52, 62, q[:, 0]))[:, None]
        d, t, x, i = self.plumes(q)
        r = np.hypot((t - 0.80) * 6.4, x * 0.95)
        eye = np.select([(r < 0.26)[:, None], (r < 0.46)[:, None], (r < 0.70)[:, None], (r < 0.88)[:, None]],
                        [rgb(0.08, 0.10, 0.34), BLUE * 1.1, rgb(0.62, 0.42, 0.16), rgb(0.60, 0.70, 0.26)], rgb(0.13, 0.42, 0.33))
        eye = eye * (0.80 + 0.22 * np.sin(t * 60 + np.abs(x) * 6))[:, None]
        on = (d < 2.0) & (self.front(q, q) > 1.5)
        return np.where(on[:, None], eye, c)


MASKS = {"hare": Hare, "raven": Raven, "swan": Swan, "owl": Owl, "cat": Cat, "peacock": Peacock, "fox": Fox}
NAMES = tuple(MASKS)[1:]                                     # those of the figure


def build(name, rig, stance, middle):
    """All parts of one mask of the figure, hanging from the head bone."""
    seed = 310 + 10 * NAMES.index(name)
    parts, (v, f), growth = sculpt(MASKS[name](), name, middle, seed)
    on = crust_pieces.Surface(rig, stance)
    on.add(v, f, {"head": np.ones(len(v))})
    parts += [crust_pieces.flakes(on, growth, 26, 0.013, seed + 1), crust_pieces.stalactites(on, growth, 12, 0.042, seed + 2, 0.0011)]
    for p in parts:
        p.weights = {"head": np.ones(len(p.v))}
        p.name = name
    return parts
