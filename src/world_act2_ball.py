"""The rooms of that night in "The Night of the Masks": card room, ballroom, chapel, and the bell tower above it.

Like world_act2_upstairs.py: new props have a comment, items lie on real surfaces. Import world, never this module.
"""
from world import (BULB, E, EMBER, LAMP, N, S, SNOW, SPRING, W, act, camera, decor, door, enemy, item, light, rect,
                   room, solid)

GREEN, MOON = [0.45, 1.0, 0.55], [0.55, 0.70, 1.0]        # card table, storm

CARDROOM = room(
    "Card room", [6.4, 6.6, 3.5], [2.8, 8.9], floor=1,
    surface="carpet", music="mus_upstairs", ambience="amb_fire", ambient=[0.018, 0.030, 0.022],
    solids=[
        # Round, green cloth, six chairs pushed under. In the middle three brass rings, one inside the other: who, with what, where
        solid("table", "midnight_table", [2.1, 2.3, 4.3, 4.5], 0.78, S),
        solid("lectern", "lectern", [0.25, 5.3, 1.0, 6.05], 1.15, E),                   # the house book lies open on it
        solid("bar", "drinks_cabinet", [2.3, 6.1, 4.3, 6.6], 1.1, S),
        solid("games", "tall_bookcase", [0, 1.3, 0.5, 3.5], 2.4, E),
        solid("armchair", "armchair", [5.4, 5.5, 6.3, 6.4], 1.0, S),
    ],
    decor=[
        decor("lamp", "billiard_lamp", [3.2, 3.4, 2.15], [1.5, 0.38, 0.9]),             # brass bar with two green glass shades
        decor("masks", "mask_wall", [6.4, 1.9, 1.2], [2.2, 0.16, 1.5], W),              # twelve hooks: animals, and one hook with no mask
        decor("window", "tall_window", [5.3, 6.6, 1.0], [1.0, 0.2, 2.0], S),
        decor("clock", "wall_clock", [1.7, 6.6, 1.9], [0.6, 0.2, 0.6], S),
        decor("rug", "rug", [3.2, 3.4, 0], [3.6, 3.4, 0.02]),
        decor("lamp_book", "desk_lamp", [0, 5.7, 1.5], [0.25, 0.25, 0.4], E),
    ],
    doors=[
        door("cardroom_corridor", [3.2, 0], N),
        door("cardroom_ballroom", [6.4, 4.0], W, "wood", 1.1,
             {"kind": "blocked", "text": "Bolted from the ballroom side. A gramophone is playing behind it, very slowly."}),
    ],
    cameras=[
        camera("c1", [6.0, 6.3, 2.9], [3.0, 2.4, -0.2], 50, rect(0, 0, 6.4, 4.4)),
        camera("c2", [1.3, 0.3, 3.0], [3.4, 4.6, 0.0], 51, rect(0, 2.4, 6.4, 6.6)),
    ],
    lights=[
        light([2.85, 3.4, 2.1], GREEN, 40, 0.1),
        light([3.55, 3.4, 2.1], GREEN, 40, 0.1, 0.1),
        light([0.35, 5.7, 2.0], LAMP, 28, 0.08),
        light([5.3, 6.2, 2.0], SNOW, 45, 0.5),
        light([6.0, 1.9, 2.9], LAMP, 18, 0.08, 0.2),
    ],
    items=[
        item("cardroom_shells", "shells", 3, [3.9, 6.33, 1.1]),
        item("cardroom_honey", "pine_honey", 1, [2.7, 6.33, 1.1]),
    ],
    enemies=[
        enemy("cardroom_1", "steeped_d", [1.3, 4.3], E, pose="down"),
    ],
    interact=[
        act("cardroom_book", "note", "House book", [0.75, 5.6, 1.15], 1.2, note="house_book"),
        act("cardroom_masks", "look", "Masks", [6.2, 1.9, 1.6], 1.1,
            text="Heron, badger, trout, moth. One hook is empty, and the label under it says \"Hare\"."),
        act("cardroom_table", "look", "Card table", [3.2, 4.3, 0.8], 1.1,
            text="Six chairs, and three brass rings set into the cloth. Who, with what, where. It was only a game."),
        act("cardroom_walk", "trigger", "", [3.2, 1.2, 0], 1.6, ["rescued"], effect={"dialogue": "walk_cardroom"}),
    ],
)

