"""Looping room beds. Everything is laid on a ring, so the end runs into the start without a seam."""
import numpy as np

from foley import creak
from instruments import tick
from machines import bubbles
from synth import (TAU, Canvas, band, burst, cycles, fade, layer, lowpass, metal, modes, noise, resonate, room_ir,
                   samples, thump,
                   times, unit, wander)


def _bed(seconds, lo, hi, rng, order=2):
    """Steady noise, a little different in each ear."""
    shared = noise(seconds, rng)
    return np.stack([unit(band(shared + 0.6 * noise(seconds, rng), lo, hi, order, wrap=True)) for _ in range(2)], 1)


def _wind(seconds, rng, centres, q=2.5, gust=0.12, power=2.0):
    """Several hollow bands that swell one after another."""
    out = np.zeros((samples(seconds), 2))
    for fc in centres:
        gusts = (0.5 + 0.5 * wander(seconds, gust, rng)) ** power * (1 + 0.15 * wander(seconds, 1.7, rng))
        for ch in range(2):
            out[:, ch] += unit(resonate(noise(seconds, rng), fc * rng.uniform(0.96, 1.04), q,
                                        wrap=True)) * gusts * (300 / fc) ** 0.5
    return out


def _scatter(seconds, count, make, rng, wet, ir, gain=(0.3, 1.0), spread=0.8):
    """Single events at random moments, with their echo."""
    dry = Canvas(seconds)
    for k in range(count):
        dry.add(make(rng), (k + rng.uniform(0.1, 0.9)) * seconds / count, rng.uniform(*gain),
                rng.uniform(-spread, spread))
    return dry.buf + wet * dry.wet(ir)


def _drop(rng):
    f = rng.uniform(850, 2100)
    t = times(0.12)
    plink = np.sin(TAU * cycles(f * (1 + 2.2 * t))) * np.exp(-t * 55)
    return fade(plink + 0.3 * burst(0.12, 2500, 9000, 0.006, rng), 0.0005, 0.04)


def _timber(rng):
    beam = np.array([310, 520, 870, 1400]) * rng.uniform(0.8, 1.2)
    return modes(0.3, beam, [0.12, 0.09, 0.06, 0.04], [1, 0.8, 0.5, 0.3]) + 0.3 * burst(0.3, 900, 5000, 0.01, rng)


def _crackle(rng):
    snaps = [(burst(0.05, 700, 7500, 0.012, rng), at, rng.uniform(0.2, 1))
             for at in np.sort(rng.exponential(0.07, rng.integers(1, 6)))]
    return layer(0.6, *snaps)


def _pipe_knock(rng):
    pipe = metal(0.9, rng.uniform(130, 210), 0.7, rng, 7) + 1.2 * thump(0.9, 150, 90, 0.12)
    return layer(2.2, *[(pipe, at, rng.uniform(0.3, 1)) for at in np.cumsum(rng.uniform(0.12, 0.42, rng.integers(2, 5)))])


def _hum(seconds, partials, rng):
    """Mains hum: exact cycles per loop, slow beating."""
    t = times(seconds)
    return sum(a * np.sin(TAU * round(f * seconds) / seconds * t) * (1 + 0.3 * wander(seconds, 0.2, rng)) for f,
               a in partials)


def amb_hall(rng):
    s = 48
    ticks = _scatter(s, 7, _timber, rng, 0.9, room_ir(3.5, 3.0, rng, 0.5), (0.1, 0.5))
    return _bed(s, 35, 170, rng) * 0.22 + 0.5 * _wind(s, rng, (210, 340, 560), q=4, power=3) + 0.8 * ticks


def amb_small(rng):
    """Stove, and the radio left on between stations."""
    s = 36
    hiss = _bed(s, 900, 3600, rng) * (0.7 + 0.3 * wander(s, 0.5, rng))[:, None]
    carrier = 0.02 * np.sin(TAU * cycles(1180 + 9 * wander(s, 0.3, rng), close=True)) * (0.5 + 0.5 * wander(s, 0.2, rng))
    return (_bed(s, 60, 320, rng) * 0.5 + 0.07 * hiss + carrier[:, None]
            + 0.5 * _scatter(s, 26, _crackle, rng, 0.1, room_ir(0.6, 0.4, rng), (0.1, 0.6)))


def amb_kitchen(rng):
    """The tap drips a little unevenly under the hum of the cold store."""
    s = 40
    hum = _hum(s, ((50, 0.5), (100, 1.0), (150, 0.35), (200, 0.4), (300, 0.22), (400, 0.12), (700, 0.05)), rng)
    drips = _scatter(s, 15, _drop, rng, 0.5, room_ir(1.4, 1.1, rng, 1.2), (0.5, 1.0), spread=0.15)
    return hum[:, None] * [0.075, 0.065] + 0.22 * _bed(s, 60, 700, rng) + 0.9 * drips


