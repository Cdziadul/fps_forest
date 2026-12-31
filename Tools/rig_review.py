"""Disposable bilateral action and evaluated mesh tests. Never save the action."""
import sys
from pathlib import Path
from math import radians
import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.07'
scene = bpy.context.scene
rig = scene.objects['Woodsman']
bones = rig.pose.bones
dg = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in scene.objects if o.type=='MESH']
body = scene.objects['Lumberjack']


def rest():
    assert not bpy.data.actions and not bpy.utils.blend_paths()
    assert len(bones)==52 and all(b.matrix_basis.is_identity for b in bones)
    assert rig.matrix_world.is_identity and rig.data.pose_position=='POSE'
    assert len(bpy.data.collections['Unbound curve originals'].objects)>0
    for o in scene.objects:
        if o.type=='EMPTY':
            assert abs(o.matrix_world.translation.z)<1e-6
    total = 0
    for o in meshes:
        assert o.parent==rig and o.modifiers[-1].object==rig
        indices = {g.index for g in o.vertex_groups if g.name in bones}
        for v in o.data.vertices:
            weights = [g.weight for g in v.groups if g.group in indices]
            assert len(weights)<=4 and abs(sum(weights)-1)<1e-5,(o.name,v.index,weights)
        total += len(o.data.vertices)
    print('REST',len(meshes),'meshes',total,'weighted vertices',len(bones),'bones',flush=True)


def coords(o):
    m = o.evaluated_get(dg).data
    xyz = np.empty(len(m.vertices)*3,dtype=np.float32)
    m.vertices.foreach_get('co',xyz)
    return xyz.reshape(-1,3)


def pose(name,axis,angle,frame):
    b = bones[name]
    q = b.bone.matrix_local.to_quaternion()
    b.rotation_quaternion = q.inverted() @ Quaternion(axis,radians(angle)) @ q
    b.keyframe_insert('rotation_quaternion',frame=frame)


def action():
    for frame,t in [(1,0),(3,1),(5,-1)]:
        for s,side in [(-1,'.L'),(1,'.R')]:
            f = t*s
            pose('UpperArm'+side,(0,1,0),s*28*abs(t),frame)
            pose('Forearm'+side,(.77,0,s*.64),38*abs(t)+17*f,frame)
            pose('Thigh'+side,(1,0,0),20*f+6*abs(t),frame)
            pose('Shin'+side,(1,0,0),-30*abs(t)+15*f,frame)
            pose('Foot'+side,(1,0,0),10*f,frame)
            for digit in ('Index','Middle','Ring','Little','Thumb'):
                for j,angle in enumerate((15,26,12),1):
                    pose(digit+str(j)+side,(-.14*s,.98,.16),s*angle*abs(t),frame)
    rig.animation_data.action.name = 'Disposable flexion'


def check_welt(mesh,hits):
    # The bare sole rests against the internal cap at Z=32 mm.
    # Invert each foot transform to distinguish that cap from the underside.
    for i in {i for i,j in hits}:
        face = mesh.polygons[i]
        bone = bones['Foot.R' if face.center.x>0 else 'Foot.L']
        local = bone.bone.matrix_local @ bone.matrix.inverted() @ face.center
        assert len(face.vertices)>32 and abs(local.z-.032)<1e-5,local


def inspect(frame):
    scene.frame_set(frame)
    current = coords(body)
    # Limb flexion must never pull on the head or neck.
    head = baseline[:,2]>1.50
    assert np.allclose(current[head],baseline[head],atol=1e-6,rtol=0)
    if frame in (3,5):
        for side in ('.L','.R'):
            for name in ('UpperArm','Forearm','Thigh','Shin','Foot','Index2','Thumb2'):
                b = bones[name+side]
                assert b.rotation_quaternion.angle > radians(8)
    skin = BVHTree.FromObject(body,dg)
    errors = 0
    for o in meshes:
        if o.name not in bpy.data.collections['Workwear'].objects and o.name not in bpy.data.collections['Flannel'].objects:
            continue
        tree = BVHTree.FromObject(o,dg)
        hits = tree.overlap(skin)
        if hits:
            m = o.evaluated_get(dg).data
            if o.name == 'Storm welt':
                check_welt(m,hits)
                print('internal welt cap',len(hits))
                continue
            print('HIT',o.name,len(hits),[tuple(round(x,3) for x in m.polygons[a].center) for a,b in hits[::max(1,len(hits)//3)]])
            errors += len(hits)
    print('FRAME',frame,'skin intersections',errors,flush=True)
    return errors


def render(frame):
    # Review the exact viewport geometry tested above, freezing the subdivision
    # and armature once per frame for all four camera angles.
    scene = bpy.data.scenes.new('Flexion review')
    copies = []
    for o in meshes:
        m = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        copy = bpy.data.objects.new(o.name,m)
        scene.collection.objects.link(copy)
        copies.append(copy)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x,scene.render.resolution_y = 720,900
    scene.camera = bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    scene.collection.objects.link(scene.camera)
    cam = scene.camera
    cam.data.type = 'ORTHO'
    for name,delta in [('front',(0,4,0)),('side',(4,1,0)),('back',(0,-4,0)),('hand',(4,1,0))]:
        cam.data.ortho_scale = 1.97
        cam.location = Vector((0,0,.88))+Vector(delta)
        if name=='hand':
            cam.data.ortho_scale = .27
            cam.location = bones['Middle1.R'].head+Vector(delta)
        cam.rotation_euler = (-Vector(delta)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(out/f'{name}{frame}.png')
        bpy.ops.render.render(write_still=True,scene=scene.name)
    bpy.data.scenes.remove(scene)
    for copy in copies:
        m = copy.data
        bpy.data.objects.remove(copy,do_unlink=True)
        bpy.data.meshes.remove(m)


out.mkdir(exist_ok=True,parents=True)
rest()
baseline = coords(body)
print('crown',baseline[:,2].max(),flush=True)
assert abs(baseline[:,2].max()-1.771)<.0005
if (out/'source.npy').exists():
    assert np.allclose(baseline,np.load(out/'source.npy'),atol=1e-6,rtol=0)
action()
errors = 0
for frame in range(1,6):
    errors += inspect(frame)
    if 'render' in sys.argv:
        render(frame)
a = rig.animation_data.action
rig.animation_data_clear()
bpy.data.actions.remove(a)
for b in bones:
    b.rotation_quaternion = Quaternion()
scene.frame_set(1)
rest()
assert np.allclose(coords(body),baseline,atol=1e-6)
assert not errors,errors
print('PASS cleared action and restored A-pose')
