"""Machines and water: telephone, radio, pump, valves, pool, trunk, cold locker and the cable car."""
import numpy as np

from bells import SOUND_BELL, bell
from foley import creak, latch, slam
from instruments import tick
from synth import (TAU, band, burst, curve, cycles, fade, in_room, layer, lowpass, metal, modes, noise, reverb, room_ir,
                   samples,
                   strikes, thump, times, unit, wander)
from voices import chalk


def bubbles(seconds, count, rng, lo=250, hi=1800, when=None):
    """Air under water: each bubble is a short sine that rises as it nears the surface. when: maps 0..1 to a moment."""
    out = np.zeros(samples(seconds))
    for u in rng.uniform(0, 1, count):
        f = lo * (hi / lo) ** rng.uniform() ** 1.4
        t = times(min(0.2, 30 / f))
        drop = np.sin(TAU * cycles(f * (1 + 1.8 * t))) * np.exp(-t * f * 0.13) * (lo / f) ** 0.5 * rng.uniform(0.2, 1)
        i = samples((when(u) if when else u) * seconds)
        out[i:i + len(drop)] += drop[:len(out) - i]
    return unit(out)


def _stereo(x, rng, t60, wet):
    """Give a long mono sound the size of its room."""
    return 0.8 * x[:, None] + wet * unit(reverb(x, room_ir(t60 * 1.2, t60, rng)))


def phone_ring(rng):
    """Two brass gongs and a clapper that runs at 24 strokes a second, as old mains telephones do."""
    at = np.arange(0, 1.15, 1 / 48)
    amps = rng.uniform(0.8, 1, len(at))
    high = modes(0.5, [1480, 2960, 4120, 6050], [0.45, 0.3, 0.2, 0.1], [1, 0.5, 0.4, 0.2])
    low = modes(0.5, [1245, 2540, 3610, 5300], [0.45, 0.3, 0.2, 0.1], [1, 0.5, 0.4, 0.2])
    return fade(in_room(strikes(1.8, at[::2], amps[::2], high) + strikes(1.8, at[1::2], amps[1::2], low), rng, 0.8, 0.1),
                0.001, 0.3)


def phone_pickup(rng):
    line = band(noise(0.5, rng), 500, 3000) * 0.08 + 0.05 * np.sin(TAU * 425 * times(0.5))
    return fade(layer(0.85, (latch(rng, 900), 0, 0.9), (slam(rng, 180, 0.07), 0.03, 0.4),
                      (fade(line, 0.03, 0.2), 0.25, 0.8)), 0.001, 0.1)


def radio_save(rng):
    """The dial finds the station: static, a falling whistle, then three soft pips."""
    t = times(2.9)
    static = band(noise(2.9, rng), 350, 3200) * (0.35 + 0.65 * np.exp(-t * 2.2)) * (0.7 + 0.3 * wander(2.9, 12, rng))
    whistle = np.sin(TAU * cycles(700 + 1900 * np.exp(-t * 3.2) + 25
                                  * wander(2.9, 3, rng))) * np.exp(-((t - 0.45) / 0.35) ** 2)
    pips = [(fade(np.sin(TAU * 740 * times(d)), 0.008, 0.02), at, 0.4)
            for at, d in ((1.45, 0.11), (1.72, 0.11), (1.99, 0.34))]
    dry = layer(2.9, (unit(static), 0, 0.42), (whistle, 0, 0.16), *pips, (latch(rng, 1300), 0.0, 0.5),
                (latch(rng, 1000), 2.6, 0.4))
    return fade(band(dry, 260, 4200), 0.002, 0.15)


def trunk_open(rng):
    clasps = [(latch(rng, 1050), at, 0.7) for at in (0, 0.16)]
    return fade(layer(1.5, *clasps, (creak(rng, 0.7, (16, 44), (240, 420, 760)), 0.32, 0.45),
                      (slam(rng, 98, 0.18), 1.02, 0.7)), 0.001, 0.25)


