"""The separate pieces of a face: eyeballs, teeth and ears. Units in the data are millimetres."""
import numpy as np

import images
from anchorskin import cleaned
from faces import project
from heads import HALF, smooth
from parts import Part, grid_faces, merge, mirrored

EYES = {  # iris rim, iris middle, iris glow
    "christoph": ((0.17, 0.20, 0.23), (0.35, 0.41, 0.445), (0.48, 0.53, 0.555)),
    "jhon": ((0.09, 0.03, 0.02), (0.22, 0.09, 0.05), (0.36, 0.17, 0.09)),
    "steeped": ((0.45, 0.52, 0.50), (0.66, 0.72, 0.69), (0.78, 0.82, 0.79)),
}
EAR_OUTLINE = {  # side anchor, from the upper front edge over the top and down to the lobe, then up the front
    "christoph": [(553, 440), (562, 421), (582, 407), (610, 401), (632, 410), (645, 434), (648, 466), (641, 499),
                  (625, 529), (601, 552), (577, 565), (556, 567), (541, 561), (534, 547), (536, 520), (541, 492),
                  (546, 466)],
    "jhon": [(577, 470), (597, 452), (620, 438), (640, 434), (660, 442), (673, 460), (677, 487), (673, 517),
             (660, 547), (637, 573), (613, 593), (597, 600), (580, 597), (571, 586), (572, 560), (570, 527),
             (571, 497)],
}
EAR_FLARE = {"christoph": 5, "jhon": 22}                      # degrees by which the ears stand out
EAR_CURVE = {"christoph": (0.14, 5.0), "jhon": (0, 0)}         # how much closer to the neck the lobe is, and both ends to the head
EAR_GAIN = {"christoph": (1.13, 1.17, 1.02), "jhon": (1, 1, 1)}   # the side anchor is pinker than the other two


EYE_TILE = (26.0, 20.0)                                       # half width and half height of the painted patch, in millimetres


def eye_texture(person, face, size=(160, 208)):
    """Picture of the eye seen from the front: the iris in the middle, white around it."""
    rim, middle, glow = (np.array(c) for c in EYES[person])
    eye = face["eye"]
    yy, xx = np.mgrid[0:size[0], 0:size[1]]
    across, down = ((xx + 0.5) / size[1] * 2 - 1) * EYE_TILE[0], ((yy + 0.5) / size[0] * 2 - 1) * EYE_TILE[1]
    px = np.hypot(across, down) / eye["iris"]                 # 1 at the edge of the iris
    lid = smooth(-2.5, -8.0, down + eye["iris_z"])            # shadow of the upper lid
    white = np.array({"christoph": (0.76, 0.69, 0.64)}.get(person, (0.76, 0.66, 0.60)))
    white = white * (1 - 0.30 * smooth(5, 16, np.abs(across)) - 0.45 * lid)[..., None]
    a, r = np.arctan2(down, across), down / 15.5
    streak = 0.5 + 0.5 * np.sin(a * 37 + 3 * np.sin(a * 5)) * np.sin(a * 23)
    iris = middle + (glow - middle) * (smooth(0.95, 0.45, px) * (0.35 + 0.65 * streak) * smooth(-0.3, 0.4, r))[..., None]
    iris = iris + (rim - iris) * smooth(0.72, 0.98, px)[..., None]
    iris = iris * (1 - 0.45 * smooth(0.15, -0.30, r))[..., None]
    out = white + (iris - white) * smooth(1.07, 0.96, px)[..., None]
    out = out * (1 - smooth(0.50, 0.42, px))[..., None] + 0.02 * smooth(0.50, 0.42, px)[..., None]
    light = np.hypot(across - 0.30 * eye["iris"], down + 0.34 * eye["iris"]) / (0.23 * eye["iris"])
    return out + (0.97 - out) * smooth(1.05, 0.8, light)[..., None]


