"""The pictures of Jhon's sketchbook for the case: six persons in their masks, six tools, six places, nine pieces of evidence.

Usage: python src/sketches.py [id ...]     writes web/assets/case/<id>.webp, 384 x 384, transparent, all or the named ones
Each function draws one picture with a Hand (pencil.py). Persons get the pencil of their own colour, everything else only a touch of one.
The nine pieces of evidence look the same whether the answer is yes or no.
"""
import pathlib
import sys

import numpy as np

import images
from pencil import Hand, curve, oval
from world_act2_case import WHO

OUT = pathlib.Path(__file__).resolve().parent.parent / 'web/assets/case'
COLOR = {w['id']: np.array([int(w['color'][i:i + 2], 16) for i in (1, 3, 5)]) / 255 for w in WHO}
EMBER, WATER, BRASS, WINE = np.array((0.89, 0.42, 0.16)), np.array((0.24, 0.60, 0.62)), np.array((0.78, 0.60, 0.24)), np.array((0.55, 0.16, 0.24))
SHADOW, WOOD, LEAF = np.array((0.50, 0.55, 0.66)), np.array((0.62, 0.42, 0.24)), np.array((0.36, 0.56, 0.34))


def leaf(a, b, wide, full=0.6):
    """Outline of a feather from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    u = b - a
    n = np.array((-u[1], u[0])) / np.linalg.norm(u) * wide
    side = [(0.0, 0.35), (0.3, 0.8), (full, 1.0), (0.88, 0.62), (1.0, 0.0)]
    return curve(np.array([a + u * t + n * w for t, w in side] + [a + u * t - n * w for t, w in side[-2::-1]]), True)


def cloak(h, low=64):
    """What all six wear: a black hood over the shoulders. Drawn first, the mask lies on it."""
    shape = curve(f'50,12 34,16 25,32 25,{low - 8} 20,{low + 8} 6,{low + 24} 2,101 98,101 94,{low + 24} 80,{low + 8} 75,{low - 8} 75,32 66,16', True)
    h.hatch(shape, 62, 1.8, 0.74, 1.0, soft=0.42)
    h.hatch(shape, 118, 3.0, 0.50, 0.9)
    h.line(shape, 1.15, 0.95, again=0.4)
    return shape


def eyes(h, x, y, rx, ry, tilt, gap=True):
    """Two holes with nothing behind them."""
    for m in (-1, 1):
        o = oval(50 + m * x, y, rx, ry, turn=-m * tilt)
        h.wipe(o)
        h.hatch(o, 50, 1.0, 1.2, 1.2, soft=0.95)
        h.line(o, 1.0, 1.1, again=0.5)
        if gap:
            h.line(oval(50 + m * x, y, rx + 2.2, ry + 2.2, 200, 340, turn=-m * tilt), 0.6, 0.6, again=0)


def cracks(h, *lines):
    for one in lines:
        h.line(one, 0.5, 0.75, straight=True, again=0)


# ---- the six

def tobler(h):
    """Raven, half from the side: the beak is the man."""
    c = COLOR['tobler']
    h.hatch('30,40 24,62 8,84 2,101 88,101 80,82 66,66 62,40', 62, 1.9, 0.80, 1.05, soft=0.5)
    h.line('27,46 24,62 8,84 2,100', 1.1)
    h.line('62,62 70,70 82,84 88,100', 1.1)
    for a, b, w in (((33, 34), (2, 46), 3.8), ((32, 29), (2, 30), 4.0), ((33, 24), (6, 14), 4.0), ((36, 20), (17, 1), 4.0), ((42, 17), (33, -4), 3.8)):
        f = leaf(a, b, w, 0.42)
        h.wipe(f), h.fill(f, c * 0.86, np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])) + 14), h.line(f, 0.9), h.line([a, b], 0.6, 0.7, again=0)
    face = curve('46,13 58,18 63,30 61,46 54,60 44,66 33,60 28,44 30,26 37,16', True)
    h.wipe(face), h.fill(face, c, 48, 0.9, 0.62), h.line(face, 1.15)
    beak = curve('56,31 68,31 82,37 93,46 98,58 97,63 90,56 80,53 68,54 57,55 53,43', True)
    h.wipe(beak), h.hatch(beak, 28, 1.5, 1.0, 1.1, soft=0.75), h.line(beak, 1.25, 1.1)
    h.wipe('57,45 70,45.4 84,48 94,55 84,49.6 70,47.2', share=0.8), h.line('55,46 70,46 84,48.5 95,57', 0.8, 1.0)
    o = oval(48, 35, 6.2, 5.6)
    h.wipe(o), h.hatch(o, 40, 0.9, 1.2, 1.2, soft=1.0), h.line(o, 1.2, 1.2), h.line(oval(48, 35, 9, 8.4, 170, 350), 0.7, 0.8, again=0)
    cracks(h, '34,52 39,50 41,55 46,54', '41,55 42,61', '36,24 40,28')


def wimmer(h):
    """Swan: two raised wings, a long neckless face, the only warm thing the beak."""
    cloak(h, 68)
    white = np.array((0.97, 0.965, 0.93))
    for m in (-1, 1):
        for dx, dy, w in ((46, -26, 5.0), (44, -40, 5.2), (37, -50, 5.4), (27, -55, 5.4), (16, -54, 5.2)):
            a, b = (50 + m * 13, 44), (50 + m * dx, 48 + dy)
            f = leaf(a, b, w)
            h.wipe(f), h.fill(f, white, 80, 0.9, 0.9), h.line(f, 0.95)
            h.hatch(leaf(a, ((a[0] * 2 + b[0]) / 3, (a[1] * 2 + b[1]) / 3), w * 0.9), 60 * m, 2.0, 0.4, 0.7, SHADOW)
            h.line([a, b], 0.55, 0.6, again=0)
    face = curve('50,24 62,28 67,42 65,60 58,75 50,80 42,75 35,60 33,42 38,28', True)
    h.wipe(face), h.fill(face, white, 70, 0.95, 0.95), h.line(face, 1.15)
    h.hatch('60,30 67,42 65,60 58,75 53,78 60,58 62,44', 64, 1.8, 0.5, 0.8, SHADOW)
    dark = curve('50,40 58,43 64,49 56,52 50,56 44,52 36,49 42,43', True)
    h.hatch(dark, 30, 1.3, 1.1, 1.1, soft=0.8)
    eyes(h, 9.5, 47.5, 4.6, 2.9, 16, False)
    beak = curve('50,53 55.5,58 56,70 57,80 50,86 43,80 44,70 44.5,58', True)
    h.wipe(beak), h.fill(beak, EMBER, 78, 1.0, 0.75), h.line(beak, 1.15), h.line('47.5,66 47.5,70', 0.7), h.line('52.5,66 52.5,70', 0.7), h.line('44,80 50,83 56,80', 0.7, again=0)
    knob = oval(50, 51.5, 5.4, 4.6)
    h.wipe(knob), h.hatch(knob, 40, 1.0, 1.1, 1.0, soft=0.7), h.line(knob, 1.1)
    cracks(h, '40,32 44,35 43,39', '62,62 58,64 59,69')


def kern(h):
    """Owl: round eyes, tufts, an old man's patience."""
    c = COLOR['kern']
    cloak(h, 70)
    for m in (-1, 1):
        f = leaf((50 + m * 14, 28), (50 + m * 34, 3), 5.4)
        h.wipe(f), h.fill(f, c * 0.8, 60 * m), h.line(f, 1.0), h.line([(50 + m * 14, 28), (50 + m * 33, 5)], 0.6, 0.7, again=0)
    face = curve('50,18 66,20 77,34 77,54 68,72 50,82 32,72 23,54 23,34 34,20', True)
    h.wipe(face), h.fill(face, c, 55, 0.9, 0.62), h.line(face, 1.2)
    for m in (-1, 1):
        disc = oval(50 + m * 12.6, 45, 13.2, 14.2)
        h.wipe(disc, share=0.55), h.fill(disc, c * 1.08, 20 * m, 0.6, 0.4), h.line(disc, 1.0)
        for a in np.radians(np.arange(0, 360, 24)):
            h.line([(50 + m * 12.6 + np.cos(a) * 8.6, 45 + np.sin(a) * 9), (50 + m * 12.6 + np.cos(a) * 12.4, 45 + np.sin(a) * 13.2)], 0.5, 0.6, again=0)
        o = oval(50 + m * 12.6, 45, 6.8, 6.8)
        h.hatch(o, 45, 0.9, 1.2, 1.2, soft=1.0), h.line(o, 1.2, 1.1)
    h.line('24,30 38,30 50,42 62,30 76,30', 1.4, 1.1)
    beak = curve('50,44 55,50 53,60 50,66 47,60 45,50', True)
    h.wipe(beak), h.hatch(beak, 70, 1.1, 1.1, 1.1, soft=0.8), h.line(beak, 1.2)
    for y, n in ((66, 5), (72, 4), (77, 3)):
        for k in range(n):
            h.line(oval(50 + (k - (n - 1) / 2) * 7, y - 2, 3.4, 4.2, 10, 170), 0.6, 0.75, again=0)


