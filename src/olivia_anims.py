"""Olivia's clips. She stands, trots and sits by where her paws are, so nothing slides; ears and tag swing by themselves."""
import numpy as np

from gait import add, keys, wave
from heads import smooth
from olivia_pose import REST, chest_at, hang, solve

STROLL, TROT = 0.65, 2.1                 # metres per second; Jhon walks 1.6


def played(seconds, marks, base=None, loop=True):
    """Poses at 30 per second between marks, on top of a base pose."""
    return [{**REST, **(base or {}), **p} for p in keys(seconds, marks, loop)]


def blinks(poses, times, fps=30, base=0.0):
    """Short blinks at the given seconds."""
    n = len(poses)
    for i, p in enumerate(poses):
        shut = max([np.exp(-(((i / fps - t + n / fps / 2) % (n / fps) - n / fps / 2) / 0.055) ** 2) for t in times] + [0])
        p["blink"] = np.array((max(base, p["blink"][0], shut),))
    return poses


def breathing(seconds, breaths, deep=1.0):
    """Chest and flanks go up and down a little."""
    return lambda p: {"hips": np.array((0, 0, 0.0009 * deep * wave(p, breaths))), "back": np.array((0, -1.3 * deep * wave(p, breaths), 0)),
                      "neck": np.array((0, 1.0 * deep * wave(p, breaths, -0.05), 0))}


def wagging(turns, wide, up, whip=0.45, lag=0.11):
    """The tail swings; every joint a little later than the one before."""
    return lambda p: {"tail": np.array((wide * wave(p, turns), up)), "curl": np.array((wide * whip * wave(p, turns, -lag), 0))}


def clip(rig, poses, loop=True, fps=30, speed=None):
    ears = hang(rig, poses, fps, loop)
    out = {"fps": fps, "loop": loop, "frames": [solve(rig, p, e) for p, e in zip(poses, ears)]}
    if speed:
        out["speed"] = speed
    return out


def idle(rig):
    """She stands, breathes, looks about, tilts her head and pricks up her ears."""
    poses = played(8.0, [
        (0.0, {"neck": (0, -4, 0), "head": (0, 2, 0), "gaze": (0, 0), "hips": (0, 0, 0), "chest": (0, 0, 0), "ear_l": (0, 0), "ear_r": (0, 0)}),
        (1.0, {"neck": (0, -4, 0), "head": (0, 2, 0), "gaze": (6, 0)}),
        (1.5, {"neck": (30, -7, 0), "head": (20, 1, 0), "gaze": (0, 0), "hips": (0, -0.004, 0), "chest": (4, 0, 0), "ear_l": (-6, 5), "ear_r": (-6, 5)}),
        (2.3, {"neck": (31, -7, 0), "head": (20, 1, 0)}),
        (2.7, {"neck": (28, -9, 6), "head": (18, -2, 15), "ear_l": (-10, 8), "ear_r": (-10, 8)}),
        (3.7, {"neck": (28, -9, 6), "head": (18, -2, 16), "gaze": (0, 0)}),
        (3.9, {"gaze": (-12, 2)}),
        (4.4, {"neck": (-24, -2, 0), "head": (-24, 6, 0), "gaze": (0, 0), "hips": (0, 0.004, 0), "chest": (-4, 0, 0), "ear_l": (0, 0), "ear_r": (0, 0)}),
        (5.6, {"neck": (-26, -1, 0), "head": (-26, 9, 0), "ear_l": (0, 0), "ear_r": (0, 0)}),
        (6.2, {"neck": (-4, -14, -2), "head": (-6, -8, -6), "ear_l": (-8, 6), "ear_r": (-8, 6)}),
        (7.2, {"neck": (0, -13, -2), "head": (0, -7, -5), "hips": (0, 0, 0), "chest": (0, 0, 0)}),
    ])
    add(poses, breathing(8.0, 5))

    def tail(p):
        t = 8 * p
        glad = smooth(2.5, 3.0, t) * smooth(4.2, 3.7, t) + smooth(5.9, 6.4, t) * smooth(8.0, 7.3, t)
        return {"tail": np.array((22 * glad * wave(p, 24) + 4 * wave(p, 2), 8 + 14 * glad)), "curl": np.array((10 * glad * wave(p, 24, -0.12), 2)),
                "ear_r": np.array((0, 16 * np.exp(-((t - 5.0) / 0.07) ** 2) + 12 * np.exp(-((t - 5.22) / 0.06) ** 2)))}      # an ear twitches
    return clip(rig, blinks(add(poses, tail), (0.9, 1.35, 3.85, 5.95, 7.4)))


