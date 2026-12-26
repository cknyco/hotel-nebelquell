"""Pictures of "The Night of the Masks", drawn like those of mats_pictures.py: wallpapers, carpets, what hangs and lies in the new
rooms. Three of them are Christoph's and Jhon's own: src/pictures/book.png, drawing_1.png and drawing_2.png, as soon as they exist."""
from pathlib import Path

import numpy as np

import images
from mats_pictures import _tiles, canvas, capsule, grain, hexa, oval, put
from meshlib import fbm

OWN = Path(__file__).resolve().parent / "pictures"


def is_own(name):
    return (OWN / f"{name}.png").exists()


def own(name, otherwise):
    if is_own(name):
        return np.asarray(images.load(OWN / f"{name}.png"), float)[..., :3]
    print(f"src/pictures/{name}.png is not here (the public version leaves the private pictures out), so a stand-in is drawn.")
    return otherwise()


def stroke(image, x0, y0, x1, y1, r, code, soft=0.003, alpha=1.0):
    """A capsule like in mats_pictures.py, but only the part of the image round it is touched: for pictures of thousands of strokes."""
    h, w, _ = image.shape
    out = r + soft
    i0, i1 = (np.clip([(min(x0, x1) - out) * h, (max(x0, x1) + out) * h + 1], 0, w)).astype(int)
    j0, j1 = (np.clip([(1 - max(y0, y1) - out) * h, (1 - min(y0, y1) + out) * h + 1], 0, h)).astype(int)
    if i1 > i0 and j1 > j0:
        x, y = np.meshgrid((np.arange(i0, i1) + 0.5) / h, 1 - (np.arange(j0, j1) + 0.5) / h)
        put(image[j0:j1, i0:i1], capsule(x, y, x0, y0, x1, y1, r), code, soft, alpha)


# ------------------------------------------------------------------------------------------- wallpapers, carpets

def paper_fan():
    def motifs(image, x, y):
        for cx, cy in ((0.0, 0.0), (0.25, 0.25), (0.5, 0.5), (0.75, 0.75), (0.5, 0.0), (0.75, 0.25), (0.0, 0.5), (0.25, 0.75)):
            r, up = np.hypot(x - cx, (y - cy) * 0.9), y - cy
            for size, code, wide in ((0.235, "b08a4c", 0.0045), (0.19, "8a3f46", 0.012), (0.14, "b08a4c", 0.003)):
                put(image, np.maximum(np.abs(r - size) - wide, np.maximum(-up, np.abs(x - cx) - 0.232)), code, 0.005, 0.8)
            for a in np.linspace(0.5, np.pi - 0.5, 7):
                put(image, capsule(x, y, cx, cy + 0.02, cx + 0.13 * np.cos(a), cy + 0.13 * np.sin(a), 0.0022), "b08a4c", 0.005, 0.7)
    return _tiles(motifs, 512, "6e343a")


def paper_rose():
    def motifs(image, x, y):
        for cx, cy, flip in ((0.26, 0.28, 1), (0.76, 0.78, -1)):
            put(image, capsule(x, y, cx - 0.02 * flip, cy - 0.2, cx, cy, 0.005), "56654f")
            for a, far in ((0.6, 0.11), (2.4, 0.10), (3.9, 0.13), (5.4, 0.12)):
                lx, ly = cx + far * np.cos(a), cy - 0.02 + far * np.sin(a)
                put(image, oval(x, y, lx, ly, 0.042, 0.022), "5f6f55", 0.006)
            for r, code in ((0.082, "8f5a5c"), (0.062, "a97474"), (0.042, "8f5a5c"), (0.024, "c29a94")):
                wave = 1 + 0.12 * np.sin(5 * np.arctan2(y - cy, x - cx) + r * 90)
                put(image, np.hypot(x - cx, y - cy) - r * wave, code, 0.006)
    return _tiles(motifs, 512, "9a9096")