def moser(h):
    """Cat: ears, slanted eyes, whiskers."""
    c = COLOR['moser']
    cloak(h, 70)
    for m in (-1, 1):
        ear = f'{50 + m * 8},30 {50 + m * 27},4 {50 + m * 30},40'
        h.wipe(ear, True), h.fill(ear, c, 60 * m, 0.9, 0.6, straight=True), h.line(ear, 1.2, straight=True)
        inner = f'{50 + m * 15},28 {50 + m * 25},11 {50 + m * 26},34'
        h.wipe(inner, True, 0.8), h.hatch(inner, 70 * m, 1.7, 0.7, 0.9, WINE * 1.3, straight=True, soft=0.3), h.line(inner, 0.7, 0.8, straight=True, again=0)
    face = curve('50,24 66,26 77,40 77,56 68,70 57,79 50,81 43,79 32,70 23,56 23,40 34,26', True)
    h.wipe(face), h.fill(face, c, 52, 0.9, 0.62), h.line(face, 1.2)
    for y, w in ((29, 5), (34, 4)):
        h.line(f'{50 - w},{y - 2} 50,{y + 2} {50 + w},{y - 2}', 1.2, 0.9)
    for m in (-1, 1):
        h.line([(50 + m * 27, 50), (50 + m * 19, 53)], 1.1, 0.8, again=0), h.line([(50 + m * 26, 57), (50 + m * 18, 58)], 1.1, 0.8, again=0)
    eyes(h, 13, 46, 7.4, 4.6, 24)
    snout = curve('50,57 58,58 62,65 57,72 50,71 43,72 38,65 42,58', True)
    h.wipe(snout), h.line(snout, 0.8, 0.8)
    nose = '45,57 55,57 50,63'
    h.hatch(nose, 30, 0.9, 1.2, 1.1, straight=True, soft=0.9), h.line(nose, 1.0, straight=True)
    h.line('50,63 50,68 44,71', 0.9), h.line('50,68 56,71', 0.9)
    for m in (-1, 1):
        for y0, y1 in ((63, 57), (66, 66), (69, 76)):
            h.line([(50 + m * 10, y0), (50 + m * 30, (y0 + y1) / 2 - 1), (50 + m * 47, y1)], 0.75, 0.95, again=0.3)


def quell(h):
    """Peacock: he has brought his own applause."""
    c, green = COLOR['quell'], np.array((0.22, 0.55, 0.42))
    for a in np.radians((-84, 84, -63, 63, -42, 42, -21, 21, 0)):
        x, y = np.sin(a), -np.cos(a)
        a0, b0 = (50 + 9 * x, 52 + 9 * y), (50 + 47 * x, 50 + 47 * y)
        f = leaf(a0, b0, 7.4, 0.80)
        h.wipe(f), h.fill(f, green, np.degrees(np.arctan2(y, x)) + 20, 0.8, 0.5), h.line(f, 0.95), h.line([a0, (50 + 30 * x, 50 + 30 * y)], 0.55, 0.7, again=0)
        e = (50 + 38 * x, 50 + 38 * y)
        spot = oval(*e, 5.0, 5.0)
        h.wipe(spot), h.fill(spot, BRASS, 30, 1.0, 0.8), h.line(spot, 0.6, 0.7, again=0)
        h.fill(oval(*e, 3.0, 3.0), c, 60, 1.0, 1.0), h.hatch(oval(*e, 1.4, 1.4), 45, 0.8, 1.2, 1.0, soft=1.0)
    robe = '36,80 26,86 12,101 88,101 74,86 64,80'
    h.wipe(robe), h.hatch(robe, 62, 1.9, 0.8, 1.05, soft=0.5), h.line('36,80 26,86 12,100', 1.1), h.line('64,80 74,86 88,100', 1.1)
    face = curve('50,30 60,33 66,45 64,62 58,78 50,86 42,78 36,62 34,45 40,33', True)
    h.wipe(face), h.fill(face, c, 55, 0.95, 0.66), h.line(face, 1.2)
    for m in (-1, 1):
        for y in (44, 62):
            stripe = curve(f'{50 + m * 5},{y + 1} {50 + m * 10},{y - 2} {50 + m * 15},{y} {50 + m * 14},{y + 2.6} {50 + m * 9},{y + 1} {50 + m * 5},{y + 3}', True)
            h.wipe(stripe), h.line(stripe, 0.5, 0.6, again=0)
    eyes(h, 8.6, 53, 4.7, 3.4, 14, False)
    beak = curve('50,54 55,60 53,70 50,75 47,70 45,60', True)
    h.wipe(beak), h.fill(beak, BRASS, 75, 1.0, 0.8), h.line(beak, 1.1)
    for x in (44, 50, 56):
        h.line([(50 + (x - 50) * 0.3, 31), (x, 21)], 0.7, 0.9, again=0), h.hatch(oval(x, 20, 1.7, 1.7), 40, 0.8, 1.2, 1.0, soft=0.9)


