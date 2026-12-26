"""The Midnight Clock of the ballroom: its strokes, its three brass rings, and what the house does when it strikes.

Its bell is whole and stands in G, the key of the waltz. Herr Glocke's is cracked and lies between the notes: nobody shall take one for the other.
"""
import numpy as np

from foley import latch, slam
from instruments import glass, tick
from synth import (TAU, band, burst, curve, cycles, fade, hz, in_room, layer, lowpass, metal, modes, noise, reverb, room_ir, samples, thump,
                   times,
                   unit, wander)

# (ratio to the strike note, loudness, ring time) of a tower clock in a tall wooden case; the third is given with each stroke
PARTIALS = ((0.5, 0.5, 1.0), (1, 0.85, 0.75), (1.5, 0.35, 0.5), (2, 1.2, 0.5), (2.51, 0.5, 0.32), (3.0, 0.6, 0.27), (4.1, 0.42, 0.18),
            (5.4, 0.25, 0.11))
MINOR, MAJOR = 1.19, 1.26


def stroke(seconds, rng, note='G2', t60=5.0, third=MINOR, soft=0.0):
    """One stroke, mono. soft: 0 a hammer of steel, 1 one of felt."""
    f0, t = hz(note), times(seconds)
    out = np.zeros(len(t))
    for ratio, amp, ring in (*PARTIALS, (third, 0.55, 0.6)):
        f, turn = f0 * ratio, rng.uniform(0, TAU)
        pair = np.sin(TAU * f * t + turn) + 0.6 * np.sin(TAU * f * (1 + rng.uniform(0.0006, 0.0015)) * t + turn + 1)
        out += amp * np.exp(-soft * ratio * 0.45) * np.exp(-6.91 / (t60 * ring) * t) * pair
    hammer = burst(seconds, 500, 5200, 0.03, rng) + 0.6 * burst(seconds, 110, 700, 0.09, rng)
    case = modes(seconds, np.array([74, 127, 211]), [0.5, 0.35, 0.2], [1, 0.7, 0.4])
    return fade(unit(out) + (1 - 0.8 * soft) * 0.28 * hammer + 0.22 * case, 0.0008 + 0.006 * soft, 0.35 * seconds)


def _in_ballroom(x, rng, wet, t60=4.0):
    """A mono sound in the great room, stereo."""
    return x[:, None] * [0.72, 0.70] + wet * unit(reverb(x, room_ir(t60 * 1.2, t60, rng, 0.6, predelay=0.02))) * np.abs(x).max()


def _chandelier(seconds, rng, count):
    """Crystal shivers after a blow, each drop in its own quick beat."""
    out = np.zeros(samples(seconds))
    for _ in range(count):
        f, rate, at, end = rng.uniform(1900, 5200), rng.uniform(9, 19), rng.uniform(0.02, 0.2), rng.uniform(1.0, 2.6)
        drop = modes(0.35, f * np.array([1, 1.52, 2.6]), [0.3, 0.18, 0.08], [1, 0.4, 0.2]) * rng.uniform(0.4, 1)
        while at < min(end, seconds - 0.4):
            i = samples(at)
            out[i:i + len(drop)] += drop[:len(out) - i] * np.exp(-1.5 * at) * rng.uniform(0.4, 1)
            at += rng.uniform(0.8, 1.3) / rate * (1 + 0.5 * at)
    return unit(out)


