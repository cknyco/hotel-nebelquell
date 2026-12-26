"""Families of procedural materials. Each function fills a Graph; mats.py lists the finished materials."""
import mats_pictures as pictures
import mats_pictures_act2 as pictures_act2
from bl import picture
from mats_graph import rgb

DIRT, DUST, LIME = rgb("1b140d"), rgb("8d8577"), rgb("cfd3c6")


def drawn(name):
    """The picture of this name as a Blender image."""
    return picture(name, getattr(pictures if hasattr(pictures, name) else pictures_act2, name)())


def trodden(g, color, amount=0.55):
    """Floors: years of dirt in big soft patches, with paler tracks where people walk."""
    dirt = g.noise(g.wobble(g.pos, 1.2, 0.5), 0.55, 8, 0.66)
    color = g.mix(color, rgb("2a2016"), dirt.step(0.44, 0.72) * amount)
    return g.mix(color, DUST, g.noise(g.pos, 1.1, 7, 0.7).step(0.55, 0.8) * amount * 0.35)


def finish(g, color, rough, metal=0.0, height=None, depth=0.002, grime=0.8, dust=0.35, **more):
    """Principled surface with dirt in corners and dust on whatever faces up."""
    patchy = g.noise(g.pos, 4.0, 4, 0.6)
    corner = g.occlusion(0.22).step(0.35, 0.95, 1, 0) * patchy.step(0.25, 0.65, 0.45, 1) * grime
    top = g.normal.xyz()[2].step(0.75, 0.98) * patchy.step(0.35, 0.75) * dust
    color = g.mix(g.mix(color, DUST, top), DIRT, corner * 0.85)
    rough = (rough + corner * 0.35 + top * 0.4).min(1.0)
    if height is not None:
        more["Normal"] = g.bump(height, depth)
    g.surface(g.node("BsdfPrincipled", 0, {}, Base_Color=color, Roughness=rough, Metallic=metal, **more))


# ------------------------------------------------------------------------------------------------------- families

def wood(g, dark, light, rough=0.42, wear=0.6, coat=0.0, scale=1.0, dust=0.35):
    along = g.tex * (1.2 * scale, 16.0 * scale, 16.0 * scale)
    rings = g.noise(along, 1.3, 6, 0.62, 0.9)
    pores = g.noise(g.tex * (9.0, 260.0, 260.0), 1.0, 2)
    color = g.mix(rgb(dark), rgb(light), (rings.step(0.28, 0.72) * 0.85 + g.rnd * 0.3 - 0.1).max(0.0).min(1.0))
    color = g.mix(color, rgb(dark), pores.step(0.55, 0.8) * 0.45)
    color = g.mix(color, rgb("b08d62"), g.edges() * g.noise(g.pos, 14, 4).step(0.42, 0.6) * wear)
    finish(g, color, rings * 0.25 + rough - 0.1 + g.noise(g.pos, 3, 4) * 0.2, height=rings * 0.6 + pores * 0.4, depth=0.0012,
           Coat_Weight=coat, Coat_Roughness=0.2, dust=dust)


def paint(g, color, under="6b5640", rough=0.5, chips=0.5, metal_under=False, dust=0.35):
    """Old paint that has chipped off along the edges."""
    flakes = g.noise(g.pos, 11, 6, 0.7)
    bare = ((g.edges(0.012) * 0.55 + flakes).step(0.80 - 0.18 * chips, 0.84 - 0.18 * chips))
    base = g.mix(rgb(color), tuple(c * 0.72 for c in rgb(color)), g.noise(g.pos, 2.2, 5).step(0.35, 0.7))
    base = g.mix(base, rgb("5a3216"), g.noise(g.pos * (6.0, 6.0, 0.7), 1.6, 5).step(0.60, 0.80) * (0.6 if metal_under else 0.25))
    finish(g, g.mix(base, rgb(under), bare), g.noise(g.pos, 6, 4) * 0.25 + rough - 0.1 + bare * 0.3,
           height=(1 - bare) * 1.0 + flakes * 0.15, depth=0.0015, dust=dust)


