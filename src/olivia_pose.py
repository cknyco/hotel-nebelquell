"""From a readable pose of Olivia (body, neck, paws, ears, tail) to the turn of every bone.

Turns are (yaw, pitch, roll) in degrees as in pose.py: yaw to the left, pitch forwards and down, roll to the right side. Lengths are metres of
the figure before olivia_rig.SCALE. Paws are given by where they stand on the floor, so whatever the body does, they stay there.
"""
import numpy as np

import olivia_parts
from pose import align, reach, rot, turn

BACK = ("spine", "spine2", "spine3", "chest")
TAIL = ("tail1", "tail2", "tail3", "tail4")
FRONT_PAD, HIND_PAD = np.array((0.044, 0.006, -0.036)), np.array((0.033, 0.003, -0.015))   # from wrist and ball of the foot to the toes it rolls over
BLINK = 96                                                                               # degrees by which a lid closes

REST = {
    "root": (0, 0, 0), "hips": (0, 0, 0), "hips_turn": (0, 0, 0),
    "back": (0, 0, 0),                                       # whole bend from the hips to the chest, shared by four joints
    "chest": (0, 0, 0),                                      # and what the chest does on top of it
    "neck": (0, 0, 0), "head": (0, 0, 0),                    # neck: whole bend, shared by two joints
    # paws: x, y (outwards), z from their place in the bind pose; turn: yaw outwards, heel up (the paw rolls over its toes), and for hind feet lie: heel down
    "paw_fl": (0, 0, 0), "paw_fr": (0, 0, 0), "paw_hl": (0, 0, 0), "paw_hr": (0, 0, 0),
    "roll_fl": (0, 0), "roll_fr": (0, 0), "roll_hl": (0, 0), "roll_hr": (0, 0),
    "shoulder": (0, 0),                                      # the blades glide on the ribs: forwards, up
    "elbow_l": (-1, 0.25, 0), "elbow_r": (-1, 0.25, 0), "knee_l": (1, 0.35, 0), "knee_r": (1, 0.35, 0),
    "ear_l": (0, 0), "ear_r": (0, 0),                        # what she does with them herself: back, out
    "tail": (0, 0), "curl": (0, 0),                          # root of the tail: left, up; and every further joint
    "blink": (0,), "gaze": (0, 0), "jaw": (0,), "tongue": (0,),
    "carried_f": (0,), "carried_h": (0,),                    # 1: the paws go with chest or hips instead of standing on the floor
}


def solve(rig, pose, ears=None):
    """Global rotations (bones, 3, 3) and positions (bones, 3). ears: extra angles from hang(), {bone: (back, out)}."""
    q = {**REST, **pose}
    n = len(rig.names)
    R, P = np.tile(np.eye(3), (n, 1, 1)), np.zeros((n, 3))
    index = {b: i for i, b in enumerate(rig.names)}
    bind = np.array(rig.pos)
    ears = ears or {}

    def put(name, turn_, shift=(0, 0, 0)):
        i, p = index[name], rig.parent[index[name]]
        P[i] = P[p] + R[p] @ (bind[i] - bind[p] + shift) if p >= 0 else bind[i] + shift
        R[i] = turn_
        return R[i]

    x, y, yaw = q["root"]
    base = put("root", turn(yaw), (x, y, 0))
    now = put("hips", base @ turn(*q["hips_turn"]), np.array(q["hips"], float))
    part = np.array(q["back"], float) / len(BACK)
    for name in BACK:
        now = now @ turn(*part)
        put(name, now @ turn(*q["chest"]) if name == "chest" else now)
    now = R[index["chest"]]
    part = np.array(q["neck"], float) / 2
    for name in ("neck", "nape"):
        now = put(name, now @ turn(*part))
    head = put("head", now @ turn(*q["head"]))
    jaw = put("jaw", head @ rot((0, 1, 0), q["jaw"][0]))
    t = q["tongue"][0]
    put("tongue", jaw @ rot((0, 1, 0), 46 * t), (0.022 * t, 0, 0.004 * t))
    for tag, m in (("l", 1), ("r", -1)):
        put("eye_" + tag, head @ turn(*q["gaze"]))
        put("lid_" + tag, head @ rot(olivia_parts.lid_axes(tag)[1], BLINK * np.clip(q["blink"][0], -0.2, 1) + 0.5 * q["gaze"][1]))
        for bone, share in (("ear_", 1.0), ("eartip_", 0.8)):
            own, swing = np.array(q["ear_" + tag], float) * share, ears.get(bone + tag, (0, 0))
            back, out = own + swing
            put(bone + tag, (head if bone == "ear_" else R[index["ear_" + tag]]) @ rot((1, 0, 0), out * m) @ rot((0, 1, 0), back))
    put("tag", R[index["neck"]] @ rot((0, 1, 0), ears.get("tag", (0, 0))[0]) @ rot((1, 0, 0), ears.get("tag", (0, 0))[1]))
    left, up = q["tail"]
    now = R[index["hips"]] @ turn(left, up)                  # pitching the hips' frame forwards lifts what points backwards
    for k, name in enumerate(TAIL):
        now = put(name, now if k == 0 else now @ turn(*q["curl"]))
    for tag, m in (("l", 1), ("r", -1)):
        front(q, tag, m, index, bind, put, ground(q["carried_f"][0], "chest", index, bind, base, P, R), P, R)
        hind(q, tag, m, index, bind, put, ground(q["carried_h"][0], "hips", index, bind, base, P, R), P, R)
    return R, P


