"""Jhon's hair: one thick, soft mass swept up from the forehead, fitted to the anchors' outlines,
with the locks of hair_locks.py on it."""
import numpy as np

import fitting
import hair_locks
import hair_wave
import hair_waves
import images
import outlines
from facetex import normals
from faces import VIEWS, project, smooth
from hairline import hairline
from heads import HALF, column_fractions
from parts import Part, grid_faces

ROWS, COLS = 54, 145
# thickness in millimetres from the crown (0) to the hairline (1), at the front, the sides and the back
AT = [0, 0.25, 0.5, 0.70, 0.84, 0.94, 1.0]
THICK = {"front": [14, 15, 17, 18, 16, 10.5, 0.4], "side": [14, 11, 6.5, 4, 2.8, 1.8, 0.35], "back": [14, 10, 7, 5, 3.5, 2.2, 0.35]}
OVER = 0.0032                                                 # metres by which the fit leaves room for thicker locks than these


def rough(head, cams):
    """Points of the hair by way round the head (-1..1, 0 at the front, 0.1 is 3 cm) and height t, before the fit."""
    grid = head["grid"]
    v = head["uv"][:, 0, 1]
    nor = normals(grid)
    share = column_fractions("jhon")
    way = np.cumsum(1 / np.interp(np.abs(np.linspace(-1, 1, COLS - 1)), [0, 0.12, 0.20, 0.38, 0.5, 1], [1, 1, 1.9, 1.9, 1, 0.8]))
    a, t = np.meshgrid(np.concatenate([[0], way]) / way[-1] * 2 - 1, np.linspace(0, 1, ROWS) ** 0.9)       # denser at the temples
    u = (np.sign(a) * np.interp(np.abs(a), share, np.arange(HALF + 1) / HALF) + 1) / 2
    ends = hairline("jhon", head, cams, u[0])
    ends = images.blur(np.stack([ends] * 3)[..., None].astype(np.float32), 0.9)[1, :, 0] - 0.001
    ends = ends + 0.007 * smooth(0.10, 0.17, np.abs(a[0]))     # at the sides it covers the painted hair down to its tips
    row = np.interp(t * ends, v, np.arange(len(v)))
    uv = np.stack([u * 2 * HALF, row], -1)
    p, n = images.sample(grid, uv), images.sample(nor, uv)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    front, back = smooth(0.29, 0.10, np.abs(a)), smooth(0.55, 0.85, np.abs(a))
    fine = np.linspace(0, 1, 101)
    ease = lambda y: images.blur(np.interp(fine, AT, y)[None, :, None].repeat(3, 0), 5)[1, :, 0] * smooth(1, 0.93, fine) + 0.3
    h = sum(w * np.interp(t, fine, ease(THICK[k])) for k, w in (("front", front), ("back", back), ("side", 1 - front - back)))
    h = h * (1 + 0.20 * front * smooth(0.65, 0.88, t) * np.sin(58 * a + 1.5 * np.sin(23 * a)))     # single locks at the edge
    lean = smooth(0.35, 0.85, t)[..., None] * front[..., None]
    hang = 0.55 + 0.35 * np.sin(38 * a + 1.3 * np.sin(17 * a))   # over the forehead it leans forward, single locks at the edge hang a little
    up = 0.45 - hang * smooth(0.84, 0.97, t)
    rise = n * (1 - 0.6 * lean) + np.stack([0.75 + 0 * up, 0 * up, up], -1) * lean
    rise /= np.linalg.norm(rise, axis=-1, keepdims=True)
    return p, p + rise * (h / 1000)[..., None], t, a


