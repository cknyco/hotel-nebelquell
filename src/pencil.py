"""Jhon's pencils: lines with pressure and a little doubt in them, hatching, and coloured pencil, on paper with a grain.

A drawing is 100 x 100 units, x to the right, y down. Points are written as 'x,y x,y ...'. Everything goes through one hand (Hand), so all
pictures of the sketchbook look as if the same person had drawn them on the same evening.
"""
import zlib

import numpy as np

import images

SIZE, FINE = 384, 2                                          # pixels of a picture, and how much finer it is drawn
GRAPHITE = np.array((0.175, 0.172, 0.195))


def points(text):
    return np.array([[float(v) for v in p.split(',')] for p in text.split()]) if isinstance(text, str) else np.asarray(text, float)


def curve(p, closed=False, step=0.35):
    """Soft line through all points (Catmull and Rom), about `step` units between two samples."""
    p = points(p)
    if len(p) == 2:
        n = max(2, int(np.linalg.norm(p[1] - p[0]) / step))
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        t = np.linspace(0, 1, max(2, int(np.linalg.norm(c - b) / step)), endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [q[-2:-1]])


def corners(p, closed=False, step=0.35):
    """Straight from point to point."""
    p = points(p)
    p = np.vstack([p, p[:1]]) if closed else p
    return np.vstack([curve(np.stack(pair), step=step) for pair in zip(p, p[1:])])


def oval(x, y, rx, ry, a=0, b=360, turn=0, step=0.35):
    """Arc in degrees, clockwise from the right."""
    t = np.radians(np.linspace(a, b, max(48, int(abs(b - a) / 360 * 6.3 * max(rx, ry) / step))))
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    u, v = rx * np.cos(t), ry * np.sin(t)
    return np.stack([x + c * u - s * v, y + s * u + c * v], 1)