def paper_meadow():
    def motifs(image, x, y):
        for cx, cy, size in ((0.25, 0.30, 0.10), (0.75, 0.80, 0.10), (0.72, 0.28, 0.05), (0.22, 0.78, 0.05)):
            put(image, capsule(x, y, cx + 0.03, cy - 0.19 * size / 0.1, cx, cy, 0.004), "77713f")
            for a in np.linspace(0, 2 * np.pi, 8)[:-1]:
                put(image, capsule(x, y, cx + 0.25 * size * np.cos(a), cy + 0.25 * size * np.sin(a), cx + size * np.cos(a),
                                   cy + size * np.sin(a), size * 0.15), "e2d6b4", 0.008)
            put(image, np.hypot(x - cx, y - cy) - size * 0.27, "c78f2a", 0.008)
    return _tiles(motifs, 512, "b3935a")


def _damask(ground, leaf, bud, gold):
    def motifs(image, x, y):
        for cx, cy in ((0.25, 0.25), (0.75, 0.75)):
            u, v = np.abs(x - cx), y - cy
            wing = np.maximum(np.hypot((u - 0.07) / 0.11, (v - 0.02) / 0.2) - 1, 1 - np.hypot((u - 0.085) / 0.055, (v - 0.03) / 0.12))
            put(image, wing * 0.08, leaf, 0.01)
            put(image, oval(x, y, cx, cy + 0.02, 0.03, 0.10), bud, 0.01)
            put(image, np.abs(np.hypot(u / 0.2, v / 0.235) - 1) * 0.2 - 0.004, gold, 0.006, 0.8)
            for s in (-1, 1):
                put(image, oval(x, y, cx, cy + s * 0.25, 0.012, 0.018), gold, 0.006)
    return _tiles(motifs, 512, ground)


def paper_card():
    return _damask("34543f", "426a50", "4b7559", "8f7f4c")


def paper_ball():
    return _damask("cbbb95", "dccfae", "e6dabc", "a88442")


def paper_stripe():
    image, x, _ = canvas(512, 512, "4a3826")
    for at, wide, code in ((0.25, 0.115, "57442e"), (0.75, 0.115, "57442e"), (0.115, 0.004, "8f7443"), (0.385, 0.004, "8f7443"),
                           (0.615, 0.004, "8f7443"), (0.885, 0.004, "8f7443"), (0.5, 0.010, "3a2b1c"), (0.0, 0.010, "3a2b1c")):
        put(image, np.abs(x - at) - wide, code, 0.004)
    return grain(image, 0.12, 20)


def carpet_rose():
    """Scattered rosebuds."""
    def motifs(image, x, y):
        for cx, cy, turn in ((0.22, 0.24, 0.3), (0.72, 0.56, 2.2), (0.30, 0.82, 4.1)):
            for a in (turn, turn + 2.6):
                put(image, oval(x, y, cx + 0.07 * np.cos(a), cy + 0.07 * np.sin(a), 0.035, 0.028), "46503f", 0.012)
            put(image, np.hypot(x - cx, y - cy) - 0.05, "7c5358", 0.012)
            put(image, np.hypot(x - cx - 0.008, y - cy) - 0.022, "96686a", 0.012)
    return _tiles(motifs, 256, "56404a")


def carpet_green():
    """The card room's: nearly black green with small gold trefoils."""
    def motifs(image, x, y):
        for cx, cy in ((0.25, 0.25), (0.75, 0.75)):
            for dx, dy in ((0.0, 0.032), (-0.03, -0.014), (0.03, -0.014)):
                put(image, np.hypot(x - cx - dx, y - cy - dy) - 0.027, "4f4628", 0.008)
            put(image, capsule(x, y, cx, cy, cx, cy - 0.07, 0.007), "4f4628", 0.008)
    return _tiles(motifs, 256, "1b2421")


def carpet_wine():
    """The director's: a narrow trellis."""
    def motifs(image, x, y):
        for off in (0.0, 0.5):
            put(image, np.abs(((x + y + off) % 1) - 0.5) / 1.41 - 0.008, "55261f", 0.008)
            put(image, np.abs(((x - y + off) % 1) - 0.5) / 1.41 - 0.008, "55261f", 0.008)
        for cx, cy in ((0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)):
            put(image, np.hypot(x - cx, y - cy) - 0.028, "6d5430", 0.008)
    return _tiles(motifs, 256, "35171a")


def _bordered(w, h, field, bands):
    """A rug's ground with stripes all round. bands: distance from the edge, half width, colour."""
    image, x, y = canvas(w, h, field)
    edge = np.minimum(np.minimum(x, w / h - x), np.minimum(y, 1 - y))
    for at, wide, code in bands:
        put(image, np.abs(edge - at) - wide, code, 0.004)
    return image, x, y, edge


