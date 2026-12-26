"""Clips of the Steeped. Lengths follow the rules: lunge 0.95 s, bite 2.7 s, hit 0.6 s, fall 1.1 s, rise 1.9 s."""
import numpy as np

from gait import add, clip, keys, walk, wave
from heads import smooth
from world import WORLD

SLACK = {"grip_l": (22, 30, 12), "grip_r": (36, 46, 20)}
# posture and gait: how far each kind stoops and leans over, how the head lolls (yaw, pitch against the stoop, roll), which
# shoulder has dropped, how the arms hang, and which knee gives way,
# and how much crust and flesh he lies on
KIND = {
    "steeped_a": dict(stoop=25, tilt=11, head=(-10, -2, 21), shrug=((10, 12), (-9, 16)), left=(0.30, 0.10, -0.86), right=(0.50, 0.02, -0.42),
                      bend=(28, 62), knee=(0.10, -0.40), toes=(14, -8), duty=0.72, drag=0.80, lift=0.020, sway=0.036, height=-0.060, width=0.00,
                      prone=False),
    "steeped_b": dict(stoop=36, tilt=-14, head=(-12, 10, -30), shrug=((-10, 20), (12, 10)), left=(0.44, 0.24, -0.82), right=(0.52, 0.16, -0.70),
                      bend=(20, 40), knee=(-0.35, 0.15), toes=(-6, 20), duty=0.68, drag=0.76, lift=0.030, sway=0.032, height=-0.080, width=0.01,
                      prone=True),
    "steeped_c": dict(stoop=20, tilt=8, head=(8, 4, 15), shrug=((6, 14), (-8, 18)), left=(0.26, 0.34, -0.84), right=(0.32, 0.30, -0.82), bend=(20, 30),
                      knee=(0.10, 0.05), toes=(18, 12), duty=0.76, drag=0.80, lift=0.018, sway=0.052, height=-0.050, width=0.035, prone=False,
                      thick=0.032),
}
JAW = 7                                                       # the heads are made with an open mouth: 0 is slack, -12 closed


def posture(k):
    stoop, tilt, (yaw, pitch, roll) = k["stoop"], k["tilt"], k["head"]
    return {"hips": (-0.02, 0.020 * np.sign(tilt), k["height"]), "hips_turn": (4, 6, -tilt * 0.45), "spine": (3, stoop * 0.5, tilt * 0.9),
            "chest": (-4, stoop * 0.5, tilt * 0.7), "neck": (yaw * 0.4, -stoop * 0.4, roll * 0.35), "head": (yaw * 0.6, pitch - stoop * 0.4, roll * 0.65),
            "foot_l": (0.06, k["width"], 0), "foot_r": (-0.07, k["width"], 0), "foot_turn_l": (k["toes"][0], 0, 0), "foot_turn_r": (k["toes"][1], 0, 0),
            "knee_l": (1, k["knee"][0], 0), "knee_r": (1, k["knee"][1], 0), "hand_l": k["left"], "hand_r": k["right"], "shrug_l": k["shrug"][0],
            "shrug_r": k["shrug"][1], "wrist_l": (k["bend"][0], 0, 0), "wrist_r": (k["bend"][1], 0, 0), "jaw": (JAW,), **SLACK}


def jerk(p):
    """A cramp that runs through the body twice in each round, quick and then gone."""
    return sum(size * np.exp(-((p - at) / 0.013) ** 2) for at, size in ((0.43, 0.6), (0.47, -0.35), (0.81, 1.0)))


