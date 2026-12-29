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
    assert (np.linalg.det(batch[:,:,:3])>0.).all(), model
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
assert not floating
for name,x,z,heading,angle in VIEWS:
    gap=min(math.hypot(x-t[3],z-t[11])-dims[0] for _,t,dims,surface in plan['physics'])
    print(f'{name:20} height {height(x,z):5.2f} m, trunk clearance {gap:5.2f} m')
    if name==VIEWS[0][0]:assert gap>1.
assert counts['Fronds']>600 and counts['LeafFall']>1000
print('Art inspection still required. This only checks placement data.')
