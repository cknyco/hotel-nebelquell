"""Builds the characters into web/assets/chars. Usage: python src/chars.py [name ...]"""
import subprocess
import sys
from multiprocessing.pool import ThreadPool

import charfile

NAMES = ("jhon", "christoph", "steeped_a", "steeped_b", "steeped_c", "steeped_d", "glocke", "guilty", "olivia")


def build(name):
    if name in ("guilty", "olivia"):
        import masked
        import olivia
        return {"guilty": masked, "olivia": olivia}[name].write()
    if name in ("jhon", "christoph"):
        import anims_christoph
        import anims_jhon
        import people
        rig, parts, face = people.build(name)
        clips = (anims_jhon.build(rig, face, anims_christoph.hug("jhon")) if name == "jhon"
                 else anims_christoph.build(rig, face))
    else:
        import foes
        rig, parts, clips = foes.build(name)
    charfile.write(name, rig, parts, clips)


if __name__ == "__main__":
    names = sys.argv[1:] or NAMES
    if len(names) == 1:
        build(names[0])
    else:                                                     # one process each: they need no common state. Three at a time, or the Mac freezes
        with ThreadPool(3) as pool:
            sys.exit(max(pool.map(lambda n: subprocess.call([sys.executable, __file__, n]), names)))
