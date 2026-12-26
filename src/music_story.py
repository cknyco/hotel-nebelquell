"""Music that belongs to moments: title, chase, finale, the three endings and death."""
import numpy as np

from bells import GLOCKE_NOTE, cracked_bell
from instruments import bow_stroke, chain_hit, choir, drum, felt_piano, glass, horn, strings, tick, zither
from score import CHRISTOPH, HOME, JHON, JHON_AGAIN, WAITING, Piece, broken_chords, octave_down, pad, swell
from synth import lowpass, samples, times, wander


def mus_title(rng):
    """Snow, his bell far below, and the melody trying to start."""
    s = 96
    p = Piece('mus_title', s, t60=5.5, bright=0.7)
    for note, gain in (('E2', 0.10), ('B2', 0.06)):
        p.put(strings(note, s, p.rng, edge=450, loop=True), 0, gain)
    for at, gain in ((1, 0.22), (49, 0.17)):
        p.put(lowpass(cracked_bell(6, 6, p.rng), 1500), at, gain, 0.4, 1.0)
    p.play(zither, 'B4:3 C5:1 B4:6 -:2 B4:3 A4:1 B4:5', 7, 0.30, 0.2, 0.8, ring=3, vel=0.3)
    pad(p, strings, ('E3 G3 B3', 'C3 G3 E4', 'A2 E3 C4', 'B2 F#3 E4', 'E3 G3 B3', 'C3 G3 D4', 'A2 E3 C4', 'B2 F#3 D#4'),
        28, 7, 0.060, overlap=2,
        edge=700, attack=2.5, release=2.5)
    p.play(felt_piano, 'B4:3.5 A4:.75 B4:2.75 E5:3.5 D5:1.75 B4:1.75 C5:3.5 B4:1 G4:2.5 F#4:7', 28, 0.42, -0.1, 0.6,
           ring=2.5, vel=0.4)
    p.play(zither, 'B4:3.5 A4:.75 B4:2.75 G5:3.5 F#5:1.75 E5:1.75 D#5:7', 63, 0.30, 0.2, 0.7, ring=2.5, vel=0.35)
    p.play(glass, 'B5:8 -:18 E6:8 -:20 F#5:8', 22, 0.040, -0.5, 0.9, ring=2)
    return p.mix()


# ---- Herr Glocke: seven quick beats to the bar, so his walk always comes down a step early

EIGHTH, CHASE_BARS = 0.2, 48
FIGURES = (('E2', 'E2', 'F2', 'E2', 'A#2', 'E2', 'D#2'), ('E2', 'E2', 'F2', 'E2', 'B2', 'C3', 'B2'),
           ('F2', 'F2', 'G2', 'F2', 'B2', 'F2', 'E2'), ('C2', 'C2', 'D2', 'C2', 'F#2', 'G2', 'F#2'))


def _shiver(note, seconds, rng):
    """High strings trembling on one note."""
    x = strings(note, seconds, rng, edge=2600, attack=0.4 * seconds, release=0.2)
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * times(seconds) + 2 * wander(seconds, 3, rng)))[:, None]


