"""Olivia's skeleton: four legs, a long spine, neck, ears and tail. Bones have no rotation in the bind pose.

The names hips, chest, head, foot_l and foot_r are those that the renderer looks for in every figure; foot_* are the front paws.
"""
import numpy as np

SCALE = 1.20             # everything is modelled at the size of a real dachshund and enlarged by this at the end
HEAD = np.array((0.262, 0, 0.322))        # the head bone; the head is drawn round it in a space of its own
HEAD_SIZE = 1.07                          # a touch larger than life, as those of the men are


def on_head(x, y, z):
    return HEAD + np.array((x, y, z)) * HEAD_SIZE


EYE = (0.0680, 0.0288, 0.0335)            # in the head's space
BONES = [  # name, parent, place in metres before enlarging; _l bones get a mirrored _r twin
    ("root", None, (0, 0, 0)),
    ("hips", "root", (-0.175, 0, 0.176)),
    ("spine", "hips", (-0.105, 0, 0.181)),
    ("spine2", "spine", (-0.025, 0, 0.181)),
    ("spine3", "spine2", (0.055, 0, 0.181)),
    ("chest", "spine3", (0.130, 0, 0.181)),
    ("neck", "chest", (0.192, 0, 0.206)),
    ("nape", "neck", (0.230, 0, 0.262)),
    ("head", "nape", HEAD),
    ("jaw", "head", on_head(0.046, 0, -0.006)),
    ("tongue", "jaw", on_head(0.118, 0, -0.018)),
    ("eye_l", "head", on_head(*EYE)),
    ("lid_l", "head", on_head(*EYE)),
    ("ear_l", "head", on_head(0.016, 0.037, 0.050)),
    ("eartip_l", "ear_l", on_head(0.027, 0.066, 0.006)),
    ("tag", "neck", (0.2480, 0, 0.2085)),
    ("arm_l", "chest", (0.172, 0.045, 0.183)),
    ("fore_l", "arm_l", (0.134, 0.058, 0.098)),
    ("foot_l", "fore_l", (0.161, 0.056, 0.036)),
    ("thigh_l", "hips", (-0.185, 0.046, 0.171)),
    ("shin_l", "thigh_l", (-0.146, 0.060, 0.106)),
    ("hock_l", "shin_l", (-0.226, 0.057, 0.059)),
    ("hind_l", "hock_l", (-0.217, 0.057, 0.015)),
    ("tail1", "hips", (-0.256, 0, 0.196)),
    ("tail2", "tail1", (-0.314, 0, 0.190)),
    ("tail3", "tail2", (-0.372, 0, 0.196)),
    ("tail4", "tail3", (-0.425, 0, 0.218)),
]
FIGURE = {                                # what the renderer has to know about a body that is not a person's
    "middle": "spine2",                                               # the bone in the middle of her
    "radius": 0.62,                                                   # metres from there that hold all of her: the size of her shadow maps
    "touching": {"spine2": 0.17, "foot_l": 0.06, "foot_r": 0.06, "hind_l": 0.06, "hind_r": 0.06},      # what darkens the floor
    "heights": [0.08, 0.22, 0.40],                                    # where it is asked which lamps see her
    "blend": 0.28,                                                    # seconds from one clip to the next: she sits down, she does not snap
    "slowly": {"lie": 0.6, "sleep": 0.9, "lie_wag": 0.4, "lie_stroke": 0.5},       # and longer for some: she lifts her head still half asleep
}
TAIL_END = np.array((-0.470, 0, 0.250))


class Rig:
    def __init__(self):
        self.names, self.parent, self.pos, self.scale = [], [], [], 1.0
        for name, parent, pos in BONES:
            for side in ("_l", "_r") if name.endswith("_l") else ("",):
                twin = lambda n: n[:-2] + side if n and n.endswith("_l") else n
                self.names.append(twin(name))
                self.parent.append(-1 if parent is None else self.names.index(twin(parent)))
                self.pos.append(np.array(pos, float) * (1, -1 if side == "_r" else 1, 1))

    def at(self, name):
        return self.pos[self.names.index(name)]

    def segments(self):
        """Bone name -> list of (from, to, thickness), for rig.body_weights: only the bones that move the skin of the body."""
        at, out = self.at, {}
        line = ["hips", "spine", "spine2", "spine3", "chest"]
        for a, b in zip(line, line[1:]):
            out[a] = [(at(a) + (0.012, 0, -0.01), at(b) - (0.012, 0, 0.01), 0.066)]
        out["hips"].append((at("tail1") + (0.02, 0, -0.01), at("hips"), 0.056))
        out["chest"] = [(at("chest") + (0.010, 0, -0.012), at("neck") + (0.0, 0, -0.045), 0.074)]
        out["neck"] = [(at("neck") + (0.006, 0, 0.012), at("nape") - (0.004, 0, 0.008), 0.050)]
        out["nape"] = [(at("nape") + (0.004, 0, 0.008), at("head") - (0.004, 0, 0.012), 0.045)]
        out["head"] = [(on_head(0.012, 0, 0.012), on_head(0.055, 0, 0.014), 0.050), (on_head(0.055, 0, 0.012), on_head(0.16, 0, -0.01), 0.032)]
        tail = [at(f"tail{k}") for k in range(1, 5)] + [TAIL_END]
        for k in range(4):
            out[f"tail{k + 1}"] = [(tail[k] - ((0.006, 0, 0) if k == 0 else 0), tail[k + 1], 0.013 - 0.002 * k)]
        for t in "lr":
            a, b, c = (at(n + t) for n in ("arm_", "fore_", "foot_"))
            out["arm_" + t] = [(a + (b - a) * 0.40, b, 0.030)]
            out["fore_" + t] = [(b + (c - b) * 0.05, c, 0.024)]
            out["foot_" + t] = [(c - (0, 0, 0.008), (c[0] + 0.004, c[1], 0.014), 0.020), ((c[0] + 0.004, c[1], 0.012), (c[0] + 0.034, c[1], 0.010), 0.017)]
            a, b, c, d = (at(n + t) for n in ("thigh_", "shin_", "hock_", "hind_"))
            out["thigh_" + t] = [(a + (b - a) * 0.12, b, 0.046)]
            out["shin_" + t] = [(b, c, 0.023)]
            out["hock_" + t] = [(c, d + (0, 0, 0.010), 0.017)]
            out["hind_" + t] = [(d - (0.004, 0, 0.004), d + (0.036, 0, -0.006), 0.017)]
        return out
