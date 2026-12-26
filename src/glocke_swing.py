"""What hangs on Herr Glocke and swings by itself: the chain, the clapper in his bell, and the drops behind its crack."""
import numpy as np

from gait import FPS
from glocke_bell import CLAPPER, DROPS, PIVOT, TALL, TURN, drop_way, radius
from glocke_chain import LINK, LINKS
from pose import align, unit

SUB = 12                                                      # steps of the simulation per frame
DOWN = np.array((0, 0, -1.0))
WEIGHT, UPWARDS = 0.68, -0.25                                 # how much the bell stays upright, and how far its mouth lifts in front
BALL = 0.080
OPEN = 0.50                                                   # sine of the angle at which the rod meets the rim
CHEST = np.array([(1.34, 0.252), (1.54, 0.220), (1.625, 0.160), (1.715, 0.112), (1.800, 0.060), (1.880, 0.020), (2.13, 0.020)])   # height, front


def rounds(loop):
    return 4 if loop else 1                                   # a loop runs until the swing repeats itself


def between(track, i, k, loop):
    """The track at step k of SUB on the way to frame i."""
    before = track[i - 1] if i or loop else track[0]
    return before + (track[i] - before) * (k + 1) / SUB


def beside(x, R, rim, gap):
    """Points x moved out of the bell, whose rim has its middle at `rim`."""
    q = (x - rim) @ R
    flat, z = np.hypot(q[:, 0], q[:, 1]), np.clip(q[:, 2], 0, TALL)
    need = np.where((q[:, 2] > -0.02) & (q[:, 2] < TALL + 0.05), radius(z) + gap, 0)
    q[:, :2] *= np.maximum(need / np.maximum(flat, 1e-6), 1)[:, None]
    return q @ R.T + rim


def rope(top, bell, loop):
    """The chain as a rope of points: falls, swings, drags on the floor and slides off the bell. Returns its points for every frame."""
    k = np.arange(LINKS + 1)[:, None]
    x = top[0] + DOWN * LINK * k + np.array((0.04, -0.02, 0)) * k ** 1.5 / LINKS    # not quite straight, or it would stand on the floor
    old = x.copy()
    rest = np.r_[np.full(LINKS, 0.020), 0.110]                # the plug at the end is thicker than the links
    dt = 1 / FPS / SUB
    for _ in range(rounds(loop)):
        paths = []
        for i in range(len(top)):
            for k in range(SUB):
                x, old = x + (x - old) * 0.9965 + DOWN * 9.81 * dt * dt, x
                hold = between(top, i, k, loop)
                x[0] = hold
                for _ in range(14):
                    d = x[1:] - x[:-1]
                    fix = d * (1 - LINK / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)) * 0.5
                    x[:-1] += fix
                    x[1:] -= fix
                    x[0] = hold
                    grounded = x[:, 2] < rest
                    x[grounded, 2] = rest[grounded]
                    old[grounded] += (x[grounded] - old[grounded]) * 0.5
                    trunk = np.hypot(x[1:, 0] / 0.36, x[1:, 1] / 0.40)     # keeps clear of his own apron
                    push = np.where((trunk < 1) & (x[1:, 2] < 1.30), 1 / np.maximum(trunk, 0.2), 1.0)
                    x[1:, :2] *= (1 + (push - 1) * 0.3)[:, None]
                x[1:] = beside(x[1:], bell[0][i], bell[1][i], np.r_[np.full(LINKS - 1, 0.03), 0.11])
            paths.append(x.copy())
    return paths


