"""Turns a clothed body, given as named distance layers, into painted parts: one tile per limb.

Each limb has an axis. A point's place on the tile is its angle round the axis and its position along it, so the tile
can be painted by looking for the surface along rays from the axis, without the mesh.
"""
import bpy
import numpy as np

import images
import sdf
from parts import Part


EXTRA = 0.2      # share of each tile repeated at its right edge, for triangles that cross the seam


class Limb:
    """Axis from a to b. `zero` is the direction of the middle of the tile; the seam is opposite."""

    def __init__(self, name, a, b, zero, size, span=(0.0, 1.0), outside=False):
        self.name, self.a, self.size, self.span = name, np.asarray(a, float), size, span
        self.outside = outside                                # look from outside: for skirts, which are hollow
        d = np.asarray(b, float) - a
        self.length = np.linalg.norm(d)
        self.axis = d / self.length
        zero = np.asarray(zero, float) - self.axis * (np.asarray(zero, float) @ self.axis)
        self.zero = zero / np.linalg.norm(zero)
        self.side = np.cross(self.axis, self.zero)

    def coords(self, p):
        """Angle -pi..pi and position 0..1 along the axis."""
        q = p - self.a
        return np.arctan2(q @ self.side, q @ self.zero), q @ self.axis / self.length

    def uv(self, angle, t):
        lo, hi = self.span
        return np.stack([angle / (2 * np.pi) + 0.5, (t - lo) / (hi - lo)], -1)

    def depth(self, p):
        """Distance from the axis."""
        q = p - self.a
        return np.linalg.norm(q - (q @ self.axis)[:, None] * self.axis, axis=1)

    def surface(self, f, shrink=1, reach=0.45):
        """Surface points for every texel of the tile (or of a smaller one), found by walking along rays."""
        h, w = self.size[0] // shrink, self.size[1] // shrink
        lo, hi = self.span
        t, g = np.meshgrid(lo + (np.arange(h) + 0.5) / h * (hi - lo), ((np.arange(w) + 0.5) / w - 0.5) * 2 * np.pi,
                           indexing="ij")
        start = self.a + t.ravel()[:, None] * self.length * self.axis
        ray = np.cos(g.ravel())[:, None] * self.zero + np.sin(g.ravel())[:, None] * self.side
        if self.outside:
            r = np.full(len(start), reach)
            for _ in range(40):
                r -= np.clip(f(start + ray * r[:, None]) * 0.9, 0, 0.06)
            return start + ray * r[:, None], t, g
        r = np.zeros(len(start))
        live = np.arange(len(start))
        for _ in range(40):
            d = f(start[live] + ray[live] * r[live, None])
            r[live] += np.clip(-d * 0.9, 0.0008, 0.06)
            live = live[(d < -0.0004) & (r[live] < reach)]
            if not len(live):
                break
        return start + ray * r[:, None], t, g


class Yoke:
    """The shoulders and collar as seen from above. Coordinates are scaled to match the trunk's tile, so patterns fit."""
    ROUND, TALL = 1.05, 0.74                                  # girth and height of the trunk in metres

    def __init__(self, name, front, back, wide, top, size):
        self.name, self.front, self.back, self.wide, self.top, self.size = name, front, back, wide, top, size

    def coords(self, p):
        return p[:, 1] / self.ROUND * 2 * np.pi, (self.front - p[:, 0]) / self.TALL

    def uv(self, angle, t):
        return np.stack([angle / (2 * np.pi) * self.ROUND / (2 * self.wide) + 0.5, t * self.TALL / (self.front - self.back)], -1)

    def depth(self, p):
        return self.top - p[:, 2]

    def surface(self, f, shrink=1):
        h, w = self.size[0] // shrink, self.size[1] // shrink
        x, y = np.meshgrid(self.front - (np.arange(h) + 0.5) / h * (self.front - self.back),
                           ((np.arange(w) + 0.5) / w - 0.5) * 2 * self.wide, indexing="ij")
        p = np.stack([x.ravel(), y.ravel(), np.full(h * w, self.top)], 1)
        for _ in range(40):
            p[:, 2] -= np.clip(f(p) * 0.9, 0, 0.06)
        angle, t = self.coords(p)
        return p, t.reshape(h, w), angle.reshape(h, w)


def simplify(v, f, target):
    """Blender's edge collapse down to a number of triangles."""
    me = bpy.data.meshes.new("body")
    me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = min(1.0, target / len(f))
    m.use_collapse_triangulate = True
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    co = np.empty(len(out.vertices) * 3, np.float32)
    out.vertices.foreach_get("co", co)
    ids = np.empty(len(out.loops), np.int32)
    out.loops.foreach_get("vertex_index", ids)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return co.reshape(-1, 3).astype(float), ids.reshape(-1, 3).astype(np.int64)


