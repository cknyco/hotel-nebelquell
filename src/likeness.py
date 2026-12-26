"""Likeness check of the exported heads against the anchors: same framing, angle and neutral light.

Writes into build/likeness/: <name>_<view>.png (anchor, model, model with the anchor's outline), <name>_profile90.png (true
profiles from both sides, on their own), <name>_four.png (profile, back, turned to both sides), <name>_ingame.png, and
side_pair.png once both men exist (enlarged faces from the side, anchor beside model). Prints how far the landmarks of the front view and the
outlines of all three views are from the anchors.
"""
import numpy as np

import charview
import heads
import images
import outlines
import raster
from charfile import Model
from charview import BUILD, camera, light, place, pose, scene, shoot
from facetex import surface_marks
from faces import MARKS, VIEWS, project
from people import HEAD, fitted_head, placed

HEAD_PIXELS = {"christoph": 580, "jhon": 670}
# Lowest row of each anchor in which both edges belong to the head. Below it come bare shoulders and a leaning neck.
LAST_ROW = {"christoph": {"front": 610, "three_quarter": 700, "side": 722}, "jhon": {"front": 745, "three_quarter": 745, "side": 740}}
GLASSES = {("christoph", "three_quarter"): (405, 500), ("christoph", "side"): (378, 495)}      # his side anchor wears another pair


def anchor_camera(name, cam, size):
    """The fitted anchor camera as a camera in the model's space: matrix and picture width in metres."""
    axes = np.array([project([*cam[:3], 1, 0, 0], e)[0] for e in np.eye(3)])
    depth = np.array([project([*cam[:3], 1, 0, 0], e)[1] for e in np.eye(3)])
    right, up = axes[:, 0], -axes[:, 1]
    middle = right * (512 - cam[4]) / cam[3] - up * (512 - cam[5]) / cam[3]
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = right, up, depth
    m[:3, 3] = placed(name, middle) + depth * 3
    return m, 1024 / cam[3] * HEAD


def errors(name, model):
    """Checks that the exported mesh holds the fitted grid, and measures its landmarks in the front view."""
    cams, landmarks, head = fitted_head(name)
    marks = surface_marks(head["even"], landmarks, head, heads.HALF)
    out = {}
    for key, uv in MARKS[name]["front"].items():
        if key not in marks:
            continue
        there = marks[key] + head["uneven"](marks[key])
        gap = np.linalg.norm(model.v - placed(name, there), axis=1).min()
        assert gap < 0.006, f"{key} is not on the exported mesh"      # marks may lie between two vertices
        out[key] = float(np.linalg.norm(project(cams["front"], there)[0] - uv) / HEAD_PIXELS[name] * 100)
    return cams, out


def outline_errors(name, model, cams):
    """Left and right edge of the head, row by row, hair and ears included. Returns per view the rows and three columns:
    left edge and right edge (pixels, plus is too far right) and width (percent)."""
    foot = placed(name, np.zeros(3))
    v = (model.v - foot) / HEAD
    out = {}
    for view in VIEWS:
        uv, depth = project(cams[view], v)
        mine = raster.cover(uv, depth, model.f, (1024, 1024))[0] >= 0
        mask = outlines.person_mask(name, view)[1]
        rows = []
        top = np.flatnonzero(mask[:, 150:900].sum(1) > 30)
        top = next(y for y in top if mask[y:y + 40, 150:900].sum(1).min() > 30)
        for y in range(top + 12, LAST_ROW[name][view]):
            a, b = np.flatnonzero(mask[y]), np.flatnonzero(mine[y])
            lo, hi = GLASSES.get((name, view), (0, 0))
            if not lo <= y <= hi:
                rows.append((y, b[0] - a[0], b[-1] - a[-1], ((b[-1] - b[0]) / (a[-1] - a[0]) - 1) * 100))
        out[view] = np.array(rows, float)
    return out


def report(name, model):
    """Prints all errors. Returns the cameras."""
    cams, off = errors(name, model)
    worst = max(off, key=off.get)
    print(f"{name}: front landmarks, % of head height: mean {np.mean(list(off.values())):.1f}, worst {off[worst]:.1f} ({worst})")
    for view, r in outline_errors(name, model, cams).items():
        w, side = np.abs(r[:, 3]), np.abs(r[:, 1:3])
        i, (j, k) = w.argmax(), np.unravel_index(side.argmax(), side.shape)
        print(f"  {view:13s} yaw {np.degrees(cams[view][0]):5.1f}: width error mean {w.mean():.1f} %, worst {r[i, 3]:+.1f} % at row "
              f"{r[i, 0]:.0f}, rows over 3 %: {(w > 3).mean() * 100:.0f} %; edge worst {r[j, 1 + k]:+.0f} px "
              f"({'left' if k == 0 else 'right'}, row {r[j, 0]:.0f})")
    return cams


