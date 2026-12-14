"""Validate an extracted release using Blender 4.5. No render or file writes."""

import bpy
from pathlib import Path

scene = bpy.context.scene
base = Path(bpy.data.filepath).resolve().parent
assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 1284, 24)
assert scene.camera and scene.camera.type == "CAMERA"
assert len(scene.objects) > 2000 and len(bpy.data.actions) > 150
assert not bpy.data.libraries
images = [im for im in bpy.data.images if im.users]
maps = [im for im in images if im.source == "FILE"]
sequences = [im for im in images if im.source == "SEQUENCE"]
assert len(maps) >= 70 and all(im.packed_file for im in maps)
assert len(sequences) == 4
sounds = [snd for snd in bpy.data.sounds if snd.users]
assert sounds and all(snd.packed_file for snd in sounds)
folders = set()
for screen in sequences:
    folder = Path(bpy.path.abspath(screen.filepath)).resolve().parent
    assert folder.is_relative_to(base / "Displays"), folder
    folders.add(folder)
    for i in range(1, 1285):
        path = folder / f"{i:04d}.png"
        with path.open("rb") as f:
            assert f.read(8) == bytes.fromhex("89504e470d0a1a0a"), path
            f.seek(-8, 2)
            assert f.read(4) == b"IEND", path
assert len(folders) == 4
previous = scene.frame_current
try:
    poses = set()
    for n in (1, 63, 163, 332, 420, 525, 676, 778, 805, 1038, 1093, 1284):
        scene.frame_set(n)
        poses.add(tuple(round(x, 3) for x in scene.camera.matrix_world.translation))
    assert len(poses) >= 7
finally:
    scene.frame_set(previous)
print(
    f"PASS | {len(scene.objects)} objects, {len(maps)} packed maps, "
    f"{len(sounds)} packed mix, 4 displays, 5136 PNGs."
)
