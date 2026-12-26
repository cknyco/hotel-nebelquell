"""The gramophone jumps, and the whole ballroom dances salsa: music of the ending "guests".

The tune is the waltz of that night. Its three beats to the bar fall on the strokes of the clave, so it is the same tune with other hips. In
the middle the brass plays the melody of the two of them, and the forty-one sing. 180 beats a minute: one basic step, "one two three,
five six seven", takes eight beats, 2 2/3 seconds.
"""
import numpy as np

from instruments import _read, _table, felt_piano, horn, pitch, strings
from music_intro import CHORDS, TUNE
from score import CHRISTOPH, HOME, JHON, JHON_AGAIN, Piece, octave_down, parse
from synth import TAU, band, burst, cycles, fade, hz, layer, modes, samples, strikes, thump, times, unit, wander
from voices import voice
from waltz import chords, cut, shifted

BEAT, BARS = 1 / 3, 72
INTRO, HEAD, STOP, SONG, CORO, STOP_2, HOMEWARD = 0, 4, 20, 22, 38, 54, 56             # first bar of each part


# ---- percussion

def conga(rng, f, kind):
    """open: the skin rings. slap: the hand closes it. touch: only palm and fingertips."""
    if kind == 'touch':
        return fade(layer(0.12, (thump(0.12, f * 0.8, f * 0.6, 0.05), 0, 0.8), (burst(0.12, 200, 1300, 0.02, rng), 0, 0.5)), 0.001, 0.04)
    skin = f * np.array([1, 1.52, 1.99, 2.46, 2.92])
    if kind == 'slap':
        return fade(np.tanh(1.8 * (0.5 * modes(0.2, skin * 1.9, [0.07, 0.05, 0.04, 0.03, 0.02], [1, 0.7, 0.6, 0.4, 0.3])
                                   + 0.9 * burst(0.2, 700, 6500, 0.045, rng))), 0.0006, 0.06)
    return fade(modes(0.55, skin, [0.42, 0.22, 0.14, 0.09, 0.06], [1, 0.32, 0.24, 0.12, 0.08]) + 0.5 * thump(0.55, f * 1.5, f, 0.06)
                + 0.3 * burst(0.55, 300, 3000, 0.02, rng), 0.0008, 0.15)


def cowbell(rng, mouth):
    """mouth: struck at the open end, low and long; otherwise at the neck, high and dry."""
    f, ring = (548, 0.24) if mouth else (815, 0.09)
    return fade(np.tanh(1.5 * (modes(0.35, [f, f * 1.51, f * 2.62, f * 4.1], [ring, ring * 0.8, ring * 0.5, ring * 0.3], [1, 0.9, 0.4, 0.2])
                               + 0.3 * burst(0.35, 1500, 7000, 0.012, rng))), 0.0006, 0.1)


def clave(rng):
    return fade(modes(0.16, [2380, 2465, 6200], [0.075, 0.06, 0.02], [1, 0.4, 0.15]) + 0.15 * burst(0.16, 2000, 8000, 0.005, rng), 0.0005, 0.05)


def shell(rng, f=1050):
    """Stick on the side of a timbale."""
    return fade(modes(0.12, f * np.array([1, 1.63, 2.71, 4.2]), [0.05, 0.035, 0.025, 0.015], [1, 0.8, 0.5, 0.3])
                + 0.5 * burst(0.12, 1800, 8000, 0.012, rng), 0.0005, 0.03)


def timbale(rng, f):
    return fade(modes(0.6, f * np.array([1, 1.59, 2.14, 2.65, 3.3]), [0.4, 0.28, 0.2, 0.14, 0.1], [1, 0.6, 0.5, 0.35, 0.2])
                + 0.6 * burst(0.6, 500, 6000, 0.04, rng), 0.0005, 0.15)


def guiro(rng, long):
    seconds = 0.26 if long else 0.09
    teeth = np.arange(0, seconds - 0.02, 1 / (150 if long else 190))
    tooth = modes(0.02, [2900, 4300, 6800], [0.008, 0.006, 0.004], [1, 0.8, 0.5])
    return fade(unit(strikes(seconds, teeth, np.linspace(0.5, 1, len(teeth)), tooth)), 0.01, 0.02)


def clap(rng):
    hands = [(burst(0.12, 700, 4200, 0.05, rng), at, g) for at, g in zip(np.sort(rng.uniform(0, 0.022, 7)), rng.uniform(0.5, 1, 7))]
    return layer(0.2, *hands)


# ---- bass, brass, and the guests