def rug_card():
    """Black-red with a great eight-pointed star under the table and a gold thread round it."""
    image, x, y, _ = _bordered(1000, 940, "2b1216", ((0.02, 0.02, "17100f"), (0.065, 0.005, "7d6434"), (0.115, 0.028, "17100f"), (0.16, 0.005, "7d6434")))
    u, v = x - 1000 / 940 / 2, y - 0.5
    r, turn = np.hypot(u, v), np.arctan2(v, u)
    put(image, r - 0.25 - 0.08 * np.abs(np.cos(4 * turn)) ** 3, "45191c", 0.004)
    put(image, np.abs(r - 0.21) - 0.004, "7d6434", 0.004)
    put(image, r - 0.11 - 0.07 * np.abs(np.cos(4 * turn + np.pi / 2)) ** 6, "17100f", 0.004)
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        for d in ((0.0, 0.022), (-0.02, -0.01), (0.02, -0.01)):
            put(image, np.hypot(u - 0.40 * np.cos(a) - d[0], v - 0.40 * np.sin(a) - d[1]) - 0.018, "7d6434", 0.004)
    return grain(image, 0.45, 40)


def rug_rose():
    """Pale old rose with an oval of flowers."""
    image, x, y, _ = _bordered(960, 640, "8a5f66", ((0.02, 0.02, "3f2a33"), (0.07, 0.012, "b3988a"), (0.11, 0.004, "3f2a33")))
    u, v = x - 0.75, y - 0.5
    put(image, oval(u, v, 0, 0, 0.52, 0.30), "b59c92", 0.006)
    put(image, oval(u, v, 0, 0, 0.45, 0.24), "6f4752", 0.006)
    rng = np.random.default_rng(8)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 19)[:-1]):
        cx, cy = 0.485 * np.cos(a), 0.27 * np.sin(a)
        put(image, oval(u, v, cx + 0.03 * np.cos(a + 1.6), cy + 0.03 * np.sin(a + 1.6), 0.034, 0.02), "55614c", 0.008)
        put(image, np.hypot(u - cx, v - cy) - rng.uniform(0.022, 0.034), "7c3f48" if i % 2 else "d3bfae", 0.008)
    for r, code in ((0.13, "b59c92"), (0.095, "7c3f48"), (0.06, "d3bfae"), (0.03, "7c3f48")):
        put(image, np.hypot(u, v) - r * (1 + 0.14 * np.cos(6 * np.arctan2(v, u) + r * 40)), code, 0.008)
    return grain(image, 0.4, 40)


def rug_office():
    """Dark blue and tobacco, a medallion and four corners."""
    image, x, y, edge = _bordered(960, 720, "1d2537", ((0.025, 0.025, "3a1c18"), (0.095, 0.04, "6c5330"), (0.15, 0.006, "3a1c18")))
    u, v = x - 960 / 720 / 2, y - 0.5
    for i in range(48):
        put(image, np.hypot(x - (i + 0.5) * 960 / 720 / 48, np.minimum(y, 1 - y) - 0.095) - 0.015, "1d2537", 0.004)
        put(image, np.hypot(y - (i + 0.5) / 48, np.minimum(x, 960 / 720 - x) - 0.095) - 0.015, "1d2537", 0.004)
    r, turn = np.hypot(u / 1.3, v), np.arctan2(v, u / 1.3)
    for size, lobes, code in ((0.24, 12, "6c5330"), (0.20, 12, "3a1c18"), (0.13, 8, "8a7048"), (0.08, 8, "1d2537"), (0.035, 4, "8a7048")):
        put(image, r - size * (1 + 0.11 * np.cos(lobes * turn)), code, 0.006)
    for s in (-1, 1):
        for t in (-1, 1):
            d = np.hypot(u - s * 0.49, v - t * 0.33)
            put(image, np.maximum(d - 0.14, 0.155 - edge), "3a1c18", 0.006)
            put(image, np.maximum(d - 0.07, 0.155 - edge), "6c5330", 0.006)
    return grain(image, 0.45, 40)


