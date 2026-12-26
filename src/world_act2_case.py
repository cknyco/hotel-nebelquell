"""The case of "The Night of the Masks": who opened the old spring, with what and where. New every night, dealt by
web/js/sim/case.js. The shape is `Case` in web/js/sim/types.js.

Nine facts, three to a column. Each is written on a black slip with a silver edge, in the words of a guest who thought it
was a game, once for yes and once for no. `text` is what the slip says, `means` what Jhon notes, `label` the plain
property; the same words stand beside every name that a slip rules out.
"""


def fact(id, column, title, yes, no):
    return {"id": id, "column": column, "title": title} | {
        answer: dict(zip(("label", "means", "text"), words)) for answer, words in (("yes", yes), ("no", no))}


# No wording may say more than its fact: nothing in it that fits only some of those for whom the fact holds, and nothing about another
# column (no dancing in a slip about the tool, no mask, no room, no trade). See tests/case.test.js
FACTS = [
    fact("smokes", "who", "The glove",
         ("smokes", "The guilty one smokes.",
          "I picked up a white glove outside the card room. The masked one had dropped it. There was ash in it, and two of the "
          "fingers were yellow.\n\nTable four"),
         ("does not smoke", "The guilty one does not smoke.",
          "I offered the masked one a cigar, to be polite. One white glove pushed it back, and the other one waved my smoke "
          "away.\n\nTable four")),
    fact("left", "who", "The signature",
         ("left-handed", "The guilty one is left-handed.",
          "We all signed the menu at our table, as a keepsake. The line of the masked one is smeared from the first letter to the "
          "last. That happens when the left hand writes and slides over the wet ink.\n\nTable one"),
         ("right-handed", "The guilty one is right-handed.",
          "We all signed the menu at our table, as a keepsake. The masked one wrote with the right hand, and held a full glass in "
          "the left. Not a drop spilled, not a letter smeared.\n\nTable one")),
    fact("limps", "who", "The stairs",
         ("limps", "The guilty one limps.",
          "I was sitting on the stairs with my shoes off when the masked one came up. One foot took each step. The other one was "
          "pulled up after it.\n\nTable six"),
         ("does not limp", "The guilty one does not limp.",
          "I was sitting on the stairs with my shoes off when the masked one came up. Left, right, left, right, and every step "
          "like the one before.\n\nTable six")),
    fact("rings", "tool", "The noise",
         ("rings like metal", "The tool rings like metal.",
          "I tapped the thing with my spoon, for a joke. It rang so clearly that everybody stopped talking. They thought I was "
          "going to make a speech.\n\nTable two"),
         ("does not ring", "The tool does not ring like metal.",
          "I tapped the thing with my spoon, for a joke. One dull tap, and that was all. Nobody even looked up. I had wanted to "
          "make a speech.\n\nTable two")),
    fact("heavy", "tool", "The weight",
         ("heavy", "The tool is heavy.",
          "The masked one gave me the thing to hold for a moment. I nearly went through the floor with it. It took two of us to "
          "put it down.\n\nThe band"),
         ("light", "The tool is light.",
          "The masked one gave me the thing to hold for a moment. I held it in one hand, and went on playing the trumpet with the "
          "other.\n\nThe band")),
    fact("soot", "tool", "The white cloth",
         ("leaves soot", "The tool leaves soot.",
          "The masked one had the thing wrapped in one of my white tablecloths. I got the cloth back. It was black with soot.\n\n"
          "The head waiter"),
         ("clean", "The tool is clean. It leaves no soot.",
          "The masked one had the thing wrapped in one of my white tablecloths. I got the cloth back as white as before. I looked "
          "twice.\n\nThe head waiter")),
    fact("below", "place", "The lamp",
         ("below ground", "It happened below ground.",
          "The masked one borrowed my lamp. \"I have to go down under the house,\" said the mask. \"There is nothing but earth "
          "behind the walls there.\"\n\nRoom 17"),
         ("above ground", "It happened above ground.",
          "The masked one gave me back my lamp. \"I don't need it,\" said the mask. \"I am not going down under the house at "
          "all.\"\n\nRoom 17")),
    fact("tiled", "place", "The shoes",
         ("tiled", "The room has tiles.",
          "The masked one came back with a splinter of tile in one shoe. It clicked on the parquet for the rest of the "
          "evening.\n\nRoom 3"),
         ("not tiled", "The room has no tiles.",
          "The masked one came back and knocked the dust off both shoes. \"Not a single tile in that room,\" said the mask. \"And "
          "they call this a modern house.\"\n\nRoom 3")),
    fact("warm", "place", "The open door",
         ("warm", "The room is warm.",
          "I put my head round the door of that room for a moment. It was so warm that I undid my collar, and I was only looking "
          "in.\n\nThe pianist"),
         ("cold", "The room is cold.",
          "I put my head round the door of that room for a moment. It was so cold that I turned my collar up, and I was only "
          "looking in.\n\nThe pianist")),
]


