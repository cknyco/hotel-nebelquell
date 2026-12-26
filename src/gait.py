"""Clips from key poses, and walk cycles whose feet stay put on the ground at a given speed."""
import numpy as np

from heads import pchip, smooth
from pose import REST, solve

FPS = 30


def keys(seconds, marks, loop=False):
    """Poses between marks [(second, {part: values})]. Each mark only names what changes; the rest keeps its value."""
    n = int(round(seconds * FPS)) + (0 if loop else 1)
    time = np.arange(n) / FPS
    names = sorted({k for _, m in marks for k in m})
    out = [{} for _ in time]
    for k in names:
        pts = [(t, m[k]) for t, m in marks if k in m]
        if pts[0][0] > 0:
            pts.insert(0, (0.0, REST.get(k, pts[0][1])))
        if loop:
            pts = [p for p in pts if p[0] < seconds] + [(seconds, pts[0][1])]
        ts, vs = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
        shape = vs.shape[1:]
        if len(ts) == 1:
            val = np.repeat(vs, n, 0)
        else:
            val = pchip(ts, vs.reshape(len(ts), -1), np.clip(time, 0, ts[-1])).reshape(n, *shape)
        for i in range(n):
            out[i][k] = val[i]
    return out


def add(poses, extra):
    """Adds small movements: extra(phase 0..1) gives {part: offsets}."""
    n = len(poses)
    for i, p in enumerate(poses):
        for k, d in extra(i / n).items():
            p[k] = np.asarray(p[k] if k in p else REST[k], float) + d
    return poses


def wave(phase, turns=1, shift=0.0):
    return np.sin(2 * np.pi * (phase * turns + shift))


def foot_path(s, g, travel):
    """One foot over a step cycle s = 0..1 in metres of a 1.80 m man: x forward, height, toes up and toe bend in degrees."""
    d = g["duty"]
    ahead = travel * d / 2 + g.get("lead", 0.0)
    heel, ball = np.array((-0.078, -0.085)), np.array((0.140, -0.057))

    def grounded(u):
        x = ahead - travel * d * u
        up = g["strike"] * smooth(0.18, 0.0, u) - g["push"] * smooth(0.52, 1.0, u) ** 1.3
        pivot = heel if up > 0 else ball
        a = np.radians(-up)
        back = -pivot
        return np.array((x + pivot[0] + back[0] * np.cos(a) + back[1] * np.sin(a),
                         pivot[1] - back[0] * np.sin(a) + back[1] * np.cos(a), up))

    if s < d:
        x, z, up = grounded(s / d)
        roll = 0.010 * smooth(0, 35, -up)                     # the sole is thick, so it lifts a little as it rolls
        return np.array((x, z + roll, up, -min(up, 0)))       # the toes stay flat while the heel rises
    w = (s - d) / (1 - d)
    p0, p1 = grounded(1.0), grounded(0.0)
    m = -travel * (1 - d)
    h = np.array((2 * w ** 3 - 3 * w ** 2 + 1, w ** 3 - 2 * w ** 2 + w, 3 * w ** 2 - 2 * w ** 3, w ** 3 - w ** 2))
    x = h @ (p0[0], m, p1[0], m)
    z = p0[1] + (p1[1] - p0[1]) * smooth(0, 1, w) + g["lift"] * np.sin(np.pi * w ** 0.8) ** 1.5
    up = np.interp(w, (0, 0.25, 0.7, 0.9, 1), (p0[2], p0[2] * 0.95, p1[2] * 0.5, p1[2] * 1.15, p1[2]))
    return np.array((x, z, up, -min(up, 0) * smooth(0.45, 0.0, w)))


