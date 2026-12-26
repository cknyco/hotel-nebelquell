"""One soft, full cheek from the lower lid to the jaw: a thin sheet stretched over the places whose depth is known. The nose grows
out of it without a groove, and mouth, lids, outline and profile line stay where they are. Units inside are millimetres."""
import numpy as np

from faces import bump, smooth
from nose import join

# y, z, x: depth of the full cheek beside the nose and below the lid, as the three drawings give it together, then of the cheekbone
# and of the cheek beside and below the mouth, as the far cheek of the three-quarter drawing gives it
FULL = [(24, -39, 20.2), (24, -28, 19.8), (23, -18, 17.6), (31, -36, 17.4), (32, -22, 16.2), (36, -11, 12.6), (40, -32, 14.2),
        (36, -49, 12.8), (46, -14, 8.6), (54, -14, 3.8), (62, -14, -2.0), (48, -30, 10.4), (55, -30, 6.0), (62, -30, -0.6),
        (40, -45, 12.0), (48, -45, 8.0), (55, -45, 2.6), (45, -58, 6.6), (52, -58, 2.0), (46, -69, 4.2), (52, -69, -1.5),
        (42, -80, 6.4), (47, -80, 1.6), (52, -80, -7.0)]
BROAD = [(26, 34, 30.0), (34, 32, 26.6), (42, 32, 21.6), (34, 46, 25.0), (42, 46, 20.0), (34, 22, 24.0)]     # the same for the forehead


def sheet(at, x, weight, stiff=80.0):
    """Thin plate over the points `at` (y, z) with depths x. Returns the depth at any places."""
    kernel = lambda a, b: (lambda d: d * np.log(np.maximum(d, 1e-9)) / 2)(((a[:, None] - b[None]) ** 2).sum(2))
    flat = lambda a: np.concatenate([np.ones((len(a), 1)), a / 50], 1)
    n = len(at)
    m = np.zeros((n + 3, n + 3))
    m[:n, :n] = kernel(at, at) + np.diag(stiff / np.asarray(weight, float))
    m[:n, n:], m[n:, :n] = flat(at), flat(at).T
    c = np.linalg.solve(m, np.concatenate([x, np.zeros(3)]))
    return lambda q: np.concatenate([kernel(b, at) @ c[:n] + flat(b) @ c[n:] for b in np.array_split(q, 8)])


def free(y, z, side):
    """side: share of the head's half width. 0 where the old surface holds, 1 in the middle of the cheek, with soft borders."""
    lips = smooth(0.98, 1.35, np.hypot(y / 33, (z + 74) / 13))
    profile = np.maximum(smooth(-54, -46, z), smooth(14, 42, y))
    return smooth(-3, -16, z) * smooth(-106, -84, z) * smooth(0.97, 0.82, side) * lips * profile


def sides(p, y, z):
    """How far out each place y, z lies, as a share of the head's half width at that height."""
    rows, wide = np.arange(len(p)), p[..., 1].argmax(1)
    order = np.argsort(p[rows, wide, 2])
    return y / np.interp(z, *(p[rows, wide, k][order] * 1000 for k in (2, 1)))


def fill(p):
    """Lays the sheet into the left half p (rows, columns, 3) of the head, in metres."""
    q = p.reshape(-1, 3) * 1000
    y, z, old = q[:, 1], q[:, 2], q[:, 0].copy()
    front = (old > -50) & (z < 14) & (z > -140)
    loose = free(y, z, sides(p, y, z))
    # a plain rounded face falls back like this towards its sides: the sheet lies on top of that
    plain = lambda at: 75 * np.sqrt(1 - np.minimum(sides(p, at[:, 0], at[:, 1]), 0.985) ** 6)
    nose = (y < 27) & (z > -58) & (z < -4)                    # the sheet passes behind the nose
    picked = np.flatnonzero(front & (old > -30) & ~nose & (loose < 0.97))[::4]
    full = np.array(FULL, float)
    at, x = np.concatenate([q[picked, 1:], full[:, :2]]), np.concatenate([old[picked], full[:, 2]])
    weight = np.concatenate([np.maximum(1 - loose[picked], 0.004) ** 2, np.full(len(full), 0.3)])
    ridge = old - 60 * smooth(17, 32, y) - 60 * smooth(-50, -62, z) * smooth(12, 20, y)
    new = join(sheet(at, x - plain(at), weight)(q[:, 1:]) + plain(q[:, 1:]), ridge, 5.0)
    p[..., 0] = np.where(front, old + (new - old) * smooth(0.0, 0.35, loose), old).reshape(p.shape[:2]) / 1000


