# Which of a building's thin layers lies outermost (steg 320, 29.12.2026). A sign's letters stand 5-15 mm out from its board, the board 2-7 cm out
# from the wall, a gate's slats 2 cm out from the gate. The depth buffer tells that apart near by, but at 300 m its steps are 2 cm and at 450 m 5 cm
# (24 bits, the near plane 25 cm from the eye), and the letters and the gates flickered. So every triangle says how many layers it has under it
# (0-3), in the two top bits of the surface's byte (`<part>.fl` COLOR_0.r; the surfaces are 0-16), and the surfaces' program draws a layer a hair
# nearer for each (07b-byggflater.js FLATE_VS): a hair by the depth buffer's own steps, so it is nothing near by and enough far off.
#   python3 tools/harbour/lagrang.py            the models in src/data/ as they are (it may be run again: the bits are set anew)
#   byggkit.write_glb does the same with every model it exports
import os, sys, json, struct, base64
import numpy as np
G, GAP, MAXR = 0.03, 0.045, 3   # m: the grid the layers are looked for in, and how close two of them are


def rang(T):
    """T (n, 3, 3), a part's triangles in metres: how many layers each has close under it, 0-3. Faces along the model's axes only (walls, signs, gates, decks)"""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); L[L == 0] = 1; n = n / L[:, None]; R = np.zeros(len(T), np.uint8)
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        for sg in (1, -1):
            K = np.where(n[:, ax] * sg > 0.985)[0]
            if len(K) < 2: continue
            C, Z, W = [], [], []
            for k in K:
                q = T[k][:, o]; i0, j0 = np.floor(q.min(0) / G).astype(int); i1, j1 = np.ceil(q.max(0) / G).astype(int)
                X, Y = np.meshgrid((np.arange(i0, i1) + 0.5) * G, (np.arange(j0, j1) + 0.5) * G, indexing='ij'); a, b, d = q
                e = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1])
                if abs(e) < 1e-12: continue
                u = ((b[1] - d[1]) * (X - d[0]) + (d[0] - b[0]) * (Y - d[1])) / e; v = ((d[1] - a[1]) * (X - d[0]) + (a[0] - d[0]) * (Y - d[1])) / e; I = (u >= 0) & (v >= 0) & (u + v <= 1)
                if not I.any(): continue
                z = (u * T[k][0, ax] + v * T[k][1, ax] + (1 - u - v) * T[k][2, ax]) * sg; ii, jj = np.where(I); C.append((ii + i0 + 40000).astype(np.int64) * 100000 + jj + j0 + 40000); Z.append(z[I]); W.append(np.full(len(ii), k))
            if not C: continue
            C = np.concatenate(C); Z = np.concatenate(Z); W = np.concatenate(W); S = np.lexsort((Z, C)); C, Z, W = C[S], Z[S], W[S]
            # up through each cell's layers, the innermost first: one more for a layer close over the last, the same for one in the same plane, 0 after a gap
            r = np.zeros(len(C), np.uint8); same = np.r_[False, C[1:] == C[:-1]]; g = np.r_[9.0, Z[1:] - Z[:-1]]; near = same & (g < GAP); step = near & (g > 4e-4)
            for _ in range(24):
                q = np.where(near, np.minimum(np.r_[0, r[:-1]] + step, MAXR), 0).astype(np.uint8)
                if (q == r).all(): break
                r = q
            np.maximum.at(R, W, r)
    return R


def glb(f):
    u = bytearray(base64.b64decode(open(f).read())); jl = struct.unpack('<I', u[12:16])[0]; return u, json.loads(u[20:20 + jl]), 28 + jl


def felt(J, i, b0):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    return b0 + v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or n * np.dtype(T).itemsize, a['count'], T, n


def les(u, F):
    o, st, c, T, n = F; return np.ndarray((c, n), T, buffer=bytes(u[o:o + st * (c - 1) + n * np.dtype(T).itemsize]), strides=(st, np.dtype(T).itemsize))


def delt(L):
    """the parts' layers: L {name: triangles}. The windows (glass) stand in the walls (lod0): looked at as one"""
    R = {k: rang(T) for k, T in L.items() if k not in ('lod0', 'glass')}
    if 'lod0' in L: n = len(L['lod0']); r = rang(np.concatenate([L['lod0'], L['glass']]) if 'glass' in L else L['lod0']); R['lod0'] = r[:n]; R.update({'glass': r[n:]} if 'glass' in L else {})
    return R


def fil(f):
    u, J, b0 = glb(f); N = {q['name']: q for q in J['nodes']}; T, X, said = {}, {}, []
    if 'glass' in N and 'glass.fl' not in N and 'lod0.fl' in N:   # (a twin for the windows: no surface, only their layer)
        P = json.loads(json.dumps(J['meshes'][N['glass']['mesh']]['primitives'][0])); c = J['accessors'][P['attributes']['POSITION']]['count']; P['attributes'].pop('_PAINT', None)
        while (len(u) - b0) % 4: u.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(u) - b0, 'byteLength': c * 4, 'byteStride': 4, 'target': 34962}); u += bytes(c * 4)
        J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': 5121, 'count': c, 'type': 'VEC4', 'normalized': True}); P['attributes']['COLOR_0'] = len(J['accessors']) - 1
        J['meshes'].append({'name': 'glass.fl', 'primitives': [P]}); nd = dict(N['glass']); nd.update(name='glass.fl', mesh=len(J['meshes']) - 1); J['nodes'].append(nd); N['glass.fl'] = nd; J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
        B = u[b0:]; J['buffers'][0]['byteLength'] = len(B); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        u = bytearray(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); b0 = 28 + len(j)
    for nm, nd in N.items():
        if nm + '.fl' not in N: continue
        P = J['meshes'][nd['mesh']]['primitives'][0]; p = les(u, felt(J, P['attributes']['POSITION'], b0)); w = p.astype(float)
        if p.dtype.kind == 'i': w = np.maximum(w / np.iinfo(p.dtype).max, -1)
        w = w * np.array(nd.get('scale', [1, 1, 1])) + np.array(nd.get('translation', [0, 0, 0])); X[nm] = les(u, felt(J, P['indices'], b0)).ravel().astype(np.int64); T[nm] = w[X[nm]].reshape(-1, 3, 3)
    for nm, R in delt(T).items():
        o, st, c, D, n = felt(J, J['meshes'][N[nm + '.fl']['mesh']]['primitives'][0]['attributes']['COLOR_0'], b0); assert D == 'u1', (nm, D); V = np.zeros(c, np.uint8); np.maximum.at(V, X[nm], np.repeat(R, 3))
        for i in range(c): u[o + i * st] = (u[o + i * st] & 63) | int(V[i]) << 6
        said.append('%s %s' % (nm, np.bincount(R, minlength=4).tolist()))
    open(f, 'w').write(base64.b64encode(bytes(u)).decode()); print(os.path.basename(f), ' '.join(q for q in said if q.startswith(('lod0', 'glass', 'vinge'))), flush=True)


if __name__ == '__main__':
    D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src', 'data')
    for f in sys.argv[1:] or sorted(q for q in os.listdir(D) if q.startswith('harbour-') and q != 'harbour-brygge.b64'): fil(os.path.join(D, f))