def rug_ours():
    """Woven by hand in broad warm stripes, like one from home."""
    image, x, y = canvas(960, 640, "a8782e")
    stripes = ((0.035, "8c3426"), (0.012, "d8c7a0"), (0.055, "a8782e"), (0.012, "2f5d5a"), (0.03, "d8c7a0"), (0.012, "8c3426"),
               (0.05, "2f5d5a"), (0.012, "a8782e"), (0.022, "d8c7a0"))
    at, i = 0.0, 0
    wob = x + 0.004 * np.sin(y * 31) + 0.003 * np.sin(y * 83)
    while at < 1.5:
        wide, code = stripes[i % len(stripes)]
        image[(wob >= at) & (wob < at + wide)] = hexa(code)
        at, i = at + wide, i + 1
    weave = 0.88 + 0.24 * ((np.sin(y * 576) * np.sin(x * 160)) > 0)[..., None]
    return grain(np.clip(image * weave * 0.82, 0, 1), 0.4, 30)


def runner_fan():
    """The corridor's long carpet: fans one behind the other, as on its walls."""
    image, x, y = canvas(6144, 512, "2a1a22")
    at = x % 0.5
    for off in (-0.5, 0.0, 0.5):
        for cx, cy in ((0.25, 0.20), (0.0, 0.50), (0.5, 0.50)):
            across, up = y - cy, at - cx - off
            r = np.hypot(across, up)
            for size, code, wide in ((0.23, "8a6a38", 0.008), (0.17, "5d2730", 0.022), (0.10, "8a6a38", 0.006)):
                put(image, np.maximum(np.abs(r - size) - wide, -up), code, 0.004, 0.9)
    side = np.minimum(y, 1 - y)
    for far, wide, code in ((0.03, 0.03, "150f12"), (0.085, 0.012, "8a6a38"), (0.13, 0.022, "1f3a3c"), (0.175, 0.006, "8a6a38")):
        put(image, np.abs(side - far) - wide, code, 0.004)
    worn = 0.82 + 0.36 * np.exp(-(((y - 0.5) / 0.2) ** 2))
    return grain(np.clip(image * worn[..., None], 0, 1), 0.45, 40)


def painting():
    """The cover of their song, for the wall of room 22. Half its size is more than any camera sees."""
    return own("painting", lambda: canvas(64, 64, "2a2450")[0])[::2, ::2]


def quilt():
    """Patchwork in mustard, teal and cream, quilted in diamonds."""
    image, x, y = canvas(1024, 1024, "000000")
    rng, n = np.random.default_rng(14), 8
    codes = np.array([hexa(c) for c in ("b07c1c", "1f5d60", "cdbf9c", "7c2c22", "2f4256", "c79a4a", "3d7371")])
    i, j = (x * n).astype(int).clip(0, n - 1), (y * n).astype(int).clip(0, n - 1)
    pick = rng.permutation(np.arange(n * n * 2) % len(codes)).reshape(2, n, n)
    u, v = x * n - i, y * n - j
    half = np.where((i + j) % 2, u + v > 1, u > v)
    image[:] = codes[np.where(half, pick[0][i, j], pick[1][i, j])]
    seam = np.minimum(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)), np.where((i + j) % 2, np.abs(u + v - 1), np.abs(u - v)))
    put(image, (seam - 0.022) / n, "2a2018", 0.003, 0.55)
    stitch = np.minimum(np.abs((x * 16) % 1 - 0.5), np.abs((y * 16) % 1 - 0.5))
    put(image, (stitch - 0.02) / 16, "e0d6ba", 0.002, 0.25)
    return grain(image, 0.25, 90)


# ------------------------------------------------------------------------------------------------------- pictures

