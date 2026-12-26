"""Clothed bodies of Jhon and Christoph as named distance layers, with the colours of each garment."""
import numpy as np

import sdf
from body import Limb, Yoke
from sdf import blend, capsule, carve, ellipsoid, norm, stack, value_noise

TORSO = [(0.86, -0.012, 0.100, 0.150), (0.95, -0.014, 0.112, 0.168), (1.06, -0.006, 0.102, 0.152),
         (1.16, 0.000, 0.106, 0.155), (1.28, 0.006, 0.118, 0.172), (1.38, 0.000, 0.116, 0.178),
         (1.44, -0.010, 0.096, 0.158), (1.49, -0.016, 0.072, 0.105), (1.54, -0.012, 0.058, 0.066)]


def grown(table, scale, out=0.0, wide=1.0):
    """The torso table for another height and an extra thickness."""
    return [(z * scale, x * scale, a * scale * wide + out, b * scale * wide + out) for z, x, a, b in table]


def both(p):
    """Folds the right side on to the left."""
    return np.stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]], 1)


def wrinkles(p, axis, size=0.024, stretch=3.2, seed=0):
    """Irregular folds that run round an axis."""
    axis = np.asarray(axis, float)
    along = (p @ axis)[:, None] * axis
    return value_noise((p - along) / stretch + along, size, seed)


def near(p, c, r):
    return np.exp(-((p - c) ** 2).sum(1) / (r * r))


