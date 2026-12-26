"""Loudness after ITU-R BS.1770 at 48 kHz: integrated for loops, loudest 400 ms for one-shots of any length."""
import numpy as np

from synth import SR

SHELF = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
RUMBLE = ([1, -2, 1], [1, -1.99004745483398, 0.99007225036621])
BLOCK, HOP = int(0.4 * SR), int(0.1 * SR)


def _blocks(x):
    """Mean K-weighted power of every 400 ms block, channels summed. A mono file counts once, as in ffmpeg."""
    x = x if x.ndim == 2 else x[:, None]
    size = max(len(x), BLOCK) + SR
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(size))
    h = np.prod([np.polyval(b[::-1], z) / np.polyval(a[::-1], z) for b, a in (SHELF, RUMBLE)], axis=0)
    y = np.fft.irfft(np.fft.rfft(x, size, axis=0) * h[:, None], size, axis=0)[:max(len(x), BLOCK)]
    power = np.concatenate([[0], np.cumsum((y ** 2).sum(1))])
    starts = np.arange(0, len(y) - BLOCK + 1, HOP)
    return (power[starts + BLOCK] - power[starts]) / BLOCK


def _lufs(power):
    return -0.691 + 10 * np.log10(power + 1e-20)


def loudest(x):
    return _lufs(_blocks(x).max())


def integrated(x):
    blocks = _blocks(x)
    loud = blocks[_lufs(blocks) > -70]
    return _lufs(loud[_lufs(loud) > _lufs(loud.mean()) - 10].mean())
