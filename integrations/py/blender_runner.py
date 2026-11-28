"""Headless Blender 5.3 integration for 3D titles, volumetric lighting, and logo reveals."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

BLENDER_SCRIPT_TEMPLATE = '''
import bpy, math, sys, json

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cfg = json.loads(argv[0]) if argv else {}
brand = cfg.get("brand_name", "FILMCRAFT")
out_path = cfg.get("out_path", "blender_out.mp4")
width = int(cfg.get("width", 1280))
height = int(cfg.get("height", 720))
fps = int(cfg.get("fps", 30))
frames = int(cfg.get("frames", 72))
accent_hex = cfg.get("accent", "#38BDF8").lstrip("#")
ar = int(accent_hex[0:2], 16) / 255.0
ag = int(accent_hex[2:4], 16) / 255.0
ab = int(accent_hex[4:6], 16) / 255.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.resolution_x = width
scene.render.resolution_y = height
scene.render.fps = fps
scene.frame_start = 1
scene.frame_end = frames
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.filepath = out_path

# World dark backdrop
world = bpy.data.worlds.new("FilmCraftWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.015, 0.018, 0.028, 1.0)
    bg.inputs[1].default_value = 0.6

# 3D Extruded Text
bpy.ops.object.text_add(location=(0, 0, 0))
txt = bpy.context.active_object
txt.data.body = brand
txt.data.align_x = "CENTER"
txt.data.align_y = "CENTER"
txt.data.extrude = 0.14
txt.data.bevel_depth = 0.025
txt.rotation_euler = (math.radians(90), 0, 0)

mat = bpy.data.materials.new("HeroMetal")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.94, 0.96, 1.0, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.18
txt.data.materials.append(mat)

# Accent rim light
bpy.ops.object.light_add(type="AREA", location=(3.2, -3.5, 2.4))
key = bpy.context.active_object
key.data.energy = 650
key.data.color = (1.0, 0.96, 0.92)

bpy.ops.object.light_add(type="AREA", location=(-3.5, 1.5, 1.6))
rim = bpy.context.active_object
rim.data.energy = 900
rim.data.color = (ar, ag, ab)

# Camera sweep
bpy.ops.object.camera_add(location=(0, -6.5, 0.2))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(88), 0, 0)
scene.camera = cam

cam.location = (-1.4, -7.2, 0.35)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = (0.0, -5.0, 0.05)
cam.keyframe_insert(data_path="location", frame=frames)

bpy.ops.render.render(animation=True)
'''


def render_3d_title(
    blender_path: str,
    brand_name: str,
    out_path: str | Path,
    width: int = 1280,
    height: int = 720,
    fps: int = 30,
    duration_sec: float = 2.5,
    accent: str = "#38BDF8",
) -> Path:
    """Render a short 3D beveled title/logo card via headless Blender 5.3."""
    import json

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tf:
        tf.write(BLENDER_SCRIPT_TEMPLATE)
        script_path = tf.name

    cfg = json.dumps(
        {
            "brand_name": brand_name[:28],
            "out_path": str(out_p.resolve()),
            "width": width,
            "height": height,
            "fps": fps,
            "frames": max(24, int(round(duration_sec * fps))),
            "accent": accent,
        }
    )
    try:
        subprocess.run(
            [blender_path, "-b", "-P", script_path, "--", cfg],
            check=True,
            capture_output=True,
            text=True,
            timeout=180,
        )
    finally:
        Path(script_path).unlink(missing_ok=True)
    return out_p
