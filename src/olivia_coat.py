"""Olivia's short brown coat, painted from the place of every texel on her body: chestnut, darker on back and ears, with light
paws, breast, cheeks and spots over the eyes, so that legs and face stay readable from far away."""
import numpy as np

import images
import raster
import sdf
from olivia_shape import EYE, EYE_R, NOSE, half, in_head, nose
from parts import Part

rgb = lambda *c: np.array(c, float)
COAT, SADDLE, LIGHT, CREAM = rgb(0.575, 0.335, 0.190), rgb(0.420, 0.228, 0.130), rgb(0.865, 0.650, 0.420), rgb(0.935, 0.790, 0.590)
EAR, EAR_IN = rgb(0.365, 0.188, 0.105), rgb(0.700, 0.440, 0.330)
BLACK, LINER = rgb(0.085, 0.062, 0.058), rgb(0.165, 0.095, 0.065)
GUMS = rgb(0.330, 0.120, 0.120)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(c, d, t):
    return c * (1 - t[:, None]) + d * t[:, None]


def hair(p, strength=0.09):
    """Fine strokes that run backwards along her and down her legs."""
    legs = smooth(0.115, 0.075, p[:, 2])[:, None]
    long = np.array((1 / 7, 1, 1)) * (1 - legs) + np.array((1, 1, 1 / 6)) * legs
    return 1 + strength * (0.6 * sdf.value_noise(p * long, 0.0021, 3) + 0.6 * sdf.value_noise(p * long, 0.006, 4)) + 0.05 * sdf.value_noise(p, 0.05, 5)


def light_places(p, n):
    """0..1: where the coat is light."""
    x, y, z = half(p).T
    hx, hy, hz = half(in_head(p)).T
    rough = 0.006 * sdf.value_noise(p, 0.012, 8) + 0.003 * sdf.value_noise(p, 0.005, 9)
    on = smooth(0.010, 0.028, hx) * (z > 0.24)                                                    # on the head
    legs = np.where(x > 0, smooth(0.076, 0.050, z + 2 * rough), smooth(0.066, 0.040, z + 2 * rough + 0.4 * (x + 0.230)))
    belly = smooth(-0.35, -0.80, n[:, 2] + 8 * rough) * (z < 0.140) * (x < 0.24)
    spot = np.hypot((x - 0.238) / 1.3, np.hypot(y - 0.0250, (z - 0.147) / 1.25))
    breast = smooth(0.031, 0.021, spot + rough) * (x > 0.17)
    snout = smooth(0.080, 0.104, hx + rough) * smooth(0.0110, 0.0175, hy - 0.10 * hz + rough * 0.5 + 0.010 * smooth(-0.002, -0.012, hz))
    cheek = smooth(0.004, -0.010, hz + 0.12 * np.maximum(0.072 - hx, 0) + rough) * on
    brow = smooth(0.0098, 0.0070, np.hypot((hx - 0.0690) / 1.1, np.hypot(hy - 0.0195, hz - 0.0590)) + 0.25 * rough)
    under = smooth(-0.232, -0.250, x) * smooth(0.188, 0.172, z + rough) * (z > 0.09)
    return np.clip(np.maximum.reduce([legs, belly, breast, snout, cheek, brow, under]), 0, 1)


MOUTH = np.array([(0.158, -0.0245), (0.148, -0.0238), (0.100, -0.0218), (0.0880, -0.0202), (0.0790, -0.0172), (0.0715, -0.0125), (0.0665, -0.0070)])    # x and z; the corner goes up: she smiles


def to_mouth(h):
    """Distance to the line of her mouth, seen from the side."""
    q = np.stack([h[:, 0], 0 * h[:, 0], h[:, 2]], 1)
    return np.min([sdf.norm(sdf.along(q, (a[0], 0, a[1]), (b[0], 0, b[1]))[1]) for a, b in zip(MOUTH, MOUTH[1:])], 0)


def coat(p, n):
    h = half(in_head(p))
    x, y, z = h.T
    back = smooth(0.15, 0.85, n[:, 2] + 0.25 * sdf.value_noise(p, 0.03, 6)) * smooth(0.17, 0.22, p[:, 2])
    c = mix(np.tile(COAT, (len(p), 1)), SADDLE, 0.80 * back)
    c = mix(c, COAT * 1.10, 0.55 * smooth(0.05, -0.55, n[:, 2]))                              # flanks turn lighter downwards
    c = mix(c, COAT * 0.96, 0.55 * smooth(0.01, 0.04, x) * smooth(0.008, 0.03, z))
    light = light_places(p, n)
    c = mix(c, LIGHT, 0.94 * light)
    c = mix(c, CREAM, 0.55 * light * np.maximum(smooth(0.034, 0.016, p[:, 2]), smooth(0.09, 0.13, x)))
    c = c * hair(p)[:, None]
    c = mix(c, LINER * 1.2, 0.85 * smooth(0.0018, 0.0006, to_mouth(h)) * smooth(0.006, 0.010, y))
    c = mix(c, LINER, smooth(EYE_R * 1.22, EYE_R * 1.08, sdf.norm(h - EYE)))
    c = mix(c, GUMS, smooth(-0.80, -0.95, n[:, 2]) * smooth(0.080, 0.090, x) * (z > -0.028) * smooth(0.014, 0.010, y))   # inside of the lips
    c = mix(c, BLACK, smooth(0.0030, 0.0014, nose(h)) * (x > 0.15))
    return mix(c, rgb(0.42, 0.34, 0.33), 0.55 * smooth(0.0042, 0.0018, np.hypot(x - NOSE[0] - 0.003, np.hypot(y - 0.004, z - NOSE[2] - 0.0094))))   # wet shine


