"""Bells: the four tuned bathhouse bells and Herr Glocke's cracked bronze."""
import numpy as np

from instruments import chain_hit
from synth import TAU, band, burst, fade, hz, layer, lowpass, metal, noise, samples, times, unit

# (ratio to the strike note, loudness, ring time): hum, prime, minor third, fifth, octave and the upper partials
SOUND_BELL = ((0.5, 0.55, 1.0), (1, 1.0, 0.72), (1.19, 0.6, 0.6), (1.5, 0.3, 0.42), (2, 0.85, 0.4), (2.52, 0.3, 0.24),
              (3.01, 0.32, 0.18), (4.12, 0.22, 0.12), (5.43, 0.15, 0.08), (6.8, 0.1, 0.05))


def bell(prime, t60, rng, seconds, partials=SOUND_BELL, split=0.0009):
    """Every partial is a close pair, so the tone beats as it dies."""
    t = times(seconds)
    out = np.zeros(len(t))
    for ratio, amp, ring in partials:
        f = prime * ratio
        if f < 16000:
            pair = np.sin(TAU * f * t) + 0.6 * np.sin(TAU * f * (1 + split * rng.uniform(0.5, 1.5)) * t + 1)
            out += amp * np.exp(-6.91 / (t60 * ring) * t) * pair
    clapper = burst(seconds, 1500, 9000, 0.02, rng)
    return fade(unit(unit(out) + 0.18 * clapper), 0.0008, 0.25 * seconds)


def bell_lark(rng):
    """Small, bright and quick, with a fast flutter."""
    partials = ((1, 1.0, 1.0), (1.52, 0.35, 0.5), (2.02, 0.7, 0.55), (2.96, 0.5, 0.3), (4.3, 0.3, 0.15))
    return bell(hz('C6'), 1.9, rng, 1.9, partials, split=0.006)


def bell_blackbird(rng):
    """Clear and round, slow beat."""
    partials = ((0.5, 0.25, 1.0), (1, 1.0, 1.0), (1.34, 0.3, 0.6), (2, 0.5, 0.45), (3, 0.2, 0.2))
    return bell(hz('A5'), 2.8, rng, 2.8, partials, split=0.0012)


def bell_stag(rng):
    """Horn-like, with a strong fifth."""
    partials = ((0.5, 0.45, 1.0), (1, 1.0, 0.8), (1.5, 0.8, 0.7), (2, 0.7, 0.45), (3, 0.4, 0.25), (4.1, 0.15, 0.1))
    return bell(hz('E5'), 3.6, rng, 3.4, partials, split=0.0016)


def bell_ox(rng):
    """Largest: heavy hum an octave below, long tail."""
    partials = ((0.5, 0.6, 1.0), (1, 1.0, 0.9), (1.19, 0.7, 0.6), (1.5, 0.25, 0.4), (2, 0.55, 0.35), (2.6, 0.2, 0.2),
                (3.05, 0.2, 0.15))
    return bell(hz('A4'), 5.2, rng, 4.5, partials, split=0.0022)


# ---- Herr Glocke. His strike note sits between D sharp and E, so it grates against music in E.

GLOCKE_NOTE = 159.0
CRACKED = ((0.49, 0.75, 1.0), (1, 1.0, 0.7), (1.225, 0.8, 0.62), (1.46, 0.45, 0.5), (1.93, 1.1, 0.42), (2.37, 0.75, 0.34),
           (2.71, 0.6, 0.28), (3.34, 0.4, 0.2), (4.05, 0.35, 0.16), (5.2, 0.28, 0.12), (6.6, 0.2, 0.09),
           (8.3, 0.14, 0.06))


def cracked_bell(seconds, t60, rng, note=GLOCKE_NOTE, rattle=0.5, sag=0.0):
    """Wide pairs from the split wall, and crack edges that buzz while the low partials still swing hard."""
    t = times(seconds)
    phase = np.cumsum(note * (1 - sag * (t / seconds) ** 1.5)) / 48000
    out = np.zeros(len(t))
    for ratio, amp, ring in CRACKED:
        ratio *= rng.uniform(0.996, 1.004)
        split = rng.uniform(0.006, 0.017)
        start = rng.uniform(0, TAU)                                 # scattered phases: a full body instead of one spike
        pair = np.sin(TAU * ratio * phase + start) + 0.75 * np.sin(TAU * ratio * (1 + split) * phase + start + 1)
        out += amp * np.exp(-6.91 / (t60 * ring) * t) * pair
    out = np.tanh(2.0 * unit(out))
    edges = np.maximum(0, unit(lowpass(out, 420)) - 0.12)
    buzz = np.tanh(1.5 * unit(band(edges * noise(seconds, rng), 700, 6500)))
    clap = np.tanh(2 * burst(seconds, 250, 5000, 0.045, rng))
    return fade(np.tanh(out + 0.6 * rattle * buzz + 0.35 * clap), 0.001, 0.25 * seconds)


