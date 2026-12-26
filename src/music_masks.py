"""Music for the rooms of The Night of the Masks: upstairs, room 22, the ballroom, chapel and tower, and the hunt of the guilty one."""
from functools import partial

import numpy as np

from instruments import bow_stroke, choir, drum, felt_piano, horn, pitch, strings, tick, zither
from midnight import stroke
from music_intro import HARMONY, SECOND, TUNE, _bass, clarinet, music_box
from score import CHRISTOPH, JHON, JHON_AGAIN, WAITING, Piece, pad
from synth import (TAU, band, burst, cycles, fade, highpass, layer, lowpass, noise, pink, resonate, reverb, room_ir, samples, times, unit,
                   wander)
from waltz import RECORD, chords, cut, darker, played, shifted


def mus_upstairs(rng):
    """Corridor, room 14, card room, office, surgery. The cold fifth of the lobby, quieter; a clock far off; and two notes of a waltz, always
    the same two, as if somebody had stopped humming."""
    s = 108
    p = Piece('mus_upstairs', s, t60=5.5, bright=0.5)
    for note, gain in (('E2', 0.085), ('B2', 0.045), ('G3', 0.010)):
        p.put(strings(note, s, p.rng, edge=380, loop=True), 0, gain, space=0.3)
    tock = [lowpass(tick(p.rng, f), 1500) for f in (640, 520)]
    for start in (3, 46, 84):                                                    # it comes nearer and goes again
        for k in range(14):
            p.put(tock[k % 2], start + 1.25 * k, 0.17 * np.sin(np.pi * (k + 1) / 15), -0.45, 1.3)
    two = 'D4:1 B4:4'
    p.play(partial(clarinet, dark=600, attack=0.3), two, 14, 0.045, 0.4, 1.1, ring=1.5)
    p.play(music_box, shifted(two, 1), 39, 0.070, 0.5, 1.2, ring=2, vel=0.4)
    p.play(partial(clarinet, dark=600, attack=0.3), two, 67, 0.045, 0.4, 1.1, ring=1.5)
    p.play(music_box, f'{shifted(two, 1)} A5:3', 100, 0.065, 0.5, 1.2, ring=2, vel=0.4)
    p.play(felt_piano, 'B3:4 C4:3 B3:8 -:14 G3:4 F#3:3 E3:9 -:16 B3:4 C4:3 A3:9', 22, 0.17, -0.15, 0.8, ring=3, vel=0.28)
    for at, notes in ((30, 'C3 G3'), (58, 'A2 E3 B3'), (90, 'C3 G3 D4')):
        pad(p, strings, (notes,), at, 9, 0.040, overlap=3, edge=520, attack=5, release=6)
    return p.mix()


# ---- room 22: their own melody, from a small radio on the bedside table

def guitar(note, seconds, rng, vel=0.5):
    """Nylon strings over a warm box, plucked with the flesh of the finger."""
    f0, t = pitch(note), times(seconds + 0.25)
    out = np.zeros(len(t))
    for n in range(1, 26):
        f = n * f0 * np.sqrt(1 + 3e-5 * n * n)
        if f > 7000:
            break
        amp = abs(np.sin(np.pi * n * 0.22)) / n * np.exp(-f / (700 + 1700 * vel))
        ring = 5.5 * (196 / f0) ** 0.4 / (1 + (f / 800) ** 1.1)
        out += amp * np.exp(-6.91 / ring * t) * np.sin(TAU * f * t + rng.uniform(0, 0.3))
    box = sum(g * resonate(out, f, 7) for f, g in ((104, 0.5), (205, 0.45), (390, 0.25)))
    finger = lowpass(burst(0.03, 200, 1800, 0.02, rng), 1500)
    out = unit(out + box)
    out[:len(finger)] += 0.08 * unit(finger)
    return fade(out, 0.003, 0.22)