def option(id, name, facts, text, **more):
    """`facts`: does each of the three facts of the column hold for this one, in the order of FACTS."""
    return {"id": id, "name": name, "facts": facts, "text": text} | more


def person(id, name, role, facts, mask, color, text):
    """mask, color: how the notebook shows this person; the guilty one wears the same mask in the ballroom."""
    return option(id, name, facts, text, role=role, mask=mask, color=color, dialogue=f"confess_{id}")


WHO = [
    person("tobler", "Dr. Emil Tobler", "the doctor", [1, 0, 0], "raven", "#8f7bd1",
           "Smokes, and tells his patients not to. Right-handed; nobody can read it. Walks as straight as a ruler."),
    person("wimmer", "Adele Wimmer", "the guest from room 14", [0, 1, 0], "swan", "#ece8dc",
           "Has never smoked. Left-handed, and proud of it. Dances until her shoes give up."),
    person("kern", "Alois Kern", "the porter", [1, 0, 1], "owl", "#d8a13c",
           "Smokes at the back door, in any weather. Right-handed. Limps, since a trunk fell on his foot."),
    person("moser", "Resi Moser", "the cook", [0, 1, 1], "cat", "#66ad69",
           "Allows no smoke in her kitchen, least of all her own. Stirs with the left hand. Limps, and worse when it snows."),
    person("quell", "Leopold Quell", "the director", [1, 1, 0], "peacock", "#4a90d9",
           "Smokes other people's cigars. Signs with the left hand, and pays with neither. Walks as if he owned the house."),
    person("lenz", "Ottilie Lenz", "the cable-car engineer", [0, 0, 1], "fox", "#d4573d",
           "Does not smoke, with all that grease about. Right-handed, like her tools. Limps; she once rode down on the roof of "
           "the car."),
]

TOOL = [
    option("ice_axe", "Ice axe", [1, 0, 0],
           "Steel from end to end, so it rings. Light enough for a rucksack. Clean: it has only ever seen snow."),
    option("brine_cask", "Cask of brine", [0, 1, 0],
           "Oak, and full to the top: it does not ring. Heavy. Clean, apart from the smell of pickles."),
    option("poker", "Poker", [1, 0, 1],
           "Iron, and it rings. Light. Black with soot up to the handle, because it lives in the fireplace."),
    option("coal_shovel", "Coal shovel", [0, 1, 1],
           "Cut from one piece of oak, for wet coal: it does not ring. Heavy. Leaves soot on everything."),
    option("sluice_wheel", "Sluice wheel", [1, 1, 0],
           "Cast bronze. Drop it, and it rings for a minute. Heavy. Kept clean and polished."),
    option("blasting_charge", "Blasting charge", [0, 0, 1],
           "Wrapped in wax paper: it does not ring, whatever else it does. Light as a loaf of bread. Leaves soot."),
]

# The six rooms that were built over a shaft of the old spring; the ids are those of the rooms
PLACE = [
    option("winecellar", "Wine cellar", [1, 0, 0], "Below ground. Bare stone, not a tile in it. Cold, or the wine would complain."),
    option("surgery", "Surgery", [0, 1, 0], "Above ground. Tiled, for the mop. Cold: patients are asked to be quick."),
    option("boiler", "Boiler room", [1, 0, 1], "Below ground. Brick and stone, no tiles. Warm at any time of the year."),
    option("baths", "Great pool", [0, 1, 1], "Above ground, under a glass roof. Tiled. Warm enough for palm trees."),
    option("laundry", "Laundry", [1, 1, 1], "Below ground. Tiled, and always wet. Warm, with all that boiling."),
    option("chapel", "Chapel", [0, 0, 0], "Above ground. Bare stone, no tiles. So cold that one can see the hymns."),
]

