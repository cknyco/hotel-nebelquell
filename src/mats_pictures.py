"""Pictures drawn with NumPy: wallpaper, rugs, paintings, dials, papers and the view outside. All return (H, W, 3) sRGB."""
import numpy as np

from meshlib import fbm


def hexa(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def canvas(w, h, code):
    """Image, and coordinates in units of the height: x to the right, y up."""
    x, y = np.meshgrid((np.arange(w) + 0.5) / h, 1 - (np.arange(h) + 0.5) / h)
    return np.ones((h, w, 1)) * hexa(code), x, y


def put(image, distance, code, soft=0.004, alpha=1.0):
    """Paints where the signed distance is negative."""
    a = np.clip(0.5 - distance / soft, 0, 1)[..., None] * alpha
    image += (hexa(code) - image) * a


def capsule(x, y, x0, y0, x1, y1, r):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(x - x0 - t * dx, y - y0 - t * dy) - r


def oval(x, y, cx, cy, rx, ry):
    return (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)


def grain(image, amount, scale=60, seed=3):
    h, w, _ = image.shape
    x, y = np.meshgrid(np.arange(w) / h, np.arange(h) / h)
    n = fbm(np.stack([x.ravel() * scale, y.ravel() * scale, 0 * x.ravel()], 1), 3, seed).reshape(h, w)
    return np.clip(image * (1 + amount * (2 * n[..., None] - 1)), 0, 1)


# ----------------------------------------------------------------------------------------------------- wallpaper

def _tiles(motifs, size, code):
    """A repeating square; every motif is drawn nine times so that it runs over the edges."""
    image, x, y = canvas(size, size, code)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            motifs(image, x + ox, y + oy)
    return image


def paper_pine():
    def motifs(image, x, y):
        for cx, cy, lean in ((0.25, 0.1, 1), (0.75, 0.6, -1)):
            put(image, capsule(x, y, cx, cy, cx + 0.05 * lean, cy + 0.36, 0.008), "3f543e")
            for i in range(9):
                t = i / 9
                for side in (-1, 1):
                    bx, by = cx + 0.05 * lean * t, cy + 0.36 * t + 0.02
                    put(image, capsule(x, y, bx, by, bx + side * 0.12 * (1 - t * 0.75), by + 0.07, 0.0078), "3f543e")
            put(image, oval(x, y, cx + 0.05 * lean, cy - 0.035, 0.022, 0.04), "c4aa6c")
    image = _tiles(motifs, 512, "8d9b7e")
    _, x, _ = canvas(512, 512, "000000")
    put(image, np.abs(x % 0.5 - 0.0) - 0.006, "a58d58", alpha=0.7)
    return image


def paper_drop():
    def motifs(image, x, y):
        for cx, cy in ((0.25, 0.25), (0.75, 0.75)):
            ring = np.abs(np.abs(x - cx) / 0.25 + np.abs(y - cy) / 0.25 - 1 + 0.12 * np.cos(8 * np.pi * (y - cy))) - 0.035
            put(image, ring * 0.25, "d0b878", 0.006, 0.9)
            put(image, np.maximum(oval(x, y, cx, cy - 0.03, 0.06, 0.06), -1), "b9c6ca", 0.006)
            put(image, capsule(x, y, cx, cy + 0.0, cx, cy + 0.10, 0.018), "b9c6ca", 0.03)
            put(image, oval(x, y, cx, cy - 0.035, 0.03, 0.03), "31404a")
    return _tiles(motifs, 512, "71838c")


def paper_leaf():
    def motifs(image, x, y):
        for cx, cy, flip in ((0.2, 0.3, 1), (0.7, 0.8, -1)):
            for k in range(5):
                a = np.pi / 2 + flip * 0.15 + (k - 2) * 0.62
                tip = cx + 0.2 * np.cos(a), cy + 0.2 * np.sin(a)
                put(image, capsule(x, y, cx, cy, *tip, 0.004), "b1854a")
                put(image, oval(x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a),
                                cx * np.cos(a) + cy * np.sin(a) + 0.13, -cx * np.sin(a) + cy * np.cos(a), 0.075, 0.026), "b98150")
            put(image, oval(x, y, cx, cy - 0.02, 0.026, 0.026), "c39a5a")
    return _tiles(motifs, 512, "8a4a38")


# --------------------------------------------------------------------------------------------------- rugs, mosaic

def _woven(w, h, repeat):
    """Border bands and rows of stars, computed knot by knot. repeat: stars along the long side."""
    image, x, y = canvas(w, h, "4a1814")
    aspect = w / h
    edge = np.minimum(np.minimum(x, aspect - x), np.minimum(y, 1 - y))
    cell = aspect / repeat
    rows = max(1, round(0.7 / cell))
    u, v = np.abs((x / cell) % 1 - 0.5), np.abs(((y - 0.5) * rows / 0.7 + rows / 2) % 1 - 0.5)
    star = np.maximum(u + v, 1.6 * np.minimum(u, v))
    for limit, code in ((0.46, "1f2a33"), (0.38, "a08250"), (0.33, "5e1f18"), (0.2, "1f2a33"), (0.1, "b59a64")):
        put(image, star - limit, code, 0.03)
    for limit, code in ((0.15, "1f2a33"), (0.135, "a08250"), (0.12, "3d1512"), (0.04, "a08250"), (0.025, "1f2a33")):
        put(image, edge - limit, code, 0.004)
    along = np.where(np.minimum(x, aspect - x) < np.minimum(y, 1 - y), y, x)
    wave = np.abs((along * 9) % 1 - 0.5) * 0.09 + 0.057
    put(image, np.abs(edge - wave) - 0.010, "8f7347", 0.006)
    return grain(image, 0.45, 40)