def metal(g, color, tarnish, rough=0.3, age=0.5, dust=0.3):
    spots = g.noise(g.pos, 9, 7, 0.68)
    fine = g.noise(g.tex * (4.0, 90.0, 90.0), 1.0, 3)
    old = (spots.step(0.66 - 0.3 * age, 0.86 - 0.3 * age) + g.occlusion(0.08).step(0.5, 0.95, 0.8 * age, 0)).min(1.0)
    finish(g, g.mix(rgb(color), rgb(tarnish), old), old * 0.4 + rough + fine * 0.12, metal=1 - old * 0.75,
           height=spots * 0.7 + fine * 0.15, depth=0.0008, grime=0.6, dust=dust)


def glaze(g, color, vary=0.12, rough=0.12, crazed=0.5, lime=0.4, dust=0.1, floor=0.0):
    """Tile, porcelain and enamel: glossy, crazed, with lime runs."""
    tint = g.mix(rgb(color), tuple(c * (1 - 2.2 * vary) for c in rgb(color)), g.rnd)
    lines = g.cracks(g.pos, 34, 0.035) * g.noise(g.pos, 1.7, 3).step(0.45, 0.6) * crazed
    runs = g.noise(g.pos * (5.0, 5.0, 0.6), 1.4, 6, 0.7).step(0.56, 0.78) * lime
    smudge = g.noise(g.pos, 4.5, 6, 0.7)
    color = g.mix(g.mix(tint, DIRT, lines * 0.7), LIME, runs * 0.7)
    rough = rough + smudge.step(0.4, 0.75) * 0.3 + runs * 0.4
    if floor:                                                                                 # dirty, with thin puddles
        pool = g.noise(g.pos, 0.6, 5, 0.6).step(0.53, 0.60)
        color = g.mix(trodden(g, color, floor), (0.012, 0.014, 0.013), pool * 0.45)
        rough = rough * (1 - pool * 0.93)
    finish(g, color, rough, height=runs + smudge * 0.06, depth=0.0012,
           grime=0.95, dust=dust)


def wall(g, color, under, damp=0.55, peel=0.45, pattern=None):
    """Plaster or wallpaper: water stains, damp foot, cracks, and patches that have come off."""
    x, y, z = g.pos.xyz()
    flat = g.node("CombineXYZ", 0, {}, [x + y, z, 0.0])
    base = pattern(g, x + y, z) if pattern else rgb(color)
    cloudy = g.noise(g.pos, 0.9, 6, 0.62)
    base = g.mix(base, rgb(under), cloudy.step(0.45, 0.80) * 0.16)
    drip = g.noise(flat * (1.5, 0.12, 1.0), 1.5, 5, 0.6).step(0.54, 0.76) * z.step(0.6, 3.2, 0.25, 1.0) * damp
    foot = (z + cloudy * -1.6).step(-0.75, 0.25, 1, 0) * damp
    base = g.mix(base, rgb("3a2b1a"), (drip * 0.45 + foot * 0.5).min(0.9))
    torn = g.noise(g.wobble(flat, 9.0, 0.05), 0.85, 7, 0.60) + foot * 0.05 + drip * 0.05
    bare = torn.step(0.745 - 0.17 * peel, 0.757 - 0.17 * peel)
    curl = torn.step(0.735 - 0.17 * peel, 0.745 - 0.17 * peel) * (1 - bare)
    lines = g.cracks(flat, 0.8, 0.008, 0.4) * g.noise(flat, 0.6, 2).step(0.48, 0.60)
    plaster = g.mix(rgb(under), rgb("5b5146"), g.noise(g.pos, 6, 6, 0.7).step(0.3, 0.7))
    color = g.mix(g.mix(base, plaster, bare), DIRT, lines * 0.85)
    height = (1 - bare) * 0.5 + curl * 0.6 - lines * 0.8 + g.noise(g.pos, 24, 5, 0.6) * 0.10 + cloudy * 0.15
    finish(g, color, 0.78 - drip * 0.3 + bare * 0.15, height=height, depth=0.004, grime=0.85, dust=0)


def papered(name, seed_tile):
    """Wallpaper pattern from mats_pictures.py, repeated every `seed_tile` metres."""
    def pattern(g, u, v):
        image = drawn(name)
        spot = g.node("CombineXYZ", 0, {}, [u * (1 / seed_tile), v * (1 / seed_tile), 0.0])
        return g.node("TexImage", 0, {"image": image}, [spot])
    return pattern


