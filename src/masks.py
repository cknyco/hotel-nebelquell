"""People of The Night of the Masks: the guilty one behind papier-mâché, the Steeped who may lie down at last, and Herr Glocke's farewell.

The mask speaks with one voice for all six, between a man's and a woman's: who it is, only the clock tells.
"""
import numpy as np

from bells import cracked_bell
from foley import creak, slam
from instruments import chain_hit
from score import parse
from synth import (SR, TAU, band, burst, convolve, curve, fade, hz, in_room, layer, lowpass, metal, modes, noise, resonate, reverb, room_ir,
                   samples, thump, times, unit, wander)
from voices import voice
from waltz import QUESTION, shifted


# ---- the guilty one

def _mask(x, rng):
    """Everything comes through a stiff shell close to the mouth: it booms a little, and its own breath rustles in it."""
    shell = x + 0.8 * resonate(x, 640, 3) + 0.6 * resonate(x, 1450, 4)
    return lowpass(shell, 3600) + 0.10 * unit(band(noise(len(x) / SR, rng), 700, 3000)) * np.abs(lowpass(np.abs(x), 12)) * 3


def _behind(seconds, pitch, vowels, rng, breath, rough, attack, release, effort=1.0):
    return fade(unit(_mask(unit(voice(seconds, pitch, vowels, rng, breath, rough, tract=1.04, dullness=0.5, effort=effort)), rng)), attack,
                release)


def _silk(seconds, rng, when):
    """A long cloak."""
    cloth = band(noise(seconds, rng), 500, 3400) * (0.6 + 0.4 * wander(seconds, 26, rng)) * np.exp(-((times(seconds) - when) / (0.26 * seconds)) ** 2)
    return unit(cloth)


def mask_alert(rng):
    """Air drawn in, sharply, and held; then half a word."""
    draw = 0.34
    air = resonate(noise(draw, rng), 1250, 2.2) + 0.7 * resonate(noise(draw, rng), 2500, 3)
    air = fade(unit(_mask(unit(air) * curve(draw, (0, 0.15), (0.26, 1), (0.31, 0.7), (draw, 0)), rng)), 0.008, 0.02)
    base = rng.uniform(178, 196)
    word = _behind(0.42, ((0, base), (0.1, base * 1.22), (0.42, base * 0.9)), [(0, 'uh'), (0.12, 'a'), (0.42, 'ng')], rng, 0.7, 0.25, 0.015,
                   0.25)
    return fade(in_room(layer(1.3, (air, 0, 0.8), (word, 0.47, 0.75), (_silk(0.7, rng, 0.3), 0.3, 0.16)), rng, 0.9, 0.14), 0.002, 0.3)


def mask_lunge(rng):
    """A short cry with the whole cloak in it."""
    base = rng.uniform(205, 235)
    cry = _behind(0.62, ((0, base * 0.85), (0.16, base * 1.45), (0.62, base * 0.95)), [(0, 'uh'), (0.12, 'a'), (0.62, 'eh')], rng, 0.7, 0.45,
                  0.02, 0.3, 1.5)
    return fade(in_room(layer(0.95, (cry, 0.02, 1.0), (_silk(0.7, rng, 0.2), 0, 0.42)), rng, 0.8, 0.12), 0.002, 0.25)


def mask_hurt(rng):
    """The shell cracks a little, and the breath behind it stops for a moment."""
    base = rng.uniform(200, 228)
    oh = _behind(0.42, ((0, base * 1.25), (0.42, base * 0.75)), [(0, 'a'), (0.2, 'uh'), (0.42, 'u')], rng, 0.6, 0.35, 0.006, 0.24)
    shell = modes(0.16, np.array([430, 905, 1620, 2700]) * rng.uniform(0.92, 1.08), [0.09, 0.06, 0.04, 0.02], [1, 0.8, 0.6, 0.4])
    shell += burst(0.16, 700, 5000, 0.03, rng)
    return fade(layer(0.65, (unit(shell), 0, 0.85), (oh, 0.02, 0.75), (_silk(0.5, rng, 0.12), 0, 0.2)), 0.0008, 0.18)