OURS = ('G2 D3 G3 B3', 'E2 B2 G3 D4', 'C3 G3 C4 E4', 'D3 A3 D4 F#4', 'E2 B2 E3 B3', 'B2 F#3 A3 D4', 'C3 G3 B3 E4', 'D3 A3 C4 F#4')
ROCKING = (0, 1, 2, 3, 2, 3, 1, 2)                                                   # strings of the chord in eighths, like a slow bolero
BESIDE = 'D4:3 G4:1 G4:4 E4:3 D4:1 F#4:4 G4:3 E4:1 F#4:4 E4:3 D4:1 F#4:4'             # who goes along with him


def mus_ours(rng):
    """Their melody at its most tender: he alone first, then the two of them. It stops on the step before home, as in the porter's office."""
    beat, bars = 0.92, 26
    p = Piece('mus_ours', 4 * bars * beat, beat=beat, t60=1.6, bright=0.5)
    for bar in range(bars):
        notes, quiet = OURS[3 if bar == 25 else bar % 8].split(), bar >= 24
        for k, string in enumerate(ROCKING[:4 if quiet else 8]):
            level = (1.25 if k == 0 else 1.0 if k in (3, 5) else 0.8) * (0.8 if bar < 8 else 1)
            p.play(guitar, f'{notes[string]}:{4 - k / 2}', 4 * bar + k / 2, 0.20 * level, -0.25, 0.3, ring=0.4, loose=0.02, vel=0.35
                   + 0.1 * (k == 0))
    theirs = f'{JHON} {CHRISTOPH} {JHON_AGAIN} {WAITING}'
    p.play(felt_piano, theirs, 0, 0.46, 0.1, 0.35, ring=1.6, loose=0.02, vel=0.42)
    p.play(partial(clarinet, dark=780, attack=0.12), theirs, 32, 0.24, 0.12, 0.4, ring=0.35)
    p.play(guitar, BESIDE, 32, 0.24, 0.3, 0.35, ring=1.2, loose=0.02, vel=0.5)
    pad(p, strings, ('G3 D4', 'G3 E4', 'G3 E4', 'A3 D4', 'G3 B3', 'F#3 D4', 'G3 E4', 'A3 C4') * 2 + ('G3 D4', 'A3 D4'), 32, 4, 0.032, edge=650)
    p.play(felt_piano, f'{JHON} {CHRISTOPH}', 64, 0.42, 0.1, 0.4, ring=1.8, loose=0.02, vel=0.36)
    p.play(partial(clarinet, dark=700, attack=0.2), 'B3:4 D4:4 E4:4 F#4:4', 64, 0.13, 0.3, 0.45, ring=0.6)
    p.play(felt_piano, 'B4:4 A4:4', 96, 0.36, 0.1, 0.45, ring=2.4, vel=0.34)
    out = p.mix()
    middle = out.mean(1, keepdims=True)                                              # one small loudspeaker, but a good one
    return lowpass(highpass(middle + 0.55 * (out - middle), 95, wrap=True), 5600, wrap=True)


# ---- ballroom: nobody winds the gramophone

BALL = 104                             # seconds of the loop: thirty-two bars at little more than half their speed


def _band_of_1962(rng):
    """What is on the record, everything an octave up, because it turns so slowly."""
    beat = 0.60
    p = Piece('mus_ball', 96 * beat, beat=beat, t60=1.5, bright=0.9)
    for bar, (bass, held, plucked) in enumerate(chords(*RECORD)):
        p.play(_bass, f'{shifted(bass, 1)}:2', 3 * bar, 0.34, -0.1, 0.2, ring=0.3)
        for note in shifted(held, 1).split():
            p.play(strings, f'{note}:3', 3 * bar, 0.036, 0, 0.4, ring=0.6, edge=1500, attack=0.35, release=0.6, players=4)
        for when in (0.95, 1.98):
            for note in shifted(plucked, 1).split():
                p.play(zither, f'{note}:.8', 3 * bar + when, 0.085, 0.2, 0.35, ring=0.7, vel=0.5)
    p.play(strings, shifted(cut(TUNE, *RECORD), 1), 0, 0.30, 0.1, 0.35, ring=0.22, edge=4200, attack=0.05, release=0.22, players=7)
    p.play(partial(clarinet, dark=1300, attack=0.07), shifted(cut(SECOND, *RECORD), 1), 0, 0.10, -0.2, 0.35, ring=0.2)
    return p.mix()