def lenz(h):
    """Fox: a long nose for grease, and ears that hear every bolt."""
    c = COLOR['lenz']
    cloak(h, 72)
    for m in (-1, 1):
        ear = f'{50 + m * 7},31 {50 + m * 31},3 {50 + m * 32},42'
        h.wipe(ear, True), h.fill(ear, c, 60 * m, 0.95, 0.66, straight=True), h.line(ear, 1.2, straight=True)
        inner = f'{50 + m * 16},29 {50 + m * 28},9 {50 + m * 28},36'
        h.wipe(inner, True), h.hatch(inner, 72 * m, 2.0, 0.6, 0.8, straight=True), h.line(inner, 0.7, 0.8, straight=True, again=0)
        tip = f'{50 + m * 23.6},11.6 {50 + m * 31},3 {50 + m * 31.4},16'
        h.hatch(tip, 50, 1.0, 1.1, 1.1, straight=True, soft=0.8)
    ruff = '50,24 72,34 84,52 74,54 80,66 67,66 66,78 57,74 50,90 43,74 34,78 33,66 20,66 26,54 16,52 28,34'
    h.wipe(ruff, True), h.line(ruff, 1.1, straight=True)
    red = curve('50,24 64,27 74,38 80,50 66,55 58,60 54,74 50,80 46,74 42,60 34,55 20,50 26,38 36,27', True)
    h.fill(red, c, 56, 1.0, 0.72), h.line(red, 0.9, 0.9)
    eyes(h, 13.5, 47, 6.6, 3.5, 28)
    nose = curve('45,78 50,75.5 55,78 53,83 50,85 47,83', True)
    h.wipe(nose), h.hatch(nose, 40, 0.8, 1.2, 1.1, soft=1.0), h.line(nose, 1.1)
    for m in (-1, 1):
        for p in ((21, 60, 14, 62), (17, 71, 13, 73)):
            h.line([(50 + m * p[0], p[1]), (50 + m * p[2], p[3])], 0.6, 0.6, again=0)
    cracks(h, '46,30 50,34 49,39 53,42', '62,33 65,38')


ALL = {f.__name__: f for f in (tobler, wimmer, kern, moser, quell, lenz)}


# ---- the six tools

def knob(h, x, y, r, press=1.0):
    h.hatch(oval(x, y, r, r), 45, 0.9, 1.1 * press, 1.0, soft=0.8 * press), h.line(oval(x, y, r, r), 1.0)


def ground(h, x0, x1, y):
    """A little shadow, so that a thing stands somewhere."""
    h.hatch(oval((x0 + x1) / 2, y, (x1 - x0) / 2, 3.4), 8, 1.7, 0.55, 0.8)


def ice_axe(h):
    shaft = '22,87 28.5,91.5 73,27 66,23'
    h.fill(shaft, WOOD, 124, 0.8, 0.5, straight=True), h.line(shaft, 1.35, closed=True, straight=True)
    h.hatch('22,87 28.5,91.5 40,75 33.5,70.5', 40, 1.6, 0.9, 0.9, straight=True)
    h.hatch('22,87 28.5,91.5 17,98', 40, 1.1, 1.0, 0.9, straight=True, soft=0.5), h.line('22,87 16.5,98.5 28.5,91.5', 1.25, straight=True)
    pick = curve('64,16 52,12 36,13 20,20 8,33 24,27 40,23 54,24 64,28', False)
    h.wipe(np.vstack([pick, pick[:1]])), h.hatch(np.vstack([pick, pick[:1]]), 20, 1.8, 0.75, 0.9, soft=0.25), h.line(pick, 1.35)
    for x, y in ((14, 28), (19, 27), (24, 25.6), (29, 24.4)):
        h.line([(x, y - 1), (x + 1.6, y + 3)], 0.9, again=0)
    blade = '64,16 78,17 90,9 97,27 82,30 64,28'
    h.wipe(blade, True), h.hatch(blade, 62, 2.4, 0.5, 0.8, straight=True), h.line(blade, 1.35, straight=True)
    h.line('90,9 94,18 97,27', 1.7)
    h.wipe(oval(68, 22, 2.4, 2.4)), h.line(oval(68, 22, 2.4, 2.4), 0.9)
    strap = curve('38,70 54,78 66,72 60,62 47,62', False)
    h.line(strap, 1.8, 0.9, color=EMBER), h.line(strap + 0.8, 0.6, 0.8, again=0)


def brine_cask(h):
    ground(h, 14, 88, 92)
    body = curve('24,17 18,34 16,53 18,72 24,89 38,93.5 50,94.5 62,93.5 76,89 82,72 84,53 82,34 76,17', True)
    h.wipe(body), h.fill(body, WOOD, 86, 0.6, 0.30, 2.6), h.line(body, 1.3)
    for a in (-0.78, -0.42, 0.0, 0.42, 0.78):
        h.line([(50 + 26 * a, 21), (50 + 34 * a, 53), (50 + 26 * a, 92)], 0.75, 0.85, again=0.3)
    h.hatch('66,24 76,20 83,40 84,56 82,72 76,89 66,92 71,56', 84, 1.7, 0.6, 0.9)
    for y, w in ((30, 32.2), (71, 32.6)):
        hoop = curve([(50 - w, y), (50 - w * 0.6, y + 4.2), (50, y + 5.6), (50 + w * 0.6, y + 4.2), (50 + w, y), (50 + w, y + 6), (50 + w * 0.6, y + 10.2), (50, y + 11.6),
                      (50 - w * 0.6, y + 10.2), (50 - w, y + 6)], True)
        h.wipe(hoop), h.hatch(hoop, 50, 1.6, 0.85, 1.0, soft=0.45), h.line(hoop, 1.1)
    lid = oval(50, 17, 26.5, 7.6)
    h.wipe(lid), h.fill(lid, WATER, 12, 0.7, 0.45), h.line(lid, 1.3), h.line(oval(50, 18, 22.5, 5.4), 0.7, 0.7, again=0)
    for x, y, a in ((42, 16, -20), (56, 18, 16)):                                                    # what is in it
        g = oval(x, y, 8, 3.1, turn=a)
        h.wipe(g), h.fill(g, LEAF, 60, 1.0, 0.7), h.line(g, 1.0)
        for k in (-3, 0, 3):
            knob(h, x + k * np.cos(np.radians(a)), y + k * np.sin(np.radians(a)), 0.5)