def surface(head, cams):
    """The finished hair surface as a grid of points, with its normals."""
    skull, q, t, a = rough(head, cams)
    temple = smooth(0.09, 0.17, np.abs(a)) * smooth(0.55, 0.42, np.abs(a))
    hold = smooth(1.0, 0.90 - 0.30 * temple, t)[..., None]     # the hairline stays on the skin, flat at the temples
    down = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=2).mean(1))])
    fitted = fitting.fit("jhon", cams, q, down / down[-1], (a[0] + 1) / 2, (7, 14), hair=True, soft=8.0)
    q = q + (fitted - q) * hold + normals(fitted) * OVER * hold * smooth(0.0, 0.02, t)[..., None] * (1 + 0.3 * smooth(0.55, 0.25, t))[..., None]
    q[:, -1] = q[:, 0] = (q[:, 0] + q[:, -1]) / 2
    q[0] = q[0].mean(0)
    out = normals(skull)
    short = 0.0003 + 0.0017 * smooth(1.0, 0.92, t) - ((q - skull) * out).sum(2)
    q = q + out * np.maximum(short, 0)[..., None]              # the skull never shows through
    wide = np.concatenate([q[:, -9:-1], q, q[:, 1:9]], 1)
    lit = normals(images.blur(wide.astype(np.float32), 1.5))[:, 8:-8]
    lit = lit + (out - lit) * smooth(0.80, 0.97, t)[..., None]     # no edge shows where the hair meets the skin
    return q, lit / np.maximum(np.linalg.norm(lit, axis=2, keepdims=True), 1e-9)


def black(a):
    """The drawn hair in near-black, with its light strokes but without the brown light along its edge."""
    warm = smooth(0.03, 0.10, a[..., :1] - a[..., 2:])
    tone = a.mean(2, keepdims=True)
    tone = tone + (np.minimum(tone, 0.07) - tone) * warm
    return 0.24 * np.tanh(tone * 0.92 / 0.24) * np.array([0.97, 1.0, 1.05])


def texture(points, cams, size):
    """The anchors' own hair laid on the surface; strands in the same tone where no anchor shows it."""
    yy, xx = np.meshgrid((np.arange(size[0]) + 0.5) / size[0], (np.arange(size[1]) + 0.5) / size[1], indexing="ij")
    where = np.stack([xx * (points.shape[1] - 1), yy * (points.shape[0] - 1)], -1)
    pos, nor = images.sample(points, where), images.sample(normals(points), where)
    p, n = pos.reshape(-1, 3), nor.reshape(-1, 3)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    wave, hairs = hair_wave.relief(p, n).reshape(size), hair_wave.strands(p, n).reshape(size)
    tone = 0.052 + 0.016 * wave + 0.022 * hairs + 0.10 * np.clip(wave, 0, 1) * np.clip(hairs, 0, 1)
    out = np.clip(tone, 0.020, 1)[..., None] * np.array([0.97, 1.0, 1.05])
    total = np.zeros(size)
    for view in ("side", "three_quarter", "front"):            # the later ones lie on top
        a, person = outlines.person_mask("jhon", view)
        solid = images.blur(person.astype(np.float32)[..., None], 3.0)[..., 0] > 0.9
        a = images.fill(a, solid & (a.max(2) < 0.32))
        a = black(a)
        flip = np.where((pos[..., 1:2] < 0) & (view != "front"), np.array([1, -1, 1.0]), 1)
        facing = (nor * flip) @ project([*cams[view][:3], 1, 0, 0], np.eye(3))[1]
        w = smooth(0.30, 0.60, facing)[..., None]
        out = out * (1 - w) + images.sample(a, project(cams[view], pos * flip)[0]) * w
        total = np.maximum(total, w[..., 0])
    return np.clip(out * (0.90 + 0.16 * wave[..., None]), 0.012, 1)


PICTURE, STRANDS = (768, 1008), 248                           # hair above, the strands of the locks below it


def build(head, cams):
    skin = head["grid"]
    q, lit = surface(head, cams)
    paint = np.concatenate([texture(q, cams, PICTURE), hair_waves.strand_paint(STRANDS, PICTURE[1])])
    share = PICTURE[0] / len(paint)
    uv = np.stack(np.meshgrid(np.linspace(0, 1, COLS), np.linspace(0, share, ROWS)), -1)
    mass = Part("hair", q.reshape(-1, 3), grid_faces(ROWS, COLS), uv.reshape(-1, 2), paint)
    mass.n = lit.reshape(-1, 3)
    return [mass, hair_locks.build(q, lit, cams, paint, share, (skin.reshape(-1, 3), normals(skin).reshape(-1, 3)))]