def mask_fall(rng):
    """A long breath out, knees, cloak; and the mask knocks on the floor, but stays on."""
    sigh = _behind(1.5, ((0, 205), (0.4, 176), (1.5, 118)), [(0, 'a'), (0.5, 'uh'), (1.5, 'u')], rng, 1.1, 0.25, 0.03, 0.9)
    knees = [(layer(0.5, (thump(0.5, 120, 52, 0.25), 0, 1), (burst(0.5, 130, 1500, 0.10, rng), 0, 0.5)), at, g) for at,
             g in ((0.62, 0.7), (1.02, 0.9))]
    knock = modes(0.3, [385, 810, 1490, 2350], [0.16, 0.1, 0.06, 0.03], [1, 0.7, 0.4, 0.2]) + 0.4 * burst(0.3, 500, 4000, 0.02, rng)
    return fade(in_room(layer(2.6, (sigh, 0, 0.55), *knees, (_silk(1.3, rng, 0.6), 0.5, 0.42), (unit(knock), 1.34, 0.42),
                              (unit(knock), 1.47, 0.16)), rng, 1.5, 0.20), 0.004, 0.6)


def step_mask(rng):
    """A dancing shoe: a light leather sole, a small hard heel, and silk that brushes after it. Quick, and very different from wet feet."""
    sole = burst(0.12, 700, 4200, 0.022, rng) + 0.28 * thump(0.12, 210, 130, 0.04)
    heel = modes(0.12, rng.uniform(1250, 1500) * np.array([1, 1.7, 2.6]), [0.03, 0.02, 0.012], [1, 0.6, 0.3])
    heel += 0.8 * burst(0.12, 1500, 7000, 0.010, rng)
    dry = layer(0.38, (sole, 0, rng.uniform(0.7, 0.9)), (unit(heel), rng.uniform(0.045, 0.06), rng.uniform(0.7, 1)),
                (_silk(0.26, rng, 0.12), 0.06, 0.13))
    return fade(in_room(dry, rng, 0.8, 0.13), 0.0008, 0.1)


# ---- the pipes, and the rest of the guests

def pipes_who(rng):
    """One breathed word, far away in the pipes. Only breath, no voice, and the pipe gives it its hollow note."""
    s = 2.6
    word = 0.95
    shape = curve(word, (0, 0), (0.10, 0.75), (0.24, 0.55), (0.45, 1), (word, 0))
    air = noise(word, rng)
    opening = curve(word, (0, 1), (0.2, 0.5), (0.4, 0))                                        # the h, and then the long u behind it
    who = band(air, 700, 3000) * opening * 0.35 + (unit(resonate(air, 330, 5)) + 0.55 * unit(resonate(air, 790, 7))) * (1 - 0.7 * opening)
    dry = layer(s, (unit(who) * shape, 0.02, 1))
    pipe = np.zeros(samples(0.25))
    pipe[0] = 1
    for k in range(1, 9):                                                                      # it runs up and down inside the iron
        pipe[samples(0.0229 * rng.uniform(0.985, 1.015) * k)] += (-0.72) ** k
    far = unit(convolve(dry, pipe)[:len(dry)])
    wet = unit(reverb(far, room_ir(2.4, 2.0, rng, 0.4, predelay=0.03)).sum(1))
    return fade(lowpass(0.45 * far + 0.8 * wet, 2100), 0.05, 0.8)


