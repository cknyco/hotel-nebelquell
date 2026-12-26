"""The waltz of the introduction: one piece in six layers of equal length that run together; the pages only mix them.

Three periods of sixteen bars in G: the tune, a rise through the minor, the answer. The melody of the two men, in three-four
time, lies on the same harmony, so it can grow out of the waltz at any bar. As in the safe room it stops one step short.
"""
from functools import partial

import numpy as np

import loudness
from instruments import _read, _table, felt_piano, horn, pitch, strings, zither
from score import Piece, octave_down, parse
from synth import TAU, band, burst, cycles, fade, modes, noise, times, unit, wander

BEAT, BARS = 0.72, 48
SECONDS = 3 * BEAT * BARS
LILT = (0, 0.93, 1.97)              # the second beat a little early, as country bands play it

# bass, held chord, plucked chord on the second and third beat
CHORDS = {'G': ('G2', 'G3 D4', 'B3 D4 G4'), 'G/B': ('B2', 'D4 G4', 'G3 D4 G4'), 'C': ('C3', 'C4 E4', 'C4 E4 G4'),
          'Em': ('E2', 'B3 E4', 'G3 B3 E4'), 'Am': ('A2', 'A3 E4', 'A3 C4 E4'), 'Em/G': ('G2', 'B3 E4', 'G3 B3 E4'),
          'D': ('D3', 'A3 F#4', 'A3 D4 F#4'), 'D7': ('D3', 'A3 C4', 'F#3 C4 D4'), 'Bm': ('B2', 'F#3 D4', 'F#3 B3 D4'),
          'Em7': ('E2', 'G3 D4', 'G3 B3 D4'), 'Dsus': ('D3', 'G3 D4', 'G3 A3 D4'), 'Em/D': ('D3', 'B3 E4', 'G3 B3 E4'),
          'Am/G': ('G2', 'A3 E4', 'A3 C4 E4'), 'F#o': ('F#2', 'A3 E4', 'A3 C4 E4'), 'B7': ('B2', 'A3 D#4', 'F#3 A3 D#4'),
          'Cm': ('C3', 'C4 D#4', 'A3 C4 D#4'), 'G/D': ('D3', 'G3 B3', 'G3 B3 D4'), 'G7': ('B2', 'F3 D4', 'G3 D4 F4')}
HARMONY = ('G G/B C Em Am Em/G D D7 G G/B Bm Em7 Am C Dsus D7 '
           'Em Em/D C G/B Am Am/G F#o B7 Em C Cm G/D Em7 Am Dsus D7 '
           'G G/B C Em Am Em/G D D7 G G7 C Cm G/D D7 G G').split()

TUNE = ('D4:1 B4:2 A4:.5 B4:.5 D5:2 C5:1.5 B4:.5 G4:1 B4:3 E4:1 C5:2 B4:.5 C5:.5 E5:2 D5:1.5 C5:.5 A4:1 A4:3 '
        'D4:1 B4:2 A4:.5 B4:.5 G5:2 F#5:2 D5:1 E5:1 D5:1 B4:1 C5:2 E5:1 A4:2 G4:1 A4:1 G4:2 F#4:3 '
        'B4:1 E5:2 F#5:.5 G5:.5 F#5:1 E5:1 E5:2 G5:1 D5:3 C5:1 E5:2 F#5:.5 G5:.5 A5:2 A5:1.5 G5:.5 E5:1 F#5:2 D#5:1 '
        'G5:3 G5:1 A5:.5 G5:.5 E5:1 G5:2 D#5:1 D5:3 B4:1 D5:1 G5:1 E5:2 C5:1 A4:1 B4:.5 C5:.5 E5:1 D5:2 C5:1 '
        'D4:1 B4:2 A4:.5 B4:.5 D5:2 E5:1.5 D5:.5 C5:1 B4:3 E4:1 C5:2 B4:.5 C5:.5 E5:2 F#5:1.5 E5:.5 D5:1 A4:3 '
        'B4:1 D5:1 G5:1 F5:2 D5:1 E5:2 G5:1 D#5:2 C5:1 B4:2 D5:1 C5:1 A4:1 F#4:1 G4:6')
