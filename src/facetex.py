"""Paints a head texture by projecting the anchor pictures on to the fitted head and blending the views."""
import numpy as np

import contours
import images
import outlines
import skintone
from anchorskin import cleaned
from faces import MARKS, VIEWS, project, smooth
from hairline import hairline
from sdf import value_noise


def surface_marks(grid, landmarks, head, cols_mid):
    """Where the measured marks lie on the built mesh: by height and width on the face, or by row for the lips."""
    face = grid.reshape(-1, 3)
    face = face[face[:, 0] > -0.045]
    found = {}
    for name, p in landmarks.items():
        if name.startswith("ear") or name == "crown":
            continue
        for tag, s in (("_l", 1), ("_r", -1)) if p[1] > 1e-6 else (("", 1),):
            found[name + tag] = contours.nearest(face, p * [1, s, 1])
    i = head["index"]
    rows = {"tip": "tip", "subnasal": "subnasal", "lip_top": "lip_top", "lip_mid": "mouth", "lip_low": "lip_low",
            "chin": "jaw_edge"}
    if "mouth_low" in i:
        rows["lip_open"] = "mouth_low"
    for name, row in rows.items():
        found[name] = grid[i[row], cols_mid]
    for tag, s in (("_l", 1), ("_r", -1)):
        found["mouth" + tag] = grid[i["mouth"], cols_mid + s * head["mouth_col"]]
        found["eye_in" + tag] = grid[i["eye"], cols_mid + s * head["eye_cols"][0]]
        found["eye_out" + tag] = grid[i["eye"], cols_mid + s * head["eye_cols"][1]]
    return found


def warp(cam, here, there):
    """Function from projected pixels to anchor pixels that brings the points `here` of the head to the pixels `there`."""
    at = project(cam, here)[0]
    far = np.linalg.norm(at[:, None] - at[None], axis=2)
    alone = [i for i in range(len(at)) if not (far[i, :i] < 2.5).any()]
    at, move = at[alone], (there - at)[alone]
    kernel = lambda d: (1 + d / 28.0) * np.exp(-d / 28.0)
    weight = np.linalg.solve(kernel(far[np.ix_(alone, alone)]) + 0.03 * np.eye(len(at)), move)

    def apply(uv):
        out = uv.copy()
        for p, w in zip(at, weight):
            out += kernel(np.linalg.norm(uv - p, axis=-1))[..., None] * w
        return out
    return apply


def marks(person, cams, landmarks, head, view):
    """All measured points of one view: where they lie on the even head, and their pixels in the drawing."""
    grid = head["even"]
    known = surface_marks(grid, landmarks, head, grid.shape[1] // 2)
    first, there = contours.line_marks(person, view, cams[view], head)
    more = contours.more_marks(person, cams, grid.reshape(-1, 3)[grid.reshape(-1, 3)[:, 0] > -0.045])[view]
    keys = [k for k in MARKS[person][view] if k in known and not k.startswith(LINED)]
    return (np.concatenate([first, np.array([known[k] for k in keys]), more[0]]),
            np.concatenate([there, np.array([MARKS[person][view][k] for k in keys], float), more[1]]))


LINED = ("eye", "mouth", "lip_mid", "lip_open", "brow_top")   # marks that the lines of contours.py replace


def warps(person, cams, landmarks, head):
    """For every view the function that finds the pixel of a drawing for a projected point of the head."""
    out = {}
    for view in VIEWS:
        here, there = marks(person, cams, landmarks, head, view)
        out[view] = warp(cams[view], here + head["uneven"](here) if view == "front" else here, there)
    return out


def normals(grid):
    du = np.gradient(grid, axis=1)
    dv = np.gradient(grid, axis=0)
    n = np.cross(dv, du)
    return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)