def idle(k, seconds):
    def drift(p):
        return {"hips": np.array((0.010 * wave(p, 1, 0.1), 0.018 * wave(p), 0.004 * wave(p, 2))),
                "spine": np.array((3 * wave(p, 1, 0.3), 1.5 * wave(p, 2), 2 * wave(p, 1, 0.1))),
                "chest": np.array((2 * wave(p, 1, 0.4), 1.5 * wave(p, 2, 0.1), 0)),
                "head": np.array((7 * wave(p, 1, 0.55), 4 * wave(p, 2, 0.2), 6 * wave(p, 1, 0.8))) + jerk(p) * np.array((-16, -9, 13)),
                "shrug_r": jerk(p - 0.01) * np.array((9, 4)), "grip_l": jerk(p - 0.03) * np.array((20, 24, 10)),
                "hand_l": np.array((0.03 * wave(p, 1, 0.4), 0, 0)), "hand_r": np.array((0.03 * wave(p, 1, 0.9), 0, 0)),
                "jaw": np.array((3 * wave(p, 2, 0.3) - 9 * jerk(p),))}
    return add(keys(seconds, [(0, posture(k))], loop=True), drift)


def shamble(rig, k, speed):
    g = dict(duty=k["duty"], strike=4, push=16, lift=k["lift"], bob=0.014, sway=k["sway"], yaw=7, counter=5, roll=4,
            lean=k["stoop"], height=k["height"],
             swing=0.07, fold=0.02, width=k["width"], offset=0.56, toes_out=12, tip=5,
             right=dict(duty=k["drag"], strike=-6, push=6, lift=0.006, lead=-0.05))
    yaw, pitch, roll = k["head"]

    def lurch(p):
        fall = max(0.0, wave(p, 1, -0.05))                    # drops on to the good leg, then drags the other one after
        out = {"spine": np.array((4 * wave(p, 1, 0.2), 5 * fall, 4 * wave(p, 1, 0.05) + k["tilt"] * 0.9)),
                "chest": np.array((3 * wave(p, 1, 0.1), 3 * fall, 3 * wave(p) + k["tilt"] * 0.7)),
               "neck": np.array((yaw * 0.4, 0, roll * 0.35)),
               "head": np.array((yaw * 0.6, pitch, roll * 0.65)) + (7 * wave(p, 1, 0.45), 7 * wave(p, 1, 0.3), 8 * wave(p, 1, 0.35)),
               "jaw": np.array((JAW + 4 * wave(p, 2),)), "knee_l": np.array((0, k["knee"][0] - 0.1, 0)), "knee_r": np.array((0, k["knee"][1] - 0.1, 0)),
               "shrug_l": np.array(k["shrug"][0]) + (3 * wave(p), 0), "shrug_r": np.array(k["shrug"][1]) - (3 * wave(p), 0)}
        for tag, side, late in (("hand_l", "left", 0.42), ("hand_r", "right", 0.92)):
            out[tag] = np.array(k[side]) - (0.10, 0.16, -0.93) + np.array((0.06 * wave(p, 1, late), 0.02 * wave(p, 1, late),
                    0.01))
        for tag in ("grip_l", "grip_r"):
            out[tag] = np.array((8, 12, 0))
        out["wrist_l"] = np.array((k["bend"][0] - 8 + 8 * wave(p, 1, 0.3), 0, 0))
        out["wrist_r"] = np.array((k["bend"][1] - 8 + 8 * wave(p, 1, 0.8), 0, 0))
        return out
    seconds = round(1.0 / speed * 30) / 30
    return walk(rig, speed, seconds, g, lurch)


HOLD = {"hold_l": (0.44, 0.17, 1.34), "hold_r": (0.44, -0.17, 1.30), "aim_l": ((0.90, -0.25, -0.10), (0.05, -0.75, 0.65)),
        "aim_r": ((0.90, 0.25, -0.10), (0.05, 0.75, 0.65)),
        "elbow_l": (-0.2, 1, -0.5), "elbow_r": (-0.2, 1, -0.5), "grip_l": (34, 42, 26), "grip_r": (34, 42, 26)}


