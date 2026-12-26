"""Room beds of The Night of the Masks, on a ring like those in ambience.py: upstairs, the ballroom, chapel and tower, laundry and cellar."""
import numpy as np

from ambience import _bed, _crackle, _drop, _hum, _scatter, _timber, _wind
from foley import creak, slam
from machines import bubbles
from synth import (TAU, Canvas, band, burst, curve, cycles, fade, layer, lowpass, modes, noise, reverb, resonate, room_ir, samples, thump,
                   times, unit, wander)


def amb_corridor(rng):
    """The lamp swings on its chain, once out and back in 2.4 seconds; boards give, and far away a door falls shut."""
    s, ir = 48, room_ir(2.6, 2.2, rng, 0.6)
    lamp = Canvas(s)
    link = [creak(rng, 0.34, rate, (640, 1010, 1530)) for rate in ((13, 26), (17, 34), (11, 24), (15, 30))]
    for k in range(40):                                                          # it squeaks where it turns, left, then right
        lamp.add(link[k % 4], 1.2 * k + rng.uniform(0, 0.05), rng.uniform(0.35, 1) * (1 if k % 2 else 0.6), 0.45 if k % 2 else -0.35)
    boards = _scatter(s, 6, lambda r: creak(r, 0.5, (16, 40), (240, 430, 760)), rng, 0.5, ir, (0.1, 0.45))
    doors = _scatter(s, 3, lambda r: lowpass(slam(r, 80, 0.3), 380), rng, 2.4, room_ir(4.0, 3.4, rng, 0.3), (0.3, 0.7), 0.9)
    air = _bed(s, 35, 170, rng) * 0.20 + 0.32 * _wind(s, rng, (180, 300, 470), q=5, power=3)
    return air + 0.15 * (lamp.buf + 0.5 * lamp.wet(ir)) + 0.18 * boards + 0.30 * doors + 0.35 * _scatter(s, 5, _timber, rng, 0.8, ir, (0.1, 0.4))


def _crystal(rng):
    """One or two drops of the chandelier touch."""
    f = rng.uniform(2300, 4300)
    drop = lambda g: modes(0.9, g * np.array([1, 1.51, 2.63]), [0.8, 0.45, 0.2], [1, 0.45, 0.2])
    return fade(layer(1.2, (drop(f), 0, 1), (drop(f * rng.uniform(1.04, 1.2)), rng.uniform(0.04, 0.16), rng.uniform(0.2, 0.7))), 0.001, 0.2)


def needle(seconds, rng, turn=1.6):
    """A worn record: hiss, dust, and the scratch that comes round with every turn. Mono, closes on itself if `turn` divides the length."""
    dust = band(noise(seconds, rng) * (rng.uniform(size=samples(seconds)) < 0.0011), 900, 7000, wrap=True)
    scratch = Canvas(seconds)
    for k in range(int(round(seconds / turn))):
        scratch.add(burst(0.03, 700, 4500, 0.010, rng) + 0.5 * thump(0.03, 180, 90, 0.02), k * turn, rng.uniform(0.6, 1))
    return 0.09 * unit(band(noise(seconds, rng), 700, 5200, wrap=True)) + 0.7 * unit(dust) + 0.35 * scratch.buf[:, 0]


def amb_ballroom(rng):
    s, ir = 48, room_ir(4.6, 4.0, rng, 0.9)
    glass = _scatter(s, 19, _crystal, rng, 0.8, ir, (0.12, 0.8), 0.5)
    record = needle(s, rng)
    hall = _bed(s, 35, 150, rng) * 0.26 + 0.42 * _wind(s, rng, (160, 260, 420), q=4, power=3)
    return hall + 0.28 * record[:, None] * [0.85, 0.5] + 0.08 * reverb(record, ir, wrap=True) + 0.19 * glass


def amb_chapel(rng):
    """The crack breathes six times a loop: in, a little rest, and out for longer."""
    s, ir = 48, room_ir(3.2, 2.6, rng, 0.7)
    t = (times(s) % 8) / 8
    inward, outward = np.interp(t, (0, 0.16, 0.34, 1), (0, 1, 0, 0)), np.interp(t, (0, 0.40, 0.56, 0.95, 1), (0, 0, 1, 0, 0))
    air = lambda centres: sum(unit(resonate(noise(s, rng), f, 3.2, wrap=True)) * (150 / f) ** 0.5 for f in centres)
    breath = lowpass(inward, 2, wrap=True) * air((330, 520)) * 0.5 + lowpass(outward, 2, wrap=True) * air((130, 210, 340))
    flames = _bed(s, 300, 1300, rng) * ((0.5 + 0.5 * wander(s, 5, rng)) ** 4)[:, None]
    cold = _bed(s, 35, 140, rng) * 0.22 + 0.30 * _wind(s, rng, (240, 410), q=5, power=3)
    return (cold + 0.27 * (breath[:, None] * [0.75, 0.7] + 0.6 * reverb(breath, ir, wrap=True)) + 0.05 * flames
            + 0.16 * _scatter(s, 9, _crackle, rng, 0.4, ir, (0.05, 0.35)))


