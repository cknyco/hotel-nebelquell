"""Collars, necklines and front edges: closed pieces with real thickness that lie on the clothed body."""
import numpy as np

import images
from faces import smooth
from parts import Part, grid_faces
from sdf import gradient, value_noise

rgb = lambda *c: np.array(c, float)


class Neck:
    """Outline of the bare neck, measured on the skin, and heights along a neckline that dips at the front."""

    def __init__(self, skin, s):
        self.s = s
        low = skin[(skin[:, 2] > 1.47 * s) & (skin[:, 2] < 1.56 * s) & (np.abs(skin[:, 1]) < 0.08 * s)]
        self.low, self.cx = low, (low[:, 0].min() + low[:, 0].max()) / 2
        self.around = np.linspace(0, np.pi, 25)
        self.girth = self.widest(self.around)

    def radius(self, a, z):
        """Distance of the skin from the middle, in the direction a (0 is the front) at the height z."""
        q = self.low - [self.cx, 0, 0]
        angle, r = np.arctan2(q[:, 1], q[:, 0]), np.hypot(q[:, 0], q[:, 1])
        off = np.abs((angle[None] - np.asarray(a)[:, None] + np.pi) % (2 * np.pi) - np.pi)
        w = np.exp(-(off / 0.16) ** 2 - ((q[None, :, 2] - np.asarray(z)[:, None]) / (0.012 * self.s)) ** 2) + 1e-12
        return (w * r).sum(1) / w.sum(1)

    def line(self, a, side, front, back=None):
        """Height of a neckline: level at the sides, dipping at the front, and at the back if that height is given."""
        dip = (side - front) * np.clip(np.cos(a), 0, 1) ** 0.9
        return (side - dip - (side - (back or side)) * np.clip(-np.cos(a), 0, 1) ** 0.7) * self.s

    def widest(self, a):
        """Largest distance of the skin from the middle where collars lie, in the directions a (0 to pi)."""
        return np.maximum.reduce([self.radius(a, np.full(len(a), z * self.s)) for z in (1.50, 1.52, 1.54)])

    def at(self, a, r, z):
        return np.stack([self.cx + np.cos(a) * r, np.sin(a) * r, z], 1)

    def cut(self, d, p, side, front, back=None, wider=None):
        """Takes the clothes off the neck above a neckline: up to a hand's breadth from the middle, or `wider` than the skin."""
        q = p - [self.cx, 0, 0]
        angle = np.arctan2(q[:, 1], q[:, 0])
        reach = 0.125 * self.s
        if wider is not None:                                 # so far reaches the collar that covers the edge
            reach = np.interp(np.abs(angle), self.around, self.girth) + wider
        over = p[:, 2] - self.line(angle, side, front, back)
        return np.where(np.hypot(q[:, 0], q[:, 1]) < reach, np.maximum(d, over), d)


def loft(name, rings, tex, closed=False):
    """Skin over cross-sections (n, k, 3) with smooth ends. The faces are turned so that they look outwards."""
    n, k = rings.shape[:2]
    if not closed:                                            # rounded ends: two shrinking rings, then a point
        for end, step in ((0, 1), (-1, -1)):
            middle, out = rings[end].mean(0), rings[end].mean(0) - rings[end + step].mean(0)
            out = out / np.linalg.norm(out) * np.linalg.norm(rings[end] - middle, axis=1).min() * 0.8
            cap = [middle + (rings[end] - middle) * q + out * h for q, h in ((0.75, 0.6), (0.02, 1.0))]
            rings = np.concatenate([cap[::-1], rings] if end == 0 else [rings, cap])
        n += 4
    v = rings.reshape(-1, 3)
    f = grid_faces(n + 1 if closed else n, k, wrap=True) % (n * k)
    around = (np.arange(k) + 0.5) / k
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, n)[:, None], around[None]), -1).reshape(-1, 2)
    a, b, c = (v[f[:, i]] - v.mean(0) for i in range(3))
    if np.einsum("ij,ij->", a, np.cross(b, c)) < 0:
        f = f[:, ::-1]
    return Part(name, v, f, uv, np.clip(tex, 0, 1))


def pill(k, power=2.6):
    """Unit cross-section: a rounded slab, as (across, along) pairs."""
    a = (np.arange(k) + 0.5) / k * 2 * np.pi
    r = (np.abs(np.cos(a)) ** power + np.abs(np.sin(a)) ** power) ** (-1 / power)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def tube(path, thin, broad, thickness, width, k=12):
    """Cross-sections of a soft strip: `thin` and `broad` are its directions, thickness and width its full sizes."""
    c = pill(k) / 2
    unit = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
    thin, broad = unit(thin), unit(broad)
    return (path[:, None] + c[None, :, :1] * (thin * np.reshape(thickness, (-1, 1)))[:, None]
            + c[None, :, 1:] * (broad * np.reshape(width, (-1, 1)))[:, None])


