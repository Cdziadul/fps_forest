"""Move glTF action time origins from Blender frame 1 to playback time zero."""
import json
from pathlib import Path
import struct

path = Path(__file__).resolve().parents[1]/'Forest/assets/character/lumberjack.glb'
data = bytearray(path.read_bytes())
length = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20+length])
for clip in doc['animations']:
    frames = {'Idle': 121, 'Walk_InPlace': 33}[clip['name']]
    for index in {s['input'] for s in clip['samplers']}:
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        assert a['type'] == 'SCALAR' and a['componentType'] == 5126
        assert a['count'] == frames and 'byteStride' not in view
        offset = 28 + length + view.get('byteOffset',0) + a.get('byteOffset',0)
        times = struct.unpack_from(f'<{frames}f', data, offset)
        assert all(abs(t-times[0]-i/30) < 1e-6 for i,t in enumerate(times))
        struct.pack_into(f'<{frames}f', data, offset, *(i/30 for i in range(frames)))
        a['min'], a['max'] = [0], [(frames-1)/30]
        print(clip['name'], frames, a['min'], a['max'])
# Keep the binary chunk and all view offsets in place.
header = json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
assert len(header) <= length
data[20:20+length] = header.ljust(length)
path.write_bytes(data)