def neutral(name, model, matrix, width, size, ground=1.0, side=0.35):
    """The model in even white light, brightest from above and a little from one side of the camera."""
    sc = scene(32, 0.62)
    place(sc, model, name)
    camera(sc, matrix, width, size)
    light(sc, matrix[:3, 2] + 0.45 * matrix[:3, 1] + side * matrix[:3, 0], 1.35)
    return shoot(sc, ground)


def compare(name):
    folder = BUILD / "likeness"
    folder.mkdir(parents=True, exist_ok=True)
    model = Model(name)
    cams = report(name, model)
    for v in VIEWS:
        m, width = anchor_camera(name, cams[v], 1024)
        shot = neutral(name, model, m, width, (1024, 1024))
        anchor, mask = outlines.person_mask(name, v)
        mask = images.blur(mask.astype(np.float32)[..., None], 1.2)
        line = np.clip(1 - np.abs(mask - 0.5) * 2.4, 0, 1)
        grey = anchor.mean(2, keepdims=True)
        ink = np.clip((images.blur(grey, 3) - grey - 0.05) * 5, 0, 1)
        over = shot * (1 - ink * 0.7) + np.array((0.0, 0.3, 1.0)) * ink * 0.7
        over = over * (1 - line) + np.array((1.0, 0.1, 0.1)) * line
        images.save(folder / f"{name}_{v}.png", np.concatenate([anchor, shot, over], 1)[90:930])
    four(name, model, folder)
    profile(name, model, folder)
    ingame(name, model, folder)
    face(name, model, cams, folder)


def four(name, model, folder):
    """Profile, back, turned to his right and to his left, in the size of the drawings."""
    middle = placed(name, (-0.075, 0, -0.03))
    row = [neutral(name, model, charview.view(yaw, 0, middle), 1024 / 2550 * HEAD, (1024, 840)) for yaw in (90, 180, 35, -35)]
    images.save(folder / f"{name}_four.png", np.concatenate(row, 1))


FACE_BOX = {"jhon": (190, 324), "christoph": (190, 320)}      # upper left corner of the enlarged face in the side drawing


def face(name, model, cams, folder, k=2, size=(330, 420)):
    """The face from the side, anchor beside model, enlarged; both men together in side_pair.png."""
    x0, y0 = FACE_BOX[name]
    m, width = anchor_camera(name, cams["side"], 1024)
    m[:3, 3] += (m[:3, 0] * (x0 + size[0] / 2 - 512) - m[:3, 1] * (y0 + size[1] / 2 - 512)) / 1024 * width
    shot = neutral(name, model, m, width * size[0] / 1024, (size[0] * k, size[1] * k))
    yy, xx = np.mgrid[0:size[1] * k, 0:size[0] * k]
    anchor = images.sample(outlines.person_mask(name, "side")[0], np.stack([x0 + xx / k, y0 + yy / k], -1))
    images.save(folder / f"{name}_face.png", np.concatenate([anchor, shot], 1))
    both = [folder / f"{n}_face.png" for n in ("jhon", "christoph")]
    if all(b.exists() for b in both):
        images.save(folder / "side_pair.png", np.concatenate([images.load(b)[..., :3] for b in both], 1))


def profile(name, model, folder):
    """True profiles from his left and his right, with nothing beside them to compare."""
    row = [neutral(name, model, charview.view(yaw, 0, placed(name, (-0.065, 0, -0.045))), 0.42, (900, 900), 0.86) for yaw in (90, -90)]
    images.save(folder / f"{name}_profile90.png", np.concatenate(row, 1))


def ingame(name, model, folder):
    """The head in the idle pose, in dim blue light from one side and lamp light from the other; then with the hug's smile."""
    row = []
    clips = [("idle", 10, 20), ("idle", 10, -35), ("hug", 27, 35)]
    for clip, frame, yaw in clips:
        sc = scene(32, 0.10, (0.5, 0.6, 0.9))
        ob = place(sc, model, name)
        pose(ob, model, clip, frame)
        light(sc, (0.5, 1.0, 0.7), 2.6, (1.0, 0.72, 0.42))
        light(sc, (0.3, -1.0, 0.8), 1.3, (0.45, 0.62, 1.0))
        eyes = placed(name, (-0.05, 0, -0.06))
        eyes[0] += 0.07 if clip == "hug" else 0
        camera(sc, charview.view(yaw, 4, eyes), 0.62, (640, 640))
        row.append(shoot(sc, (0.05, 0.06, 0.08)))
    images.save(folder / f"{name}_ingame.png", np.concatenate(row, 1))