BALLROOM = room(
    "Ballroom", [14, 11, 5.8], [9.5, 8.9], floor=1,
    surface="wood", music="mus_ball", ambience="amb_ballroom", ambient=[0.022, 0.026, 0.040],
    solids=[
        # The case of a tower clock, twice as tall as a man; at hand height three brass rings, one under the other
        solid("clock", "midnight_clock", [6.1, 10.2, 7.9, 11.0], 3.6, S),
        solid("pillar_w", "mirror_pillar", [3.3, 8.5, 3.75, 8.95], 5.8),                # clad in strips of mirror, some fallen out
        solid("pillar_e", "mirror_pillar", [10.25, 8.5, 10.7, 8.95], 5.8),
        solid("bandstand", "bandstand", [11.8, 8.6, 14.0, 11.0], 0.5, S),               # empty chairs, one cello on its side
        solid("gramophone", "gramophone_table", [0, 7.2, 0.9, 8.3], 0.85, E),
        solid("buffet", "sideboard", [0, 0.5, 0.7, 2.9], 1.0, E),
        solid("chairs", "ball_chairs", [13.4, 1.4, 14.0, 7.4], 0.95, W),                # a row along the wall, paper hats on them
        solid("champagne", "champagne_table", [9.6, 0, 11.4, 0.7], 0.82, N),            # a pyramid of glasses, half of it standing
    ],
    decor=[
        decor("chandelier", "ball_chandelier", [7.0, 5.5, 3.1], [2.2, 2.2, 2.0]),       # crystal, one side torn down, still lit
        decor("streamers", "paper_streamers", [7.0, 5.5, 5.15], [11.0, 8.0, 0.5]),       # from wall to wall, stiff with white crust
        decor("horn", "gramophone", [0.45, 7.75, 0.85], [0.5, 0.5, 0.7], E),
        decor("mirror_w", "ball_mirror", [2.4, 11, 0.6], [2.6, 0.12, 3.4], S),
        decor("mirror_e", "ball_mirror", [9.6, 11, 0.6], [2.2, 0.12, 3.4], S),
        decor("window_1", "tall_window", [14, 2.6, 0.95], [1.5, 0.2, 3.3], W),
        decor("window_2", "tall_window", [14, 6.2, 0.95], [1.5, 0.2, 3.3], W),
        decor("window_3", "tall_window", [3.0, 0, 0.95], [1.5, 0.2, 3.3], N),
        decor("banner", "new_year_garland", [7.0, 0.05, 3.5], [6.0, 0.1, 0.5], N),
    ],
    doors=[
        door("ballroom_corridor", [7.0, 0], N, "double", 1.8, {"kind": "blocked", "text": "Locked."}),
        door("ballroom_cardroom", [0, 4.0], E, "wood", 1.1,
             {"kind": "bolt", "text": "", "openText": "The bolt slides back. The card room is next door.", "sound": "door_bolt"}),
    ],
    cameras=[
        camera("c1", [1.0, 0.8, 4.6], [6.1, 7.9, -0.1], 49, rect(0, 4.6, 14, 11)),
        camera("c2", [13.4, 7.4, 4.4], [6.0, 2.7, -0.2], 48, rect(0, 0, 9.0, 6.2)),
        camera("c3", [2.3, 8.2, 3.9], [11.0, 3.0, 0.0], 38, rect(7.6, 0, 14, 7.6)),
    ],
    lights=[
        light([7.0, 5.5, 3.0], BULB, 210, 0.6, 0.25),
        light([13.6, 2.6, 2.6], SNOW, 110, 0.7),
        light([13.6, 6.2, 2.6], SNOW, 110, 0.7),
        light([3.0, 0.4, 2.6], SNOW, 90, 0.7),
        light([7.0, 9.7, 2.9], LAMP, 46, 0.1),
        light([0.9, 7.7, 1.9], LAMP, 24, 0.08, 0.2),
    ],
    items=[
        item("ballroom_ammo", "pistol_ammo", 10, [0.38, 1.7, 1.0]),
        item("ballroom_shells", "shells", 3, [9.95, 0.35, 0.82]),
        item("ballroom_flare", "flares", 1, [0.55, 7.38, 0.85]),
        item("ballroom_bandage", "bandage", 1, [12.2, 8.8, 0.5]),
    ],
    enemies=[
        enemy("ballroom_1", "steeped_d", [5.0, 5.4], E),
        enemy("ballroom_2", "steeped_d", [9.3, 5.7], N, pose="down", wake=["wrong_1"], delay=1.5),
        enemy("ballroom_3", "steeped_d", [4.9, 8.4], S, pose="down", wake=["wrong_2"], delay=1.5),
        enemy("ballroom_4", "steeped_d", [9.0, 2.6], W, pose="down", wake=["wrong_3"], delay=1.5),
        enemy("ballroom_guilty", "guilty", [9.4, 7.0], 2.6, ["case_solved"]),
    ],
    interact=[
        act("ballroom_enter", "trigger", "", [7.0, 1.6, 0], 2.0, effect={"dialogue": "ballroom_enter"}),
        act("ballroom_clock", "clock", "Midnight Clock", [7.0, 10.1, 1.3], 1.3, ["!case_solved"]),
        act("ballroom_clock_done", "look", "Midnight Clock", [7.0, 10.1, 1.3], 1.3, ["case_solved"],
            text="Three names, lit up. For the first time in sixty years it is past midnight."),
        act("ballroom_gramophone", "look", "Gramophone", [0.6, 7.9, 1.0], 1.1,
            text="Nobody winds it, and it hasn't stopped. A waltz at half speed. You could still dance to it, if you were dead."),
        act("ballroom_glasses", "look", "Champagne", [10.7, 0.5, 0.9], 1.1,
            text="A pyramid of glasses, poured at a quarter to twelve. Nobody drank. They were called to the water."),
        act("ballroom_walk", "trigger", "", [7.0, 3.6, 0], 2.4, ["rescued"], effect={"dialogue": "walk_ballroom"}),
    ],
)

