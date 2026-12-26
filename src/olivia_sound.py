"""What one hears of Olivia: light paws on four floors, the tag on her collar, and a sigh when she lies down. The lady of the house does not bark.

Everything is rounded off: no hard attack, little above 5 kHz, several versions of whatever comes often, and paws about 10 dB under his boots.

Usage: python src/olivia_sound.py     writes web/assets/audio/olivia/*.m4a and an index.json of its own, then checks the files
"""
import json
import sys

import numpy as np

import audio
import audio_check
from synth import band, burst, curve, fade, in_room, layer, lowpass, modes, noise, thump, unit
from voices import voice

FOLDER = 'olivia'
# name: (loudness, versions), as in mix.py; step_: audio.js varies their pitch a little as it does with all steps
ONE_SHOTS = {
    'step_olivia_carpet': (-44, 6), 'step_olivia_wood': (-40, 6), 'step_olivia_tile': (-41, 6), 'step_olivia_stone': (-41, 6),
    'olivia_tag': (-41, 4), 'olivia_sigh': (-34, 2),
}


# ---- paws: two touches in quick succession, a front paw and the hind paw of the other side, each a pad and a hint of claws

def _paws(rng, touch, echo, soft):
    gap = rng.uniform(0.100, 0.122)                                  # half a stride of her trot, see olivia_anims.py
    dry = layer(0.32, (touch(1.0), 0, rng.uniform(0.85, 1)), (touch(0.7), gap, rng.uniform(0.55, 0.75)))
    return fade(lowpass(in_room(dry, rng, *echo), soft), 0.002, 0.1)


def _pad(rng, low, high, weight):
    """A soft cushion that carries two kilos."""
    return thump(0.09, rng.uniform(250, 300), rng.uniform(150, 180), 0.045) * weight + 0.5 * burst(0.09, low, high, 0.03, rng)


def _claws(rng, body, t60, count=2):
    """Short blunt claws: one or two ticks that take their colour from the floor."""
    tick = modes(0.05, np.array(body) * rng.uniform(0.93, 1.07), [t60, t60 * 0.7, t60 * 0.5], [1, 0.5, 0.25])
    return layer(0.09, *[(tick, rng.uniform(0.001, 0.012), rng.uniform(0.4, 1)) for _ in range(count)])


def step_olivia_carpet(rng):
    pile = lambda: unit(band(noise(0.09, rng), 500, 2200) * curve(0.09, (0, 0.1), (0.02, 1), (0.09, 0)))
    return _paws(rng, lambda level: _pad(rng, 140, 700, 0.8) * level + 0.12 * pile(), (0.3, 0.04), 2600)


def step_olivia_wood(rng):
    board = np.array([215, 330, 520]) * rng.uniform(0.88, 1.12)
    hollow = lambda: modes(0.09, board, [0.07, 0.05, 0.035], [0.6, 0.6, 0.4])
    return _paws(rng, lambda level: (_pad(rng, 200, 1500, 0.5) + 0.5 * hollow()) * level + 0.16 * _claws(rng, (1350, 2300, 3400), 0.02),
                 (0.4, 0.10), 4200)


def step_olivia_tile(rng):
    return _paws(rng, lambda level: _pad(rng, 260, 1700, 0.5) * level + 0.18 * _claws(rng, (1900, 3050, 4300), 0.024), (0.8, 0.15), 4600)


def step_olivia_stone(rng):
    return _paws(rng, lambda level: _pad(rng, 240, 1500, 0.55) * level + 0.15 * _claws(rng, (1500, 2500, 3600), 0.016), (0.7, 0.13), 4200)


# ---- collar

def olivia_tag(rng):
    """A small brass tag against its ring: a few unhurried touches, warm rather than bright."""
    tag = np.array([1720, 2790, 4130]) * rng.uniform(0.96, 1.04)
    at = np.cumsum([0.004, *rng.uniform(0.06, 0.12, 3)])
    hits = [(modes(0.3, tag * rng.uniform(0.985, 1.015), [0.24, 0.15, 0.08], [1, 0.45, 0.15]), t, g) for t, g in zip(at, (0.8, 1, 0.55, 0.35))]
    return fade(lowpass(layer(0.75, *hits), 4500), 0.003, 0.2)


# ---- voice. Her vocal tract is about half as long as a man's, so all formants lie higher

def olivia_sigh(rng):
    """She has lain down: a long breath out through the nose with a small contented hum in it."""
    seconds = 1.5
    air = band(noise(seconds, rng), 280, 1500) * curve(seconds, (0, 0), (0.18, 1), (0.6, 0.55), (seconds, 0))
    pitch = rng.uniform(225, 255)
    hum = voice(seconds, ((0, pitch), (0.3, pitch * 1.04), (seconds, pitch * 0.62)), [(0, 'ng'), (seconds, 'u')], rng, breath=0.6, rough=0.15,
                tract=1.35, dullness=1.2, effort=0.3)
    hum = unit(hum) * curve(seconds, (0, 0), (0.22, 1), (0.8, 0.35), (1.2, 0), (seconds, 0))
    return fade(lowpass(0.75 * unit(air) + 0.4 * hum, 2200), 0.06, 0.4)


SOUNDS = {f.__name__: f for f in (step_olivia_carpet, step_olivia_wood, step_olivia_tile, step_olivia_stone, olivia_tag, olivia_sigh)}


def main():
    """Levels and encoder are those of audio.py, the checks those of audio_check.py."""
    root = audio.OUT
    audio.OUT = root / FOLDER
    audio.OUT.mkdir(parents=True, exist_ok=True)
    for old in audio.OUT.glob('*.m4a'):
        old.unlink()
    audio.RENDER |= SOUNDS
    index = dict(audio.build_shot(name, *ONE_SHOTS[name]) for name in SOUNDS)
    for entry in index.values():
        entry['files'] = [f'{FOLDER}/{file}' for file in entry['files']]
    (audio.OUT / 'index.json').write_text(json.dumps(index, indent=1) + '\n')

    problems = []
    for name, entry in index.items():
        for file in entry['files']:
            line, found = audio_check.check((name, entry, file, ONE_SHOTS[name][0]))
            print(line)
            problems += found
    print('\n'.join(problems) or 'no problems')
    sys.exit(bool(problems))


if __name__ == '__main__':
    main()
