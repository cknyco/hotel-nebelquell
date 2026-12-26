"""Finds a prop by name and puts it where world.py says."""
from math import cos, pi, sin

import props_act2_ball
import props_act2_cards
import props_act2_cellar
import props_act2_chapel
import props_act2_corridor
import props_act2_rooms
import props_act2_surgery
import props_boiler
import props_dining
import props_fittings
import props_hotel
import props_kitchen
import props_library
import props_spa
import props_station
import props_wall
import props_well
import props_windows

MODULES = (props_hotel, props_dining, props_kitchen, props_boiler, props_library, props_spa, props_well, props_station,
           props_wall, props_fittings, props_windows, props_act2_corridor, props_act2_rooms, props_act2_cards, props_act2_ball,
           props_act2_surgery, props_act2_chapel, props_act2_cellar)
PROPS = {name: f for m in MODULES for name, f in vars(m).items() if callable(f) and getattr(f, "__module__", "") == m.__name__}


def place(kit, name, x, y, z, yaw, w, d, h):
    """(x, y, z) is the bottom centre of the prop's back; its front faces along yaw."""
    with kit.at(x, y, z, yaw - pi / 2):
        PROPS[name](kit, w, d, h)


def solid(kit, s):
    x0, y0, x1, y1 = s["box"]
    fx, fy = round(cos(s["yaw"])), round(sin(s["yaw"]))
    w, d = (y1 - y0, x1 - x0) if fx else (x1 - x0, y1 - y0)
    place(kit, s["prop"], (x0 + x1) / 2 - fx * d / 2, (y0 + y1) / 2 - fy * d / 2, 0, s["yaw"], w, d, s["h"])


def decor(kit, item, size):
    """Pieces on a wall line are placed by their back, all others by their centre."""
    x, y, z = item["pos"]
    w, d, h = item["size"]
    if not (x in (0, size[0]) or y in (0, size[1])):
        x, y = x - cos(item["yaw"]) * d / 2, y - sin(item["yaw"]) * d / 2
    place(kit, item["prop"], x, y, z, item["yaw"], w, d, h)
