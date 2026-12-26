"""Builds a head as one structured grid: rows from headshape.py, columns from the nose round to the nape.

The grid is cut along the eye row and (Jhon) the mouth row, so lids and lips have clean edges that bones can move.
"""
import numpy as np

import cheeks
import contours
import fitting
import nose
import sideface
from faces import bump, midline, project, smooth
from headshape import FACE, FINER, ROWS
from outlines import reach, targets

HALF = 56   # columns from the middle of the face to the middle of the nape
CHEEK = ("fold", "beard", "bare", "fringe")                   # folds, beard and hair: there the outlines alone give the shape
NECK = {"christoph": 0.12, "jhon": 0}                         # share by which the fitted neck is too narrow in the front drawing
BROW = {"christoph": 0.0, "jhon": 0.0024}                     # metres
PULLED = ("eye_in", "eye_out", "mouth", "ala")             # marks whose depth the head must have


def pchip(x, y, q):
    """Monotone cubic interpolation of the columns of y."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, d = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    w1, w2 = (2 * h[1:] + h[:-1])[:, None], (h[1:] + 2 * h[:-1])[:, None]
    same = d[:-1] * d[1:] > 0
    m[1:-1][same] = ((w1 + w2) / (w1 / np.where(same, d[:-1], 1) + w2 / np.where(same, d[1:], 1)))[same]
    i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2)
    t = ((q - x[i]) / h[i])[:, None]
    a, b = y[i], y[i + 1]
    return ((1 + 2 * t) * (1 - t) ** 2 * a + t * (1 - t) ** 2 * h[i, None] * m[i] + t * t * (3 - 2 * t) * b
            + t * t * (t - 1) * h[i, None] * m[i + 1])


def rings(person, cams):
    """Interpolated rows. Returns a dict of per-row arrays in metres, plus the index of every named row."""
    table = ROWS[person]
    side, front = cams["side"], cams["front"]
    at, cols, index = [], [], {}
    pos = 0
    for name, f, base, sz, b, w, xw, nf, nb, steps in table:
        pf, pb = midline(side, [f])[0], midline(side, [b])[0]
        p0 = midline(side, [base])[0] if base else pf
        mid = midline(side, [(xw, sz)])[0]
        index[name] = pos
        at.append(pos)
        cols.append([pf[0], pf[2], p0[0], p0[2], mid[2], pb[0], pb[2], w / front[3], mid[0], nf, nb])
        pos += max(round(steps * FINER.get(name, 1.5)), 1)
    # a row that only repeats the one before it (a cut) splits the interpolation
    cuts = [i for i, r in enumerate(table) if r[-1] == 0 and i + 1 < len(table)]
    out = np.zeros((pos, 11))
    start = 0
    for stop in cuts + [len(table) - 1]:
        q = np.arange(at[start], at[stop] + 1)
        out[q] = pchip(at[start:stop + 1], np.array(cols[start:stop + 1]), q)
        start = stop + 1
    keys = "fx fz bx bz side_z back_x back_z width wide_x nf nb".split()
    ring = dict(zip(keys, out.T.copy()))
    # nose, lips and chin belong to the middle of the face only: the rings that run round the head change slowly
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ring["fx"]), np.diff(ring["fz"])))]) * 1000
    near = np.exp(-((s[:, None] - s) / 11.0) ** 2 / 2) * np.gradient(s)
    rows = np.arange(pos)
    face = smooth(index["forehead"], index["brow"], rows) * smooth(index["jaw_in"], index["chin"], rows)
    round_ = smooth(index["upper"], index["forehead"], rows) * smooth(index["neck"], index["throat"], rows)
    for key in keys[2:]:
        low = near @ ring[key] / near.sum(1)
        ring[key] += (low - ring[key]) * (face if key in ("bx", "bz") else round_)
    return ring, index


def column_fractions(person):
    """Share of the way round the head for each column: dense over eyes, nose and mouth."""
    step = np.interp(np.arange(HALF), [0, 12, 34, 42, 49, HALF - 1], [1.7, 1.7, 2.3, 5.0, 12, 16])
    return np.concatenate([[0], np.cumsum(step)]) / step.sum()


def round_front(xy, n):
    """Takes the point off V-shaped rows (roundness below 2), as a chin has none. Keeps the foremost x."""
    amount = np.clip(2 - n, 0, 1)
    sigma = 60 * amount
    if sigma < 2:
        return xy
    k = np.exp(-(np.arange(-180, 181) / sigma) ** 2 / 2)
    full = np.concatenate([xy[180:0:-1] * [1, -1], xy, xy[-2:-182:-1] * [1, -1]])
    soft = np.stack([np.convolve(full[:, i], k / k.sum(), "valid") for i in range(2)], 1)
    soft[:, 0] += (xy[0, 0] - soft[0, 0]) * bump(np.linspace(0, 1.6, len(xy)))
    keep = smooth(1, 0.5, np.linspace(0, 1, len(xy)))[:, None]
    return soft * keep + xy * (1 - keep)


def base_surface(ring, fractions, jaw_power):
    """Rings without nose and lips, sampled at the column fractions. Shape (rows, HALF + 1, 3)."""
    out = []
    a = np.linspace(0, np.pi, 721)
    c, s = np.cos(a), np.sin(a)
    for i in range(len(ring["fx"])):
        g = {k: v[i] for k, v in ring.items()}
        n = np.where(c >= 0, g["nf"], g["nb"])
        f, y = np.abs(c) ** (2 / n), g["width"] * s ** (2 / n)
        x = np.where(c >= 0, g["wide_x"] + (g["bx"] - g["wide_x"]) * f, g["wide_x"] + (g["back_x"] - g["wide_x"]) * f)
        z = np.where(c >= 0, g["side_z"] + (g["bz"] - g["side_z"]) * (1 - (1 - f) ** jaw_power),
                     g["side_z"] + (g["back_z"] - g["side_z"]) * f)
        line = np.stack([x, y, z], 1)
        line[:, :2] = round_front(line[:, :2], g["nf"])
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        out.append(np.stack([np.interp(fractions * arc[-1], arc, line[:, k]) for k in range(3)], 1))
    return np.array(out)


def add_bumps(p, face):
    for y, z, ry, rz, fwd, out in face["bumps"]:
        e = np.exp(-(((p[..., 1] * 1000 - y) / ry) ** 2 + ((p[..., 2] * 1000 - z) / rz) ** 2))
        e = np.where(p[..., 0] > -0.075, e, 0)
        p[..., 0] += fwd / 1000 * e
        p[..., 1] += out / 1000 * e


def round_crown(p, index):
    """Lays the rows round the pole on to one egg-shaped dome, so that the crown has neither point nor dent."""
    low, foot = index["hairline"], 0.02
    cap = p[:low + 1]
    x, y, z = (cap[..., 0] + 0.08) / 0.06, cap[..., 1] / 0.06, cap[..., 2]
    basis = np.stack([x ** 0, x, x * x, y * y, x ** 3, x * y * y], -1)      # the squared height of an egg is such a sum
    rows = np.arange(low + 1)[:, None] * np.ones(p.shape[1])
    weight = (0.15 + smooth(0, index["upper"], rows))[..., None]
    c = np.linalg.lstsq((basis * weight).reshape(-1, 6), ((z - foot)[..., None] ** 2 * weight).reshape(-1, 1), rcond=None)[0]
    keep = smooth(index["upper"], low, rows)
    p[:low + 1, :, 2] = z * keep + (foot + np.sqrt(np.maximum(basis @ c, 0))[..., 0]) * (1 - keep)


def dome(person, cams, p, index, rounds=8):
    """Lays the top of the head on to one smooth egg that meets the three outlines: the movement of match_outlines is too stiff
    for the last few millimetres and would leave a flat top."""
    low, foot = index["hairline"], 0.02
    rows = np.arange(low + 1)[:, None] * np.ones(p.shape[1])
    keep = smooth(index["upper"], low, rows)
    base = p[:low + 1].copy()
    cap = base.copy()
    x, y = (base[..., 0] + 0.08) / 0.06, base[..., 1] / 0.06
    basis = np.stack([x ** 0, x, x * x, y * y, x ** 3, x * y * y, x ** 4, x * x * y * y, y ** 4], -1)
    old = 0.05 + 0.6 * smooth(index["top"], low, rows)
    for _ in range(rounds):
        both = np.concatenate([cap.reshape(-1, 3), cap.reshape(-1, 3) * [1, -1, 1]])
        at, want, share = [], [], []
        for view in cams:
            mark, n = targets(person, view, False, 3.0)
            up = project([*cams[view][:3], 1, 0, 0], (0, 0, 1))[0]
            sees = n @ up > 0.35                              # where the outline is a roof rather than a wall
            best, gap = reach(project(cams[view], both)[0], mark[sees], n[sees], 4.0, 30.0)
            ok = np.isfinite(gap)
            share.append(np.full(ok.sum(), 8.0 if view == "front" else 3.0))
            at.append(best[ok] % rows.size), want.append(both[best[ok], 2] - gap[ok] / cams[view][3] / (n[sees][ok] @ up))
        at, want, share = (np.concatenate(q) for q in (at, want, share))
        a = np.concatenate([(basis * old[..., None]).reshape(-1, 9), share[:, None] * basis.reshape(-1, 9)[at], 0.02 * np.eye(9) * (np.arange(9) > 3)])
        b = np.concatenate([((base[..., 2] - foot) ** 2 * old).ravel(), share * (want - foot) ** 2, np.zeros(9)])
        c = np.linalg.lstsq(a, b, rcond=None)[0]
        cap[..., 2] = base[..., 2] * keep + (foot + np.sqrt(np.maximum(basis @ c, 0))) * (1 - keep)
    p[:low + 1] = cap


def in_space(person, cams, landmarks, without=()):
    """All measured points of the left half of the face, except those whose names begin with one of `without`."""
    more = {k: q for k, (q, _) in contours.in_space(person, cams).items() if not k.startswith(tuple(without) or "-")}
    for k in more:                                            # the side drawings show the far brow further forward than the near one
        more[k] = more[k] + (0.008 * k.startswith("brow"), 0, 0)
    return np.array([landmarks[k] for k in PULLED] + list(more.values()))


def match_depth(p, marks, size=0.020, stiff=0.05, middle=False):
    """Moves the face back or forward until it has the depth of the marks, softly in between. middle: the profile line stays."""
    marks = np.concatenate([marks, marks * [1, -1, 1]])
    face = p[p[..., 0] > -0.05]
    gap = [m[0] - face[np.argmin((face[:, 1] - abs(m[1])) ** 2 + (face[:, 2] - m[2]) ** 2), 0] for m in marks]
    if middle:
        line = p[(p[:, 0, 0] > 0) & (p[:, 0, 2] < 0.04), 0][::2]
        nose_ = p[(np.abs(p[:, 0, 2] + 0.025) < 0.020)][::2]  # the back of the nose stays round
        sides = nose_[np.arange(len(nose_)), np.argmin(np.abs(nose_[:, :12, 1] - 0.0065), axis=1)]
        line = np.concatenate([line, sides, sides * [1, -1, 1]])
        marks, gap = np.concatenate([marks, line]), np.concatenate([gap, np.zeros(len(line))])
    hill = lambda q: np.exp(-((q[:, None, 1:] - marks[None, :, 1:]) ** 2).sum(2) / (2 * size ** 2))
    force = np.linalg.solve(hill(marks) + np.diag(np.where(np.abs(marks[:, 1]) < 0.008, 0.03, stiff)), np.array(gap))
    p[..., 0] += (hill(p.reshape(-1, 3)) @ force).reshape(p.shape[:2]) * smooth(-0.060, -0.030, p[..., 0])


def root_of_nose(p, dip, high=0.015, low=-0.013):
    """Fills the hollow between brow and nose until it is only `dip` metres deep, in one soft curve."""
    front = p[:, 0, 0] > 0
    z, x = p[front, 0, 2][::-1], p[front, 0, 0][::-1]
    order = np.argsort(z)
    at = lambda q: np.interp(q, z[order], x[order])
    share = np.clip((p[..., 2] - low) / (high - low), 0, 1)
    want = at(low) + (at(high) - at(low)) * share - dip * np.sin(np.pi * share) ** 2
    lift = np.maximum(want - at(p[..., 2]), 0) * ((share > 0) & (share < 1))
    p[..., 0] += lift * bump(p[..., 1] / 0.019) * (p[..., 0] > 0)


def round_middle(p, reach=16):
    """Takes the ridge off the middle of forehead, lips and chin, where the two halves meet."""
    x = np.concatenate([p[:, reach:0:-1, 0], p[..., 0]], 1)
    k = np.exp(-(np.arange(-9, 10) / 3.0) ** 2 / 2)
    even = np.stack([np.convolve(row, k / k.sum(), "same") for row in x])[:, reach:]
    z = p[..., 2]
    weight = smooth(reach - 4, 2, np.arange(p.shape[1])) * (p[..., 0] > 0) * (smooth(-0.006, 0.022, z) + 0.7 * smooth(-0.050, -0.058, z))
    p[..., 0] += (even - p[..., 0]) * weight


def match_outlines(person, cams, p, index, landmarks):
    """Pulls the rough head on to the outlines of the three drawings, and eyes, nostrils and mouth to the depth that the
    drawings give them."""
    round_crown(p, index)
    steps = np.linalg.norm(np.diff(p, axis=0), axis=2).mean(1)
    down = np.concatenate([[0], np.cumsum(steps)]) / steps.sum()
    marks = np.array([landmarks[k] for k in PULLED])
    moved = fitting.fit(person, cams, p, down, column_fractions(person), (13, 10), marks=marks)
    move = moved - p
    out = np.linalg.norm(p - p[0].mean(0), axis=2, keepdims=True)
    move = move[0].mean(0) + (move - move[0].mean(0)) * smooth(0, 0.022, out)                # the crown moves as one
    inside = p[..., 1] * 0.3
    p = p + move * smooth(-0.165, -0.095, p[..., 2:])         # the neck stays as it is
    p[..., 1] = np.maximum(p[..., 1], inside)                 # neither half crosses the middle of the nape
    out = p[..., 1] / np.maximum(p[..., 1].max(1, keepdims=True), 1e-9)
    p[..., 1] *= 1 + NECK[person] * smooth(-0.095, -0.120, p[..., 2]) * out ** 2      # wider from the front, not from the side
    p[:, [0, -1], 1] = 0
    p = fitting.fit_profile(person, cams, p, 0.030)
    for _ in range(2):
        match_depth(p, in_space(person, cams, landmarks, CHEEK), 0.012, 0.3, middle=True)
        round_middle(p)
        p = fitting.fit_profile(person, cams, p, 0.022, 4)
    p = fitting.fit_profile(person, cams, p, 0.090, 6, brow=True)
    brow = bump((p[..., 2] - 0.020) / 0.030) * bump(p[..., 1] / 0.080) * (p[..., 0] > 0)
    p[..., 0] -= BROW[person] * brow                          # the drawing's outline runs along the hairs of the far brow
    root_of_nose(p, 0.0035)
    if person == "christoph":                                 # Jhon's skull lies under his hair
        dome(person, cams, p, index)
    pole = p[1].mean(0) * [1, 0, 1]
    p[0] = pole + (p[1] - pole) * 0.03                        # a tiny ring, so that normals exist there
    p[0, :, 2] = p[0, :, 2].max() + 0.0003
    return p


def lid_curves(t, eye):
    """Heights of the upper and lower lid edge over the eye, t = -1 inner corner to 1 outer corner."""
    e = np.clip(1 - np.abs(t) ** 2.2, 0, 1)
    return eye["up"] * e ** 0.75 * (1 - eye["lean"] * t), -eye["low"] * e ** 0.8 * (1 + 0.12 * t)


def slide(p, row, way, span, places, moves):
    """Slides the columns of the rows near `row` sideways: by `moves` (mm) at `places` along the way round the head (mm)."""
    line = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, len(way) // 4], axis=0), axis=1))]) * 1000
    k = np.exp(-((line - line[row]) / span) ** 2)
    p[..., 1] += k[:, None] * np.interp(way, places, moves) / 1000


def open_eyes(p, index, face, landmarks):
    """Moves the rows around the eye cut on to the lid edges and lays the lids on the eyeball."""
    eye = face["eye"]
    inner, outer = landmarks["eye_in"] * 1000, landmarks["eye_out"] * 1000
    row = index["eye"]
    yy = p[row, :, 1] * 1000
    front = p[row, :, 0] > -0.05
    ji = int(np.argmin(np.where(front, np.abs(yy - inner[1]), 1e9)))
    jo = int(np.argmin(np.where(front, np.abs(yy - outer[1]), 1e9)))
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[row], axis=0), axis=1))]) * 1000
    slide(p, row, way, 20.0, [0, way[ji], way[jo], way[jo] + 30], [0, inner[1] - yy[ji], outer[1] - yy[jo], 0])
    y, z = p[..., 1] * 1000, p[..., 2] * 1000
    t = (2 * y - inner[1] - outer[1]) / (outer[1] - inner[1])
    line = inner[2] + (outer[2] - inner[2]) * np.clip((t + 1) / 2, -0.4, 1.4)
    rise, drop = lid_curves(np.clip(t, -1, 1), eye)
    upper = np.arange(len(p))[:, None] <= row
    level = p[row, :, 2] * 1000
    reach = np.where(upper, max(17.0, 2.5 * eye["up"]), 15.0)
    fade = smooth(1, 0, np.abs(z - level) / reach) * smooth(1.6, 1.0, np.abs(t)) * (p[..., 0] > -0.05)
    z = z + fade * (np.where(upper, rise, drop) + line - level)
    d2 = (y - eye["y"]) ** 2 + (z - eye["z"]) ** 2
    ball = eye["x"] + np.sqrt(np.clip((eye["r"] + 1.1) ** 2 - d2, 0, None))
    off = np.hypot((t + 0.02) / 1.05, (z - line - 1) / np.where(z > line, 13.0, 10.0))
    near = smooth(1.35, 0.75, off) * (p[..., 0] > -0.05)
    x = p[..., 0] * 1000 * (1 - near) + ball * near
    p[..., 0] = np.where((near > 0) & (np.abs(t) < 1.15), np.maximum(x, ball), x) / 1000
    p[..., 2] = z / 1000
    shut = np.arange(p.shape[1])
    shut = (shut <= ji) | (shut >= jo)                        # beside the opening both rows are one
    p[row, shut] = p[row + 1, shut] = (p[row, shut] + p[row + 1, shut]) / 2
    return ji, jo


def open_mouth(p, index, face):
    """Curves the mouth rows up to the corners. Returns the corner column."""
    row, y0, z0, lift = index["mouth"], face["mouth_y"], face["mouth_z"], face["mouth_lift"]
    y = p[row, :, 1] * 1000
    jc = int(np.argmin(np.where(p[row, :, 0] > -0.04, np.abs(y - y0), 1e9)))
    split = "mouth_low" in index
    rows = np.arange(len(p))
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[row], axis=0), axis=1))]) * 1000
    slide(p, row, way, 14.0, [0, way[jc], way[jc] + 34], [0, y0 - y[jc], 0])
    tall = p[:, 0, 2] * 1000
    for r0, side in ((row, rows <= row), (index.get("mouth_low", row), rows >= index.get("mouth_low", row))):
        yy = p[r0, :, 1] * 1000
        t = np.where(way < way[jc] + 60, np.clip(yy / y0, 0, 2), 2)
        want = tall[r0] + (z0 + lift - tall[r0]) * np.clip(t, 0, 1) ** 2.0
        dz = (want - p[r0, :, 2] * 1000) * smooth(32, 0, way - way[jc])
        p[side, :, 2] += (np.exp(-((tall[side] - tall[r0]) / 15.0) ** 2)[:, None] * dz) / 1000
    if split:                                                 # outside the corners both rows are one
        close = smooth(1.5, 9.0, way[jc] - way) if "corner" in face else np.ones(len(way))
        middle, near = (p[row] + p[row + 1]) / 2, 7.0        # towards the corner the lips come together
        for r0, side in ((row, rows <= row), (row + 1, rows > row)):
            move = (middle - p[r0]) * (1 - close)[:, None] * (np.arange(len(way)) <= jc)[:, None]
            p[side] += np.exp(-((p[side][..., 2:] - p[r0][None, :, 2:]) * 1000 / near) ** 2) * move
        p[row + 1, jc:] = p[row, jc:] = (p[row, jc:] + p[row + 1, jc:]) / 2
    return jc


def build(person, cams, landmarks):
    """Returns dict: grid (rows, 2 HALF + 1, 3) in metres, faces, uv in 0..1, and indices the rig needs."""
    face = FACE[person]
    ring, index = rings(person, cams)
    p = base_surface(ring, column_fractions(person), face["jaw_power"])
    add_bumps(p, face)
    match_depth(p, in_space(person, cams, landmarks, ("nostril", "wing", "lip", "patch", *CHEEK)), 0.022, 0.1)
    nose.add(p, ring, index, face)
    if "hair" in face:                                        # clipped hair stands out a little from the scalp
        du, dv = np.gradient(p, axis=1), np.gradient(p, axis=0)
        n = np.cross(dv, du)
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        p += n * (face["hair"] / 1000 * smooth(-0.035, -0.070, p[..., 0]) * smooth(-0.088, -0.060, p[..., 2]))[..., None]
    p = match_outlines(person, cams, p, index, landmarks)
    if person == "jhon":
        cheeks.fill(p)
        cheeks.forehead(p)
        sideface.nose_line(p)
        sideface.push(p, sideface.FULLER)
        sideface.taper(p)
        sideface.jaw(p)
    ji, jo = open_eyes(p, index, face, landmarks)
    jc = open_mouth(p, index, face)
    if person == "jhon":
        cheeks.soften(p, [(index["eye"], index["eye_low"]), (index["mouth"], index["mouth_low"])])
        sideface.round_lips(p, index, jc)
    grid = np.concatenate([p[:, :0:-1] * [1, -1, 1], p], 1)
    if person == "jhon":
        sideface.push(grid, sideface.FAR, -1)
        sideface.push(grid, sideface.NEAR)
    rows, cols = grid.shape[:2]
    v = np.arange(rows, dtype=float)
    for cut in ("eye_low", "mouth_low"):
        if cut in index:
            v[index[cut]:] -= 1
    if person == "jhon":                                      # brows and forehead get more of the picture than their few rows
        step = np.diff(v)
        arc = np.linalg.norm(np.diff(grid[:, HALF - 24:HALF + 25], axis=0), axis=2).mean(1) * step
        v = np.concatenate([[0], np.cumsum(step / step.sum() + arc / arc.sum())])
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, cols)[None], (v / v[-1])[:, None]), -1)
    holes = np.zeros((rows - 1, cols - 1), bool)              # quads left out: the openings
    skip = np.zeros_like(holes)                               # quads of no height: outside the openings
    skip[index["eye"]] = True
    for a, b in ((HALF + ji, HALF + jo), (HALF - jo, HALF - ji)):
        holes[index["eye"], a:b] = True
    if "mouth_low" in index:
        skip[index["mouth"]] = True
        holes[index["mouth"], HALF - jc:HALF + jc] = True
    still = lambda q: np.zeros_like(q)                        # uneven.py may change this
    return dict(grid=grid, even=grid, uneven=still, uv=uv, index=index, open=holes, skip=skip, eye_cols=(ji, jo), mouth_col=jc, face=face)
