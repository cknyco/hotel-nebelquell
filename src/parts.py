"""Model parts: a mesh with its own texture tile. Parts are joined and their tiles packed into one atlas at the end."""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Part:
    name: str
    v: np.ndarray                 # (n, 3) metres
    f: np.ndarray                 # (m, 3) counter-clockwise seen from outside
    uv: np.ndarray                # (n, 2) in 0..1 of the tile, origin at its top left
    tex: np.ndarray               # (h, w, 3) sRGB values
    weights: dict = field(default_factory=dict)   # bone name -> (n,) values; normalised on export


def grid_faces(rows, cols, skip=None, wrap=False):
    """Triangles of a vertex grid stored row by row. Skipped cells stay open."""
    r, c = np.mgrid[0:rows - 1, 0:cols if wrap else cols - 1]
    if skip is not None:
        r, c = r[~skip], c[~skip]
    r, c = r.ravel(), c.ravel()
    n = (c + 1) % cols
    a, b, d, e = r * cols + c, (r + 1) * cols + c, (r + 1) * cols + n, r * cols + n
    return np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])


def tube(path, width, height, up=(0, 0, 1), sides=6, closed=False, caps=True):
    """Sweeps an ellipse (or a box with 4 sides) along a path. width and height may vary along it."""
    path = np.asarray(path, float)
    n = len(path)
    width, height = np.broadcast_to(width, n), np.broadcast_to(height, n)
    t = np.roll(path, -1, 0) - np.roll(path, 1, 0) if closed else np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    side = np.cross(np.broadcast_to(up, (n, 3)), t)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    top = np.cross(t, side)
    a = (np.arange(sides) + 0.5) / sides * 2 * np.pi
    k = 1 / np.cos(np.pi / sides) if sides == 4 else 1
    v = (path[:, None] + side[:, None] * (np.cos(a) * k)[None, :, None] * width[:, None, None] / 2
         + top[:, None] * (np.sin(a) * k)[None, :, None] * height[:, None, None] / 2).reshape(-1, 3)
    rows = n + 1 if closed else n
    f = grid_faces(rows, sides, wrap=True) % (n * sides)
    f = f[:, ::-1]
    if caps and not closed:
        fan = np.array([[0, i, i + 1] for i in range(1, sides - 1)])
        f = np.concatenate([f, fan[:, ::-1], fan + (n - 1) * sides])
    uv = np.stack(np.broadcast_arrays(((np.arange(sides) + 0.5) / sides)[None], np.linspace(0, 1, n)[:, None]), -1)
    return v, f, uv.reshape(-1, 2)


def flat(v, f, uv):
    """Gives every triangle its own corners, for hard edges."""
    return v[f].reshape(-1, 3), np.arange(f.size).reshape(-1, 3), uv[f].reshape(-1, 2)


def merge(pieces):
    """Joins (v, f, uv) pieces."""
    at, out = 0, ([], [], [])
    for v, f, uv in pieces:
        out[0].append(v), out[1].append(f + at), out[2].append(uv)
        at += len(v)
    return tuple(np.concatenate(o) for o in out)


def mirrored(v, f, uv):
    return v * [1, -1, 1], f[:, ::-1], uv


def pack(parts, size):
    """Places all tiles in one square atlas, tallest first in shelves; parts may share a tile. Rewrites their uv."""
    atlas = np.zeros((size, size, 3), np.float32)
    x = y = shelf = 0
    pad = 4
    placed = {}
    for p in sorted(parts, key=lambda p: -p.tex.shape[0]):
        h, w = p.tex.shape[:2]
        if id(p.tex) not in placed:
            if x + w + 2 * pad > size:
                x, y, shelf = 0, y + shelf, 0
            if y + h + 2 * pad > size:
                raise ValueError(f"atlas is full at {p.name}")
            tile = np.pad(p.tex, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
            atlas[y:y + h + 2 * pad, x:x + w + 2 * pad] = tile
            placed[id(p.tex)] = (x + pad, y + pad)
            x, shelf = x + w + 2 * pad, max(shelf, h + 2 * pad)
        p.uv = (p.uv * [w, h] + placed[id(p.tex)]) / size
    return atlas, (y + shelf) / size
