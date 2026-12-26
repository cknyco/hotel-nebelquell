"""Sounds of the stove and the tea: herb tin, stove door, water into a cup, a few warm sips, gingerbread.

Usage: python src/foley_tea.py     writes build/provisions/audio/*.m4a and index.json with the levels below
"""
import json
from pathlib import Path

import numpy as np

from foley import creak, latch, slam
from instruments import zither
from machines import bubbles
from synth import (TAU, band, burst, curve, cycles, fade, in_room, layer, lowpass, metal, modes, noise, strikes, thump, times,
                   unit, wander)

# name: (loudness, versions), as in mix.py
ONE_SHOTS = {'herb_pickup': (-26, 2), 'stove_door': (-23, 1), 'tea_pour': (-25, 1), 'tea_drink': (-26, 1), 'food_eat': (-26, 2)}


def leaves(seconds, count, rng):
    """Dry leaves rubbing: many tiny brittle clicks and a breath of rustle under them."""
    at = np.sort(rng.beta(1.6, 2.6, count)) * seconds * 0.9
    crackle = strikes(seconds, at, rng.uniform(0.15, 1, count) ** 2, modes(0.02, [3100, 4700, 7400], [0.012, 0.009, 0.006], [1, 0.8, 0.5]))
    rustle = band(noise(seconds, rng), 2400, 9000) * (0.5 + 0.5 * wander(seconds, 24, rng)) ** 3
    return fade(unit(crackle) + 0.35 * unit(rustle), 0.02, 0.12)


def tin(rng, base):
    """Lid of a small flat tin box."""
    return unit(metal(0.22, base, 0.11, rng, 7) + 0.5 * burst(0.22, 1500, 8000, 0.012, rng))


def herb_pickup(rng):
    """Leaves, then the tin snaps shut on them; one plucked note tells it from the other finds."""
    return fade(layer(0.95, (leaves(0.42, 46, rng), 0, 1.0), (tin(rng, rng.uniform(1050, 1200)), 0.44, 0.40),
                      (thump(0.1, 260, 150, 0.05), 0.44, 0.35), (zither('A5', 0.4, rng, 0.3), 0.47, 0.34)), 0.002, 0.15)


def fire(seconds, rng):
    """Embers with the door open: a low draught and dry snaps."""
    draught = lowpass(noise(seconds, rng), 320) * (0.7 + 0.3 * wander(seconds, 5, rng))
    count = int(seconds * 9)
    snaps = strikes(seconds, rng.uniform(0, seconds, count), rng.uniform(0.1, 1, count) ** 3, burst(0.03, 900, 6500, 0.012, rng))
    return unit(draught) + 0.8 * unit(snaps)


def stove_door(rng):
    """Iron handle, a short squeal, and the fire gets louder as the door swings open."""
    squeal = creak(rng, 0.4, (48, 90), (520, 940, 1610))
    glow = fire(1.5, rng) * curve(1.5, (0, 0), (0.25, 0.4), (0.7, 1), (1.5, 0))
    dry = layer(1.9, (latch(rng, 610), 0.01, 0.8), (squeal, 0.12, 0.28), (glow, 0.3, 0.42), (slam(rng, 120, 0.12), 0.55, 0.35),
                (unit(metal(0.5, 390, 0.35, rng)), 0.55, 0.16))
    return fade(in_room(dry, rng, 0.4, 0.08), 0.001, 0.4)