def _rest(rng, far):
    """One of them lies down: a breath out that sinks, cloth, and a body that comes to lie softly. far: 0 beside him .. 1 two floors away."""
    s = 2.4
    base = rng.uniform(88, 150)
    sigh = voice(1.3, ((0, base * 1.1), (1.3, base * 0.66)), [(0, 'uh'), (0.5, 'o'), (1.3, 'u')], rng, 1.3, 0.12, tract=rng.uniform(0.9, 1.06),
                 dullness=0.9, effort=0.5)
    sigh = unit(sigh) * curve(1.3, (0, 0), (0.22, 1), (0.6, 0.6), (1.3, 0))
    body = layer(1.0, (thump(0.5, 95, 48, 0.3), 0, 0.9), (burst(0.4, 90, 800, 0.16, rng), 0, 0.5), (thump(0.4, 85, 50, 0.22), 0.24, 0.45),
                 (_silk(0.8, rng, 0.25), 0, 0.22))
    return lowpass(layer(s, (sigh, 0, 0.55), (body, rng.uniform(0.6, 0.85), 0.75)), 3400 * (1 - far) ** 2 + 420)


def exhale(seconds, rng, chord=('G2', 'D3', 'G3', 'B3', 'D4')):
    """The house lets its breath go: air sinks through rooms, stairs and pipes, each with a note of its own, and under it lies a chord. Stereo."""
    t = times(seconds)
    swell = curve(seconds, (0, 0), (0.17 * seconds, 1), (0.40 * seconds, 0.72), (seconds, 0)) ** 1.5
    sinking = 1 - 0.38 * t / seconds
    air = np.zeros((len(t), 2))
    for f, level in ((520, 0.5), (330, 0.8), (215, 1.0), (140, 0.8)):
        for ch in range(2):
            flow = noise(seconds, rng)
            gliding = sum(resonate(flow, f * k, 4) * np.maximum(0, 1 - np.abs(sinking - k) / 0.13) for k in np.arange(0.62, 1.01, 0.095))
            air[:, ch] += level * unit(gliding)
    tones = sum(np.sin(TAU * hz(n) * t + k) * g for k, (n, g) in enumerate(zip(chord, (0.7, 0.8, 0.7, 0.45, 0.25))))
    return (lowpass(unit(air), 2200) + 0.05 * np.reshape(tones, (-1, 1))) * swell[:, None]


def all_rest(rng):
    """Near and far they lie down, one after the other. Then the whole house breathes out, for the first time since 1962, and is still. The
    breath comes early enough to be heard before the one who is not tired brings the music back, see HUSH in web/js/audio.js."""
    s = 12.0
    out = np.zeros((samples(s), 2))
    ir = room_ir(5.0, 4.2, rng, 0.45, predelay=0.03)
    for at, far, side in ((0.0, 0.1, 0.35), (0.5, 0.55, -0.6), (0.95, 0.3, -0.25), (1.45, 0.8, 0.7), (1.8, 0.5, 0.2), (2.3, 0.85, -0.7),
                          (2.75, 0.7, 0.45), (3.2, 0.95, -0.1)):
        one = layer(s, (_rest(rng, far), at, 1.0 - 0.72 * far))
        angle = (side + 1) * np.pi / 4
        out += one[:, None] * [np.cos(angle), np.sin(angle)] * (1 - 0.5 * far) + (0.12 + 0.35 * far) * reverb(one, ir) / 3
    breath = exhale(6.6, rng)
    timber = [(creak(rng, 0.8, (5, 14), (130, 240, 410)), at, g) for at, g in ((6.8, 0.09), (8.5, 0.06))]
    end = np.zeros_like(out) + layer(s, *timber)[:, None]
    end[samples(3.7):samples(3.7) + len(breath)] += breath
    return fade(unit(out) * 0.85 + 0.80 * end + 0.12 * unit(reverb(end, ir)), 0.004, 1.6)


# ---- Herr Glocke

