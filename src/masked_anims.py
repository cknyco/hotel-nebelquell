"""Clips of the guilty one. Nothing about this guest is hurried or bent: it stands as still as furniture, glides without a
step, offers a hand for the dance, falls like a board and gets up again without using its hands.

Lengths follow the rules, as in anims_steeped.py: lunge 0.95 s, bite 2.7 s, hit 0.6 s, fall 1.1 s, rise 1.9 s.
"""
import numpy as np

from gait import add, clear_floor, clip, keys, wave
from rig import Rig
from world import WORLD

FOLDED = {"hand_l": (0.44, -0.22, -0.60), "hand_r": (0.48, -0.20, -0.66), "elbow_l": (-0.5, 1, -0.3), "elbow_r": (-0.5, 1, -0.3),
          "wrist_l": (20, 0, 0), "wrist_r": (20, 0, 0), "grip_l": (14, 20, 10), "grip_r": (14, 20, 10)}
STAND = {"hips": (0, 0, -0.004), "hips_turn": (0, 0, 0), "spine": (0, -2, 0), "chest": (0, -2, 0), "neck": (0, 3, 0), "head": (0, 3, 0),
         "foot_l": (0.02, -0.03, 0), "foot_r": (-0.01, -0.03, 0), "foot_turn_l": (8, 0, 0), "foot_turn_r": (8, 0, 0),
         "shrug_l": (-4, 2), "shrug_r": (-4, 2), **FOLDED}


def idle():
    """Seven seconds in which only the head moves, once, too quickly; then it stays like that for too long."""
    aside = {"neck": (6, 3, 5), "head": (9, 4, 15)}
    return keys(7.0, [(0, STAND), (2.2, STAND), (2.36, aside), (2.42, {"head": (9, 4, 13)}), (4.1, {"grip_r": (14, 20, 10)}),
                      (4.18, {"grip_r": (-6, 20, 10)}), (4.34, {"grip_r": (14, 20, 10)}), (5.3, {"neck": (6, 3, 5), "head": (9, 4, 13)}), (6.4, STAND)], loop=True)


def glide():
    """The right hand is held out, palm up. Under the hem the shoes take steps that are too small to be seen; the cloak trails."""
    ask = {**STAND, "hips": (0.03, 0, 0.004), "hips_turn": (0, 5, 0), "spine": (0, 1, 0), "chest": (0, 0, 0), "neck": (0, -1, 0), "head": (0, 0, 7),
           "hold_r": (0.62, -0.19, 1.27), "aim_r": ((0.97, 0.10, 0.10), (0.05, -0.98, 0.10)), "elbow_r": (-0.4, 0.7, -0.7), "grip_r": (4, 8, 4),
           "foot_l": (-0.12, -0.03, 0.005), "foot_r": (-0.12, -0.03, 0.005), "foot_turn_l": (5, -18, 14), "foot_turn_r": (5, -18, 14)}

    def drift(p):
        step = lambda late: np.array((0.055 * wave(p, 3, late), 0, 0.012 * max(0.0, wave(p, 3, late + 0.25))))
        return {"foot_l": step(0), "foot_r": step(0.5), "hips": np.array((0, 0.010 * wave(p), 0)), "hips_turn": np.array((2 * wave(p, 3), 0, 1.2 * wave(p, 1, 0.1))),
                "chest": np.array((-2 * wave(p, 3), 0, -1.2 * wave(p, 1, 0.1))), "hold_r": np.array((0, 0.012 * wave(p, 1, 0.2), 0.008 * wave(p, 1, 0.4)))}
    return add(keys(1.2, [(0, ask)], loop=True), drift), ask


