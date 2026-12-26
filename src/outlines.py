"""The outlines of the anchor drawings, as points with outward normals, and how far a surface is from them."""
import functools
import pathlib

import numpy as np

import images
from faces import SCALE, smooth

ANCHORS = pathlib.Path(__file__).parent.parent / "anchors"
HOLES = {("christoph", "three_quarter"): [(295, 460)], ("christoph", "side"): [(234, 430)]}   # page seen through lenses

# Boxes (x0, y0, x1, y1) in which the outline is not the head's: ears, glasses, shoulders. Everything below LOW too.
NOT_HEAD = {
    ("christoph", "front"): [(280, 398, 336, 750), (652, 408, 700, 570), (560, 690, 1024, 1024)],
    ("christoph", "three_quarter"): [(260, 405, 330, 500), (688, 400, 760, 575), (670, 640, 1024, 1024)],
    ("christoph", "side"): [(215, 380, 262, 492), (390, 725, 500, 1024), (640, 730, 1024, 1024)],
    ("jhon", "front"): [(270, 445, 334, 630), (684, 420, 740, 605)],
    ("jhon", "three_quarter"): [(700, 420, 770, 612), (268, 444, 290, 492)],
    ("jhon", "side"): [(238, 440, 262, 480), (395, 770, 500, 1024), (640, 750, 1024, 1024)],
}
LOW = {("christoph", "front"): 748, ("christoph", "three_quarter"): 752, ("christoph", "side"): 800,
       ("jhon", "front"): 762, ("jhon", "three_quarter"): 765, ("jhon", "side"): 820}


CHIN = {"christoph": 9, "jhon": -5}                          # pixels by which the side anchor's chin moves towards the front one
# Pixels by which crowns move up: the side anchor's is lower than the others, and blurring takes the tips off the short hair.
TOP = {"christoph": {"front": 3.2, "three_quarter": 2, "side": 6}}
HAIR = {"front": lambda x, y: y < 455, "three_quarter": lambda x, y: (y < 292) | ((x > 650) & (y < 645)),      # Jhon's
        "side": lambda x, y: (y < 286) | ((x > 600) & (y < 652))}


def person_mask(person, view):
    a = images.load(ANCHORS / f"{person}_{view}.png")[..., :3]
    return a, images.foreground(a, HOLES.get((person, view), ()))


@functools.cache
def outline(person, view, soft=4.0, gap=6.0):
    """Points on the outline about `gap` pixels apart, and their outward normals. A larger `soft` leaves out loose hairs."""
    mask = person_mask(person, view)[1]
    m = images.blur(mask.astype(np.float32)[..., None], soft)[..., 0]
    gy, gx = np.gradient(m)
    y, x = np.nonzero((np.abs(m - 0.5) < 0.12) & (np.arange(len(m))[:, None] < LOW[person, view]))
    g = np.stack([gx[y, x], gy[y, x]], 1)
    size = np.linalg.norm(g, axis=1, keepdims=True)
    keep = size[:, 0] > 0.02
    p, n = np.stack([x, y], 1)[keep], -(g / np.maximum(size, 1e-9))[keep]
    p = p + n * ((m[y, x][keep] - 0.5) / size[keep, 0])[:, None]
    for x0, y0, x1, y1 in NOT_HEAD[person, view]:
        out = (p[:, 0] < x0) | (p[:, 0] > x1) | (p[:, 1] < y0) | (p[:, 1] > y1)
        p, n = p[out], n[out]
    chosen, free = [], np.ones(len(p), bool)
    for i in range(len(p)):
        if free[i]:
            chosen.append(i)
            free &= ((p - p[i]) ** 2).sum(1) > gap * gap
    return p[chosen], n[chosen]


def reach(uv, p, n, slab=5.0, limit=60.0):
    """For each outline point: the surface point that sticks out furthest near it, and by how many pixels."""
    best, gap = np.zeros(len(p), int), np.full(len(p), np.nan)
    for i in range(len(p)):
        d = uv - p[i]
        out = d @ n[i]
        near = np.flatnonzero((np.abs(d[:, 0] * n[i, 1] - d[:, 1] * n[i, 0]) < slab) & (np.abs(out) < limit))
        if len(near):
            best[i] = near[np.argmax(out[near])]
            gap[i] = out[best[i]]
    return best, gap


def targets(person, view, hair, soft):
    """The part of an outline that a surface must meet. Jhon's skull lies under his hair: 14 mm at the top, 5 at the sides."""
    p, n = outline(person, view, soft)
    if view == "side":                                        # the drawings differ by up to a centimetre: meet half way
        drop = CHIN[person] * (smooth(390, 290, p[:, 0]) if person == "christoph" else 1)      # only the tip, not the jaw
        p = p + np.outer(smooth(690, 725, p[:, 1]) * (p[:, 0] < 430) * drop, (0, 1))
    if person != "jhon":
        rise = TOP[person][view] * smooth(360, 180, p[:, 1]) if view == "side" else TOP[person][view] * smooth(200, 165, p[:, 1])
        p = p - np.outer(rise, (0, 1))
        return p, n
    covered = HAIR[view](*p.T)
    if hair:                                                  # the locks add their own height
        return (p - n * 0.0045 * SCALE[person])[covered], n[covered]
    forelock = {"front": np.zeros(len(p), bool), "three_quarter": p[:, 0] < 440, "side": p[:, 0] < 430}[view]
    depth = np.where(covered, 0.005 + 0.009 * np.clip(-n[:, 1], 0, 1) ** 2, 0) * SCALE[person]
    keep = ~(covered & forelock)
    return (p - n * depth[:, None])[keep], n[keep]