def poker(h):
    h.line('80,14 26,82', 3.0, 1.1, straight=True, again=0.8), h.line('81.5,15 27.5,83', 0.8, 0.9, straight=True, again=0)
    ring = oval(85, 9.5, 7.4, 7.4)
    h.line(ring, 2.0, 1.1), h.line(oval(85, 9.5, 5.4, 5.4), 0.7, 0.8, again=0)
    for t in (0.10, 0.14, 0.18):
        h.line([(80 - 54 * t - 3, 14 + 68 * t - 2.5), (80 - 54 * t + 3, 14 + 68 * t + 2.5)], 1.6, 1.0, again=0)
    hook = curve('40,64 33,61 29,53 31,46', False)
    h.line(hook, 2.6, 1.1, again=0.8)
    h.line('26,82 20,91', 2.0, 1.1)
    h.hatch('44,58 48,62 24,92 17,92', 40, 1.2, 1.0, 1.0, soft=0.5)                                      # black up to here
    for p, c in (('52,95 44,88 45,78 51,70 51,79 57,74 60,63 67,74 72,70 74,82 70,92 62,96', EMBER), ('56,95 53,88 58,82 62,88 65,82 68,90 63,95', BRASS * 1.15)):
        f = curve(p, True)
        h.wipe(f), h.fill(f, c, 78, 0.95, 0.62), h.line(f, 0.95, 0.85)
    for x, y, r in ((40, 95, 4.6), (79, 95, 4.8), (31, 97, 3.2)):
        c = oval(x, y, r, r * 0.8)
        h.wipe(c), h.hatch(c, 50, 1.0, 1.0, 1.0, soft=0.6), h.line(c, 1.0)


def coal_shovel(h):
    """Cut from one piece of oak."""
    shaft = '78,6 84,10 53,55 47,51'
    h.fill(shaft, WOOD, 124, 0.7, 0.4, straight=True), h.line(shaft, 1.25, straight=True)
    grip = curve('70,3 74,-1 92,9 91,14 87,14 71,6', True)
    h.wipe(grip), h.fill(grip, WOOD, 30, 0.8, 0.45), h.line(grip, 1.25)
    blade = curve('40,42 60,56 60,68 48,88 38,97 22,92 9,79 8,70 18,58 30,43', True)
    h.wipe(blade), h.fill(blade, WOOD, 124, 0.65, 0.32), h.line(blade, 1.4)
    h.line('37,49 23,62 15,73', 0.8, 0.8), h.line('54,60 45,77 35,88', 0.8, 0.8)
    for x, y, r in ((29, 66, 8), (39, 70, 7.4), (28, 78, 8), (38, 81, 5.6), (20, 73, 5.4)):
        a = np.radians(np.arange(0, 360, 60) + 17 * x)
        lump = np.stack([x + r * np.cos(a) * (0.9 + 0.16 * np.sin(5 * a + y)), y + r * 0.86 * np.sin(a)], 1)
        h.wipe(lump, True), h.hatch(lump, 40 + 9 * r, 1.15, 1.05, 1.0, straight=True, soft=0.62), h.line(lump, 1.0, closed=True, straight=True)
        h.line([lump[3], (x, y - 1), lump[5]], 0.6, 0.5, straight=True, again=0)


def sluice_wheel(h):
    out, inner = oval(50, 47, 43, 42), oval(50, 47, 34, 33)
    ring = h.mask(out) & ~h.mask(inner)
    h.fill(ring, BRASS, 40, 0.8, 0.5)
    h.hatch(ring & h.mask('50,47 98,20 98,98 30,98'), 60, 1.8, 0.6, 0.9)
    h.line(out, 1.5), h.line(inner, 1.1)
    for a in np.radians(np.arange(-90, 270, 72)):
        u, n = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
        c = np.array((50, 47))
        spoke = np.array([c + u * 8 + n * 3.6, c + u * 34 + n * 2.4, c + u * 34 - n * 2.4, c + u * 8 - n * 3.6])
        h.fill(spoke, BRASS, np.degrees(a) + 30, 0.7, 0.45, straight=True), h.line(spoke[:2], 1.1), h.line(spoke[2:], 1.1)
    hub = oval(50, 47, 10, 10)
    h.wipe(hub), h.fill(hub, BRASS, 60, 0.8, 0.5), h.line(hub, 1.3)
    nut = np.stack([50 + 5 * np.cos(np.radians(np.arange(0, 360, 60))), 47 + 5 * np.sin(np.radians(np.arange(0, 360, 60)))], 1)
    h.hatch(nut, 30, 1.2, 0.9, 0.9, straight=True, soft=0.3), h.line(nut, 1.0, closed=True, straight=True)
    for a in np.radians((20, 92, 164, 236, 308)):                                                      # grips on the rim
        knob(h, 50 + 38.5 * np.cos(a), 47 + 37.5 * np.sin(a), 2.6)


def blasting_charge(h):
    for x, tilt in ((21, -2), (41, 0), (61, 2)):
        stick = np.array([(x, 34), (x + 18, 34), (x + 18 + tilt, 95), (x + tilt, 95)], float)
        h.wipe(stick, True), h.fill(stick, EMBER * (0.95, 0.72, 0.8), 88, 0.8, 0.5, straight=True), h.line(stick[[0, 3, 2, 1]], 1.25, straight=True)
        h.hatch(stick + ((11, 0), (0, 0), (0, 0), (11, 0)), 86, 1.7, 0.6, 0.9, straight=True)
        top = oval(x + 9, 34, 9, 3.4)
        h.wipe(top), h.line(top, 1.2), h.line(oval(x + 9, 34, 4, 1.4), 0.7, 0.8, again=0)
    for y in (52, 77):
        band = curve(f'17,{y} 35,{y + 2.4} 50,{y + 3} 65,{y + 2.4} 83,{y} 83,{y + 6} 65,{y + 8.4} 50,{y + 9} 35,{y + 8.4} 17,{y + 6}', True)
        h.wipe(band), h.hatch(band, 40, 1.4, 0.95, 1.0, soft=0.5), h.line(band, 1.1)
    fuse = curve('50,33 49,24 55,17 65,18 72,13 76,8', False)
    h.line(fuse, 2.0, 1.0, again=0.7)
    for a in np.radians(np.arange(0, 360, 36)):
        r = 12 if int(np.degrees(a) / 36 + 0.5) % 2 else 8
        h.line([(79 + 3.4 * np.cos(a), 9 + 3.4 * np.sin(a)), (79 + r * np.cos(a), 9 + r * np.sin(a))], 1.3, 1.0, again=0.4, color=EMBER)
    h.fill(oval(79, 9, 3, 3), BRASS * 1.2, 40, 1.1, 0.9), h.line(oval(79, 9, 3, 3), 0.8)


# ---- the six places

