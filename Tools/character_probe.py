"""Generate a disposable, metre-scale direction gauge and isolated Godot project."""
from pathlib import Path
import shutil

import bpy

tools = Path(__file__).resolve().parent
out = tools.parent / ".build/review/character/2.01"
out.mkdir(parents=True, exist_ok=True)
(out / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Character probe"\n')
shutil.copyfile(tools / "character_measure.gd", out / "measure.gd")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
# A flat rear edge and a single pointed front edge distinguish a reversed import.
outline = [(-.30, -.20), (.30, -.20), (.30, .10), (0, .60), (-.30, .10)]
vertices = [(x, y, z) for z in (0, 1.77) for x, y in outline]
faces = [tuple(reversed(range(5))), tuple(range(5, 10))]
for i in range(5):
    j = (i + 1) % 5
    faces.append((i, j, j + 5, i + 5))
mesh = bpy.data.meshes.new("Gauge")
mesh.from_pydata(vertices, [], faces)
mesh.update()
obj = bpy.data.objects.new("Gauge", mesh)
scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.context.view_layer.update()
print("Blender XYZ (m)", tuple(obj.dimensions))
result = bpy.ops.export_scene.gltf(
    filepath=str(out / "gauge.glb"), export_format="GLB", use_selection=True,
    export_yup=True, export_apply=False, export_animations=False,
)
if "FINISHED" not in result:
    raise RuntimeError(result)
