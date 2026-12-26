"""Materials of "The Night of the Masks": what the upper floor, the tower and the cellar need beyond mats.py, which adds this table
to its own."""
from mats_families import clear_glass, cloth, drawn, finish, glaze, glow, metal, paint, papered, stone, trodden, wall, wood
from mats_graph import rgb


def silk(g, color, shade, frost=None):
    """Heavy satin, bright on the folds. frost: two heights; rime covers it below the first and is gone above the second."""
    fold = g.noise(g.pos, 5, 4, 0.55, 0.5)
    base, rough = g.mix(rgb(shade), rgb(color), fold.step(0.3, 0.7)), 0.34
    if frost:
        ice = (g.noise(g.pos, 13, 7, 0.7) + g.pos.xyz()[2].step(*frost, 0.42, -0.28)).step(0.50, 0.74)
        base, rough = g.mix(base, rgb("dfe9ee"), ice * 0.9), ice * 0.4 + 0.34
    finish(g, base, rough, height=fold, depth=0.004, dust=0.1, grime=0.5, Sheen_Weight=0.4, Sheen_Roughness=0.3)


def hung(g):
    """Damp linen on a line, on a card with 0..1 coordinates: light comes through it, and the edges have gone yellow."""
    u, v, _ = g.tex.xyz()
    edge = (u * (1.0 - u)).min(v * (1.0 - v)) + g.noise(g.pos, 3, 5, 0.65) * 0.10
    color = g.mix(rgb("8f7a45"), rgb("d8d6cb"), edge.step(0.045, 0.125))
    color = g.mix(color, rgb("8a8468"), g.noise(g.pos * (2.0, 2.0, 0.5), 1.8, 6, 0.65).step(0.52, 0.75) * 0.5)
    wrinkle = g.bump(g.noise(g.pos * (9.0, 9.0, 1.2), 1.0, 5, 0.6), 0.02)
    front = g.node("BsdfDiffuse", 0, {}, [color, 0.5, wrinkle])
    g.surface(g.blend(front, g.node("BsdfTranslucent", 0, {}, [color, wrinkle]), 0.42))


def frost_mirror(g):
    """A mirror under frost flowers; a hand has wiped one place clear."""
    ice = g.node("TexImage", 0, {"image": drawn("frost_flowers")}, [g.tex]).xyz()[0]
    finish(g, g.mix(rgb("c6ccca"), rgb("dbe7f0"), ice), ice * 0.55 + 0.04, metal=1 - ice * 0.95, height=ice, depth=0.003,
           grime=0.2, dust=0)


def crepe(g, color):
    """Coloured paper, faded, with white crust on it."""
    white = g.noise(g.pos, 5, 6, 0.7).step(0.46, 0.62)
    base = g.mix(rgb(color), tuple(c * 0.55 for c in rgb(color)), g.noise(g.pos, 40, 2).step(0.4, 0.6))
    finish(g, g.mix(base, rgb("d9dccf"), white * 0.8), 0.8, height=white, depth=0.004, dust=0.2)


def hung_painting(g):
    """A painting that keeps its own colours: it shines by itself, a little more at the bottom where the lamp stands under it."""
    color = g.node("TexImage", 0, {"image": drawn("painting")}, [g.tex])
    v = g.tex.xyz()[1]
    g.surface(g.node("Emission", 0, {}, [color, v.step(0.0, 1.0, 0.44, 0.33)]))


def carpeted(name, tile):
    """Fitted carpet: a picture repeated every `tile` metres over the floor."""
    def fill(g):
        x, y, _ = g.pos.xyz()
        spot = g.node("CombineXYZ", 0, {}, [x * (1 / tile), y * (1 / tile), 0.0])
        color = g.node("TexImage", 0, {"image": drawn(name)}, [spot])
        pile = g.noise(g.pos, 330, 2)
        color = g.mix(g.mix(color, rgb("1a1210"), pile.step(0.45, 0.7) * 0.4), rgb("3a2f22"), g.noise(g.pos, 1.6, 6,
                                                            0.66).step(0.5, 0.75) * 0.55)
        finish(g, trodden(g, color, 0.35), 0.93, height=pile, depth=0.003, dust=0.25, Sheen_Weight=0.35, Sheen_Roughness=0.5)
    return fill


def papers(name, tile, under, peel=0.35):
    return lambda g: wall(g, None, under, peel=peel, pattern=papered(name, tile))


