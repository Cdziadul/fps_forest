"""Reopen and verify 2.03. Optional -- check skips the construction renders."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from character_review import check_body, scene, body

out = Path(__file__).resolve().parents[1]/'.build/review/character/2.03'
out.mkdir(exist_ok=True,parents=True)
for name in ('Lumberjack','Eyes','Lids','Hair brows and whiskers','Ears','Nail plates'):
    obj = scene.objects[name]
    assert obj.data.color_attributes['Pigment'] and obj.data.materials[0]
    print(name,len(obj.data.vertices))
assert not bpy.utils.blend_paths()
if 'render' not in sys.argv:
    check_body(scene,body)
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
    scene.render.resolution_x = scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.29,.33,.40)
    for pos,power,size in [((1.1,1.6,2.6),84,1),((-1,-1,2.4),125,1.25),((-1,2,1),30,1.6)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = size
        lamp.rotation_euler = (Vector((0,0,1.46))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    def view(name,center,direction,width):
        cam.data.ortho_scale = width
        cam.location = Vector(center)+Vector(direction)
        cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    for name,angle in [('front',(0,2,0)),('quarter',(1.35,1.65,.12)),('profile',(2,0,0))]:
        view(name,(0,.03,1.637),angle,.306)
    for s,label in [(1,'positive'),(-1,'negative')]:
        view(label+'-back',(.594*s,.066,.893),(1.53*s,0,1.288),.298)
        view(label+'-palm',(.594*s,.066,.893),(-1.53*s,.45,-1.288),.298)
    view('forearms',(0,.035,1.05),(0,2,0),1.53)
print('PASS',bpy.data.filepath)
