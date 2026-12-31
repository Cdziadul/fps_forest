"""Inspect the reopened 2.02 source. No scene changes are saved."""
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parents[1] / ".build/review/character/2.02"
scene = bpy.context.scene
body = scene.objects['Lumberjack']


def check_body(scene, body):
    assert body.matrix_world.is_identity and scene.unit_settings.scale_length == 1
    assert not bpy.data.libraries and not body.data.validate()
    assert [m.type for m in body.modifiers] == ['MIRROR','SUBSURF']
    for group in body.vertex_groups:
        ids = {v.index for v in body.data.vertices if any(g.group == group.index for g in v.groups)}
        if group.name == 'EyeLine':
            assert ids and all(abs(body.data.vertices[i].co.z-1.64)<1e-6 for i in ids)
            continue
        patch = [p for p in body.data.polygons if set(p.vertices) <= ids]
        assert len(patch) >= 56 and all(len(p.vertices)==4 for p in patch)
        print('joint',group.name,len(patch),'quads per half')

    for smooth in (False,True):
        body.modifiers['Surface'].show_viewport = smooth
        bm = bmesh.new()
        bm.from_object(body,bpy.context.evaluated_depsgraph_get())
        print("bad edges",[(tuple(e.verts[0].co),len(e.link_faces)) for e in bm.edges if not e.is_manifold][:10])
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        assert bm.calc_volume(signed=True)>0
        bm.faces.ensure_lookup_table()
        tree = BVHTree.FromBMesh(bm)
        hits = [(a,b) for a,b in tree.overlap(tree)
                if a<b and not set(bm.faces[a].verts).intersection(bm.faces[b].verts)]
        print('intersections',len(hits),[tuple(bm.faces[a].calc_center_median()) for a,b in hits[:3]])
        assert not hits
        heights = [v.co.z for v in bm.verts]
        print('surface',smooth,len(bm.verts),len(bm.faces),min(heights),max(heights))
        assert abs(min(heights)-.030)<.0001 and abs(max(heights)-1.77)<.002
        bm.free()

if __name__ == '__main__':
    check_body(scene, body)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.24,.27,.31)
    for pos,power in [((-2,3,4),300),((2,-2,3),180)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        lamp = bpy.context.object
        lamp.data.energy = power
        lamp.data.size = 2
        lamp.rotation_euler = (Vector((0,0,1))-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 1.92
    for name,pos in [('front',(0,4,.89)),('side',(4,0,.89))]:
        cam.location = pos
        cam.rotation_euler = (Vector((0,0,.89))-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    print('PASS',bpy.data.filepath)
