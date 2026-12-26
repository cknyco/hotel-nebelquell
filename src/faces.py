"""Landmarks measured on the anchor pictures, and the cameras and 3D landmarks solved from them.

Head space: metres, x forward, y to his left, z up. Pixels: x right, y down in the 1024 x 1024 anchors.
Names ending in _l and _r are mirror images of each other; the others lie on the midline (y = 0).
"""
import numpy as np

VIEWS = ("front", "three_quarter", "side")

MARKS = {
    "christoph": {
        "front": {
            "eye_out_r": (405, 439), "eye_in_r": (476, 446), "eye_in_l": (555, 446), "eye_out_l": (619, 446),
            "brow_in_r": (491, 405), "brow_top_r": (440, 390), "brow_out_r": (382, 411),
            "brow_in_l": (549, 407), "brow_top_l": (582, 396), "brow_out_l": (640, 420),
            "ala_r": (469, 532), "ala_l": (560, 530), "tip": (530, 521), "subnasal": (520, 555),
            "mouth_r": (436, 606), "mouth_l": (584, 609), "lip_top": (519, 596), "lip_mid": (519, 612),
            "lip_low": (517, 635), "chin": (510, 750),
            "crown": (505, 167), "ear_top_r": (305, 404), "ear_low_r": (334, 547), "ear_top_l": (675, 424), "ear_low_l": (650, 556),
        },
        "three_quarter": {
            "eye_in_l": (447, 448), "eye_out_l": (515, 445), "eye_in_r": (368, 448), "eye_out_r": (325, 443),
            "brow_in_l": (418, 407), "brow_top_l": (490, 392), "brow_out_l": (540, 415), "brow_in_r": (368, 413),
            "ala_l": (434, 537), "tip": (355, 523), "subnasal": (383, 558),
            "mouth_l": (473, 617), "mouth_r": (354, 615), "lip_top": (384, 600), "lip_mid": (387, 616),
            "lip_low": (395, 638), "chin": (430, 750),
            "crown": (548, 166), "ear_top_l": (708, 415), "ear_low_l": (665, 564), "ear_back_l": (737, 460),
        },
        "side": {
            "eye_out_l": (360, 424), "brow_top_l": (330, 367), "brow_out_l": (375, 387),
            "ala_l": (288, 523), "tip": (203, 507), "subnasal": (245, 542),
            "mouth_l": (307, 604), "lip_top": (243, 577), "lip_mid": (255, 597), "lip_low": (253, 627),
            "chin": (303, 732), "crown": (537, 135), "ear_top_l": (610, 401), "ear_low_l": (555, 567), "ear_back_l": (648, 443),
        },
    },
    "jhon": {
        "front": {
            "eye_out_r": (345, 478), "eye_in_r": (447, 477), "eye_in_l": (542, 471), "eye_out_l": (638, 458),
            "brow_in_r": (447, 417), "brow_top_r": (405, 403), "brow_out_r": (326, 443),
            "brow_in_l": (532, 412), "brow_top_l": (605, 393), "brow_out_l": (660, 423),
            "ala_r": (444, 577), "ala_l": (558, 567), "tip": (506, 555), "subnasal": (503, 598),
            "mouth_r": (418, 659), "mouth_l": (608, 631), "lip_top": (510, 643), "lip_mid": (503, 657),
            "lip_open": (503, 678), "lip_low": (512, 706), "chin": (513, 808),
            "crown": (498, 138), "ear_top_r": (288, 460), "ear_low_r": (320, 622), "ear_top_l": (712, 430), "ear_low_l": (697, 596),
        },
        "three_quarter": {
            "eye_in_l": (420, 470), "eye_out_l": (508, 460), "eye_in_r": (340, 468), "eye_out_r": (281, 467),
            "brow_in_l": (390, 412), "brow_top_l": (480, 397), "brow_out_l": (543, 428), "brow_in_r": (327, 422),
            "ala_l": (412, 567), "tip": (322, 555), "subnasal": (347, 593),
            "mouth_l": (480, 635), "mouth_r": (313, 638), "lip_top": (358, 635), "lip_mid": (360, 648),
            "lip_open": (367, 671), "lip_low": (370, 698), "chin": (400, 795),
            "crown": (490, 138), "ear_top_l": (713, 430), "ear_low_l": (665, 603), "ear_back_l": (746, 483),
        },
        "side": {
            "eye_in_l": (333, 473), "eye_out_l": (403, 463), "brow_in_l": (297, 420), "brow_top_l": (380, 398),
            "brow_out_l": (433, 432), "ala_l": (316, 563), "tip": (218, 557), "subnasal": (255, 588),
            "mouth_l": (372, 628), "lip_top": (256, 620), "lip_mid": (275, 642), "lip_open": (277, 657),
            "lip_low": (280, 685), "chin": (333, 784),
            "crown": (465, 139), "ear_top_l": (638, 434), "ear_low_l": (597, 600), "ear_back_l": (677, 483),
        },
    },
}

SCALE = {"christoph": 2450.0, "jhon": 2700.0}   # pixels per metre of the front view: sets the real head size
GUESS = {"front": 0.0, "three_quarter": 0.75, "side": 1.4}
# Turn of the side anchors, held. Neither is a pure profile: Jhon's far brow and lashes and Christoph's far lens show. The
# distance between Jhon's brows shrinks to a third of its width (69 degrees); the marks of all views fit best at 60 to 76.
SIDE_YAW = {"christoph": np.radians(75), "jhon": np.radians(70)}
SOFT = {"chin": 0.4, "tip": 0.6, "crown": 0.3}                # these sit on outlines, which move with the view


