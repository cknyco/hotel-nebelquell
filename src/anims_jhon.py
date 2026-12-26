"""Jhon's clips. Lengths follow the rules: shot 0.45 s, reload 1.6 s, knife 0.7 s, blow 0.5 s, pick-up 0.45 s."""
import numpy as np

from gait import add, clip, keys, walk, wave
from world import WORLD

ARMED = {"grip_r": (24, 58, 34), "wrist_r": (4, 6, 0)}
STAND = {"hips": (0, -0.012, -0.012), "hips_turn": (0, 1, -1), "spine": (0, 2, 1), "chest": (0, 2, 1), "neck": (0, 3, 0),
         "head": (0, -4, 0), "foot_l": (0.05, 0.02, 0), "foot_r": (-0.03, 0.01, 0), "foot_turn_l": (10, 0, 0),
         "foot_turn_r": (14, 0, 0), "hand_l": (0.10, 0.20, -0.93), "hand_r": (0.12, 0.20, -0.92), "brow": (-0.4, 1.8),
         **ARMED}


def guard(pitch=0.0, back=0.0, kick=0.0, drop=0.0):
    """Both hands on the weapon in front of the chest. pitch tips the line of fire up; back and kick are the recoil."""
    a = np.radians(pitch)
    pivot = np.array((0.0, 0.0, 1.36))                        # everything above the waist turns about the chest
    way = np.array((np.cos(a), 0, np.sin(a)))
    up = np.array((-np.sin(a), 0, np.cos(a)))
    place = lambda f, y, z: tuple(pivot + way * f + up * z + (0, y, 0))
    k = np.radians(pitch + kick)
    aim, thumb = np.array((np.cos(k), 0.02, np.sin(k))), np.array((-np.sin(k), 0.10, np.cos(k)))
    return {
        "hips": (-0.02 - back * 0.3, 0, -0.050 - drop), "hips_turn": (-22, 2, 0), "spine": (6, 4 - pitch * 0.18 - kick * 0.10, 0),
        "chest": (8, 4 - pitch * 0.18 - kick * 0.12, 0), "neck": (4, -2 - pitch * 0.20, 2), "head": (4, -5 - pitch * 0.25, 5),
        "foot_l": (0.17, 0.02, 0), "foot_r": (-0.19, 0.03, 0), "foot_turn_l": (4, 0, 0), "foot_turn_r": (38, 0, 0),
        "knee_l": (1, 0.1, 0), "knee_r": (1, 0.35, 0), "shrug_l": (4, 12), "shrug_r": (5, 4),
        "hold_r": place(0.335 - back, -0.045, -0.040 + kick * 0.0012), "aim_r": (aim, thumb),
        "hold_l": place(0.330 - back, 0.075, -0.085 + kick * 0.0010),
        "aim_l": (aim * 0.82 + (0, -0.50, 0.18), thumb + (0.1, 0.35, 0)),
        "elbow_l": (0.0, 0.7, -0.9), "elbow_r": (-0.3, 0.7, -0.9), "grip_r": (22, 60, 30), "grip_l": (48, 52, 18),
        "brow": (-0.5, 2.0),
    }


def blinks(at, shut=0.07):
    """Marks for quick blinks."""
    out = [(0.0, {"blink": (0,)})]
    for t in at:
        out += [(t, {"blink": (0,)}), (t + shut, {"blink": (1,)}), (t + shut * 2.6, {"blink": (0,)})]
    return out


def breathe(ph, turns=1, deep=1.0):
    b = wave(ph, turns)
    return {"chest": np.array((0, -0.9, 0)) * b * deep, "spine": np.array((0, 0.35, 0)) * b * deep,
            "shrug_l": np.array((1.3, 0)) * b * deep, "shrug_r": np.array((1.3, 0)) * b * deep,
            "hips": np.array((0, 0, 0.0025)) * b * deep, "head": np.array((0, 0.5, 0)) * b * deep}


def idle(rig):
    look = [(0, {**STAND, "gaze": (0, 0)}), (1.9, {"head": (0, -4, 0), "gaze": (0, 0)}),
            (2.5, {"head": (14, -3, 1), "neck": (7, 3, 0), "gaze": (7, 0)}), (3.6,
            {"head": (15, -3, 1), "neck": (7, 3, 0), "gaze": (3, 2)}),
            (4.4, {"head": (-9, -4, -1), "neck": (-5, 3, 0), "gaze": (-6, 0)}), (5.2,
            {"head": (-9, -4, -1), "neck": (-5, 3, 0), "gaze": (0, 0)})]
    poses = keys(6.0, look + blinks((0.8, 2.3, 4.2, 5.4)), loop=True)
    return add(poses, lambda p: {**breathe(p, 2), "hips": np.array((0.004 * wave(p), 0.010 * wave(p, 1, 0.2), 0.0025 * wave(p,
            2)))})


