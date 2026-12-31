"""Fit original workwear to the 2.03 rest mesh. All patterns in millimetres."""
from math import sin, cos, pi, exp, copysign
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.04'
out.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
assert len(scene.objects['Lumberjack'].data.vertices) == 25192
assert 'Jeans' not in scene.objects
collection = bpy.data.collections.new('Workwear')
scene.collection.children.link(collection)


def surface(name, dark, light=None, rough=.75):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*dark, 1)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*dark, 1)
    shader.inputs['Roughness'].default_value = rough
    if light:
        coord = nodes.new('ShaderNodeTexCoord')
        coord.location = (-970, 0)
        def noise(scale, y):
            n = nodes.new('ShaderNodeTexNoise')
            n.location = (-730, y)
            n.inputs['Scale'].default_value = scale
            n.inputs['Detail'].default_value = 4
            link(coord.outputs['Object'], n.inputs[0])
            return n.outputs['Fac']
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.location = (-450, 260)
        for e, pos, color in zip(ramp.color_ramp.elements, (.32, .69), (dark, light)):
            e.position, e.color = pos, (*color, 1)
        link(noise(19, 260), ramp.inputs[0])
        link(ramp.outputs[0], shader.inputs['Base Color'])
        if name == 'Oiled leather':
            # Broken flecks of lighter grain through the dark finish.
            mix = nodes.new('ShaderNodeMixRGB')
            mix.location = (-180, 420)
            mix.inputs[2].default_value = (.52,.29,.12,1)
            wear = nodes.new('ShaderNodeValToRGB')
            wear.location = (-460,620)
            wear.color_ramp.elements[0].position = .623
            wear.color_ramp.elements[1].position = .78
            link(noise(175,640),wear.inputs[0])
            link(wear.outputs[0],mix.inputs[0])
            link(ramp.outputs[0],mix.inputs[1])
            link(mix.outputs[0],shader.inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.location = (-370, -180)
        bump.inputs['Distance'].default_value = .00042
        bump.inputs['Strength'].default_value = .44
        link(noise(830, -180), bump.inputs['Height'])
        link(bump.outputs[0], shader.inputs['Normal'])
    return m


blue = surface('Washed indigo', (.023,.052,.097), (.044,.088,.148))
edge = surface('Denim facing', (.018,.041,.079), (.034,.068,.12))
thread = surface('Tobacco thread', (.41,.22,.078))
hide = surface('Oiled leather', (.054,.015,.006), (.24,.085,.029), .51)
trim = surface('Burnished leather', (.034,.009,.004), (.136,.044,.012), .48)
welt = surface('Worn welt', (.14,.055,.019), (.36,.18,.067))
sole = surface('Rubber', (.012,.009,.008), (.045,.034,.026))
brass = surface('Antique brass', (.39,.18,.047), rough=.33)
brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value = .76
cord = surface('Waxed lace', (.29,.131,.035), (.64,.37,.109))


def obj(name, data, mat):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    data.materials.append(mat)
    return o


def mesh(name, rows, mat, closed=True, caps=False, sub=0, thick=0, bevel=0):
    data = bpy.data.meshes.new(name)
    n = len(rows[0])
    faces = []
    for r in range(len(rows)-1):
        for i in range(n if closed else n-1):
            a, b = r*n+i, r*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if caps:
        faces.extend([tuple(reversed(range(n))), tuple(range(n*(len(rows)-1), n*len(rows)))])
    data.from_pydata([Vector(p)*.001 for row in rows for p in row], [], faces)
    data.update()
    o = obj(name, data, mat)
    for p in data.polygons:
        p.use_smooth = not caps or len(p.vertices)==4
    if sub:
        m = o.modifiers.new('Tailoring','SUBSURF')
        m.levels = m.render_levels = sub
    if thick:
        m = o.modifiers.new('Thickness','SOLIDIFY')
        m.thickness, m.offset = thick*.001, 0
    if bevel:
        m = o.modifiers.new('Edge','BEVEL')
        m.width, m.segments = bevel*.001, 3
    return o


def piping(name, paths, radius, mat):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth, c.bevel_resolution = radius*.001, 2
    c.use_fill_caps = True
    for path in paths:
        spline = c.splines.new('POLY')
        spline.points.add(len(path)-1)
        for v,p in zip(spline.points,path):
            v.co = (*[x*.001 for x in p],1)
    return obj(name, c, mat)


def tree(o):
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())


