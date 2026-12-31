"""Reopen the rest fit and check all garment pieces against skin and workwear."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
out = Path(__file__).resolve().parents[1]/'.build/review/character/2.05'
dg = bpy.context.evaluated_depsgraph_get()
assert not bpy.utils.blend_paths()
shirt = bpy.data.collections['Flannel'].objects
def tree_for(o):
    evaluated = o.evaluated_get(dg)
    mesh = evaluated.to_mesh()
    result = BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],
                                  [p.vertices[:] for p in mesh.polygons])
    evaluated.to_mesh_clear()
    return result


trees = {o.name:tree_for(o) for o in shirt}
errors = 0
for o in [scene.objects['Lumberjack'],*bpy.data.collections['Workwear'].objects]:
    if o.type == 'EMPTY' or max(v[2] for v in o.bound_box)<.89:
        continue
    obstacle = BVHTree.FromObject(o,dg) if o.name=='Lumberjack' else tree_for(o)
    for name,tree in trees.items():
        hits = tree.overlap(obstacle)
        if hits:
            errors += len(hits)
            print(name,o.name,len(hits),[tuple(round(x,4) for x in tree.find_nearest(
                o.evaluated_get(dg).data.polygons[b].center)[0]) for a,b in hits[::max(1,len(hits)//4)]]
                if o.type=='MESH' else '')
print(len(trees),'shirt parts, skin and workwear intersections',errors,flush=True)
for name in ('Shirt front','Shirt back','Sleeve.L','Sleeve.R','Turnback 2.L','Turnback 2.R'):
    mesh = shirt[name].data
    grain = mesh.uv_layers['Grain'].data
    ratios = []
    for f in mesh.polygons:
        # After subdivision any of the four corners may start the polygon.
        for a,b in zip(f.loop_indices, list(f.loop_indices[1:])+[f.loop_indices[0]]):
            delta = grain[a].uv-grain[b].uv
            if abs(delta.y)<1e-5 or name.startswith('Turnback'):
                d = (mesh.vertices[mesh.loops[a].vertex_index].co-mesh.vertices[mesh.loops[b].vertex_index].co).length
                ratios.append(72*delta.length/(1000*d))
    ratios.sort()
    quantiles = [round(ratios[int(len(ratios)*q)],4) for q in (.05,.50,.95)]
    print(name,'grain scale p05/50/95',quantiles,flush=True)
    assert .95 < quantiles[1] < 1.05 and .8 < quantiles[0] and quantiles[2] < 1.5
if 'check' not in sys.argv:
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6
    scene.render.use_persistent_data = True
    scene.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if prefs.get_devices_for_type('OPTIX'):
        prefs.compute_device_type = 'OPTIX'
        for device in prefs.devices:
            device.use = device.type=='OPTIX'
        scene.cycles.device = 'GPU'
    scene.render.resolution_x = scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.29,.33,.40)
    for pos,power,size in [((1.1,1.6,2.15),84,1),((-1,-1,2),125,1.25),((-1,2,1),30,1.6)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = size
        lamp.rotation_euler = (Vector((0,0,1.25))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    def view(name,center,direction,width):
        cam.data.ortho_scale = width
        cam.location = Vector(center)+Vector(direction)
        cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

    for name,angle in [('front',(0,2,0)),('rear',(0,-2,0))]:
        view(name,(0,0,1.26),angle,1.36)
    view('collar',(0,.05,1.392),(.67,2,.65),.62)
    for side,s in [('left',-1),('right',1)]:
        view(side,(s*.26,0,1.19),(s*2,.84,.2),.79)
assert not errors
print('PASS',bpy.data.filepath)
