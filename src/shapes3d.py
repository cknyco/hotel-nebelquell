"""Hard-surface building blocks for the item models: extruded outlines, turned shapes and boxes with small material tiles."""
import numpy as np
from mathutils.geometry import tessellate_polygon

import images
import sdf
from heads import smooth
from parts import flat, grid_faces, merge, tube


def outward(v, f):
    """Turns a closed shape's triangles so that they face out."""
    c = v.mean(0)
    vol = np.einsum("ij,ij->", v[f[:, 0]] - c, np.cross(v[f[:, 1]] - c, v[f[:, 2]] - c))
    return f if vol > 0 else f[:, ::-1]


def plate(outline, thick, bevel=0.0, axis="y", at=(0, 0, 0)):
    """Outline of (a, b) points, extruded to both sides of the middle. axis y: outline lies in x and z; z: in x and y."""
    o = np.asarray(outline, float)
    if ((np.roll(o[:, 0], -1) - o[:, 0]) * (np.roll(o[:, 1], -1) + o[:, 1])).sum() > 0:
        o = o[::-1]                                           # counter-clockwise
    n = len(o)
    e0, e1 = o - np.roll(o, 1, 0), np.roll(o, -1, 0) - o
    unit = lambda d: d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    normal = unit(unit(np.stack([e0[:, 1], -e0[:, 0]], 1)) + unit(np.stack([e1[:, 1], -e1[:, 0]], 1)))
    rings = [(o - normal * bevel, -thick / 2), (o, -thick / 2 + bevel), (o, thick / 2 - bevel), (o - normal * bevel,
            thick / 2)] if bevel else [
        (o, -thick / 2), (o, thick / 2)]
    v = np.concatenate([np.column_stack([r, np.full(n, h)]) for r, h in rings])
    f = grid_faces(len(rings), n, wrap=True)
    cap = np.array(tessellate_polygon([[(x, y, 0) for x, y in rings[0][0]]]))
    f = np.concatenate([f, cap, cap + (len(rings) - 1) * n])
    # caps may come either way round: make each agree with its side
    tri = v[f]
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    want = np.where(np.arange(len(f)) >= len(f) - len(cap), 1, -1)
    ends = np.arange(len(f)) >= len(f) - 2 * len(cap)
    wrong = ends & (cross[:, 2] * want < 0)
    f[wrong] = f[wrong][:, ::-1]
    ring_wrong = (cross[0, :2] @ normal[f[0, 0] % n]) < 0
    if ring_wrong:
        f[~ends] = f[~ends][:, ::-1]
    lo, hi = o.min(0), o.max(0)
    uv = (v[:, :2] - lo) / np.maximum(hi - lo, 1e-9).max()
    if axis == "y":
        v = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
    return flat(v + at, f, uv)


def lathe(profile, at=(0, 0, 0), axis=(0, 0, 1), segs=16, sharp=False):
    """Profile of (radius, height) points turned round an axis through `at`."""
    prof = np.asarray(profile, float)
    k = np.asarray(axis, float) / np.linalg.norm(axis)
    x = np.cross(k, (0, 1, 0) if abs(k[1]) < 0.9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(k, x)
    a = np.linspace(0, 2 * np.pi, segs + 1)
    v = (prof[:, None, :1] * (np.cos(a)[None, :, None] * x + np.sin(a)[None, :, None] * y) + prof[:, None, 1:] * k).reshape(-1,
            3) + at
    f = grid_faces(len(prof), segs + 1)
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    f = outward(v, f[area > 1e-14])
    span = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays((a / (2 * np.pi))[None], (span / span[-1])[:, None]), -1).reshape(-1, 2)
    return flat(v, f, uv) if sharp else (v, f, uv)


def rod(radius, length, at, axis=(1, 0, 0), segs=12, edge=0.0008):
    r, e = radius, min(edge, radius * 0.4)
    return lathe([(0, 0), (r - e, 0), (r, e), (r, length - e), (r - e, length), (0, length)], at, axis, segs)


def block(centre, size, bevel=0.0012):
    x, y, z = np.asarray(size, float) / 2
    return plate([(-x, -z), (x, -z), (x, z), (-x, z)], y * 2, min(bevel, x, z, y), "y", centre)


def loop(centre, r, wire, axis=(0, 1, 0), segs=24, sides=8, squash=1.0):
    """Ring of round wire."""
    k = np.asarray(axis, float)
    x = np.cross(k, (0, 0, 1.0)) if abs(k[2]) < 0.9 else np.array((1.0, 0, 0))
    y = np.cross(k, x)
    a = np.arange(segs) / segs * 2 * np.pi
    path = np.asarray(centre) + r * np.cos(a)[:, None] * x + r * squash * np.sin(a)[:, None] * y
    v, f, uv = tube(path, wire, wire, up=axis, sides=sides, closed=True)
    return v, outward(v, f), uv


def material(colour, grain=0.10, streak=0.0, wear=0.0, size=64, seed=0):
    """Small tile of one material: mottled, optionally grained lengthwise and worn bright."""
    yy, xx = np.mgrid[0:size, 0:size] / size
    p = np.stack([xx, yy, 0 * xx + seed * 1.7], -1).reshape(-1, 3)
    n = sdf.value_noise(p, 0.22, seed) * 0.6 + sdf.value_noise(p, 0.07, seed + 1) * 0.4
    tone = 1 + grain * n
    if streak:
        lines = sdf.value_noise(p * [1, 9, 1], 0.30, seed + 2) + 0.5 * sdf.value_noise(p * [1, 22, 1], 0.35, seed + 3)
        tone = tone * (1 + streak * lines)
    c = np.asarray(colour, float) * tone[:, None]
    if wear:
        c = c + (np.asarray(colour, float) * 1.9 + 0.05 - c) * (wear * smooth(0.35, 0.8, sdf.value_noise(p, 0.13, seed + 4)))[:,
                None]
    return np.clip(c, 0, 1).reshape(size, size, 3)


def label(paper, draw, size=(96, 128)):
    """Paper label: draw(x, y) gives (mask, colour) layers in coordinates -1..1."""
    yy, xx = (np.mgrid[0:size[0], 0:size[1]] + 0.5) / np.array(size)[:, None, None] * 2 - 1
    p = np.stack([xx, yy, 0 * xx], -1).reshape(-1, 3)
    c = np.asarray(paper, float) * (1 + 0.07 * sdf.value_noise(p, 0.3, 2))[:, None]
    c = c.reshape(*size, 3)
    frame = (np.maximum(np.abs(xx), np.abs(yy)) > 0.86) & (np.maximum(np.abs(xx), np.abs(yy)) < 0.92)
    c = np.where(frame[..., None], np.asarray(paper) * 0.45, c)
    for mask, colour in draw(xx, yy):
        c = c + (np.asarray(colour, float) - c) * np.clip(mask, 0, 1)[..., None]
    return images.blur(c.astype(np.float32), 0.5)