def stone(g, dark, light, scale=1.0, rough=0.5, wet=0.0, veins=0.3, bump=0.004, dust=0.25, floor=0.0):
    big, fine = g.noise(g.tex, 2.2 * scale, 8, 0.62, 0.4), g.noise(g.pos, 26 * scale, 6, 0.7)
    color = g.mix(rgb(dark), rgb(light), (big.step(0.25, 0.75) * 0.7 + g.rnd * 0.35).min(1.0))
    color = g.mix(color, rgb(light), g.cracks(g.tex, 1.6 * scale, 0.03, 0.9) * veins)
    pool = g.noise(g.pos, 0.7, 5, 0.6).step(0.46, 0.60) * wet
    color = g.mix(color, DIRT, fine.step(0.5, 0.8) * 0.35)
    color = g.mix(color, tuple(0.35 * c for c in rgb(dark)), pool * 0.75)
    color = trodden(g, color, floor) if floor else color
    finish(g, color, rough + fine * 0.25 - pool * (rough + 0.02), height=(big * 0.8 + fine * 0.35) * (1 - pool * 0.9), depth=bump,
           dust=dust)


def cloth(g, color, dark=None, weave=420.0, sheen=0.3, folds=0.006, stain=0.5, dust=0.3):
    pile = g.noise(g.tex, weave, 2)
    crease = g.noise(g.pos, 7, 5, 0.6, 0.6)
    spots = g.noise(g.pos, 2.4, 6, 0.65).step(0.52, 0.72) * stain
    dark = rgb(dark) if dark else tuple(c * 0.45 for c in rgb(color))
    base = g.mix(dark, rgb(color), (pile * 0.5 + crease * 0.6).step(0.25, 0.75))
    finish(g, g.mix(base, rgb("4a3a24"), spots * 0.6), 0.85, height=pile * 0.12 + crease, depth=folds, dust=dust,
           Sheen_Weight=sheen, Sheen_Roughness=0.45)


def leather(g, color, worn):
    cell = g.cells(g.tex, 170)
    rub = (g.edges(0.03) * 0.5 + g.noise(g.pos, 5, 6, 0.65)).step(0.55, 0.85)
    finish(g, g.mix(rgb(color), rgb(worn), rub * 0.8), rub * 0.25 + 0.34, dust=0.25,
           height=cell * 0.25 + g.noise(g.pos, 9, 5) + g.cracks(g.tex, 14, 0.05) * -0.5, depth=0.003)


def crust(g):
    """The white mineral that grows over everything."""
    lumps, fine = g.cells(g.wobble(g.pos, 5, 0.16), 13), g.cells(g.wobble(g.pos, 20, 0.02), 60)
    tint, cloud = g.noise(g.pos, 2.0, 5, 0.6), g.noise(g.pos, 9, 7, 0.7)
    color = g.mix(rgb("a9ae9c"), rgb("e4e6da"), (cloud.step(0.3, 0.7) * 0.8 + lumps.step(0.5, 0.1) * 0.2))
    color = g.mix(g.mix(color, rgb("6f8f80"), tint.step(0.52, 0.75) * 0.75), rgb("7d6a4e"), tint.step(0.42, 0.25) * 0.5)
    finish(g, color, 0.45 + fine * 0.4, height=lumps * -0.8 + fine * -0.3 + cloud * 0.9, depth=0.014, grime=0.65, dust=0)


def snow(g):
    drift = g.noise(g.pos, 3, 6, 0.6)
    finish(g, g.mix(rgb("c9d6e6"), rgb("f2f6fa"), drift), 0.6, height=drift + g.noise(g.pos, 120, 2) * 0.12, depth=0.03,
           grime=0.15, dust=0, Subsurface_Weight=0.25, Subsurface_Radius=(0.02, 0.03, 0.05), Subsurface_Scale=1.0)