def screen():
    """Two herons in the reeds on old gold paper, for a folding screen."""
    image, x, y = canvas(1000, 1000, "9b8250")
    image *= 0.82 + 0.3 * fbm(np.stack([x.ravel() * 3, y.ravel() * 3, 0 * x.ravel()], 1), 4, 3).reshape(x.shape)[..., None]
    put(image, y - 0.17 - 0.02 * np.sin(x * 9), "5d6f68", 0.02, 0.8)
    rng = np.random.default_rng(3)
    for _ in range(70):
        a, tall, lean = rng.uniform(0, 1), rng.uniform(0.2, 0.62), rng.uniform(-0.12, 0.12)
        stroke(image, a, 0.03, a + lean, tall, 0.0028, "3b4a34", 0.004, 0.8)
        if rng.random() < 0.4:
            put(image, oval(x, y, a + lean, tall, 0.007, 0.03), "4a2f1c", 0.004)
    for cx, s, h in ((0.33, 1, 1.0), (0.70, -1, 0.78)):
        for dx in (-0.012, 0.022):
            put(image, capsule(x, y, cx + dx, 0.09, cx + dx * 0.5, 0.36 * h, 0.004), "2b2a26")
        put(image, oval(x * 0.9 + y * 0.35 * s, y * 0.9 - x * 0.35 * s, cx * 0.9 + 0.43 * h * 0.35 * s, 0.43 * h * 0.9 - cx * 0.35 * s,
                        0.105 * h, 0.052 * h), "c9ccc4", 0.006)
        neck = [(cx + 0.07 * s, 0.47 * h), (cx + 0.12 * s, 0.56 * h), (cx + 0.07 * s, 0.65 * h), (cx + 0.10 * s, 0.75 * h)]
        for (a, b), (c, d) in zip(neck, neck[1:]):
            put(image, capsule(x, y, a, b, c, d, 0.014 * h), "c9ccc4", 0.006)
        put(image, capsule(x, y, cx + 0.10 * s, 0.76 * h, cx + 0.21 * s, 0.745 * h, 0.006), "b07c2c", 0.004)
        put(image, capsule(x, y, cx + 0.09 * s, 0.775 * h, cx - 0.01 * s, 0.80 * h, 0.004), "20262c", 0.004)
    put(image, np.hypot(x - 0.80, y - 0.82) - 0.07, "d8c89a", 0.01, 0.7)
    return grain(image, 0.3, 50)


def director():
    """Director Quell, life-size, in evening dress. He looks down at whoever stands at the safe."""
    image, x, y = canvas(700, 1000, "1c1712")
    image += (hexa("4a3a24") - image) * np.clip(1 - np.hypot(x - 0.42, y - 0.72) / 0.5, 0, 1)[..., None]
    put(image, np.maximum(np.abs(x - 0.60) - 0.10, y - 0.95), "3f1213", 0.05, 0.7)                 # curtain
    put(image, np.maximum(np.abs(x - 0.35) - 0.17 - 0.05 * (0.62 - y), y - 0.64), "0b0a0a", 0.012)
    put(image, oval(x, y, 0.35, 0.60, 0.185, 0.09), "0b0a0a", 0.012)
    for s in (-1, 1):
        put(image, capsule(x, y, 0.35 + s * 0.17, 0.57, 0.35 + s * 0.20, 0.30, 0.045), "0d0c0c", 0.01)
        put(image, oval(x, y, 0.35 + s * 0.20, 0.245, 0.028, 0.045), "c9c3b0", 0.01)
        put(image, capsule(x, y, 0.35 + s * 0.02, 0.36, 0.35 + s * 0.085, 0.64, 0.012), "1a1a1c", 0.006)
    put(image, np.maximum(np.abs(x - 0.35) - 0.012 - 0.055 * (y - 0.38) / 0.28, np.maximum(0.36 - y, y - 0.66)), "cbc4b0", 0.006)
    put(image, capsule(x, y, 0.21, 0.60, 0.47, 0.34, 0.016), "7d1a1c", 0.006)                        # sash
    put(image, np.maximum(np.abs(x - 0.35) - 0.045, np.abs(y - 0.665) - 0.014 - 0.2 * np.abs(x - 0.35)), "d2cbb8", 0.005)
    put(image, oval(x, y, 0.35, 0.78, 0.078, 0.108), "b08a68", 0.012)
    put(image, oval(x, y, 0.39, 0.77, 0.045, 0.095), "7f5a3e", 0.06, 0.6)
    put(image, np.maximum(oval(x, y, 0.35, 0.80, 0.086, 0.105), 0.825 - y + 0.9 * np.abs(x - 0.33)), "1f1813", 0.01)
    for s in (-1, 1):
        put(image, oval(x, y, 0.35 + s * 0.031, 0.787, 0.014, 0.006), "d8d0bc", 0.004)
        put(image, oval(x, y, 0.35 + s * 0.031 - 0.004, 0.784, 0.006, 0.006), "14100c", 0.003)
        put(image, capsule(x, y, 0.35 + s * 0.016, 0.803, 0.35 + s * 0.050, 0.806, 0.0035), "1f1813", 0.004)
        put(image, capsule(x, y, 0.35 + s * 0.006, 0.733, 0.35 + s * 0.042, 0.727, 0.007), "1f1813", 0.006)
        put(image, capsule(x, y, 0.35 + s * 0.042, 0.727, 0.35 + s * 0.058, 0.740, 0.0035), "1f1813", 0.004)
    put(image, capsule(x, y, 0.352, 0.785, 0.356, 0.750, 0.007), "93694a", 0.01)
    put(image, np.abs(np.hypot(x - 0.319, y - 0.787) - 0.021) - 0.0022, "c7a257", 0.003)             # monocle
    put(image, capsule(x, y, 0.335, 0.712, 0.368, 0.712, 0.003), "7a3b30", 0.004)
    for a in range(5):
        put(image, np.hypot(x - 0.35, y - 0.40 - 0.05 * a) - 0.005, "c7a257", 0.003)
    put(image, np.hypot(x - 0.25, y - 0.53) - 0.018, "c7a257", 0.004)
    put(image, np.hypot(x - 0.25, y - 0.53) - 0.009, "7d1a1c", 0.004)
    return grain(image, 0.35, 60)


