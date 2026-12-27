"""
Blender headless / Blender MCP scene builder for Experiment 03:
Frosted Glass Planet + Glowing Orbital Ring + 3-Point Studio Lighting.

Run 1 still frame first (recommended):
    blender -b -P build_scene.py -- --still-only

Render full 5-second orbit (150 frames @ 30fps):
    blender -b -P build_scene.py
"""

import math
import sys
from pathlib import Path
import bpy

STILL_ONLY = "--still-only" in sys.argv
OUT_DIR = Path(__file__).resolve().parent / "frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "CYCLES"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 150

# Dark slate world background
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.015, 0.025, 0.055, 1.0)
    bg.inputs[1].default_value = 0.6

# 2. Dark studio floor
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, -1.35))
floor = bpy.context.active_object
floor_mat = bpy.data.materials.new("SlateFloor")
floor_mat.use_nodes = True
bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.03, 0.04, 0.07, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35
floor.data.materials.append(floor_mat)

# 3. Frosted glass planet sphere
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.15, location=(0, 0, 0))
planet = bpy.context.active_object
bpy.ops.object.shade_smooth()
glass_mat = bpy.data.materials.new("FrostedGlass")
glass_mat.use_nodes = True
g_bsdf = glass_mat.node_tree.nodes.get("Principled BSDF")
if g_bsdf:
    g_bsdf.inputs["Base Color"].default_value = (0.22, 0.74, 0.97, 1.0)
    g_bsdf.inputs["Roughness"].default_value = 0.14
    if "Transmission Weight" in g_bsdf.inputs:
        g_bsdf.inputs["Transmission Weight"].default_value = 0.88
    elif "Transmission" in g_bsdf.inputs:
        g_bsdf.inputs["Transmission"].default_value = 0.88
planet.data.materials.append(glass_mat)

# 4. Glowing orbital ring
bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.035, major_segments=96, minor_segments=24, location=(0, 0, 0))
ring = bpy.context.active_object
ring.rotation_euler = (math.radians(68), math.radians(18), 0)
ring_mat = bpy.data.materials.new("OrbitalGlow")
ring_mat.use_nodes = True
r_bsdf = ring_mat.node_tree.nodes.get("Principled BSDF")
if r_bsdf:
    r_bsdf.inputs["Base Color"].default_value = (0.98, 0.75, 0.15, 1.0)
    if "Emission Color" in r_bsdf.inputs:
        r_bsdf.inputs["Emission Color"].default_value = (0.98, 0.75, 0.15, 1.0)
        r_bsdf.inputs["Emission Strength"].default_value = 6.0
ring.data.materials.append(ring_mat)

# 5. Three-point lighting
def add_light(name, ltype, loc, energy, color):
    ldata = bpy.data.lights.new(name=name, type=ltype)
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    scene.collection.objects.link(lobj)
    lobj.location = loc
    return lobj

add_light("KeyLight", "AREA", (4.5, -4.0, 4.0), 320, (1.0, 0.94, 0.86))
add_light("RimLight", "AREA", (-4.0, 4.5, 2.5), 450, (0.22, 0.74, 0.98))

# 6. Camera with Track-To target at origin + 360-degree seamless orbit
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
target = bpy.context.active_object
cam_data = bpy.data.cameras.new("OrbitCam")
cam_obj = bpy.data.objects.new("OrbitCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

radius = 5.4
for f in range(1, 151):
    angle = (f - 1) / 150.0 * math.tau
    cam_obj.location = (radius * math.cos(angle), radius * math.sin(angle), 1.35)
    cam_obj.keyframe_insert(data_path="location", frame=f)

scene.render.image_settings.file_format = "PNG"
if STILL_ONLY:
    scene.frame_set(45)
    scene.render.filepath = str(OUT_DIR / "still_preview.png")
    bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(OUT_DIR / "frame_")
    bpy.ops.render.render(animation=True)
