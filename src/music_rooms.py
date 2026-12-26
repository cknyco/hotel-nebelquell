"""Music that belongs to places: six slow, sparse loops."""
import numpy as np

from bells import cracked_bell
from instruments import bowed_metal, choir, drum, felt_piano, glass, horn, strings, zither
from score import CHRISTOPH, JHON, JHON_AGAIN, WAITING, Piece, broken_chords, pad, swell
from synth import TAU, Canvas, band, burst, cycles, fade, hz, lowpass, reverb, room_ir, samples, times, wander

SAFE_CHORDS = ('G2 D3 A3 B3', 'E2 B2 G3 D4', 'C3 G3 B3 E4', 'D3 A3 D4 G4', 'E2 B2 G3 B3', 'B2 F#3 A3 D4', 'C3 G3 D4 E4',
               'D3 A3 C4 G4')
SAFE_PADS = ('G3 D4', 'G3 E4', 'G3 E4', 'A3 D4', 'G3 B3', 'F#3 D4', 'G3 E4', 'A3 C4')


def mus_safe(rng):
    """Office. The couple's melody on felt piano, answered by zither; it always stops on the step before home."""
    p = Piece('mus_safe', 96, t60=2.6, bright=0.6)
    broken_chords(p, felt_piano, SAFE_CHORDS * 2, 0, 0.26, 0.25, pan=-0.2, space=0.35)
    pad(p, strings, SAFE_PADS * 3, 0, 4, 0.035, edge=600)
    p.play(felt_piano, f'{JHON} {CHRISTOPH} {JHON_AGAIN} {WAITING}', 0, 0.55, 0.1, 0.4, ring=1.5, vel=0.5)
    p.play(felt_piano, JHON, 32, 0.5, 0.1, 0.4, ring=1.5, vel=0.45)
    p.play(zither, CHRISTOPH, 40, 0.42, 0.35, 0.5, ring=2.0, vel=0.4)
    p.play(felt_piano, JHON_AGAIN, 48, 0.5, 0.1, 0.4, ring=1.5, vel=0.5)
    p.play(zither, WAITING, 56, 0.42, 0.35, 0.5, ring=2.0, vel=0.4)
    broken_chords(p, felt_piano, ('G2 D3 B3', 'E2 B2 G3', 'C3 G3 E4', 'D3 A3 G4', 'E2 B2 G3', 'B2 F#3 D4', 'C3 G3 E4',
                                  'D3 A3 C4'),
                  64, 0.24, 0.22, pan=-0.2, space=0.35)
    p.play(zither, '-:4 B4:3 A4:1 B4:4 -:8 C5:3 B4:1 G4:4', 64, 0.30, 0.35, 0.6, ring=2.5, vel=0.3)
    return p.mix()


def mus_hall(rng):
    """Lobby, gallery, library. A cold fifth, single piano notes far apart, and glass somewhere upstairs."""
    s = 108
    p = Piece('mus_hall', s, t60=5.5, bright=0.6)
    for note, gain in (('E2', 0.10), ('B2', 0.055), ('E3', 0.03)):
        p.put(strings(note, s, p.rng, edge=420, loop=True), 0, gain, space=0.3)
    p.play(felt_piano, 'B3:3 C4:3 B3:7 -:5 F#4:2 E4:9 -:3 G3:3 F#3:3 E3:10', 4, 0.42, -0.15, 0.7, ring=3, vel=0.35)
    p.play(felt_piano, 'B4:2.5 A4:1 B4:9 -:6 C5:3 B4:3 G4:3 F4:12', 56, 0.32, 0.25, 0.8, ring=3, vel=0.28)
    p.play(glass, 'B5:9 -:12 C6:8 B5:9 -:20 F#5:9 -:14 G5:8 F#5:9', 9, 0.050, 0.5, 0.9, ring=2)
    for at, notes in ((26, 'C3 F#3'), (62, 'A2 C3 G#3'), (92, 'F2 B2')):
        pad(p, strings, (notes,), at, 9, 0.05, overlap=3, edge=520, attack=5, release=6)
    return p.mix()


# ---- dining hall and kitchen: a waltz remembered through a wall

