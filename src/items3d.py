"""Item models (one file, one bone) and their inventory icons. Weapons: grip at the origin, muzzle along +x, up is +z.

Usage: python src/items3d.py [id ...]     writes web/assets/chars/items.* and web/assets/items/<id>.webp, all or the named ones
"""
import json
import pathlib
import sys

import numpy as np

import charfile
from heads import smooth
from parts import Part, merge, mirrored, tube
import masked_items
import provisions3d
from shapes3d import block, label, lathe, loop, material, plate, rod

ORDER = ["knife", "pistol", "shotgun", "flare_gun", "pistol_ammo", "shells", "flares", "bandage", "tonic", "freezer_key",
        "gallery_key",
         "treatment_key", "fuse", "flask", "station_key", "ring"] + list(provisions3d.MODELS) + list(masked_items.MODELS)
MODELS = provisions3d.MODELS | masked_items.MODELS | masked_items.THINGS

STEEL = material((0.52, 0.54, 0.56), 0.10, 0.05, 0.3, seed=1)
DARK = material((0.115, 0.120, 0.135), 0.16, 0.05, 0.35, seed=2)
WALNUT = material((0.34, 0.18, 0.09), 0.10, 0.28, seed=3)
BRASS = material((0.70, 0.52, 0.22), 0.12, 0.0, 0.4, seed=4)
COPPER = material((0.68, 0.36, 0.20), 0.14, 0.0, 0.5, seed=5)
CARD = material((0.56, 0.45, 0.30), 0.10, seed=6)
LINEN = material((0.87, 0.84, 0.76), 0.05, 0.05, seed=7)
GLASS = material((0.17, 0.095, 0.035), 0.25, seed=8)
CORK = material((0.60, 0.44, 0.26), 0.25, seed=9)
CERAMIC = material((0.88, 0.86, 0.80), 0.05, seed=10)
GOLD = material((0.93, 0.70, 0.28), 0.06, 0.0, 0.3, seed=11)
RED = material((0.62, 0.13, 0.09), 0.10, 0.08, seed=12)
ORANGE = material((0.80, 0.33, 0.08), 0.10, 0.0, 0.2, seed=13)
TEAL = material((0.13, 0.34, 0.36), 0.08, seed=14)
INK = (0.13, 0.13, 0.16)


def checked(tile):
    """Cross-cut pattern for grips."""
    yy, xx = np.mgrid[0:tile.shape[0], 0:tile.shape[1]]
    lines = np.minimum(np.abs((xx + yy) % 7 - 3), np.abs((xx - yy) % 7 - 3)) < 1
    return np.where(lines[..., None], tile * 0.62, tile)


def knife():
    blade = [(0.050, -0.007), (0.112, -0.008), (0.136, -0.003), (0.150, 0.0075), (0.128, 0.0095), (0.050, 0.0095)]
    handle = [(-0.052, -0.011), (-0.030, -0.0125), (0.010, -0.0105), (0.046, -0.0115), (0.052, -0.004), (0.052, 0.011), (0.020,
            0.0115), (-0.030, 0.013),
              (-0.050, 0.009), (-0.056, -0.001)]
    return [(STEEL, [plate(blade, 0.0026, 0.0011)]), (WALNUT, [plate(handle, 0.015, 0.003)]),
            (BRASS, [block((0.050, 0, 0), (0.010, 0.0165, 0.0235)), block((-0.050, 0, 0.001), (0.008, 0.0162, 0.018))]
             + [rod(0.0022, 0.0165, (x, 0.00825, 0), (0, -1, 0), 8) for x in (-0.028, 0.004, 0.030)])]


