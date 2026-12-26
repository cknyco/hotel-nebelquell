"""Everyday sounds: footsteps, doors, pick-ups, healing and the interface."""
import numpy as np

from instruments import felt_piano, glass, tick, zither
from synth import (band, burst, curve, fade, in_room, layer, lowpass, metal, modes, noise, strikes, thump, times,
                   unit, wander)
from voices import chalk


# ---- footsteps: a heel, then a softer sole

def _step(rng, heel, sole, seconds=0.45, echo=(0.35, 0.10)):
    gap = rng.uniform(0.07, 0.11)
    dry = layer(seconds, (heel, 0, rng.uniform(0.85, 1)), (sole, gap, rng.uniform(0.3, 0.5)))
    return fade(in_room(dry, rng, *echo), 0.0006, 0.12)


def step_stone(rng):
    def hit(level):
        flag = modes(0.12, rng.uniform(1100, 1500) * np.array([1, 1.9]), [0.03, 0.02], [1, 0.6])
        return (burst(0.12, 700, 5200, 0.028, rng) * 0.8 + thump(0.12, 160, 85, 0.06) * level + 0.25 * flag
                + 0.15 * chalk(0.12, 6, rng, 2000, 8000))
    return _step(rng, hit(0.45), hit(0.2), echo=(0.7, 0.14))


def step_wood(rng):
    def hit(level):
        plank = np.array([98, 176, 255, 402, 660]) * rng.uniform(0.82, 1.15)
        hollow = modes(0.25, plank, [0.16, 0.13, 0.1, 0.07, 0.04], [0.6, 0.8, 0.8, 0.6, 0.4])
        return hollow * level + 0.6 * burst(0.25, 300, 3000, 0.03, rng)
    board = creak(rng, 0.3, (26, 40), (430, 690, 1150)) * (rng.uniform() < 0.3)
    return _step(rng, hit(0.6), hit(0.35)) + 0.12 * np.pad(board, (0, len(times(0.45)) - len(board)))


def step_carpet(rng):
    def hit(level):
        pile = band(noise(0.16, rng), 900, 3600) * curve(0.16, (0, 0.2), (0.03, 1), (0.16, 0))
        weight = thump(0.16, 110, rng.uniform(52, 76), 0.09)
        return weight * level + 0.6 * burst(0.16, 70, 520, 0.06, rng) + 0.07 * unit(pile)
    return _step(rng, hit(0.9), hit(0.5), echo=(0.3, 0.04))


def step_tile(rng):
    def hit(level):
        glaze = rng.uniform(1900, 2400) * np.array([1, 1.63, 2.4])
        return (burst(0.12, 1000, 7000, 0.025, rng) * 0.8 + modes(0.12, glaze, [0.05, 0.035, 0.02], [0.5, 0.35, 0.2])
                + thump(0.12, 190, 110, 0.045) * level)
    return _step(rng, hit(0.6), hit(0.25), echo=(0.9, 0.18))


def step_metal(rng):
    def hit(level):
        return (metal(0.45, rng.uniform(205, 265), 0.42, rng) * 0.45 * level + burst(0.45, 500, 6000, 0.018, rng) * 0.6
                + thump(0.45, 120, 70, 0.07) * 0.5)
    return _step(rng, hit(1.0), hit(0.6), seconds=0.6, echo=(0.5, 0.1))


# ---- doors

def creak(rng, seconds, rate, body):
    """Stick and slip: clicks whose rate wanders between two values, heard through a resonating panel."""
    speed = rate[0] + (rate[1] - rate[0]) * (0.5 + 0.5 * wander(seconds, 2.5, rng))
    phase = np.cumsum(speed * (1 + 0.15 * wander(seconds, 30, rng))) / 48000
    at = np.flatnonzero(np.diff(phase.astype(int))) / 48000
    ir = modes(0.12, np.array(body) * rng.uniform(0.94, 1.06), [0.09, 0.07, 0.05, 0.04][:len(body)],
               [1, 0.8, 0.5, 0.35][:len(body)])
    return fade(unit(strikes(seconds, at, rng.uniform(0.4, 1, len(at)), ir)), 0.05, 0.08)


def latch(rng, base=1250):
    return unit(metal(0.14, base * rng.uniform(0.96, 1.04), 0.06, rng, 6) + 0.6 * burst(0.14, 1200, 7000, 0.014, rng))


