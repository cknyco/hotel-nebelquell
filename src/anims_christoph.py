"""Christoph's clips, and the hug that he and Jhon share."""
import numpy as np

from anims_jhon import blinks, breathe
from gait import add, clip, keys, walk, wave
from world import WORLD

STAND = {"hips": (0, 0.012, -0.010), "hips_turn": (0, 1, 1), "spine": (0, 1, -1), "chest": (0, 1, -1), "neck": (0, 3, 0),
        "head": (0, -3, 0),
         "foot_l": (0.0, 0.02, 0), "foot_r": (0.03, 0.02, 0), "foot_turn_l": (12, 0, 0), "foot_turn_r": (10, 0, 0),
         "hand_l": (0.10, 0.19, -0.93), "hand_r": (0.10, 0.19, -0.93), "smile": (0.15,)}


def hug(who, seconds=7.0):
    """Both walk into the embrace over 1.6 s and stay. Works at 0.45 to 0.50 m between their starting points."""
    jhon = who == "jhon"
    lift = 0.0 if jhon else -0.006
    stand = {**STAND, "smile": (0.6 if jhon else 0.3,)}
    if jhon:      # his arms go round Christoph's back, his cheek to Christoph's
        hands = {"hold_l": (0.468, 0.045, 1.230), "hold_r": (0.470, -0.075, 1.110),
                 "aim_l": ((-0.05, -0.97, 0.22), (0.10, 0.22, 0.97)), "aim_r": ((-0.05, 0.98, 0.10), (0.10, -0.10, 0.98)),
                 "elbow_l": (0.1, 1, -0.35), "elbow_r": (0.1, 1, -0.55), "shrug_l": (5, 18), "shrug_r": (3, 18)}
        lean = {"spine": (0, 3, 3), "chest": (0, 3, 3), "neck": (4, -4, 8), "head": (10, -12, 12)}
        before = {"hold_l": (0.40, 0.33, 1.20), "hold_r": (0.38, -0.33, 1.08)}
    else:         # his arms lie over Jhon's shoulders, one hand at the back of his head
        hands = {"hold_l": (0.462, 0.060, 1.330), "hold_r": (0.487, -0.055, 1.500),
                 "aim_l": ((-0.10, -0.95, 0.10), (0.05, 0.10, 0.99)), "aim_r": ((-0.18, 0.80, 0.56), (-0.10, -0.55, 0.83)),
                 "elbow_l": (0.0, 1, -0.10), "elbow_r": (0.0, 1, 0.02), "shrug_l": (9, 18), "shrug_r": (12, 18)}
        lean = {"spine": (0, 7, 3), "chest": (0, 8, 3), "neck": (4, 10, 8), "head": (8, 6, 11)}
        before = {"hold_l": (0.38, 0.36, 1.42), "hold_r": (0.40, -0.40, 1.52)}
    near = 0.085
    feet = {"foot_l": (near + 0.02, 0.02, 0), "foot_r": (near - 0.09, 0.02, 0)}
    start = {"hold_l": (0.085, 0.30, 0.80), "hold_r": (0.085, -0.30, 0.80),
             "aim_l": ((0.1, 0.1, -1), (1, 0, 0)), "aim_r": ((0.1, -0.1, -1), (1, 0, 0))}
    marks = [
        (0, {**stand, **start, "gaze": (0, -4 if jhon else 4), "foot_l": (0, 0.02, 0), "foot_r": (0, 0.02, 0), "brow": (1.5,
                -0.5)}),
        (0.30, {"foot_l": (near * 0.6, 0.02, 0.030), "foot_r": (0, 0.02, 0), "hips": (near * 0.35, 0.014, -0.022),
                "smile": (0.9,)}),
        (0.55, {**before, "aim_l": ((0.75, -0.5, 0.2), (0, 0.4, 0.9)), "aim_r": ((0.75, 0.5, 0.2), (0, -0.4, 0.9)),
                "elbow_l": (0.0, 1, -0.5),
                "elbow_r": (0.0, 1, -0.5), "foot_l": feet["foot_l"], "hips": (near * 0.7, 0.0, -0.022)}),
        (0.80, {"foot_r": (near * 0.4, 0.02, 0.025), "foot_l": feet["foot_l"]}),
        (1.05, {**{k: tuple(np.array(v) + ((0.02, 0.10 if k == "hold_l" else -0.13, 0.0))) for k,
                v in hands.items() if k.startswith("hold")},
                "aim_l": hands["aim_l"], "aim_r": hands["aim_r"], **feet, "hips": (near, 0, -0.022 + lift), "blink": (0.2,),
                "gaze": (0, 0)}),
        (1.50, {**hands, **lean, "hips": (near + 0.012, 0, -0.026 + lift), "blink": (1,), "smile": (1.0,), "brow": (1.5, -1.0),
                "grip_l": (10, 12, 8), "grip_r": (12, 14, 8)}),
        (2.30, {**lean, "chest": tuple(np.array(lean["chest"]) + (0, 1.5, 0)), "grip_l": (16, 18, 10), "grip_r": (18, 20, 10)}),
        (seconds, {**hands, **lean, "hips": (near + 0.012, 0, -0.026 + lift), "blink": (1,), "smile": (0.9,)}),
    ]
    poses = keys(seconds, marks)

    def sway(p):                                              # both rock together, mirrored because they face each other
        on = np.clip((p * seconds - 1.8) / 1.2, 0, 1) * np.clip((1 - p) * seconds / 0.8, 0, 1)
        side = (1 if jhon else -1) * 0.014 * wave(p * seconds / 3.6) * on
        b = wave(p * seconds / 3.0, 1, 0.0 if jhon else 0.25) * on
        rub = 0.022 * wave(p * seconds / 1.9) * on
        return {"hips": np.array((0, side, 0)), "hold_l": np.array((0, side, rub if jhon else 0)),
                "hold_r": np.array((0, side, 0 if jhon else rub * 0.5)), "chest": np.array((0, -0.9 * b, 0)),
                "shrug_l": np.array((b, 0)),
                "shrug_r": np.array((b, 0))}
    return add(poses, sway)


