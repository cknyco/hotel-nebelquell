"""The upper corridor of "The Night of the Masks" and four of the rooms on it, in the shape of world.py.

New props are named here for the first time; what each of them is stands in the comment beside it. An item lies on a real
surface: where one lies on a new prop, that prop needs a surface at that height. Import world, never this module.
"""
from world import (BULB, E, EMBER, LAMP, N, S, SNOW, W, act, camera, decor, door, enemy, item, light, rect, room,
                   solid)

WHITE = [0.95, 0.98, 1.0]        # the examination lamp

CORRIDOR = room(
    "Upper corridor", [24, 3.6, 3.6], [-1, 5.0], floor=1,
    surface="carpet", music="mus_upstairs", ambience="amb_corridor", ambient=[0.020, 0.022, 0.032],
    solids=[
        solid("room_service", "room_service", [4.6, 0, 5.6, 0.6], 0.95, N),             # trolley, two plates, silver dome; top 0.78
        solid("linen_cart", "linen_cart", [10.7, 2.95, 12.1, 3.6], 1.1, S),             # folded sheets on top at 0.95
        solid("bench", "gallery_bench", [12.0, 0, 13.8, 0.6], 0.9, N),
        # Clockwork figure in livery, white gloves, a blank enamel face; brass plate on the chest: NUR MIT MASKE
        solid("doorman", "doorman", [18.85, 2.9, 19.5, 3.55], 2.0, S),
    ],
    decor=[
        decor("runner", "carpet_runner", [12, 1.8, 0], [22.6, 1.6, 0.02]),
        decor("telephone", "wall_telephone", [9.4, 3.6, 1.3], [0.3, 0.2, 0.45], S),
        decor("swinging_lamp", "swinging_lamp", [8.4, 1.8, 2.55], [0.4, 0.4, 1.05]),    # hangs askew on its chain, shade dented
        decor("skylight", "skylight", [20.4, 1.8, 3.58], [1.8, 1.3, 0.02]),             # panes gone, snow on the frame
        decor("lamp_w", "wall_lamp", [4.6, 3.6, 1.95], [0.25, 0.25, 0.4], S),
        decor("lamp_m", "wall_lamp", [13.2, 3.6, 1.95], [0.25, 0.25, 0.4], S),
        decor("lamp_e", "wall_lamp", [23.0, 0, 1.95], [0.25, 0.25, 0.4], N),
        decor("guest_list", "notice_board", [15.2, 3.6, 1.3], [0.8, 0.06, 0.7], S),
        decor("shoes_22", "shoe_marks", [4.2, 0, 0], [0.45, 0.35, 0.01], N),            # two clean soles in the dust, no shoes
        decor("shoes_14", "shoe_marks", [8.6, 0, 0], [0.45, 0.35, 0.01], N),
        decor("shoes_card", "shoe_marks", [6.0, 3.6, 0], [0.45, 0.35, 0.01], S),
        decor("picture_w", "winter_landscape", [7.1, 0, 1.5], [1.1, 0.08, 0.7], N),
        decor("picture_e", "oil_painting", [18.3, 0, 1.4], [0.9, 0.08, 1.15], N),
    ],
    doors=[
        door("corridor_lobby", [1.6, 3.6], S, "lift", 1.2, {"kind": "lift", "when": ["pump_on"], "text": "The lift is somewhere else."}),
        door("corridor_cardroom", [7.0, 3.6], S),
        door("corridor_ballroom", [17.5, 3.6], S, "double", 1.8,
             {"kind": "key", "item": "hare_mask", "takes": False, "sound": "doorman_bow",
              "text": "The clockwork doorman puts an arm across the door. The plate on his chest says: masks only.",
              "openText": "I hold up the hare. The doorman looks at it for a long time. Then he bows."}),
        door("corridor_room22", [3.2, 0], N),
        door("corridor_room14", [9.6, 0], N),
        door("corridor_direction", [15.4, 0], N),
        door("corridor_surgery", [21.2, 0], N),
        door("corridor_chapel", [0, 1.8], E, "oak"),
        door("corridor_laundry", [24, 1.8], W, "metal"),
    ],
    cameras=[
        camera("c1", [11.4, 0.8, 3.1], [3.3, 2.1, -0.5], 48, rect(0, 0, 8.6, 3.6)),
        camera("c2", [3.6, 0.7, 3.2], [12.6, 2.3, 0.4], 45, rect(7.4, 0, 16.2, 3.6)),
        camera("c3", [12.6, 0.8, 3.1], [20.8, 2.1, -0.6], 50, rect(15.2, 0, 24, 3.6)),
    ],
    lights=[
        light([4.6, 3.3, 2.15], LAMP, 26, 0.08, 0.15),
        light([8.4, 1.8, 2.5], BULB, 60, 0.12, 0.45),
        light([13.2, 3.3, 2.15], LAMP, 26, 0.08, 0.2),
        light([20.4, 1.8, 3.3], SNOW, 120, 0.7),
        light([23.0, 0.3, 2.15], LAMP, 20, 0.08, 0.3),
        light([1.6, 2.9, 2.9], BULB, 22, 0.1),
    ],
    items=[
        item("corridor_ammo", "pistol_ammo", 8, [13.3, 0.32, 0.45]),
        item("corridor_flare", "flares", 1, [11.0, 3.2, 0.95]),
        item("corridor_stollen", "stollen", 1, [5.2, 0.32, 0.78]),
    ],
    enemies=[
        enemy("corridor_1", "steeped_b", [12.5, 1.7], W),
        enemy("corridor_2", "steeped_d", [12.4, 1.9], E, ["mask_taken"]),
    ],
    interact=[
        act("corridor_arrive", "trigger", "", [1.6, 2.4, 0], 2.0, ["!rescued"], effect={"dialogue": "upstairs"}),
        act("corridor_arrive_together", "trigger", "", [1.6, 2.4, 0], 2.0, ["rescued", "!done:corridor_arrive"],
            effect={"dialogue": "upstairs_together"}),
        act("corridor_call", "talk", "House telephone", [9.4, 3.5, 1.4], 1.1, ["!rescued"], rings=True,
            effect={"sets": ["call_4"], "dialogue": "call_4"}),
        act("corridor_pipes", "look", "House telephone", [9.4, 3.5, 1.4], 1.1, ["rescued"],
            text="Nobody on the line. Only the pipes, and they still ask the same thing. Who?"),
        act("corridor_invitation", "note", "Invitation", [15.2, 3.5, 1.5], 1.1, note="invitation"),
        act("corridor_doorman", "look", "Doorman", [19.4, 2.8, 1.2], 1.0,
            text="A clockwork doorman, still wound up. Nobody without a mask gets past him."),
        act("corridor_shoes", "look", "Marks on the floor", [8.5, 0.3, 0.1], 0.9,
            text="Clean marks in the dust, where shoes stood in front of every door. Somebody has collected them."),
        act("corridor_walk", "trigger", "", [2.4, 1.8, 0], 2.4, ["rescued"], effect={"dialogue": "walk_corridor"}),
    ],
)

