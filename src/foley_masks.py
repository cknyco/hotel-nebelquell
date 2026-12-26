"""Things of The Night of the Masks: the lift, the doorman, the safe, slips and notebook, the pen in the guest book, and all the lamps at once."""
import numpy as np

from foley import _paper, creak, latch, slam
from instruments import felt_piano, glass, tick, zither
from machines import _stereo, bubbles
from synth import (SR, TAU, band, burst, curve, cycles, fade, in_room, layer, lowpass, metal, modes, noise, resonate, samples, strikes, thump,
                   times, unit, wander)

FLOOR = 0.022                          # seconds between the teeth of the doorman's ratchet


# ---- the house

def _gate(rng, seconds):
    """Folding brass lattice: the joints click one after the other and run into a stop."""
    at = np.cumsum(np.linspace(0.055, 0.022, 40))
    at = at[at < seconds - 0.06]
    joints = strikes(seconds, at, rng.uniform(0.4, 1, len(at)), metal(0.12, 1350, 0.08, rng, 6))
    rail = band(noise(seconds, rng), 700, 3800) * curve(seconds, (0, 0), (0.08, 1), (seconds - 0.05, 0.8), (seconds, 0))
    return unit(joints) + 0.35 * unit(rail)


def lift_ride(rng):
    """Fits the door transition of 1.6 s: the gate, water that rushes through the wall, the cabin settles, one clear little bell, the gate again."""
    s = 4.0
    t = times(s)
    flow = curve(s, (0, 0), (0.25, 0), (0.6, 1), (1.4, 0.9), (1.75, 0.25), (3.0, 0.06), (s, 0))
    pitch = 260 + 420 * np.clip((t - 0.25) / 1.3, 0, 1)
    pipe = sum(unit(resonate(noise(s, rng), f, 5)) * np.maximum(0, 1 - np.abs(pitch - f) / 130) for f in range(260, 690, 105))
    water = (unit(band(noise(s, rng), 200, 2600)) * 0.55 + 0.8 * unit(pipe) + 0.35 * bubbles(s, 260, rng, 180, 1100)) * flow
    cabin = np.sin(TAU * cycles(curve(s, (0, 38), (1.2, 56), (1.62, 30), (s, 28))))
    cabin *= curve(s, (0, 0), (0.35, 0), (0.7, 1), (1.6, 0.7), (1.8, 0), (s, 0))
    rails = strikes(s, 0.5 + np.cumsum(np.linspace(0.10, 0.17, 8)), np.linspace(0.6, 1, 8), metal(0.3, 190, 0.2, rng, 6))
    bell = modes(1.8, [1318.5, 2637, 3960, 5400], [1.7, 0.9, 0.4, 0.2], [1, 0.4, 0.18, 0.08])
    dry = layer(s, (_gate(rng, 0.42), 0, 0.42), (latch(rng, 720), 0.40, 0.55), (unit(water), 0, 0.62), (cabin, 0, 0.22), (unit(rails), 0, 0.10),
                (slam(rng, 52, 0.34), 1.60, 0.85), (unit(metal(0.8, 150, 0.7, rng)), 1.60, 0.22), (bell, 1.78, 0.30),
                (_gate(rng, 0.45), 2.15, 0.36), (latch(rng, 640), 2.58, 0.35))
    return fade(_stereo(dry, rng, 1.6, 0.26), 0.002, 0.8)


def _ratchet(rng, seconds, first, last, base):
    at = np.cumsum(np.linspace(first, last, 200))
    at = at[at < seconds - 0.05]
    return unit(strikes(seconds, at, rng.uniform(0.6, 1, len(at)), tick(rng, base) + 0.5 * tick(rng, base * 0.6)))


def doorman_bow(rng):
    """He looks at the mask, thinks for a moment, bows from the hips, and the door gives way."""
    s = 3.4
    spring = np.sin(TAU * cycles(curve(1.0, (0, 340), (1.0, 175)))) * curve(1.0, (0, 0), (0.1, 1), (1.0, 0)) * (0.7 + 0.3 * wander(1.0, 22, rng))
    joint = creak(rng, 0.7, (22, 60), (390, 720, 1210))
    dry = layer(s, (_ratchet(rng, 0.42, FLOOR, FLOOR * 1.3, 1900), 0, 0.60), (latch(rng, 1050), 0.42, 0.40),
                (_ratchet(rng, 0.85, FLOOR * 1.5, FLOOR * 4, 1500), 0.75, 0.60),
                (joint, 0.80, 0.30), (spring, 0.78, 0.10), (thump(0.3, 150, 85, 0.12), 1.58,
                                                            0.6), (modes(0.9, [932, 1864, 2790], [0.8, 0.4, 0.2], [1, 0.4, 0.2]), 1.60, 0.16),
                (latch(rng, 700), 2.05, 0.75), (creak(rng, 0.6, (14, 36), (250, 450, 800)), 2.15, 0.26), (slam(rng, 76, 0.16), 2.12, 0.40))
    return fade(in_room(dry, rng, 1.4, 0.15), 0.001, 0.4)


