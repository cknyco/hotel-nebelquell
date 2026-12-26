"""Musical instruments, all synthesised: felt piano, zither, bowed glass, string section, horn, choir and drums.

Each returns one note with a peak of about 1. Notes are names ('E4') or frequencies in Hz.
"""
import numpy as np

from synth import (SR, TAU, band, burst, cycles, fade, highpass, hz, lowpass, metal, modes, noise, resonate, samples,
                   times, unit, wander)

TABLE = 4096


def pitch(note):
    return hz(note) if isinstance(note, str) else note


def felt_piano(note, seconds, rng, vel=0.5):
    """Two slightly unequal strings per note, soft hammer, quick first decay and a long second one."""
    f0, t = pitch(note), times(seconds + 0.35)
    stiffness = 3.5e-4 * (f0 / 261) ** 1.4
    out = np.zeros(len(t))
    for n in range(1, 25):
        f = n * f0 * np.sqrt(1 + stiffness * n * n)
        if f > 9000:
            break
        amp = abs(np.sin(np.pi * n / 8.3)) / n ** 0.9 * np.exp(-f / (650 + 1500 * vel))
        ring = 9 * (220 / f0) ** 0.5 / (1 + (f / 1400) ** 1.1)
        decay = 0.72 * np.exp(-6.91 / (ring * 0.35) * t) + 0.28 * np.exp(-6.91 / ring * t)
        beat = 2 ** (rng.uniform(0.3, 1.1) / 1200)
        out += amp * decay * (np.sin(TAU * f * t) + 0.8 * np.sin(TAU * f * beat * t + 0.4))
    hammer = lowpass(noise(0.05, rng), 420) * np.exp(-times(0.05) * 120)
    out = unit(out)
    out[:len(hammer)] += 0.10 * unit(hammer)
    return fade(out, 0.003, 0.33)


def zither(note, seconds, rng, vel=0.5):
    """Plucked double string on a small wooden box."""
    f0, t = pitch(note), times(seconds + 0.2)
    glide = cycles(f0 * (1 + 0.004 * vel * np.exp(-t * 25)))
    out = np.zeros(len(t))
    for n in range(1, 40):
        f = n * f0 * np.sqrt(1 + 6e-5 * n * n)
        if f > 11000:
            break
        amp = abs(np.sin(np.pi * n * 0.13)) / n ** 0.8 * np.exp(-f / (1200 + 5000 * vel))
        ring = 5.5 / (1 + (f / 900) ** 0.9)
        beat = 2 ** (rng.uniform(1, 3) / 1200)
        turn = TAU * f / f0 * glide
        out += amp * np.exp(-6.91 / ring * t) * (np.sin(turn) + 0.6 * np.sin(beat * turn + 1))
    box = sum(g * resonate(out, f, 9) for f, g in ((190, 0.5), (330, 0.4), (560, 0.3)))
    nail = burst(0.02, 2000, 9000, 0.012, rng)
    out = unit(out + box)
    out[:len(nail)] += 0.07 * vel * nail
    return fade(out, 0.0015, 0.18)


def glass(note, seconds, rng, vel=0.5):
    """Wet finger on a glass rim: slow start, nearly pure tone, uneven tremolo."""
    f0, t = pitch(note), times(seconds)
    phase = cycles(f0 * (1 + 0.0012 * wander(seconds, 1.5, rng)))
    tremolo = 1 + 0.16 * wander(seconds, 5, rng) + 0.12 * wander(seconds, 0.8, rng)
    tone = np.sin(TAU * phase) + 0.10 * np.sin(TAU * 2.756 * phase) + 0.05 * np.sin(TAU * 2 * phase)
    rub = unit(resonate(noise(seconds, rng), f0 * 1.003, 60)) * 0.12
    swell = np.minimum(1, (t / (0.32 * seconds)) ** 1.5)
    return fade(unit((tone + rub) * tremolo * swell), 0.2, 0.42 * seconds)


