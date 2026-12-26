"""Cuts the speaker portraits out of the anchor pictures: head and neck, without the name text and the white page."""
import pathlib

import numpy as np

import images

ROOT = pathlib.Path(__file__).parent.parent
SIZE = 640
SPAN = 780                                                    # pixels of the anchor that each portrait shows
CORNER = {  # top left corner of the square, so that all heads sit at the same place
    "jhon_front": (115, 108), "jhon_three_quarter": (122, 108), "jhon_side": (105, 108),
    "christoph_front": (108, 122), "christoph_three_quarter": (138, 122), "christoph_side": (95, 100),
}
LENSES = {"christoph_three_quarter": [(295, 460)], "christoph_side": [(234, 430)]}   # page seen through the glasses


def cut_out(name):
    """The anchor as RGBA: outline pixels take the colour of the drawing just inside, so no white fringe is left."""
    a = images.load(ROOT / f"anchors/{name}.png")[..., :3]
    person = images.foreground(a, LENSES.get(name, ()))
    solid = images.blur(person.astype(np.float32)[..., None], 1.6)[..., 0]
    inside = solid > 0.985
    colour = np.where(inside[..., None], a, images.fill(a, inside))
    # an edge pixel is a mix of drawing and white page: solve for the share of the drawing
    cover = ((1 - a) * (1 - colour)).sum(2) / np.maximum(((1 - colour) ** 2).sum(2), 0.02)
    alpha = np.where(inside, 1, np.clip(cover * 1.1 - 0.08, 0, 1) * (solid > 0.02))
    return np.concatenate([colour, alpha[..., None].astype(np.float32)], 2)


def main():
    out = ROOT / "web/assets/portraits"
    out.mkdir(parents=True, exist_ok=True)
    step = SPAN / SIZE
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    for name, (x, y) in CORNER.items():
        a = cut_out(name)
        a[..., :3] *= a[..., 3:]
        a = images.blur(a, step * 0.35)
        b = images.sample(a, np.stack([x + (xx + 0.5) * step - 0.5, y + (yy + 0.5) * step - 0.5], -1))
        b[..., :3] /= np.maximum(b[..., 3:], 1e-3)
        images.save(out / f"{name}.webp", b, 92)
        print(name, b.shape)


if __name__ == "__main__":
    main()
