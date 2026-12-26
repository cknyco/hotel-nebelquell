"""Hands of the Steeped and Herr Glocke: the shared hand shape with drowned skin, dark nails and limescale."""
import numpy as np

import crust
import hands

MOVED = ("thumb1_", "thumb2_", "index1_", "index2_", "fingers1_", "fingers2_")


def enlarge(rig, size):
    """Moves the finger bones outwards, so that they bend a hand of another size at its own joints."""
    for name in [n + t for n in MOVED for t in "lr"] + ["grip_r"]:
        i, wrist = rig.names.index(name), rig.at("hand_" + name[-1])
        rig.pos[i] = wrist + (rig.pos[i] - wrist) * size


def texels(hand, side, size=(192, 128)):
    """Surface points of the picture that hands.py paints for one side (-1 back, 1 palm)."""
    h, w = size
    yy, xx = np.mgrid[0:h, 0:w]
    a, b = (yy + 0.5) / h * 0.24 - 0.05, 0.075 - (xx + 0.5) / w * 0.125
    p = hand.o + hand.s * (a.reshape(-1, 1) * hand.u + b.reshape(-1, 1) * hand.x + side * 0.05 * hand.n)
    for _ in range(20):
        p = p - side * hand.n * np.clip(hand.shape(p), 0, 0.02 * hand.s)[:, None]
    return p


def growth(rig, size, seed, strength):
    """Scale over the back of the hand and the knuckles; both hands have the same."""
    hand = hands.Hand(rig, size)
    s = hand.s
    return crust.Growth([(hand.at(-0.02, 0, -0.03), hand.at(0.09, 0, -0.03), 0.075 * s, strength),
                         (hand.at(0.10, 0.02, -0.01), hand.at(0.16, 0.01, 0.0), 0.040 * s, strength * 0.7)], seed)


def build(rig, size, seed, strength, target=800, tone=1.0):
    """Four parts as hands.build() gives them: back left, back right, palm left, palm right."""
    parts = hands.build(rig, crust.SKIN * tone, size, target, 0.15)
    hand, scale = hands.Hand(rig, size), growth(rig, size, seed, strength)
    for side, pair in ((-1, parts[:2]), (1, parts[2:])):
        p = texels(hand, side)
        shade = pair[0].tex.reshape(-1, 3).mean(1, keepdims=True) / (crust.SKIN * tone).mean()
        skin = crust.drowned_skin(p, seed + 40, tone) * shade ** 1.25
        cold = np.clip(((p - hand.o) @ hand.u / hand.s - 0.11) / 0.06, 0, 1)[:, None]          # fingertips gone dark
        skin = skin * (1 - 0.55 * cold)
        tex = scale.paint(skin, p).reshape(pair[0].tex.shape)
        for q, m in zip(pair, (1, -1)):
            flip = np.array([1, m, 1.0])
            at = q.v * flip
            q.v = q.v + q.n * scale.height(at, scale.amount(at))[:, None]
            q.tex = tex
    return parts


def mirrored(growth_):
    """The same scale for both hands: the right one is a mirror image of the left."""
    class Both(crust.Growth):
        def amount(self, p):
            return super().amount(p * [1, 0, 1] + np.abs(p) * [0, 1, 0])
    return Both(growth_.sources, growth_.seed)
