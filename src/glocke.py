"""Herr Glocke: a bath attendant of 2.3 m who has worn a spa bell for sixty years. Broad, neckless, limed over."""
import numpy as np

import body
import crust
import crust_pieces
import foe_hands
import foe_lining
import glocke_bell
import glocke_chain
import sdf
from body import Limb
from charfile import smooth_normals
from clothes import Man, both, cloth, skirted, wrinkles
from heads import smooth
from outfits import rgb
from parts import Part, tube
from rig import Rig, body_weights, spread
from sdf import blend, capsule, ellipsoid

FRAME = 2.22                                                  # the man under the bell
HAND = 1.50                                                   # size of his hands against those of others
SEAT = (0.095, 0, 2.065)                                      # middle of the bell's rim: clear of the shoulders all round
BELT, HEM = 1.215, 0.41
SHIRT, APRON, LEATHER = rgb(0.74, 0.69, 0.56), rgb(0.225, 0.155, 0.100), rgb(0.135, 0.095, 0.068)
EDGES = {"apron": 0.007, "straps": 0.012}                     # metres that their colours run past their edges, to cover the steps
# height, middle, half depth, half width: a barrel that grows broader up to the shoulders and leans into a hump
TRUNK = [(1.05, -0.010, 0.150, 0.215), (1.17, 0.015, 0.188, 0.254), (1.32, 0.034, 0.218, 0.284), (1.48, 0.005, 0.216, 0.316),
         (1.62, -0.045, 0.214, 0.346), (1.725, -0.082, 0.195, 0.350), (1.785, -0.102, 0.160, 0.306), (1.838, -0.108, 0.112, 0.218),
         (1.875, -0.108, 0.060, 0.110)]
# stiff folds of the apron: where they stand (angle from the front), how wide and how far out
FOLDS = [(-1.62, 0.24, 0.045), (-1.20, 0.19, 0.072), (-0.84, 0.15, 0.048), (-0.47, 0.21, 0.084), (-0.08, 0.16, 0.052),
         (0.26, 0.19, 0.078), (0.70, 0.22, 0.060), (1.10, 0.17, 0.080), (1.52, 0.24, 0.050)]