class Man:
    """Sleeves, legs and boots shared by both men, in the size of a rig."""

    def __init__(self, rig, wide=1.0):
        self.rig, self.s, self.wide = rig, rig.scale, wide
        self.shoulder, self.elbow, self.wrist = rig.at("arm_l"), rig.at("fore_l"), rig.at("hand_l")
        self.hip, self.knee, self.ankle = rig.at("thigh_l"), rig.at("shin_l"), rig.at("foot_l")
        self.legs = sdf.remember(self.trousers)
        self.arm_axis = (self.wrist - self.shoulder) / np.linalg.norm(self.wrist - self.shoulder)

    def torso(self, p, out):
        """Trunk with sloping shoulders."""
        s, w = self.s, self.wide
        q = both(p)
        d = stack(p, grown(TORSO, s, out, w))
        trap = capsule(q, np.array((-0.018, 0.045, 1.495)) * s, self.shoulder + np.array((0, -0.012, 0.002)) * s,
                       0.050 * s + out, 0.050 * s + out)
        chest = ellipsoid(q, np.array((0.062, 0.075, 1.315)) * s, np.array((0.062, 0.085, 0.075)) * s * w + out)
        return blend(blend(d, trap, 0.05), chest, 0.05)

    def sleeve(self, p, out, end=1.0, cuff=0.0, seed=1):
        """Arm in cloth. `end` is where the sleeve stops along the forearm, cuff the length of its gathered band."""
        q, s = both(p), self.s
        stop = self.elbow + (self.wrist - self.elbow) * end
        upper = capsule(q, self.shoulder, self.elbow, 0.053 * s + out, 0.041 * s + out)
        lower = capsule(q, self.elbow, stop, 0.040 * s + out, 0.031 * s + out)
        d = blend(upper, lower, 0.02)
        axis = self.arm_axis
        fold = wrinkles(q, axis, 0.022, 3.0, seed) * (0.3 + 0.9 * near(q, self.elbow, 0.09) + 0.4 * near(q, stop, 0.08))
        t = (q - stop) @ axis
        if cuff:
            band = np.clip((t + cuff) / 0.004, 0, 1)
            fold = fold * (1 - band)
            d = d + 0.0035 * band - 0.006 * np.exp(-((t + cuff + 0.012) / 0.014) ** 2)
        return np.maximum(d - 0.0042 * fold, t)

    def trousers(self, p, out=0.012, seed=5):
        """Trousers: seat and two legs, with folds at the crotch, the knees and over the boots."""
        q, s = both(p), self.s
        top = [(z, x, a, b) for z, x, a, b in TORSO if z < 1.03] + [(1.02, -0.01, 0.106, 0.158)]
        seat = stack(p, grown(sorted(top), s, 0.008, self.wide))
        thigh = capsule(q, self.hip, self.knee, 0.079 * s * self.wide + out * 0.6, 0.050 * s + out)
        shin = capsule(q, self.knee, self.ankle + np.array((-0.004, 0, 0.025)) * s, 0.050 * s + out, 0.050 * s + out)
        calf = ellipsoid(q, self.knee + np.array((-0.022, 0, -0.13)) * s, np.array((0.052, 0.049, 0.12)) * s + out * 0.7)
        d = blend(blend(thigh, blend(shin, calf, 0.03), 0.03), seat, 0.05)
        up = np.array([0, 0, 1.0])
        fold = (0.35 + 0.9 * near(q, self.knee, 0.10) + 1.3 * near(q, self.ankle + up * 0.09 * s, 0.10)
                + 0.9 * near(q, self.hip + np.array((0.07, -0.03, -0.03)) * s, 0.09))
        lean = np.array([0.18, 0.12, 0.97])                   # folds run a little uphill, as cloth hangs
        d = d - 0.0062 * fold * wrinkles(q, lean, 0.032, 3.4, seed)
        crease = near(q, self.hip + np.array((0.09, 0.0, -0.055)) * s, 0.06)
        d = d + 0.006 * crease * np.abs(np.sin((q[:, 2] - 0.6 * q[:, 1]) * 90))
        return np.maximum(d, self.ankle[2] + 0.012 * s - q[:, 2])

    def boots(self, p, shaft=0.14):
        """Laced boots: upper and sole."""
        q, s = both(p), self.s
        a = np.array((self.ankle[0], self.ankle[1], 0.0))
        q = sdf.turn(q, a, (0, 0, 1), 7)
        at = lambda x, y, z: a + np.array((x, y, z)) * s
        foot = capsule(q, at(-0.030, 0, 0.052), at(0.105, 0.004, 0.046), 0.044 * s, 0.046 * s)
        toe = ellipsoid(q, at(0.135, 0.002, 0.036), np.array((0.074, 0.049, 0.041)) * s)
        instep = capsule(q, at(0.005, 0, 0.115), at(0.095, 0.002, 0.055), 0.046 * s, 0.038 * s)
        leg = capsule(q, at(-0.002, 0, 0.08), at(-0.004, -0.002, shaft), 0.047 * s, 0.049 * s)
        upper = blend(blend(blend(foot, toe, 0.02), instep, 0.03), leg, 0.03)
        x = (q[:, 0] - a[0]) / s
        half = np.interp(x, [-0.08, -0.05, 0.02, 0.10, 0.16, 0.195, 0.215], [0.026, 0.040, 0.038, 0.050, 0.047, 0.036, 0.018]) * s
        plan = np.maximum(np.abs(q[:, 1] - a[1] - 0.003 * s) - half, np.abs(x - 0.067) * s - 0.146 * s)
        arch = 0.010 * s * np.clip(1 - np.abs(x - 0.02) / 0.03, 0, 1)
        sole = np.maximum(plan - 0.002, np.maximum(q[:, 2] - 0.026 * s, arch - q[:, 2]))
        return np.maximum(upper, 0.012 * s - q[:, 2]), sole

    def limbs(self, torso_low, torso_high, sizes):
        """Tiles: trunk, sleeve, leg and boot. The right side shares the left side's tiles."""
        s = self.s
        torso, arm, leg, boot = sizes
        top = self.hip + np.array((0, 0, 0.02)) * s
        low = np.array((self.ankle[0], self.ankle[1], 0.0))
        yaw = np.radians(7)
        way = np.array((np.cos(yaw), np.sin(yaw), 0))
        heel, tip = low + np.array((0, 0, 0.050 * s)) - way * 0.085 * s, low + np.array((0, 0, 0.040 * s)) + way * 0.215 * s
        m = np.array([1, -1, 1.0])
        out = [Limb("torso", (-0.005, 0, torso_low), (-0.005, 0, torso_high), (1, 0, 0), torso)]
        for tag, k in (("l", np.ones(3)), ("r", m)):
            out += [Limb("sleeve_" + tag, self.shoulder * k, self.wrist * k, np.array([0, 0.743, 0.669]) * k, arm,
                         (-0.22, 1.06)),
                    Limb("leg_" + tag, top * k, low * k, np.array([0.55, 0.83, 0]) * k, leg, (-0.06, 0.92)),
                    Limb("boot_" + tag, heel * k, tip * k, (0, 0, 1), boot, (-0.02, 1.02))]
        out.append(Yoke("torso", 0.18 * s, -0.19 * s, 0.25 * s, 1.60 * s, (256, 352)))
        return out, {4: 1, 5: 2, 6: 3}

    def label(self, layers, crotch=0.875):
        """Which limb a point belongs to, matching the order of limbs(). Boots go by their layers."""
        def f(p):
            q, s = both(p), self.s
            shoe = np.minimum(layers["boot"](p), layers["sole"](p))
            rest = np.minimum.reduce([d(p) for n, d in layers.items() if n not in ("boot", "sole")])
            out = np.zeros(len(p), int)
            out[q[:, 2] < crotch * s] = 2
            out[(shoe < rest) & (q[:, 2] < 0.3 * s)] = 3
            t = (q - self.shoulder) @ self.arm_axis
            axis = self.shoulder + t[:, None] * self.arm_axis
            arm = np.flatnonzero((t > -0.02 * s) & (norm(q - axis) < 0.13 * s) & (q[:, 1] > 0.150 * s))
            side = np.stack([np.ones(len(arm)), np.where(p[arm, 1] < 0, -1, 1), np.ones(len(arm))], 1)
            for k in (0.5, 0.7, 0.85, 0.95):                  # not across the gap between arm and chest
                x = axis[arm] + (q[arm] - axis[arm]) * k
                ok = np.minimum.reduce([d(x * side) for d in layers.values()]) < 0.002
                arm, side = arm[ok], side[ok]
            out[arm] = 1
            return np.where((out > 0) & (p[:, 1] < 0), out + 3, out)
        return f


