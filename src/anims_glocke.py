"""Herr Glocke's clips. The blow of 1.5 s lands at 0.7 s; he comes round in 1.8 s. "stunned" begins with his fall to one
knee and then lasts as long as the rules keep him down, so it does not loop. See glocke_swing.py for what hangs on him.
"""
import numpy as np

import glocke_swing
from gait import FPS, add, clear_floor, keys, walk, wave
from heads import smooth
from world import WORLD

STAND = {"hips": (0, 0.012, -0.008), "hips_turn": (0, 4, -2), "spine": (0, 10, 3), "chest": (0, 12, 3), "neck": (0, 6, 0),
         "head": (3, -12, 5), "foot_l": (0.08, -0.005, 0), "foot_r": (-0.07, 0.0, 0), "foot_turn_l": (16, 0, 0),
         "foot_turn_r": (24, 0, 0), "hand_l": (0.24, 0.36, -0.86), "hand_r": (0.16, 0.34, -0.88), "shrug_l": (3, 10),
         "shrug_r": (-5, 6), "elbow_l": (-0.5, 1, -0.1), "elbow_r": (-0.6, 1, -0.2), "wrist_l": (16, 0, 0), "wrist_r": (6, 0, 0),
         "grip_l": (26, 32, 16), "grip_r": (62, 70, 48)}
KNEEL = {"hips": (-0.08, 0.01, -0.415), "hips_turn": (0, 12, -4), "spine": (0, 18, 6), "chest": (0, 17, 6), "neck": (0, 8, 0),
         "head": (5, 10, 9), "foot_l": (0.24, 0.03, 0), "foot_turn_l": (14, 0, 0), "foot_r": (-0.44, 0.02, 0.055),
         "foot_turn_r": (12, -58, 48), "knee_r": (1, 0.25, -0.5), "hand_l": (0.72, 0.06, -0.42), "elbow_l": (0.0, 1, 0.2),
         "hand_r": (0.30, 0.42, -0.84), "wrist_l": (30, 0, 0), "grip_l": (16, 20, 8), "shrug_l": (8, 14), "shrug_r": (-8, 10)}


def idle():
    """Breath like a bellows. The bell turns after what he hears, and stays there a moment too long."""
    def breathe(p):
        return {"chest": np.array((0, -2.2 * wave(p), 0)), "shrug_l": np.array((3.5 * wave(p), 0)), "shrug_r": np.array((3 * wave(p, 1, -0.03), 0)),
                "spine": np.array((0, 0.8 * wave(p, 1, 0.1), 0.8 * wave(p))), "hips": np.array((0, 0.007 * wave(p), 0.004 * wave(p))),
                "hand_l": np.array((0.012 * wave(p, 1, 0.3), 0, 0.01 * wave(p)))}
    look = keys(4.0, [(0, STAND), (0.9, {"head": (3, -12, 5)}), (1.25, {"head": (-20, -9, -6), "neck": (-10, 6, 0)}),
                      (2.45, {"head": (-20, -8, -7), "neck": (-10, 6, 0)}), (2.75, {"head": (13, -11, 13), "neck": (8, 6, 2)}),
                      (3.35, {"head": (13, -11, 13), "neck": (8, 6, 2)})], loop=True)
    return add(look, breathe)


def stride(rig):
    g = dict(duty=0.66, strike=14, push=26, lift=0.070, bob=0.030, sway=0.052, yaw=10, counter=9, roll=6, lean=19, height=-0.050,
             swing=0.17, fold=0.05, width=-0.010, toes_out=15, dip=0.085, tip=4)

    def heavy(p):                                             # each foot lands with his whole weight
        thud = sum(np.exp(-(((p - t) % 1) / 0.060)) for t in (0.02, 0.52))
        return {"head": np.array((0, 7 * thud - 5, 4 * wave(p, 1, 0.25) + 3)), "spine": np.array((0, 3.5 * thud, 2)),
                "chest": np.array((0, 1.5 * thud, 2)), "hips": np.array((0, 0, -0.014 * thud)),
                "hand_l": np.array((0.04, 0.20, 0.05)), "hand_r": np.array((0.02, 0.20, 0.06)),
                "elbow_l": np.array((0.2, 0.4, 0)), "elbow_r": np.array((0.2, 0.4, 0)),
                "grip_l": np.array((8, 10, 8)), "grip_r": np.array((40, 44, 38)), "shrug_l": np.array((3 - 6 * thud, 10)),
                "shrug_r": np.array((-3 - 6 * thud, 6))}
    speed = WORLD["stalker"]["walk"]
    return walk(rig, speed, 1.1667, g, heavy), speed


