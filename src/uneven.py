"""No face is even: gives both halves of Jhon's face the places that his front drawing has for each of them."""
import numpy as np

import facetex
from faces import project, smooth

SIZE, STIFF = 0.020, 0.6                                      # reach of a mark in metres; more stiffness moves less


def apply(person, cams, landmarks, head):
    """Adds head["uneven"], the movement of any point near the face, and moves head["grid"] by it."""
    here, there = facetex.marks(person, cams, landmarks, head, "front")
    cam = cams["front"]
    origin = project(cam, np.zeros(3))[0]
    axes = np.stack([project(cam, e)[0] - origin for e in np.eye(3)[1:]], 1)      # how y and z show in the picture
    want = np.linalg.solve(axes, (there - project(cam, here)[0]).T).T
    want *= np.minimum(1, 0.005 / np.maximum(np.linalg.norm(want, axis=1, keepdims=True), 1e-9))
    hill = lambda q: np.exp(-((q[:, None, 1:] - here[None, :, 1:]) ** 2).sum(2) / (2 * SIZE ** 2))
    force = np.linalg.solve(hill(here) + STIFF * np.eye(len(here)), want)

    def move(p):
        q = np.asarray(p, float).reshape(-1, 3)
        yz = (hill(q) @ force) * smooth(-0.045, -0.010, q[:, :1])
        return np.concatenate([0 * q[:, :1], yz], 1).reshape(np.shape(p))
    head["uneven"] = move
    head["grid"] = head["even"] + move(head["even"])