def pistol():
    grip = [(-0.032, 0.026), (0.016, 0.026), (0.014, 0.012), (0.004, -0.060), (0.000, -0.068), (-0.036, -0.066), (-0.040,
            -0.058), (-0.028, 0.000), (-0.040, 0.014)]
    wood = [(-0.026, 0.012), (0.008, 0.012), (0.000, -0.055), (-0.034, -0.053)]
    slide = [(-0.034, 0.028), (0.132, 0.028), (0.140, 0.034), (0.140, 0.050), (0.134, 0.056), (-0.030, 0.056), (-0.036, 0.050)]
    ribs = [block((-0.024 + 0.0055 * k, 0, 0.043), (0.0022, 0.0282, 0.020), 0.0004) for k in range(6)]
    guard = tube(np.array([(0.012, 0, 0.012), (0.020, 0, -0.012), (0.036, 0, -0.018), (0.052, 0, -0.010), (0.056, 0, 0.014)]),
            0.007, 0.0035, up=(0, 1, 0), sides=6)
    trigger = plate([(0.030, 0.018), (0.036, 0.018), (0.037, 0.004), (0.031, -0.007), (0.029, -0.006), (0.032, 0.004)], 0.006,
            0.001)
    return [(DARK, [plate(slide, 0.026, 0.003), plate(grip, 0.022, 0.003), block((0.060, 0, 0.022), (0.110, 0.020, 0.014)),
            guard] + ribs
             + [block((0.128, 0, 0.0585), (0.008, 0.003, 0.005), 0.0006), block((-0.026, 0, 0.0585), (0.006, 0.012, 0.005),
                     0.0006)]),
            (STEEL, [rod(0.0062, 0.030, (0.130, 0, 0.042), segs=14), trigger,
            plate([(-0.044, 0.046), (-0.036, 0.040), (-0.034, 0.050), (-0.042, 0.058)], 0.007, 0.001),
                     block((0.036, -0.0125, 0.046), (0.034, 0.002, 0.010), 0.0005)]),
            (checked(WALNUT), [plate(wood, 0.030, 0.004)]), (BRASS, [rod(0.003, 0.032, (-0.012, 0.016, -0.018), (0, -1, 0), 10)])]


def shotgun():
    stock = [(0.010, 0.020), (-0.020, 0.014), (-0.060, -0.006), (-0.130, -0.012), (-0.330, -0.008), (-0.338, -0.030), (-0.332,
            -0.128), (-0.310, -0.132), (-0.170, -0.072),
             (-0.090, -0.040), (-0.040, -0.034), (0.010, -0.016)]
    receiver = [(-0.010, -0.018), (0.110, -0.018), (0.132, 0.004), (0.132, 0.046), (0.030, 0.046), (0.000, 0.034), (-0.016,
            0.014)]
    fore = [(0.140, -0.006), (0.170, -0.018), (0.340, -0.012), (0.362, 0.000), (0.360, 0.014), (0.140, 0.016)]
    guard = tube(np.array([(0.012, 0, -0.016), (0.018, 0, -0.040), (0.045, 0, -0.046), (0.072, 0, -0.038), (0.080, 0, -0.016)]),
            0.010, 0.0035, up=(0, 1, 0), sides=6)
    trig = [plate([(x, -0.014), (x + 0.005, -0.014), (x + 0.004, -0.030), (x - 0.002, -0.036), (x - 0.003, -0.033)], 0.005,
            0.0008) for x in (0.036, 0.052)]
    hammer = [plate([(0.016, 0.030), (0.030, 0.030), (0.026, 0.050), (0.010, 0.060), (0.008, 0.054), (0.016, 0.046)], 0.007,
            0.001, "y", (0, y, 0)) for y in (-0.018, 0.018)]
    barrels = [rod(0.0118, 0.618, (0.132, y, 0.030), segs=16) for y in (-0.0122, 0.0122)]
    return [(WALNUT, [plate(stock, 0.040, 0.010), plate(fore, 0.050, 0.008)]), (DARK,
            barrels + [block((0.440, 0, 0.040), (0.600, 0.007, 0.005))]),
            (STEEL, [plate(receiver, 0.050, 0.004), guard] + trig + hammer), (BRASS,
            [block((-0.335, 0, -0.070), (0.006, 0.038, 0.118), 0.002),
                                                                                    lathe([(0, 0), (0.0026, 0.001), (0.0026,
                                                                                            0.003), (0, 0.005)], (0.742, 0,
                                                                                                    0.042), segs=8)])]