def attack(ask):
    """Both arms open, the cloak with them; then it takes hold as for a waltz and lowers the mask to his face, twice."""
    hands = lambda x, wide, z, way, thumb=(0.2, 0.75): {
        "hold_l": (x, wide, z), "hold_r": (x + 0.02, -wide, z - 0.05), "aim_l": ((way[0], -way[1], way[2]), (thumb[0], -0.35, thumb[1])),
        "aim_r": ((way[0], way[1], way[2]), (thumb[0], 0.35, thumb[1]))}
    open_ = {**hands(0.20, 0.66, 1.52, (0.45, -0.80, 0.25)), "grip_l": (2, 6, 0), "grip_r": (2, 6, 0), "shrug_l": (6, -10), "shrug_r": (6, -10)}
    lunge = keys(0.9667, [
        (0, {**ask, **hands(0.40, 0.20, 1.20, (0.90, 0.10, 0.10))}),
        (0.30, {**open_, "hips": (-0.05, 0, 0.004), "hips_turn": (0, 0, 0), "spine": (0, -6, 0), "chest": (0, -8, 0), "neck": (0, 2, 0), "head": (0, -4, 14)}),
        (0.38, {**open_, "hips": (-0.05, 0, 0.004)}),
        (0.62, {**hands(0.60, 0.30, 1.47, (0.90, 0.25, 0.10)), "hips": (0.07, 0, -0.03), "hips_turn": (0, 10, 0), "spine": (0, 8, 0), "chest": (0, 8, 0),
                "neck": (0, -4, 0), "head": (0, -6, 6), "foot_l": (-0.14, -0.03, 0.03), "foot_r": (-0.26, -0.03, 0.05), "foot_turn_r": (5, -34, 30)}),
        (0.9667, {**hands(0.60, 0.20, 1.42, (0.85, 0.35, 0.05)), "hips": (0.05, 0, -0.02), "hips_turn": (0, 6, 0), "foot_l": (0.05, -0.03, 0),
                  "foot_r": (-0.10, -0.03, 0.01), "foot_turn_l": (8, 0, 0), "foot_turn_r": (8, -8, 6)})])
    hold = {**STAND, **hands(0.60, 0.20, 1.41, (0.80, 0.42, -0.10)), "hips": (0.02, 0, -0.012), "hips_turn": (0, 3, 0), "spine": (0, 3, 0), "chest": (0, 3, 0),
            "neck": (0, 4, 0), "head": (0, 6, 4), "grip_l": (24, 30, 16), "grip_r": (24, 30, 16), "foot_l": (0.08, -0.02, 0), "foot_r": (-0.10, -0.02, 0)}
    rear = {"spine": (0, -3, 0), "chest": (0, -4, 0), "neck": (0, 2, 0), "head": (0, 2, 13), "hips": (0.0, 0, -0.004)}
    near = {"spine": (0, 14, 0), "chest": (0, 14, 0), "neck": (0, 13, 0), "head": (0, 5, 17), "hips": (0.075, 0, -0.03)}
    bite = keys(2.7, [(0, hold), (0.62, rear), (0.84, rear), (1.02, near), (1.55, {**near, "head": (0, 5, 9)}), (1.90, rear), (2.06, rear), (2.22, near), (2.45, near), (2.7, hold)])
    turn_ = lambda p: {"hips_turn": np.array((3 * wave(p, 2), 0, 0)), "hold_l": np.array((0, 0, 0.006 * wave(p, 4))), "hold_r": np.array((0, 0, 0.006 * wave(p, 4, 0.5)))}
    hit = keys(0.6, [(0, STAND), (0.07, {"hips": (-0.055, 0, -0.012), "spine": (-9, -7, -5), "chest": (-14, -9, -6), "neck": (-6, -8, 0), "head": (-20, -14, -16),
                                        "hand_l": (0.30, 0.55, -0.40), "hand_r": (0.40, 0.25, -0.62), "foot_r": (-0.13, -0.03, 0)}),
                     (0.24, {"head": (-20, -10, -14), "chest": (-10, -4, -4)}), (0.34, {"head": (4, 4, 6), "neck": (0, 3, 0)}), (0.6, STAND)])
    return {"lunge": (lunge, False), "bite": (add(bite, turn_), False), "hit": (hit, False)}