def seated(rig, **more):
    """Front paws where they stand, rump on the floor, hind feet flat beside it."""
    pose = {"hips": (0, 0, -0.081), "back": (0, 40, 0), "chest": (0, -6, 0), "neck": (0, -20, 0), "head": (0, 14, 0), "shoulder": (0.004, -0.019),
            "paw_hl": (0.122, 0.024, 0), "paw_hr": (0.122, 0.024, 0), "roll_hl": (16, -82), "roll_hr": (16, -82), "knee_l": (0.7, 0.55, 0.5), "knee_r": (0.7, 0.55, 0.5),
            "roll_fl": (6, 0), "roll_fr": (6, 0), "tail": (0, 46), "curl": (0, 0), **more}
    return chest_at(rig, pose, -0.010, 0.027)


def sit(rig):
    """She sits and looks up, calm and patient."""
    base = seated(rig)
    poses = played(6.0, [
        (0.0, {"neck": (0, -22, 0), "head": (0, 8, 0), "ear_l": (0, 0), "ear_r": (0, 0)}),
        (1.6, {"neck": (0, -22, 0), "head": (0, 8, 0)}),
        (2.1, {"neck": (12, -24, 0), "head": (12, 6, 13), "ear_l": (-8, 7), "ear_r": (-8, 7)}),
        (3.4, {"neck": (12, -24, 0), "head": (12, 6, 14)}),
        (3.9, {"neck": (-14, -20, 0), "head": (-12, 12, 0), "ear_l": (0, 0), "ear_r": (0, 0)}),
        (5.1, {"neck": (-15, -20, 0), "head": (-13, 12, 0)}),
    ], base)
    add(poses, breathing(6.0, 4))
    add(poses, lambda p: {"tail": np.array((16 * wave(p, 3), 0)), "curl": np.array((7 * wave(p, 3, -0.12), 0))})
    return clip(rig, blinks(poses, (0.8, 2.0, 3.8, 5.4)))


def wag(rig):
    """She sits and is so glad that her whole back part swings."""
    base = seated(rig, neck=(0, -26, 0), head=(0, 4, 0))
    turns = 7

    def glad(p):
        a, b = wave(p, turns), wave(p, turns, -0.10)
        return {"hips": np.array((0, 0.013 * a, 0.0012 * np.abs(b))), "hips_turn": np.array((-9.0 * a, 0, 5.0 * a)), "back": np.array((13.0 * a, 0, -6.0 * a)),
                "chest": np.array((-2.5 * a, 0, 0)), "neck": np.array((-1.5 * a, 1.5 * wave(p, 2 * turns), 0)), "head": np.array((3.0 * wave(p, 1), 0, 9.0 * wave(p, 1))),
                "tail": np.array((46 * b, 16)), "curl": np.array((17 * wave(p, turns, -0.24), 1)),
                "jaw": np.array((11 + 2.5 * wave(p, 2 * turns),)), "tongue": np.array((0.55 + 0.12 * wave(p, 2 * turns, 0.2),)),
                "ear_l": np.array((6, 3)), "ear_r": np.array((6, 3))}
    return clip(rig, blinks(add(played(2.0, [(0, {"gaze": (0, -3)})], base), glad), (1.1,)))


def step(s, travel, duty, lead, lift, push, fold):
    """One paw over a cycle s = 0..1: x, z and how far the heel is up. While it stands it moves back exactly with the floor."""
    if s < duty:
        u = s / duty
        return lead + travel * duty * (0.5 - u), 0.0, push * smooth(0.45, 1.0, u) ** 1.4
    w = (s - duty) / (1 - duty)
    a, b, m = lead - travel * duty / 2, lead + travel * duty / 2, -travel * (1 - duty) * 0.8
    h = np.array((2 * w ** 3 - 3 * w ** 2 + 1, w ** 3 - 2 * w ** 2 + w, 3 * w ** 2 - 2 * w ** 3, w ** 3 - w ** 2))
    return h @ (a, m, b, m), lift * np.sin(np.pi * w ** 0.80), np.interp(w, (0, 0.30, 0.72, 0.92, 1), (push, fold, fold * 0.35, 0, 0))


