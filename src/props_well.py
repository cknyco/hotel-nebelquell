"""Fittings of the bathhouse and the Spring Chamber."""
from math import cos, pi, sin

import numpy as np

import props_parts as p
from bl import text
from meshlib import fbm
from sets_shell import slabs

DEEP = 1.8          # depth of the great pool
RIM = 0.42          # width of its edge; the live water of world.py ends inside the stone


def _tile_field(k, mat, x0, z0, x1, z1, size, missing=0.012, lift=0.0):
    """Wall tiles on a plane at y = 0, looking along +y."""
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nx), np.arange(nz)))
    sx, sz = (x1 - x0) / nx, (z1 - z0) / nz
    lo = np.stack([x0 + i * sx + 0.002, 0 * i - 0.01, z0 + j * sz + 0.002], 1)
    keep = k.rng.random(len(i)) > missing
    names = np.array([mat(a, b) if callable(mat) else mat for a, b in zip(i, j)], object)
    slabs(k, names[keep], lo[keep], (lo + (sx - 0.004, 0.012 + lift, sz - 0.004))[keep], 0.004, 0, 0)


def great_pool(k, w, d, h):
    """Empty basin with a raised stone edge. The water is drawn live by the game."""
    x, y0, y1 = w / 2 - RIM, RIM, d - RIM
    for lo, hi in (((-w / 2, 0), (w / 2, RIM)), ((-w / 2, d - RIM), (w / 2, d)), ((-w / 2, RIM), (-x, d - RIM)),
                   ((x, RIM), (w / 2, d - RIM))):
        k.box("concrete", (*lo, -DEEP - 0.2), (*hi, h - 0.06), 0.0)
        n = max(2, round(max(hi[0] - lo[0], hi[1] - lo[1]) / 0.9))                              # coping stones
        along = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1
        cuts = np.linspace(lo[along], hi[along], n + 1)
        for a, b in zip(cuts, cuts[1:]):
            c0, c1 = [lo[0] - 0.02, lo[1] - 0.02], [hi[0] + 0.02, hi[1] + 0.02]
            c0[along], c1[along] = a + 0.002, b - 0.002
            k.box("marble", (*c0, h - 0.07), (*c1, h), 0.02)
    band = lambda i, j: "tile_gold" if j == 2 else "tile_teal"
    for cx, cy, turn, half in ((0, d, 0, w / 2), (0, 0, pi, w / 2), (-w / 2, d / 2, pi / 2, d / 2), (w / 2, d / 2, -pi / 2, d / 2)):
        with k.at(cx, cy, 0, turn):
            _tile_field(k, band, -half, 0, half, h - 0.07, 0.13)
    k.box("grout", (-x, y0, -DEEP - 0.2), (x, y1, -DEEP - 0.02), 0.0)
    nx, ny = round(2 * x / 0.2), round((y1 - y0) / 0.2)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nx), np.arange(ny)))
    lo = np.stack([-x + i * 2 * x / nx + 0.002, y0 + j * (y1 - y0) / ny + 0.002, 0 * i - DEEP - 0.02], 1)
    lane = (np.abs(j - ny * 0.25) < 1) | (np.abs(j - ny * 0.75) < 1)
    slabs(k, np.where(lane, "tile_deep", "tile_white"), lo, lo + (2 * x / nx - 0.004, (y1 - y0) / ny - 0.004, 0.02), 0.004, 0.001,
          0.002)
    side = lambda i, j: "tile_gold" if j == 9 else ("tile_deep" if j in (8, 10) else "tile_teal" if (i + j) % 7 else "tile_deep")
    for cx, cy, turn, half in ((0, y0, 0, x), (0, y1, pi, x), (-x, d / 2, -pi / 2, d / 2 - RIM), (x, d / 2, pi / 2, d / 2 - RIM)):
        with k.at(cx, cy, 0, turn):
            _tile_field(k, side, -half, -DEEP, half, h - 0.07, 0.2, 0.02)
            for _ in range(int(half * 9)):                                                    # lime at the old water line
                a, s = k.rng.uniform(-half, half), k.rng.uniform(0.02, 0.06)
                k.ball("crust", (a, 0, 0.30 + k.rng.normal(0, 0.025)), (s * 1.6, s * 0.5, s), 0.8, 3.4, 9)
    for step in range(6):                                                                     # stairs in the south-west corner
        k.box("tile_white", (x - 0.35 * (step + 1), d - RIM - 1.3, -DEEP), (x - 0.35 * step, d - RIM - 0.0, h - 0.38 - 0.27 * step),
              0.012)
        k.box("tile_deep", (x - 0.35 * (step + 1) - 0.004, d - RIM - 1.3, h - 0.44 - 0.27 * step),
              (x - 0.35 * (step + 1) + 0.03, d - RIM, h - 0.376 - 0.27 * step), 0.006)
    k.tube("brass", [(x + 0.1, d - RIM - 1.36, h), (x + 0.1, d - RIM - 1.36, h + 0.6), (x - 0.3, d - RIM - 1.36, h + 0.55),
                     (x - 2.0, d - RIM - 1.36, -0.75), (x - 2.0, d - RIM - 1.36, -DEEP)], 0.022, 10, 6)
    k.lathe("bronze", [(0, 0), (0.28, 0), (0.28, 0.02), (0, 0.025)], -1.4, d / 2, -DEEP, 32)      # drain
    for a in np.linspace(-0.2, 0.2, 7):
        k.box("black_iron", (-1.4 + a - 0.012, d / 2 - 0.19, -DEEP + 0.02), (-1.4 + a + 0.012, d / 2 + 0.19, -DEEP + 0.03), 0.0)
    for _ in range(9):
        a, b = k.rng.uniform(-x, x), k.rng.uniform(y0, y1)
        p.crust_patch(k, a - 0.4, b - 0.4, a + 0.4, b + 0.4, -DEEP, 0.7, 0.08)


