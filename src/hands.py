"""Hands: palm, thumb and four fingers as one soft shape, painted from two sides (back and palm)."""
import numpy as np

import images
import sdf
from body import simplify, vertex_normals
from parts import Part
from rig import unit
from sdf import blend, capsule, ellipsoid

# root across the palm, root along it, length, thickness at root and tip, curl per joint in degrees (index to little)
FINGERS = [(0.028, 0.090, 0.073, 0.0096, 0.0076, 9), (0.009, 0.094, 0.080, 0.0098, 0.0078, 11),
           (-0.010, 0.091, 0.074, 0.0094, 0.0074, 13), (-0.027, 0.083, 0.058, 0.0084, 0.0066, 15)]


class Hand:
    """Frame of the left hand: u along the fingers, x to the thumb, n out of the palm."""

    def __init__(self, rig, size=1.0):
        self.s = rig.scale * size
        self.o = rig.at("hand_l")
        self.u = unit(self.o - rig.at("fore_l"))
        self.x = unit(np.array([1.0, 0, 0]) - self.u * self.u[0])
        self.n = np.cross(self.u, self.x)

    def at(self, a, b, c=0.0):
        return self.o + (self.u * a + self.x * b + self.n * c) * self.s

    def shape(self, p):
        s = self.s
        q = np.stack([(p - self.o) @ k for k in (self.u, self.x, self.n)], 1)
        palm = sdf.box(q, np.array((0.050, 0.001, 0.0)) * s, np.array((0.044, 0.038, 0.0135)) * s, 0.0125 * s)
        heel = ellipsoid(q, np.array((0.035, 0.022, 0.007)) * s, np.array((0.036, 0.020, 0.015)) * s)
        edge = ellipsoid(q, np.array((0.040, -0.026, 0.005)) * s, np.array((0.040, 0.014, 0.014)) * s)
        wrist = capsule(q, np.array((-0.045, 0, 0)) * s, np.array((0.020, 0, 0)) * s, 0.0245 * s, 0.026 * s)
        d = blend(blend(blend(palm, heel, 0.012 * s), edge, 0.012 * s), wrist, 0.018 * s)
        for b, a, length, r0, r1, curl in FINGERS:
            at, angle, r = np.array((a - 0.012, b, 0.0)), 0.04, np.linspace(r0, r1, 4)
            finger = np.full(len(p), 9.0)
            for k, share in enumerate((0.16, 0.42, 0.26, 0.16 + 0.10)):
                to = at + length * share * np.array((np.cos(angle), 0, np.sin(angle)))
                finger = np.minimum(finger, capsule(q, at * s, to * s, r[k] * s, r[min(k + 1, 3)] * s))
                at, angle = to, angle + np.radians(curl)
            d = blend(d, finger, 0.007 * s)
        thumb = blend(capsule(q, np.array((0.018, 0.020, 0.008)) * s, np.array((0.062, 0.050, 0.014)) * s, 0.0145 * s,
                0.0108 * s),
                      capsule(q, np.array((0.062, 0.050, 0.014)) * s, np.array((0.094, 0.060, 0.017)) * s, 0.0106 * s,
                              0.0086 * s),
                      0.004 * s)
        return blend(d, thumb, 0.012 * s)

    def tile(self, side, skin, dark, size=(192, 128)):
        """Picture of the back (side -1) or the palm (side 1), looking straight at it."""
        h, w = size
        yy, xx = np.mgrid[0:h, 0:w]
        a, b = (yy + 0.5) / h * 0.24 - 0.05, 0.075 - (xx + 0.5) / w * 0.125
        s = self.s
        p = self.o + s * (a.reshape(-1, 1) * self.u + b.reshape(-1, 1) * self.x + side * 0.05 * self.n)
        for _ in range(24):
            p = p - side * self.n * np.clip(self.shape(p), 0, 0.02)[:, None]
        n = sdf.gradient(self.shape, p, 0.0006)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        air = sdf.occlusion(self.shape, p, n, 0.02).reshape(h, w, 1)
        facing = (n @ self.n * side).reshape(h, w, 1)
        hit = np.abs(self.shape(p)).reshape(h, w) < 0.001
        c = skin * (0.60 + 0.40 * air) * (0.80 + 0.20 * np.clip(facing, 0, 1))
        c = c * (1 + 0.05 * sdf.value_noise(p, 0.012, 3)).reshape(h, w, 1)
        for (fb, fa, length, *_r) in FINGERS:                 # knuckles, joints and nails
            for along, strength in ((fa, 0.5), (fa + length * 0.42, 0.9), (fa + length * 0.72, 0.8)):
                k = np.exp(-(((a - along) / 0.0045) ** 2 + ((b - fb) / 0.0075) ** 2)) * strength
                c = c * (1 - 0.16 * k[..., None]) + np.array((0.05, 0.0, 0.0)) * k[..., None]
            if side < 0:
                nail = (((a - fa - length * 0.92) / 0.0062) ** 2 + ((b - fb) / 0.0052) ** 2) < 1
                c = np.where(nail[..., None], skin * 1.10 + (0.03, 0.01, 0.02), c)
        lines = np.exp(-((a - 0.062 - 0.25 * np.abs(b)) / 0.0012) ** 2) if side > 0 else 0 * a
        c = c * (1 - 0.18 * lines[..., None])
        return images.fill(np.clip(c * (1 - dark) + dark * c.mean(), 0, 1).astype(np.float32), hit)

    def uv(self, p):
        q = (p - self.o) / self.s
        return np.stack([(0.075 - q @ self.x) / 0.125, (q @ self.u + 0.05) / 0.24], 1)


