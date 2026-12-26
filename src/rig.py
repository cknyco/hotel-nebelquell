"""Skeletons and skin weights. Bones have no rotation in the bind pose, except grip_r, which carries a weapon."""
import numpy as np

FACE_BONES = ("eye_l", "eye_r", "lid_up_l", "lid_up_r", "lid_low_l", "lid_low_r", "brow_l", "brow_r", "jaw", "lip_up",
              "lip_low", "mouth_l", "mouth_r")


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


class Rig:
    """Bones in parent-first order: names, parent index, bind position; grip rotation (3 x 3, columns are its axes)."""

    def __init__(self, height, wide=1.0, arms=1.0):
        s = self.scale = height / 1.80
        self.names, self.parent, self.pos = [], [], []
        self.height = height
        add = self.add
        add("root", None, (0, 0, 0))
        add("hips", "root", np.array((-0.01, 0, 0.95)) * s)
        add("spine", "hips", np.array((-0.01, 0, 1.06)) * s)
        add("chest", "spine", np.array((-0.005, 0, 1.22)) * s)
        add("neck", "chest", np.array((-0.02, 0, 1.495)) * s)
        add("head", "neck", np.array((-0.005, 0, 1.59)) * s)
        self.arm_dir = unit((0.0, 0.669, -0.743))             # arms hang half way out
        fore = unit((0.17, 0.64, -0.75))
        for tag, m in (("l", 1), ("r", -1)):
            side = np.array([1, m, 1.0])
            shoulder = np.array((-0.012, 0.183 * wide, 1.445)) * s
            elbow = shoulder + self.arm_dir * 0.285 * s * arms
            wrist = elbow + fore * 0.255 * s * arms
            add("clav_" + tag, "chest", np.array((0.0, 0.025, 1.45)) * s * side)
            add("arm_" + tag, "clav_" + tag, shoulder * side)
            add("fore_" + tag, "arm_" + tag, elbow * side)
            add("hand_" + tag, "fore_" + tag, wrist * side)
            u, x = fore, unit(np.array([1.0, 0, 0]) - fore * fore[0])
            hand = lambda a, b, c=0.0: (wrist + (u * a + x * b + np.cross(u, x) * c) * s) * side   # c: out of the palm
            add("thumb1_" + tag, "hand_" + tag, hand(0.028, 0.024, 0.008))
            add("thumb2_" + tag, "thumb1_" + tag, hand(0.062, 0.050, 0.014))
            add("index1_" + tag, "hand_" + tag, hand(0.092, 0.027))
            add("index2_" + tag, "index1_" + tag, hand(0.134, 0.029))
            add("fingers1_" + tag, "hand_" + tag, hand(0.092, -0.012))
            add("fingers2_" + tag, "fingers1_" + tag, hand(0.136, -0.013))
            if m == -1:
                add("grip_r", "hand_r", hand(0.080, 0.004, 0.030))
                f, up = unit(u * side), unit(x * side)
                self.grip = np.stack([f, np.cross(up, f), up], 1)
            hip = np.array((-0.01, 0.092 * wide, 0.925)) * s
            add("thigh_" + tag, "hips", hip * side)
            add("shin_" + tag, "thigh_" + tag, np.array((0.004, 0.098 * wide, 0.505)) * s * side)
            add("foot_" + tag, "shin_" + tag, np.array((-0.022, 0.104 * wide, 0.085)) * s * side)
            add("toe_" + tag, "foot_" + tag, np.array((0.118, 0.118 * wide, 0.028)) * s * side)

    def add(self, name, parent, pos):
        self.names.append(name)
        self.parent.append(-1 if parent is None else self.names.index(parent))
        self.pos.append(np.asarray(pos, float))

    def at(self, name):
        return self.pos[self.names.index(name)]

    def segments(self):
        """Bone name -> list of (from, to, thickness) used to spread the weights of the clothed body."""
        s, out = self.scale, {}
        up = np.array([0, 0, 1.0])
        out["hips"] = [(self.at("thigh_l") * [1, 0.6, 1] - up * 0.02 * s, self.at("thigh_r") * [1, 0.6, 1] - up * 0.02 * s,
                        0.11), (self.at("hips"), self.at("spine") - up * 0.02 * s, 0.12)]
        out["spine"] = [(self.at("spine") + up * 0.02 * s, self.at("chest") - up * 0.02 * s, 0.12)]
        out["chest"] = [(self.at("chest") + up * 0.03 * s, self.at("chest") + up * 0.19 * s, 0.14)]
        out["neck"] = [(self.at("neck") + up * 0.02 * s, self.at("head"), 0.055)]
        for t in "lr":
            a = [self.at(n + t) for n in ("clav_", "arm_", "fore_", "hand_")]
            out["clav_" + t] = [(a[0] + (a[1] - a[0]) * 0.35, a[0] + (a[1] - a[0]) * 0.80, 0.055)]
            out["arm_" + t] = [(a[1] + (a[2] - a[1]) * 0.08, a[2], 0.05)]
            out["fore_" + t] = [(a[2], a[3], 0.04)]
            out["hand_" + t] = [(a[3], a[3] + (a[3] - a[2]) * 0.3, 0.035)]
            b = [self.at(n + t) for n in ("thigh_", "shin_", "foot_", "toe_")]
            out["thigh_" + t] = [(b[0] + (b[1] - b[0]) * 0.10, b[1], 0.075)]
            out["shin_" + t] = [(b[1], b[2] + up * 0.03 * s, 0.055)]
            out["foot_" + t] = [(b[2] - np.array([0.03, 0, 0.04]) * s, b[3], 0.045)]
            out["toe_" + t] = [(b[3] + np.array([0.012, 0, 0]) * s, b[3] + np.array([0.06, 0, 0]) * s, 0.035)]
        return out