def ground(share, bone, index, bind, base, P, R):
    """The frame in which paws are placed: that of the root, or one that lies on the floor below chest or hips and turns with them."""
    i = index[bone]
    fore = R[i] @ (1.0, 0, 0)
    own = turn(np.degrees(np.arctan2(fore[1], fore[0])))
    below = P[i] - own @ bind[i]
    if share <= 0:
        return base, P[0]
    if share >= 1:
        return own, np.array((below[0], below[1], 0))
    between = base @ turn(share * np.degrees(np.arctan2(*(base.T @ own)[1::-1, 0])))
    return between, P[0] * (1 - share) + np.array((below[0], below[1], 0)) * share


def leg(names, goal, pole, side0, index, bind, put, P, glide=(0, 0, 0)):
    """Two bones from the body to a point."""
    a, b, c = (bind[index[k]] for k in names)
    put(names[0], np.eye(3), glide)
    start = P[index[names[0]]].copy()
    mid, end = reach(start, goal, np.linalg.norm(b - a), np.linalg.norm(c - b), pole)
    side = np.cross(pole, end - start) * side0
    put(names[0], align(b - a, (0, 1, 0), mid - start, side), glide)
    put(names[1], align(c - b, (0, 1, 0), end - mid, side))


def front(q, tag, m, index, bind, put, floor, P, R):
    base, origin = floor
    mirror = np.array((1, m, 1.0))
    yaw, heel = q["roll_f" + tag]
    foot = base @ turn(yaw * m) @ rot((0, 1, 0), heel)
    pad = origin + base @ (bind[index["foot_" + tag]] + FRONT_PAD * mirror + np.array(q["paw_f" + tag]) * mirror)
    pole = R[index["chest"]] @ (np.array(q["elbow_" + tag]) * mirror)
    leg(("arm_" + tag, "fore_" + tag, "foot_" + tag), pad - foot @ (FRONT_PAD * mirror), pole, -1, index, bind, put, P, (q["shoulder"][0], 0, q["shoulder"][1]))
    put("foot_" + tag, foot)


def hind(q, tag, m, index, bind, put, floor, P, R):
    base, origin = floor
    mirror = np.array((1, m, 1.0))
    yaw, heel = q["roll_h" + tag]
    flat = base @ turn(yaw * m)
    ball, hock = bind[index["hind_" + tag]], bind[index["hock_" + tag]]
    pad = origin + base @ (ball + HIND_PAD * mirror + np.array(q["paw_h" + tag]) * mirror)
    paw = flat @ rot((0, 1, 0), max(heel, 0) * 0.55)
    at = pad - paw @ (HIND_PAD * mirror)
    shank = flat @ rot((0, 1, 0), heel)                      # heel up leans it forwards, a negative turn lays it on the floor
    pole = R[index["hips"]] @ (np.array(q["knee_" + tag]) * mirror)
    leg(("thigh_" + tag, "shin_" + tag, "hock_" + tag), at + shank @ (hock - ball), pole, 1, index, bind, put, P)
    put("hock_" + tag, shank)
    put("hind_" + tag, paw)


