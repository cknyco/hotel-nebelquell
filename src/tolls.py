"""The blow of Herr Glocke's bell: once enormous and close at the end of the introduction, and shorter in the game.

One body for both: his cracked bronze a fourth below its old note, so the hum lies at 58 Hz and the clashing partials crowd
between 120 and 620 Hz, where small speakers still play. Everything starts on the same sample.
"""
import numpy as np

from bells import CRACKED
from synth import (SR, TAU, band, burst, curve, cycles, fade, highpass, layer, lowpass, metal, noise, resonate, reverb,
                   room_ir, samples, times, unit, wander)
from voices import voice

NOTE = 118.0
BREATH = 0.25              # seconds of drawn-in air before the blow; intro.css waits as long with the picture
CEILING = 10 ** (-1.7 / 20)     # before encoding, which adds up to 1 dB; decoded it peaks just under -0.7 dB
WEIGHT = (0.8, 0.8, 1.1, 1.6, 1.9, 1.9, 1.7, 1.6, 1.5, 1.2, 0.8, 0.5)      # per partial: strong from 150 to 600 Hz
DEEP = 200                 # Hz; below it lies the weight, which the game's version keeps smaller to be heard from far away


def _bronze(seconds, t60, rng, note, sag, deep=1.0):
    """Wide pairs of partials that beat against each other and sink together while they die."""
    t = times(seconds)
    phase = np.cumsum(note * (1 - sag * (t / seconds) ** 1.4)) / SR
    out = np.zeros(len(t))
    for (ratio, amp, ring), weight in zip(CRACKED, WEIGHT):
        ratio *= rng.uniform(0.997, 1.003)
        split, start = rng.uniform(2.5, 7.5) / (note * ratio), rng.uniform(0, TAU)       # 2.5 to 7.5 beats a second
        pair = np.sin(TAU * ratio * phase + start) + 0.8 * np.sin(TAU * ratio * (1 + split) * phase + start + 1)
        fast = np.exp(-6.91 / (t60 * ring ** 0.7) * t) + 0.9 * np.exp(-9 * t)               # the blow itself, then the ring
        out += amp * weight * (deep if note * ratio < DEEP else 1) * fast * pair
    return unit(out)


def blow(seconds, t60, rng, note=NOTE, sag=0.045, deep=1.0):
    """The strike and its bronze, mono: crack, body, falling sub, struck stone, and the split edges that rattle."""
    t = times(seconds)
    bronze = _bronze(seconds, t60, rng, note, sag, deep)
    crack = 0.75 * burst(seconds, 1000, 5200, 0.055, rng) + 0.55 * unit(metal(seconds, rng.uniform(1150, 1300), 0.55, rng, 7))
    drop = np.sin(TAU * cycles(35 + 42 * np.exp(-t * 5.5))) * np.exp(-t * 4.6)
    stone = unit(lowpass(burst(seconds, 45, 420, 0.32, rng), 500)) + 0.5 * burst(seconds, 180, 900, 0.09, rng)
    body = 1.15 * bronze + deep * 0.5 * drop + 0.6 * stone + 0.6 * crack
    drive = 1.2 + 5.0 * np.exp(-t * 7)                                                       # slams first, then lets go
    body = np.tanh(drive * body) / np.tanh(drive)
    edges = np.maximum(0, unit(lowpass(bronze, 460)) - 0.10)
    rattle = unit(band(edges * noise(seconds, rng), 650, 5200)) * (0.35 + 0.65 * np.exp(-t * 1.2))
    return body + 0.34 * rattle


def _groan(seconds, rng):
    """Metal under load: narrow bands of friction that sink and swell, one after the other."""
    t = times(seconds)
    out = np.zeros(len(t))
    for f, g in ((174, 1.0), (233, 0.9), (311, 0.7), (457, 0.45), (690, 0.2)):
        glide = f * (1 - 0.07 * t / seconds + 0.008 * wander(seconds, 1.2, rng))
        grip = np.maximum(0, wander(seconds, 1.6, rng)) ** 1.5 * (0.7 + 0.3 * np.sin(TAU * cycles(17 + 5 * wander(seconds, 0.8, rng))))
        out += g * np.sin(TAU * cycles(glide) + 1.4 * np.sin(TAU * cycles(glide / 2))) * grip
    return unit(out) * curve(seconds, (0, 0), (0.5, 0.4), (2.2, 1), (5, 0.6), (seconds, 0))


