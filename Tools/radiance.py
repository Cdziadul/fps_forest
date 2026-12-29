"""Offline canopy survey and low-frequency diffuse light transport.
The bake never runs in the game. Embree accelerates the many short occlusion rays.
"""
from geometry import *
from land import AXIS,XX,ZZ,HEIGHT
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
import argparse,time

def trace_geometry(density=.19, radius=55, seed=8):
    plan=json.loads((BUILD/'plan.json').read_bytes())
    xforms=np.fromfile(BUILD/'transforms.bin',dtype='<f4').reshape(-1,16)
    rng=np.random.default_rng(seed)
    meshes={}
    with (BUILD/'geometry.bin').open('rb') as file:
        for name,(offset,mats) in plan['models'].items():
            file.seek(offset)
            surfaces=[]
            for material in mats:
                n,m=struct.unpack('<ii',file.read(8))
                p=np.fromfile(file,dtype='<f4',count=n*3).reshape(-1,3)
                file.seek(n*13*4,1)
                f=np.fromfile(file,dtype='<i4',count=m*3).reshape(-1,3)
                surfaces.append((material,p,f))
            meshes[name]=surfaces
    vs=[]; fs=[]; count=0
    for section,model,cx,cz,end,shadow,start,offset,n in plan['groups']:
        if section not in ('OldGrowth','Talus','Deadfall','Buttress','Saplings','Land','Canopy','SunSprays','TrailRoots'):continue
        if not shadow and section != 'Land':continue
        for rec in xforms[offset//64:offset//64+n]:
            xf=rec[:12].reshape(3,4)
            if max(abs(xf[0,3]),abs(xf[2,3]))>radius:continue
            for mat,p,f in meshes[model]:
                if mat in ('fir','alder'):
                    if not density:continue
                    f=f[rng.uniform(size=len(f))<density]
                q=transform(p,xf)
                if section=='Land':
                    if max(abs(q[:,0].mean()),abs(q[:,2].mean()))>34:continue
                    f=f[::1]
                vs.append(q)
                fs.append(f+count)
                count+=len(q)
    v=np.concatenate(vs).astype('f')
    f=np.concatenate(fs).astype('i')
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,v,f)
    print(f"Ray scene {len(f):,} triangles",flush=True)
    return scene,mesh

def ray(scene,origins,direction,details=False):
    return scene.run(np.ascontiguousarray(origins,dtype='f'),
                     np.broadcast_to(direction,origins.shape).astype('f',order='C',copy=True),
                     query='INTERSECT' if details else 'DISTANCE',output=1 if details else None)
def sun_at(az,elev):
    a=math.radians(az)
    b=math.radians(elev)
    return vec(sin(a)*cos(b),sin(b),-cos(a)*cos(b))
def survey(scene):
    x,z=XX[::4,::4],ZZ[::4,::4]
    origins=np.stack([x,HEIGHT[::4,::4]+.13,z],-1).reshape(-1,3)
    regions=[(x>-5)&(x<4)&(z>8)&(z<15),(x>-4)&(x<6)&(z>-.5)&(z<8),(x>-10)&(x<10)&(z>-10)&(z<1), (abs(x)<24)&(abs(z)<24)]
    results=[]
    for el in range(21,46,3):
        for az in range(13,75,3):
            d=sun_at(az,el)
            open_sky=ray(scene,origins,d).reshape(x.shape)>100.
            avg=np.array([open_sky[m].mean() for m in regions])
            score=np.abs(avg-np.array([.21,.34,.2,.19])).dot([.83,1.,.35,.65])+.0045*abs(30-el)+.0015*abs(39-az)
            results.append((round(score,4),az,el,np.round(avg,3).tolist()))
    for row in sorted(results)[:10]:print(row)
    d=np.array(json.loads((BUILD/'plan.json').read_bytes())['extra']['sun'])
    light=ray(scene,origins,d).reshape(x.shape)>100.
    print('Current sun fractions',np.round([light[m].mean() for m in regions],3))
    Image.fromarray((light*255).astype('B')).resize((645,645),Image.Resampling.NEAREST).save(CACHE/'review/sun.png')

def bake(scene,rays,scale=1):
    rng=np.random.default_rng(9528)
    d=np.array(json.loads((BUILD/'plan.json').read_bytes())['extra']['sun'])
    # Matched positioning at grid vertices. Ambient transport is smoothed,
    # high-frequency details and moving shadows remain real-time effects.
    y=HEIGHT
    grad=np.gradient(y,float(AXIS[1]-AXIS[0]))
    normal=unit(np.stack([-grad[1],np.ones_like(y),-grad[0]],-1)).reshape(-1,3)
    origin=np.stack([XX,y,ZZ],-1).reshape(-1,3)+normal*.068
    local=np.zeros(len(origin))
    horizon=local.copy()
    energy=local.copy()
    phase=rng.uniform(0,TAU,len(origin))
    for i in range(rays):
        phi=phase+i*2.399963
        radius=np.sqrt((i+rng.uniform(size=len(origin)))/rays)
        direction=np.stack([radius*np.cos(phi),np.sqrt(1.-radius**2),radius*np.sin(phi)],-1)
        direction=unit(direction+.48*(normal-UP))
        hit=ray(scene,origin,direction,True)
        dist=hit['tfar']
        local+=1-np.exp(-np.maximum(dist-.018,0)*1.33)
        horizon+=np.minimum(dist/70.,1.)
        valid=(dist<30)&(dist>.07)
        if valid.any():
            norm=-unit(hit['Ng'][valid])
            norm*=np.where((norm*direction[valid]).sum(axis=1)>0,-1.,1.)[:,None]
            bounced=origin[valid]+direction[valid]*dist[valid,None]+norm*.036
            in_sun=ray(scene,bounced,d)>80.
            incidence=np.maximum(0.,norm@d)
            energy[valid]+=in_sun*incidence*np.exp(-dist[valid]/19.)
        if (i+1)%8==0:print('Light integration',i+1,'/',rays,flush=True)
    field=lambda arr,k:gaussian_filter(arr.reshape(y.shape)/rays,k)
    ao=.24+.76*field(local,.86)
    openness=clip(.1+1.84*field(horizon,3.7))
    # Secondary energy from sun-facing geometry and a wider ground bounce footprint.
    sun=ray(scene,origin,d).reshape(y.shape)>75.
    bounce=clip(field(energy,2.6)*2.8+gaussian_filter(sun.astype(float),5.4)*.28+.027)
    packed=np.stack([ao,openness,bounce,clip((HEIGHT+1.5)/10.)],-1)
    out=Image.fromarray((clip(packed)*255+.5).astype(np.uint8))
    out.save(ROOT/'Forest/assets/field/irradiance.png')
    print('Mean AO, sky, bounce, height:',np.round(packed.mean(axis=(0,1)),3))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--survey',action='store_true')
    parser.add_argument('--rays',type=int,default=32)
    parser.add_argument('--crowns',type=float,default=.19)
    opt=parser.parse_args()
    start=time.time()
    s,m=trace_geometry(opt.crowns)
    if opt.survey:survey(s)
    else:bake(s,opt.rays)
    print('Elapsed %.2f s'%(time.time()-start))
