"""DSP building blocks for all sound: noise, filters, modal sounds, reverb and a stereo canvas. NumPy only.

Loops are built on a ring: notes, filters and reverb tails that run past the end wrap round to the start (wrap=True).
"""
import zlib
from functools import lru_cache

import numpy as np

SR = 48000
TAU = 2 * np.pi
NOTE_STEPS = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}


def rng_for(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


def samples(seconds):
    return int(round(seconds * SR))


def times(seconds):
    return np.arange(samples(seconds)) / SR


def hz(note):
    """'A4' -> 440.0, 'C#5', 'Bb3'."""
    accidental = {'#': 1, 'b': -1}.get(note[1], 0)
    return 440.0 * 2 ** ((NOTE_STEPS[note[0]] + accidental) / 12 + int(note[-1]) - 4)


def unit(x):
    return x / np.abs(x).max()


@lru_cache(maxsize=None)
def fast_len(n):
    """Smallest length >= n with only the factors 2, 3 and 5, for quick FFTs."""
    while True:
        rest = n
        for p in (2, 3, 5):
            while rest % p == 0:
                rest //= p
        if rest == 1:
            return n
        n += 1


# ---- filters: complex responses of analogue filters, so they are causal and keep attacks sharp

def filtered(x, response, wrap=False):
    size = len(x) if wrap else fast_len(len(x) + SR // 4)
    h = response(np.maximum(np.fft.rfftfreq(size, 1 / SR), 1e-3))
    spectrum = np.fft.rfft(x, size, axis=0)
    return np.fft.irfft((spectrum.T * h).T, size, axis=0)[:len(x)]


def _butterworth(order):
    poles = np.exp(1j * np.pi * (2 * np.arange(order) + order + 1) / (2 * order))
    return lambda s: 1 / np.prod([s - p for p in poles], axis=0)


def lowpass(x, fc, order=2, wrap=False):
    h = _butterworth(order)
    return filtered(x, lambda f: h(1j * f / fc), wrap)


def highpass(x, fc, order=2, wrap=False):
    h = _butterworth(order)
    return filtered(x, lambda f: h(fc / (1j * f)), wrap)


def band(x, lo, hi, order=2, wrap=False):
    return highpass(lowpass(x, hi, order, wrap), lo, order, wrap)


def resonate(x, fc, q, wrap=False):
    return filtered(x, lambda f: (1j * f * fc / q) / (fc ** 2 - f ** 2 + 1j * f * fc / q), wrap)


# ---- signals

def noise(seconds, rng):
    return rng.standard_normal(samples(seconds))


def pink(seconds, rng, wrap=False):
    return unit(filtered(noise(seconds, rng), lambda f: 1 / np.sqrt(np.maximum(f, 20)), wrap))


def wander(seconds, rate, rng):
    """Smooth random curve in -1..1 with about `rate` turns a second; its end meets its start."""
    knots = rng.uniform(-1, 1, max(3, int(seconds * rate * 2)))
    at = np.arange(samples(seconds)) * len(knots) / samples(seconds)
    i = at.astype(int)
    mix = 0.5 - 0.5 * np.cos(np.pi * (at - i))
    return knots[i] * (1 - mix) + knots[(i + 1) % len(knots)] * mix


def curve(seconds, *points):
    """Straight lines through (time, value) points."""
    return np.interp(times(seconds), *zip(*points))


def fade(x, attack, release):
    """Raised-cosine ends, in seconds."""
    a, r = max(2, samples(attack)), max(2, samples(release))
    x = x.copy()
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    fall = 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / (r - 1))
    x[:a] = (x[:a].T * ramp).T
    x[-r:] = (x[-r:].T * fall).T
    return x


def cycles(freq, close=False):
    """Phase in cycles for a frequency curve; close=True bends it to a whole number of cycles for a loop."""
    phase = np.cumsum(freq) / SR
    if close:
        phase += (np.round(phase[-1]) - phase[-1]) * np.arange(1, len(phase) + 1) / len(phase)
    return phase


def modes(seconds, freqs, t60s, amps):
    """Struck body: a sum of dying sines."""
    t = times(seconds)
    return sum(a * np.exp(-6.91 / d * t) * np.sin(TAU * f * t) for f, d, a in zip(freqs, t60s, amps) if f < 20000)


def metal(seconds, base, t60, rng, count=9):
    """Struck plate or bar with inharmonic modes; higher modes die sooner."""
    ratios = np.array([1, 1.58, 2.24, 2.92, 3.87, 5.11, 6.4, 8.2, 10.3, 12.9])[:count] * rng.uniform(0.96, 1.04, count)
    return modes(seconds, base * ratios, t60 / ratios ** 0.6, rng.uniform(0.4, 1, count) / ratios ** 0.35)


def burst(seconds, lo, hi, t60, rng):
    """Band of noise with a hard start and an exponential end."""
    return unit(band(noise(seconds, rng) * np.exp(-6.91 / t60 * times(seconds)), lo, hi))


def thump(seconds, start, end, t60):
    """Low knock that falls in pitch."""
    t = times(seconds)
    return np.sin(TAU * cycles(end + (start - end) * np.exp(-t * 30))) * np.exp(-6.91 / t60 * t)


def convolve(x, ir):
    size = fast_len(len(x) + len(ir) - 1)
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x) + len(ir) - 1]


