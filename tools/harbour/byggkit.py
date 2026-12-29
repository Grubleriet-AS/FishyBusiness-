"""The buildings' surfaces in the export (steg 320, docs/planer/bygg-2.md B0). Import it after bpyutil in a building's script:

    from bpyutil import *
    from byggkit import *

mesh_arrays and write_glb are then this file's, also inside bpyutil's export_boat, and every part of the GLB gets a twin `<name>.fl`:
the same corners and triangles (the same bytes in the file), with a colour of its own that says how each corner is textured:
  r  the surface (its number in tools/harbour/flater.py LAYERS, from 1; 0 is none), and in the two top bits how many thin layers are under it (lagrang.py)
  g  which way the grain runs on the face, 0-255 for 0-180 degrees from the face's own up (view3d/07b-byggflater.js flateFrame)
  b  how worn it is there (the paint gone, the rust, the moss)
  a  a number of the piece's own, so two boards side by side are not cut from the same place in the picture
The surface comes from the material's name (FLATE below); a material can also carry it itself: mat(...)['flate'] = ('tre', 0.3)."""
import json, math, os, struct, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'boats')]
import numpy as np
import bpy
import bpyutil as BU
import lagrang
from flater import LAYERS

LAG = {l[0]: i + 1 for i, l in enumerate(LAYERS)}
KORN = {'tre', 'malt', 'begrodd', 'jern'}          # surfaces that follow the piece they are on; the others stand as the wall does
# material name -> (surface, how worn 0-1). A name with no line here gets no surface: glass, letters, rope, plastic, lamps, people.
FLATE = {}


def flater(surface, wear, names):
    for n in names.split(): FLATE[n] = (surface, wear)


flater('tre', 0.0, 'w1 w2 w3 w4 w5 w6 wdark wwet sark deck deck2 deckdk stilt pole soffit wood pallet deckwood deckwood_old creosote keel_block tar')
flater('malt', 0.4, 'frame')
flater('malt', 0.1, 'clad door strake')
flater('malt', 0.04, 'trim')
flater('begrodd', 0.5, 'slime weed weed2 barn barn2')
flater('stein', 0.04, 'rock1 rock2 rock3 lichrock lichen')
flater('jern', 0.03, 'crane truck container lift_girder winch_house tank silo galvanised galv lamp_post')
flater('jern', 0.75, 'rust')
flater('jern', 0.25, 'iron hook lift_deck')
flater('betong', 0.05, 'concrete concrete_wet tidal plinth')
flater('asfalt', 0.02, 'asphalt')
flater('plate', 0.01, 'cladding cold_store roller_door steel_cladding roof')
flater('stopt', 0.0, 'platform')


def flate_of(m):
    if m is None: return 0, 0.0, False
    f = m['flate'] if 'flate' in m else FLATE.get(m.name.split('.')[0])
    return (LAG[f[0]], float(f[1]), f[0] in KORN) if f else (0, 0.0, False)


def frame(N):
    """a face's own axes from its normal (game frame, y up): U level along the wall, on the nearest of the model's axes, V up it.
    The same rule as flateFrame in view3d/07b-byggflater.js"""
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; flat = np.abs(N[:, 1]) > 0.95; x = np.abs(N[:, 0]) > np.abs(N[:, 2])
    A = np.zeros_like(N); A[:, 0] = np.where(x, np.sign(N[:, 0]), 0); A[:, 2] = np.where(x, 0, np.where(N[:, 2] < 0, -1, 1))
    U = np.stack([A[:, 2], np.zeros(len(N)), -A[:, 0]], 1); U[flat] = (1, 0, 0)
    V = np.cross(N, U); V /= np.maximum(np.linalg.norm(V, axis=1), 1e-9)[:, None]
    return np.cross(V, N), V