def clock_wrong(rng):
    """A fright and nothing else: one deep stroke, the lamps give out, crystal rattles; after 2.5 s they come back, one relay after the other."""
    s = 5.0
    t = times(s)
    deep = np.tanh(2.2 * unit(0.7 * stroke(s, rng, 'G1', 5.5) + 1.2 * stroke(s, rng, 'G2', 4.5) + 0.5 * stroke(s, rng, 'G#2', 3.0)
                              + 0.35 * stroke(s, rng, 'G3', 3.0)))
    dying = sum(np.sin(TAU * k * cycles(100 * np.exp(-0.9 * t)) + k) / k ** 0.7 for k in (1, 2, 3, 5, 7))
    dying *= curve(s, (0, 0), (0.04, 1), (0.9, 0.35), (1.5, 0), (s, 0))
    fizz = band(noise(s, rng) * (rng.uniform(size=samples(s)) < 0.02), 1800, 9000) * np.exp(-t * 5)
    back = [(latch(rng, rng.uniform(900, 1500)), at, g) for at, g in ((2.42, 0.40), (2.55, 0.55), (2.61, 0.36), (2.8, 0.48))]
    dry = layer(s, (deep, 0, 1.0), (thump(0.8, 120, 42, 0.6), 0, 0.7), (unit(dying), 0.01, 0.16), (unit(fizz), 0.02, 0.20),
                (_chandelier(s, rng, 11), 0.02, 0.20), *back)
    return fade(np.tanh(1.3 * _in_ballroom(unit(dry), rng, 0.30)), 0.0005, 1.0)


def clock_right(rng):
    """Twelve strokes, each softer than the one before, and from one to the next the sad third of the bell turns into a glad one."""
    s, out = 15.0, []
    for k in range(12):
        u = k / 11
        one = lowpass(stroke(4.2, rng, 'G2', 5.0 - 1.5 * u, MINOR + (MAJOR - MINOR) * u, soft=u), 7000 * (1 - u) + 900 * u)
        one *= 10 ** (-1.75 * k / 20) / np.sqrt((one[:samples(0.5)] ** 2).mean())
        if k < 11:
            one *= curve(4.2, (0, 1), (0.96, 1), (1.5, 0.45), (4.2, 0.1))                      # the next one takes over
        out.append((one, 1.02 * k, 1))
    dawn = [(glass(note, 4.0, rng), at, 0.022) for note, at in (('G4', 10.7), ('B4', 11.2), ('D5', 11.7))]
    return fade(_in_ballroom(layer(s, (unit(layer(s, *out)), 0, 1), *dawn), rng, 0.30, 4.6), 0.0008, 2.6)


def ring_turn(rng):
    """Brass runs on brass and falls into the next notch."""
    run = band(noise(0.17, rng), 900, 5200) * (0.6 + 0.4 * wander(0.17, 80, rng)) * curve(0.17, (0, 0.2), (0.05, 1), (0.17, 0.5))
    notch = unit(metal(0.5, rng.uniform(395, 420), 0.32, rng, 7)) + 0.5 * thump(0.5, 230, 130, 0.06)
    return fade(layer(0.65, (unit(run), 0.0, 0.30), (tick(rng, 1500), 0.12, 0.6), (notch, 0.155, 0.8)), 0.002, 0.2)


def ring_lock(rng):
    """It was right: a heavy click, and the ring goes on humming like a bowl that somebody has touched."""
    s = 3.2
    t = times(s)
    bowl = sum(a * np.exp(-6.91 / d * t) * (np.sin(TAU * f * t) + 0.7 * np.sin(TAU * f * 1.0016 * t + 1))
               for f, d, a in ((hz('G3'), 4.5, 0.8), (hz('D4'), 4.0, 0.9), (hz('G4'), 3.4, 1.0), (hz('B4'), 2.8, 0.5), (hz('D5'), 2.0, 0.25)))
    bowl = unit(bowl) * np.minimum(1, t / 0.07)
    dry = layer(s, (latch(rng, 610), 0, 0.8), (slam(rng, 110, 0.12), 0.004, 0.55), (latch(rng, 1240), 0.07, 0.4), (bowl, 0.05, 0.75))
    return fade(in_room(dry, rng, 1.6, 0.16), 0.0008, 1.0)


SOUNDS = {f.__name__: f for f in (clock_wrong, clock_right, ring_turn, ring_lock)}