def rug():
    return _woven(1280, 960, 4)


def runner():
    image = _woven(5120, 420, 24)
    x = np.linspace(-1, 1, 420)[:, None, None]
    return image * (0.75 + 0.45 * np.exp(-(x / 0.35) ** 2))     # worn paler down the middle


def mosaic():
    """Mountains, waves and swallows in small stones."""
    w, h = 400, 36
    x, y = np.meshgrid(np.arange(w), np.arange(h)[::-1])
    image = np.ones((h, w, 1)) * hexa("9aa79c")
    ridge = 17 + 9 * np.abs((x / 25.0) % 2 - 1) + 4 * np.abs((x / 11.0) % 2 - 1)
    image[y < ridge] = hexa("3a6a70")
    image[(y < ridge) & (y > ridge - 4)] = hexa("c9c7b4")
    for level, code in ((14, "1f4a52"), (9, "b08a3c"), (7, "163840")):
        image[y < level + 2.5 * np.sin(x / 5.0)] = hexa(code)
    image[(y < 2) | (y > h - 3)] = hexa("a8842f")
    image *= 0.72 + 0.5 * np.random.default_rng(5).random((h, w, 1))
    big = image.repeat(8, 0).repeat(8, 1)
    big[::8], big[:, ::8] = 0.16, 0.16
    return np.clip(big, 0, 1)


# ------------------------------------------------------------------------------------------------------ paintings

def _ridges(image, x, y, layers, seed):
    for i, (base, height, code) in enumerate(layers):
        line = fbm(np.stack([x[0] * (1.6 + i), 0 * x[0] + i * 9, 0 * x[0]], 1), 6, seed + i)
        put(image, y - (base + height * (2 * line - 1))[None], code, 0.006)


def _firs(image, x, y, xs, ground, code):
    rng = np.random.default_rng(8)
    for cx in xs:
        size = rng.uniform(0.07, 0.17)
        t = np.clip((y - ground) / size, 0, 1)
        jag = 0.75 + 0.25 * np.abs((t * 7) % 1)
        put(image, np.maximum(np.abs(x - cx) - size * 0.24 * (1 - t) * jag, np.maximum(ground - y, y - ground - size)), code, 0.003)


def night():
    """The valley outside: snowlight, ridges, firs."""
    image, x, y = canvas(1536, 512, "0a1424")
    image += (hexa("6f94c4") - image) * np.clip(1.15 - 1.1 * np.abs(y - 0.42) / 0.5, 0, 1)[..., None] ** 1.6
    _ridges(image, x, y, ((0.55, 0.22, "35547e"), (0.40, 0.16, "223a5c"), (0.27, 0.08, "14243c")), 21)
    _firs(image, x, y, np.linspace(0.02, 2.98, 44), 0.14, "070d16")
    put(image, y - 0.16 - 0.02 * np.sin(x * 5), "35527a", 0.03)
    flakes = np.random.default_rng(2).random(image.shape[:2]) > 0.9985
    image[flakes | np.roll(flakes, 1, 0) | np.roll(flakes, 1, 1)] = hexa("a9c3e6")
    return np.clip(image, 0, 1)


def landscape():
    """Oil painting: dusk, a hut with one lit window."""
    image, x, y = canvas(960, 480, "3d3a4c")
    image += (hexa("c98a5a") - image) * np.clip(1 - np.abs(y - 0.5) / 0.35, 0, 1)[..., None]
    _ridges(image, x, y, ((0.62, 0.2, "8d7a80"), (0.45, 0.14, "5c5a6c"), (0.30, 0.08, "b8b4b4")), 40)
    _firs(image, x, y, np.r_[np.linspace(0.05, 0.6, 9), np.linspace(1.5, 1.95, 8)], 0.24, "1c2320")
    put(image, np.maximum(np.abs(x - 1.1) - 0.11, np.abs(y - 0.29) - 0.06), "2f211a")
    put(image, np.maximum(np.abs(x - 1.1) - 0.15 + (y - 0.35) * 1.4, np.maximum(0.35 - y, y - 0.43)), "cfcac4")
    put(image, np.maximum(np.abs(x - 1.13) - 0.022, np.abs(y - 0.29) - 0.025), "f2b04c")
    return grain(image * 0.85, 0.35, 70)


