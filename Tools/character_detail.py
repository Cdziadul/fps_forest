"""2.03 original anatomy. Run on the untouched 2.02 cage. Dimensions in mm."""
from math import sin, cos, pi, exp, sqrt
from pathlib import Path
from random import Random
import bpy
import bmesh
from mathutils import Vector

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.03'
out.mkdir(exist_ok=True, parents=True)
body = bpy.data.objects['Lumberjack']
body.modifiers["Symmetry"].merge_threshold = .000001
old = body.data
assert len(old.vertices)==1153
rng = Random(803)
V = [v.co*1000 for v in old.vertices]
F = [tuple(p.vertices) for p in old.polygons
     if all((i<212 or 382<=i<1057) for i in p.vertices)]
# 17 trunk rings minus nine omitted underarm points. Arm starts at 785.
assert abs(V[224].z-1530)<.01 and abs(V[382].z-817)<.01
skin = Vector((.47,.204,.122))
C = [skin]*len(V)

def add(p, color=skin):
    V.append(Vector(p))
    C.append(color)
    return len(V)-1

def join(a,b,closed=True):
    assert len(a)==len(b)
    for i in range(len(a) if closed else len(a)-1):
        j = (i+1)%len(a)
        F.append((a[i],a[j],b[j],b[i]))

def g(x):
    return exp(-x*x)

def mesh(name, verts, faces, colors):
    m = bpy.data.meshes.new(name)
    m.from_pydata([v*.001 for v in verts],[],faces)
    if name == "Rest anatomy":
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(m)
        bm.free()
    a = m.color_attributes.new('Pigment','FLOAT_COLOR','POINT')
    a.data.foreach_set('color',[c for rgb in colors for c in (*rgb,1)])
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    return m