# A door like the others. Nothing in the game points to this room or explains it: no trigger, no slip, and at
# most one short sentence for whoever looks closely
ROOM22 = room(
    "Room 22", [6.4, 5.8, 3.1], [-1, -1.1], floor=1,
    surface="wood", music="mus_safe", ambience="amb_small", ambient=[0.050, 0.038, 0.028],
    solids=[
        solid("beds", "beds_together", [0, 1.5, 2.1, 3.5], 0.62, E),                    # two beds, one blanket over the gap
        solid("nightstand", "nightstand", [0, 3.55, 0.5, 4.0], 0.58, E),
        solid("stove", "iron_stove", [0, 0.2, 0.75, 0.95], 1.05, E),                    # small, black, its door glows
        solid("suitcases", "open_suitcases", [3.2, 0, 4.7, 0.55], 0.75, N),             # on a rack: good socks, a teal sleeve
        solid("table", "coffee_table", [5.1, 0.35, 6.0, 1.25], 0.72, N),                  # their own coffee pot, two cups
        solid("armchair", "armchair", [5.5, 1.7, 6.4, 2.6], 1.0, W),
        solid("trunk", "steamer_trunk", [5.7, 3.15, 6.4, 4.65], 0.7, W),
        solid("wardrobe", "wardrobe", [4.9, 5.2, 6.4, 5.8], 2.1, S),
        solid("desk", "writing_desk", [0.5, 5.2, 2.0, 5.8], 0.78, S),
    ],
    decor=[
        decor("window", "tall_window", [5.5, 0, 0.85], [1.3, 0.2, 2.1], N),
        decor("travel_radio", "travel_radio", [0.95, 5.5, 0.78], [0.42, 0.2, 0.3], S),  # leather case, dial lit; it is of 2026
        decor("lamp_bed", "desk_lamp", [0.25, 3.85, 0.58], [0.3, 0.3, 0.45], E),
        decor("lamp_desk", "desk_lamp", [1.7, 5.5, 0.78], [0.3, 0.3, 0.45], S),
        decor("rug", "rug", [3.4, 2.7, 0], [2.4, 1.6, 0.02]),
        decor("coats", "coat_hooks", [0, 4.6, 1.5], [0.6, 0.15, 0.4], E),
        # Their own book, lying flat, the title El Laberinto del Olvido readable on the cover. The front is a texture of its own:
        # src/pictures/book.png if it exists
        decor("book", "our_book", [0.27, 3.68, 0.58], [0.15, 0.22, 0.03], E),
        # Two pencil drawings by Jhon in plain frames, each a texture of its own: src/pictures/drawing_1.png and drawing_2.png if they
        # exist, until then a few pencil lines
        decor("drawing_1", "drawing_mountains", [4.12, 5.8, 1.45], [0.36, 0.03, 0.46], S),
        decor("drawing_2", "drawing_cable_car", [4.58, 5.8, 1.45], [0.36, 0.03, 0.46], S),
        # At the foot of the wall by the stove, on Jhon's side of the bed: a folded blanket with brown hairs on it, and a bowl
        decor("blanket", "dog_blanket", [1.5, 1.02, 0], [0.75, 0.55, 0.04], N),
    ],
    doors=[door("room22_corridor", [3.2, 5.8], S)],
    cameras=[
        camera("c1", [6.1, 0.4, 2.8], [2.1, 4.0, -0.1], 50, rect(0, 2.2, 6.4, 5.8)),
        camera("c2", [0.4, 5.3, 2.8], [4.2, 1.3, 0.3], 49, rect(0, 0, 6.4, 3.0)),
        camera("c3", [4.4, 2.3, 1.35], [5.55, 0.4, 0.95], 38, []),                      # the two cups and the snow behind them
    ],
    lights=[
        light([0.45, 3.85, 1.05], LAMP, 30, 0.08),
        light([1.7, 5.2, 1.25], LAMP, 26, 0.08),
        light([0.95, 0.6, 0.55], EMBER, 16, 0.2, 0.4),
        light([5.5, 0.4, 1.9], SNOW, 45, 0.5),
        light([3.2, 2.9, 2.9], BULB, 14, 0.15),
    ],
    items=[
        item("room22_bandage", "bandage", 1, [3.45, 0.35, 0.62]),
        item("room22_gingerbread", "gingerbread", 1, [5.6, 1.05, 0.72]),
        item("room22_ammo", "pistol_ammo", 8, [4.4, 0.35, 0.62]),
    ],
    enemies=[],
    interact=[
        # Close to the desk he is at the radio, a step further back he looks at the painting above it. song: its log can also play their song
        # picture: seen from near by, web/js/closeup.js. The files are made with: cwebp -q 86 -m 6 -metadata none -resize 0 1600
        # src/pictures/painting.png -o web/assets/ours/painting.webp, and the same for book
        act("room22_radio", "save", "Travel radio", [0.95, 5.4, 0.9], 0.8, song=True),
        act("room22_painting", "look", "Painting", [1.3, 5.7, 1.8], 1.6, text="All of us.", picture="painting"),
        act("room22_trunk", "storage", "Trunk", [6.0, 3.9, 0.7], 1.2),
        act("room22_coffee", "look", "Coffee", [5.25, 0.8, 0.8], 1.0, ["!rescued"],
            text="Two cups, and his is still half full."),
        act("room22_rest", "talk", "Sit down for a moment", [5.25, 0.8, 0.8], 1.0, ["rescued"],
            effect={"dialogue": "room22_rest"}),
        act("room22_book", "look", "Book", [0.4, 3.7, 0.65], 0.85, text="Our book.", picture="book"),
        act("room22_drawings", "look", "Drawings", [4.35, 5.7, 1.6], 1.1,
            text="I drew these."),
    ],
)