def pane(g, frost=0.25, tint="c8d8e4"):
    """Window glass with frost creeping in from the frame. Light passes straight through."""
    ice = (g.noise(g.pos, 7, 8, 0.72, 1.0) + g.occlusion(0.3).step(0.4, 1.0, 0.35, -0.2)).step(0.62 - 0.3 * frost,
                                                            0.80 - 0.3 * frost)
    clear = g.node("BsdfTransparent", 0, {}, [rgb(tint)])
    gloss = g.node("BsdfGlossy", 0, {}, [(1.0, 1.0, 1.0), 0.05])
    glass = g.blend(clear, gloss, 0.08)
    white = g.blend(g.node("BsdfTranslucent", 0, {}, [rgb("9fb4c8")]), clear, 0.45)
    g.surface(g.blend(glass, white, ice * 0.55))


def clear_glass(g, tint="dfeae6"):
    gloss = g.node("BsdfGlossy", 0, {}, [(1.0, 1.0, 1.0), 0.03])
    facing = g.node("LayerWeight", 1, {}, [0.35])
    g.surface(g.blend(g.node("BsdfTransparent", 0, {}, [rgb(tint)]), gloss, facing * 0.7 + 0.06))


def glow(g, color, strength, veil=0.0):
    """Lit lamp glass. `veil` lets that share of the light inside pass."""
    lit = g.node("Emission", 0, {}, [rgb(color), strength])
    shadow = g.node("LightPath", 1)
    g.surface(g.blend(lit, g.node("BsdfTransparent"), shadow * veil))


def embers(g, strength=9.0):
    heat = g.cells(g.wobble(g.pos, 9, 0.04), 13).step(0.35, 0.62) * g.noise(g.pos, 5, 4).step(0.35, 0.65)
    g.surface(g.node("BsdfPrincipled", 0, {}, Base_Color=rgb("14100e"), Roughness=0.9, Emission_Strength=heat * strength,
                     Emission_Color=g.mix(rgb("ff3a08"), rgb("ffb04a"), heat)))


def printed(g, name, rough=0.7, coat=0.0, glow=0.0, worn=0.35):
    """A picture from mats_pictures.py on a card that has 0..1 coordinates."""
    color = g.node("TexImage", 0, {"image": drawn(name)}, [g.tex])
    old = g.noise(g.pos, 3, 6, 0.65).step(0.5, 0.8) * worn
    if glow:
        g.surface(g.node("Emission", 0, {}, [color, glow]))
    else:
        finish(g, g.mix(color, rgb("6d5a3c"), old), rough, height=g.noise(g.pos, 130, 3), depth=0.001, Coat_Weight=coat,
               Coat_Roughness=0.15, dust=0.15)


def mirror(g):
    blind = g.noise(g.pos, 7, 8, 0.7) + g.occlusion(0.25).step(0.5, 1.0, 0.25, -0.1)
    spots = blind.step(0.56, 0.72)
    finish(g, g.mix(rgb("c6ccca"), rgb("2a2621"), spots), spots * 0.6 + 0.04, metal=1 - spots * 0.8, grime=0.3, dust=0)


def books(g):
    """Spines: a colour per volume, gilt bands."""
    hue = g.node("TexWhiteNoise", 1, {"noise_dimensions": "1D"}, W=g.rnd * 977.0)
    color = g.mix(hue * hue * (0.22, 0.12, 0.09), rgb("4a2c18"), 0.35)
    finish(g, color, 0.6, height=g.noise(g.pos, 60, 4), depth=0.0012, dust=0.5)


def tread(g):
    """Steel deck plate with a raised lozenge pattern, polished where people walked."""
    x, y, _ = g.pos.xyz()
    a, b = ((x + y) * 14.0).fract() - 0.5, ((x - y) * 14.0).fract() - 0.5
    bars = (a.abs().step(0.10, 0.16, 1, 0) * b.abs().step(0.30, 0.36, 1, 0)).max(b.abs().step(0.10, 0.16, 1, 0) * a.abs().step(0.30,
                                                            0.36, 1, 0))
    rusty = g.noise(g.pos, 1.3, 7, 0.68).step(0.44, 0.64)
    color = g.mix(rgb("8a9092"), rgb("5a3823"), rusty)
    finish(g, color, rusty * 0.35 + 0.32, metal=1 - rusty * 0.8, height=bars, depth=0.003, dust=0.1)