def outfit(rig):
    """Layers, colours and scale of the clothed body."""
    m = Man(rig, 1.30)
    s, (sx, sy, sz) = m.s, m.shoulder

    @crust.remember
    def trunk(p):
        q = both(p)
        d = sdf.stack(p, TRUNK, 2.4)
        d = blend(d, capsule(q, (-0.10, 0.07, 1.770), (sx - 0.02, sy - 0.03, sz - 0.002), 0.105, 0.108), 0.06)
        d = blend(d, ellipsoid(q, (0.085, 0.138, 1.565), (0.110, 0.150, 0.125)), 0.05)
        return blend(d, ellipsoid(q, (sx, sy + 0.01, sz - 0.035), (0.128, 0.122, 0.132)), 0.05)

    @crust.remember
    def bodice(p):
        """The shirt without its sleeves; it strains across his chest."""
        pull = wrinkles(p, (0.1, 0.25, 1), 0.052, 2.6, 93)
        return trunk(p) - 0.006 - 0.009 * pull * (1 + 1.2 * np.exp(-((np.abs(p[:, 1]) - 0.27) / 0.09) ** 2))

    def shirt(p):
        q = both(p)
        end = m.shoulder + (m.elbow - m.shoulder) * 0.80
        arm = blend(capsule(q, m.shoulder, end, 0.112, 0.098), ellipsoid(q, m.shoulder + (end - m.shoulder) * 0.62, (0.108, 0.100, 0.12)), 0.03)
        axis = (end - m.shoulder) / np.linalg.norm(end - m.shoulder)
        d = blend(bodice(p), np.maximum(arm - 0.008 * wrinkles(q, axis, 0.040, 2.0, 92), (q - end) @ axis), 0.05)
        t = (q - end) @ axis
        rolls = np.maximum(sdf.norm(q - end - t[:, None] * axis) - 0.113 - 0.006 * sdf.value_noise(q * 1.0, 0.045, 85), np.abs(t + 0.024) - 0.040)
        return np.maximum(blend(d, rolls - 0.006 * wrinkles(q, axis, 0.026, 3.0, 94), 0.010), 1.08 - p[:, 2])

    def arms(p):
        q = both(p)
        way = m.wrist - m.elbow
        d = capsule(q, m.elbow - (m.elbow - m.shoulder) * 0.15, m.elbow + way * 0.1, 0.078, 0.082)
        d = blend(d, capsule(q, m.elbow, m.wrist, 0.078, 0.060), 0.03)
        d = blend(d, ellipsoid(q, m.elbow + way * 0.34 + (0.014, 0, 0), (0.094, 0.098, 0.115)), 0.04)
        return d - 0.0035 * np.abs(sdf.value_noise(q * [1, 1, 0.4], 0.03, 95))             # cords of muscle

    @crust.remember
    def skirt(p):
        """The hanging part of the apron as a surface: distance, angle from the front, and how far a fold stands out (0..1)."""
        t = np.clip((BELT - p[:, 2]) / (BELT - HEM), 0, 1)
        ax, ay = 0.236 + 0.050 * t ** 0.8, 0.296 + 0.055 * t ** 0.8
        g = np.arctan2(p[:, 1] / ay, (p[:, 0] - 0.012) / ax)
        bent = g + 0.07 * np.sin(p[:, 2] * 8 + g * 2) * t     # stiff cloth breaks instead of bending: sharp crests, straight flanks
        fold = np.max([out * np.clip(1 - np.abs(bent - at) / wide, 0, 1) for at, wide, out in FOLDS], axis=0)
        fold = fold * smooth(-0.05, 0.40, t) * (0.72 + 0.28 * t)
        dent = 0.011 * smooth(-0.1, 0.9, sdf.value_noise(p * [1, 1, 1.5], 0.095, 98)) * smooth(0.1, 0.4, t)
        d = (np.hypot((p[:, 0] - 0.012) / ax, p[:, 1] / ay) - 1) * ax * 0.96 - (fold - dent) * 0.85
        return d, g, fold / 0.08

    def apron(p):
        z = p[:, 2]
        low, g, _ = skirt(p)
        bib = np.minimum(bodice(p) - 0.013, trunk(p) - 0.024 - 0.005 * wrinkles(p, (0.2, 0, 1), 0.05, 1.8, 97))
        sheet = np.where(z < BELT, np.minimum(low, bib + 0.03), bib)
        wide = np.interp(z, [0.4, 1.13, 1.27, 1.46, 1.645], [2.02, 1.95, 1.18, 0.86, 0.62])
        d = np.maximum(sheet, (np.abs(g) - wide) * 0.17)
        ragged = HEM + 0.016 * np.sin(g * 5 + 1) + 0.012 * sdf.value_noise(p * [1, 1, 0], 0.05, 99)
        d = np.maximum(d, np.maximum(ragged - z, z - 1.645 - 0.02 * np.cos(g * 3)))
        return np.maximum(d, -(sheet + 0.024))                # a sheet, open behind

    def straps(p):
        z = p[:, 2]
        on = np.minimum(bodice(p) - 0.019, trunk(p) - 0.029)
        front, back = 0.145 + 0.10 * (z - 1.595), 0.185 - 0.52 * (1.905 - z)
        off = np.where(p[:, 0] > -0.04, np.abs(np.abs(p[:, 1]) - front), np.minimum(np.abs(p[:, 1] - back), np.abs(p[:, 1] + back)))
        up = np.maximum(off - 0.030, np.where(p[:, 0] > -0.04, 1.585, BELT) - z)
        round_ = np.minimum(on, skirt(p)[0] - 0.016)
        return np.minimum(np.maximum(on, up), np.maximum(round_, np.abs(z - BELT - 0.01) - 0.040))

    def boot(p):
        q = both(p)
        shaft = capsule(q, m.ankle, m.knee - (0, 0, 0.10), 0.088, 0.104)
        cuff = np.maximum(capsule(q, m.ankle, m.knee, 0.102, 0.116), np.abs(p[:, 2] - m.knee[2] + 0.075) - 0.030)
        d = np.minimum(blend(m.boots(p)[0] - 0.014, shaft, 0.03), cuff)
        return np.maximum(d - 0.004 * wrinkles(q, (0, 0, 1), 0.035, 3.0, 87), 0.012 - p[:, 2])

    layers = {"shirt": shirt, "arms": arms, "apron": apron, "straps": straps, "trousers": m.legs, "boot": boot,
              "sole": lambda p: np.maximum(m.boots(p)[1] - 0.013, 0.001 - p[:, 2])}
    left, right = m.shoulder * [1, 1, 1], m.shoulder * [1, -1, 1]
    hem = [(np.array((0.36, y, HEM)), np.array((x, w, HEM)), 0.10, 0.50) for y, x, w in ((0, 0.1, 0.40), (0, 0.1, -0.40))]
    scale = crust.Growth([(np.array((-0.13, -0.19, 1.875)), right + (-0.02, -0.03, 0.085), 0.24, 1.05),
                          (np.array((-0.13, 0.20, 1.875)), left + (-0.02, 0.02, 0.085), 0.18, 0.95),
                          (np.array((-0.27, -0.12, 1.795)), np.array((-0.25, 0.05, 1.680)), 0.19, 0.60),
                          (m.elbow * [1, -1, 1], m.wrist * [1, -1, 1], 0.17, 0.80), (m.elbow, m.wrist, 0.15, 0.62),
                          (m.ankle * [1, 1, 0.3], m.ankle * [1, 1, 0.3] + (0.12, 0.02, 0), 0.15, 0.80),
                          (m.ankle * [1, -1, 0.3], m.ankle * [1, -1, 0.3] + (0.12, -0.02, 0), 0.16, 0.90)] + hem, 95)

    def base(name, p, n, limb, t, g):
        if name == "shirt":
            c = crust.creased(crust.soaked(cloth(SHIRT, p, 91, 0.10), p, 91, 1.1, 1.55), p, 101, 0.046, 0.34)
            under = np.hypot(p[:, 0] - SEAT[0], p[:, 1]) / 0.34
            return c * (1 - 0.72 * smooth(1.50, 1.72, p[:, 2]) * smooth(0.95, 0.55, under) * smooth(-0.04, 0.03, p[:, 0]))[:, None]   # the shadow of the bell
        if name == "arms":
            return crust.drowned_skin(p, 92, 0.92)
        if name == "apron":
            fold = sdf.value_noise(p * [1, 1, 0.22], 0.055, 96)
            c = cloth(APRON, p, 94, 0.06) * (0.92 + 0.26 * fold + 0.12 * sdf.value_noise(p, 0.018, 97))[:, None]
            near, second, own = crust.shards(p * [1, 1, 0.6], 0.042, 98)                   # old wax, cracked and rubbed pale
            wax = smooth(0.05, 0.0, second - near) * 0.30 + 0.16 * smooth(0.55, 1.0, own) + 0.30 * smooth(0.35, 0.9, fold)
            c = c + (rgb(0.52, 0.44, 0.33) - c) * (wax * 0.55)[:, None]
            out = np.where(p[:, 2] < BELT, skirt(p)[2], 0.45)                               # crests worn pale, valleys black with damp
            c = c * (0.42 + 0.95 * np.clip(out, 0, 1))[:, None] + 0.055 * smooth(0.75, 1.0, out)[:, None]
            tide = np.clip(smooth(0.74, 0.44, p[:, 2] + 0.10 * sdf.value_noise(p * [1, 1, 0], 0.09, 99)), 0, 1)
            seam = np.abs(p[:, 2] - HEM - 0.045) < 0.003
            c = c * (1 - 0.35 * tide)[:, None] + crust.BONE * (0.17 * tide * smooth(-0.1, 0.8, fold + 0.3))[:, None]
            return np.where(seam[:, None], c * 0.45, c)
        if name == "straps":
            c = cloth(LEATHER, p, 99, 0.10)
            z = np.abs(p[:, 2] - BELT - 0.01)
            wide = np.abs(p[:, 1])
            buckle = (wide < 0.058) & (z < 0.038) & (p[:, 0] > 0) & ~((wide < 0.036) & (z < 0.020))
            return np.where(buckle[:, None], glocke_bell.WORN * 0.85, c)
        if name == "trousers":
            return crust.soaked(cloth(rgb(0.155, 0.160, 0.165), p, 89, 0.08), p, 89, 0.4, 1.0)
        c = rgb(0.085, 0.088, 0.084) if name == "boot" else rgb(0.05, 0.05, 0.048)
        shine = 0.6 + 0.9 * smooth(0.1, 0.8, sdf.value_noise(p * [1, 1, 0.3], 0.05, 86))
        return np.broadcast_to(c, p.shape) * shine[:, None]

    def colour(name, p, *more):
        return scale.paint(base(name, p, *more), p)
    return m, layers, colour, scale