def mus_ball(rng):
    """The spring runs down until the band all but stands still, and by itself it winds up again."""
    n = samples(BALL)
    u = np.arange(n) / n
    ease = lambda a, b: 0.5 - 0.5 * np.cos(np.pi * np.clip((u - a) / (b - a), 0, 1))
    tired = ease(0.10, 0.74) ** 1.4 - ease(0.80, 0.97)                                 # 0 at full pace, 1 at its slowest
    turns = cycles(0.70 * (1 - 0.3 * tired), close=True)
    speed = 1 - 0.27 * tired + 0.006 * np.sin(TAU * turns) + 0.004 * wander(BALL, 0.5, rng)      # the hole is not quite in the middle
    x = played(_band_of_1962(rng), BALL, speed).mean(1)
    # the horn
    x = np.tanh(1.9 * unit(band(x, 150, 3400, wrap=True))) + 0.35 * resonate(x, 760, 3, wrap=True) + 0.2 * resonate(x, 1650, 4, wrap=True)
    x = unit(band(x, 170, 3000, wrap=True)) * (1 + 0.05 * wander(BALL, 5, rng))
    hall = reverb(x, room_ir(5.0, 4.2, rng, 0.5, predelay=0.03), wrap=True)
    return x[:, None] * [0.62, 0.42] + 0.42 * unit(hall)


# ---- chapel and bell tower

def organ(note, seconds, rng, stops=((1, 1.0), (2, 0.30), (4, 0.06)), attack=0.5, release=1.4):
    """A chest organ with wooden pipes: nearly pure tones, a breath at the lip, wind that is not quite steady."""
    f0, t = pitch(note), times(seconds)
    drift = 1 + 0.0009 * wander(seconds, 0.7, rng)
    out = np.zeros(len(t))
    for foot, level in stops:
        turn = cycles(f0 * foot * drift * 2 ** (rng.normal(0, 2) / 1200)) + rng.uniform()
        out += level * (np.sin(TAU * turn) + 0.10 * np.sin(2 * TAU * turn) + 0.16 * np.sin(3 * TAU * turn))
    lip = unit(resonate(noise(seconds, rng), f0 * 2, 6)) * (0.012 + 0.05 * np.exp(-t * 9))
    return fade((unit(out) + lip) * (1 + 0.03 * wander(seconds, 1.3, rng)), attack, min(release, 0.45 * seconds))


def mus_chapel(rng):
    """Where Herr Glocke is at home. A few held chords, all of them friendly, wind, and very slowly the beginning of his waltz."""
    s = 100
    p = Piece('mus_chapel', s, t60=5.0, bright=0.5)
    pad(p, organ, ('G2 D3 B3', 'C3 G3 E4', 'G2 D3 B3', 'E3 B3 G4', 'C3 G3 E4', 'A2 E3 C4', 'D3 A3 D4', 'G2 D3 B3'), 2, 12, 0.060, overlap=2.0,
        space=0.25, attack=2.2, release=3.0)
    flute = partial(organ, stops=((1, 1.0), (2, 0.12)), attack=0.35, release=1.6)
    p.play(flute, 'D4:4 B4:7 A4:2 B4:2 D5:9', 26, 0.075, 0.2, 0.5, ring=1.5)
    p.play(flute, 'C5:4 B4:3 G4:3 A4:11', 62, 0.070, 0.2, 0.5, ring=1.5)
    p.play(choir, 'G3+B3:14 -:4 C4+E4:10', 34, 0.026, -0.2, 1.0, ring=3)
    wind = sum(resonate(pink(s, rng, wrap=True), f, 5, wrap=True) * (0.5 + 0.5 * wander(s, 0.12, rng)) ** 2 for f in (230, 390))
    p.put(unit(wind), 0, 0.050, 0, 0.6)
    return p.mix()


# ---- the guilty one: the waltz of the ballroom, in the minor and far too fast

