"""The clip check for the aluminium boat (skiff59.py; docs/skipsmodeller/sulebas-bygging.md kap. 5 and 27): what stands inside her must not
come out through her side, nothing may hang loose over the floor or stand down through the bottom, and no two faces may lie in the same plane
(they flicker in the game). What belongs outside the side is named here by what it is made of.
    python3.11 tools/boats/qa/clip_skiff59.py [1|2] [prov]     (1: the middle version; prov: with three wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG and ARG[0].isdigit() else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'skiff59.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from bpyutil import *
reset(); B.colours(); solids = B.build(Q)[0]; solids = [o for o in (solids if isinstance(solids, (list, tuple)) else [solids]) if o is not None and hasattr(o, 'data')]
if 'prov' in ARG:
    m = B.C['dark']; solids += [box('p1', 3, 4, -0.2, 0.2, 0.5, 0.6, m), box('p2', 3.2, 3.8, -0.1, 0.1, 0.4, 0.6, m), box('p3', 3, 3.1, 1.0, 1.4, 0.8, 0.9, m)]
INNER = ('console', 'inside', 'seat', 'wheel', 'p1', 'p2', 'p3')
hits = collections.Counter(); ex = {}; n = 0; mats_out = collections.Counter()
def report(k, p):
    hits[k] += 1; ex.setdefault(k, []).append(tuple(round(v, 3) for v in p))
faces = collections.defaultdict(list)
for o in solids:
    me = o.data; mats = [m.name for m in me.materials]; seen = set(); dirt = o.name.startswith('dirt')
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'; c = f.center; nr = f.normal; d = nr.dot(c); sg = 1 if (nr.x, nr.y, nr.z) > (0, 0, 0) else -1
        if f.area > 1.5e-4 and not dirt: faces[(round(sg * nr.x, 2), round(sg * nr.y, 2), round(sg * nr.z, 2), round(sg * d / 0.002))].append((o.name, mn, f, me, sg))
        if o.name == 'hull' or dirt: continue
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = me.vertices[vi].co; a = abs(y)
            if not (B.XT + 0.03 < x < B.XF - 0.05) or z > B.zs(x) - 0.004: continue
            if z < B.bot_z(x, a) - 0.05 and a < B.hbc(x): report((o.name, 'down through the bottom', mn), (x, y, z))
            if z > B.zc(x) and a > B.y_at(x, z) + 0.001:
                mats_out[(o.name, mn)] += 1
                if any(o.name.startswith(k) for k in INNER): report((o.name, 'out through the side', mn), (x, y, z, a - B.y_at(x, z)))
def inside(P, q, nr):
    s = 0
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; k = (b - a).cross(q - a).dot(nr)
        if abs(k) < 1e-9: return False
        if s == 0: s = 1 if k > 0 else -1
        elif (k > 0) != (s > 0): return False
    return True
for key, L in faces.items():
    if len(L) < 2 or len(L) > 600: continue
    for i, (on, mn, f, me, sg) in enumerate(L):
        for on2, mn2, g, me2, sg2 in L[i + 1:]:
            if sg != sg2 or (f.center - g.center).length > 1.2 or abs(f.normal.dot(f.center - g.center)) > 0.0006: continue
            P = [me.vertices[v].co for v in f.vertices]; R = [me2.vertices[v].co for v in g.vertices]
            if inside(P, g.center, f.normal) or inside(R, f.center, g.normal): report(('same plane', on + ':' + mn, on2 + ':' + mn2), f.center)
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(40): print(c, k, ex[k][0], ex[k][len(ex[k]) // 2])
print('utenfor sida, etter hva det er laget av:', dict(mats_out.most_common(20)))
