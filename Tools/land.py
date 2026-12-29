"""Terrain sculpt, surface masks and the hydrology shared by placement, sound and collision."""
from geometry import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image

# The tread comes over a low saddle, contours along the east talus and
# disappears in a ford. The return path cuts behind the oldest cedar.
trace=CubicSpline([-125,-35,-26,-21,-17,-13,-9,-5,-1,3,7,10,14,18,22,26,35,125],
                   [-8,-2,1,4.5,6.2,5.4,3.4,2.2,-.6,.2,1.12,.23,-2.8,-3.04,-4.6,-6.4,-8,-20],bc_type='natural')
def creek(x):
    return -6.72+1.78*np.sin(.211*x+.14)+.77*np.sin(.51*x-.25)+.019*x
def creek_width(x):
    return 1.18+1.92*np.exp(-((x+10.)/5.4)**2)+.26*np.cos(x*.61)+.78*np.exp(-((x-12.)/4.7)**2)
def bank(x,z):
    return np.abs(z-creek(x))-creek_width(x)
def path(x,z):
    main=np.abs(x-trace(z))
    # The side path is overgrown and connects to the stony west viewpoint.
    branch=np.abs(z-(3.5+.56*x+.93*np.sin(x*.65)))
    return np.minimum(main,branch*1.18+.34+np.maximum(x-.45,0)*1.3+np.maximum(-x-17.,0))
def rise(x,z):
    return np.maximum(np.maximum(np.abs(x),np.abs(z))-22.,0.)
def hill(x,z,cx,cz,rx,rz,y):
    return y*np.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
def shape(x,z,detail=True):
    # A broad gallery with irregular slopes, a deep west bank and finger ridges.
    p=path(x,z)
    d=bank(x,z)
    r=rise(x,z)
    h=1.07+.039*z+.012*x+.26*np.cos(.22*x+.23*z)+.19*np.sin(.38*x-.19*z+.65)
    h+=hill(x,z,-11,11,6.,10.,1.55)+hill(x,z,9,12,6.8,8,2.64)
    h+=hill(x,z,4.7,5.8,3.9,3.6,.64)-hill(x,z,-2,2,8.5,5,.75)
    h+=hill(x,z,-20,-2,6.1,11.6,2.9)+hill(x,z,18,2.4,8.,6.,1.45)
    h+=hill(x,z,-5,-18.7,9.9,6.6,2.7)+hill(x,z,14,-21,7.2,9,2.44)
    h+=hill(x,z,3.9,-26.,6.2,9.,1.97)+hill(x,z,-22,-26,10,7,4.5)
    h+=.41*np.sin(x*.091+z*.327+2.3)*smooth(0.,14.,p)
    h+=.13*np.sin(.84*x+.42*z)+.081*np.cos(1.37*z-.25*x)+.043*np.cos(.74*z-1.38*x)
    h=np.maximum(.41,h)
    tread=1-smooth(.26,1.52,p+.13*np.cos(2.4*z-x))
    # Gentle easing near the ford, high banks elsewhere.
    h+=(.65+.85*np.cos(x*.44+z*.31)**2)*smooth(21.,30.,np.maximum(np.abs(x),np.abs(z)))
    h+=smooth(20.,55.,r)*(4.+2.95*np.sin(.196*x+.11*z))+smooth(44.,91.,r)*(6.+5.*np.sin(.19*z-.11*x))
    h+=.06*np.minimum(r,33.)
    h-=tread*.122
    h0=-.225+.035*np.sin(x*3.37-z*1.65)+.031*np.sin(z*5.1+x*.66)
    h0+=.085*tread+.025*np.sin(x+z*2.4)
    bed=h0+.361*smooth(-1.1,.82,d)
    h=bed+(h-.14)*smooth(-.12,5.16,d)
    if detail:
        # Interference at three scales keeps the low silhouettes soft and irregular.
        fine=.026*np.sin(x*3.78+1.42*z)*np.sin(z*3.5+.71*x)+.018*np.sin(x*8.43+z*4.71)
        fine+=.015*np.cos(9.16*z-2.48*x)+.056*np.sin(1.66*x+.31*z)*np.cos(2.04*z-.25*x)
        h+=fine*(1.-.8*tread)
    return h
def masks(x,z):
    p=path(x,z)
    d=bank(x,z)
    n=.5+.22*np.sin(1.6*x+.56*z)*np.cos(z*1.8-.2*x)+.12*np.cos(.5*x+.62*z)
    n+=.12*np.cos(z*4.77+x*1.8)+.09*np.sin(x*4.8-z*1.2)
    a=1-smooth(.08,1.39,p+n*.48-.16)
    wet=1-smooth(-.36,1.03,d+n*.38)
    turf=(1-a)*smooth(.15,.83,n+.13*np.sin(x*1.1-z*.71)+.05)*(1.-wet)
    leaf=(1-a*.88)*smooth(.24,.88,1.-n+.16*np.cos(1.1*z+x*.28))*(1.-wet)
    return np.stack([a,turf,leaf,wet],-1)