def mus_chase(rng):
    bar = 7 * EIGHTH
    p = Piece('mus_chase', CHASE_BARS * bar, beat=EIGHTH, t60=1.8, bright=0.7)
    low, mid = [drum(p.rng, 52, 0.8, 0.95) for _ in range(4)], [drum(p.rng, 92, 0.45, 0.8) for _ in range(4)]
    for b in range(CHASE_BARS):
        breakdown, full = 24 <= b < 28, b >= 32 or 8 <= b < 24
        at = b * bar
        if b % 2 == 0 or breakdown:
            p.put(cracked_bell(3.2, 3.4, p.rng), at, 0.50, 0.0, 0.35)
        if breakdown:
            p.put(low[b % 4], at, 0.5)
            p.put(low[(b + 1) % 4], at + 0.28, 0.3)
        else:
            for beat, drums, gain in ((0, low, 0.75), (2, mid, 0.32), (4, low, 0.6), (5, mid, 0.36),
                                      (6, mid, 0.42 if b % 4 == 3 else 0)):
                p.put(drums[(b + beat) % 4], at + beat * EIGHTH, gain, 0.25 if drums is mid else 0)
            figure = FIGURES[(b // 4) % 4 if b >= 8 else 0]
            for k, name in enumerate(figure):
                p.play(bow_stroke, f'{name}:1', b * 7 + k, 0.34 if k in (0, 4) else 0.24, -0.25, 0.15, ring=0.05,
                       loose=0.006, vel=0.85 if full else 0.55)
        if full or breakdown:
            p.put(chain_hit(p.rng, 0.5, 0.8), at + 4 * EIGHTH, 0.22, 0.45, 0.4)
            if b % 2:
                p.put(chain_hit(p.rng, 0.4, 0.6), at + 1 * EIGHTH, 0.16, 0.55, 0.4)
    for start in (8, 16, 32, 40):                                          # the couple's C and H, pulled down
        p.play(horn, 'C4:14 B3:14 C4:7 D#4:7 B3:14', start * 7, 0.17, -0.35, 0.5, vel=0.9, attack=0.08)
        p.play(horn, 'E2:14 E2:14 F2:14 E2:14', start * 7, 0.16, -0.2, 0.4, vel=0.9, attack=0.06)
    for start, notes in ((16, 'B5 C6'), (20, 'C6 D6'), (28, 'B5 C6 F6'), (40, 'E6 F6'), (44, 'F6 F#6 C6')):
        for name in notes.split():
            p.put(_shiver(name, 4 * bar, p.rng), start * bar, 0.055, 0.3, 0.4)
    return np.tanh(1.3 * p.mix())


# ---- finale. Bars of 2.5 s, laid out along the rules' clock: 40 s he comes in, 90 s the car is ready, 130 s it is over

BAR, FINALE_BARS = 2.5, 56
MINOR = ('E2 B3 E4 G4', 'E2 B3 E4 F#4', 'C2 G3 C4 E4', 'C2 G3 B3 E4', 'A2 A3 C4 E4', 'A2 E3 A3 C4', 'B2 F#3 B3 E4',
         'B2 F#3 B3 D#4')
CLIMB = ('E2 B3 E4 G4', 'F2 C4 F4 A4', 'F#2 C4 E4 A4', 'G2 D4 G4 B4', 'A2 E4 A4 C5', 'B2 F#4 B4 D#5')
BOARDING = ('G2 B3 D4 G4', 'E2 G3 B3 E4', 'C2 G3 C4 E4', 'D2 A3 D4 F#4', 'E2 G3 B3 E4', 'B2 F#3 B3 D4', 'C2 G3 C4 E4',
            'B2 F#3 B3 D#4')
RUN = (1, 2, 3, 2, 1, 2, 3, 2, 1, 3, 2, 3, 1, 2, 3, 2)                      # order of chord notes in sixteenths


def _chord(b):
    if b < 30:
        return MINOR[(b if b < 16 else b - 16) % 8]
    return CLIMB[b - 30] if b < 36 else BOARDING[(b - 36) % 8] if b < 52 else 'E2 B3 E4 G4'


def mus_finale(rng):
    p = Piece('mus_finale', FINALE_BARS * BAR, beat=BAR / 4, t60=2.2, bright=0.8)
    low, mid = [drum(p.rng, 55, 0.8, 0.9) for _ in range(4)], [drum(p.rng, 98, 0.4, 0.8) for _ in range(4)]
    ticks = [tick(p.rng, 1500), tick(p.rng, 1250)]
    for b in range(FINALE_BARS):
        at, notes = b * BAR, _chord(b).split()
        fight, board, tail = 16 <= b < 36, 36 <= b < 52, b >= 52
        for k in range(8):
            p.put(ticks[k % 2], at + k * BAR / 8, 0.13 if k % 2 == 0 else 0.08, 0.5)
        for beat in range(4):
            p.play(bow_stroke, f'{notes[0]}:1', 4 * b + beat, 0.34 if not tail else 0.2, 0, 0.2, loose=0.004,
                   vel=0.7 if fight or board else 0.35)
        if 10 <= b < 52:
            for k, pick in enumerate(RUN):
                gain = (0.13 if b < 16 else 0.18) * (1.25 if k % 4 == 0 else 1)
                p.play(bow_stroke, f'{notes[pick]}:.25', 4 * b + k / 4, gain, 0.3, 0.2, ring=0.04, loose=0.006, vel=0.6)
        if fight or board:
            for beat, drums, gain in ((0, low, 0.7), (1.5, low, 0.45), (2, mid, 0.42), (3, low, 0.5), (3.5, mid, 0.34)):
                p.put(drums[(b + int(beat)) % 4], at + beat * BAR / 4, gain, 0.2 if drums is mid else 0)
        elif 10 <= b < 16:
            p.put(low[b % 4], at, 0.3 + 0.06 * (b - 10))
        if fight and b % 2 == 0:
            p.put(cracked_bell(4, 4, p.rng), at, 0.42, -0.2, 0.4)
            p.put(chain_hit(p.rng, 0.6, 0.8), at + 2 * BAR / 4, 0.2, -0.5, 0.4)
        for name in notes[1:]:
            p.put(strings(name, BAR + 0.7, p.rng, edge=900 if b < 36 else 1500, attack=0.4, release=0.7), at,
                  0.05 if b < 16 or tail else 0.075, space=0.4)
    call = 'B3:5 A3:1 B3:2 E4:4 D4:2 B3:2 C4:5 B3:1 G3:2'
    p.play(horn, f'{call} F#3:8', 16 * 4, 0.20, -0.3, 0.45, vel=0.8, attack=0.1)
    p.play(horn, call, 24 * 4, 0.24, -0.3, 0.45, vel=0.9, attack=0.1)
    for k, name in enumerate(('B5', 'C6', 'E6')):
        p.put(swell(_shiver(name, 6 * BAR, p.rng), (0, 0), (1, 1)), 30 * BAR, 0.05, 0.3 * k - 0.3, 0.4)
    tune = f'{JHON} {CHRISTOPH} {JHON_AGAIN} C5:2 B4:1 A4:1 B4:4'
    for at in (36, 44):                                                    # their melody at last at full height
        p.play(strings, tune, at * 4, 0.16, 0.1, 0.4, ring=0.25, edge=2200, attack=0.09, release=0.2, players=7)
        p.play(horn, octave_down(tune), at * 4, 0.24, -0.3, 0.4, vel=0.85, attack=0.07)
    return np.tanh(1.2 * p.mix())


# ---- endings

HOME_CHORDS = ('G2 D3 A3 B3', 'E2 B2 G3 D4', 'C3 G3 B3 E4', 'D3 A3 D4 F#4', 'E2 B2 G3 B3', 'B2 F#3 A3 D4', 'C3 G3 D4 E4',
               'G2 D3 G3 B3')
HOME_PADS = ('G3 D4', 'G3 E4', 'G3 E4', 'F#3 D4', 'G3 B3', 'F#3 D4', 'G3 E4', 'G3 B3 D4')


def mus_ring(rng):
    """The melody once alone, once together in two voices, and it comes home."""
    p = Piece('mus_ring', 80, t60=3.0, bright=0.8)
    broken_chords(p, felt_piano, HOME_CHORDS[:7] + ('D3 A3 C4 G4',) + HOME_CHORDS
                  + ('G2 D3 G3 B3', 'C3 G3 D4 E4', 'G2 D3 G3 B3'), 0, 0.26, 0.28, pan=-0.2, space=0.35)
    p.play(felt_piano, f'{JHON} {CHRISTOPH} {JHON_AGAIN} {WAITING}', 0, 0.55, 0.1, 0.4, ring=1.5, vel=0.5)
    pad(p, strings, HOME_PADS[:7] + ('A3 C4',), 0, 4, 0.035, edge=700)
    pad(p, strings, HOME_PADS + ('G3 B3 D4', 'G3 C4 E4', 'G3 B3 D4', 'G3 B3'), 32, 4, 0.065, edge=1000)
    p.play(felt_piano, f'{JHON} {CHRISTOPH} {JHON_AGAIN} {HOME}', 32, 0.55, 0.05, 0.4, ring=1.5, vel=0.65)
    together = ('D4:2.5 C4:.5 D4:1 G4:2 F#4:1 D4:1 E4:2.5 D4:.5 B3:1 F#4:4 '
                'D4:2.5 C4:.5 D4:1 A4:2 G4:1 F#4:1 E4:2 D4:1 C4:1 B3:4')
    p.play(zither, together, 32, 0.40, 0.4, 0.5, ring=2.0, vel=0.45)
    p.play(horn, 'G3:8 E3:4 D3:4 E3:4 F#3:4 C3:2 D3:2 G3:6', 32, 0.07, -0.4, 0.6, vel=0.3, attack=0.4)
    p.play(zither, 'B4:3 C5:1 B4:4 -:4 G4:4', 64, 0.32, 0.4, 0.6, ring=3, vel=0.35)
    return p.mix()


def mus_rescued(rng):
    """Safe and tired; the last note stays open, because something was left behind."""
    p = Piece('mus_rescued', 64, t60=3.4, bright=0.7)
    pad(p, strings, HOME_PADS[:7] + ('G3 E4', 'G3 D4', 'G3 E4', 'A3 D4', 'G3 E4', 'G3 D4', 'G3 E4', 'A3 D4', 'A3 C4'), 0,
        4, 0.045, edge=700)
    broken_chords(p, felt_piano, HOME_CHORDS[:7] + ('C3 G3 B3 E4',), 0, 0.22, 0.22, pan=-0.2, space=0.35)
    p.play(zither, f'{JHON} {CHRISTOPH} {JHON_AGAIN} C5:2 B4:1 A4:1 B4:4', 0, 0.46, 0.2, 0.5, ring=2.2, vel=0.4)
    broken_chords(p, felt_piano, ('G2 D3 B3', 'C3 G3 E4', 'D3 A3 D4', 'E2 B2 G3', 'G2 D3 B3', 'C3 G3 E4', 'D3 A3 G4',
                                  'D3 A3 C4'), 32, 0.22, 0.2, pan=-0.2, space=0.4)
    p.play(felt_piano, '-:4 B4:3 A4:1 B4:8 -:4 C5:3 B4:1 G4:3 A4:5', 32, 0.40, 0.15, 0.5, ring=2, vel=0.35)
    return p.mix()


def mus_late(rng):
    """Locked in until dusk, but together: the melody in the minor, close and unhurried."""
    p = Piece('mus_late', 64, t60=3.4, bright=0.6)
    chords = ('E2 B2 G3 B3', 'C3 G3 B3 E4', 'A2 E3 G3 C4', 'B2 F#3 A3 D4', 'E2 B2 G3 B3', 'D3 A3 C4 F#4', 'C3 G3 B3 E4',
              'E2 B2 F#3 G3')
    broken_chords(p, felt_piano, chords * 2, 0, 0.26, 0.25, pan=-0.2, space=0.35)
    pad(p, strings, ('G3 B3', 'G3 E4', 'G3 C4', 'F#3 D4', 'G3 B3', 'F#3 C4', 'G3 E4', 'G3 B3') * 2, 0, 4, 0.040, edge=600)
    p.play(felt_piano, 'B4:2.5 A4:.5 B4:1 E5:2 D5:1 B4:1 C5:2.5 B4:.5 G4:1 F#4:4 '
           'B4:2.5 A4:.5 B4:1 D5:2 C5:1 A4:1 G4:2 F#4:1 D4:1 E4:4', 0, 0.52, 0.1, 0.4,
           ring=1.6, vel=0.42)
    p.play(zither, '-:4 B4:3 A4:1 B4:8 C5:3 B4:1 G4:4 F#4:4 E4:4', 32, 0.34, 0.35, 0.6, ring=2.5, vel=0.3)
    p.play(horn, 'E3:4 G3:4 -:8 B3:2 A3:2 E3:6', 36, 0.05, -0.5, 1.0, vel=0.2, attack=0.5)
    return p.mix()


def mus_dead(rng):
    """Quiet, not cruel."""
    p = Piece('mus_dead', 48, t60=5.0, bright=0.4)
    p.put(strings('E2', 48, p.rng, edge=320, loop=True), 0, 0.10)
    p.put(strings('B2', 48, p.rng, edge=320, loop=True), 0, 0.05)
    p.play(felt_piano, 'B3:3 C4:2 B3:7 -:3 A3:3 G3:2 F#3:10', 3, 0.42, 0, 0.7, ring=3, vel=0.3)
    pad(p, choir, ('E3 G3', 'C3 E3', 'A2 E3', 'B2 E3'), 0, 12, 0.045, overlap=3)
    p.put(lowpass(cracked_bell(6, 6, p.rng, GLOCKE_NOTE * 0.94), 700), 34, 0.10, 0.3, 1.2)
    return p.mix()


SOUNDS = {f.__name__: f for f in (mus_title, mus_chase, mus_finale, mus_ring, mus_rescued, mus_late, mus_dead)}