def paws(p, speed, seconds, phases, fore, rear):
    out = {}
    for leg, at in phases.items():
        g = fore if leg[0] == "f" else rear
        x, z, heel = step((p - at) % 1, speed * seconds, **{k: v for k, v in g.items() if k != "narrow"})
        out["paw_" + leg] = np.array((x, -g.get("narrow", 0), z))
        out["roll_" + leg] = np.array((3, heel))
    return out


def flap(p, times, at, back, out):
    """An ear thrown up by every bound: these steps are too quick for hang() to lift it much."""
    up = 0.5 + 0.5 * np.cos(2 * np.pi * (times * p - at))
    return np.array((back * up, out * up * up))


def trot(rig, scale):
    """Fast short steps, one front paw with the hind paw across; back level, head high, ears bouncing."""
    fps, n = 60, 14
    seconds, speed = n / fps, TROT / scale
    phases = {"fl": 0.0, "hr": 0.03, "fr": 0.5, "hl": 0.53}
    fore = dict(duty=0.40, lead=0.004, lift=0.020, push=34, fold=74, narrow=0.008)
    rear = dict(duty=0.40, lead=0.010, lift=0.014, push=32, fold=40, narrow=0.008)
    poses = []
    for i in range(n):
        p = i / n
        bounce = np.cos(4 * np.pi * (p - 0.20))
        side = np.cos(2 * np.pi * (p - 0.20))
        poses.append({**REST, **paws(p, speed, seconds, phases, fore, rear),
                      "hips": np.array((0, 0.004 * side, -0.013 - 0.0065 * bounce)), "hips_turn": np.array((3.5 * side, -1.0 + 0.8 * bounce, 2.5 * side)),
                      "back": np.array((-6.5 * side, 1.5 * bounce, -4.5 * side)), "neck": np.array((1.5 * side, -8 - 2.0 * bounce, 1.0 * side)),
                      "head": np.array((1.5 * side, 7 + 1.5 * np.cos(4 * np.pi * (p - 0.30)), 1.0 * side)),
                      "tail": np.array((11 * side, 26 + 3 * bounce)), "curl": np.array((6 * np.cos(2 * np.pi * (p - 0.32)), 5)),
                      "jaw": np.array((5.0,)), "tongue": np.array((0.15,)), "ear_l": flap(p, 2, 0.10, 14, 22), "ear_r": flap(p, 2, 0.14, 14, 22)})
    return clip(rig, poses, fps=fps, speed=speed)


def stroll(rig, scale):
    """The lady of the house takes a turn: one short leg after the other, head and tail high, and nothing here is worth a second look."""
    fps, n = 60, 26
    seconds, speed = n / fps, STROLL / scale
    phases = {"hl": 0.0, "fl": 0.22, "hr": 0.5, "fr": 0.72}
    fore = dict(duty=0.60, lead=0.006, lift=0.022, push=30, fold=70, narrow=0.010)
    rear = dict(duty=0.62, lead=0.004, lift=0.014, push=28, fold=36, narrow=0.008)
    poses = []
    for i in range(n * 4):                                    # four strides, so that the head has time to be bored to either side
        p, q = i / n % 1, i / (4 * n)
        side, bob = np.cos(2 * np.pi * (p - 0.30)), np.cos(4 * np.pi * (p - 0.12))
        poses.append({**REST, **paws(p, speed, seconds, phases, fore, rear),
                      "hips": np.array((0, 0.007 * side, -0.010 - 0.0025 * bob)), "hips_turn": np.array((6.0 * side, -1.5, 5.0 * side)),
                      "back": np.array((-11.0 * side, 0.6 * bob, -7.0 * side)), "chest": np.array((2.0 * side, -2.0, 1.5 * side)),
                      "neck": np.array((2.0 * side + 5 * wave(q), -24 + 1.2 * bob, 0)), "head": np.array((1.5 * side + 6 * wave(q, 1, -0.06), 13 + 1.0 * np.cos(4 * np.pi * (p - 0.2)), 2.0 * side)),
                      "tail": np.array((9 * side, 44 + 2 * bob)), "curl": np.array((6 * np.cos(2 * np.pi * (p - 0.42)), 9)), "blink": np.array((0.22,))})
    return clip(rig, blinks(poses, (0.9,), fps=fps, base=0.22), fps=fps, speed=speed)


