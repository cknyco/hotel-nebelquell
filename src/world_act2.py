"""Part two, "The Night of the Masks": joins the new rooms, texts and the case to the night of 24 December.

    world_act2_upstairs.py, world_act2_ball.py     nine rooms upstairs
    world_act2_cellar.py                           two below the house, and the new doors in the lobby and the kitchen
    world_act2_words.py                            items, papers, the safe, dialogues, endings
    world_act2_case.py                             persons, tools, places, facts, and where the black slips can lie
    world_act2_olivia.py                           where a dachshund likes to be, in both parts of the house
    world_act2_notebook.py                         Jhon's sketchbook: the dedication, and what he writes about the case

Import world, which calls join(); never this module first.
"""
import world_act2_ball as ball
import world_act2_cellar as cellar
import world_act2_upstairs as up
import world_act2_words as words
from world import steeped
from world_act2_case import CASE
from world_act2_notebook import NOTEBOOK
from world_act2_olivia import OLIVIA

ROOMS = {"corridor": up.CORRIDOR, "room22": up.ROOM22, "room14": up.ROOM14, "cardroom": ball.CARDROOM, "ballroom": ball.BALLROOM,
         "direction": up.DIRECTION, "surgery": up.SURGERY, "chapel": ball.CHAPEL, "tower": ball.TOWER, "laundry": cellar.LAUNDRY,
         "winecellar": cellar.WINECELLAR}

ENEMY_TYPES = {
    "steeped_d": steeped("Steeped dancer", 110, 0.8, 16),
    # Never named here, only by the notebook. Faster than Jhon walks once he is close, slower than Jhon runs
    "guilty": steeped("Somebody in a mask", 420, 1.25, 22) | {"lunge": 2.8, "reach": 1.4, "sight": 12.0},
}
SAFE_ROOMS = ["room22", "tower"]        # Herr Glocke keeps out of these, too


# Live models that are there only while `when` holds; they block nothing
THINGS = {
    "lobby": [{"id": "guest_book", "model": "guest_book", "pos": [2.75, 7.05, 1.15], "yaw": -1.5707963267948966, "when": ["rescued"]}],
    "station": [{"id": "his_bell", "model": "glocke_bell", "pos": [5.75, 7.5, 0], "yaw": -0.6, "when": ["bell_down"]}],
}


def join(world):
    """The whole game. `world` is the first part and stays as it is; its rooms only gain things, nothing in them changes."""
    rooms = {name: dict(room) for name, room in world["rooms"].items()} | ROOMS
    for name, things in THINGS.items():
        rooms[name]["things"] = things
    rooms["lobby"] |= {"doors": rooms["lobby"]["doors"] + [cellar.LOBBY_DOOR],
                       "interact": rooms["lobby"]["interact"] + [cellar.LOBBY_SIGN]}
    rooms["kitchen"] |= {"doors": rooms["kitchen"]["doors"] + [cellar.KITCHEN_DOOR]}
    return world | {
        "rooms": rooms, "items": world["items"] | words.ITEMS, "notes": world["notes"] | words.NOTES,
        "puzzles": world["puzzles"] | words.PUZZLES, "dialogue": world["dialogue"] | words.DIALOGUE,
        "endings": world["endings"] | words.ENDINGS, "enemyTypes": world["enemyTypes"] | ENEMY_TYPES,
        "stalker": world["stalker"] | {"safeRooms": world["stalker"]["safeRooms"] + SAFE_ROOMS},
        "case": CASE, "guestBook": words.GUEST_BOOK, "notebook": NOTEBOOK, "olivia": OLIVIA,
    }