COLUMNS = [{"id": "who", "title": "Who", "options": WHO}, {"id": "tool", "title": "With what", "options": TOOL},
           {"id": "place", "title": "Where", "options": PLACE}]


def spot(id, room, pos, step, **more):
    """A place where a slip can lie: `pos` on a real surface, like an item. step: the words of the help for it. always: a slip lies here
    every night."""
    return {"id": id, "room": room, "pos": pos, "step": step} | more


# None in room 22: nothing in the game asks for that room
SPOTS = [
    spot("spot_office", "office", [3.3, 0.45, 0.43], "Porter's office: take the black slip from the bed."),
    spot("spot_dining", "dining", [3.9, 6.8, 0.78], "Dining hall: take the black slip from the table under the mirror."),
    spot("spot_gallery", "gallery", [16.95, 0.35, 0.512], "Winter gallery: take the black slip from the bench on the right."),
    spot("spot_library", "library", [3.6, 3.95, 0.78], "Reading room: take the black slip from the table with the green lamp."),
    spot("spot_treatment", "treatment", [4.75, 3.35, 0.85], "Hydrotherapy: take the black slip from the trolley in the middle."),
    spot("spot_room14", "room14", [1.95, 2.75, 0.66], "Room 14: take the black slip from the bed."),
    spot("spot_cardroom", "cardroom", [2.5, 3.1, 0.78], "Card room: take the black slip from the green table."),
    spot("spot_direction", "direction", [3.1, 2.7, 0.8], "Director's office: take the black slip from the big desk."),
    spot("spot_surgery", "surgery", [3.0, 2.45, 0.82], "Surgery: take the black slip from the table under the lamp."),
    spot("spot_chapel", "chapel", [5.3, 2.3, 0.46], "Chapel: take the black slip from the pew next to the door."),
    spot("spot_tower", "tower", [0.4, 3.55, 0.62], "Bell tower: take the black slip from the workbench.", always=True),
    spot("spot_laundry", "laundry", [4.6, 0.65, 0.86], "Laundry: take the black slip from the ironing table."),
    spot("spot_winecellar", "winecellar", [10.1, 5.2, 0.78], "Wine cellar: take the black slip from the table with the candles."),
]
OLD_ROOMS = {"office", "dining", "gallery", "library", "treatment"}

CASE = {
    "columns": COLUMNS, "facts": FACTS, "spots": SPOTS,
    "old": {"rooms": sorted(OLD_ROOMS), "slips": [3, 4]},       # so many of the nine lie in the rooms of the first part
    "slip": {"label": "Black slip"},
    "clock": {
        "at": "ballroom_clock", "blackout": 2.5, "wakes": ["wrong_1", "wrong_2", "wrong_3"],
        "wrong": {"sound": "clock_wrong", "dialogue": "accuse_wrong"},
        "right": {"sets": ["case_solved"], "sound": "clock_right"},
        "alone": {"dialogue": "truth_told"}, "together": {"dialogue": "truth_told_together"},
    },
    "finale": {
        "start": {"dialogue": "start_car_quiet"}, "guiltyAt": 12, "guilty": {"pos": [10.5, 2.0], "yaw": 1.5707963267948966},
        "beats": [
            {"at": 13, "effect": {"dialogue": "finale_mask"}},
            {"at": 22, "effect": {"gives": [{"type": "bandage", "count": 1}, {"type": "flares", "count": 1}, {"type": "shells", "count": 2}],
                                  "dialogue": "finale_flare"}},
            {"at": 41, "effect": {"dialogue": "finale_his_bell"}},
            {"at": 75, "effect": {"dialogue": "finale_soon"}},
        ],
        "taken": {"dialogue": "finale_taken"},
    },
}
