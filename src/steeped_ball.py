"""The fourth of the Steeped: a guest of the masked ball of 1962, in tails, stiff with crust, with a half mask of plaster on a gaunt face.

He joins the other three in steeped.py; foes.py builds him. The mask is thin enough to have grown on: it never comes off.
"""
import numpy as np

import anims_steeped
import body
import crust
import foe_lining
import masked_paper
import sdf
import steeped
import steeped_head
from clothes import Man, both, cloth, wrinkles
from heads import smooth
from outfits import boot_colour, rgb, ring
from sdf import blend, capsule, carve, ellipsoid, turn, value_noise

NAME = "steeped_d"
TAILS, LAPEL, LINEN, PIQUE = rgb(0.115, 0.110, 0.130), rgb(0.150, 0.150, 0.175), rgb(0.70, 0.68, 0.60), rgb(0.66, 0.63, 0.54)
IVORY = rgb(0.80, 0.76, 0.66)

steeped.HEIGHT[NAME], steeped.WIDE[NAME], steeped.SEED[NAME] = 1.84, 0.93, 100
steeped_head.FACES[NAME] = dict(lean=1.35, bulk=-3.0, gape=0.85, slide=4.0, droop=1.0, nose=0.9, hair=((0.16, 0.14, 0.12), 40, 0.060))
# He holds himself straight, as he was taught, and that is what is wrong with him
anims_steeped.KIND[NAME] = dict(stoop=7, tilt=-6, head=(8, 6, -17), shrug=((0, 4), (6, 0)), left=(0.40, 0.10, -0.58), right=(0.16, 0.16, -0.95), bend=(16, 24),
                                knee=(0.05, 0.05), toes=(10, 14), duty=0.70, drag=0.76, lift=0.022, sway=0.028, height=-0.024, width=0.00, prone=False)


def tails(rig):
    """Black tailcoat, white waistcoat and bow tie, everything he owned that was good."""
    m = Man(rig, steeped.WIDE[NAME])
    s = m.s
    waist, hem = 1.03 * s, 0.50 * s
    skirt = crust.remember(lambda p: steeped.hanging(p, waist, hem, (0.120 * s, 0.172 * s), (0.030 * s, 0.010 * s), 8, 4, 0.03 * s, 0.022))
    opening = lambda p: np.where(p[:, 0] > 0, 0.052 * s + 0.20 * np.maximum(p[:, 2] - 1.10 * s, 0) - np.abs(p[:, 1]), -1.0)            # it does not close in front

    def shirt(p):
        d = blend(m.torso(p, 0.007), m.sleeve(p, 0.004, 1.02, 0.05 * s, 102), 0.035)
        collar = ring(p, 1.45 * s, 1.545 * s, (0.074 * s, 0.072 * s), (0.068 * s, 0.066 * s), -0.012 * s)
        q = both(p)
        bow = blend(ellipsoid(q, np.array((0.076, 0.034, 1.468)) * s, np.array((0.010, 0.030, 0.019)) * s), ellipsoid(q, np.array((0.080, 0, 1.468)) * s, np.array((0.011, 0.010, 0.012)) * s), 0.006)
        return np.minimum(np.minimum(np.maximum(d, 0.96 * s - p[:, 2]), collar), bow)

    def coat(p):
        z = p[:, 2]
        d = np.maximum(blend(m.torso(p, 0.017), m.sleeve(p, 0.013, 0.96, 0, 103), 0.035), 1.00 * s - z)
        d = d - 0.007 * wrinkles(p, (0.15, 0.3, 0.94), 0.045, 2.2, 104)
        v = opening(p)
        neck = ring(p, 1.42 * s, 1.60 * s, (0.086 * s, 0.084 * s), (0.086 * s, 0.086 * s), -0.016 * s)
        d = np.maximum(np.maximum(d, -neck), v) - 0.006 * np.exp(-((v + 0.022) / 0.018) ** 2) * (p[:, 0] > 0) * smooth(1.10 * s, 1.16 * s, z)
        behind = 0.060 * s - 0.30 * (waist - z) + 0.012 * value_noise(p, 0.05, 105)                                       # cut away towards the back
        split = np.where((p[:, 0] < 0) & (z < 0.90 * s), 0.010 * s + 0.03 * (0.90 * s - z) - np.abs(p[:, 1] + 0.006), -1.0)
        low = np.maximum(np.maximum(skirt(p)[0], z - waist - 0.02), np.maximum(p[:, 0] - behind, split))
        return blend(d, low, 0.020)

    layers = {"shirt": shirt, "coat": coat, "trousers": lambda p: m.legs(p) - 0.004 * wrinkles(p, (0.1, 0.1, 1), 0.055, 2.0, 106),
              "boot": lambda p: m.boots(p)[0] + 0.003, "sole": lambda p: m.boots(p)[1] + 0.003}

    def colour(name, p, n, limb, t, g):
        z = p[:, 2]
        if name == "coat":
            c = crust.creased(crust.soaked(cloth(TAILS, p, 107, 0.06), p, 108, 0.5, 1.2), p, 109)
            v = opening(p)
            lapel = smooth(-0.044, -0.036, v) * (p[:, 0] > 0.02) * smooth(1.10 * s, 1.14 * s, z)
            c = c + (LAPEL * (0.7 + 0.7 * smooth(0.2, 0.9, n[:, 2] + 0.5))[:, None] - c) * (0.8 * lapel)[:, None]
            return c * np.where(z < waist - 0.02, 0.62 + 0.62 * np.clip(skirt(p)[1], 0, 1), 1.0)[:, None]
        if name == "shirt":
            front = (p[:, 0] > 0) & (np.abs(p[:, 1]) < 0.11) & (limb == "torso")
            vest = front & (z < 1.19 * s + 0.9 * np.abs(p[:, 1]))
            c = np.where(vest[:, None], cloth(PIQUE, p, 110, 0.05) * (0.92 + 0.10 * (np.sin(p[:, 1] * 900) * np.sin(z * 900) > 0))[:, None], cloth(LINEN, p, 111, 0.04))
            c = crust.creased(crust.soaked(c, p, 112, 0.7, 1.2), p, 113, 0.030, 0.22)
            near = np.hypot(p[:, 1], ((z / s - 1.02) / 0.052 % 1 - 0.5) * 0.052 * s)
            c = np.where((front & (z > 1.03 * s) & (z < 1.42 * s) & (near < 0.0062))[:, None], 0.20 * (1.3 - near / 0.0062)[:, None], c)
            edge = np.exp(-((z - 1.19 * s - 0.9 * np.abs(p[:, 1])) / 0.003) ** 2) * front
            return c * (1 - 0.45 * edge)[:, None]
        if name == "trousers":
            side = np.exp(-((np.abs(p[:, 1]) - 0.165 * s) / 0.010) ** 2) * (np.abs(p[:, 0]) < 0.03)                       # a satin stripe
            return crust.creased(crust.soaked(cloth(TAILS * 1.05, p, 114, 0.07), p, 115, 0.1, 0.9), p, 116, 0.045, 0.30) * (1 + 0.5 * side)[:, None]
        return crust.soaked(boot_colour(name, p, s, m, rgb(0.085, 0.080, 0.085)), p, 117)
    r, l = m.shoulder * [1, -1, 1], m.shoulder
    sources = [((-0.05, -0.04, 1.51 * s), r + (0, -0.01, 0.045), 0.120, 0.95), ((-0.05, 0.05, 1.50 * s), l + (0, 0, 0.03), 0.085, 0.75), (l, m.elbow, 0.080, 0.62),
               ((-0.11, 0.02, 1.42 * s), (-0.13, -0.02, 1.12 * s), 0.110, 0.72), ((-0.13, 0.08, hem), (-0.13, -0.08, hem), 0.110, 0.80), ((0.10, 0.06, 1.42 * s), (0.12, 0.08, 1.20 * s), 0.055, 0.62),
               (m.wrist, m.wrist + (0, 0, 0.05), 0.060, 0.70), (m.knee + (0.03, 0, -0.10), m.ankle, 0.070, 0.60), (m.ankle * [1, -1, 0.2], m.ankle * [1, -1, 0.2] + (0.1, 0, 0), 0.090, 0.80),
               (m.ankle * [1, 1, 0.2], m.ankle * [1, 1, 0.2] + (0.08, 0, 0), 0.070, 0.70)]
    return steeped.Outfit(m, layers, colour, sources, {"coat": 0.008}, ("coat",), waist, hem - 0.04 * s)