def flare_gun():
    grip = [(-0.030, 0.022), (0.014, 0.022), (0.012, 0.004), (0.000, -0.064), (-0.036, -0.066), (-0.040, -0.056), (-0.026,
            0.000), (-0.036, 0.012)]
    frame = [(-0.034, 0.018), (0.050, 0.014), (0.056, 0.026), (0.050, 0.060), (0.010, 0.062), (-0.026, 0.044)]
    guard = tube(np.array([(0.010, 0, 0.012), (0.018, 0, -0.012), (0.034, 0, -0.018), (0.050, 0, -0.008), (0.052, 0, 0.016)]),
            0.008, 0.0035, up=(0, 1, 0), sides=6)
    trigger = plate([(0.028, 0.016), (0.034, 0.016), (0.034, 0.002), (0.028, -0.008), (0.027, -0.004)], 0.006, 0.001)
    barrel = lathe([(0.013, 0.000), (0.0205, 0.0), (0.0205, 0.100), (0.0245, 0.104), (0.0245, 0.124), (0.0215, 0.128), (0.0150,
            0.128), (0.0140, 0.040)], (0.048, 0, 0.038), (1, 0, 0), 18)
    return [(ORANGE, [barrel]), (BRASS, [plate(frame, 0.032, 0.004),
            lathe([(0.0212, 0), (0.0235, 0.002), (0.0235, 0.010), (0.0212, 0.012)], (0.060, 0, 0.038), (1, 0, 0), 18)]),
            (DARK, [guard, trigger, plate([(-0.044, 0.044), (-0.030, 0.034), (-0.026, 0.048), (-0.040, 0.058)], 0.008, 0.001)]),
            (checked(WALNUT), [plate(grip, 0.030, 0.006)])]


def cartridge(x, y, z=0.0, size=1.0, axis=(0, 0, 1)):
    s = size
    case = lathe([(0, 0), (0.0048 * s, 0), (0.0050 * s, 0.001 * s), (0.0043 * s, 0.002 * s), (0.0048 * s, 0.003 * s),
            (0.0048 * s, 0.017 * s)], (x, y, z), axis, 10)
    top = np.asarray((x, y, z), float) + np.asarray(axis) * 0.017 * s
    return case, lathe([(0.0045 * s, 0), (0.0040 * s, 0.004 * s), (0.0022 * s, 0.008 * s), (0, 0.0095 * s)], top, axis, 10)


def pistol_ammo():
    rounds = [cartridge(x, y, 0.036) for x in (-0.028, -0.014, 0.0, 0.014, 0.028) for y in (-0.014, 0.0, 0.014)]
    loose = [cartridge(0.062, 0.016), cartridge(0.074, -0.012, 0.0048, 1.0, (0.25, -0.97, 0))]

    def draw(x, y):
        ring = np.abs(np.hypot(x * 1.33, y) - 0.52) < 0.05
        dot = np.hypot(x * 1.33, y) < 0.13
        cross = ((np.abs(x * 1.33) < 0.03) | (np.abs(y) < 0.03)) & (np.hypot(x * 1.33, y) < 0.72)
        return [(ring | dot | cross, INK), ((np.abs(y - 0.72) < 0.05) & (np.abs(x) < 0.6), (0.60, 0.16, 0.10))]
    case, tips = zip(*(rounds + loose))
    walls = [block((0, y, 0.022), (0.084, 0.002, 0.044), 0.0004) for y in (-0.024, 0.024)] + [block((x, 0, 0.022), (0.002,
            0.048, 0.044), 0.0004) for x in (-0.041, 0.041)]
    side = lambda y, turn: (np.array([(-0.034, y, 0.006), (0.034, y, 0.006), (0.034, y, 0.036), (-0.034, y, 0.036)]),
                            np.array([[0, 1, 2], [0, 2, 3]]) if turn else np.array([[0, 2, 1], [0, 3, 2]]),
                                    np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))
    return [(CARD, walls + [block((0, 0, 0.016), (0.080, 0.046, 0.030), 0.0004)]), (BRASS, list(case)), (COPPER, list(tips)),
            (label((0.80, 0.74, 0.58), draw), [side(-0.0253, True), side(0.0253, False)])]


def shell(at, axis=(0, 0, 1)):
    a = np.asarray(axis, float)
    head = lathe([(0, 0), (0.0112, 0), (0.0115, 0.0015), (0.0102, 0.003), (0.0104, 0.014)], at, a, 14)
    tube_ = lathe([(0.0102, 0.013), (0.0100, 0.054), (0.0090, 0.058), (0.0060, 0.0585), (0, 0.055)], at, a, 14)
    return head, tube_


