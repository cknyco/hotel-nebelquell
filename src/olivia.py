"""Olivia, the dachshund. Usage: python src/olivia.py  -> web/assets/chars/olivia.json, .bin and .webp"""
import numpy as np

import body
import charfile
import olivia_coat
import olivia_parts
import olivia_shape
import sdf
from olivia_rig import FIGURE, SCALE, Rig
from rig import body_weights

FINE, TRIANGLES = 0.0020, 18000          # step of the grid in metres, and triangles of her body


def skin(rig):
    """Body and lower jaw, painted, with weights."""
    shape = olivia_shape.body(rig)
    v, f = body.simplify(*sdf.mesh(shape, (-0.50, -0.13, -0.006), (0.47, 0.13, 0.45), FINE), TRIANGLES)
    n = body.vertex_normals(v, f)
    weights = body_weights(rig, v, f)
    paint = lambda p, m: olivia_coat.mix(olivia_coat.coat(p, m), olivia_coat.BLACK * 1.6, 0.85 * olivia_coat.claws(p, rig))
    coat = olivia_coat.baked("coat", v, f, n, shape, paint, 1500)
    coat.weights = {k: w[coat.ids] for k, w in weights.items()}

    v, f = body.simplify(*sdf.mesh(olivia_shape.jaw, (0.29, -0.04, 0.27), (0.45, 0.04, 0.33), 0.0016), 900)
    n = body.vertex_normals(v, f)

    def mouth(p, m):
        c = olivia_coat.coat(p, np.minimum(m, (1, 1, 0.2)))
        return olivia_coat.mix(c, olivia_coat.GUMS, olivia_coat.smooth(0.55, 0.80, m[:, 2]))
    jaw = olivia_coat.baked("jaw", v, f, n, olivia_shape.jaw, mouth, 256, share=0)
    jaw.weights = {"jaw": np.ones(len(jaw.v))}
    return shape, [coat, jaw]


def figure():
    """Returns (rig, parts) at the size of a real dachshund."""
    rig = Rig()
    shape, parts = skin(rig)
    parts += [olivia_parts.ear("l"), olivia_parts.ear("r"), olivia_parts.tongue()]
    for side in "lr":
        parts += [olivia_parts.eye(side), olivia_parts.lid(side)]
    parts += olivia_parts.collar(shape, lambda v, f: body_weights(rig, v, f, rounds=2))
    return rig, parts


def write():
    """Builds her and writes her files, enlarged by SCALE."""
    import olivia_anims
    rig, parts = figure()
    clips = olivia_anims.build(rig, SCALE)
    for p in parts:
        p.v = p.v * SCALE
    rig.pos = [p * SCALE for p in rig.pos]
    for c in clips.values():
        c["frames"] = [(R, P * SCALE) for R, P in c["frames"]]
        if "speed" in c:
            c["speed"] = round(c["speed"] * SCALE, 6)
    charfile.write("olivia", rig, parts, clips, extra=lambda at, parts: {"figure": FIGURE})


if __name__ == "__main__":
    write()