def amb_wind(rng):
    """Snow against tall windows: gusts, a whistle in the frames, fine grains on glass."""
    s = 48
    gust = (0.5 + 0.5 * wander(s, 0.15, rng)) ** 2
    whistle = _wind(s, rng, (890, 1340), q=28, gust=0.2, power=4)
    grains = np.stack([band(noise(s, rng) * (rng.uniform(size=samples(s)) < 0.0018), 3200, 12000, wrap=True)
                       for _ in range(2)], 1)
    wind = _wind(s, rng, (190, 330, 610))
    return 0.8 * wind + 0.10 * whistle + 0.35 * unit(grains) * (0.15 + gust[:, None]) + 0.2 * _bed(s, 35, 120, rng)


def amb_fire(rng):
    """Low embers; a clock marks whole seconds, so an even length keeps it steady."""
    s = 40
    clock = Canvas(s)
    tock = [tick(rng, 1250), tick(rng, 1010)]
    for k in range(s):
        clock.add(tock[k % 2], k, 0.55, 0.35)
    flicker = (0.75 + 0.25 * wander(s, 7, rng))[:, None]
    return (_bed(s, 50, 420, rng) * flicker * 0.5 + 0.7 * _scatter(s, 46, _crackle, rng, 0.15, room_ir(0.8, 0.6, rng),
                                                                   (0.05, 0.8), 0.3)
            + 0.22 * (clock.buf + 0.3 * clock.wet(room_ir(1.0, 0.7, rng))))


def amb_water(rng):
    s = 44
    ir = room_ir(4.2, 3.6, rng, 1.1)
    pipes = _bed(s, 140, 900, rng) * (0.6 + 0.4 * wander(s, 0.35, rng))[:, None]
    basin = Canvas(s)
    for ch in (-0.6, 0.5):
        basin.add(bubbles(s, 520, rng, 420, 2300), 0, 0.35, ch)
    trickle = basin.buf + 0.35 * basin.wet(ir)
    drops = _scatter(s, 19, _drop, rng, 0.7, ir, (0.2, 0.9))
    return 0.30 * pipes + 0.35 * trickle + 0.55 * drops + 0.15 * _bed(s, 35, 110, rng)


def amb_boiler(rng):
    s = 44
    flutter = (0.7 + 0.3 * wander(s, 11, rng))[:, None]
    roar = _bed(s, 38, 210, rng) * flutter + 0.35 * _bed(s, 210, 1100, rng) * flutter ** 2
    steam = _bed(s, 2600, 9000, rng) * ((0.5 + 0.5 * wander(s, 0.16, rng)) ** 5)[:, None]
    return 0.7 * roar + 0.14 * steam + 0.5 * _scatter(s, 6, _pipe_knock, rng, 0.45, room_ir(2.0, 1.6, rng, 0.7),
                                                      (0.25, 0.9))


def amb_cave(rng):
    """Deep, slow bubbles from the spring and their answer from the rock."""
    s = 48
    ir = room_ir(5.0, 4.5, rng, 0.5)
    spring = Canvas(s)
    spring.add(bubbles(s, 150, rng, 70, 420), 0, 0.9, -0.1)
    spring.add(bubbles(s, 60, rng, 130, 700), 0, 0.4, 0.5)
    breath = _wind(s, rng, (95, 150, 240), q=6, gust=0.1)
    drops = _scatter(s, 9, _drop, rng, 0.9, ir, (0.1, 0.5))
    return 0.8 * spring.buf + 0.55 * spring.wet(ir) + 0.35 * breath + 0.8 * drops + 0.25 * _bed(s, 30, 100, rng)


def amb_station(rng):
    """Open mountain side; the haul cable works against its rollers."""
    s = 48
    ir = room_ir(2.4, 1.8, rng, 0.8)
    cable = _scatter(s, 5, lambda r: creak(r, 1.6, (9, 30), (185, 320, 505, 880)), rng, 0.5, ir, (0.2, 0.6))
    clank = _scatter(s, 4, lambda r: metal(1.2, r.uniform(240, 380), 1.0, r), rng, 0.6, ir, (0.05, 0.2))
    wind = _wind(s, rng, (150, 260, 430, 780), gust=0.16) + 0.06 * _wind(s, rng, (1150,), q=22, power=4)
    return wind + 0.35 * cable + 0.4 * clank + 0.25 * _bed(s, 30, 120, rng)


SOUNDS = {f.__name__: f for f in (amb_hall, amb_small, amb_kitchen, amb_wind, amb_fire, amb_water, amb_boiler, amb_cave,
                                  amb_station)}