def smooth(edge0, edge1, x):
    t = np.clip((np.asarray(x, float) - edge0) / (edge1 - edge0), 0, 1)
    return t * t * (3 - 2 * t)


def bump(d):
    """Round hill: 1 at 0, 0 from 1 on, smooth at both ends."""
    return np.where(np.abs(d) < 1, (1 - np.clip(d * d, 0, 1)) ** 2, 0)


def project(cam, points):
    """Weak perspective. cam = yaw, pitch, roll, scale, u0, v0. Returns pixels and depth towards the viewer."""
    yaw, pitch, roll, scale, u0, v0 = cam
    p = np.asarray(points, float)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    u, d = y * np.cos(yaw) - x * np.sin(yaw), x * np.cos(yaw) + y * np.sin(yaw)
    v, d = -(z * np.cos(pitch) - d * np.sin(pitch)), d * np.cos(pitch) + z * np.sin(pitch)
    uv = np.stack([u * np.cos(roll) - v * np.sin(roll), u * np.sin(roll) + v * np.cos(roll)], -1)
    return uv * scale + np.array([u0, v0]), d


def midline(cam, uv):
    """Points of the plane y = 0 that project onto the given pixels."""
    origin, _ = project(cam, np.zeros(3))
    ex, ez = (project(cam, e)[0] - origin for e in (np.array([1.0, 0, 0]), np.array([0, 0, 1.0])))
    xz = np.linalg.solve(np.stack([ex, ez], 1), (np.asarray(uv, float) - origin).T).T
    return np.stack([xz[:, 0], 0 * xz[:, 0], xz[:, 1]], 1)


def _names(marks):
    keys = {k[:-2] if k[-2:] in ("_l", "_r") else k: k[-2:] in ("_l", "_r") for v in marks.values() for k in v}
    return sorted(keys), keys


def solve(person):
    """Bundle adjustment. Returns ({view: cam}, {landmark: xyz}) with x of the eyes' outer corners at 0."""
    marks, scale = MARKS[person], SCALE[person]
    names, paired = _names(marks)
    cams = np.array([[GUESS[v], 0, 0, scale, 500, 450] for v in VIEWS], float)
    pts = np.zeros((len(names), 3))
    for i, n in enumerate(names):
        for view, get in (("front", lambda p, q: (q, None)), ("side", lambda p, q: (None, q))):
            key = n + "_l" if paired[n] else n
            if key in marks[view]:
                u, v = marks[view][key]
                if view == "front":
                    pts[i, 1:] = ((u - 500) / scale if paired[n] else 0, (450 - v) / scale)
                else:
                    pts[i, 0] = (400 - u) / scale
    rows = [(vi, names.index(k[:-2] if k[-2:] in ("_l", "_r") else k), -1 if k[-2:] == "_r" else 1, uv,
             SOFT.get(k, 1.0)) for vi, v in enumerate(VIEWS) for k, uv in marks[v].items()]
    vi, pi, side, uv, w = (np.array(c, float) for c in zip(*rows))
    vi, pi = vi.astype(int), pi.astype(int)
    w[vi == 0] *= 1.6                                         # the front view is how people know them
    mid = np.array([not paired[n] for n in names])
    ref = names.index("eye_out")

    def unpack(q):
        c = q[:18].reshape(3, 6) * [1, 1, 1, 1000, 100, 100]
        return c, q[18:].reshape(-1, 3) / 10

    def residual(q):
        c, p = unpack(q)
        r = []
        for k in range(3):
            sel = vi == k
            pp = p[pi[sel]] * np.stack([np.ones(sel.sum()), side[sel], np.ones(sel.sum())], 1)
            r.append(((project(c[k], pp)[0] - uv[sel]) * w[sel, None]).ravel())
        gauge = [(c[2, 0] - SIDE_YAW[person]) * 1e4, c[2, 2] * 1e4, (c[0, 3] - scale) * 10, p[ref, 0] * 1e5, p[ref, 2] * 1e5]
        prior = np.concatenate([c[:, 1] * 30, (c[:, 3] - scale) * 0.03])
        return np.concatenate(r + [gauge, p[mid, 1] * 1e5, prior])

    q = np.concatenate([(cams / [1, 1, 1, 1000, 100, 100]).ravel(), (pts * 10).ravel()])
    lam = 1e-2
    r = residual(q)
    for _ in range(80):
        jac = np.stack([(residual(q + e) - r) / 1e-5 for e in np.eye(len(q)) * 1e-5], 1)
        step = np.linalg.solve(jac.T @ jac + lam * np.eye(len(q)), -jac.T @ r)
        new = residual(q + step)
        if new @ new < r @ r:
            q, r, lam = q + step, new, lam * 0.4
        else:
            lam *= 5
    c, p = unpack(q)
    return dict(zip(VIEWS, c)), {n: p[i] for i, n in enumerate(names)}


def mark_points(landmarks, keys):
    """3D position of each marked name, mirrored for _r."""
    return np.array([landmarks[k[:-2]] * [1, -1 if k[-2:] == "_r" else 1, 1] if k[-2:] in ("_l", "_r")
                     else landmarks[k] for k in keys])
