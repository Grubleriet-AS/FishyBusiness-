"""The clip check for the clinker wooden boat (snekke23.py; docs/skipsmodeller/sulebas-bygging.md kap. 5): every point of what is built
into her against the planking's inside and outside, and faces lying in the same plane (they flicker in the game). What belongs outside
(the list, the washboard, the rivets, the keel band, the propeller's bush, the gutting board over the rail) is named here.
    python3.11 tools/boats/qa/clip_snekke23.py [1|2] [prov]     (1: the middle version; prov: with three wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'snekke23.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from bpyutil import *
reset(); B.colours(); solids, glass = B.build(Q)
if 'prov' in ARG: solids += [box('p1', 3, 4, -0.2, 0.2, 1.5, 1.6, B.C['box']), box('p2', 3.2, 3.8, -0.1, 0.1, 1.4, 1.6, B.C['box']), box('p3', 3, 3.1, 1.0, 1.4, 0.9, 1.0, B.C['box'])]   # (the check's own check: two tops in one plane and a box through the side must be found)
OUTSIDE = {'rivet', 'list', 'deck', 'deck_e', 'anti', 'anti2', 'slime', 'hull', 'hull2', 'hull3', 'hull4', 'hull_e', 'post', 'bronze', 'seam', 'hull_new', 'field', 'crack1', 'knot', 'weep'}      # (the marks lie on the planking)
hits = collections.Counter(); ex = {}; n = 0
def report(k, p):
    hits[k] += 1; ex.setdefault(k, []).append(tuple(round(v, 3) for v in p))
faces = collections.defaultdict(list)
for o in solids:
    if o is None: continue
    me = o.data; mats = [m.name for m in me.materials]; seen = set()
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'; c = f.center; nr = f.normal
        # the planes: faces by their normal and offset (to 0.5 mm), then by whether one's middle lies inside the other
        d = nr.dot(c); sg = 1 if (nr.x, nr.y, nr.z) > (0, 0, 0) else -1
        if f.area > 2e-4: faces[(round(sg * nr.x, 2), round(sg * nr.y, 2), round(sg * nr.z, 2), round(sg * d / 0.002))].append((o.name, mn, f, me, sg))
        if o.name in ('hull', 'backbone') or mn in OUTSIDE: continue
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = me.vertices[vi].co; a = abs(y)
            if not (B.XA0 + 0.03 < x < B.XF0 - 0.03): continue
            if y < 0 and abs(x - B.PUMP[0][0]) < 0.04 and mn in ('copper', 'dark', 'soot'): continue      # the pump's outlet goes out through the side
            if y < 0 and abs(x - 2.98) < 0.02 and mn == 'dark': continue      # nor the mouth of the cooling water's
            if z < B.zs(x) - 0.004 and z > B.zr(x):
                yo = B.y_at(x, z)          # the planking's outside
                if a > yo + 0.001: report((o.name, 'out through the side', mn), (x, y, z, a - yo))
def inside(P, q, nr):
    s = 0
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; k = (b - a).cross(q - a).dot(nr)
        if abs(k) < 1e-9: return False
        if s == 0: s = 1 if k > 0 else -1
        elif (k > 0) != (s > 0): return False
    return True
for key, L in faces.items():
    if len(L) < 2 or len(L) > 400: continue
    for i, (on, mn, f, me, sg) in enumerate(L):
        for on2, mn2, g, me2, sg2 in L[i + 1:]:
            if sg != sg2 or (f.center - g.center).length > 1.2: continue
            if abs(f.normal.dot(f.center - g.center)) > 0.0006: continue
            P = [me.vertices[v].co for v in f.vertices]; R = [me2.vertices[v].co for v in g.vertices]
            if inside(P, g.center, f.normal) or inside(R, f.center, g.normal): report(('same plane', on + ':' + mn, on2 + ':' + mn2), f.center)
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(40): print(c, k, ex[k][0], ex[k][len(ex[k]) // 2])