def glocke_takes(rng):
    """The chain goes once round the mask and draws tight; he lifts, and cloth lies down over leather."""
    links = [(chain_hit(rng, 0.45, rng.uniform(0.6, 1)), at, 0.55 + 0.4 * at) for at in (0.0, 0.13, 0.25, 0.36, 0.46, 0.55)]
    tight = layer(0.9, (chain_hit(rng, 0.8, 1.0), 0, 1), (unit(metal(0.9, 300, 0.4, rng)), 0, 0.4), (slam(rng, 84, 0.16), 0, 0.5))
    shell = modes(0.2, [400, 870, 1560], [0.10, 0.06, 0.04], [1, 0.7, 0.4])
    leather = creak(rng, 0.7, (12, 30), (260, 470, 830))
    gasp = _behind(0.5, ((0, 210), (0.5, 165)), [(0, 'uh'), (0.5, 'ng')], rng, 1.0, 0.2, 0.02, 0.3)
    dry = layer(3.4, *links, (tight, 0.70, 0.9), (unit(shell), 0.70, 0.4), (gasp, 0.76, 0.28), (leather, 1.25, 0.30),
                (_silk(1.1, rng, 0.45), 1.2, 0.5),
                (slam(rng, 58, 0.24), 1.95, 0.65), (chain_hit(rng, 0.5, 0.6), 2.1, 0.3), (_silk(0.7, rng, 0.2), 2.2, 0.2))
    return fade(in_room(dry, rng, 1.5, 0.16), 0.001, 0.8)


HUM_BEAT = 0.66
HUMMED = shifted(QUESTION, -2)                                                  # his waltz, two octaves down; he stops on the long note


def glocke_hum(rng):
    """He hums the beginning of the waltz behind closed lips, deep and in tune, and takes his time. Nobody is in danger."""
    notes = [(names[0], start * HUM_BEAT, beats * HUM_BEAT) for names, start, beats in parse(HUMMED)]
    end = notes[-1][1] + notes[-1][2] + 0.9
    glide, line, loud = 0.07, [(0, hz(notes[0][0]) * 0.94)], [(0, 0)]
    for name, at, long in notes:
        line += [(at + glide, hz(name)), (at + long - 0.02, hz(name))]
        loud += [(at + 0.02, 0.72), (at + min(0.3, 0.5 * long), 1.0), (at + long - 0.05, 0.86)]
    line += [(end, hz(notes[-1][0]) * 0.985)]
    loud = [*loud[:-1], (notes[-1][1] + notes[-1][2] - 0.4, 0.75), (end, 0)]
    x = voice(end, line, [(0, 'ng'), (0.5 * end, 'ng'), (end, 'ng')], rng, 0.18, 0.05, tract=0.86, dullness=0.6, effort=0.75)
    chest = lowpass(x, 210) * 0.5
    return fade(in_room(lowpass(unit(x + chest) * curve(end, *loud), 2300), rng, 2.4, 0.22), 0.06, 0.9)


def bell_down(rng):
    """A bronze bell comes down on iron: the rim touches on one side first, rocks, and lies still. Then only the platform hums for a moment."""
    s = 3.6
    t = times(s)
    kiss = lambda vel: lowpass(cracked_bell(1.6, 1.5, rng, 118 * rng.uniform(1.99, 2.01), rattle=0.25), 1500 + 1800 * vel) * vel
    plate = metal(s, 96, 1.9, rng, 7)
    at = (0.0, 0.42, 0.66, 0.80, 0.88, 0.93)
    touches = [(kiss(v), a, 0.8) for a, v in zip(at, (0.8, 0.55, 0.4, 0.26, 0.17, 0.1))]
    weight = [(slam(rng, 55, 0.34), a, g) for a, g in ((0.0, 0.75), (0.42, 0.5), (0.66, 0.28))]
    hum = sum(a * np.sin(TAU * f * t + k) for k, (f, a) in enumerate(((58, 0.6), (118, 1.0), (145, 0.5),
                                                                      (232, 0.5)))) * np.exp(-t * 2.2) * np.minimum(1, t / 0.05)
    dry = layer(s, *touches, *weight, (unit(plate), 0, 0.22), (unit(hum), 0.02, 0.35), (chain_hit(rng, 0.5, 0.4), 1.35, 0.14))
    return fade(in_room(dry, rng, 1.8, 0.16), 0.001, 1.0)


SOUNDS = {f.__name__: f for f in (mask_alert, mask_lunge, mask_hurt, mask_fall, step_mask, pipes_who, all_rest, glocke_takes, glocke_hum,
                                  bell_down)}
