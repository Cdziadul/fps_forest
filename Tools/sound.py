"""Assemble the sound library and make a seamless rustle loop for the game."""
import concurrent.futures,json, shutil
from acquire import ROOT,fetch
import numpy as np
import soundfile as sf
from scipy import signal
folder=ROOT/'ArtSource/Audio'
folder.mkdir(parents=True,exist_ok=True)
dest=ROOT/'Forest/assets/sound'
dest.mkdir(parents=True,exist_ok=True)
base='https://raw.githubusercontent.com/StarKnightt/island/master/public/assets/audio/'
sources={f'step_{s}_{i}.ogg':base+f'step_{s}_{i}.ogg' for s in ('grass','leaves','stone','water','wood') for i in range(1,5)}
sources.update({f'amb_{s}.ogg':base+f'amb_{s}.ogg' for s in ('stream',)})
sources['forest.ogg']='https://raw.githubusercontent.com/BrenoBertucci/Terrarium/main/assets/audio/forest.ogg'
def take(name):
    p=fetch(folder/name,sources[name])
    info=sf.info(p)
    a,sr=sf.read(p)
    print(name, round(info.duration,3),info.channels,'peak',round(np.max(abs(a)),3),'RMS',round(np.mean(a*a)**.5,3),flush=True)
    if name.startswith('step'):
        if a.ndim==2:a=a.mean(axis=1)
        start=max(0,np.argmax(abs(a)>np.max(abs(a))*.06)-int(sr*.009))
        a=a[start:]
        n=int(.006*sr)
        a[-n:]*=np.linspace(1,0,n)
        a=a*min(.72/max(np.max(abs(a)),1.e-4), .105/np.mean(a*a)**.5)
        sf.write(dest/(p.stem+'.wav'),a,sr)
    else:shutil.copyfile(p,dest/name)
with concurrent.futures.ThreadPoolExecutor(4) as e:
    list(e.map(take,sources))
(folder/'sources.json').write_text(json.dumps(sources,indent=2))
a,sr=sf.read(folder/'Boughs.wav',always_2d=True)
a=signal.sosfilt(signal.butter(2,62,btype='highpass',fs=sr,output='sos'),a,axis=0)
a=a[int(.44*sr):int(32.21*sr)]
n=int(2.73*sr)
w=np.linspace(0,np.pi/2,n)[:,None]
a=np.concatenate([a[n:-n],a[-n:]*np.cos(w)+a[:n]*np.sin(w)])
a=a*(.78/abs(a).max())
sf.write(dest/'boughs.wav',a,sr,subtype='PCM_16')
print('boughs', len(a)/sr, 'RMS',np.mean(a*a)**.5)


