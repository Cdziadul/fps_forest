"""Export the dressed rig in memory and sample Blender contact references."""
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix

root = Path(__file__).resolve().parents[1]
out = root / '.build/review/character/2.09'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = scene.objects['Woodsman']
rig.animation_data_create()
assert scene.render.fps == 30 and not rig.animation_data.action
bpy.data.actions.remove(bpy.data.actions['Walk'])
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.context.view_layer.objects.active = rig

# Freeze construction modifiers before projecting grain in rest space.
scale = {'Weathered skin':10, 'Washed indigo':5, 'Oiled leather':7.5}
materials = set()
for obj in list(scene.objects):
    if obj.type != 'MESH' or obj.hide_render:
        continue
    obj.select_set(True)
    assert obj.modifiers[-1].type == 'ARMATURE'
    for modifier in list(obj.modifiers)[:-1]:
        with bpy.context.temp_override(object=obj, active_object=obj):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    mesh = obj.data
    colors = mesh.color_attributes
    if 'Pigment' in colors:
        colors.active_color = colors['Pigment']
    materials.update(mesh.materials)
    if any(m.name in scale for m in mesh.materials):
        uv = mesh.uv_layers.active or mesh.uv_layers.new()
        print('Project',obj.name,len(mesh.polygons),flush=True)
        coords = np.empty(len(mesh.loops)*2,dtype='f')
        uv.data.foreach_get('uv',coords)
        for face in mesh.polygons:
            repeat = scale.get(mesh.materials[face.material_index].name)
            if not repeat:
                continue
            n = face.normal
            axis = max(range(3), key=lambda i: abs(n[i]))
            u,v = [(1,2),(0,2),(0,1)][axis]
            sign = 1 if (n[axis] > 0) != (axis == 1) else -1
            for i in face.loop_indices:
                p = mesh.vertices[mesh.loops[i].vertex_index].co
                coords[2*i:2*i+2] = (sign*p[u]*repeat, p[v]*repeat)
        uv.data.foreach_set("uv",coords)
for mat in materials:
    mat.use_nodes = False
    mat.diffuse_color = (1,1,1,1)
print(sorted(m.name for m in materials))
rig.animation_data.action = bpy.data.actions['Idle']
rig.animation_data.action_slot = rig.animation_data.action.slots[0]
assert 'FINISHED' in bpy.ops.export_scene.gltf(
    filepath=str(out/'rest.glb'), use_selection=True, export_yup=True,
    export_vertex_color='ACTIVE', export_all_vertex_colors=False,
    export_animation_mode='ACTIONS', export_frame_range=False,
    export_force_sampling=True, export_optimize_animation_size=False)

# Express markers in rest model space for the Godot pose * inverse(rest) test.
def godot(p):
    return [p.x, p.z, -p.y]

markers = ['Heel.R','Forefoot.R','Heel.L','Forefoot.L']
data = {}
for action in bpy.data.actions:
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    samples = []
    for f in range(1,int(action.frame_range[1])+1):
        scene.frame_set(f)
        samples.append([godot(scene.objects[m].matrix_world.translation) for m in markers])
    data[action.name] = samples
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
scene.frame_set(1)
data['rest'] = [godot(scene.objects[m].matrix_world.translation) for m in markers]
(out/'contacts.json').write_text(json.dumps(data))
