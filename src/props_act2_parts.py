"""Small pieces that the rooms of part two share. Local frame as in props_parts.py: front +y, up z, +x to the viewer's left."""
from math import cos, pi, sin

import numpy as np

from meshlib import fbm


def flat_card(k, mat, x, y, z, w, d, yaw=0.0, u=(0, 1)):
    """A picture lying flat, upright for whoever stands in front. u: the part of its width that is shown."""
    with k.at(x, y, z, yaw):
        k.add(mat, [(w / 2, d / 2, 0), (w / 2, -d / 2, 0), (-w / 2, -d / 2, 0), (-w / 2, d / 2, 0)], [np.array([[0, 3, 2, 1]])],
              np.array([[(u[0], 0, 0), (u[0], 1, 0), (u[1], 1, 0), (u[1], 0, 0)]], float))


def upright_card(k, mat, x0, z0, x1, z1, y, u=(0, 1)):
    """Like Kit.card, with only a part of the picture's width. x0 > x1."""
    k.add(mat, [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], [np.array([[0, 3, 2, 1]])],
          np.array([[(u[0], 0, 0), (u[0], 1, 0), (u[1], 1, 0), (u[1], 0, 0)]], float))


def goblet(k, x, y, z, h=0.17, r=0.036, fill=None):
    k.lathe("glass", [(r * 0.9, 0), (0.005, 0.006), (0.005, h * 0.45), (r * 0.75, h * 0.58), (r, h * 0.78), (r * 0.85, h)], x, y, z, 14)
    if fill:
        k.lathe(fill, [(0.004, h * 0.47), (r * 0.70, h * 0.585), (r * 0.9, h * 0.70), (0, h * 0.70)], x, y, z, 12)


def cup(k, x, y, z, mat="china", handle=0.0, fill=None, level=0.8, r=0.042, h=0.062):
    """On its saucer; `handle` is the way the ear points."""
    k.lathe(mat, [(0, 0.003), (0.04, 0.003), (0.074, 0.013), (0.077, 0.016), (0.04, 0.007), (0, 0.007)], x, y, z, 26)
    k.lathe(mat, [(0, 0.008), (r * 0.6, 0.008), (r * 0.9, h * 0.45), (r, h), (r - 0.003, h), (r * 0.84, h * 0.45), (r * 0.5, 0.013),
                  (0, 0.013)], x, y, z, 24)
    c, s = cos(handle), sin(handle)
    k.tube(mat, [(x + c * r * 0.9, y + s * r * 0.9, z + h * 0.85), (x + c * (r + 0.026), y + s * (r + 0.026), z + h * 0.75),
                 (x + c * (r + 0.02), y + s * (r + 0.02), z + h * 0.4), (x + c * r * 0.82, y + s * r * 0.82, z + h * 0.32)], 0.0042, 8, 5)
    if fill:
        q = h * level
        k.lathe(fill, [(0, q - 0.001), (r * (0.84 + 0.14 * level), q - 0.001), (0, q)], x, y, z, 20)


def folded(k, mat, x, y, z, w, d, count, thick=0.035, yaw=0.0):
    """Pile of folded linen. Returns the height of its top."""
    for i in range(count):
        with k.at(x + k.rng.uniform(-0.006, 0.006), y, z + i * thick, yaw + k.rng.uniform(-0.02, 0.02)):
            k.cushion(mat, (-w / 2, -d / 2, 0), (w / 2, d / 2, thick * 1.04), 9, n=8)
    return z + count * thick


