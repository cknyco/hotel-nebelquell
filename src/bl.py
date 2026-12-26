"""Thin Blender layer: turns kits into objects, and sets up lights, cameras and Cycles."""
from math import radians

import bpy
import numpy as np
from mathutils import Vector

FONTS = {"serif": "Didot.ttc", "sans": "GillSans.ttc", "caps": "Copperplate.ttc", "typed": "AmericanTypewriter.ttc",
         "hand": "Bradley Hand Bold.ttf"}
FONT_FOLDER = "/System/Library/Fonts/Supplemental/"


def reset():
    """An empty scene with Cycles on the GPU."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "METAL"
    preferences.kernel_optimization_level = "OFF"        # no long shader compilation for every single room
    preferences.get_devices()
    for device in preferences.devices:
        device.use = device.type == "METAL"
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.world = bpy.data.worlds.new("world")
    return scene


def link(name, data):
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def add_kit(kit, material, sharp=38):
    """One object per material. `material` maps a name to a Blender material. Edges over `sharp` degrees stay hard."""
    for name, verts, tex, rnd, faces in kit.meshes():
        mesh = bpy.data.meshes.new(name)
        mesh.vertices.add(len(verts))
        mesh.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        corners = np.concatenate([f.ravel() for f in faces])
        sizes = np.concatenate([np.full(len(f), f.shape[1]) for f in faces])
        mesh.loops.add(len(corners))
        mesh.loops.foreach_set("vertex_index", corners.astype(np.int32))
        mesh.polygons.add(len(sizes))
        mesh.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
        mesh.attributes.new("tex", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", tex.astype(np.float32).ravel())
        mesh.attributes.new("rnd", "FLOAT", "POINT").data.foreach_set("value", rnd.astype(np.float32))
        mesh.update(calc_edges=True)
        mesh.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
        mesh.set_sharp_from_angle(angle=radians(sharp))
        mesh.materials.append(material(name))
        thing = link(name, mesh)
        # a painted view must not keep light out
        if name.startswith(("scene:", "view:")):
            thing.visible_shadow = thing.visible_diffuse = thing.visible_volume_scatter = False


def text(kit, mat, string, size, x, y, z, font="serif", depth=0.002, align="CENTER"):
    """Raised lettering facing local +y, with its baseline at height z. `size` is the height of a capital letter."""
    curve = bpy.data.curves.new("text", "FONT")
    curve.body, curve.align_x, curve.size, curve.extrude = string, align, size / 0.7, depth
    curve.font = bpy.data.fonts.load(FONT_FOLDER + FONTS[font], check_existing=True)
    curve.resolution_u = 3
    thing = link("text", curve)
    mesh = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([p.co for p in mesh.vertices])
    mesh.calc_loop_triangles()
    faces = np.array([t.vertices for t in mesh.loop_triangles])
    bpy.data.objects.remove(thing)
    kit.add(mat, np.stack([x - v[:, 0], y + v[:, 2], z + v[:, 1]], 1), [faces])


def picture(name, pixels):
    """An (H, W, 3) array of 0..1 sRGB values, top row first, as a Blender image."""
    h, w, _ = pixels.shape
    image = bpy.data.images.new(name, w, h)
    image.pixels.foreach_set(np.dstack([pixels[::-1], np.ones((h, w))]).astype(np.float32).ravel())
    image.pack()
    return image


def point(pos, color, power, radius):
    lamp = bpy.data.lights.new("point", "POINT")
    lamp.energy, lamp.color, lamp.shadow_soft_size = power, color, radius
    link("point", lamp).location = pos


def aim(thing, pos, target):
    thing.location = pos
    thing.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def area(pos, target, color, power, width, height):
    lamp = bpy.data.lights.new("area", "AREA")
    lamp.energy, lamp.color, lamp.shape, lamp.size, lamp.size_y = power, color, "RECTANGLE", width, height
    aim(link("area", lamp), pos, target)


def spot(pos, target, color, power, angle, radius):
    lamp = bpy.data.lights.new("spot", "SPOT")
    lamp.energy, lamp.color, lamp.spot_size, lamp.shadow_soft_size, lamp.spot_blend = power, color, angle, radius, 0.4
    aim(link("spot", lamp), pos, target)


def camera(cam):
    """A world.py camera; `fov` is the vertical angle."""
    lens = bpy.data.cameras.new(cam["id"])
    lens.sensor_fit, lens.angle_y = "VERTICAL", radians(cam["fov"])
    lens.clip_start, lens.clip_end = 0.02, 200
    thing = link(cam["id"], lens)
    aim(thing, cam["pos"], cam["target"])
    bpy.context.scene.camera = thing