WALTZ = 'C5:1 B4:1 F5:1 E5:3 C5:1 A4:1 B4:1 G#4:3 D5:1 C5:1 G5:1 F5:2 D5:1 B4:1 C5:1 D#5:1 E5:3'
LEFT_HAND = (('A2', 'C4+E4'), ('A2', 'C4+E4'), ('F2', 'A3+D4'), ('E2', 'G#3+D4'), ('D3', 'F3+A3'), ('D3', 'F3+B3'),
             ('B2', 'A3+D#4'), ('E2', 'G#3+D4'))


def _far_waltz(seconds, beat, bars, rng):
    """Out-of-tune piano, heard as if from another room on a worn record; breaks off after `bars`."""
    sour = {k: rng.normal(0, 13) for k in 'ABCDEFG'}
    far = Canvas(seconds, wrap=False)

    def key(name, at, gain):
        cents = sour[name[0]] + rng.normal(0, 3)
        far.add(felt_piano(hz(name) * 2 ** (cents / 1200), 1.6, rng, vel=0.7), at + rng.uniform(0, 0.03), gain)
    at = 0.0
    for word in WALTZ.split():
        name, beats = word.split(':')
        if at < bars * 3:
            key(name, at * beat, 0.8)
        at += float(beats)
    for bar, (bass, chord) in enumerate(LEFT_HAND[:bars]):
        key(bass, bar * 3 * beat, 0.6)
        for off in (1, 2):
            for name in chord.split('+'):
                key(name, (bar * 3 + off) * beat, 0.28)
    warp = np.arange(len(far.buf)) + 0.0042 * 48000 * (1 + wander(seconds, 0.6, rng)) + 30 * wander(seconds, 5, rng)
    worn = np.interp(warp, np.arange(len(far.buf)), band(far.buf[:, 0], 330, 2300))
    return worn[:, None] * [0.45, 0.6] + 0.75 * reverb(worn, room_ir(4.5, 4.0, rng, 0.4))


def mus_dread(rng):
    s = 90
    p = Piece('mus_dread', s, t60=4.0, bright=0.5)
    p.put(strings('E2', s, p.rng, edge=360, loop=True), 0, 0.09)
    p.put(strings(hz('F2') * 0.995, s, p.rng, edge=360, loop=True), 0, 0.045)
    p.put(_far_waltz(20, 0.60, 7, p.rng), 6, 0.32, space=0.1)
    p.put(_far_waltz(24, 0.78, 5, p.rng), 50, 0.27, space=0.1)
    for at in (2, 3.1, 29, 30.1, 46, 47.1, 72, 73.1):
        p.put(lowpass(drum(p.rng, 46, 1.1, 0.4), 300), at, 0.30, space=0.5)
    for at, notes in ((24, 'C4 C#4 F#4'), (38, 'B3 C4'), (68, 'D4 D#4 A4'), (82, 'B3 C4 F4')):
        pad(p, strings, (notes,), at, 7, 0.032, overlap=2.5, edge=700, attack=4.5, release=4)
    p.play(glass, 'E6:7 -:29 F6:7 -:10 E6:7', 31, 0.028, -0.5, 0.9, ring=2)
    return p.mix()


# ---- treatment, boiler room, bathhouse: pipes and water

def _pipe_drop(name, rng):
    """A drop that happens to hit a note."""
    f, t = hz(name), times(1.4)
    return fade(np.sin(TAU * cycles(f * (1 + 0.5 * np.exp(-t * 90)))) * np.exp(-t * 6) + 0.1
                * burst(1.4, 2000, 8000, 0.01, rng), 0.0008, 0.4)