def forehead(p):
    """Rounds the forehead from the middle to the temples, where it fell away like a wedge. Neither outline nor profile moves."""
    q = p.reshape(-1, 3) * 1000
    y, z, old = q[:, 1], q[:, 2], q[:, 0].copy()
    loose = smooth(12, 26, y) * smooth(62, 50, y) * smooth(12, 28, z) * smooth(74, 54, z) * (old > -40)
    picked = np.flatnonzero((old > -40) & (y < 75) & (z > 8) & (z < 95) & (loose < 0.97))[::4]
    at = np.concatenate([q[picked, 1:], [(y_, z_) for y_, z_, _ in BROAD]])
    x = np.concatenate([old[picked], [x_ for *_, x_ in BROAD]])
    weight = np.concatenate([np.maximum(1 - loose[picked], 0.004) ** 2, np.full(len(BROAD), 0.12)])
    share = smooth(0, 0.35, loose)
    p[..., 0] = (old + np.where(share > 0, sheet(at, x, weight)(q[:, 1:]) - old, 0) * share).reshape(p.shape[:2]) / 1000


def bridge(p, high=15.0, low=-17.0):
    """One soft curve from the brow into the bridge of the nose, instead of a step and a flat piece."""
    front = p[:, 0, 0] > 0
    z, x = p[front, 0, 2][::-1] * 1000, p[front, 0, 0][::-1] * 1000
    order = np.argsort(z)
    at = lambda q: np.interp(q, z[order], x[order])
    t = np.clip((high - p[..., 2] * 1000) / (high - low), 0, 1)
    first, last = 0.2 * (low - high), 0.55 * (high - low)      # how steeply the profile runs at both ends
    want = (at(high) * (1 + 2 * t) * (1 - t) ** 2 + first * t * (1 - t) ** 2 + at(low) * t * t * (3 - 2 * t) - last * t * t * (1 - t))
    inside = (t > 0) & (t < 1) & (p[..., 0] > 0)
    p[..., 0] += np.where(inside, want - at(p[..., 2] * 1000), 0) * bump(p[..., 1] / 0.017) / 1000


def soften(p, edges, rounds=24):
    """Evens the skin beside nose and mouth and round the outer corner of the eye: every point moves towards the middle of its
    neighbours. edges: pairs of rows, the edges of lids and lips. They stay; beside the openings both rows of a pair are one."""
    rows = np.setdiff1d(np.arange(len(p)), [b for _, b in edges])
    q = p[rows]
    y, z = q[..., 1] * 1000, q[..., 2] * 1000
    share = smooth(12, 24, y) * smooth(-7, -14, z) * smooth(-120, -100, z) * smooth(1.0, 1.2, np.hypot(y / 37, (z + 72) / 11))
    eye = smooth(1.0, 1.25, np.hypot((y - 36) / 19, (z - 1) / 8.5)) * smooth(26, 44, y) * smooth(30, 18, z) * smooth(-20, -10, z)
    share = np.maximum(share, eye) * smooth(74, 62, y) * (q[..., 0] > -0.05)
    one = [np.abs(p[a] - p[b]).max(1) < 1e-6 for a, b in edges]
    for (a, _), shut in zip(edges, one):
        share[np.searchsorted(rows, a), ~shut] = 0
    for _ in range(rounds):
        near = [q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]
        w = [1 / np.maximum(np.linalg.norm(a - q[1:-1, 1:-1], axis=2), 2e-4) for a in near]
        middle = sum(a[..., 0] * b for a, b in zip(near, w)) / sum(w)
        q[1:-1, 1:-1, 0] += 0.6 * share[1:-1, 1:-1] * (middle - q[1:-1, 1:-1, 0])
    p[rows] = q
    for (a, b), shut in zip(edges, one):
        p[b, shut] = p[a, shut]