def step_style(p):
    return {"brow": np.array((0, 0.8)), "grip_r": np.array((0, 32, 24)), "blink": np.array((float(0.46 < p < 0.56),)) * 0.9}


def moving(rig, me):
    base = dict(duty=0.62, strike=17, push=40, lift=0.045, bob=0.018, sway=0.022, yaw=6, counter=7, roll=2.5, lean=4,
                height=-0.030, swing=0.26, fold=0.10)
    run = dict(duty=0.40, strike=6, push=46, lift=0.150, bob=-0.030, sway=0.012, yaw=9, counter=13, roll=3, lean=13,
               height=-0.055, swing=0.33, fold=0.32, carry=0.16, hands=0.26, dip=0.0, lead=-0.05, width=-0.05)
    back = {**base, "strike": -6, "push": 8, "duty": 0.64, "swing": 0.10, "lean": 2, "yaw": 4, "counter": 3, "height": -0.045}
    hurt = dict(duty=0.70, strike=9, push=26, lift=0.030, bob=0.012, sway=0.030, yaw=5, counter=4, roll=2, lean=15,
                height=-0.060, swing=0.12, fold=0.08, offset=0.56, right=dict(duty=0.50, strike=2, push=12, lift=0.018,
                        lead=-0.02))

    def favour(p):                                            # hand on his side, weight off the right leg
        d = np.cos(2 * np.pi * (p - 0.70))
        return {"spine": np.array((0, 3 * d, 5 + 3 * d)), "chest": np.array((-4, 3 * d, 3)),
                "head": np.array((3, -4 - 3 * d, -5)),
                "brow": np.array((1.0, 2.6)), "grip_r": np.array((0, 32, 24)), "hips": np.array((0, 0.012, -0.010 * d))}

    def held_side(poses):
        for q in poses:
            q["hand_l"], q["elbow_l"], q["wrist_l"], q["grip_l"] = (0.16, -0.10, -0.46), (-0.5, 1.0, -0.3), (20, 0, 60), (25,
                    30, 10)
        return poses

    def sprint(p):
        return {**step_style(p), "elbow_l": np.array((-0.6, 0, -0.6)), "elbow_r": np.array((-0.6, 0, -0.6)),
                "shrug_l": np.array((3, 0)), "shrug_r": np.array((3, 0))}

    w = lambda speed, t, g, style: walk(rig, speed, t, g, style)
    return {
        "walk": (w(me["walk"], 0.9, base, step_style), True, me["walk"]),
        "run": (w(me["run"], 0.6667, run, sprint), True, me["run"]),
        "back": (w(-me["back"], 1.4333, back, step_style), True, -me["back"]),
        "limp": (held_side(w(me["limp"], 1.3, hurt, favour)), True, me["limp"]),
    }