def tiled_pillar(k, w, d, h):
    half = w / 2
    k.box("grout", (-half + 0.022, 0.022, -DEEP), (half - 0.022, d - 0.022, h), 0.0)
    pick = lambda i, j: "tile_gold" if j % 14 == 0 else ("tile_deep" if j % 14 in (1,
                                                            13) else ("tile_white" if (i * 7 + j * 5) % 5 else "tile_teal"))
    for turn in range(4):
        with k.at(0, d / 2, 0, turn * pi / 2):
            with k.at(0, half - 0.008):
                _tile_field(k, pick, -half, -DEEP, half, h - 0.5, 0.1, 0.02)
    k.box("marble", (-half - 0.05, -0.05, h - 0.5), (half + 0.05, d + 0.05, h - 0.42), 0.02)
    k.box("tile_teal", (-half - 0.02, -0.02, h - 0.42), (half + 0.02, d + 0.02, h - 0.12), 0.03)
    k.box("marble", (-half - 0.10, -0.10, h - 0.12), (half + 0.10, d + 0.10, h), 0.03)
    for _ in range(24):
        a, s = k.rng.uniform(0, 2 * pi), k.rng.uniform(0.02, 0.055)
        k.ball("crust", (cos(a) * half * 1.1, d / 2 + sin(a) * half * 1.1, 0.3 + k.rng.normal(0, 0.05)), s, 0.8, 3.4, 9)


def bell(k, x, y, z, r, mat="bronze"):
    """Bell hanging from height z."""
    tall = r * 1.75
    k.lathe(mat, [(r * 1.04, 0), (r, tall * 0.06), (r * 0.80, tall * 0.25), (r * 0.62, tall * 0.55), (r * 0.55, tall * 0.78),
                  (r * 0.42, tall * 0.92), (r * 0.12, tall), (0, tall)], x, y, z - tall - 0.05, 36)
    k.lathe("black_iron", [(0, 0), (r * 0.93, 0.0), (r * 0.7, tall * 0.3)], x, y, z - tall - 0.045, 24)
    for s in (0.12, 0.62, 0.7):
        q = r * np.interp(s, [0, 0.06, 0.25, 0.55, 0.78], [1.04, 1, 0.8, 0.62, 0.55])
        k.tube(mat, [(x + q * cos(a), y + q * sin(a), z - tall - 0.05 + s * tall) for a in np.linspace(0, 2 * pi, 33)], r * 0.03, 6)
    k.tube("black_iron", [(x, y, z - 0.06), (x, y, z + 0.03)], 0.02, 8)
    k.tube("black_iron", [(x, y, z - tall * 0.5), (x + 0.02, y, z - tall - 0.08)], [0.01, 0.02], 8)
    k.ball("black_iron", (x + 0.02, y, z - tall - 0.08), r * 0.16, n=8)


