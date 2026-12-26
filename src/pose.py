"""From a readable pose (feet, hips, spine, hands, face) to the turn of every bone.

Angles are degrees. Turns are (yaw, pitch, roll): yaw to the left, pitch forwards and down, roll to the right side.
"""
import numpy as np

from rig import unit


def rot(axis, degrees):
    a = np.radians(degrees)
    x, y, z = unit(axis)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def turn(yaw=0, pitch=0, roll=0):
    return rot((0, 0, 1), yaw) @ rot((0, 1, 0), pitch) @ rot((1, 0, 0), roll)


def frame(main, side):
    """Orthonormal axes: main first, side made square to it."""
    m = unit(main)
    s = unit(np.asarray(side, float) - m * (np.asarray(side, float) @ m))
    return np.stack([m, s, np.cross(m, s)], 1)


def align(main0, side0, main1, side1):
    """Rotation that takes one pair of directions to another."""
    return frame(main1, side1) @ frame(main0, side0).T


def reach(start, goal, l1, l2, pole):
    """Middle joint of a two-bone limb and the goal it can really reach."""
    d = goal - start
    dist = np.linalg.norm(d)
    far = min(max(dist, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.9985)
    d = d / max(dist, 1e-9)
    a = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
    out = np.asarray(pole, float) - d * (np.asarray(pole, float) @ d)
    return start + d * a + unit(out) * np.sqrt(max(l1 * l1 - a * a, 0)), start + d * far


def lifted(start, goal, l1, l2, pole, low):
    """reach(), with the middle joint kept above the floor by turning the limb upwards."""
    for k in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        mid, end = reach(start, goal, l1, l2, np.asarray(pole, float) * (1 - k) + np.array((0, 0, k)))
        if mid[2] >= low:
            break
    return mid, end


def level(hand, along, wrist, length, low):
    """Turns a hand up just enough for its fingertips to stay above the floor."""
    d = hand @ along
    need = np.clip((low - wrist[2]) / length, -1, 0.9)
    if d[2] >= need:
        return hand
    flat = np.array((d[0], d[1], 0)) + (1e-6, 0, 0)
    new = unit(flat) * np.sqrt(1 - need ** 2) + np.array((0, 0, need))
    axis = np.cross(d, new)
    return rot(axis, np.degrees(np.arccos(np.clip(d @ new, -1, 1)))) @ hand if np.linalg.norm(axis) > 1e-9 else hand


REST = {
    "root": (0, 0, 0), "hips": (0, 0, 0), "hips_turn": (0, 0, 0), "spine": (0, 0, 0), "chest": (0, 0, 0),
    "neck": (0, 0, 0), "head": (0, 0, 0),
    # ankles: x, y from the hip line, height above their rest height; turn: yaw out, toes up, toe bend
    "foot_l": (0, 0, 0), "foot_r": (0, 0, 0), "foot_turn_l": (8, 0, 0), "foot_turn_r": (8, 0, 0),
    "knee_l": (1, 0.10, 0), "knee_r": (1, 0.10, 0),
    # wrists: relative to the shoulder in the chest's frame, x forward, y outwards, z up, in arm lengths
    "hand_l": (0.10, 0.18, -0.94), "hand_r": (0.10, 0.18, -0.94),
    "elbow_l": (-0.8, 0.55, -0.2), "elbow_r": (-0.8, 0.55, -0.2),
    # hand turn against the forearm: bend towards the palm, tilt to the thumb, twist of the palm forwards
    "wrist_l": (8, 0, 0), "wrist_r": (8, 0, 0),
    "shrug_l": (0, 0), "shrug_r": (0, 0),                     # up, forward
    "grip_l": (22, 26, 10), "grip_r": (22, 26, 10),           # curl of index, other fingers, thumb
    "blink": (0,), "gaze": (0, 0), "smile": (0,), "brow": (0, 0), "jaw": (0,),   # brow: raise mm, frown mm
}


def solve(rig, face, pose):
    """Global rotations (bones, 3, 3) and positions (bones, 3) for one pose."""
    q = {**REST, **pose}
    s = rig.scale
    n = len(rig.names)
    R, P = np.tile(np.eye(3), (n, 1, 1)), np.zeros((n, 3))
    index = {b: i for i, b in enumerate(rig.names)}
    bind = np.array(rig.pos)

    def put(name, turn_, shift=(0, 0, 0)):
        i = index[name]
        p = rig.parent[i]
        P[i] = P[p] + R[p] @ (bind[i] - bind[p] + shift) if p >= 0 else bind[i] + shift
        R[i] = turn_
        return R[i]

    base = put("root", turn(q["root"][2]), (q["root"][0] * s, q["root"][1] * s, 0))
    hips = put("hips", base @ turn(*q["hips_turn"]), np.array(q["hips"]) * s)
    spine = put("spine", hips @ turn(*q["spine"]))
    chest = put("chest", spine @ turn(*q["chest"]))
    neck = put("neck", chest @ turn(*q["neck"]))
    head = put("head", neck @ turn(*q["head"]))
    for tag, m in (("l", 1), ("r", -1)):
        mirror = np.array([1, m, 1.0])
        legs(q, tag, m, mirror, index, bind, put, base, hips, P, s)
        arms(q, tag, m, mirror, index, bind, put, chest, P, rig)
    if face:
        features(q, face, put, head)
    elif "jaw" in index:
        put("jaw", head @ rot((0, 1, 0), q["jaw"][0]))
    put("grip_r", R[index["hand_r"]] @ rig.grip)
    return R, P


def legs(q, tag, m, mirror, index, bind, put, base, hips, P, s):
    b = lambda n: bind[index[n + tag]]
    put("thigh_" + tag, hips)
    hip = P[index["thigh_" + tag]].copy()
    yaw, up, bend = q["foot_turn_" + tag]
    aim = base @ turn(yaw * m)
    goal = P[0] + base @ (b("foot_") + np.array(q["foot_" + tag]) * mirror * s)
    pole = aim @ (np.array(q["knee_" + tag]) * mirror)
    l1, l2 = np.linalg.norm(b("shin_") - b("thigh_")), np.linalg.norm(b("foot_") - b("shin_"))
    knee, ankle = lifted(hip, goal, l1, l2, pole, 0.075 * s)
    side = np.cross(pole, ankle - hip)
    put("thigh_" + tag, align(b("shin_") - b("thigh_"), (0, 1, 0), knee - hip, side))
    put("shin_" + tag, align(b("foot_") - b("shin_"), (0, 1, 0), ankle - knee, side))
    foot = put("foot_" + tag, aim @ rot((0, 1, 0), -up))
    put("toe_" + tag, foot @ rot((0, 1, 0), -bend))


def arms(q, tag, m, mirror, index, bind, put, chest, P, rig):
    b = lambda n: bind[index[n + tag]]
    lift, ahead = q["shrug_" + tag]
    put("clav_" + tag, chest @ rot((1, 0, 0), lift * m) @ rot((0, 0, 1), -ahead * m))
    put("arm_" + tag, np.eye(3))
    shoulder = P[index["arm_" + tag]].copy()
    l1, l2 = np.linalg.norm(b("fore_") - b("arm_")), np.linalg.norm(b("hand_") - b("fore_"))
    want = np.array(q["hand_" + tag], float)
    space = chest
    goal = shoulder + space @ (want * mirror) * (l1 + l2)
    if "hold_" + tag in q:                                    # a point in the model's own space instead, in metres
        goal = np.array(q["hold_" + tag], float)
    goal = np.maximum(goal, (-9, -9, 0.040 * rig.scale))
    elbow, wrist = lifted(shoulder, goal, l1, l2, chest @ (np.array(q["elbow_" + tag]) * mirror), 0.060 * rig.scale)
    u0, u1 = b("fore_") - b("arm_"), b("hand_") - b("fore_")
    hinge0, d0, d1 = np.cross(u0, u1), elbow - shoulder, wrist - elbow
    hinge = np.cross(d0, d1)
    put("arm_" + tag, align(u0, hinge0, d0, hinge))
    fore = align(u1, hinge0, d1, hinge)
    bend, tilt, twist = q["wrist_" + tag]
    thumb0 = np.array([1.0, 0, 0]) - unit(u1) * unit(u1)[0]
    palm0 = np.cross(unit(u1), unit(thumb0)) * m
    if "aim_" + tag in q:                                     # fingers and thumb given as directions in model space
        fingers, thumb = q["aim_" + tag]
        hand = align(u1, thumb0, fingers, thumb)
    else:
        hand = fore @ rot(u1, twist * m) @ rot(unit(thumb0), -bend * m) @ rot(palm0, tilt * m)
    hand = level(hand, unit(u1), wrist, 0.17 * rig.scale, 0.022 * rig.scale)
    # the forearm takes half of the hand's twist, as real forearms do
    t_now, t_want = fore @ unit(thumb0), hand @ unit(thumb0)
    axis = unit(d1)
    flat = lambda v: unit(v - axis * (v @ axis))
    twist = np.degrees(np.arctan2(np.cross(flat(t_now), flat(t_want)) @ axis, flat(t_now) @ flat(t_want)))
    put("fore_" + tag, rot(axis, twist * 0.5) @ fore)
    put("hand_" + tag, hand)
    index_curl, curl, thumb_curl = q["grip_" + tag]
    t = unit(thumb0)
    bendy = lambda a: rot(t, -a * m)
    put("index1_" + tag, hand @ bendy(index_curl))
    put("index2_" + tag, hand @ bendy(index_curl * 2.1))
    put("fingers1_" + tag, hand @ bendy(curl))
    put("fingers2_" + tag, hand @ bendy(curl * 2.1))
    across = rot(unit(unit(u1) * 0.8 + palm0 * 0.25), thumb_curl * 0.7 * m)
    put("thumb1_" + tag, hand @ across)
    put("thumb2_" + tag, hand @ across @ rot(palm0, -thumb_curl * 0.9 * m))


def features(q, face, put, head):
    """Eyes, lids, brows and mouth. `face` holds how far each feature travels for this person."""
    blink, smile = q["blink"][0], q["smile"][0] - face["bind_smile"]
    raise_, frown = q["brow"]
    yaw, pitch = q["gaze"]
    mm = 0.001
    for tag, m in (("l", 1), ("r", -1)):
        put("eye_" + tag, head @ turn(yaw, pitch))
        put("lid_up_" + tag, head @ rot((0, 1, 0), face["lid_up"] * blink + 0.6 * pitch * (1 - blink)))
        put("lid_low_" + tag, head @ rot((0, 1, 0), -face["lid_low"] * blink))
        put("brow_" + tag, head @ rot((1, 0, 0), m * frown * 1.6),
            np.array((0, -m * frown * 0.45, raise_ - frown * 0.8)) * mm)
        out, up = face["corner"]
        put("mouth_" + tag, head, np.array((-0.35 * out * smile, m * out * smile, up * smile)) * mm)
    put("lip_up", head, np.array(face["lip_up"]) * smile * mm)
    put("lip_low", head, np.array(face["lip_low"]) * smile * mm - np.array((0, 0, q["jaw"][0] * 0.6)) * mm)
    put("jaw", head @ rot((0, 1, 0), q["jaw"][0] * 0.35))
