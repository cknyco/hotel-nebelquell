"""Nose and lips: what a profile has in front of the plain rings of the head. Units in the data are millimetres."""
import numpy as np

from faces import bump, smooth


def hill(y, z, centre, size):
    """How far forward an egg-shaped lump reaches at the places y, z. Beside the lump it falls away steeply."""
    q = 1 - ((y - centre[1]) / size[1]) ** 2 - ((z - centre[2]) / size[2]) ** 2
    return centre[0] + size[0] * np.where(q > 0, np.sqrt(np.maximum(q, 0)), 2 * q)


def join(a, b, k):
    """The one further forward of two surfaces, with a rounded valley of about k between them."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def add(p, ring, index, face):
    """Adds the bridge with its tip and wings, the lips and the chin to the half grid p (rows, columns, 3) in metres."""
    rows = np.arange(len(p))
    names = [n for n, _ in face["nose"]]
    half = np.interp(rows, [index[n] for n in names], [w for _, w in face["nose"]]) / 1000 * 1.6
    dx, dz = ring["fx"] - p[:, 0, 0], ring["fz"] - p[:, 0, 2]
    y, front = p[..., 1], (p[..., 0] > -0.045)                # the back of the head has small y as well
    in_nose = (rows <= index["subnasal"])[:, None]
    shape = bump(y / half[:, None]) ** 1.3 * front
    # the lips grow thinner towards the corners of the mouth, so the profile between their edges is squeezed there
    share = np.clip(y * 1000 / face["mouth_y"], 0, 1.3)
    thin = 1 - 0.75 * np.clip(share, 0, 1) ** 2
    first, middle, height = index["subnasal"], ring["fz"][index["mouth"]], ring["fz"][:, None]
    edge = np.where(height > middle, ring["fz"][index["lip_top"]] - middle, middle - ring["fz"][index["sulcus"]])
    off = np.abs(height - middle)
    at = middle + np.sign(height - middle) * np.where(off < edge * thin, off / thin, off + edge * (1 - thin))
    line_z = np.concatenate([ring["fz"][first] + np.array((0.016, 0.012, 0.008, 0.004)), ring["fz"][first:]])
    line_x = np.concatenate([dx[first] * np.array((0, 0.15, 0.5, 0.85)), dx[first:]])
    chin = np.interp(-at, -line_z, line_x) * bump(share / 1.2) * front
    p[..., 0] += np.where(in_nose, np.maximum(dx[:, None] * shape, chin), chin)
    low = smooth(first - 9, first, rows)[:, None]             # from the nose's width to that of the lips, row by row
    p[..., 2] += dz[:, None] * (shape * (1 - low) + bump(share / 1.3) * front * low)
    x, y, z = (p[..., k] * 1000 for k in range(3))
    for lump, k in (("tip", 5.0), ("wing", 2.6)):
        out = join(x, hill(y, z, *face[lump]), k)
        x = np.where(front & (rows <= index["lip_top"])[:, None], out, x)
    p[..., 0] = x / 1000
