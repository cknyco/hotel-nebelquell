"""One even skin colour for the drawings of Jhon's head. The light and shadow painted into the skin go, the drawing of the
features stays: brows, lids, nose wings, nostrils, lips and the crease of the smile. The game brings its own light."""
import numpy as np

import images
from faces import smooth

TONE = {"jhon": (0.820, 0.590, 0.425)}                        # the skin in full, even light
REST = {"jhon": 0.09}                                         # share of the painted light that stays, very soft
WARM = np.array((0.015, -0.035, -0.060))                      # faint warmth on cheeks, nose and ears

# Features by view: (size of the strokes in pixels, points). Three points or more with size 0 to 20 are an area in which strokes
# up to that size stay; "line" keeps them along a polyline; "lips" keeps the colours as they are.
DRAWN = {
    "jhon": {
        "front": [
            (15, [(322, 446), (336, 420), (380, 402), (432, 398), (456, 422), (440, 432), (380, 427), (340, 440)]),
            (15, [(526, 418), (534, 398), (570, 390), (620, 390), (650, 402), (668, 428), (650, 426), (610, 413), (560, 418)]),
            (5, [(338, 480), (346, 455), (370, 438), (410, 434), (442, 448), (458, 474), (446, 490), (400, 500), (352, 492)]),
            (5, [(530, 474), (538, 446), (562, 430), (610, 428), (640, 444), (650, 462), (626, 484), (590, 492), (548, 486)]),
            (8, [(440, 556), (452, 546), (470, 566), (505, 580), (535, 562), (550, 544), (562, 556), (560, 582), (540, 592),
                 (506, 602), (470, 600), (442, 584)]),
            ("line", [(604, 596), (616, 606), (624, 620), (624, 634)]),
            ("lips", [(408, 658), (440, 652), (480, 640), (498, 637), (512, 640), (530, 634), (570, 630), (612, 624), (618, 632),
                      (596, 654), (570, 686), (540, 702), (506, 708), (478, 700), (450, 684), (430, 668), (410, 666)])],
        "three_quarter": [
            (15, [(262, 436), (264, 412), (290, 400), (316, 398), (330, 416), (322, 428), (285, 426)]),
            (15, [(384, 418), (396, 396), (440, 392), (490, 390), (520, 404), (546, 432), (520, 424), (480, 412), (430, 418)]),
            (5, [(268, 470), (274, 446), (290, 434), (320, 436), (344, 462), (338, 482), (310, 494), (284, 492)]),
            (5, [(408, 474), (416, 446), (440, 430), (475, 430), (510, 446), (526, 462), (500, 482), (466, 494), (430, 488)]),
            (8, [(342, 580), (350, 566), (375, 562), (398, 556), (400, 540), (414, 552), (414, 570), (400, 586), (372, 590),
                 (345, 592)]),
            ("line", [(474, 596), (488, 608), (497, 624), (494, 640)]),
            ("lips", [(308, 640), (322, 634), (345, 632), (356, 634), (375, 628), (420, 631), (460, 633), (482, 630), (484, 638),
                      (462, 652), (440, 670), (410, 690), (380, 700), (350, 697), (336, 684), (326, 664)])],
        "side": [
            (15, [(238, 432), (240, 406), (252, 404), (266, 430), (258, 436)]),
            (15, [(292, 424), (296, 400), (330, 396), (384, 392), (410, 408), (436, 434), (410, 426), (376, 412), (330, 418)]),
            (5, [(320, 478), (322, 450), (340, 432), (372, 434), (404, 448), (420, 462), (392, 480), (366, 494), (338, 490)]),
            (8, [(246, 580), (254, 566), (275, 560), (298, 562), (306, 542), (318, 556), (316, 576), (300, 588), (272, 586),
                 (250, 590)]),
            ("line", [(364, 594), (378, 608), (386, 622), (384, 636)]),
            ("lips", [(254, 622), (262, 622), (285, 620), (330, 628), (372, 624), (374, 632), (346, 652), (320, 672), (296, 684),
                      (274, 688), (262, 668), (262, 640)])]},
}
NOSE = {"jhon": {"front": [(484, 440), (512, 440), (530, 520), (556, 550), (556, 590), (505, 608), (446, 590), (444, 555), (472, 520)],
                 "three_quarter": [(345, 440), (372, 440), (395, 520), (412, 550), (405, 588), (350, 600), (308, 570), (318, 520)],
                 "side": [(275, 440), (292, 450), (305, 520), (318, 550), (308, 588), (255, 592), (222, 565), (235, 510)]}}
BARE = {  # inside these outlines nothing is hair
    "jhon": {
        "front": [(345, 302), (380, 286), (455, 276), (500, 270), (560, 252), (585, 254), (610, 268), (640, 290), (650, 330), (664, 420), (690, 470),
                  (720, 1023), (290, 1023), (300, 470), (320, 440), (328, 340)],
        "three_quarter": [(262, 330), (285, 290), (358, 277), (430, 262), (470, 252), (500, 256), (530, 272), (560, 292), (566, 350), (582, 400),
                          (603, 440), (612, 506), (640, 516), (650, 1023), (200, 1023), (240, 450)],
        "side": [(262, 320), (280, 300), (310, 286), (385, 266), (410, 268), (440, 284), (468, 300), (462, 350), (476, 395), (503, 420),
                 (520, 507), (560, 518), (590, 612), (640, 655), (655, 700), (800, 1023), (150, 1023), (180, 500)]},
}


def deep_black(a):
    """Hair as dark as in the drawings: the game's light would turn its painted shine into grey streaks."""
    return 0.19 * np.tanh(0.95 * (np.maximum(a, 0) / 0.19) ** 1.3)


