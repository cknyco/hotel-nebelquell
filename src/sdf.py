"""Signed distance shapes and a surface-nets mesher. Shapes take points (n, 3) and give distances (n,)."""
import numpy as np


def norm(p):
    return np.sqrt((p * p).sum(-1))


def along(p, a, b):
    """Position 0..1 along the segment a-b, and the vector from its nearest point."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip((p - a) @ ab / (ab @ ab), 0, 1)
    return t, p - a - t[:, None] * ab


def capsule(p, a, b, ra, rb=None):
    t, d = along(p, a, b)
    return norm(d) - (ra + ((ra if rb is None else rb) - ra) * t)


def ellipsoid(p, c, r):
    r = np.asarray(r, float)
    q = (p - c) / r
    k = norm(q)
    return k * (k - 1) / np.maximum(norm(q / r), 1e-9)


def box(p, c, half, radius=0.0):
    q = np.abs(p - c) - np.asarray(half, float) + radius
    return norm(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - radius


def union(*d):
    return np.minimum.reduce(d)


def blend(a, b, k):
    """Smooth union with rounding radius k."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def carve(a, b, k):
    """a with b smoothly cut out of it."""
    return -blend(-a, b, k)


def turn(p, c, axis, degrees):
    """Points in the frame of a shape that is turned about an axis through c."""
    a = np.radians(degrees)
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    q = p - c
    return c + q * np.cos(a) - np.cross(axis, q) * np.sin(a) + axis * (q @ axis)[:, None] * (1 - np.cos(a))


def stack(p, table, power=2.3):
    """Upright body of stacked rounded slices: table rows are z, centre x, half depth, half width."""
    t = np.asarray(table, float)
    z = np.clip(p[:, 2], t[0, 0], t[-1, 0])
    cx, ax, ay = (smooth_interp(z, t[:, 0], t[:, k]) for k in (1, 2, 3))
    q = (np.abs((p[:, 0] - cx) / ax) ** power + np.abs(p[:, 1] / ay) ** power) ** (1 / power)
    side = (q - 1) * np.minimum(ax, ay)
    cap = np.abs(p[:, 2] - (t[0, 0] + t[-1, 0]) / 2) - (t[-1, 0] - t[0, 0]) / 2
    return np.where(cap > 0, np.sqrt(np.maximum(side, 0) ** 2 + cap ** 2), np.maximum(side, cap))


def smooth_interp(x, xs, ys):
    """Interpolation with eased slopes, so that slices do not show as edges."""
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    slope = np.gradient(ys, xs)
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * slope[i]
            + (3 * t ** 2 - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t ** 2) * h * slope[i + 1])


def value_noise(p, scale, seed=0):
    """Smooth noise in -1..1 with features of the given size in metres."""
    q = np.asarray(p, float) / scale + 100.0
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ seed * 2654435761
                h = (h ^ (h >> 13)) * 1274126177
                r = ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1
                w = np.abs(1 - dx - f[:, 0]) * np.abs(1 - dy - f[:, 1]) * np.abs(1 - dz - f[:, 2])
                out = out + r * w
    return out


def cells(p, scale, seed=0):
    """Distance to the nearest of scattered points, about 0..1; its minima make round lumps."""
    q = np.asarray(p, float) / scale + 100.0
    i = np.floor(q).astype(np.int64)
    best = np.full(len(q), 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + [dx, dy, dz]
                h = (c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ seed * 2654435761)
                h = (h ^ (h >> 13)) * 1274126177
                r = np.stack([(h >> s & 0x3FF) / 1023 for s in (0, 8, 17)], 1)
                best = np.minimum(best, norm(q - c - r))
    return best


def remember(f):
    """Keeps the last answer: layers that lie on others ask for the same points again."""
    last = [None, None]

    def g(p):
        if last[0] is not p:
            last[0], last[1] = p, f(p)
        return last[1]
    return g


def gradient(f, p, e=1e-4):
    return np.stack([(f(p + d) - f(p - d)) / (2 * e) for d in np.eye(3) * e], 1)


def sample_grid(f, lo, hi, step, block=5):
    """Distances on a grid. Only blocks near the surface are sampled finely; the rest keep their block's value."""
    m = np.ceil((hi - lo) / (step * block)).astype(int)
    n = m * block
    ijk = np.stack(np.meshgrid(*[np.arange(k) for k in m], indexing="ij"), -1).reshape(-1, 3)
    rough = f(lo + (ijk * block + (block - 1) / 2) * step)
    d = np.repeat(np.repeat(np.repeat(rough.reshape(m), block, 0), block, 1), block, 2).astype(np.float32)
    close = ijk[np.abs(rough) < block * step * 1.5 + 0.012] * block
    inner = np.stack(np.meshgrid(*[np.arange(block)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for part in np.array_split(close, max(1, len(close) // 1500)):
        at = (part[:, None] + inner).reshape(-1, 3)
        d[tuple(at.T)] = f(lo + at * step)
    return d, lo, n


def mesh(f, lo, hi, step):
    """Surface nets: vertices on the zero surface of f and triangles facing outwards."""
    d, lo, n = sample_grid(f, np.asarray(lo, float), np.asarray(hi, float), step)
    inside = d < 0
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda a, i, j, k: a[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k]
    count = sum(cut(inside, *c).astype(np.int8) for c in corner)
    cell = np.argwhere((count > 0) & (count < 8))
    values = np.stack([d[tuple((cell + c).T)] for c in corner], 1)
    total, hits = np.zeros((len(cell), 3)), np.zeros(len(cell))
    for a in range(8):
        for b in range(a + 1, 8):
            ca, cb = np.array(corner[a]), np.array(corner[b])
            if np.abs(ca - cb).sum() != 1:
                continue
            va, vb = values[:, a], values[:, b]
            cross = (va < 0) != (vb < 0)
            t = np.where(cross, va / np.where(cross, va - vb, 1), 0)
            total += (ca + t[:, None] * (cb - ca)) * cross[:, None]
            hits += cross
    v = lo + (cell + total / hits[:, None]) * step
    index = np.full(n - 1, -1, np.int64)
    index[tuple(cell.T)] = np.arange(len(cell))
    faces = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        a = np.moveaxis(inside, (axis, u, w), (0, 1, 2))[:, 1:-1, 1:-1]
        ix = np.moveaxis(index, (axis, u, w), (0, 1, 2))
        for flip in (False, True):
            e = np.argwhere((a[:-1] & ~a[1:]) if not flip else (~a[:-1] & a[1:]))
            q = [ix[e[:, 0], e[:, 1] + i, e[:, 2] + j] for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
            q = np.stack(q if not flip else q[::-1], 1)
            faces += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    for _ in range(2):                                        # settle on the surface
        g = gradient(f, v)
        v = v - np.clip(f(v), -step, step)[:, None] * g / np.maximum((g * g).sum(1), 0.05)[:, None]
    return v, np.concatenate(faces)


def occlusion(f, p, n, reach=0.06):
    """0 in deep creases to 1 in the open: how much of the space outside the surface is free."""
    out = 0
    for i, share in ((1, 0.35), (2, 0.3), (3, 0.2), (4, 0.15)):
        h = reach * i / 4
        out = out + share * np.clip(f(p + n * h) / h, 0, 1)
    return out