def pendulum(pivot, bell, trunk, loop):
    """The clapper's ball for every frame. bell and trunk are (rotation, position, bind position) tracks it can strike."""
    x = pivot[0] + DOWN * CLAPPER
    old = x.copy()
    dt = 1 / FPS / SUB
    for _ in range(rounds(loop)):
        path = []
        for i in range(len(pivot)):
            (R, _, _), (C, c, c0) = (tuple(np.asarray(t[j])[i] if j < 2 else t[2] for j in range(3)) for t in (bell, trunk))
            for k in range(SUB):
                x, old = x + (x - old) * 0.9975 + DOWN * 9.81 * dt * dt, x
                hold = between(pivot, i, k, loop)
                for _ in range(3):
                    way = R.T @ unit(x - hold)                # as the bell sees it: the rod stops at the rim
                    flat = np.hypot(way[0], way[1])
                    if way[2] > -0.2 or flat > OPEN:
                        edge = way[:2] / max(flat, 1e-6) * min(flat, OPEN)
                        way = R @ unit((edge[0], edge[1], -np.sqrt(1 - edge @ edge)))
                        x = hold + way * CLAPPER
                    q = C.T @ (x - c) + c0                    # and the ball lies on his chest
                    front = np.interp(q[2], CHEST[:, 0], CHEST[:, 1]) + BALL
                    if q[0] < front:
                        x = x + C[:, 0] * (front - q[0])
                    x = hold + unit(x - hold) * CLAPPER
            path.append(x.copy())
    return path


def drip(rig, frames, count):
    """Drops run down behind the crack one after the other and fall from the rim. `count` of them leave during the clip."""
    head, hips = rig.names.index("head"), rig.names.index("hips")
    seat = rig.at("drop1") - drop_way(0.0) - rig.pos[head]
    period = len(frames) / FPS / count * DROPS
    for i, (R, P) in enumerate(frames):
        for k in range(DROPS):
            b = rig.names.index(f"drop{k + 1}")
            phase = (k / DROPS + i / FPS / period) % 1
            R[b] = R[head]
            P[b] = P[head] + R[head] @ (seat + drop_way(min(phase / 0.88, 1.0) ** 1.5))
            fall = 4.9 * (max(phase - 0.88, 0) * period) ** 2
            if fall > 0:
                R[b] = np.eye(3)
                P[b] = P[b] + DOWN * fall if fall < 0.75 else P[hips]
    return frames


def upright(rig, frames):
    """The bell is heavy: however he stoops, it pulls his head back towards hanging upright, a little open to the front."""
    head = rig.names.index("head")
    for R, _ in frames:
        up = R[head] @ TURN[:, 2]
        fore = np.array((*(R[head] @ TURN[:, 0])[:2], 0))
        want = unit(up * (1 - WEIGHT) + unit(DOWN * -1 + unit(fore) * UPWARDS) * WEIGHT)
        axis = np.cross(up, want)
        s, c = np.linalg.norm(axis), up @ want
        if s > 1e-9:
            x, y, z = axis / s
            K = np.array([(0, -z, y), (z, 0, -x), (-y, x, 0)])
            R[head] = (np.eye(3) + s * K + (1 - c) * K @ K) @ R[head]
    return frames


def hang(rig, frames, loop, drops):
    """Fills in the bones chain1.., clapper and drop1.. of frames made by pose.solve()."""
    frames = upright(rig, frames)
    index = rig.names.index
    links, hand, head, tongue, chest = [index(f"chain{k + 1}") for k in range(LINKS)], index("hand_r"), index("head"), index("clapper"), index("chest")
    R, P = np.array([r for r, _ in frames]), np.array([p for _, p in frames])
    follow = lambda bone, child: P[:, bone] + R[:, bone] @ (rig.pos[child] - rig.pos[bone])
    pivot, plumb = follow(head, tongue), R[:, head] @ TURN
    paths = rope(follow(hand, links[0]), (plumb, pivot - plumb @ PIVOT), loop)
    balls = pendulum(pivot, (plumb, P[:, head], None), (R[:, chest], P[:, chest], rig.pos[chest]), loop)
    for (r, p), pts, at, ball in zip(frames, paths, pivot, balls):
        for k, b in enumerate(links):
            r[b] = align(DOWN, (1, 0, 0), pts[k + 1] - pts[k], r[hand] @ (1, 0, 0) + np.array((1e-3, 0, 0)))
            p[b] = pts[0] if k == 0 else p[links[k - 1]] + r[links[k - 1]] @ (DOWN * LINK)
        r[tongue], p[tongue] = align(DOWN, (1, 0, 0), ball - at, r[head] @ (1, 0, 0)), at
    return drip(rig, frames, drops)
