"""Builds web/assets/audio: renders every sound, sets its level, encodes it to AAC and writes index.json.

    python src/audio.py            everything
    python src/audio.py mus_safe   only these names; the rest of index.json stays

index.json: {name: {loop, gain, bus, files, seconds, loopStart?, loopEnd?}}. Loops repeat from loopStart to loopEnd. The
file carries PAD seconds of the same ring on either side, so an encoder or decoder delay cannot open a seam.

The introduction has a folder and an index.json of its own, intro/: its bell, and one entry per page. All pages name the same
files, the layers of one waltz, and `gains` says how loud each layer is on that page; see music_intro.py and tolls.py.
    python src/audio.py intro      only that folder

asleep/ has its own index.json too, because the rules do not know what is in it: the music of the house once the case is solved, see
music_dawn.py. The song of the two on the radio of room 22 is no file of the game, see web/js/ui/song.js; mus_ours stands in for it.
    python src/audio.py asleep     only that folder
"""
import json
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import ambience
import ambience_masks
import bells
import foley
import foley_masks
import foley_tea
import loudness
import machines
import masks
import midnight
import music_dawn
import music_intro
import music_masks
import music_rooms
import music_story
import salsa
import tolls
import voices
import way_home
import weapons
from mix import AMBIENCE, ASLEEP, MUSIC, ONCE, ONE_SHOTS
from synth import SR, fade, highpass, rng_for, samples, unit

OUT = Path(__file__).resolve().parent.parent / 'web/assets/audio'
RENDER = {}
for part in (ambience, bells, foley, foley_tea, machines, music_rooms, music_story, voices, weapons, tolls,
             ambience_masks, foley_masks, masks, midnight, music_dawn, music_masks, salsa, way_home):
    RENDER |= part.SOUNDS
PEAK = 10 ** (-2 / 20)     # headroom for the overshoot of the encoder
PAD = 0.25
DENSE = -22                # least loudness of a one-shot at full level; rounds off clicks that are all peak and no body


def encode(x, path, rate):
    """aac_at is Apple's encoder: at the same rate it keeps clearly more of the highs than ffmpeg's own."""
    source = ['-f', 'f32le', '-ar', str(SR), '-ac', str(x.ndim), '-i', 'pipe:0']
    target = ['-c:a', 'aac_at', '-b:a', rate, '-fflags', '+bitexact', '-movflags', '+faststart', path]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *source, *target], input=x.astype('<f4').tobytes(), check=True)


def pressed(x, target, measure):
    """Peak at PEAK; if it is still too quiet for its target, round off the peaks until it fits."""
    drive, y = 1.0, PEAK * unit(x)
    while measure(y) < target:
        drive *= 1.15
        y = PEAK * unit(np.tanh(drive * unit(x)))
    return y


def encode_ring(x, path, rate):
    pad = samples(PAD)
    encode(fade(np.concatenate([x[-pad:], x, x[:pad]]), 0.005, 0.005), path, rate)


def build_loop(name, target, bus, rate, folder=''):
    x = pressed(RENDER[name](rng_for(name)), target, loudness.integrated)
    encode_ring(x, OUT / f'{folder}{name}.m4a', rate)
    seconds = len(x) / SR
    return name, dict(loop=True, gain=gain(target, loudness.integrated(x)), bus=bus, files=[f'{folder}{name}.m4a'],
                      seconds=seconds, loopStart=PAD, loopEnd=PAD + seconds)


def build_once(name, target, bus):
    """Music or a scene that ends: like a loop, but nothing is added on either side."""
    x = pressed(RENDER[name](rng_for(name)), target, loudness.integrated)
    encode(x, OUT / f'{name}.m4a', '160k')
    return name, dict(loop=False, gain=gain(target, loudness.integrated(x)), bus=bus, files=[f'{name}.m4a'], seconds=round(len(x) / SR, 3))


