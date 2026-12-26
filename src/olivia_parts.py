"""What Olivia has besides her body: soft ears, eyes with lids, tongue, red collar and brass tag."""
import numpy as np

from charfile import smooth_normals
from olivia_coat import EAR, EAR_IN, hair, mix, rgb, smooth
from olivia_rig import on_head
from olivia_shape import EYE, EYE_R, LOOK, NECK
from parts import Part, grid_faces, tube

# Ears, eyes, lids and tongue are given in the head's space.
EAR_LINE = np.array([(0.0150, 0.0350, 0.0495), (0.0155, 0.0495, 0.0550), (0.0190, 0.0620, 0.0420), (0.0240, 0.0670, 0.0140),
                     (0.0290, 0.0655, -0.0170), (0.0325, 0.0620, -0.0450), (0.0345, 0.0595, -0.0660)])          # from the root to the tip
EAR_WIDE = np.array((0.0135, 0.0185, 0.0250, 0.0325, 0.0390, 0.0385, 0.0300))                                 # half of its width
RED, BRASS = rgb(0.800, 0.070, 0.075), rgb(0.860, 0.640, 0.270)


def other(v):
    return v * (1, -1, 1)


def placed(v):
    """From the head's space to the model."""
    return on_head(0, 0, 0) + v * (on_head(1, 0, 0) - on_head(0, 0, 0))[0]


def curve(points, t):
    from heads import pchip
    s = np.linspace(0, 1, len(points))
    return pchip(s, np.asarray(points, float).reshape(len(points), -1), t)


def ear(side, rows=22, cols=13):
    """A flap that rises a little from the head, folds over and hangs down past the jaw. Outside and inside are one closed skin."""
    t = 1 - (1 - np.linspace(0, 1, rows)) ** 1.25
    line, wide = curve(EAR_LINE, t), curve(EAR_WIDE, t)[:, 0]
    wide = wide * np.sqrt(np.clip(1 - (np.maximum(t - 0.66, 0) / 0.34) ** 2.2, 0, 1)) + 0.0004                    # a round tip
    down = np.gradient(line, axis=0)
    down /= np.linalg.norm(down, axis=1, keepdims=True)
    way = np.array((1.0, -0.42, 0.06))                                                                        # the front edge lies against the cheek
    fore = way - down * (down @ way)[:, None]
    fore /= np.linalg.norm(fore, axis=1, keepdims=True)
    out = np.cross(down, fore)
    out *= np.sign((out * (0, 1, 0.8)).sum(1))[:, None]
    a = np.linspace(-1, 1, cols)
    s = np.sin(a * np.pi / 2)
    cup = -0.0085 * np.abs(s) ** 2.2 * smooth(0.05, 0.35, t)[:, None] + 0.0022 * np.sin(5.0 * t)[:, None] * s * smooth(0.3, 0.8, t)[:, None]
    thick = (0.0010 + 0.0030 * (1 - s ** 2)) * np.interp(t, (0, 0.2, 1), (1.7, 1.1, 0.8))[:, None]
    middle = line[:, None] + fore[:, None] * (s * wide[:, None])[..., None] + out[:, None] * cup[..., None]
    outer, inner = middle + out[:, None] * thick[..., None] / 2, middle - out[:, None] * thick[..., None] / 2
    ring = np.concatenate([outer, inner[:, ::-1]], 1)                                                        # once round every row
    n = 2 * cols
    f = grid_faces(rows, n, wrap=True)
    tip = np.array([[i, i + 1, n - 2 - i] for i in range(cols - 1)] + [[i, n - 2 - i, n - 1 - i] for i in range(cols - 1)]) + (rows - 1) * n
    v = ring.reshape(-1, 3)
    f = np.concatenate([f, tip])
    f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-12]
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    middle_of = v[f].mean(1) - np.repeat(line, n, 0)[f].mean(1)
    if (face * middle_of).sum() < 0:
        f = f[:, ::-1]
    uv = np.stack(np.broadcast_arrays(((np.arange(n) + 0.5) / n)[None], t[:, None]), -1).reshape(-1, 2).copy()
    tt = np.repeat(t, n)
    weights = {"head": smooth(0.16, 0.02, tt), "eartip_" + side: smooth(0.34, 0.74, tt)}
    weights["ear_" + side] = 1 - weights["head"] - weights["eartip_" + side]
    if side == "r":
        v, f = other(v), f[:, ::-1]
    part = Part("ear_" + side, placed(v), f, uv, ear_tile())
    part.n, part.weights = smooth_normals(v, f), weights
    return part


