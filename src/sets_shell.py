"""The shell of a room: floors, walls with their openings, mouldings and ceilings."""
import numpy as np

import props_parts as p
from meshlib import BOX_FACES, chamfer_boxes, fbm

THICK = 0.3         # wall thickness

CORNICE = [(0, -0.30), (0.03, -0.30), (0.04, -0.25), (0.10, -0.20), (0.12, -0.12), (0.20, -0.07), (0.20, 0.0), (0, 0)]
SKIRTING = [(0, 0), (0.028, 0), (0.028, 0.15), (0.018, 0.165), (0.016, 0.19), (0, 0.195)]
RAIL = [(0, -0.05), (0.02, -0.05), (0.035, -0.02), (0.055, -0.012), (0.055, 0.01), (0, 0.016)]


# --------------------------------------------------------------------------------------------------------- floors

def cells(x0, y0, x1, y1, holes):
    """Rectangles (N, 4) that cover an area except for rectangular holes."""
    xs = np.unique([x0, x1, *(h[0] for h in holes), *(h[2] for h in holes)])
    ys = np.unique([y0, y1, *(h[1] for h in holes), *(h[3] for h in holes)])
    out = [(a, b, c, d) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])
           if not any(h[0] < (a + c) / 2 < h[2] and h[1] < (b + d) / 2 < h[3] for h in holes)]
    return np.array(out)


def slabs(k, mats, lo, hi, bevel=0.003, uneven=0.0012, tilt=0.004):
    """Loose laid pieces: each sits a little higher, lower or askew. mats: one name, or one per piece."""
    mats = np.broadcast_to(np.asarray(mats, object), len(lo))
    verts = chamfer_boxes(lo, hi, bevel)
    centre = verts.mean(1, keepdims=True)
    lean = k.rng.normal(0, tilt, (len(lo), 1, 2)) * (k.rng.random((len(lo), 1, 1)) < 0.25)
    verts[..., 2] += k.rng.normal(0, uneven, (len(lo), 1)) + ((verts - centre)[..., :2] * lean).sum(-1)
    for mat in sorted(set(mats)):
        k.add(mat, verts[mats == mat], BOX_FACES)


