"""Where the hair ends: traced on the front and side anchors, and laid on the head's grid."""
import numpy as np

from faces import project
from heads import HALF

# Pixels along the edge of the hair. front_r runs from the middle to his right temple, front_l to his left one, side goes on
# from there down to the ear. Behind the ears follow points of head space (x and z in metres), the same for both sides.
LINE = {
    "jhon": {
        "front_r": [(470, 268), (455, 262), (420, 262), (380, 268), (350, 282)],
        "front_l": [(500, 258), (545, 252), (585, 254), (615, 265), (640, 286)],
        "side": [(486, 308), (481, 350), (489, 384), (506, 408), (523, 432), (530, 462), (538, 495), (556, 495), (576, 452)],
        "behind": [(-0.092, 0.010), (-0.104, -0.006), (-0.108, -0.052), (-0.118, -0.074), (-0.133, -0.079)],
    },
    "christoph": {
        "front_r": [(520, 239), (500, 235), (470, 224), (443, 213)], "front_l": [(530, 239), (560, 230), (580, 216)],
        "side": [(470, 250), (456, 330), (490, 372), (498, 430), (530, 440)],
        "behind": [(-0.094, 0.008), (-0.108, -0.050), (-0.120, -0.070), (-0.133, -0.078)],
    },
}


def hairline(person, head, cams, u):
    """Height on the head's tile at which the hair ends, for places u (0..1) across it."""
    rows, cols = head["grid"].shape[:2]
    r, c = np.meshgrid(np.linspace(0, rows - 1, rows * 2 - 1), np.linspace(0, cols - 1, cols * 3 - 2), indexing="ij")
    i, j = np.minimum(r.astype(int), rows - 2), np.minimum(c.astype(int), cols - 2)
    a, b, g = (r - i)[..., None], (c - j)[..., None], head["grid"]
    p = (g[i, j] * (1 - b) + g[i, j + 1] * b) * (1 - a) + (g[i + 1, j] * (1 - b) + g[i + 1, j + 1] * b) * a
    p, across = p.reshape(-1, 3), c.ravel() / (2 * HALF)
    height = np.interp(r.ravel(), np.arange(rows), head["uv"][:, 0, 1])
    line = LINE[person]

    def find(uv, target, use):
        k = [np.argmin(((uv - t) ** 2).sum(1) + np.where(use, 0, 1e9)) for t in target]
        return across[k], height[k]
    front, side = project(cams["front"], p)[0], project(cams["side"], p)[0]
    left = p[:, 1] > 0
    half = [find(side, line["side"], left & (p[:, 0] > -0.115)), find(p[:, [0, 2]], line["behind"], left)]
    out = []
    for key, sign in (("front_r", -1), ("front_l", 1)):
        x, y = zip(find(front, line[key], p[:, 0] > -0.06), *half)
        x = np.concatenate(x)
        x[len(line[key]):] = 0.5 + sign * (x[len(line[key]):] - 0.5)
        way = np.maximum.accumulate(sign * (x - 0.5))         # the edge only ever moves back
        out.append((way, np.concatenate(y)))
    (right_x, right_y), (left_x, left_y) = out
    x = np.concatenate([[-0.5], -right_x[::-1], left_x, [0.5]]) + 0.5
    y = np.concatenate([[right_y[-1]], right_y[::-1], left_y, [left_y[-1]]])
    return np.interp(u, x + np.arange(len(x)) * 1e-9, y)
