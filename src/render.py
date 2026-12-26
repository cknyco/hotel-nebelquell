"""Renders the rooms: colour to web/assets/bg, depth to web/assets/depth. Finished images are kept.

    python src/render.py                       everything that is missing
    python src/render.py lobby baths_c2        these rooms or cameras, again
    python src/render.py --draft lobby         small and fast, to build/draft
    python src/render.py --later treatment_c2  after what happens there, to bg/later and depth/later
"""
import struct
import sys
import time
import zlib
from pathlib import Path

import bpy
import numpy as np

import bl
import props_parts
import sets
import sets_act2 as act2
from mats_graph import Graph
from world import ROOMS

ROOT = Path(__file__).resolve().parent.parent
BG, DEPTH, DRAFT = ROOT / "web/assets/bg", ROOT / "web/assets/depth", ROOT / "build/draft"
WIDTH, HEIGHT, SAMPLES = 1280, 720, 160
EXPOSURE = 1.3
LATER_VIEWS = "library_c1", "treatment_c2", "spring_c1"       # LATER in web/js/view/loader.js


def write_png(path, pixels):
    """8-bit RGB, exactly as it is. Every row is stored as the difference to the one above (PNG filter 2)."""
    h, w, _ = pixels.shape
    change = np.vstack([pixels[:1], np.diff(pixels, axis=0)])               # uint8 wraps round, as PNG wants it
    raw = np.hstack([np.full((h, 1), 2, np.uint8), change.reshape(h, -1)]).tobytes()

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def pack_depth(depth, near, far):
    """Planar depth as 16 bits: high byte in R, low byte in G."""
    t = np.round(np.clip((depth - near) / (far - near), 0, 1) * 65535).astype(np.uint16)
    return np.dstack([t >> 8, t & 255, 0 * t]).astype(np.uint8)


def setup_colour(scene, room, draft):
    r, c = scene.render, scene.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage = WIDTH, HEIGHT, 50 if draft else 100
    r.threads_mode, r.threads = "FIXED", 6              # the Mac stays usable while the pictures are made
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = (40, True, 0.05) if draft else (SAMPLES, True, 0.015)
    c.use_denoising, c.denoiser, c.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.volume_bounces = 7, 4, 3, 12, 1
    c.sample_clamp_indirect, c.blur_glossy, c.caustics_reflective, c.caustics_refractive = 4.0, 1.0, False, False
    c.pixel_filter_type, c.filter_width = "BLACKMAN_HARRIS", 1.5
    c.use_fast_gi, c.fast_gi_method = True, "ADD"           # the ambient fill that the live characters get too
    if room in act2.STYLES:
        c.transparent_max_bounces = 48                      # glasses stand behind glasses there
    view = scene.view_settings
    view.view_transform, view.look, view.exposure = "AgX", "AgX - Medium High Contrast", EXPOSURE
    r.use_persistent_data = True


def render_colour(scene, path):
    settings = scene.render.image_settings
    settings.file_format, settings.color_mode, settings.quality = "WEBP", "RGB", 92
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_depth(scene, haze, cam):
    """One exact ray through the middle of every pixel; the surface shows its own distance along the view axis."""
    g = Graph("depth")
    g.surface(g.node("Emission", 0, {}, [(1.0, 1.0, 1.0), g.node("CameraData", 1)]))
    r, c, view, layer = scene.render, scene.cycles, scene.view_settings, bpy.context.view_layer
    layer.material_override, haze.hide_render = g.mat, True
    c.samples, c.use_adaptive_sampling, c.use_denoising, c.pixel_filter_type, c.filter_width = 1, False, False, "BOX", 0.01
    c.max_bounces = 0
    r.resolution_percentage = 100
    r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR", "32"
    view.view_transform, view.look, view.exposure = "Raw", "None", 0
    path = ROOT / "build/depth.exr"
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path))
    image.colorspace_settings.name = "Non-Color"
    pixels = np.empty(WIDTH * HEIGHT * 4, np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    layer.material_override, haze.hide_render = None, False
    depth = pixels.reshape(HEIGHT, WIDTH, 4)[::-1, :, 0]
    return np.where(depth <= 0, cam["far"], depth)


def main(args):
    draft, props_parts.LATER = "--draft" in args, "--later" in args
    bg, depth = (BG / "later", DEPTH / "later") if props_parts.LATER else (BG, DEPTH)
    wanted = [a for a in args if not a.startswith("--")]
    for folder in (bg, depth, DRAFT):
        folder.mkdir(parents=True, exist_ok=True)
    for name, room in ROOMS.items():
        todo = []
        for cam in room["cameras"]:
            full = f"{name}_{cam['id']}"
            done = (BG / f"{full}.webp").exists() and (DEPTH / f"{full}.png").exists()
            if name in wanted or full in wanted or (not wanted and (draft or not done)):
                todo.append((full, cam))
        if not todo:
            continue
        scene = bl.reset()
        started = time.time()
        haze = sets.build(name)
        print(f"{name}: built in {time.time() - started:.0f} s", flush=True)
        for full, cam in todo:
            started = time.time()
            bl.camera(cam)
            setup_colour(scene, name, draft)
            render_colour(scene, (DRAFT if draft else bg) / f"{full}.webp")
            if not draft:
                write_png(depth / f"{full}.png", pack_depth(render_depth(scene, haze, cam), cam["near"], cam["far"]))
            print(f"{full}: {time.time() - started:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
    missing = [v for v in LATER_VIEWS if not (DEPTH / f"later/{v}.png").exists()]
    if not sys.argv[1:] and missing:
        main(["--later", *missing])
