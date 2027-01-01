"""Review the reopened 2.08 source without saving any scene changes."""
import sys
from pathlib import Path
from math import pi
import bpy
import numpy as np
from mathutils import Vector, Matrix

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.08'
scene = bpy.context.scene
rig = scene.objects['Woodsman']
bones = rig.pose.bones
dg = bpy.context.evaluated_depsgraph_get()
assert all(b.matrix_basis.is_identity for b in bones)
assert set(bpy.data.actions.keys())=={'Idle','Walk','Walk_InPlace'}
assert scene.render.fps==30 and scene.render.fps_base==1
rig.animation_data_create()


def play(name):
    a = bpy.data.actions[name]
    assert a.use_fake_user and tuple(a.frame_range)==(1,121 if name=='Idle' else 33)
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]


def render():
    play('Walk_InPlace')
    review = bpy.data.scenes.new('Gait')
    review.render.engine = 'BLENDER_WORKBENCH'
    review.display.shading.color_type = 'MATERIAL'
    review.display.shading.show_cavity = True
    review.render.resolution_percentage = 100
    review.render.resolution_x,review.render.resolution_y = 960,640
    cam = bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    review.collection.objects.link(cam)
    review.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2.88
    cam.location = (0,5,.87)
    cam.rotation_euler = Vector((0,-1,0)).to_track_quat('-Z','Y').to_euler()
    for i in range(33):
        if "swing" in sys.argv and not 4<=i%16<=12:
            continue
        if i==32:
            play('Idle')
        scene.frame_set(1+i)
        meshes = []
        for o in scene.objects:
            if o.type!='MESH':
                continue
            mesh = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            meshes.append(mesh)
            for x,angle in [(.95,0),(0,pi/2),(-.95,pi)]:
                obj = bpy.data.objects.new(o.name,mesh)
                review.collection.objects.link(obj)
                obj.matrix_world = Matrix.Translation((x,0,0))@Matrix.Rotation(angle,4,'Z')
        review.render.filepath = str(out/f'pose{i:02}.png')
        bpy.ops.render.render(write_still=True,scene=review.name)
        for mesh in meshes:
            bpy.data.meshes.remove(mesh,do_unlink=True)


def sample(name,count):
    play(name)
    poses,markers,soles = [],[],[]
    tread = [o for o in scene.objects if o.name.startswith('Lug') or o.name=='Outsole']
    assert len(tread)==23
    # Match tread vertices by their rest side even when a boot crosses X=0.
    side_mask = None
    for i in range(count+1):
        scene.frame_set(1+i)
        poses.append([np.array(b.matrix,copy=True) for b in bones])
        markers.append([[tuple(scene.objects[n+s].matrix_world.translation)
                         for n in ('Heel','Forefoot')] for s in ('.R','.L')])
        points = np.array([tuple(v.co) for o in tread for v in o.evaluated_get(dg).data.vertices])
        if side_mask is None:
            side_mask = points[:,0]>0
        soles.append([points[mask,2].min() for mask in (side_mask,~side_mask)])
    return np.array(poses),np.array(markers),np.array(soles)


def verify():
    # Only the boot contact surfaces need mesh evaluation in this pass.
    for obj in list(scene.objects):
        if obj.type=="MESH" and not obj.name.startswith("Lug") and obj.name!="Outsole":
            for collection in list(obj.users_collection):
                collection.objects.unlink(obj)
    bpy.context.view_layer.update()
    idle,feet,floor = sample('Idle',120)
    assert np.max(abs(idle[-1]-idle[0]))<1e-5
    assert np.max(abs(feet-feet[0]))<1e-5 and np.max(abs(floor))<1e-5
    walk,marks,ground = sample('Walk',32)
    fixed,static,sole = sample('Walk_InPlace',32)
    root = bones.find('Root')
    distance = walk[-1,root,1,3]-walk[0,root,1,3]
    print('D T speed',distance,32/30,distance*30/32)
    assert abs(distance-1.32)<1e-6 and np.max(abs(fixed[:,root,:3,3]))<1e-6
    assert np.max(abs(fixed[0]-fixed[-1]))<1e-5
    offset = np.linspace(0,distance,33)
    fixed[:,:,1,3] += offset[:,None]
    static[:,:,:,1] += offset[:,None,None]
    print('max bone, marker and floor differences',np.max(abs(fixed-walk)),
          np.max(abs(static-marks)),np.max(abs(sole-ground)))
    assert np.allclose(fixed,walk,atol=2e-6) and np.allclose(static,marks,atol=2e-6)
    assert np.max(abs(sole-ground))<2e-6
    print('tread minimum mm',np.round(ground[:,0]*1000,2),flush=True)
    for side in (0,1):
        idx = np.arange(96)+16*side
        track = static[idx%32,side].copy()
        track[:,:,1] += (idx//32)[:,None]*distance
        for cycle in range(3):
            k = cycle*32
            for point,end in [(0,12),(1,19)]:
                plant = track[k+4:k+end+1,point]
                print("plant drift mm",side,point,np.max(abs(plant-plant[0]))*1000,flush=True)
                assert np.max(abs(plant-plant[0]))<1e-5 and np.max(abs(plant[:,2]))<2e-6
        h = ground[idx%32,side].reshape(3,32)
        assert np.max(abs(h[:,:20]))<.0006 and np.min(h[:,20:])>0
    print('PASS idle, loop, three cycles of reconstructed contacts and evaluated soles')


if 'render' in sys.argv:
    render()
else:
    verify()
