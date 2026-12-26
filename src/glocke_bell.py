"""Herr Glocke's head: a cracked church bell of worn bronze, lit from within by the spring.

Heights are metres above the rim, z up; the crack faces +x. The bell hangs almost plumb while he stoops: it is turned back
against the head bone by TILT. Everything hangs from the head bone, except the clapper and the drops behind the crack, which
have bones of their own. What glows by itself has normals longer than 1: the game's shader reads the excess as its strength.
"""
import numpy as np

import images
from charfile import smooth_normals
from heads import pchip, smooth
from parts import Part, grid_faces, merge, tube
from sdf import value_noise

BRONZE, WORN = np.array((0.510, 0.375, 0.215)), np.array((0.830, 0.665, 0.390))
RECESS, VERDIGRIS = np.array((0.215, 0.150, 0.085)), np.array((0.300, 0.500, 0.410))
IRON = np.array((0.195, 0.145, 0.095))                        # his chain
SPRING, DEEP = np.array((0.66, 0.94, 0.74)), np.array((0.10, 0.26, 0.19))       # water in its own light, and its depth
WALL, TALL = 0.022, 0.545
# height and radius of the outside: a thick lip that flares out, a slender waist, a rounded shoulder, a dome
OUTLINE = np.array([(0.000, 0.346), (0.005, 0.360), (0.018, 0.372), (0.038, 0.371), (0.054, 0.356), (0.080, 0.317), (0.115, 0.275),
                    (0.160, 0.238), (0.215, 0.208), (0.275, 0.190), (0.330, 0.183), (0.380, 0.186), (0.420, 0.192), (0.448, 0.189),
                    (0.474, 0.175), (0.498, 0.149), (0.518, 0.113), (0.533, 0.070), (0.541, 0.034), (0.545, 0.0)])
RINGS = ((0.108, 0.0085), (0.134, 0.0065), (0.392, 0.0065), (0.422, 0.0090))            # height, thickness
FINE = 0.0062                                                 # half height of a ring
# the crack: height, and its two edges along the wall (to his left)
CRACK = np.array([(0.000, -0.052, 0.046), (0.022, -0.060, 0.032), (0.050, -0.034, 0.040), (0.072, -0.014, 0.058), (0.104, -0.034, 0.032),
                  (0.130, -0.046, 0.018), (0.150, -0.014, 0.042), (0.190, 0.004, 0.054), (0.212, -0.020, 0.036), (0.250, -0.036, 0.012),
                  (0.268, -0.014, 0.030), (0.310, 0.002, 0.038), (0.328, -0.016, 0.020), (0.362, -0.024, 0.006), (0.380, -0.008, 0.020),
                  (0.408, 0.002, 0.018), (0.432, 0.004, 0.012), (0.450, 0.009, 0.009)])
HAIRLINES = [[(0.009, 0.450), (0.018, 0.468), (0.008, 0.486), (0.022, 0.504)], [(0.054, 0.190), (0.076, 0.202), (0.088, 0.226), (0.112, 0.232)],
             [(-0.046, 0.130), (-0.074, 0.120), (-0.088, 0.094)], [(-0.024, 0.362), (-0.044, 0.370), (-0.052, 0.386)]]
STREAKS = ((1.15, 0.385, 0.23, 0.009), (-1.45, 0.385, 0.27, 0.007), (2.75, 0.385, 0.18, 0.011))      # angle, from, to, width
TILT = np.radians(-14)
TURN = np.array([[np.cos(TILT), 0, np.sin(TILT)], [0, 1, 0], [-np.sin(TILT), 0, np.cos(TILT)]])
PIVOT, CLAPPER = np.array((0.0, 0, 0.430)), 0.665             # where the clapper hangs, and down to its ball
DROPS = 4
_z = np.linspace(TALL, 0, 1500)