def body_weights(rig, v, faces, power=5.0, rounds=6):
    """Weights fall with the distance to each bone's segment, then spread a little over the surface."""
    from sdf import along, norm
    names = list(rig.segments())
    d = np.stack([np.min([np.maximum(norm(along(v, a, b)[1]), 0.004) / r for a, b, r in seg], 0)
                  for seg in rig.segments().values()], 1)
    for i, n in enumerate(names):                             # a limb never pulls on the other side of the body
        if n[-2:] in ("_l", "_r"):
            wrong = v[:, 1] * (1 if n[-1] == "l" else -1) < -0.012
            d[wrong, i] *= 4
    w = (d.min(1, keepdims=True) / d) ** power
    w /= w.sum(1, keepdims=True)
    w = spread(w, faces, len(v), rounds)
    return {n: w[:, i] for i, n in enumerate(names)}


def spread(w, faces, count, rounds):
    """Averages vertex values with their neighbours."""
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e = np.unique(np.concatenate([e, e[:, ::-1]]), axis=0)
    deg = np.bincount(e[:, 0], minlength=count)[:, None]
    for _ in range(rounds):
        acc = np.stack([np.bincount(e[:, 0], w[e[:, 1], k], count) for k in range(w.shape[1])], 1)
        w = 0.5 * w + 0.5 * acc / np.maximum(deg, 1)
    return w


def top_four(rig, weights, count):
    """Joint indices and byte weights (sum 255) for the file format."""
    w = np.zeros((count, max(4, len(rig.names))))     # the format always has four, also for a single bone
    for n, val in weights.items():
        w[:, rig.names.index(n)] = val
    j = np.argsort(-w, axis=1)[:, :4]
    k = np.take_along_axis(w, j, 1)
    k = k / k.sum(1, keepdims=True)
    b = np.floor(k * 255 + 0.5).astype(int)
    b[:, 0] += 255 - b.sum(1)
    return np.where(b > 0, j, 0).astype(np.uint8), b.astype(np.uint8)