def eyes(person, head, cam, to_front, raw):
    """Two pieces of a large ball behind the lids. One part per eye, so each can follow its own bone. Jhon's are painted by
    the front drawing where it shows them; the rest of iris and white, under the lids, is added in the same colours."""
    eye, grid, mid = head["face"]["eye"], head["even"], HALF
    rows, cols = 15, 25
    ball = lambda y, z: eye["x"] + np.sqrt(np.maximum(eye["r"] ** 2 - (y - eye["y"]) ** 2 - (z - eye["z"]) ** 2, 1.0))
    v, u = np.meshgrid(np.linspace(-1, 1, rows), np.linspace(-1, 1, cols), indexing="ij")
    y, z = eye["iris_y"] + u * 24.0, eye["iris_z"] - v * 14.0
    x = ball(y, z) + 0.5 * np.clip(1 - (np.hypot(u * 24, v * 14) / eye["iris"]) ** 2, 0, 1)      # the cornea stands out a little
    x -= 3.0 * smooth(0.72, 1.0, np.maximum(np.abs(u), np.abs(v)))                 # and the edge lies under the lids
    if person == "jhon":                                      # beside the inner corner it never comes through a closed lid
        x -= 4.5 * smooth(20.0, 14.0, y) + 0.6                # and nowhere through a lid that is closing
    uv = np.stack([u * 24.0 / EYE_TILE[0], v * 14.0 / EYE_TILE[1]], -1).reshape(-1, 2)
    base = eye_texture(person, head["face"])
    out = []
    for tag, s in (("l", 1), ("r", -1)):
        tex, shift = base, head["uneven"](np.array([0.012, eye["iris_y"] * s / 1000, eye["iris_z"] / 1000]))
        if person == "jhon":
            h, w = tex.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w]
            py = eye["iris_y"] + s * ((xx + 0.5) / w * 2 - 1) * EYE_TILE[0]
            pz = eye["iris_z"] - ((yy + 0.5) / h * 2 - 1) * EYE_TILE[1]
            seen = drawn(np.stack([ball(py, pz), py * s, pz], -1) / 1000 + shift, cam, to_front, raw)
            span = mid + s * np.arange(head["eye_cols"][0], head["eye_cols"][1] + 1)
            up, low = (grid[head["index"][k], span] * 1000 for k in ("eye", "eye_low"))
            gap = np.minimum(np.interp(py, up[:, 1] * s, up[:, 2]) - pz, pz - np.interp(py, low[:, 1] * s, low[:, 2]))
            ends = np.minimum(py - up[0, 1] * s, up[-1, 1] * s - py)
            open_ = smooth(0.1, 0.9, gap) * smooth(0.5, 2.0, ends)
            tex = base + (seen - base) * open_[..., None]
        f = grid_faces(rows, cols)
        out.append(Part("eye_" + tag, np.stack([x, y * s, z], -1).reshape(-1, 3) / 1000 + shift, f if s > 0 else f[:, ::-1],
                        uv * [s, 1] * 0.5 + 0.5, tex))
    return out


def lashes(person, head):
    """A dark tapering fringe along both upper lids. Also returns the grid vertex under each point, for its weights."""
    grid, row, mid = head["grid"], head["index"]["eye"], HALF
    ji, jo = head["eye_cols"]
    long = {"jhon": 0.8, "christoph": 0.5}[person]
    pieces, ids = [], []
    for s in (1, -1):
        cols = mid + s * np.arange(ji, jo + 1)
        edge, t = grid[row, cols], np.linspace(0, 1, len(cols))
        length = long * (0.8 + 2.9 * smooth(0.05, 0.75, t) * smooth(1.06, 0.92, t))[:, None] / 1000
        way = np.stack([0.95 - 0.35 * t, s * (0.05 + 0.75 * t ** 2), 0.12 + 0.38 * t], 1)
        thin = (0.12 + 0.88 * smooth(0.02, 0.40, t))[:, None]      # no hard line at the inner corner
        if person == "jhon":                                  # half as strong, and it runs out to a fine point at both ends
            thin = (0.04 + 0.46 * smooth(0.02, 0.60, t) * smooth(1.0, 0.72, t))[:, None]
        ring = np.stack([edge + np.multiply([0.0004, 0, 0.0007], thin), edge + np.multiply([0.0002, 0, -0.0004], thin),
                         edge + np.multiply([0.0006, 0, 0], thin) + way * length * thin], 1)
        f = grid_faces(len(cols), 3, wrap=True)
        pieces.append((ring.reshape(-1, 3), f if s < 0 else f[:, ::-1], np.full((ring.shape[0] * 3, 2), 0.5)))
        ids.append(np.repeat(row * grid.shape[1] + cols, 3))
    return Part("lashes", *merge(pieces), np.full((4, 4, 3), {"jhon": (0.118, 0.070, 0.055)}.get(person, (0.060, 0.038, 0.032)))), np.concatenate(ids)