def build(rig, face):
    speed = WORLD["companion"]
    base = dict(duty=0.62, strike=17, push=38, lift=0.045, bob=0.018, sway=0.020, yaw=5.5, counter=6.5, roll=2.2, lean=4,
            height=-0.030,
                swing=0.25, fold=0.10)
    run = dict(duty=0.40, strike=6, push=44, lift=0.140, bob=-0.028, sway=0.012, yaw=8, counter=12, roll=3, lean=11,
            height=-0.055, swing=0.31,
               fold=0.30, carry=0.16, hands=0.24, dip=0.0, lead=-0.05, width=-0.05)
    look = keys(6.0, [(0, STAND), (1.6, {"head": (0, -3, 0)}), (2.3,
            {"head": (-16, -2, -2), "neck": (-8, 3, 0), "gaze": (-6, 0)}),
                      (3.6, {"head": (-16, -2, -2), "neck": (-8, 3, 0), "gaze": (-2, 0)}), (4.4,
                      {"head": (8, -4, 2), "neck": (3, 3, 0), "gaze": (5, 0)}),
                      (5.3, {"head": (8, -4, 2), "neck": (3, 3, 0), "gaze": (0, 0)})] + blinks((0.7, 2.1, 4.1, 5.5)), loop=True)
    cold = {**STAND, "hips": (0, 0, -0.022), "spine": (0, 5, 0), "chest": (0, 6, 0), "neck": (0, 4, 0), "head": (0, -4, 0),
            "hold_l": (0.180, -0.115, 1.265), "hold_r": (0.215, 0.110, 1.215), "aim_l": ((-0.05, -0.93, 0.32),
            (0.28, 0.28, 0.90)),
            "aim_r": ((-0.10, 0.95, 0.20), (0.35, -0.10, 0.92)), "elbow_l": (0.2, 0.7, -1), "elbow_r": (0.3, 0.7, -1),
            "shrug_l": (7, 16),
            "shrug_r": (6, 16), "grip_l": (24, 26, 12), "grip_r": (24, 26, 12), "smile": (0,), "brow": (0.5, 1.0)}
    wait = keys(6.0, [(0, cold), (1.3, {"head": (0, -4, 0), "gaze": (0, 0)}), (2.0,
            {"head": (18, -2, 2), "neck": (9, 3, 0), "gaze": (8, 0)}),
                      (3.4, {"head": (18, -2, 2), "neck": (9, 3, 0), "gaze": (2, 4)}), (4.2,
                      {"head": (-4, 8, -1), "neck": (-2, 7, 0), "gaze": (0, 9)}),
                      (5.2, {"head": (-4, 8, -1), "neck": (-2, 7, 0), "gaze": (0, 6)})] + blinks((0.6, 1.9, 3.2, 4.1)), loop=True)
    shiver = lambda p: {**breathe(p, 2), "shrug_l": np.array((1.3 * wave(p, 2) + 0.5 * wave(p, 41) * (0.6 < p < 0.8), 0)),
                        "hold_l": np.array((0, 0, 0.004)) * wave(p, 2), "hold_r": np.array((0, 0, 0.004)) * wave(p, 2)}
    lighter = lambda p: {"brow": np.array((0.3, 0.3)), "blink": np.array((float(0.5 < p < 0.6),)) * 0.9}
    hurried = lambda p: {**lighter(p), "elbow_l": np.array((-0.6, 0, -0.6)), "elbow_r": np.array((-0.6, 0, -0.6))}
    out = {"wait": (add(wait, shiver), True), "idle": (add(look, lambda p: breathe(p, 2)), True),
           "walk": (walk(rig, speed["walk"], 0.9, base, lighter), True, speed["walk"]),
           "run": (walk(rig, speed["run"], 0.6667, run, hurried), True, speed["run"]), "hug": (hug("christoph"), False)}
    return {k: clip(rig, face, *c) for k, c in out.items()}
