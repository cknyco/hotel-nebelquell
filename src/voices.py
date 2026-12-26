"""Voices from a glottal pulse, breath noise and moving formants: the Steeped, and Jhon's short efforts."""
import numpy as np

from synth import SR, band, burst, convolve, curve, fade, layer, lowpass, modes, noise, samples, thump, times, unit, wander

# first four formants of a grown man, Hz
VOWELS = {'a': (720, 1150, 2450, 3500), 'uh': (560, 1200, 2400, 3450), 'eh': (530, 1700, 2450, 3500),
          'o': (480, 860, 2400, 3300), 'u': (320, 780, 2250, 3200), 'ng': (260, 1050, 2150, 3100)}
WIDTHS = np.array([75, 100, 150, 220])
FRAME, HOP = 1024, 256


def _formants(x, vowels, tract, dullness, effort):
    """Filter with formants that glide through `vowels`, a list of (time, name). effort lifts the highs, as strain does."""
    pad = np.concatenate([np.zeros(FRAME), x, np.zeros(FRAME)])
    starts = np.arange(0, len(pad) - FRAME, HOP)
    frames = pad[starts[:, None] + np.arange(FRAME)] * np.hanning(FRAME + 1)[:-1] / 2
    at = (starts - FRAME / 2) / SR
    centres = np.stack([np.interp(at, [t for t, _ in vowels], [VOWELS[v][k] for _, v in vowels]) for k in range(4)], 1)
    centres = centres * tract
    f = np.fft.rfftfreq(FRAME * 2, 1 / SR)
    h = np.ones((len(at), len(f)), complex)
    for k in range(4):
        c = centres[:, k:k + 1]
        h *= c ** 2 / (c ** 2 - f ** 2 + 1j * f * WIDTHS[k] * (1 + dullness))
    h *= (1 + (f / 1300) ** 2) ** (effort / 2) / (1 + (f / 7000) ** 4)
    h /= np.abs(h).max(1, keepdims=True)
    parts = np.fft.irfft(np.fft.rfft(frames, FRAME * 2, axis=1) * h, axis=1)
    out = np.zeros(len(pad) + FRAME)
    for i, part in zip(starts, parts):
        out[i:i + FRAME * 2] += part
    return out[FRAME:FRAME + len(x)]