def safe_dial(rng):
    """One number: a dry click, and the iron behind it."""
    f = rng.uniform(1750, 1850)
    return fade(layer(0.3, (tick(rng, f), 0, 1.0), (modes(0.2, [310, 655, 1130], [0.09, 0.06, 0.04], [1, 0.6, 0.3]), 0.001, 0.35)), 0.0004, 0.06)


def safe_open(rng):
    """The last number, four bolts, and an iron door that takes its time."""
    s = 3.2
    bolts = [(slam(rng, f, 0.13), at, g) for f, at, g in ((96, 0.34, 0.8), (104, 0.43, 0.65), (90, 0.55, 0.8), (99, 0.63, 0.7))]
    iron = [(unit(metal(0.6, 260, 0.45, rng, 7)), at, 0.26) for at in (0.34, 0.55)]
    t = times(1.6)
    air = lowpass(noise(1.6, rng), 700) * np.exp(-((t - 0.5) / 0.4) ** 2)
    dry = layer(s, (tick(rng, 1800), 0, 0.5), (_ratchet(rng, 0.3, 0.03, 0.03, 1100), 0.05, 0.3), *bolts, *iron,
                (creak(rng, 1.3, (9, 26), (98, 172, 290, 505)), 0.95, 0.55),
                (unit(air), 0.9, 0.18), (slam(rng, 62, 0.26), 2.28, 0.55))
    return fade(in_room(dry, rng, 0.8, 0.12), 0.0008, 0.5)


# ---- on paper

def slip_open(rng):
    """Stiff black paper: a finger under the flap, two short tears, and the card comes out."""
    tear = lambda d: fade(unit(band(noise(d, rng), 1100, 7500) * (0.3 + 0.7 * wander(d, 95, rng) ** 2)), 0.008, 0.03)
    card = band(noise(0.26, rng), 1500, 6500) * curve(0.26, (0, 0.1), (0.2, 1), (0.26, 0))
    snap = layer(0.1, (burst(0.1, 900, 6000, 0.012, rng), 0, 1), (thump(0.1, 330, 190, 0.04), 0, 0.5))
    return fade(layer(0.95, (tear(0.13), 0, 0.8), (tear(0.19), 0.17, 1.0), (unit(card), 0.42, 0.55), (snap, 0.70, 0.55)), 0.004, 0.12)


def notebook_open(rng):
    """Soft boards and a dozen pages: the same small sound whether it is opened or closed."""
    cover = layer(0.3, (thump(0.3, 170, 88, 0.09), 0, 1.0), (burst(0.3, 250, 1700, 0.05, rng), 0, 0.5))
    pages = strikes(0.3, np.cumsum(np.linspace(0.012, 0.032, 11)), np.linspace(1, 0.3, 11), burst(0.05, 1200, 6000, 0.014, rng))
    return fade(lowpass(layer(0.62, (_paper(rng, 0.2), 0, 0.35), (cover, 0.02, 0.8), (unit(pages), 0.07, 0.45)), 6000), 0.004, 0.1)


def _pencil(rng, words, lo, hi, table):
    """words: how many strokes each word has. Inside a word the point never leaves the paper, it only slows down where it turns."""
    speed = []
    for strokes in words:
        for k in range(strokes):
            n = samples(rng.uniform(0.055, 0.12))
            arc = np.sin(np.pi * np.arange(n) / n) ** 0.8 * rng.uniform(0.55, 1)
            floor = np.interp(np.arange(n) / n, (0, 0.3, 0.7, 1), (0.3 * (k > 0), 0.3, 0.3, 0.3 * (k < strokes - 1)))
            speed.append(np.maximum(arc, floor))
        speed.append(np.zeros(samples(rng.uniform(0.06, 0.10))))
    speed = np.concatenate(speed)
    total = len(speed) / SR
    grain = band(noise(total, rng), lo, hi) * (0.55 + 0.45 * wander(total, 130, rng))
    return unit(unit(grain) * speed ** 1.3 + table * unit(band(noise(total, rng), 220, 800)) * speed)