def _section(paper, ink, water, red, worn):
    """The mountain cut open: the house, and under six of its rooms the shafts that lead to one spring."""
    image, x, y = canvas(1200, 800, paper)
    line = 0.52 + 0.10 * np.exp(-((x[0] - 1.35) / 0.25) ** 2) - 0.03 * np.sin(x[0] * 5)
    put(image, np.abs(y - line[None]) - 0.0022, ink, 0.003)
    rng = np.random.default_rng(9)
    for _ in range(420):                                                                            # hatched rock
        a, b = rng.uniform(0.04, 1.46), rng.uniform(0.05, 0.50)
        stroke(image, a, b, a + 0.018, b + 0.018, 0.0006, ink, 0.002, 0.45)
    for a, b, c, d in ((0.22, 0.52, 1.05, 0.66), (0.22, 0.66, 1.05, 0.78), (0.50, 0.40, 1.05, 0.52), (1.05, 0.52, 1.28, 0.70),
                       (0.10, 0.52, 0.22, 0.90)):
        put(image, np.maximum(np.abs(x - (a + c) / 2) - (c - a) / 2, np.abs(y - (b + d) / 2) - (d - b) / 2), paper, 0.002)
        put(image, np.abs(np.maximum(np.abs(x - (a + c) / 2) - (c - a) / 2, np.abs(y - (b + d) / 2) - (d - b) / 2)) - 0.0022, ink, 0.003)
    for a in (0.38, 0.55, 0.72, 0.88):
        put(image, np.maximum(np.abs(x - a) - 0.0014, np.abs(y - 0.65) - 0.13), ink, 0.002)
        put(image, np.maximum(np.abs(x - a - 0.05) - 0.018, np.abs(y - 0.73) - 0.026), ink, 0.002, 0.5)
    put(image, np.abs(np.maximum(np.abs(x - 0.635) + 0.9 * (y - 0.78), 0.78 - y) - 0.10) - 0.0022 + 9 * (y < 0.78), ink, 0.003)
    put(image, oval(x, y, 0.72, 0.13, 0.36, 0.055), water, 0.01, 0.75)
    for i, (a, top) in enumerate(((0.16, 0.52), (0.60, 0.40), (0.72, 0.40), (0.90, 0.40), (0.46, 0.66), (1.16, 0.52))):
        put(image, capsule(x, y, a, top - 0.005, 0.72 + (a - 0.72) * 0.55, 0.13, 0.0095), water, 0.004, 0.75)
        put(image, np.maximum(np.abs(x - a) - 0.020, np.abs(y - top) - 0.006), red if i == 4 else ink, 0.002)
        put(image, np.abs(np.hypot(x - a, y - top - 0.035) - 0.014) - 0.0016, red, 0.002)
        for k in range(i + 1):                                                                      # numbered with strokes
            put(image, np.maximum(np.abs(x - a + 0.0035 * (i / 2 - k) * 1.2) - 0.0007, np.abs(y - top - 0.035) - 0.007), red, 0.0015)
    put(image, np.abs(np.maximum(np.abs(x - 0.75) - 0.72, np.abs(y - 0.5) - 0.47)) - 0.002, ink, 0.003)
    for row in range(5):
        put(image, np.maximum(np.abs(y - 0.90 + 0.017 * row) - 0.0022, np.abs(x - 1.20) - 0.17 + 0.02 * row), ink, 0.002, 0.7)
    return grain(image, worn, 9)


