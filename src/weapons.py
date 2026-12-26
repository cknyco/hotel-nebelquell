"""Weapons and impacts. A shot is a hard transient, a body and a stereo room tail; reloads match their time in the rules."""
import numpy as np

from synth import (band, burst, curve, fade, layer, lowpass, metal, modes, noise, reverb, room_ir, samples, thump,
                   times, unit, wander)
from voices import chalk


def _shot(rng, seconds, crack, body, boom, tail, drive):
    """crack, body: (lo, hi, t60) noise bands. boom: (start, end, t60) of the low knock. tail: (t60, level)."""
    shock = np.zeros(samples(seconds))
    shock[:24] = np.linspace(1, -0.8, 24)                              # half a millisecond of shock wave
    dry = 1.6 * shock + 1.0 * burst(seconds, *crack, rng) + 1.1 * burst(seconds, *body, rng)
    dry += 0.9 * thump(seconds, *boom)
    dry = np.tanh(drive * dry) / np.tanh(drive)
    slapback = layer(seconds, (lowpass(dry, 2600), 0.043, 0.22), (lowpass(dry, 1700), 0.091, 0.13))
    wet = unit(reverb(lowpass(dry, 5200), room_ir(seconds, tail[0], rng, bright=0.8, predelay=0.012)))
    return fade((dry + slapback)[:, None] + tail[1] * wet, 0.0002, 0.35 * seconds)


def pistol_shot(rng):
    x = _shot(rng, 1.5, (900, 14000, 0.05), (220, 2600, 0.13), (210, 75, 0.12), (1.1, 0.45), 2.2)
    slide = metal(0.12, rng.uniform(1500, 1700), 0.07, rng, 6) + 0.5 * burst(0.12, 2000, 9000, 0.02, rng)
    at = samples(0.062)
    x[at:at + len(slide)] += 0.05 * unit(slide)[:, None]
    return x


def shotgun_shot(rng):
    return _shot(rng, 2.3, (500, 12000, 0.09), (110, 1700, 0.30), (150, 44, 0.28), (1.7, 0.55), 3.4)


def flare_shot(rng):
    """Hollow launch, then the flare hisses away."""
    seconds = 2.4
    t = times(seconds)
    launch = _shot(rng, seconds, (700, 7000, 0.04), (140, 1100, 0.18), (260, 90, 0.2), (1.3, 0.38), 1.8)
    fizz = band(noise(seconds, rng), 1600, 9000) * (0.6 + 0.4 * wander(seconds, 22, rng))
    fizz *= np.exp(-t * 1.5) * np.minimum(1, t * 12)
    whistle = np.sin(2 * np.pi * np.cumsum(950 + 900 * np.exp(-t * 2.2)) / 48000) * np.exp(-t * 3) * np.minimum(1, t * 10)
    sweep = np.clip(t / 0.9, 0, 1)[:, None] * [0.35, -0.35] + 0.8       # drifts to the left as it flies
    return fade(launch + (0.16 * unit(fizz) + 0.035 * whistle)[:, None] * sweep, 0.0002, 0.6)


def _click(rng, base, t60=0.05, grit=0.6):
    return unit(metal(0.15, base * rng.uniform(0.97, 1.03), t60, rng, 7) + grit * burst(0.15, 1500, 9000, 0.012, rng))


def _slide(rng, seconds, lo, hi):
    """Metal running on metal."""
    grain = band(noise(seconds, rng), lo, hi) * (0.6 + 0.4 * wander(seconds, 70, rng))
    return fade(unit(grain), 0.02, 0.03)


def dry_fire(rng):
    return fade(layer(0.25, (_click(rng, 2100, 0.03), 0, 0.5), (_click(rng, 1250, 0.05), 0.035, 1)), 0.0003, 0.05)


def pistol_reload(rng):
    return layer(1.6, (_click(rng, 1500), 0.05, 0.6), (_slide(rng, 0.14, 900, 4500), 0.08, 0.25),
                 (_slide(rng, 0.12, 700, 3800), 0.72, 0.3), (_click(rng, 900, 0.07), 0.84, 1.0),
                 (thump(0.1, 240, 130, 0.06), 0.84, 0.5),
                 (_slide(rng, 0.09, 1200, 6000), 1.17, 0.4), (_click(rng, 1300, 0.06), 1.27, 0.9),
                 (_click(rng, 1900, 0.05), 1.36, 0.8))


def shotgun_reload(rng):
    """Break-action: open, two shells out, two in, close."""
    shells = [(modes(0.25, np.array([1900, 3100, 4700]) * rng.uniform(0.95, 1.05), [0.2, 0.12, 0.08], [1, 0.6, 0.4]), at,
               0.22)
              for at in (0.52, 0.61)]
    seat = [(layer(0.2, (_slide(rng, 0.1, 500, 2500), 0, 0.35), (_click(rng, 700, 0.05), 0.09, 0.8)), at, 0.7)
            for at in (0.95, 1.32)]
    return layer(2.2, (_click(rng, 1100, 0.07), 0.05, 0.8), (_click(rng, 480, 0.12), 0.2, 0.9),
                 (thump(0.15, 170, 90, 0.1), 0.2, 0.6),
                 *shells, *seat, (_click(rng, 520, 0.12), 1.86, 1.0), (thump(0.2, 190, 80, 0.12), 1.86, 0.9),
                 (_click(rng, 1500), 1.9, 0.5))


def flare_reload(rng):
    return layer(1.8, (_click(rng, 850, 0.09), 0.06, 0.8), (_slide(rng, 0.2, 400, 2200), 0.55, 0.35),
                 (unit(burst(0.12, 200, 1500, 0.06, rng)), 0.74, 0.5), (_click(rng, 640, 0.1), 1.4, 1.0),
                 (thump(0.15, 180, 100, 0.09), 1.4, 0.6))


def knife_swing(rng):
    t = times(0.34)
    peak = rng.uniform(0.11, 0.15)
    arc = np.exp(-((t - peak) / 0.045) ** 2)
    air = band(noise(0.34, rng), 500, 2200) * arc + 0.7 * band(noise(0.34, rng), 2200, 7500) * arc ** 2.2
    sleeve = band(noise(0.34, rng), 300, 1500) * np.exp(-((t - 0.06) / 0.05) ** 2)
    return fade(unit(air) + 0.18 * unit(sleeve), 0.01, 0.1)


def hit_crust(rng):
    """A round breaks chalk: thud, crack, falling grit."""
    grit = chalk(0.6, 90, rng) * np.exp(-times(0.6) * 6)
    return fade(np.tanh(1.5 * layer(0.6, (thump(0.2, 200, 80, 0.12), 0, 0.4), (burst(0.1, 350, 5000, 0.06, rng), 0, 1.0),
                                    (grit, 0.015, 0.55))), 0.0003, 0.15)


def hit_knife(rng):
    scrape = band(noise(0.16, rng), 1800, 7500) * curve(0.16, (0, 0.2), (0.05, 1), (0.16, 0))
    return fade(layer(0.4, (unit(scrape), 0, 0.5), (burst(0.1, 300, 2600, 0.05, rng), 0.03, 0.9),
                      (thump(0.12, 170, 90, 0.08), 0.03, 0.6),
                      (chalk(0.3, 35, rng), 0.05, 0.35)), 0.002, 0.08)


SOUNDS = {f.__name__: f for f in (pistol_shot, shotgun_shot, flare_shot, dry_fire, pistol_reload, shotgun_reload,
                                  flare_reload,
                                  knife_swing, hit_crust, hit_knife)}
