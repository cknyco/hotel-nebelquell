"""Christoph's glasses: black upper rim, end pieces and arms, thin wire below. Data in millimetres."""
import numpy as np

from faces import smooth
from parts import Part, flat, merge, mirrored, tube


def glasses():
    a = np.radians(np.linspace(0, 360, 49)[:-1])
    n = np.where(np.sin(a) > 0, 7.0, 4.2)                     # boxier at the top, rounder below
    r = (np.abs(np.cos(a)) ** n + np.abs(np.sin(a)) ** n) ** (-1 / n)
    y, z = 34.2 + 25.2 * r * np.cos(a), -4.8 + 13.4 * r * np.sin(a)
    z += np.where(z > 0, 1.2 * np.sin((y - 8) / 52 * np.pi), 0)
    y -= smooth(0.2, -0.9, np.cos(a)) * 0.16 * (z - 8)        # the inner edges lean outwards below, beside the nose
    x = 24.2 - 16.5 * ((y - 8.6) / 51).clip(0) ** 1.5
    ring = np.stack([x, y, z], 1) / 1000
    heavy, black = smooth(0.25, 0.75, np.sin(a)), np.sin(a) > 0.05            # broad along the top, black a little further
    lens = tube(ring, (1.1 + 0.5 * black + 1.5 * heavy) / 1000, (1.1 + 1.0 * heavy) / 1000, up=(1, 0, 0), sides=6, closed=True)
    # sweep's "up" is forward here, so width lies in the lens plane and height is the depth of the rim
    lens = (lens[0], lens[1], np.stack([np.repeat(np.where(black, 0.25, 0.75), 6), 0 * lens[2][:, 0] + 0.5], 1))
    part = lambda u, path, *size, sides=4: (lambda t: (t[0], t[1], np.full((len(t[0]), 2), [u, 0.5])))(
        tube(np.array(path) / 1000, *size, sides=sides))
    end = part(0.25, [[10.8, 55.4, 7.6], [9.0, 59.2, 7.7], [4.5, 61.6, 7.8], [-2, 62.7, 7.9]],
               [0.0024, 0.0028, 0.0026, 0.0022], [0.0046, 0.0054, 0.0054, 0.0050])
    arm = part(0.25, [[-2, 62.7, 7.9], [-25, 66.4, 7.6], [-55, 72.4, 6.9], [-80, 76.0, 5.6], [-96, 75.6, 1.5], [-105, 74.0, -8]],
               [0.0022, 0.0020, 0.0020, 0.0020, 0.0022, 0.0022], [0.0050, 0.0050, 0.0048, 0.0044, 0.0040, 0.0034])
    bridge = part(0.25, [[24.8, -11.0, 6.0], [28.6, -5.6, 5.8], [30.2, 0, 5.7], [28.6, 5.6, 5.8], [24.8, 11.0, 6.0]], 0.0024, 0.0034)
    half = [lens, end, arm]
    v, f, uv = merge([flat(*p) for p in half + [mirrored(*p) for p in half] + [bridge]])
    tex = np.zeros((8, 16, 3)) + 0.055
    tex[:, 8:] = (0.15, 0.14, 0.14)
    return Part("glasses", v, f, uv, tex)
