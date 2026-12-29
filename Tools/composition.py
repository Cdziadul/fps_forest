"""Sightlines, silhouettes, and large objects. Coordinates are kept here to art-direct the walk."""
from land import *
from trees import register_trees, STEMS
import random
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import ImageDraw

SUN=unit(vec(.316,.545,-.779))
VIEWS=[
    # Ground x, z, compass heading (degrees right of north), eye pitch.
    ['01_Trailhead',-3.4,18.7,15.5,-3.0],
    ['02_Cathedral',-.55,11.1,13.5,8.0],
    ['03_Mossbank',-4.65,1.74,-38.,-6.],
    ['04_Ford',1.18,-3.54,61.,-10.],
    ['05_Cedars',5.35,-13.7,-152.,-3.],
    ['06_Crown',-2.86,15.3,-32.,56.],
]
# kind, x, z, diameter scale, height scale, yaw. The largest stems bracket
# the trail but leave a long, off-centre view through two smaller openings.
LANDMARKS=[
('cedar',-6.95,15.18,1.82,1.27,1.10),('fir',.69,15.0,1.37,1.08,2.2),
('fir',-7.65,17.2,.74,.89,3.7),('cedar',-1.3,21.5,1.59,1.05,2.64),
('cedar',-5.05,9.65,1.25,1.05,2.8),('fir',-6.3,8.72,.65,.94,4.73),
('cedar',4.85,8.7,1.79,1.12,2.9),('fir',6.62,6.9,.93,.95,2.1),
('fir',6.,14.5,.94,1.12,.4),('snag',-8.48,12.0,.88,.68,.51),
('cedar',-3.06,4.73,1.66,1.12,1.4),('fir',-2.3,6.67,.61,.9,3.4),
('fir',-9.14,4.37,.89,1.,.3),('cedar',-11.78,5.13,1.18,1.22,4.06),
('cedar',4.75,.8,1.21,1.04,.1),('fir',6.4,2.37,.72,.92,1.51),
('cedar',-4.21,-3.34,1.07,1.26,2.39),('snag',-2.47,-3.67,.71,.7,1.73),
('cedar',-10.82,-4.23,1.75,1.24,2.4),('fir',-12.82,-3.34,1.,.99,.88),
('cedar',10.66,-.77,1.33,1.15,1.8),('cedar',9.17,-10.76,1.36,1.11,1.42),
('cedar',.09,-11.89,1.45,1.24,1.2),('fir',-1.98,-12.53,.79,.88,.23),
('snag',-13.69,-14.65,.7,.86,.98),('cedar',-16.3,-16.1,1.64,1.21,.67),
('cedar',-19.72,11.71,1.65,1.15,1.67),('cedar',13.36,17.8,1.49,1.,.08),
('alder',-8.86,6.47,1.17,1.13,2.5),('alder',2.73,10.44,.72,.63,3.3),
('alder',-6.68,.89,1.08,1.08,2.32),('alder',6.87,-2.29,1.14,1.,4.75),
('alder',-7.27,-11.68,1.13,1.,2.24),('alder',-10.1,-13.8,1.42,1.,1.16),
('alder',-13.7,-2.,.94,.98,4.99),('alder',-16.99,2.12,.96,1.13,3.4),
('alder',9.46,9.94,.94,.81,.19),('alder',-7.54,20.9,1.23,.94,2.25),
]
# Mossy glacial erratics set the scale in the frontal view, retaining walls on the north,
# and a small breakwater where the bend meets the old growth.
HERO_ROCKS=[
    (-.25,13.61,.89,0,.85),(-.63,14.53,.52,3,1.66),(-.29,12.35,.43,2,.28),
    (3.5,8.95,1.04,3,1.77),(4.2,7.64,1.06,5,.65),(2.97,7.92,.61,2,4.67),
    (3.08,6.36,.71,0,.11),(-4.25,5.09,.61,5,.85),(-6.44,6.07,.93,0,4.26),
    (-2.02,1.6,.67,2,.69),(-1.99,2.55,.31,3,1.46),(5.69,-.43,.83,4,.2),
    (-7.6,-3.61,1.21,1,5.07),(-8.53,-4.4,.95,4,.91),(-6.71,-4.27,.53,3,2.44),
    (9.4,-3.86,.88,1,.13),(7.9,-4.38,.45,2,1.72),(-2.21,-7.46,.58,0,2.08),
    (10.82,-10.38,1.34,0,.87),(-4.97,-14.31,1.52,3,1.61),(-3.63,-14.84,1.53,2,2.18),
    (16.,14.7,1.94,3,.8),(-11.5,17.54,1.44,4,1.45),(-13.59,17.,1.33,5,2.32),
]
# End points for nurse logs. Thin snags also point toward the creek bend.
LOGS=[
    (-8.97,14.25,-3.55,11.11,.83),(-5.01,7.84,-9.72,5.85,.54),
    (7.81,4.65,2.56,3.25,.72),(-13.2,-4.92,-6.9,-9.96,.82),
    (-12.65,-2.27,-9.61,-4.72,.5),(8.31,-3.63,9.62,-8.74,.62),
    (-.61,-12.53,3.57,-14.66,.84),(10.7,14.68,13.5,8.32,.58),
    (-17.,13.79,-14.5,7.66,.84),(17.96,-14.94,13.73,-17.26,.87),
    (-17.53,22.84,-11.6,23.87,.78),(-6.62,-20.8,-11.42,-18.6,.8)
]

