"""The Steeped and Herr Glocke: which module builds whom.

Usage: python src/foes.py steeped_a ...     writes only the dance anew into finished files; everything before it in them stays as it is
"""
import json
import sys

import anims_glocke
import anims_steeped
import charfile
import glocke
import steeped
import steeped_ball


def stance(name):
    """How he stands when nothing happens. Stalactites hang straight down in this pose."""
    return anims_glocke.STAND if name == "glocke" else anims_steeped.posture(anims_steeped.KIND[name])


def mesh(name):
    return {"glocke": glocke, steeped_ball.NAME: steeped_ball}.get(name, steeped).mesh(name, stance(name))


def clips(name, rig):
    return (anims_glocke if name == "glocke" else anims_steeped).build(name, rig)


def build(name):
    rig, parts = mesh(name)
    return rig, parts, clips(name, rig)


def add_dance(name):
    """The dance is the last clip of a file, so it can be put there and exchanged without building the body again."""
    info, data = charfile.OUT / f"{name}.json", charfile.OUT / f"{name}.bin"
    meta, raw = json.loads(info.read_text()), data.read_bytes()
    old = meta["clips"].pop("dance", None)
    raw = raw[:old["offset"]] if old else raw
    rig = steeped.frame(name)[0]
    c = anims_steeped.dance(rig, anims_steeped.KIND[name])
    meta["clips"]["dance"] = {"fps": c["fps"], "frames": len(c["frames"]), "loop": True, "offset": len(raw)}
    data.write_bytes(raw + charfile.local_clip(rig, c["frames"]).tobytes())
    info.write_text(json.dumps(meta, separators=(",", ":")))
    print(name, "dances,", len(c["frames"]), "frames")


if __name__ == "__main__":
    for one in sys.argv[1:]:
        add_dance(one)