def mesh_arrays(o, xf_p, xf_n, ao=True, slitt=None):
    """bpyutil.mesh_arrays with the surfaces (`fl`): triangles as unique corners. slitt(point, material name) -> an amount added to the
    material's own wear there"""
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    me.calc_loop_triangles(); M = o.matrix_world; R = M.to_3x3()
    aoa = me.color_attributes.get('AO') if ao else None; tia = me.color_attributes.get('TINT'); slots = [s.material for s in o.material_slots]
    P = [xf_p(M @ v.co) for v in me.vertices]; Pa = np.array([tuple(p) for p in P], dtype=float).reshape(-1, 3)
    # per face: the grain and the piece it belongs to
    nF = len(me.polygons); FN = np.array([tuple(xf_n((R @ p.normal).normalized())) for p in me.polygons], dtype=float).reshape(-1, 3); U, W = frame(FN)
    info = [flate_of(m) for m in slots] or [(0, 0.0, False)]; ang = np.zeros(nF, int); up = list(range(nF))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    edges = {}
    for p in me.polygons:
        L, w, korn = info[min(p.material_index, len(info) - 1)]
        if not korn: continue
        vs = list(p.vertices); best = 0; d = None
        for i in range(len(vs)):
            a, b = Pa[vs[i - 1]], Pa[vs[i]]; e = b - a; q = float(e @ e)
            if q > best: best = q; d = e
            ka, kb = tuple(np.round(a, 3)), tuple(np.round(b, 3)); k = (ka, kb) if ka < kb else (kb, ka); j = edges.get(k)
            if j is None: edges[k] = p.index
            elif me.polygons[j].material_index == p.material_index and FN[j] @ FN[p.index] > 0.82: up[root(p.index)] = root(j)
        if d is not None and best > 0:
            t = math.atan2(float(d @ U[p.index]), float(d @ W[p.index])) % math.pi; ang[p.index] = int(round(t / math.pi * 256)) % 256
    # a piece that bends keeps one grain: its longest face's
    size = {}
    for p in me.polygons:
        r = root(p.index)
        if r not in size or p.area > size[r][0]: size[r] = (p.area, ang[p.index])
    pos = []; nor = []; col = []; pnt = []; fl = []; idx = []; seen = {}; slope = np.abs(FN[:, 1]) > 0.95
    # (aomin: the least light a material's corners keep. The boards under a wall's battens have every corner hidden by a batten, and the whole
    # board went dark with them; the shade under the eaves is in the wall's own colour, veggvaer in mottak.py)
    lys = [(m['aomin'] if m and 'aomin' in m else 0.0) for m in slots] or [0.0]
    for t in me.loop_triangles:
        mi = min(t.material_index, len(info) - 1); m = slots[t.material_index] if slots else None; f = t.polygon_index; r = root(f)
        rgb = m['rgb'] if m and 'rgb' in m else (0.8, 0.8, 0.8); gl = m['gloss'] if m and 'gloss' in m else 0.3; zn = m['zone'] if m and 'zone' in m else 0
        L, w0, korn = info[mi]; g = int(size[r][1] if up[r] != f and slope[r] == slope[f] else ang[f]) if korn else 0
        h = (r * 7919 + 13) % 251 if korn else 0
        for li in t.loops:
            l = me.loops[li]; vi = l.vertex_index; p = P[vi]; n = xf_n((R @ me.corner_normals[li].vector).normalized())
            a = 0.3 + 0.7 * max(aoa.data[li].color[0] if aoa else 1.0, lys[mi]); tc = tia.data[li].color if tia else None
            tt = (tc[0], tc[1], tc[2]) if tc is not None and tc[3] > 0.5 else (1.0, 1.0, 1.0)
            b8 = lambda x: int(round(max(0, min(1, x)) * 255))
            c = (b8(rgb[0] * tt[0] * a), b8(rgb[1] * tt[1] * a), b8(rgb[2] * tt[2] * a), b8(gl))
            w = w0 + (slitt(p, m.name if m else '') if slitt and L else 0); q = (L, g, b8(w) & 0xFC, h)
            key = (round(p[0], 4), round(p[1], 4), round(p[2], 4), round(n[0], 2), round(n[1], 2), round(n[2], 2), c, zn, q)
            if key not in seen: seen[key] = len(pos); pos.append(p); nor.append(n); col.append(c); pnt.append((zn, b8(a), 0, 0)); fl.append(q)
            idx.append(seen[key])
    oe.to_mesh_clear()
    return {'pos': pos, 'nor': nor, 'col': col, 'pnt': pnt, 'fl': fl, 'idx': idx}


_write = BU.write_glb


def write_glb(path, parts, extras):
    """bpyutil.write_glb, then a twin node `<part>.fl` for every part with a surface: its corners, normals and triangles are the part's
    own accessors, and COLOR_0 is the surface (four bytes a corner more in the file)"""
    _write(path, parts, extras); u = open(path, 'rb').read(); jl = struct.unpack('<I', u[12:16])[0]; J = json.loads(u[20:20 + jl]); B = bytearray(u[28 + jl:])
    R = lagrang.delt({name: np.array(A['pos'], float)[np.array(A['idx'])].reshape(-1, 3, 3) for name, A, alpha in parts if A['idx']})   # (the thin layers of each, lagrang.py)
    for i, (name, A, alpha) in enumerate(parts):
        F = np.array(A.get('fl') or [(0, 0, 0, 0)], dtype=np.uint8)
        if not F[:, 0].any() and name != 'glass': continue
        I = np.array(A['idx']); V = np.zeros(len(F), np.uint8); np.maximum.at(V, I, np.repeat(R[name], 3)); F[:, 0] |= V << 6   # (its thin layers)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': F.nbytes, 'byteStride': 4, 'target': 34962}); B += F.tobytes()
        J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': 5121, 'count': len(F), 'type': 'VEC4', 'normalized': True})
        pr = json.loads(json.dumps(J['meshes'][J['nodes'][i]['mesh']]['primitives'][0])); pr['attributes'].pop('_PAINT', None); pr['attributes']['COLOR_0'] = len(J['accessors']) - 1
        J['meshes'].append({'name': name + '.fl', 'primitives': [pr]}); nd = dict(J['nodes'][i]); nd.update(name=name + '.fl', mesh=len(J['meshes']) - 1)
        J['nodes'].append(nd); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'][0]['byteLength'] = len(B); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)
    open(path, 'wb').write(out); return len(out)