ROOM14 = room(
    "Room 14", [5.8, 5.4, 3.1], [5.8, -0.7], floor=1,
    surface="carpet", music="mus_upstairs", ambience="amb_wind", ambient=[0.018, 0.026, 0.044],
    solids=[
        solid("bed", "canopy_bed", [0, 1.4, 2.2, 3.1], 0.66, E),                        # made, an evening bag and gloves laid out on it
        solid("dressing_table", "dressing_table", [3.2, 0, 4.6, 0.6], 0.8, N),          # powder, comb, a dried corsage
        # A ball gown on a stand, in frost from the hem up. From behind it is somebody.
        solid("gown", "ball_gown", [5.0, 4.6, 5.7, 5.3], 1.75, W),
        solid("screen", "folding_screen", [5.35, 1.7, 5.8, 3.3], 1.8, W),
        solid("wardrobe", "wardrobe", [0.2, 4.8, 1.7, 5.4], 2.1, S),
    ],
    decor=[
        decor("mirror", "frost_mirror", [3.9, 0, 0.82], [1.1, 0.12, 1.2], N),           # frost flowers, wiped clear by one hand
        decor("window", "tall_window", [1.4, 0, 0.8], [1.3, 0.2, 2.1], N),
        decor("rug", "rug", [3.4, 2.6, 0], [2.2, 2.0, 0.02]),
        decor("lamp", "desk_lamp", [4.35, 0.3, 0.8], [0.3, 0.3, 0.45], N),
        decor("picture", "winter_landscape", [0, 2.25, 1.6], [1.0, 0.08, 0.7], E),
    ],
    doors=[door("room14_corridor", [2.8, 5.4], S)],
    cameras=[
        camera("c1", [5.2, 5.1, 2.6], [3.5, 1.1, -0.1], 50, rect(0, 0, 5.8, 3.4)),
        camera("c2", [0.5, 0.5, 2.8], [3.3, 4.2, 0.2], 50, rect(0, 2.2, 5.8, 5.4)),
    ],
    lights=[
        light([4.35, 0.45, 1.25], LAMP, 30, 0.08, 0.12),
        light([1.4, 0.4, 1.9], SNOW, 70, 0.5),
        light([2.8, 4.6, 2.9], BULB, 16, 0.12, 0.5),
    ],
    items=[
        item("room14_shells", "shells", 3, [1.3, 1.7, 0.66]),
        item("room14_sage", "sage", 1, [3.35, 0.3, 0.8]),
    ],
    enemies=[
        enemy("room14_1", "steeped_d", [3.6, 1.7], N, pose="down"),
    ],
    interact=[
        act("room14_card", "note", "Dance card", [3.85, 0.35, 0.8], 1.1, note="dance_card"),
        act("room14_mirror", "look", "Mirror", [4.5, 0.2, 1.4], 1.0,
            text="Frost all over, except where somebody wiped it from the inside."),
        act("room14_gown", "look", "Ball gown", [5.0, 4.6, 1.2], 1.1,
            text="Worn for one evening, and hung up for the next. It swings a little. There is no draught."),
        act("room14_walk", "trigger", "", [2.8, 4.2, 0], 1.6, ["rescued"], effect={"dialogue": "walk_room14"}),
    ],
)

