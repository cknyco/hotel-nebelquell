"""Puts Jhon and Christoph together: fitted head, hair or glasses, hands and clothes, with skin weights."""
import numpy as np

import anchorskin
import body
import collars
import facetex
import features
import glasses
import hair
import hands
import heads
import images
import lining
import outfits
import sideface
import skintone
import uneven
from charfile import smooth_normals
from faces import solve
from heads import HALF, smooth
from parts import Part, grid_faces
from rig import Rig, body_weights

HEIGHT = {"jhon": 1.78, "christoph": 1.85}
CROWN = {"jhon": 0.117, "christoph": 0.107}                   # from the eyes to the top of the skull
HEAD = 1.06                                                   # heads a touch larger than life: they are seen from afar
FORWARD = 0.086                                               # from the body's axis to the outer corner of the eyes
FACES = {  # how far lids turn (degrees) and lips travel (mm, from a serious face to the full smile)
    "jhon": dict(bind_smile=1.0, lid_up=26, lid_low=7, corner=(4.5, 8.5), lip_up=(-1.0, 0, 2.2), lip_low=(-0.5, 0, -5.2)),
    "christoph": dict(bind_smile=0.0, lid_up=29, lid_low=8, corner=(2.2, 2.6), lip_up=(-0.4, 0, 0.5), lip_low=(-0.4, 0, -0.3)),
}


SKIN_TILE = {"jhon": (1016, 1024), "christoph": (768, 1024)}   # height and width of the painted skin


def placed(name, v):
    """From the head's own space to the model: enlarged from the foot of the neck, and put on the body."""
    foot = np.array((-0.09, 0, -0.160))
    return (np.asarray(v, float) - foot) * HEAD + foot + (FORWARD, 0, HEIGHT[name] - CROWN[name])


def eye_axis(eye):
    """How far forward the point lies round which eye and lids turn, in metres."""
    return (eye["x"] + np.sqrt(eye["r"] ** 2 - (eye["iris_y"] - eye["y"]) ** 2) - eye["pivot"]) / 1000


def add_face_bones(name, rig, head, landmarks):
    eye = head["face"]["eye"]
    depth = eye_axis(eye) * 1000
    for tag, m in (("l", 1), ("r", -1)):
        there = lambda p: placed(name, p + head["uneven"](p))
        ball = there(np.array([depth, eye["iris_y"] * m, eye["z"]]) / 1000)
        for n in ("eye_", "lid_up_", "lid_low_"):
            rig.add(n + tag, "head", ball)
        rig.add("brow_" + tag, "head", there(landmarks["brow_top"] * [1, m, 1]))
        rig.add("mouth_" + tag, "head", there(landmarks["mouth"] * [1, m, 1]))
    rig.add("jaw", "head", placed(name, (-0.075, 0, -0.030)))
    rig.add("lip_up", "head", placed(name, landmarks["lip_top"]))
    rig.add("lip_low", "head", placed(name, landmarks["lip_low"]))


LID_TURN = 0.52                                               # both lids' full turn, in radians, a little less than in FACES