def claws(p, rig):
    """Dark little claws at the front of the toes."""
    q = half(p)
    front = q[:, 0] > 0
    at = np.where(front[:, None], rig.at("foot_l") * (1, 1, 0) + (0.0100, 0.001, 0), rig.at("hind_l") * (1, 1, 0) + (0.004, 0, 0))
    turn, size = np.radians(np.where(front, 10, 6)), np.where(front, 1.12, 1.06)
    x, y = q[:, 0] - at[:, 0], q[:, 1] - at[:, 1]
    x, y = (x * np.cos(turn) + y * np.sin(turn)) / size, (y * np.cos(turn) - x * np.sin(turn)) / size
    toe = np.min([np.hypot(np.hypot(x - tx, y - ty), q[:, 2] / size - 0.0065) for tx, ty in ((0.0300, -0.0150), (0.0368, -0.0052), (0.0368, 0.0052), (0.0300, 0.0150))], 0)
    return smooth(0.0032, 0.0020, toe)


def neighbours(f):
    """Pairs of triangles that share an edge."""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    who = np.tile(np.arange(len(f)), 3)
    order = np.lexsort(e.T)
    e, who = e[order], who[order]
    same = (e[1:] == e[:-1]).all(1)
    return np.stack([who[:-1][same], who[1:][same]], 1)


def charts(v, f, pairs):
    """Chart number and view direction (0..5) of every triangle: pieces that one of the six views along the axes sees whole."""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    facing = np.concatenate([n, -n], 1)
    both = np.concatenate([pairs, pairs[:, ::-1]])
    label = facing.argmax(1)
    for _ in range(12):                                       # follow the neighbours, as long as the view still sees the triangle well
        votes = np.zeros_like(facing)
        np.add.at(votes, (both[:, 0], label[both[:, 1]]), 1.0)
        label = np.where(facing > 0.35, votes + 1.2 * facing, -9).argmax(1)
    inside = pairs[label[pairs[:, 0]] == label[pairs[:, 1]]]
    chart = np.arange(len(f))
    while True:                                               # the smallest number spreads through each piece
        old = chart.copy()
        np.minimum.at(chart, inside[:, 0], old[inside[:, 1]])
        np.minimum.at(chart, inside[:, 1], old[inside[:, 0]])
        chart = chart[chart]
        if (chart == old).all():
            return np.unique(chart, return_inverse=True)[1], label


def unwrap(v, f, size, gap=5):
    """Cuts the skin into flat views and lays them side by side on a tile of size x size. One uv pair per triangle corner."""
    chart, label = charts(v, f, neighbours(f))
    corner = v[f].astype(float)
    across, up = np.array((1, 0, 0, 1, 0, 0)), np.array((2, 2, 1, 2, 2, 1))
    flat = np.stack([np.take_along_axis(corner, k[label][:, None, None].repeat(3, 1), 2)[..., 0] for k in (across, up)], -1)
    count = chart.max() + 1
    lo, hi = np.full((count, 2), 9.0), np.full((count, 2), -9.0)
    np.minimum.at(lo, chart, flat.min(1))
    np.maximum.at(hi, chart, flat.max(1))
    lying = (hi - lo)[:, 1] > (hi - lo)[:, 0]                 # long pieces lie down
    flat = np.where(lying[chart][:, None, None], flat[..., ::-1], flat)
    lo, hi = np.where(lying[:, None], lo[:, ::-1], lo), np.where(lying[:, None], hi[:, ::-1], hi)
    order = np.argsort(-(hi - lo)[:, 1])

    def shelves(scale):
        at, x, y, tall = np.zeros((count, 2)), gap, gap, 0
        for c in order:
            w, h = np.ceil((hi - lo)[c] * scale) + gap
            if x + w > size:
                x, y, tall = gap, y + tall, 0
            if x + w > size or y + h > size:
                return None
            at[c], x, tall = (x, y), x + w, max(tall, h)
        return at
    scale = 6000.0                                            # texels per metre
    while (at := shelves(scale)) is None:
        scale *= 0.98
    return ((flat - lo[chart][:, None]) * scale + at[chart][:, None]).reshape(-1, 2) / size


def baked(name, v, f, n, shape, colour, size, share=0.55, reach=0.030):
    """A part whose tile is painted by asking `colour(points, normals)` for every texel; creases of `shape` get darker."""
    corner = unwrap(v, f, size)
    at = corner * size - 0.5
    who, weight = raster.cover(at, np.zeros(len(at)), np.arange(len(at)).reshape(-1, 3), (size, size))
    seen = who >= 0
    here = lambda a: (a[f[who[seen]]] * weight[seen][:, :, None]).sum(1)
    p, m = here(v), here(n)
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    c = colour(p, m)
    if share:
        c = c * (1 - share + share * sdf.occlusion(shape, p, m, reach) ** 0.8)[:, None]
    tile = np.zeros((size, size, 3), np.float32)
    tile[seen] = np.clip(c, 0, 1)
    tile = images.fill(tile, seen.astype(np.float32)).astype(np.float32)
    key = np.concatenate([f.reshape(-1, 1), np.round(corner * 1e5)], 1).astype(np.int64)
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    ids = f.reshape(-1)[first]
    part = Part(name, v[ids], back.reshape(-1, 3), np.clip(corner[first], 0.0005, 0.9995), tile)
    part.n, part.ids = n[ids], ids
    return part