def _house(seconds, rng):
    """Glass and lamps shiver after the blow, then dust and grit come down."""
    out = np.zeros(samples(seconds))
    for _ in range(9):                                                                        # panes and lamps, each with its own shiver
        f, rate, at = rng.uniform(1900, 5600), rng.uniform(11, 23), rng.uniform(0.03, 0.25)
        pane = unit(metal(0.12, f, 0.09, rng, 4))
        while at < rng.uniform(1.4, 3.2):
            i = samples(at)
            out[i:i + len(pane)] += pane[:len(out) - i] * np.exp(-1.7 * at) * rng.uniform(0.4, 1)
            at += rng.uniform(0.8, 1.3) / rate * (1 + 0.35 * at)
    grains = np.zeros(len(out))
    at = rng.gamma(2.2, 0.75, 420)
    at = at[at < seconds - 0.1]
    np.add.at(grains, (at * SR).astype(int), rng.pareto(2.5, len(at)) + 0.1)
    grit = unit(resonate(grains, 2600, 1.2) + resonate(grains, 1100, 2))
    return unit(out) + 0.45 * grit


def limited(x, ceiling, hold=0.0015):
    """Look-ahead limiter for the peaks between the samples too: the gain dips smoothly over `hold` seconds around each."""
    size = len(x) + SR // 10
    fine = np.abs(np.fft.irfft(np.fft.rfft(x, size, axis=0), 4 * size, axis=0) * 4)[:4 * len(x)]
    level = fine.reshape(len(x), 4, -1).max((1, 2)) if x.ndim == 2 else fine.reshape(len(x), 4).max(1)
    need = np.minimum(1, ceiling / np.maximum(level, 1e-9))
    n = samples(hold)
    lowest = np.lib.stride_tricks.sliding_window_view(np.pad(need, n, mode='edge'), 2 * n + 1).min(1)
    window = np.hanning(n + 2)[1:-1]
    smooth = np.convolve(np.pad(lowest, n // 2, mode='edge'), window / window.sum(), mode='same')[n // 2:n // 2 + len(x)]
    return (x.T * np.minimum(smooth, lowest.max())).T


def intro_toll(rng):
    """Air drawn in, the blow, a house that shakes, an answer from far below, and at the very end somebody hums. Stereo."""
    ring = 10.0
    near = blow(ring, 9.5, rng)
    wide = np.stack([near, near], 1)
    side = 0.22 * band(_bronze(ring, 8.0, rng, NOTE * 1.004, 0.045), 200, 4000)              # the same bronze, not quite in step
    wide += np.stack([side, -side], 1)
    t = times(ring)
    house, groan = _house(ring, rng), _groan(ring, rng)
    wide += 0.13 * np.stack([house, np.roll(house, samples(0.011))], 1) + 0.26 * np.stack([groan, 0.8 * groan], 1)
    stone = reverb(wide * (np.exp(-t * 1.5) + 0.12)[:, None], room_ir(7.0, 6.5, rng, 0.45, predelay=0.028))
    below = lowpass(blow(6.0, 7.5, rng, NOTE * 0.71, 0.06), 430)
    answer = np.zeros_like(wide)
    answer[samples(4.05):] = reverb(np.pad(unit(below), (0, samples(ring - 4.05) - len(below)))[:, None].repeat(2, 1)
                                    if len(below) < samples(ring - 4.05) else unit(below)[:samples(ring - 4.05), None].repeat(2, 1),
                                    room_ir(6.0, 5.0, rng, 0.3, predelay=0.05))
    answer *= 0.20 / np.abs(answer).max()
    out = wide + 0.42 * stone / np.abs(stone).max() + answer
    out = np.tanh(1.25 * highpass(out / np.abs(out).max() * 1.9, 24))
    hum = voice(2.3, ((0, 66), (0.9, 71), (2.3, 60)), [(0, 'ng'), (1.2, 'u'), (2.3, 'ng')], rng, 0.9, 0.35, 0.86, 0.9, 0.9)
    hum = fade(unit(hum), 0.7, 0.9)
    out *= curve(ring, (0, 1), (5.5, 1), (8.4, 0.12), (ring, 0))[:, None] ** 1.2              # room for the hum at the end
    out[-len(hum):] += 0.055 * hum[:, None]
    air = band(noise(BREATH, rng), 500, 5200) + 0.8 * resonate(noise(BREATH, rng), 1500, 3)
    air = unit(air) * curve(BREATH, (0, 0), (0.17, 0.55), (0.235, 1), (0.242, 0), (BREATH, 0)) ** 1.6
    return limited(np.concatenate([0.24 * np.stack([air, 0.85 * np.roll(air, 40)], 1), 1.15 * out]), CEILING)


def glocke_toll(rng):
    """In the house: the same blow, shorter and dry enough to place, with less of the room."""
    x = blow(5.2, 5.6, rng, NOTE * rng.uniform(0.994, 1.006), 0.03, deep=0.45)
    x = layer(5.2, (x, 0, 1.0), (_house(5.2, rng), 0, 0.05), (_groan(5.2, rng), 0, 0.10))
    ir = room_ir(3.4, 2.8, rng, 0.4, predelay=0.02)
    x = x + 0.22 * unit(reverb(x, ir).sum(1))
    return fade(np.tanh(1.4 * unit(x)), 0.0005, 2.2)


SOUNDS = {f.__name__: f for f in (glocke_toll,)}
