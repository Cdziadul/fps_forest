"""Bake short-range cavity shading into a copy of the static preview's Pigment."""
import json
import struct
import sys
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

root = Path(__file__).resolve().parents[1]
out = root/'.build/review/character/2.06'
if '--player' in sys.argv:
    out = root/'.build/review/character/2.09'
data = bytearray((out/'rest.glb').read_bytes())
length = struct.unpack_from('<I',data,12)[0]
doc = json.loads(data[20:20+length])


def array(index):
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    assert 'byteStride' not in view
    dtype = {5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
    offset = 28+length+view.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(data,dtype,a['count']*{'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']],offset).reshape(a['count'],-1)


vertices, faces, targets = [], [], []
count = 0
for node in doc['nodes']:
    if 'mesh' not in node:
        continue
    assert not any(k in node for k in ('translation','rotation','scale','matrix')), node['name']
    for part in doc['meshes'][node['mesh']]['primitives']:
        attrs = part['attributes']
        p = array(attrs['POSITION'])
        vertices.append(p)
        faces.append(array(part['indices']).reshape(-1,3).astype('i')+count)
        count += len(p)
        if 'COLOR_0' in attrs:
            targets.append((node['name'],p,array(attrs['NORMAL']),array(attrs['COLOR_0'])))

scene = EmbreeScene()
mesh = TriangleMesh(scene,np.concatenate(vertices),np.concatenate(faces))
for name,p,n,c in targets:
    assert c.dtype in (np.uint16, np.float32)
    mask = (p[:,1] > 1.47) | (np.abs(p[:,0]) > .31)
    normals = n[mask]
    origin = p[mask]+.00035*normals
    blocked = np.zeros(len(origin))
    for i in range(32):
        z = (i+.5)/16-1
        r = np.sqrt(1-z*z)
        a = i*2.399963
        d = np.array([np.cos(a)*r,z,np.sin(a)*r],dtype='f')
        weight = (normals*d).sum(1)
        valid = weight > 0
        dist = scene.run(origin[valid],np.tile(d,(valid.sum(),1)),query='DISTANCE')
        blocked[valid] += weight[valid]*np.exp(-np.clip(dist,0,1)/.023)/8
    print(name,len(origin),blocked.mean(),flush=True)
    strength = {"Nail plates":.21,"Lids":.23,"Ears":.34,"Lumberjack":.43}.get(name,.64)
    c[mask,:3] = c[mask,:3]*(1-strength*np.clip(blocked[:,None],0,1))
target = out/'shaded.glb'
if '--player' in sys.argv:
    assert {a['name'] for a in doc['animations']} == {'Idle','Walk_InPlace'}
    assert all('skin' in n for n in doc['nodes'] if 'mesh' in n)
    target = root/'Forest/assets/character/lumberjack.glb'
    target.parent.mkdir(parents=True,exist_ok=True)
target.write_bytes(data)


