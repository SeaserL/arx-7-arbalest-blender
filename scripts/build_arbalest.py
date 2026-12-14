"""Build a standalone study of the animated exterior with Blender 4.5 LTS.

Run in background mode with factory settings. The complete short film scene
with the hangar, pilot, displays and original materials is a Release asset.
"""

import argparse
from pathlib import Path
import sys
import bpy

if not bpy.app.background:
    raise RuntimeError("Use Blender in background mode in a fresh process.")
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, default=Path("Arbalest-Study.blend"))
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
dest = args.output.resolve()
if dest.exists() or dest.suffix.lower() != ".blend":
    raise SystemExit("Choose a new output path ending in .blend")
dest.parent.mkdir(parents=True, exist_ok=True)
source = Path(__file__).resolve().parents[1] / "animation"
# The procedural parts share a library of materials and joint transforms.
for module in (
    "kit",
    "rig",
    "head",
    "torso",
    "hands",
    "arms",
    "legs",
    "rear",
    "pose",
    "stencils",
    "hand_test",
):
    file = source / (module + ".py")
    exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), globals())

    if module == "kit":
        reset()
        paint()
sc = bpy.context.scene
sc.name = "Arbalest | Motion study"
sc.render.engine = "CYCLES"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.frame_start, sc.frame_end = 1, 1284
cuts = set()
joint("hip", None, (0, 0, 5.17))
joint("spine", "hip", (0, 0, 0.33))
build_head()
torso()
legs()
arms()
rack()
stance(0)
detail_machine()
tracks = {k: np.empty((sc.frame_end, 10)) for k in GEAR}
for ob in GEAR.values():
    ob.rotation_mode = "QUATERNION"
for frame in range(sc.frame_end):
    t = frame / 24
    stance(t)
    arm_check(t)
    for k, ob in GEAR.items():
        tracks[k][frame] = [*ob.location, *ob.rotation_quaternion, *ob.scale]
for k, track in tracks.items():
    q = track[:, 3:7]
    # Quaternions q and -q represent the same orientation.
    q[1:] *= np.where((q[:-1] * q[1:]).sum(axis=1) < 0, -1.0, 1.0).cumprod()[:, None]
    fields = [("location", 0, 3), ("rotation_quaternion", 3, 4), ("scale", 7, 3)]
    action(GEAR[k], [(key, i, track[:, start + i]) for key, start, n in fields for i in range(n)], 0)
for n, title in (
    (1, "Standby"),
    (199, "Kneel"),
    (349, "Hatch"),
    (793, "Rise"),
    (978, "Hand test"),
    (1181, "Rest"),
):
    sc.timeline_markers.new(title, frame=n)

# A fixed camera keeps the feet planted in view throughout the movement.
sc.world = bpy.data.worlds.new("Soft sky")
sc.world.color = (0.19, 0.22, 0.27)
cam = new("Camera", bpy.data.cameras.new("Camera"))
cam.location = (7, -20, 5.8)
cam.rotation_euler = (V((0, 0, 4.25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 39
sc.camera = cam
light("AREA", "Key", (-5, -6, 12), (0, 0, 4), (0.9, 0.97, 1), 2200, 6)
light("AREA", "Fill", (5, -5, 7), (0, 0, 5), (0.65, 0.75, 1), 1050, 4)
light("AREA", "Rim", (1, 4, 10), (0, 0, 5), (1, 0.8, 0.54), 2450, 4)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.006))
bpy.context.object.data.materials.append(surf("Floor", (0.13, 0.15, 0.17), 0.15, 0.56))
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
print("Created", dest.name, "with", len(sc.objects), "objects and", len(bpy.data.actions), "actions.")