_tiles = {}


def ear_tile(h=300, w=420):
    if "ear" not in _tiles:
        y, x = np.mgrid[0:h, 0:w]
        t, a = (y + 0.5) / h, (x + 0.5) / w * 2
        inside = a > 1
        s = np.sin((np.where(inside, 2 - a, a) * 2 - 1) * np.pi / 2)                                      # -1 back edge, 1 front edge
        p = np.stack([s * 0.03, a * 0.1, -t * 0.13], -1).reshape(-1, 3)
        strokes = hair(p + (0, 0, 0.2), 0.05)
        edge = np.maximum(smooth(0.80, 0.97, np.abs(s)), smooth(0.93, 0.985, t)).reshape(-1)
        c = mix(np.tile(EAR, (h * w, 1)), EAR * 1.28, 0.8 * smooth(0.30, 0.0, t).reshape(-1))
        c = mix(c, EAR * 1.55 + 0.03, 0.75 * edge)                                                            # a light rim round the flap
        c = np.where(inside.reshape(-1, 1), mix(np.tile(EAR_IN, (h * w, 1)), EAR * 1.5, edge), c)
        _tiles["ear"] = np.clip(c * strokes[:, None], 0, 1).reshape(h, w, 3).astype(np.float32)
    return _tiles["ear"]


def axes(look):
    side = np.cross((0, 0, 1.0), look)
    side /= np.linalg.norm(side)
    return look, side, np.cross(look, side)


def eye(side, rings=14, around=24, size=160):
    """A ball that looks along LOOK. The tile is the ball seen from the front, with a catchlight that never goes out."""
    m = 1 if side == "l" else -1
    l, s, u = axes(LOOK * (1, m, 1))
    a = np.linspace(0, 0.62 * np.pi, rings)[1:]
    g = np.arange(around) / around * 2 * np.pi
    dirs = np.concatenate([[l], (np.cos(a)[:, None, None] * l + np.sin(a)[:, None, None] * (np.cos(g)[None, :, None] * s + np.sin(g)[None, :, None] * u)).reshape(-1, 3)])
    v = placed(EYE * (1, m, 1) + dirs * EYE_R)
    fan = np.stack([np.zeros(around, int), 1 + np.arange(around), 1 + (np.arange(around) + 1) % around], 1)
    f = np.concatenate([fan, grid_faces(rings - 1, around, wrap=True) + 1])
    r = np.concatenate([[0], np.repeat(a, around)]) / (0.62 * np.pi)
    gg = np.concatenate([[0], np.tile(g, rings - 1)])
    uv = np.stack([0.5 + 0.48 * r * np.cos(gg), 0.5 - 0.48 * r * np.sin(gg)], 1)
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size - 0.5
    x, y = x / 0.48, -y / 0.48
    at = np.hypot(x, y).ravel() * 0.62 * 180                                                                   # degrees from the middle
    c = mix(np.tile(rgb(0.230, 0.095, 0.035), (size * size, 1)), rgb(0.620, 0.320, 0.120), smooth(14, 42, at) * smooth(0.20, -0.40, y.ravel()))
    c = mix(c, rgb(0.024, 0.014, 0.012), smooth(31, 26, at))
    c = mix(c, rgb(0.050, 0.026, 0.018), smooth(47, 55, at))
    light = lambda x0, y0, r0, r1: smooth(r1, r0, np.hypot(x - x0, y - y0).ravel() * 0.62 * 180)
    c = mix(c, rgb(1.0, 0.99, 0.96), light(0.090 * m, 0.155, 11.5, 14.5))                                       # towards the light, a little outwards
    c = mix(c, rgb(0.90, 0.76, 0.62), 0.6 * light(-0.10 * m, -0.165, 3.5, 6.5))
    part = Part("eye_" + side, v, f, uv, c.reshape(size, size, 3).astype(np.float32))
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    flip = (face * (v[f].mean(1) - placed(EYE * (1, m, 1)))).sum(1) < 0
    part.f = np.where(flip[:, None], f[:, ::-1], f)
    part.n, part.weights = dirs, {"eye_" + side: np.ones(len(v))}
    return part


