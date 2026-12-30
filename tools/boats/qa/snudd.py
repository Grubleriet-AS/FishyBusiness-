"""Faces turned the wrong way in a boat's GLB (no Blender needed): edges where two triangles run the shared edge in the same direction, by
paint zone. The game draws both sides, but the light and the baked shade of a turned sliver are the other side's, so it stands out as a spot (the
snekke's stern, 28.12.2026). bakside.mjs says which of them one can see from outside.
Edges with more than two triangles are left out: there separate parts only touch.

    python3 tools/boats/qa/snudd.py src/data/boat-snekke26.b64 [--where] [lod0|lodm|lod1]"""
import sys, os, struct, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glbdiff as G

def turned(path, part='lod0'):
    J, R, B = G.load(path); d = G.parts(J, R, B)[part]; V = G.positions(d); b, A, _ = d['idx']
    I = struct.unpack_from('<%d%s' % (A['count'], {5123: 'H', 5125: 'I'}[A['componentType']]), b); pn = d['pnt'][0]; st = len(pn) // len(V)
    key = [tuple(round(c * 10000) for c in v) for v in V]; E = collections.defaultdict(list)
    for t in range(0, len(I), 3):
        q = [key[i] for i in I[t:t + 3]]
        if len(set(q)) < 3: continue
        for a, c in ((0, 1), (1, 2), (2, 0)): E[(min(q[a], q[c]), max(q[a], q[c]))].append((q[a] < q[c], pn[I[t] * st]))
    return [(e, f[0][1]) for e, f in E.items() if len(f) == 2 and f[0][0] == f[1][0]], len(E)

if __name__ == '__main__':
    part = next((a for a in sys.argv[1:] if a.startswith('lod')), 'lod0')
    for p in [a for a in sys.argv[1:] if a.endswith(('.b64', '.glb'))]:
        T, n = turned(p, part); print('%-34s %s %6d edges, turned by zone (0 bare, 1 hull, 2 stripe, 3 house, 4 deck): %s' % (os.path.basename(p), part, n, dict(sorted(collections.Counter(z for _, z in T).items()))))
        if '--where' in sys.argv:
            for e, z in sorted(T, key=lambda q: -q[1])[:40]: print('   zone %d' % z, *[tuple(round(c / 10000, 3) for c in p_) for p_ in e])