def shells():
    heads_, tubes = zip(*[shell((x, y, 0.030)) for x in (-0.030, -0.006, 0.018) for y in (-0.013, 0.013)],
            shell((0.070, 0.020, 0)), shell((0.060, -0.030, 0.0112), (0.9, -0.43, 0)))

    def draw(x, y):                                           # a chamois on a rock
        peak = y > 0.55 - 0.45 * np.exp(-((x + 0.1) / 0.5) ** 2) + 0.08 * np.sin(x * 13)
        body = (((x + 0.02) / 0.30) ** 2 + ((y + 0.12) / 0.15) ** 2) < 1
        legs = (np.min([np.abs(x + 0.02 - k) for k in (-0.24, -0.14, 0.14, 0.24)], 0) < 0.03) & (y > -0.10) & (y < 0.28)
        neck = np.abs(x - 0.30 - 0.35 * (-0.20 - y)) < 0.075
        neck &= (y < -0.12) & (y > -0.46)
        face = (((x - 0.46) / 0.13) ** 2 + ((y + 0.46) / 0.07) ** 2) < 1
        horns = (np.abs(np.hypot(x - 0.32, y + 0.62) - 0.12) < 0.022) & (y < -0.56) & (x < 0.42)
        return [(peak, (0.42, 0.50, 0.52)), (body | legs | neck | face | horns, INK)]
    pic = (np.array([(-0.040, -0.0305, 0.006), (0.030, -0.0305, 0.006), (0.030, -0.0305, 0.050), (-0.040, -0.0305, 0.050)]),
            np.array([[0, 1, 2], [0, 2, 3]]),
           np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))
    walls = [block((-0.005, y, 0.028), (0.084, 0.002, 0.056), 0.0004) for y in (-0.029, 0.029)] + [block((x, 0, 0.028), (0.002,
            0.060, 0.056), 0.0004) for x in (-0.046, 0.036)]
    return [(TEAL, walls + [block((-0.005, 0, 0.015), (0.080, 0.056, 0.028), 0.0004)]), (BRASS, list(heads_)), (RED,
            list(tubes)), (label((0.84, 0.79, 0.64), draw), [pic])]


def flares():
    base, body_, cap = [], [], []
    for at, axis in (((-0.030, 0.0, 0), (0, 0, 1)), ((0.016, 0.022, 0), (0, 0, 1)), ((-0.050, -0.045, 0.0195), (0.98, 0.20, 0))):
        base.append(lathe([(0, 0), (0.0205, 0), (0.0205, 0.003), (0.0185, 0.004), (0.0185, 0.020)], at, axis, 16))
        body_.append(lathe([(0.0183, 0.020), (0.0183, 0.088)], at, axis, 16))
        cap.append(lathe([(0.0186, 0.088), (0.0186, 0.100), (0.0160, 0.103), (0, 0.102)], at, axis, 16))
    band = [lathe([(0.0186, 0.050), (0.0186, 0.060)], at, (0, 0, 1), 16) for at in ((-0.030, 0, 0), (0.016, 0.022, 0))]
    return [(BRASS, base), (ORANGE, body_), (LINEN, cap + band)]


def bandage():
    wound = LINEN.copy()
    wound[::6] *= 0.80
    roll = lathe([(0.007, 0), (0.031, 0), (0.033, 0.003), (0.033, 0.067), (0.031, 0.070), (0.007, 0.070), (0.007, 0)], (0,
            -0.035, 0.033), (0, 1, 0), 28)
    spiral = np.zeros((64, 64, 3)) + (0.87, 0.84, 0.76)
    tail = plate([(-0.004, 0.0004), (0.075, 0.0004), (0.082, 0.006), (0.090, 0.004), (0.090, 0.0062), (0.081, 0.0085), (0.074,
            0.0028), (-0.004, 0.0028)], 0.066)
    pin = [loop((0.004, 0.0, 0.0672), 0.010, 0.0018, (0, 0, 1), 16, 6, 0.35)]
    band = lathe([(0.0336, 0), (0.0336, 0.014)], (0, -0.007, 0.033), (0, 1, 0), 28)
    return [(wound, [roll]), (np.clip(spiral, 0, 1), [tail]), (TEAL, [band]), (STEEL, pin)]