class Grove:
    def __init__(self,sc):
        self.sc=sc
        self.rd=random.Random(113813)
        self.rng=np.random.default_rng(5642)
        self.get=register_trees(sc)
        self.trees=[]
        self.rocks=[]
        self.logs=[]
        self.spaces=[]
        self.faces={'wood':[],'stone':[]}
        self.counts=defaultdict(int)
        sc.extra['views']=VIEWS
        sc.extra['sun']=SUN.tolist()
    def tint(self,weight=None):
        u=self.rd.uniform
        return (u(.15,.93),u(.05,.95),u(.02,.94),weight if weight is not None else u(.15,.95))
    def clear(self,x,z,r,margin=0.):
        for a,b,s in self.spaces:
            if (a-x)**2+(b-z)**2 < (s+r+margin)**2:return False
        return True
    def tree(self,kind,x,z,width,size,angle,lod):
        sc=self.sc
        var=self.counts[kind]%(5 if lod==0 else 3 if lod==1 else 2)
        self.counts[kind]+=1
        key=self.get(kind,var,lod)
        radius=(.14 if kind=='alder' else .59)*width
        y=height(x,z)-.041
        t=affine([x,y,z],yaw(angle)*[width,size,width])
        tint=self.tint()
        distance=max(abs(x),abs(z))
        cast=lod<2 and distance<38.
        # Group the overhead branches separately. Conifers outside the central
        # sun window cast dappled shadow, with all near alder leaves active.
        if lod<2 and len(sc.species[key])>1:
            crown_key=key+'_crown'
            if crown_key not in sc.species:
                sc.add_mesh(crown_key,sc.species[key][1])
                if len(sc.species[key])==3:
                    sc.add_mesh(key+'_sprays',sc.species[key][2])
                sc.species[key]=[sc.species[key][0]]
        if key+'_crown' in sc.species:
            crossing=abs(x*(-SUN[2])+(z-7.)*SUN[0])
            selfshade=(kind=='alder' or size<.5 or (crossing>8.6 and tint[0]<.41))
            sc.instance(key+'_crown',t,'Canopy',17,0,cast and selfshade,tint)
            if key+'_sprays' in sc.species:
                sc.instance(key+'_sprays',t,'SunSprays',17,0,cast,tint)
        sc.instance(key,t,'OldGrowth' if lod<2 else 'Silhouette',15 if lod<2 else 34,0 if lod<2 else 127,cast,tint)
        self.trees.append((x,z,radius,kind,size,lod))
        if max(abs(x),abs(z))<37.:
            self.spaces.append((x,z,radius*.99))
        if max(abs(x),abs(z))<27:
            # Short overlapping collars follow the stem at ankle, torso and
            # eye height. A straight vertical pole missed leaning alders.
            stem=STEMS[kind,var,lod]
            levels=[-.72,.39,.96,1.67,2.4,3.22,4.26]
            for bottom,top in zip(levels,levels[1:]):
                h=max(.22,(bottom+top)*.5)
                if bottom>stem[-1,0]*size:break
                dx,dz,r0=[np.interp(h/size,stem[:,0],stem[:,i]) for i in (1,3,4)]
                offset=t[:,:3]@vec(dx,0.,dz)
                r0*=width*(1.03 if bottom<0 else 1.04)
                sc.collision([x+offset[0],y+(top+bottom)*.5,z+offset[2]],'cylinder',
                             [r0,top-bottom+.015],ground='wood')
    def grow(self):
        for kind,x,z,width,size,angle in LANDMARKS:self.tree(kind,x,z,width,size,angle,0)
        # A Poisson-like distribution with deliberate openings along the trail and sun vector.
        u=self.rd.uniform
        for k in range(3):
            limit=[31.,50.,104.][k]
            points=[]
            for i in range([1250,1500,4500][k]):
                x,z=u(-limit,limit),u(-limit,limit)
                r=max(abs(x),abs(z))
                if k>0 and r<[0.,30.75,49.75][k]:continue
                if x*x+z*z>104**2:continue
                margin=3.86 if k==0 else 3.5 if k==1 else 4.65
                if k==0:
                    if path(x,z)<2.14 or bank(x,z)<1.52:continue
                    if -10.5<x<7.6 and -5.<z<21.:continue
                    if hill(x,z,-11.,-8.,7,5,1)>.32:continue
                    if min([(x-a)**2+(z-b)**2 for a,b,*_ in HERO_ROCKS])<2.5:continue
                    if not self.clear(x,z,u(2.46,3.9)):continue
                if any((x-a)**2+(z-b)**2<margin**2 for a,b in points):continue
                # Make a hole in the upper canopy where the window of direct light travels.
                s=x*SUN[0]+(z-5.)*SUN[2]
                side=x*(-SUN[2])+(z-5.)*SUN[0]
                opening=(s>14. and s<61. and -8.<side<6.)
                if opening and u(0,1)<.78:continue
                points.append((x,z))
                species0=self.rd.choices(['cedar','fir','snag'],weights=[44,49,7])[0]
                width=u(.58,1.16)*(1.22 if u(0,1)<.15 else 1.)
                size=u(.78,1.1)
                if opening:size*=.77
                if (k==0 and r>20) or k==1:lod=1
                elif k==0:lod=0
                else:lod=2
                self.tree(species0,x,z,width,size,u(0,TAU),lod)
        # Younger trees grow in overlapping families on the margins of the tall stand.
        for i in range(605):
            x,z=u(-54,54),u(-54,54)
            r=max(abs(x),abs(z))
            if r<28:
                if -8.4<x<6 and -11<z<20:continue
                if path(x,z)<2.4 or bank(x,z)<1.1 or not self.clear(x,z,1.72):continue
                if u(0,1)<.31:continue
            if r>=28 and i%3==1:continue
            kind='alder' if u(0,1)<.71 else 'fir'
            scale=u(.48,1.27) if kind=='alder' else u(.16,.47)
            self.tree(kind,x,z,scale,scale*u(.86,1.15),u(0,TAU),1 if r<32 else 2)
        print('Stand composition',dict(self.counts),flush=True)
    def collide(self,obj,xf,tag):
        self.faces[tag].append(transform(obj.v,xf)[obj.f[:,::-1]].astype('f'))
    def boulder(self,x,z,size,num=None,angle=None,hero=False,splinter=False):
        u=self.rd.uniform
        y=height(x,z)
        if num is None:num=self.rd.randrange(6 if not splinter else 5)
        name='rock_moss_set_02' if splinter else 'rock_moss_set_01'
        if splinter and num==3:num=2
        angle=u(0,TAU) if angle is None else angle
        scale=vec(size*u(.78,1.13),size*u(.77,1.24),size*u(.81,1.18))
        orient=tilt(unit(height.normal(x,z)+UP*.75))@yaw(angle)@pitch(u(-.26,.26))@roll(u(-.22,.22))
        xf=affine([x,y-size*(.098 if splinter else .04),z],orient*scale)
        near=max(abs(x),abs(z))<26.6
        far=not hero and (not near or size<.75 or splinter)
        end=(18 if size<.16 else 28 if size<.33 else 52 if size<.62 else 0)
        obj=self.sc.draw_scan(name,num,far,xf,'Pebbles' if size<.24 else 'Talus',10,end,size>.16,self.tint())
        r=size*(.71 if splinter else 1.04)
        if size>.22:
            self.spaces.append((x,z,r*.82))
            self.rocks.append((x,z,r))
        if size>.25 and near:self.collide(scan(name,num,True),xf,'stone')
    def fallen(self,a,b,c,d,width,small=False):
        key='dead_tree_trunk' if small else 'dead_tree_trunk_02'
        y0=height(a,b)
        y1=height(c,d)
        start=vec(a,y0,b)
        end=vec(c,y1,d)
        x=unit(end-start)
        direction=np.cross(x,UP)
        m=np.column_stack([x,unit(np.cross(direction,x)),unit(direction)])
        span=np.linalg.norm(end-start)
        midpoint=.5*(start+end)
        # Embed at least one end of the log and let the middle bridge small hollows.
        off=(.072 if small else .215)*width
        midpoint[1]+=off
        scale=vec(span/(3.04 if small else 4.05),width,width)
        xf=affine(midpoint,m*scale)
        far=max(abs(midpoint[0]),abs(midpoint[2]))>21 or small
        # The origins of the photogrammetry meshes are near the thicker end.
        # Fit a rigid resting angle against the *underside* of each scan.
        # Two separated contact patches cannot hover even across a narrow ravine.
        from forest_floor import footprint
        vertices=scan(key,0,far).pos
        u=(vertices[:,0]-vertices[:,0].min())/np.ptp(vertices[:,0])
        contact=[np.where(u<.33)[0],np.where(u>.67)[0]]
        inset=.014 if small else .044
        for _ in range(4):
            points=transform(vertices,xf)
            delta=points[:,1]-footprint(points[:,0],points[:,2])
            left,right=[indices[np.argmin(delta[indices])] for indices in contact]
            xa,xb=vertices[left,0]*scale[0],vertices[right,0]*scale[0]
            angle=np.clip((delta[left]-delta[right])/(xb-xa),-.33,.33)
            midpoint[1]-=float(delta[left]-xa*(delta[right]-delta[left])/(xb-xa))+inset
            m=m@roll(angle)
            xf=affine(midpoint,m*scale)
        self.sc.draw_scan(key,0,far,xf,'Deadfall',12,42 if small else 0,True,self.tint())
        self.logs.append((a,b,c,d,width))
        if max(abs(a),abs(b),abs(c),abs(d))<29:
            self.collide(scan(key,0,True),xf,'wood')
        for t in np.linspace(.06,.94,max(2,int(span/.46))):
            p=start*(1-t)+end*t
            self.spaces.append((p[0],p[2],(.12 if small else .31)*width))
    def mass(self):
        u=self.rd.uniform
        for x,z,size,n,angle in HERO_ROCKS:self.boulder(x,z,size,n,angle,True)
        for a,b,c,d,width in LOGS:self.fallen(a,b,c,d,width)
        for a,b,c,d,width in [(-1.68,8.3,-4.77,7.92,1.2),(3.55,12.,2.22,8.93,1.37),
                                (-3.82,15.35,-5.96,14.74,.74),(3.01,.16,.44,-2.25,1.09),
                                (-11.52,-1.57,-9.8,-4.95,1.31),(7.18,-10.12,4.64,-9.14,1.2)]:
            self.fallen(a,b,c,d,width,True)
        # Boulders and nurse logs on an irregular raised rim break sight of the boundary.
        for k in range(4):
            for j in range(17):
                w=u(1.,2.48)
                p=yaw(k*pi*.5)@vec(-25+j*3+u(-.94,.94),0,u(24.15,27.12))
                x,_,z=p
                if bank(x,z)<.8:continue
                if j%4==1:
                    delta=yaw(k*pi*.5)@vec(u(3.95,6.74),0,u(-1.07,1.07))
                    self.fallen(x-delta[0]*.5,z-delta[2]*.5,x+delta[0]*.5,z+delta[2]*.5,u(1.24,1.8))
                elif self.clear(x,z,.28):self.boulder(x,z,w)
        for j in range(119):
            x,z=u(-37,37),u(-37,37)
            if path(x,z)<2.3 or bank(x,z)<2.65 or (abs(x)<8.5 and -8.<z<20.):continue
            n=self.rd.randrange(2,5)
            for m in range(n):
                a,b=x+u(-2,2),z+u(-2,2)
                sz=u(.31,1.22)*(1.3 if max(abs(x),abs(z))>25 else 1.)
                if self.clear(a,b,.33*sz) and path(a,b)>1.57:self.boulder(a,b,sz)
        # Rounded stones define the stream. The ford itself stays walkable.
        for _ in range(460):
            x=u(-38,38)
            side=self.rd.choice([-1,1])
            z=creek(x)+side*(creek_width(x)+u(-.77,.95))
            sz=u(.15,.74)
            # Keep the tread clear of ankle-high, jagged colliders on the exit
            # bank. Small, partly buried shingle reads as part of the ground.
            if path(x,z)<1.52:sz*=.25
            if self.clear(x,z,.4*sz):self.boulder(x,z,sz,splinter=True)
        for i in range(22):
            x=u(-27,27)
            z=creek(x)+u(-.7,.7)
            if path(x,z)>1.68 and self.clear(x,z,.45):self.boulder(x,z,u(.24,.68))
        # Infrequent washed-out root plates and old stumps.
        for i,(x,z,s) in enumerate([(-5.09,14.39,1.27),(2.61,5.9,1.16),(-6.36,-2.49,1.47),
                (-9.49,18.64,1.41),(-.54,-9.37,1.67),(14.8,-.67,1.2),(-16.,-.88,1.78),
                (1.82,18.59,1.13),(10.8,-16.1,1.53),(-12.44,-14.45,1.43),(-6.1,-20,1.8)]):
            name='tree_stump_0'+str(1+i%2)
            xf=affine([x,height(x,z)+.008,z],tilt(height.normal(x,z))@yaw(u(0,TAU))*s)
            self.sc.draw_scan(name,0,False,xf,'Deadfall',12,39,True,self.tint())
            self.collide(scan(name,0,True),xf,'wood')
            self.spaces.append((x,z,.42*s))
        for x,z,s,r in [(-11.3,11.38,1.04,1.56),(13.2,7.16,1.25,.24),(-11.81,-11.72,.92,3.17),
                        (1.46,-19.81,1.14,2.17),(-16.51,18,.88,2.87)]:
            xf=affine([x,height(x,z)-.27*s,z],tilt(height.normal(x,z))@yaw(r)*s)
            self.sc.draw_scan('root_cluster_01',0,False,xf,'Deadfall',12,46,True,self.tint())
            self.collide(scan('root_cluster_01',0,True),xf,'wood')
            self.spaces.append((x,z,1.03*s))
        for tag,arr in self.faces.items():
            a=np.concatenate(arr,axis=0).astype('<f4')
            a.tofile(BUILD/(tag+'.bin'))
            print(tag,len(a),'collision triangles',flush=True)
    def draw_plan(self):
        size=960
        def f(x,z):return round(size*.5+x*15),round(size*.5+z*15)
        raw=clip((HEIGHT+1.)/6.)
        mx=masks(XX,ZZ)
        pixels=(np.array([49,68,46])+raw[:,:,None]*np.array([115,101,62])+mx[:,:,0:1]*np.array([81,48,37]))
        pixels[HEIGHT<0]=[63,124,128]
        im=Image.fromarray(pixels.astype('B')).resize((size,size))
        g=ImageDraw.Draw(im)
        for x,z,r in self.rocks:
            g.ellipse([f(x-r,z-r),f(x+r,z+r)],fill='#808476',outline='#464742')
        for x,z,r,k,*_ in self.trees:
            g.ellipse([f(x-r,z-r),f(x+r,z+r)],'#bb7952' if k=='cedar' else '#272820')
        for a,b,c,d,w in self.logs:g.line([f(a,b),f(c,d)],fill='#946a47',width=max(2,int(w*9)))
        for name,x,z,a,tilt0 in VIEWS:
            g.line([f(x,z),f(x+sin(math.radians(a))*4,z-cos(math.radians(a))*4)],fill='#ffe0a3',width=2)
            g.ellipse([f(x-.25,z-.25),f(x+.25,z+.25)],'#fff6e3')
        g.rectangle([f(-25,-25),f(25,25)],outline='#c2bda5')
        im.save(CACHE/'review/layout.png')
