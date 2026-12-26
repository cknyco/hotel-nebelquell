"""Flakes of limescale and stalactites that stand off the body as real geometry, for sharp edges and outlines."""
import numpy as np

import crust
import images
import pose
from heads import smooth
from parts import Part, grid_faces
from sdf import norm

SIDES, RINGS = 5, 3                                           # of a stalactite
FACE, EDGE = 12, 4                                            # texels of a flake: across its face, and down its broken edge
FLOOR = 0.014                                                 # nothing may hang lower than this in the bind pose


class Surface:
    """Triangles on which pieces can sit, gathered from several meshes. `stance` is the pose in which drips hang straight."""

    def __init__(self, rig, stance):
        self.names = rig.names
        turns = pose.solve(rig, None, stance)[0]
        self.down = np.einsum("bij,i->bj", turns, (0, 0, -1.0))         # straight down, seen from each bone
        self.corner, self.weight = [], []

    def add(self, v, f, weights):
        w = np.zeros((len(v), len(self.names)))
        for name, x in weights.items():
            w[:, self.names.index(name)] = x
        self.corner.append(v[f])
        self.weight.append(w[f[:, 0]])

    def spots(self, growth):
        """Middle, normal, area, scale and bone weights of every triangle."""
        tri, w = np.concatenate(self.corner), np.concatenate(self.weight)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        area = norm(n)
        middle = tri.mean(1)
        return tri, middle, n / np.maximum(area, 1e-12)[:, None], area, growth.amount(middle), w

    def draw(self, rng, score, tri, count, apart):
        """Random triangles by score, and a point on each; none closer than `apart`."""
        most, count = count, min(count * 3, int((score > 0).sum()))
        ids = rng.choice(len(score), count, replace=False, p=score / score.sum())
        u = np.sort(rng.random((count, 2)), axis=1)
        at = np.einsum("nkj,nk->nj", tri[ids], np.stack([u[:, 0], u[:, 1] - u[:, 0], 1 - u[:, 1]], 1))
        keep = []
        for i in range(count):
            if not keep or norm(at[keep] - at[i]).min() > apart:
                keep.append(i)
        keep = keep[:most]
        return ids[keep], at[keep]

    def weights(self, w, each):
        w = np.repeat(w, each, 0)
        return {n: w[:, i] for i, n in enumerate(self.names) if w[:, i].any()}


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def on_surface(tri, normal, p):
    """Points p moved on to the plane of the nearest triangle, and the normals there."""
    middle, near = tri.mean(1), np.empty(len(p), int)
    for part in np.array_split(np.arange(len(p)), max(1, len(p) // 200)):
        near[part] = ((p[part, None] - middle) ** 2).sum(2).argmin(1)
    n = normal[near]
    return p - n * ((p - middle[near]) * n).sum(1, keepdims=True), n


def flake_picture(growth, at, across, way, wide, high, rng):
    """One small tile for each flake: its face takes the colours of the scale around it, its broken edge shows the layers."""
    m = len(at)
    y, x = np.mgrid[0:FACE, 0:FACE] / (FACE - 1) * 2 - 1
    p = at[:, None] + (across[:, None] * x.ravel()[None, :, None] * wide[:, None, None] + way[:, None] * y.ravel()[None, :, None] * high[:, None, None])
    face = growth.paint(np.tile(crust.BONE * 0.9, (m * FACE * FACE, 1)), p.reshape(-1, 3), 0.35).reshape(m, FACE, FACE, 3)
    tone = rng.uniform(0.90, 1.06, (m, 1, 1, 1))
    face = (face * 0.70 + crust.CHALK * 0.27) * tone * (0.88 + 0.12 * smooth(-0.9, 0.3, y))[None, ..., None]      # fused above, worn bright at the lip
    layers = np.linspace(0, 1, EDGE)[None, :, None, None]
    edge = (crust.CHALK * 0.93 + (crust.BONE * 0.80 - crust.CHALK * 0.93) * layers) * tone * (1 + 0.05 * np.where(np.arange(EDGE) % 2, 1, -1))[None, :, None, None]
    tile = np.concatenate([face, np.broadcast_to(edge, (m, EDGE, FACE, 3))], 1)
    cols = int(np.ceil(np.sqrt(m * (FACE + EDGE) / FACE)))
    rows = -(-m // cols)
    tex = np.zeros((rows * (FACE + EDGE), cols * FACE, 3))
    for i in range(m):
        r, c = i // cols * (FACE + EDGE), i % cols * FACE
        tex[r:r + FACE + EDGE, c:c + FACE] = tile[i]
    corner = np.stack([np.arange(m) % cols * FACE, np.arange(m) // cols * (FACE + EDGE)], 1)
    return np.clip(tex, 0, 1), corner


def flakes(surface, growth, count, size, seed, lip=0.24):
    """Broken lips of the terraces: thin slabs that grow out of the scale on one side and end in a sharp edge on the other.

    lip is the greatest height of that edge as a share of the flake's size."""
    rng = np.random.default_rng(seed)
    tri, middle, normal, area, a, w = surface.spots(growth)
    down = surface.down[w.argmax(1)]
    part = growth.level(middle, a) % 1                        # just above the edge of a step
    clear = middle[:, 2] > FLOOR + 0.012
    ids, at = surface.draw(rng, area * np.clip(a - 0.20, 0, 1) ** 1.2 * (0.12 + smooth(0.55, 0.15, part)) * clear, tri, count, size * 0.50)
    n, m, a = normal[ids], len(ids), a[ids]
    fall = np.stack([growth.level(at + d, growth.amount(at + d)) - growth.level(at - d, growth.amount(at - d)) for d in np.eye(3) * 0.006], 1)
    way = unit(unit(-fall) + 0.7 * down[ids] + rng.normal(0, 0.30, (m, 3)))
    way = unit(way - n * (way * n).sum(1, keepdims=True) + 1e-6)
    across = np.cross(way, n)
    r = size * (0.34 + 0.75 * a) * np.clip(rng.lognormal(-0.05, 0.42, m), 0.45, 1.8)
    wide, high = r * rng.uniform(0.95, 1.70, m), r * rng.uniform(0.50, 0.85, m)
    angle = np.radians(np.array((-128, -78, -26, 26, 78, 128)) + rng.uniform(-17, 17, (m, 6)))
    reach = rng.uniform(0.66, 1.0, (m, 6))
    x, y = np.sin(angle) * reach, np.cos(angle) * reach
    spread = at[:, None] + across[:, None] * (x * wide[:, None])[..., None] + way[:, None] * (y * high[:, None])[..., None]
    ground, up = (q.reshape(m, 6, 3) for q in on_surface(tri, normal, spread.reshape(-1, 3)))
    out = unit(up + n[:, None])
    rise = (0.0012 + r * rng.uniform(0.4, 1.0, m) * lip)[:, None] * smooth(-0.75, 0.45, y) * rng.uniform(0.75, 1.15, (m, 6)) - 0.0025 * smooth(0.1, -0.6, y)
    top = ground + out * rise[..., None]
    low = ground - up * 0.004 - way[:, None] * (0.22 * r[:, None] * np.maximum(y, 0))[..., None]
    side = unit(across[:, None] * x[..., None] + way[:, None] * y[..., None])
    slope = unit(out - way[:, None] * (rise / r[:, None] * 0.8)[..., None])
    v = np.concatenate([top, top, low], 1).reshape(-1, 3)
    normals = np.concatenate([slope, unit(side + 0.25 * out), unit(side - 0.35 * out)], 1).reshape(-1, 3)
    i = np.arange(5)
    f = np.concatenate([[(0, k, k + 1) for k in range(1, 5)], np.stack([6 + i, 12 + i, 13 + i], 1), np.stack([6 + i, 13 + i, 7 + i], 1)])
    if np.einsum("ij,ij", np.cross(top[:, 1] - top[:, 0], top[:, 2] - top[:, 0]), n) < 0:
        f = f[:, ::-1]
    tex, corner = flake_picture(growth, at, across, way, wide, high, rng)
    face = np.stack([(x + 1) / 2, (y + 1) / 2], -1) * (FACE - 1) + 0.5
    rim = (np.arange(6) / 5 * (FACE - 2) + 1)[None].repeat(m, 0)
    edge = lambda row: np.stack([rim, np.full_like(rim, FACE + row)], -1)
    uv = (np.concatenate([face, edge(0.7), edge(EDGE - 0.7)], 1) + corner[:, None]) / tex.shape[1::-1]
    part = Part("flakes", v, (f[None] + (np.arange(m) * 18)[:, None, None]).reshape(-1, 3), uv.reshape(-1, 2), tex)
    part.n, part.weights = normals, surface.weights(w[ids], 18)
    return part


def drip_texture():
    """Along the stalactite: chalk at the root, then translucent bone, and a wet greenish tip."""
    rng = np.random.default_rng(6)
    t = np.linspace(0, 1, 128)[:, None, None]
    c = crust.CHALK + (crust.BONE * 1.1 - crust.CHALK) * smooth(0.05, 0.45, t)
    c = c + (np.array((0.56, 0.70, 0.60)) - c) * smooth(0.60, 0.97, t)
    rings = 0.975 + 0.025 * np.sin(t * 60 + 9 * np.sin(t * 7))
    return np.clip(c * rings * (0.94 + 0.10 * images.blur(rng.random((128, 32, 1)).astype(np.float32), 1.0)), 0, 1)


def spikes(at, way, length, radius, rng):
    """Stalactites from points `at` along `way`. Returns vertices, faces and uv; each has the same number of vertices."""
    m = len(at)
    side = unit(np.cross(way, np.tile((0.31, 0.27, 0.91), (m, 1))))
    other = np.cross(way, side)
    t = np.array((-0.10, 0.24, 0.64))
    wide = np.array((1.30, 0.68, 0.30)) * (1 + rng.uniform(-0.16, 0.16, (m, RINGS)))
    bend = rng.normal(0, 0.07, (m, 2))
    a = np.arange(SIDES) / SIDES * 2 * np.pi
    middle = (at[:, None] + way[:, None] * (t * length[:, None])[..., None]
              + (side * bend[:, :1] + other * bend[:, 1:])[:, None] * (t ** 2 * length[:, None])[..., None])
    ring = side[:, None] * np.cos(a)[None, :, None] + other[:, None] * np.sin(a)[None, :, None]
    v = middle[:, :, None] + ring[:, None] * (wide * radius[:, None])[..., None, None]
    tip = at + way * length[:, None] + (side * bend[:, :1] + other * bend[:, 1:]) * length[:, None]
    v = np.concatenate([v.reshape(m, -1, 3), tip[:, None]], 1)
    f = grid_faces(RINGS, SIDES, wrap=True)
    last = (RINGS - 1) * SIDES
    f = np.concatenate([f, [[last + i, RINGS * SIDES, last + (i + 1) % SIDES] for i in range(SIDES)]])
    if np.cross(v[0, f[0, 1]] - v[0, f[0, 0]], v[0, f[0, 2]] - v[0, f[0, 0]]) @ ring[0, 0] < 0:
        f = f[:, ::-1]
    each = RINGS * SIDES + 1
    uv = np.concatenate([np.stack([np.tile(np.arange(SIDES) / SIDES, RINGS), np.repeat(np.clip(t, 0.02, 1), SIDES)], 1), [[0.5, 0.99]]])
    return v.reshape(-1, 3), (f[None] + (np.arange(m) * each)[:, None, None]).reshape(-1, 3), np.tile(uv, (m, 1)), each


def stalactites(surface, growth, count, longest, seed, thick=0.0022):
    """They hang where water drips off: undersides and the lower ends of the scale. thick is the least radius of a root."""
    rng = np.random.default_rng(seed)
    tri, middle, normal, area, a, w = surface.spots(growth)
    down = surface.down[w.argmax(1)]
    under = smooth(-0.30, 0.55, (normal * down).sum(1))
    ends = np.clip(a - growth.amount(middle + down * 0.035), 0, 1)
    steep = smooth(-0.75, -0.35, (normal * down).sum(1))      # not from what faces upwards
    score = area * smooth(0.12, 0.4, a) * (0.7 * under + 1.6 * ends) * steep * (middle[:, 2] > FLOOR + 0.02)
    ids, at = surface.draw(rng, score, tri, count, 0.010)
    way = unit(down[ids] + normal[ids] * 0.10 + rng.normal(0, 0.04, (len(ids), 3)))
    long = longest * np.clip(rng.lognormal(-1.0, 0.55, len(ids)), 0.16, 1) * (0.5 + 0.5 * a[ids])
    long = np.minimum(long, (at[:, 2] - FLOOR) / np.maximum(-way[:, 2], 0.1))
    v, f, uv, each = spikes(at + normal[ids] * 0.002, way, long, thick + 0.080 * long, rng)
    part = Part("stalactites", v, f, uv, drip_texture())
    part.weights = surface.weights(w[ids], each)
    return part
