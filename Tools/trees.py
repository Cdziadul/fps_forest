"""Procedural old growth. Fir, cedar, alder and broken snags each have their own habit."""
from geometry import *
import random
from functools import lru_cache

# Keep the bole's centre line, in metres, for matching collision to the
# actual lean of each specimen. Crown cards are never used for collision.
STEMS={}

def tube(path,radii,sides,material,seed=0,root=False,stretch=1.0,main=False,cap=False):
    mid=np.array(path,dtype='f')
    r=np.array(radii,dtype='f')[:,None]
    direction=unit(np.gradient(mid,axis=0))
    if main:axis=np.tile(EAST,(len(mid),1))
    else:
        d=unit(mid[-1]-mid[0])
        axis=np.tile(unit(np.cross(d,UP if abs(d[1])<.84 else Z)),(len(mid),1))
    b=unit(np.cross(direction,axis))
    a=unit(np.cross(b,direction))
    l=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))][:,None]
    h=mid[:,1:2]
    # Cross-sections rotate very slightly with height. The strongly fluted base
    # and much weaker ridges high up share a continuous UV seam.
    phase=np.linspace(0,TAU,sides+1)[None,:]+np.sin(l*.41+seed)*.125
    x=np.cos(phase)
    y=np.sin(phase)
    radial_dir=a[:,None,:]*x[:,:,None]+b[:,None,:]*y[:,:,None]
    profile=1.+.074*np.sin(phase*3+seed+l*.3)+.036*np.cos(phase*5.0+seed*3-l*.23)
    if main:
        root_pulse=(.5+.5*np.cos(phase*7+seed+np.sin(phase*3+l*.4)))**2.25
        profile+=.42*root_pulse*np.exp(-np.maximum(0,h)*1.07)
        profile+=.021*np.sin(phase*14+seed*3+np.sin(l*.95))
    elif root:
        profile+=.114*np.cos(phase*4+seed+np.sin(l*2.3))
    surface=mid[:,None,:]+radial_dir*(r*profile)[:,:,None]
    if root:surface[:,:,1]=mid[:,1:2]+(surface[:,:,1]-mid[:,1:2])*1.35
    circum=np.roll(surface[:,:-1],-1,axis=1)-np.roll(surface[:,:-1],1,axis=1)
    circum=np.concatenate([circum,circum[:,0:1]],axis=1)
    normals=unit(np.cross(circum,np.gradient(surface,axis=0)))
    vtx=surface.reshape(-1,3)
    ny=normals.reshape(-1,3)
    width=max(1,round(r[min(4,len(r)-1),0]*TAU/1.48)) if main else (max(.26,min(r[0,0]*5.4,1.0)))
    u=np.tile(np.linspace(0,width,sides+1)[None,:],(len(mid),1))
    uv=np.stack([u+seed*.178+np.sin(l*.45)*.056,-l/stretch+.069*np.sin(phase*2+seed+l*.36)+seed],-1).reshape(-1,2)
    ao=(.64+.36*smooth(-.2,1.18,vtx[:,1])) if root or main else np.ones(len(vtx))
    moss=(1-smooth(.35,3.45,vtx[:,1])) if main else np.full(len(vtx),1.0 if root else .06)
    wave=(.097*smooth(5.,25.,vtx[:,1])) if not root else np.zeros(len(vtx))
    attr=np.stack([moss,ao,np.full(len(vtx),.43+.12*sin(seed)),wave],axis=1)
    f=grid(len(mid),sides+1,True)
    values=np.column_stack([vtx,ny,uv,attr]).astype('f')
    if cap:
        n=len(values)
        ring=values[-sides-1:-1].copy()
        ring[:,3:6]=direction[-1]
        ring[:,6:8]=np.stack([x[-1,:-1],y[-1,:-1]],axis=1)*.27+.4
        point=np.mean(ring,axis=0)
        point[:3]-=direction[-1]*r[-1,0]*.25
        point[9]=.1
        capidx=n+np.stack([np.arange(sides),(np.arange(sides)+1)%sides,np.full(sides,sides)],1)
        values=np.vstack([values,ring,point])
        f=np.vstack([f,capidx])
    return Part(values,f,material)