DIRECTION = room(
    "Director's office", [6.4, 5.6, 3.1], [12, -0.9], floor=1,
    surface="carpet", music="mus_upstairs", ambience="amb_fire", ambient=[0.026, 0.020, 0.016],
    solids=[
        solid("desk", "director_desk", [2.1, 1.9, 4.2, 2.9], 0.8, N),                   # leather top, blotter, a bill on a spike
        solid("safe", "iron_safe", [0, 1.6, 0.65, 2.5], 1.25, E),                       # three number dials in the door
        solid("bookcase", "tall_bookcase", [2.2, 0, 4.6, 0.5], 2.6, N),
        solid("plan_chest", "plan_chest", [5.5, 1.45, 6.4, 3.3], 0.95, W),               # shallow drawers, a drawing of six shafts on top
        solid("armchair", "armchair", [5.4, 4.6, 6.3, 5.5], 1.0, W),
        solid("globe", "floor_globe", [0.3, 0.2, 1.1, 1.0], 1.2, E),
    ],
    decor=[
        # The director, life-size, in evening dress. Whoever is meant by the look, it is the person at the safe
        decor("portrait", "director_portrait", [0, 2.05, 1.55], [1.1, 0.08, 1.5], E),
        decor("map", "spring_map", [4.6, 5.6, 1.1], [1.7, 0.06, 1.15], S),              # section of the house with six old shafts
        decor("lamp", "green_desk_lamp", [2.45, 2.3, 0.8], [0.3, 0.3, 0.45], N),
        decor("window", "tall_window", [6.4, 3.9, 0.95], [1.1, 0.2, 2.1], W),
        decor("rug", "rug", [3.2, 3.6, 0], [3.2, 2.0, 0.02]),
        decor("lamp_wall", "wall_lamp", [0, 3.4, 1.95], [0.25, 0.25, 0.4], E),
    ],
    doors=[door("direction_corridor", [2.4, 5.6], S)],
    cameras=[
        camera("c1", [6.1, 5.2, 2.85], [2.7, 1.1, -0.3], 50, rect(0, 0, 6.4, 3.6)),
        camera("c2", [0.5, 0.4, 2.9], [3.3, 4.3, 0.0], 50, rect(0, 2.6, 6.4, 5.6)),
    ],
    lights=[
        light([2.45, 2.3, 1.2], LAMP, 36, 0.08),
        light([0.3, 3.4, 2.15], LAMP, 24, 0.08, 0.1),
        light([6.0, 3.9, 2.0], SNOW, 55, 0.5),
        light([3.2, 4.4, 2.9], BULB, 16, 0.15),
    ],
    items=[
        item("direction_ammo", "pistol_ammo", 8, [3.9, 2.45, 0.8]),
        item("direction_tonic", "tonic", 1, [5.8, 3.05, 0.95]),
    ],
    enemies=[
        enemy("direction_1", "steeped_b", [4.8, 3.9], W, pose="down", wake=["mask_taken"], delay=2.0),
    ],
    interact=[
        act("direction_safe", "puzzle", "Safe", [0.65, 2.05, 0.9], 1.1, puzzle="safe"),
        act("direction_safe_open", "look", "Safe", [0.65, 2.05, 0.9], 1.1, ["mask_taken"],
            text="Empty, apart from forty-one bills for a New Year's dinner. None of them paid."),
        act("direction_plan", "note", "Plan of the spring", [5.6, 2.1, 0.95], 1.1, note="spring_plan"),
        act("direction_portrait", "look", "Portrait", [0.2, 2.9, 2.0], 0.9,
            text="Director Quell, painted by somebody he still owes money."),
        act("direction_walk", "trigger", "", [2.4, 4.4, 0], 1.6, ["rescued"], effect={"dialogue": "walk_direction"}),
    ],
)

