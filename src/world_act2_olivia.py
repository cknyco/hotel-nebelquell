"""Where Olivia likes to be. She is the grand lady of the house and strolls through it at random, in both parts; the rules are in
web/js/sim/olivia.js, the shape is `OliviaDef` in web/js/sim/types.js. She never comes to the Spring Chamber and to the station.

A place on the floor is a point where she fits, with `yaw` where she looks; her nose is half a metre ahead of it. Where she lies, `pos` is the spot
under her head, and her body is 0.4 m behind it and 0.4 m to the left. A place on a seat has a height and `from`, the point on the floor from which
she hops up. The numbers of her figure are in src/olivia_rig.py; tests/olivia.test.js checks all places. Import world, never this module.
"""
from world import E, N, S, W


def floor(x, y, yaw, *does):
    return {"pos": [x, y], "yaw": yaw, "does": list(does)}


def seat(x, y, z, yaw, start, *does):
    return {"pos": [x, y, z], "yaw": yaw, "does": list(does or ("sleep", "lie")), "from": start}


ROOMS = {
    "lobby": [floor(11.75, 1.5, E, "lie", "sleep", "sit"), seat(6.2, 3.67, 0.45, -2.3, [6.2, 2.88]), floor(9.4, 0.75, S, "sit"),
              floor(6.6, 1.9, N, "sit", "idle")],
    "office": [floor(5.05, 3.55, N, "lie", "sleep"), seat(4.3, 0.55, 0.43, 1.02, [4.3, 1.5]), floor(2.8, 2.4, 0.6, "sit")],
    "dining": [floor(6.1, 0.72, S, "sit"), floor(9.8, 0.72, S, "sit"), floor(5.0, 4.7, E, "sit", "idle")],
    "kitchen": [floor(7.0, 2.6, E, "sit"), floor(6.6, 5.4, 2.2, "sit", "idle")],
    "gallery": [floor(9.2, 3.45, N, "sit"), floor(12.2, 3.45, N, "sit"), floor(15.4, 2.1, W, "sit", "idle")],
    "library": [floor(4.4, 1.25, S, "lie", "sleep", "sit"), floor(8.25, 6.0, E, "sit")],
    "treatment": [floor(6.6, 4.4, 2.0, "sit"), floor(8.9, 2.6, E, "idle")],
    "boiler": [floor(4.65, 5.75, S, "lie", "sit"), floor(7.75, 5.75, S, "sleep")],
    "baths": [floor(7.5, 2.4, N, "sit", "idle"), floor(2.6, 6.0, E, "sit"), seat(7.5, 1.42, 0.41, 2.36, [7.5, 2.42], "sleep")],
    "corridor": [floor(19.0, 1.8, 1.9, "sit"), floor(6.0, 1.8, W, "sit", "idle")],
    "room22": [seat(1.3, 1.67, 0.59, -1.5, [1.3, 0.9], "sleep")],
    "room14": [floor(1.4, 0.75, S, "sit"), floor(3.4, 2.6, 0.7, "sit", "lie")],
    "cardroom": [floor(3.2, 1.6, N, "sit"), floor(5.5, 4.9, W, "sit", "lie")],
    "ballroom": [floor(7.0, 5.5, S, "sit", "lie"), floor(3.0, 0.75, S, "sit"), floor(1.55, 7.75, W, "sit")],
    "direction": [floor(3.2, 3.7, S, "sit"), floor(5.7, 3.9, E, "sit")],
    "surgery": [floor(1.8, 3.6, 0.3, "sit")],
    "chapel": [floor(1.4, 1.1, W, "sit", "lie"), floor(2.3, 3.2, E, "idle")],
    "tower": [floor(4.75, 1.5, E, "lie", "sit"), seat(5.68, 1.9, 0.55, W, [4.88, 1.9], "sleep")],
    "laundry": [floor(1.3, 6.55, N, "lie", "sleep"), floor(5.7, 3.8, W, "sit")],
    "winecellar": [floor(8.7, 5.4, E, "sit"), floor(2.4, 4.6, W, "idle")],
}

# On board, in the middle of the bench, whenever the car leaves; and among the dancers, at the 184 beats a minute of their music
CAR = {"pos": [6.35, 10.45, 0.67], "yaw": -1.1, "anim": "sit"}

OLIVIA = {
    "met": "A dachshund. Of course.", "home": "room22", "rooms": ROOMS,
    "scenes": {"ring": CAR, "rescued": CAR, "peace": CAR, "midnight": CAR, "guests": {"pos": [6.0, 5.5], "yaw": 0.7, "anim": "dance", "tempo": 184 / 180}},
}
