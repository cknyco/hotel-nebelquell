"""Herbs, tea and Christmas food as plain data in the shape of world.py, which adds it to its own. No code but `found`.

The rules for the teas (what goes in, what a cup does) are in web/js/sim/brewing.js; the texts here repeat no numbers.
Every place was read off the depth pictures: z is the real top of the furniture there, and nothing stands on the spot.
"""


def found(id, type, pos, effect=None):
    return {"id": id, "type": type, "count": 1, "pos": pos} | ({"effect": effect} if effect else {})


ITEMS = {
    "arnica": {"kind": "herb", "name": "Dried arnica", "stack": 1,
               "text": "Yellow heads, picked above the tree line. Raw, it only makes you sneeze."},
    "sage": {"kind": "herb", "name": "Mountain sage", "stack": 1,
             "text": "Grey leaves that smell of clean cupboards. It wants hot water."},
    "pine_honey": {"kind": "herb", "name": "Pine honey", "stack": 1,
                   "text": "Dark, slow and older than both of us. Honey doesn't mind."},
    "mender_tea": {"kind": "tea", "name": "Mender's tea", "stack": 1,
                   "text": "Arnica and pine honey. Tastes like being told to sit still."},
    "steady_tea": {"kind": "tea", "name": "Steady-hand tea", "stack": 1,
                   "text": "Sage and pine honey. The cook drank it before carving."},
    "breath_tea": {"kind": "tea", "name": "Long-breath tea", "stack": 1,
                   "text": "Arnica and sage. Bitter enough to walk faster."},
    "holy_tea": {"kind": "tea", "name": "Holy Night tea", "stack": 1,
                 "text": "Everything the tin has. Once a year, and tonight is the night."},
    "gingerbread": {"kind": "heal", "name": "Gingerbread", "stack": 3, "heal": 15, "sound": "food_eat",
                    "text": "Baked in 1962 and hard as a roof tile. The spices are still in there."},
    "stollen": {"kind": "heal", "name": "Christmas stollen", "stack": 3, "heal": 25, "sound": "food_eat",
                "text": "They say it gets better with age. This one has had every chance."},
    "gingerbread_heart": {"kind": "heal", "name": "Iced heart", "stack": 1, "heal": 40, "sound": "food_eat",
                          "text": "\"Für Jhon\", in Christoph's best icing. This year's. There is a bite missing."},
}

PLACEMENTS = {
    "lobby": [found("lobby_arnica", "arnica", [6.0, 4.1, 0.44])],                           # round settee
    "office": [found("office_sage", "sage", [0.3, 3.3, 0.9])],                              # next to the radio
    "dining": [
        found("dining_gingerbread", "gingerbread", [7.5, 6.7, 0.78]),                       # north table
        found("dining_honey", "pine_honey", [9.0, 2.5, 0.78]),                              # south table, far end
        found("dining_stollen", "stollen", [12.7, 5.7, 1.0]),                               # sideboard
        found("dining_trolley_gingerbread", "gingerbread", [12.3, 0.3, 0.82]),              # serving trolley
    ],
    "kitchen": [
        found("kitchen_sage", "sage", [3.75, 0.42, 0.9]),                                   # marble between the sinks
        found("kitchen_honey", "pine_honey", [5.2, 4.15, 0.9]),                             # north edge of the island
        found("kitchen_stollen", "stollen", [5.1, 3.4, 0.92]),                              # steel tray on the island
    ],
    "gallery": [
        found("gallery_sage", "sage", [6.2, 0.3, 0.45]),                                    # pot of the dead palm
        found("gallery_arnica", "arnica", [17.6, 0.4, 0.45]),                               # east bench
    ],
    "library": [
        found("library_arnica", "arnica", [5.3, 7.6, 1.1]),                                 # barometer cabinet
        found("library_honey", "pine_honey", [4.6, 2.7, 0.78]),                             # reading table
    ],
    "treatment": [
        found("treatment_arnica", "arnica", [1.4, 0.5, 0.8]),                               # massage couch
        found("treatment_honey", "pine_honey", [8.1, 8.5, 0.86]),                           # medicine cabinet
    ],
    "boiler": [found("boiler_sage", "sage", [9.1, 4.0, 0.9])],                              # warm brick base of the east boiler
    "baths": [
        found("baths_arnica", "arnica", [7.5, 1.4, 0.4]),                                   # middle lounger
        found("baths_sage", "sage", [9.8, 1.4, 0.4]),                                       # east lounger
    ],
    "spring": [                                                                             # basin rim, near Christoph
        found("spring_heart", "gingerbread_heart", [7.2, 5.2, 0.48], {"dialogue": "heart"}),
    ],
    "station": [found("station_gingerbread", "gingerbread", [5.4, 3.5, 0.46])],             # waiting bench
}

# Two more pages for the note "cook_note"; the second sheet already lies on the island.
COOK_NOTE_PAGES = [
    "One more thing. The porter's stove never goes out, and he never counts his cups.\n\n"
    "Mender's tea: arnica and pine honey. For whatever hurts.\n"
    "Steady-hand tea: sage and pine honey. I drink it before I carve.\n"
    "Long-breath tea: arnica and sage. For the stairs, and for people who won't let go.\n"
    "Holy Night tea: all three. Once a year, because it uses up everything.",
    "One of each is enough. Two of the same is only stronger dishwater.\n\n"
    "The doctor says arnica belongs on a bruise and never in a cup. Anywhere else he'd be right. But our water comes "
    "from down there, and it has its own opinion.\n\n"
    "My herbs are all over the house. The guests pick them up, smell them, and put them down wherever they stand."]

DIALOGUE = {
    "heart": {"pause": False, "lines": [
        {"who": "jhon", "portrait": "jhon_three_quarter", "text": "\"Für Jhon.\" There's a bite missing."},
        {"who": "christoph", "portrait": "christoph_three_quarter", "text": "It was for tomorrow morning. It has been a long night."},
        {"who": "jhon", "portrait": "jhon_front", "text": "You iced my name on it."},
        {"who": "christoph", "portrait": "christoph_front", "text": "I bit around your name."}]},
}
