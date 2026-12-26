"""Pictures of written characters, for checking: loads the exported files, poses them from clip data and renders them.

Usage: python src/charview.py sheet NAME [clip ...]   -> build/chars/NAME_CLIP.png, several frames in two views
       python src/charview.py turn NAME               -> build/chars/NAME_turn.png
       python src/charview.py pair [METRES]           -> build/chars/pair_45.png, the hug of both men
       python src/charview.py likeness [NAME ...]     -> build/likeness/, the exported head next to each anchor
"""
import os
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

import images
from charfile import OUT, Model

ROOT = pathlib.Path(__file__).parent.parent
BUILD = ROOT / "build"


def scene(samples=16, fill=0.55, colour=(1, 1, 1)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", samples, True
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    back = sc.world.node_tree.nodes["Background"]
    back.inputs[0].default_value, back.inputs[1].default_value = (*colour, 1), fill
    return sc


def place(sc, model, name, at=(0, 0, 0), yaw=0.0):
    """Adds the model's mesh with its own texture, uv and normals. Returns the object."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(model.v.tolist(), [], model.f.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    uv = me.uv_layers.new()
    uv.data.foreach_set("uv", (model.uv[model.f.ravel()] * [1, -1] + [0, 1]).astype(np.float32).ravel())
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.8
    shader.inputs["Specular IOR Level"].default_value = 0.25
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(OUT / f"{name}.webp"), check_existing=True)
    mat.node_tree.links.new(tex.outputs[0], shader.inputs["Base Color"])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    ob.shadow_terminator_geometry_offset = 0.5
    sc.collection.objects.link(ob)
    use_normals(ob, model.n)
    return ob


def use_normals(ob, n):
    """Lights the mesh with the exported normals, as the game does."""
    ob.data.normals_split_custom_set_from_vertices(np.asarray(n, float).tolist())


def pose(ob, model, clip, frame):
    ob.data.vertices.foreach_set("co", model.posed(clip, frame).astype(np.float32).ravel())
    ob.data.update()
    b = (model.bones(clip, frame) @ model.inverse)[model.joints][..., :3, :3]
    use_normals(ob, np.einsum("vk,vkij,vj->vi", model.weights, b, model.n))


def light(sc, way, energy, colour=(1, 1, 1), soft=0.3):
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = energy, colour, soft
    ob = bpy.data.objects.new("sun", lamp)
    ob.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(ob)
    return ob


def camera(sc, matrix, width, size):
    """Orthographic camera from axes: columns right, up, back and position."""
    cam = bpy.data.cameras.new("cam")
    cam.type, cam.sensor_fit, cam.ortho_scale = "ORTHO", "HORIZONTAL", width
    ob = bpy.data.objects.new("cam", cam)
    ob.matrix_world = Matrix(np.asarray(matrix).tolist())
    sc.collection.objects.link(ob)
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = size


def view(yaw, pitch, centre):
    """Camera axes that see the front of a model at yaw 0 and its left side at 90 degrees."""
    a, b = np.radians(yaw), np.radians(pitch)
    m = np.eye(4)
    m[:3, 2] = np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)
    m[:3, 0] = -np.sin(a), np.cos(a), 0
    m[:3, 1] = np.cross(m[:3, 2], m[:3, 0])
    m[:3, 3] = np.asarray(centre) + m[:3, 2] * 6
    return m


def shoot(sc, ground=0.42):
    path = BUILD / f"chars/_shot{os.getpid()}.png"
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    a = images.load(path)
    path.unlink()
    return a[..., :3] * a[..., 3:] + np.asarray(ground) * (1 - a[..., 3:])


def floor(sc):
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("floor", me)
    ob.is_shadow_catcher = True
    sc.collection.objects.link(ob)


def sheet(name, clips, count=8, yaws=(60,)):
    """One row of frames per clip and view, all in one picture: <name>_<first clip>.png."""
    model = Model(name)
    tall = model.v[:, 2].max()
    clips = clips or list(model.meta["clips"])
    sc = scene(6)
    floor(sc)
    light(sc, (0.6, 0.5, 1), 2.4)
    ob = place(sc, model, name)
    held = props(sc, model)
    rows = []
    for clip in clips:
        n, loop = model.meta["clips"][clip]["frames"], model.meta["clips"][clip]["loop"]
        picks = [int(k * n / count) for k in range(count)] if loop else [round(k * (n - 1) / (count - 1)) for k in range(count)]
        for yaw in yaws:
            row = []
            for k in picks:
                pose(ob, model, clip, k)
                if held:
                    held.matrix_world = Matrix(model.bones(clip, k)[model.names.index("grip_r")].tolist())
                    held.hide_render = clip == "hug"
                camera(sc, view(yaw, 8, (0, 0, tall * 0.47)), tall * 1.12, (240, 230))
                row.append(shoot(sc))
            rows.append(np.concatenate(row, 1))
    images.save(BUILD / f"chars/{name}_{clips[0]}.png", np.concatenate(rows, 0))


def props(sc, model, item=os.environ.get("HELD", "")):
    """The weapon named in the environment variable HELD, to hang on the grip bone."""
    if not item or "grip_r" not in model.names:
        return None
    things = Model("items")
    span = things.meta["items"][item]
    things.f = things.f[span["indexStart"] // 3:(span["indexStart"] + span["indexCount"]) // 3]
    return place(sc, things, "items")


def pair(apart=0.45):
    """The hug with both men in place, from two sides and close by."""
    men = [Model("jhon"), Model("christoph")]
    sc = scene(10)
    floor(sc)
    light(sc, (0.5, 0.9, 1), 2.6)
    obs = [place(sc, men[0], "jhon"), place(sc, men[1], "christoph", (apart, 0, 0), np.pi)]
    rows = []
    for yaw, centre, width, frames in ((90, 0.85, 1.75, (0, 16, 28, 36, 48, 90)), (20, 1.45, 0.95, (30, 48, 70, 100, 130, 170)),
            (150, 1.45, 0.95, (30, 48, 70, 100, 130, 170))):
        row = []
        for k in frames:
            for ob, man in zip(obs, men):
                pose(ob, man, "hug", k)
            camera(sc, view(yaw, 8, (apart / 2, 0, centre)), width, (330, 350))
            row.append(shoot(sc))
        rows.append(np.concatenate(row, 1))
    images.save(BUILD / f"chars/pair_{int(apart * 100)}.png", np.concatenate(rows, 0))


def turn(name, clip="idle"):
    model = Model(name)
    tall = model.v[:, 2].max()
    sc = scene(24)
    floor(sc)
    light(sc, (0.6, 0.3, 1), 2.6)
    ob = place(sc, model, name)
    pose(ob, model, clip, 0)
    row = []
    for yaw in (0, 45, 90, 180, 270):
        camera(sc, view(yaw, 6, (0, 0, tall * 0.5)), tall * 0.56, (420, 800))
        row.append(shoot(sc))
    images.save(BUILD / f"chars/{name}_turn.png", np.concatenate(row, 1))


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    if what == "sheet":
        sheet(rest[0], rest[1:])
    elif what == "turn":
        turn(rest[0])
    elif what == "pair":
        pair(*map(float, rest))
    else:
        from likeness import compare
        for person in rest or ("jhon", "christoph"):
            compare(person)
