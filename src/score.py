"""A piece of looping music: parses short note strings, plays them on a ring and adds the room.

The couple's melody is built from their names in German note names, where B natural is called H: Jhon's half starts on
H, Christoph's half falls from C to H. In the safe room it stops one step short; only the ending with the ring goes home.
"""
import re

import numpy as np

from synth import Canvas, highpass, reverb, rng_for, room_ir

JHON = 'B4:2.5 A4:.5 B4:1 E5:2 D5:1 B4:1'
CHRISTOPH = 'C5:2.5 B4:.5 G4:1 A4:4'
JHON_AGAIN = 'B4:2.5 A4:.5 B4:1 F#5:2 E5:1 D5:1'
WAITING = 'C5:2 B4:1 E4:1 A4:4'
HOME = 'C5:2 B4:1 A4:1 G4:4'


def parse(notes):
    """'B4:2.5 -:1 E4+G4:2' -> [(['B4'], start, beats), ...]; '-' is a rest, '+' joins a chord."""
    out, at = [], 0.0
    for word in notes.split():
        names, beats = word.split(':')
        if names != '-':
            out.append((names.split('+'), at, float(beats)))
        at += float(beats)
    return out


def octave_down(notes):
    return re.sub(r'(?<=[A-G#])\d', lambda m: str(int(m[0]) - 1), notes)


class Piece:
    def __init__(self, name, seconds, beat=1.0, t60=3.5, bright=0.8):
        self.rng, self.beat = rng_for(name), beat
        self.dry, self.send = Canvas(seconds), Canvas(seconds)
        self.ir = room_ir(t60 * 1.15, t60, self.rng, bright, predelay=0.02)

    def put(self, sound, at, gain, pan=0.0, space=0.3):
        """One sound at a time in seconds."""
        self.dry.add(sound, at, gain, pan)
        self.send.add(sound, at, gain * space, pan)

    def play(self, instrument, notes, at, gain, pan=0.0, space=0.3, ring=0.0, loose=0.012, **options):
        """A note string from beat `at` on. ring: seconds each note sounds past its written length."""
        for names, start, beats in parse(notes):
            when = (at + start) * self.beat + self.rng.uniform(0, loose)
            for k, name in enumerate(names):
                sound = instrument(name, beats * self.beat + ring, self.rng, **options)
                self.put(sound, when + k * loose, gain * self.rng.uniform(0.9, 1.05), pan, space)

    def mix(self, wet=1.0):
        out = self.dry.buf + wet * reverb(self.send.buf, self.ir, wrap=True)
        return highpass(out, 32, wrap=True)


def broken_chords(piece, instrument, chords, at, gain, vel, **options):
    """One bar of four beats per chord ('G2 D3 A3 B3'), rolled slowly under a melody."""
    for bar, chord in enumerate(chords):
        for name, start in zip(chord.split(), (0, 0.5, 1.5, 3)):
            piece.play(instrument, f'{name}:{4 - start}', at + 4 * bar + start, gain, ring=1.2, vel=vel, **options)


def pad(piece, instrument, chords, at, beats, gain, overlap=1.5, space=0.5, **options):
    """Held chords, each melting into the next."""
    for k, chord in enumerate(chords):
        for name in chord.split():
            piece.play(instrument, f'{name}:{beats}', at + k * beats, gain, ring=overlap, space=space, **options)


def swell(x, *points):
    """Volume curve over a stereo sound; points are (0..1, level)."""
    return x * np.interp(np.linspace(0, 1, len(x)), *zip(*points))[:, None]
