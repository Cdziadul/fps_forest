"""Blender 5.1, background. Make a browsable library, plus per-specimen render geometry.
The source glTFs remain in ArtSource. Their UVs, normals, and real-world sizes survive
this pass. The reduced meshes are a cache that the Godot authoring step reads.
"""
import bpy, sys, os, math, json
import numpy as np
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
ART=BASE/'ArtSource'
OUT=BASE/'.build/meshes'
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_x=1400
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.cycles.samples=8
scene.world=bpy.data.worlds.new('Overcast')
scene.world.color=(.62,.68,.74)
scene.view_settings.view_transform='AgX'
budgets={
 'rock_moss_set_01':4600,'rock_moss_set_02':2500,'tree_stump_01':9400,'tree_stump_02':9600,
 'dead_tree_trunk':6300,'dead_tree_trunk_02':16400,'dry_branches_medium_01':830,
 'pine_roots':3600, 'root_cluster_01':15000,'root_cluster_02':2000,
 'fern_02':640,'shrub_sorrel_01':110,'grass_medium_02':280,'shrub_02':1180,'shrub_03':425,
 'nettle_plant':390, 'moss_01':60
}
def extract(obj):
    mesh=obj.data
    mesh.calc_loop_triangles()
    def get(data,prop,dim,dtype=np.float32):
        arr=np.empty((len(data),dim),dtype=dtype)
        data.foreach_get(prop,arr.ravel())
        return arr
    ix=get(mesh.loop_triangles,'loops',3,np.int32).flatten()
    li=get(mesh.loops,'vertex_index',1,np.int32)[:,0][ix]
    uv=get(mesh.uv_layers.active.data,'uv',2)[ix]
    uv[:,1]=1.-uv[:,1]
    v=get(mesh.vertices,'co',3)[li][:,[0,2,1]]
    v[:,2]*=-1
    nn=get(mesh.corner_normals,'vector',3)[ix][:,[0,2,1]]
    nn[:,2]*=-1
    # UVs split only at actual seams, no quantization of positions.
    verts,ids=np.unique(np.concatenate([v,np.round(nn,5),np.round(uv,6)],axis=1),axis=0,return_inverse=True)
    return verts,ids.astype(np.int32).reshape(-1,3)

def alpha_for(obj,folder):
    cut=list(folder.glob('textures/*alpha*'))+list(folder.glob('textures/*opacity*'))
    if not cut:return
    mat=obj.active_material
    if not mat or not mat.node_tree:return
    if mat.get('alpha_connected'):return
    tree=mat.node_tree
    target=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not target:return
    node=tree.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(cut[0]),check_existing=True)
    node.image.colorspace_settings.name='Non-Color'
    node.location=(target.location[0]-570,target.location[1]-700)
    tree.links.new(node.outputs['Color'],target.inputs['Alpha'])
    mat.use_transparency_overlap=False
    mat['alpha_connected']=True

def reduce(obj,budget):
    original=len(obj.data.loop_triangles)
    if original<budget*1.04:return
    mod=obj.modifiers.new('Render budget','DECIMATE')
    mod.ratio=min(1.,float(budget)/original)
    mod.use_collapse_triangulate=True
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

catalog={}
y=0
for file in sorted((ART/'PolyHaven').glob('*/*.gltf')):
    key=file.parent.name
    if key not in budgets:continue
    print('Import',key,flush=True)
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(file),import_pack_images=False,merge_vertices=True, import_scene_as_collection=True)
    items=[ob for ob in scene.objects if ob not in before and ob.type=='MESH']
    # Follow the glTF node order even if Blender stores the object list alphabetically.
    order=[n['name'] for n in json.loads(file.read_bytes())['nodes']]
    items.sort(key=lambda ob:order.index(ob.name) if ob.name in order else len(order))
    x=0
    max_depth=0
    for i,obj in enumerate(items):
        name=key+'_'+str(i)
        obj.select_set(True)
        alpha_for(obj,file.parent)
        bpy.context.view_layer.objects.active=obj
        obj.data.transform((obj.rotation_euler.to_matrix().to_4x4() if obj.rotation_mode!='QUATERNION' else obj.rotation_quaternion.to_matrix().to_4x4()))
        obj.rotation_euler=(0,0,0)
        obj.rotation_quaternion=(1,0,0,0)
        if obj.scale.x!=1 or obj.scale.y!=1 or obj.scale.z!=1:
            from mathutils import Matrix
            obj.data.transform(Matrix.Diagonal(obj.scale).to_4x4())
            obj.scale=(1,1,1)
        obj.name=name
        obj.data.calc_loop_triangles()
        original=len(obj.data.loop_triangles)
        budget=budgets[key]
        if key=='root_cluster_02' and i==7:budget=4400
        if key=='fern_02':budget=[795,770,330,335][i]
        reduce(obj,budget)
        a,idx=extract(obj)
        if not len(idx):continue
        np.savez(OUT/(name+'.npz'),v=a,idx=idx)
        catalog[name]=[obj.active_material.name,original,len(idx),len(a)]
        dims=np.ptp(a[:,:3],axis=0)
        x+=dims[0]*.5+.1
        obj.location=(x,y,-np.min(a[:,1]))
        x+=dims[0]*.5+.2
        max_depth=max(max_depth,dims[2])
        obj.select_set(False)
        if len(idx)>120:
            far=obj.copy()
            far.data=obj.data.copy()
            scene.collection.objects.link(far)
            reduce(far,max(42,len(idx)*(.18 if original>5000 else .34)))
            aa,ii=extract(far)
            if len(ii)>0:np.savez(OUT/(name+'_far.npz'),v=aa,idx=ii)
            bpy.data.objects.remove(far,do_unlink=True)
        print(' ',name,original,'->',len(idx),flush=True)
    y+=max_depth+1.7
(OUT/'catalog.json').write_text(json.dumps(catalog,indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Woodland Library.blend'),compress=True,relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Woodland Library.blend'),compress=True)
