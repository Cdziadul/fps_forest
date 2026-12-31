"""Original flannel pattern in mm, built on the saved 2.04 source."""
from math import pi, sin, cos, exp
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.05'
out.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
assert 'Jeans' in scene.objects and 'Flannel' not in bpy.data.collections
group = bpy.data.collections.new('Flannel')
scene.collection.children.link(group)


def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color,1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Roughness'].default_value = .52
    return m


thread = material('Madder thread', (.116,.021,.012))
horn = material('Dark horn', (.028,.013,.008))
cloth = material('Brush cotton - 72 mm repeat', (.24,.026,.017))
nodes, link = cloth.node_tree.nodes, cloth.node_tree.links.new
bs = nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value = .87
bs.inputs['Sheen Weight'].default_value = .16


def node(kind,x,y):
    n = nodes.new('ShaderNode'+kind)
    n.location = (x,y)
    return n


coord = node('TexCoord',-1280,200)
xy = node('SeparateXYZ',-1050,300)
link(coord.outputs['UV'],xy.inputs[0])
mix = node('MixRGB',-360,320)
mix.inputs[0].default_value = .5
red, coal, wine, gold = (.31,.028,.016,1),(.009,.011,.012,1),(.105,.009,.008,1),(.52,.28,.105,1)
for i in range(2):
    y = 530-320*i
    fract = node('Math',-850,y)
    fract.operation = 'FRACT'
    link(xy.outputs[i],fract.inputs[0])
    ramp = node('ValToRGB',-670,y)
    link(fract.outputs[0],ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].color = cr.elements[1].color = red
    for pos,c in [(6,wine),(8,coal),(11,red),(15,wine),(18,coal),(28,wine),
                  (30,coal),(40,wine),(43,red),(47,coal),(50,wine),(52,red),
                  (60,wine),(61,gold),(62,wine),(63,red)]:
        cr.elements.new(pos/72).color = c
    link(ramp.outputs[0],mix.inputs[i+1])
grain = node('TexNoise',-780,-170)
grain.inputs['Scale'].default_value = 1050
link(coord.outputs['Object'],grain.inputs[0])
bump = node('Bump',-300,-160)
bump.inputs['Distance'].default_value = .00032
bump.inputs['Strength'].default_value = .44
link(grain.outputs['Fac'],bump.inputs['Height'])
link(bump.outputs[0],bs.inputs['Normal'])
link(mix.outputs[0],bs.inputs['Base Color'])


def lengths(points):
    result = [0]
    for a,b in zip(points,points[1:]):
        result.append(result[-1]+(b-a).length)
    return result


