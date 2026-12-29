"""Static, deterministic diagnostics for the authored forest. Run after assemble.py."""
from forest_floor import *
from composition import VIEWS
from collections import Counter

plan=json.loads((BUILD/'plan.json').read_bytes())
assert all(np.isfinite(v[1:]).all() for v in plan['extra']['views'])
xf=np.fromfile(BUILD/'transforms.bin',dtype='<f4').reshape(-1,16)
counts=Counter()
floating=[]
log_errors=[]
patches=defaultdict(list)
contact_sets={'Sorrel','LeafFall','Talus','Pebbles','Shingle','Riverbed','Twig','Deadfall',
              'Sedges','Herbs','Fronds','Tufts','Thicket','OldGrowth'}
bottoms=defaultdict(list)
geometry=(BUILD/'geometry.bin').open('rb')
points_by_model={}
for section,model,_,_,end,cast,s,offset,n in plan['groups']:
    batch=xf[offset//64:offset//64+n,:12].reshape(-1,3,4)
    counts[section]+=n
    if section=='Deadfall' and model.startswith('dead_tree'):
        mesh=scan('dead_tree_trunk_02' if '02' in model else 'dead_tree_trunk',0,model.endswith('_d'))
        u=(mesh.pos[:,0]-mesh.pos[:,0].min())/np.ptp(mesh.pos[:,0])
        for t in batch:
            x,y,z=transform(mesh.v,t).T
            h=y-footprint(x,z)
            contacts=[float(h[g].min()) for g in (u<.33,u>.67)]
            log_errors.append(max(contacts))
            if min(contacts)>.006:floating.append((model,t[:,3],contacts))
    if section in ('Fronds','Herbs','Sedges','LeafFall','Thicket','Tufts','Sorrel'):
        positions=batch[:,:,3]
        patches[section].append(positions)
    if section in contact_sets:
        # Check the actual rendered vertices as well as the planting origins.
        # Some specimens have an offset root or a raised cut end.
        if model not in points_by_model:
            geometry.seek(plan['models'][model][0])
            vertices,_=struct.unpack('<ii',geometry.read(8))
            points_by_model[model]=np.fromfile(geometry,dtype='<f4',count=vertices*3).reshape(-1,3)
        points=points_by_model[model]
        window=batch[np.max(abs(batch[:,[0,2],3]),axis=1)<26.5]
        for index in range(0,len(window),64):
            transforms=window[index:index+64]
            p=points @ transforms[:,:,:3].transpose(0,2,1)+transforms[:,:,3][:,None,:]
            h=p[:,:,1]-ground_at(p[:,:,0],p[:,:,2])
            bottoms[section].extend(h.min(axis=1))
    assert (np.linalg.det(batch[:,:,:3])>0.).all(), model
geometry.close()
for name,values in sorted(bottoms.items()):
    print(f'{name:<12} {len(values):>6} supports, largest base clearance {max(values)*1000:.2f} mm')
    assert max(values)<.002, (name,'floating specimens',sum(v>=.002 for v in values))
for key,points in patches.items():
    pts=np.concatenate(points)
    interior=np.max(abs(pts[:,[0,2]]),axis=1)<26
    x,y,z=pts[interior].T
    trail=path(x,z)
    deviation=y-footprint(x,z)
    print(f'{key:<12} {len(pts):>6} in world, {len(x):>6} inside rim, {sum(trail<.35):>4} on tread center, max lift {max(deviation):.3f} m')
    assert max(deviation)<.047, key
print('Log contacts',len(log_errors),'largest clearance on either outer third %.3f m'%max(log_errors))
print('Wholly floating logs',len(floating))
for f in floating:print(f)
assert not floating and max(log_errors)<.006
for name,x,z,heading,angle in VIEWS:
    gap=min(math.hypot(x-t[3],z-t[11])-dims[0] for _,t,dims,surface in plan['physics'])
    print(f'{name:20} height {height(x,z):5.2f} m, trunk clearance {gap:5.2f} m')
    if name==VIEWS[0][0]:assert gap>1.
assert counts['Fronds']>600 and counts['LeafFall']>1000
print('Art inspection still required. This only checks placement data.')
