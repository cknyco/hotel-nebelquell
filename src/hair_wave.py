"""How Jhon's hair flows: soft waves as relief for the hair's surface, and fine strands for its texture."""
import numpy as np

from faces import smooth
from sdf import value_noise


def fields(p, n):
    """Three ways the hair runs, each as (share, across, along) in metres: back and to his left over the top, back and
    down at the sides, straight down at the back."""
    top = smooth(0.10, 0.60, n[:, 2] + 0.7 * np.clip(n[:, 0], 0, 1))
    back = smooth(0.35, 0.80, -n[:, 0]) * (1 - top)
    side = 1 - top - back
    x, y, z = p.T
    return [(top, 0.55 * x + 0.835 * y, 0.835 * x - 0.55 * y), (side, 0.55 * x + 0.835 * z, 0.835 * x - 0.55 * z), (back, y, z)]


def bent(p, across, along, k):
    """The flow lines run in gentle curves."""
    return across + 0.0055 * np.sin(along / 0.013 + 2.0 * value_noise(p, 0.09, 5 + k)) + 0.003 * value_noise(p, 0.06, 9 + k)


def relief(p, n):
    """Height of the waves, about -1 to 1: broad round strands with a few smaller ones between them."""
    out = 0
    for k, (share, across, along) in enumerate(fields(p, n)):
        q = bent(p, across, along, k)
        out = out + share * (1.0, 0.45, 0.6)[k] * (0.75 * np.sin(q / 0.0235 * 2 * np.pi) + 0.25 * np.sin(q / 0.0110 * 2 * np.pi + 2))
    return out


def strands(p, n):
    """Tone of single hairs, about -1 to 1, drawn out along the flow."""
    out = 0
    for k, (share, across, along) in enumerate(fields(p, n)):
        q = np.stack([bent(p, across, along, k) / 0.0011, along / 0.022, np.full(len(p), 7.0 * k)], 1)
        out = out + share * (0.6 * value_noise(q, 1.0, 21) + 0.4 * value_noise(q * [0.45, 1, 1], 1.0, 22))
    return out