# Use one heightfield for walking and placement. The render mesh uses the same samples.
STEP=.125
HALF=32.
AXIS=np.arange(-HALF,HALF+STEP/2,STEP)
XX,ZZ=np.meshgrid(AXIS,AXIS)
HEIGHT=shape(XX,ZZ).astype('f')

def ground_at(x,z):
    """Height on the rendered triangle, including the diagonal of each cell.

    Bilinear interpolation differs by millimetres on rough ground. That is
    enough to raise an entire fallen leaf off the trail.
    """
    s=np.clip((np.asarray(x,dtype=float)+HALF)/STEP,0,len(AXIS)-1)
    t=np.clip((np.asarray(z,dtype=float)+HALF)/STEP,0,len(AXIS)-1)
    i=np.minimum(s.astype(int),len(AXIS)-2)
    j=np.minimum(t.astype(int),len(AXIS)-2)
    u,v=s-i,t-j
    a,b,c,d=HEIGHT[j,i],HEIGHT[j,i+1],HEIGHT[j+1,i],HEIGHT[j+1,i+1]
    return np.where(u+v<=1,a+(b-a)*u+(c-a)*v,d+(b-d)*(1-v)+(c-d)*(1-u))

class Height:
    def __init__(self):
        self.data=HEIGHT
        self.grad=np.gradient(HEIGHT,STEP)
    def __call__(self,x,z):
        if abs(x)>=HALF or abs(z)>=HALF:
            return float(shape(x,z,False))
        i,j=(x+HALF)/STEP,(z+HALF)/STEP
        a,b=int(i),int(j)
        u,v=i-a,j-b
        l=self.data
        return float(l[b,a]*(1-u)*(1-v)+l[b+1,a]*v*(1-u)+l[b,a+1]*(1-v)*u+l[b+1,a+1]*u*v)
    def normal(self,x,z):
        i,j=(x+HALF)/STEP,(z+HALF)/STEP
        if min(i,j)>1 and max(i,j)<len(AXIS)-1:
            b,a=int(j),int(i)
            return unit(vec(-self.grad[1][b,a],1,-self.grad[0][b,a]))
        return UP
height=Height()
def build_terrain(scene):
    axis=np.r_[np.arange(-126,-46,2.),np.arange(-46,-32,.5),AXIS,np.arange(32.5,46.5,.5),np.arange(48,128,2.)]
    x,z=np.meshgrid(axis,axis)
    h=shape(x,z)
    grad=np.gradient(h,axis,axis)
    normals=unit(np.stack([-grad[1],np.ones_like(x),-grad[0]],-1))
    attr=masks(x,z)
    vertices=np.concatenate([np.stack([x,h,z],-1),normals,np.stack([x,z],-1),attr],-1)
    stops=[0,40,68,196,324,452,580,608,len(axis)-1]
    for i,(x1,x2) in enumerate(zip(stops,stops[1:])):
        for j,(z1,z2) in enumerate(zip(stops,stops[1:])):
            a=vertices[z1:z2+1,x1:x2+1]
            f=grid(*a.shape[:2])
            name='Floor_%02d_%02d'%(i,j)
            scene.add_mesh(name,Part(a.reshape(-1,12),f,'floor'))
            scene.instance(name,affine([0.,0.,0.]),'Land',100,0,False)
    heights=HEIGHT[len(AXIS)//2-216:len(AXIS)//2+217,len(AXIS)//2-216:len(AXIS)//2+217]
    heights.astype('<f4').tofile(BUILD/'height.bin')
    scene.extra['land']=[int(len(heights)),STEP]
    # A narrow moving ribbon. Terrain intersects the banks naturally.
    x=np.linspace(-80,80,481)
    t=np.linspace(-1.,1.,9)[:,None]
    z=creek(x)+(creek_width(x)+1.5)*t
    nh=np.zeros_like(z)
    xx=np.broadcast_to(x,z.shape)
    uv=np.stack([xx*.58,z*.58],-1)
    flow=np.stack([np.broadcast_to(np.gradient(creek(x),x),z.shape)*.35+.5,1.-abs(t)+nh,nh+.45,nh+1.],-1)
    v=np.concatenate([np.stack([xx,nh,z,nh,nh+1.,nh],-1),uv,flow],-1)
    scene.add_mesh('Beck',Part(v.reshape(-1,12),grid(*z.shape),'water'))
    scene.instance('Beck',affine([0,0,0]),'Water',100,0,False)
    scene.extra['stream']=[[round(float(a),2),round(float(creek(a)),3)] for a in np.arange(-32,32.1,.5)]
    # Small packed control texture for footfalls at arbitrary positions.
    # Use the identical RGBA semantics as the terrain vertex colors.
    # Walker samples the original linear values at the same 12.5 cm grid.
    pathmap=np.rint(clip(masks(XX,ZZ))*255).astype('B')
    dest=ROOT/'Forest/assets/field'
    dest.mkdir(parents=True,exist_ok=True)
    Image.fromarray(pathmap).save(dest/'surfaces.png')

