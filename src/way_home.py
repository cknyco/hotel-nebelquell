"""After the ending "midnight": the night train to the sea, and the melody of the two men once, on one guitar with nylon strings, outdoors, in
the evening. Neither is a loop. It is the only place in the game where the melody comes home with nobody waiting for it any more.
"""
import numpy as np

from music_intro import ANSWER, FIRST
from score import parse
from synth import (SR, band, burst, curve, cycles, fade, hz, lowpass, modes, noise, pink, resonate, reverb, rng_for, room_ir, samples, thump,
                   times, unit, wander)

MELODY = f'{FIRST} {ANSWER} B4:2.5 A4:.5 B4:3 F#5:2 E5:1 D5:3 C5:2 B4:1 A4:3 G4:6'
BEAT = 0.60
# how much longer than that the beats of each bar are: he breathes at the end of a line, and takes his time to come home
BARS = (1.05, 1, 1, 1.06, 1, 1, 1.02, 1.12, 1.03, 1, 1, 1.05, 1.05, 1.13, 1.28, 1.5)
# the thumb, and what the other fingers pick
CHORDS = ('G2 D3 G3 D4', 'B2 D3 G3 D4', 'C3 G3 C4 G4', 'E2 B2 G3 E4', 'A2 E3 A3 E4', 'G2 E3 B3 E4', 'D3 A3 D4 F#4', 'D3 A3 C4 F#4',
          'G2 D3 G3 D4', 'B2 D3 G3 D4', 'B2 F#3 B3 D4', 'E2 B2 G3 B3', 'A2 E3 G3 E4', 'D3 A3 C4 F#4', 'G2 D3 G3 B3', '')
PICKING = ((1, 1), (1.5, 2), (2, 3), (2.5, 2))               # beat, string of the chord; the thumb plays on one
END = 34.5                                                    # seconds in all


def pluck(note, seconds, rng, vel=0.5, spot=0.19, vibrato=0.0):
    """One nylon string (Karplus and Strong): a short burst of noise runs round and round in it and loses its highs on the way. The string
    swings up and down and to and fro, and the second dies more slowly, so the tone first sinks and then sings."""
    f0, n = hz(note), samples(seconds)
    long = SR / f0
    start = lowpass(noise(long / SR + 0.02, rng), 900 + 3200 * vel)[:int(long)]
    start = start - start.mean()
    start = start - np.roll(start, max(1, int(spot * long)))                     # it is plucked near the hole, not in the middle
    out = np.zeros(n)
    for cents, t60, dull, share in ((0.0, 3.4, 0.42, 0.62), (0.7, 9.0, 0.32, 0.38)):
        period, dull = long * 2 ** (-cents / 1200), dull * min(1, (196 / f0) ** 0.6)
        keep = 10 ** (-3 * period / SR / (t60 * (196 / f0) ** 0.3))
        lag = int(period - dull - 0.05)
        part = period - dull - lag                                                # what is left of the way, between two samples
        taps = keep * np.convolve([1 - dull, dull], [1 - part, part])
        y = np.zeros(n + lag + 3)
        first = lag + 3
        y[first:first + len(start)] = start
        for a in range(first, n + first, lag):                                    # one round at a time; it only needs the one before
            b = min(a + lag, len(y))
            back = np.arange(a, b) - lag
            y[a:b] += taps[0] * y[back] + taps[1] * y[back - 1] + taps[2] * y[back - 2]
        out += share * y[first:first + n]
    if vibrato:
        t = times(seconds)
        sway = vibrato * np.clip((t - 0.35) / 0.5, 0, 1) * np.sin(2 * np.pi * 5.1 * t) * SR / 5.1 / (2 * np.pi) * (2 ** (1 / 1200) - 1)
        out = np.interp(np.arange(n) + sway, np.arange(n), out)
    out = unit(out)
    box = sum(g * resonate(out, f, q) for f, q, g in ((101, 9, 0.55), (196, 8, 0.50), (282, 10, 0.22), (405, 9, 0.28), (610, 8, 0.15)))
    knock = modes(0.09, np.array([101, 205, 390]), [0.08, 0.05, 0.03], [1, 0.7, 0.3])
    flesh = lowpass(burst(0.03, 250, 2400, 0.018, rng), 2200)
    out = 0.75 * out + box
    out[:len(knock)] += 0.05 * vel * unit(knock)
    out[:len(flesh)] += 0.045 * unit(flesh)
    return fade(unit(lowpass(out, 5200, order=1)), 0.0015, min(0.6, 0.4 * seconds))


