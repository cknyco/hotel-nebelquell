"""What Jhon's face needs to be right from the side: the straight nose, round lips, the line of the jaw and the far cheek.
Everything moves back and forward or, under the jaw, inwards, so his face from the front stays as it is. Units: millimetres."""
import numpy as np

from faces import bump, smooth

# height z and depth x of the middle line from the forehead to the ball of the nose, along the ridge of the side drawing
RIDGE = [(46, None), (38, 35.0), (30, 37.9), (22, 38.9), (15, 38.6), (9, 38.0), (4, 37.4), (-1, 37.3), (-6, 38.4), (-12, 40.9), (-19, 45.4),
         (-26, 50.9), (-33, None)]
# y, z, reach across, reach up, push forward: from the far outline of the three-quarter drawing
FULLER = [(50, 14, 14, 9, 3.4), (46, 42, 20, 13, -2.2), (56, -16, 14, 17, -3.4), (31, -108, 9, 17, 6.5), (40, -90, 11, 13, 3.5), (8, -104, 8, 12, 0.9), (22, -118, 11, 9, 6.0), (0, -119, 14, 6, 3.0)]
FAR = [(47, -65, 15, 27, 7.6)]                                # beside the mouth on his right, as that outline shows it,
NEAR = [(57, -64, 11, 25, 6.8)]                               # and on his left, where the corner keeps its place in the side view
# x and z of the edge of the jaw, from under the ear over its angle to the chin, and how deep the neck lies behind it
JAW = [(-72, -50, 1.5), (-68, -66, 4.5), (-62, -78, 5.5), (-54, -87, 5.5), (-43, -95, 4.6), (-32, -104, 3.0), (-20, -113, 1.4),
       (-8, -122, 0.0)]


def curve(z, points):
    """Smooth line through points of falling height."""
    from heads import pchip
    at = np.array(points, float)[::-1]
    return pchip(at[:, 0], at[:, 1:], np.clip(z, at[0, 0], at[-1, 0]))[:, 0]


def nose_line(p):
    """The middle line follows the ridge of the drawing: brow without a ledge, a clear root, a straight bridge."""
    front = p[:, 0, 0] > 0
    z, x = p[front, 0, 2][::-1] * 1000, p[front, 0, 0][::-1] * 1000
    order = np.argsort(z)
    now = lambda q: np.interp(q, z[order], x[order])
    points = [(h, now(h) if d is None else d) for h, d in RIDGE]
    q = p[..., 2] * 1000
    move = curve(q.ravel(), points).reshape(q.shape) - now(q)
    inside = (q < RIDGE[0][0]) & (q > RIDGE[-1][0]) & (p[..., 0] > 0)
    wide = 17 + 13 * smooth(6, 20, q)
    p[..., 0] += np.where(inside, move, 0) * bump(p[..., 1] * 1000 / wide) / 1000


def push(p, places, side=1):
    y, z = p[..., 1] * 1000 * side, p[..., 2] * 1000
    front = smooth(-50, -25, p[..., 0] * 1000)
    for y0, z0, ry, rz, fwd in places:
        p[..., 0] += fwd / 1000 * np.exp(-((y - y0) / ry) ** 2 - ((z - z0) / rz) ** 2) * front


FULL_LIPS = [(0, -61.5, 15, 4.0, 1.8), (0, -78, 15, 5.0, 1.3)]     # both lips come forward in the middle, y and z as above


def round_lips(p, index, corner, back=3.0, reach=5.0):
    """Rolls the edges of the lips inwards, so that they are round from the side and the teeth lie behind them."""
    push(p, FULL_LIPS)
    span = slice(0, corner + 1)
    t = p[index["mouth"], span, 1] / p[index["mouth"], corner, 1]
    amount = back * np.maximum(1 - t ** 2, 0) ** 0.7
    for edge, rows in ((index["mouth"], range(index["lip_top"], index["mouth"] + 1)),
                       (index["mouth_low"], range(index["mouth_low"], index["sulcus"]))):
        level = p[edge, span, 2].copy()
        for r in rows:
            d = np.clip(np.abs(p[r, span, 2] - level) * 1000 / reach, 0, 1)
            p[r, span, 0] -= amount * (1 - np.sqrt(1 - (1 - d) ** 2)) / 1000


def from_jaw(x, z):
    """Distance of places from the edge of the jaw, positive on the neck, and the depth of the neck there."""
    line = np.array(JAW, float)
    best, depth = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
    for (ax, az, a), (bx, bz, b) in zip(line[:-1], line[1:]):
        dx, dz = bx - ax, bz - az
        s = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
        off = np.hypot(x - ax - s * dx, z - az - s * dz)
        sign = np.where((x - ax) * dz - (z - az) * dx > 0, 1, -1)
        near = off < np.abs(best)
        best, depth = np.where(near, off * sign, best), np.where(near, a + (b - a) * s, depth)
    return best, depth


def jaw(p):
    """Lets the neck step back behind the edge of the jaw, from the ear to the chin."""
    away, depth = from_jaw(p[..., 0] * 1000, p[..., 2] * 1000)
    step = depth * smooth(-1, 8, away) * smooth(36, 12, away) * smooth(8, 25, p[..., 1] * 1000)
    p[..., 1] -= step / 1000
    p[..., 2] += 0.3 * step / 1000


# height z and the share of its width that the lower face keeps there, from the jaw line inside the front drawing
TAPER = [(-70, 1.0), (-80, 0.968), (-89, 0.907), (-99, 0.830), (-106, 0.776), (-114, 0.742), (-119, 0.70), (-126, 0.70)]


def taper(p):
    """Narrows the lower face towards a small round chin. The neck behind the edge of the jaw stays."""
    x, z = p[..., 0] * 1000, p[..., 2] * 1000
    away, _ = from_jaw(x, z)
    keep = np.interp(-z, [-a for a, _ in TAPER], [b for _, b in TAPER])
    p[..., 1] *= 1 - (1 - keep) * smooth(34, 2, away) * smooth(-75, -50, x)


def near_jaw(q):
    """1 along the edge of the jaw, 0 away from it, for points q in millimetres."""
    away, depth = from_jaw(q[:, 0], q[:, 2])
    return smooth(22, 8, np.abs(away)) * smooth(0.5, 2.5, depth) * smooth(8, 25, np.abs(q[:, 1]))