def draped(k, mat, x0, y0, x1, y1, z, drop, wave=0.012, step=0.03, freq=20.0):
    """Cloth over a rectangle that hangs down on all four sides, or by (left, right, back, front) lengths."""
    left, right, back, front = drop if np.ndim(drop) else (drop,) * 4
    us, vs = np.arange(x0 - left, x1 + right + step / 2, step), np.arange(y0 - back, y1 + front + step / 2, step)
    u, v = np.meshgrid(us, vs, indexing="ij")
    ox, oy = np.maximum(np.maximum(x0 - u, u - x1), 0), np.maximum(np.maximum(y0 - v, v - y1), 0)
    down = np.maximum(ox, oy)
    fold = np.minimum(down * 6, 1) * (wave * np.sin((u + v) * freq) + 0.6 * wave * np.sin((u - v) * freq * 2.1 + 1))
    x = np.clip(u, x0, x1) + np.sign(u - (x0 + x1) / 2) * (ox > 0) * (0.004 + np.abs(fold) + 0.06 * ox * (oy > 0))
    y = np.clip(v, y0, y1) + np.sign(v - (y0 + y1) / 2) * (oy > 0) * (0.004 + np.abs(fold) + 0.06 * oy * (ox > 0))
    k.sheet(mat, np.stack([x, y, z - down + 0.0012 * np.sin(u * 23) * np.sin(v * 19)], -1))


def ribbon(k, mat, points, wide=0.05, twist=4.0, phase=0.0):
    """Paper streamer along a line of points; it turns about itself `twist` times."""
    q = np.asarray(points, float)
    along = np.gradient(q, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True) + 1e-9
    side = np.cross(along, (0.0, 0.0, 1.0))
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    a = np.linspace(phase, phase + twist * 2 * pi, len(q))[:, None]
    across = np.cos(a) * side + np.sin(a) * np.cross(side, along)
    k.sheet(mat, np.stack([q - across * wide / 2, q + across * wide / 2], 1))


def sag(a, b, drop, n=40):
    """Points of a line that hangs between two points."""
    t = np.linspace(0, 1, n)[:, None]
    return np.array(a) * (1 - t) + np.array(b) * t - np.array((0, 0, 4 * drop)) * t * (1 - t)


def paper_hat(k, x, y, z, mat, h=0.19, lean=0.0, yaw=0.0):
    with k.at(x, y, z, yaw, lean):
        k.lathe(mat, [(0.062, 0), (0.0, h)], n=20)
        k.lathe("gilt", [(0.064, 0), (0.060, 0.014)], n=20)
        k.ball("white_letter", (0, 0, h), 0.014, 0.5, 6, 6)


def shoe(k, mat, x, y, z, yaw=0.0, kind="oxford", size=1.0):
    """One shoe, its toe towards +y of its own frame. kind: oxford, pump or boot."""
    with k.at(x, y, z, yaw, scale=size):
        heel = 0.05 if kind == "pump" else 0.022
        def ring(t):
            w = np.interp(t, (0, 0.2, 0.45, 0.75, 1), (0.026, 0.031, 0.026, 0.041, 0.010))
            low = np.interp(t, (0, 0.35, 0.65, 1), (heel, heel * 0.8, 0.008, 0.010))
            top = np.interp(t, (0, 0.2, 0.45, 0.75, 1), {"boot": (0.17, 0.175, 0.13, 0.062, 0.03), "pump": (0.095, 0.075, 0.05,
                            0.045, 0.024)}.get(kind, (0.085, 0.085, 0.078, 0.055, 0.028)))
            a = np.linspace(0, 2 * pi, 15)
            return np.stack([w * np.cos(a) * np.where(np.sin(a) > 0, 0.88, 1), 0 * a - 0.13 + 0.265 * t,
                             (low + top) / 2 + (top - low) / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.7], 1)
        k.sheet(mat, np.array([ring(t) for t in np.linspace(0, 1, 13)]))
        k.box("leather_black", (-0.022, -0.128, 0), (0.022, -0.128 + (0.02 if kind == "pump" else 0.06), heel), 0.003)
        if kind != "pump":
            k.box("leather_black", (-0.034, -0.02, 0), (0.034, 0.115, 0.010), 0.006)
        k.lathe("ink", [(0.0, 0.0), (0.019, 0.0)], 0, -0.095, {"boot": 0.176, "pump": 0.084}.get(kind, 0.0865), 12)


# --------------------------------------------------------------------------------------------------------- masks