LID_OPEN, LID_LONG, TILT = 50, 112, np.radians(9)                                                                                   # degrees above the look


def lid_axes(side):
    """Look, turning axis and up of the lids, whose outer ends hang a little lower: a soft look."""
    m = 1 if side == "l" else -1
    l, s, u = axes(LOOK * (1, m, 1))
    return l, s * np.cos(TILT) - m * u * np.sin(TILT), u * np.cos(TILT) + m * s * np.sin(TILT)


def lid(side, rows=9, cols=13):
    """A visor round the ball that turns down over it; at rest most of it is inside the brow."""
    m = 1 if side == "l" else -1
    l, s, u = lid_axes(side)
    up, a = np.radians(np.linspace(LID_OPEN, LID_OPEN + LID_LONG, rows)), np.radians(np.linspace(-82, 82, cols))
    dirs = (np.sin(a)[None, :, None] * s + np.cos(a)[None, :, None] * (np.cos(up)[:, None, None] * l + np.sin(up)[:, None, None] * u)).reshape(-1, 3)
    v = EYE * (1, m, 1) + dirs * EYE_R * 1.075
    edge = EYE * (1, m, 1) + dirs[:cols] * EYE_R * 0.99                                                       # turned-in rim
    v = placed(np.concatenate([edge, v]))
    f = grid_faces(rows + 1, cols)
    n = np.concatenate([dirs[:cols], dirs])
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    f = np.where(((face * n[f].mean(1)).sum(1) < 0)[:, None], f[:, ::-1], f)
    t = np.concatenate([[0], np.linspace(0.06, 1, rows)])
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, cols)[None], t[:, None]), -1).reshape(-1, 2).copy()
    y = (np.arange(48) + 0.5) / 48
    c = mix(np.tile(rgb(0.555, 0.325, 0.185), (48, 1)), rgb(0.10, 0.06, 0.045), smooth(0.20, 0.10, y))
    part = Part("lid_" + side, v, f, uv, np.repeat(c[:, None], 12, 1).astype(np.float32))
    part.n, part.weights = n, {"lid_" + side: np.ones(len(v))}
    return part


def tongue():
    """Lies in the mouth and shows when the jaw opens."""
    x = np.linspace(0.078, 0.1490, 12)
    path = placed(np.stack([x, 0 * x, -0.0118 - 0.050 * (x - 0.078)], 1))
    wide = 0.0230 * np.sqrt(np.clip(1 - (np.maximum(x - 0.118, 0) / 0.0325) ** 2, 0.02, 1))
    v, f, uv = tube(path, wide, np.full(12, 0.0055), sides=10)
    y, xx = (np.mgrid[0:48, 0:48] + 0.5) / 48
    c = rgb(0.88, 0.42, 0.44) * (1 - 0.16 * smooth(0.06, 0.0, np.abs(xx.ravel() - 0.25)))[:, None]
    part = Part("tongue", v, f, uv, c.reshape(48, 48, 3).astype(np.float32))
    t = smooth(on_head(0.100, 0, 0)[0], on_head(0.128, 0, 0)[0], v[:, 0])
    part.n, part.weights = smooth_normals(v, f), {"jaw": 1 - t, "tongue": t}
    return part