CHAPEL = room(
    "Chapel", [7.6, 6.4, 4.8], [-8.9, 3.6], floor=1,
    surface="stone", music="mus_chapel", ambience="amb_chapel", ambient=[0.018, 0.024, 0.036],
    solids=[
        solid("altar", "altar", [0.2, 2.45, 1.0, 3.95], 1.0, E),                          # white cloth, stiff; top at 1.0
        # Six pews, three to a side, 55 cm deep with 45 cm between them; seat at 0.46
        solid("pew_s1", "pew", [3.0, 1.15, 3.55, 2.6], 0.95, W),
        solid("pew_s2", "pew", [4.0, 1.15, 4.55, 2.6], 0.95, W),
        solid("pew_s3", "pew", [5.0, 1.15, 5.55, 2.6], 0.95, W),
        solid("pew_n1", "pew", [3.0, 3.8, 3.55, 5.25], 0.95, W),
        solid("pew_n2", "pew", [4.0, 3.8, 4.55, 5.25], 0.95, W),
        solid("pew_n3", "pew", [5.0, 3.8, 5.55, 5.25], 0.95, W),
        solid("candles", "candle_stand", [0.2, 0.3, 0.7, 2.0], 1.1, E),                 # forty-one small candles, all burning
        solid("font", "holy_water_font", [6.9, 5.6, 7.5, 6.2], 0.95, S),                # frozen over
    ],
    decor=[
        # A jagged crack from the altar steps to the first pews, a hand wide, lit pale green from below; mist rises from it
        decor("crack", "floor_crack", [2.05, 3.2, 0], [2.4, 1.3, 0.01], E),
        decor("rose", "chapel_rose", [0, 3.2, 1.5], [1.9, 0.2, 1.9], E),                # round window: a spring under stars, in coloured glass
        decor("window_1", "arched_window", [2.3, 0, 1.7], [1.0, 0.2, 2.2], N),
        decor("window_2", "arched_window", [5.0, 0, 1.7], [1.0, 0.2, 2.2], N),
        decor("collection", "collection_box", [7.6, 4.7, 1.0], [0.3, 0.2, 0.35], W),
    ],
    doors=[
        door("chapel_corridor", [7.6, 3.2], W, "oak"),
        door("chapel_tower", [1.5, 6.4], S, "oak", 1.1,
             {"kind": "key", "item": "tower_key", "openText": "The key turns easily. Somebody has kept the lock oiled.",
              "text": "The bell tower. Locked. Somebody has worn the doorstep hollow.", "sound": "door_unlock", "takes": True}),
    ],
    cameras=[
        camera("c1", [7.3, 0.4, 3.3], [2.4, 3.7, -0.4], 50, rect(0, 0, 5.2, 6.4)),
        camera("c2", [0.5, 5.7, 3.6], [5.4, 2.4, 0.2], 48, rect(4.2, 0, 7.6, 6.4)),
    ],
    lights=[
        light([0.6, 1.0, 1.45], EMBER, 34, 0.3, 0.35),
        light([2.0, 3.2, 0.35], SPRING, 30, 0.4, 0.15),
        light([0.5, 3.2, 3.0], MOON, 60, 0.8),
        light([2.3, 0.4, 2.9], SNOW, 60, 0.5),
        light([5.0, 0.4, 2.9], SNOW, 60, 0.5),
    ],
    items=[
        item("chapel_ammo", "pistol_ammo", 8, [5.3, 4.3, 0.46]),
        item("chapel_honey", "pine_honey", 1, [0.65, 2.75, 1.0]),
    ],
    enemies=[
        enemy("chapel_1", "steeped_c", [1.9, 1.7], E, pose="down"),
    ],
    interact=[
        act("chapel_crack", "look", "Crack in the floor", [2.2, 3.2, 0.1], 1.1,
            text="It goes down a long way, and it is breathing. The spring has been up here, too."),
        act("chapel_candles", "look", "Candles", [0.7, 1.0, 1.1], 1.0,
            text="Forty-one candles, and every one is fresh. Somebody comes here every night."),
        act("chapel_walk", "trigger", "", [6.4, 3.2, 0], 1.6, ["rescued"], effect={"dialogue": "walk_chapel"}),
    ],
)