def settle(f, p, way, height, reach=0.02):
    """Moves points along `way` until they lie `height` above the surface of f."""
    for _ in range(40):
        p = p + way * np.clip(height - f(p), -reach, reach)[:, None] * 0.8
    return p


def normals_of(f, p):
    n = gradient(f, p, 0.004)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def seam(f, g, p):
    """Moves points to the nearest places that lie on both surfaces f and g."""
    for _ in range(60):
        for h in (f, g):
            p = p - normals_of(h, p) * np.clip(h(p), -0.01, 0.01)[:, None] * 0.6
    return p


def curve(points, n):
    """Evenly spaced points on a smooth curve through the given ones."""
    p = np.asarray(points, float)
    fine = np.stack([np.interp(np.linspace(0, len(p) - 1, 400), np.arange(len(p)), p[:, i]) for i in range(3)], 1)
    fine = images.blur(np.concatenate([2 * fine[0] - fine[60:0:-1], fine, 2 * fine[-1] - fine[-2:-62:-1]])[None].repeat(3, 0),
                       400 / len(p) * 0.55)[1, 60:-60]
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, arc[-1], n), arc, fine[:, i]) for i in range(3)], 1)


def half_width(v, z, s):
    """Half the width of a V neckline at the height z."""
    return np.minimum(v[1] * (z - v[0] * s), v[2] * s)


def opening(f, neck, v, top, wider, n):
    """Path of a front edge that lies on the garment f: up one side of the V, round the neck at a distance `wider` from it, and
    down the other side. Returns the path and the normals of the garment."""
    s = neck.s
    zs = np.linspace(v[0] - 0.004, top, 9) * s
    front = settle(f, np.stack([np.full(9, 0.20), np.maximum(half_width(v, zs, s), 0) + 0.004, zs], 1), np.array([[1.0, 0, 0]]), 0)
    a = np.radians(np.linspace(58, 180, 10))
    r = neck.widest(a) + wider
    ring = settle(f, neck.at(a, r, np.full(10, 1.62 * s)), np.array([[0, 0, 1.0]]), 0)
    ring[:, 2] = np.maximum(ring[:, 2], np.interp(a, [np.radians(90), np.radians(150)], [1.40, 1.520]) * s)      # level at the back
    left = np.concatenate([front, ring])
    path = curve(np.concatenate([left, left[-2::-1] * [1, -1, 1]]), n)
    for _ in range(6):                                        # evenly curved, and flat on the garment
        path[2:-2] = images.blur(path[None].repeat(3, 0), 1.2)[1, 2:-2]
        near = settle(f, path, normals_of(f, path), 0, 0.004)
        path = path + (near - path) * smooth(-0.045, -0.015, path[:, :1] - neck.cx)
    way = images.blur(normals_of(f, path)[None].repeat(3, 0).astype(np.float32), 2.5)[1]
    return path, way / np.linalg.norm(way, axis=1, keepdims=True)


def strip_texture(base, n, k, ribs=0.0, seam=None, grain=0.04, seed=0):
    """Cloth for a strip: along it from left to right, round it from top to bottom."""
    yy, xx = np.mgrid[0:k, 0:n]
    p = np.stack([xx.ravel() / 180, yy.ravel() / 180, np.zeros(n * k)], 1)
    tone = 1 + grain * value_noise(p, 0.012, seed) + 0.05 * value_noise(p, 0.09, seed + 1)
    if ribs:
        tone = tone * (0.80 + 0.26 * np.abs(np.sin(xx.ravel() / n * ribs * np.pi)))
    if seam is not None:                                      # a stitched line round the strip
        tone = tone * (1 - 0.35 * np.exp(-(((yy.ravel() + 0.5) / k - seam) * k / 1.3) ** 2))
    return (base * tone[:, None]).reshape(k, n, 3)


SWEATER = (1.546, 1.490)                                      # height of the necklines at the sides and in front
SHIRT = (1.553, 1.522)
VEST_V = (1.235, 0.27, 0.058)                                 # where a V begins, its half width per metre of height, and at most
CARDIGAN_V = (1.170, 0.24, 0.070)


