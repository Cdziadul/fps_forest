"""Scatter botanical colonies and detailed foreground litter with species-specific habitat."""
from forest_floor import *
from scipy.spatial import cKDTree
from scipy.ndimage import zoom

def grasses(variant):
    # Arcing blade ribbons, connected to very short fibrous blades at the crown.
    rng=random.Random(89+variant*212)
    u=rng.uniform
    verts=[]; faces=[]
    count=20 if variant==1 else 14
    wind=radial(u(0,TAU))
    for i in range(count):
        a=u(0,TAU)
        h=u(.084,.29) if variant else u(.06,.195)
        w=u(.0038,.0097)
        d=radial(a)
        side=radial(a+pi*.5+u(-.79,.79))
        angle=u(.23,1.16)
        stalk=radial(u(0,TAU))*u(.006,.115)*1.29
        c=u(.24,.96); dry=u(.05,.92) if variant else u(.25,1.)
        rows=3 if i%4==1 else 2
        offset=len(verts)
        for j in range(rows):
            t=j/rows
            center=stalk+d*t**1.7*h*angle+UP*(t*h-.023)+wind*t**2*.027
            n=unit(d+UP*(.2+t*.77))
            width=w*(1.-t*.64)
            for k in (-1,1):
                p=center+k*side*width
                verts.append([*p,*n,(k+1)*.5,1.-t,t,c,dry,1.])
            base=offset+j*2
            faces.append([base,base+2,base+1])
            if j<rows-1:faces.append([base+1,base+2,base+3])
        verts.append([*(stalk+d*h*angle+UP*(h-.024)+wind*.04),*unit(UP+d*.38),.5,0.,1.,c,dry,1.])
    return Part(np.array(verts,'f'),np.array(faces,'i'),'blade')

def leaflet(variant):
    # A convex curled fallen leaf. UVs follow the scan of an alder blade.
    rng=random.Random(71+variant)
    u=rng.uniform
    arr=[]
    for t in (0,.28,.58,.84,1.):
        x=t-.5
        r=max(.025,sin(t*pi)**.68)*.334
        for j in (-1,0,1):
            y=abs(j)*.056*sin(t*pi)+x*x*.27
            normal=unit(vec(-x*.61,1.,-j*.33))
            # The midrib runs from the lower left to the upper right.
            arr.append([x,y,r*j,*normal,.50+x*.89,.49+.31*sin(t*pi)*j-.26*x,0.,.87,.5,1.])
    return Part(np.array(arr,'f'),grid(5,3,True),'litter')