class Hand:
    """One picture. line(), fill(), hatch() and wipe() draw; save() writes."""

    def __init__(self, name):
        self.rng = np.random.default_rng(zlib.crc32(name.encode()))
        self.n = SIZE * FINE
        self.k = self.n / 100
        self.lead = np.zeros((self.n, self.n), np.float32)
        self.tint = np.zeros((self.n, self.n, 3), np.float32)
        self.dye = np.zeros((self.n, self.n), np.float32)
        paper = np.random.default_rng(7)                      # the same sheet for all
        rough = paper.random((self.n, self.n, 1)).astype(np.float32)
        a, b = (images.blur(rough, s)[..., 0] for s in (1.5, 3.2))
        grain = (a - a.mean()) / a.std() + 0.7 * (b - b.mean()) / b.std()
        self.grain = np.clip(grain * 0.20 + 0.5, 0, 1)

    def shiver(self, n, size, turns):
        """Smooth sideways drift of the hand along n samples."""
        knots = self.rng.normal(0, 1, max(4, int(turns) + 3))
        at = np.linspace(0, len(knots) - 1.001, n)
        i = at.astype(int)
        f = at - i
        f = f * f * (3 - 2 * f)
        return size * (knots[i] * (1 - f) + knots[i + 1] * f)

    def stamp(self, p, width, press):
        """Coverage of a pencil point that runs along p, and the piece of the sheet that holds it. width and press: one value for each sample."""
        k = self.k
        r = int(np.ceil(width.max() * k / 2 + 1.5))
        x0, y0 = np.clip(np.floor(p.min(0) * k).astype(int) - r - 1, 0, self.n - 1)
        x1, y1 = np.clip(np.ceil(p.max(0) * k).astype(int) + r + 2, 1, self.n)
        x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1)
        out = np.zeros((y1 - y0) * (x1 - x0), np.float32)
        dy, dx = (g.ravel() for g in np.mgrid[-r:r + 1, -r:r + 1])
        for a in range(0, len(p), 4000):
            q, w, s = p[a:a + 4000] * k, width[a:a + 4000] * k / 2, press[a:a + 4000]
            c = np.round(q).astype(int)
            x, y = c[:, :1] + dx, c[:, 1:] + dy
            d = np.hypot(x - q[:, :1], y - q[:, 1:])
            v = np.clip(w[:, None] + 0.7 - d, 0, 1) * s[:, None]
            ok = (x >= x0) & (y >= y0) & (x < x1) & (y < y1) & (v > 0)
            np.maximum.at(out, ((y - y0) * (x1 - x0) + x - x0)[ok], v[ok].astype(np.float32))
        return out.reshape(y1 - y0, x1 - x0), np.s_[y0:y1, x0:x1]

    def path(self, p, closed, straight):
        if not isinstance(p, str) and len(p) > 40:
            return np.asarray(p, float)
        return (corners if straight else curve)(p, closed)

    def line(self, p, w=1.0, press=1.0, closed=False, straight=False, again=0.55, taper=0.25, color=None):
        """One outline: firm at first, lighter as the hand runs out; then once more over it, quicker and beside it."""
        p = self.path(p, closed, straight)
        long = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        for turn, strong in enumerate((1.0, again)):
            if not strong:
                continue
            n = len(p)
            way = np.gradient(p, axis=0)
            way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
            side = np.stack([-way[:, 1], way[:, 0]], 1)
            q = p + side * self.shiver(n, 0.26 + 0.34 * turn, long / 11)[:, None] + self.rng.normal(0, 0.16 + 0.30 * turn, 2)
            t = np.linspace(0, 1, n)
            force = press * strong * (0.86 + self.shiver(n, 0.10, long / 8)) * np.clip(0.55 + t / 0.06, 0, 1) * (1 - taper * np.clip((t - 0.6) / 0.4, 0, 1) ** 1.5)
            wide = 1.12 * w * (0.72 + 0.32 * force) * (0.8 if turn else 1)
            self.put(*self.stamp(q, np.maximum(wide, 0.35), np.clip(force, 0, 1.3)), color)

    def put(self, cover, at=np.s_[:, :], color=None, body=1.0):
        """Lays graphite or colour on the grain: a light hand only touches the tops of the paper."""
        a = np.clip(cover * 1.62 - self.grain[at] * 1.10 * (1.15 - 0.50 * cover), 0, 1) * body
        if color is None:
            self.lead[at] = 1 - (1 - self.lead[at]) * (1 - 0.86 * a)
            return
        new, old = 0.86 * a, self.dye[at] * (1 - 0.86 * a)
        self.dye[at] = new + old
        self.tint[at] = (self.tint[at] * old[..., None] + np.asarray(color, np.float32) * new[..., None]) / np.maximum(new + old, 1e-4)[..., None]

    def mask(self, p, closed=True, straight=False):
        """What lies inside a closed line: in every row the inside begins and ends where the line crosses it."""
        p = self.path(p, closed, straight) * self.k
        turns = np.zeros((self.n, self.n + 1), np.int32)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            rows = np.arange(np.clip(np.ceil(min(y0, y1)), 0, self.n), np.clip(np.ceil(max(y0, y1)), 0, self.n)).astype(int)
            if len(rows):
                x = x0 + (rows - y0) * (x1 - x0) / (y1 - y0)
                turns[rows, np.clip(np.ceil(x), 0, self.n).astype(int)] += 1
        return np.cumsum(turns, 1)[:, :-1] % 2 == 1

    def hatch(self, p, angle=55, gap=2.6, press=0.55, w=0.8, color=None, straight=False, soft=0.0):
        """Strokes to and fro inside a closed shape, not all of the same length."""
        inside = p if isinstance(p, np.ndarray) and p.dtype == bool else self.mask(p, True, straight)
        a = np.radians(angle)
        u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
        yy, xx = np.nonzero(inside[::4, ::4])
        if not len(xx):
            return
        c = np.stack([xx, yy], 1) * 4 / self.k
        lo, hi = (c @ v).min(), (c @ v).max()
        cover = np.zeros((self.n, self.n), np.float32)
        at = lo + gap * 0.4
        while at < hi:
            near = np.sort(c[np.abs(c @ v - at) < 0.7] @ u)
            for part in np.split(near, np.nonzero(np.diff(near) > 2.5)[0] + 1) if len(near) > 1 else ():
                a0, a1 = part[0] + self.rng.uniform(-0.6, 0.9), part[-1] + self.rng.uniform(-0.9, 0.6)
                if a1 - a0 < 1.2:
                    continue
                n = max(6, int((a1 - a0) / 0.35))
                t = np.linspace(a0, a1, n)
                q = u * t[:, None] + v * (at + self.shiver(n, 0.22, 2) + 0.012 * (t - a0) * self.rng.normal())[:, None]
                f = press * (0.9 + self.shiver(n, 0.10, 2)) * np.interp(np.linspace(0, 1, n), (0, 0.1, 0.8, 1), (0.6, 1, 1, 0.55))
                one, where = self.stamp(q, np.full(n, 1.25 * w), np.clip(f, 0, 1.2))
                cover[where] = np.maximum(cover[where], one)
            at += gap * self.rng.uniform(0.82, 1.18)
        self.put(cover, color=color)
        if soft:                                              # and the side of the pencil under it
            self.put(images.blur(inside.astype(np.float32)[..., None], 2.5)[..., 0] * soft, color=color, body=0.8)

    def fill(self, p, color, angle=60, press=0.75, soft=0.42, gap=1.9, straight=False):
        """Coloured pencil."""
        self.hatch(p, angle, gap, press, 1.1, color, straight, 0.86 * soft)

    def wipe(self, p, straight=False, share=1.0):
        """Rubs out what is there, for a shape that lies in front."""
        keep = 1 - share * images.blur(self.mask(p, True, straight).astype(np.float32)[..., None], 1.2)[..., 0]
        self.lead, self.dye = self.lead * keep, self.dye * keep

    def seen(self, paper=None):
        """RGB and alpha, transparent where the paper shows. paper: a colour to look at it with."""
        a = 1 - (1 - self.dye) * (1 - self.lead)
        c = self.tint * (self.dye * (1 - self.lead))[..., None] + GRAPHITE * self.lead[..., None]
        out = np.concatenate([c, a[..., None]], 2).reshape(SIZE, FINE, SIZE, FINE, 4).mean((1, 3))
        if paper is not None:
            return out[..., :3] + np.asarray(paper) * (1 - out[..., 3:])
        return np.concatenate([np.where(out[..., 3:] > 1e-3, out[..., :3] / np.maximum(out[..., 3:], 1e-3), GRAPHITE), out[..., 3:]], 2)