def bell_frame(k, w, d, h):
    """Four bells in a timber frame, each with its name on an enamel plate. Order as in world.py."""
    y = d * 0.45
    for x in (-w / 2 + 0.09, 0, w / 2 - 0.09):
        k.box("oak", (x - 0.08, y - 0.08, 0), (x + 0.08, y + 0.08, h - 0.16), 0.014)
        k.box("oak", (x - 0.08, 0.02, 0), (x + 0.08, d - 0.02, 0.14), 0.014)
        for s in (-1, 1):
            k.tube("oak", [(x, y + s * 0.30, 0.10), (x, y + s * 0.04, 0.75)], 0.04, 6)
    k.box("oak", (-w / 2, y - 0.10, h - 0.18), (w / 2, y + 0.10, h), 0.016)
    k.box("oak", (-w / 2 + 0.09, y - 0.04, 0.95), (w / 2 - 0.09, y + 0.04, 1.07), 0.012)
    names = (("LERCHE", 0.16), ("OCHSE", 0.33), ("AMSEL", 0.20), ("HIRSCH", 0.26))
    for i, (name, r) in enumerate(names):
        x = w / 2 - 0.09 - (w - 0.18) * (i + 0.5) / 4
        bell(k, x, y, h - 0.20, r)
        k.box("enamel", (x - 0.17, y + 0.04, 0.965), (x + 0.17, y + 0.052, 1.055), 0.004)
        text(k, "ink", name, 0.04, x, y + 0.0525, 0.99, "caps", 0.0008)
        k.tube("linen", [(x + 0.02, y, h - 0.35 - r * 1.75), (x + 0.03, y + 0.02, 1.25), (x + 0.02, y + 0.05, 1.12)], 0.007, 6, 4)
    k.tube("oak", [(0.2, y + 0.12, 0.99), (0.2, y + 0.16, 0.45)], 0.012, 8)                      # striker
    k.lathe("leather", [(0, 0), (0.035, 0.01), (0.035, 0.09), (0, 0.10)], 0.2, y + 0.16, 0.36, 12)


def lounger(k, w, d, h):
    """Teak deck chair with a rolled towel; the head end is at the wall."""
    for s in (-1, 1):
        x = s * (w / 2 - 0.04)
        k.box("oak", (x - 0.022, 0.08, 0.27), (x + 0.022, d - 0.04, 0.33), 0.008)
        for y in (0.22, d - 0.22):
            k.box("oak", (x - 0.022, y - 0.03, 0), (x + 0.022, y + 0.03, 0.29), 0.008)
        k.tube("oak", [(x, 0.62, 0.32), (x, 0.06, h)], 0.02, 8)
        k.box("oak", (x - 0.035, 0.42, 0.50), (x + 0.035, 0.98, 0.525), 0.008)
        k.box("oak", (x - 0.02, 0.90, 0.31), (x + 0.02, 0.94, 0.51), 0.006)
    for y in np.arange(0.70, d - 0.05, 0.075):
        k.box("oak", (-w / 2 + 0.05, y, 0.325), (w / 2 - 0.05, y + 0.052, 0.345), 0.006)
    for t in np.linspace(0.06, 1, 9):
        k.box("oak", (-w / 2 + 0.05, 0.62 - 0.56 * t - 0.012, 0.32 + (h - 0.36) * t - 0.02),
              (w / 2 - 0.05, 0.62 - 0.56 * t + 0.012, 0.32 + (h - 0.36) * t + 0.03), 0.006)
    with k.at(0, 0.62, 0.345, lean=0):
        k.cushion("linen", (-w / 2 + 0.07, 0.03, 0), (w / 2 - 0.07, d - 0.72, 0.06), 9, n=12)
    k.tube("sheet_white", [(-0.24, 0.70, 0.46), (0.24, 0.70, 0.46)], 0.065, 16)