def skirted(label, layers, over, under, top, index):
    """Extends a limb label: below `top`, whatever belongs to a hanging garment goes to the limb `index`."""
    def f(p):
        out = label(p)
        low = np.flatnonzero(p[:, 2] < top)
        q = p[low]
        cloth_ = np.minimum.reduce([layers[n](q) for n in over])
        rest = np.minimum.reduce([layers[n](q) for n in under])
        out[low[(cloth_ < rest) & (cloth_ < 0.03)]] = index
        return out
    return f


def knit(base, p, t, g, around, rows, rib=False):
    """Knitted cloth: rows of small V-shaped stitches, or upright ribs."""
    u = g / (2 * np.pi) * around
    if rib:
        return base * (0.80 + 0.26 * np.abs(np.sin(u * np.pi)))[:, None]
    v = t * rows + 0.55 * np.abs((u % 1) - 0.5) * 2
    stitch = np.abs(np.sin(v * np.pi)) * (0.55 + 0.45 * np.abs(np.cos(u * np.pi)))
    stitch = 0.62 + (stitch - 0.62) * np.clip((t - 0.02) / 0.08, 0, 1)       # calm where the tile is squeezed
    return base * (0.84 + 0.22 * stitch + 0.05 * value_noise(p, 0.05, 9))[:, None]


def cloth(base, p, seed=0, grain=0.05):
    return base * (1 + grain * value_noise(p, 0.004, seed) + 0.06 * value_noise(p, 0.06, seed + 1))[:, None]