def material(name,rough,texture=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = rough
    pigment = n.new('ShaderNodeVertexColor')
    pigment.layer_name = 'Pigment'
    pigment.location = (-790,350)
    color = pigment.outputs[0]
    if texture:
        coord = n.new('ShaderNodeTexCoord')
        coord.location = (-1300,-100)
        for i,(scale,low,high) in enumerate([(98,.55,1.36),(1380,.64,1.25)]):
            noise = n.new('ShaderNodeTexNoise')
            noise.location = (-1030,-i*380)
            noise.inputs['Scale'].default_value = scale
            link(coord.outputs['Object'],noise.inputs['Vector'])
            mix = n.new('ShaderNodeMixRGB')
            mix.location = (-530+i*230,320)
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1
            def remap(lo,hi,y):
                r = n.new('ShaderNodeMapRange')
                r.location = (-760,y)
                r.inputs[3].default_value = lo
                r.inputs[4].default_value = hi
                link(noise.outputs[0],r.inputs[0])
                return r.outputs[0]
            link(remap(low,high,40-i*270),mix.inputs[2])
            link(color,mix.inputs[1])
            color = mix.outputs[0]
            if not i:
                link(remap(.29,.82,-520),bs.inputs['Roughness'])
        bump = n.new('ShaderNodeBump')
        bump.location = (-310,-300)
        bump.inputs['Distance'].default_value = .00014
        bump.inputs['Strength'].default_value = .45
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    link(color,bs.inputs['Base Color'])
    return mat

# Separate bilateral details share the body's origin and symmetry plane.
def detail(name,mat,sub=0):
    m = mesh(name,V,F,C)
    obj = bpy.data.objects.new(name,m)
    bpy.context.scene.collection.objects.link(obj)
    m.materials.append(mat)
    obj.modifiers.new('Symmetry','MIRROR')
    if sub:
        obj.modifiers.new('Finish','SUBSURF').levels = sub
    V.clear()
    F.clear()
    C.clear()

# Wrist and metacarpals. Local axes run distally, toward thumb, and dorsally.
D = Vector((.638,.213,-.74)).normalized()
W = Vector((.765,0,.644))
A = W.cross(D).normalized()
W = D.cross(A)
base = Vector((554,46,949))
def palm(u,v,w):
    return base+D*u+A*v+W*w

assert abs(V[1047].x-554)<.01
# Brachioradialis, ulnar ridge and distal wrist landmarks
for j in range(10,17):
    for k in range(16):
        a = (k-6)*pi/8
        idx = 785+16*j+k
        n = W*sin(a)+A*cos(a)
        V[idx] += n*(4*g((j-12)/2)*cos(3*a-.35*j)+3*g((j-15)/.85)*cos(2*a))
        C[idx] = skin*(1-.085*g((j-15)/.9)*sin(a))

last = list(range(1049,1057))+list(range(1041,1049))

rings = []
for u,l,h,t in [(12,34,22,17),(27,40,22,20),(46,43,21,21),
                (62,44,19,20),(78,44,17,17),(91,44,15,14)]:
    ring = []
    for i in range(16):
        if i<=4 or 8<=i<=12:
            v = (1-i/2 if i<=4 else i/2-5)*l
            w = h if i<=4 else -t
            w *= 1-.3*(v/l)**2
            w += 3*g((v-14)/20) if i<=4 else -6*g((v-24)/17)*g((u-39)/30)
        else:
            s = 1 if i>12 else -1
            a = (i-14 if i>12 else 6-i)*pi/4
            v = s*(l+3*cos(a))
            w = .71*h*sin(a)
        ring.append(add(palm(u-max(0,-v/44)**2*13*(u/91)**3,v,w)))
    for i in range(16):
        if i>=12 and u in (46,62):
            continue
        j = (i+1)%16
        F.append((last[i],last[j],ring[j],ring[i]))
    last = ring
    rings.append(ring)

# Four independent openings share web edges. Opposed thumb exits a lateral window.
cuts = [[last[0],last[15],last[14],last[13],last[12]]]
for i in range(1,4):
    a,b = last[i],last[12-i]
    cuts.append([a]+[add(V[a].lerp(V[b],k/4)-D*3*sin(pi*k/4)) for k in (1,2,3)]+[b])
cuts.append(last[4:9])
nails = []
for i,(v,length,radius,splay,curl) in enumerate([
        (33,77,10,.065,14),(11,84,10.3,.012,19),(-11,79,9.7,-.04,24),
        (-33,64,8.5,-.12,24),(0,64,12,0,0)]):
    if i==4:
        loop = rings[1][12:]+[rings[1][0],rings[2][0],rings[3][0]]+rings[3][15:11:-1]+[rings[2][12]]
        def center(f):
            return palm(42+53*f,55+36*f-12*f*f,-5-34*f+10*f*f)
        axis = (center(.8)-center(.2)).normalized()
        # Align ring order from proximal volar edge toward dorsal surface.
        e = (W*.94+D*.34).normalized()
        e = (e-axis*axis.dot(e)).normalized()
        side = axis.cross(e)
        if side.dot(D)>0:
            side.negate()
        start = -pi/3
    else:
        loop = cuts[i]+cuts[i+1][::-1]
        def center(f):
            return palm(91-[1,0,3,10][i]+length*f,v+length*f*splay,1-curl*f*f)
        e,side,start = W,A,pi*.4
    for f,scale in [(.09,1),(.24,.94),(.40,.95),(.44,1.01),(.46,.97),(.48,1),(.51,.92),
                    (.63,.82),(.70,.86),(.76,.83),(.88,.80),(.95,.71),(.99,.45),(1,.22)]:
        new = []
        for k in range(len(loop)):
            a = start+(1 if i==4 else -1)*2*pi*k/len(loop)
            r = radius*scale
            knuckle = g((f-.46)/.06)+.7*g((f-.71)/.05)
            new.append(add(center(f)+side*r*cos(a)+e*(r*1.03*sin(a)+max(0,sin(a))*knuckle*(.55 if f==.46 else 1.65)),
                           skin.lerp(Vector((.49,.14,.10)),.57*knuckle+.25*f)))
        join(loop,new)
        loop = new
    F.append(tuple(loop))
    nail_center = .837 if i==4 else .875
    nails.append((center(nail_center),center(nail_center+.10)-center(nail_center-.10),e,side,radius))

# Sculpt the face as a height field on the forward half of the cranial rings.
# Height, breadth radius, nape, facial plane
profile = [(1504,72,-70,72),(1517,65,-67,74),(1530,62,-65,81),(1536,61,-65,96),(1542,61,-65,116),
 (1549,61,-68,126),(1559,63,-72,128),(1571,68,-76,123),
 (1584,70,-81,125),(1603,72,-85,120),(1622,76,-86,117),
 (1640,76,-86,116),(1655,75,-85,120),(1675,76,-82,118),
 (1698,76,-77,114),(1720,72,-69,104),(1743,61,-55,88),
 (1760,43,-35,68),(1769,21,-7,40),(1771,0,17,17)]

def section(z):
    j = next(i for i in range(1,len(profile)) if profile[i][0]>=z)
    a,b,c,d = [profile[max(0,min(len(profile)-1,i))] for i in range(j-2,j+2)]
    t = (z-b[0])/(c[0]-b[0])
    return [b[k]+(c[k]-b[k])*t*t*(3-2*t)+(c[0]-b[0])*t*(1-t)*(
        (1-t)*(c[k]-a[k])/(c[0]-a[0])-t*(d[k]-b[k])/(d[0]-b[0])) for k in (1,2,3)]

def lens(x,z):
    return 115.5-.29*(x-32)-.025*(x-32)**2-.031*(z-1640)**2

def face(x,z):
    w,b,f = section(z)
    y = (b+f+(f-b)*sqrt(max(0,1-(x/w)**2)))/2
    def spot(a,h,s,t):
        return g((x-a)/s)*g((z-h)/t)
    # Zygoma, temple, jaw and orbital rim
    y += 10*spot(47,1620,23,17)+6*spot(48,1570,20,22)-4*spot(59,1646,13,18)
    y += 7*spot(32,1654,25,7)-8*spot(32,1640,19,10)+3*spot(31,1630,17,4)
    y -= 1.4*spot(32,1627+.013*(x-32)**2,16,1.6)
    # Nose bridge, tip, alae and nostrils
    y += 16*spot(0,1628,11,23)+21*spot(0,1614,10,9)+13*spot(13,1610,6,6)
    y += 8*spot(0,1606,4,4)
    nostril = spot(9,1606+.22*(x-9),4,1.9)
    y -= 5*nostril
    fold = spot(21+.48*(1606-z),1593,2,17)
    y += 3*spot(13,1595,17,14)-2.6*fold+1.4*spot(4,1597,2,6)
    # Cupid's bow, lower lip and chin
    line = 1584-.004*x*x+1.1*g((x-6)/4)
    lip = g((z-line)/4.6)*g((x/25)**3)
    slit = g((z-line)/1.05)*g((x/27)**4)
    y += 5*lip-3*slit+1.6*spot(0,1580,18,3)-2*spot(0,1575,16,3)-3*spot(26,1581,4,4)
    y -= 1.2*spot(0,1559,4,6)
    crease = spot(5+.21*(z-1658),1661,1.25,8)
    for h in (1672,1679,1686):
        crease += .53*spot(20,h+1.1*sin(x/7+h)+.003*x*x,23,1)
    for slope in (-.48,-.23,.12):
        crease += .65*spot(53,1640+slope*(x-46),6,.85)
    y -= .85*crease
    col = skin.lerp(Vector((.58,.145,.092)),.42*spot(43,1617,18,15)+.45*spot(0,1613,17,12))
    col *= 1-.21*crease-.15*fold-.29*spot(32,1636,18,10)
    col = col.lerp(Vector((.46,.095,.077)),lip)
    col *= (1-.96*nostril)*(1-.93*slit)
    # Seat the tear line against the orbital rim and feather the canthi.
    u = abs(x-32)/14.8
    if u<1.55 and abs(z-1640)<14:
        blend = min(1,(1.55-u)*1.9)*g(((z-1640)/9)**4)
        y += (lens(x,z)-1.3+1.65*u**4/(1+u**6)-y)*blend
    return y,col


def hairline(a):
    return 1704+14*g((a-.66)/.26)-64*g((a-1.32)/.21)-128/(1+exp(-12*(a-1.61)))

def scalp(a,z):
    w,b,f = section(z)
    x,y = w*sin(a),(b+f+(f-b)*cos(a))/2
    col = skin
    if a<1.45:
        t = min(1,(1.45-a)/.32)
        fy,fc = face(x,z)
        y += t*(fy-y)
        col = skin.lerp(fc,t)
    # Keep the neck cross-section stable as the chin projects forward.
    t = min(1,max(0,(z-1530)/3))
    t *= min(1,max(0,(1580-z)/30))
    y -= t*(f-81)*.5*(1+cos(a))*(1-max(0,cos(a))**3)
    return Vector((x,y,z)),col

def beard(x,z):
    edge = 1591-5*sin(x/14)+25*g((x-67)/14)+13*g((x-11)/14)
    return min(1,max(0,(edge-z)/6))*min(1,max(0,(z-1537-11*(x/70)**2)/11))*(
        1-g((x/31)**6)*g(((z-1583)/6)**4))*(1-.6*g((x/14)**4)*g((z-1571)/6))

last = list(range(211,198,-1))
angles = [i*pi/240 for i in range(81)]+[pi/3+i*pi/60 for i in range(1,41)]
eye = []
for z in [1512,1518,1524,1530,1533,1536,1539]+list(range(1542,1706))+list(range(1707,1771,3))+[1770.7]:
    ring = []
    for a in angles:
        p,col = scalp(a,z)
        x = p.x
        if a<1.38:
            col = col.lerp(Vector((.083,.051,.036)),.76*beard(x,z))
        if z>hairline(a):
            col = Vector((.056,.033,.022))
        ring.append(add(p,col))
        if z==1640 and 29<x<35:
            eye.append(ring[-1])
    if z==1512:
        for i in range(12):
            start,end = (20*i,20*i+20) if i<4 else (80+5*(i-4),85+5*(i-4))
            mid = (start+end)//2
            for k in range(start,end):
                F.append((last[i+(k>=mid)],ring[k],ring[k+1]))
            F.append((last[i],ring[mid],last[i+1]))
    else:
        join(last,ring,False)
    last = ring
top = add((0,17,1771),(.055,.03,.02))
for i in range(len(last)-1):
    F.append((last[i],last[i+1],top))

groups = {group.name:[v.index for v in old.vertices if any(g.group==group.index for g in v.groups)]
          for group in body.vertex_groups}
groups['EyeLine'] = eye
ids = sorted(set(i for face_ids in F for i in face_ids))
mapping = {v:i for i,v in enumerate(ids)}
body.vertex_groups.clear()
body.data = mesh('Rest anatomy',[V[i] for i in ids],
                 [tuple(mapping[i] for i in tri) for tri in F],[C[i] for i in ids])
for name,indices in groups.items():
    body.vertex_groups.new(name=name).add([mapping[i] for i in indices],1,'REPLACE')
dermis = material('Weathered skin',.49,True)
body.data.materials.append(dermis)
V,F,C = [],[],[]

for center,axis,e,side,r in nails:
    for k in range(9):
        u = k/4-1
        row = []
        for j in range(9):
            v = j/4-1
            row.append(add(center+axis*(.39*u*(1-.19*v**4))+side*(v*r*.55*(1-.14*u**4))
                           +e*r*(.825-.237*v*v-.07*u-.092*u**4),
                           (.58,.265,.173) if k<7 else (.74,.486,.339)))
        if k:
            join(last,row,False)
        last = row
detail('Nail plates',material('Horn',.35),1)

# Auricle, rolled helix, antihelix and concha
for i in range(25):
    r = .01+.99*i/24
    ring = []
    for j in range(48):
        a = j*pi/24
        z = 1621+32*r*sin(a)
        y = 22+19*r*cos(a)*(1+.22*sin(a))-.19*(z-1621)
        x = 75+7*r+6*g((r-.84)/.105)+4*g((r-.49)/.12)-4*r*cos(a)-14*r**18
        ring.append(add((x,y,z),skin*(.6+.4*r)))
    if i:
        join(last,ring)
    else:
        F.append(tuple(ring))
    last = ring
F.append(tuple(last))
detail('Ears',dermis,1)

def aperture(u):
    return 1640-.65*u, max(0,1-u*u)**.91

def cornea(x,z):
    return lens(x,z)

for i in range(81):
    u = (i-40)/40
    x = 32+14.8*u
    h,t = aperture(u)
    row = []
    for j in range(37):
        z = h+(.233*j-3.75)*t
        r = sqrt((x-32)**2+(z-1640.3)**2)
        color = Vector((.62,.52,.44))*(.94-.35*u*u)
        if r<5.95:
            color = Vector((.105,.155,.14))*rng.uniform(.68,1.18)*(.24 if r>5.22 else 1)
        if r<2.35:
            color = Vector((.004,.002,.002))
        row.append(add((x,cornea(x,z),z),color*(1-.52*(j/36)**3)))
    if i:
        join(last,row,False)
    last = row
detail('Eyes',material('Wet cornea',.16))

for sign in (-1,1):
    for i in range(61):
        u = (i-30)/30
        x = 32+14.8*u
        h,t = aperture(u)
        row = []
        for k,(dz,depth,shade) in enumerate([(0,-.45,.45),(.26,.56,.59),(1,1.3,.93),
                  (2.6,1.65,1),(4.1,.1,.66),(5.3,1.15,.93),(8,1,1),(12,-1,1)]):
            z = h+sign*((4.35 if sign>0 else 3.35)*t+dz)
            fall = max(0,1-(dz/11)**2)
            y = cornea(x,z)+depth
            fy = face(x,z)[0]
            y = fy-1+(y-fy+1)*fall*min(1,(1-abs(u))*5)
            row.append(add((x,y,z),skin*shade*(.58 if sign>0 and k==1 else 1)))
        if i:
            join(last,row,False)
        last = row
detail('Lids',dermis,1)

# Tapered locks and whiskers as editable ribbons following the skin.
def strand(points,width,color):
    for i,p in enumerate(points):
        tangent = points[min(i+1,len(points)-1)]-points[max(0,i-1)]
        normal = Vector((p.x,p.y-16,max(0,p.z-1680))).normalized()
        delta = tangent.cross(normal).normalized()*width*(1-.95*i/(len(points)-1))
        row = [add(p-delta,color),add(p+normal*width*.46,color),add(p+delta,color)]
        if i:
            join(last,row,False)
        last = row

def hair(gray):
    return Vector((.235,.204,.185) if rng.random()<gray else (.049,.025,.013))*rng.uniform(.35,1.45)

for i in range(430):
    x = rng.uniform(10,53)
    z = 1652+5*sin((x-10)/42*pi)-1.8*g((x-52)/6)+rng.gauss(0,1.55)
    pts = []
    for j in range(5):
        xx = x+j*1.43
        zz = z+sin(j*.64)+j*(.66-.022*(x-10))
        pts.append(Vector((xx,face(xx,zz)[0]+.45+.48*sin(j*.75),zz)))
    strand(pts,rng.uniform(.12,.41),hair(.055))
for i in range(9000):
    a = rng.uniform(.001,1.37)
    z = rng.uniform(1542,1625)
    p = scalp(a,z)[0]
    if rng.random()>beard(p.x,z):
        continue
    pts = []
    length = rng.uniform(2.4,6.6)
    for j in range(5):
        q = scalp(a+(.017 if z>1590 else .003)*j,max(1530,z-length*j/4))[0]
        pts.append(q+Vector((q.x,q.y-16,0)).normalized()*(.2+j*.66))
    strand(pts,rng.uniform(.11,.34),hair(.15+.18*g((p.x-20)/9)))
for i in range(7200):
    a = rng.uniform(.001,pi)
    z = rng.uniform(hairline(a)-rng.uniform(0,6),1770.6)
    sweep = rng.uniform(.019,.052)*min(1,.13+a*3)
    pts = []
    for j in range(7):
        h = min(1770.8,z+j*(2.3*cos(a)-.65))
        q = scalp(min(pi,a+j*sweep),h)[0]
        pts.append(q+Vector((q.x,q.y-16,max(0,q.z-1675))).normalized()*(.2+3*sin(j*.44)+.32*j))
    strand(pts,rng.uniform(.22,.85),hair(.045+.22*g((z-1646)/40)))
detail('Hair brows and whiskers',material('Chestnut and silver',.56))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'))