def closed(a, r):
    """The picture without its dark strokes narrower than 2 r pixels."""
    r = int(r)
    for pick in (np.maximum, np.minimum):
        for axis in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (r, r)
            b = np.moveaxis(np.pad(a, pad, mode="edge"), axis, 0)
            n = len(b) - 2 * r
            out = b[:n].copy()
            for k in range(1, 2 * r + 1):
                pick(out, b[k:k + n], out=out)
            a = np.moveaxis(out, 0, axis)
    return a


def area(shape, points, soft=4.0):
    return images.blur(images.polygon(shape, points).astype(np.float32)[..., None], soft)


def even(person, view, a):
    """The drawing with one skin colour. Hair and features stay."""
    a, tone = a.astype(np.float32), np.array(TONE[person], np.float32)
    features = DRAWN[person][view]
    marked = sum(area(a.shape, p, 2.0) if k != "line" else images.stroke(a.shape, p, 16)[..., None] for k, p in features)
    lum = a.mean(2, keepdims=True)
    hair = smooth(0.36, 0.22, lum) * (1 - area(a.shape, BARE[person][view], 2.0))
    plain = (marked[..., 0] < 0.05) & (hair[..., 0] < 0.05) & (lum[..., 0] > 0.36)
    skin = images.fill(a, plain)
    usual = np.median(a[plain & (lum[..., 0] < 0.8)], axis=0)
    light = np.clip(images.blur(skin, 14.0) / usual, 0.6, 1.3)
    nose = area(a.shape, NOSE[person][view], 9.0)             # it keeps a little more, so that it can be read from the front
    nose = nose * smooth(436, 520, np.arange(len(a)))[:, None, None]      # and fades towards the brows
    shade = images.blur(skin, 5.0).mean(2, keepdims=True) / usual.mean()
    flat = tone * (1 + REST[person] * (light.mean(2, keepdims=True) - 1) * (1 - nose) + 2.5 * REST[person] * (np.clip(shade, 0.6, 1.15) - 1) * nose)
    out = flat.copy()
    for kind, points in features:
        if kind == "lips":
            near = images.blur(skin, 10.0)
            teeth = images.blur(((lum[..., 0] > 0.40) & (a[..., 0] - a[..., 2] < 0.19)).astype(np.float32)[..., None], 2.0)[..., 0] > 0.06
            lip = images.polygon(a.shape, points)
            a_ = np.where((teeth & lip)[..., None], images.fill(a, lip & ~teeth), a)      # teeth are a model of their own
            part, w = a_ * np.clip(flat / near, 0.8, 1.05).min(2, keepdims=True), area(a.shape, points, 2.5)
            part = soft_ink(part)
        else:
            size = 5 if kind == "line" else kind
            ink = np.clip(a / np.maximum(images.blur(closed(a, size), 2.0), 0.02), 0, 1)
            part = flat * ink
            part = part + (a - part) * smooth(0.55, 0.35, ink.mean(2, keepdims=True))        # full ink keeps its own colour
            w = area(a.shape, points, 4.0 if size > 5 else 9.0) if kind != "line" else images.blur(images.stroke(a.shape, points, 14).astype(np.float32)[..., None], 3.0) * fading(a.shape, points, 1.0 if view == "front" else 0.70)
        out = out + (part - out) * w
    ink = 0.25 * a + 0.75 * lum * np.array([0.96, 0.99, 1.06])     # hair without the brown light along its edge
    return out * (1 - hair) + 0.62 * deep_black(ink) * hair


def fading(shape, points, strength):
    """The crease of the smile is soft and runs out downwards: `strength` at its first point, almost 0 at its last."""
    a, b = np.array(points[0], float), np.array(points[-1], float)
    y, x = np.mgrid[0:shape[0], 0:shape[1]]
    s = ((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / ((b - a) @ (b - a))
    return (strength * (1 - 0.92 * smooth(0.25, 0.95, s)))[..., None]


def soft_ink(a):
    """The line of the mouth in a warm dark red instead of black, so that its corners are no notches."""
    deep = np.array((0.50, 0.245, 0.185), np.float32)
    dark = smooth(0.42, 0.18, a.mean(2, keepdims=True))
    return a + (np.maximum(a, deep) - a) * dark


def below_ear(pos):
    """1 on the bare neck under the ear lobe, where the side drawing has the shadow of the ear."""
    x, z = pos[..., 0] * 1000, pos[..., 2] * 1000
    behind = -97 + 24 * smooth(-74, -86, z)                    # lower down there is no hair behind it either
    return smooth(-58, -67, x) * smooth(behind, behind + 7, x) * smooth(-46, -53, z)


def warmth(pos):
    """How warm the skin glows at points of the head: on the cheeks and the tip of the nose, 0 to 1."""
    x, y, z = pos[..., 0] * 1000, np.abs(pos[..., 1]) * 1000, pos[..., 2] * 1000
    cheek = np.exp(-((y - 44) / 15) ** 2 - ((z + 38) / 14) ** 2) * (x > -60)
    nose = np.exp(-(y / 13) ** 2 - ((z + 38) / 12) ** 2) * (x > 0)
    return np.maximum(cheek, 0.8 * nose)


def even_ear(person, a):
    """The picture of an ear in the same skin colour: its lines and a little of its shade stay."""
    a, tone = a.astype(np.float32), np.array(TONE[person], np.float32) * (1 + 0.6 * WARM)
    line = np.clip(a / np.maximum(images.blur(closed(a, 4), 1.5), 0.02), 0, 1)
    shade = images.blur(closed(a, 4), 3.0).mean(2, keepdims=True)
    return np.clip(tone * line ** 0.8 * (1 + 0.35 * (np.clip(shade / np.median(shade), 0.5, 1.2) - 1)), 0, 1)