def attack(rig, k):
    s = rig.scale
    base = posture(k)
    start = {"hold_l": (0.20 * s, 0.24 * s, 0.86 * s), "hold_r": (0.22 * s, -0.24 * s, 0.86 * s), "aim_l": ((0.2, 0, -1),
            (0.9, -0.2, 0.2)), "aim_r": ((0.2, 0, -1), (0.9, 0.2, 0.2))}
    out = lambda x, w, z, open_=8: {"hold_l": (x * s, w * s, z * s), "hold_r": ((x + 0.03) * s, -w * s, (z - 0.05) * s),
            "aim_l": ((0.85, -0.15, 0.30), (0.0, -0.45, 0.88)),
                                    "aim_r": ((0.85, 0.15, 0.25), (0.0, 0.45, 0.88)), "grip_l": (open_, open_ + 4, 0),
                                    "grip_r": (open_, open_ + 4, 0)}
    lunge = keys(0.9667, [
        (0, {**base, **start}), (0.30, {**out(0.24, 0.30, 1.30, 26), "hips": (-0.06, 0, k["height"] - 0.03), "spine": (0, -4,
                0), "chest": (0, -6, 0), "head": (0, -14, 6), "jaw": (14,)}),
        (0.40, {**out(0.30, 0.30, 1.42, 20), "foot_l": (0.02, 0.02, 0.02)}),
        (0.55, {**out(0.62, 0.24, 1.42), "hips": (0.05, 0, k["height"] - 0.05), "spine": (0, 14, 0), "chest": (0, 12, 0),
                "head": (0, -18, 0), "jaw": (21,), "foot_l": (0.34, 0.02, 0.05), "foot_r": (-0.30, 0.02, 0.0),
                "foot_turn_r": (10, -30, 30)}),
        (0.75, {**out(0.68, 0.20, 1.40), "foot_l": (-0.20, 0.02, 0.0), "foot_turn_l": (8, -22, 22), "foot_r": (0.30, 0.02,
                0.05), "foot_turn_r": (10, 0, 0), "spine": (0, 18, 0)}),
        (0.9667, {**out(0.60, 0.20, 1.34, 20), "foot_l": (0.12, 0.02, 0), "foot_turn_l": (8, 0, 0), "foot_r": (-0.10, 0.02, 0),
                "hips": (0.03, 0, k["height"] - 0.03), "spine": (0, 13, 0), "chest": (0, 10, 0)})])
    grip = {**base, **HOLD, "hips": (0.03, 0, k["height"] - 0.02), "hips_turn": (0, 4, 0), "spine": (0, 9, 0), "chest": (0, 8,
            0), "neck": (0, 2, 0), "head": (0, -8, 4), "foot_l": (0.14, 0.03, 0), "foot_r": (-0.16, 0.03, 0), "jaw": (12,), "shrug_l": (4, 14), "shrug_r": (4, 14), "wrist_l": (10, 0, 0), "wrist_r": (10, 0, 0)}
    near = {"spine": (4, 17, 3), "chest": (4, 15, 3), "neck": (4, 14, 3), "head": (8, 6, 12), "jaw": (-9,), "hips": (0.075, 0,
            k["height"] - 0.03)}
    rear = {"spine": (0, 5, 0), "chest": (0, 3, 0), "neck": (0, -4, 0), "head": (-4, -16, -4), "jaw": (23,), "hips": (0.02, 0,
            k["height"] - 0.02)}
    bite = keys(2.7, [(0, grip), (0.70, rear), (0.88, rear), (1.02, near), (1.40, {**near, "head": (12, 8, 14)}), (1.62,
            {**near, "head": (4, 6, 8)}), (1.95, rear), (2.08, rear), (2.22, near), (2.7, grip)])
    shake = lambda p: {"hold_l": np.array((0.014 * wave(p, 5), 0, 0.012 * wave(p, 4))),
            "hold_r": np.array((0.014 * wave(p, 5, 0.4), 0, 0.012 * wave(p, 4, 0.5))), "chest": np.array((3 * wave(p, 4), 0, 0))}
    hit = keys(0.6, [(0, base), (0.09, {"hips": (-0.075, 0.01, k["height"] - 0.03), "spine": (-12, -6, -6), "chest": (-16, -9,
            -6), "head": (-12, -22, -12), "hand_l": (0.44, 0.30, -0.55), "hand_r": (0.05, 0.52, -0.62),
                                               "foot_r": (-0.15, 0.02, 0), "jaw": (18,)}), (0.26,
                                               {"spine": (-6, 14, -2), "chest": (-6, 10, -2), "head": (-4, 14, -6),
                                                       "hips": (-0.05, 0, k["height"] - 0.05)}), (0.6, base)])
    return {"lunge": (lunge, False), "bite": (add(bite, shake), False), "hit": (hit, False)}