def collar(shape, weigh, at=0.53, around=40):
    """A leather band that lies on the neck, a buckle on top, and the tag under her throat. Returns parts."""
    axis = NECK[1] - NECK[0]
    long = np.linalg.norm(axis)
    d = axis / long
    middle = NECK[0] + axis * at
    fore = np.array((1.0, 0, 0)) - d * d[0]
    fore /= np.linalg.norm(fore)
    left = np.cross(d, fore)
    g = np.arange(around) / around * 2 * np.pi
    ray = np.cos(g)[:, None] * fore + np.sin(g)[:, None] * left
    section = [(-0.0105, 0.0004), (-0.0098, 0.0040), (0.0, 0.0052), (0.0098, 0.0040), (0.0105, 0.0004)]
    rows = []
    for up, off in section:
        r = np.full(around, 0.03)
        for _ in range(60):
            r += np.clip(-shape(middle + d * up + ray * r[:, None]), -0.004, 0.02) * 0.9
        rows.append(r + off)
    smoothed = [sum(np.roll(r, k) for k in (-1, 0, 1)) / 3 for r in rows]
    v = np.concatenate([middle + d * up + ray * r[:, None] for (up, _), r in zip(section, smoothed)])
    f = grid_faces(len(section), around, wrap=True)
    n = smooth_normals(v, f)
    if (n * np.tile(ray, (len(section), 1))).sum() < 0:
        f, n = f[:, ::-1], -n
    uv = np.stack(np.broadcast_arrays(np.abs(np.arange(around) / around * 2 - 1)[None], np.linspace(0, 1, 5)[:, None]), -1).reshape(-1, 2).copy()
    y, x = np.mgrid[0:40, 0:256]
    yy, xx = (y + 0.5) / 40, (x + 0.5) / 256
    seam = smooth(0.05, 0.02, np.abs(np.abs(yy - 0.5) - 0.27)) * (np.sin(xx * 400) > -0.2)
    c = mix(np.tile(RED, (40 * 256, 1)), RED * 0.55, smooth(0.36, 0.5, np.abs(yy - 0.5)).ravel())
    c = mix(c, rgb(0.95, 0.62, 0.50), 0.7 * seam.ravel())
    band = Part("collar", v, f, uv, c.reshape(40, 256, 3).astype(np.float32))
    band.n, band.weights = n, weigh(v, f)
    front = middle + fore * (smoothed[2][0] + 0.001) - d * 0.004
    return [band] + tag(front)


def tag(top, r=0.0135):
    """A ring and a round brass plate with a paw on it."""
    g = np.arange(14) / 14 * 2 * np.pi
    hoop, f, uv = tube(top + np.stack([0 * g, 0.0052 * np.cos(g), 0.0052 * np.sin(g) - 0.004], 1), np.full(14, 0.0022), np.full(14, 0.0022), up=(1, 0, 0), closed=True)
    ring = Part("tag_ring", hoop, f, uv, np.full((4, 4, 3), BRASS * 0.9, np.float32))
    g = np.arange(28) / 28 * 2 * np.pi
    c = top + (0.0010, 0, -0.0085 - r)
    rim = lambda x, k: c + np.stack([np.full(28, x), k * r * np.cos(g), k * r * np.sin(g)], 1)
    v = np.concatenate([[c + (0.0016, 0, 0)], rim(0.0016, 0.88), rim(0.0008, 1.0), rim(-0.0008, 1.0), rim(-0.0016, 0.88), [c - (0.0016, 0, 0)]])
    fan = np.stack([np.zeros(28, int), 1 + np.arange(28), 1 + (np.arange(28) + 1) % 28], 1)
    back = np.stack([np.full(28, len(v) - 1), len(v) - 29 + (np.arange(28) + 1) % 28, len(v) - 29 + np.arange(28)], 1)
    f = np.concatenate([fan, grid_faces(4, 28, wrap=True)[:, ::1] + 1, back])
    n = smooth_normals(v, f)
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    f = np.where(((face * (v[f].mean(1) - c)).sum(1) < 0)[:, None], f[:, ::-1], f)
    q = (v - c) / r / 2.1 + 0.5
    size = 96
    y, x = (np.mgrid[0:size, 0:size] + 0.5) / size
    x, y = (x - 0.5) * 2.1, (0.5 - y) * 2.1
    print_ = np.minimum.reduce([np.hypot(x / 1.25, y + 0.26) - 0.26] + [np.hypot(x - a, y - b) - 0.115 for a, b in ((-0.42, 0.08), (-0.16, 0.32), (0.16, 0.32), (0.42, 0.08))])
    shade = 1.0 + 0.28 * y - 0.45 * smooth(0.03, -0.02, print_) - 0.3 * smooth(0.02, 0.0, np.abs(np.hypot(x, y) - 0.84))
    plate = Part("tag", v, f, np.stack([q[:, 1], 1 - q[:, 2]], 1), (BRASS * shade[..., None]).clip(0, 1).astype(np.float32))
    plate.n = smooth_normals(plate.v, plate.f)
    ring.n = smooth_normals(ring.v, ring.f)
    for p in (ring, plate):
        p.weights = {"tag": np.ones(len(p.v))}
    return [ring, plate]