def apron_weights(w, v, f, layers):
    """The apron hangs stiffly from the belt and follows both knees a little."""
    sheet = np.minimum(layers["apron"](v), layers["straps"](v) + 0.004)
    rest = np.minimum.reduce([layers[k](v) for k in ("trousers", "boot", "sole", "shirt", "arms")])
    on = ((sheet < rest) & (v[:, 2] < BELT)).astype(float)
    on = spread(on[:, None], f, len(v), 3)[:, 0] * smooth(BELT + 0.01, BELT - 0.05, v[:, 2])
    side, t = smooth(-0.26, 0.26, v[:, 1]), np.clip((BELT - v[:, 2]) / (BELT - HEM), 0, 1)
    hip, low = 0.14 + 0.80 * smooth(0.58, 0.02, t), 0.38 * smooth(0.60, 1.0, t)
    want = {"hips": hip, "thigh_l": (1 - hip) * side * (1 - low), "thigh_r": (1 - hip) * (1 - side) * (1 - low),
            "shin_l": (1 - hip) * side * low, "shin_r": (1 - hip) * (1 - side) * low}
    return {k: x * (1 - on) + want.get(k, 0) * on for k, x in w.items()}


def throat():
    """The neck that carries the bell: it runs up into the hollow, behind the clapper."""
    z = np.array((1.70, 1.76, 1.82, 1.88, 1.94, 2.00, 2.06, 2.13))
    path = np.stack([np.interp(z, (1.70, 1.82, 1.90, 2.00, 2.13), (-0.150, -0.125, -0.092, -0.060, -0.030)), 0 * z, z], 1)
    wide = np.interp(z, (1.70, 1.82, 1.94, 2.13), (0.230, 0.228, 0.205, 0.170))
    v, f, uv = tube(path, wide, wide * 0.92, up=(1, 0, 0), sides=18)
    n = smooth_normals(v, f)
    if ((v - np.interp(v[:, 2], z, path[:, 0])[:, None] * (1, 0, 0) - (0, 0, 1) * v[:, 2:]) * n).sum() < 0:
        f, n = f[:, ::-1], -n
    h, w = 160, 224
    t, a = (np.mgrid[0:h, 0:w] + 0.5) / [[[h]], [[w]]]
    here = np.interp(t, np.linspace(0, 1, len(z)), np.arange(len(z)))
    ring = v.reshape(len(z), 18, 3)
    low, col = np.minimum(here.astype(int), len(z) - 2), a * 18 - 0.5
    left = np.floor(col).astype(int)
    row = lambda k: ring[k, left % 18] + (ring[k, (left + 1) % 18] - ring[k, left % 18]) * (col - left)[..., None]
    p = (row(low) + (row(low + 1) - row(low)) * (here - low)[..., None]).reshape(-1, 3)
    cords = np.abs(sdf.value_noise(p * [1, 1, 0.12], 0.030, 71))
    c = crust.drowned_skin(p, 72, 0.80) * (0.62 + 0.42 * smooth(0.05, 0.35, cords))[:, None]
    c = crust.Growth([(np.array((-0.20, -0.08, 1.80)), np.array((-0.20, 0.06, 1.84)), 0.16, 0.8)], 73).paint(c, p)
    part = Part("throat", v, f, uv, np.clip(c, 0, 1).reshape(h, w, 3))
    part.n = n
    on = smooth(1.90, 2.03, v[:, 2])
    base = smooth(1.86, 1.76, v[:, 2])
    part.weights = {"chest": base, "neck": (1 - base) * (1 - on), "head": on}
    return part