def changing_cabins(k, w, d, h):
    """Row of louvred cabins with numbers; folded clothes on a bench in front."""
    n = 3
    k.box("door_blue", (-w / 2, 0, h - 0.09), (w / 2, d - 0.32, h - 0.03), 0.01)
    k.box("cream", (-w / 2, 0, h - 0.03), (w / 2, d - 0.27, h), 0.012)
    for i in range(n + 1):
        x = -w / 2 + 0.04 + i * (w - 0.08) / n
        k.box("cream", (x - 0.04, 0, 0), (x + 0.04, d - 0.32, h - 0.05), 0.01)
    for i in range(n):
        x0, x1 = -w / 2 + 0.09 + i * (w - 0.08) / n, -w / 2 - 0.01 + (i + 1) * (w - 0.08) / n
        y = d - 0.39
        ajar = i == 1
        with k.at(x0, y, 0, yaw=0.5 if ajar else 0):
            wide = x1 - x0
            for a in (0, wide - 0.08):
                k.box("door_blue", (a, 0, 0.12), (a + 0.08, 0.035, h - 0.12), 0.006)
            for z in (0.12, 1.10, h - 0.22):
                k.box("door_blue", (0.08, 0, z), (wide - 0.08, 0.035, z + 0.10), 0.006)
            for z in [*np.arange(0.24, 1.08, 0.05), *np.arange(1.22, h - 0.24, 0.05)]:
                with k.at(wide / 2, 0.018, z, lean=-0.6):
                    k.box("door_blue", (-wide / 2 + 0.08, -0.018, -0.004), (wide / 2 - 0.08, 0.018, 0.004), 0.001)
            p.disc(k, "enamel", wide / 2, h - 0.17, 0.036, 0.05, 0.006)
            text(k, "ink", str(14 + i), 0.045, wide / 2, 0.0425, h - 0.192, "serif", 0.0008)
            p.knob(k, "brass", wide - 0.05, 1.15, 0.035, 0.016)
        k.box("coal", (x0, 0.02, 0), (x1, 0.03, h - 0.09), 0.0)
    k.box("oak", (-w / 2 + 0.1, d - 0.29, 0.42), (w / 2 - 0.1, d, 0.46), 0.01)                      # bench
    for x in (-w / 2 + 0.2, 0, w / 2 - 0.2):
        k.box("oak", (x - 0.025, d - 0.26, 0), (x + 0.025, d - 0.03, 0.42), 0.008)
    for x in np.linspace(-w / 2 + 0.35, w / 2 - 0.35, 7):
        for j in range(k.rng.integers(2, 5)):
            k.cushion(k.rng.choice(["wool_grey", "wool_blue", "linen", "canvas", "velvet_green"]),
                      (x - 0.14, d - 0.26, 0.46 + j * 0.04), (x + 0.14, d - 0.04, 0.505 + j * 0.04), 7, n=7)
        for s in (-1, 1):
            k.cushion("leather", (x + s * 0.05 - 0.035, d - 0.25, 0.0), (x + s * 0.05 + 0.035, d - 0.03, 0.075), 3, n=7)


def towel_shelf(k, w, d, h):
    for x in (-w / 2, -0.015, w / 2 - 0.03):
        k.box("cream", (x, 0, 0), (x + 0.03, d, h), 0.008)
    for z in (0.08, 0.53, 0.98, 1.43, h - 0.03):
        k.box("cream", (-w / 2, 0, z), (w / 2, d, z + 0.028), 0.008)
    k.box("cream", (-w / 2, 0, 0), (w / 2, 0.015, h), 0.0)
    for z in (0.11, 0.56, 1.01, 1.46):
        for x in np.arange(-w / 2 + 0.2, w / 2 - 0.1, 0.33):
            for j in range(k.rng.integers(0, 6)):
                k.cushion(k.rng.choice(["sheet_white", "sheet_white", "linen"]), (x - 0.14, 0.08, z + j * 0.055),
                          (x + 0.14, d - 0.06, z + 0.06 + j * 0.055), 6, n=7)
    p.crust_patch(k, -w / 2, 0.05, -w / 2 + 0.6, d, 0.02, 1.0, 0.06)


# ------------------------------------------------------------------------------------------------- Spring Chamber

