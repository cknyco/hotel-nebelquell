"""The materials by name. `material(name)` builds a shader the first time a room asks for it."""
import bpy

import mats_act2
from mats_families import (books, clear_glass, cloth, crust, embers, finish, glaze, glow, leather, metal, mirror, paint,
                           pane, papered, printed, snow, stone, tread, wall, wood)
from mats_graph import Graph, rgb

# ---------------------------------------------------------------------------------------------------------- table

TABLE = {
    # wood
    "oak": lambda g: wood(g, "573619", "9a6c40"),
    "walnut": lambda g: wood(g, "38200f", "7c4a29", 0.36, coat=0.35),
    "parquet": lambda g: wood(g, "39220f", "80582f", 0.34, 0.8, coat=0.12, dust=0.22),
    "pine": lambda g: wood(g, "6d4c2a", "a5804f", 0.6),
    "board": lambda g: wood(g, "2c231b", "5d4d3d", 0.65),
    "piano": lambda g: wood(g, "0a0706", "1a100c", 0.16, 0.3, coat=0.7),
    "cream": lambda g: paint(g, "b9ad92"),
    "sage": lambda g: paint(g, "5f7566"),
    "door_blue": lambda g: paint(g, "3d5560"),
    # walls
    "plaster": lambda g: wall(g, "9c8f79", "7b6c58"),
    "plaster_cold": lambda g: wall(g, "87908c", "6a6a62"),
    "plaster_soot": lambda g: wall(g, "6e6257", "4d443b"),
    "ceiling": lambda g: wall(g, "8d8779", "6b6050", 0.3, 0.5),
    "paper_pine": lambda g: wall(g, None, "85765f", pattern=papered("paper_pine", 1.15)),
    "paper_drop": lambda g: wall(g, None, "8b7a63", pattern=papered("paper_drop", 0.9)),
    "paper_leaf": lambda g: wall(g, None, "7d6a54", peel=0.3, pattern=papered("paper_leaf", 0.62)),
    # stone
    "marble": lambda g: stone(g, "8f8775", "c4bba6", 1.0, 0.22, bump=0.0008),
    "marble_dark": lambda g: stone(g, "1c2321", "3a4540", 1.0, 0.2, bump=0.0008),
    "floor_light": lambda g: stone(g, "857c69", "b5ab94", 1.0, 0.22, bump=0.0008, floor=0.85),
    "floor_dark": lambda g: stone(g, "1c2321", "3a4540", 1.0, 0.2, bump=0.0008, floor=0.6),
    "sandstone": lambda g: stone(g, "6d5d49", "a08c6d", 1.4, 0.7, bump=0.006),
    "flag": lambda g: stone(g, "37322c", "65594a", 1.2, 0.55, wet=0.75, bump=0.008),
    "concrete": lambda g: stone(g, "4c4b47", "75736a", 0.8, 0.75, wet=0.5, veins=0.1, bump=0.004),
    "rock": lambda g: stone(g, "242a27", "56605a", 0.9, 0.5, wet=0.8, veins=0.25, bump=0.03),
    "well": lambda g: stone(g, "12332c", "4d8f7a", 1.6, 0.35, wet=0.6, veins=0.5, bump=0.03, dust=0.0),
    "brick": lambda g: stone(g, "3f1f15", "7a432e", 2.0, 0.8, veins=0.0, bump=0.006),
    "slate": lambda g: stone(g, "14171a", "2b3034", 2.0, 0.5, bump=0.002),
    "coal": lambda g: stone(g, "050505", "15140f", 3.0, 0.25, veins=0.0, bump=0.006, dust=0.1),
    "grout": lambda g: stone(g, "24221d", "4a463d", 2.0, 0.9, veins=0.0, bump=0.003),
    "rubble": lambda g: stone(g, "5a5147", "8e8473", 2.0, 0.9, veins=0.0, bump=0.01, dust=0.6),
    # glazed
    "tile_white": lambda g: glaze(g, "b9bdb0"),
    "tile_kitchen": lambda g: glaze(g, "a8aa98", 0.15),
    "tile_teal": lambda g: glaze(g, "2f6a66", 0.25),
    "tile_deep": lambda g: glaze(g, "163f45", 0.3, lime=0.7),
    "tile_floor": lambda g: glaze(g, "8d9186", 0.18, 0.28, lime=0.25, dust=0.15, floor=0.7),
    "tile_black": lambda g: glaze(g, "24302f", 0.2, 0.25, lime=0.3, dust=0.2, floor=0.4),
    "tile_gold": lambda g: glaze(g, "a07a2c", 0.3, 0.2),
    "stove_green": lambda g: glaze(g, "23503a", 0.25, 0.1, lime=0.1),
    "porcelain": lambda g: glaze(g, "cfcdc0", 0.02, 0.1, lime=0.55),
    "china": lambda g: glaze(g, "d3cfc2", 0.05, 0.12, crazed=0.3, lime=0.0, dust=0.3),
    "enamel_red": lambda g: glaze(g, "7a1a12", 0.05, 0.25, lime=0.1),
    # metal
    "brass": lambda g: metal(g, "c09a4c", "4a3518", 0.22, 0.45),
    "gilt": lambda g: metal(g, "c7a257", "5a4020", 0.32, 0.5),
    "bronze": lambda g: metal(g, "8a5f33", "2f4f42", 0.35, 0.75),
    "copper": lambda g: metal(g, "b5643a", "3f7a66", 0.25, 0.5),
    "iron": lambda g: metal(g, "4b4a48", "3c2416", 0.45, 0.65),
    "black_iron": lambda g: metal(g, "1d1c1b", "2c1a10", 0.45, 0.5),
    "steel": lambda g: metal(g, "9a9d9d", "4e4031", 0.28, 0.4),
    "chrome": lambda g: metal(g, "c3c8c8", "5a5245", 0.10, 0.35),
    "tread": lambda g: tread(g),
    "rust": lambda g: metal(g, "5a3a26", "5c2f14", 0.6, 1.0),
    "paint_grey": lambda g: paint(g, "5f6a68", "4a2a16", 0.42, 0.5, True),
    "paint_green": lambda g: paint(g, "3c5546", "4a2a16", 0.42, 0.55, True),
    "paint_red": lambda g: paint(g, "7c2015", "4a2a16", 0.42, 0.5, True),
    "paint_cream": lambda g: paint(g, "b5a988", "4a2a16", 0.38, 0.45, True),
    "paint_yellow": lambda g: paint(g, "a87f22", "4a2a16", 0.45, 0.6, True),
    "enamel": lambda g: paint(g, "c6c7bd", "2a211a", 0.2, 0.25, True),
    # soft
    "linen": lambda g: cloth(g, "c9c2b0", "8f8774", 500, 0.1),
    "sheet_white": lambda g: cloth(g, "d2d2ca", "9a9c96", 500, 0.1),
    "velvet_red": lambda g: cloth(g, "74181b", "2f0709", 700, 0.35),
    "velvet_green": lambda g: cloth(g, "1f3b2b", "0b1610", 700, 0.15, dust=0.12),
    "wool_grey": lambda g: cloth(g, "5b5a55", None, 300, 0.4),
    "wool_blue": lambda g: cloth(g, "2f4256", None, 300, 0.4),
    "canvas": lambda g: cloth(g, "8a7a58", None, 260, 0.1),
    "wicker": lambda g: cloth(g, "8c6b3e", "3a2712", 90, 0.0, 0.004),
    "carpet": lambda g: cloth(g, "46201c", "1f0c0b", 260, 0.3, 0.01, 0.7),
    "leather": lambda g: leather(g, "3c1a10", "87532f"),
    "leather_black": lambda g: leather(g, "14110f", "4a3a2c"),
    "leather_tan": lambda g: leather(g, "6d4522", "a67a48"),
    "case_teal": lambda g: paint(g, "1f5d60", "16343a", 0.35, 0.25),
    "case_mustard": lambda g: paint(g, "b07f1c", "5b3f0c", 0.4, 0.25),
    "rubber": lambda g: stone(g, "0c0c0c", "1d1c1a", 2.0, 0.6, veins=0.0, bump=0.001),
    "wax": lambda g: glaze(g, "d9cfae", 0.05, 0.4, 0, 0),
    "leaf_dead": lambda g: cloth(g, "5e4a22", "2c2110", 60, 0.0, 0.004),
    "soil": lambda g: stone(g, "120c08", "2c2018", 3.0, 0.95, veins=0.0, bump=0.01),
    "paper": lambda g: cloth(g, "c6b892", "a3946d", 900, 0.0, 0.001, 0.6),
    "ink": lambda g: finish(g, rgb("15120e"), 0.6, grime=0, dust=0.1),
    "white_letter": lambda g: finish(g, rgb("d8d4c4"), 0.5, grime=0.3, dust=0),
    "book": lambda g: books(g),
    # nature
    "crust": crust,
    "snow": snow,
    "murk": lambda g: g.surface(g.node("BsdfPrincipled", 0, {}, Base_Color=rgb("0d1512"), Roughness=0.03,
                                       Normal=g.bump(g.noise(g.pos, 6, 3), 0.004))),
    # glass and light
    "pane": lambda g: pane(g),
    "pane_frosted": lambda g: pane(g, 2.0),
    "glass": lambda g: clear_glass(g),
    "glass_green": lambda g: clear_glass(g, "3f7a50"),
    "glass_amber": lambda g: clear_glass(g, "8a4a16"),
    "bulb": lambda g: glow(g, "ffc98a", 30, 1.0),
    "flame": lambda g: glow(g, "ffb45a", 26, 1.0),
    "globe": lambda g: glow(g, "ffc286", 5.5, 1.0),
    "shade_linen": lambda g: glow(g, "ff9c4a", 2.6, 0.8),
    "shade_green": lambda g: glow(g, "0f7a3c", 0.55, 0.35),
    "exit_glow": lambda g: glow(g, "35ff8a", 3.2, 1.0),
    "dial_glow": lambda g: glow(g, "ffb060", 2.0),
    "lamp_red": lambda g: glow(g, "ff2a12", 6.0),
    "lamp_dead": lambda g: glaze(g, "8f8a78", 0.02, 0.15),
    "spring_glow": lambda g: glow(g, "49e6bd", 2.2),
    "embers": embers,
    "mirror": mirror,
} | mats_act2.TABLE


def material(name):
    """The named material. A name "picture:x" prints pictures.x on a card, "scene:x" makes it glow behind a
    window, "view:x" in the open."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    g = Graph(name)
    if name.startswith("picture:"):
        printed(g, name.split(":")[1])
    elif name.startswith("oil:"):
        printed(g, name.split(":")[1], 0.35, 0.5)
    elif name.startswith("scene:"):
        printed(g, name.split(":")[1], glow=2.6)
    elif name.startswith("view:"):
        printed(g, name.split(":")[1], glow=1.2)
    else:
        TABLE[name](g)
    return g.mat
