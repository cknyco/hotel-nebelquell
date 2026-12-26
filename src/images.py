"""Pictures as NumPy arrays (rows from the top, sRGB values 0..1): load, save, sample, blur, fill, draw masks."""
import pathlib
import sys

import bpy
import numpy as np

ANCHORS = pathlib.Path(__file__).resolve().parent.parent / "anchors"


def load(path):
    path = pathlib.Path(path)
    if path.resolve().parent == ANCHORS and not path.exists():       # the public version: nothing to do here, and no reason to stop make.sh
        print(f"This step needs the private drawing anchors/{path.name}, which is not part of the public version; "
              "the finished files in web/assets stay as they are.")
        sys.exit(0)
    img = bpy.data.images.load(str(path), check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def save(path, a, quality=90):
    """Writes PNG or WebP by file extension. Three channels are saved without alpha."""
    a = np.clip(np.asarray(a, np.float32), 0, 1)
    alpha = a.shape[2] == 4
    if not alpha:
        a = np.concatenate([a, np.ones_like(a[..., :1])], 2)
    img = bpy.data.images.new("out", a.shape[1], a.shape[0], alpha=alpha)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(a[::-1].ravel())
    img.file_format = "WEBP" if str(path).endswith(".webp") else "PNG"
    img.filepath_raw = str(path)
    img.save(quality=quality)
    bpy.data.images.remove(img)


def sample(a, uv):
    """Bilinear lookup at pixel positions uv (x right, y down), clamped at the edges."""
    h, w = a.shape[:2]
    x, y = np.clip(uv[..., 0], 0, w - 1.001), np.clip(uv[..., 1], 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    a = a if a.ndim == 3 else a[..., None]
    return ((a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy)


def blur(a, sigma):
    """Gaussian blur with mirrored borders."""
    if sigma < 0.3:
        return a
    n = max(1, int(sigma * 3))
    k = np.exp(-(np.arange(-n, n + 1) / sigma) ** 2 / 2)
    k = (k / k.sum()).astype(np.float32)
    for axis in (0, 1):
        pad = [(0, 0)] * a.ndim
        pad[axis] = (n, n)
        b = np.moveaxis(np.pad(a, pad, mode="symmetric"), axis, 0)
        out = np.zeros_like(np.moveaxis(a, axis, 0))
        for i, q in enumerate(k):
            out += q * b[i:i + out.shape[0]]
        a = np.moveaxis(out, 0, axis)
    return a


def fill(a, known):
    """Replaces unknown pixels by a smooth continuation of the known ones (push-pull pyramid)."""
    known = np.asarray(known, np.float32)
    if min(a.shape[:2]) < 3 or known.min() >= 1:
        return np.where(known[..., None] > 0, a, (a * known[..., None]).sum((0, 1)) / max(known.sum(), 1e-6))
    h, w = a.shape[:2]
    pw, ph = w % 2, h % 2
    pa, pk = np.pad(a * known[..., None], ((0, ph), (0, pw), (0, 0))), np.pad(known, ((0, ph), (0, pw)))
    q = lambda m: m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]
    ks = q(pk)
    small = q(pa) / np.maximum(ks, 1e-6)[..., None]
    small = fill(small, np.minimum(ks, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    up = sample(small, np.stack([(xx - 0.5) / 2, (yy - 0.5) / 2], -1))
    return a * known[..., None] + up * (1 - known[..., None])


def polygon(shape, points):
    """Boolean mask of the inside of a polygon."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    inside = np.zeros(shape[:2], bool)
    p = np.asarray(points, float)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        if y0 != y1:
            inside ^= ((yy >= min(y0, y1)) & (yy < max(y0, y1)) & (xx < x0 + (yy - y0) * (x1 - x0) / (y1 - y0)))
    return inside


def stroke(shape, points, width):
    """Boolean mask of a polyline of the given width."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    best = np.full(shape[:2], 1e9)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(xx - x0 - t * dx, yy - y0 - t * dy))
    return best < width / 2


def spread(seed, allowed):
    """Grows a mask through all allowed pixels that touch it."""
    out = seed & allowed
    while True:
        grown = out.copy()
        for axis in (0, 1):                                   # sweep whole runs at once
            for flip in (1, -1):
                g, m = np.moveaxis(grown, axis, 0)[::flip], np.moveaxis(allowed, axis, 0)[::flip]
                for i in range(1, len(g)):
                    g[i] |= g[i - 1] & m[i]
        if (grown == out).all():
            return out
        out = grown


def foreground(a, holes=()):
    """Mask of the person: all that is not white page. `holes` are points of white enclosed by the drawing."""
    white = a[..., :3].min(2) > 0.93
    seed = np.zeros(white.shape, bool)
    seed[0], seed[-1], seed[:, 0], seed[:, -1] = True, True, True, True
    for x, y in holes:
        seed[y, x] = True
    middle = np.zeros(white.shape, bool)
    middle[600, 450] = True                                   # the name text does not touch the person
    return spread(middle, ~spread(seed, white))