TABLE = {
    # walls and floors
    "paper_fan": papers("paper_fan", 0.72, "7a6853", 0.3),
    "paper_rose": papers("paper_rose", 0.44, "8b7d6b", 0.35),
    "paper_meadow": papers("paper_meadow", 0.55, "8f7c5c", 0.08),
    "paper_card": papers("paper_card", 0.72, "7f7460", 0.25),
    "paper_stripe": papers("paper_stripe", 0.60, "75644c", 0.15),
    "paper_ball": papers("paper_ball", 0.90, "9a8b70", 0.12),
    "plaster_chapel": lambda g: wall(g, "a5a79c", "777469", 0.5, 0.35),
    "carpet_rose": carpeted("carpet_rose", 0.42),
    "carpet_green": carpeted("carpet_green", 0.50),
    "carpet_wine": carpeted("carpet_wine", 0.55),
    "parquet_ball": lambda g: wood(g, "2c190b", "704725", 0.20, 0.5, coat=0.35, dust=0.10),
    "chapel_floor": lambda g: stone(g, "4b4841", "8a857a", 1.1, 0.5, wet=0.35, bump=0.006, floor=0.35),
    "ashlar": lambda g: stone(g, "504f4b", "7f7e76", 1.0, 0.75, wet=0.25, veins=0.12, bump=0.012),
    "cellar_stone": lambda g: stone(g, "3f382e", "85765e", 1.0, 0.7, wet=0.4, veins=0.12, bump=0.012),
    "cask_oak": lambda g: wood(g, "38220f", "86592e", 0.55, 0.5),
    "ivory": lambda g: paint(g, "cfc4a6", "8a7650", 0.4, 0.3),
    # cloth
    "silk_ball": lambda g: silk(g, "a59ec4", "48436b", (0.15, 1.05)),
    "silk_rose": lambda g: silk(g, "b88a8c", "6d474b"),
    "silk_white": lambda g: silk(g, "d3ccbd", "bbb4a5"),
    "velvet_rose": lambda g: cloth(g, "8a4a55", "351a20", 700, 0.3, dust=0.15),
    "livery": lambda g: cloth(g, "7d1a1c", "3a0b0d", 600, 0.2, dust=0.12),
    "wool_teal": lambda g: cloth(g, "23676a", "0f3335", 260, 0.4, dust=0.05),
    "wool_mustard": lambda g: cloth(g, "c08a1e", "6a4708", 260, 0.4, dust=0.05),
    "wool_red": lambda g: cloth(g, "8f2a22", "4a120e", 260, 0.4, dust=0.1),
    "wool_cream": lambda g: cloth(g, "cfc3a4", "8d8062", 260, 0.4, dust=0.05),
    "apron": lambda g: paint(g, "6a5636", "3c2f1c", 0.33, 0.3),
    "sheet_hung": hung,
    "crepe_red": lambda g: crepe(g, "a32a20"),
    "crepe_gold": lambda g: crepe(g, "c8922a"),
    "crepe_teal": lambda g: crepe(g, "2c7c7e"),
    "crepe_white": lambda g: crepe(g, "d8ceb0"),
    # hard
    "midnight": lambda g: glaze(g, "101c38", 0.05, 0.16, 0.2, 0.05, 0.1),
    "silver": lambda g: metal(g, "cfccc4", "3f3a34", 0.16, 0.35, dust=0.15),
    "safe_paint": lambda g: paint(g, "2c3a34", "4a2a16", 0.35, 0.35, True),
    "bone": lambda g: glaze(g, "c4b48c", 0.05, 0.45, 0.2, 0.0, 0.3),
    "sealing_wax": lambda g: glaze(g, "7e1712", 0.0, 0.3, 0.0, 0.0, 0.0),
    "wine": lambda g: g.surface(g.node("BsdfPrincipled", 0, {}, Base_Color=rgb("3a0508"), Roughness=0.05)),
    "coffee": lambda g: g.surface(g.node("BsdfPrincipled", 0, {}, Base_Color=rgb("170b05"), Roughness=0.06)),
    "champagne": lambda g: clear_glass(g, "d9b765"),
    "frost_mirror": frost_mirror,
    "hung_painting": hung_painting,
    "mask_white": lambda g: paint(g, "cfc9b8", "8c7a58", 0.4, 0.35),
    "mask_brown": lambda g: paint(g, "6d4524", "b08d62", 0.45, 0.35),
    "mask_grey": lambda g: paint(g, "5f676b", "b9ad92", 0.45, 0.35),
    "fir": lambda g: cloth(g, "2f5a2c", "142a14", 90, 0.0, 0.002, 0.0, 0.0),
    "dust_film": lambda g: stone(g, "5f5344", "84755f", 6.0, 0.95, veins=0.0, bump=0.001, dust=0.5),
    "mask_green": lambda g: paint(g, "4c6b35", "b9ad92", 0.4, 0.35),
    # light
    "fairy": lambda g: glow(g, "ffb055", 16, 1.0),
    "led": lambda g: glow(g, "7dffb0", 5),
    "lamp_white": lambda g: glow(g, "e8f2ff", 22, 1.0),
    "steam_window": lambda g: glow(g, "ff7a2a", 5),
    "crack_light": lambda g: glow(g, "8fffc0", 7.0),
}
