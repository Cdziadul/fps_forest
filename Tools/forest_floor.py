"""First-person detail follows the actual terrain and avoids blocking the walk."""
from land import *
from trees import tube
import random

def footprint(x,z):
    """Vectorized ground sampler in the same space as the collision mesh."""
    return map_coordinates(HEIGHT,[(z+HALF)/STEP,(x+HALF)/STEP],order=1,mode='nearest')

def trail_roots(sc):
    # Embedded at the same sampling interval as the physics tread. Keep
    # exposed wood to the shoulders of the trail and away from the ford.
    runs=[(-4.36,17.72,-.35,.88),(-2.05,17.34,.38,.92),(-2.41,15.60,-.17,1.12),
          (-3.66,14.3,.19,.91),(-2.83,12.63,.76,1.24),(-1.31,10.8,.42,.75),
          (.66,10.21,-.57,.92),(-.34,8.87,1.09,1.04),(1.60,8.07,-.24,.72),
          (.29,6.03,.27,.80),(.99,4.26,.38,1.19),(-.83,3.39,.83,1.08),
          (-1.11,.07,-.32,1.31),(.95,-1.66,.11,.73),(-.13,-3.37,-.74,.72),
          (1.82,-8.88,-.47,.93),(4.90,-10.32,-.31,.72),(4.82,-13.73,-.7,1.22),
          (6.74,-14.84,.54,.94),(6.83,-17.6,-.03,.76),(-3.84,1.14,1.45,.81),
          (-5.31,2.06,1.71,.95),(-8.23,-.97,-1.28,1.11),(-13.82,-4.71,.62,1.07)]
    grouped=defaultdict(list)
    for i,(x,z,a,s) in enumerate(runs):
        plant=scan("pine_roots",i%2).moved(affine([x,0.,z],yaw(a+(i%3==0)*pi)*[s,s*.81,s]))
        v=plant.v
        # The thicker cut end needs a deeper seat than the branching tips.
        # Let it emerge gradually through the litter, without a dark end cap.
        v[:,1] += ground_at(v[:,0],v[:,2])-(.035 if i%2==0 else .024)*s
        grouped[i%2, int(z//8)].append(plant)
    for n,parts in enumerate(grouped.values()):
        name=f'TrailRoot_{n}'
        sc.add_mesh(name,combine(parts))
        sc.instance(name,affine([0,0,0]),'TrailRoots',7,13,True)

def moss(sc):
    # A handful of photogrammetric shoots on each cushion is enough to
    # break the flat silhouette of the stone. Sample the actual scan surface.
    rng=np.random.default_rng(39153)
    u=rng.uniform
    for i in range(3):
        parts=[]
        for j in range(7):
            scale=u(1.25,2.60)
            d=radial(u(0,TAU))*u(.0,.037)
            tuft=scan("moss_01",(i*7+j)%12).moved(affine(d,yaw(u(0,TAU))@pitch(u(-.46,.46))*scale))
            tuft.v[:,8]*=.035
            parts.append(tuft)
        sc.add_mesh('Cushion'+str(i),combine(parts))
    total=0
    for (section,key,*_),instances in list(sc.stands.items()):
        if section not in ('Talus','Deadfall','Buttress'):continue
        mesh=sc.species[key][0]
        for xf,_ in instances:
            if max(abs(xf[0,3]),abs(xf[2,3]))>20:continue
            q=transform(mesh.v,xf)
            tri=q[mesh.f]
            cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            area=np.linalg.norm(cross,axis=1)*.5
            normal=unit(cross)
            center=np.mean(tri,axis=1)
            weight=area*clip(normal[:,1]+.02)
            weight*=clip((center[:,1]-.06)*9.)*clip(1.-(np.max(abs(center[:,[0,2]]),axis=1)-12.)/5.)
            if weight.sum()<.065:continue
            n=min(1700,int(weight.sum()*64))
            indices=rng.choice(len(tri),size=n,p=weight/weight.sum())
            p=(tri[indices]*rng.dirichlet([1.,1.,1.],size=n)[:,:,None]).sum(axis=1)
            x,y,z=p.T
            damp=np.sin(7.5*x+4.3*z)+.72*np.cos(11.3*z+5.7*y)+.48*np.sin(x*23.-z*17.)
            touch=footprint(x,z)
            keep=(damp>.88)&(y-touch>.064)&(y-touch<1.86)&(path(x,z)<9.4)
            for a,b,up in zip(p[keep],damp[keep],normal[indices[keep]]):
                s=u(.63,1.15)*(.79+.17*b)
                toward=unit(up+.63*UP)
                xf0=affine(a-up*.008,tilt(toward)@yaw(u(0,TAU))*s)
                custom=(u(.1,.84),u(.09,.88),u(.32,.94),.7)
                sc.instance('Cushion'+str(rng.integers(3)),xf0,'Bryophytes',7,9,False,custom)
                total+=1
    print('Moss cushions',total,flush=True)

def roots(grove):
    sc=grove.sc
    rng=random.Random(77393)
    u=rng.uniform
    grouped=defaultdict(list)
    for x,z,r,kind,scale,lod in grove.trees:
        if r<.22 or max(abs(x),abs(z))>=29 or kind=='alder':continue
        mat='metasequoia_bark' if kind=='cedar' else 'knotted_pine_bark' if kind=='fir' else 'bark_brown_02'
        chunks=grouped[int(x//12),int(z//12),mat]
        count=rng.randint(5,9)
        near=lod==0
        base=vec(x,0,z)
        phase=u(0,TAU)
        for j in range(count):
            ang=phase+j*(TAU/count)+u(-.28,.28)
            d=radial(ang)
            side=radial(ang+pi*.5)
            length=u(2.47,4.61)*r**.87
            breadth=r*u(.25,.51)
            points=13 if near else 8
            t=np.linspace(0.,1.,points)[:,None]
            a=u(-.51,.51)
            curve=np.sin(t*u(3.,5.1))*a*t*.63+np.sin(t*10+ang)*.08*t
            mid=base+d*(r*.74+t*(length-r*.74))+side*curve*length
            hummock=footprint(mid[:,0],mid[:,2])
            h0=height(x,z)
            local_y=breadth*(1.89*np.exp(-8.*t[:,0])+.12*np.sin(t[:,0]*11+ang)-.14)
            mid[:,1]=hummock+local_y-.18*smooth(.73,1.,t[:,0])
            mid[:2,1]=np.maximum(mid[:2,1],[h0+.75*r,h0+.22*r])
            radii=breadth*(1.06-t[:,0])**1.17*(1.+.135*np.sin(t[:,0]*14.3+ang))
            surf=tube(mid,radii,9 if near else 6,mat,u(.3,5.),root=True,stretch=1.85)
            surf.v[:,8]=.85
            # Displace outlying vertices down into the soil instead of leaving a joint aloft.
            outer=surf.v[:,0:3]
            closeness=np.repeat(t[:,0],10 if near else 7)
            over=outer[:,1]-footprint(outer[:,0],outer[:,2])
            limit=(1.0-closeness)*breadth*1.5+.045
            outer[:,1]-=smooth(.26,.74,closeness)*np.maximum(0,over-limit)
            chunks.append(surf)
            if near and j%2==0:
                # Scanned fine forks, with a continuous ground fit along their full length.
                num=rng.choice((0,1,2,3,4,5,6))
                source=scan('root_cluster_02',num,True)
                start=mid[int(points*.55)]
                mixed=ang+u(-.7,.7)
                p=start+radial(mixed)*.39
                p[1]=0
                fork=source.moved(affine(p,yaw(pi*.5-mixed)*u(.72,1.5)))
                fork.v[:,1]+=footprint(fork.v[:,0],fork.v[:,2])-.024
                grouped[int(x//12),int(z//12),fork.mat].append(fork)
    for idx,((cx,cz,mat),parts) in enumerate(grouped.items()):
        if not parts:continue
        name='Bases_%d'%idx
        sc.add_mesh(name,combine(parts))
        sc.instance(name,affine([0,0,0]),'Buttress',12,36,True)