def rims(head):
    """Turns the edges of lids and lips inwards, so that the skin looks thick. Returns grid vertex ids and offsets."""
    i, mid = head["index"], HALF
    lines = []
    ji, jo = head["eye_cols"]
    for a, b in ((mid + ji, mid + jo), (mid - jo, mid - ji)):
        lines += [(i["eye"], a, b, (-4.0, 0, -0.2), False), (i["eye_low"], a, b, (-4.0, 0, 0.2), True)]
    if "mouth_low" in i:
        jc = head["mouth_col"]
        lines += [(i["mouth"], mid - jc, mid + jc, (-7.0, 0, 1.0), False),
                  (i["mouth_low"], mid - jc, mid + jc, (-7.0, 0, -1.0), True)]
    return lines


def drawn(points, cam, to_front, raw):
    """Colours of the front drawing, as it is, at points of space."""
    return images.sample(raw, to_front(project(cam, points)[0]))


def teeth(head, cam, to_front, raw):
    """Jhon's teeth and the dark corners of his mouth, on an arc behind his lips, painted by the front drawing."""
    grid, i = head["grid"], head["index"]
    span = slice(HALF - head["mouth_col"], HALF + head["mouth_col"] + 1)
    n, rows = 33, 7
    pick = lambda c: np.stack([np.interp(np.linspace(0, len(c) - 1, n), np.arange(len(c)), c[:, k]) for k in range(3)], 1)
    up, down = pick(grid[i["mouth"], span]), pick(grid[i["mouth_low"], span])
    v = []
    for k in np.linspace(-0.3, 1.1, rows):                    # a little behind both lips, so that a closed mouth covers them
        p = up * (1 - k) + down * k
        p[:, 0] = np.minimum(up[:, 0], down[:, 0]) - 0.0022 - 0.0002 * np.abs(up[:, 1] / 0.036)
        p[:, 0] -= 0.010 * max(-k, 0) + 0.020 * max(k - 0.9, 0)
        p[:, 2] -= 0.0125 * max(k - 0.9, 0)                   # down behind the lower lip, so that no light shows at the corners
        v.append(p * [1, 0.985, 1])
    v = np.array(v)
    h, w = 96, 256
    at = np.stack(np.meshgrid((np.arange(w) + 0.5) / w * (n - 1), (np.arange(h) + 0.5) / h * (rows - 1)), -1)
    # the drawing shows them between the lips only: the strips above and below repeat its edge
    at[..., 1] = np.clip(at[..., 1], *(np.array((0.25, 0.90)) * (rows - 1)))
    at[..., 0] = (n - 1) / 2 + (at[..., 0] - (n - 1) / 2) * 0.91      # the row runs on a little towards the corners
    tex = drawn(images.sample(v, at), cam, to_front, raw)
    uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, n)[None], np.linspace(0, 1, rows)[:, None]), -1)
    return Part("teeth", v.reshape(-1, 3), grid_faces(rows, n), uv.reshape(-1, 2), tex)


def rounded(outline, soft, count=60):
    """A closed outline without corners: evenly spaced points, evened over `soft` pixels."""
    closed = np.concatenate([outline, outline[:1]])
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    at = np.stack([np.interp(np.arange(count) / count * arc[-1], arc, closed[:, k]) for k in range(2)], 1)
    k = np.exp(-(np.arange(-12, 13) * arc[-1] / count / soft) ** 2 / 2)
    k /= k.sum()
    even = sum(w * np.roll(at, i - 12, axis=0) for i, w in enumerate(k))
    middle = at.mean(0)                                       # evening pulls it together a little
    return middle + (even - middle) * (np.linalg.norm(at - middle, axis=1).mean() / np.linalg.norm(even - middle, axis=1).mean())


