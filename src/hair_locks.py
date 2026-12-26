"""Jhon's locks: the large waves of hair_waves.py and the loose tips of hair_tips.py, laid on the surface of his hair."""
import numpy as np

import hair_tips
import hair_waves
import images                                                 # loads bpy, which brings mathutils along
from mathutils import kdtree
from parts import Part, merge


class Surface:
    """The hair's surface as points with normals, to walk on. rim: how far down each point lies, 1 at the hairline."""

    def __init__(self, points, normals, finer=3):
        rows, cols = points.shape[:2]
        v, u = np.meshgrid(np.linspace(0, rows - 1, (rows - 1) * finer + 1), np.linspace(0, cols - 1, (cols - 1) * finer + 1), indexing="ij")
        self.p, self.n = (images.sample(a, np.stack([u, v], -1)).reshape(-1, 3) for a in (points, normals))

        self.uv = np.stack([u / (cols - 1), v / (rows - 1)], -1).reshape(-1, 2)
        self.tree, self.inner = self.lookup(np.arange(len(self.p))), self.lookup(np.flatnonzero(self.uv[:, 1] < 0.84))

    def lookup(self, ids):
        tree = kdtree.KDTree(len(ids))
        for i in ids:
            tree.insert(self.p[i], i)
        tree.balance()
        return tree

    def nearest(self, q, inner=False):
        """Index of the nearest point for each of q; inner: not at the hairline."""
        tree = self.inner if inner else self.tree
        return np.array([tree.find(p)[1] for p in q.reshape(-1, 3).tolist()])

    def onto(self, q):
        """Puts points on the surface. Returns them and the normals there."""
        i = self.nearest(q)
        n = self.n[i].reshape(q.shape)
        return q - n * ((q - self.p[i].reshape(q.shape)) * n).sum(-1, keepdims=True), n


def build(points, normals, cams, paint, share, skin):
    """All locks as one part: the large waves, then the loose tips, both traced from the drawings. share: how much of the hair's
    picture, from the top, belongs to the hair under them; below it lie the strands that the locks wear. skin: points and normals."""
    surface = Surface(points, normals)
    locks = hair_waves.build(cams, surface) + hair_tips.build(cams, surface, skin)
    v, f, uv, n = zip(*locks)
    part = Part("locks", *merge(list(zip(v, f, uv))), paint)
    part.uv = part.uv * [1, 1 - share] + [0, share]
    part.n = np.concatenate(n)
    return part