def _table(f0, shape):
    """One cycle of a tone whose harmonics follow shape(frequency)."""
    n = np.arange(1, min(TABLE // 2, int(14000 / f0)) + 1)
    spectrum = np.zeros(TABLE // 2 + 1, complex)
    spectrum[n] = shape(n * f0) / n * np.exp(1j * n * n * 0.7)
    wave = np.fft.irfft(spectrum)
    return wave / np.sqrt((wave ** 2).mean())


def _read(table, phase):
    return np.interp(phase % 1, np.arange(TABLE + 1) / TABLE, np.append(table, table[0]))


def _string_body(edge):
    def shape(f):
        body = 1 + 0.9 * np.exp(-((f - 290) / 60) ** 2) + 0.7 * np.exp(-((f - 520) / 90) ** 2)
        return body * (1 + 0.4 * np.exp(-((f - 1150) / 250) ** 2)) / (1 + (f / edge) ** 2)
    return shape


def strings(note, seconds, rng, edge=900, attack=1.2, release=1.6, players=6, loop=False):
    """String section, stereo. edge: brightness in Hz. loop=True: endless tone that closes on itself."""
    f0 = pitch(note)
    table = _table(f0, _string_body(edge))
    out = np.zeros((samples(seconds), 2))
    for k in range(players):
        cents = rng.normal(0, 5) + 5 * wander(seconds, 0.7, rng) + 4 * wander(seconds, 5.5, rng)
        tone = _read(table, cycles(f0 * 2 ** (cents / 1200), close=loop) + (0 if loop else rng.uniform()))
        tone *= 1 + 0.25 * wander(seconds, 1.1, rng)
        angle = (0.15 + 0.7 * k / max(1, players - 1)) * np.pi / 2
        out += tone[:, None] * [np.cos(angle), np.sin(angle)]
    out = unit(out)
    return out if loop else fade(out, attack, release)


def bow_stroke(note, seconds, rng, vel=0.7):
    """Short, hard bowed low string for driving figures; mono."""
    f0, t = pitch(note), times(seconds)
    cents = rng.normal(0, 4) + 14 * np.exp(-t * 60)
    phase = cycles(f0 * 2 ** (cents / 1200))
    sharp, dull = _read(_table(f0, _string_body(700 + 1800 * vel)), phase), _read(_table(f0, _string_body(350)), phase)
    bite = np.exp(-t * 14)
    grit = band(noise(seconds, rng), 900, 4500) * np.exp(-t * 45) * 0.25
    return fade(unit((sharp * bite + dull * (1 - bite) + grit) * np.exp(-t * 3.2 / seconds)), 0.006, 0.4 * seconds)


def horn(note, seconds, rng, vel=0.5, attack=0.18):
    """Long wooden horn: the tone opens as the breath rises."""
    f0, t = pitch(note), times(seconds)
    breath = np.minimum(1, t / attack) * (0.86 + 0.14 * np.cos(np.pi * np.minimum(1, t / seconds)))
    breath *= 1 + 0.05 * wander(seconds, 4, rng)
    cents = -45 * np.exp(-t / attack * 3) + 3 * wander(seconds, 3, rng)
    phase = cycles(f0 * 2 ** (cents / 1200))
    dark = _table(f0, lambda f: 1 / (1 + (f / 420) ** 3))
    open_ = _table(f0, lambda f: 1 / (1 + (f / (700 + 1300 * vel)) ** 2.4))
    air = band(noise(seconds, rng), 500, 2500) * 0.02
    tone = _read(dark, phase) * (1 - breath) + _read(open_, phase) * breath + air
    return fade(unit(tone * breath), 0.03, min(0.5, 0.4 * seconds))


def choir(note, seconds, rng, attack=2.5, release=3.0):
    """Distant closed voices, stereo."""
    def closed_oo(f):
        return sum(g / (1 + ((f - c) / w) ** 2) for c, w, g in ((330, 90, 1), (760, 120, 0.35), (2400, 300, 0.04)))
    f0 = pitch(note)
    table = _table(f0, closed_oo)
    out = np.zeros((samples(seconds), 2))
    for k in range(7):
        cents = rng.normal(0, 9) + 9 * wander(seconds, 0.6, rng) + 12 * wander(seconds, 4.5, rng)
        tone = _read(table, cycles(f0 * 2 ** (cents / 1200)) + rng.uniform()) * (1 + 0.3 * wander(seconds, 0.9, rng))
        angle = rng.uniform(0.1, 0.9) * np.pi / 2
        out += tone[:, None] * [np.cos(angle), np.sin(angle)]
    return fade(unit(out), attack, release)


def drum(rng, base=58, t60=0.9, vel=0.8):
    """Large skin drum."""
    seconds = t60 * 1.3
    t = times(seconds)
    glide = cycles(base * (1 + 0.35 * vel * np.exp(-t * 28)))
    ratios, amps = (1, 1.59, 2.14, 2.65, 3.16, 4.06), (1, 0.55, 0.4, 0.28, 0.2, 0.14)
    skin = sum(a * np.exp(-6.91 / t60 * r ** 0.8 * t) * np.sin(TAU * r * glide) for r, a in zip(ratios, amps))
    stick = burst(seconds, 150, 1800 + 2500 * vel, 0.05, rng)
    return fade(np.tanh(1.4 * (skin + 0.45 * vel * stick)), 0.001, 0.2 * seconds)


def chain_hit(rng, seconds=0.5, vel=0.7):
    """A handful of iron links falling together."""
    out = np.zeros(samples(seconds))
    for at in np.sort(rng.exponential(0.035, rng.integers(5, 9))):
        link = metal(0.18, rng.uniform(1300, 2900), 0.16, rng, 6) * rng.uniform(0.3, 1)
        i = samples(at)
        out[i:i + len(link)] += link[:len(out) - i]
    return fade(unit(out), 0.0005, 0.1) * vel


def tick(rng, base=1800):
    """Dry clockwork tick."""
    return fade(unit(modes(0.09, [base, base * 1.7, base * 2.9], [0.05, 0.03, 0.02], [1, 0.6, 0.4])
                     + 0.5 * burst(0.09, 2500, 9000, 0.006, rng)), 0.0003, 0.03)


def bowed_metal(freq, seconds, rng):
    """Iron plate drawn with a bow: a few narrow bands that wake one after the other."""
    out = np.zeros(samples(seconds))
    for ratio in (1, 1.51, 2.27, 3.42, 4.9):
        partial = unit(resonate(noise(seconds, rng), freq * ratio * rng.uniform(0.98, 1.02), 140))
        out += partial * (0.5 + 0.5 * wander(seconds, 0.6, rng)) ** 1.5 / ratio ** 0.7
    return fade(unit(highpass(out, 60)), 0.4 * seconds, 0.45 * seconds)