def walk(rig, speed, seconds, g, style=None):
    """A looping cycle. g: duty, strike, push, lift, bob, sway, yaw, counter, swing and more; style adds to each pose.

    `g` may hold "right", changes for the right leg only. Feet move back at exactly `speed` while they stand.
    """
    n = int(round(seconds * FPS))
    s = rig.scale
    travel = speed * n / FPS / s
    right = {**g, **g.get("right", {})}
    offset = g.get("offset", 0.5)
    poses = []
    for i in range(n):
        ph = i / n
        c, mid = np.cos(2 * np.pi * ph), np.cos(2 * np.pi * (ph - g["duty"] / 2))
        lx, lz, lu, lb = foot_path(ph, g, travel)
        rx, rz, ru, rb = foot_path((ph + offset) % 1, right, travel)
        width = g.get("width", -0.02)
        out = g.get("toes_out", 7)
        bob = -g["bob"] * np.cos(4 * np.pi * (ph - g.get("dip", 0.06)))
        yaw, total = -g["yaw"] * c, g["counter"] * c
        roll = g["roll"] * mid
        a = g["swing"]
        pose = {
            "hips": np.array((g.get("ahead", 0.0), g["sway"] * mid, g["height"] + bob)),
            "hips_turn": np.array((yaw, g.get("tip", 2), roll)),
            "spine": np.array(((total - yaw) * 0.45, g["lean"] * 0.5, -roll * 0.7)),
            "chest": np.array(((total - yaw) * 0.55, g["lean"] * 0.5, -roll * 0.6)),
            "neck": np.array((-total * 0.45, -g["lean"] * 0.4, roll * 0.15)),
            "head": np.array((-total * 0.45, -g["lean"] * 0.4 + 0.8 * np.cos(4 * np.pi * ph), roll * 0.15)),
            "foot_l": np.array((lx, width, lz)), "foot_turn_l": np.array((out, lu, lb)),
            "foot_r": np.array((rx, width, rz)),
            "foot_turn_r": np.array((out, ru, rb)),
        }
        for tag, k in (("l", -c), ("r", c)):
            rise = g.get("fold", 0.10)
            pose["hand_" + tag] = np.array((g.get("carry", 0.10) + a * k, 0.16 + 0.03 * -k,
                                            -np.sqrt(max(0.93 ** 2 - (a * k) ** 2, 0)) + rise * (1 + k) / 2 + g.get("hands", 0)))
        for key, d in (style(ph) if style else {}).items():
            pose[key] = np.asarray(pose.get(key, REST.get(key)), float) + d
        poses.append(pose)
    return settle_hips(rig, poses)


def settle_hips(rig, poses):
    """Lowers the hips wherever a leg would be too short, so that no foot floats or slides."""
    s = rig.scale
    leg = (np.linalg.norm(rig.at("shin_l") - rig.at("thigh_l")) + np.linalg.norm(rig.at("foot_l") - rig.at("shin_l"))) * 0.9965
    room = []
    for p in poses:
        _, P = solve(rig, None, p)
        gaps = []
        for tag, m in (("l", 1), ("r", -1)):
            hip = P[rig.names.index("thigh_" + tag)]
            goal = rig.at("foot_" + tag) + np.array(p["foot_" + tag]) * [1, m, 1] * s
            flat = np.hypot(*(goal - hip)[:2])
            gaps.append(goal[2] + np.sqrt(max(leg ** 2 - flat ** 2, 0.01)) - hip[2])
        room.append(min(gaps) / s)
    room = np.minimum(np.array(room), 0)
    n = len(room)
    k = np.exp(-(np.arange(-n, n + 1) / (n * 0.045)) ** 2 / 2)
    low = np.array([min(room[(i + d) % n] for d in (-1, 0, 1)) for i in range(n)])
    soft = np.array([sum(k[j] * low[(i + j - n) % n] for j in range(2 * n + 1)) / k.sum() for i in range(n)])
    for p, a in zip(poses, np.minimum(soft, room)):
        p["hips"] = p["hips"] + [0, 0, a]
    return poses


SOLE = np.array([(-0.080, 0, -0.085), (-0.070, 0, 0.030), (0.06, 0, -0.085)])      # points of a boot from the ankle
TOES = np.array([(0.0, 0, -0.028), (0.100, 0, -0.028), (0.085, 0, 0.028)])           # and from the toe joint


def clear_floor(rig, face, pose):
    """Solves a pose; feet that would sink into the floor are lifted on to it."""
    pose = dict(pose)
    for _ in range(3):
        R, P = solve(rig, face, pose)
        sunk = False
        for tag in "lr":
            a, b = rig.names.index("foot_" + tag), rig.names.index("toe_" + tag)
            low = min((P[a] + (R[a] @ SOLE.T).T * rig.scale)[:, 2].min(), (P[b] + (R[b] @ TOES.T).T * rig.scale)[:, 2].min())
            if low < -0.001:
                sunk = True
                pose["foot_" + tag] = np.asarray(pose.get("foot_" + tag, REST["foot_" + tag]), float) + (0, 0, -low / rig.scale)
        if not sunk:
            break
    return R, P


def clip(rig, face, poses, loop, speed=None):
    out = {"fps": FPS, "loop": loop, "frames": [clear_floor(rig, face, p) for p in poses]}
    if speed:
        out["speed"] = speed
    return out