def tiles(k, x0, y0, x1, y1, size, pick, holes=(), missing=0.004, joint=0.004):
    """Square tiles; pick(i, j) gives the material per tile."""
    nx, ny = round((x1 - x0) / size), round((y1 - y0) / size)
    i, j = (a.ravel() for a in np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij"))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    lo = np.stack([x0 + i * sx + joint / 2, y0 + j * sy + joint / 2, 0 * i - 0.02], 1)
    hi = lo + (sx - joint, sy - joint, 0.02)
    mid = (lo + hi) / 2
    keep = k.rng.random(len(i)) > missing
    for h in holes:
        keep &= ~((mid[:, 0] > h[0]) & (mid[:, 0] < h[2]) & (mid[:, 1] > h[1]) & (mid[:, 1] < h[3]))
    names = np.array([pick(a, b) for a, b in zip(i, j)], object)
    slabs(k, names[keep], lo[keep], hi[keep])


def planks(k, mat, x0, y0, x1, y1, wide=0.13, long=2.2, along_x=True, tilt=0.004):
    lo, hi = [], []
    across, length = ((y1 - y0), (x1 - x0)) if along_x else ((x1 - x0), (y1 - y0))
    for row in range(int(np.ceil(across / wide))):
        at = -k.rng.uniform(0, long)
        while at < length:
            size = long * k.rng.uniform(0.7, 1.2)
            a, b = max(at, 0), min(at + size, length)
            if b - a > 0.02:
                lo.append((a + 0.0015, row * wide + 0.0015))
                hi.append((b - 0.0015, min((row + 1) * wide, across) - 0.0015))
            at += size
    lo, hi = np.array(lo), np.array(hi)
    if not along_x:
        lo, hi = lo[:, ::-1], hi[:, ::-1]
    z = np.zeros((len(lo), 1))
    slabs(k, mat, np.hstack([lo + (x0, y0), z - 0.02]), np.hstack([hi + (x0, y0), z]), uneven=0.0015, tilt=tilt)


def herringbone(k, mat, w, d, long=0.56, wide=0.112):
    """Parquet laid at 45 degrees; what sticks out lies inside the walls."""
    lo, hi = [], []
    for row in range(int(-(w + d) / wide), int((w + d) / wide)):
        for m in range(-12, 13):
            x = row * wide + 2 * long * m
            for a, b, sx, sy in ((x, row * wide, long, wide), (x + long, (row + 1) * wide - long, wide, long)):
                u, v = (a + sx / 2 - b - sy / 2) * 0.7071, (a + sx / 2 + b + sy / 2) * 0.7071
                if abs(u) < w / 2 + 0.25 and abs(v) < d / 2 + 0.25:
                    lo.append((a, b, -0.02))
                    hi.append((a + sx, b + sy, 0))
    with k.at(w / 2, d / 2, yaw=np.pi / 4):
        slabs(k, mat, np.array(lo) + 0.001, np.array(hi) - (0.001, 0.001, 0), 0.0025, 0.0011, 0.006)


def flagstones(k, mat, w, d, size=0.75, holes=()):
    """Rows of worn slabs of uneven length."""
    lo, hi, y = [], [], 0.0
    while y < d:
        deep = min(size * k.rng.uniform(0.75, 1.2), d - y + 0.01)
        x = -k.rng.uniform(0, size)
        while x < w:
            long = size * k.rng.uniform(0.7, 1.7)
            for part in cells(max(x, 0), y, min(x + long, w), y + deep,
                              [h for h in holes if h[0] < x + long and h[2] > x and h[1] < y + deep and h[3] > y]):
                a, b, c, e = part
                if a >= max(x, 0) - 1e-6 and c <= min(x + long, w) + 1e-6 and b >= y - 1e-6 and e <= y + deep + 1e-6:
                    lo.append((a + 0.005, b + 0.005, -0.05))
                    hi.append((c - 0.005, e - 0.005, 0))
            x += long
        y += deep
    slabs(k, mat, np.array(lo), np.array(hi), 0.012, 0.004, 0.006)


# ---------------------------------------------------------------------------------------------------------- walls

def free_spans(half, openings, z0, z1, margin=0.0):
    """Stretches of a wall, along x, that no opening interrupts between two heights."""
    cuts = sorted((o["x"] - o["w"] / 2 - margin,
                   o["x"] + o["w"] / 2 + margin) for o in openings if o["z"] < z1 and o["z"] + o["h"] > z0)
    spans, at = [], -half
    for a, b in cuts:
        if a > at + 0.02:
            spans.append((at, a))
        at = max(at, b)
    return spans + ([(at, half)] if half > at + 0.02 else [])


def wall(k, style, half, height, openings):
    """One wall in its own frame: inner face at y = 0, looking along +y, from -half to half."""
    holes = [(o["x"] - o["w"] / 2, o["z"], o["x"] + o["w"] / 2, o["z"] + o["h"]) for o in openings]
    c = cells(-half - THICK, 0, half + THICK, height, holes)
    k.box(style["upper"], np.stack([c[:, 0], 0 * c[:, 0] - THICK, c[:, 1]], 1), np.stack([c[:, 2], 0 * c[:, 0], c[:, 3]], 1), 0.0)
    for o in openings:
        if o["outline"] is not None and len(o["outline"]) > 4:                                # fill the corners of round heads
            line, mid = o["outline"], o["z"] + o["h"] / 2
            for s in (-1, 1):
                for up in (-1, 1):
                    part = line[(s * (line[:, 0] - o["x"]) >= -1e-6) & (up * (line[:, 1] - mid) >= -1e-6)]
                    corner = np.array([o["x"] + s * o["w"] / 2, mid + up * o["h"] / 2])
                    if len(part) > 2:
                        part = part[np.argsort(part[:, 1] * up)]
                        for a, b in zip(part, part[1:]):
                            tri = [corner, a, b] if s * up > 0 else [corner, b, a]
                            k.slab(style["upper"], tri, -THICK, 0)
    kind, *rest = style["foot"]
    if kind == "wood":
        mat, high = rest
        for a, b in free_spans(half, openings, 0, high, 0.14):
            k.box(mat, (a, 0, 0), (b, 0.012, high), 0.002)
            count = max(1, round((b - a) / 0.72))
            for i in range(count):
                x0, x1 = a + (b - a) * i / count, a + (b - a) * (i + 1) / count
                if x1 - x0 > 0.25:
                    p.panel(k, mat, x0 + 0.05, 0.27, x1 - 0.05, high - 0.13, 0.012)
            k.mould(mat, (a, 0, high), (b, 0, high), RAIL, (0, 1))
    if kind == "boards":
        mat, high = rest
        for a, b in free_spans(half, openings, 0, high, 0.10):
            count = max(1, round((b - a) / 0.14))
            x = a + (b - a) * np.arange(count) / count
            lo = np.stack([x + 0.002, 0 * x, 0 * x], 1)
            k.box(mat, lo, lo + ((b - a) / count - 0.004, 0.022, high), 0.006)
            k.box(mat, (a, 0, high), (b, 0.05, high + 0.05), 0.01)
    if kind == "brick":
        mat, high, long, tall = rest
        i, j = (q.ravel() for q in np.meshgrid(np.arange(-1, int(half * 2 / long) + 1), np.arange(int(high / tall + 1e-6))))
        x0 = -half + i * long + (j % 2) * long / 2
        lo = np.stack([x0 + 0.005, 0 * x0 - 0.05, j * tall + 0.005], 1)
        hi = lo + np.stack([0 * x0 + long - 0.01, 0.058 + k.rng.normal(0, 0.003, len(x0)), 0 * x0 + tall - 0.01], 1)
        keep = k.rng.random(len(x0)) > 0.004
        for h in holes:
            keep &= ~((hi[:, 0] > h[0] - 0.06) & (lo[:, 0] < h[2] + 0.06) & (hi[:, 2] > h[1]) & (lo[:, 2] < h[3] + 0.04))
        k.box(mat, lo[keep], hi[keep], 0.006)
    if kind == "tile":
        mat, high, size, trim = rest
        for a, b in free_spans(half, [], 0, high):
            nx, nz = round((b - a) / size), round(high / size)
            i, j = (q.ravel() for q in np.meshgrid(np.arange(nx), np.arange(nz)))
            step, up = (b - a) / nx, high / nz
            lo = np.stack([a + i * step + 0.002, 0 * i - 0.01, j * up + 0.002], 1)
            hi = lo + (step - 0.004, 0.022, up - 0.004)
            keep = k.rng.random(len(i)) > 0.012 + 0.05 * np.exp(-((i / nx - 0.63) / 0.05) ** 2 - ((j / nz - 0.8) / 0.25) ** 2) * 12
            for x0, z0, x1, z1 in holes:                                                      # cut the tiles along openings
                over = (hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 2] > z0) & (lo[:, 2] < z1)
                sides = [lo[:, 0] < x0 - 0.01, hi[:, 0] > x1 + 0.01, lo[:, 2] < z0 - 0.01, hi[:, 2] > z1 + 0.01]
                for side, (edge, axis), limit in zip(sides, ((hi, 0), (lo, 0), (hi, 2), (lo, 2)), (x0, x1, z0, z1)):
                    edge[over & side, axis] = limit
                    over &= ~side
                keep &= ~over
            k.box("grout", *_fields(a, b, 0, high, holes))
            slabs(k, np.where(j == nz - 1, trim, mat)[keep], lo[keep], hi[keep], 0.004, 0, 0.0)
        for a, b in free_spans(half, openings, high - 0.05, high + 0.05, 0.1):
            k.mould(trim, (a, 0.01, high + 0.03), (b, 0.01, high + 0.03), RAIL, (0, 1))
    if style["skirting"]:
        for a, b in free_spans(half, openings, 0, 0.2, 0.15):
            k.mould(style["skirting"], (a, 0.012, 0), (b, 0.012, 0), SKIRTING, (0, 1))
    if style["cornice"]:
        k.mould(style["cornice"], (-half, 0, height), (half, 0, height), CORNICE, (0, 1))