def freezer_open(rng):
    """Lever, rubber seal letting go, cold air rolling out."""
    t = times(1.8)
    air = lowpass(noise(1.8, rng), 1500) * np.exp(-((t - 0.65) / 0.35) ** 2)
    return fade(layer(2.0, (latch(rng, 430), 0, 0.9), (slam(rng, 84, 0.2), 0.05, 0.6),
                      (burst(0.2, 300, 2400, 0.1, rng), 0.3, 0.45),
                      (unit(air), 0.2, 0.35), (creak(rng, 0.6, (24, 50), (190, 340, 610)), 0.6, 0.18)), 0.001, 0.4)


def _motor(seconds, speed, rng, teeth=11):
    """Turning machine: speed is a curve in turns per second; harmonics of the shaft, gear whine and brush noise."""
    phase = cycles(speed)
    level = speed / speed.max()
    shaft = sum(np.sin(TAU * k * phase + k) / k ** 0.8 for k in (1, 2, 3, 4, 6, 8))
    whine = np.sin(TAU * teeth * phase + 0.6 * np.sin(TAU * phase)) + 0.4 * np.sin(TAU * 2.01 * teeth * phase)
    brush = band(noise(seconds, rng), 600, 4000) * (0.6 + 0.4 * np.sin(TAU * phase))
    return shaft * level * 0.4 + whine * level ** 1.5 * 0.22 + unit(brush) * level * 0.35


def pump_start(rng):
    """Fuse in, two failing coughs, then the pump catches and settles to a beat."""
    speed = curve(5.2, (0, 0.5), (0.45, 0.5), (0.7, 9), (1.0, 2), (1.3, 11), (1.6, 4), (3.2, 26), (4.0, 22), (5.2, 22))
    motor = _motor(5.2, speed, rng) * curve(5.2, (0, 0), (0.45, 0), (0.6, 0.7), (1.0, 0.3), (1.3, 0.8), (1.6, 0.4),
                                            (3.0, 1), (4.0, 0.7), (5.2, 0))
    water = lowpass(noise(5.2, rng), 900) * (0.7 + 0.3 * np.sin(TAU * cycles(speed / 6)))
    water *= curve(5.2, (0, 0), (2.2, 0), (3.6, 1), (5.2, 0.2))
    dry = layer(5.2, (latch(rng, 1400), 0.02, 0.8), (burst(0.1, 2500, 11000, 0.05, rng), 0.16, 0.5),
                (slam(rng, 60, 0.3), 0.45, 0.8),
                (unit(motor), 0, 0.7), (unit(water), 0, 0.35))
    return fade(_stereo(dry, rng, 1.8, 0.3), 0.001, 1.2)


def barometer_turn(rng):
    click = rng.uniform(1500, 1950)
    return layer(0.4, (tick(rng, click * 1.35), 0, 0.7), (tick(rng, click), rng.uniform(0.06, 0.09), 1.0),
                 (modes(0.3, [3100, 5200], [0.25, 0.12], [1, 0.4]), 0.07, 0.10))


def valve_turn(rng):
    """Iron wheel squeals, water answers in the pipe."""
    squeal = creak(rng, 0.42, (120, 210), (620, 1180, 2050))
    rush = band(noise(0.9, rng), 350, 3200) * curve(0.9, (0, 0), (0.35, 1), (0.9, 0)) * (0.8 + 0.2 * wander(0.9, 15, rng))
    return fade(layer(1.1, (squeal, 0, 0.4), (latch(rng, 480), 0.4, 0.5), (unit(rush), 0.15, 0.4),
                      (bubbles(0.7, 12, rng), 0.3, 0.12)), 0.004, 0.3)