def strikes(seconds, at, amps, ir):
    """Hit the same body (its impulse response `ir`) many times."""
    hits = np.zeros(samples(seconds))
    at = np.asarray(at)
    inside = (at >= 0) & (at < seconds - 1 / SR)
    np.add.at(hits, (at[inside] * SR).astype(int), np.asarray(amps)[inside])
    return convolve(hits, ir)[:len(hits)]


def layer(seconds, *parts):
    """One-shot from (sound, start, gain) parts."""
    out = np.zeros(samples(seconds))
    for sound, at, gain in parts:
        i = samples(at)
        piece = sound[:len(out) - i]
        out[i:i + len(piece)] += gain * piece
    return out


# ---- space

def room_ir(seconds, t60, rng, bright=1.0, predelay=0.0):
    """Stereo room tail: noise in three bands, the highs dying first."""
    t = times(seconds)
    out = np.zeros((len(t), 2))
    for lo, hi, scale in ((40, 400, 1.15), (400, 2500, 1.0), (2500, 9000, 0.45 * bright)):
        for ch in range(2):
            out[:, ch] += band(noise(seconds, rng), lo, hi) * np.exp(-6.91 / (t60 * scale)
                                                                     * t) * (scale if hi > 5000 else 1)
    out = np.concatenate([np.zeros((samples(predelay), 2)), fade(out, 0.004, seconds * 0.2)])
    return out / np.sqrt((out ** 2).sum(0).mean())


def reverb(x, ir, wrap=False):
    """Wet signal only, stereo. x is mono or stereo."""
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    source = 0.35 * x + 0.325 * x.sum(1, keepdims=True)
    size = len(x) if wrap else fast_len(len(x) + len(ir))
    wet = np.fft.irfft(np.fft.rfft(source, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)
    return wet[:len(x)]


def in_room(x, rng, t60, wet):
    """A mono one-shot with a little room around it, still mono; keeps its length."""
    ir = room_ir(t60 * 1.2, t60, rng)
    return x + wet * np.sqrt(0.5) * reverb(x, ir).sum(1)


class Canvas:
    """Stereo buffer that sounds are placed on by time and pan (-1 left .. 1 right)."""

    def __init__(self, seconds, wrap=True):
        self.seconds, self.wrap = seconds, wrap
        self.buf = np.zeros((samples(seconds), 2))

    def add(self, sound, at, gain=1.0, pan=0.0):
        if sound.ndim == 1:
            angle = (pan + 1) * np.pi / 4
            sound = np.stack([sound * np.cos(angle), sound * np.sin(angle)], 1)
        n, i = len(self.buf), samples(at)
        if self.wrap:
            i %= n
        while len(sound):
            piece = sound[:n - i]
            self.buf[i:i + len(piece)] += gain * piece
            sound, i = sound[len(piece):] if self.wrap else sound[:0], 0
        return self

    def wet(self, ir):
        return reverb(self.buf, ir, self.wrap)