def panel(name,rows,thick=2,sub=1,mat=cloth,bias=False,flip=False,uv=None):
    rows = [[Vector(p) for p in r] for r in rows]
    w,h = len(rows[0]),len(rows)
    # Lay out grain along the centre strip and measure cross-grain on the surface.
    if uv is None:
        v = lengths([r[w//2] for r in rows])
        uv = []
        for j,row in enumerate(rows):
            u = lengths(row)
            uv.append([(a-u[w//2],v[j]) for a in u])
    faces = []
    for j in range(h-1):
        for i in range(w-1):
            a = j*w+i
            face = (a,a+1,a+1+w,a+w)
            faces.append(face[::-1] if flip else face)
    m = bpy.data.meshes.new(name)
    m.from_pydata([p*.001 for r in rows for p in r],[],faces)
    layer = m.uv_layers.new(name='Grain')
    for loop in m.loops:
        j,i = divmod(loop.vertex_index,w)
        u,v = uv[j][i]
        if bias:
            u,v = (u-v)*.707107,(u+v)*.707107
        layer.data[loop.index].uv = (u/72,v/72)
    for f in m.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name,m)
    group.objects.link(o)
    m.materials.append(mat)
    if sub:
        mod = o.modifiers.new('Drape','SUBSURF')
        mod.levels = mod.render_levels = sub
        mod.uv_smooth = 'NONE'
    if thick:
        mod = o.modifiers.new('Fold thickness','SOLIDIFY')
        mod.thickness = thick*.001
        mod.offset = 0
    return o


def seam(name,path,radius=.66,mat=thread):
    c = bpy.data.curves.new(name,'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = radius*.001
    c.bevel_resolution = 2
    line = c.splines.new('POLY')
    line.points.add(len(path)-1)
    for p,co in zip(line.points,path):
        p.co = (*[x*.001 for x in co],1)
    o = bpy.data.objects.new(name,c)
    group.objects.link(o)
    c.materials.append(mat)


def g(a):
    return exp(-a*a)


# Front and back cut from the same side profile. Long tails and a raised side vent.
profile = [(902,217,-173,163),(905,217,-173,163),(915,216,-172,163),
           (958,211,-164,164),(998,205,-153,161),(1020,201,-143,158),
           (1040,194,-132,151),(1060,195,-132,154),(1080,186,-125,144),
           (1120,184,-122,145),(1190,198,-132,147),(1240,210,-139,151),
           (1290,218,-144,158),(1340,228,-145,160),(1380,231,-137,148),
           (1410,232,-124,128),(1440,229,-109,112),(1460,207,-100,99),
           (1480,158,-94,92),(1498,110,-89,90),(1505,84,-85,87)]
# Extra rows let the diagonal waist creases travel across the cloth.
dense = []
for a,b in zip(profile,profile[1:]):
    count = 1 if not 915 <= a[0] < 1190 else round((b[0]-a[0])/7)
    dense.extend(tuple(x+(y-x)*j/count for x,y in zip(a,b)) for j in range(count))
profile = dense+[profile[-1]]
bodies = []
for s,name in [(1,'Shirt front'),(-1,'Shirt back')]:
    rows,uv = [],[]
    for z,w,back,front in profile:
        row = []
        for i in range(-48,49):
            t = i*pi/96
            x = w*sin(t)
            h = z+34*sin(t)**4*g((z-900)/68)+4*sin(t)**2*g((z-1480)/55)
            ease = (4*sin(13*t+.009*z+s)+2*sin(21*t-.014*z))*g((z-1060)/155)
            for base,tilt,amp in [(991,.29,6),(1033,-.22,8),(1086,.24,6),(1140,-.34,4)]:
                delta = z-base-tilt*x-11*sin(4*t+s)
                ease += 1.32*amp*(g(delta/15)-.72*g((delta-17)/12))*min(1,abs(t)*2.8)**2
            h += 5*cos(t)*sin(t*5+s+.014*z)*g((z-1050)/150)
            y = (front+back)/2+s*cos(t)*((front-back)/2+ease)
            row.append(Vector((x,y,h)))
        rows.append(row)
        dist = lengths(row)
        # Keep horizontal yarns aligned across folds. Split at both side seams.
        uv.append([(a-dist[48],z-900) for a in dist])
    bodies.append(panel(name,rows,2.6,2,flip=s==1,uv=uv))
    seam('Shirttail',rows[1],1.65)

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
shell = [BVHTree.FromObject(o,dg) for o in bodies]


def fit(x,z,lift=2,s=1):
    p,n,_,_ = shell[int(s<0)].ray_cast((x*.001,s*.4,z*.001),(0,-s,0))
    assert p is not None,(x,z)
    return p*1000+n*lift


def button(p,r=7):
    angles = [i*pi/16 for i in range(33)]
    panel('Horn button',[[p+Vector((r*k*sin(t),y,r*k*cos(t))) for t in angles]
                         for k,y in [(.05,0),(.94,0),(1,1),(1,3),(.89,4),(.75,4),(.69,2.6),(.01,2.6)]],
          0,1,horn)
    for dx in (-1,1):
        seam('Cross stitch',[p+Vector((dx*i,3.1,i)) for i in (-1.6,1.6)],.52)


strip = [[fit(x,z,2.1) for x in (-17,-15,-10,0,10,15,17)] for z in range(906,1478,4)]
panel('Button stand',strip,3,flip=True)
for i in (1,-2):
    seam('Placket stitch',[row[i]+Vector((0,1.5,0)) for row in strip])
for z in range(961,1460,82):
    button(fit(0,z,3.4))

for s in (-1,1):
    for flap in (False,True):
        grid = []
        for j in range(17):
            row = []
            for i in range(-12,13):
                x = 96*s+i*4.5
                point = 12*abs(i/12)
                low,high = (1328+point,1366) if flap else (1230+point,1352)
                row.append(fit(x,low+(high-low)*j/16,5.6 if flap else 2.6))
            grid.append(row)
        panel('Pocket flap' if flap else 'Patch pocket',grid,3,1,bias=True,flip=True)
        seam('Pocket stitch',[p+Vector((0,1.55,0)) for p in
             [r[1] for r in reversed(grid)]+grid[1][2:-2]+[r[-2] for r in grid]])
    button(fit(s*96,1341,7),6)


# Folded collar. Each leaf opens out from the neck band to a long front point.
for s in (-1,1):
    rows = []
    for j in range(13):
        f = j/12
        row = []
        for i in range(41):
            a = i/40
            t = pi*(.048+.952*a)
            tip = g(a/.123)
            r = 87+f*(39+13*tip)
            row.append((s*(r*sin(t)+38*f*tip), (88+f*(36+26*tip))*cos(t),
                        1531-12*cos(t)-f*(31+67*tip+9*cos(t))))
        rows.append(row)
    panel('Collar leaf',rows,4,2,bias=True,flip=s==1)
    seam('Collar edge',rows[-1],2)
    band = [[(s*r*sin(t),r*cos(t),z-9*cos(t)) for t in
             [pi*(.013+.987*i/40) for i in range(41)]]
            for r,z in [(92,1503),(89,1509),(86,1528),(87,1531)]]
    panel('Neck band',band,4,flip=s<0)
    path = []
    for x in range(99,206,3):
        p = shell[0].ray_cast((s*x*.001,.012,1.6),(0,0,-1))[0]
        if p:
            path.append(p*1000)
    seam('Felled shoulder',path,2.5)
    seam('Shoulder stitch',[p+Vector((0,0,2.35)) for p in path])

# Sleeves around the upper arm, with the lengthwise join underneath.
for s,side in [(-1,'L'),(1,'R')]:
    def ring(x,y,z,w,d,tilt,phase=0):
        row = []
        for i in range(65):
            t = (i/32-.5)*pi
            ripple = 2*sin(6*t+phase)+1.6*sin(9*t-phase+s)+1.2*cos(4*t+s)
            along = (3*sin(3*t+s)+2*sin(5*t+phase))
            row.append(Vector((s*(x+(w+ripple)*sin(t)*cos(tilt)+along*sin(tilt)),
                               y+(d+ripple)*cos(t),
                               z+(w+ripple)*sin(t)*sin(tilt)-along*cos(tilt))))
        return row

    sleeve = [ring(*args) for args in [
        (176,-2,1356,91,90,1.47),(201,-4,1361,99,97,1.36),
        (224,-4,1355,105,100,1.23),(251,-6,1335,99,98,1.06),
        (276,-8,1305,89,91,.88),(284,-10,1282,78,81,.74,1),
        (296,-10,1273,86,90,.72,2),(307,-11,1260,85,85,.70,2),
        (311,-12,1246,73,78,.67,1),(325,-13,1236,83,84,.75,3),
        (335,-14,1224,79,81,.76,4),(341,-15,1210,69,73,.64,2),
        (353,-17,1201,76,80,.76,4),(365,-18,1180,65,70,.70,3),
        (382,-19,1160,59,64,.70,2)]]
    panel('Sleeve.'+side,sleeve,2.6,2,flip=s<0)
    seam('Sleeve seam',sleeve[3],2.2)
    seam('Underarm',[r[0] for r in sleeve[3:]],1.6)
    # Two rounded turnbacks stacked over the gathered cloth.
    for j,profile in enumerate([
        [(-24,67),(-30,72),(-30,77),(-26,81),(-19,82),(7,76),(15,72),(16,64)],
        [(-14,72),(-17,80),(-13,84),(-7,85),(8,81),(23,76),(29,73),
         (31,68),(30,61),(26,56),(21,56),(16,62)]]):
        roll = [ring(370+.644*a,-18,1174-.765*a,r,r+4,.70+.035*s*j,2+j)
                for a,r in profile]
        # The roll is folded from one strip. Carry the outer circumference
        # around the fold instead of shearing the yarns toward the underside.
        span = lengths(roll[4])
        depth = lengths([r[32] for r in roll])
        grain = [[(u-span[32],v) for u in span] for v in depth]
        panel('Turnback '+str(j+1)+'.'+side,roll,2,2,bias=True,flip=s<0,uv=grain)
        seam('Cuff stitch',roll[4+j],1.1)

# Cut the concealed allowances inside the shoulders. Refine once before
# trimming so the overlapping cloth still covers the full armhole.
bpy.context.view_layer.update()
skin = BVHTree.FromObject(scene.objects['Lumberjack'],dg)
for o in bodies+[group.objects['Sleeve.'+side] for side in 'LR']:
    bpy.context.view_layer.objects.active = o
    o.modifiers['Drape'].levels = 1
    bpy.ops.object.modifier_apply(modifier='Drape')
    bm = bmesh.new()
    bm.from_mesh(o.data)
    remove = []
    for v in bm.verts:
        if abs(v.co.x) < .135 or v.co.z < 1.20:
            continue
        point,normal,_,distance = skin.find_nearest(v.co)
        if (v.co-point).dot(normal)<.004:
            remove.append(v)
    print(o.name,'armhole trim',len(remove))
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    mod = o.modifiers.new('Drape','SUBSURF')
    mod.levels = mod.render_levels = 1
    mod.uv_smooth = 'NONE'
    o.modifiers.move(1,0)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'),compress=True)