def ears(person, cams, head):
    """Ears from the outline in the side anchor, with folded rim, bowl and back, painted by the same anchor."""
    cam = cams["side"]
    outline = np.array(EAR_OUTLINE[person], float)
    segs = 26 if person == "christoph" else 38
    if person == "jhon":
        outline = rounded(outline, 9.0) - np.outer(5.0 * smooth(575, 600, rounded(outline, 9.0)[:, 1]), (0, 1))      # a round lobe
    closed = np.concatenate([outline, outline[:1]])
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    edge = np.stack([np.interp(np.arange(segs) / segs * arc[-1], arc, closed[:, k]) for k in range(2)], 1)
    x0, x1 = outline[:, 0].min(), outline[:, 0].max()
    y0, y1 = outline[:, 1].min(), outline[:, 1].max()
    bowl = np.array([x0 + 0.42 * (x1 - x0), y0 + 0.60 * (y1 - y0)])
    rel = (edge - [x0, y0]) / [x1 - x0, y1 - y0]
    rear, lobe = smooth(0.25, 0.75, rel[:, 0]), smooth(0.70, 0.92, rel[:, 1])
    front = smooth(0.35, 0.05, rel[:, 0]) * (1 - lobe)
    at = [0, 0.18, 0.34, 0.48, 0.62, 0.76, 0.89, 0.97, 1.0]
    fold = np.maximum(rear, smooth(0.4, 0.1, rel[:, 1])) * (1 - lobe)
    relief = {0: -3.5 + 0 * rear, 0.18: -3.5 + 0 * rear, 0.34: -2.5 + 0 * rear, 0.48: 2.5 * fold + 1.5 * front - 0.5,
              0.62: 3.6 * fold + 1.0 * front + 1.0 * lobe, 0.76: 0.4 * fold + 1.5 * lobe + 0.6 * front,
              0.89: 3.4 * fold + 1.6 * lobe - 1.0 * front, 0.97: 2.6 * fold + 0.6 * lobe - 3.5 * front,
              1.0: 0.4 * fold - 1.2 * lobe - 7.0 * front}
    rings = [(bowl + (edge - bowl) * r, relief[r]) for r in at]
    rings += [(bowl + (edge - bowl) * 0.90, -3.5 - 6 * front), (bowl + (edge - bowl) * 0.55, -15 + 0 * rear)]
    uv_px = np.concatenate([p for p, _ in rings])
    plain = np.concatenate([p for p, _ in rings[:-2]] + [np.tile(bowl + (outline[np.argmax(outline[:, 1]) if person == "jhon" else -6] - bowl) * 0.7, (2 * segs, 1))])    # skin of the lobe behind
    lift = np.concatenate([h for _, h in rings]) / 1000
    flare = np.tan(np.radians(EAR_FLARE[person]))
    # the picture gives two coordinates; the third follows from the plane in which the ear stands
    o, _ = project(cam, np.zeros(3))
    ex, ey, ez = (project(cam, e)[0] - o for e in np.eye(3))
    xf, zf = -(np.linalg.inv(np.stack([ex, ez], 1)) @ (o - [x0 + 6, bowl[1]]))      # its front edge lies on the cheek
    skin = head["grid"].reshape(-1, 3)
    skin = skin[skin[:, 1] > 0]
    for _ in range(3):                                        # the cheek's width also moves the front edge in the picture
        root = skin[np.argmin((skin[:, 0] - xf) ** 2 + (skin[:, 2] - zf) ** 2), 1] + 0.002
        xf, zf = -(np.linalg.inv(np.stack([ex, ez], 1)) @ (o + ey * root - [x0 + 6, bowl[1]]))
    lean, round_ = EAR_CURVE[person]
    y = np.full(len(uv_px), root)
    for _ in range(6):                                        # x and z follow from the picture and y, y from x and z
        x, z = np.linalg.solve(np.stack([ex, ez], 1), (uv_px - o - ey * y[:, None]).T)
        y = root + (xf - x) * flare + (z - zf) * lean - (z - zf) ** 2 * round_
    v = np.stack([x, y, z], 1)
    out = np.array([np.sin(np.arctan(flare)), np.cos(np.arctan(flare)), 0])
    v = v + out * lift[:, None]
    if person == "christoph":                                 # the bowl's floor lies on the head, which never shows through
        inner = v[:5 * segs]
        under = skin[np.argmin(((skin[None, :, ::2] - inner[:, None, ::2]) ** 2).sum(2), axis=1), 1]
        inner[:, 1] = np.maximum(inner[:, 1], under + 0.0008)
    f = grid_faces(len(rings), segs, wrap=True)
    pad = 6
    _, raw = cleaned(person, "side")
    box = [int(y0) - pad, int(y1) + pad, int(x0) - pad, int(x1) + pad]
    inside = images.polygon(raw.shape, bowl + (outline - bowl) * 0.97)
    tex = images.fill(raw, inside)[box[0]:box[1], box[2]:box[3]] * EAR_GAIN[person]
    uv = (plain - [box[2], box[0]]) / [box[3] - box[2], box[1] - box[0]]
    if np.cross(v[f[40, 1]] - v[f[40, 0]], v[f[40, 2]] - v[f[40, 0]])[1] < 0:
        f = f[:, ::-1]
    return Part("ears", *merge([(v, f, uv), mirrored(v, f, uv)]), np.clip(tex, 0, 1))