def voice(seconds, pitch, vowels, rng, breath=0.3, rough=0.2, tract=1.0, dullness=0.3, effort=1.2):
    """pitch: (time, Hz) points. rough: uneven cycles and a growl an octave down."""
    f0 = curve(seconds, *pitch) * (1 + 0.012 * wander(seconds, 6, rng))
    jitter = np.repeat(rng.normal(0, 0.03 * rough, samples(seconds) // 240 + 1), 240)[:samples(seconds)]
    phase = np.cumsum(f0 * (1 + jitter)) / SR
    cycle, u = phase.astype(int), phase % 1
    opening, closing = 0.42, 0.16
    flow = np.where(u < opening, 0.5 - 0.5 * np.cos(np.pi * u / opening),
                    np.where(u < opening + closing, np.cos(np.pi / 2 * (u - opening) / closing), 0))
    strength = 1 + rough * rng.uniform(-0.6, 0.6, cycle[-1] + 1)
    strength[::2] *= 1 - 0.55 * rough
    pulse = np.diff(flow * strength[cycle], prepend=0)
    air = noise(seconds, rng) * (0.35 + 0.65 * flow)
    source = pulse / pulse.std() + breath * band(air, 300, 7000) / 0.4
    return _formants(source, vowels, tract, dullness, effort)


def _wet(x, rng, amount, rate=17):
    """Liquid in the throat: irregular flutter."""
    seconds = len(x) / SR
    return x * (1 - amount * (0.5 + 0.5 * wander(seconds, rate, rng)) ** 2)


def chalk(seconds, count, rng, lo=900, hi=6500):
    """Mineral crust cracking: many small dry breaks."""
    grain = burst(0.02, lo, hi, 0.008, rng) + 0.6 * modes(0.02, [lo * 1.7, lo * 2.9], [0.02, 0.012], [1, 0.7])
    hits = np.zeros(samples(seconds))
    np.add.at(hits, rng.integers(0, len(hits) - len(grain), count), rng.pareto(2.2, count) + 0.15)
    return unit(convolve(hits, grain)[:len(hits)])


def _steeped(seconds, pitch, vowels, rng, breath, rough, attack, release, wet=0.5, crust=0.05):
    x = voice(seconds, pitch, vowels, rng, breath, rough, tract=rng.uniform(0.84, 0.92), dullness=0.8, effort=1.4)
    chest = lowpass(x, 180) * 0.35
    x = fade(unit(_wet(x, rng, wet) + chest), attack, release)
    return x + crust * chalk(seconds, int(12 * seconds), rng)


def steeped_moan(rng):
    seconds, base = rng.uniform(1.8, 2.6), rng.uniform(58, 78)
    route = [('ng', 'uh', 'o'), ('u', 'o', 'uh'), ('uh', 'ng', 'u')][rng.integers(3)]
    return _steeped(seconds, ((0, base * 0.9), (0.4 * seconds, base * rng.uniform(1.1, 1.3)), (seconds, base * 0.75)),
                    [(k * seconds / 2.2, v) for k, v in enumerate(route)], rng, 0.7, 0.6, 0.35, 0.9)


def steeped_alert(rng):
    base = rng.uniform(80, 98)
    return _steeped(1.2, ((0, base * 0.8), (0.3, base * 1.5), (1.2, base * 0.8)), [(0, 'ng'), (0.25, 'a'), (0.9, 'uh')],
                    rng, 0.6, 0.8, 0.06, 0.5, wet=0.4)


def steeped_lunge(rng):
    base = rng.uniform(88, 108)
    return _steeped(0.9, ((0, base), (0.25, base * 1.75), (0.9, base * 0.9)), [(0, 'uh'), (0.2, 'a'), (0.8, 'eh')],
                    rng, 0.8, 1.0, 0.03, 0.35, wet=0.35, crust=0.1)


def steeped_bite(rng):
    """Growl through cloth with a dull clamp of the jaw; nothing wetter than that."""
    growl = _steeped(0.9, ((0, 92), (0.5, 105), (0.9, 74)), [(0, 'uh'), (0.12, 'ng'), (0.6, 'ng')], rng, 0.5, 1.0, 0.02,
                     0.4)
    clamp = burst(0.09, 200, 1600, 0.05, rng)
    cloth = burst(0.3, 900, 3800, 0.22, rng)
    return layer(0.9, (growl, 0, 0.8), (clamp, 0.08, 0.6), (thump(0.15, 150, 80, 0.1), 0.08, 0.6), (cloth, 0.1, 0.22))


def steeped_hurt(rng):
    base = rng.uniform(85, 115)
    return _steeped(0.7, ((0, base * 1.5), (0.7, base * 0.7)), [(0, 'eh'), (0.3, 'uh'), (0.7, 'ng')], rng, 0.7, 0.9,
                    0.01, 0.35, crust=0.14)


def steeped_fall(rng):
    sigh = _steeped(1.4, ((0, 82), (1.4, 48)), [(0, 'uh'), (0.6, 'u'), (1.4, 'ng')], rng, 1.0, 0.7, 0.05, 0.8)
    body = [(thump(0.4, 110, 45, 0.3), at, g) for at, g in ((0.55, 0.9), (0.78, 0.6))]
    slap = [(burst(0.2, 150, 1800, 0.1, rng), at, g) for at, g in ((0.55, 0.5), (0.78, 0.35))]
    return layer(1.7, (sigh, 0, 0.55), *body, *slap, (chalk(0.8, 70, rng), 0.55, 0.3))


def steeped_rise(rng):
    """Crust gives way first, then the breath comes back."""
    breath = _steeped(1.5, ((0, 50), (1.5, 74)), [(0, 'ng'), (1.0, 'uh'), (1.5, 'o')], rng, 1.1, 0.8, 0.6, 0.4)
    t = times(2.2)
    crack = chalk(2.2, 420, rng, 500, 5000) * np.exp(-((t - 0.55) / 0.4) ** 2)
    slab = [(burst(0.12, 300, 2600, 0.06, rng), at, g) for at, g in ((0.18, 0.7), (0.5, 0.9), (0.86, 0.5))]
    return fade(layer(2.2, (crack, 0, 1.0), (breath, 0.65, 0.5), *slab), 0.002, 0.3)


def step_steeped(rng):
    """One wet drag and a soft slap."""
    drag = burst(0.45, 350, 2600, 0.6, rng) * (1 + 0.6 * wander(0.45, 25, rng))
    drag *= curve(0.45, (0, 0), (0.18, 1), (0.45, 0.1))
    slap = burst(0.12, 120, 1500, 0.07, rng) + 0.6 * thump(0.12, 120, 70, 0.09)
    return fade(layer(0.65, (drag, 0, 1.0), (slap, 0.36, 0.6), (chalk(0.5, 10, rng), 0.05, 0.12)), 0.004, 0.08)


# ---- Jhon: a warm baritone, always short and restrained

def jhon_hurt(rng):
    base = rng.uniform(150, 175)
    x = voice(0.42, ((0, base), (0.07, base * 1.18), (0.42, base * 0.72)), [(0, 'uh'), (0.12, 'a'), (0.42, 'uh')], rng,
              0.35, 0.25)
    return fade(unit(x), 0.012, 0.2)


def jhon_grabbed(rng):
    base = rng.uniform(135, 155)
    x = voice(0.75, ((0, base * 0.9), (0.4, base * 1.2), (0.75, base * 0.85)), [(0, 'ng'), (0.35, 'eh'), (0.75, 'ng')],
              rng,
              0.4, 0.45)
    cloth = burst(0.5, 700, 3500, 0.4, rng) * (0.6 + 0.4 * wander(0.5, 9, rng))
    return layer(0.85, (fade(unit(x), 0.04, 0.3), 0, 1), (cloth, 0.05, 0.12))


def jhon_die(rng):
    """He breathes out and goes down; quiet, as the picture fades."""
    x = voice(1.5, ((0, 138), (0.3, 142), (1.5, 88)), [(0, 'uh'), (0.6, 'uh'), (1.5, 'u')], rng, 0.8, 0.2)
    x = unit(x) * curve(1.5, (0, 0), (0.08, 1), (0.6, 0.5), (1.5, 0))
    return layer(2.4, (x, 0, 0.8), (thump(0.4, 95, 48, 0.3), 1.05, 0.6), (burst(0.3, 100, 1200, 0.16, rng), 1.05, 0.3),
                 (burst(0.4, 100, 900, 0.2, rng), 1.32, 0.22))


SOUNDS = {f.__name__: f for f in (steeped_moan, steeped_alert, steeped_lunge, steeped_bite, steeped_hurt, steeped_fall,
                                  steeped_rise, step_steeped, jhon_hurt, jhon_grabbed, jhon_die)}