def founder():
    """The founder of the Kurhaus: white side whiskers, dark coat, a glass of spring water."""
    image, x, y = canvas(640, 820, "2a1f16")
    image += (hexa("5b4a30") - image) * np.clip(1 - np.hypot(x - 0.45, y - 0.65) / 0.45, 0, 1)[..., None]
    put(image, oval(x, y, 0.39, 0.10, 0.34, 0.36), "15120f", 0.02)
    put(image, np.maximum(np.abs(x - 0.39) - 0.07 * (y - 0.18) / 0.25, np.maximum(0.18 - y, y - 0.45)), "b9ad93", 0.01)
    put(image, np.maximum(np.abs(x - 0.39) - 0.02, np.maximum(0.22 - y, y - 0.44)), "3b1a14", 0.01)
    put(image, oval(x, y, 0.39, 0.60, 0.115, 0.155), "a87f5e", 0.03)
    put(image, oval(x, y, 0.44, 0.60, 0.06, 0.13), "7b5638", 0.09, 0.7)
    for side in (-1, 1):
        put(image, oval(x, y, 0.39 + side * 0.095, 0.54, 0.035, 0.095), "b7ad9b", 0.03)
        put(image, oval(x, y, 0.39 + side * 0.043, 0.625, 0.016, 0.009), "1d130d", 0.012)
        put(image, capsule(x, y, 0.39 + side * 0.02, 0.655, 0.39 + side * 0.068, 0.658, 0.006), "8f8575", 0.012)
    put(image, oval(x, y, 0.39, 0.725, 0.105, 0.045), "a79c88", 0.03)
    put(image, capsule(x, y, 0.395, 0.62, 0.40, 0.575, 0.010), "8d6446", 0.02)
    put(image, capsule(x, y, 0.35, 0.532, 0.43, 0.532, 0.010), "a59a88", 0.02)
    put(image, np.maximum(np.abs(x - 0.60) - 0.035, np.abs(y - 0.22) - 0.055), "7f938c", 0.012, 0.8)
    put(image, oval(x, y, 0.60, 0.15, 0.06, 0.04), "8f6a4c", 0.03)
    return grain(image, 0.4, 60)


# --------------------------------------------------------------------------------------------------- dials, papers

def _dial(code, ticks, sweep, red=None):
    image, x, y = canvas(512, 512, code)
    u, v = x - 0.5, y - 0.5
    turn, r = np.arctan2(u, v), np.hypot(u, v)
    for i in range(ticks + 1):
        a = sweep * (i / ticks - 0.5) * 2
        long = 0.10 if i % 5 == 0 else 0.045
        put(image, capsule(u, v, np.sin(a) * 0.45, np.cos(a) * 0.45, np.sin(a) * (0.45 - long), np.cos(a) * (0.45 - long),
                           0.008 if i % 5 == 0 else 0.0035), "1c1712")
    if red:
        put(image, np.maximum(np.abs(r - 0.40) - 0.014, np.abs(turn - red) - 0.4), "9a2015")
    put(image, 0.478 - r, "2a221a")
    return grain(image, 0.2, 12)


def clock_face():
    return _dial("cfc4a4", 60, np.pi)


def gauge_face():
    return _dial("c9c3ac", 30, 2.2, 1.8)


def barometer_face():
    return _dial("d2c49c", 20, 2.0)


def _page(w, h, rows, seed, code="c3b48c"):
    """Handwriting or print that cannot be read: rows of short dark strokes."""
    image, x, y = canvas(w, h, code)
    rng = np.random.default_rng(seed)
    for row in range(rows):
        level, at, stop = 0.86 - 0.76 * row / rows, 0.09 * w / h, (0.92 - 0.3 * (rng.random() < 0.2)) * w / h
        while at < stop:
            word = rng.uniform(0.02, 0.09) * w / h
            jitter = 0.10 / rows * np.sin(x * 260 + rng.uniform(0, 6))
            put(image, np.maximum(np.abs(y - level - jitter) - 0.10 / rows, np.maximum(at - x, x - at - word)), "2a2018", 0.003,
                0.8)
            at += word + 0.016 * w / h
    return grain(image, 0.18, 8, seed)


def letter():
    return _page(384, 512, 17, 1)


def notice():
    image = _page(420, 560, 9, 4, "c9bf9f")
    _, x, y = canvas(420, 560, "000000")
    put(image, np.maximum(np.abs(y - 0.92) - 0.028, np.abs(x - 0.375) - 0.24), "6b1a12", 0.004)
    return image


def timetable():
    image, x, y = canvas(800, 620, "bfb492")
    put(image, 0.86 - y, "26333b", 0.003)
    rng = np.random.default_rng(6)
    for i in range(11):
        put(image, np.abs(y - 0.08 - 0.07 * i) - 0.0015, "3a3024", 0.003)
        for j in range(5):
            put(image, np.maximum(np.abs(y - 0.115 - 0.07 * i) - 0.011, np.abs(x - 0.18 - 0.23 * j) - rng.uniform(0.03, 0.07)),
                "3a3024" if i < 11 else "bfb492", 0.004, 0.9 * (i < 11))
    put(image, np.maximum(np.abs(y - 0.93) - 0.022, np.abs(x - 0.645) - 0.35), "cdbf94", 0.004)
    return grain(image, 0.2, 10)