def skin_weights(head, rows_cols):
    """Neck rows bend with the neck; lids, brows, lips and jaw follow their own bones."""
    g, i, face = head["even"] * 1000, head["index"], head["face"]
    rows, cols = rows_cols
    r = np.arange(rows)[:, None] * np.ones((1, cols))
    y, z = g[..., 1], g[..., 2]
    front = smooth(-50, -20, g[..., 0])
    w = {}
    ji, jo = head["eye_cols"]
    for tag, m in (("l", 1), ("r", -1)):
        c0, c1 = HALF + m * ji, HALF + m * jo
        t = (2 * y * m - (g[i["eye"], c0, 1] + g[i["eye"], c1, 1]) * m) / ((g[i["eye"], c1, 1] - g[i["eye"], c0, 1]) * m)
        across = smooth(1.12, 0.90, np.abs(t)) * front * (y * m > 0)
        up, low = g[i["eye"]][None, :, 2], g[i["eye_low"]][None, :, 2]
        if "mouth_low" in i:                                  # Jhon's lids move just as far as they are apart
            reach = g[i["eye"]][None, :, 0] - eye_axis(face["eye"]) * 1000      # further out the same turn carries them less far
            across = across * np.clip((up - low) / np.maximum(reach * LID_TURN, 1), 0, 1)
        w["lid_up_" + tag] = across * np.where(r <= i["eye"], smooth(10.0, 1.0, z - up), 0)
        w["lid_low_" + tag] = across * np.where(r >= i["eye_low"], smooth(6.0, 0.5, low - z), 0)
        bump = face["bumps"][0]
        free = 1 - w["lid_up_" + tag] - w["lid_low_" + tag]
        w["brow_" + tag] = free * 0.9 * front * np.exp(-(((y * m - bump[0]) / 21) ** 2 + ((z - bump[1] - 4) / 9) ** 2))
        w["brow_" + tag] *= (y * m > -3)
        w["mouth_" + tag] = 0.95 * front * np.exp(-(((y * m - face["mouth_y"]) / 11) ** 2
                                                    + ((z - face["mouth_z"]) / 12) ** 2))
    corner = w["mouth_l"] + w["mouth_r"]
    middle = front * (1 - corner) * smooth(face["mouth_y"], face["mouth_y"] - 16, np.abs(y))
    top, low_row = i["mouth"], i.get("mouth_low", i["mouth"] + 1)
    w["lip_up"] = middle * np.where(r <= top, smooth(i["subnasal"], top - 1, r), 0)
    w["lip_low"] = middle * np.where(r >= low_row, smooth(i["chin"] + 1, low_row + 1, r), 0)
    if "mouth_low" in i:
        close_corners(w, g, i, r, front)
        corner = w["mouth_l"] + w["mouth_r"]
    below = smooth(low_row, i["chin"], r) * smooth(i["throat"], i["jaw_in"], r) * smooth(-75, -25, g[..., 0])
    w["jaw"] = below * (1 - w["lip_low"] - corner)
    bend = smooth(i["jaw_in"], i["collar"] - 1, r)
    w["neck"] = bend * (1 - 0.55 * smooth(i["neck"], i["collar"], r))
    w["chest"] = bend * 0.55 * smooth(i["neck"], i["collar"], r)
    rest = 1 - sum(w.values())
    w["head"] = np.maximum(rest, 0)
    return {k: v.reshape(-1) for k, v in w.items()}


def close_corners(w, g, i, r, front, travel=7.4):
    """Beside the corners of the mouth the lips move just as far as they are apart, so that a serious mouth has no holes there.
    travel: millimetres by which the lips close in the middle, as in FACES."""
    y, z = np.abs(g[..., 1]), g[..., 2]
    top, low = i["mouth"], i["mouth_low"]
    need = np.clip((z[top] - z[low]) / travel * 1.02, 0, 1) * front
    for name, share in (("lip_up", np.where(r <= top, smooth(i["subnasal"], top - 1, r), 0)),
                        ("lip_low", np.where(r >= low, smooth(i["chin"] + 1, low + 1, r), 0))):
        w[name] = need * share
        for tag in "lr":
            w["mouth_" + tag] = np.minimum(w["mouth_" + tag], np.maximum(1 - w[name], 0))


def soft_normals(head, part, broadly):
    """Normals of the skin, evened over a few millimetres: the drawings already hold the small shadows of nose and lips.
    broadly: over centimetres on forehead, cheeks, jaw and neck, so that folds of the mesh do not look like scars."""
    g = head["grid"]
    if not broadly:
        round_ = np.concatenate([g[:, -11:-1], g, g[:, 1:11]], 1)
        soft = facetex.normals(images.blur(round_.astype(np.float32), 3.0))[:, 10:-10].reshape(-1, 3)
        n = smooth_normals(part.v, part.f)
        n[:len(soft)] = 0.3 * n[:len(soft)] + 0.7 * soft
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    round_ = np.concatenate([g[:, -41:-1], g, g[:, 1:41]], 1).astype(np.float32)
    soft, broad = (facetex.normals(images.blur(round_, k))[:, 40:-40].reshape(-1, 3) for k in (4.0, 9.0))
    x, y, z = head["even"].reshape(-1, 3).T * 1000
    y = np.abs(y)
    fine = np.maximum.reduce([smooth(30, 13, y) * smooth(-58, -46, z) * smooth(16, 0, z),                     # nose
                              smooth(44, 34, y) * smooth(-106, -92, z) * smooth(-48, -56, z),                 # mouth
                              smooth(64, 54, y) * smooth(-17, -9, z) * smooth(24, 16, z)]) * (x > -50)        # eyes
    edge = sideface.near_jaw(head["even"].reshape(-1, 3) * 1000)[:, None]
    n = smooth_normals(part.v, part.f)
    own = n[:len(soft)]
    n[:len(soft)] = broad + (0.2 * own + 0.8 * soft - broad) * fine[:, None] + (0.7 * own + 0.3 * soft - broad) * edge * (1 - fine[:, None])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def skin_part(head, tex, broadly=False):
    """The head grid with turned-in lid and lip edges."""
    g = head["grid"]
    rows, cols = g.shape[:2]
    v, uv = g.reshape(-1, 3), head["uv"].reshape(-1, 2)
    f = grid_faces(rows, cols, head["skip"] | head["open"])
    w = skin_weights(head, (rows, cols))
    vs, uvs, fs, ws, at = [v], [uv], [f], [w], len(v)
    for row, a, b, shift, upward in features.rims(head):
        edge = row * cols + np.arange(a, b + 1)
        inner = v[edge] + np.array(shift) / 1000
        n = len(edge)
        strip = grid_faces(2, n)
        strip = strip if not upward else strip[:, ::-1]
        ids = np.concatenate([edge, at + np.arange(n)])
        fs.append(ids[strip])
        vs.append(inner), uvs.append(uv[edge]), ws.append({k: x[edge] for k, x in w.items()})
        at += n
    out = Part("skin", np.concatenate(vs), np.concatenate(fs), np.concatenate(uvs), tex)
    out.n = soft_normals(head, out, broadly)
    out.weights = {k: np.concatenate([x[k] for x in ws]) for k in w}
    return out


