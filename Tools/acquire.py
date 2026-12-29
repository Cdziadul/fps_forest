"""Fetch the CC0 source scans and textures used in the Godot build. No game networking."""
from pathlib import Path
import json, hashlib, concurrent.futures, requests, time, sys, zipfile
ROOT=Path(__file__).resolve().parents[1]
cache=ROOT/'.build/cache'
cache.mkdir(parents=True,exist_ok=True)
art=ROOT/'ArtSource/PolyHaven'
HEAD={'User-Agent':'Brackenwood/1.0 (Godot environment prototype asset preparation)'}
def fetch(path, url, size=None, md5=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    def ok(p):
        return p.exists() and p.stat().st_size>0 and (not size or p.stat().st_size==size) and (not md5 or hashlib.md5(p.read_bytes()).hexdigest()==md5)
    if ok(path): return path
    tmp=path.with_suffix(path.suffix+'.partial')
    for k in range(3):
        try:
            with requests.get(url,headers=HEAD,stream=True,timeout=(12,90)) as resp:
                resp.raise_for_status()
                with tmp.open('wb') as f:
                    for data in resp.iter_content(256*1024):f.write(data)
            if not ok(tmp): raise RuntimeError('Bad size/hash '+tmp.name)
            tmp.replace(path)
            return path
        except Exception as e:
            if k==2:raise
            time.sleep(1+k)
def index(key):
    return json.loads(fetch(cache/(key+'.json'),'https://api.polyhaven.com/files/'+key).read_bytes())
def download(key,scale,choice):
    files=index(key)
    folder=art/key
    entries={}
    def file(meta,name=None):
        name=name or meta['url'].rsplit('/',1)[-1]
        if '..' in name or ':' in name or name.startswith('/'):raise ValueError(name)
        fetch(folder/name,meta['url'],meta['size'],meta.get('md5'))
        entries[name]={s:meta[s] for s in ('size','url','md5') if s in meta}
    def tex(t):
        if t not in files: return
        d=files[t][scale]
        ext=next(e for e in (('png','jpg') if t.lower().endswith(('alpha','opacity')) else ('jpg','png')) if e in d)
        file(d[ext],'textures/'+d[ext]['url'].split('/')[-1])
    if choice=='mesh':
        meta=files['gltf'][scale]['gltf']
        file(meta)
        for name,v in meta['include'].items():file(v,name)
        for t in files:
            if t.lower().endswith(('alpha','opacity')):tex(t)
    elif choice=='tile':
        for k in ['Diffuse','nor_gl','arm','Displacement']:tex(k)
    else:
        for k in choice.split():tex(k)
    (folder/'files.json').write_text(json.dumps(entries,indent=1))
    print('OK',key,len(entries),round(sum(v['size'] for v in entries.values())/1e6,1),'MB',flush=True)
def moss():
    name='Moss002_2K-JPG'
    p=fetch(cache/(name+'.zip'),'https://ambientcg.com/get?file='+name+'.zip')
    source=ROOT/'ArtSource/ambientCG'
    source.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(p) as z:
        for file in z.namelist():
            if file.endswith(('_Color.jpg','_NormalGL.jpg','_Roughness.jpg','_AmbientOcclusion.jpg','_Displacement.jpg')):
                (source/Path(file).name).write_bytes(z.read(file))
    print('OK',name,flush=True)
jobs=[]
def add(keys,size='2k',use='mesh'):
    jobs.extend((k,size,use) for k in keys.split())
add('fern_02 shrub_sorrel_01 nettle_plant shrub_02 shrub_03 moss_01 grass_medium_02')
add('rock_moss_set_01 rock_moss_set_02 dead_tree_trunk_02','4k')
add('root_cluster_01 root_cluster_02 tree_stump_01 tree_stump_02 dry_branches_medium_01 dead_tree_trunk pine_roots')
add('forest_ground_06 forest_leaves_02 forest_leaves_03 mud_forest roots knotted_pine_bark bark_brown_02 metasequoia_bark','2k','tile')
add('fir_tree_01 pine_tree_01','2k','twig_diff twig_alpha twig_nor_gl twig_arm')
add('tree_small_02','2k','leaves_diff leaves_alpha leaves_nor_gl leaves_arm')
if __name__=='__main__':
    filters=sys.argv[1:]
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        tasks={ex.submit(download,*job):job[0] for job in jobs if not filters or job[0] in filters}
        if not filters or 'moss' in filters:tasks[ex.submit(moss)]='moss'
        failures=[]
        for task in concurrent.futures.as_completed(tasks):
            try: task.result()
            except Exception as e:
                print('FAIL',tasks[task],str(e),flush=True);failures.append(tasks[task])
    if failures:sys.exit(1)
