"""Small, layered bracket fungi anchored directly to snapped wood."""
import random
import numpy as np
from geometry import UP, Part, TAU, affine, clip, grid, radial, transform, unit, vec
from land import ground_at


def fan(variant):
    """A wavy fan with a rolled edge, a porous underside and a buried stem."""
    rd = random.Random(370 + variant * 453)
    phase = rd.uniform(0, TAU)
    # A section from cap centre to rim and back below it. The first and last
    # rings disappear into the wood, so there is no exposed cut at the back.
    profile = [(.03,.21),(.21,.19),(.44,.155),(.61,.105),(.77,.07),
               (.92,.052),(.984,.028),(1.,.002),(.99,-.04),(.933,-.052),
               (.72,-.073),(.48,-.104),(.24,-.153),(.018,-.176)]
    angles = np.linspace(-1.76, 1.76, 46)[None,:]
    r, y = np.array(profile).T[:,:,None]
    ruffle = .064*np.cos(9*angles+phase)+.052*np.sin(14*angles-phase)+.025*np.cos(27*angles-phase)
    width = rd.uniform(.92,1.31)
    curve = .113*np.sin(3*angles+phase)+.060*np.cos(5*angles+phase*2)
    reach = r*(1 + ruffle + .083*np.cos(4*angles+phase))
    up = y*rd.uniform(.9,1.43)+(curve+ruffle*.51)*r**1.74
    up += .011*np.cos(r*27+angles*1.6)*r
    p = np.stack([width*reach*np.sin(angles), up, reach*np.cos(angles)-.054], -1)
    # At the centre of the top face, radial travel is +Z and tangent is +X.
    n = unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    uv = np.stack([angles/3.42+.5+r*0,r+angles*0],-1)
    top = 1-clip((np.arange(len(profile))[:,None]-7.)*.8)
    occ = (.12+.88*clip((p[:,:,2]-.01)*1.51))*(.76+.24*top)
    attrs = np.stack([top+0*angles,occ,r+0*angles,np.ones_like(up)],-1)
    v = np.concatenate([p,n,uv,attrs],-1)
    return Part(v.reshape(-1,12).astype('f'),grid(*p.shape[:2]),'bracket')


def attach(triangles, target, outward):
    """Find the first actual wood surface along a horizontal ray."""
    origin = target+outward*1.8
    direction = -outward
    a = triangles[:,0]
    edge = triangles[:,1]-a
    side = triangles[:,2]-a
    h = np.cross(direction, side)
    dot = lambda a,b: np.sum(a*b,axis=-1)
    det = dot(edge,h)
    inv = np.divide(1.,det,out=np.zeros_like(det),where=det>1.e-9)
    s = origin-a
    u = inv*dot(s,h)
    q = np.cross(s,edge)
    v = inv*dot(q,direction)
    t = inv*dot(side,q)
    valid = (u>=0)&(v>=0)&(u+v<=1)&(t>.05)&(t<2.1)
    if not valid.any():
        return None
    i = np.argmin(np.where(valid,t,np.inf))
    normal = unit(np.cross(edge[i],side[i]))
    if normal @ outward < .63 or abs(normal[1]) > .64:
        return None
    return origin-outward*t[i], unit(normal*vec(.6,0,.6)+outward*.4)


def colonize(scene):
    for i in range(4):
        scene.add_mesh('Bracket'+str(i),fan(i))
    rd = random.Random(46270)
    count = 0
    for (section,model,*_),stands in list(scene.stands.items()):
        snag = section=='OldGrowth' and model.startswith('snag_')
        log = section=='Deadfall' and model.startswith('dead_tree_trunk_02')
        if not snag and not log:
            continue
        specimen = scene.species[model][0]
        for xf,_ in stands:
            base = xf[:,3]
            if np.max(abs(base[[0,2]]))>20. or (log and rd.random()<.28):
                continue
            tri = transform(specimen.v,xf)[specimen.f]
            if snag:
                # The snag above the ford faces the path and the water.
                angle = .08 if abs(base[0]+2.47)<.01 else rd.uniform(-3.,3.)
                rise = 1.36 if abs(base[0]+2.47)<.01 else rd.uniform(.83,1.64)
                centre = base + UP*rise
                facing = radial(angle)
            else:
                centre = base + xf[:,0]*rd.uniform(-1.16,1.16)+UP*.11
                facing = unit(xf[:,2]*vec(1,0,1))
                if centre @ facing > 0:
                    facing *= -1
            across = np.cross(UP,facing)
            occupied = []
            for j in range(17 if snag else 12):
                radius = .032+(.071 if snag else .043)*rd.random()**1.35
                offset = rd.uniform(-.42,.42)
                h = (rd.choice([-.27,-.19,.17])+rd.uniform(-.102,.104)) if snag else rd.uniform(-.13,.13)
                outward = unit(facing+across*(offset*1.96-.96*h)) if snag else facing
                aim = centre+UP*h+(across*offset if log else 0.)
                point = attach(tri,aim,outward)
                if point is None:
                    continue
                p,z = point
                if p[1]-ground_at(p[0],p[2])<.11 or p[1]<.11:
                    continue
                if any(abs(p[1]-a[1])<(r+radius)*.29 and np.linalg.norm(p-a)<(r+radius)*1.18
                       for a,r in occupied):
                    continue
                occupied.append((p,radius))
                z = unit(z+UP*rd.uniform(-.146,.132))
                x = unit(np.cross(UP,z))
                axes = np.column_stack([x,np.cross(z,x),z])
                mount = affine(p-z*radius*.193,axes*radius)
                scene.instance('Bracket'+str(rd.randrange(4)),mount,'Fungi',11,21,True,
                               (rd.random(),rd.random(),rd.random(),1.))
                count += 1
    print('Attached shelf fungi',count,flush=True)