def spring_map():
    return _section("c4b48a", "3a2c1c", "3f7f86", "8f2016", 0.3)


def blueprint():
    return _section("2f5273", "c9d6da", "8fc4cf", "d0705a", 0.25)


def _pencil(w, h):
    image, x, y = canvas(w, h, "d9d2bf")
    return grain(image, 0.05, 60), x, y


def drawing_1():
    """Until Jhon's own drawing is there: mountains in pencil."""
    def lines():
        image, x, y = _pencil(480, 640)
        rng = np.random.default_rng(4)
        for base, tall, seed in ((0.60, 0.26, 2), (0.45, 0.16, 5), (0.30, 0.08, 9)):
            ridge = base + tall * (2 * fbm(np.stack([x[0] * 4, 0 * x[0] + seed, 0 * x[0]], 1), 5, seed) - 1)
            put(image, np.abs(y - ridge[None]) - 0.0018, "3d3a38", 0.004, 0.9)
            for _ in range(70):
                a = rng.uniform(0.03, 0.70)
                top = np.interp(a, x[0], ridge)
                stroke(image, a, top - 0.01, a - 0.03, top - rng.uniform(0.03, 0.09), 0.0008, "57534f", 0.003, 0.6)
        put(image, np.abs(np.hypot(x - 0.55, y - 0.86) - 0.045) - 0.0015, "3d3a38", 0.003, 0.8)
        return image
    return own("drawing_1", lines)


def drawing_2():
    """And the cable car."""
    def lines():
        image, x, y = _pencil(480, 640)
        put(image, np.abs(y - 0.86 + 0.18 * x) - 0.0015, "3d3a38", 0.003, 0.9)
        put(image, capsule(x, y, 0.36, 0.795, 0.40, 0.62, 0.003), "3d3a38", 0.003, 0.9)
        cabin = np.maximum(np.abs(x - 0.40) - 0.17, np.abs(y - 0.49) - 0.12) - 0.015
        put(image, np.abs(cabin) - 0.0018, "3d3a38", 0.003)
        for a in (0.30, 0.40, 0.50):
            put(image, np.abs(np.maximum(np.abs(x - a) - 0.04, np.abs(y - 0.53) - 0.05)) - 0.0014, "3d3a38", 0.003)
        for a in (0.365, 0.435):                                                                    # two people at the window
            put(image, np.abs(np.hypot(x - a, y - 0.525) - 0.018) - 0.0014, "3d3a38", 0.003)
        for i in range(46):
            stroke(image, 0.24 + i * 0.007, 0.385, 0.22 + i * 0.007, 0.365, 0.0008, "57534f", 0.003, 0.6)
        ridge = 0.20 + 0.10 * (2 * fbm(np.stack([x[0] * 5, 0 * x[0], 0 * x[0]], 1), 5, 6) - 1)
        put(image, np.abs(y - ridge[None]) - 0.0018, "3d3a38", 0.004, 0.9)
        return image
    return own("drawing_2", lines)


def book():
    """The cover of "El Laberinto del Olvido". Until the real one is there: a round maze with a light in the middle."""
    def maze():
        image, x, y = canvas(600, 880, "16323a")
        image += (hexa("2f6468") - image) * np.clip(1 - np.hypot(x - 0.34, y - 0.40) / 0.45, 0, 1)[..., None]
        r, turn, rng = np.hypot(x - 0.34, y - 0.38), np.arctan2(y - 0.38, x - 0.34), np.random.default_rng(6)
        for i in range(1, 9):
            gap = np.abs(np.angle(np.exp(1j * (turn - rng.uniform(0, 6.3))))) * r < 0.016
            put(image, np.where(gap, 1, np.abs(r - 0.033 * i) - 0.0035), "d8c48a", 0.003)
            a = rng.uniform(0, 6.3)
            put(image, capsule(x - 0.34, y - 0.38, 0.033 * i * np.cos(a), 0.033 * i * np.sin(a), 0.033 * (i - 1) * np.cos(a),
                               0.033 * (i - 1) * np.sin(a), 0.0035), "d8c48a", 0.003)
        put(image, r - 0.014, "ffca6a", 0.02)
        return image
    return own("book", maze)