SECOND = ('G3:3 B3:3 E4:3 G4:3 E4:3 G4:3 F#4:3 F#4:3 G3:3 D4:3 D4:3 G4:3 E4:3 E4:3 D4:3 C4:3 '            # clarinet under the tune
          'G4:3 G4:3 G4:3 G4:3 A4:3 C5:3 C5:3 A4:3 B4:3 B4:3 A4:3 B4:3 G4:3 G4:3 G4:3 F#4:3 '
          'G4:3 G4:3 G4:3 G4:3 E4:3 G4:3 A4:3 F#4:3 G4:3 B4:3 G4:3 G4:3 G4:3 F#4:3 D4:6')
BOX = ('D5:1 B5:2 A5:.5 B5:.5 D6:2 -:2 G5:1 B5:3 -:1 C6:2 B5:.5 C6:.5 E6:2 -:2 A5:1 A5:3 '                      # with holes: worn pins
       'D5:1 B5:2 -:1 G6:2 F#6:2 D6:1 -:1 D6:1 B5:1 C6:2 -:1 A5:2 G5:1 -:1 G5:2 F#5:3 '
       'B5:1 E6:2 -:1 F#6:1 E6:1 -:3 D6:3 C6:1 E6:2 -:1 A6:2 -:2 E6:1 F#6:2 D#6:1 '
       'G6:3 -:1 A6:.5 G6:.5 E6:1 -:2 D#6:1 D6:3 B5:1 D6:1 G6:1 -:2 C6:1 A5:1 B5:.5 C6:.5 E6:1 D6:2 -:1 '
       'D5:1 B5:2 A5:.5 B5:.5 D6:2 -:2 C6:1 B5:3 -:1 C6:2 B5:.5 C6:.5 E6:2 -:2 D6:1 A5:3 '
       'B5:1 D6:1 G6:1 F6:2 -:1 E6:2 G6:1 -:2 C6:1 B5:2 D6:1 C6:1 -:1 F#5:1 G5:6')
THIN = ('B5:12 E6:6 D6:6 D6:12 C6:6 A5:6 G5:12 A5:6 F#5:6 B5:6 G5:6 E6:6 D6:6 B5:12 E6:6 D6:6 D6:6 C6:6 B5:3 A5:3 B5:6')
FIRST = 'B4:2.5 A4:.5 B4:3 E5:2 D5:1 B4:3'                                    # Jhon, and Christoph's answer from C to H
ANSWER = 'C5:2.5 B4:.5 G4:3 A4:6'
ALONE = f'{FIRST} {ANSWER} B4:2.5 A4:.5 B4:3 F#5:2 E5:1 D5:3 C5:2 B4:1 E4:3 A4:6'
SHADED = 'B4:2.5 A4:.5 B4:3 D#5:2 D5:1 B4:3 G4:2 B4:1 C5:2 B4:1 A4:6'
TOGETHER = f'{FIRST} {ANSWER} B4:2.5 A4:.5 B4:3 E5:2 D5:1 D#5:3 B4:2 D5:1 C5:2 B4:1 A4:6'
BESIDE = ('D4:3 G4:3 G4:2 F#4:1 G4:3 E4:3 E4:3 F#4:3 F#4:2 E4:1 D4:3 F4:3 G4:3 G4:3 G4:3 F#4:2 G4:1 E4:3 D4:3')


# ---- two instruments that only this band has

def music_box(note, seconds, rng, vel=0.5):
    """Plucked steel tine: nearly a sine, a high ping that is gone at once, the click of the pin."""
    f, wide = pitch(note), 2 ** (rng.uniform(1, 3) / 1200)
    ring = min(seconds, 2.6 * (900 / f) ** 0.5)
    x = modes(seconds, [f, f * wide, 2 * f, 3.01 * f, 6.27 * f], [ring, ring * 0.8, ring * 0.4, 0.45, 0.22],
              [1, 0.5, 0.16, 0.12, 0.22 * vel])
    x[:len(times(0.012))] += 0.06 * burst(0.012, 2500, 7000, 0.006, rng)
    return fade(unit(x), 0.0015, min(0.3, 0.3 * seconds))