def slam(rng, low, t60):
    return unit(thump(0.6, low * 2, low, t60) + 0.6 * burst(0.6, 90, 1100, t60 * 0.7, rng)
                + 0.5 * modes(0.6, low * np.array([2.3, 3.7, 5.2]), [t60, t60 * 0.7, t60 * 0.5], [1, 0.7, 0.5]))


def door_wood(rng):
    """Fits the door transition of 1.6 s: handle, hinge, and the door falling shut."""
    dry = layer(1.9, (latch(rng, 950), 0.02, 0.5), (latch(rng, 1300), 0.12, 0.35),
                (creak(rng, 0.85, (18, 58), (310, 540, 980, 1650)), 0.2, 0.42),
                (slam(rng, 72, 0.25), 1.28, 1.0), (latch(rng, 1150), 1.33, 0.45))
    return fade(in_room(dry, rng, 1.0, 0.16), 0.001, 0.3)


def door_metal(rng):
    groan = creak(rng, 0.95, (34, 96), (170, 295, 510, 905))
    dry = layer(2.4, (latch(rng, 520), 0.02, 0.8), (latch(rng, 760), 0.15, 0.6), (groan, 0.25, 0.4),
                (slam(rng, 58, 0.4), 1.3, 1.0), (unit(metal(0.9, 185, 0.9, rng)), 1.3, 0.35),
                (latch(rng, 620), 1.42, 0.5))
    return fade(in_room(dry, rng, 1.6, 0.22), 0.001, 0.5)


def door_locked(rng):
    rattle = [(latch(rng, 820), at, g) for at, g in ((0, 0.8), (0.09, 0.5), (0.27, 0.9), (0.35, 0.5))]
    panel = [(slam(rng, 105, 0.12), at, 0.45) for at in (0.02, 0.29)]
    return fade(layer(0.8, *rattle, *panel), 0.001, 0.15)


def door_unlock(rng):
    teeth = [(tick(rng, 2600), 0.03 + 0.035 * k, 0.35) for k in range(4)]
    return fade(layer(0.95, *teeth, (latch(rng, 1500), 0.42, 0.6), (latch(rng, 780), 0.52, 1.0),
                      (thump(0.12, 210, 120, 0.07), 0.52, 0.5)), 0.001, 0.15)


def door_bolt(rng):
    draw = band(noise(0.55, rng), 500, 3600) * (0.55 + 0.45 * wander(0.55, 55, rng))
    draw *= curve(0.55, (0, 0.2), (0.1, 0.8), (0.45, 1), (0.55, 0))
    return fade(in_room(layer(1.2, (latch(rng, 640), 0, 0.5), (unit(draw), 0.08, 0.45), (slam(rng, 92, 0.16), 0.62, 0.9),
                              (unit(metal(0.5, 340, 0.4, rng)), 0.62, 0.4)), rng, 1.2, 0.2), 0.001, 0.25)


def door_crust(rng):
    """Warm water on lime: fizz, then slabs let go and break on the floor."""
    t = times(3.0)
    fizz = band(noise(3.0, rng), 3000, 12000) * (0.5 + 0.5 * wander(3.0, 40, rng)) * np.exp(-((t - 0.9) / 0.8) ** 2)
    cracks = chalk(3.0, 260, rng) * curve(3.0, (0, 0), (0.8, 0.4), (1.7, 1), (3.0, 0))
    slabs = [(burst(0.25, 150, 2400, 0.12, rng) + 0.7 * thump(0.25, 140, 65, 0.15), at, g)
             for at, g in ((1.35, 0.6), (1.72, 1), (1.95, 0.7), (2.3, 0.5))]
    return fade(layer(3.0, (unit(fizz), 0, 0.4), (cracks, 0, 0.8), *slabs), 0.05, 0.4)


def glocke_door(rng):
    """Two blows, then wood and hinges give."""
    blows = [(slam(rng, 50, 0.4), at, g) for at, g in ((0.0, 0.8), (0.62, 0.9), (1.2, 1.0))]
    splinter = unit(band(noise(0.6, rng), 500, 5000) * np.exp(-times(0.6) * 9) * (0.4 + 0.6 * wander(0.6, 60, rng) ** 2))
    dry = layer(2.4, *blows, (splinter, 1.2, 0.6), (creak(rng, 0.5, (30, 80), (210, 380, 720)), 1.35, 0.3),
                (unit(metal(0.8, 240, 0.7, rng)), 1.22, 0.3))
    return fade(np.tanh(1.6 * in_room(dry, rng, 1.6, 0.25)), 0.0005, 0.5)