def clock():
    """Beat of the piece -> second."""
    ends = np.concatenate([[0], np.cumsum(BEAT * 3 * np.array(BARS))])
    return lambda beat: float(np.interp(beat, 3 * np.arange(len(ends)), ends)) + 1.6


def evening(rng):
    """Warm air, and very far away the sea: a wave about every seven seconds, each a little different."""
    t = times(END)
    waves = 0.55 + 0.45 * np.sin(2 * np.pi * (t / 7.3 + 0.12 * wander(END, 0.12, rng)))
    out = np.stack([lowpass(pink(END, rng), 420) * (0.35 + 0.65 * waves ** 2) + 0.10 * band(noise(END, rng), 700, 2600) * waves ** 3
                    for _ in range(2)], 1)
    return unit(out) * curve(END, (0, 0), (1.6, 1), (END - 4.5, 1), (END, 0))[:, None]


def mus_terrace(rng):
    at, dry = clock(), np.zeros((samples(END), 2))

    def play(note, beat, until, level, side, **how):
        when = at(beat) + rng.uniform(-0.010, 0.012)
        x = pluck(note, min(at(until) - when + 0.35, END - when - 0.1), rng, **how) * level * rng.uniform(0.93, 1.05)
        i, left = samples(when), np.pi / 4 * (1 + side)
        dry[i:i + len(x)] += (x[:, None] * [np.cos(left), np.sin(left)])[:len(dry) - i]
    for names, start, beats in parse(MELODY):
        last = start + beats == 48
        play(names[0], start, start + beats + (6 if last else 0.4), 0.62 if last else 0.80, 0.10, vel=0.42 if last else 0.60,
             vibrato=7.0 if beats >= 2.5 else 0.0)
    for bar, chord in enumerate(CHORDS):
        strings, soft = chord.split(), 0.80 if bar >= 13 else 1.0
        for k, string in enumerate(strings[:1]):
            play(string, 3 * bar, 3 * bar + (9 if bar == 14 else 3.2), 0.50 * soft, -0.16, vel=0.34)
        for beat, k in PICKING if strings and bar != 14 else ():
            play(strings[k], 3 * bar + beat, 3 * bar + 3.6, (0.30 if beat % 1 == 0 else 0.23) * soft, -0.08 + 0.06 * k, vel=0.30)
    for k, string in enumerate(CHORDS[14].split()[1:]):                           # the last chord, spread by the thumb, and one high harmonic after it
        play(string, 42 + 0.22 * (k + 1), 52, 0.32, -0.08 + 0.06 * k, vel=0.28)
    play('D5', 45, 54, 0.20, 0.12, vel=0.22, spot=0.5)
    play('G5', 45.7, 54, 0.17, 0.16, vel=0.20, spot=0.5)
    wet = reverb(dry, room_ir(1.3, 1.1, rng_for('terrace'), 0.5, predelay=0.018))
    out = dry + 0.075 * unit(wet) * np.abs(dry).max()
    return out + 0.020 * np.abs(out).max() * evening(rng)


# ---- the train

RIDE, BRAKES, STANDS = 18.0, 12.9, 17.3                       # seconds: the whole ride, when it begins to slow down, and when it stands
JOINT = 1.05                                                  # seconds from one rail joint to the next at full speed
AXLES = ((0.0, 1.0), (0.105, 0.82), (0.60, 0.58), (0.705, 0.48))           # of the coach in which one sits, the far ones quieter


def pace(t):
    """Speed, 1 to 0: it slows down evenly and comes to rest gently."""
    k = np.clip((t - BRAKES) / (STANDS - BRAKES), 0, 1)
    return 1 - k


