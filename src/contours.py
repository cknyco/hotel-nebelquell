"""Lines of lids and lips, and further marks, measured on the anchor drawings. They bring the paint of all three views to the
same places of the head. Pixels as in faces.py. Lids run from the inner to the outer corner, lips from the middle outwards.
"""
import numpy as np

from faces import project

LINES = {
    "jhon": {
        "front": {
            "lid_up_l": [(543, 470), (551, 462), (561, 452), (574, 444), (590, 440), (605, 443), (620, 451), (636, 459)],
            "lid_low_l": [(543, 470), (560, 470), (578, 471), (592, 472), (606, 470), (620, 466), (636, 459)],
            "lid_up_r": [(445, 476), (437, 468), (425, 459), (410, 453), (396, 451), (380, 455), (365, 464), (349, 477)],
            "lid_low_r": [(445, 476), (430, 478), (415, 481), (400, 484), (385, 484), (368, 481), (349, 477)],
            "lip_up_l": [(508, 657), (525, 655), (545, 650), (570, 645), (590, 638), (608, 631)],
            "lip_up_r": [(508, 657), (490, 658), (470, 660), (450, 662), (435, 660), (418, 659)],
            "lip_low_l": [(508, 679), (525, 677), (545, 670), (565, 660), (585, 647), (608, 631)],
            "lip_low_r": [(508, 679), (490, 677), (470, 672), (450, 669), (435, 665), (418, 659)]},
        "three_quarter": {
            "lid_up_l": [(420, 470), (427, 460), (435, 448), (448, 441), (463, 440), (480, 446), (495, 454), (508, 460)],
            "lid_low_l": [(420, 470), (436, 471), (450, 472), (465, 471), (480, 469), (495, 466), (508, 460)],
            "lip_up_l": [(362, 649), (385, 647), (405, 645), (430, 643), (455, 638), (477, 634)],
            "lip_low_l": [(365, 669), (385, 668), (405, 663), (430, 656), (455, 645), (477, 634)]},
        "side": {
            "lid_up_l": [(331, 473), (335, 460), (341, 450), (352, 446), (366, 449), (380, 455), (392, 460), (402, 463)],
            "lid_low_l": [(331, 473), (340, 474), (350, 475), (365, 474), (380, 470), (392, 466), (402, 463)],
            "lip_up_l": [(275, 641), (295, 640), (315, 639), (335, 636), (355, 633), (372, 629)],
            "lip_low_l": [(280, 657), (295, 658), (312, 656), (330, 650), (350, 641), (372, 629)]}},
    "christoph": {
        "front": {
            "lid_up_l": [(554, 447), (562, 440), (573, 433), (588, 430), (602, 434), (612, 441), (621, 447)],
            "lid_low_l": [(554, 447), (565, 452), (580, 455), (592, 456), (606, 452), (621, 447)],
            "lid_up_r": [(475, 444), (463, 434), (450, 426), (436, 423), (422, 427), (411, 433), (402, 439)],
            "lid_low_r": [(475, 444), (460, 446), (445, 447), (432, 447), (418, 444), (402, 439)],
            "lip_up_l": [(518, 611), (530, 612), (545, 610), (560, 611), (572, 610), (583, 609)],
            "lip_up_r": [(518, 611), (500, 609), (480, 609), (460, 609), (447, 608), (436, 606)]},
        "three_quarter": {
            "lid_up_l": [(446, 447), (453, 438), (463, 428), (478, 424), (493, 430), (505, 438), (515, 444)],
            "lid_low_l": [(446, 447), (460, 449), (478, 453), (492, 451), (504, 448), (515, 444)],
            "lip_up_l": [(384, 615), (400, 613), (420, 615), (440, 617), (456, 617), (472, 617)]},
        "side": {
            "lid_up_l": [(305, 430), (312, 418), (322, 413), (332, 414), (345, 418), (360, 425)],
            "lid_low_l": [(305, 430), (318, 436), (332, 438), (347, 433), (360, 425)],
            "lip_up_l": [(256, 597), (268, 597), (280, 598), (290, 600), (298, 603), (306, 604)]}},
}
ROW = {"lid_up": "eye", "lid_low": "eye_low", "lip_up": "mouth", "lip_low": "mouth_low"}