steeped.KINDS[NAME] = tails


def half_mask(rig):
    """From the brow to the nose, drawn out to the temples; the eyes behind it are still open."""
    head = steeped_head.Head(NAME, np.array((0.012, 0, steeped.HEIGHT[NAME] - 0.125)))
    eye = steeped_head.EYE

    def shape(p):
        q = both(head.local(p))
        d = blend(ellipsoid(q, (-10, 0, 26), (88, 69, 82)), ellipsoid(q, (28, 0, -28), (54, 52, 74)), 22)
        d = blend(d, capsule(q, (76, 6, 16), (64, 46, 11), 10, 9), 10)
        d = blend(d, capsule(q, (80, 0, 8), (99, 0, -28), 9.5, 10), 8)
        shell = np.maximum(d - 8.5, 3.5 - d)
        high = 34 + 0.30 * np.maximum(q[:, 1] - 30, 0) + 5 * np.exp(-(q[:, 1] / 12) ** 2)
        low = -24 + 0.42 * np.maximum(q[:, 1] - 34, 0) - 14 * np.exp(-(q[:, 1] / 15) ** 2)
        cut = np.maximum(np.maximum(q[:, 2] - high, low - q[:, 2]) * 0.9, 12 - q[:, 0])
        hole = ellipsoid(turn(q, eye, (1, 0, 0), 14), eye + (10, 0, 0), (40, 17.5, 9.5))
        return carve(np.maximum(shell, cut), hole, 2.0), hole

    def colour(_name, p, n, *_):
        q0 = head.local(p)
        hole = shape(p)[1]
        c = masked_paper.aged(np.tile(IVORY, (len(p), 1)) * (1 + 0.05 * value_noise(q0, 24.0, 3))[:, None], q0, n)
        edge = np.maximum(smooth(3.6, 1.6, np.abs(hole - 1.5)), 0)
        c = c + (masked_paper.GOLD * 0.7 - c) * (0.75 * edge * smooth(-0.4, 0.2, value_noise(q0, 8.0, 5)))[:, None]
        return head.scale.paint(c * (1 - 0.35 * smooth(40, 20, q0[:, 0]))[:, None], p)
    layers = {"mask": lambda p: shape(p)[0] / 1000 - np.minimum(head.scale.height(p, head.scale.amount(p)), 0.002)}
    limbs = [body.Limb("face", head.world((0, 0, -46)), head.world((0, 0, 62)), (1, 0, 0), (224, 128))]
    parts, *_ = body.build(layers, colour, limbs, lambda p: np.zeros(len(p), int), head.world((0, -84, -52)), head.world((126, 84, 66)), 0.0018, 1100, loose=0.004)
    foe_lining.bake(parts, layers, colour)
    for part in parts:
        part.weights = {"head": np.ones(len(part.v))}
    return parts


def mesh(name, stance):
    rig, parts = steeped.mesh(name, stance)
    return rig, parts + half_mask(rig)