HUNT = 0.245                           # seconds per beat; the band in the introduction takes 0.72
MINOR = {'G': ('G2', 'G3 A#3 D4'), 'G/B': ('A#2', 'G3 A#3 D4'), 'C': ('C3', 'G3 C4 D#4'), 'Em': ('D#3', 'G3 A#3 D#4'),
         'Am': ('A2', 'A3 C4 D#4'), 'Em/G': ('G2', 'G3 A#3 D#4'), 'D': ('D3', 'F#3 A3 D4'), 'D7': ('D3', 'F#3 C4 D4'),
         'Bm': ('A#2', 'F3 A#3 D4'), 'Em7': ('D#3', 'G3 A#3 D4'), 'Dsus': ('D3', 'G3 A3 D4'), 'G7': ('B2', 'F3 G3 D4'),
         'Cm': ('C3', 'G3 C4 D#4'), 'G/D': ('D3', 'G3 A#3 D4')}


def _bones(rng, f):
    """Two dry sticks; dancing shoes, perhaps."""
    return layer(0.1, (tick(rng, f), 0, 1), (tick(rng, f * 1.4), 0.004, 0.4))


def mus_guilty(rng):
    """Any room where the guilty one is up. Four bars of the clock, twice the dance, and between them a bar that everybody holds."""
    order = [*range(16), *range(32, 48)]                                                # bars of the waltz, as on the record
    p = Piece('mus_guilty', 3 * HUNT * 96, beat=HUNT, t60=1.7, bright=0.8)
    low, sticks = [drum(p.rng, 56, 0.6, 0.9) for _ in range(4)], [_bones(p.rng, f) for f in (900, 1150, 1020, 1280)]
    for bar in range(96):
        round_, inside = divmod(bar, 48)
        still = 40 <= inside
        bass, notes = MINOR[HARMONY[order[inside % 32]]]
        if inside % 8 == 0:
            p.put(stroke(3.0, p.rng, 'G2'), 3 * bar * HUNT, 0.42, 0, 0.5)
        if not still or bar % 2 == 0:
            p.put(low[bar % 4], 3 * bar * HUNT, 0.62 if not still else 0.45)
        p.play(bow_stroke, f'{bass}:1', 3 * bar, 0.42, -0.15, 0.15, ring=0.08, loose=0.004, vel=0.85)
        for beat in (1, 2):
            p.put(sticks[(bar + beat) % 4], (3 * bar + beat) * HUNT, 0.16 if beat == 1 else 0.11, 0.35, 0.3)
            if not still:
                for name in notes.split():
                    p.play(bow_stroke, f'{name}:.7', 3 * bar + beat, 0.14 if beat == 1 else 0.11, 0.25, 0.25, loose=0.005, vel=0.7)
        if still:
            for name in notes.split():
                p.play(strings, f'{name}:3', 3 * bar, 0.05, 0.1, 0.4, ring=0.2, edge=1800, attack=0.12, release=0.2)
    dance = darker(cut(TUNE, *RECORD))
    fiddle = partial(strings, edge=4200, attack=0.02, release=0.06, players=5)
    for start in (0, 48):
        p.play(fiddle, dance, 3 * start, 0.27, 0.05, 0.3, ring=0.05, loose=0.005)
        p.play(music_box, shifted(dance, 1), 3 * start, 0.10 if start == 0 else 0.15, 0.45, 0.4, ring=0.5, loose=0.006, vel=1.0)
        p.play(horn, darker(cut(SECOND, *RECORD)), 3 * start, 0.13 if start == 0 else 0.20, -0.35, 0.35, vel=0.9, attack=0.05)
        for name in ('D6', 'D#6'):                                                       # eight bars in which nobody lets go
            tone = strings(name, 24 * HUNT, p.rng, edge=2600, attack=2.4, release=0.15)
            p.put(tone * (0.6 + 0.4 * np.sin(TAU * 12 * times(24 * HUNT)))[:, None], (3 * start + 120) * HUNT, 0.07, -0.2, 0.4)
    p.play(fiddle, shifted(dance, 1), 144, 0.075, -0.25, 0.35, ring=0.05, loose=0.008)     # the second time a second fiddle, an octave higher
    return np.tanh(1.3 * p.mix())


SOUNDS = {f.__name__: f for f in (mus_upstairs, mus_ours, mus_ball, mus_chapel, mus_guilty)}