def mus_depths(rng):
    s = 96
    p = Piece('mus_depths', s, t60=5.0, bright=0.9)
    p.put(strings('D2', s, p.rng, edge=340, loop=True), 0, 0.08)
    p.put(strings(hz('G#2') * 1.004, s, p.rng, edge=300, loop=True), 0, 0.03)
    for k in range(40):                                                    # the pump, a slow uneven pair of beats
        at = k * 2.4
        level = 0.5 + 0.5 * np.sin(np.pi * at / s)
        p.put(lowpass(drum(p.rng, 50, 0.7, 0.5), 420), at, 0.28 * level, space=0.35)
        p.put(lowpass(drum(p.rng, 44, 0.7, 0.3), 320), at + 0.42, 0.18 * level, space=0.35)
    drops = ('B5', 'C6', 'F5', 'E6', 'A#5', 'B5', 'F6', 'E5', 'C6', 'B5', 'A#5', 'E6', 'F5', 'B5')
    for k, name in enumerate(drops):
        p.put(_pipe_drop(name, p.rng), 3 + k * 6.6 + p.rng.uniform(0, 2.5), 0.13, p.rng.uniform(-0.7, 0.7), 0.9)
    for at, f, pan in ((8, 116, -0.5), (27, 164, 0.4), (44, 123, 0.0), (61, 174, -0.4), (78, 116, 0.5)):
        p.put(bowed_metal(f, 13, p.rng), at, 0.15, pan, 0.5)
    for at, notes in ((20, 'B3 C4'), (54, 'A#3 B3 E4'), (86, 'C4 F4')):
        pad(p, strings, (notes,), at, 8, 0.03, overlap=3, edge=600, attack=5, release=5)
    return p.mix()


def mus_spring(rng):
    """The Spring Chamber: beautiful and wrong. Glass chords, closed voices, and Christoph's half of the melody."""
    p = Piece('mus_spring', 96, t60=7.0, bright=1.0)
    p.put(strings('E2', 96, p.rng, edge=300, loop=True), 0, 0.07)
    chords = ('E4 B4 G5', 'C4 G4 F#5', 'A3 E4 B4', 'F4 C5 E5', 'E4 G4 D#5', 'C4 B4 E5', 'A3 G4 C5', 'B3 F#4 E5')
    pad(p, glass, chords, 0, 12, 0.060, overlap=4, space=0.8)
    pad(p, choir, ('E3 B3', 'C3 G3', 'A2 E3', 'F3 C4', 'E3 B3', 'C3 G3', 'A2 E3', 'B2 F#3'), 0, 12, 0.055, overlap=3)
    p.play(glass, 'C6:5 B5:2 G5:3 A5:7', 57, 0.075, 0.3, 0.9, ring=2)
    p.play(zither, 'C5:5 B4:2 G4:3 A4:7', 57.6, 0.11, 0.3, 0.9, ring=3, vel=0.2)
    p.play(zither, 'B4:4 E5:6 -:12 F#4:3 B4:8', 14, 0.09, -0.4, 1.0, ring=3, vel=0.2)
    return p.mix()


def _alp(numbers, piece, at, gain, pan):
    """Long horn that has only the natural notes of one tube; the eleventh lies between A and A sharp."""
    tube = hz('E1')
    for number, beats in numbers:
        if number:
            piece.put(lowpass(horn(tube * number, beats * piece.beat + 0.3, piece.rng, 0.4, 0.22), 1500), at
                      * piece.beat, gain, pan, 1.4)
        at += beats


def mus_station(rng):
    """Before the car runs: open sky, wire and one far horn."""
    s = 96
    p = Piece('mus_station', s, t60=6.0, bright=0.7)
    for note, gain in (('A2', 0.08), ('E3', 0.045), ('B3', 0.018)):
        p.put(strings(note, s, p.rng, edge=480, loop=True), 0, gain)
    _alp(((6, 2), (8, 1.5), (9, 1), (8, 5)), p, 6, 0.065, -0.4)
    _alp(((8, 1.5), (11, 2), (12, 1), (9, 5)), p, 34, 0.06, -0.4)
    _alp(((12, 2.5), (11, .5), (12, 1), (8, 6)), p, 66, 0.07, -0.4)
    p.play(glass, 'E6:10 -:20 F#6:10 -:18 B5:10', 18, 0.035, 0.5, 0.9, ring=2)
    for at, notes in ((22, 'G3 C4'), (50, 'A3 C4 F#4'), (80, 'G3 B3 E4')):
        pad(p, strings, (notes,), at, 10, 0.040, overlap=3, edge=700, attack=5, release=5)
    p.play(zither, 'B4:3 C5:1 B4:6 -:26 E4:3 G4:1 B4:6', 44, 0.14, 0.3, 0.9, ring=3, vel=0.25)
    p.put(lowpass(cracked_bell(5, 5, p.rng), 700), 88, 0.05, 0.6, 1.5)
    return p.mix()


SOUNDS = {f.__name__: f for f in (mus_safe, mus_hall, mus_dread, mus_depths, mus_spring, mus_station)}