SURGERY = room(
    "Surgery", [6.4, 6.0, 3.1], [18.8, -1.3], floor=1,
    surface="tile", music="mus_upstairs", ambience="amb_water", ambient=[0.030, 0.036, 0.038],
    solids=[
        solid("examination_table", "examination_table", [2.6, 2.3, 4.6, 3.1], 0.82, S), # steel, leather straps, all of them undone
        solid("cabinet_w", "glass_cabinet", [0, 0.1, 0.5, 2.7], 1.9, E),                # bottles, plaster hands, forty-one name tags
        solid("cabinet_s", "glass_cabinet", [1.0, 0, 3.4, 0.5], 1.9, N),
        solid("basin", "wash_stand", [4.7, 0, 6.2, 0.55], 0.88, N),
        solid("desk", "doctor_desk", [5.3, 4.4, 6.4, 6.0], 0.78, W),                    # card index, a lamp, a bell for the nurse
        solid("skeleton", "skeleton", [0.1, 4.4, 0.55, 4.9], 1.8, E),                   # on its stand, in a paper party hat
        solid("scales", "scales", [3.4, 5.45, 3.95, 6.0], 1.5, S),
    ],
    decor=[
        decor("lamp", "examination_lamp", [3.6, 2.7, 2.3], [0.8, 0.8, 0.8]),           # big enamel dish on an arm, white and steady
        decor("eye_chart", "eye_chart", [4.7, 6.0, 1.2], [0.55, 0.04, 0.95], S),
        decor("window", "frosted_window", [6.4, 1.8, 1.5], [1.3, 0.2, 1.3], W),
        decor("lamp_desk", "desk_lamp", [6.1, 5.7, 0.78], [0.3, 0.3, 0.45], W),
    ],
    doors=[door("surgery_corridor", [1.4, 6.0], S)],
    cameras=[
        camera("c1", [6.1, 5.7, 2.9], [2.9, 1.7, -0.3], 49, rect(0, 0, 6.4, 3.6)),
        camera("c2", [1.3, 0.7, 2.9], [3.0, 4.2, 0.3], 54, rect(0, 2.8, 6.4, 6.0)),
    ],
    lights=[
        light([3.6, 2.7, 2.25], WHITE, 95, 0.3),
        light([6.0, 1.8, 2.1], SNOW, 45, 0.5),
        light([5.95, 5.6, 1.25], LAMP, 24, 0.08),
        light([1.4, 5.0, 2.9], BULB, 18, 0.1, 0.5),
    ],
    items=[
        item("surgery_bandage", "bandage", 1, [4.95, 0.3, 0.88]),
        item("surgery_arnica", "arnica", 1, [5.75, 4.65, 0.78]),
        item("surgery_shells", "shells", 3, [4.3, 2.7, 0.82]),
    ],
    enemies=[
        enemy("surgery_1", "steeped_b", [4.6, 1.5], W),
    ],
    interact=[
        act("surgery_card", "note", "Patient's card", [5.5, 5.2, 0.8], 1.1, note="patient_card"),
        act("surgery_lamp", "look", "Examination lamp", [3.3, 3.0, 1.0], 1.0,
            text="Sixty years old, and brighter than anything we have at home."),
        act("surgery_skeleton", "look", "Skeleton", [0.4, 4.7, 1.3], 0.9,
            text="Somebody gave him a paper hat. He is the only one here who looks as if he enjoyed the evening."),
        act("surgery_walk", "trigger", "", [1.4, 4.6, 0], 1.6, ["rescued"], effect={"dialogue": "walk_surgery"}),
    ],
)