MORE = {  # name: front left, front right, three-quarter, side (None where it cannot be seen)
    "jhon": {
        "nostril": ((531, 580), (473, 583), (372, 574), (268, 572)), "wing_top": ((546, 547), (454, 551), (398, 543), (305, 541)),
        "wing_low": ((547, 585), (458, 592), (392, 585), (298, 581)), "fold_mid": ((600, 592), None, (463, 594), (352, 588)),
        "fold_low": ((624, 622), None, (496, 625), (385, 622)), "brow_in_low": ((532, 416), (442, 425), (397, 419), (305, 424)),
        "brow_in_top": ((541, 400), (434, 405), (400, 398), (310, 402)), "brow_low": ((596, 411), (398, 424), (465, 411), (357, 415)),
        "brow_high": ((596, 394), (398, 402), (465, 395), (357, 400)), "lid_fold": ((590, 431), (400, 441), (462, 432), (354, 434)),
        "lid_fold_out": ((630, 443), (350, 462), (507, 443), (397, 450)), "under_eye": ((590, 490), (397, 503), (462, 491), (354, 494)),
        "lip_top_side": ((553, 635), (457, 649), (403, 630), (305, 623)),
        "lip_low_side": ((553, 693), (457, 688), (403, 688), (305, 682))},
    "christoph": {
        "nostril": ((546, 541), (492, 540), (398, 545), (248, 526)), "wing_top": ((552, 513), (473, 516), (427, 520), (278, 500)),
        "wing_low": ((547, 546), (484, 547), (421, 554), (272, 538)), "beard_end": ((606, 612), (407, 612), (503, 616), (333, 606)),
        "beard_top": ((585, 572), (436, 564), (462, 575), (301, 568)), "patch": ((547, 640), (481, 640), (430, 645), (278, 640)),
        "bare": ((588, 630), (427, 630), (480, 632), (322, 630)), "brow_low": ((600, 411), (425, 409), (489, 408), (329, 377)),
        "brow_high": ((600, 399), (425, 391), (489, 392), (329, 361)), "lid_fold_out": ((619, 436), (403, 428), (517, 437), (355, 415)),
        "lip_top_side": ((549, 597), (476, 599), (423, 602), (273, 582)),
        "lip_low_side": ((549, 630), (476, 631), (423, 636), (273, 616)),
        # his side drawing has the hair over the forehead 17 mm lower than the other two: they meet in between
        "fringe": ((535, 227), (505, 227), (425, 223), (315, 232)), "fringe_side": ((580, 207), (462, 206), (489, 203), (365, 219))},
}


def nearest(points, p):
    """The point of a surface nearest to p, where the depth counts less than the place seen from the front."""
    return points[np.argmin(((points - p) ** 2 * (0.2, 1, 1)).sum(1))]


def along(line, share):
    """Points at shares (0..1) of the length of a polyline."""
    line = np.asarray(line, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return np.stack([np.interp(np.asarray(share) * s[-1], s, line[:, k]) for k in range(line.shape[1])], -1)


def line_marks(person, view, cam, head, count=7):
    """Points on the lids and lips of the built head, and where the drawing has them."""
    grid, index, mid = head["even"], head["index"], head["even"].shape[1] // 2
    here, there = [], []
    for name, line in LINES[person][view].items():
        kind, s = name[:-2], 1 if name.endswith("_l") else -1
        a, b = head["eye_cols"] if kind.startswith("lid") else (0, head["mouth_col"])
        edge = grid[index[ROW[kind]], mid + s * np.arange(a, b + 1)]
        uv = project(cam, edge)[0]
        share = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(uv, axis=0), axis=1))])
        pick = np.linspace(0, 1, count)
        here.append(np.stack([np.interp(pick, share / share[-1], edge[:, k]) for k in range(3)], 1))
        there.append(along(line, pick))
    return np.concatenate(here), np.concatenate(there)


def in_space(person, cams):
    """The further marks in space, found from all views: {name: (point of his left side, [(view, side, pixel)])}."""
    out, flip = {}, np.array([1, -1, 1.0])
    for name, (front_l, front_r, turned, side) in MORE[person].items():
        seen = [(v, m, uv) for v, m, uv in (("front", 1, front_l), ("front", -1, front_r), ("three_quarter", 1, turned),
                                            ("side", 1, side)) if uv]
        a, b = [], []
        for view, m, uv in seen:
            o = project(cams[view], np.zeros(3))[0]
            a.append(np.stack([(project(cams[view], e)[0] - o) * (flip[k] if m < 0 else 1) for k, e in enumerate(np.eye(3))], 1))
            b.append(np.asarray(uv, float) - o)
        out[name] = np.linalg.lstsq(np.concatenate(a), np.concatenate(b), rcond=None)[0], seen
    return out


def more_marks(person, cams, face):
    """The further marks laid on the points of the face, (n, 3). Returns {view: (points on the head, pixels)}."""
    out = {v: ([], []) for v in ("front", "three_quarter", "side")}
    for p, seen in in_space(person, cams).values():
        near = nearest(face, p)
        for view, m, uv in seen:
            out[view][0].append(near * (1, m, 1)), out[view][1].append(uv)
    return {v: (np.array(a), np.array(b, float)) for v, (a, b) in out.items()}