def swing():
    return keys(1.5, [
        (0, STAND),
        (0.42, {"hips": (-0.06, 0, -0.07), "hips_turn": (-32, 4, 0), "spine": (-16, 0, 0), "chest": (-24, -4, 4), "neck": (16, 4, 0),
                "head": (26, -4, 0), "hand_r": (-0.42, 0.72, 0.42), "elbow_r": (-0.4, 0.8, -0.4), "hand_l": (0.62, 0.20, -0.30),
                "foot_l": (0.20, 0.0, 0.02), "shrug_r": (12, -8)}),
        (0.55, {"hand_r": (-0.40, 0.76, 0.48), "chest": (-27, -4, 4), "foot_l": (0.30, 0.0, 0)}),
        (0.70, {"hips": (0.08, 0, -0.11), "hips_turn": (6, 9, 0), "spine": (10, 9, 0), "chest": (14, 10, -3), "neck": (-4, 2, 0),
                "head": (-8, -10, 0), "hand_r": (0.84, 0.30, -0.10), "elbow_r": (-0.2, 1, 0), "hand_l": (0.10, 0.52, -0.55),
                "shrug_r": (0, 24)}),
        (0.86, {"hips_turn": (20, 11, 0), "spine": (18, 12, 0), "chest": (28, 13, -5), "neck": (-14, 0, 0), "head": (-22, -10, 0),
                "hand_r": (0.60, -0.42, -0.42), "hand_l": (-0.18, 0.60, -0.55), "hips": (0.09, 0, -0.13)}),
        (1.12, {"hips_turn": (17, 10, 0), "chest": (24, 13, -4), "hand_r": (0.42, -0.36, -0.62), "head": (-18, -10, 0)}),
        (1.5, STAND)])


def stunned(seconds):
    """The bell is struck, the knee gives way, and he hangs there while the bell hums itself out."""
    poses = keys(seconds, [
        (0, STAND),
        (0.13, {"hips": (-0.05, 0, -0.05), "spine": (6, -5, -4), "chest": (8, -10, -4), "neck": (4, -6, 0), "head": (8, -26, -10),
                "hand_l": (0.62, 0.34, 0.10), "hand_r": (-0.05, 0.55, -0.70), "shrug_l": (14, 10)}),
        (0.36, {"hips": (-0.03, 0.03, -0.17), "hips_turn": (0, 10, -6), "spine": (0, 12, 8), "chest": (0, 10, 8), "head": (0, 2, 14),
                "foot_l": (0.20, 0.03, 0.02), "foot_r": (-0.30, 0.02, 0.06), "foot_turn_r": (14, -30, 28), "hand_l": (0.72, 0.20, -0.20)}),
        (0.60, {**KNEEL, "hips": (-0.07, 0.01, -0.425), "spine": (0, 25, 7), "chest": (0, 24, 7), "neck": (0, 14, 0), "head": (2, 24, 6)}),
        (0.82, {"hips": (-0.08, 0.01, -0.405), "spine": (0, 14, 5), "chest": (0, 13, 5), "neck": (0, 5, 0), "head": (6, 2, 12)}),
        (1.10, KNEEL), (seconds, KNEEL)])

    def hum(p):
        t = p * seconds
        on = smooth(0.8, 1.8, t) * smooth(seconds, seconds - 1.0, t)
        deep = on * (0.45 + 0.55 * np.exp(-t / 7.0))          # slower and smaller, never quite still
        a = 2 * np.pi * t / 4.0
        twitch = on * sum(np.exp(-((t - k) / 0.07) ** 2) for k in (6.1, 11.7, 12.0, 17.4, 21.8, 22.1))
        return {"head": np.array((7 * deep * np.sin(a) + 7 * twitch, 4 * deep * np.sin(2 * a), 8 * deep * np.sin(a + 1.6))),
                "chest": np.array((2 * deep * np.sin(a), 2.6 * on * np.sin(a * 1.25 + 1.2), 0)),
                "hips": np.array((0.006 * np.sin(a + 1.9), 0.014 * np.sin(a), 0)) * deep,
                "spine": np.array((0, 1.5 * on * np.sin(a * 1.25 + 0.6), 0)), "grip_l": np.array((14, 14, 6)) * twitch}
    return add(poses, hum)


def recover():
    return keys(1.8, [
        (0, KNEEL), (0.35, {"head": (0, -18, 0), "neck": (0, -6, 0), "chest": (0, 8, 0)}), (0.60, {"head": (14, -14, 0)}),
        (0.75, {"head": (-14, -14, 0)}),
        (0.95, {"head": (0, -8, 0), "hips": (0.02, 0, -0.34), "spine": (0, 24, 0), "chest": (0, 14, 0), "hand_l": (0.58, 0.10, -0.55)}),
        (1.30, {"hips": (0.04, 0.02, -0.15), "spine": (0, 18, 0), "foot_r": (-0.25, 0.02, 0.05), "foot_turn_r": (20, -30, 30),
                "foot_l": (0.12, 0.0, 0)}),
        (1.8, {**STAND, "knee_r": (1, 0.1, 0)})])


def build(_name, rig):
    """Each clip with the drops that fall while it runs: enough for one every 1.2 to 1.5 s, and whole numbers for loops."""
    steps, speed = stride(rig)
    down = float(WORLD["stalker"]["stunSeconds"])
    out = {}
    for name, poses, loop, drops in (("idle", idle(), True, 3), ("walk", steps, True, 1), ("swing", swing(), False, 1),
                                     ("stunned", stunned(down), False, down / 1.5), ("recover", recover(), False, 1)):
        frames = glocke_swing.hang(rig, [clear_floor(rig, None, p) for p in poses], loop, drops)
        out[name] = {"fps": FPS, "loop": loop, "frames": frames}
    out["walk"]["speed"] = speed
    out["stunned"].update(fps=FPS // 2, frames=out["stunned"]["frames"][::2])                # half the frames: 25 s are long
    return out
