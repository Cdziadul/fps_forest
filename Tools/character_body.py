"""Build the original 2.02 cage in scratch only. Coordinates below are mm."""
from math import cos, sin, pi
from pathlib import Path
import bpy
import bmesh

out = Path(__file__).resolve().parents[1] / ".build/review/character/2.02"
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
verts, faces, groups = [], [], {}


def point(x, y, z):
    verts.append((max(x, 0)/1000, y/1000, z/1000))
    return len(verts)-1


def bridge(a, b, closed=True):
    assert len(a) == len(b)
    for i in range(len(a) if closed else len(a)-1):
        j = (i+1) % len(a)
        faces.append((a[i], a[j], b[j], b[i]))


def cap(loop):
    # Span the end with parallel strips.
    for i in range(7):
        faces.append((loop[i], loop[i+1], loop[-2-i], loop[-1-i]))


# Height, half breadth, posterior and anterior extents. Rows 9-13
# surround a 4 x 4 opening for the deltoid.
trunk = [
    (877,181,-130,108),(908,183,-139,114),(947,181,-135,121),
    (989,174,-119,125),(1030,165,-105,126),(1080,159,-97,122),
    (1140,163,-100,119),(1195,177,-112,123),(1245,190,-121,127),
    (1290,193,-126,138),(1324,202,-127,143),(1364,211,-122,137),
    (1404,210,-110,114),(1440,200,-92,93),(1460,155,-84,80),
    (1485,99,-76,72),(1504,72,-70,72),(1530,64,-65,77),
    (1549,65,-64,96),(1556,71,-69,120),(1573,74,-75,125),
    (1594,77,-81,122),(1618,80,-85,119),(1640,80,-86,115),
    (1657,79,-85,121),(1689,78,-80,117),(1720,74,-73,108),
    (1746,61,-57,92),(1763,40,-34,69),(1770,18,-7,42)]
rows = []
for r, (z, width, back, front) in enumerate(trunk):
    row = []
    for i in range(13):
        t = (i-6)*pi/12
        x = width*cos(t)
        y = (front+back + (front-back)*sin(t))/2
        h = z
        if r < 3:
            h -= (49,23,7)[r]*abs(sin(t))**5
            y += (1 if i < 6 else -1)*(26,13,4)[r]*abs(sin(t))**12
        if 9 <= r <= 15:
            h += (0,0,0,6,14,17,9)[r-9]*sin(t)**2
        if 18 <= r <= 21:
            h -= (5,14,8,3)[r-18]*max(0,sin(t))**3
        if 19 <= r <= 25 and i > 6:
            y += (3,6,7,8,6,4,2)[r-19]*sin(t)**6
        row.append(None if 9 < r < 13 and 4 < i < 8 else point(x,y,h))
    if rows:
        for i in range(12):
            if not (10 <= r <= 13 and 4 <= i < 8):
                bridge(rows[-1][i:i+2],row[i:i+2],False)
    rows.append(row)
groups['EyeLine'] = rows[23][10:]
pole = point(0,18,1771)
for a,b in zip(rows[-1], rows[-1][1:]):
    faces.append((a,b,pole))

# Shared midline saddle. Start at the inner rear quadrant of the thigh.
leg = rows[0] + [point(0,y,z) for y,z in [(41,817),(-8,813),(-55,818)]]
groups['Hip'] = leg + rows[1] + rows[2]
angles = [(i-6)*pi/8 for i in range(16)]
# z, centre x, half width, back, front
for z,x,w,back,front in [
    (801,94,89,-112,105),(765,97,90,-105,104),(715,101,89,-96,103),
    (650,106,81,-80,98),(589,110,69,-62,94),(545,113,62,-52,88),
    (520,114,58,-48,86),(500,115,57,-47,87),(480,116,56,-51,83),
    (456,117,55,-58,75),(423,119,59,-77,67),(380,121,62,-91,56),
    (330,124,57,-90,48),(274,127,47,-79,40),(215,130,38,-67,35),
    (165,132,34,-61,33),(133,133,37,-61,37),(112,134,36,-67,57),
    (94,134,38,-74,98),(78,134,45,-78,163),(66,134,50,-79,189),
    (47,134,52,-78,193),(34,134,50,-74,189),(30,134,44,-65,177),
    (30,134,33,-54,165)]:
    new = [point(x+w*cos(t)*(1+.21*sin(t) if z<95 else 1),
                 (front+back+(front-back)*sin(t))/2,z) for t in angles]
    bridge(leg,new)
    leg = new
    if 456 <= z <= 545:
        groups.setdefault('Knee',[]).extend(leg)
    if z in (801,765):
        groups['Hip'].extend(leg)
cap(leg)

arm = (rows[9][4:9] + [rows[r][8] for r in (10,11,12)] +
       rows[13][8:3:-1] + [rows[r][4] for r in (12,11,10)])
groups['Shoulder'] = arm.copy()
# x, y, z, lateral radius, depth radius, lateral axis tilt (radians)
for x,y,z,w,d,tilt in [
    (215,-4,1360,84,77,1.41),(241,-6,1341,80,78,1.14),
    (263,-7,1315,72,73,.92),(278,-9,1286,64,66,.73),
    (309,-12,1249,59,65,.70),(339,-15,1211,55,60,.70),
    (365,-18,1180,48,53,.70),(379,-19,1163,45,49,.70),
    (391,-18,1148,44,49,.70),(403,-15,1133,44,48,.70),
    (419,-10,1114,47,52,.70),(440,-2,1088,49,55,.70),
    (466,9,1057,46,51,.70),(495,21,1021,37,43,.70),
    (521,32,989,29,36,.70),(543,41,963,25,33,.70),
    (554,46,949,24,34,.70),(568,51,932,24,43,.70),
    (590,59,905,22,48,.70),(612,66,877,19,45,.70),
    (636,72,846,15,38,.70),(654,76,823,11,28,.70),
    (661,78,814,7,15,.70)]:
    new = [point(x+w*sin(t)*cos(tilt),y+d*cos(t),z+w*sin(t)*sin(tilt))
           for t in angles]
    bridge(arm,new)
    arm = new
    if x <= 278:
        groups['Shoulder'].extend(arm)
    if 365 <= x <= 419:
        groups.setdefault('Elbow',[]).extend(arm)
cap(arm)

mesh = bpy.data.meshes.new('Rest cage')
mesh.from_pydata(verts, [], faces)
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
body = bpy.data.objects.new('Lumberjack', mesh)
scene.collection.objects.link(body)
for name, indices in groups.items():
    body.vertex_groups.new(name=name).add(indices,1,'REPLACE')
for face in mesh.polygons:
    face.use_smooth = True
mirror = body.modifiers.new('Symmetry','MIRROR')
mirror.use_clip = True
mirror.merge_threshold = .0001
sub = body.modifiers.new('Surface','SUBSURF')
sub.levels = sub.render_levels = 2
bpy.context.view_layer.objects.active = body
body.select_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active.region_3d
            view.view_location = (0,0,.89)
            view.view_distance = 2.85
            view.view_perspective = 'ORTHO'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumberjack.blend'))