def tonic():
    bottle = lathe([(0, 0.002), (0.030, 0), (0.034, 0.004), (0.035, 0.012), (0.035, 0.098), (0.032, 0.112), (0.020, 0.128),
            (0.0135, 0.142), (0.0130, 0.176), (0.0160, 0.178), (0.0160, 0.190),
                    (0.0130, 0.192), (0.0100, 0.190)], segs=24)

    def draw(x, y):                                           # a blue gentian
        a, r = np.arctan2(y + 0.15, x * 1.4), np.hypot(x * 1.4, y + 0.15)
        petal = r < 0.42 * (0.55 + 0.45 * np.abs(np.cos(a * 2.5 + 0.6)))
        stem = (np.abs(x - 0.05 * np.sin(y * 4)) < 0.03) & (y > 0.0) & (y < 0.72)
        blade = lambda side, low: ((x - side * 0.17) / 0.17) ** 2 + ((y - low + 0.4 * (side * x - 0.17)) / 0.06) ** 2 < 1
        leaf = blade(1, 0.45) | blade(-1, 0.55)
        return [(stem | leaf, (0.22, 0.36, 0.20)), (petal, (0.12, 0.20, 0.55)), (r < 0.09, (0.90, 0.85, 0.60))]
    a = np.linspace(-1.25, 1.25, 13)
    front = np.stack([np.stack([0.0355 * np.cos(a), 0.0355 * np.sin(a), 0 * a + z], 1) for z in (0.092, 0.026)]).reshape(-1, 3)
    f = np.concatenate([[[k, 13 + k, 14 + k], [k, 14 + k, k + 1]] for k in range(12)])
    uv = np.stack([np.tile(np.linspace(0, 1, 13), 2), np.repeat([0.0, 1.0], 13)], 1)
    return [(GLASS, [bottle]), (CORK, [lathe([(0.0098, 0.186), (0.0110, 0.206), (0.0100, 0.209), (0, 0.209)], segs=14)]),
            (label((0.86, 0.80, 0.62), draw, (128, 128)), [(front, f, uv)]),
            (RED, [lathe([(0.0166, 0.1775), (0.0168, 0.182)], segs=18)])]


def key(tile, bow, teeth, length=0.075, extra=(), start=0.010):
    stem = [rod(0.0034, length + 0.012 - start, (start, 0, 0.0045), segs=12),
            lathe([(0.0034, 0), (0.0056, 0.001), (0.0056, 0.004), (0.0034, 0.005)], (0.016, 0, 0.0045), (1, 0, 0), 12)]
    bit = [block((0.012 + length - 0.006 - 0.0065 * i, h / 2 + 0.002, 0.0045), (0.0045, h, 0.0034), 0.0004) for i,
            h in enumerate(teeth)]
    return [(tile, stem + bit + bow)] + list(extra)


def flat_loop(x, y, r, wire=0.0048, squash=1.0):
    return loop((x, y, 0.0045), r, wire, (0, 0, 1), 22, 8, squash)


def freezer_key():
    tag = plate([(-0.078, -0.013), (-0.034, -0.013), (-0.028, 0.0), (-0.034, 0.013), (-0.078, 0.013)], 0.0026, 0.0006, "z", (0,
            0, 0.0014))
    frost = [plate([(-0.0008, -0.009), (0.0008, -0.009), (0.0008, 0.009), (-0.0008, 0.009)] @ np.array([[np.cos(k), -np.sin(k)],
            [np.sin(k), np.cos(k)]]), 0.0008, 0, "z", (-0.057, 0, 0.0032))
             for k in (0, np.pi / 3, 2 * np.pi / 3)]
    return key(STEEL, [flat_loop(-0.002, 0, 0.013)], (0.010, 0.006, 0.010), 0.050, [(TEAL, [tag]), (LINEN, frost),
            (BRASS, [loop((-0.022, 0, 0.004), 0.008, 0.0016, (0, 0.6, 0.8), 14, 6)])])


def gallery_key():
    petals = [flat_loop(-0.012 + 0.0125 * np.cos(k), 0.0125 * np.sin(k), 0.0085, 0.0036) for k in np.arange(6) / 6 * 2 * np.pi]
    return key(STEEL, petals + [lathe([(0, 0.002), (0.005, 0.002), (0.005, 0.007), (0, 0.007)], (-0.012, 0, 0), segs=12)],
            (0.013, 0.013, 0.006, 0.013), 0.082, start=0.006)


def treatment_key():
    drop = [flat_loop(-0.010, 0, 0.0165, 0.0046, 1.25), flat_loop(-0.010, 0, 0.0075, 0.0030, 1.25)]
    disc = lathe([(0, 0), (0.014, 0), (0.0145, 0.001), (0.0145, 0.003), (0.014, 0.004), (0, 0.004)], (-0.052, 0.006, 0), segs=20)
    return key(BRASS, drop, (0.008, 0.012, 0.012), 0.074, [(CERAMIC, [disc]), (RED,
            [block((-0.052, 0.006, 0.0042), (0.016, 0.0036, 0.0008), 0.0002)]),
                                                         (STEEL, [loop((-0.034, 0.003, 0.004), 0.0095, 0.0016, (0, 0.5, 0.86),
                                                         14, 6)])], start=0.005)