def leaning(degrees):
    """The whole figure as stiff as a board, tilted backwards: 0 stands, 90 lies on its back."""
    a = np.radians(degrees)
    return {"hips": (-0.03 * np.sin(a), 0, 0.95 * np.cos(a) + 0.150 * np.sin(a) - 0.95), "hips_turn": (0, -degrees, 0),
            "foot_l": (0.02 * np.cos(a) + 0.84 * np.sin(a), -0.03, 0), "foot_r": (-0.01 * np.cos(a) + 0.83 * np.sin(a), -0.03, 0),
            "foot_turn_l": (8, 0.80 * degrees, 0), "foot_turn_r": (8, 0.80 * degrees, 0), "knee_l": (np.cos(a), 0.1, np.sin(a)), "knee_r": (np.cos(a), 0.1, np.sin(a))}


def ground():
    board = {**STAND, "spine": (0, 0, 0), "chest": (0, 0, 0), "neck": (0, 2, 0), "head": (0, 2, 0), "hand_l": (0.36, -0.26, -0.44), "hand_r": (0.40, -0.24, -0.52)}
    at = lambda t, degrees, **more: (t, {**board, **leaning(degrees), **more})
    fall = keys(1.1, [(0, {**STAND, **leaning(0)}), at(0.12, 2, head=(-6, -10, -8)), at(0.34, 4, head=(0, 0, 0)), at(0.50, 14), at(0.64, 34), at(0.76, 62),
                      at(0.86, 90), at(0.93, 86.5), at(1.00, 90), at(1.1, 90)])
    rise = keys(1.9, [at(0, 90), at(0.45, 90, neck=(0, 14, 0), head=(0, 16, 0)), at(0.70, 88, neck=(0, 14, 0), head=(0, 16, 0)), at(0.95, 66, neck=(0, 10, 0), head=(0, 12, 0)),
                      at(1.20, 34), at(1.42, 9), at(1.52, -2), at(1.62, 1), (1.9, {**STAND, **leaning(0)})])
    return {"fall": (fall, False), "down": (keys(0.0334, [at(0, 90)]), False), "rise": (rise, False)}


def carried(rig):
    """Over Herr Glocke's left shoulder while he walks, mask and arms down his back. The origin is at his feet, not here."""
    import anims_glocke
    import glocke
    his, s = Rig(glocke.FRAME, 1.62, 1.10), rig.scale
    out = []
    steps = anims_glocke.stride(his)[0]
    for i, pose in enumerate(steps):
        p, (R, P) = i / len(steps), clear_floor(his, None, pose)
        x, y, z = P[his.names.index("clav_l")] * 0.45 + P[his.names.index("arm_l")] * 0.55
        late = lambda size, shift: size * wave(p, 2, shift)
        out.append({
            "root": ((x - 0.03) / s, (y + 0.13) / s, 180), "hips": (0, 0, (z + 0.225) / s - 0.95), "hips_turn": (0, 92 + late(1.5, 0.1), 0),
            "spine": (0, 27, 0), "chest": (0, 27 + late(1.5, 0.0), 0), "neck": (0, 12, 0), "head": (4, 6 + late(4, -0.1), 3), "shrug_l": (6, 14), "shrug_r": (6, 14),
            "foot_l": (-0.33 - late(0.02, -0.1), -0.03, (z - 0.70) / s - 0.085), "foot_r": (-0.29 - late(0.02, 0.0), -0.03, (z - 0.74) / s - 0.085),
            "foot_turn_l": (6, -52, 10), "foot_turn_r": (6, -58, 10), "knee_l": (1, 0.1, -0.3), "knee_r": (1, 0.1, -0.3),
            "hold_l": (x - 0.56 + late(0.03, -0.15), y - 0.01, z - 0.86), "hold_r": (x - 0.52 + late(0.03, -0.1), y + 0.29, z - 0.90),
            "aim_l": ((0.05, 0.0, -1), (0.9, 0.4, 0)), "aim_r": ((0.05, 0.0, -1), (0.9, -0.4, 0)), "grip_l": (18, 24, 12), "grip_r": (18, 24, 12)})
    return out


def build(rig):
    speed = WORLD["enemyTypes"]["guilty"]["walk"]
    glide_, ask = glide()
    moves = {"idle": (idle(), True), "shamble": (glide_, True, speed), **attack(ask), **ground(), "carried": (carried(rig), True)}
    # what lies or is carried has no feet on the floor
    return {name: clip(rig, None, *move) for name, move in moves.items()}
