"""Bends a surface, given as a grid of points, softly until it meets the outlines of the three drawings."""
import numpy as np

from faces import VIEWS, bump, project, smooth
from outlines import reach, targets

NOISE = {"front": 0.8, "three_quarter": 2.5, "side": 0.8}     # millimetres by which each drawing may be missed
STIFF = 1.6                                                   # millimetres by which neighbouring knots may bend, about


def spline(t, spans):
    """Weights of the spans + 3 knots of a cubic spline at places t (0..1)."""
    x = np.clip(np.asarray(t, float), 0, 1) * spans
    i = np.minimum(x.astype(int), spans - 1)
    f = x - i
    out = np.zeros((len(x), spans + 3))
    for k, w in enumerate(((1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6)):
        out[np.arange(len(x)), i + k] = w
    return out


def folded(b, sign):
    """Knots beyond both ends become mirror images of those inside, for the half of an even (1) or odd (-1) surface."""
    out = b[:, 1:-1].copy()
    out[:, 1] += sign * b[:, 0]
    out[:, -2] += sign * b[:, -1]
    if sign < 0:
        out[:, 0] = out[:, -1] = 0
    return out


def closed(b):
    """Knots of a surface that runs once round: the last three are the first three."""
    out = b[:, :-3].copy()
    out[:, :3] += b[:, -3:]
    return out


def bend(knots, i, j):
    """Second differences of a table of knots, as rows of a matrix."""
    eye = np.eye(knots[0] * knots[1]).reshape(*knots, -1)
    parts = [np.diff(eye, 2, axis=k).reshape(-1, knots[0] * knots[1]) for k in (0, 1)]
    return np.concatenate([parts[0] * i, parts[1] * j])


def fit(person, cams, p, down, across, spans, hair=False, marks=np.zeros((0, 3)), rounds=8, soft=4.0):
    """Moves the grid p (rows, columns, 3). down and across: place of every row and column, 0..1. spans: how many pieces the
    movement has in both directions. The head is the left half of an even surface; hair runs all the way round.
    marks: points of the left half whose depth (x) the surface must have where it is seen from the front."""
    rows, cols = spline(down, spans[0]), spline(across, spans[1])
    sides = [closed(cols)] * 3 if hair else [folded(cols, 1), folded(cols, -1), folded(cols, 1)]
    size = (rows.shape[1], sides[0].shape[1])
    count = size[0] * size[1]
    stiff = np.concatenate([bend(size, 1, 1) / STIFF, np.eye(count) / 25])
    calm = np.zeros((3 * len(stiff), 3 * count))
    for k in range(3):
        calm[k * len(stiff):(k + 1) * len(stiff), k * count:(k + 1) * count] = stiff
    start, move = p.reshape(-1, 3) * 1000, np.zeros(3 * count)

    def row_of(at, way):
        """How the points `at` (indices) move along `way` with the knots."""
        r, c = at // p.shape[1], at % p.shape[1]
        return np.concatenate([(rows[r][:, :, None] * sides[k][c][:, None, :]).reshape(len(at), -1) * way[:, k:k + 1]
                               for k in range(3)], 1)
    now, best_cost, best_now = start, np.inf, start
    for _ in range(rounds + 1):
        both = now if hair else np.concatenate([now, now * [1, -1, 1]])
        left, right = [calm], [np.zeros(len(calm))]
        for view in VIEWS:
            mark, n = targets(person, view, hair, soft)
            axes = np.stack([project([*cams[view][:3], 1, 0, 0], e)[0] for e in np.eye(3)])
            uv = project(cams[view], both / 1000)[0]
            use = np.ones(len(both), bool)
            if view == "three_quarter":                       # there the far cheek makes the outline, not nose or lips
                use = ~((np.abs(both[:, 1]) < 27) & (both[:, 0] > 0) & (np.abs(both[:, 2] + 36) < 56))
            found, gap = reach(uv[use], mark, n)
            ok = np.isfinite(gap)
            at, way = np.flatnonzero(use)[found[ok]], n[ok] @ axes.T
            flip = np.where(at >= len(now), -1.0, 1.0)
            a = row_of(at % len(now), way * np.stack([np.ones(len(at)), flip, np.ones(len(at))], 1))
            left.append(a / NOISE[view])
            right.append((-gap[ok] / cams[view][3] * 1000 + a @ move) / NOISE[view])
        if len(marks):
            seen = np.flatnonzero(now[:, 0] > -50)
            at = np.array([seen[np.argmin(((now[seen, 1:] - m[1:] * 1000) ** 2).sum(1))] for m in marks])
            a = row_of(at, np.tile([1.0, 0, 0], (len(at), 1)))
            left.append(a / 1.0)
            right.append((marks[:, 0] * 1000 - now[at, 0] + a @ move) / 1.0)
        left, right = np.concatenate(left), np.concatenate(right)
        cost = ((left @ move - right) ** 2).sum()             # which points make the outline changes from round to round,
        if cost < best_cost:                                  # so the last round need not be the best one
            best_cost, best_now = cost, now
        move = 0.25 * move + 0.75 * np.linalg.lstsq(left, right, rcond=None)[0]
        now = start + np.stack([(rows @ move[k * count:(k + 1) * count].reshape(size) @ sides[k].T).ravel() for k in range(3)], 1)
    return best_now.reshape(p.shape) / 1000


def fit_profile(person, cams, p, wide, rounds=8, brow=False):
    """Brings the profile line from the bridge of the nose to the chin exactly on to the side drawing: every height of the face moves
    forward by itself, less and less towards `wide` metres beside the middle. p is the left half of the head, (rows, columns, 3).
    brow: does the same for the brow and the lower forehead."""
    mark, n = targets(person, "side", False, 2.0)
    cam = cams["side"]
    axes = np.stack([project([*cam[:3], 1, 0, 0], e)[0] for e in np.eye(3)])
    use = (mark[:, 0] < 480) & (n[:, 0] < -0.45)              # where the outline runs up and down
    mark, n = mark[use], n[use]
    high, fine, least = p[..., 2], 0.0025, 0.4
    if brow:
        zone = smooth(0.070, 0.030, high) * smooth(-0.002, 0.014, high)
        wide, fine, least = wide * (0.3 + 0.7 * smooth(0.002, 0.016, high)), 0.005, 0.4
    else:
        zone = smooth(0.002, -0.012, high)
    for _ in range(rounds):
        both = np.concatenate([p.reshape(-1, 3), p.reshape(-1, 3) * [1, -1, 1]])
        both = both[(both[:, 0] > -0.03) & (np.abs(both[:, 1]) < 0.05)]
        best, gap = reach(project(cam, both)[0], mark, n, 4.0, 25.0)
        ok = np.isfinite(gap)
        if brow:
            ok &= both[best, 2] > 0.008
        move = -gap[ok] / cam[3] / (n[ok] @ axes.T)[:, 0]
        w = np.exp(-((high[..., None] - both[best[ok], 2]) / fine) ** 2 / 2)
        fall = bump(p[..., 1] / wide) * smooth(-0.03, 0.0, p[..., 0]) * zone
        p[..., 0] += 0.7 * fall * (w @ move) / np.maximum(w.sum(-1), least)
    return p
