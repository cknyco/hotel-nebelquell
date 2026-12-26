"""Measures the finished files in web/assets/audio, since the sound was made without listening.

Decodes every file and checks: names against types.js, loudness against mix.py, clipping, offset, late starts, cut-off
ends, holes in loops and the loop seam. Exits non-zero with a list of problems.
"""
import json
import re
import subprocess
import sys
from multiprocessing.pool import ThreadPool

import numpy as np

import loudness
from audio import OUT
from mix import AMBIENCE, ASLEEP, MUSIC, ONE_SHOTS
from synth import SR, samples

TYPES = OUT.parent.parent / 'js/sim/types.js'
SLOW_START = {'mus_terrace', 'amb_train', 'steeped_moan', 'steeped_rise', 'glocke_swing', 'heal_bandage', 'crust_break',
              'glocke_recover', 'pipes_who', 'olivia_sigh'}    # swell in on purpose
FOLDERS = ('', 'olivia/', 'asleep/')     # each with an index.json; intro/ is mixed by music_intro.py


def decode(file):
    raw = ['ffmpeg', '-v', 'error', '-i', OUT / file, '-f', 'f32le', '-ar', str(SR)]
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', OUT / file],
                           capture_output=True, text=True, check=True)
    data = subprocess.run([*raw, 'pipe:1'], capture_output=True, check=True).stdout
    return np.frombuffer(data, '<f4').reshape(-1, int(probe.stdout)).astype(float)


def true_peak(x):
    """Peak between the samples, by four-fold oversampling."""
    return max(np.abs(np.fft.irfft(np.fft.rfft(part, axis=0), 4 * len(part), axis=0) * 4).max()
               for part in np.array_split(x, max(1, len(x) // (4 * SR))))


def low_share(x):
    """Part of the energy below 200 Hz, which small speakers drop."""
    power = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1)
    return power[:int(200 * len(x) / SR)].sum() / power.sum()


def failed(*tests):
    return [text for bad, text in tests if bad]


def check_loop(x, entry):
    """Compare the decoded ring with itself one loop later, and the step across the seam with ordinary steps."""
    start, end, pad = samples(entry['loopStart']), samples(entry['loopEnd']), samples(entry['loopStart']) // 2
    ring = x[start:end]
    step = np.abs(np.diff(x, axis=0)).max(1)
    seam = np.abs(x[start] - x[end - 1]).max() / np.quantile(step[start:end], 0.999)
    drift = np.sqrt(((x[start - pad:start + pad] - x[end - pad:end + pad]) ** 2).mean() / (ring ** 2).mean())
    seconds = np.sqrt((ring[:len(ring) // SR * SR] ** 2).mean(1).reshape(-1, SR).mean(1))
    problems = failed((seam > 1.5, f'seam step {seam:.1f} times normal'), (drift > 0.3, f'ring differs by {drift:.2f}'),
                      (seconds.min() < 10 ** (-60 / 20), 'silent second'))
    return problems, ring, f'seam {seam:4.2f} drift {drift:4.2f}'


def check_shot(name, x):
    level = np.abs(x).max(1)
    first = np.argmax(level > 0.05 * level.max()) / SR
    late = first > 0.045 and name not in SLOW_START and 'reload' not in name
    problems = failed((late, f'starts after {first * 1000:.0f} ms'),
                      (level[-samples(0.004):].max() > 0.02 * level.max(), 'cut off at the end'))
    return problems, x, f'start {first * 1000:3.0f} ms       '


def check(job):
    name, entry, file, target = job
    x = decode(file)
    problems, body, note = check_loop(x, entry) if entry['loop'] else check_shot(name, x)
    level = (loudness.integrated if entry['bus'] in ('music', 'ambience') else loudness.loudest)(body) + 20 * np.log10(entry['gain'])
    peak = true_peak(x)
    problems += failed((abs(level - target) > 1, f'loudness {level:.1f} instead of {target}'),
                       (peak > 1, f'true peak {20 * np.log10(peak):+.1f} dB'),
                       (np.abs(x.mean(0)).max() > 0.003, 'offset'))
    line = (f'{file:32} {level:6.1f} LUFS  peak {20 * np.log10(peak):5.1f} dB, played {20 * np.log10(peak * entry["gain"]):5.1f}  '
            f'under 200 Hz {100 * low_share(body):3.0f} %  {note}  {(OUT / file).stat().st_size // 1024:5} kB')
    return line, [f'{file}: {p}' for p in problems]


def wanted_names():
    source = TYPES.read_text()
    blocks = [re.search(rf'export const {table} = {{(.*?)\n}};', source, re.S)[1]
              for table in ('MUSIC', 'AMBIENCE', 'SOUNDS')]
    return {name for block in blocks for name in re.findall(r"(\w+): '", block)}


def main():
    from olivia_sound import ONE_SHOTS as HERS
    index = {name: entry for folder in FOLDERS for name, entry in json.loads((OUT / folder / 'index.json').read_text()).items()}
    targets = {**MUSIC, **AMBIENCE, **ASLEEP, **{name: level for name, (level, _) in (ONE_SHOTS | HERS).items()}}
    problems = [f'missing: {name}' for name in sorted(wanted_names() - set(index))]
    problems += [f'not in types.js: {name}' for name in sorted(set(index) - wanted_names() - set(ASLEEP))]
    jobs = [(name, entry, file, targets[name]) for name, entry in index.items() for file in entry['files']]
    there = [f'{folder}{f.name}' for folder in FOLDERS for f in (OUT / folder).glob('*.m4a')]
    problems += [f'unlisted file: {file}' for file in there if file not in {job[2] for job in jobs}]
    with ThreadPool(3) as pool:
        for line, found in pool.imap(check, jobs):
            print(line)
            problems += found
    print(f'\n{len(index)} names, {len(jobs)} files, {sum((OUT / file).stat().st_size for file in there) / 1e6:.1f} MB')
    print('\n'.join(problems) or 'no problems')
    sys.exit(bool(problems))


if __name__ == '__main__':
    main()
