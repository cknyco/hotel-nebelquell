"""The waltz of New Year's Eve 1962. It is the one the spa band plays in the introduction, and everything of The Night of the Masks comes from
it: the gramophone in the ballroom, the hunt of the guilty one, the ending in which it is in tune, what Herr Glocke hums, and the salsa.
"""
import re

import numpy as np

from music_intro import CHORDS, HARMONY, TUNE
from score import parse
from synth import samples

RECORD = ((0, 16), (32, 48))          # bars that fit on the record: the question, and the answer that comes home


def shifted(notes, octaves):
    return re.sub(r'(?<=[A-G#])\d', lambda m: str(int(m[0]) + octaves), notes)


def cut(notes, *spans):
    """Bars (first, last) of a part in three-four time without rests, as a note string of its own."""
    return ' '.join(f"{'+'.join(names)}:{beats}" for first, last in spans for names, start,
                    beats in parse(notes) if first * 3 <= start < last * 3)


def chords(*spans):
    """(bass, held, plucked) of those bars."""
    return [CHORDS[chord] for first, last in spans for chord in HARMONY[first:last]]


def darker(notes):
    """G major turned into G minor, with its sharp seventh."""
    return notes.replace('B', 'A#').replace('E', 'D#')


def played(x, seconds, speed):
    """Turns a ring of sound like a record. speed: curve over the new ring, relative; pitch and pace go together, and the ends meet."""
    place = np.cumsum(speed)
    place *= len(x) / place[-1]
    at, old = place % len(x), np.arange(len(x) + 1)
    assert len(speed) == samples(seconds)
    return np.stack([np.interp(at, old, np.append(ch, ch[0])) for ch in x.T], 1)


QUESTION = cut(TUNE, (0, 4))           # its first four bars, the ones that everybody in this house knows
