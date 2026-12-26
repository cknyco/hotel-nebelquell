"""Music for after the case is solved: the sleeping house, the way home without fear, and the two endings that belong to it.

mus_asleep and mus_homeward are no names of the rules. The browser plays them instead of the music that a room or the platform had before,
see ASLEEP in web/js/audio.js, so they have a folder and an index.json of their own, asleep/.
"""
from functools import partial

from instruments import bow_stroke, choir, drum, felt_piano, glass, horn, strings, zither
from masks import exhale
from music_intro import ALONE, ANSWER, BESIDE, FIRST, LILT, SECOND, SHADED, TUNE, _bass, clarinet, music_box
from music_masks import guitar
from score import CHRISTOPH, JHON, JHON_AGAIN, Piece, octave_down, swell
from synth import lowpass
from waltz import QUESTION, RECORD, chords, cut, shifted

# their melody in three-four time, not quite home: a ring is missing
OPEN = f'{FIRST} {ANSWER} B4:2.5 A4:.5 B4:3 E5:2 D5:1 D#5:3 B4:2 D5:1 C5:2 A4:1 B4:6'
AT_HOME = OPEN.removesuffix('B4:6') + 'G4:6'                                                # and home
BESIDE_HOME = BESIDE.removesuffix('F#4:2 G4:1 E4:3 D4:3') + 'F#4:3 B3:6'


# ---- after the case

def mus_asleep(rng):
    """Every room that used to be afraid. The house breathes in for four seconds and out for four; now and then it dreams of the waltz. The first
    breath is the deepest: it is the one that one hears when the last fight is over."""
    s = 96
    p = Piece('mus_asleep', s, t60=5.5, bright=0.6)
    breaths = ('G2 D3 B3', 'C3 G3 E4', 'G2 D3 B3', 'E3 B3 G4', 'C3 G3 E4', 'D3 A3 D4', 'G2 D3 B3', 'E3 B3 G4', 'C3 G3 E4', 'G2 D3 B3',
               'A2 E3 C4', 'D3 A3 F#4')
    for k, notes in enumerate(breaths):
        for name in notes.split():
            p.play(strings, f'{name}:8', 8 * k, 0.085, 0, 0.5, ring=1.0, edge=620, attack=4.0, release=4.6)
            if k % 2:
                p.play(choir, f'{name}:8', 8 * k, 0.040, 0, 0.8, ring=1.5, attack=4.0, release=5.0)
        p.put(exhale(5.6, p.rng, ()), 8 * k + 3.4, 0.15 if k == 0 else 0.045, space=0.4)
    slow = Piece('mus_asleep_dream', s, t60=5.5, bright=0.7)
    slow.play(music_box, QUESTION, 16, 0.135, 0.25, 0.9, ring=2.4, loose=0.03, vel=0.45)
    slow.play(felt_piano, FIRST, 48, 0.20, -0.15, 0.8, ring=2.6, loose=0.03, vel=0.3)
    slow.play(music_box, 'C5:2.5 B4:.5 G4:3 B4:4', 64, 0.125, 0.25, 0.9, ring=2.4, loose=0.03, vel=0.45)
    return p.mix() + slow.mix()


BAR = 2.5                              # as in mus_finale, whose place it takes
WAY = ('G2 B3 D4 G4', 'E2 G3 B3 E4', 'C2 G3 C4 E4', 'D2 A3 D4 F#4', 'E2 G3 B3 E4', 'B2 F#3 B3 D4', 'C2 G3 C4 E4', 'E2 G3 B3 E4')
WALK = (1, 2, 3, 2, 1, 2, 3, 2)                                                              # chord notes in eighths


def mus_homeward(rng):
    """The platform with nobody left to be afraid of. It begins with held breath, starts to walk after ten seconds, and from the fortieth on their
    melody carries it: the car is ready by then."""
    bars = 40
    p = Piece('mus_homeward', bars * BAR, beat=BAR / 4, t60=2.8, bright=0.8)
    low = [drum(p.rng, 52, 0.7, 0.5) for _ in range(3)]
    for bar in range(bars):
        notes, walking, full = WAY[bar % 8].split(), 4 <= bar < 37, 16 <= bar < 32
        if walking:
            for beat in range(4):
                p.play(bow_stroke, f'{notes[0]}:1', 4 * bar + beat, (0.24 if beat % 2 == 0 else 0.15) * (1.2 if full else 0.8), -0.1, 0.25,
                       loose=0.005, vel=0.45)
            for k, pick in enumerate(WALK):
                p.play(zither, f'{notes[pick]}:.5', 4 * bar + k / 2, (0.15 if k % 4 == 0 else 0.11) * min(1, (bar - 2) / 6), 0.35, 0.35,
                       ring=1.0, vel=0.4)
        if 8 <= bar < 37:
            p.put(lowpass(low[bar % 3], 600), bar * BAR, 0.30 if full else 0.2, 0, 0.3)
        for name in notes[1:]:
            p.play(strings, f'{name}:4', 4 * bar, 0.075 if full else 0.055, 0, 0.45, ring=0.9, edge=1300 if full else 800, attack=0.7,
                   release=1.0)
    p.play(felt_piano, f'{JHON} {CHRISTOPH}', 32, 0.42, 0.05, 0.4, ring=1.2, vel=0.45)
    p.play(horn, 'G3:4 F#3:4 G3:8', 48, 0.10, -0.35, 0.6, vel=0.35, attack=0.4)
    tune = f'{JHON} {CHRISTOPH} {JHON_AGAIN} C5:2 B4:1 A4:1 B4:4'
    p.play(strings, tune, 64, 0.17, 0.1, 0.4, ring=0.25, edge=2000, attack=0.09, release=0.25, players=7)
    p.play(felt_piano, tune, 64, 0.26, 0.05, 0.35, ring=0.9, vel=0.6)
    p.play(strings, tune, 96, 0.18, 0.1, 0.4, ring=0.25, edge=2400, attack=0.08, release=0.25, players=7)
    p.play(horn, octave_down(tune), 96, 0.22, -0.3, 0.45, vel=0.7, attack=0.09)
    p.play(zither, 'D4:2.5 C4:.5 D4:1 G4:2 F#4:1 D4:1 E4:2.5 D4:.5 B3:1 F#4:4', 96, 0.22, 0.4, 0.4, ring=1.2, vel=0.5)
    p.play(felt_piano, f'{JHON} C5:2.5 B4:.5 G4:1 A4:5', 128, 0.40, 0.05, 0.45, ring=1.5, vel=0.42)
    return p.mix()


