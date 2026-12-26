"""Olivia's body as distance shapes: long trunk, short bowed legs with big paws, neck, head and tail; the lower jaw by itself."""
import numpy as np

import sdf
from olivia_rig import EYE, HEAD, HEAD_SIZE, TAIL_END
from sdf import blend, capsule, carve, ellipsoid

TRUNK = [  # x, height of the middle, half depth, half width
    (-0.268, 0.184, 0.018, 0.018), (-0.252, 0.182, 0.043, 0.040), (-0.215, 0.178, 0.061, 0.058), (-0.165, 0.175, 0.064, 0.062),
    (-0.085, 0.174, 0.059, 0.058), (0.010, 0.167, 0.068, 0.065), (0.095, 0.159, 0.078, 0.071), (0.165, 0.158, 0.081, 0.067),
    (0.212, 0.165, 0.066, 0.053), (0.240, 0.171, 0.040, 0.034), (0.252, 0.174, 0.018, 0.018)]
NECK = np.array((0.182, 0, 0.194)), np.array((0.276, 0, 0.338))
# In the head's space:
EYE = np.array(EYE)
EYE_R = 0.0155
LOOK = np.array((0.86, 0.505, 0.05)) / np.linalg.norm((0.86, 0.505, 0.05))        # where the left eye points
NOSE = np.array((0.1690, 0, -0.0010))


def half(p):
    """Folds the right side on to the left."""
    return np.stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]], 1)


def in_head(p):
    """From the model to the head's space."""
    return (p - HEAD) / HEAD_SIZE


def trunk(p):
    lying = np.stack([p[:, 2], p[:, 1], p[:, 0]], 1)                             # sdf.stack builds upwards; she is long
    return sdf.stack(lying, TRUNK, 2.15)


def paw(q, at, yaw, size):
    """A round paw with four toes; `at` is the middle of its sole on the floor."""
    q = sdf.turn(q, at, (0, 0, 1), yaw)
    s, on = size, lambda x, y, z: at + np.array((x, y, z)) * size
    d = blend(ellipsoid(q, on(-0.004, 0, 0.015), np.array((0.023, 0.0205, 0.0165)) * s), ellipsoid(q, on(0.010, 0, 0.012), np.array((0.021, 0.0215, 0.012)) * s), 0.008)
    for y, x in ((-0.0148, 0.020), (-0.0052, 0.0262), (0.0052, 0.0262), (0.0148, 0.020)):
        d = blend(d, ellipsoid(q, on(x, y, 0.0092), np.array((0.0110, 0.0064, 0.0090)) * s), 0.0032)
    return d


def front_leg(q, rig):
    shoulder, elbow, wrist = rig.at("arm_l"), rig.at("fore_l"), rig.at("foot_l")
    d = ellipsoid(q, np.array((0.160, 0.046, 0.147)), (0.045, 0.026, 0.056))
    d = blend(d, capsule(q, shoulder + (elbow - shoulder) * 0.6, elbow, 0.030, 0.0250), 0.022)
    d = blend(d, capsule(q, elbow + (0.004, 0, 0), wrist, 0.0245, 0.0185), 0.014)
    d = blend(d, capsule(q, wrist, wrist + (0.006, 0.001, -0.020), 0.0188, 0.0180), 0.010)
    return blend(d, paw(q, np.array((wrist[0] + 0.010, wrist[1] + 0.001, 0)), 10, 1.12), 0.010)


def hind_leg(q, rig):
    hip, knee, hock, ball = (rig.at(n + "_l") for n in ("thigh", "shin", "hock", "hind"))
    d = ellipsoid(sdf.turn(q, hip, (0, 1, 0), -14), hip + (0.006, 0.000, -0.024), (0.052, 0.027, 0.060))
    d = blend(d, capsule(q, hip + (knee - hip) * 0.6, knee + (-0.008, 0, 0), 0.036, 0.0275), 0.022)
    d = blend(d, capsule(q, knee + (-0.010, 0, -0.002), hock, 0.0265, 0.0145), 0.016)
    d = blend(d, capsule(q, hock + (0.001, 0, 0.002), ball + (0, 0, 0.008), 0.0145, 0.0158), 0.008)
    return blend(d, paw(q, np.array((ball[0] + 0.004, ball[1], 0)), 6, 1.06), 0.009)


def nose(q):
    return ellipsoid(q, NOSE, (0.0110, 0.0135, 0.0102))


def head(p):
    """Skull, snout and nose, without the lower jaw and the ears."""
    q = half(in_head(p))
    at = lambda *c: np.array(c)
    skull = ellipsoid(q, at(0.030, 0, 0.0235), (0.056, 0.0480, 0.0460))
    cheek = ellipsoid(q, at(0.045, 0.0265, -0.001), (0.035, 0.0205, 0.0245))
    snout = capsule(q * (1, 1.04, 1), at(0.076, 0, 0.0095), at(0.1535, 0, -0.0040), 0.0295, 0.0180)
    lips = capsule(q, at(0.092, 0.0145, -0.0085), at(0.1500, 0.0078, -0.0135), 0.0125, 0.0116)
    brow = ellipsoid(q, at(0.0600, 0.0215, 0.0540), (0.016, 0.0140, 0.0070))
    d = blend(blend(skull, cheek, 0.018), blend(snout, lips, 0.007), 0.017)
    d = blend(d, brow, 0.012)
    d = blend(d, nose(q), 0.0025)
    d = carve(d, ellipsoid(q, NOSE + (0.0085, 0.0068, -0.0012), (0.0040, 0.0026, 0.0024)), 0.0014)               # nostrils
    d = carve(d, capsule(q, NOSE + (0.0105, 0, -0.004), NOSE + (0.0045, 0, -0.018), 0.0007), 0.0012)
    return carve(d, sdf.norm(q - EYE) - EYE_R * 1.02, 0.0030) * HEAD_SIZE


def tail(p, rig):
    line = [rig.at(f"tail{k}") for k in range(1, 5)] + [TAIL_END]
    line[0] = line[0] + (0.018, 0, -0.002)
    thick = (0.0200, 0.0135, 0.0110, 0.0085, 0.0050)
    d = capsule(p, line[0], line[1], thick[0], thick[1])
    for k in range(1, 4):
        d = blend(d, capsule(p, line[k], line[k + 1], thick[k], thick[k + 1]), 0.004)
    return d


def neck(p):
    d = capsule(p * (1, 1.05, 1), NECK[0], NECK[1], 0.0570, 0.0385)
    return blend(d, capsule(p, np.array((0.224, 0, 0.184)), np.array((0.266, 0, 0.300)), 0.040, 0.028), 0.02)   # throat


def body(rig):
    def f(p):
        q = half(p)
        d = blend(trunk(p), neck(p), 0.045)
        d = blend(d, front_leg(q, rig), 0.020)
        d = blend(d, hind_leg(q, rig), 0.024)
        d = blend(d, tail(p, rig), 0.012)
        return np.maximum(blend(d, head(p), 0.020), 0.0006 - p[:, 2])              # flat soles
    return sdf.remember(f)


def jaw(p):
    """Closed shape that sits in the snout from below; its flat top is the floor of the mouth."""
    q = half(in_head(p))
    d = capsule(q * (1, 1.02, 1), np.array((0.064, 0, -0.0100)), np.array((0.1475, 0, -0.0170)), 0.0220, 0.0116)
    roof = -0.0110 - 0.055 * (q[:, 0] - 0.064) + 0.10 * q[:, 1]
    return -blend(-d, -(q[:, 2] - roof), 0.003) * HEAD_SIZE