def winecellar(h):
    vault = curve('6,96 6,46 16,20 36,7 50,4 64,7 84,20 94,46 94,96', False)
    h.hatch(np.vstack([vault, vault[:1]]), 58, 2.2, 0.55, 0.9, soft=0.12)
    h.line(vault, 1.5)
    inner = curve('15,96 15,48 24,28 38,17 50,14 62,17 76,28 85,48 85,96', False)
    h.line(inner, 0.9)
    for a in np.radians((190, 215, 240, 262, 285, 308, 332)):
        h.line([(50 + 35.5 * np.cos(a), 50 + 36 * np.sin(a)), (50 + 43.5 * np.cos(a), 50 + 45 * np.sin(a))], 0.9, 0.9, again=0)
    for x, y in ((31, 78), (69, 78), (50, 46)):
        cask = oval(x, y, 18.5, 17.5)
        h.wipe(cask), h.fill(cask, WOOD, 80, 0.65, 0.34, 2.4), h.line(cask, 1.5), h.line(oval(x, y, 14.6, 13.8), 0.9, 0.9, again=0.3)
        for dx in (-7, 0, 7):
            s = 13.4 * np.sqrt(1 - (dx / 14.6) ** 2)
            h.line([(x + dx, y - s), (x + dx, y + s)], 0.6, 0.75, again=0)
        h.hatch(cask, 58, 3.2, 0.35, 0.8)
    for x, y in ((31, 86), (69, 86), (50, 54)):
        h.line([(x - 3, y), (x + 3, y)], 1.6, 1.1, again=0.5), h.line([(x, y - 3), (x, y + 3)], 1.3, 1.1, again=0)
    h.fill(curve('69,90 71,94 69,97 67,94', True), WINE, 70, 1.1, 0.9)


def surgery(h):
    for x in (8, 24, 40, 56, 72, 88):
        h.line([(x, 34), (x, 66)], 0.55, 0.5, again=0)
    for y in (40, 52, 64):
        h.line([(3, y), (97, y)], 0.55, 0.5, again=0)
    beam = '39,30 73,30 92,70 14,70'
    h.fill(beam, BRASS * (1.2, 1.25, 1.2), 82, 0.5, 0.26, 2.6, straight=True)
    h.line('97,6 78,6 60,12', 1.9, 1.0, straight=True), knob(h, 78, 6, 2.6)
    shade = curve('35,30 38,20 47,12 65,12 74,20 77,30', False)
    lid = np.vstack([shade, shade[:1]])
    h.wipe(lid), h.hatch(lid, 60, 1.6, 0.75, 0.9, soft=0.35), h.line(lid, 1.4), h.line(oval(56, 30, 21, 3.4), 1.0)
    couch = '10,68 80,68 80,76 10,76'
    h.wipe(couch, True), h.hatch(couch, 70, 1.8, 0.7, 0.9, WATER, straight=True, soft=0.45), h.line(couch, 1.35, closed=True, straight=True)
    head = '80,68 95,56 99,62 82,76'
    h.wipe(head, True), h.hatch(head, 30, 1.8, 0.7, 0.9, WATER, straight=True, soft=0.45), h.line(head, 1.3, closed=True, straight=True)
    for a, b in ((16, 28), (28, 16), (64, 76), (76, 64)):
        h.line([(a, 76), (b, 96)], 1.4, 1.0, again=0.4)
    h.line('8,97 92,97', 0.8, 0.7)


def boiler(h):
    body = curve('22,20 50,17 78,20 86,28 87,56 86,84 78,91 50,93 22,91 14,84 13,56 14,28', True)
    h.line('28,19 28,3', 1.3), h.line('40,17 40,3', 1.3), h.hatch('28,2 40,2 40,18 28,19', 88, 1.8, 0.7, 0.9, straight=True)
    h.line('66,17 66,8 97,8', 1.3, straight=True), h.line('74,18 74,16 97,16', 1.3, straight=True)
    h.hatch(body, 62, 2.0, 0.72, 0.95, soft=0.30), h.line(body, 1.5)
    for x in (21, 35, 50, 65, 79):
        knob(h, x, 27, 1.2), knob(h, x, 85, 1.2)
    dial = oval(68, 43, 10.5, 10.5)
    h.wipe(dial), h.line(dial, 1.3), h.line([(68, 43), (74, 37)], 1.2)
    for a in np.radians((150, 190, 230, 270, 310, 350, 30)):
        h.line([(68 + 7 * np.cos(a), 43 + 7 * np.sin(a)), (68 + 9 * np.cos(a), 43 + 9 * np.sin(a))], 0.7, again=0)
    door = curve('22,80 22,58 26,50 36,46 46,50 50,58 50,80', False)
    door = np.vstack([door, door[:1]])
    h.wipe(door), h.fill(door, EMBER, 78, 1.0, 0.75), h.line(door, 1.5)
    flame = curve('28,78 28,68 33,60 35,67 39,55 44,67 45,78', True)
    h.fill(flame, BRASS * 1.25, 80, 1.0, 0.8)
    for x in (29, 36, 43):
        h.line([(x, 52), (x, 79)], 1.5, 1.05, again=0.4)
    h.line('22,64 50,64', 1.3)
    h.line('18,92 18,98', 2.0), h.line('82,92 82,98', 2.0), ground(h, 10, 90, 98)


def baths(h):
    roof = curve('6,36 18,17 36,7 50,5 64,7 82,17 94,36', False)
    h.line(roof, 1.3), h.line('6,36 94,36', 1.1)
    for x0, x1 in ((50, 50), (34, 28), (66, 72), (19, 13), (81, 87)):
        y = np.interp(x0, roof[:, 0], roof[:, 1])
        h.line([(x0, y), (x1, 36)], 0.8, 0.9, again=0)
    h.line(curve('15,24 32,17 50,15 68,17 85,24', False), 0.7, 0.8, again=0)
    edge = '18,48 82,48 98,92 2,92'
    pool = '24,53 76,53 88,86 12,86'
    h.line(edge, 1.3, closed=True, straight=True)
    for t in (0.2, 0.4, 0.6, 0.8):
        h.line([(18 + 64 * t, 48), (24 + 52 * t, 53)], 0.7, again=0), h.line([(12 + 76 * t, 86), (2 + 96 * t, 92)], 0.7, again=0)
    h.fill(pool, WATER, 4, 0.8, 0.62, 2.2, straight=True), h.line(pool, 1.4, closed=True, straight=True)
    for x, y, w in ((34, 61, 9), (58, 60, 8), (28, 71, 11), (54, 70, 12), (38, 80, 13), (68, 79, 11)):
        h.line([(x - w / 2, y), (x - w / 4, y - 1.8), (x, y), (x + w / 4, y + 1.8), (x + w / 2, y)], 0.95, 0.95, again=0)
    for x in (68, 78):                                                                                  # the ladder
        r = curve(f'{x},74 {x},50 {x + 1},43 {x + 5},42 {x + 7},47 {x + 7},52', False)
        h.line(r, 1.5, 1.1)
    for y in (57, 64, 71):
        h.line([(68, y), (78, y)], 1.3, 1.0, again=0.3)