def lying(k):
    if k["prone"]:
        return {"hips": (-0.02, 0, -0.800), "hips_turn": (0, 85, 4), "spine": (4, 1, 0), "chest": (6, 0, 0), "neck": (24, -8,
                0), "head": (40, -6, 0), "foot_l": (-0.82, 0.05, -0.030), "foot_r": (-0.76, 0.14, -0.030),
                "foot_turn_l": (14, -150, 0), "foot_turn_r": (24, -146, 0), "knee_l": (0.2, 0.2, -1), "knee_r": (0.2, 0.7, -1),
                "hand_l": (0.22, 0.60, 0.56), "hand_r": (0.12, 0.62, -0.66), "elbow_l": (-0.15, 1, -0.3), "elbow_r": (-0.15, 1, 0.3), "wrist_l": (8, 0, 0), "wrist_r": (8, 0, 0), "shrug_l": (0, 0), "shrug_r": (0, 0), "jaw": (2,), "grip_l": (20, 26, 10),
                "grip_r": (26, 32, 14)}
    return {"hips": (-0.04, 0, k.get("thick", 0) - 0.810), "hips_turn": (0, -87, 3), "spine": (0, 1, 0), "chest": (0, -3, 0), "neck": (4, 6, 0),
            "head": (26, 6, 8), "foot_l": (0.80, 0.05, -0.02), "foot_r": (0.70, 0.13, -0.02), "foot_turn_l": (30, 62, 0),
            "foot_turn_r": (44, 58, 0), "knee_l": (0.2, 0.25, 1), "knee_r": (0.2, 0.7, 1), "hand_l": (-0.12, 0.62, -0.62),
            "hand_r": (-0.10, 0.50, 0.42), "shrug_l": (0, 0), "shrug_r": (0, 0), "jaw": (5,), "grip_l": (26, 34, 14), "grip_r": (30, 38, 16)}