BU.mesh_arrays = mesh_arrays; BU.write_glb = write_glb; BU.LODM_TRIS = 10 ** 9   # (no middle version: a near model is only fetched where it is seen)


# ---------- what the start needs of the buildings (src/data/bygg.b64) ----------
# The near models are fetched when a building comes near (data-ask in src/index.html, view3d/07-harbour-unit.js byggNear), so the start does
# not wait for them. What it does need is here, one small GLB for all of them: every model's simple version and moving parts, named
# `<type>.<part>`, and its anchors (the berths' bollards, the crane, the doors, the solid boxes) under its type in the extras.
TYPER = {'harbour': 'harbour-unit', 'harbour-b': 'harbour-unit-b', 'harbour-c': 'harbour-unit-c', 'harbour-d': 'harbour-unit-d', 'harbour-e': 'harbour-unit-e', 'harbour-f': 'harbour-unit-f', 'harbour-s': 'harbour-unit-s', 'harbour-t': 'harbour-unit-t', 'harbour-u': 'harbour-unit-u', 'harbour-y': 'harbour-unit-y', 'harbour-v': 'harbour-unit-v', 'harbour-w': 'harbour-unit-w',
         'naust': 'harbour-naust', 'rorbu': 'harbour-rorbu', 'rorbu-d': 'harbour-rorbu-d', 'rorbu-g': 'harbour-rorbu-g', 'rorbu-h': 'harbour-rorbu-h', 'shop': 'harbour-shop'}


def nearonly(n): return n.startswith(('lod0', 'glass', 'yard_lift', 'yard_vogn', 'vinge')) or n.endswith('.fl')


def fjern(root):
    import base64, hashlib
    J2 = {'asset': {'version': '2.0', 'generator': 'Kystfiske tools/harbour'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
          'scene': 0, 'scenes': [{'nodes': [], 'extras': {}}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': []}; B2 = bytearray(); have = {}
    for t, f in TYPER.items():
        p = os.path.join(root, 'src', 'data', f + '.b64')
        if not os.path.exists(p): continue
        u = base64.b64decode(open(p).read()); jl = struct.unpack('<I', u[12:16])[0]; J = json.loads(u[20:20 + jl]); B = u[28 + jl:]
        def acc(i):
            a = dict(J['accessors'][i]); v = dict(J['bufferViews'][a['bufferView']]); d = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
            k = hashlib.sha256(d + json.dumps([a['componentType'], a['type'], a['count']]).encode()).hexdigest()
            if k not in have:                       # (the same crane and truck stand at every plant: once in the file)
                while len(B2) % 4: B2.append(0)
                v.update(buffer=0, byteOffset=len(B2)); B2.extend(d); J2['bufferViews'].append(v); a['bufferView'] = len(J2['bufferViews']) - 1; J2['accessors'].append(a); have[k] = len(J2['accessors']) - 1
            return have[k]
        for nd in J['nodes']:
            if nearonly(nd['name']): continue
            pr = J['meshes'][nd['mesh']]['primitives'][0]; q = {'attributes': {k: acc(i) for k, i in pr['attributes'].items()}, 'indices': acc(pr['indices'])}
            J2['meshes'].append({'primitives': [q]}); n2 = dict(nd); n2.update(name=t + '.' + nd['name'], mesh=len(J2['meshes']) - 1); J2['nodes'].append(n2); J2['scenes'][0]['nodes'].append(len(J2['nodes']) - 1)
        J2['scenes'][0]['extras'][t] = J['scenes'][0]['extras'].get('anchors') or {}
    while len(B2) % 4: B2.append(0)
    J2['buffers'] = [{'byteLength': len(B2)}]; j = json.dumps(J2, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B2)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B2), 0x004E4942) + bytes(B2)
    open(os.path.join(root, 'src', 'data', 'bygg.b64'), 'w').write(base64.b64encode(out).decode()); print('bygg.b64: %d deler, %.0f KB' % (len(J2['nodes']), len(out) / 1024))


if __name__ == '__main__':
    fjern(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
