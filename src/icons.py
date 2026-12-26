"""Inventory icons: every item model, read back from its file and lit like a small still life."""
import numpy as np

import images
from charfile import OUT, Model
from charview import BUILD, camera, light, place, scene, view

import bpy

SIZE = 256
# direction the camera looks from (degrees round and up) and how the item is turned in the picture
LOOK = {"knife": (-68, 20, 22), "pistol": (-72, 14, 0), "shotgun": (-76, 12, 26), "flare_gun": (-70, 14, 0), "ring": (-60, 38,
        0), "fuse": (-62, 30, 24), "bandage": (-52, 24, 0),
        "tonic": (0, 10, 0), "flask": (-40, 14, 0), "pistol_ammo": (-62, 34, 0), "shells": (-66, 28, 0), "flares": (-55, 28, 0)}
KEY_LOOK = (-90, 62, 38)


def render(names):
    model = Model("items")
    out = OUT.parent / "items"
    out.mkdir(parents=True, exist_ok=True)
    everything = model.f
    for name in names:
        span = model.meta["items"][name]
        model.f = everything[span["indexStart"] // 3:(span["indexStart"] + span["indexCount"]) // 3]
        sc = scene(48, 0.55)
        ob = place(sc, model, "items")
        shader = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
        shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = 0.38, 0.6
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.normals_split_custom_set_from_vertices(model.n.tolist())
        yaw, pitch, roll = LOOK.get(name, KEY_LOOK)
        used = model.v[np.unique(model.f)]
        m = view(yaw, pitch, (0, 0, 0))
        a = np.radians(roll)
        right, up = m[:3, 0] * np.cos(a) - m[:3, 1] * np.sin(a), m[:3, 0] * np.sin(a) + m[:3, 1] * np.cos(a)
        m[:3, 0], m[:3, 1] = right, up
        q = used @ m[:3, :3]
        middle = (q.max(0) + q.min(0)) / 2
        m[:3, 3] = m[:3, :3] @ middle + m[:3, 2] * 3
        camera(sc, m, max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) * 1.12, (SIZE, SIZE))
        light(sc, m[:3, 2] * 0.6 + m[:3, 1] - m[:3, 0] * 0.7, 3.2, (1.0, 0.93, 0.82), 0.5)
        light(sc, m[:3, 2] * 0.2 + m[:3, 0] - m[:3, 1] * 0.1, 1.6, (0.65, 0.80, 1.0), 0.8)
        path = BUILD / "chars/_icon.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        images.save(out / f"{name}.webp", images.load(path), 90)