def vertex_normals(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    out = np.zeros_like(v)
    for k in range(3):
        np.add.at(out, f[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def paint(limb, layers, colour, spread):
    """Tile of one limb: garment colours with dark creases, soft fold shading and lines where garments meet.

    Also returns how far from the axis the painted surface lies.
    """
    names = list(layers)
    f = lambda p: np.minimum.reduce([layers[n](p) for n in names])
    exact, t, g = limb.surface(f)                             # shading at half size, materials at full size
    p = limb.surface(f, 2)[0]
    n = sdf.gradient(f, p, 0.0015)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    air = sdf.occlusion(f, p, n)
    small = (limb.size[0] // 2, limb.size[1] // 2, -1)
    yy, xx = np.mgrid[0:limb.size[0], 0:limb.size[1]]
    at = np.stack([(xx - 0.5) / 2, (yy - 0.5) / 2], -1)
    big = lambda a: images.sample(a.reshape(small), at)
    p, n, air = exact, big(n).reshape(-1, 3), big(air)
    t, g = t.ravel(), g.ravel()
    d = np.stack([layers[k](p) for k in names], 1)
    near, which = np.sort(d, axis=1), np.argmin(d - [spread.get(k, 0) for k in names], axis=1)
    out = np.zeros((len(p), 3))
    for i, name in enumerate(names):
        sel = which == i
        if sel.any():
            out[sel] = colour(name, p[sel], n[sel], limb.name, t[sel], g[sel])
    shape = lambda a: a.reshape(*limb.size, -1).astype(np.float32)
    lit = shape(n @ np.array([0.35, 0.0, 0.94]))
    folds = lit - images.blur(lit, limb.size[0] / 28)
    out = shape(out) * (0.52 + 0.48 * shape(air) ** 0.8) * (1 + 0.42 * folds)
    if len(names) > 1:
        line = shape(np.clip(1 - (near[:, 1] - near[:, 0]) / 0.0022, 0, 1))
        out = out * (1 - 0.55 * line)
    return np.clip(out, 0, 1), limb.depth(exact).reshape(limb.size)


def lining(layers, colour, p, limb):
    """Even colours for surfaces that no ray from the axis reaches: insides of collars, edges of openings.

    Returns the cell of a small tile for each point, and that tile.
    """
    names = list(layers)
    d = np.stack([layers[k](p) for k in names], 1)
    which = np.argmin(d, axis=1)
    angle, t = limb.coords(p)
    cells = np.zeros((8, 8 * len(names), 3), np.float32)
    for i, name in enumerate(names):
        sel = which == i
        if sel.any():
            c = colour(name, p[sel], np.tile((0.0, 0.0, 1.0), (sel.sum(), 1)), limb.name, t[sel], angle[sel])
            cells[:, 8 * i:8 * i + 8] = np.median(c, axis=0) * 0.88
    return (which + 0.5) / len(names), cells


def hidden(limb, radius, p, loose):
    """Which points lie off the surface that the tile shows."""
    angle, t = limb.coords(p)
    uv = limb.uv(angle, t)
    h, w = radius.shape
    y = np.clip((uv[:, 1] * h).astype(int), 1, h - 2)
    x = (uv[:, 0] * w).astype(int)
    far = limb.depth(p)
    gaps = [np.abs(radius[y + j, (x + i) % w] - far) for i in (-2, 0, 2) for j in (-1, 0, 1)]
    return np.min(gaps, 0) > loose


def build(layers, colour, limbs, label, lo, hi, step, target, mirror=(), loose=0.008,
          spread=None):
    """Meshes the union of the layers and splits it into one part per limb.

    label(p) gives each point its limb index. mirror maps a limb index to the limb whose tile it shares, mirrored in y.
    loose is how far, in metres, a triangle may lie off the painted surface before it counts as lining.
    spread lets the colour of an upper garment run past its edge by so many metres, to hide the step below it.
    """
    f = lambda p: np.minimum.reduce([d(p) for d in layers.values()])
    v, faces = sdf.mesh(f, lo, hi, step)
    v, faces = simplify(v, faces, target)
    n = vertex_normals(v, faces)
    middle = v[faces].mean(1)
    lab = label(middle)
    for i, limb in enumerate(limbs):
        if isinstance(limb, Yoke):                            # it takes what faces upwards from the trunk (limb 0)
            up = np.cross(v[faces[:, 1]] - v[faces[:, 0]], v[faces[:, 2]] - v[faces[:, 0]])
            up = up[:, 2] / np.maximum(np.linalg.norm(up, axis=1), 1e-12)
            lab[(lab == 0) & (up > 0.5) & (middle[:, 2] > limb.top - 0.24)] = i
    parts = []
    tiles = {}
    mirror = dict(mirror)
    for i, limb in enumerate(limbs):
        mine = faces[lab == i]
        if not len(mine):
            continue
        src = mirror.get(i, i)
        flip = np.array([1, -1, 1.0]) if src != i else 1.0
        if src not in tiles:
            tile, radius = paint(limbs[src], layers, colour, spread or {})
            tiles[src] = np.concatenate([tile, tile[:, :int(EXTRA * tile.shape[1])]], 1), radius
        middle = v[mine].mean(1) * flip
        off = hidden(limbs[src], tiles[src][1], middle, loose)
        if off.any():
            cell, plain = lining(layers, colour, middle[off], limbs[src])
            ids = mine[off].reshape(-1)
            part = Part(limb.name, v[ids], np.arange(len(ids)).reshape(-1, 3),
                    np.stack([np.repeat(cell, 3), np.full(len(ids), 0.5)], 1), plain)
            part.n, part.ids, part.tile = n[ids], ids, limb.name + "_lining"
            parts.append(part)
            mine = mine[~off]
        angle, t = limbs[src].coords(v[mine].reshape(-1, 3) * flip)
        angle = angle.reshape(-1, 3)
        wide = angle.max(1) - angle.min(1) > np.pi           # triangles across the seam run over the tile's edge
        angle = np.where(wide[:, None] & (angle < 0), angle + 2 * np.pi, angle)
        uv = np.clip(limbs[src].uv(angle.ravel(), t) / [1 + EXTRA, 1], 0.001, 0.999)
        key = np.concatenate([mine.reshape(-1, 1), np.round(uv * 1e5)], 1).astype(np.int64)
        _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        ids = mine.reshape(-1)[first]
        part = Part(limb.name, v[ids], back.reshape(-1, 3), uv[first], tiles[src][0])
        part.n, part.ids, part.tile = n[ids], ids, limbs[src].name
        parts.append(part)
    return parts, v, faces