def armed(rig):
    ready = lambda pitch: add(keys(3.0, [(0, guard(pitch))] + blinks((1.6,)), loop=True), lambda p: {
        "chest": np.array((0, -0.5, 0)) * wave(p), "hold_r": np.array((0, 0, 0.0025)) * wave(p),
        "hold_l": np.array((0, 0, 0.0025)) * wave(p)})
    shoot = keys(0.4667, [(0, guard()), (0.05, {**guard(0, 0.045, 13), "blink": (0.55,)}), (0.12,
            {**guard(0, 0.055, 15), "blink": (0.3,)}),
                          (0.30, {**guard(0, 0.012, 3), "blink": (0,)}), (0.4667, guard())])
    low = {"hold_r": (0.255, -0.050, 1.245), "aim_r": ((0.93, 0.20, 0.30), (-0.28, 0.45, 0.85)), "head": (8, 16, 5), "neck": (4,
            10, 2),
           "gaze": (2, 10)}
    reload = keys(1.6, [
        (0, guard()), (0.22, {**low, "hold_l": (0.215, 0.035, 1.150), "aim_l": ((0.55, -0.80, 0.25), (0.6, 0.6, 0.5))}),
        (0.52, {**low, "hold_l": (0.02, 0.215, 0.965), "aim_l": ((-0.1, -0.35, -0.93), (0.98, 0, -0.1)), "spine": (9, 6, -3),
                "grip_l": (40, 45, 20)}),
        (0.70, {**low, "hold_l": (0.03, 0.215, 0.970), "aim_l": ((-0.1, -0.35, -0.93), (0.98, 0, -0.1)), "spine": (9, 6, -3),
                "grip_l": (55, 66, 40)}),
        (1.00, {**low, "hold_l": (0.215, 0.000, 1.125), "aim_l": ((0.45, -0.75, 0.48), (0.7, 0.6, 0.3)), "spine": (6, 4, 0),
                "grip_l": (50, 60, 40)}),
        (1.12, {"hold_r": (0.255, -0.050, 1.232), "hold_l": (0.225, -0.012, 1.162), "aim_l": ((0.45, -0.75, 0.48),
                (0.7, 0.6, 0.3))}),
        (1.30, {**low, "hold_l": (0.26, 0.055, 1.225), "aim_l": ((0.80, -0.55, 0.2), (0.1, 0.4, 0.9)), "grip_l": (48, 52, 18)}),
        (1.6, guard())])
    side = lambda x, y, z: (x, y, z)
    knife = keys(0.7, [
        (0, {**guard(), "elbow_r": (-0.3, 0.9, -0.5)}),
        (0.16, {"hold_r": side(0.03, -0.34, 1.52), "aim_r": ((0.35, -0.45, 0.82), (0.75, 0.55, 0.0)), "hips_turn": (-34, 2, 0),
                "spine": (-8, 0, 0),
                "chest": (-14, -2, 0), "head": (22, 0, 0), "neck": (14, 0, 0), "hold_l": side(0.26, 0.16, 1.24)}),
        (0.30, {"hold_r": side(0.50, 0.02, 1.32), "aim_r": ((0.86, 0.45, -0.10), (0.35, -0.75, 0.55)), "hips_turn": (-8, 4, 0),
                "spine": (10, 8, 0),
                "chest": (14, 8, 0), "head": (-10, -5, 0), "neck": (-6, -4, 0), "hips": (0.05, 0, -0.080), "hold_l": side(0.12,
                0.24, 1.15)}),
        (0.42, {"hold_r": side(0.30, 0.26, 1.10), "aim_r": ((0.45, 0.85, -0.30), (0.55, -0.55, 0.6)), "hips_turn": (0, 4, 0),
                "spine": (14, 9, 0),
                "chest": (20, 8, 0), "hold_l": side(0.05, 0.27, 1.12)}),
        (0.7, {**guard(), "elbow_r": (-0.3, 0.9, -0.5)})])
    out = {"aim": (ready(0), True), "aim_up": (ready(24), True), "aim_down": (ready(-34), True)}
    return {**out, "shoot": (shoot, False), "reload": (reload, False), "knife": (knife, False)}


