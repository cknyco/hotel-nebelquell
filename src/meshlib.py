"""NumPy mesh kit. A Kit collects parts by material; every wall and every prop in the rooms is made of these parts.

Each vertex also carries `tex` (local coordinates with the longest side of its part along x, so that wood grain runs the
right way) and each part a random number `rnd` that the shaders use for small colour differences.
"""
from contextlib import contextmanager
from itertools import product
from math import cos, pi, sin

import numpy as np


# ---------------------------------------------------------------------------------------------------------- noise

def _hash(cells, seed):
    x, y, z = cells.astype(np.int64).T
    h = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(points, seed=0):
    """Smooth value noise in 0..1 at (N, 3) points."""
    base = np.floor(points)
    t = points - base
    t = t * t * (3 - 2 * t)
    total = np.zeros(len(points))
    for corner in product((0, 1), repeat=3):
        weight = np.prod(np.where(corner, t, 1 - t), axis=1)
        total += weight * _hash(base + corner, seed)
    return total


def fbm(points, octaves=4, seed=0):
    """Layered noise, about 0..1."""
    points = np.asarray(points, float)
    return sum(noise(points * 2 ** i + i * 7.3, seed + i) * 0.5 ** i for i in range(octaves)) / (2 - 0.5 ** (octaves - 1))


# ----------------------------------------------------------------------------------------------------- transforms

def pose(x=0, y=0, z=0, yaw=0, lean=0, roll=0, scale=1):
    """Scale, then roll about y, lean about x, yaw about z, then move."""
    cy, sy, cl, sl, cr, sr = cos(yaw), sin(yaw), cos(lean), sin(lean), cos(roll), sin(roll)
    turn = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cl, -sl], [0, sl, cl]]) \
        @ np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    m = np.eye(4)
    m[:3, :3] = turn * scale
    m[:3, 3] = x, y, z
    return m


# ------------------------------------------------------------------------------------------------- box and profiles

def _chamfer_template():
    """Corner signs, the inset mask of the 24 vertices, and the faces of a box with cut edges, normals outward."""
    corners = np.array(list(product((-1, 1), repeat=3)))
    signs, inset = np.repeat(corners, 3, 0), np.tile(1 - np.eye(3), (8, 1))
    points = signs * (1 - 0.2 * inset)
    index = {tuple(c): i for i, c in enumerate(corners)}
    faces = {4: [], 3: [[i * 3, i * 3 + 1, i * 3 + 2] for i in range(8)]}
    for axis, s in product(range(3), (-1, 1)):
        ring = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = np.zeros(3, int)
            c[axis], c[(axis + 1) % 3], c[(axis + 2) % 3] = s, a, b
            ring.append(index[tuple(c)] * 3 + axis)
        faces[4].append(ring)
    for axis, a, b in product(range(3), (-1, 1), (-1, 1)):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        c0, c1 = np.zeros(3, int), np.zeros(3, int)
        c0[[axis, u, v]], c1[[axis, u, v]] = (-1, a, b), (1, a, b)
        i, j = index[tuple(c0)] * 3, index[tuple(c1)] * 3
        faces[4].append([i + u, j + u, j + v, i + v])
    for group in faces.values():
        for face in group:
            p = points[face]
            if np.cross(p[1] - p[0], p[2] - p[0]) @ p.mean(0) < 0:
                face.reverse()
    return signs, inset, [np.array(faces[4]), np.array(faces[3])]


SIGNS, INSET, BOX_FACES = _chamfer_template()


def chamfer_boxes(lo, hi, bevel):
    """(N, 24, 3) vertices of N boxes with cut edges."""
    lo, hi = np.atleast_2d(np.asarray(lo, float)), np.atleast_2d(np.asarray(hi, float))
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    b = np.minimum(bevel, 0.45 * (hi - lo).min(1))[:, None, None]
    return (lo + hi)[:, None] / 2 + SIGNS * ((hi - lo)[:, None] / 2 - b * INSET)


def catmull(points, steps=8):
    """A smooth curve through the points."""
    p = np.asarray(points, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, steps, endpoint=False)[:, None]
    parts = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
             for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack([*parts, p[-1:]])


