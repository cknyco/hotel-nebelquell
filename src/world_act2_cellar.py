"""The two new rooms below the house in "The Night of the Masks", and the new doors of the lobby and the kitchen.

Like world_act2_upstairs.py: new props have a comment, items lie on real surfaces. Import world, never this module.
"""
from world import BULB, E, EMBER, LAMP, N, S, SNOW, SPRING, W, act, camera, decor, door, enemy, item, light, rect, room, solid

LAUNDRY = room(
    "Laundry", [11.5, 8.6, 4.3], [22, 10.6], floor=-1,
    surface="tile", music="mus_depths", ambience="amb_laundry", ambient=[0.034, 0.036, 0.034],
    solids=[
        # Bed sheets on lines, stiff and yellow at the edges, their hems 35 cm above the floor: feet and shadows show under them
        solid("sheet_s1", "hanging_sheet", [2.7, 2.85, 5.0, 2.95], 1.85, S),
        solid("sheet_s2", "hanging_sheet", [6.2, 2.85, 8.5, 2.95], 1.85, S),
        solid("sheet_n1", "hanging_sheet", [2.7, 4.7, 5.0, 4.8], 1.85, S),
        solid("sheet_n2", "hanging_sheet", [6.2, 4.7, 8.5, 4.8], 1.85, S),
        solid("copper_1", "wash_copper", [0.6, 7.2, 2.0, 8.6], 1.15, S),                # bricked-in kettle with a fire door, steaming
        solid("copper_2", "wash_copper", [2.4, 7.2, 3.8, 8.6], 1.15, S),
        solid("mangle", "mangle", [5.4, 7.5, 7.4, 8.6], 1.35, S),                       # iron, two rollers, a robe half way through
        solid("ironing", "ironing_table", [3.6, 0, 6.0, 0.9], 0.86, N),                 # padded table, three flat irons, folded robes
        solid("shelf", "linen_shelf", [7.2, 0, 9.6, 0.6], 2.0, N),
        solid("baskets", "linen_baskets", [10.6, 1.4, 11.5, 3.4], 0.75, W),
    ],
    decor=[
        decor("line_s", "washing_line", [5.75, 2.9, 1.84], [11.5, 0.05, 0.04]),         # a rope from wall to wall, wooden pegs
        decor("line_n", "washing_line", [5.75, 4.75, 1.84], [11.5, 0.05, 0.04]),
        decor("hook", "hook_rail", [11.5, 4.4, 1.4], [0.6, 0.1, 0.3], W),
        decor("lamp_w", "enamel_lamp", [1.6, 3.8, 3.3], [0.5, 0.5, 0.4]),
        decor("lamp_e", "enamel_lamp", [9.7, 3.8, 3.3], [0.5, 0.5, 0.4]),
        decor("pipes", "pipe_run", [5.6, 8.6, 3.4], [10.0, 0.4, 0.6], S),
        decor("shaft", "small_window", [9.6, 8.6, 2.5], [1.4, 0.2, 0.9], S),            # high up, half under the snow
    ],
    doors=[
        door("laundry_corridor", [0, 1.6], E, "metal"),
        door("laundry_winecellar", [11.5, 6.2], W, "oak"),
    ],
    cameras=[
        camera("c1", [10.8, 1.2, 3.8], [3.5, 2.4, -0.8], 50, rect(0, 0, 8.4, 4.2)),
        camera("c2", [0.3, 0.9, 3.6], [4.8, 6.5, -0.9], 49, rect(0, 3.2, 8.8, 8.6)),
        camera("c3", [4.6, 7.1, 4.0], [10.5, 4.0, -0.2], 50, rect(7.6, 0, 11.5, 8.6)),
    ],
    lights=[
        light([1.6, 3.8, 3.2], BULB, 85, 0.12, 0.3),
        light([9.7, 3.8, 3.2], BULB, 85, 0.12, 0.15),
        light([1.3, 6.9, 0.45], EMBER, 26, 0.2, 0.4),
        light([3.1, 6.9, 0.45], EMBER, 26, 0.2, 0.4),
        light([9.6, 8.2, 2.9], SNOW, 50, 0.5),
        light([4.8, 1.2, 2.9], LAMP, 26, 0.08, 0.2),
    ],
    items=[
        item("laundry_tower_key", "tower_key", 1, [11.44, 4.324, 1.53], {"sets": ["tower_key_taken"], "dialogue": "tower_key"}, hangs=W),
        item("laundry_ammo", "pistol_ammo", 8, [3.9, 0.55, 0.86]),
        item("laundry_sage", "sage", 1, [10.95, 1.8, 0.75]),
        item("laundry_flare", "flares", 1, [5.7, 7.85, 0.9]),
    ],
    enemies=[
        enemy("laundry_1", "steeped_b", [7.4, 3.8], W),
        enemy("laundry_2", "steeped_b", [4.0, 6.0], E, pose="down", wake=["tower_key_taken"], delay=1.5),
    ],
    interact=[
        act("laundry_book", "note", "Washing book", [5.2, 0.5, 0.9], 1.1, note="washing_book"),
        act("laundry_copper", "look", "Copper", [2.2, 7.3, 1.1], 1.2,
            text="Bath robes, on the boil since 1962. They must be clean by now."),
        act("laundry_mangle", "look", "Mangle", [7.0, 7.6, 1.0], 1.1,
            text="Fingers away, says the sign. Somebody has scratched \"too late\" underneath."),
        act("laundry_walk", "trigger", "", [2.0, 1.6, 0], 1.8, ["rescued"], effect={"dialogue": "walk_laundry"}),
    ],
)