# Animals of the valley: base colour, then ears, horns and beaks as (material, points, radii); mirrored where marked
MASKS = {
    "heron": ("mask_grey", [("case_mustard", ((0, 0.07, -0.02), (0, 0.20, -0.05), (0, 0.33, -0.09)), (0.020, 0.012, 0.003), False),
                            ("ink", ((0.02, 0.02, 0.10), (0.06, -0.01, 0.17), (0.12, -0.02, 0.19)), (0.012, 0.008, 0.002), False)]),
    "badger": ("mask_white", [("ink", ((0.045, 0.050, 0.10), (0.050, 0.075, 0.02), (0.035, 0.085, -0.05)), (0.020, 0.020, 0.010), True),
                              ("ink", ((0.075, 0.01, 0.10), (0.082, 0.01, 0.13)), (0.022, 0.012), True),
                              ("ink", ((0, 0.10, -0.045), (0, 0.13, -0.05)), (0.022, 0.014), False)]),
    "trout": ("mask_green", [("enamel_red", ((0.07, 0.03, 0.04), (0.14, 0.0, 0.10), (0.16, -0.02, 0.05)), (0.022, 0.014, 0.004), True),
                             ("mask_green", ((0, 0.05, 0.09), (0, 0.02, 0.17), (0, -0.02, 0.19)), (0.012, 0.02, 0.004), False),
                             ("enamel_red", ((-0.03, 0.095, -0.055), (0, 0.105, -0.05), (0.03, 0.095, -0.055)), 0.009, False)]),
    "moth": ("mask_brown", [("ivory", ((0.05, 0.03, 0.03), (0.13, 0.0, 0.10), (0.19, -0.02, 0.06)), (0.03, 0.045, 0.01), True),
                            ("mask_brown", ((0.05, 0.03, -0.03), (0.11, 0.0, -0.07), (0.14, -0.02, -0.11)), (0.02, 0.03, 0.006), True),
                            ("ink", ((0.02, 0.05, 0.10), (0.05, 0.06, 0.17), (0.10, 0.05, 0.20)), (0.005, 0.004, 0.006), True)]),
    "stag": ("mask_brown", [("ivory", ((0.04, 0.02, 0.11), (0.10, 0.0, 0.20), (0.09, 0.0, 0.31)), (0.012, 0.010, 0.003), True),
                            ("ivory", ((0.09, 0.0, 0.18), (0.16, 0.01, 0.23)), (0.009, 0.002), True),
                            ("mask_brown", ((0.07, 0.01, 0.08), (0.13, 0.0, 0.10)), (0.022, 0.006), True),
                            ("ink", ((0, 0.10, -0.06), (0, 0.12, -0.065)), (0.022, 0.012), False)]),
    "ibex": ("mask_grey", [("mask_brown", ((0.03, 0.03, 0.11), (0.06, -0.01, 0.23), (0.10, -0.08, 0.30), (0.12, -0.14, 0.27)),
                            (0.020, 0.016, 0.010, 0.003), True),
                           ("ivory", ((0, 0.08, -0.10), (0, 0.07, -0.17)), (0.018, 0.004), False)]),
    "marmot": ("mask_brown", [("ivory", ((-0.012, 0.10, -0.065), (-0.012, 0.10, -0.095)), 0.009, False),
                              ("ivory", ((0.012, 0.10, -0.065), (0.012, 0.10, -0.095)), 0.009, False),
                              ("mask_brown", ((0.065, 0.01, 0.09), (0.075, 0.0, 0.12)), (0.022, 0.014), True),
                              ("ink", ((0, 0.10, -0.03), (0, 0.12, -0.03)), (0.016, 0.010), False)]),
    "frog": ("mask_green", [("mask_green", ((0.05, 0.03, 0.09), (0.055, 0.045, 0.12)), (0.036, 0.024), True),
                            ("ink", ((0.056, 0.055, 0.125), (0.057, 0.068, 0.127)), (0.014, 0.010), True),
                            ("ivory", ((-0.08, 0.055, -0.04), (0, 0.10, -0.07), (0.08, 0.055, -0.04)), 0.007, False)]),
    "beetle": ("piano", [("piano", ((0.04, 0.05, 0.10), (0.09, 0.07, 0.17), (0.05, 0.08, 0.23)), (0.014, 0.010, 0.003), True),
                         ("gilt", ((0, 0.085, -0.10), (0, 0.105, 0.0), (0, 0.06, 0.10)), 0.004, False)]),
    "boar": ("mask_grey", [("mask_brown", ((0, 0.07, -0.04), (0, 0.17, -0.05)), (0.045, 0.036), False),
                           ("ivory", ((0.035, 0.12, -0.07), (0.055, 0.15, -0.03)), (0.009, 0.002), True),
                           ("mask_grey", ((0.065, 0.01, 0.09), (0.09, 0.0, 0.16)), (0.026, 0.004), True)]),
    "hedgehog": ("mask_brown", [("ink", ((0, 0.16, -0.035), (0, 0.175, -0.035)), 0.013, False),
                                ("mask_brown", ((0, 0.07, -0.03), (0, 0.16, -0.035)), (0.036, 0.012), False)]
                 + [("ivory", ((x, 0.02, 0.085), (x * 1.5, -0.03, 0.17 - abs(x))), (0.009, 0.002), False)
                    for x in np.linspace(-0.08, 0.08, 9)]),
}


