"""Inside the open mouths of the Steeped: worn teeth on both jaws, a dead tongue, and lime that drips from the palate."""
import numpy as np

import crust
from crust_pieces import drip_texture, spikes
from heads import smooth
from parts import Part, grid_faces, merge, tube


def teeth(head, upper, rng):
    """A row of separate, uneven teeth on an arc behind the lip. Some are missing."""
    middle, r = head.gape
    out = []
    side = 1 if upper else -1
    for i in range(-4, 5) if upper else range(-3, 4):
        if rng.random() < 0.13:
            continue
        a = (i + (0 if upper else 0.4)) * (0.30 if upper else 0.27)
        at = middle + (2 + 13.5 * np.cos(a) - 1.5, 18.5 * np.sin(a), side * (r[2] * np.sqrt(1 - (np.sin(a) * 0.80) ** 2) + 1.0))
        long, lean = rng.uniform(8.0, 10.5) * (1 - 0.05 * abs(i)), rng.normal(0, 0.09, 2)
        way = np.array((lean[0] - 0.05, lean[1], -side))
        path = np.stack([at + way * long * t for t in (-0.3, 0.2, 0.75, 1.0)])
        wide = (8.2 if abs(i) < 2 and upper else 6.4) * rng.uniform(0.85, 1.1)
        v, f, uv = tube(path, wide * np.array((0.72, 0.92, 1.0, 0.88)), 4.4 * np.array((1, 1, 0.8, 0.5)), up=(np.cos(a), np.sin(a), 0), sides=6)
        out.append((head.world(v), f, np.stack([uv[:, 0], uv[:, 1]], 1)))
    t = np.linspace(0, 1, 32)[:, None, None]
    grain = rng.random((32, 16, 1))
    enamel = np.array((0.20, 0.17, 0.14)) + (np.array((0.66, 0.61, 0.47)) - np.array((0.20, 0.17, 0.14))) * smooth(0.10, 0.75, t)
    part = Part("teeth", *merge(out), np.clip(enamel * (0.82 + 0.3 * grain), 0, 1))
    part.weights = {"head" if upper else "jaw": np.ones(len(part.v))}
    return part


def tongue(head):
    """Swollen, grey, and chalky along its middle; it lies in the lower jaw."""
    middle, r = head.gape
    t = np.linspace(0, 1, 8)
    path = middle + np.stack([-34 + 44 * t, 2.5 * np.sin(t * 3), -r[2] + 7 + 5 * np.sin(t * np.pi * 0.8)], 1)
    v, f, uv = tube(path, 27 * np.array((0.8, 0.95, 1, 1, 0.97, 0.85, 0.6, 0.15)), 13 * np.array((1, 1, 1, 1, 0.95, 0.8, 0.55, 0.15)), sides=10)
    h, w = 64, 48
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5) / [[[h]], [[w]]]
    top = np.sin(xx * 2 * np.pi)
    c = np.array((0.30, 0.25, 0.28)) * (0.55 + 0.45 * yy)[..., None]
    lime = smooth(0.55, 0.95, top + 0.18 * np.sin(yy * 37) * np.sin(xx * 51)) * 0.75
    c = c + (crust.BONE * (0.35 + 0.6 * yy)[..., None] - c) * lime[..., None]
    part = Part("tongue", head.world(v), f, uv, np.clip(c, 0, 1))
    part.weights = {"jaw": np.ones(len(part.v))}
    return part


def palate(head, rng):
    """Small stalactites from the upper jaw, and one thread that has nearly grown the mouth shut."""
    middle, r = head.gape
    y = np.array((-17.0, -14.5, 9.0, 16.0, 18.0)) + rng.normal(0, 1.0, 5)
    long = np.array((8.0, 13.0, 34.0, 12.0, 7.0)) * rng.uniform(0.85, 1.0, 5)
    at = middle + np.stack([13 - 0.02 * y ** 2, y, r[2] * np.sqrt(1 - (y / 23) ** 2) + 2], 1)
    v, f, uv, _ = spikes(at, np.tile((0.0, 0.0, -1.0), (5, 1)), long, 0.8 + 0.018 * long, rng)
    part = Part("threads", head.world(v), f, uv, drip_texture())
    part.weights = {"head": np.ones(len(part.v))}
    return part


def build(head):
    rng = np.random.default_rng(head.seed)
    return [teeth(head, True, rng), teeth(head, False, rng), tongue(head), palate(head, rng)]