WINECELLAR = room(
    "Wine cellar", [11, 8.6, 3.4], [34.3, 9.2], floor=-1,
    surface="stone", music="mus_depths", ambience="amb_cellar", ambient=[0.016, 0.020, 0.020],
    solids=[
        solid("tuns", "wine_tuns", [3.0, 7.0, 8.4, 8.6], 2.0, S),                       # three great tuns in a row, carved fronts
        solid("casks", "cask_stack", [0, 2.6, 1.3, 5.4], 1.8, E),
        solid("rack", "bottle_bin", [4.2, 3.3, 6.6, 4.0], 1.15, S),                     # low rack with bottles from both sides
        solid("rack_s", "bottle_rack", [4.0, 0, 6.6, 0.6], 2.0, N),
        # A corner of the floor that has sunk: broken flagstones, black water, a drowned cask with crust round it
        solid("flood", "sunken_corner", [8.0, 0, 11.0, 3.2], 0.22, W),
        solid("table", "tasting_table", [9.4, 5.0, 11.0, 5.9], 0.78, S),                # a cask end on trestles, four glasses, a candle
    ],
    decor=[
        decor("lamp_table", "candelabra", [10.6, 5.5, 0.78], [0.35, 0.35, 0.45]),
        decor("lamp_w", "enamel_lamp", [2.6, 3.0, 2.5], [0.4, 0.39, 0.5]),
        decor("exit", "exit_sign", [2.2, 0, 2.55], [0.5, 0.1, 0.25], N),
        decor("arches", "cellar_vault", [5.5, 4.3, 3.0], [11.0, 8.6, 0.4]),             # two ribs of brick across the room
    ],
    doors=[
        door("winecellar_laundry", [0, 7.4], E, "oak"),
        door("winecellar_kitchen", [2.2, 0], N, "oak", 1.1,
             {"kind": "bolt", "text": "", "openText": "The bolt slides back. Stairs lead up to the kitchen.", "sound": "door_bolt"}),
    ],
    cameras=[
        camera("c1", [10.7, 3.4, 2.6], [2.6, 4.1, -0.1], 49, rect(0, 0, 7.4, 8.6)),
        camera("c2", [3.0, 2.4, 2.9], [8.8, 3.4, 0.4], 48, rect(6.6, 0, 11, 8.6)),
    ],
    lights=[
        light([10.6, 5.5, 1.45], LAMP, 44, 0.1, 0.35),
        light([2.6, 3.0, 2.4], BULB, 55, 0.12, 0.4),
        light([2.2, 0.4, 2.5], [0.20, 1.0, 0.45], 12, 0.1),
        light([9.5, 1.6, 0.5], SPRING, 26, 0.6, 0.1),
        light([5.6, 5.6, 2.8], LAMP, 30, 0.1, 0.2),
    ],
    water=[{"box": [8.2, 0.2, 10.8, 3.0], "z": 0.12, "drainedZ": 0.12, "drainedWhen": []}],
    items=[
        item("winecellar_ammo", "pistol_ammo", 8, [9.7, 5.55, 0.78]),
        item("winecellar_shells", "shells", 3, [1.0, 2.9, 0.9]),
        item("winecellar_arnica", "arnica", 1, [6.1, 0.42, 1.0]),
    ],
    enemies=[
        enemy("winecellar_1", "steeped_c", [5.6, 5.4], W, pose="down"),
    ],
    interact=[
        act("winecellar_tuns", "look", "Great tun", [4.8, 7.0, 1.0], 1.2,
            text="Nine thousand litres. According to the menu, table six wanted water."),
        act("winecellar_flood", "look", "Sunken corner", [8.1, 2.6, 0.2], 1.1,
            text="The floor has given way. The water is black, and it is a little warmer than it should be."),
        act("winecellar_walk", "trigger", "", [1.6, 6.8, 0], 1.8, ["rescued"], effect={"dialogue": "walk_winecellar"}),
    ],
)

# What the two old rooms get. Everything else in them stays exactly as it is.
LOBBY_DOOR = door("lobby_corridor", [0, 7.3], E, "lift", 1.2, {
    "kind": "lift", "when": ["pump_on"], "sound": "lift_ride",
    "text": "The lift runs on water pressure, and there is none. Somebody would have to start the pump in Hydrotherapy.",
    "openText": "Water rushes in the wall. The lift comes down, slowly, with its light on."})
LOBBY_SIGN = act("lobby_sign", "sign", "Guest book", [2.75, 7.0, 1.2], 1.1, ["rescued"])
KITCHEN_DOOR = door("kitchen_winecellar", [8.5, 7.0], W, "oak", 1.1, {
    "kind": "blocked", "text": "The cellar stairs. Bolted from below. It smells of wine and wet stone."})
