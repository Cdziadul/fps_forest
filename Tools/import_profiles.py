"""Create deterministic import profiles after the engine has assigned resource UIDs."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]/'Forest/assets'
for f in root.rglob('*.import'):
    params={}
    if f.name.endswith('.png.import'):
        packed=f.name.endswith('_n.png.import')
        alpha=f.name.endswith('_c.png.import') and f.name.startswith(('fir_','alder_','fern_','nettle_','moss_01','shrub_','grass_','litter_'))
        if f.parent.name=='surfaces':
            params={'compress/mode':2,'compress/high_quality':True,
                    'compress/normal_map':2, 'compress/channel_pack':1 if packed else 0,
                    'mipmaps/generate':True,'detect_3d/compress_to':0,'process/fix_alpha_border':alpha,
                    'mipmaps/preserve_alpha_test_coverage':alpha,'mipmaps/alpha_test_threshold':0.39}
        else:
            params={'compress/mode':0, 'mipmaps/generate':f.parent.name=='character', 'compress/normal_map':2,
                    'detect_3d/compress_to':0,'process/fix_alpha_border':False}
    elif f.name.endswith('.ogg.import'):params={'loop':True}
    elif f.name.endswith('boughs.wav.import'):params={'edit/loop_mode':2,'compress/mode':0}
    elif f.name.endswith('.wav.import'):params={'compress/mode':0}
    raw=f.read_text(encoding='utf-8')
    orig=raw
    for k,val in params.items():
        raw=re.sub(r'^'+re.escape(k)+r'=.*$',k+'='+str(val).lower(),raw,flags=re.M)
    if raw!=orig:
        f.write_text(raw,encoding='utf-8',newline='\n')
        print(f.name)
