"""Wet, uneven hair of the Steeped: clumps that cling to the skull and hang from it, with bare and limed patches between."""
import numpy as np

import images
import sdf
from heads import smooth
from parts import Part, merge, tube

STEP = 0.020


def region(q):
    """1 where hair grows, for points in the head's millimetres: behind an uneven hairline."""
    line = 52 - 0.62 * np.clip(40 - q[:, 0], 0, 200) + 7 * np.sin(q[:, 1] * 0.13 + 1) + 4 * np.sin(q[:, 1] * 0.31)
    return smooth(-6, 7, q[:, 2] - line) * smooth(-75, -60, q[:, 2])


def bald(p, seed):
    return smooth(0.12, 0.38, sdf.value_noise(p, 0.042, seed + 60) + 0.25 * sdf.value_noise(p, 0.013, seed + 61))


def scalp(c, q, p, hair, seed):
    """Thin hair painted on the skin beneath the clumps."""
    colour, clumps, _ = hair
    a = np.arctan2(q[:, 1], q[:, 0] + 10)
    strand = 0.60 + 0.40 * np.sin(a * 90 + 5 * sdf.value_noise(p, 0.022, seed)) * np.sin(a * 37 + 2)
    cover = region(q) * (1 - 0.85 * bald(p, seed)) * (0.35 + 0.60 * strand) * min(clumps / 50, 1)
    return c + (np.array(colour) * (0.30 + 0.5 * strand)[:, None] - c) * np.clip(cover, 0, 0.95)[:, None]


def on_skin(head, p):
    """Outward direction and distance of points near the head."""
    g = sdf.gradient(head.shape, p, 0.0012)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6), head.shape(p)


def roots(head, count, rng):
    """Places on the scalp where hair still grows."""
    a, b = rng.uniform(-np.pi, np.pi, count * 9), rng.uniform(0.12, 1.25, count * 9)
    p = head.world(np.stack([-10 + 100 * np.sin(b) * np.cos(a), 80 * np.sin(b) * np.sin(a), 26 + 96 * np.cos(b)], 1))
    for _ in range(8):
        out, d = on_skin(head, p)
        p = p - out * d[:, None]
    q = (p - head.middle) * 1000
    grows = (region(q) > 0.5) & (bald(p, head.seed) < 0.5) & (head.scale.amount(p) < 0.30)
    return p[grows][:count]


def paths(head, start, steps, rng):
    """All clumps step by step: combed away from the parting, then down with the water, always just off the skin."""
    x = start.copy()
    side = np.where(x[:, 1] - head.middle[1] > 0.008, 1.0, -1.0)
    comb = np.stack([rng.normal(0.10, 0.25, len(x)), side, 0 * side], 1)
    out = [x.copy()]
    locks = x[rng.choice(len(x), max(3, len(x) // 7), replace=False)]                      # water draws the hair together in locks
    lock = np.linalg.norm(x[:, None] - locks, axis=2).argmin(1)
    drift = rng.normal(0, 0.05, x.shape)
    for i in range(steps):
        middle = np.stack([np.bincount(lock, x[:, k], len(locks)) for k in range(3)], 1) / np.maximum(np.bincount(lock, minlength=len(locks)), 1)[:, None]
        pull = (middle[lock] - x) * [1, 1, 0] / 0.022
        way = np.array((0, 0, -1.0)) + comb * 1.1 * np.exp(-i * 0.35) + drift + pull * min(0.10 * i, 0.55)
        up, d = on_skin(head, x)
        way = way - up * ((way * up).sum(1) * (d < 0.010))[:, None]
        x = x + way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6) * STEP
        up, d = on_skin(head, x)
        x = x + up * np.maximum(0.0035 - d, 0)[:, None]
        out.append(x.copy())
    return np.stack(out, 1)


def build(head):
    colour, count, longest = head.k["hair"]
    rng = np.random.default_rng(head.seed + 3)
    start = roots(head, count, rng)
    long = longest * np.clip(rng.lognormal(-0.45, 0.45, len(start)), 0.25, 1.1)
    long = long * np.where((start[:, 0] - head.middle[0]) > 0.045, 0.75, 1)                # over the face only a few reach far
    steps = np.maximum(3, (long / STEP).astype(int))
    out = []
    for path, n in zip(paths(head, start, steps.max(), rng), steps):
        path = path[:n + 1].copy()
        for _ in range(2):                                    # no kinks
            path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
        t = np.linspace(0, 1, len(path))
        wide = rng.uniform(0.0055, 0.0125) * (1 - 0.95 * t ** 1.4) * smooth(-0.15, 0.12, t)
        up = (path[len(path) // 2] - head.world((-10, 0, -20))) * [1, 1, 0.2] + (1e-3, 0, 0)
        v, f, uv = tube(path, wide, 0.0012 + 0.20 * wide, up=up, sides=3)
        out.append((v, f, np.stack([(rng.integers(0, 4) + 0.08 + 0.84 * uv[:, 0]) / 4, 0.02 + 0.96 * uv[:, 1]], 1)))
    h, w = 96, 128
    x = np.arange(w) / w
    lines = 0.62 + 0.38 * np.sin(x * 2 * np.pi * 21 + 3 * np.sin(x * 2 * np.pi * 5)) * np.sin(x * 2 * np.pi * 13)
    grain = images.blur(rng.random((h, w, 1)).astype(np.float32), 0.8)
    tone = np.repeat((0.42, 0.62, 0.80, 1.05), w // 4)
    down = np.linspace(0, 1, h)[:, None, None]
    tex = np.array(colour) * (tone * lines)[None, :, None] * (0.75 + 0.5 * grain) * (1.15 - 0.45 * down)
    tex = tex + 0.10 * smooth(0.88, 1.0, lines)[None, :, None] * np.exp(-((down - 0.22) / 0.10) ** 2)            # wet shine
    part = Part("hair", *merge(out), np.clip(tex, 0, 1))
    z = (part.v[:, 2] - head.middle[2]) * 1000
    behind = smooth(20, -25, (part.v[:, 0] - head.middle[0]) * 1000)
    low = smooth(-70, -190, z) * (0.35 + 0.5 * behind)
    part.weights = {"head": 1 - low, "neck": low * 0.6, "chest": low * 0.4}
    return part