def trouble(rig):
    hurt = keys(0.5, [(0, STAND), (0.10, {"hips": (-0.075, 0.02, -0.045), "spine": (10, -7, 5), "chest": (14, -8, 4),
            "neck": (0, 10, -5), "head": (-8, 12, -8),
                "hand_l": (0.30, 0.16, -0.50), "hand_r": (0.02, 0.45, -0.72), "wrist_l": (15, 0, 30), "blink": (1,), "brow": (0,
                3.2),
                "foot_r": (-0.12, 0.02, 0), "jaw": (5,)}),
                (0.24, {"hips": (-0.055, 0.02, -0.055), "spine": (8, 8, 4), "chest": (10, 6, 3), "head": (-6, 4, -5),
                "blink": (0.6,), "jaw": (3,)}),
                (0.5, {**STAND, "wrist_l": (8, 0, 0), "blink": (0,), "jaw": (0,)})])
    push = {"hips": (-0.05, 0, -0.075), "spine": (0, -7, 0), "chest": (0, -6, 0), "neck": (0, 4, 0), "head": (6, -7, 6),
            "foot_l": (0.12, 0.04, 0),
            "foot_r": (-0.20, 0.05, 0), "foot_turn_r": (30, 0, 0), "hold_l": (0.33, 0.13, 1.33), "hold_r": (0.31, -0.15, 1.30),
            "aim_l": ((0.45, -0.10, 0.90), (0.1, -1, 0)), "aim_r": ((0.45, 0.10, 0.90), (0.1, 1, 0)), "elbow_l": (-0.2, 1,
            -0.6), "elbow_r": (-0.2, 1, -0.6),
            "grip_l": (25, 28, 5), "grip_r": (25, 45, 10), "brow": (1, 3.4), "jaw": (4,), "blink": (0.25,), "shrug_l": (8, 8),
            "shrug_r": (8, 8)}
    grabbed = add(keys(1.0, [(0, push)], loop=True), lambda p: {
        "hips": np.array((0.030 * wave(p), 0.022 * wave(p, 1, 0.3), 0.012 * wave(p, 2))),
                "chest": np.array((7 * wave(p, 1, 0.1), 4 * wave(p, 2), 3 * wave(p))),
        "hold_l": np.array((0.045 * wave(p, 1, 0.05), 0, 0.02 * wave(p, 2))),
                "hold_r": np.array((0.045 * wave(p, 1, 0.45), 0, 0.02 * wave(p, 2, 0.3))),
        "head": np.array((8 * wave(p, 1, 0.6), 3 * wave(p, 2), 4 * wave(p))), "jaw": np.array((2.5 * wave(p, 2),))})
    hanging = {"hold_l": (0.035, 0.285, 0.925), "aim_l": ((0.08, -0.20, -0.98), (0.98, 0.15, 0.05))}     # as in STAND
    upright = {**STAND, **hanging, "gaze": (0, 0), "grip_l": (24, 28, 12), "shrug_l": (0, 0)}
    # both keep head and chest near his own axis: he often stands right at the furniture (see CLEAR in sim/interact.js)
    low = {"hips": (-0.150, 0, -0.360), "hips_turn": (-10, 14, 0), "spine": (-2, 12, 0), "chest": (-8, 9, 0), "neck": (6, -4, 0),
           "head": (6, 2, 0), "foot_l": (0.14, 0.02, 0), "foot_r": (-0.18, 0.02, 0.050), "foot_turn_r": (10, -36, 36),
           "gaze": (0, 14), "shrug_l": (0, 12), "hold_l": (0.43, 0.07, 0.62), "aim_l": ((0.80, -0.10, -0.58), (0.35, -0.62, 0.70)),
           "elbow_l": (-0.4, 0.8, -0.5), "grip_l": (16, 20, 8)}
    high = {"hips": (-0.045, 0.004, -0.022), "hips_turn": (-12, 3, 0), "spine": (-3, 3, 0), "chest": (-5, 3, 0),
            "neck": (8, -1, 0), "head": (10, 5, 0), "gaze": (0, 10), "shrug_l": (2, 14), "hold_l": (0.47, 0.06, 1.02),
            "aim_l": ((0.94, -0.10, -0.32), (0.10, -0.62, 0.78)), "elbow_l": (-0.5, 0.75, -0.7), "grip_l": (14, 18, 6)}
    fetch = lambda there: keys(0.4667, [(0, upright), (0.20, there), (0.27, {**there, "grip_l": (50, 58, 38)}), (0.4667, upright)])
    down = {"hips": (0.10, 0.02, -0.790), "hips_turn": (12, 84, 6), "spine": (4, 2, 0), "chest": (6, 0, 0), "neck": (20, -6, 0),
            "head": (34, -8, 0)}
    die = keys(2.2, [
        (0, STAND), (0.30, {"hips": (-0.04, 0, -0.10), "spine": (0, 12, 3), "chest": (0, 12, 3), "head": (0, 14, 0),
                "hand_l": (0.26, -0.05, -0.50),
                           "brow": (1, 3), "blink": (0.5,)}),
        (0.85, {"hips": (0.02, 0, -0.455), "hips_turn": (0, 10, 0), "spine": (0, 16, 4), "chest": (0, 14, 3), "neck": (0, 12,
                0), "head": (0, 14, 4),
                "foot_l": (-0.36, 0.02, 0.075), "foot_r": (-0.42, 0.02, 0.075), "foot_turn_l": (4, -62, 55), "foot_turn_r": (4,
                -62, 55),
                "hand_l": (0.34, 0.10, -0.75), "hand_r": (0.16, 0.32, -0.85), "blink": (0.75,), "grip_r": (24, 58, 34)}),
        (1.10, {"hips": (0.05, 0.01, -0.475), "hips_turn": (2, 22, 1), "spine": (0, 18, 3), "hand_l": (0.62, 0.22, -0.55),
                "hand_r": (0.45, 0.35, -0.60)}),
        (1.62, {**down, "foot_l": (-0.82, 0.05, -0.030), "foot_r": (-0.78, 0.05, -0.030), "foot_turn_l": (12, -150, 0),
                "foot_turn_r": (14, -146, 0),
                "knee_l": (0.2, 0.3, -1), "knee_r": (0.2, 0.3, -1), "hand_l": (0.30, 0.55, 0.42), "hand_r": (0.22, 0.62, -0.35),
                "blink": (1,)}),
        (2.2, {**down, "brow": (0, 0), "grip_r": (16, 26, 12), "blink": (1,)})])
    return {"hurt": (hurt, False), "grabbed": (grabbed, True), "pickup": (fetch(low), False), "take": (fetch(high), False),
            "die": (die, False)}


def build(rig, face, hug):
    me = WORLD["player"]
    out = {"idle": (idle(rig), True), **moving(rig, me), **armed(rig), **trouble(rig), "hug": (hug, False)}
    return {k: clip(rig, face, *c) for k, c in out.items()}