def radius(z):
    r = pchip(OUTLINE[:, 0], OUTLINE[:, 1:], np.clip(z, 0, TALL).ravel())[:, 0].reshape(np.shape(z))
    return r + sum(t * np.exp(-((z - h) / FINE) ** 2) for h, t in RINGS)


def within(z):
    """Radius of the hollow: the wall is thickest where the clapper strikes."""
    return np.maximum(radius(z) - WALL - 0.036 * np.exp(-(np.asarray(z) / 0.045) ** 2), 0.0005)


_way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_z), np.diff(radius(_z))))])


def way(z):
    """Share 0..1 of the way over the outside from the crown down to a height."""
    return np.interp(-np.asarray(z), -_z, _way / _way[-1])


def crack(z):
    """Middle and half width of the crack at a height, in metres along the wall."""
    lo, hi = (np.interp(z, CRACK[:, 0], CRACK[:, k]) for k in (1, 2))
    return (lo + hi) / 2, (hi - lo) / 2


def lit(part, strength):
    """Lets a part glow by itself."""
    n = part.n if hasattr(part, "n") else smooth_normals(part.v, part.f)
    part.n = n * (1 + np.broadcast_to(strength, len(n)))[:, None]
    return part


def texture(size=(640, 896)):
    """Outside of the bell: angle across, way from the crown (top) to the rim (bottom)."""
    h, w = size
    z = np.interp((np.arange(h) + 0.5) / h, _way / _way[-1], _z)[:, None] * np.ones(w)
    a = ((np.arange(w) + 0.5) / w - 0.5)[None] * 2 * np.pi * np.ones((h, 1))
    r = radius(z)
    p = np.stack([np.cos(a) * r, np.sin(a) * r, z], -1).reshape(-1, 3)
    n = lambda scale, seed, tall=1.0, wide=1.0: value_noise(p * [wide, wide, tall], scale, seed).reshape(h, w)
    ring = sum(np.exp(-((z - k) / (FINE * 1.1)) ** 2) for k, _ in RINGS)
    beside = sum(np.exp(-((np.abs(z - k) - 0.0135) / 0.0050) ** 2) for k, _ in RINGS)
    c = BRONZE * (1 + 0.13 * n(0.11, 1) + 0.07 * n(0.022, 2) + 0.03 * n(0.005, 5) + 0.06 * n(0.0035, 6, 1, 0.05))[..., None]   # cast, then turned
    lip = smooth(0.074, 0.050, z)
    rub = np.maximum.reduce([0.95 * ring, 0.80 * lip * (0.75 + 0.25 * n(0.05, 7)), 0.48 * smooth(0.385, 0.440, z) * (0.80 + 0.35 * n(0.07, 8))])
    c = c + (WORN - c) * np.clip(rub, 0, 1)[..., None]
    hollow = 0.34 * np.exp(-((z - 0.315) / 0.080) ** 2) + 0.30 * np.exp(-((z - 0.088) / 0.014) ** 2)                 # less light in waist and curve
    c = c * (1 - hollow)[..., None]
    c = c + (RECESS - c) * np.clip(0.80 * beside * (1 - ring), 0, 1)[..., None]
    grime = smooth(-0.05, 0.75, n(0.075, 3, 0.45) + 0.45 * n(0.020, 4, 0.6)) * (1 - 0.85 * rub)
    c = c + (RECESS * 1.25 - c) * (0.62 * grime)[..., None]   # sixty years of steam
    sheen = sum(k * np.exp(-(np.angle(np.exp(1j * (a - at))) / wide) ** 2) for at, wide, k in ((0.62, 0.20, 0.30), (-0.95, 0.30, 0.22), (2.3, 0.26, 0.28), (-2.5, 0.20, 0.24)))
    c = c * (1 + sheen * (1 - 0.7 * grime) - 0.10)[..., None]                                                        # metal: long soft lights from crown to rim
    rng = np.random.default_rng(15)
    marks = np.zeros((h, w), bool)
    for x, y, long, lean in zip(rng.random(26) * w, h * (0.12 + 0.86 * rng.random(26)), rng.uniform(14, 60, 26), rng.uniform(-1.2, 1.2, 26)):
        marks |= images.stroke((h, w), [(x, y), (x + long * np.cos(lean), y + long * np.sin(lean))], 1.3)
    c = c + (WORN * 1.05 - c) * (0.55 * images.blur(marks[..., None].astype(np.float32), 0.5))                       # old scratches
    under = np.minimum.reduce([np.where(z < k, k - z, 9) for k, _ in RINGS])                                         # rain has run from every ring
    green = smooth(0.15, 0.75, n(0.028, 9, 0.16) + 0.5 * n(0.12, 10)) * smooth(0.110, 0.010, under) + 0.55 * beside * smooth(-0.2, 0.6, n(0.06, 11))
    c = c + (VERDIGRIS - c) * (0.72 * np.clip(green * (1 - ring) * (1 - lip), 0, 1))[..., None]
    lime = np.zeros((h, w))
    for at, high, low, wide in STREAKS:
        off = np.abs(np.angle(np.exp(1j * (a - at - 0.035 * n(0.05, 12, 0.6)))) * r)
        t = np.clip((high - z) / (high - low), 0, 1)
        lime = np.maximum(lime, smooth(wide * (1.1 - 0.75 * t), wide * 0.25, off) * smooth(high + 0.004, high - 0.012, z) * smooth(low - 0.01, low + 0.03, z))
    c = c + (np.array((0.83, 0.82, 0.74)) - c) * (0.55 * lime * (0.75 + 0.6 * n(0.012, 13)))[..., None]
    middle, half = crack(z)
    away = np.abs(a * r - middle) - half + 0.03 * smooth(0.450, 0.47, z)
    spot = lambda y, k: (w / 2 + y / radius(np.array(k)) * w / (2 * np.pi), h * way(k))
    for line in HAIRLINES:                                    # they run off from the break
        soft = images.blur(images.stroke((h, w), [spot(y, k) for y, k in line], 2.4)[..., None].astype(np.float32), 0.7)
        c = c * (1 - 0.88 * soft) + 0.06 * np.roll(soft, 2, 0)
    c = c * (1 - 0.75 * smooth(0.007, 0.002, away))[..., None]                                                       # the broken edge
    c = c + (SPRING * 0.85 - c) * (0.42 * np.clip(smooth(0.045, 0.004, away) * smooth(0.001, 0.008, away), 0, 1))[..., None]
    return np.clip(c, 0, 1)