def project(bvh, p, direction, lift=0):
    pt, normal, _, _ = bvh.ray_cast(Vector(p)*.001, direction)
    assert pt is not None, p
    return pt*1000+normal*lift


# A continuous saddle joins the two leg panels. Sew the positive half first.
def seat(z, w, back, front):
    return [(w*sin(i*pi/24), (back+front-(front-back)*cos(i*pi/24))/2, z)
            for i in range(25)]


hips = [seat(*row) for row in [
    (1025,178,-119,138),(1019,179,-121,139),(988,187,-134,140),
    (956,194,-148,136),(925,197,-152,132),(892,198,-150,126),
    (855,197,-144,120),(829,196,-137,116)]]
for i,(x,y,z) in enumerate(hips[-1]):
    hips[-1][i] = (x,y+17*cos(i*pi/24)**11,z-25*cos(i*pi/24)**6)
hips[-1].extend((0,y,793) for y in [74,51,22,-8,-40,-72,-99])
# Centre, width and depth follow the slight bend at the knees.
pattern = [(782,98,95,-124,118),(746,100,96,-116,117),(690,104,95,-105,116),
           (610,109,89,-84,111),(530,114,78,-68,105),(488,116,77,-70,104),
           (447,118,78,-83,93),(382,121,80,-107,76),(331,124,78,-106,69),
           (270,127,75,-98,62),(210,131,74,-97,65),(162,134,73,-96,67),
           (149,134,73,-96,67)]


def leg(z,t,s):
    for a,b in zip(pattern,pattern[1:]):
        if b[0] <= z <= a[0]:
            f = (z-a[0])/(b[0]-a[0])
            x,w,back,front = [u+f*(v-u) for u,v in zip(a[1:],b[1:])]
            break
    c,h = cos(t),sin(t)
    drape = 1.7*sin(5*t+z*.009)+1.1*sin(9*t-z*.014+s)
    for height,slope,amp,width in [(728,28,4,13),(555,-24,5,11),(518,18,6,10),
                                   (471,-25,8,10),(441,20,6,9),(272,-22,5,11),
                                   (220,18,8,10),(188,-11,7,8)]:
        u = (z-height-slope*c-6*sin(3*t+s)-s*5)/width
        drape += amp*(exp(-u*u)-.65*exp(-(u-1.6)**2))*(.68+.32*sin(2*t+height))
    drape *= min(1,(782-z)/36,(z-149)/24)
    return (s*(x+(w+drape)*c), (back+front)/2+((front-back)/2+drape)*h,
            z+min(1,max(0,(211-z)/32))*(7*h+3*sin(3*t+s)))


angles = [(i-12)*pi/16 for i in range(32)]
levels = list(range(782,149,-6))+[149]
rows = [[leg(z,t,1) for t in angles] for z in reversed(levels)] + [hips[-1]]
jeans = mesh('Jeans',rows,blue)
# Continue the open waist rings above the saddle.
bm = bmesh.new()
bm.from_mesh(jeans.data)
bm.verts.ensure_lookup_table()
last = list(bm.verts)[-32:]
for row in reversed(hips[:-1]):
    new = [bm.verts.new(Vector(p)*.001) for p in row]
    for i in range(24):
        bm.faces.new((last[i],last[i+1],new[i+1],new[i]))
    last = new
bm.to_mesh(jeans.data)
bm.free()
for p in jeans.data.polygons:
    p.use_smooth = True
jeans.modifiers.new('Centre seam','MIRROR').merge_threshold = .00001
m = jeans.modifiers.new('Drape','SUBSURF')
m.levels = m.render_levels = 2
m = jeans.modifiers.new('Cloth','SOLIDIFY')
m.thickness, m.offset = .002, 0
# Vary the wrinkles independently while preserving the centre seam.
bpy.context.view_layer.objects.active = jeans
bpy.ops.object.modifier_apply(modifier='Centre seam')
# Match by position before changing the fold phase.
lookup = {tuple(round(x,5) for x in Vector((-p[0],p[1],p[2]))*.001): (z,t)
          for z in levels if z > 215 for t in angles for p in [leg(z,t,1)]}