def jhon(neck, layers, colours):
    """The ribbed neck of the sweater, and the vest's rolled edge that becomes a soft, low collar."""
    s, (wool, nylon) = neck.s, np.array(colours)
    a = np.linspace(-np.pi, np.pi, 57)[:-1]
    z = neck.line(a, *SWEATER)
    r = neck.radius(a, z) + 0.0045
    out = np.stack([np.cos(a), np.sin(a), np.full(len(a), 0.0)], 1)
    up = np.array([0, 0, 1.0]) - 0.22 * out
    ring = loft("collar", tube(neck.at(a, r, z), out, up, 0.0075, 0.026, 10), strip_texture(wool, 640, 32, 84), closed=True)

    vest = layers["vest"]
    path, n = opening(vest.whole, neck, VEST_V, 1.475, 0.023, 90)
    k = smooth(1.45 * s, 1.52 * s, path[:, 2])                # 1 where the edge becomes the collar
    along = np.gradient(path, axis=0)
    flat = np.cross(along, n)
    flat /= np.linalg.norm(flat, axis=1, keepdims=True)
    flat *= np.sign((flat * (path - [neck.cx, 0, 0]) * [1, 1, 0]).sum(1))[:, None]                # away from the neck
    out = (path - [neck.cx, 0, 0]) * [1, 1, 0]
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    broad = flat * (1 - k)[:, None] + (np.array([[0, 0, 1.0]]) + 0.25 * out) * k[:, None]
    broad /= np.linalg.norm(broad, axis=1, keepdims=True)
    thin = np.cross(broad, along)
    path = path + flat * (0.006 * (1 - k))[:, None] + np.array([[0, 0, 0.011]]) * k[:, None]
    puff = 1 + 0.10 * np.sin(np.linspace(0, 1, 90) * 2 * np.pi * 17)
    edge = tube(path, thin, broad, (0.012 + 0.003 * k) * puff, 0.024 + 0.010 * k, 14)
    cloth_ = strip_texture(nylon * 1.12, 640, 48, seam=0.5, grain=0.03)
    return [ring, loft("vest_edge", edge, cloth_)] + bindings(vest, s, nylon)


def bindings(vest, s, nylon):
    """A soft piped edge round both armholes, which covers the cut."""
    a = np.linspace(0, 2 * np.pi, 65)[:-1]
    start = np.stack([vest.shoulder[0] + 0.085 * np.cos(a), np.full(64, 0.135 * s), vest.shoulder[2] - 0.02 + 0.085 * np.sin(a)], 1)
    path = seam(vest.whole, vest.armhole, start)
    for _ in range(3):
        path = images.blur(np.concatenate([path[-9:], path, path[:9]])[None].repeat(3, 0), 2.5)[1, 9:-9]
        path = seam(vest.whole, vest.armhole, path)
    n = normals_of(vest.whole, path)
    along = np.roll(path, -1, 0) - np.roll(path, 1, 0)
    flat = np.cross(along, n)
    flat /= np.linalg.norm(flat, axis=1, keepdims=True)
    left = loft("vest_edge", tube(path - n * 0.002, n, flat, 0.013, 0.019, 10), strip_texture(nylon * 1.12, 512, 32, grain=0.03), closed=True)
    right = Part("vest_edge", left.v * [1, -1, 1], left.f[:, ::-1], left.uv, left.tex)
    return [left, right]


def christoph(neck, layers, colours):
    """The shirt's folded collar, and the knitted band along the V of the cardigan."""
    s, (linen, wool) = neck.s, np.array(colours)
    cardigan = layers["cardigan"]
    path, n = opening(cardigan.whole, neck, CARDIGAN_V, 1.485, 0.024, 90)
    flat = np.cross(np.gradient(path, axis=0), n)
    flat /= np.linalg.norm(flat, axis=1, keepdims=True)
    flat *= np.sign((flat * (path - [neck.cx, 0, 0]) * [1, 1, 0]).sum(1))[:, None]                # away from the neck
    band = loft("band", tube(path + flat * 0.001, n, flat, 0.011, 0.028, 10), strip_texture(wool, 900, 32, 150))
    body = lambda p: np.minimum(layers["shirt"](p), cardigan.whole(p) - 0.0055)

    a = np.radians(np.linspace(11, 349, 65))
    z = neck.line(a, *SHIRT)
    r = neck.radius(a, z) + 0.004
    front = np.exp(-((np.abs((a + np.pi) % (2 * np.pi) - np.pi) - np.radians(17)) / np.radians(24)) ** 2)    # the points
    stand, drop, wide = 0.026 - 0.004 * front, 0.027 + 0.026 * front, 0.021 + 0.012 * front
    out = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    top = np.array([0, 0, 1.0])
    lines = []                                                # the cloth's middle, from the foot of the stand to the leaf's edge
    for dr, dz in ((0.000, -0.012 + 0 * a), (0.0005, 0.5 * stand), (0.001, stand - 0.004), (0.0045, stand),
                   (0.0085, stand - 0.004), (0.45 * wide + 0.004, stand - 0.45 * drop), (wide, stand - drop)):
        p = neck.at(a, r + dr, z + dz)
        if len(lines) > 4:                                    # the leaf rests on whatever lies below it
            for _ in range(20):
                p = p + (0.5 * out + 0.87 * top) * np.clip(0.0060 - body(p), 0, 0.01)[:, None]
        lines.append(p)
    c = np.stack(lines, 1)
    run = np.gradient(c, axis=1)
    side = np.cross(run, np.gradient(c, axis=0))
    side /= np.linalg.norm(side, axis=2, keepdims=True)
    half = 0.0015
    rings = np.concatenate([c + side * half, (c - side * half)[:, ::-1]], 1)
    return [band, loft("collar", rings, strip_texture(linen, 640, 64, grain=0.02))]