def clarinet(note, seconds, rng, attack=0.22, dark=850, cents=0.0, drift=3.0):
    """Low reed: odd harmonics, a slow breath, hardly any vibrato. cents, drift: how far it is off, and how much that wanders."""
    f0, t = pitch(note), times(seconds)
    table = _table(f0, lambda f: np.where(np.round(f / f0) % 2 == 1, 1, 0.10) / (1 + (f / dark) ** 2.2))
    bend = cents + drift * wander(seconds, 0.6, rng) - 18 * np.exp(-t / 0.05)
    breath = (0.90 + 0.10 * wander(seconds, 0.7, rng)) * (0.8 + 0.2 * np.sin(np.pi * np.minimum(1, t / seconds)))
    air = band(noise(seconds, rng), 600, 2600) * 0.012
    return fade(unit(_read(table, cycles(f0 * 2 ** (bend / 1200))) + air) * breath, attack, min(0.5, 0.45 * seconds))


def _bass(note, seconds, rng):
    """Double bass, plucked softly with the flesh of the thumb."""
    f, t = pitch(note), times(seconds)
    x = sum(np.exp(-n * 0.55) * np.exp(-t * (1.5 + 1.3 * n)) * np.sin(TAU * n * f * t) for n in range(1, 9))
    return fade(unit(x), 0.012, 0.4 * seconds)


# ---- the layers

def _piece(name, t60=3.2, bright=0.6):
    return Piece(name, SECONDS, beat=BEAT, t60=t60, bright=bright)


def bed(name):
    """What carries everything: held strings, a dark reed, the bass on one, a harp on two and three."""
    p = _piece(name)
    for bar, chord in enumerate(HARMONY):
        bass, held, plucked = CHORDS[chord]
        p.play(_bass, f'{bass}:2.6', 3 * bar, 0.30, -0.1, 0.25, ring=0.4)
        for note in held.split():
            p.play(strings, f'{note}:3', 3 * bar, 0.105, 0, 0.5, ring=1.9, edge=1000, attack=0.95, release=1.7)
        p.play(partial(clarinet, attack=0.6, dark=520), f'{octave_up(bass)}:3', 3 * bar, 0.085, -0.3, 0.45, ring=0.9)
        for beat in (1, 2):
            for k, note in enumerate(plucked.split()):
                p.play(zither, f'{note}:1', 3 * bar + LILT[beat] + 0.035 * k, 0.085 if beat == 1 else 0.066, 0.35, 0.6, ring=1.6, vel=0.40)
    return p.mix()


def octave_up(note):
    return note[:-1] + str(int(note[-1]) + 1)


def tune(name):
    """The spa band as somebody remembers it: violins, far back in the hall, and a reed that follows them."""
    p = _piece(name, t60=3.8, bright=0.7)
    p.play(strings, TUNE, 0, 0.21, 0.1, 0.65, ring=0.55, edge=2900, attack=0.16, release=0.5, players=8)
    p.play(partial(clarinet, dark=700), SECOND, 0, 0.085, -0.35, 0.5, ring=0.45)
    p.play(horn, octave_down(TUNE_LONG), 48, 0.045, -0.2, 0.8, ring=0.4, vel=0.2, attack=0.35)
    return p.mix()


TUNE_LONG = 'G4:6 E4:3 G4:3 A4:6 C5:3 B4:3 B4:6 C5:3 D5:3 B4:3 G4:3 A4:6'          # the rise, held by a horn


def box(name):
    p = _piece(name, t60=3.4, bright=0.9)
    p.play(music_box, BOX, 0, 0.20, 0.18, 0.45, ring=1.6, loose=0.02, vel=1.0)
    return p.mix()