def pool_drain(rng):
    """Sluice opens, 6 s of water going down, and a last long gulp."""
    t = times(7.2)
    level = curve(7.2, (0, 0), (0.5, 0.35), (1.2, 1), (4.4, 0.9), (6.2, 0.15), (7.2, 0))
    rush = lowpass(noise(7.2, rng), 700) + 0.5 * band(noise(7.2, rng), 700, 5000)
    swirl = 1 + 0.45 * np.sin(TAU * cycles(1.1 + 2.6 * np.clip((t - 2) / 4, 0, 1) ** 2))
    gulps = bubbles(7.2, 420, rng, 90, 900, when=lambda u: 0.1 + 0.8 * u ** 0.75)
    dry = layer(7.2, (slam(rng, 46, 0.6), 0.02, 0.9), (unit(metal(1.2, 130, 1.2, rng)), 0.02, 0.35),
                (unit(rush * swirl) * level, 0, 0.75),
                (gulps * curve(7.2, (0, 0), (1, 0.4), (4.5, 1), (6.4, 1), (7.2, 0)), 0, 0.5))
    return fade(_stereo(dry, rng, 2.6, 0.4), 0.001, 0.8)


def crust_break(rng):
    pieces = [(burst(0.2, 400, 4200, 0.08, rng) + 0.5 * thump(0.2, 180, 90, 0.1), at, g)
              for at, g in ((0.05, 0.7), (0.4, 1.0), (0.62, 0.6), (1.0, 0.5))]
    return fade(layer(1.8, *pieces, (chalk(1.7, 170, rng) * np.exp(-times(1.7) * 1.4), 0.05, 0.8)), 0.001, 0.3)


def car_power(rng):
    """Relays, then the winch motor winds up slowly under load."""
    speed = 3 + 25 * np.clip((times(8.0) - 0.8) / 6.0, 0, 1) ** 1.3
    motor = unit(_motor(8.0, speed, rng, teeth=17)) * curve(8.0, (0, 0), (0.8, 0), (1.3, 0.6), (6.5, 1), (8.0, 0))
    relays = [(latch(rng, 560), at, g) for at, g in ((0.02, 1), (0.28, 0.7), (0.62, 0.9))]
    cable = strikes(8.0, np.sort(rng.uniform(1.5, 7, 9)), rng.uniform(0.2, 0.6, 9), metal(0.8, 210, 0.7, rng))
    return fade(_stereo(layer(8.0, *relays, (slam(rng, 48, 0.4), 0.62, 0.8), (motor, 0, 0.8), (unit(cable), 0, 0.18)),
                        rng, 1.4, 0.25), 0.001, 1.5)


def car_ready(rng):
    """Departure bell, two strokes; clean where Herr Glocke's bell is cracked."""
    stroke = bell(587.3, 3.6, rng, 3.2, SOUND_BELL, split=0.0012)
    return in_room(layer(4.2, (stroke, 0, 0.8), (stroke, 0.85, 1.0)), rng, 1.6, 0.12)


def car_depart(rng):
    """Brake off, the hanger takes the weight, and the car hums out into the wind."""
    t = times(9.0)
    motor = unit(_motor(9.0, curve(9.0, (0, 8), (3.5, 27), (9, 27)), rng, teeth=17))
    motor *= curve(9.0, (0, 0), (0.7, 0.3), (3.0, 1), (5.5, 0.55), (9, 0))
    wind = lowpass(noise(9.0, rng), 480) * (0.6 + 0.4 * wander(9.0, 0.6, rng)) * np.clip((t - 2.5) / 3, 0, 1)
    rollers = strikes(9.0, 1.6 + np.cumsum(np.linspace(0.42, 0.2, 14)), np.linspace(1, 0.4, 14),
                      metal(0.5, 155, 0.4, rng) + 1.5 * thump(0.5, 130, 60, 0.2))
    return fade(_stereo(layer(9.0, (slam(rng, 55, 0.5), 0, 0.9), (latch(rng, 420), 0.05, 0.7),
                              (creak(rng, 1.0, (20, 60), (180, 320, 560)), 0.5, 0.3),
                              (motor, 0, 0.6), (unit(rollers), 0, 0.5), (unit(wind), 0, 0.45)), rng, 1.8, 0.3), 0.001,
                2.2)


SOUNDS = {f.__name__: f for f in (phone_ring, phone_pickup, radio_save, trunk_open, freezer_open, pump_start,
                                  barometer_turn, valve_turn,
                                  pool_drain, crust_break, car_power, car_ready, car_depart)}