def laundry(h):
    rope = curve('2,14 26,19 50,20 74,19 98,14', False)
    for x0, x1, low in ((8, 44, 72), (54, 91, 64)):
        sheet = curve([(x0, 18.5), ((x0 + x1) / 2, 21), (x1, 18.5), (x1 + 1, 40), (x1 - 1, low), (x1 - 9, low + 3), ((x0 + x1) / 2, low - 2), (x0 + 8, low + 3), (x0 - 1, low), (x0 + 1, 40)], True)
        h.wipe(sheet), h.line(sheet, 1.35)
        for t in (0.2, 0.42, 0.63, 0.84):
            x = x0 + (x1 - x0) * t
            h.line([(x, 23), (x + 1.4, 42), (x - 1, low - 6)], 0.7, 0.7, again=0)
        h.hatch(curve([(x1 - 9, 21), (x1, 19), (x1 + 1, 40), (x1 - 1, low), (x1 - 8, low)], True), 80, 2.0, 0.5, 0.8, SHADOW * 0.8)
        for x in (x0 + 4, x1 - 4):
            peg = f'{x - 1.7},13 {x + 1.7},13 {x + 1.4},24 {x - 1.4},24'
            h.wipe(peg, True), h.fill(peg, WOOD, 80, 1.0, 0.7, straight=True), h.line(peg, 0.9, closed=True, straight=True)
    h.line(rope, 1.2, 1.0)
    tub = curve('28,80 32,97 68,97 72,80', False)
    tub = np.vstack([tub, tub[:1]])
    h.wipe(tub), h.hatch(tub, 84, 2.0, 0.7, 0.9, BRASS, soft=0.45), h.line(tub, 1.4)
    rim = oval(50, 80, 22.5, 4.6)
    h.wipe(rim), h.fill(rim, WATER, 8, 0.8, 0.6), h.line(rim, 1.3)
    for x, y, r in ((40, 77, 4.6), (48, 75, 5.6), (57, 77, 4.8), (52, 71, 3.4)):
        b = oval(x, y, r, r * 0.9)
        h.wipe(b), h.line(b, 0.8, 0.8)


def chapel(h):
    arch = curve('26,72 26,40 31,24 40,12 50,3 60,12 69,24 74,40 74,72', False)
    window = np.vstack([arch, arch[:1]])
    h.fill(window, WATER, 66, 0.6, 0.36)
    for x, y, r, c in ((39, 50, 7, WINE * 1.3), (61, 50, 7, BRASS), (50, 27, 7.5, EMBER), (39, 66, 5, BRASS), (61, 66, 5, WINE * 1.3)):
        o = oval(x, y, r, r)
        h.wipe(o), h.fill(o, c, 50, 0.85, 0.6), h.line(o, 0.9)
    h.line(arch, 1.7), h.line('26,72 74,72', 1.5), h.line('50,35 50,72', 1.2), h.line('27,40 40,36 50,40 60,36 73,40', 1.0)
    outer = curve('19,74 19,39 25,20 36,6 44,-2', False)
    h.line(outer, 0.9, 0.8), h.line(outer * (-1, 1) + (100, 0), 0.9, 0.8)
    for x in (9, 91):
        candle = f'{x - 3},58 {x + 3},58 {x + 3},88 {x - 3},88'
        h.line(candle, 1.1, closed=True, straight=True), h.hatch(f'{x},59 {x + 3},59 {x + 3},88 {x},88', 86, 1.5, 0.6, 0.8, straight=True)
        f = curve(f'{x},42 {x + 3.2},50 {x},56 {x - 3.2},50', True)
        h.fill(f, EMBER, 80, 1.0, 0.8), h.line(f, 0.8)
    for y, x0, x1 in ((82, 20, 80), (92, 15, 85)):
        pew = f'{x0},{y} {x1},{y} {x1},{y + 5} {x0},{y + 5}'
        h.wipe(pew, True), h.fill(pew, WOOD, 6, 0.7, 0.4, straight=True), h.line(pew, 1.2, closed=True, straight=True)


# ---- the nine places for the evidence: they do not tell which way it went

def smokes(h):
    """A glove."""
    g = curve('30,95 32,74 24,62 11,50 8,42 14,39 25,47 33,54 30,34 27,16 30,9 36,11 40,28 42,42 43,22 44,7 49,3 54,7 54,24 54,42 58,26 62,12 67,9 71,13 68,30 64,46 72,36 79,27 84,27 86,32 '
              '80,46 72,62 70,76 71,95', True)
    h.wipe(g), h.fill(g, np.array((0.96, 0.95, 0.90)), 80, 0.8, 0.6), h.line(g, 1.45)
    h.hatch('58,60 72,50 78,46 72,62 70,76 71,94 58,95', 72, 1.8, 0.55, 0.9, SHADOW * 0.85)
    for p in ('40,46 40,62', '50,45 50,62', '60,47 58,62'):
        h.line(p, 0.9, 0.9, again=0.3)
    cuff = curve('30,80 50,83 71,80 71,95 50,98 30,95', True)
    h.line('30,80 50,83 71,80', 1.2), h.hatch(cuff, 84, 2.3, 0.45, 0.8)
    knob(h, 51, 90, 2.4)


def signature(h, a, b, seed, high=3.4, loops=7, press=1.0):
    """A name in a hurry, from a to b: a tall first letter, then loops that nobody can read. The seed is the hand of the guest."""
    rng, a, b = np.random.default_rng(seed), np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    n, long = np.array((u[1], -u[0])), np.linalg.norm(b - a)
    t = np.linspace(0, 1, 26 * loops)
    tall = np.interp(np.floor(t * loops), range(loops), rng.uniform(0.35, 0.75, loops) + np.eye(loops)[0] * 0.8 + np.eye(loops)[rng.integers(2, loops)] * 0.6)
    turn = 2 * np.pi * loops * t
    up = high * tall * (1 - np.cos(turn)) / 2
    x, y = t * long + rng.uniform(0.7, 2.0) * np.sin(turn) * tall + rng.uniform(-0.1, 0.6) * up, up * np.interp(t, (0, 0.5, 1), (1, 1, rng.uniform(0.25, 1)))
    h.line(a + np.outer(x, u) + np.outer(y, n), 0.85, press, again=0, taper=0.4)
    if rng.random() < 0.6:
        h.line([a + u * long * 0.15 - n * 1.5, a + u * long * 0.95 - n * 0.7], 0.6, 0.8, again=0)