def sour(name):
    """One reed too few in the band and that one flat: the tune an octave down, over an empty fifth."""
    p = _piece(name, t60=4.2, bright=0.5)
    p.play(partial(clarinet, dark=950, cents=-27, drift=9, attack=0.13), octave_down(TUNE), 0, 0.17, -0.25, 0.7, ring=0.30)
    for note, gain in (('G2', 0.05), ('D3', 0.06)):
        p.put(strings(note, SECONDS, p.rng, edge=420, loop=True, players=4), 0, gain, 0, 0.4)
    return p.mix()


def thin(name):
    """Two violins very high, almost without bow, on one long note after the other."""
    p = _piece(name, t60=5.0, bright=0.6)
    for notes, gain in ((THIN, 0.10), (octave_down(THIN), 0.028)):
        p.play(strings, notes, 0, gain, 0.05, 0.7, ring=1.7, edge=2600, attack=1.3, release=1.9, players=2)
    return p.mix()


def motif(name):
    """The two of them: once alone, once in the minor, at last in two voices."""
    p = _piece(name, t60=3.0, bright=0.6)
    piano = dict(ring=1.7, vel=0.62)
    p.play(felt_piano, ALONE, 0, 0.46, 0.08, 0.4, **piano)
    p.play(felt_piano, f'{FIRST} {ANSWER}', 48, 0.42, 0.08, 0.4, **piano)
    p.play(zither, SHADED, 72, 0.36, 0.3, 0.5, ring=2.2, vel=0.5)
    p.play(felt_piano, TOGETHER, 96, 0.46, 0.05, 0.4, **piano)
    p.play(zither, BESIDE, 96, 0.30, 0.35, 0.5, ring=2.2, vel=0.5)
    follow = 'G4:6 G4:6 E4:6 F#4:6 G4:6 F#4:6 G4:6 F#4:6 G4:6 G4:6 E4:6 D#4:6 E4:6 D#4:3 D4:3 E4:6 D4:6 G4:6 G4:6 E4:6 F#4:6 G4:6 G4:3 D#4:3 D4:6 D4:6'
    p.play(strings, follow, 0, 0.055, -0.1, 0.5, ring=1.6, edge=1000, attack=0.8, release=1.4)         # breath under the piano
    return p.mix()


LAYERS = (bed, tune, box, sour, thin, motif)
NAMES = [layer.__name__ for layer in LAYERS]

# The pages. target: loudness in LUFS before the interface turns music under words down; the rest: share of each layer.
PAGES = {
    'mus_intro_1': (-17.0, dict(bed=1.0, tune=1.0, box=0.55)),
    'mus_intro_2': (-18.5, dict(bed=0.36, tune=0.14, box=1.0, sour=0.75, thin=0.45)),
    'mus_intro_3': (-21.0, dict(box=0.75, thin=1.0)),
    'mus_intro_4': (-17.5, dict(bed=0.85, tune=0.0, motif=1.0)),
    'mus_intro_5': (-21.5, dict(bed=0.22, thin=0.55, motif=0.70)),
}


def render(name):
    """One layer, for a pool of workers."""
    return dict(zip(NAMES, LAYERS))[name](f'mus_intro_{name}')


def scenes(layers):
    """Gain of every layer on every page, so that each page has its loudness. layers: name -> samples."""
    out = {}
    for page, (target, shares) in PAGES.items():
        mix = sum(layers[name] * share for name, share in shares.items())
        lift = 10 ** ((target - loudness.integrated(mix)) / 20)
        out[page] = [round(float(shares.get(name, 0) * lift), 4) for name in NAMES]
    return out


def check():
    """Every voice must fill the forty-eight bars exactly, or the layers would drift from the harmony."""
    beats = lambda notes: parse(notes)[-1][1] + parse(notes)[-1][2]
    for name, notes, length in (('tune', TUNE, 144), ('second', SECOND, 144), ('box', BOX, 144), ('thin', THIN, 144),
                                ('alone', ALONE, 48), ('shaded', SHADED, 24), ('together', TOGETHER, 48), ('beside', BESIDE, 48),
                                ('long', TUNE_LONG, 48)):
        assert beats(notes) == length, (name, beats(notes))
    assert len(HARMONY) == BARS


check()