def look_back(rig):
    """She has stopped, one front paw in the air, and looks over her left shoulder: are you coming?"""
    base = {"back": (26, 0, 0), "hips_turn": (-4, 0, 0), "neck": (86, -8, 0), "head": (38, 2, 0), "paw_fr": (-0.010, -0.004, 0.024), "roll_fr": (0, 62),
            "hips": (0, 0.004, -0.002), "chest": (0, 0, -3), "ear_l": (-5, 5), "ear_r": (-5, 5), "gaze": (6, 0)}
    poses = played(4.0, [
        (0.0, {"neck": (86, -8, 0), "head": (38, 2, 0), "paw_fr": (-0.010, -0.004, 0.024)}),
        (1.2, {"neck": (88, -9, 0), "head": (38, 1, 0), "paw_fr": (-0.008, -0.004, 0.028)}),
        (1.6, {"neck": (84, -12, 0), "head": (36, -2, 14), "ear_l": (-10, 8), "ear_r": (-10, 8)}),
        (2.9, {"neck": (84, -12, 0), "head": (36, -2, 15), "paw_fr": (-0.012, -0.004, 0.022)}),
        (3.3, {"neck": (87, -8, 0), "head": (38, 2, 2), "ear_l": (-5, 5), "ear_r": (-5, 5)}),
    ], base)
    add(poses, breathing(4.0, 3))
    add(poses, lambda p: {"tail": np.array((-8 + 26 * wave(p, 10), 24)), "curl": np.array((11 * wave(p, 10, -0.12), 3))})
    return clip(rig, blinks(poses, (0.7, 2.2)))


# She lies rolled up on the bed. Whatever happens there happens in this one place: body and paws stay, only head, ears and tail move, so she can
# pass from any of these clips to any other. Awake she stretches her neck out to whoever stands beside the bed and looks up at him. The origin
# is under her raised head and +x is where she looks then, so pos and yaw say where his hand goes and where he stands.
CURLED = {"root": (-0.060, 0.114, -103), "hips": (0.060, -0.075, -0.092), "hips_turn": (-70, 0, 10), "back": (140, 2, 0), "chest": (0, 2, -6), "neck": (70, 74, 0), "head": (34, -62, -14),
          "carried_f": (1,), "carried_h": (1,), "paw_fl": (-0.012, -0.024, 0), "paw_fr": (-0.026, -0.012, 0), "roll_fl": (-24, 0), "roll_fr": (10, 0),
          "paw_hl": (0.112, -0.004, 0), "paw_hr": (0.100, -0.020, 0), "roll_hl": (0, -80), "roll_hr": (-12, -80), "knee_l": (0.6, 0.6, 0.6), "knee_r": (1, 0.15, 0.5),
          "tail": (-62, -4), "curl": (-30, 0), "ear_l": (0, 6), "ear_r": (0, 6)}
AWAKE = {**CURLED, "chest": (0, -7, 0), "neck": (24, 22, 0), "head": (8, -36, 0), "ear_l": (0, 2), "ear_r": (0, 2)}