def left(h):
    """A menu card with a name from everybody at the table. The pen lies across the last one: how that looks, the paper says."""
    card = np.array([(14, 8), (74, 3), (83, 91), (23, 96)], float)
    h.wipe(card, True), h.fill(card, np.array((0.97, 0.95, 0.88)), 70, 0.6, 0.5, straight=True), h.line(card, 1.5, closed=True, straight=True)
    inner = card.mean(0) + (card - card.mean(0)) * 0.9
    h.line(inner, 0.7, 0.8, closed=True, straight=True, again=0)
    at = lambda u, v: card[0] + (card[1] - card[0]) * u + (card[3] - card[0]) * v
    # what there is to eat: a flourish, and short lines in the middle
    h.line(curve(np.array([at(0.34, 0.125), at(0.42, 0.095), at(0.5, 0.125), at(0.58, 0.155), at(0.66, 0.125)])), 1.1, 1.0, color=WINE * 1.25)
    for v, half in ((0.19, 0.22), (0.245, 0.3), (0.3, 0.17)):
        h.line([at(0.5 - half, v), at(0.5 + half, v)], 1.0, 0.62, again=0.2)
    h.line([at(0.4, 0.36), at(0.6, 0.36)], 0.7, 0.8, again=0)
    # the names, one below the other
    for v, u0, u1, seed, high, loops in ((0.485, 0.14, 0.66, 3, 7.0, 7), (0.575, 0.36, 0.84, 8, 5.0, 9), (0.675, 0.13, 0.52, 27, 7.5, 5), (0.725, 0.6, 0.86, 5, 6.0, 4),
                                         (0.875, 0.2, 0.72, 14, 6.0, 8)):
        signature(h, at(u0, v), at(u1, v), seed, high, loops)
    # the pen: over the last name from one end to the other
    a, b = np.array((22.5, 89)), np.array((98, 71.5))
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array((-u[1], u[0]))
    along = lambda t, w: a + u * t + n * w
    pen = curve(np.array([along(9, -2.0), along(16, -4.0), along(40, -4.9), along(70, -4.2), along(76, -2.4), along(77, 0), along(76, 2.4), along(70, 4.2), along(40, 4.9), along(16, 4.0),
                          along(9, 2.0)]), True)
    nib = np.array([along(0, 0), along(6, -2.2), along(10, -2.0), along(10, 2.0), along(6, 2.2)])
    h.wipe(pen), h.wipe(nib, True)
    h.fill(nib, BRASS, 40, 1.0, 0.7, 1.2, straight=True), h.line(nib, 1.1, closed=True, straight=True), h.line([along(1, 0), along(7, 0)], 0.6, again=0)
    h.fill(pen, WINE, np.degrees(np.arctan2(u[1], u[0])), 0.95, 0.75, 1.3), h.line(pen, 1.4)
    for t in (40, 43.5):
        h.line([along(t, -4.8), along(t, 4.8)], 1.0, 1.0, color=BRASS), h.line([along(t + 0.8, -4.8), along(t + 0.8, 4.8)], 0.6, 0.9, again=0)
    h.line([along(46, -2.2), along(72, -1.8)], 1.5, 1.05, color=BRASS), h.line([along(46, -1.2), along(72, -0.9)], 0.6, 0.9, again=0)


def shoe(h, x, y, m=1, k=1.0, press=1.0):
    """A dancing shoe from the side, its toe towards m."""
    p = curve(np.array([(-15, -13), (-9, -14), (-5, -8), (2, -5), (12, -3), (18, 0), (17.5, 3), (4, 3.4), (-3, 3), (-7, 0), (-10, 3.4), (-16, 3.4), (-17, -4)]) * (m * k, k) + (x, y), True)
    h.wipe(p), h.hatch(p, 40, 1.15, 0.95 * press, 1.0, soft=0.55), h.line(p, 1.35)
    h.line(np.array([(-14, -12.4), (-9.5, -11), (-6, -6.4)]) * (m * k, k) + (x, y), 0.7, 0.6, again=0)
    bow = np.array((1.5 * m * k, -6 * k)) + (x, y)
    for s in (-1, 1):
        h.line([bow, bow + (4.6 * s * k, -3 * k), bow + (4.4 * s * k, 1.6 * k), bow], 0.95, 1.0, again=0)


def limps(h):
    """Two shoes on a stair."""
    steps = [(2, 40), (36, 40), (36, 66), (69, 66), (69, 92), (99, 92)]
    h.hatch('2,41 36,41 36,67 69,67 69,93 99,93 99,99 2,99', 58, 2.3, 0.52, 0.9, straight=True)
    h.line(steps, 1.6, straight=True)
    for (x0, y0), (x1, y1) in (((2, 40), (39, 40)), ((36, 66), (72, 66))):
        h.line([(x0, y0 + 4), (x1, y1 + 4)], 0.7, 0.8, again=0), h.line([(x1, y1), (x1, y1 + 4)], 1.0, again=0)
    shoe(h, 19, 34, 1, 1.0), shoe(h, 54, 60, 1, 1.0)
    rail = curve('2,6 30,12 62,40 97,68', False)
    h.line(rail, 2.0, 1.0)
    for x in (30, 63, 92):
        y = np.interp(x, rail[:, 0], rail[:, 1])
        h.line([(x, y), (x, {30: 22, 63: 48, 92: 91}[x])], 1.1, 0.9, again=0.3)


def rings(h):
    """A spoon and a glass."""
    glass = curve('20,14 22,44 27,56 38,61 49,56 54,44 56,14', False)
    h.fill(np.vstack([curve('21.5,34 22,44 27,56 38,61 49,56 54,44 54.5,34', False), [(21.5, 34)]]), WATER, 70, 0.6, 0.35)
    h.line(glass, 1.4), h.line(oval(38, 14, 18, 4.6), 1.3), h.line(oval(38, 34, 16.6, 3.6), 0.8, 0.8, again=0)
    h.line('38,61 38,86', 2.2, 1.0), h.line(oval(38, 89, 16, 4.4), 1.3)
    h.line('26,22 27,42', 1.0, 0.5, again=0), h.line('48,20 47.5,30', 0.8, 0.5, again=0)
    bowl = oval(71, 26, 8.6, 13, turn=16)
    h.wipe(bowl), h.hatch(bowl, 40, 1.7, 0.55, 0.9, soft=0.2), h.line(bowl, 1.45), h.line(oval(70, 26, 5.4, 9.6, 100, 250, 16), 0.8, 0.7, again=0)
    h.line('67.5,38.5 60,66 55.5,88', 2.4, 1.05, again=0.7)
    h.line('56.5,82 54,91', 3.2, 1.0, again=0.4)
    ground(h, 18, 66, 95)