def station_key():
    wheel = [flat_loop(-0.022, 0, 0.025, 0.0060), flat_loop(-0.022, 0, 0.0065, 0.0050)]
    spokes = [rod(0.0018, 0.018, (-0.022 + 0.006 * np.cos(k), 0.006 * np.sin(k), 0.0045), (np.cos(k), np.sin(k), 0),
            8) for k in np.arange(5) / 5 * 2 * np.pi]
    return key(COPPER, wheel + spokes, (0.017, 0.009, 0.017, 0.009), 0.100, start=0.002)


def fuse():
    ribs = [(0.0145, 0.0)] + [(r, 0.004 + 0.0088 * k + d) for k in range(6) for r, d in ((0.0145, 0.0), (0.0172, 0.0022),
            (0.0172, 0.0050), (0.0145, 0.0072))] + [(0.0145, 0.060)]
    cap = lambda x: lathe([(0, 0), (0.0168, 0), (0.0180, 0.0015), (0.0180, 0.0185), (0.0168, 0.020), (0, 0.020)], (x, 0, 0.018),
            (1, 0, 0), 20)
    pins = [block((x, 0, 0.018), (0.016, 0.005, 0.016), 0.001) for x in (-0.057, 0.057)]
    return [(CERAMIC, [lathe(ribs, (-0.030, 0, 0.018), (1, 0, 0), 20)]), (BRASS, [cap(-0.050), cap(0.030)] + pins)]


def flask():
    pot = lathe([(0, 0.002), (0.036, 0), (0.042, 0.005), (0.045, 0.030), (0.0455, 0.062), (0.042, 0.092), (0.030, 0.114),
            (0.019, 0.124), (0.0165, 0.134), (0.0165, 0.146), (0.019, 0.148), (0.019, 0.153),
                 (0.014, 0.153)], segs=26)
    bands = [lathe([(r, z), (r + 0.0012, z + 0.001), (r + 0.0012, z + 0.005), (r, z + 0.006)], segs=26) for r,
            z in ((0.0450, 0.024), (0.0425, 0.086))]
    stopper = lathe([(0.0135, 0.150), (0.0150, 0.156), (0.0150, 0.166), (0.0110, 0.174), (0, 0.176)], segs=18)
    handle = tube(np.array([(0, 0.018, 0.142), (0, 0.040, 0.142), (0, 0.056, 0.122), (0, 0.056, 0.092), (0, 0.044, 0.078)]),
            0.007, 0.0045, up=(1, 0, 0), sides=8)
    return [(COPPER, [pot]), (BRASS, bands + [stopper, handle])]


def ring():
    band = lathe([(0.0086, -0.0024), (0.0098, -0.0027), (0.0105, -0.0016), (0.0107, 0.0), (0.0105, 0.0016), (0.0098, 0.0027),
            (0.0086, 0.0024), (0.0084, 0.0), (0.0086, -0.0024)], (0, 0, 0.0027), segs=40)
    return [(GOLD, [band])]


def main():
    import icons
    icons.LOOK |= provisions3d.LOOK | masked_items.LOOK
    parts, spans = [], {}
    for name in ORDER + list(masked_items.THINGS):
        first = len(parts)
        for one in (MODELS.get(name) or globals()[name])():
            p = one if isinstance(one, Part) else Part(name, *merge(one[1]), one[0])
            p.weights = {"root": np.ones(len(p.v))}
            parts.append(p)
        spans[name] = (first, len(parts))

    class Bone:                                               # the whole file hangs on one bone
        names, parent, pos = ["root"], [-1], [np.zeros(3)]

    def ranges(_at, parts):
        starts = np.cumsum([0] + [p.f.size for p in parts])
        box = lambda a, b: np.concatenate([p.v for p in parts[a:b]])
        return {"items": {n: {"indexStart": int(starts[a]), "indexCount": int(starts[b] - starts[a]),
                              "min": box(a, b).min(0).round(4).tolist(), "max": box(a, b).max(0).round(4).tolist()} for n, (a,
                              b) in spans.items()}}
    charfile.write("items", Bone, parts, {}, 1024, ranges)
    icons.render(sys.argv[1:] or ORDER)


if __name__ == "__main__":
    main()