# ---- things in the hand

def _paper(rng, seconds):
    rustle = band(noise(seconds, rng), 1800, 9500) * (0.5 + 0.5 * wander(seconds, 28, rng)) ** 3
    return fade(unit(rustle), 0.05, 0.12)


def note_open(rng):
    return layer(0.65, (_paper(rng, 0.35), 0, 0.8), (_paper(rng, 0.3), 0.3, 1.0))


def item_pickup(rng):
    cloth = fade(unit(band(noise(0.22, rng), 600, 3800) * (0.6 + 0.4 * wander(0.22, 30, rng))), 0.04, 0.1)
    return layer(0.6, (cloth, 0, 0.35), (latch(rng, 1700), 0.09, 0.35), (zither('E5', 0.35, rng, 0.35), 0.1, 0.8))


def key_pickup(rng):
    ring = [(metal(0.35, rng.uniform(2300, 3400), 0.3, rng, 5), at, 0.3) for at in (0.0, 0.05, 0.13)]
    return layer(1.5, *ring, (zither('B4', 1.2, rng, 0.4), 0.1, 0.7), (zither('F#5', 1.1, rng, 0.4), 0.24, 0.8))


def heal_bandage(rng):
    wraps = [(_paper(rng, 0.24), at, g) for at, g in ((0, 0.8), (0.27, 0.7), (0.52, 0.8))]
    tear = fade(unit(band(noise(0.16, rng), 900, 6000) * (0.4 + 0.6 * wander(0.16, 90, rng) ** 2)), 0.02, 0.03)
    return lowpass(layer(1.1, *wraps, (tear, 0.82, 1.0)), 6500)


def heal_tonic(rng):
    """Cork, three small swallows, a glass set down."""
    cork = layer(0.12, (thump(0.12, 620, 340, 0.06), 0, 1), (burst(0.05, 700, 3500, 0.02, rng), 0, 0.5))
    sips = [(thump(0.11, 190, 330, 0.09), at, 0.35) for at in (0.42, 0.66, 0.9)]
    clink = modes(0.4, [2150, 3480, 5600], [0.35, 0.2, 0.1], [1, 0.6, 0.3])
    return fade(layer(1.6, (cork, 0.02, 0.8), *sips, (unit(clink), 1.2, 0.3)), 0.001, 0.2)


# ---- interface: small, dry, wooden

def ui_move(rng):
    return tick(rng, 1500)


def ui_select(rng):
    return layer(0.4, (tick(rng, 1100), 0, 0.6), (zither('E5', 0.2, rng, 0.3), 0.005, 0.6))


def ui_back(rng):
    return layer(0.4, (tick(rng, 900), 0, 0.6), (zither('B4', 0.2, rng, 0.3), 0.005, 0.55))


def ui_error(rng):
    return layer(0.4, *[(lowpass(slam(rng, 118, 0.09), 900), at, 1.0) for at in (0, 0.13)])


def puzzle_wrong(rng):
    """Two low strings a semitone apart."""
    return layer(1.7, (felt_piano('E2', 1.2, rng, 0.6), 0, 0.8), (felt_piano('F2', 1.2, rng, 0.6), 0.015, 0.7),
                 (latch(rng, 600), 0, 0.2))


def puzzle_solved(rng):
    """Something heavy settles, and the first notes of the couple's melody answer it."""
    notes = [(zither(n, 1.9 - at, rng, 0.45), at, 0.6) for n, at in (('G4', 0.25), ('C5', 0.5), ('B4', 0.78))]
    return layer(2.8, (latch(rng, 560), 0, 0.5), (thump(0.2, 180, 90, 0.12), 0.02, 0.5), *notes,
                 (glass('G5', 2.2, rng), 0.5, 0.12))


SOUNDS = {f.__name__: f for f in (
    step_stone, step_wood, step_carpet, step_tile, step_metal, door_wood, door_metal, door_locked, door_unlock,
                                  door_bolt, door_crust,
    glocke_door, note_open, item_pickup, key_pickup, heal_bandage, heal_tonic, ui_move, ui_select, ui_back, ui_error,
                                  puzzle_wrong,
    puzzle_solved)}