def wall():
    """Outside, lip and broken edges of the bell; the crack is a real gap."""
    z = [CRACK[:, 0], OUTLINE[:, 0], np.linspace(0.06, 0.50, 12)] + [k + FINE * np.array((-2.2, -1.1, -0.45, 0.45, 1.1, 2.2)) for k, _ in RINGS]
    z = np.unique(np.round(np.concatenate(z), 4))
    z = z[np.concatenate([[True], np.diff(z) > 0.0018])][::-1]
    cols = 65
    r = np.maximum(radius(z), 0.0005)
    middle, half = crack(z)
    lo, hi = (middle + half) / np.maximum(r, 0.05), (middle - half) / np.maximum(r, 0.05) + 2 * np.pi
    u = np.linspace(0, 1, cols)
    a = lo[:, None] + (hi - lo)[:, None] * (u - 0.62 * np.sin(2 * np.pi * u) / (2 * np.pi))                          # closer together at the crack
    shape = lambda rr, zz: np.stack([rr[:, None] * np.cos(a), rr[:, None] * np.sin(a), zz[:, None] * np.ones(cols)], -1)
    dent = lambda v: v - np.stack([np.cos(a), np.sin(a), 0 * a], -1) * (
        0.013 * np.exp(-((a - 2.2) / 0.30) ** 2 - ((z[:, None] - 0.300) / 0.05) ** 2))[..., None]
    grid = dent(shape(r, z))
    out = grid.reshape(-1, 3)
    a_mid = a - 2 * np.pi * (a > np.pi)
    f = grid_faces(len(z), cols)
    wide = np.ptp(a_mid.ravel()[f], axis=1) > np.pi           # one column runs across the seam at the back
    ids = f[wide].ravel()
    uv = np.stack([a_mid / (2 * np.pi) + 0.5, np.broadcast_to(way(z)[:, None], a.shape)], -1).reshape(-1, 2)
    extra = uv[ids] + np.stack([uv[ids][:, 0] < 0.5, 0 * ids], 1)
    f[wide] = np.arange(len(ids)).reshape(-1, 3) + len(out)
    v, uv = np.concatenate([out, out[ids]]), np.concatenate([uv, extra])
    tex = texture()
    tile = np.concatenate([tex, tex[:, :tex.shape[1] // 16]], 1)
    skin = Part("bell", v, f, np.clip(uv / [1 + 1 / 16, 1], 0.001, 0.999), tile)
    away = np.concatenate([np.minimum(a - lo[:, None], hi[:, None] - a).ravel() * np.repeat(r, cols), np.full(len(ids), 1.0)])
    low = np.concatenate([np.repeat(z, cols), np.zeros(len(ids))])
    lit(skin, 0.55 * np.exp(-(away / 0.030) ** 2) * (low < 0.46))                                                    # the light spills over the break
    inner = shape(within(z), z)
    edges = []
    for col, back in ((0, False), (cols - 1, True)):
        rows = z <= 0.450
        strip = np.stack([grid[rows, col], inner[rows, col]], 1)
        g = grid_faces(rows.sum(), 2)
        edges.append((strip.reshape(-1, 3), g[:, ::-1] if back else g, np.tile([[0.1, 0.5], [0.9, 0.5]], (rows.sum(), 1))))
    t = np.linspace(0, 1, 32)[None, :, None]
    glow = np.tile(BRONZE * 0.8 + (SPRING - BRONZE * 0.8) * smooth(0.1, 0.8, t), (8, 1, 1))
    edges = lit(Part("edges", *merge(edges), glow), np.tile((0.35, 1.3), len(merge(edges)[0]) // 2))
    base = np.array([0.0, -0.004, 0.0, 0.030])                # over the thick lip and into the hollow
    rr = np.array([r[-1], (r[-1] + within(0.0)) / 2, within(0.0), within(0.030)])
    v = np.stack([rr[:, None] * np.cos(a[-1]), rr[:, None] * np.sin(a[-1]), base[:, None] * np.ones(cols)], -1).reshape(-1, 3)
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 6, cols)[None] % 1, np.array((0.05, 0.35, 0.65, 0.95))[:, None]), -1).reshape(-1, 2)
    rough = images.blur(np.random.default_rng(4).random((32, 32, 1)).astype(np.float32), 1.0)
    lip = Part("lip", v, grid_faces(4, cols), uv, np.clip((WORN + (BRONZE * 0.6 - WORN) * np.linspace(0, 1, 32)[:, None, None]) * (0.75 + 0.5 * rough), 0, 1))
    return [skin, edges, lit(lip, np.repeat((0.0, 0.25, 0.6, 0.9), cols))]


def inside():
    """Dark inner wall, and the sheet of lit water that shows through the crack."""
    z = np.array((0.500, 0.450, 0.360, 0.260, 0.170, 0.100, 0.060, 0.030))
    a = np.linspace(-np.pi, np.pi, 33)
    r = within(z) - 0.001
    v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None] * np.ones(33)], -1).reshape(-1, 3)
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, 33)[None], np.linspace(0, 1, len(z))[:, None]), -1).reshape(-1, 2)
    dark = np.linspace(0.35, 1.0, 64)[:, None, None] * (0.6 * BRONZE + 0.4 * DEEP) * np.ones((1, 64, 1))
    wall_ = lit(Part("inside", v, grid_faces(len(z), 33)[:, ::-1], uv, dark), np.repeat(np.linspace(0.1, 0.9, len(z)), 33))
    z = np.linspace(0.020, 0.480, 16)[::-1]
    a = np.linspace(-0.50, 0.50, 13)
    r = np.maximum(radius(z) - 0.017, 0.03)                   # close behind the gap
    v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None] * np.ones(13)], -1).reshape(-1, 3)
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, 13)[None], np.linspace(0, 1, 16)[:, None]), -1).reshape(-1, 2)
    h, w = 256, 128
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5) / [[[h]], [[w]]]
    p = np.stack([xx * 0.25, 0 * xx, yy * 0.46], -1).reshape(-1, 3)
    run = value_noise(p * [1, 1, 0.10], 0.012, 21).reshape(h, w) + 0.6 * value_noise(p * [1, 1, 0.2], 0.005, 22).reshape(h, w)
    light = np.clip(np.exp(-((xx - 0.5) / 0.22) ** 2) * (0.84 + 0.42 * run), 0, 1)[..., None]
    strength = np.exp(-(a / 0.30) ** 2)[None] * (1.75 + 0.95 * np.sin(np.pi * np.linspace(0.12, 1, 16)))[:, None]
    return [wall_, lit(Part("water", v, grid_faces(16, 13), uv, np.clip(DEEP + (SPRING - DEEP) * light, 0, 1)), strength.ravel())]