def build(rig, skin, size=1.0, target=900, dark=0.0):
    """Left and right hand, each split into back and palm."""
    h = Hand(rig, size)
    c = h.at(0.07, 0.01)
    r = 0.125 * h.s
    v, f = simplify(*sdf.mesh(h.shape, c - r, c + r, 0.0026 * h.s), target)
    n = vertex_normals(v, f)
    parts = []
    middle = v[f].mean(1)
    flat = (n[f].mean(1) @ h.n) > 0
    for side, mine in ((-1, f[~flat]), (1, f[flat])):
        ids, back = np.unique(mine, return_inverse=True)
        back = back.reshape(-1, 3)
        tex = h.tile(side, np.asarray(skin, float), dark)
        for tag, m in (("l", 1), ("r", -1)):
            flip = np.array([1, m, 1.0])
            p = Part(f"hand_{tag}", v[ids] * flip, back if m == 1 else back[:, ::-1], h.uv(v[ids]), tex)
            p.n = n[ids] * flip
            p.weights = weights(h, v[ids], tag)
            parts.append(p)
    return parts


def weights(h, v, tag):
    """Palm to the hand bone; fingers to their two joints; thumb to its two."""
    q = np.stack([(v - h.o) @ k for k in (h.u, h.x, h.n)], 1) / h.s
    ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    a, b = q[:, 0], q[:, 1]
    along = (q - (0.028, 0.024, 0.008)) @ unit((0.034, 0.026, 0.006))
    thumb = ramp(b - (0.026 + 0.30 * (a - 0.02)), 0.0, 0.012) * ramp(a, 0.010, 0.040) * ramp(0.108 - a, 0.0, 0.006)
    thumb = np.where((a > 0.080) & (b < 0.044), 0, thumb)
    tip = ramp(along, 0.034, 0.052)
    root = ramp(a, 0.080, 0.104) * (1 - thumb)
    bent = ramp(a, 0.126, 0.148)
    first = ramp(b, 0.0165, 0.0205)
    fore = ramp(-0.004 - a, 0.0, 0.030)
    out = {"thumb1_": thumb * (1 - tip), "thumb2_": thumb * tip, "index1_": root * first * (1 - bent),
           "index2_": root * first * bent, "fingers1_": root * (1 - first) * (1 - bent),
           "fingers2_": root * (1 - first) * bent, "fore_": fore * (1 - thumb) * (1 - root)}
    out["hand_"] = 1 - sum(out.values())
    return {k + tag: w for k, w in out.items()}