def spring_basin(k, w, d, h):
    """Oval mouth of the spring: a crusted rim round a shaft that goes down out of sight."""
    a = np.linspace(0, 2 * pi, 97)
    rx, ry = w / 2 - 0.36, d / 2 - 0.36
    def ring(sx, sy, z, power=1.0, rough=0.0):
        c, s = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** power, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** power
        bump = rough * (2 * fbm(np.stack([np.cos(a) * 3, np.sin(a) * 3, 0 * a + z * 5], 1), 4, 5) - 1)
        return np.stack([sx * c * (1 + bump), d / 2 + sy * s * (1 + bump), z + 0 * a + bump * 0.4 * (z > 0.1)], 1)
    rings = [ring(w / 2 - 0.02, d / 2 - 0.02, -0.05, 0.42), ring(w / 2 - 0.03, d / 2 - 0.03, 0.2, 0.42, 0.01),
             ring(w / 2 - 0.06, d / 2 - 0.06, h - 0.07, 0.42, 0.015), ring(w / 2 - 0.14, d / 2 - 0.14, h - 0.02, 0.5, 0.04),
             ring(rx + 0.10, ry + 0.10, h - 0.03, 0.9, 0.06), ring(rx, ry, h - 0.12, 1, 0.03), ring(rx - 0.03, ry - 0.03, 0.1, 1,
                                                            0.05), ring(rx - 0.08, ry - 0.08, -0.3, 1, 0.12), ring(rx - 0.10,
                                                            ry - 0.08, -0.8, 1, 0.16), ring(rx - 0.18, ry - 0.15, -1.4, 1, 0.16),
             ring(rx - 0.25, ry - 0.2, -2.6, 1, 0.12), ring(rx - 0.4, ry - 0.3, -4.2, 1, 0.12)]
    k.sheet("crust", rings[:6])
    k.sheet("well", rings[5:])
    k.plate("spring_glow", [(rx * cos(t), d / 2 + ry * sin(t)) for t in a[:-1]], -4.3, -4.2)
    for t in np.linspace(0, 2 * pi, 120):
        s = k.rng.uniform(0.03, 0.11)
        q = k.rng.uniform(0.0, 0.24)
        k.ball("crust", ((rx + q + 0.03) * cos(t), d / 2 + (ry + q + 0.03) * sin(t), h - 0.05 - 0.03 * q), (s, s, s * 0.55), 0.8,
               3.4, 9)
        if k.rng.random() < 0.5:
            k.ball("crust", ((w / 2 - 0.10) * np.sign(cos(t)) * abs(cos(t)) ** 0.42,
                             d / 2 + (d / 2 - 0.10) * np.sign(sin(t)) * abs(sin(t)) ** 0.42, k.rng.uniform(0,
                                                            h * 0.8)), s * 0.8, 0.8, 3.4, 9)
    for _ in range(34):                                                                       # ledges inside
        t, z = k.rng.uniform(0, 2 * pi), k.rng.uniform(-1.7, 0.25)
        k.ball("crust", ((rx - 0.02) * cos(t), d / 2 + (ry - 0.02) * sin(t), z),
               (k.rng.uniform(0.05, 0.14), k.rng.uniform(0.05, 0.14), 0.05), 0.8, 3.4, 9)


def crust_column(k, w, d, h):
    """A family of stalagmites grown together, the tallest in the middle."""
    a = np.linspace(0, 2 * pi, 65)
    for i, (x, y, tall, r) in enumerate(((0, 0, 1.0, 0.27), (0.17, 0.10, 0.72, 0.18), (-0.16, 0.13, 0.55, 0.19),
                                         (-0.08, -0.19, 0.42, 0.17), (0.18, -0.14, 0.34, 0.16), (-0.22, -0.05, 0.25, 0.14), (0.05,
                                                            0.24, 0.30, 0.14))):
        z = np.linspace(0, 1, 60)
        foot = np.interp(z, [0, 0.08, 0.3, 0.7, 0.9, 1], [1.0, 0.86, 0.66, 0.46, 0.30, 0.02]) * r
        aa, zz = np.meshgrid(a, z, indexing="ij")
        n = fbm(np.stack([np.cos(aa).ravel() * 2.5, np.sin(aa).ravel() * 2.5, zz.ravel() * tall * h * 3.5 + i * 9], 1), 5,
                11).reshape(aa.shape)
        beads = 0.10 * np.abs(np.sin(zz * tall * h * 9 + n * 3))                              # rings, one per wet season
        rr = foot[None] * (0.70 + 0.55 * n + beads + 0.10 * np.sin(aa * 9 + 3 * n))
        cx, cy = x + 0.03 * np.sin(zz * 4 + i), d / 2 + y + 0.03 * np.cos(zz * 3 + i)
        k.sheet("crust", np.stack([(cx + rr * np.cos(aa)).clip(-w / 2, w / 2), (cy + rr * np.sin(aa)).clip(0, d), zz * tall * h],
                                  -1))
    for _ in range(40):
        t, q = k.rng.uniform(0, 2 * pi), k.rng.uniform(0.15, 0.36)
        k.ball("crust", (q * cos(t), d / 2 + q * sin(t), 0.02), k.rng.uniform(0.03, 0.08), 0.8, 3.4, 9)
    p.crust_drip(k, 0.0, d / 2, 4.6, 1.0, 0.13)


