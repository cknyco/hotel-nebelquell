"""Paints the triangles of foes that the tiles of body.py cannot show: folds, insides, edges, cheeks beside an open mouth.

Every such triangle gets its own small square with the colours and the shading that body.paint() would give it, so that no
border shows between the two.
"""
import numpy as np

import sdf

CELL = 8
BROAD = 0.018                                                 # metres over which body.paint() evens out the light


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def bake(parts, layers, colour, edges=None):
    """Replaces the plain picture of every lining part. layers and colour are those given to body.build(), edges its spread."""
    edges = edges or {}
    names = list(layers)
    f = lambda p: np.minimum.reduce([layers[k](p) for k in names])
    for part in parts:
        if not getattr(part, "tile", "").endswith("_lining"):
            continue
        n = len(part.v) // 3
        u, v = (np.mgrid[0:CELL, 0:CELL] - 1.0) / (CELL - 3)
        over = np.maximum(u + v - 1, 0) / 2                   # beyond the long side the edge is repeated
        u, v = (u - over).ravel(), (v - over).ravel()
        mix = np.stack([1 - u - v, u, v], 1)
        p = np.einsum("tk,nkj->ntj", mix, part.v.reshape(-1, 3, 3)).reshape(-1, 3)
        way = unit(np.einsum("tk,nkj->ntj", mix, part.n.reshape(-1, 3, 3)).reshape(-1, 3))
        p = p - way * np.clip(f(p), -0.006, 0.006)[:, None]   # from the flat triangle on to the surface
        way = unit(sdf.gradient(f, p, 0.0015))
        which = np.argmin([layers[k](p) - edges.get(k, 0) for k in names], axis=0)
        c = np.zeros((len(p), 3))
        for i, name in enumerate(names):
            mine = which == i
            if mine.any():
                c[mine] = colour(name, p[mine], way[mine], part.name, np.full(mine.sum(), 0.5), np.zeros(mine.sum()))
        folds = (way - unit(sdf.gradient(f, p, BROAD))) @ np.array([0.35, 0.0, 0.94])
        c = c * (0.52 + 0.48 * sdf.occlusion(f, p, way)[:, None] ** 0.8) * (1 + 0.42 * folds)[:, None]
        wide = int(np.ceil(np.sqrt(n)))
        tex = np.zeros((wide * CELL, wide * CELL, 3))
        row, col = np.arange(n) // wide, np.arange(n) % wide
        i, j = np.mgrid[0:CELL, 0:CELL]
        tex[(row[:, None] * CELL + i.ravel()).ravel(), (col[:, None] * CELL + j.ravel()).ravel()] = c
        corner = np.array([(1.5, 1.5), (1.5, CELL - 1.5), (CELL - 1.5, 1.5)])                   # x, y of the three points
        at = np.stack([col, row], 1)[:, None] * CELL + corner
        part.uv, part.tex = at.reshape(-1, 2) / (wide * CELL), np.clip(tex, 0, 1)