def plucked_bass(note, seconds, rng):
    """Double bass, picked hard: short, round, with enough overtones for small loudspeakers."""
    f, t = pitch(note), times(seconds)
    x = sum(np.exp(-0.42 * n) * np.exp(-t * (1.6 + 1.5 * n)) * np.sin(TAU * n * f * t + 0.3 * n) for n in range(1, 12))
    return fade(np.tanh(1.8 * unit(x)) + 0.08 * np.pad(burst(0.03, 300, 2500, 0.02, rng), (0, len(t) - samples(0.03))), 0.004,
                min(0.09, 0.4 * seconds))


def trumpet(note, seconds, rng, vel=0.8, attack=0.028):
    """The tone opens with the breath; a little late vibrato on long notes."""
    f0, t = pitch(note), times(seconds)
    breath = np.minimum(1, t / attack) * (0.80 + 0.20 * np.exp(-t * 7)) * (1 + 0.03 * wander(seconds, 5, rng))
    cents = -35 * np.exp(-t / 0.018) + rng.normal(0, 4) + 14 * np.sin(TAU * 5.6 * t) * np.clip((t - 0.28) / 0.25, 0, 1)
    phase = cycles(f0 * 2 ** (cents / 1200))
    dark = _table(f0, lambda f: 1 / (1 + (f / 750) ** 2.6))
    shine = lambda f: (1 + 0.8 * np.exp(-((f - 1300) / 600) ** 2)) * np.minimum(1, (f / 700) ** 0.4)
    bright = _table(f0, lambda f: shine(f) / (1 + (f / (1900 + 1500 * vel)) ** 2.6))
    return fade(unit((_read(dark, phase) * (1 - 0.75 * breath) + _read(bright, phase) * breath) * breath), 0.004, min(0.05, 0.3 * seconds))


def guest(note, seconds, rng, vowels, tract):
    """One of the forty-one sings; the crust is still in the throat, but the note is right."""
    f = hz(note)
    x = voice(seconds, ((0, f * 0.95), (0.06, f), (seconds, f)), [(k * seconds / max(1, len(vowels) - 1), v) for k, v in enumerate(vowels)], rng,
              0.35, 0.28, tract=tract, dullness=0.5, effort=1.0)
    return fade(unit(x), 0.03, min(0.12, 0.3 * seconds))


# ---- the waltz learns salsa

# beat of the waltz -> beat of the bar of four
SIDES = ({0: 0, 0.5: 0.5, 1: 1, 1.5: 1.5, 2: 2.5, 2.5: 3.5}, {0: 0, 0.5: 0.5, 1: 1.5, 1.5: 2, 2: 3, 2.5: 3.5})