def tea_pour(rng):
    """The note of the cup climbs as it fills; at the end two last drops and the kettle back on the iron."""
    long = 1.9
    t = times(long)
    level = np.clip(t / long, 0, 1)
    flow = curve(long, (0, 0), (0.12, 0.8), (0.4, 1), (1.6, 0.9), (long, 0))
    splash = band(noise(long, rng), 700, 5000) * (0.6 + 0.4 * wander(long, 45, rng))
    pitch = 620 + 900 * level ** 1.6
    hollow = np.sin(TAU * cycles(pitch + 30 * wander(long, 20, rng))) * (0.5 + 0.5 * wander(long, 28, rng)) ** 2
    water = 0.55 * unit(splash) * flow + 0.30 * hollow * flow + 0.5 * bubbles(long, 130, rng, 500, 2600, when=lambda u: 0.05 + 0.85 * u) * flow
    drop = lambda f: np.sin(TAU * cycles(f * (1 + 2.2 * times(0.09)))) * np.exp(-times(0.09) * 55)
    dry = layer(2.9, (water, 0, 0.8), (drop(1180), 2.0, 0.32), (drop(1390), 2.2, 0.2), (latch(rng, 470), 2.42, 0.28), (slam(rng, 150, 0.08),
                2.42, 0.25))
    return fade(in_room(dry, rng, 0.4, 0.07), 0.01, 0.3)


def sip(rng):
    """Lips on a hot cup: air drawn over the tea, then a swallow."""
    air = band(noise(0.30, rng), 1300, 5200) * curve(0.30, (0, 0), (0.18, 1), (0.27, 0.7), (0.30, 0)) * (0.6 + 0.4 * wander(0.30, 60, rng))
    return layer(0.55, (unit(air), 0, 0.34), (bubbles(0.2, 7, rng, 600, 1900), 0.08, 0.10), (thump(0.12, 170, 290, 0.09), 0.37, 0.24))


def tea_drink(rng):
    """Two sips, a warm breath out, the cup back on its saucer."""
    breath = band(noise(0.7, rng), 350, 2300) * curve(0.7, (0, 0), (0.15, 1), (0.7, 0))
    china = modes(0.35, np.array([2480, 3950, 6300]) * rng.uniform(0.97, 1.03), [0.22, 0.13, 0.07], [1, 0.7, 0.4])
    return fade(layer(2.6, (sip(rng), 0, 0.9), (sip(rng), 0.62, 0.8), (unit(breath), 1.22, 0.16), (unit(china), 1.98, 0.30), (unit(china),
                2.07, 0.14)), 0.004, 0.2)


def food_eat(rng):
    """A hard bite breaks, and he chews three times, each time softer."""
    snap = layer(0.16, (burst(0.16, 700, 6000, 0.03, rng), 0, 1), (thump(0.16, 320, 170, 0.05), 0, 0.6))

    def chew(softness):
        count = int(30 * (1 - softness)) + 8
        grit = strikes(0.22, rng.uniform(0, 0.17, count), rng.uniform(0.2, 1, count), burst(0.03, 500, 4200 - 2200 * softness, 0.014, rng))
        return fade(unit(grit) * curve(0.22, (0, 0.3), (0.07, 1), (0.22, 0)), 0.005, 0.05)
    bites = [(chew(s), at, 0.55 - 0.3 * s) for s, at in ((0.1, 0.30), (0.45, 0.62), (0.8, 0.94))]
    return fade(layer(1.45, (unit(snap), 0.01, 0.8), *bites, (thump(0.12, 160, 270, 0.09), 1.24, 0.15)), 0.001, 0.12)


SOUNDS = {f.__name__: f for f in (herb_pickup, stove_door, tea_pour, tea_drink, food_eat)}


def main():
    """Uses the levels and the encoder of audio.py."""
    import audio
    audio.OUT = Path(__file__).resolve().parent.parent / 'build/provisions/audio'
    audio.OUT.mkdir(parents=True, exist_ok=True)
    audio.RENDER |= SOUNDS
    index = dict(audio.build_shot(name, *level) for name, level in ONE_SHOTS.items())
    (audio.OUT / 'index.json').write_text(json.dumps(index, indent=1) + '\n')
    for name, entry in index.items():
        print(f'{name:12} {entry["seconds"]:5.2f} s  gain {entry["gain"]:.3f}  {len(entry["files"])} file(s)')


if __name__ == '__main__':
    main()