def settle(rig, down):
    """down: she turns round on the spot, as dogs do, and lets herself sink into the ring that she sleeps in. Otherwise she gets up out of it."""
    stand = {k: REST[k] for k in CURLED} | {"neck": (0, -8, 0), "head": (0, 2, 0), "carried_f": (1,), "carried_h": (1,), "blink": (0,), "tail": (0, 14)}
    round_ = {**stand, "root": (-0.030, 0.050, -70), "hips": (0.010, -0.020, -0.004), "hips_turn": (-34, 0, 4), "back": (66, 4, 0), "neck": (40, 30, 0), "head": (16, -14, 0)}
    turned = {**round_, "root": (-0.060, 0.110, -103), "hips": (0.030, -0.045, -0.026), "hips_turn": (-54, 0, 6), "back": (108, 4, 0), "neck": (50, 40, 0), "head": (20, -26, 0), "tail": (-30, 8)}
    ring = {**CURLED, "blink": (0.55,)}
    marks = [(0.0, stand), (0.75, round_), (1.25, turned), (1.75, {**ring, "neck": (46, 40, 0), "head": (18, -40, 0)}), (2.2, ring)] if down else \
        [(0.0, ring), (0.45, {**ring, "neck": (40, 6, 0), "head": (14, -18, 0), "blink": (0.1,)}), (0.85, {**turned, "blink": (0,)}), (1.2, round_), (1.6, stand)]
    seconds, away = marks[-1][0], (0.05, 1.45) if down else (0.6, 1.5)

    def paces(p):
        t = p * seconds
        on = smooth(away[0], away[0] + 0.15, t) * smooth(away[1], away[1] - 0.15, t)
        lift = lambda late: np.array((0, 0, 0.022 * on * max(0.0, np.sin(2 * np.pi * (2.6 * t + late)))))
        return {"paw_fl": lift(0), "paw_fr": lift(0.5), "paw_hl": lift(0.5), "paw_hr": lift(0)}
    return clip(rig, add(played(seconds, marks, loop=False), paces), loop=False)


def sleep(rig):
    """Rolled up, nose on her hind paws, tail round them."""
    def breath(p):
        t = 4 * p
        sigh = np.sin(np.pi * p) ** 2
        return {"hips": np.array((0, 0, 0.0016 * sigh)), "back": np.array((1.2 * sigh, -2.6 * sigh, 0)), "neck": np.array((0, 1.8 * sigh, 0)),
                "ear_l": np.array((0, 9 * np.exp(-((t - 2.9) / 0.07) ** 2))), "paw_fl": np.array((0.004 * np.exp(-((t - 3.1) / 0.09) ** 2), 0, 0.003 * np.exp(-((t - 3.1) / 0.09) ** 2)))}
    return clip(rig, add(played(4.0, [(0, {"blink": (1,)})], CURLED), breath))


def lie(rig):
    """She has lifted her head, still half asleep, tilts it, and the tip of her tail asks."""
    poses = played(6.0, [
        (0.0, {"neck": (24, 24, 0), "head": (8, -34, 0), "blink": (0.42,), "gaze": (0, 0), "ear_l": (0, 2), "ear_r": (0, 2)}),
        (1.3, {"neck": (24, 23, 0), "head": (8, -35, 0), "blink": (0.30,)}),
        (1.7, {"neck": (25, 19, 3), "head": (9, -37, 15), "blink": (0.05,), "ear_l": (-8, 8), "ear_r": (-8, 8)}),
        (3.3, {"neck": (25, 19, 3), "head": (9, -37, 16), "blink": (0.05,), "gaze": (0, 3)}),
        (3.8, {"neck": (12, 23, 0), "head": (0, -34, -4), "blink": (0.12,), "ear_l": (0, 2), "ear_r": (0, 2)}),
        (4.9, {"neck": (12, 25, 0), "head": (0, -32, -4), "blink": (0.35,)}),
    ], AWAKE)
    add(poses, breathing(6.0, 3, 1.3))
    add(poses, lambda p: {"curl": np.array((9 * smooth(0.22, 0.30, p) * smooth(0.66, 0.56, p) * wave(p, 15), 0))})
    return clip(rig, blinks(poses, (0.7, 2.6, 4.4)))


def lie_wag(rig):
    """Wide awake: mouth open, and the tail beats on the blanket."""
    def glad(p):
        a, b = wave(p, 7), wave(p, 7, -0.12)
        return {"hips_turn": np.array((2.0 * a, 0, 0)), "back": np.array((-2.4 * a, 0, 1.5 * a)), "tail": np.array((17 * a, 5 + 3 * a)), "curl": np.array((12 + 13 * b, 1)),
                "neck": np.array((1.0 * a, 1.5 * wave(p, 2), 0)), "head": np.array((3 * wave(p, 1), 0, 8 * wave(p, 1))), "jaw": np.array((10 + 2 * wave(p, 6),)),
                "tongue": np.array((0.50 + 0.10 * wave(p, 6, 0.2),))}
    return clip(rig, blinks(add(played(2.0, [(0, {"neck": (24, 18, 0), "head": (8, -36, 0), "ear_l": (-4, 5), "ear_r": (-4, 5)})], AWAKE), glad), (1.2,)))