def fitted_head(name):
    """Cameras of the drawings, landmarks, and the head's grid with both halves in their own places."""
    cams, landmarks = solve(name)
    head = heads.build(name, cams, landmarks)
    if name == "jhon":
        uneven.apply(name, cams, landmarks, head)
    return cams, landmarks, head


def head_parts(name, rig):
    """All parts of the head in model space, and the mean colour of the face for the hands."""
    cams, landmarks, head = fitted_head(name)
    add_face_bones(name, rig, head, landmarks)
    to_anchor = facetex.warps(name, cams, landmarks, head)
    tex, pos = facetex.paint(name, cams, to_anchor, head, SKIN_TILE[name])
    front = cams["front"], to_anchor["front"], anchorskin.cleaned(name, "front")[1]
    parts = [skin_part(head, tex, name == "jhon")]
    fringe, ids = features.lashes(name, head)
    fringe.weights = {k: x[ids] for k, x in parts[0].weights.items()}
    if name == "jhon":
        fringe.n = parts[0].n[ids]                            # lit like the lid, so that they never shine
    parts.append(fringe)
    for p in features.eyes(name, head, *front):
        p.weights = {p.name: np.ones(len(p.v))}
        parts.append(p)
    fixed = [features.ears(name, cams, head)]
    if name in skintone.TONE:
        fixed[0].tex = skintone.even_ear(name, fixed[0].tex)
    if name == "jhon":
        teeth = features.teeth(head, *front)
        teeth.tex = skintone.soft_ink(teeth.tex)
        fixed += [teeth] + hair.build(head, cams)
    else:
        fixed += [glasses.glasses()]
    for p in fixed:
        p.weights = {"head": np.ones(len(p.v))}
    parts += fixed
    for p in parts:
        p.v = placed(name, p.v)
    cheek = (np.abs(np.abs(pos[..., 1]) - 0.042) < 0.012) & (np.abs(pos[..., 2] + 0.030) < 0.012) & (pos[..., 0] > -0.03)
    return parts, tex[cheek].mean(0)


CLOTH_COLOURS = {"jhon": ((0.80, 0.56, 0.16), (0.175, 0.185, 0.205)), "christoph": ((0.90, 0.89, 0.86), (0.06, 0.37, 0.39))}
CLOTH = {"jhon": (9500, 0.0065), "christoph": (12000, 0.0060)}   # triangles and mesh step

SPREAD = {"vest": 0.008, "cardigan": 0.012}                    # metres by which the colour of an upper garment runs past its edge


def build(name):
    """Returns (rig, parts, face travel) for one of the two men."""
    rig = Rig(HEIGHT[name])
    parts, skin = head_parts(name, rig)
    parts += hands.build(rig, skin)
    s = rig.scale
    neck = collars.Neck(parts[0].v, s)
    layers, colour, limbs, mirror, label = getattr(outfits, name)(rig, neck)
    triangles, step = CLOTH[name]
    cloth, v, f = body.build(layers, colour, limbs, label, np.array((-0.24, -0.68, -0.01)) * s,
                             np.array((0.32, 0.68, 1.62)) * s, step, triangles, mirror, loose=0.004,
                             spread=SPREAD)
    lining.bake(cloth, layers, colour, SPREAD)
    w = body_weights(rig, v, f)
    for p in cloth:
        p.weights = {k: x[p.ids] for k, x in w.items()}
    edges = getattr(collars, name)(neck, layers, CLOTH_COLOURS[name])
    for p in edges:
        p.weights = body_weights(rig, p.v, p.f)
    return rig, parts + cloth + edges, FACES[name]