def ground(rig, k):
    up, flat = posture(k), lying(k)
    h = k["height"]
    if k["prone"]:
        fall = [(0, up), (0.25, {"hips": (0.02, 0, h - 0.16), "hips_turn": (0, 14, 4), "spine": (0, 22, 0), "chest": (0, 16, 0),
                "head": (0, 10, -10), "foot_r": (-0.10, 0.03, 0.02)}),
                (0.55, {"hips": (0.02, 0, -0.48), "hips_turn": (0, 34, 4), "foot_l": (-0.40, 0.03, 0.06), "foot_r": (-0.44,
                0.06, 0.06), "foot_turn_l": (8, -66, 50), "foot_turn_r": (12, -66, 50), "hand_l": (0.70, 0.25, -0.40),
                        "hand_r": (0.55, 0.40, -0.50)}),
                (0.86, {**flat, "hips": (-0.02, 0, -0.765)}), (0.94, {"hips": (-0.02, 0, -0.787), "chest": (6, -3, 0)}), (1.1,
                flat)]
        rise = [(0, flat), (0.45, {"hand_l": (0.62, 0.42, 0.10), "hand_r": (0.60, 0.45, 0.02), "chest": (2, -14, 0),
                "neck": (10, -16, 0), "head": (10, -14, -4)}),
                (0.90, {"hips": (-0.10, 0, -0.52), "hips_turn": (0, 62, 2), "spine": (0, -4, 0), "chest": (0, -8, 0),
                "foot_l": (-0.44, 0.05, 0.05), "foot_r": (-0.46, 0.06, 0.05), "foot_turn_l": (8, -62, 45), "foot_turn_r": (10,
                -62, 45),
                        "knee_l": (1, 0.3, -0.3), "knee_r": (1, 0.3, -0.3), "hand_l": (0.78, 0.18, -0.42), "hand_r": (0.76,
                        0.20, -0.44)}),
                (1.30, {"hips": (-0.06, 0, -0.36), "hips_turn": (0, 40, 2), "spine": (0, 18, 0), "chest": (0, 14, 0),
                "foot_l": (0.12, 0.05, 0), "foot_turn_l": (10, 0, 0), "foot_r": (-0.34, 0.05, 0.05), "foot_turn_r": (12, -40, 36),
                        "knee_l": (1, 0.2, 0), "knee_r": (1, 0.2, 0), "hand_l": (0.56, 0.15, -0.62), "hand_r": (0.50, 0.20,
                        -0.72)}),
                (1.62, {"hips": (-0.02, 0, h - 0.10), "hips_turn": (0, 14, 2), "spine": (0, 24, 0), "head": (0, 16, -8),
                "foot_r": (-0.10, 0.04, 0.03), "foot_turn_r": (16, -10, 10)}), (1.9, up)]
    else:
        fall = [(0, up), (0.18, {"hips": (-0.05, 0, h - 0.06), "spine": (0, -8, 0), "chest": (0, -10, 0), "head": (0, -24, 6),
                "hand_l": (0.45, 0.45, -0.30), "hand_r": (0.40, 0.50, -0.25)}),
                (0.46, {"hips": (-0.16, 0, -0.38), "hips_turn": (0, -30, 2), "spine": (0, 6, 0), "chest": (0, 4, 0),
                "foot_l": (0.22, 0.04, 0.02), "foot_r": (0.16, 0.08, 0.01), "foot_turn_l": (12, 20, 0), "knee_l": (1, 0.3, 0.6),
                "knee_r": (1, 0.5, 0.6)}),
                (0.72, {"hips": (-0.10, 0, -0.76), "hips_turn": (0, -66, 3), "foot_l": (0.60, 0.05, 0.04), "foot_r": (0.55,
                0.12, 0.03), "foot_turn_l": (26, 50, 0), "foot_turn_r": (40, 50, 0), "head": (10, 14, 8), "hand_l": (0.20, 0.70,
                        0.05), "hand_r": (0.25, 0.60, 0.40)}),
                (0.88, {**flat, "head": (20, -4, 8)}), (1.1, flat)]
        rise = [(0, flat), (0.35, {"chest": (0, 10, 0), "head": (14, 26, 6), "neck": (4, 18, 0)}),
                (0.75, {"hips": (0.0, 0, -0.80), "hips_turn": (0, -14, 2), "spine": (0, 18, 0), "chest": (0, 16, 0), "neck": (0,
                4, 0), "head": (0, 0, 8), "foot_l": (0.50, 0.05, -0.01), "foot_r": (0.55, 0.10, -0.01), "foot_turn_l": (14, 20,
                        0),
                        "foot_turn_r": (20, 26, 0), "hand_l": (-0.42, 0.42, -0.55), "hand_r": (0.40, 0.30, -0.55),
                        "knee_l": (0.6, 0.3, 1), "knee_r": (0.6, 0.4, 1)}),
                (1.15, {"hips": (0.04, 0, -0.56), "hips_turn": (0, 26, 2), "spine": (0, 24, 0), "chest": (0, 18, 0),
                "foot_l": (0.20, 0.05, 0.0), "foot_r": (-0.10, 0.08, 0.05), "foot_turn_l": (12, 0, 0), "foot_turn_r": (14, -36,
                34),
                        "hand_l": (0.30, 0.25, -0.80), "hand_r": (0.45, 0.18, -0.70), "knee_l": (1, 0.3, 0.1), "knee_r": (1,
                        0.2, 0)}),
                (1.55, {"hips": (0.02, 0, h - 0.14), "hips_turn": (0, 16, 2), "spine": (0, 26, 0), "chest": (0, 16, 0),
                "head": (0, 14, 10), "foot_r": (-0.10, 0.04, 0.01), "foot_turn_r": (16, -8, 8)}), (1.9, up)]
    return {"fall": (keys(1.1, fall), False), "down": (keys(0.0334, [(0, flat)]), False), "rise": (keys(1.9, rise), False)}


