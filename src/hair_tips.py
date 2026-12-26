"""Jhon's loose tips: the curls that stand off the outline of his hair in the three drawings, traced there from root to tip."""
import numpy as np

import hair_waves
import images
from contours import along
from parts import grid_faces

TIPS = {  # pixels, from the root to the tip, and the width at the root
    "front": [
        (11, [(462, 166), (488, 152), (505, 141), (514, 131)]),
        (11, [(568, 158), (595, 164), (612, 162), (625, 157)]), (10, [(612, 168), (636, 180), (647, 191), (652, 202)]),
        (9, [(648, 203), (662, 216), (676, 225)]), (9, [(674, 243), (687, 268), (693, 290)]),
        (9, [(328, 238), (320, 217), (331, 196), (351, 182)]), (9, [(326, 268), (308, 262), (300, 248), (302, 232)]),
        (9, [(322, 284), (306, 282), (297, 272), (295, 258)]), (8, [(312, 288), (300, 292), (292, 304), (289, 318)])],
    "three_quarter": [(11, [(536, 158), (562, 157), (576, 151), (585, 145)])],
    "side": [
        (12, [(332, 170), (346, 153), (360, 141), (379, 132)]),
        (8, [(676, 200), (700, 211), (715, 221), (729, 236)]), (9, [(722, 232), (738, 250), (744, 268), (740, 288)]),
        (9, [(735, 288), (750, 312), (762, 340)])],
}


FRINGE = [  # in the front drawing: the V over the forehead, short tips beside it and the lock that hangs over his left temple
    (13, [(452, 222), (459, 250), (471, 281)]), (12, [(492, 222), (484, 250), (474, 276)]), (7, [(520, 226), (504, 246), (484, 267)]),
    (9, [(446, 226), (440, 250), (422, 275)]), (10, [(404, 226), (398, 252), (374, 280)]), (9, [(376, 232), (366, 258), (342, 292)]),
    (7, [(470, 226), (468, 248), (476, 266)]),
    (10, [(540, 226), (572, 242), (596, 262), (618, 284), (650, 293)]), (9, [(566, 226), (600, 248), (626, 272), (658, 284)])]


def ribbon(path, toward, width, steps=9, bulge=0.0009):
    """A thin lock along a path, broad at the root and pointed at the tip, that faces `toward`. Returns (v, f, uv, n)."""
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    s = np.linspace(0, 1, steps)
    fine = np.linspace(0, arc[-1], 41)
    soft = np.stack([np.interp(fine, arc, path[:, k]) for k in range(3)], 1)
    ends = soft[[0, -1]].copy()
    soft = images.blur(np.repeat(soft[:, None], 3, 1).astype(np.float32), 4.0)[:, 1]
    soft[[0, -1]] = ends
    p = np.stack([np.interp(s * arc[-1], fine, soft[:, k]) for k in range(3)], 1)
    along = np.gradient(p, axis=0)
    across = np.cross(np.broadcast_to(toward, p.shape), along)
    across /= np.maximum(np.linalg.norm(across, axis=1, keepdims=True), 1e-9)
    half = (width / 2 * np.minimum(1, 0.6 + 1.5 * s) * np.maximum(1 - s ** 2.0, 0.02))[:, None, None]
    e = np.linspace(-1, 1, 3)
    v = p[:, None] + across[:, None] * half * e[None, :, None] + toward * (bulge * (1 - e ** 2) * (1 - s[:, None]))[..., None]
    n = toward + across[:, None] * 0.5 * e[None, :, None]
    n = np.broadcast_to(n / np.linalg.norm(n, axis=2, keepdims=True), v.shape)
    f = grid_faces(steps, 3)
    if np.cross(v[1, 1] - v[0, 1], v[1, 2] - v[1, 1]) @ toward < 0:
        f = f[:, ::-1]
    return v, f, s, e, n


HIGH = 0.0060                                                 # metres by which a tip may stand off the hair


def lying(path, surface):
    """The path laid on to the hair: the root in it, the tip a little above it, so that no lock floats when seen from elsewhere."""
    i = surface.nearest(path, inner=True)
    n = surface.n[i]
    h = ((path - surface.p[i]) * n).sum(1)
    s = np.linspace(0, 1, len(path))
    keep = np.clip(h, -0.0012 + 0.0026 * s ** 2, -0.0008 + (HIGH + 0.0008) * s ** 1.6)
    return path + n * (keep - h)[:, None], n.mean(0) / np.linalg.norm(n.mean(0))


def fringe(cam, points, surface, skin):
    """Path of a tip that starts in the hair and comes to lie on the forehead."""
    s = np.linspace(0, 1, 9)[:, None]
    points = along(points, s[:, 0])
    hair, toward = hair_waves.raised(cam, points, surface.p, surface.n)
    face = hair_waves.raised(cam, points, *skin)[0]
    low = np.minimum(((hair - face) @ toward)[:, None], 0.006)      # no further off the skin than the edge of the hair
    return face + toward * (low * (1 - 0.85 * s ** 1.5) + 0.0016), toward


def build(cams, surface, skin):
    """All traced tips, as (v, f, uv, n) like the waves of hair_waves.py. skin: points and normals of the head."""
    out = []
    for width, points in FRINGE:
        path, toward = fringe(cams["front"], points, surface, skin)
        v, f, s, e, n = ribbon(path, toward, 1.5 * width / cams["front"][3])
        a, b = np.meshgrid(s, e, indexing="ij")
        out.append((v.reshape(-1, 3), f, hair_waves.on_strand(0.10 * a, b, len(out) % hair_waves.KINDS).reshape(-1, 2), n.reshape(-1, 3)))
    for view, width, points in [(view, w, p) for view, tips in TIPS.items() for w, p in tips]:
        path, toward = hair_waves.raised(cams[view], along(points, np.linspace(0, 1, 9)), surface.p, surface.n)
        path, up = lying(path, surface)
        toward = 0.5 * toward + up                            # it lies flat on the hair
        v, f, s, e, n = ribbon(path, toward / np.linalg.norm(toward), 1.8 * width / cams[view][3])
        under = surface.nearest(v, inner=True)                # it takes most of its light from the hair that it grows from
        a, b = np.meshgrid(s, e, indexing="ij")
        out.append((v.reshape(-1, 3), f, hair_waves.on_strand(a, b, len(out) % hair_waves.KINDS).reshape(-1, 2),
                    0.4 * n.reshape(-1, 3) + 0.6 * surface.n[under]))
    return out