class Carpet:
    def __init__(self,grove):
        self.g=grove
        self.sc=grove.sc
        self.rd=random.Random(55827)
        self.rng=np.random.default_rng(77127)
        self.solid=np.array(grove.spaces)
        self.kd=cKDTree(self.solid[:,:2])
        self.report=defaultdict(int)
    def candidates(self,n,side,d0,d1,habitat,margin=.0,water=.0):
        rng=self.rng
        x,z=rng.uniform(-side,side,(2,n))
        tread=path(x,z)
        y=shape(x,z)
        distance,item=self.kd.query(np.column_stack([x,z]),k=4)
        gap=(distance-self.solid[item,2]*.91).min(axis=1)
        region=bank(x,z)
        eligible=(gap>margin)&(tread>d0)&(tread<d1)&(y>water)
        # Each species has its own correlated scale and slope preference.
        phase=habitat*1.53
        patch=.54+.19*np.sin(1.02*x+.19*z+phase)+.16*np.cos(1.76*z-.64*x+phase)
        patch+=.12*np.sin(.48*z-.54*x-phase)+.087*np.cos(4.32*x+2.72*z)
        if habitat==0: # bracken favors damp hollows
            patch+=.15*np.exp(-(region/2.7)**2)-.12
        elif habitat==1: # shrubs at the fringes
            patch+=smooth(14,26,np.maximum(abs(x),abs(z)))*.26-.19
        elif habitat==2: # sorrel by mossy rocks
            patch+=.17*np.exp(-(gap/.62)**2)-.15
        elif habitat==3: # hair grass edges
            patch+=.27*np.exp(-((tread-1.15)/.68)**2)-.1
        elif habitat==4: # litter banks and exposed roots
            patch+=.26*np.exp(-((tread-.97)/.61)**2)-.09
        idx=np.where(eligible & (rng.uniform(size=n)<clip(patch)))[0]
        return zip(x[idx],z[idx],tread[idx],gap[idx],patch[idx])
    def plant(self,x,z,scale,k,n,sec,end,cast,distant=False,ground=.0,alignment=.65,hue=None):
        u=self.rd.uniform
        y=height(x,z)
        axis=unit(height.normal(x,z)*alignment+UP*(1-alignment))
        mat=tilt(axis)@yaw(u(0.,TAU))@pitch(u(-.146,.14))@roll(u(-.106,.106))
        xf=affine([x,y+ground,z],mat*vec(scale,scale*u(.86,1.16),scale*u(.86,1.13)))
        custom=(u(.16,.86),u(.01,.99),u(.15,.87),u(.05,.97)) if hue is None else hue
        if k in ('blade','litter'):
            key=k+str(n)
            if k=='litter':
                # Settle the lowest curl on the local terrain triangle. Keep
                # the tip and raised margins above the surface on uneven tread.
                p=transform(self.sc.species[key][0].v,xf)
                clearance=p[:,1]-ground_at(p[:,0],p[:,2])
                xf[1,3]-=float(clearance.min())+.0007
            self.sc.instance(key,xf,sec,7,end,cast,custom)
        else:
            self.sc.draw_scan(k,n,distant,xf,sec,9 if end<26 else 12,end,cast,custom)
        self.report[sec]+=1
    def add_ferns(self):
        u=self.rd.uniform
        # Compose overlapping skirts at the trailhead and below the main blocks of stone.
        heroes=[(-4.28,16.6,1.62),(-4.92,16.39,2.12),(-5.28,15.66,1.67),(-4.47,14.45,1.3),
                (-4.5,12.47,1.96),(-4.04,12.87,1.2),(-3.67,10.37,1.46),
                (-1.46,16.2,2.04),(-1.41,15.55,1.54),(-1.56,14.78,1.15),
                (-.94,16.73,1.47),(-.55,13.42,1.66),(1.68,10.96,1.75),
                (2.42,7.42,1.74),(2.22,6.13,1.18),(2.3,4.73,1.56),(-1.,5.47,1.78),
                (-1.88,3.47,1.6),(-2.6,-.08,1.72),(-3.66,-2.85,1.54),
                (-5.37,.79,1.53),(-6.06,.18,1.14),(-7.84,-.13,1.7),(3.6,-3.34,1.39),
                (-2.22,11.79,1.74),(-2.83,11.20,1.42),(-3.12,11.8,1.55),(-2.81,10.1,1.33),
                (-1.25,17.4,1.94),(-5.1,17.75,1.45),(-5.62,16.93,1.92),(-4.18,15.42,1.35),
                (1.54,12.95,1.77),(1.06,11.76,1.42),(.29,12.22,1.27),(-.53,8.48,1.54),
                (-.2,7.72,1.27),(-1.24,6.44,2.01),(1.64,2.57,1.81),(1.64,-1.06,1.29),
                (5.13,-3.54,1.52),(4.28,-3.17,1.11),(-3.16,-4.73,1.73),(-.74,-5.44,1.44),
                (-2.3,-4.87,1.44),(-4.8,-4.88,1.94),(-9.6,-3.83,1.24),(-10.11,-3.67,1.66),
                (3.14,-8.93,1.35),(5.49,-8.57,1.55),(-9.24,-3.36,1.73)]
        for i,(x,z,s) in enumerate(heroes):
            self.plant(x,z,s,'fern_02',i%2,'Fronds',32,True,ground=-.012)
        for x,z,pathgap,gap,value in self.candidates(4750,34.4,.72,100,0,.02,.11):
            size=u(.78,1.86)*(.76+.27*min(1.,value+.2))
            if pathgap<1.16:size*=.69
            species=self.rd.choices([0,1,2,3],[4,3,2,1])[0]
            less=max(abs(x),abs(z))>=24.5 or size<1.22 or self.rd.random()<.37
            self.plant(x,z,size,'fern_02',species,'Fronds',31 if not less else 26,True,less,ground=-.016)
            if value>.67 and self.rd.random()<.48:
                self.plant(x+u(-.32,.32),z+u(-.37,.37),size*.72,'fern_02',3,'Fronds',22,False,True,ground=-.01)
    def add_shrubs(self):
        u=self.rd.uniform
        for x,z,pg,gap,v in self.candidates(1530,38.,1.62,100,1,.11,.12):
            size=u(.53,1.23)
            if abs(x)<5.7 and -4.1<z<20.:size*=.62
            if (x-2.68)**2+(z+3.06)**2<.42:size*=.57
            if max(abs(x),abs(z))>22.:size*=1.2
            self.plant(x,z,size,'shrub_02',self.rd.randrange(4),'Thicket',42,True,max(abs(x),abs(z))>19.,-.056,.25)
        for x,z,pg,gap,v in self.candidates(2010,29.,.86,100,1,.11,.091):
            s=u(.79,1.68)
            for j in range(self.rd.randint(1,4)):
                self.plant(x+u(-.28,.28),z+u(-.28,.28),s*u(.65,1.06),'shrub_03',self.rd.choice([0,2]),'Herbs',20,False,True,-.025,.39)
        for x,z,pg,gap,v in self.candidates(2520,29.,.66,100,2,.05,.046):
            s=u(1.36,2.67)
            self.plant(x,z,s,'nettle_plant',self.rd.choice([0,4]),'Herbs',16,False,True,.0,.51)
    def add_carpet(self):
        u=self.rd.uniform
        for n in range(2):
            self.sc.add_mesh('blade'+str(n),grasses(n))
        for x,z,pg,gap,v in self.candidates(17400,31.5,.33,100,3,-.12,.031):
            n=int(self.rd.random()>.46)
            s=u(.62,1.63)*(.64+.48*min(1.,v+.22))*(min(1.,pg*.91))
            if s<.38:continue
            self.plant(x,z,s,'blade',n,'Sedges',19,False,False,.0,.74)
            if v>.46:
                for _ in range(self.rd.randint(1,3)):
                    self.plant(x+u(-.28,.28),z+u(-.31,.31),s*u(.49,.94),'blade',n,'Sedges',14,False,False,0.,.75)
        for x,z,pg,gap,v in self.candidates(7900,29.5,.54,100,2,-.06,.022):
            self.plant(x,z,u(.68,1.89),'grass_medium_02',self.rd.choice([1,3]),'Tufts',16,False,True,-.012)
        for x,z,pg,gap,v in self.candidates(4180,28.5,.42,100,2,-.07,.048):
            if v<.35:continue
            for k in range(self.rd.randint(2,8)):
                # Specimen 1 is a detached sprig. These two scans have a
                # stem that reaches the origin and can be planted directly.
                self.plant(x+u(-.23,.23),z+u(-.23,.23),u(1.24,3.13),'shrub_sorrel_01',self.rd.choice([2,5]),'Sorrel',12.5,False,False,-.006,.83)
    def details(self):
        u=self.rd.uniform
        self.sc.add_mesh('litter0',leaflet(0))
        for x,z,pg,gap,v in self.candidates(16100,28.,0,100,4,-.1,.038):
            if pg<.31 and u(0,1)>.34:continue
            hue=(u(.21,.91),u(.1,.87),u(.02,.94),u(.04,.95))
            self.plant(x,z,u(.052,.147),'litter',0,'LeafFall',13,False,False,0.,.98,hue)
        for x,z,pg,gap,v in self.candidates(1490,29.,.32,100,4,.03,-.18):
            n=self.rd.choice((0,1))
            self.plant(x,z,u(.09,.39),'dry_branches_medium_01',n,'Twig',12,False,True,.003,.99)
        for x,z,pg,gap,v in self.candidates(2160,28.,0,100,4,-.03,-.2):
            self.plant(x,z,u(.012,.094),'rock_moss_set_02',self.rd.choice([0,1]),'Shingle',10.5,False,True,-.005,.96)
        for i in range(1460):
            x=u(-29.,29.)
            z=creek(x)+u(-1.,1.)*(creek_width(x)+.45)
            self.plant(x,z,u(.064,.263),'rock_moss_set_02',self.rd.choice([0,1,2]),'Riverbed',17,False,True,-.016,1.)
    def margins(self):
        # Uneven islands of low shrubs continue across the outer slopes.
        # They read as a second tier below the distant unshadowed trunks.
        # Use an independent seed so the playable plants never move.
        rd=random.Random(64024)
        u=rd.uniform
        for _ in range(810):
            x,z=u(-55,55),u(-55,55)
            r=max(abs(x),abs(z))
            if r<29.5 or r>52 or bank(x,z)<.7:continue
            thicket=.50+.26*sin(x*.59+z*.15)+.21*cos(z*.53-x*.16)
            if rd.random()>thicket+.21:continue
            for j in range(rd.randint(2,5)):
                a,b=x+u(-1.85,1.85),z+u(-1.85,1.85)
                if bank(a,b)<.36:continue
                s=u(1.21,2.48)*(.74+.46*thicket)
                h=float(shape(a,b))-.145*s
                xf=affine([a,h,b],yaw(u(0.,TAU))@roll(u(-.21,.21))*vec(s,s*u(.69,1.),s))
                self.sc.draw_scan('shrub_02',rd.choice([0,1,2]),True,xf,'Margins',15,74,False,
                                  (u(.12,.8),u(.02,.98),u(.16,.73),u(.1,.9)))
                self.report['Margins']+=1
    def finish(self):
        self.add_ferns()
        self.add_shrubs()
        self.add_carpet()
        self.details()
        self.margins()
        print('Ground layer',dict(self.report),flush=True)