def hang(rig, poses, fps, loop, speed=0.0):
    """Lets ears and tag swing: each is pulled down by weight, thrown about by the head and held back by its own stiffness.

    Returns one {bone: (back, out)} per frame. Loops are run several times, until they repeat.
    """
    n = len(poses)
    index = rig.names.index
    solved = [solve(rig, p) for p in poses]
    dt, sub = 1 / fps, 6
    out = [{} for _ in poses]
    tags = [("ear_l", "head", 1), ("ear_r", "head", -1), ("tag", "neck", 0)]
    for bone, parent, m in tags:
        i, j = index(bone), index(parent)
        place = np.array([P[i] for _, P in solved])
        R = np.array([r[j] for r, _ in solved])
        if loop:
            acc = (np.roll(place, -1, 0) - 2 * place + np.roll(place, 1, 0)) / dt ** 2
        else:
            pad = np.concatenate([place[:1], place, place[-1:]])
            acc = (pad[2:] - 2 * pad[1:-1] + pad[:-2]) / dt ** 2
        pull = np.array((0, 0, -9.81)) - np.clip(acc, -30, 30) * (0.55 if m else 0.35)
        local = np.einsum("fji,fj->fi", R, pull) / 9.81      # weight as the head feels it
        rest = np.zeros((n, 2))
        share = 0.62 if m else 0.95
        if m:                                                # turn that would let the flap hang along the pull
            down = np.maximum(-local[:, 2], 0.25)
            rest[:, 0] = share * np.degrees(np.arctan2(-local[:, 0], down))
            rest[:, 1] = share * np.degrees(np.arctan2(m * local[:, 1], down)) + 22 * np.maximum(local[:, 2] + 0.3, 0)
            rest[:, 0], rest[:, 1] = np.clip(rest[:, 0], -58, 58), np.clip(rest[:, 1], -4, 100)
        else:
            down = np.maximum(-local[:, 2], 0.35)
            rest[:, 0] = np.clip(np.degrees(np.arctan2(-local[:, 0], down)), -30, 70)
            rest[:, 1] = np.clip(np.degrees(np.arctan2(local[:, 1], down)), -50, 50)
        for name, stiff, damp, feeds in (((bone, 190.0, 11.0, 0.55), ("eartip_" + bone[-1], 95.0, 7.5, 0.45)) if m else ((bone, 260.0, 7.0, 1.0),)):
            goal = rest * feeds
            x, v = goal[0].copy(), np.zeros(2)
            for turn_ in range(6 if loop else 1):
                for k in range(n):
                    for s in range(sub):
                        g = goal[k] + (goal[(k + 1) % n if loop else min(k + 1, n - 1)] - goal[k]) * s / sub
                        v = v + (stiff * (g - x) - damp * v) * dt / sub
                        x = x + v * dt / sub
                        if m:                                # the flap lies on the cheek and cannot go through it
                            low = -4 if name == bone else -9
                            if x[1] < low:
                                x[1], v[1] = low, max(-0.25 * v[1], 0)
                    out[(k + 1) % n if loop else min(k + 1, n - 1)][name] = tuple(x)
            if not loop:
                out[0][name] = tuple(goal[0])
    return out




def chest_at(rig, pose, x, z):
    """Moves the hips along and pitches them until the chest is at x and z (offsets from its place when she stands)."""
    pose = {k: np.array(v, float) for k, v in {**REST, **pose}.items()}
    i = rig.names.index("chest")
    goal = rig.pos[i][[0, 2]] + (x, z)
    miss = lambda: solve(rig, pose)[1][i][[0, 2]] - goal
    for _ in range(12):
        now = miss()
        if np.abs(now).max() < 1e-6:
            break
        slopes = []
        for key, k, e in (("hips", 0, 1e-4), ("hips_turn", 1, 0.05)):
            pose[key][k] += e
            slopes.append((miss() - now) / e)
            pose[key][k] -= e
        step = np.linalg.solve(np.array(slopes).T, -now)
        pose["hips"][0] += step[0]
        pose["hips_turn"][1] += np.clip(step[1], -12, 12)
    return pose