def upsample(grid, uv_rows, size):
    """Values of a grid attribute for every texel of a (height, width) picture."""
    h, w = size
    rows, cols = grid.shape[:2]
    v, u = (np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w * (cols - 1)
    i = np.clip(np.searchsorted(uv_rows, v, side="right") - 1, 0, rows - 2)
    while (uv_rows[i + 1] <= uv_rows[i]).any():
        i = np.where(uv_rows[i + 1] <= uv_rows[i], i + 1, i)
    t = ((v - uv_rows[i]) / (uv_rows[i + 1] - uv_rows[i]))[:, None, None]
    j = np.clip(u.astype(int), 0, cols - 2)
    f = (u - j)[None, :, None]
    row = grid[i] * (1 - t) + grid[i + 1] * t
    return row[:, j] * (1 - f) + row[:, j + 1] * f


def views(person, cams, to_anchor, pos, even, nor):
    """The three drawings laid on the head at the points pos (or even, for the sideways views, which show his left side
    only): {view: picture}, and how squarely each view sees every texel."""
    layers, facing = {}, {}
    for view in VIEWS:
        flip = np.where((pos[..., 1:2] < 0) & (view != "front"), np.array([1, -1, 1.0]), 1.0)
        view_dir = project([*cams[view][:3], 1, 0, 0], np.eye(3))[1]
        at = pos if view == "front" else even * flip
        drawing = cleaned(person, view)[0]
        if person in skintone.TONE:
            drawing = skintone.even(person, view, drawing)
        layers[view] = images.sample(drawing, to_anchor[view](project(cams[view], at)[0]))
        facing[view] = (nor * flip) @ view_dir
    return layers, facing


def shares(person, pos, nor):
    """How much each view counts at every texel: the front view where the head faces forward, the side view where it faces
    sideways, the three-quarter view in a band between them."""
    turn = np.degrees(np.arctan2(np.abs(nor[..., 1]), nor[..., 0]))
    round_ = np.degrees(np.arctan2(np.abs(pos[..., 1]), pos[..., 0] + 0.075)) * 1.15           # on top the skin faces upwards
    turn = turn + (round_ - turn) * smooth(0.030, 0.055, pos[..., 2])
    a, b = BANDS[person]
    side, front = smooth(b - 8, b + 8, turn), smooth(a + 8, a - 8, turn)
    return {"front": front, "three_quarter": 1 - front - side, "side": side}


BANDS = {"jhon": (34.0, 50.0), "christoph": (36.0, 52.0)}     # degrees by which the skin is turned where the views meet


def paint(person, cams, to_anchor, head, size):
    """Head texture, rows from the top. to_anchor comes from warps(). Returns the picture and the texel positions."""
    grid = head["grid"]
    pos = upsample(grid, head["uv"][:, 0, 1], size)
    nor = upsample(normals(grid), head["uv"][:, 0, 1], size)
    nor /= np.linalg.norm(nor, axis=2, keepdims=True)
    layers, facing = views(person, cams, to_anchor, pos, upsample(head["even"], head["uv"][:, 0, 1], size), nor)
    fine, broad = (images.blur(nor.astype(np.float32), size[1] / k) for k in (60, 24))
    nose = smooth(0.030, 0.018, np.abs(pos[..., 1])) * smooth(-0.056, -0.046, pos[..., 2]) * smooth(0.012, 0.0, pos[..., 2])
    share = shares(person, pos, broad + (fine - broad) * nose[..., None])
    if person == "jhon":                                      # strokes of two drawings would cross at the inner ends of the brows
        inner = smooth(0.036, 0.027, np.abs(pos[..., 1])) * smooth(0.006, 0.014, pos[..., 2]) * smooth(0.046, 0.036, pos[..., 2])
        share = {v: w * (1 - inner) + (v == "front") * inner for v, w in share.items()}
    behind = 0.48 * smooth(-0.060, -0.090, pos[..., 0])       # there the drawings show only the light along their outlines
    share = {v: w * smooth(0.10 + behind, 0.35 + behind, facing[v]) for v, w in share.items()}
    total = sum(share.values())
    evened = person in skintone.TONE
    tint = 1.0 if evened else even_colours(layers, facing)
    out = sum(layers[v] * share[v][..., None] for v in VIEWS) / np.maximum(total, 1e-6)[..., None]
    aside = smooth(0.7, 1.3, np.arctan2(np.abs(pos[..., 1]), pos[..., 0] + 0.075))[..., None]       # way round the head
    out = np.clip(out * (1 + (tint - 1) * 0.75 * aside), 0, 1)       # sideways the side drawing's own tint shows
    out = mirror_back(out if evened else even_light(out, total), total)
    if evened:
        out = np.clip(out * (1 + skintone.WARM * skintone.warmth(pos)[..., None]), 0, 1)
        edge, low = (head["uv"][head["index"][k], 0, 1] for k in ("jaw_in", "throat"))              # the bare neck
        neck = smooth(edge, low, (np.arange(size[0]) + 0.5) / size[0])[:, None, None]
        neck = np.maximum(neck, skintone.below_ear(pos)[..., None])
        out = out + (np.array(skintone.TONE[person]) - out) * neck
    if person == "christoph":                                 # the beard keeps its near-black, down to the last hair
        beard = np.clip((-0.042 - pos[..., 2]) / 0.012, 0, 1) * np.clip((pos[..., 0] + 0.085) / 0.02, 0, 1)
        lum = out.mean(2)
        out = out * (1 - 0.55 * beard * np.clip((0.50 - lum) / 0.22, 0, 1))[..., None]
    if person == "jhon":
        out = calm_corners(out, pos, head, np.array(skintone.TONE[person]))
    known = np.minimum(total, 1)
    out = images.fill(out, (total > 0.5) & (out.sum(2) > 0.02))
    ends = hairline(person, head, cams, (np.arange(size[1]) + 0.5) / size[1])
    out = paint_back(person, out, pos, nor, known, ends, (np.arange(size[0]) + 0.5) / size[0])
    return paint_lids(person, out, pos, head), pos


HAIR = {"christoph": (0.67, 0.475, 0.17), "jhon": (0.050, 0.050, 0.054)}
PATCH = {"christoph": (525, 240, 685, 385), "jhon": (560, 200, 690, 400)}      # hair without edges in the side anchors


def paint_back(person, tex, pos, nor, known, ends, rows):
    """What no anchor shows: hair over the crown and the back of the head, and the neck below it."""
    x, z = pos[..., 0], pos[..., 2]
    skin = (x < -0.050) & (x > -0.090) & (z < -0.112) & (z > -0.140)
    neck = np.median(tex[skin], axis=0)
    tips = value_noise(np.stack([pos[..., 1] / 0.0011, z / 0.012, 0 * x], -1).reshape(-1, 3), 1.0, 77).reshape(x.shape)
    tips = tips * 0.013 * smooth(-0.095, -0.110, x)           # at the back of the neck the hair ends in fine tips
    hair = smooth(0.006, -0.006, rows[:, None] - ends[None] + tips)[..., None]
    plain = clipped_hair(person, pos, nor) * hair + neck * (1 - hair)
    if person == "christoph":                                 # one even gold, without the drawings' light and shade
        gold = smooth(2.1, 2.7, tex[..., 0] / np.maximum(tex[..., 2], 0.05)) * smooth(0.02, 0.0, rows[:, None] - ends[None])
        low = images.fill(tex, gold > 0.5)
        low = np.maximum(images.blur(low, 16), 0.05)
        even = np.array(HAIR[person]) * (low / HAIR[person]) ** 0.15 * np.clip(tex / low, 0.3, 1.6) ** 1.6         # deeper strokes
        tex = tex + (np.clip(even, 0, 1) - tex) * gold[..., None]
    below = 0.020 * smooth(-0.045, -0.070, z)                  # behind the ears the anchors are hidden, on the neck lit
    ears = smooth(-0.100 + below, -0.110 + below, x) * smooth(0.020, 0.0, z)
    top = smooth(0.74, 0.90, nor[..., 2]) * smooth(-0.012, -0.034, x)      # there the drawings show the light along the outline
    new = np.maximum(ears, np.maximum(top, smooth(0.7, 0.2, known)) * ((hair[..., 0] > 0.5) | (x < -0.100)))
    return tex + (plain - tex) * new[..., None]


def clipped_hair(person, pos, nor):
    """Hair painted like that of the side anchor: a piece of it, laid on from above and from behind, mirrored on repeat."""
    a = outlines.person_mask(person, "side")[0]
    x0, y0, x1, y1 = PATCH[person]
    piece = a[y0:y1, x0:x1]
    piece = np.array(HAIR[person]) * (piece / np.maximum(images.blur(piece, 14), 0.02)) ** 1.5     # only its strokes
    wrap = lambda t, n: np.abs((t + n) % (2 * n) - n)
    size = np.array([x1 - x0, y1 - y0]) - 1.0
    scale = 2600.0
    top = smooth(0.35, 0.65, nor[..., 2])[..., None]
    out = 0
    for k, (dx, dy) in enumerate(((0, 0), (53, 97), (111, 31))):                           # patches, so that no repeat shows
        look = lambda c: images.sample(piece, np.stack([wrap(pos[..., 1] * scale + dx, size[0]), wrap(-c * scale + dy, size[1])], -1))
        layer = look(pos[..., 0]) * top + look(pos[..., 2]) * (1 - top)
        spot = value_noise(pos.reshape(-1, 3), 0.016, 31 + k).reshape(pos.shape[:2])
        w = smooth(-0.12, 0.12, spot)[..., None] if k else 1.0
        out = out * (1 - w) + layer * w
    return np.clip(out, 0, 1)


LIDS = {"christoph": (("eye", 0.7, 0.80), ("eye_low", 0.4, 0.28)), "jhon": (("eye", 0.45, 0.60), ("eye_low", 0.4, 0.24))}


def calm_corners(tex, pos, head, tone):
    """The drawn shadow outside the corners of the mouth, much softer: in a serious face it would look like a scar."""
    grid, mid = head["grid"], head["grid"].shape[1] // 2
    for s in (1, -1):
        corner = grid[head["index"]["mouth"], mid + s * head["mouth_col"]] * 1000
        out, up = (pos[..., 1] * 1000 - corner[1]) * s, pos[..., 2] * 1000 - corner[2]
        near = np.exp(-(out ** 2 + up ** 2) / 11.0 ** 2) * smooth(-3.0, 1.0, out + 0.55 * np.abs(up)) * (pos[..., 0] > -0.02)
        tex = tex + (np.maximum(tex, tone * 0.985) - tex) * 0.80 * near[..., None]
    return tex


def paint_lids(person, tex, pos, head):
    """Soft dark lash line along the upper lid and a faint one along the lower lid."""
    grid, i, mid = head["grid"], head["index"], head["grid"].shape[1] // 2
    ji, jo = head["eye_cols"]
    for s in (1, -1):
        for row, thick, dark in LIDS[person]:
            edge = grid[i[row], [mid + s * j for j in range(ji, jo + 1)]] * 1000
            y, z = pos[..., 1] * 1000 * s, pos[..., 2] * 1000
            t = (y - edge[0, 1] * s) / ((edge[-1, 1] - edge[0, 1]) * s)
            away = np.abs(z - np.interp(y, edge[:, 1] * s, edge[:, 2])) * (1 if row == "eye" else 1.0)
            side = z >= np.interp(y, edge[:, 1] * s, edge[:, 2]) - 0.01 if row == "eye" else z <= np.interp(
                y, edge[:, 1] * s, edge[:, 2]) + 0.01
            width = thick * np.interp(t, [-0.05, 0.1, 0.6, 0.98, 1.04], [0.05, 0.55, 1.0, 1.05, 0.0])
            line = np.clip((width - away) / 0.7, 0, 1) * side * (pos[..., 0] > -0.02) * ((t > -0.05) & (t < 1.04))
            tex = tex * (1 - dark * line[..., None]) + np.array([0.10, 0.055, 0.045]) * dark * line[..., None]
    return tex


def even_colours(layers, facing):
    """Returns the tint of the side drawing (a factor per channel). Gives the three-quarter and side pictures the skin colour of the front one, measured where two of them see bare skin."""
    ramp = lambda x: smooth(0.4, 0.7, x)
    for view, against in (("three_quarter", "front"), ("side", "three_quarter")):
        both = np.minimum(ramp(facing[view]), ramp(facing[against])) > 0.3
        for layer in (layers[view], layers[against]):
            both &= (layer.mean(2) > 0.40) & (layer[..., 0] < 2.3 * layer[..., 2])
        both = both[..., None]
        gain = (layers[against] * both).sum((0, 1)) / np.maximum((layers[view] * both).sum((0, 1)), 1e-6)
        layers[view] = np.clip(layers[view] * gain, 0, 1)
    return gain.mean() / gain


def even_light(tex, known):
    """Takes most of the painted left-to-right light out, so that the game's own lights read correctly."""
    lum = images.fill(tex.mean(2, keepdims=True), known > 0.5)
    low = images.blur(lum, tex.shape[1] / 11)
    even = (low + low[:, ::-1]) / 2
    return np.clip(tex * (even / np.maximum(low, 0.02)) ** 0.75, 0, 1)


def mirror_back(tex, known):
    """No anchor shows the back of the head: continue the side pictures there as a mirror image."""
    out = tex.copy()
    h, w = known.shape
    ok = known > 0.6
    for r in range(h):
        cols = np.flatnonzero(ok[r])
        if len(cols) < w * 0.3:
            continue
        a, b = cols[0] + 2, cols[-1] - 2
        x = np.arange(w)
        src = np.where(x < a, np.minimum(2 * a - x, w // 2), np.where(x > b, np.maximum(2 * b - x, w // 2), x))
        out[r] = tex[r, src]
    return out