def amb_train(rng):
    """From inside, half asleep: the rails, a little wood that creaks, once a horn far away in the valley. Then it brakes, gently, and stands."""
    t = times(RIDE)
    v = pace(t)
    way = np.cumsum(v) / SR
    out = np.zeros((len(t), 2))

    def put(x, at, gain, pan=0.0):
        i, left = samples(at), np.pi / 4 * (1 + pan)
        x = x[:len(t) - i]
        out[i:i + len(x)] += gain * x[:, None] * [np.cos(left), np.sin(left)]
    roll = np.stack([lowpass(pink(RIDE, rng), 150) for _ in range(2)], 1)
    air = np.stack([band(noise(RIDE, rng), 260, 900) for _ in range(2)], 1)
    shake = (0.85 + 0.15 * wander(RIDE, 0.7, rng))[:, None]
    out += 0.17 * unit(roll) * (v ** 1.3)[:, None] * shake + 0.030 * unit(air) * (v ** 2)[:, None] * shake
    for k in range(int(way[-1] / JOINT) + 1):
        for behind, near in AXLES:
            there = (k + 0.24) * JOINT + behind * 0.52
            i = np.searchsorted(way, there)
            if i >= len(t) or v[i] < 0.06:
                continue
            strong = (0.30 + 0.70 * v[i]) * near * rng.uniform(0.88, 1.08)
            wheel = 0.6 * thump(0.24, 118, 74, 0.10) + 0.55 * lowpass(burst(0.24, 170, 800, 0.055, rng), 650) + 0.30 * modes(0.24, np.array([214, 338, 560]), [0.11, 0.07, 0.04], [1, 0.6, 0.3])
            put(unit(fade(wheel, 0.006, 0.08)), i / SR, 0.46 * strong, -0.25 if near > 0.5 else 0.30)
    for at, base, size in ((3.1, 410, 0.05), (8.7, 360, 0.045), (12.2, 440, 0.04), (15.4, 330, 0.07), (17.35, 280, 0.09)):           # berths and panels
        long = rng.uniform(0.35, 0.6)
        n = times(long)
        slip = np.sin(2 * np.pi * cycles(base * (1 + 0.25 * n / long + 0.04 * wander(long, 14, rng))))
        grain = np.clip(np.sin(2 * np.pi * cycles(38 + 30 * n / long)), 0, 1) ** 3
        put(fade(lowpass(resonate(slip * grain, base * 1.6, 5), 1500), 0.04, 0.12), at, size * 1.6, rng.uniform(-0.5, 0.5))
    seconds = 2.3                                                                                                                # the horn, over the hills
    n = times(seconds)
    horn = sum(a * np.sin(2 * np.pi * cycles(f * h * (1 + 0.002 * wander(seconds, 3, rng)))) for f in (311.1, 370.0) for h, a in ((1, 1), (2, 0.35), (3, 0.12)))
    horn = fade(lowpass(horn, 900) * curve(seconds, (0, 0), (0.25, 1), (0.95, 1), (1.05, 0.25), (1.15, 1), (1.9, 0.9), (seconds, 0)), 0.15, 0.4)
    far = reverb(np.concatenate([horn, np.zeros(samples(3.0))]), room_ir(3.4, 3.0, rng, 0.25, predelay=0.09))
    i = samples(6.6)
    out[i:i + len(far)] += 0.060 * unit(far)[:len(out) - i]
    k = np.clip((t - BRAKES) / (STANDS - BRAKES), 0, 1)
    rub = band(noise(RIDE, rng), 900, 2100) * np.sin(np.pi * k) ** 0.8 * 0.030                                                  # brake blocks, wrapped in felt
    sing = np.sin(2 * np.pi * cycles(1180 - 260 * k)) * np.clip((k - 0.62) / 0.2, 0, 1) * np.clip((0.99 - k) / 0.06, 0, 1) * 0.012
    out += (rub + sing)[:, None] * [0.7, 0.75]
    put(unit(thump(0.5, 70, 44, 0.22)), STANDS - 0.06, 0.15)                                                                    # and it settles back
    hiss = band(noise(0.7, rng), 1200, 4200) * curve(0.7, (0, 0), (0.04, 1), (0.7, 0))
    put(lowpass(hiss, 3000), STANDS + 0.10, 0.035, 0.35)
    return lowpass(out, 3800) * curve(RIDE, (0, 0), (1.2, 1), (RIDE - 0.4, 1), (RIDE, 0))[:, None]


SOUNDS = {'mus_terrace': mus_terrace, 'amb_train': amb_train}