def crown():
    """One sturdy loop from which it once hung, on a turned boss."""
    t = np.linspace(-0.12, np.pi + 0.12, 17)
    path = np.stack([0 * t, 0.058 * np.cos(t), 0.556 + 0.066 * np.sin(t)], 1)
    thick = 0.036 + 0.010 * np.abs(np.cos(t)) ** 3
    loop = tube(path, thick, thick, up=(1, 0, 0), sides=8)
    boss = tube(np.array([(0, 0, 0.518), (0, 0, 0.545), (0, 0, 0.556), (0, 0, 0.560)]), (0.190, 0.172, 0.150, 0.060), (0.190, 0.172, 0.150, 0.060),
                up=(0, 1, 0), sides=20)
    ramp = np.linspace(0, 1, 48)[:, None, None]
    rough = images.blur(np.random.default_rng(8).random((48, 32, 1)).astype(np.float32), 1.0)
    c = BRONZE * 0.80 + (WORN - BRONZE * 0.80) * smooth(0.22, 0.45, 0.5 - np.abs(ramp - 0.5))
    return Part("crown", *merge([loop, boss]), np.clip(c * (0.70 + 0.55 * rough), 0, 1))


def clapper():
    """Forged rod and a heavy ball, both worn bright; the light of the bell falls on them."""
    z = np.array((0.015, -0.120, -0.300, -0.480, -0.575, -0.594, -0.609, -0.635, -0.665, -0.695, -0.720, -0.733, -0.743, -0.765, -0.775, -0.778))
    r = np.array((0.013, 0.012, 0.013, 0.016, 0.020, 0.030, 0.050, 0.070, 0.078, 0.071, 0.050, 0.031, 0.024, 0.027, 0.016, 0.001))
    v, f, uv = tube(np.stack([0 * z, 0 * z, z], 1), 2 * r, 2 * r, up=(1, 0, 0), sides=16)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] * [1, 1, 0])).sum() < 0:
        f = f[:, ::-1]
    v = v @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])    # the seam of its picture to the back
    h, w = 192, 128
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5) / [[[h]], [[w]]]
    down = np.interp(yy, np.linspace(0, 1, len(z)), -z)
    wide = np.interp(yy, np.linspace(0, 1, len(z)), r)
    a = xx * 2 * np.pi
    p = np.stack([wide * np.cos(a), wide * np.sin(a), -down], -1).reshape(-1, 3)
    c = np.array((0.56, 0.45, 0.30)) * (1 + 0.30 * value_noise(p, 0.022, 31) + 0.16 * value_noise(p, 0.006, 32)).reshape(h, w, 1)
    c = c + (np.array((0.95, 0.84, 0.60)) - c) * (np.exp(-((down - 0.663) / 0.020) ** 2) * (0.70 + 0.25 * np.cos(3 * a)))[..., None]           # where it strikes
    c = c * (1 - 0.55 * (np.exp(-((down - 0.587) / 0.010) ** 2) + np.exp(-((down - 0.737) / 0.008) ** 2)))[..., None]
    c = c + (SPRING - c) * (0.30 * smooth(0.645, 0.565, down))[..., None]
    part = Part("clapper", v, f, uv, np.clip(c, 0, 1))
    n = smooth_normals(v, f)
    return lit(part, np.where(v[:, 2] > -0.575, 0.55, 0.45 * np.clip(n[:, 2], 0, 1)) + 0.05)


