"""Meters, Y up, -Z north. Mesh indices stay CCW until the Godot writer."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from dataclasses import dataclass
import json, math, struct, numpy as np
from math import pi, sin, cos
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.build'
MESH=CACHE/'meshes'
BUILD=CACHE/'assembly'
BUILD.mkdir(parents=True,exist_ok=True)
UP=np.array([0.,1.,0.])
EAST=np.array([1.,0.,0.])
Z=np.array([0.,0.,1.])
TAU=pi*2
def vec(x,y,z):return np.array((x,y,z),float)
def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True)
    return v/np.maximum(1.e-9,n)
def yaw(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def pitch(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def roll(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def radial(a):return vec(cos(a),0,sin(a))
def tilt(up):
    x=unit(np.cross(up,Z))
    return np.column_stack([x,up,np.cross(x,up)])
def affine(pos,mat=np.eye(3)):
    return np.column_stack([mat,pos]).astype('f')
def transform(v,xf):return v[:,:3]@xf[:,:3].T+xf[:,3]
def smooth(a,b,x):
    w=np.clip((x-a)/(b-a),0.,1.)
    return w*w*(3-2*w)
def clip(x):return np.clip(x,0.,1.)

@dataclass
class Part:
    v:np.ndarray # position, normal, uv, four masks
    f:np.ndarray
    mat:str
    def moved(self,xf):
        a=self.v.copy()
        a[:,:3]=transform(a,xf)
        a[:,3:6]=unit(a[:,3:6]@np.linalg.inv(xf[:,:3]))
        return Part(a,self.f,self.mat)
    @property
    def pos(self):return self.v[:,:3]
    def write(self,file):
        v=self.v.astype('f')
        if not np.all(np.isfinite(v)):raise ValueError(self.mat)
        f=self.f.astype('i')
        tangent=tangents(v,f)
        file.write(struct.pack('<ii',len(v),len(f)))
        for a in (v[:,:3],unit(v[:,3:6]),tangent,v[:,6:8],clip(v[:,8:12])):
            file.write(a.astype('<f4').tobytes())
        file.write(f[:,[0,2,1]].astype('<i4').tobytes())
def tangents(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    d1=b[:,:3]-a[:,:3]
    d2=c[:,:3]-a[:,:3]
    u=b[:,6:8]-a[:,6:8]
    w=c[:,6:8]-a[:,6:8]
    sign=np.sign(u[:,0]*w[:,1]-w[:,0]*u[:,1])[:,None]
    t=unit((d1*w[:,1:2]-d2*u[:,1:2])*sign)
    bit=unit((d2*u[:,:1]-d1*w[:,:1])*sign)
    def acc(q):
        vals=np.zeros((len(v),3),np.float32)
        for j in range(3):np.add.at(vals,f[:,j],q)
        return vals
    n=unit(v[:,3:6])
    x=acc(t)
    x=unit(x-n*np.sum(x*n,axis=1,keepdims=True))
    fail=np.linalg.norm(x,axis=1)<.5
    if fail.any():
        ref=np.where(np.abs(n[fail,1:2])<.85,UP[None],Z[None])
        x[fail]=unit(np.cross(ref,n[fail]))
    # In the spatial shader UV.y goes down, while a positive normal-map G is up.
    handed=np.where(np.sum(np.cross(n,x)*acc(bit),axis=1)>0,1.,-1.)
    return np.column_stack([x,handed])
def combine(parts,mat=None):
    parts=[p for p in parts if len(p.f)]
    if not parts:raise ValueError('empty mesh')
    vs=[]; faces=[]; offset=0
    for p in parts:
        vs.append(p.v)
        faces.append(p.f+offset)
        offset+=len(p.v)
    return Part(np.concatenate(vs).astype('f'),np.concatenate(faces).astype('i'),mat or parts[0].mat)
def grid(nrow,ncol,flip=False):
    a=(np.arange(nrow-1)[:,None]*ncol+np.arange(ncol-1)).ravel()
    t=np.concatenate([np.stack([a,a+ncol,a+1],1),np.stack([a+1,a+ncol,a+ncol+1],1)])
    return (t[:,::-1] if flip else t).astype('i')
@lru_cache(None)
def scan(key,num=0,far=False):
    name=f'{key}_{num}'+('_far' if far else '')
    path=MESH/(name+'.npz')
    if not path.exists() and far:return scan(key,num)
    with np.load(path) as data:
        v=data['v']
        f=data['idx']
    # Every specimen has a local flex gradient. The world-space gust is sampled continuously.
    h=v[:,1]
    flex=clip(h/max(.06,h.max()))
    r=np.hypot(v[:,0],v[:,2])
    if key.startswith('fern'):flex=clip(flex*.61+r*1.2)
    occ=.61+.39*flex**.6
    if key.startswith(('rock','root','tree','dead','pine','dry')):
        occ=.74+.26*smooth(-.08,.36,h)
    attrs=np.stack([flex,occ,np.full(len(v),.5),np.ones(len(v))],1)
    mat=('pine_roots_'+('a' if num==0 else 'b')) if key=='pine_roots' else key
    return Part(np.column_stack([v,attrs]).astype('f'),f,mat)

class Collection:
    """A species is a list of surfaces. A stand is a spatially localized MultiMesh."""
    def __init__(self):
        self.species={}
        self.stands=defaultdict(list)
        self.hulls=[]
        self.surfaces={}
        self.extra={}
    def add_mesh(self,key,parts):
        if key in self.species:raise KeyError(key)
        self.species[key]=parts if isinstance(parts,list) else [parts]
    def instance(self,key,xf,section='OldGrowth',cell=13,end=0,cast=True,custom=(.5,.5,.5,1.),start=0):
        x,_,z=xf[:,3]
        self.stands[section,key,int(x//cell),int(z//cell),end,int(cast),start].append((xf,np.array(custom,dtype='f')))
    def draw_scan(self,key,num,far,xf,*args,**kwargs):
        mesh=key+'_'+str(num)+('_d' if far else '')
        if mesh not in self.species:self.add_mesh(mesh,scan(key,num,far))
        self.instance(mesh,xf,*args,**kwargs)
        return self.species[mesh][0]
    def collision(self,pos,kind,dims,rot=np.eye(3),ground='wood'):
        self.hulls.append([kind,np.round(affine(pos,rot).ravel().astype(float),5).tolist(),np.asarray(dims,dtype=float).tolist(),ground])
    def write(self):
        data={'models':{},'groups':[],'physics':self.hulls,'extra':self.extra}
        with (BUILD/'geometry.bin').open('wb') as file:
            for id,parts in self.species.items():
                data['models'][id]=[file.tell(),[p.mat for p in parts]]
                for p in parts:p.write(file)
        with (BUILD/'transforms.bin').open('wb') as file:
            for opts,chunk in self.stands.items():
                section,key,cx,cz,end,cast,start=opts
                data['groups'].append([section,key,cx,cz,end,cast,start,file.tell(),len(chunk)])
                array=np.stack([np.concatenate([x.flatten(),cv]) for x,cv in chunk]).astype('<f4')
                file.write(array.tobytes())
        (BUILD/'plan.json').write_text(json.dumps(data,indent=1))
        print('Meshes',len(self.species),'stands',len(self.stands),'instances',sum(len(c) for c in self.stands.values()),'collision shapes',len(self.hulls),flush=True)
        tris=defaultdict(int)
        for (sect,key,*_),chunk in self.stands.items():
            tris[sect]+=len(chunk)*sum(len(p.f) for p in self.species[key])
        print('Triangle inventory',dict(tris),flush=True)