def _fields(x0, x1, z0, z1, holes):
    c = cells(x0, z0, x1, z1, [(max(h[0], x0), max(h[1], z0), min(h[2], x1),
                                min(h[3], z1)) for h in holes if h[1] < z1 and h[0] < x1 and h[2] > x0])
    return np.stack([c[:, 0], 0 * c[:, 0], c[:, 1]], 1), np.stack([c[:, 2], 0 * c[:, 0] + 0.006, c[:, 3]], 1), 0.0


def rock_wall(k, half, height, openings, flat=()):
    """Raw rock that steps back from the wall line, except round doors and fittings, given as (x, z) points."""
    x, z = np.meshgrid(np.arange(-half - 0.4, half + 0.41, 0.07), np.arange(-0.1, height + 0.5, 0.07), indexing="ij")
    seed = int(k.rng.integers(100))
    points = np.stack([x.ravel(), z.ravel(), 0 * x.ravel()], 1)
    deep = (0.75 * fbm(points * 0.8, 5, seed) + 0.25 * np.abs(2 * fbm(points * 2.2, 4, seed + 7) - 1)).reshape(x.shape) * 1.1 - 0.15
    calm = np.ones_like(x)
    for px, pz in flat:
        calm = np.minimum(calm, np.clip((np.hypot(x - px, z - pz) - 0.3) / 0.8, 0, 1))
    for o in openings:
        away = np.hypot(np.maximum(np.abs(x - o["x"]) - o["w"] / 2 - 0.1, 0), np.maximum(z - o["z"] - o["h"] - 0.1, 0))
        calm = np.minimum(calm, np.clip(away / 0.7, 0, 1))
    y = -np.maximum(deep, 0) * calm
    for o in openings:                                                                        # push the rock out of the opening
        y = np.where((np.abs(x - o["x"]) < o["w"] / 2 - 0.02) & (z < o["z"] + o["h"] - 0.02), -1.0, y)
    k.sheet("rock", np.stack([x, y, z], -1)[::-1])
    flow = np.stack([x.ravel() * 1.5, z.ravel() * 0.35, 0 * x.ravel()], 1)                     # flowstone where the noise is high
    veil = (fbm(flow, 4, seed + 3) - 0.56).reshape(x.shape) * calm
    k.sheet("crust", np.stack([x, y + np.clip(veil * 1.4, -0.2, 0.10) + 0.04 * (veil > 0) * np.sin(x * 40 + 2 * np.sin(z * 2)), z],
                              -1)[::-1])