def lie_stroke(rig):
    """A hand is on her head: she closes her eyes, pushes up into it and leans against it."""
    poses = played(3.0, [
        (0.0, {"neck": (24, 21, 2), "head": (8, -37, 3), "blink": (0.80,)}),
        (0.8, {"neck": (22, 18, 5), "head": (6, -41, 10), "blink": (1.0,)}),
        (1.6, {"neck": (26, 22, 0), "head": (10, -35, -5), "blink": (0.88,)}),
        (2.3, {"neck": (23, 19, 4), "head": (6, -40, 8), "blink": (1.0,)}),
    ], {**AWAKE, "ear_l": (12, 3), "ear_r": (12, 3), "jaw": (3,)})
    add(poses, breathing(3.0, 2))
    add(poses, lambda p: {"tail": np.array((11 * wave(p, 7), 3)), "curl": np.array((8 + 9 * wave(p, 7, -0.12), 1))})
    return clip(rig, poses)


def scratch(rig):
    """She sits down on one hip and gives her right ear a thorough going-over, then listens for a moment how that felt."""
    base = seated(rig)
    bent = {**{k: base[k] for k in ("hips", "hips_turn", "back", "chest", "neck", "head")}}
    lean = {"hips_turn": bent["hips_turn"] + (4, 0, -16), "back": bent["back"] + (-56, 6, 8), "chest": bent["chest"] + (-10, 0, 4), "neck": (-26, 20, 28), "head": (20, -12, 28),
            "blink": (0.92,), "ear_r": (4, 16), "carried_h": (0,)}
    up = {"paw_hr": (0.165, 0.150, 0.200), "roll_hr": (78, -112), "knee_r": (0.55, 0.80, -0.10)}
    down = {"paw_hr": base["paw_hr"], "roll_hr": base["roll_hr"], "knee_r": base["knee_r"]}
    poses = played(4.0, [(0.0, {**bent, **down, "blink": (0.0,), "ear_r": (0, 0)}), (0.35, {**lean, **up}), (2.5, {**lean, **up}),
                         (2.9, {**bent, **down, "blink": (0.1,), "ear_r": (0, 0), "head": (6, 6, -14)}), (3.5, {**bent, **down, "head": (6, 6, -14), "blink": (0.1,)})], base)

    def rub(p):
        t = 4 * p
        on, beat = smooth(0.35, 0.5, t) * smooth(2.5, 2.35, t), np.sin(2 * np.pi * 7.5 * t)
        return {"paw_hr": on * np.array((0.012 * beat, 0, 0.018 * beat)), "roll_hr": on * np.array((0, 16 * beat)), "head": on * np.array((0, 2.0 * beat, 3.0 * beat)),
                "ear_r": on * np.array((8 * beat, 10 + 12 * beat)), "tail": np.array((3 * on * beat, 0))}
    return clip(rig, add(poses, rub))


# On to a bed or a settee and down again. The clip only moves her body. Whoever moves her keeps her place until LEAVES, carries it over within
# FLIES seconds, evenly and in an arc, and leaves it there; see FLIGHT in web/js/sim/olivia.js. That place is where her head will lie, near the edge, so on
# the seat she stands DEEPER in, all four paws on it.
DEEPER = 0.19
LEAVES, FLIES, HOP = 0.34, 0.30, 0.95