def heavy(h):
    """Scales, and nothing on them."""
    h.line('50,10 50,84', 2.4, 1.05, again=0.8), knob(h, 50, 8, 4)
    beam = curve('10,22 30,18 50,20 70,18 90,22', False)
    h.line(beam, 2.0, 1.05, again=0.7)
    for x in (14, 86):
        h.line([(x, 22), (x - 13, 56)], 0.9, 0.95, again=0.2), h.line([(x, 22), (x + 13, 56)], 0.9, 0.95, again=0.2), h.line([(x, 22), (x, 53)], 0.6, 0.7, again=0)
        x_ = np.clip(x, 17, 83)
        pan = curve([(x_ - 15.5, 56), (x_ - 10, 64), (x_, 67), (x_ + 10, 64), (x_ + 15.5, 56)], False)
        pan = np.vstack([pan, pan[:1]])
        h.wipe(pan), h.fill(pan, BRASS, 40, 0.85, 0.55), h.line(pan, 1.3), h.line(oval(x_, 56, 15.6, 3), 1.0)
    foot = curve('30,95 33,88 44,84 56,84 67,88 70,95', False)
    foot = np.vstack([foot, foot[:1]])
    h.wipe(foot), h.fill(foot, BRASS, 60, 0.8, 0.5), h.line(foot, 1.4)
    h.line([(50, 22), (50, 36)], 1.0), h.line(oval(50, 20, 6, 6, 20, 160), 0.9)


def soot(h):
    """The corner of a table with a white cloth."""
    top = '50,12 97,34 50,58 3,34'
    front, side = '3,34 50,58 50,88 41,79 33,86 24,72 15,75 5,61', '50,58 97,34 95,61 85,75 76,72 67,86 59,79 50,88'
    white = np.array((0.97, 0.965, 0.93))
    h.line('16,74 16,97', 2.0), h.line('84,74 84,97', 2.0), h.line('50,87 50,99', 2.0)
    for p in (top, front, side):
        h.wipe(p, True), h.fill(p, white, 20, 0.8, 0.7, straight=True)
    h.hatch(side, 64, 2.0, 0.5, 0.9, SHADOW * 0.8, straight=True)
    h.line(top, 1.45, closed=True, straight=True), h.line('3,34 5,61 15,75 24,72 33,86 41,79 50,88 59,79 67,86 76,72 85,75 95,61 97,34', 1.3)
    h.line('50,58 50,88', 1.0)
    for a, b in ((14, 66), (30, 74), (68, 76), (85, 66)):
        h.line([(a, 41 + abs(a - 50) * -0.02 + (50 - abs(a - 50)) * 0.3), (a + 0.6, b)], 0.6, 0.65, again=0)
    h.line('12,33 50,51 88,33', 0.7, 0.7, again=0)
    hem = [(3.8, 57), (15, 70.4), (24, 67.6), (33, 81), (41, 74.6), (50, 83)]
    h.line(hem, 0.7, 0.75, again=0, color=WINE * 1.25), h.line([(100 - x, y) for x, y in hem], 0.7, 0.75, again=0, color=WINE * 1.25)


def below(h):
    """A lamp, lit, and nothing around it that would say where."""
    big = lambda p: [(50 + (x - 50) * 1.62, 94 + (y - 79) * 1.62) for x, y in (map(float, q.split(',')) for q in p.split())]
    shine = oval(50, 52, 38, 38)
    h.fill(shine, BRASS * 1.2, 70, 0.42, 0.2, 3.0)
    for turn in range(-160, -19, 20):
        way = np.array((np.cos(np.radians(turn)), np.sin(np.radians(turn))))
        h.line([(50, 50) + way * 33, (50, 50) + way * (43 if turn % 40 else 39)], 0.8, 0.7, again=0, color=EMBER)
    ground(h, 14, 88, 95)
    h.line(oval(80, 81, 8, 8), 1.6)
    glass = curve(np.array(big('43,64 40,54 43,44 47,38 47,31 53,31 53,38 57,44 60,54 57,64')), True)
    h.wipe(glass), h.fill(glass, np.array((0.98, 0.86, 0.50)), 80, 0.8, 0.7), h.line(glass, 1.5)
    h.line(big('43.5,56 44.5,48 47,43'), 0.8, 0.5, again=0)
    flame = curve(np.array(big('50,43 54,53 50,60 46,53')), True)
    h.fill(flame, EMBER, 80, 1.1, 0.95), h.line(flame, 0.9)
    font = curve(np.array(big('38,66 62,66 64,73 58,79 42,79 36,73')), True)
    h.wipe(font), h.fill(font, BRASS, 50, 0.9, 0.55), h.hatch(font, 50, 1.8, 0.7, 1.0, soft=0.2), h.line(font, 1.5), h.line(big('41,64.5 59,64.5'), 2.0)


def tiled(h):
    """A shoe on a floor; what floor it is, the paper says."""
    far, near = 40, 97
    for x in (-34, 6, 34, 62, 90, 130):
        h.line([(50 + (x - 48) * 0.62, far), (x, near)], 1.0, 0.9, again=0.3)
    for y in (40, 53, 71, 95):
        h.line([(2, y), (98, y)], 1.0, 0.9, again=0.3)
    x = lambda k, y: k + (50 + (k - 48) * 0.62 - k) * (near - y) / (near - far)
    for k0, k1, y0, y1 in ((6, 34, 53, 71), (62, 90, 53, 71), (34, 62, 71, 95), (34, 62, 40, 53)):
        h.hatch([(x(k0, y0), y0), (x(k1, y0), y0), (x(k1, y1), y1), (x(k0, y1), y1)], 58, 2.0, 0.5, 0.9, straight=True)
    shoe(h, 48, 60, 1, 2.05)


def warm(h):
    """A door that stands ajar."""
    h.line('18,97 18,5 80,5 80,97', 1.8, straight=True), h.line('24,97 24,11 74,11 74,97', 1.1, straight=True)
    dark = '24,11 40,11 40,97 24,97'
    h.hatch(dark, 86, 1.4, 0.9, 1.0, straight=True, soft=0.45)
    leaf_ = np.array([(38, 8), (74, 11), (74, 97), (38, 99.5)], float)
    h.wipe(leaf_, True), h.fill(leaf_, WOOD, 86, 0.65, 0.36, 2.4, straight=True), h.line(leaf_, 1.5, closed=True, straight=True)
    for y0, y1 in ((18, 46), (56, 88)):
        panel = [(44, y0 - 0.6), (68, y0 + 0.6), (68, y1), (44, y1 + 0.8)]
        h.line(panel, 1.0, closed=True, straight=True), h.hatch([(62, y0 + 1), (68, y0 + 1), (68, y1), (62, y1)], 84, 1.6, 0.6, 0.8, straight=True)
    knob(h, 43, 52, 3.0)
    h.line('4,98 97,98', 1.0, 0.8)


ALL |= {f.__name__: f for f in (ice_axe, brine_cask, poker, coal_shovel, sluice_wheel, blasting_charge, winecellar, surgery, boiler, baths, laundry, chapel,
                                smokes, left, limps, rings, heavy, soot, below, tiled, warm)}


def draw(name):
    hand = Hand(name)
    ALL[name](hand)
    return hand


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names or ALL:
        images.save(OUT / f'{name}.webp', draw(name).seen(), 90)
        print(name, (OUT / f'{name}.webp').stat().st_size // 1024, 'kB', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