BEAT = 60 / 184                                               # seconds, the tempo of salsa.py


def dance(rig, k):
    """Salsa: one, two, three with the left foot forward, five, six, seven with the right one back, and in the second eight they turn once round
    themselves with an arm in the air. Knees and hips would like to, the crust does not let them, and they have never been so happy."""
    n, twice = 156, 16
    side = 0.05
    poses = []
    for i in range(n):
        beat = i / n * twice
        b, second = beat % 8, beat >= 8
        go = lambda x0, x1, at, long=0.62: x0 + (x1 - x0) * smooth(0, long, b - at)
        left = go(0, 0.17, 0) if b < 1.4 else go(0.17, 0, 2)
        right = go(0, -0.17, 4) if b < 5.4 else go(-0.17, 0, 6)
        up = lambda *at: sum(0.045 * np.sin(np.pi * np.clip((b - a) / 0.62, 0, 1)) for a in at)
        sway = np.sin(np.pi * (b - 0.25)) * (1 - 0.65 * np.exp(-((b % 4 - 3.5) / 0.35) ** 2))                      # on four and eight they hold
        jolt = np.exp(-((b % 1 - 0.55) / 0.10) ** 2)
        turned = 360 * smooth(4.0, 7.2, b) if second else 0
        air = smooth(3.4, 4.2, b) * smooth(7.9, 7.3, b) if second else 0
        swing = np.sin(np.pi * (b - 0.1))
        bent = lambda m: np.array((0.52 + 0.16 * m * swing, 0.14, -0.42 + 0.06 * m * swing))
        high = np.array((0.22, 0.16, 0.95))
        poses.append({"root": (0, 0, turned), "hips": (0.35 * (left + right) - 0.01, 0.040 * sway, k["height"] * 0.5 - 0.022 - 0.012 * np.abs(sway)), "hips_turn": (8 * swing, 3, 12 * sway),
                      "spine": (-5 * swing, k["stoop"] * 0.18 - 2, -10 * sway), "chest": (-7 * swing, k["stoop"] * 0.12 - 5, -5 * sway), "neck": (0, -2, 3 * sway),
                      "head": (9 * np.sin(np.pi * beat / 4), -9 + 9 * jolt, 11 * sway), "foot_l": (left, side * 0.4, up(0, 2)), "foot_r": (right, side * 0.4, up(4, 6)),
                      "foot_turn_l": (14, 0, 12 * smooth(0, 0.03, up(0, 2))), "foot_turn_r": (14, 0, 12 * smooth(0, 0.03, up(4, 6))), "knee_l": (1, 0.25, 0), "knee_r": (1, 0.25, 0),
                      "hand_l": bent(1) * (1 - air) + high * air, "hand_r": bent(-1), "elbow_l": (-0.5, 1, -0.35 + 0.8 * air), "elbow_r": (-0.5, 1, -0.35), "wrist_l": (10 + 24 * air * swing, 0, 0),
                      "wrist_r": (10, 0, 0), "shrug_l": (6 + 6 * swing + 8 * air, 4), "shrug_r": (6 - 6 * swing, 4), "grip_l": (26 * (1 - air) + 4, 34 * (1 - air) + 6, 12), "grip_r": (30, 40, 14),
                      "jaw": (6 + 8 * jolt,)})
    return {**clip(rig, None, poses, True), "fps": round(n / (twice * BEAT), 4)}


def build(name, rig):
    k = KIND[name]
    speed = WORLD["enemyTypes"][name]["walk"]
    out = {"idle": (idle(k, {"steeped_a": 4.0, "steeped_b": 3.4, "steeped_c": 4.8}.get(name, 5.6)), True),
            "shamble": (shamble(rig, k, speed), True, speed), **attack(rig, k), **ground(rig, k)}
    face = None
    clips = {c: clip(rig, face, *x) for c, x in out.items()}
    clips["dance"] = dance(rig, k)
    return clips