for v in jeans.data.vertices:
    key = tuple(round(x,5) for x in v.co)
    if key in lookup:
        z,t = lookup[key]
        v.co = Vector(leg(z,t,-1))*.001
jeans.data.update()
cloth = tree(jeans)


def hip(t,z,lift=0):
    v = Vector((sin(t),-cos(t),0))
    return project(cloth, v*340+Vector((0,0,z)), -v, lift)


def panel(name, start, end, low, high, lift, material):
    grid = [[hip(t,low(t)+(high(t)-low(t))*j/12,lift)
             for t in [start+(end-start)*i/32 for i in range(33)]] for j in range(13)]
    mesh(name,grid,material,False,thick=2,bevel=.7)
    paths = [grid[1],grid[-2],[r[1] for r in grid],[r[-2] for r in grid]]
    piping(name+' stitch',[[p+Vector((p.x,p.y,0)).normalized()*1.12 for p in path]
                           for path in paths],.62,thread)


panel('Waistband',-pi,pi,lambda t:986,lambda t:1024,1.6,edge)
panel('Fly',pi-.19,pi+.04,lambda t:841+17*abs((t-pi)*5)**3,lambda t:986,1.6,blue)
button = hip(pi,1004,2)
mesh('Shank button', [[button+Vector((9*cos(t),y,9*sin(t))) for t in reversed(angles)]
                      for y in (0,5)], brass,caps=True,bevel=1.6)
for s in (-1,1):
    panel('Rear pocket',.12*s,.94*s,lambda t:810+54*abs(abs(t)-.53),
          lambda t:939+10*abs(t),2.5,edge)
    panel('Front pocket',1.58*s,2.59*s,lambda t:870+112*(abs(t)-1.58)**1.8,
          lambda t:986,2,blue)
    for t in (.27,1.43,2.73):
        panel('Belt loop',t*s-.049,t*s+.049,lambda t:971,lambda t:1024,5,edge)
    piping('Yoke',[[hip(s*i*.024,947+25*(i/65)**2,1) for i in range(66)]],1.6,edge)
    side = [project(cloth,(330*s,-11,z),(-s,0,0),.6) for z in range(163,986,4)]
    piping('Felled seam',[side],2.3,edge)
    piping('Outseam',[[p+Vector((1.9*s,dy,0)) for p in side] for dy in (-1,1)],.5,thread)
    cuff = [[leg(z,t,s) for t in angles[::s]] for z in (149,151,155,166,169,171)]
    mesh('Turned hem',cuff,edge,sub=2,thick=7,bevel=1)
    piping('Hem stitch',[[project(cloth,(134*s+150*cos(t),-12+150*sin(t),leg(162,t,s)[2]),
                                   (-cos(t),-sin(t),0),3.4) for t in [i*pi/48 for i in range(97)]]],.72,thread)


def signed(v):
    return copysign(abs(v)**.81,v)


def last(z,w,back,front):
    ring = []
    for i in range(64):
        t = i*pi/32
        h = signed(sin(t))
        ring.append((134+w*signed(cos(t))*(1+.13*h if z<100 else 1),
                     (front+back+(front-back)*h)/2,z))
    return ring


def boot(name,profile,mat,**kw):
    return mesh(name,[last(*r) for r in profile],mat,**kw)


outsole = boot('Outsole',[(8,64,-92,209),(17,65,-93,211),(23,64,-92,210)],sole,caps=True,bevel=2)
boot('Storm welt',[(22,64,-93,210),(29,64,-93,210),(32,62,-91,208)],welt,caps=True,bevel=1)
piping('Welt seam',[last(28,64,-93,210)+[last(28,64,-93,210)[0]]],.9,thread)
# Separate blocks leave a recessed waist and grooves across the contact patches.
for y,w in [(-73,30),(-49,44),(-25,47),(-1,49),(59,57),(83,59),(107,59),
            (131,57),(155,54),(179,44),(197,26)]:
    for sign in (-1,1):
        shape = [(2,-8),(w-3,-10),(w,5),(.53*w,10),(2,7)]
        mesh('Lug',[[(134+sign*x,y+dy,z) for x,dy in shape[::sign]]
                    for z in (0 if y<190 else 2,10)],sole,caps=True,bevel=1.5)
