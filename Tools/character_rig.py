"""Bind the original 2.05 cage. All construction coordinates are millimetres."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.07'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
body = scene.objects['Lumberjack']
assert len(body.data.vertices) == 25192 and not bpy.data.armatures
# Retain original objects (including Mirror settings) outside the scene.
patterns = bpy.data.collections.new('Unbound curve originals')
patterns.use_fake_user = True
bpy.ops.object.select_all(action='DESELECT')
for o in list(scene.objects):
    if o.type == 'CURVE':
        patterns.objects.link(o.copy())
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
data = bpy.data.armatures.new('Woodsman')
rig = bpy.data.objects.new('Woodsman',data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
rig.show_in_front = True
data.display_type = 'STICK'
bpy.ops.object.mode_set(mode='EDIT')


def bone(name, parent, start, end):
    b = data.edit_bones.new(name)
    b.head, b.tail = V(start)*.001, V(end)*.001
    if parent:
        b.parent = data.edit_bones[parent]


bone('Root',None,(0,0,0),(0,200,0))
bone('Pelvis','Root',(0,0,895),(0,0,1010))
bone('Spine','Pelvis',(0,0,1010),(0,0,1190))
bone('Chest','Spine',(0,0,1190),(0,0,1440))
bone('Neck','Chest',(0,0,1440),(0,0,1520))
bone('Head','Neck',(0,0,1520),(0,15,1750))
D = V((.638,.213,-.74)).normalized()
A = V((.765,0,.644)).cross(D).normalized()
W = D.cross(A)
wrist = V((554,46,949))
digits = ['Index','Middle','Ring','Little','Thumb']
# Recover actual ring centres from the 2.03 topology, including thumb opposition.
rings = {}
end = 1+max(v.index for v in body.data.vertices if v.co.x>.48)
first = end-14*(4*10+12)
offset = first
print('digit range',first,end,flush=True)
for i,name in enumerate(digits):
    n = 12 if i == 4 else 10
    for j in range(14):
        ids = range(offset,offset+n)
        center = sum((body.data.vertices[k].co for k in ids),V())*(1000/n)
        if j in (0,4,8,13):
            rings.setdefault(name,[]).append(center)
        offset += n
    assert (center-wrist).length < 195 and center.x>500
    rings[name][0] -= (rings[name][1]-rings[name][0])*.24

for sign,side in [(-1,'.L'),(1,'.R')]:
    def limb(name,parent,a,b):
        def reflect(p):
            return (sign*p[0],p[1],p[2])
        bone(name+side,parent,reflect(a),reflect(b))
    shoulder,elbow = (207,-4,1370),(391,-18,1148)
    limb('Clavicle','Chest',(28,0,1410),shoulder)
    limb('UpperArm','Clavicle'+side,shoulder,elbow)
    limb('Forearm','UpperArm'+side,elbow,wrist)
    limb('Hand','Forearm'+side,wrist,wrist+D*90)
    hip,knee,ankle = (92,0,895),(115,19,500),(134,-15,107)
    limb('Thigh','Pelvis',hip,knee)
    limb('Shin','Thigh'+side,knee,ankle)
    limb('Foot','Shin'+side,ankle,(134,107,45))
    limb('Toe','Foot'+side,(134,107,45),(134,191,42))
    for name,points in rings.items():
        parent = 'Hand'+side
        for j in range(3):
            part = name+str(j+1)
            limb(part,parent,points[j],points[j+1])
            parent = part+side
bpy.ops.object.mode_set(mode='OBJECT')


def smooth(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def chain(first,*links):
    result = {}
    remaining = 1
    for name,t in links:
        result[first] = remaining*(1-t)
        first,remaining = name,remaining*t
    result[first] = remaining
    return result


def weights(o,v):
    p = v.co*1000
    side = '.R' if p.x>=0 else '.L'
    p.x = abs(p.x)
    x,y,z = p
    if o == body and first <= v.index < offset:
        k = v.index-first
        i = min(4,k//140)
        j = (k-i*140)//(12 if i==4 else 10)
        name = digits[i]
        return chain('Hand'+side,(name+'1'+side,.68 if j==0 else 1),
                     (name+'2'+side,smooth((j-2)/4)),(name+'3'+side,smooth((j-7)/2)))
    if o.name == 'Nail plates':
        return {digits[v.index//81]+'3'+side:1}
    if z>1030 or x>360:
        trunk = chain('Pelvis',('Spine',smooth((z-1030)/120)),
                      ('Chest',smooth((z-1160)/110)),('Neck',smooth((z-1420)/75)),
                      ('Head',smooth((z-1495)/26)))
        reach = (x-391)*.64+(1148-z)*.77
        # Spread compression across both sides of the armpit. Widen the
        # transition with distance from the pivot, including the seam allowance.
        radius = 150+min(105,max(0,1320-z)*.46)
        arm = smooth((x-125)/radius)*smooth((x-195)/80+(z-1090)/105)
        if not arm:
            return trunk
        hand = smooth(((p-wrist).dot(D)+36)/64)
        limb_weights = chain('Clavicle'+side,('UpperArm'+side,smooth((x-105)/90)),
                             ('Forearm'+side,smooth((reach+66)/132)),('Hand'+side,hand))
        return {**{k:w*(1-arm) for k,w in trunk.items()},
                **{k:w*arm for k,w in limb_weights.items()}}
    hip = smooth((984-z)/185)*smooth(x/65+max(0,796-z)/75)
    return chain('Pelvis',('Thigh'+side,hip),('Shin'+side,smooth((590-z)/180)),
                 ('Foot'+side,smooth((202-z)/104)),('Toe'+side,smooth((y-80)/58)))


for o in list(scene.objects):
    if o.type == 'EMPTY':
        world = o.matrix_world.copy()
        o.parent, o.parent_type = rig,'BONE'
        o.parent_bone = ('Toe' if o.name.startswith('Forefoot') else 'Foot')+o.name[-2:]
        o.matrix_world = world
    if o.type != 'MESH':
        continue
    assert o.matrix_world.is_identity
    o.parent = rig
    groups = {}
    def group(name):
        if name not in groups:
            groups[name] = o.vertex_groups.new(name=name)
            if name.endswith(('.L','.R')) and any(m.type=='MIRROR' for m in o.modifiers):
                group(name[:-1]+('L' if name.endswith('R') else 'R'))
        return groups[name]
    if o.name in ('Eyes','Lids','Ears','Hair brows and whiskers'):
        group('Head').add(list(range(len(o.data.vertices))),1,'REPLACE')
    else:
        for v in o.data.vertices:
            influences = sorted(weights(o,v).items(),key=lambda pair: -pair[1])[:4]
            total = sum(w for name,w in influences)
            for name,w in influences:
                if w>0:
                    group(name).add([v.index],w/total,'REPLACE')
    o.modifiers.new('Skeleton','ARMATURE').object = rig

bpy.context.view_layer.update()
m = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
xyz = np.empty(len(m.vertices)*3,dtype=np.float32)
m.vertices.foreach_get('co',xyz)
np.save(out/'rest.npy',xyz.reshape(-1,3))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'))
