"""Prepare GPU texture sets. RGB + cutout, XY tangent normal + roughness + relief.
All color math except the explicit sRGB pack is linear in the game shaders.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage as ndi
from concurrent.futures import ThreadPoolExecutor
import sys, random, math, json
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'ArtSource/PolyHaven'
OUT=ROOT/'Forest/assets/surfaces'
OUT.mkdir(parents=True,exist_ok=True)
# Names are also used in the shader material library.
SIZES={
    'fern_02':2048, 'shrub_sorrel_01':1024, 'shrub_02':1024, 'shrub_03':1024,'nettle_plant':1024,
    'grass_medium_02':1024, 'moss_01':512,
    'rock_moss_set_01':4096, 'rock_moss_set_02':2048,
    'dry_branches_medium_01':1024, 'tree_stump_01':2048,'tree_stump_02':2048,
    'root_cluster_01':2048,'root_cluster_02':2048,'pine_roots_a':1024,'pine_roots_b':1024,
    'dead_tree_trunk':2048,'dead_tree_trunk_02':4096,
    'bark_brown_02':2048,'metasequoia_bark':2048,'knotted_pine_bark':2048,
    'forest_ground_06':2048,'forest_leaves_02':2048,'forest_leaves_03':2048,'mud_forest':2048,
    'moss':2048
}
def image(a):
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def save(im, name):
    im.save(OUT/(name+'.png'),compress_level=2)
def pack(name):
    dim=SIZES[name]
    if name=='moss':
        paths=list((ROOT/'ArtSource/ambientCG').glob('*.jpg'))
    else:
        folder=name if name not in ('pine_roots_a','pine_roots_b') else 'pine_roots'
        paths=list((SRC/folder/'textures').glob(name+'_*'))
    def form(what,mode='RGB',default=None):
        choices=[p for p in paths if any(tok in p.name for tok in what.split())]
        if not choices:return default
        im=Image.open(choices[0]).convert(mode)
        if im.size!=(dim,dim):im=im.resize((dim,dim),Image.Resampling.LANCZOS)
        return im
    albedo=form('_diff _Color')
    normal=form('_nor_gl _NormalGL')
    arm=form('_arm')
    rough=arm.getchannel('G') if arm else form('_rough _Roughness','L')
    ao=arm.getchannel('R') if arm else form('_AmbientOcclusion','L')
    height=form('_disp _Displacement','L',Image.new('L',(dim,dim),128))
    cut=form('_alpha _opacity','L')
    if ao is not None:
        # Occlusion stays separate from the sun/moisture calculations except in the finest cracks.
        ao0=np.asarray(ao,dtype='float32')
        if ao0.mean()>80:
            out=np.asarray(albedo)*(.76+.24/255*ao0[:,:,None])
            albedo=image(out)
    if cut is not None:albedo.putalpha(cut)
    save(albedo,name+'_c')
    if rough is None:rough=Image.new('L',(dim,dim),204)
    packed=Image.merge('RGBA',(normal.getchannel(0),normal.getchannel(1),rough,height))
    save(packed,name+'_n')
    print('Packed',name,dim,flush=True)

def thicket(key):
    """Build new crown atlases from scanned twigs using two orders of branching.
    Each quadrant holds a different specimen, pointing along the -v axis.
    """
    fir=key=='fir'
    src=SRC/('fir_tree_01' if fir else 'tree_small_02')/'textures'
    al=Image.open(next(src.glob('*_diff_*'))).convert('RGBA')
    alpha=Image.open(next(src.glob('*_alpha_*'))).convert('L')
    al.putalpha(alpha)
    def crop(rect):
        x0,y0,x1,y1=rect
        return al.crop(tuple(round(z*2048/768) for z in (x0,y0,x1,y1)))
    if fir:
        twigs=[crop(e) for e in [(143,30,333,239),(504,26,733,280),(295,190,480,306),(271,306,492,592),(492,333,738,636)]]
        # guard against specks from adjacent UV islands
        for i,t in enumerate(twigs):
            mask=np.array(t.getchannel(3))
            labels,n=ndi.label(mask>55,structure=np.ones((3,3)))
            counts=np.bincount(labels.ravel())
            tag=np.argmax(counts[1:])+1
            good=ndi.binary_dilation(labels==tag,iterations=4)
            t.putalpha(image(mask*good))
    else:
        # The final shoot on the leaf atlas. Constrain the UV region on each side of the twig.
        cut=Image.new('L',al.size)
        blades=[
            [(215,194),(208,150),(207,110),(217,84),(258,41),(304,56),(292,112),(281,144),(264,166),(246,181)],
            [(213,254),(197,247),(176,208),(147,188),(125,178),(76,179),(62,185),(61,213),(83,249),(119,270),(158,276),(171,273),(200,259),(214,259)],
            [(220,332),(236,319),(240,290),(253,257),(331,192),(375,192),(390,274),(324,344),(260,326)],
            [(221,402),(203,396),(196,359),(155,333),(128,334),(91,338),(78,343),(79,377),(100,403),(145,424),(177,423),(207,406),(221,408)],
            [(226,482),(247,476),(252,445),(283,415),(334,405),(389,410),(404,422),(400,449),(390,470),(372,484),(336,499),(274,501),(249,484)],
            [(235,546),(213,533),(196,512),(167,498),(127,496),(94,509),(75,529),(79,554),(104,579),(140,588),(182,581),(211,553)],
            [(227,624),(249,621),(275,639),(315,643),(355,636),(382,606),(383,581),(361,560),(312,550),(264,568),(248,613),(226,614)],
            [(230,661),(211,656),(186,623),(151,614),(109,617),(87,638),(90,664),(130,691),(181,686),(212,666),(233,669)]]
        scale=lambda pt:(round((pt[0]+576)*2048/1152),round(pt[1]*2048/1152))
        brush=ImageDraw.Draw(cut)
        for blade in blades:brush.polygon(list(map(scale,blade)),fill=255)
        brush.line(list(map(scale,[(213,197),(212,255),(224,332),(221,391),(231,478),(229,546),(231,675),(236,730)])),fill=255,width=10)
        al.putalpha(image(np.minimum(np.array(alpha),np.array(cut))))
        twigs=[crop((396,22,660,486))]
    R=random.Random(7234+(8 if fir else 0))
    rd=R.uniform
    atlas=Image.new('RGBA',(2048,2048))
    for tile in range(4):
        im=Image.new('RGBA',(1024,1024))
        ink=ImageDraw.Draw(im)
        dx=rd(-85,85)
        d0=rd(-30,30)
        def spine(t):
            return np.array([512+t*dx+math.sin(t*math.pi*1.4)*d0,1008-t*834])
        def line(p,q,w,k=1):
            ink.line([tuple(p),tuple(q)],fill=tuple(int(v*k) for v in (87,69,45))+(255,),width=max(1,int(w)))
        def stamp(p,q,w=1,lit=1):
            x,y=q-p
            ang=math.atan2(x,-y)
            tw=R.choice(twigs)
            h=max(4,int(np.hypot(x,y)))
            width=max(4,int(h*tw.width/tw.height*w))
            tx=tw.resize((width,h),Image.Resampling.LANCZOS)
            if rd(0,1)<.5:tx=tx.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            tex=np.asarray(tx,dtype='float32').copy()
            shade=rd(.84,1.18)*lit
            tint=rd(.93,1.09)
            tex[:,:,:3]*=np.array([tint*shade,shade,.94*shade])
            tx=image(tex).rotate(-math.degrees(ang),Image.Resampling.BICUBIC,expand=True)
            cx,cy=(p+q)*.5
            im.alpha_composite(tx,(int(cx-.5*tx.width),int(cy-.5*tx.height)))
        count=R.randint(9,13) if fir else R.randint(6,9)
        for i in range(24):
            line(spine(i/24),spine((i+1)/24),12.5-i*.44,.84+i*.008)
        for j in range(count):
            for sign in (-1,1):
                t=(j+rd(.12,.90))/count*.94+.025
                p=spine(t)
                spread=rd(.7,1.1)*(1-.49*t)
                length=rd(295,433)*(1-.55*t**2)
                phi=sign*spread
                direction=np.array([math.sin(phi),-math.cos(phi)])
                sideways=np.array([direction[1],-direction[0]])
                curve=rd(-.18,.18)
                def lateral(t):
                    return p+direction*t*length+sideways*length*curve*t*t
                for seg in range(6):
                    line(lateral(seg/7),lateral((seg+1)/7),5.6-seg*.62,.83)
                for k in range(5 if fir else 3):
                    frac=(k+rd(.5,1.2))/(6.5 if fir else 4.3)
                    side=1 if k%2==0 else -1
                    q=lateral(frac)
                    size=rd(87,158) if fir else rd(132,223)
                    a=phi+side*rd(.34,1.15)
                    if not fir:line(q,q+np.array([math.sin(a),-math.cos(a)])*size*.24,2)
                    stamp(q,q+np.array([math.sin(a),-math.cos(a)])*size,rd(.72,1.26),.81+.33*frac)
                tip=lateral(1)
                stamp(lateral(.62),tip+direction*rd(45,74),rd(.9,1.13),1.14)
            p=spine(t)
            stamp(p,p+np.array([rd(-78,78),-rd(138,204)]),rd(.85,1.3),.96)
        stamp(spine(.88),spine(1)+np.array([rd(-65,65),-142]),1,1.14)
        # Fit the highest shoots without cutting a straight edge at the cell boundary.
        b=im.getbbox()
        im=im.crop(b)
        im.thumbnail((987,996),Image.Resampling.LANCZOS)
        atlas.alpha_composite(im,((tile%2)*1024+(1024-im.width)//2,(tile//2)*1024+1016-im.height))
    save(atlas,key+'_c')
    print('Crown',key,flush=True)

def noise():
    rng=np.random.default_rng(2877)
    shape=(512,512)
    samples=[]
    for first in (6,18,50,104):
        f=np.zeros(shape)
        for n in range(5):
            w=int(first*(2**n))
            if w>512:break
            f+=ndi.zoom(rng.normal(size=(w,w)),512/w,mode='grid-wrap',grid_mode=True)*(.55**n)
        samples.append(np.minimum(255,np.maximum(0,f*39+128)))
    save(image(np.stack(samples,axis=-1)),'microclimate')
if __name__=='__main__':
    keys=sys.argv[1:]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(pack,[k for k in SIZES if not keys or k in keys]))
    for key in ['fir','alder']:
        if not keys or key in keys:thicket(key)
    if not keys or 'noise' in keys:noise()
    if not keys or 'litter' in keys:
        # A single leaf mapped to a curved six-sided mesh. The leaf is deliberately
        # solid so its midrib still reads when it subtends only a few pixels.
        surface=SRC/'tree_small_02'/'textures'
        leaf=Image.open(next(surface.glob('*_diff_*'))).convert('RGB')
        leaf=leaf.crop(tuple(round(k*2048/1152) for k in (576+237,553,576+384,646)))
        save(leaf,'litter_c')
