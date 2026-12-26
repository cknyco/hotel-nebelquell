"""Jhon's large waves, traced in the three drawings from the root to the tip: they rise from the hairline, sweep over to his left
and run back over the head. Each is one broad lock with a round back that grows out of the hair and ends in a loose point."""
import numpy as np

import images
from contours import along
from faces import project, smooth
from parts import grid_faces
from sdf import value_noise

# (width in pixels, height in millimetres, points in pixels). Later ones lie on top of earlier ones.
WAVES = {
    "front": [
        (30, 3.6, [(352, 266), (337, 242), (341, 214), (362, 191), (396, 174), (432, 166)]),
        (30, 4.4, [(394, 262), (384, 232), (394, 202), (424, 178), (466, 164), (508, 160)]),
        (30, 4.8, [(436, 262), (427, 236), (438, 206), (472, 182), (516, 170), (560, 170)]),
        (28, 5.0, [(466, 264), (470, 238), (494, 211), (532, 192), (578, 184), (620, 194)]),
        (28, 4.8, [(486, 260), (516, 236), (556, 216), (600, 211), (636, 226), (662, 254)]),
        (24, 4.4, [(522, 254), (560, 240), (600, 240), (632, 256), (652, 282), (664, 308)]),
    ],
    "three_quarter": [
        (30, 4.0, [(470, 206), (516, 196), (560, 202), (600, 222), (636, 250), (662, 284)]),
        (28, 4.2, [(520, 236), (560, 232), (600, 246), (634, 272), (658, 304), (670, 338)]),
        (28, 3.8, [(560, 170), (606, 178), (646, 198), (680, 228), (704, 264), (718, 300)]),
    ],
    "side": [
        (32, 5.0, [(322, 208), (338, 180), (370, 162), (412, 154), (456, 160)]),
        (30, 4.2, [(404, 172), (446, 156), (494, 152), (542, 162), (580, 182)]),
        (32, 5.2, [(520, 164), (570, 162), (616, 174), (656, 198), (684, 230)]),
        (28, 4.6, [(668, 196), (704, 214), (730, 246), (740, 284), (736, 322)]),
        (28, 3.8, [(446, 176), (490, 172), (532, 184), (568, 206), (594, 236), (606, 270)]),
        (28, 4.0, [(470, 212), (512, 212), (550, 230), (584, 258), (608, 292), (620, 328)]),
        (26, 3.6, [(430, 270), (470, 284), (512, 280), (552, 288), (586, 308), (612, 338)]),
        (28, 3.6, [(568, 178), (612, 190), (646, 214), (664, 246), (662, 280), (672, 314)]),
        (26, 3.4, [(642, 192), (680, 212), (706, 244), (716, 280), (712, 318), (718, 350)]),
        (24, 3.2, [(610, 284), (642, 300), (664, 330), (672, 364), (668, 398)]),
        (24, 3.0, [(676, 306), (698, 334), (706, 368), (702, 404), (694, 440)]),
        (24, 3.0, [(520, 306), (556, 316), (588, 338), (610, 368), (618, 400)]),
    ],
}
# No drawing shows the top and the back. There the waves run on in the same way: rows of them, seen from above and from behind,
# as (view, starts across, start and end along, sideways drift, width, height), all in millimetres.
UNSEEN = [
    ("back", (-44, -22, 0, 22, 44), (4, 62), 6, 19, 1.7), ("back", (-52, -31, -10, 11, 32, 53), (-38, 26), 7, 20, 2.6),
    ("back", (-42, -21, 0, 21, 42), (-84, -18), 8, 20, 3.2),
    ("above", (-34, -12, 10, 32), (-88, -136), 10, 20, 3.4), ("above", (-26, -4, 18), (-46, -112), 14, 21, 3.8),
    ("above", (-34, -13, 8, 29), (-4, -72), 16, 21, 4.0),
]
EYES = {"back": (np.pi, 0, 0, 1000.0, 0, 0), "above": (0, np.pi / 2, 0, 1000.0, 0, 0)}       # cameras in millimetres
BOTH = ("side",)                                              # drawn from his left only: his right side wears them mirrored
STEPS, WIDE = 19, 7


def raised(cam, points, surface, normals):
    """Pixels of a drawing as points in space, at the depth of the hair where it is seen there or is nearest to them."""
    axes = np.array([project([*cam[:3], 1, 0, 0], e)[0] for e in np.eye(3)])
    right, down, toward = axes[:, 0], axes[:, 1], project([*cam[:3], 1, 0, 0], np.eye(3))[1]
    uv, depth = project(cam, surface)
    seen = normals @ toward > -0.05
    uv, depth = uv[seen], depth[seen]
    d2 = ((uv[None] - np.asarray(points, float)[:, None]) ** 2).sum(2)
    near = np.maximum(0.0, d2 - d2.min(1, keepdims=True))
    w = np.exp(-near / (2 * (0.0027 * cam[3]) ** 2))
    d = np.where(w > 0.4, depth[None], -9).max(1)
    at = (np.asarray(points, float) - cam[4:]) / cam[3]
    return at[:, :1] * right + at[:, 1:] * down + d[:, None] * toward, toward


