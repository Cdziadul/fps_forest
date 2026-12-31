"""Blender construction review for the 2.04 rest pose."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
out = Path(__file__).resolve().parents[1]/'.build/review/character/2.04'
dg = bpy.context.evaluated_depsgraph_get()
body = scene.objects['Lumberjack']
eye = body.vertex_groups['EyeLine']
heights = [v.co.z for v in body.data.vertices if any(g.group==eye.index for g in v.groups)]
print('EyeLine',min(heights),max(heights))
assert all(abs(z-1.64)<1e-6 for z in heights)
assert not bpy.utils.blend_paths()
skin = BVHTree.FromObject(body,dg)
wear = bpy.data.collections['Workwear'].objects
lugs = []
for o in wear:
    if o.type == 'EMPTY':
        continue
    assert o.matrix_world.is_identity
    if o.name.startswith('Lug'):
        lugs.append(BVHTree.FromObject(o,dg))
        assert min(v.co.z for v in o.evaluated_get(dg).data.vertices)>=-1e-7
assert len(lugs)==22
for side,sign in [('L',-1),('R',1)]:
    assert min(v.co.z for o in wear if o.name.startswith('Lug')
               for v in o.evaluated_get(dg).data.vertices if sign*v.co.x>0) == 0
    hem = min(v.co.z for o in wear if o.name.startswith('Turned hem')
              for v in o.evaluated_get(dg).data.vertices if sign*v.co.x>0)
    shaft = max(v.co.z for v in wear['Upper'].evaluated_get(dg).data.vertices
                if sign*v.co.x>0)
    print(side,'sole 0 m, lowest hem',hem,'shaft top',shaft)
    assert shaft > hem
for name in ('Heel','Forefoot'):
    for side in 'LR':
        marker = wear[name+'.'+side]
        p = marker.location
        assert p.z==0
        assert abs(p.x - (.156 if side=='R' else -.156)) < 1e-6
        assert abs(p.y - (-.049 if name=='Heel' else .107)) < 1e-6
        hits = [tree.ray_cast(p-Vector((0,0,.01)),(0,0,1))[0] for tree in lugs]
        hit = min(h.z for h in hits if h is not None)
        print(marker.name,tuple(round(v,5) for v in p),'tread',hit)
        assert abs(hit)<1e-6

errors = 0
for name in ('Jeans','Upper','Turned hem','Turned hem.001'):
    o = wear[name]
    data = o.evaluated_get(dg).data
    hits = BVHTree.FromObject(o,dg).overlap(skin)
    print(name,'bounds',min(v.co.z for v in data.vertices),max(v.co.z for v in data.vertices),
          'skin intersections',len(hits),[tuple(round(x,4) for x in data.polygons[i].center)
                                          for i,j in hits[::max(1,len(hits)//6)]])
    errors += len(hits)

for name in ('Upper','Padded collar'):
    leather = BVHTree.FromObject(wear[name],dg)
    for layer in ('Jeans','Turned hem','Turned hem.001'):
        hits = leather.overlap(BVHTree.FromObject(wear[layer],dg))
        print(name,layer,'intersections',len(hits),flush=True)
        errors += len(hits)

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
    for pos,power,size in [((1.1,1.6,1.55),84,1),((-1,-1,1.6),125,1.25),((-1,2,1),30,1.6)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = size
        lamp.rotation_euler = (Vector((0,0,.52))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    def view(name,center,direction,width):
        cam.data.ortho_scale = width
        cam.location = Vector(center)+Vector(direction)
        cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

    for name,angle in [('front',(0,2,0)),('rear',(0,-2,0)),('side',(2,0,0))]:
        view(name,(0,.03,.539),angle,1.15)
    view('boots',(0,.055,.12),(1,2,.86),.58)
    bpy.ops.object.light_add(type='AREA',location=(.6,.3,-.42))
    lamp = bpy.context.object
    lamp.data.energy = 58
    lamp.data.size = .45
    lamp.rotation_euler = (-lamp.location).to_track_quat('-Z','Y').to_euler()
    view('tread',(0,.055,.04),(0,.01,-2),.5)
assert not errors
print('PASS',bpy.data.filepath)