def arch(x0, z0, x1, z1, rise=None, n=14):
    """Outline (x, z) of an opening with a round head, counter-clockwise from the lower left. rise = height of the head."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    rise = half if rise is None else rise
    a = np.linspace(0, pi, n)
    head = np.stack([mid + half * np.cos(a), z1 - rise + rise * np.sin(a)], 1)
    return np.vstack([[[x0, z0], [x1, z0]], head])


def circle(x, z, r, n=32):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1)


def rect(x0, z0, x1, z1):
    return np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], float)


def grid_faces(nu, nv, close_u=False, close_v=False):
    i = np.arange(nu if close_u else nu - 1)[:, None]
    j = np.arange(nv if close_v else nv - 1)[None]
    a, b = i * nv + j, (i + 1) % nu * nv + j
    c, d = (i + 1) % nu * nv + (j + 1) % nv, i * nv + (j + 1) % nv
    return np.stack([a, b, c, d], -1).reshape(-1, 4)


# ------------------------------------------------------------------------------------------------------------ kit

class Kit:
    """Parts in world space. `with kit.at(...)` moves everything that is added inside the block."""

    def __init__(self, seed=0):
        self.parts, self.frame, self.rng = {}, np.eye(4), np.random.default_rng(seed)

    @contextmanager
    def at(self, *args, **kwargs):
        outer, self.frame = self.frame, self.frame @ pose(*args, **kwargs)
        yield self
        self.frame = outer

    def add(self, mat, verts, faces, tex=None):
        """verts (V, 3) or many copies (N, V, 3); faces is a list of index arrays, one per polygon size."""
        verts = np.asarray(verts, float)
        verts = verts[None] if verts.ndim == 2 else verts
        n, count, _ = verts.shape
        order = np.argsort(-np.ptp(verts, axis=1), axis=1, kind="stable")
        if tex is None:
            tex = np.take_along_axis(verts, order[:, None].repeat(count, 1), 2) + self.rng.uniform(0, 40, (n, 1, 3))
        rnd = np.repeat(self.rng.random(n), count)
        world = verts.reshape(-1, 3) @ self.frame[:3, :3].T + self.frame[:3, 3]
        shift = np.arange(n)[:, None, None] * count
        faces = [(np.asarray(f)[None] + shift).reshape(-1, np.shape(f)[-1]) for f in faces if len(f)]
        self.parts.setdefault(mat, []).append((world, tex.reshape(-1, 3), rnd, faces))

    # -- solids
    def box(self, mat, lo, hi, bevel=0.006):
        """One box, or many when lo and hi are (N, 3)."""
        self.add(mat, chamfer_boxes(lo, hi, bevel), BOX_FACES)

    def lathe(self, mat, profile, x=0, y=0, z=0, n=24, arc=2 * pi):
        """Turned shape from (radius, height) pairs, bottom to top. arc < 2 pi leaves it open."""
        p = np.asarray(profile, float)
        closed = arc > 2 * pi - 1e-6
        a = np.linspace(0, arc, n, endpoint=not closed)
        ring = np.stack([np.cos(a), np.sin(a)], 1)
        verts = np.concatenate([p[None, :, :1] * ring[:, None], np.broadcast_to(p[None, :, 1:], (n, len(p), 1))], 2)
        faces = [grid_faces(n, len(p), close_u=closed)]
        if closed:
            faces += [np.arange(n)[None, ::-1] * len(p)] if p[0, 0] > 1e-4 else []
            faces += [np.arange(n)[None] * len(p) + len(p) - 1] if p[-1, 0] > 1e-4 else []
        self.add(mat, verts.reshape(-1, 3) + (x, y, z), faces)

    def tube(self, mat, points, r, n=10, smooth=0):
        """Round bar along a line of points; r is one radius or one per point. smooth > 0 bends it through the points."""
        p = np.asarray(points, float)
        radii = np.broadcast_to(np.asarray(r, float), len(p))
        if smooth:
            old = np.linspace(0, 1, len(p))
            p = catmull(p, smooth)
            radii = np.interp(np.linspace(0, 1, len(p)), old, radii)
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        side = np.cross(t[0], [0, 0, 1] if abs(t[0][2]) < 0.9 else [1, 0, 0])
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        rings = []
        for centre, along, radius in zip(p, t, radii):
            side = side - along * (side @ along)
            side /= np.linalg.norm(side)
            other = np.cross(along, side)
            rings.append(centre + radius * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * other))
        k = len(p)
        self.add(mat, np.concatenate(rings), [grid_faces(k, n, close_v=True)[:, ::-1],
                                              np.stack([np.arange(n)[::-1], np.arange(n) + (k - 1) * n])])

    def ball(self, mat, centre, r, rough=0.0, freq=3.0, n=14, seed=None):
        """Ellipsoid; `rough` pushes its surface about, for stones, lumps of crust and coal."""
        u, v = np.linspace(0, 2 * pi, 2 * n, endpoint=False), np.linspace(0, pi, n)
        d = np.stack([np.outer(np.cos(u), np.sin(v)), np.outer(np.sin(u), np.sin(v)),
                      np.broadcast_to(-np.cos(v), (2 * n, n))], -1).reshape(-1, 3)
        push = 1 + rough * (2 * fbm(d * freq + 9, 3, self.rng.integers(1e6) if seed is None else seed) - 1)
        self.add(mat, np.asarray(centre) + d * push[:, None] * np.broadcast_to(r, 3), [grid_faces(2 * n, n, close_u=True)])

    def cushion(self, mat, lo, hi, square=5.0, sag=0.0, n=10):
        """Soft block: a box with full, rounded sides. sag pulls the middle of the top down."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        g = np.linspace(-1, 1, n)
        for axis, s in product(range(3), (-1, 1)):
            a, b = np.meshgrid(g, g, indexing="ij")
            p = np.empty((n * n, 3))
            p[:, axis], p[:, (axis + 1) % 3], p[:, (axis + 2) % 3] = s, a.ravel(), b.ravel()
            p /= (np.abs(p) ** square).sum(1, keepdims=True) ** (1 / square)
            top = np.clip(p[:, 2], 0, 1) * np.exp(-2 * (p[:, 0] ** 2 + p[:, 1] ** 2))
            world = (lo + hi) / 2 + p * (hi - lo) / 2
            world[:, 2] -= sag * top
            faces = grid_faces(n, n)
            self.add(mat, world, [faces if s > 0 else faces[:, ::-1]])

    # -- extrusions; outlines are (x, z) pairs, counter-clockwise, seen from the front (+y)
    def slab(self, mat, outline, y0, y1):
        """Flat plate with this outline, between two depths."""
        o = np.asarray(outline, float)
        k = len(o)
        verts = np.vstack([np.insert(o, 1, y0, axis=1), np.insert(o, 1, y1, axis=1)])
        i = np.arange(k)
        sides = np.stack([i, i + k, (i + 1) % k + k, (i + 1) % k], 1)
        self.add(mat, verts, [sides, i[None], i[None, ::-1] + k])

    def plate(self, mat, outline, z0, z1):
        """The same for an (x, y) outline between two heights."""
        o = np.asarray(outline, float)
        k = len(o)
        verts = np.vstack([np.insert(o, 2, z0, axis=1), np.insert(o, 2, z1, axis=1)])
        i = np.arange(k)
        sides = np.stack([i, (i + 1) % k, (i + 1) % k + k, i + k], 1)
        self.add(mat, verts, [sides, i[None, ::-1], i[None] + k])

    def rim(self, mat, outline, profile, closed=True):
        """Moulding around an outline. profile: (inward, y) pairs from the outer edge to the inner one."""
        o = np.asarray(outline, float)
        nxt, prv = np.roll(o, -1, 0) - o, o - np.roll(o, 1, 0)
        if not closed:
            nxt[-1], prv[0] = prv[-1], nxt[0]
        n1, n2 = (np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12) for e in (prv, nxt))
        mitre = (n1 + n2) / (1 + (n1 * n2).sum(1, keepdims=True)).clip(0.2)
        verts = np.array([[*(p + m * u), y] for p, m in zip(o, mitre) for u, y in profile])[:, [0, 2, 1]]
        self.add(mat, verts, [grid_faces(len(o), len(profile), close_u=closed)[:, ::-1]])

    def mould(self, mat, p0, p1, profile, out):
        """Straight moulding from p0 to p1. profile: (outward, up) pairs, bottom to top; `out` is the (x, y) way off the wall."""
        p0, p1, prof = np.asarray(p0, float), np.asarray(p1, float), np.asarray(profile, float)
        off = np.stack([prof[:, 0] * out[0], prof[:, 0] * out[1], prof[:, 1]], 1)
        k = len(prof)
        if np.cross([*out, 0], p1 - p0)[2] < 0:
            p0, p1 = p1, p0
        self.add(mat, np.vstack([p0 + off, p1 + off]), [grid_faces(2, k), np.stack([np.arange(k), np.arange(k)[::-1] + k])])

    # -- surfaces
    def sheet(self, mat, points, image=False):
        """Grid of points (nu, nv, 3): cloth, snow, rock. image: `tex` runs from 0 to 1 over the grid, for pictures."""
        points = np.asarray(points, float)
        nu, nv, _ = points.shape
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        tex = np.stack([u, v, 0 * u], -1).reshape(-1, 3) if image else None
        self.add(mat, points.reshape(-1, 3), [grid_faces(nu, nv)], tex)

    def card(self, mat, x0, z0, x1, z1, y):
        """An upright picture facing +y; x0 is its left edge as the viewer sees it, so x0 > x1."""
        self.sheet(mat, [[[x0, y, z0], [x0, y, z1]], [[x1, y, z0], [x1, y, z1]]], image=True)

    def field(self, mat, x0, y0, x1, y1, height, step=0.05):
        """Height field: height(x, y) -> z on a regular grid."""
        xs, ys = (np.linspace(a, b, max(2, int((b - a) / step) + 1)) for a, b in ((x0, x1), (y0, y1)))
        x, y = np.meshgrid(xs, ys, indexing="ij")
        self.sheet(mat, np.stack([x, y, height(x, y)], -1))

    def meshes(self):
        """Per material: vertices, tex, rnd and faces, joined into one mesh."""
        for mat, parts in self.parts.items():
            starts = np.cumsum([0] + [len(p[0]) for p in parts])
            faces = [f + s for (_, _, _, group), s in zip(parts, starts) for f in group]
            yield mat, *(np.concatenate([p[i] for p in parts]) for i in range(3)), faces