def mask(k, kind, x, y, z, yaw=0.0, lean=0.0, roll=0.0, size=1.0):
    """Papier-mâché mask, about 20 cm wide, its face towards +y, the origin behind the bridge of the nose."""
    base, features = MASKS[kind]
    with k.at(x, y, z, yaw, lean, roll, size):
        a, b = np.meshgrid(np.linspace(-1.35, 1.35, 21), np.linspace(-1.25, 1.2, 17), indexing="ij")
        k.sheet(base, np.stack([0.098 * np.sin(a) * np.cos(b) ** 0.6, 0.092 * np.cos(a) * np.cos(b) ** 0.8,
                                0.118 * np.sin(b) - 0.012 * np.cos(a) * (b < 0)], -1)[::-1])
        k.ball(base, (0, 0.088, -0.028), (0.017, 0.022, 0.036), n=9)
        for s in (-1, 1):
            k.ball("ink", (s * 0.041, 0.074, 0.016), (0.021, 0.014, 0.0125), n=9)
            k.tube("gilt", [(s * 0.041 + 0.026 * cos(t), 0.080 - 0.25 * (0.026 * cos(t)) * s, 0.016 + 0.017 * sin(t))
                            for t in np.linspace(0, 2 * pi, 17)], 0.0028, 5)
        for mat, points, radii, both in features:
            for s in (1, -1) if both else (1,):
                k.tube(mat, [(s * px, py, pz) for px, py, pz in points], radii, 10, 5 if len(points) > 2 else 0)


def rime(k, x0, y0, x1, y1, thick=0.012, seed=1, z=0.0):
    """Frost and first white crust on a floor or a table: flakes that gather into patches."""
    count = int(620 * (x1 - x0) * (y1 - y0) + 60)
    at = np.stack([k.rng.uniform(x0, x1, count), k.rng.uniform(y0, y1, count), 0 * np.arange(count)], 1)
    inside = 1 - np.maximum(np.abs(at[:, 0] - (x0 + x1) / 2) * 2 / (x1 - x0), np.abs(at[:, 1] - (y0 + y1) / 2) * 2 / (y1 - y0))
    for (x, y, _), n in zip(at, fbm(at * 2.4, 4, seed) + 0.25 * np.clip(inside, 0, 0.5)):
        if n > 0.52:
            r = 0.004 + 0.075 * (n - 0.52) * k.rng.uniform(0.2, 1.2)
            k.ball("snow", (x, y, z), (r, r * k.rng.uniform(0.6, 1), min(thick, r * 0.35)), 0.7, 3.5, 5)