def drop():
    """One drop of water, a finger's breadth long."""
    z = np.array((0.020, 0.010, 0.0, -0.006, -0.010))
    v, f, uv = tube(np.stack([0 * z, 0 * z, z], 1), np.array((0.001, 0.006, 0.012, 0.011, 0.003)),
                    np.array((0.001, 0.006, 0.012, 0.011, 0.003)), up=(1, 0, 0), sides=6)
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] * [1, 1, 0])).sum() < 0:
        f = f[:, ::-1]
    return lit(Part("drop", v, f, uv, np.tile((0.85, 1.0, 0.90), (8, 8, 1))), 1.0)


def drop_way(u):
    """A drop's way from the middle of the rim, for u = 0..1: hidden above the crack, down behind it, to the rim."""
    z = np.interp(u, (0, 0.10, 1), (0.470, 0.445, 0.004))
    middle, _ = crack(np.array([z]))
    r = radius(np.array([z]))[0] - WALL * (0.35 if u > 0.06 else 1.9)
    return TURN @ np.array((r * np.cos(middle[0] / r), r * np.sin(middle[0] / r), z))


def shines_on(v, n, seat):
    """How strongly the light from under the rim falls on points v of the body, in the pose of the bind."""
    to = np.asarray(seat) + TURN @ np.array((0.02, 0, 0.06)) - v
    far = np.maximum(np.linalg.norm(to, axis=1), 0.08)
    to = to / far[:, None]
    under = smooth(0.62, 0.90, to @ TURN[:, 2])               # only what lies within the opening of the rim
    return np.clip(0.050 * np.clip((n * to).sum(1) + 0.25, 0, 1) * under / far ** 2, 0, 0.50)


def build(rig, seat):
    """All parts of the head, with the rim's middle at `seat` in model space. Adds the bones clapper and drop1.. to the rig."""
    seat = np.asarray(seat, float)

    def bone(name, at):
        if name in rig.names:
            rig.pos[rig.names.index(name)] = at
        else:
            rig.add(name, "head", at)
    bone("clapper", seat + TURN @ PIVOT)
    out = wall() + inside() + [crown()]
    for p in out:
        p.v = p.v @ TURN.T + seat
        if hasattr(p, "n"):
            p.n = p.n @ TURN.T
        p.weights = {"head": np.ones(len(p.v))}
    p = clapper()
    p.v = p.v + seat + TURN @ PIVOT
    p.weights = {"clapper": np.ones(len(p.v))}
    out.append(p)
    for k in range(DROPS):
        name = f"drop{k + 1}"
        bone(name, seat + drop_way(0.0))
        d = drop()
        d.tex = out[-1].tex if k else d.tex
        d.v = d.v + seat + drop_way(0.0)
        d.weights = {name: np.ones(len(d.v))}
        out.append(d)
    return out