def crust_mound(k, w, d, h):
    pile = p.heap(-w / 2 - 0.15, -d * 0.9, w / 2 + 0.15, d + 0.05, h * 1.05, 6, 0.8)
    edge = lambda x, y: np.clip((d - y) / 0.7, 0, 1) ** 0.7 * np.clip((w / 2 - np.abs(x)) / 0.55, 0, 1) ** 0.7
    k.field("crust", -w / 2, 0, w / 2, d, lambda x, y: np.minimum(pile(x, y), h - 0.05) * edge(x, y) - 0.05, 0.035)
    for _ in range(170):
        x, y = k.rng.uniform(-w / 2 + 0.12, w / 2 - 0.12), k.rng.uniform(0.0, d - 0.12)
        s = k.rng.uniform(0.03, 0.12)
        k.ball("crust", (x, y, float(np.minimum(pile(np.array(x), np.array(y)), h - 0.12) * edge(np.array(x), np.array(y)))),
               (s, s, s * 0.8), 0.8, 3.4, 9)
    for x, y, tall in ((-0.35, 0.3, 0.42), (0.3, 0.25, 0.35), (0.0, 0.7, 0.25)):
        k.lathe("crust", [(0.10, 0), (0.07, tall * 0.4), (0.0, tall)], x, y, h * 0.62, 10)


def diving_rack(k, w, d, h):
    """Rack for diving gear. The place in the middle, for the big bell, is empty."""
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for y in (0.06, d - 0.06):
            k.box("board", (x - 0.045, y - 0.045, 0), (x + 0.045, y + 0.045, h), 0.01)
    for z in (0.35, 1.0, h - 0.10):
        k.box("board", (-w / 2, 0.02, z - 0.03), (w / 2, d - 0.02, z + 0.02), 0.008)
    # collar the bell stood on
    k.tube("bronze", [(0.36 * cos(a), d / 2 + 0.26 * sin(a), 1.03) for a in np.linspace(0, 2 * pi, 40)], 0.02, 8)
    k.box("brass", (-0.2, d - 0.02, 0.985), (0.2, d - 0.006, 1.02), 0.002)
    for x in (-0.62, 0.66):                                                                   # weight boots, hose, lamp
        for s in (-1, 1):
            k.cushion("leather", (x + s * 0.09 - 0.06, 0.2, 0.37), (x + s * 0.09 + 0.06, 0.5, 0.50), 3, n=9)
            k.cushion("leather", (x + s * 0.09 - 0.055, 0.2, 0.44), (x + s * 0.09 + 0.055, 0.34, 0.66), 4, n=9)
            k.box("iron", (x + s * 0.09 - 0.065, 0.19, 0.365), (x + s * 0.09 + 0.065, 0.51, 0.39), 0.006)
    t = np.linspace(0, 5 * 2 * pi, 130)
    k.tube("rubber", np.stack([0.68 + (0.16 + 0.006 * t / 6) * np.cos(t), d / 2 + (0.16 + 0.006 * t / 6) * np.sin(t),
                               1.05 + t * 0.009], 1), 0.022, 8)
    k.lathe("brass", [(0, 0), (0.09, 0), (0.1, 0.03), (0.1, 0.22), (0.06, 0.28), (0.02, 0.30), (0, 0.30)], -0.65, d / 2, 1.02, 24)
    k.lathe("glass", [(0.102, 0.06), (0.102, 0.18)], -0.65, d / 2, 1.02, 24)
    a, z = np.meshgrid(np.linspace(0, 2 * pi, 40), np.linspace(0, 1, 12), indexing="ij")          # waxed suit hanging in the middle
    wide = 0.24 * (0.55 + 0.45 * np.clip(z * 3, 0, 1))
    k.sheet("canvas", np.stack([wide * np.cos(a) * (1 + 0.1 * np.sin(a * 5)), 0.16 + 0.09 * np.sin(a) * (1 + 0.1 * np.sin(a * 5)),
                                h - 0.14 - 0.78 * z], -1))
    p.crust_patch(k, -w / 2, 0.0, w / 2, d, 0.0, 1.4, 0.08)
