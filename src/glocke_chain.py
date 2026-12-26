"""Herr Glocke's chain: wound round his right forearm, held in the fist, with the great bronze plug of the pool at its end."""
import numpy as np

import images
from glocke_bell import IRON
from parts import Part, grid_faces, merge, tube
from rig import unit

LINKS, LINK = 6, 0.150                                        # chain bones and their length in metres
PITCH = LINK / 3                                              # three links to a bone
TURNS = 2.4


def link(c, along, across):
    """One oval link round c."""
    a = np.arange(9) / 9 * 2 * np.pi
    loop = c + np.cos(a)[:, None] * across * 0.0225 + np.sin(a)[:, None] * along * 0.0375
    return tube(loop, 0.0135, 0.0135, up=np.cross(across, along), sides=4, closed=True)


def plug(top):
    """Turned bronze plug with a ring, 20 cm across."""
    prof = np.array([(0, 0.012), (0.020, 0.010), (0.025, -0.015), (0.070, -0.026), (0.092, -0.038), (0.098, -0.060), (0.076, -0.104),
                     (0.066, -0.110), (0, -0.110)])
    a = np.arange(16) / 16 * 2 * np.pi
    v = np.stack([np.cos(a)[None] * prof[:, :1], np.sin(a)[None] * prof[:, :1], prof[:, 1:] * np.ones(16)], -1).reshape(-1, 3) + top
    uv = np.stack([np.tile(np.arange(16) / 16, len(prof)), np.repeat(np.linspace(0, 1, len(prof)), 16)], 1)
    return v, grid_faces(len(prof), 16, wrap=True), uv


def outwards(piece, middle):
    v, f, uv = piece
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return (v, f[:, ::-1], uv) if ((v[f].mean(1) - middle) * n).sum() < 0 else piece


def wound(rig, arm):
    """Links round the forearm, lying on the surface `arm`."""
    a, b = rig.at("fore_r"), rig.at("hand_r")
    way = unit(b - a)
    x = unit(np.cross(way, (0, 1.0, 0)))
    y = np.cross(way, x)
    t = np.linspace(0, 1, 400)
    turn = t * TURNS * 2 * np.pi + 0.6
    ray = np.cos(turn)[:, None] * x + np.sin(turn)[:, None] * y
    axis = a + (b - a) * (0.93 - 0.55 * t)[:, None]
    r = np.full(400, 0.16)
    for _ in range(30):
        r -= arm(axis + ray * r[:, None]) * 0.8
    path = axis + ray * (r + 0.013)[:, None]
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    out = []
    for i in range(int(far[-1] / PITCH)):
        at = lambda d, what: np.array([np.interp(d, far, what[:, k]) for k in range(3)])
        c, up = at((i + 0.5) * PITCH, path), unit(at((i + 0.5) * PITCH, ray))
        along = unit(at((i + 0.9) * PITCH, path) - at((i + 0.1) * PITCH, path))
        side = np.cross(up, along)
        out.append(link(c, along, unit(side + up * (0.75 if i % 2 else -0.55))))
    return out


def build(rig, hand, arm):
    """Adds the bones chain1.. to the rig. Returns the hanging and the wound part."""
    way = unit(rig.at("hand_r") - rig.at("fore_r"))
    top = rig.at("hand_r") + (way * 0.098 + np.cross((1, 0, 0), way) * 0.030) * rig.scale * hand       # inside the closed fist
    for k in range(LINKS):
        rig.add(f"chain{k + 1}", f"chain{k}" if k else "hand_r", top + (0, 0, -LINK * k))
    pieces, bones = [], []
    for i in range(LINKS * 3):
        c = top + (0, 0, -(i + 0.5) * PITCH)
        pieces.append(link(c, np.array((0, 0, 1.0)), np.array((1.0, 0, 0)) if i % 2 else np.array((0, 1.0, 0))))
        bones += [i // 3] * len(pieces[-1][0])
    end = top + (0, 0, -LINKS * LINK)
    pieces.append(outwards(plug(end), end - (0, 0, 0.05)))
    bones = np.array(bones + [LINKS - 1] * len(pieces[-1][0]))
    grain = images.blur(np.random.default_rng(3).random((32, 64, 1)).astype(np.float32), 1.5)
    grain = (grain - grain.min()) / np.ptp(grain)
    iron = IRON * (0.55 + 1.15 * grain) + np.array((0.03, 0.10, 0.075)) * (grain > 0.62) + 0.22 * (grain > 0.86)
    hanging = Part("chain", *merge(pieces), np.clip(iron, 0, 1))
    hanging.weights = {f"chain{k + 1}": (bones == k).astype(float) for k in range(LINKS)}
    coil = Part("coil", *merge(wound(rig, arm)), hanging.tex)
    coil.weights = {"fore_r": np.ones(len(coil.v))}
    return [hanging, coil]