TOWER = room(
    "Bell tower", [6.6, 6.6, 5.2], [-9.4, 9.2], floor=2,
    surface="wood", music="mus_chapel", ambience="amb_tower", ambient=[0.024, 0.032, 0.052],
    solids=[
        # A child's bed, 1.4 m long. At its foot end a trunk, and on that a folded blanket: he sleeps with his knees up
        solid("bed", "short_bed", [5.5, 0.5, 6.6, 2.6], 0.55, W),
        solid("shoes", "shoe_rows", [1.9, 3.6, 4.6, 5.2], 0.14, S),                     # forty-one pairs in four rows, dry and polished
        solid("bench", "cobbler_bench", [0, 2.9, 0.7, 4.5], 0.62, E),                   # brushes, rags, one shoe in work, a lantern
        solid("snowdrift", "snowdrift", [5.2, 5.5, 6.6, 6.6], 0.5, W),
    ],
    decor=[
        decor("bell", "tower_bell", [3.25, 4.4, 2.5], [1.5, 1.5, 1.7]),                  # the big bell; its clapper is wrapped in a towel
        # Openings without glass, 1.0 m from the floor: storm and night behind them
        decor("arch_n", "belfry_arch", [3.4, 6.6, 1.0], [2.4, 0.3, 2.8], S),
        decor("arch_e", "belfry_arch", [6.6, 4.1, 1.0], [2.2, 0.3, 2.8], W),
        decor("arch_w", "belfry_arch", [0, 5.6, 1.0], [1.4, 0.3, 2.8], E),
        decor("lantern", "storm_lantern", [0.35, 4.2, 0.62], [0.2, 0.2, 0.35], E),
        decor("aprons", "coat_hooks", [6.6, 1.5, 1.5], [0.8, 0.15, 0.4], W),
    ],
    doors=[door("tower_chapel", [1.8, 0], N, "oak", 1.1, {"kind": "blocked", "text": "Locked."})],
    cameras=[
        camera("c1", [6.2, 0.35, 3.0], [2.9, 4.6, 1.0], 58, rect(0, 3.3, 6.6, 6.6)),
        camera("c2", [0.5, 6.1, 3.1], [4.0, 1.6, 0.1], 50, rect(0, 0, 6.6, 3.8)),
    ],
    lights=[
        light([0.5, 4.1, 1.2], LAMP, 40, 0.1, 0.25),
        light([3.4, 6.3, 2.6], MOON, 90, 0.8),
        light([6.3, 4.1, 2.6], MOON, 80, 0.8),
        light([0.3, 5.6, 2.6], MOON, 45, 0.6),
    ],
    items=[
        item("tower_flare", "flares", 1, [0.35, 3.2, 0.62]),
        item("tower_stollen", "stollen", 1, [5.9, 2.4, 0.55]),
    ],
    enemies=[],
    interact=[
        act("tower_enter", "trigger", "", [1.8, 1.3, 0], 1.8, ["!rescued"], effect={"dialogue": "tower_enter"}),
        act("tower_bed", "look", "Bed", [5.6, 1.4, 0.6], 1.1,
            text="A child's bed. The blanket is folded so neatly that it hurts to look at."),
        act("tower_shoes", "look", "Shoes", [3.2, 3.6, 0.2], 1.1,
            text="Forty-one pairs, dry and polished, in rows by size. They are waiting for somebody to come up again."),
        act("tower_list", "note", "List on the bench", [0.5, 3.8, 0.7], 1.0, note="shoe_list"),
        act("tower_walk", "trigger", "", [1.8, 1.3, 0], 1.8, ["rescued"], effect={"dialogue": "walk_tower"}),
    ],
)