# -------------------------------------------------------------------------------------------------------- ceiling

def ceiling(k, mat, w, d, h, hole=None):
    c = cells(-THICK, -THICK, w + THICK, d + THICK, [hole] if hole else [])
    k.box(mat, np.insert(c[:, :2], 2, h, 1), np.insert(c[:, 2:], 2, h + 0.2, 1), 0.0)


def beams(k, mat, w, d, h, nx, ny, wide=0.2, deep=0.22):
    """Crossing beams that divide the ceiling into fields."""
    for i in range(1, nx):
        x = w * i / nx
        k.box(mat, (x - wide / 2, 0, h - deep), (x + wide / 2, d, h), 0.02)
    for j in range(1, ny):
        y = d * j / ny
        k.box(mat, (0, y - wide / 2, h - deep * 0.85), (w, y + wide / 2, h), 0.02)


def rosette(k, mat, x, y, h, r):
    """Stucco rings round a lamp."""
    for size, drop in ((1.0, 0.05), (0.72, 0.035), (0.35, 0.07)):
        k.lathe(mat, [(r * size, 0.0), (r * size, -drop * 0.6), (r * size - 0.03, -drop), (r * size - 0.09, -drop * 0.5),
                      (r * size - 0.1, 0)][::-1], x, y, h, 48)
    for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        k.ball(mat, (x + r * 0.54 * np.cos(a), y + r * 0.54 * np.sin(a), h), (0.10, 0.05, 0.03), 0.3, 3, 8)