def glocke_toll(rng):
    return cracked_bell(4.6, 4.8, rng, GLOCKE_NOTE * rng.uniform(0.995, 1.005))


def glocke_hit(rng):
    """Short clank on the helmet, no hum."""
    ring = cracked_bell(1.1, 1.3, rng, GLOCKE_NOTE * rng.uniform(1.9, 2.3), rattle=0.8)
    return layer(1.1, (ring, 0, 0.7), (metal(1.1, rng.uniform(620, 820), 0.5, rng), 0, 0.25),
                 (burst(0.05, 1500, 9000, 0.02, rng), 0, 0.5))


def glocke_stunned(rng):
    """A long toll that sags in pitch while the chain drops."""
    toll = cracked_bell(6.0, 7.5, rng, GLOCKE_NOTE * 1.03, rattle=0.8, sag=0.17)
    second = cracked_bell(4.6, 4.5, rng, GLOCKE_NOTE * 0.86, rattle=0.7, sag=0.12)
    return layer(6.0, (toll, 0, 1), (second, 1.15, 0.55), (chain_hit(rng, 0.8), 0.7, 0.3),
                 (chain_hit(rng, 0.9), 1.3, 0.35))


def glocke_recover(rng):
    """Metal groans as he straightens, then one low stroke."""
    t = times(2.6)
    groan = sum(np.sin(TAU * np.cumsum(f * (0.8 + 0.2 * np.minimum(1, t / 1.5))) / 48000) / k
                for k, f in enumerate((78, 159, 233, 371, 540), 1))
    groan = unit(groan * (1 + 0.8 * unit(lowpass(noise(2.6, rng), 28)))) * np.exp(-((t - 1.0) / 0.5) ** 2)
    return layer(3.4, (groan, 0, 0.5), (chain_hit(rng, 0.7), 0.5, 0.25), (chain_hit(rng, 0.7), 1.1, 0.3),
                 (cracked_bell(1.8, 2.6, rng, GLOCKE_NOTE * 0.94), 1.6, 0.8))


def glocke_step(rng):
    """Lead-soled boot, wet, with a drag of chain."""
    t = times(0.8)
    weight = np.sin(TAU * np.cumsum(50 + 60 * np.exp(-t * 35)) / 48000) * np.exp(-t * 14)
    knock = metal(0.8, rng.uniform(170, 215), 0.35, rng, 6)
    return fade(layer(0.8, (weight, 0, 0.7), (burst(0.3, 170, 1500, 0.14, rng), 0, 1.0), (knock, 0.004, 0.8),
                      (burst(0.25, 1200, 5000, 0.14, rng), 0.05, 0.08),
                      (chain_hit(rng, 0.4), rng.uniform(0.12, 0.2), 0.12)),
                0.001, 0.2)


def glocke_swing(rng):
    """Chain through the air: a whoosh that rises and falls, links ticking against each other."""
    t = times(1.0)
    sweep = np.exp(-((t - 0.42) / 0.16) ** 2)
    air = band(noise(1.0, rng), 180, 900) * sweep + 0.6 * band(noise(1.0, rng), 900, 3200) * sweep ** 2.5
    links = sum(np.roll(np.pad(chain_hit(rng, 0.3), (0, samples(1.0) - samples(0.3))), samples(at)) * g
                for at, g in ((0.05, 0.4), (0.25, 0.7), (0.4, 1.0), (0.52, 0.6)))
    return fade(unit(air) + 0.3 * links, 0.02, 0.2)


SOUNDS = {f.__name__: f for f in (bell_lark, bell_blackbird, bell_stag, bell_ox, glocke_toll, glocke_hit, glocke_stunned,
                                  glocke_recover, glocke_step, glocke_swing)}