def lit_by_bell(parts):
    """The light that falls out from under the rim, on throat and chest."""
    for p in parts:
        n = p.n if hasattr(p, "n") else smooth_normals(p.v, p.f)
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        p.n = n * (1 + glocke_bell.shines_on(p.v, n, SEAT))[:, None]
    return parts


def mesh(_name, stance):
    rig = Rig(FRAME, 1.62, 1.10)
    foe_hands.enlarge(rig, HAND)
    m, layers, colour, scale = outfit(rig)
    parts = glocke_bell.build(rig, SEAT) + lit_by_bell([throat()]) + glocke_chain.build(rig, HAND, layers["arms"])
    palms = foe_hands.build(rig, HAND, 90, 0.95, 1000, 0.92)
    grown = scale.grown(layers)
    limbs, _ = m.limbs(1.03, 2.01, ((640, 896), (480, 320), (480, 288), (256, 224)))
    limbs[-1] = body.Yoke("torso", 0.18, -0.36, 0.43, 1.99, (384, 480))
    limbs.append(Limb("skirt", (0.012, 0, 0.36), (0.012, 0, BELT + 0.05), (1, 0, 0), (480, 768), outside=True))
    label = skirted(m.label(grown, BELT / m.s - 0.10), grown, ("apron", "straps"), ("shirt", "trousers", "boot", "sole"), BELT + 0.02,
                    len(limbs) - 1)
    pieces, v, f = body.build(grown, colour, limbs, label, (-0.42, -1.02, -0.012), (0.44, 1.02, 2.05), 0.0090, 12500, loose=0.010,
                              spread=EDGES)
    foe_lining.bake(pieces, grown, colour, EDGES)
    w = apron_weights(body_weights(rig, v, f), v, f, layers)
    for p in pieces:
        p.weights = {k: x[p.ids] for k, x in w.items()}
    on_body, on_hands = crust_pieces.Surface(rig, stance), crust_pieces.Surface(rig, stance)
    on_body.add(v, f, w)
    for p in palms:
        on_hands.add(p.v, p.f, p.weights)
    fists = foe_hands.mirrored(foe_hands.growth(rig, HAND, 90, 0.95))
    extra = [crust_pieces.flakes(on_body, scale, 200, 0.036, 1), crust_pieces.stalactites(on_body, scale, 75, 0.13, 2),
             crust_pieces.flakes(on_hands, fists, 36, 0.020, 3), crust_pieces.stalactites(on_hands, fists, 14, 0.045, 4)]
    return rig, parts + palms + lit_by_bell(pieces) + extra