upper = boot('Upper',[(28,59,-88,204),(35,59,-89,205),(53,61,-88,204),
                       (70,60,-87,200),(82,57,-86,189),(89,56,-85,157),
                       (99,54,-84,113),(114,53,-82,83),(139,54,-80,60),
                       (161,55,-81,52),(177,56,-82,50),(205,55,-83,49)],
             hide,sub=2,thick=3)
boot('Padded collar',[(159,55,-80,52),(170,58,-83,53),(193,58,-84,53),
                      (203,56,-83,50)],trim,sub=2,thick=5)
leather = tree(upper)


def front(x,y,lift):
    return project(leather,(134+x,y,300),(0,0,-1),lift)


def instep(x,z,lift):
    return project(leather,(134+x,300,z),(0,-1,0),lift)


# Follow the curved toe box with paired stitching and a raised leather seam.
for y,r,mat in [(147,1.6,trim),(151,.63,thread),(143,.63,thread)]:
    arc = []
    for i in range(-32,33):
        t = i*pi/64
        arc.append(project(leather,(134+140*sin(t),y+6*cos(t),43+140*cos(t)),
                           (-sin(t),0,-cos(t)),r*.6))
    piping('Toe seam',[arc],r,mat)
for k in (-1,1):
    def quarter(y,z,lift):
        return project(leather,(134+150*k,y,z),(-k,0,0),lift)
    grid = [[quarter(-60+i*(74+.25*(z-34))/28,z,2.2) for i in range(29)]
            for z in range(34,151,4)]
    mesh('Quarter',grid,trim,False,thick=3,bevel=1)
    piping('Quarter stitch',[[r[-2]+Vector((k*1.9,0,0)) for r in grid]],.68,thread)
# Lace rows transition from the vamp to the shaft.
rows = [lambda x,h,y=y:front(x,y,h) for y in (131,114,98,84)]
rows += [lambda x,h,z=z:instep(x,z,h) for z in (119,132,145,158)]
mesh('Tongue',[[f(x,2) for x in range(-21,22,3)] for f in rows],trim,False,thick=2)
for k in (-1,1):
    mesh('Facing',[[f(k*x,3.5) for x in range(14,35,2)] for f in rows],hide,False,thick=3)
    piping('Facing stitch',[[f(k*31,5.2) for f in rows]],.68,thread)
    for f in rows[:-1]:
        center = f(k*22,5.6)
        normal = (f(k*22,6.6)-center).normalized()
        a = normal.cross(Vector((1,0,0))).normalized()
        b = normal.cross(a)
        piping('Eyelet',[[center+4*(a*sin(i*pi/10)+b*cos(i*pi/10)) for i in range(21)]],1.25,brass)
    paths = []
    for a,b in zip(rows,rows[1:]):
        path = []
        for i in range(17):
            u = i/16
            x = k*22*(1-2*u)
            h = 6+(1.6+2*k)*sin(pi*u)
            path.append(a(x,h).lerp(b(x,h),u))
        paths.append(path)
    piping('Cross lacing',paths,2,cord)

# Mirror footwear pieces about the shared root.
parts = list(collection.objects)
for o in parts[parts.index(outsole):]:
    o.modifiers.new('Pair','MIRROR').use_mirror_merge = False
for s,side in [(-1,'L'),(1,'R')]:
    for name,y in [('Heel',-49),('Forefoot',107)]:
        marker = bpy.data.objects.new(name+'.'+side,None)
        marker.empty_display_type = 'PLAIN_AXES'
        marker.empty_display_size = .018
        marker.location = (s*.156,y*.001,0)
        collection.objects.link(marker)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'),compress=True)