def rose():
    """Round window: a spring that rises under stars."""
    image, x, y = canvas(800, 800, "16264a")
    u, v = x - 0.5, y - 0.5
    r, turn = np.hypot(u, v), np.arctan2(v, u)
    rng = np.random.default_rng(12)
    outer = (turn / (2 * np.pi) * 16).astype(int) % 16
    image[r > 0.36] = np.array([hexa(c) for c in ("1f4f7a", "7a2f2a", "2d6e62", "a5772a")])[outer % 4][r > 0.36]
    put(image, np.abs(r - 0.36) - 0.012, "c79a3a", 0.004)
    image[(r < 0.35) & (v < -0.10)] = hexa("1f6f72")
    for k in range(5):
        a = (k - 2) * 0.38
        for t in np.linspace(0, 1, 9):
            put(image, np.hypot(u - np.sin(a) * 0.17 * t, v + 0.12 - 0.34 * t + 0.42 * t * t * abs(np.sin(a))) - 0.016 * (1.2 - 0.5 * t),
                "a8e0d0", 0.004)
    for _ in range(9):
        a, b = rng.uniform(0.2, np.pi - 0.2), rng.uniform(0.17, 0.32)
        cx, cy = b * np.cos(a), b * np.sin(a) * 0.95
        t = np.arctan2(v - cy, u - cx)
        put(image, np.hypot(u - cx, v - cy) - 0.013 * (1.2 + 0.8 * np.cos(5 * t)), "f2d98a", 0.004)
    lead = np.abs(np.angle(np.exp(1j * 16 * turn))) / 16 * r
    put(image, np.where(r > 0.36, lead - 0.004, 1), "0a0d10", 0.003)
    cells = np.abs(((x * 7 + 0.3 * np.sin(y * 9)) % 1) - 0.5), np.abs(((y * 7 + 0.3 * np.sin(x * 11)) % 1) - 0.5)
    put(image, np.where(r < 0.35, np.minimum(*cells) / 7 - 0.0022, 1), "0a0d10", 0.003)
    return grain(image, 0.5, 14)


def frost_flowers():
    """White where ice grows: ferns from the edges, and a place in the middle that a hand has wiped."""
    image, x, y = canvas(560, 610, "000000")
    wide, rng = 560 / 610, np.random.default_rng(5)
    def fern(px, py, a, long, depth):
        for i in range(5):
            qx, qy = px + long / 5 * np.cos(a), py + long / 5 * np.sin(a)
            stroke(image, px, py, qx, qy, 0.0035 * depth, "ffffff", 0.004, 0.85)
            if depth > 1:
                for s in (-1, 1):
                    fern(qx, qy, a + s * 0.85, long * 0.36 * (1.15 - i / 6), depth - 1)
            px, py, a = qx, qy, a + rng.uniform(-0.16, 0.16)
    for _ in range(17):
        side, t = rng.integers(4), rng.uniform(0, 1)
        px, py, a = ((t * wide, 0, np.pi / 2), (t * wide, 1, -np.pi / 2), (0, t, 0), (wide, t, np.pi))[side]
        fern(px, py, a + rng.uniform(-0.5, 0.5), rng.uniform(0.28, 0.5), 3)
    edge = np.minimum(np.minimum(x, wide - x), np.minimum(y, 1 - y))
    cloud = fbm(np.stack([x.ravel() * 6, y.ravel() * 6, 0 * x.ravel()], 1), 5, 7).reshape(x.shape)
    image = np.maximum(image, np.clip((0.26 - edge) * 3 + (cloud - 0.42) * 2.2, 0, 0.92)[..., None])
    for px, py, qx, qy in ((0.36, 0.44, 0.60, 0.52), (0.36, 0.51, 0.62, 0.59), (0.38, 0.58, 0.60, 0.65)):      # one hand
        image *= (1 - np.clip(0.5 - capsule(x, y, px, py, qx, qy, 0.048) / 0.02, 0, 1))[..., None]
    return image
