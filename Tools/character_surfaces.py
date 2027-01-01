"""Generate seamless Godot preview maps, in linear space until PNG encoding."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

root = Path(__file__).resolve().parents[1]
out = root/'.build/review/character/2.06'
if '--player' in sys.argv:
    out = root/'Forest/assets/character'
out.mkdir(exist_ok=True, parents=True)
rng = np.random.default_rng(206)
size = 1024
v, u = np.indices((size,size))/size


def grain(radius):
    value = gaussian_filter(rng.normal(size=u.shape), radius, mode='wrap')
    return value/value.std()


def save(name, color, height, rough):
    def write(suffix, values):
        Image.fromarray((np.clip(values,0,1)*255+.5).astype('uint8')).save(out/(name+suffix+'.png'))
    write('_base', np.where(color <= .0031308, color*12.92, 1.055*np.maximum(color,0)**(1/2.4)-.055))
    dx, dy = [np.roll(height,1,i)-np.roll(height,-1,i) for i in (1,0)]
    normal = np.stack([dx,-dy,np.ones_like(dx)],-1)
    write('_normal', .5+.5*normal/np.linalg.norm(normal,axis=-1,keepdims=True))
    write('_rough', rough)


def band(t):
    colors = np.array([[.255,.024,.014],[.082,.009,.008],[.009,.012,.014],[.38,.21,.091]])
    stripes = [0,1,2,0,1,2,1,2,1,0,2,1,0,1,3,1,0]
    return colors[np.take(stripes,np.searchsorted(
        [6,8,11,15,18,28,30,40,43,47,50,52,60,61,62,63],t*72))]


def wave(phase):
    return np.sin(2*np.pi*phase)


fine, mid, broad = grain(.7), grain(3), grain(19)
warp = wave(u*144+.04*mid)
weft = wave(v*144+.04*mid)
plaid = (band(u)+band((-v)%1))*.5
save('cotton', plaid*(1+.078*(warp+weft)+.11*fine+.05*mid)[...,None],
     .12*(warp+weft)+.095*fine,.86+.045*mid)
twill = wave(240*u+120*v+.075*mid)
save('indigo', np.array([.024,.047,.075])*(1+.075*broad+.066*mid+.24*twill+.15*fine)[...,None],
     .15*twill+.065*fine,.81+.05*broad)
wear = np.maximum(mid-1.2,0)
save('hide', np.array([.116,.038,.014])*(1+.26*broad+.14*mid+.11*fine)[...,None]
     +wear[...,None]*[.096,.048,.021],.24*mid+.09*fine,.49+.08*broad+.085*wear)
save('skin', np.array([.80,.74,.67])*(1+.047*broad+.045*mid+.055*fine)[...,None],
     .067*fine+.05*mid,.55+.042*broad+.04*mid)