# ---- the endings

def _rocking(p, spans, gain, vel, first=0):
    """Bass on one, a harp on two and three: the left hand of the waltz, as quiet as a cradle or as wide as a ballroom."""
    for bar, (bass, held, plucked) in enumerate(chords(*spans), first):
        p.play(_bass, f'{bass}:2.6', 3 * bar, 0.30 * gain, -0.1, 0.25, ring=0.4)
        for beat in (1, 2):
            for k, note in enumerate(plucked.split()):
                p.play(zither, f'{note}:1', 3 * bar + LILT[beat] + 0.04 * k, (0.10 if beat == 1 else 0.08) * gain, 0.35, 0.5, ring=1.5, vel=vel)
        for note in held.split():
            p.play(strings, f'{note}:3', 3 * bar, 0.080 * gain, 0, 0.5, ring=1.8, edge=900, attack=0.95, release=1.7)


def mus_peace(rng):
    """The house is asleep, and nothing can be heard. Their melody as a cradle song; it stays on the third, because there is a question left."""
    beat, bars = 0.86, 36
    p = Piece('mus_peace', 3 * bars * beat, beat=beat, t60=4.0, bright=0.7)
    for name, gain in (('G2', 0.07), ('D3', 0.04)):
        p.play(strings, f'{name}:14', 0, gain, 0, 0.5, ring=1.5, edge=500, attack=3.5, release=5)            # "Listen." "I don't hear anything."
    _rocking(p, RECORD, 0.62, 0.3, first=4)
    p.play(music_box, ALONE, 12, 0.24, 0.1, 0.6, ring=2.0, loose=0.025, vel=0.6)
    p.play(strings, 'G4:12 E4:6 F#4:6 G4:6 D4:6 E4:6 D4:6', 12, 0.045, -0.15, 0.6, ring=1.6, edge=800, attack=1.2, release=1.8)
    p.play(felt_piano, OPEN, 60, 0.42, 0.05, 0.45, ring=1.7, loose=0.02, vel=0.42)
    p.play(partial(clarinet, dark=700, attack=0.2), 'D4:6 G4:6 E4:6 F#4:6 D4:3 F4:3 E4:3 D#4:3 D4:3 F#4:3 G4:6', 60, 0.09, -0.3, 0.5, ring=0.6)
    p.play(choir, 'G3+B3:6 G3+C4:3 G3+B3:3 A3+C4:3 G3+B3:3 F#3+A3:6 G3+B3:6 G3+C4:6 G3+B3:3 A3+C4:3 G3+B3:6', 60, 0.028, 0, 0.9, ring=2,
           attack=1.2, release=2.2)
    p.play(glass, 'G5:9 -:45 B5:6', 48, 0.035, 0.45, 0.9, ring=2)
    return p.mix()


def mus_midnight(rng):
    """The waltz in tune at last, played by the whole band. In its last sixteen bars the melody of the two men joins it, and both come home."""
    beat = 0.68
    p = Piece('mus_midnight', 144 * beat, beat=beat, t60=2.8, bright=0.85)
    _rocking(p, ((0, 48),), 1.0, 0.45)
    fiddles = partial(strings, edge=3000, attack=0.13, release=0.4, players=8)
    p.play(fiddles, cut(TUNE, (0, 16)), 0, 0.23, 0.1, 0.45, ring=0.4)
    p.play(partial(clarinet, dark=800, attack=0.14), cut(SECOND, (0, 16)), 0, 0.13, -0.35, 0.4, ring=0.4)
    p.play(horn, octave_down(cut(TUNE, (16, 32))), 48, 0.20, -0.25, 0.5, ring=0.25, vel=0.55, attack=0.12)
    p.play(fiddles, cut(TUNE, (16, 32)), 48, 0.17, 0.15, 0.5, ring=0.4)
    p.play(felt_piano, f'{FIRST} {ANSWER} {SHADED}', 48, 0.30, 0.08, 0.35, ring=1.4, vel=0.6)
    p.play(fiddles, cut(TUNE, (32, 48)), 96, 0.12, 0.1, 0.45, ring=0.4)
    p.play(music_box, shifted(cut(TUNE, (32, 48)), 1), 96, 0.055, 0.45, 0.6, ring=1.2, vel=0.7)
    p.play(horn, octave_down(AT_HOME), 96, 0.20, -0.25, 0.45, ring=0.25, vel=0.55, attack=0.12)
    p.play(felt_piano, AT_HOME, 96, 0.58, 0.05, 0.35, ring=1.6, vel=0.7)
    p.play(guitar, BESIDE_HOME, 96, 0.28, 0.35, 0.35, ring=1.4, vel=0.6)
    return swell(p.mix(), (0, 0.9), (0.33, 0.92), (0.7, 1.0), (0.97, 1.0), (1, 0.9))


SOUNDS = {f.__name__: f for f in (mus_peace, mus_midnight, mus_asleep, mus_homeward)}
