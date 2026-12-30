"""Where the boat's name stands on the wheelhouse of the models that did not say it themselves (29.12.2026, steg 308): on the front of the roof's brim,
over the panes (Jonas 11.11.2026: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»). The game's own search over the panes
(vessel3d.js houseFront) took the wall under the brim on these five, where the brim hides half the letters and the rest runs down onto the panes' frames.

    name_house(model)                 the anchors' nameHouse: [bottom row, top row] from the reader's left, who stands ahead
    python3 tools/boats/nameplaces.py            writes the places into the exported models (src/data/boat-<model>.b64, the scene's extras
                                      anchors.nameHouse) without exporting them again: the meshes stay as they are, byte for byte
    python3 tools/boats/nameplaces.py find       finds the places on the exported models again (needs numpy) and writes nameplaces.json

Needs no Blender. A model exported again by its script gets the same place from nameplaces.json."""
import os, sys, json, base64, struct
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); SRC = os.path.join(HERE, 'nameplaces.json')
WIDTH = {'teinekat': 0.70, 'juksebat': 0.62, 'garnsjark': 0.70, 'snurrevad11': 0.76, 'snurrevad15': 0.92}      # half the strip's breadth: as far as the brim still faces ahead
TALL, OFF, N = 0.20, 0.008, 16                                 # the strip's greatest height; how far it stands out from the brim; its pieces

def table(): return {k: v for k, v in json.load(open(SRC)).items() if not k.startswith('_')}
def name_house(model): return [[list(p) for p in row] for row in table()[model]]
def read(model):
    path = os.path.join(ROOT, 'src', 'data', 'boat-%s.b64' % model); b = base64.b64decode(open(path).read()); L, T = struct.unpack('<II', b[12:20]); assert T == 0x4E4F534A
    return path, json.loads(b[20:20 + L]), b[20 + L:]

def patch(model):
    path, js, rest = read(model); js['scenes'][0]['extras']['anchors']['nameHouse'] = name_house(model); j = json.dumps(js, separators=(',', ':')).encode()
    while len(j) % 4: j += b' '
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + len(rest)) + struct.pack('<II', len(j), 0x4E4F534A) + j + rest
    open(path, 'w').write(base64.b64encode(out).decode()); return name_house(model)[0][0], name_house(model)[1][-1]

def find(model):
    """the brim's front over the panes, by rays from ahead against the near version's mesh"""
    import numpy as np
    _, j, rest = read(model); bn = rest[8:]; CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5122: np.int16, 5120: np.int8, 5121: np.uint8}; A = j['scenes'][0]['extras']['anchors']; e = A['eye']
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; t = np.dtype(CT[a['componentType']]); return np.ndarray((a['count'], c), t, bn, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or c * t.itemsize, t.itemsize)).astype(float) / (np.iinfo(t).max if a.get('normalized') else 1)
    def idx(i):                                                   # a list of corners, plain or told as steps (mellom.mjs told)
        d = acc(i).astype(int).ravel()
        if j['accessors'][i].get('extras', {}).get('hi'):
            hi = 0
            for k, v in enumerate(d.tolist()): d[k] = x = hi - v; hi = max(hi, x + 1)
        return d.reshape(-1, 3)
    def mesh(name):
        n = next(q for q in j['nodes'] if q.get('name') == name); s, o = np.array(n.get('scale', [1, 1, 1])), np.array(n.get('translation', [0, 0, 0])); return np.concatenate([(acc(p['attributes']['POSITION']) * s + o)[idx(p['indices'])] for p in j['meshes'][n['mesh']]['primitives']])
    T, G = mesh('lod0'), mesh('glass'); n = np.cross(G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; c = G.mean(1); m = (n[:, 2] < -0.45) & (c[:, 2] < e[2] + 0.2) & (c[:, 2] > e[2] - 5) & (abs(c[:, 1] - e[1]) < 1.6); top, zg = G[m][:, :, 1].max(), c[m][:, 2].min()
    def ray(x, y):
        a, b, d = T[:, 0], T[:, 1], T[:, 2]; k = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); ok = abs(k) > 1e-10; k = np.where(ok, k, 1); u = ((x - a[:, 0]) * (d[:, 1] - a[:, 1]) - (d[:, 0] - a[:, 0]) * (y - a[:, 1])) / k; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / k
        z = a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (d[:, 2] - a[:, 2]); z = z[ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (z > zg - 1.2) & (z < zg + 1.0)]; return float(z.min()) if len(z) else None
    ys = [top + 0.005 * i for i in range(140)]; mid = [min(z for z in (ray(0.02, y), ray(-0.03, y)) if z is not None) for y in ys if ray(0.02, y) is not None]
    a = next(i for i in range(1, len(mid)) if mid[i] < mid[i - 1] - 0.08); b = next((i for i in range(a + 6, len(mid) - 1) if mid[i + 1] > mid[i] + 0.022), len(mid) - 1); y0, y1 = ys[a] + 0.014, ys[b] - 0.012
    if y1 - y0 > TALL: ym = (y0 + min(y1, y0 + TALL * 1.35)) / 2; y0, y1 = ym - TALL / 2, ym + TALL / 2
    w = WIDTH[model]; X = [w - 2 * w * k / N for k in range(N + 1)]; sl = (ray(0.02, y1) - ray(0.02, y0)) / (y1 - y0); nz = -1 / (1 + sl * sl) ** 0.5; ny = -sl * nz
    # (the strip is flat from row to row: over a knee in the brim it is lifted as much as the knee stands out of that flat)
    lift = OFF + max(0.0, *((ray(x, y0) + (ray(x, y1) - ray(x, y0)) * f - ray(x, y0 + (y1 - y0) * f)) * -nz for x in X for f in (0.06, 0.12, 0.18, 0.25, 0.5, 0.75, 0.9)))
    return [[[round(x, 3), round(y + ny * lift, 3), round(ray(x, y) + nz * lift, 3)] for x in X] for y in (y0, y1)]

if __name__ == '__main__':
    if 'find' in sys.argv:
        d = {'_': 'steg 308 (29.12.2026): where the name stands on the wheelhouse of the models whose scripts do not say it: on the front of the roof brim, [bottom row, top row] of [x, y, z] from the reader left (the boat starboard side), in the game frame (x starboard, y up from the waterline, z aft). Found on the exported meshes by python3 tools/boats/nameplaces.py find; written into them by python3 tools/boats/nameplaces.py; read by the boat scripts anchors().'}
        for m in WIDTH: d[m] = find(m)
        open(SRC, 'w').write('{\n' + ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in d.items()) + '\n}\n')
    for m in sorted(table()): print(m, *patch(m)) if 'find' not in sys.argv else print(m, name_house(m)[0][0], name_house(m)[1][0], name_house(m)[0][N // 2])