def build_shot(name, target, versions):
    """All versions share one gain, so each is brought to the same loudness in its file."""
    raw = [highpass(RENDER[name](rng_for(f'{name}{k or ""}')), 30) for k in range(versions)]
    takes = [pressed(x, max(target, DENSE), loudness.loudest) for x in raw]
    level = min(loudness.loudest(x) for x in takes)
    files = [f'{name}.m4a'] + [f'{name}_{k}.m4a' for k in range(2, versions + 1)]
    for x, file in zip(takes, files):
        encode(x * 10 ** ((level - loudness.loudest(x)) / 20), OUT / file, '128k' if x.ndim == 2 else '80k')
    return name, dict(loop=False, gain=gain(target, level), bus='ui' if name.startswith('ui_') else 'sfx', files=files,
                      seconds=round(max(len(x) for x in takes) / SR, 3))


def gain(target, level):
    return round(float(10 ** ((target - level) / 20)), 4)


def build(name):
    if name in ONCE:
        return build_once(name, *((MUSIC[name], 'music') if name in MUSIC else (AMBIENCE[name], 'ambience')))
    if name in MUSIC:
        return build_loop(name, MUSIC[name], 'music', '128k')
    if name in AMBIENCE:
        return build_loop(name, AMBIENCE[name], 'ambience', '96k')
    return build_shot(name, *ONE_SHOTS[name])


def build_intro(pool):
    """The layers keep their balance, so all share one lift; the two single voices are mono, which halves their memory."""
    folder = OUT / 'intro'
    folder.mkdir(parents=True, exist_ok=True)
    layers = dict(zip(music_intro.NAMES, pool.map(music_intro.render, music_intro.NAMES)))
    layers |= {name: layers[name].mean(1) for name in ('sour', 'thin')}
    lift = PEAK / max(np.abs(x).max() for x in layers.values())
    layers = {name: x * lift for name, x in layers.items()}
    pool.starmap(encode_ring, [(x, folder / f'{name}.m4a', '160k' if x.ndim == 2 else '96k') for name, x in layers.items()])
    toll = tolls.intro_toll(rng_for('intro_toll'))
    encode(toll, folder / 'intro_toll.m4a', '256k')
    files, end = [f'intro/{name}.m4a' for name in layers], PAD + len(layers['bed']) / SR
    stereo = {name: x if x.ndim == 2 else np.stack([x, x], 1) for name, x in layers.items()}
    pages = {page: dict(loop=True, gains=gains, bus='music', files=files, seconds=end - PAD, loopStart=PAD, loopEnd=end)
             for page, gains in music_intro.scenes(stereo).items()}
    shot = dict(loop=False, gain=1, bus='sfx', files=['intro/intro_toll.m4a'], seconds=round(len(toll) / SR, 3))
    (folder / 'index.json').write_text(json.dumps(pages | {'intro_toll': shot}, indent=1) + '\n')
    print(f'intro            {end - PAD:7.2f} s  {len(files)} layers, {len(pages)} pages, and the bell', flush=True)


def write_folder(folder, index):
    (OUT / folder).mkdir(parents=True, exist_ok=True)
    (OUT / folder / 'index.json').write_text(json.dumps(index, indent=1) + '\n')
    print(f'{folder:16} {", ".join(index) or "nothing"}', flush=True)


def build_asleep(pool):
    (OUT / 'asleep').mkdir(parents=True, exist_ok=True)
    write_folder('asleep', dict(pool.starmap(build_loop, [(name, target, 'music', '128k', 'asleep/') for name, target in ASLEEP.items()])))


FOLDERS = {'intro': build_intro, 'asleep': build_asleep}


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    if len(names) == 1 and names[0] in FOLDERS:
        with Pool(3) as pool:
            return FOLDERS[names[0]](pool)
    index_file = OUT / 'index.json'
    index = json.loads(index_file.read_text()) if names else {}
    if not names:
        for old in OUT.glob('*.m4a'):
            old.unlink()
    with Pool(3) as pool:
        for name, entry in pool.imap_unordered(build, names or [*MUSIC, *AMBIENCE, *ONE_SHOTS]):
            index[name] = entry
            print(f'{name:16} {entry["seconds"]:7.2f} s  gain {entry["gain"]:.3f}  {len(entry["files"])} file(s)',
                  flush=True)
        if not names:
            for build_folder in FOLDERS.values():
                build_folder(pool)
    index_file.write_text(json.dumps(dict(sorted(index.items())), indent=1) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