def hop(rig, up):
    """up: she measures the height, crouches and springs. Down: front paws first, and a shake of the ears."""
    stand = {"hips": (0, 0, 0), "hips_turn": (0, 0, 0), "back": (0, 0, 0), "neck": (0, -8, 0), "head": (0, 2, 0), "carried_f": (0,), "carried_h": (0,), "paw_fl": (0, 0, 0), "paw_fr": (0, 0, 0),
             "paw_hl": (0, 0, 0), "paw_hr": (0, 0, 0), "roll_fl": (0, 0), "roll_fr": (0, 0), "roll_hl": (0, 0), "roll_hr": (0, 0), "tail": (0, 20), "ear_l": (0, 0), "ear_r": (0, 0)}
    ready = {**stand, "hips": (-0.020, 0, -0.045 if up else -0.012), "hips_turn": (0, -4 if up else 3, 0), "back": (0, 10 if up else 4, 0), "neck": (0, -22 if up else 30, 0),
             "head": (0, 4 if up else -14, 0)}
    away = {**stand, "carried_f": (1,), "carried_h": (1,), "hips_turn": (0, -26 if up else 11, 0), "back": (0, -8 if up else 4, 0), "neck": (0, 4 if up else -14, 0), "head": (0, 8, 0), "tail": (0, 34),
            **({"paw_fl": (0.030, 0, 0.045), "paw_fr": (0.030, 0, 0.040), "roll_fl": (0, 58), "roll_fr": (0, 58)} if up else
                                        {"paw_fl": (0.075, 0, -0.030), "paw_fr": (0.075, 0, -0.022), "roll_fl": (0, 20), "roll_fr": (0, 20)}),
            "paw_hl": (-0.060, 0, 0.012), "paw_hr": (-0.060, 0, 0.012), "roll_hl": (0, 62), "roll_hr": (0, 62)}
    over = {**away, "hips_turn": (0, -4 if up else 2, 0), "back": (0, 12, 0), "paw_fl": (0.040, 0, 0.012), "paw_fr": (0.040, 0, 0.012), "roll_fl": (0, 14), "roll_fr": (0, 14),
            "paw_hl": (0.050, 0, 0.040), "paw_hr": (0.050, 0, 0.040), "roll_hl": (0, 30), "roll_hr": (0, 30), "ear_l": (-10, 34), "ear_r": (-10, 34)}
    land = {**stand, "hips": (0.006, 0, -0.020), "hips_turn": (0, 2, 0), "back": (0, 6, 0), "neck": (0, 8, 0), "head": (0, -4, 0)}
    floor, seat = {"root": (0, 0, 0)}, {"root": (DEEPER if up else -DEEPER, 0, 0)}
    old, new = (floor, seat) if up else (seat, floor)
    return clip(rig, played(HOP, [(0.0, {**stand, **old}), (0.22, {**ready, **old}), (LEAVES, old), (LEAVES + 0.05, away), (LEAVES + 0.17, over), (LEAVES + FLIES, {**land, **new}),
                                  (HOP, {**stand, **new})], loop=False), loop=False)


def stroke(rig):
    """A hand is on her head: she closes her eyes, pushes up into it and leans over to the right, where Jhon's left hand is."""
    base = {"hips": (0, -0.006, -0.004), "chest": (0, -3, 5), "neck": (-4, -20, 6), "head": (-4, -8, 8), "blink": (0.78,), "ear_l": (13, 3), "ear_r": (13, 3), "jaw": (4,)}
    poses = played(3.0, [
        (0.0, {"neck": (-4, -20, 6), "head": (-4, -8, 8), "hips": (0, -0.006, -0.004), "blink": (0.80,)}),
        (0.8, {"neck": (-9, -23, 10), "head": (-8, -12, 18), "hips": (0, -0.010, -0.004), "blink": (0.97,)}),
        (1.6, {"neck": (0, -18, 2), "head": (3, -4, -6), "hips": (0, -0.004, -0.004), "blink": (0.85,)}),
        (2.3, {"neck": (-8, -22, 8), "head": (-8, -11, 15), "hips": (0, -0.009, -0.004), "blink": (0.97,)}),
    ], base)
    add(poses, breathing(3.0, 2))
    add(poses, lambda p: {"tail": np.array((34 * wave(p, 7), 20)), "curl": np.array((14 * wave(p, 7, -0.12), 2)), "hips_turn": np.array((-3.5 * wave(p, 7), 0, 0)),
                          "back": np.array((4.5 * wave(p, 7), 0, 0))})
    return clip(rig, poses)


BEAT = 1 / 3                             # seconds; the dance has eight beats at 180 to the minute