def lock(surface, path, width, height):
    """One wave along a path on the hair. Returns points (STEPS, WIDE, 3), normals, and where it runs on the hair's picture."""
    s, e = np.linspace(0, 1, STEPS), np.linspace(-1, 1, WIDE)
    fine = images.blur(np.repeat(path[:, None], 3, 1).astype(np.float32), 2.0)[:, 1]
    fine[[0, -1]] = path[[0, -1]]
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    path = np.stack([np.interp(s * arc[-1], arc, fine[:, k]) for k in range(3)], 1)
    path, n = surface.onto(path)
    way = np.gradient(path, axis=0)
    across = np.cross(n, way)
    across /= np.maximum(np.linalg.norm(across, axis=1, keepdims=True), 1e-9)
    half = width / 2 * (0.22 + 0.78 * smooth(0, 0.34, s)) * np.maximum(1 - smooth(0.45, 1.02, s) ** 1.3, 0.04)
    q, m = surface.onto(path[:, None] + across[:, None] * (e[None, :] * half[:, None])[..., None])
    m = images.blur(m.astype(np.float32), 1.0)
    m /= np.linalg.norm(m, axis=2, keepdims=True)
    tall = height * smooth(-0.04, 0.30, s) * (1 - 0.62 * smooth(0.55, 1.0, s))
    round_ = (1 - np.abs(e) ** 2.4) * (1 + 0.25 * e)          # a little steeper on its upper side
    v = q + m * (-0.0012 * (1 - smooth(0.7, 1.0, s))[:, None] + tall[:, None] * round_[None])[..., None]
    v[1:-1] = images.blur(v.astype(np.float32), 0.9)[1:-1]
    nor = np.cross(np.gradient(v, axis=0), np.gradient(v, axis=1))
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9)
    nor *= np.sign((nor * m).sum())
    nor = nor * 0.85 + m * 0.15
    return v, nor / np.linalg.norm(nor, axis=2, keepdims=True), m


def paths(cams, surface):
    """All waves as paths in space, with their widths and heights in metres and whether no drawing shows them."""
    s, chance = np.linspace(0, 1, 40), np.random.default_rng(5)
    for view, starts, (a, b), drift, width, height in UNSEEN:
        for start in starts:
            begin, bend, phase = chance.uniform(-0.32, 0.32) * (b - a), chance.uniform(1.5, 6.5), chance.uniform(-1.2, 0.9)
            aside, long = start + chance.uniform(-6, 6) + drift * chance.uniform(0.2, 1.6) * s, (b - a) * chance.uniform(0.8, 1.2)
            points = np.stack([aside + bend * np.sin(5.0 * s + phase), a + begin + long * s], 1)
            path = raised(EYES[view], points, surface.p, surface.n)[0]
            yield path, width / 1000 * chance.uniform(0.75, 1.3), height / 1000 * chance.uniform(0.7, 1.15), True
    for view, waves in WAVES.items():
        for width, height, points in waves:
            path = raised(cams[view], along(points, np.linspace(0, 1, 40)), surface.p, surface.n)[0]
            for side in (1, -1) if view in BOTH else (1,):
                yield path * [1, side, 1], width / cams[view][3], height / 1000, False


KINDS = 4                                                     # different strand pictures, one above the other


def strand_paint(height, width):
    """Pictures of KINDS locks seen from outside, from the root (left) to the tip: near-black, thin light strokes along the back,
    dark along both sides, so that neighbouring locks stay apart."""
    out = []
    for k in range(KINDS):
        e, s = np.meshgrid(np.linspace(-1, 1, height // KINDS), np.linspace(0, 1, width), indexing="ij")
        at = lambda a, b, seed: value_noise(np.stack([e * a, s * b, 0 * e + 7.0 * k], -1).reshape(-1, 3), 1.0, seed).reshape(e.shape)
        fine, thick = at(14, 5, 41), at(5, 3, 42)
        middle, reach = 0.12 + 0.16 * np.sin(2.1 * k + 4 * s), 0.46 + 0.10 * np.sin(1.7 * k)
        crest = np.exp(-((e - middle) / reach) ** 2) * smooth(0.10, 0.36, s + 0.10 * thick) * smooth(0.96, 0.60, s + 0.14 * fine)
        stroke = smooth(-0.25, 0.45, 0.7 * thick + 0.5 * fine)
        tone = 0.040 + 0.014 * fine + LIGHT[k] * crest * (0.25 + 0.75 * stroke) + 0.03 * smooth(0.2, 0.7, fine) * smooth(0.0, 0.3, s)
        out.append(tone * (1 - 0.70 * smooth(0.62, 0.98, np.abs(e))))
    return np.clip(np.concatenate(out), 0.012, 1)[..., None] * np.array([0.96, 1.0, 1.07])


LIGHT = 0.32, 0.26, 0.20, 0.09                                # brightness of the strokes in each of them


def on_strand(s, e, kind):
    """Place in the strand picture (0..1 both ways) of share s of the length and e (-1..1) across."""
    return np.stack([0.01 + 0.98 * s, (kind + 0.5 + 0.46 * e) / KINDS], -1)


def build(cams, surface):
    """The waves as (v, f, uv, n), with places in strand_paint()."""
    out, face = [], grid_faces(STEPS, WIDE)
    s, e = np.meshgrid(np.linspace(0, 1, STEPS), np.linspace(-1, 1, WIDE), indexing="ij")
    for i, (path, width, height, unseen) in enumerate(paths(cams, surface)):
        v, n, m = lock(surface, path, width, height)
        up = np.cross(v[8, 3] - v[7, 3], v[8, 4] - v[8, 3]) @ m[8, 3] > 0
        out.append((v.reshape(-1, 3), face if up else face[:, ::-1], on_strand(s, e, 2 + i % 2 if unseen else i % 3).reshape(-1, 2), n.reshape(-1, 3)))
    return out