def notebook_write(rng):
    """One short line in soft pencil, with a full stop."""
    line = _pencil(rng, (4, 3, 5), 1900, 6600, 0.28)
    dot = layer(0.08, (burst(0.08, 900, 4500, 0.012, rng), 0, 1), (thump(0.08, 240, 150, 0.03), 0, 0.6))
    return fade(layer(len(line) / SR + 0.15, (line, 0, 0.9), (dot, len(line) / SR, 0.5)), 0.004, 0.06)


def notebook_strike(rng):
    """One long stroke through a name: quick in the middle, and it stops with a little press."""
    long = rng.uniform(0.34, 0.40)
    speed = curve(long, (0, 0.1), (0.35 * long, 1), (0.8 * long, 0.8), (long, 0))
    grain = band(noise(long, rng), 1600, 6000) * (0.55 + 0.45 * wander(long, 130, rng))
    line = unit(grain) * speed + 0.35 * unit(band(noise(long, rng), 220, 800)) * speed
    return fade(layer(long + 0.1, (line, 0, 1), (thump(0.08, 230, 150, 0.03), long - 0.02, 0.25)), 0.004, 0.06)


def notebook_glow(rng):
    """One name is left: two warm notes that open upwards, always the same ones."""
    s = 2.6
    return fade(layer(s, (zither('E4', 2.0, rng, 0.35), 0, 0.45), (zither('B4', 2.2, rng, 0.45), 0.02, 0.6),
                      (zither('E5', 2.2, rng, 0.45), 0.26, 0.8),
                      (felt_piano('E4', 1.9, rng, 0.4), 0.26, 0.35), (glass('B5', 2.2, rng), 0.2, 0.10)), 0.002, 0.8)


def pen_write(rng):
    """The steel pen touches the inkwell and writes two names, his and his."""
    clink = modes(0.3, [2900, 4650, 6900], [0.16, 0.09, 0.05], [1, 0.6, 0.3])
    his, his_too = _pencil(rng, (6,), 2600, 9000, 0.20), _pencil(rng, (9,), 2600, 9000, 0.20)
    second = 0.42 + len(his) / SR + 0.12
    return fade(layer(second + len(his_too) / SR + 0.1, (clink, 0.0, 0.35), (his, 0.42, 0.9), (his_too, second, 1.0)), 0.001, 0.08)


# ---- and the light goes on

def lights_on(rng):
    """Switch by switch through the whole house; the lamps hum, glass warms up, and the needle jumps three times and has another record."""
    s = 3.6
    t = times(s)
    clack = lambda: unit(latch(rng, rng.uniform(520, 1100))[:samples(0.14)] + 0.7 * thump(0.14, 170, 90, 0.05))
    switches = [(clack(), 0.02 + 1.25 * (k / 17) ** 0.75, rng.uniform(0.45, 1) * (1 if k < 3 else 0.7)) for k in range(18)]
    hum = sum(np.sin(TAU * 100 * k * t + k) / k for k in (1, 2, 3, 4, 6)) * curve(s, (0, 0), (0.1, 0.2), (1.2, 1), (1.9, 0.45), (s, 0))
    lamps = [(modes(0.25, rng.uniform(3000, 5600) * np.array([1, 1.6]), [0.16, 0.08], [1, 0.4]), rng.uniform(0.25, 1.7),
              rng.uniform(0.04, 0.12)) for _ in range(12)]
    bar = sum(felt_piano(note, 0.25, rng, vel=1.2) for note in ('G4', 'B4', 'D5'))
    groove = band(unit(bar)[:samples(0.17)], 350, 3200)                                             # the same scrap of a waltz, three times
    scrap = fade(layer(0.2, (groove, 0, 1.0), (burst(0.03, 700, 4500, 0.01, rng), 0.165, 0.7)), 0.002, 0.004)
    slide = band(noise(0.32, rng), 500, 5200) * np.sin(np.pi * times(0.32) / 0.32) * (0.6 + 0.4 * wander(0.32, 45, rng))
    skips = [(unit(scrap), 1.78 + 0.2 * k, 0.5) for k in range(3)]
    dry = layer(s, *switches, (unit(hum), 0, 0.20), *lamps, *skips, (unit(slide), 2.38, 0.42), (thump(0.2, 140, 70, 0.1), 2.68, 0.45))
    return fade(_stereo(dry, rng, 2.6, 0.24), 0.001, 0.8)


SOUNDS = {f.__name__: f for f in (lift_ride, doorman_bow, safe_dial, safe_open, slip_open, notebook_open, notebook_write, notebook_strike,
                                  notebook_glow,
                                  pen_write, lights_on)}
