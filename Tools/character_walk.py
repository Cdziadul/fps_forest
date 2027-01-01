"""Build three editable actions on the clean 2.07 rig, in scratch only."""
from math import sin, cos, radians, tau, sqrt
from pathlib import Path
import bpy
from mathutils import Vector as V, Quaternion as Q

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.08'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = scene.objects['Woodsman']
bones = rig.pose.bones
assert not bpy.data.actions and len(bones)==52
scene.render.fps, scene.render.fps_base = 30, 1
scene.frame_start, scene.frame_end = 1, 32
rig.animation_data_create()
stride = 1.32
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
rest = {b.name:b.bone.matrix_local.to_quaternion() for b in bones}


def turn(name, delta):
    """Set armature-space rotation relative to bind, store local FK."""
    parent = bones[name].parent
    world[name] = delta
    local = world[parent.name].inverted() @ delta if parent else delta
    bones[name].rotation_quaternion = rest[name].inverted() @ local @ rest[name]


def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def curve(t, keys):
    # Cubic Hermite, derivatives in units per stride.
    for (u,a,da),(v,b,db) in zip(keys,keys[1:]):
        if t<=v:
            f = (t-u)/(v-u)
            return a+(b-a)*ease(f)+(v-u)*f*(1-f)*((1-f)*da-f*db)
    raise ValueError(t)


def boot(t,s):
    # Work in a moving reference frame. Roll over the back tread,
    # plant the sole, then raise the heel about the metatarsal joint.
    x = s*.066
    base = V((x,.340-stride*t,.107))
    if t<.125:
        a = radians(13*(1-ease(t/.125)))
        pivot = V((0,.068,.107))
        return base+Q(X,a)@pivot-pivot,a,a
    pivot = V((0,-.122,.062))
    roll = radians(-41)
    if t<=.59375:
        a = roll*ease((t-.375)/.21875)
        return base+Q(X,a)@pivot-pivot,a,0
    # Swing from the actual push-off ankle to the next heel strike.
    start = V((x,.340-stride*.59375,.107))+Q(X,roll)@pivot-pivot
    end = boot(0,s)[0]
    y = curve(t,[(.59375,start.y,-stride),(.735,-.285,1.85),(.875,.103,3.5),(1,end.y,-stride)])
    z = curve(t,[(.59375,start.z,0),(.66,.232,.30),(.72,.240,0),(.9,.161,-.24),(1,end.z,0)])
    a = radians(curve(t,[(.59375,-41,0),(.70,-44,0),(.875,1,200),(1,13,0)]))
    toe = a-roll*(1-ease((t-.59375)/.13))
    return V((x+s*.018*sin(tau*(t-.59375)/.8125)**2,y,z)),a,toe


def leg(side,s,t,hip,idle):
    ankle,a,toe = (V((s*.134,-.015,.107)),0,0) if idle else boot(t,s)
    thigh,shin = [bones[n+side].bone for n in ('Thigh','Shin')]
    axis = ankle-hip
    d = axis.length
    axis.normalize()
    pole = Y+s*.065*X
    along = (thigh.length**2-shin.length**2+d*d)/(2*d)
    assert along<thigh.length,(side,t,d,hip,ankle)
    knee = hip+along*axis+sqrt(thigh.length**2-along**2)*(pole-axis*pole.dot(axis)).normalized()
    for b,v in [(thigh,knee-hip),(shin,ankle-knee)]:
        turn(b.name,(b.tail_local-b.head_local).rotation_difference(v))
    turn('Foot'+side,Q(X,a))
    turn('Toe'+side,Q(X,toe))


def pose(t,idle):
    p = tau*t
    sway = .006*sin(p) if idle else .029*sin(p+.12)
    z = .892+.001*sin(p) if idle else .862-.016*cos(2*p-.45)
    center = V((sway,0,z))
    bones['Root'].location = Y*(0 if idle else stride*t)
    bones['Pelvis'].location = rest['Pelvis'].inverted()@(center-Z*.895)
    turn('Root',Q())
    pelvis = Q(Z,.012*cos(p) if idle else .088*cos(p))@Q(Y,sway*.86)
    turn('Pelvis',pelvis)
    twist = .008*cos(p) if idle else -.081*cos(p-.16)
    lean = -.019+.009*sin(p) if idle else -.058+.009*cos(2*p)
    turn('Spine',Q(X,lean*.6)@Q(Y,-sway*.5))
    chest = Q(Z,twist)@Q(X,lean)@Q(Y,-sway*.92)
    turn('Chest',chest)
    turn('Neck',Q(Z,twist*.5)@Q(X,lean*.65))
    turn('Head',Q(Z,twist*.25)@Q(X,-.017+.006*sin(p)))
    for s,side in [(-1,'.L'),(1,'.R')]:
        leg(side,s,(t+(0 if s==1 else .5))%1,center+pelvis@(s*.092*X),idle)
        turn('Clavicle'+side,chest)
        swing = .01*sin(p) if idle else -s*.266*cos(p-.18)
        arm = chest@Q(X,swing-.055)@Q(Y,s*radians(31))
        turn('UpperArm'+side,arm)
        fore = Q(X,.055+(.01 if idle else .058)*(-s*cos(p-.54)))@arm
        turn('Forearm'+side,fore)
        turn('Hand'+side,Q(X,-.07)@fore)
        for i,digit in enumerate(('Index','Middle','Ring','Little','Thumb')):
            q = world['Hand'+side]
            for j,angle in enumerate((13,22,10),1):
                q = q@Q((-.14*s,.98,.16),radians(s*angle*(.46 if i==4 else 1+i*.12)))
                turn(digit+str(j)+side,q)


world = {}
for name,count in [('Idle',120),('Walk',32)]:
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    slot = action.slots.new('OBJECT',rig.name)
    bag = action.layers.new('Pose').strips.new(type='KEYFRAME').channelbags.new(slot)
    samples = {}
    for i in range(count+1):
        pose(i/count,name=='Idle')
        for b in bones:
            for prop in ('rotation_quaternion','location'):
                if prop=='location' and b.name not in ('Root','Pelvis'):
                    continue
                for axis,value in enumerate(getattr(b,prop)):
                    samples.setdefault((b.path_from_id(prop),axis),[]).extend((i+1,value))
    for (path,axis),values in samples.items():
        fc = bag.fcurves.new(path,index=axis)
        fc.keyframe_points.add(count+1)
        fc.keyframe_points.foreach_set('co',values)
        fc.update()
        for key in fc.keyframe_points:
            key.interpolation = 'LINEAR'
    action.use_cyclic = name=='Idle'

rig.animation_data.action = action
rig.animation_data.action_slot = slot
for f in (1,33):
    scene.frame_set(f)
    if f==1:
        start = bones['Root'].head.copy()
travel = bones['Root'].head-start
print('Measured travel',travel,'seconds',32/scene.render.fps,flush=True)
assert (travel-stride*Y).length<1e-6
copy = action.copy()
copy.name = 'Walk_InPlace'
copy.use_fake_user = copy.use_cyclic = True
for fc in copy.layers[0].strips[0].channelbags[0].fcurves:
    if fc.data_path==bones['Root'].path_from_id('location'):
        for key in fc.keyframe_points:
            key.co.y = 0
        fc.update()
rig.animation_data_clear()
for b in bones:
    b.matrix_basis = Q().to_matrix().to_4x4()
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'),compress=True)
