"""A small software renderer for heads: masks for measuring outlines, and quick pictures without Blender's render."""
import numpy as np

import images


def cover(uv, depth, f, size):
    """Nearest triangle at every pixel. uv in pixels, depth grows towards the viewer. Returns triangle ids and weights."""
    w, h = size
    a, b, c = uv[f[:, 0]], uv[f[:, 1]], uv[f[:, 2]]
    lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int).clip(0, [w - 1, h - 1])
    hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int).clip(0, [w - 1, h - 1])
    n = hi - lo + 1
    ids = np.repeat(np.arange(len(f)), n[:, 0] * n[:, 1])
    k = np.arange(len(ids)) - np.repeat(np.concatenate([[0], np.cumsum(n[:, 0] * n[:, 1])[:-1]]), n[:, 0] * n[:, 1])
    x, y = lo[ids, 0] + k % n[ids, 0], lo[ids, 1] + k // n[ids, 0]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    area = np.where(np.abs(area) < 1e-9, 1e-9, area)[ids]
    p = np.stack([x, y], 1) + 0.0
    side = lambda q, r: ((r[ids, 0] - q[ids, 0]) * (p[:, 1] - q[ids, 1]) - (r[ids, 1] - q[ids, 1]) * (p[:, 0] - q[ids, 0])) / area
    wc, wa = side(a, b), side(b, c)
    wb = 1 - wa - wc
    ok = (wa >= -1e-6) & (wb >= -1e-6) & (wc >= -1e-6)
    ids, x, y, bary = ids[ok], x[ok], y[ok], np.stack([wa, wb, wc], 1)[ok]
    near = np.argsort((depth[f[ids]] * bary).sum(1), kind="stable")
    who, weight = np.full((h, w), -1), np.zeros((h, w, 3))
    who[y[near], x[near]], weight[y[near], x[near]] = ids[near], bary[near]
    return who, weight


def picture(uv, depth, view_normals, f, tex_uv, tex, size, ground=1.0, key=(0.35, 0.45, 0.82)):
    """Textured picture with one soft light. view_normals: right, up, towards the viewer. tex_uv in 0..1."""
    who, weight = cover(uv, depth, f, size)
    seen = who >= 0
    mix = lambda a: (a[f[who[seen]]] * weight[seen][:, :, None]).sum(1)
    at = mix(tex_uv) * [tex.shape[1], tex.shape[0]] - 0.5
    n = mix(view_normals)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    key = np.array(key) / np.linalg.norm(key)
    half = key + (0, 0, 1)
    shine = 0.05 * np.clip(n @ (half / np.linalg.norm(half)), 0, 1) ** 12
    light = 0.60 + 0.42 * np.clip(n @ key * 0.75 + 0.25, 0, 1)
    colour = images.sample(tex, at) ** 2.2 * light[:, None] ** 2.2 + shine[:, None]
    out = np.full((size[1], size[0], 3), float(ground))
    out[seen] = np.clip(colour, 0, 1) ** (1 / 2.2)
    return out, who