def danced(notes):
    """A part in three-four time, set on the clave: [(note, start, beats), ...] in four-four time."""
    place = lambda at: 4 * int(at // 3) + SIDES[int(at // 3) % 2][at % 3]
    return [(names[0], place(start), place(start + beats) - place(start)) for names, start, beats in parse(notes)]


def doubled(notes):
    """A part in four-four time at half the pace; whatever is not on the first beat of a bar comes half a beat early."""
    early = lambda at: 2 * at if 2 * at % 4 == 0 else 2 * at - 0.5
    return [(names[0], early(start), early(start + beats) - early(start)) for names, start, beats in parse(notes)]


CLAVE = ((1, 2), (0, 1.5, 3))                                                                          # two and three
CASCARA = ((0, 1, 2, 2.5, 3.5), (0, 1, 1.5, 2.5, 3.5))
MONTUNO = ((0, 1, 1.5, 2.5, 3.5), (0.5, 1.5, 2.5, 3.5))
TUMBAO = (('touch', 0.45), ('touch', 0.25), ('slap', 0.8), ('touch', 0.25), ('touch', 0.45), ('touch', 0.25), ('open', 0.95), ('open', 0.8))
SONG_CHORDS = [CHORDS[c] for c in ('G', 'Em', 'C', 'D', 'Em', 'Bm', 'C', 'G') for _ in range(2)]
CORO_CHORDS = [CHORDS[c] for c in ('G', 'C', 'D', 'C')] * 4
STOP_CHORDS = [CHORDS[c] for c in ('Am', 'D7')]
FORM = [CHORDS['G'], CHORDS['C'], CHORDS['D'], CHORDS['D7'], *chords((0, 16)), *STOP_CHORDS, *SONG_CHORDS, *CORO_CHORDS, *STOP_CHORDS,
        *chords((32, 48))]
BELOW = 'D4:2.5 C4:.5 D4:1 G4:2 F#4:1 D4:1 E4:2.5 D4:.5 B3:1 F#4:4 D4:2.5 C4:.5 D4:1 A4:2 G4:1 F#4:1 E4:2 D4:1 C4:1 B3:4'


def _percussion(p, bar, level):
    """Everybody has his own strokes, and nobody is quite on the dot."""
    side, at, kit = bar % 2, 4 * bar, p.kit
    hit = lambda name, beat, gain, pan, space=0.2: p.put(kit[name][p.rng.integers(3)], (at + beat) * BEAT + p.rng.uniform(0, 0.006),
                                                         gain * level * p.rng.uniform(0.88, 1.05), pan, space)
    for beat in CLAVE[side]:
        hit('clave', beat, 0.17, 0.35, 0.4)
    if bar >= CORO and bar < STOP_2 or bar >= HOMEWARD:
        for beat, mouth in ((0, 1), (1, 0), (1.5, 0), (2, 1), (3, 0), (3.5, 0)):
            hit('mouth' if mouth else 'neck', beat, 0.20 if mouth else 0.10, 0.5)
    else:
        for beat in CASCARA[side]:
            hit('shell', beat, 0.15 if beat % 1 == 0 else 0.11, 0.45)
    for k, (kind, gain) in enumerate(TUMBAO):
        hit('low' if side and k == 3 else kind, k / 2, (0.75 if side and k == 3 else gain) * 0.42, -0.4)
    for beat, kind in ((0, 'scrape'), (1, 'short'), (1.5, 'short'), (2, 'scrape'), (3, 'short'), (3.5, 'short')):
        hit(kind, beat, 0.055, -0.6)


def _rhythm(p, bar, level=1.0, vel=1.7):
    """Bass and piano: the bass is always early, the piano runs in octaves round the clave."""
    bass, held, plucked = FORM[bar]
    following = FORM[(bar + 1) % BARS][0]
    low = lambda note: note if hz(note) < 105 else shifted(note, -1)
    p.play(plucked_bass, f'{shifted(held.split()[1], -2)}:1.4', 4 * bar + 1.5, 0.50 * level, 0, 0.08, loose=0.004)
    p.play(plucked_bass, f'{low(following)}:2.3', 4 * bar + 3, 0.56 * level, 0, 0.08, loose=0.004)
    tones = plucked.split()
    for k, beat in enumerate(MONTUNO[bar % 2]):
        inner = k % 2 == 1
        names = tones[:-1] if inner else [tones[-1 - (k // 2) % 2], shifted(tones[-1 - (k // 2) % 2], 1)]
        for name in names:
            p.play(felt_piano, f'{name}:{0.45 if inner else 0.7}', 4 * bar + beat, (0.13 if inner else 0.16) * level, -0.2, 0.2, loose=0.004,
                   vel=vel)


def _band(p):
    for bar in range(HEAD, BARS):
        if STOP <= bar < SONG or STOP_2 <= bar < HOMEWARD:
            continue
        _percussion(p, bar, 1.0)
        _rhythm(p, bar)
    # one two three, five six seven; the four is for smiling
    for start in (STOP, STOP_2):
        for k, names in enumerate(('E4 A4 C5', 'A4 C5 E5', 'C5 E5 A5', 'F#4 A4 D5', 'A4 D5 F#5', 'D5 F#5 A5')):
            beat = 4 * start + k + (k > 2)
            for name in names.split():
                p.play(trumpet, f'{name}:.45', beat, 0.16, 0.15, 0.3, loose=0.004)
            p.play(plucked_bass, f"{('A1', 'A1', 'B1', 'D2', 'D2', 'F#2')[k]}:.6", beat, 0.5, 0, 0.1, loose=0.003)
            for kind, gain, pan in (('clap', 0.26, -0.5), ('clap', 0.26, 0.55), ('open', 0.35, -0.4), ('mouth', 0.2, 0.5)):
                p.put(p.kit[kind][k % 3], beat * BEAT + p.rng.uniform(0, 0.008), gain, pan, 0.4)
    for bar, f in ((HEAD - 1, 0), (SONG - 1, 1), (CORO - 1, 0), (HOMEWARD - 1, 1), (BARS - 1, 0)):          # the timbales open every part
        for k, beat in enumerate((2, 2.5, 3, 3.25, 3.5, 3.75) if not f else (3.5, 3.75)):
            p.put(timbale(p.rng, (285, 285, 390, 390, 285, 390)[k]), (4 * bar + beat) * BEAT, 0.20 + 0.03 * k, 0.4, 0.3)


def _voices(p):
    def fiddles(notes, first, octave, gain):
        for note, at, beats in notes:
            tone = strings(shifted(note, octave), beats * BEAT * 0.94 + 0.03, p.rng, edge=4200, attack=0.025, release=0.05, players=5)
            p.put(tone, (4 * first + at) * BEAT, gain, space=0.3)

    def brass(notes, first, gain, pan=0.25, play=trumpet):
        for note, at, beats in notes:
            tone = play(note, max(0.12, beats * BEAT * 0.86), p.rng)
            p.put(tone, (4 * first + at) * BEAT + p.rng.uniform(0, 0.006), gain, pan, 0.3)

    trombone = lambda note, seconds, rng: horn(note, seconds, rng, 0.95, 0.05)
    head, home = danced(cut(TUNE, (0, 16))), danced(cut(TUNE, (32, 48)))
    fiddles(head, HEAD, 0, 0.20)
    fiddles(head, HEAD, 1, 0.10)
    # short answers of the brass, on the three side
    for bar in range(HEAD + 1, STOP, 2):
        top = FORM[bar][2].split()
        for tone in top[-2:]:
            brass([(shifted(tone, 1), 4 * bar + beat, 0.5) for beat in (1.5, 3)], 0, 0.075)
    ours = f'{JHON} {CHRISTOPH} {JHON_AGAIN} {HOME}'
    brass(doubled(ours), SONG, 0.20)
    brass(doubled(BELOW), SONG, 0.17, -0.3, trombone)
    fiddles(doubled(ours), SONG, 1, 0.05)
    call = (('B3', 1, 0.8, ('eh', 'eh')), ('B3', 2, 1.2, ('eh', 'o')), ('D4', 3.5, 1.7, ('o', 'a')), ('C4', 5.5, 1.3, ('a', 'eh')),
            ('E4', 7, 1.0, ('eh', 'o')))
    under = dict(B3='G3', D4='B3', C4='G3', E4='C4')
    choir = {}
    for note, at, beats, vowels in call:
        for name in (note, under[note]):
            choir[at, name] = [guest(name, beats * BEAT * 0.95, p.rng, vowels, tract) for tract in (0.88, 0.95, 1.02, 1.12)]
    for turn in range(4):
        first = CORO + 4 * turn
        for (at, name), singers in choir.items():
            for k, singer in enumerate(singers):
                p.put(singer, (4 * first + at) * BEAT + p.rng.uniform(0, 0.022), 0.105, (-0.7, 0.6, -0.25, 0.3)[k], 0.4)
        answer = [('F#5', 1, 0.5), ('A5', 1.5, 1), ('F#5', 2.5, 1), ('D5', 3.5, 1), ('E5', 5.5, 0.5), ('G5', 6, 1), ('A5', 7, 0.9)]
        brass(answer, first + 2, 0.15 + 0.02 * turn)
        brass([(octave_down(n), at, b) for n, at, b in answer], first + 2, 0.13, -0.3, trombone)
        if turn > 1:                                                                                   # and the fiddles begin to spin
            runs = [(CORO_CHORDS[bar][2].split() * 3)[:8] for bar in range(4)]
            fiddles([(note, 4 * bar + k / 2, 0.5) for bar in range(4) for k, note in enumerate(runs[bar])], first, 1, 0.055)
    brass(home, HOMEWARD, 0.20)
    fiddles(home, HOMEWARD, 1, 0.12)
    brass([(octave_down(n), at, b) for n, at, b in home], HOMEWARD, 0.15, -0.3, trombone)


def _kit(rng):
    makers = dict(clave=clave, shell=shell, clap=clap, mouth=lambda r: cowbell(r, True), neck=lambda r: cowbell(r, False),
                  scrape=lambda r: guiro(r, True), short=lambda r: guiro(r, False), low=lambda r: conga(r, 158, 'open'),
                  open=lambda r: conga(r, 212, 'open'), slap=lambda r: conga(r, 212, 'slap'), touch=lambda r: conga(r, 212, 'touch'))
    return {name: [make(rng) for _ in range(3)] for name, make in makers.items()}


def mus_guests(rng):
    """Four bars out of the horn of the gramophone, then the whole band stands in the room."""
    p, horn_ = (Piece(name, 4 * BARS * BEAT, beat=BEAT, t60=1.5, bright=0.9) for name in ('mus_guests', 'mus_guests_horn'))
    p.kit = horn_.kit = _kit(rng)
    for bar in range(HEAD):
        _percussion(horn_, bar, 1.0)
        if bar > 1:
            _rhythm(horn_, bar)
    _band(p)
    _voices(p)
    old = band(horn_.mix().mean(1), 280, 3300, wrap=True)
    return np.tanh(1.5 * p.mix()) + 0.9 * np.tanh(2.4 * old)[:, None] * [0.8, 0.55]


SOUNDS = {f.__name__: f for f in (mus_guests,)}