def spray(p,q,width,side,bank,sag,style,tile,hue,grade):
    """Fold the shoot around its midrib. Crown normals describe the whole bough."""
    axis=unit(q-p)
    up=unit(np.cross(axis,side))
    if up[1]<0:up=-up
    cross=side*math.cos(bank)+up*math.sin(bank)
    rows=(0,.45,1.) if grade==0 else (0,1.)
    across=(-1.,0.,1.) if grade==0 else (-1.,1.)
    ao,hue0=(.76,.52) if style=='fir' else (.79,.58)
    arr=[]
    for t in rows:
        mid=p*(1-t)+q*t-UP*(sag*4*t*(1-t))
        for u in across:
            # Attach the basal edge at the branch. Let the leafy end droop.
            v=mid+cross*(u*width*(.39+.13*t))-UP*(abs(u)*width*.109*t)
            nn=unit(up*.61+UP*.46+cross*(.46*u)+axis*(t*.54-.13))
            flex=(.12+.61*t+.16*abs(u)*t)
            tx=(tile%2+(.5+u*.499))*.5
            ty=(tile//2+.993-.99*t)*.5
            arr.append([*v,*nn,tx,ty,flex,ao+t*(1-ao),hue,1.])
    return Part(np.array(arr,dtype='f'),grid(len(rows),len(across)),style)

@lru_cache(None)
def species(kind,variant,lod):
    rd=random.Random((137 if kind=='fir' else 392 if kind=='cedar' else 605 if kind=='alder' else 800)+variant*931)
    u=rd.uniform
    # Canonical diameter 1.18 m at breast height for cathedral trees.
    broad=kind=='alder'
    snag=kind=='snag'
    r=.14 if broad else .59
    height=(8.3 if broad else 32.0) if not snag else u(5.1,12.)
    hue=u(.16,.88)
    skin='bark_brown_02' if broad or snag else ('metasequoia_bark' if kind=='cedar' else 'knotted_pine_bark')
    offset=u(0,TAU)
    lean=radial(offset)*u(.14,.32) if broad else radial(offset)*u(.008,.095)
    pulse=u(.45,.88) if broad else u(.17,.82)
    def center(y):
        sway=pulse*(1-math.exp(-y*.4))
        return UP*y+lean*y+vec(sin(y*(.83 if broad else .235)+offset)*sway,0,cos(y*(.63 if broad else .32)+offset)*sway*.7)
    def rad(y):
        trunk=r*(.96-.938*(max(y,0.)/(height if not snag else 30.))**1.1)
        return trunk+r*.65*math.exp(-max(0,y)*1.49)
    rings=[-.84,-.18,.07,.28,.55,.9,1.36,2,2.8,3.7,4.8,6.2,7.9,9.7,12.1,14.6,17,20,23,26,29,31]
    if broad:
        rings=[-.4,-.04,.2,.55,1.,1.6,2.2,2.7,3.1,3.7,4.4,5,5.8,6.5,7.4,8.]
        if lod==0:rings=sorted(rings+[(v+w)*.5 for v,w in zip(rings,rings[1:])])
    if lod==1:rings=rings[::2]
    if lod==2:rings=rings[::4]
    rings=[v for v in rings if v<height-.05]+[height]
    sides=([16,8,5] if broad else [44,16,7])[lod]
    if snag:sides=[30,11,7][lod]
    bole=tube([center(y) for y in rings],[rad(y) for y in rings],sides,skin,offset,main=True,stretch=u(2.18,3.3) if not broad else 1.66,cap=snag)
    STEMS[kind,variant,lod]=np.array([[y,*center(y),rad(y)] for y in rings])
    if snag:
        rows=len(rings)
        delta=np.array([u(-.85,.43) for _ in range(sides)])
        delta=np.append(delta,delta[0])
        bole.v[(rows-1)*(sides+1):rows*(sides+1),1]+=delta
        bole.v[rows*(sides+1):rows*(sides+1)+sides,1]+=delta[:-1]
    wood=[bole]
    crowns=[]
    sun_sprays=[]
    # Ground-following roots are authored separately in world space.
    if not broad:
        # Broken lower branch collars with occasional long bleached forks.
        nstubs=[18,9,1][lod] if not snag else 11
        for j in range(nstubs):
            y=u(1.8 if snag else 2.75,min(height-.2,18.8))
            d=radial(offset+2.38*j)
            side=radial(offset+2.38*j+pi*.5)
            l=u(.13,.49) if j%5 or y<5.6 else u(.67,1.78)
            s=rad(y)
            p=center(y)+d*s*.68
            t=p+d*(s*.34)+UP*u(-.03,.11)
            reach=l*(.73 if snag else .52) if l<.6 else l*.85
            q=t+d*reach+UP*u(-.63,.78)*reach+side*u(-.44,.41)*reach
            thick=u(.035,.096)
            bend=(q+t)*.5+UP*u(-.25,.09)*reach+side*u(-.15,.19)*reach
            tip=thick*(u(.26,.68) if l<.6 else u(.045,.17))
            collar_seed=u(0,8)
            if (j+variant)%4==0 and l<.6 and not snag:continue
            end=tube([p,t,bend,q],[thick*1.86,thick*1.18,thick*.71,tip],7 if lod==0 else 4,skin,collar_seed,stretch=.94,cap=lod==0)
            if lod==0 and l<.6:
                splinters=np.sin(np.arange(7)*TAU*3/7+collar_seed)*tip*.93
                end.v[24:32,:3]+=np.r_[splinters,splinters[0]][:,None]*d
                end.v[32:39,:3]+=splinters[:,None]*d
            wood.append(end)
            if l>1.05 and lod==0:
                fork=bend
                wood.append(tube([fork,fork+side*.22+d*.17+UP*.19,q+side*.40+UP*.35],[thick*.5,thick*.22,.006],5,skin,j,stretch=1.4))
        if not snag:
            nlimbs=[77,52,32][lod]
            skirt=u(.27,.50) if kind=='fir' else u(.33,.55)
            for i in range(nlimbs):
                t=(i+u(0,.87))/nlimbs
                y=height*(skirt+t*(1-skirt)*.981)
                a=offset+2.39996*i+u(-.24,.24)
                direction=radial(a)
                side=radial(a+pi*.5)
                length=u(3.12,5.38)*(1-t**1.68)**.72+.35
                if kind=='fir':length*=.82
                p=center(y)
                bend=u(-.28,.08) if kind=='cedar' else u(-.24,.21)
                q=p+direction*length+UP*(length*bend+.3+t*.58)+side*u(-.61,.61)
                dip=length*u(.06,.24)
                middle=(p+q)*.5-UP*dip
                if lod<2:
                    w=.043+.057*(1-t)
                    if lod==0:
                        bow=lambda v:p*(1-v)+q*v-UP*dip*4*v*(1-v)
                        wood.append(tube([bow(v) for v in [0,.24,.51,.73,.92]],[w,w*.72,w*.51,w*.30,.012],5,skin,a,stretch=1.56))
                    else:
                        wood.append(tube([p,middle,middle*.27+q*.73],[w,w*.51,.014],4,skin,a,stretch=1.56))
                start=p*.83+middle*.17
                end=q+direction*.58
                grade=0 if lod==0 and i%4==0 else 1
                width=length*u(.44,.78)+.30
                # Split out a few complete shoots, not random individual
                # triangles. Their moving silhouettes break up light in the
                # sun window without closing the opening over the valley.
                needles=sun_sprays if lod<2 and (i+3*variant)%7==2 else crowns
                needles.append(spray(start,end,width,side,u(-.53,.53),dip,'fir',rd.randrange(4),hue,grade))
                repeats=2 if lod==0 else 1 if lod==1 else 1
                for j in range(repeats):
                    sign=(-1 if j%2==0 else 1)
                    t0=u(.44,.76) if j<2 else u(.64,.92)
                    root=(1-t0)*p+t0*q-UP*dip*(4*t0*(1-t0))
                    tip=root+direction*length*u(.19,.5)+side*width*u(.18,.54)*sign+UP*u(-.75,.85)
                    needles.append(spray(root,tip,width*u(.45,.77),side,sign*u(.5,1.26),dip*.47,'fir',rd.randrange(4),hue,1))
    else:
        # Spreading understory trees, forked high enough to preserve eye-level views.
        for j in range([16,13,9][lod]):
            y=height*(.18+.76*(j+u(.21,.97))/16.)
            p=center(y)
            ang=2.42*j+offset+u(-.25,.25)
            axis=radial(ang)
            tangent=radial(ang+pi*.5)
            length=u(1.68,3.48)*(1-.47*(y/height)**2)
            q=p+axis*length+UP*u(.54,2.34)
            knee=(p+q)*.5+UP*u(-.51,.22)+tangent*u(-.6,.6)
            spread=knee-(p+q)*.5
            def arc(t):
                curl=tangent*sin(t*TAU+ang)*.069+UP*sin(t*TAU*1.65+ang)*.048
                return p*(1-t)+q*t+4*t*(1-t)*(spread*.90+curl)
            start_radius=u(.037,.081)
            samples=np.linspace(0.,1.,[8,5,3][lod])
            wood.append(tube([arc(t) for t in samples],.006+start_radius*(1-samples)**1.2,7 if lod==0 else 5,skin,u(0,7.),stretch=1.65))
            for k in range([7,5,3][lod]):
                start=arc(.42+k*.09)
                angle=ang+u(-1.27,1.27)
                d=radial(angle)
                side=radial(angle+pi*.5)
                turn=d*u(.48,.91)+UP*u(.22,.97)
                end=start+turn
                if lod<2:wood.append(tube([start,start+turn*.41+side*.051-UP*.043,end],[.018,.01,.004],4,skin,float(k)))
                for s in ([-1,0,1] if lod==0 else [-1,1]):
                    e=end+d*u(.22,.91)+side*s*u(.53,.94)+UP*u(-.56,.84)
                    crowns.append(spray(start+turn*.32,e,u(.87,1.67),side,u(-1.17,1.17),u(-.23,.36),'alder',rd.randrange(4),u(.36,.96),0 if lod==0 and k%3==0 else 1))
    parts=[combine(wood)]
    if crowns:parts.append(combine(crowns))
    if sun_sprays:parts.append(combine(sun_sprays))
    return parts

def register_trees(scene):
    def get(kind,num,lod):
        key=f'{kind}_{num}_{lod}'
        if key not in scene.species:scene.add_mesh(key,species(kind,num,lod))
        return key
    return get
