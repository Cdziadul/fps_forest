"""Disposable evaluated A-pose. Transfer the linear Pigment layer as COLOR_0."""
from pathlib import Path
import bpy

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.06'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type in {'MESH','CURVE'} and not obj.hide_render:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
bpy.ops.object.convert(target='MESH')
materials = set()
for obj in bpy.context.selected_objects:
    colors = obj.data.color_attributes
    if 'Pigment' in colors:
        colors.active_color = colors['Pigment']
        print(obj.name, obj.dimensions[:], obj.location[:])
    materials.update(obj.data.materials)
for mat in materials:
    # Godot supplies the surface response by material name.
    print(mat.name)
    mat.use_nodes = False
    mat.diffuse_color = (1,1,1,1)
bpy.ops.export_scene.gltf(filepath=str(out/'rest.glb'), use_selection=True,
                          export_animations=False, export_yup=True,
                          export_vertex_color='ACTIVE', export_all_vertex_colors=False)
assert (out/'rest.glb').stat().st_size > 100000
