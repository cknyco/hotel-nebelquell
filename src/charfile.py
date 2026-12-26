"""Writes and reads the character format: <name>.json, <name>.bin (little endian) and <name>.webp.

Texture coordinates have their origin at the top left of the picture (no flip on upload in WebGL).
"""
import json
import pathlib

import numpy as np

import images
from body import vertex_normals
from parts import pack
from rig import top_four

OUT = pathlib.Path(__file__).parent.parent / "web/assets/chars"


def smooth_normals(v, f):
    """Normals shared by all vertices at the same place, so that texture seams do not show in the light."""
    _, same = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    same = same.reshape(-1)
    n = np.zeros((same.max() + 1, 3))
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, same[f[:, k]], face)
    return (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12))[same]


def quaternions(R):
    """Rotation matrices (..., 3, 3) to xyzw."""
    m = np.asarray(R)
    t = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2],
                  1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a, b, c = m[..., 2, 1], m[..., 0, 2], m[..., 1, 0]
    d, e, f = m[..., 1, 2], m[..., 2, 0], m[..., 0, 1]
    rows = np.stack([np.stack([t[..., 0], c + f, b + e, a - d], -1), np.stack([c + f, t[..., 1], a + d, b - e], -1),
                     np.stack([b + e, a + d, t[..., 2], c - f], -1), np.stack([a - d, b - e, c - f, t[..., 3]], -1)], -2)
    q = np.take_along_axis(rows, k[..., None, None], -2)[..., 0, :]
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def local_clip(rig, frames):
    """Global rotations and positions per frame to local translation and quaternion, (frames, bones, 7) float32."""
    R = np.array([r for r, _ in frames])
    P = np.array([p for _, p in frames])
    lr, lt = R.copy(), P.copy()
    for i, p in enumerate(rig.parent):
        if p >= 0:
            inv = np.swapaxes(R[:, p], 1, 2)
            lr[:, i] = inv @ R[:, i]
            lt[:, i] = np.einsum("fij,fj->fi", inv, P[:, i] - P[:, p])
    q = quaternions(lr)
    for k in range(1, len(q)):                                # keep neighbours on the same side for blending
        q[k] *= np.where((q[k] * q[k - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return np.concatenate([lt, q], -1).astype("<f4")


def write(name, rig, parts, clips, size=2048, extra=None):
    """clips: name -> dict(fps, loop, frames=[(R, P)], and speed in m/s for steps). Returns the triangle count."""
    atlas, used = pack(parts, size)
    v = np.concatenate([p.v for p in parts])
    at = np.cumsum([0] + [len(p.v) for p in parts])
    f = np.concatenate([p.f + a for p, a in zip(parts, at)])
    n = np.concatenate([p.n if hasattr(p, "n") else smooth_normals(p.v, p.f) for p in parts])
    n = np.where(np.linalg.norm(n, axis=1, keepdims=True) > 0.5, n, (0.0, 0.0, 1.0))      # slivers have no direction
    uv = np.concatenate([p.uv for p in parts])
    joints, weights = zip(*[top_four(rig, p.weights, len(p.v)) for p in parts])
    blob, offset = [], [0]

    def put(a):
        here = offset[0]
        blob.append(a.tobytes())
        offset[0] += a.nbytes
        return here

    meta = {"vertexCount": len(v), "indexCount": int(f.size), "bones": [], "attributes": {}, "indices": {}, "clips": {}}
    for bone, parent, pos in zip(rig.names, rig.parent, rig.pos):
        inv = np.eye(4)
        r = rig.grip if bone == "grip_r" else np.eye(3)
        inv[:3, :3], inv[:3, 3] = r.T, -r.T @ pos
        meta["bones"].append({"name": bone, "parent": parent, "inverseBind": [round(x, 7) + 0.0 for x in inv.T.ravel()]})
    for key, a in (("position", v.astype("<f4")), ("normal", n.astype("<f4")), ("uv", uv.astype("<f4")),
                   ("joints", np.concatenate(joints)), ("weights", np.concatenate(weights))):
        meta["attributes"][key] = {"offset": put(a)}
    meta["indices"]["offset"] = put(f.astype("<u4"))
    for key, c in clips.items():
        entry = {"fps": c["fps"], "frames": len(c["frames"]), "loop": c["loop"],
                 "offset": put(local_clip(rig, c["frames"]))}
        if "speed" in c:
            entry["speed"] = c["speed"]
        meta["clips"][key] = entry
    meta.update(extra(at, parts) if extra else {})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(meta, separators=(",", ":")))
    (OUT / f"{name}.bin").write_bytes(b"".join(blob))
    images.save(OUT / f"{name}.webp", atlas, 88)
    print(f"{name}: {len(f)} triangles, {len(v)} vertices, {len(rig.names)} bones, {len(clips)} clips, atlas {used:.0%}, "
          f"{offset[0] / 1e6:.1f} MB")
    return len(f)


class Model:
    """A written character, read back from its files."""

    def __init__(self, name):
        self.meta = m = json.loads((OUT / f"{name}.json").read_text())
        self.raw = raw = (OUT / f"{name}.bin").read_bytes()
        n, a = m["vertexCount"], m["attributes"]
        get = lambda key, kind, k: np.frombuffer(raw, kind, n * k, a[key]["offset"]).reshape(n, k)
        self.v, self.n, self.uv = get("position", "<f4", 3), get("normal", "<f4", 3), get("uv", "<f4", 2)
        self.joints, self.weights = get("joints", "u1", 4), get("weights", "u1", 4) / 255.0
        self.f = np.frombuffer(raw, "<u4", m["indexCount"], m["indices"]["offset"]).reshape(-1, 3)
        self.inverse = np.array([b["inverseBind"] for b in m["bones"]]).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.names = [b["name"] for b in m["bones"]]

    def frames(self, clip):
        c, b = self.meta["clips"][clip], len(self.names)
        return np.frombuffer(self.raw, "<f4", c["frames"] * b * 7, c["offset"]).reshape(-1, b, 7)

    def bones(self, clip, frame):
        """World matrices of all bones."""
        out = np.zeros((len(self.names), 4, 4))
        for i, (row, b) in enumerate(zip(self.frames(clip)[frame], self.meta["bones"])):
            x, y, z, w = row[3:]
            m = np.eye(4)
            m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
            m[:3, 3] = row[:3]
            out[i] = out[b["parent"]] @ m if b["parent"] >= 0 else m
        return out

    def posed(self, clip, frame):
        """Skinned vertex positions."""
        m = self.bones(clip, frame) @ self.inverse
        p = np.concatenate([self.v, np.ones((len(self.v), 1))], 1)
        return np.einsum("vk,vkij,vj->vi", self.weights, m[self.joints], p)[:, :3]