def amb_tower(rng):
    """Storm through four open arches. It leans on the great bell, whose clapper is wrapped in a towel: she only hums, clean and low."""
    s, ir = 56, room_ir(2.2, 1.6, rng, 0.7)
    gust = (0.5 + 0.5 * wander(s, 0.17, rng)) ** 1.6
    storm = np.zeros((samples(s), 2))
    for fc in (105, 190, 330, 560, 820):
        shared = noise(s, rng)
        for ch in range(2):
            flutter = 1 + 0.22 * wander(s, 2.4, rng)
            air = unit(resonate(shared + 0.9 * noise(s, rng), fc * rng.uniform(0.95, 1.05), 1.9, wrap=True))
            storm[:, ch] += air * (0.25 + gust) * flutter * (260 / fc) ** 0.6
    sleet = np.stack([band(noise(s, rng) * (rng.uniform(size=samples(s)) < 0.004), 2600, 9000, wrap=True) for _ in range(2)], 1)
    howl = _wind(s, rng, (720, 1080), q=24, gust=0.2, power=4)
    bell = _hum(s, ((49, 0.35), (98, 1.0), (98.4, 0.7), (116.6, 0.32), (147, 0.30), (196, 0.85), (196.7, 0.6), (246.5, 0.22), (294, 0.35),
                    (392, 0.30)), rng)
    leans = lowpass(np.roll(gust, samples(0.8)), 0.6, wrap=True)                                # she answers a moment later
    knock = lambda r: layer(0.9, *[(modes(0.3, np.array([210, 345, 610]) * r.uniform(0.9, 1.1), [0.13, 0.09, 0.05], [1, 0.7, 0.4]), at, g)
                                   for at, g in ((0, 1), (r.uniform(0.18, 0.4), r.uniform(0.3, 0.8)))])
    rope = _scatter(s, 13, knock, rng, 0.4, ir, (0.15, 0.8), 0.5)
    beam = _scatter(s, 5, lambda r: creak(r, 1.3, (8, 24), (150, 270, 455)), rng, 0.4, ir, (0.2, 0.7), 0.4)
    return (0.62 * storm + 0.09 * howl + 0.10 * unit(sleet) * (0.1 + gust[:, None]) + 0.26 * unit(bell * (0.25 + leans))[:, None] * [0.95, 1.0]
            + 0.24 * rope + 0.20 * beam)


def _sheet(rng):
    """Wet linen moves in the draught and hangs still again."""
    s = 2.6
    flap = lowpass(noise(s, rng), 700) * (0.35 + 0.65 * np.maximum(0, np.sin(TAU * cycles(3.2 + 1.2 * wander(s, 1, rng)))) ** 2)
    return fade(unit(flap) * curve(s, (0, 0), (0.7, 1), (1.4, 0.6), (s, 0)), 0.2, 0.5)


def amb_laundry(rng):
    s, ir = 44, room_ir(2.0, 1.7, rng, 0.9)
    copper = Canvas(s)
    for pan, count, lo, hi in ((-0.55, 900, 120, 620), (0.4, 620, 170, 900)):
        copper.add(bubbles(s, count, rng, lo, hi), 0, 0.5, pan)
    simmer = copper.buf * (0.75 + 0.25 * wander(s, 0.4, rng))[:, None]
    steam = _bed(s, 2200, 8000, rng) * ((0.5 + 0.5 * wander(s, 0.2, rng)) ** 4)[:, None] + 0.25 * _bed(s, 900, 3000, rng)
    drops = _scatter(s, 30, _drop, rng, 0.45, ir, (0.12, 0.8), 0.9)
    linen = _scatter(s, 8, _sheet, rng, 0.3, ir, (0.3, 0.9), 0.9)
    return 0.62 * simmer + 0.25 * copper.wet(ir) + 0.11 * steam + 0.42 * drops + 0.24 * linen + 0.20 * _bed(s, 45, 260, rng)


def _plop(rng):
    """A drop into deep water: a round, rising note and a small ring after it."""
    f = rng.uniform(230, 520)
    t = times(0.4)
    fall = np.sin(TAU * cycles(f * (1 + 1.3 * (1 - np.exp(-t * 14))))) * np.exp(-t * 15) * np.minimum(1, t * 260)
    return fade(fall + 0.10 * burst(0.4, 900, 4000, 0.02, rng), 0.001, 0.1)


def _cask(rng):
    """Staves and hoops under a great weight."""
    stave = modes(0.6, np.array([88, 141, 233, 372]) * rng.uniform(0.85, 1.15), [0.4, 0.3, 0.2, 0.1], [1, 0.8, 0.5, 0.3])
    return layer(1.8, (creak(rng, 0.9, (7, 19), (120, 215, 380)), 0, 0.5), (stave, rng.uniform(0.75, 1.0), 1.0),
                 (stave, 1.25, rng.uniform(0, 0.4)))


def amb_cellar(rng):
    s, ir = 48, room_ir(4.4, 3.8, rng, 0.5)
    drops = _scatter(s, 21, _plop, rng, 1.1, ir, (0.15, 0.8), 0.7)
    casks = _scatter(s, 6, _cask, rng, 0.5, ir, (0.25, 0.8))
    lapping = _bed(s, 120, 520, rng) * ((0.5 + 0.5 * wander(s, 0.7, rng)) ** 3)[:, None]
    return _bed(s, 32, 120, rng) * 0.19 + 0.42 * drops + 0.30 * casks + 0.10 * lapping + 0.14 * _wind(s, rng, (120, 200), q=6, power=3)


SOUNDS = {f.__name__: f for f in (amb_corridor, amb_ballroom, amb_chapel, amb_tower, amb_laundry, amb_cellar)}