def dance(rig):
    """Salsa: one, two, three with the hips and a tap of the paw; five, six, seven on her hind legs, paws in the air."""
    b = BEAT
    up = {"hips": (-0.046, 0, 0.030), "hips_turn": (0, -64, 0), "back": (0, -8, 0), "neck": (0, 34, 0), "head": (0, 22, 0), "tail": (0, 62)}
    down = {"hips": (0, 0, -0.006), "hips_turn": (0, 0, 0), "back": (0, 0, 0), "neck": (0, -10, 0), "head": (0, 0, 0), "tail": (0, 30)}
    poses = played(8 * b, [
        (0.0 * b, {**down, "carried_f": (0,), "paw_fl": (0, 0, 0), "paw_fr": (0, 0, 0), "roll_fl": (0, 0), "roll_fr": (0, 0)}),
        (0.5 * b, {"paw_fl": (-0.006, 0.010, 0.020), "roll_fl": (0, 50), "paw_fr": (0, 0, 0)}),
        (1.0 * b, {"paw_fl": (0, 0, 0), "roll_fl": (0, 0), "roll_fr": (0, 0)}),
        (1.5 * b, {"paw_fr": (-0.006, 0.010, 0.020), "roll_fr": (0, 50), "paw_fl": (0, 0, 0), "roll_fl": (0, 0)}),
        (2.0 * b, {"paw_fr": (0, 0, 0), "roll_fr": (0, 0), "roll_fl": (0, 0)}),
        (2.5 * b, {"paw_fl": (-0.004, 0.012, 0.028), "roll_fl": (0, 60), "paw_fr": (0, 0, 0)}),
        (3.0 * b, {**down, "paw_fl": (0, 0, 0), "roll_fl": (0, 0), "carried_f": (0,)}),
        (3.4 * b, {**down, "hips": (-0.012, 0, -0.022), "back": (0, 8, 0), "neck": (0, 4, 0), "paw_fl": (0, 0, 0), "paw_fr": (0, 0, 0), "carried_f": (0,), "roll_fl": (0, 6), "roll_fr": (0, 6)}),
        (4.2 * b, {**up, "carried_f": (1,), "paw_fl": (0.045, -0.006, 0.175), "paw_fr": (0.045, -0.006, 0.150), "roll_fl": (0, 40), "roll_fr": (0, 40)}),
        (6.9 * b, {**up, "carried_f": (1,), "paw_fl": (0.045, -0.006, 0.150), "paw_fr": (0.045, -0.006, 0.175), "roll_fl": (0, 40), "roll_fr": (0, 40)}),
        (7.6 * b, {**down, "hips": (0, 0, -0.022), "back": (0, 4, 0), "carried_f": (0,), "paw_fl": (0, 0, 0), "paw_fr": (0, 0, 0), "roll_fl": (0, 0), "roll_fr": (0, 0)}),
    ])

    def swing(p):
        t = 8 * p
        low, high = smooth(3.5, 3.0, t) + smooth(7.4, 7.9, t), smooth(3.9, 4.4, t) * smooth(7.1, 6.7, t)
        a = np.cos(np.pi * t)
        return {"hips": np.array((0, 0.017 * a * low + 0.016 * a * high, 0.004 * np.abs(np.sin(np.pi * t)) * low)), "hips_turn": np.array((-9 * a * low, 0, 7 * a * low + 5 * a * high)),
                "back": np.array((14 * a * low + 5 * a * high, 0, -9 * a * low - 14 * a * high)), "head": np.array((0, 4 * np.cos(2 * np.pi * t), 9 * a)),
                "paw_fl": np.array((0, 0, 0.034 * a * high)), "paw_fr": np.array((0, 0, -0.034 * a * high)), "tail": np.array((40 * wave(p, 8), 0)), "curl": np.array((16 * wave(p, 8, -0.14), 2)),
                "jaw": np.array((10,)), "tongue": np.array((0.45,))}
    return clip(rig, blinks(add(poses, swing), (0.9,)))


def build(rig, scale):
    return {"idle": idle(rig), "stroll": stroll(rig, scale), "trot": trot(rig, scale), "sit": sit(rig), "wag": wag(rig), "look_back": look_back(rig), "scratch": scratch(rig), "stroke": stroke(rig),
            "lie_down": settle(rig, True), "get_up": settle(rig, False), "sleep": sleep(rig), "lie": lie(rig), "lie_wag": lie_wag(rig), "lie_stroke": lie_stroke(rig), "hop_up": hop(rig, True), "hop_down": hop(rig, False), "dance": dance(rig)}
