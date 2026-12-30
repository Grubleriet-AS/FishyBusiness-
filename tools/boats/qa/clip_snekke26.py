"""The clip check for the snekke (snekke26.py, third version 28.12.2026; docs/skipsmodeller/sulebas-bygging.md kap. 5 and 27), part by part: what
stands inside her must not come out through her side, down through the sole or into the cabin trunk, nothing may hang loose, and no two faces
may lie in the same plane (they flicker in the game).
    python3.11 tools/boats/qa/clip_snekke26.py [1|2] [prov]     (1: the middle version; prov: with wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG and ARG[0].isdigit() else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'snekke26.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from mathutils.bvhtree import BVHTree
from bpyutil import *
reset(); B.colours(); whole = B.build(True if Q == 2 else Q)[0]; hull = whole[0]
for o in whole[1:]: bpy.data.objects.remove(o, do_unlink=True)
G = B.Sheet('glass', B.wear); parts = []
for fn, g in [(f, 0) for f in (B.hull_fittings, B.stem_head, B.rope_fender, B.sole, B.non_slip, B.cockpit_sides, B.lanterns, B.coamings, B.hardtop, B.mast, B.seat, B.rails, B.deck_fittings, B.gutting_board, B.underwater)] + [(f, 1) for f in (B.bulkhead, B.trunk, B.on_trunk, B.screen, B.helm)]:
    A = B.Sheet(fn.__name__, B.wear); fn(A, G) if g else fn(A); o = A.done(35)
    if o: parts.append(o)
if 'prov' in ARG:
    m = B.C['dark']; parts += [box('helm.p1', 3.0, 3.2, 1.0, 1.45, 1.8, 1.9, m), box('seat.p2', 2.2, 2.4, 0.0, 0.2, 1.3, 1.7, m), box('seat.p3', 1.0, 1.1, 0.0, 0.1, 1.9, 2.0, m), box('mast.p4', 4.6, 4.8, 0.2, 0.4, 2.4, 2.6, m), box('rails.p5', 0.5, 0.52, 0.2, 0.4, 2.0, 2.2, m), box('rails.p6', 0.5, 0.52, 0.25, 0.35, 2.05, 2.15, m)]
INSIDE = ('sole', 'cockpit_sides', 'bulkhead', 'seat', 'helm', 'trunk', 'mast', 'hardtop'); DECK = ('seat', 'helm', 'bulkhead', 'gutting_board')
hits = collections.Counter(); ex = {}; n = 0
def report(k, p): hits[k] += 1; ex.setdefault(k, []).append(tuple(round(v, 3) for v in p))
def trees(objs):
    V_ = []; F_ = []
    for o in objs: k = len(V_); V_ += [v.co.copy() for v in o.data.vertices]; F_ += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V_, F_)
T = {o.name: trees([o]) for o in parts + [hull]}
faces = collections.defaultdict(list)
for o in parts + [hull]:
    me = o.data; mats = [m.name for m in me.materials]; seen = set(); nm = o.name.split('.')[0]
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'; c = f.center; nr = f.normal; d = nr.dot(c); sg = 1 if (nr.x, nr.y, nr.z) > (0, 0, 0) else -1
        if f.area > 1.5e-4: faces[(round(sg * nr.x, 2), round(sg * nr.y, 2), round(sg * nr.z, 2), round(sg * d / 0.002))].append((nm, mn, f, me, sg))
        if nm == 'hull': continue
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = me.vertices[vi].co; a = abs(y); xs = min(max(x, 0.0), B.XF)
            if nm in INSIDE and 0.05 < x < B.XF - 0.05 and B.zr(xs) < z < B.zs(xs) - 0.045 and a > B.y_at(xs, z) - 0.004: report((nm, 'ut gjennom sida', mn), (x, y, z, a - B.y_at(xs, z)))
            if nm in DECK and 0.3 < x < B.X_BH - 0.05 and z < B.ZC - 0.004 and a < B.yb(x) - 0.01: report((nm, 'ned gjennom dørken', mn), (x, y, z))
            if nm in ('mast', 'rails', 'deck_fittings', 'on_trunk', 'screen', 'hardtop', 'helm', 'seat') and B.X_BH + 0.07 < x < 6.2 and a < B.ytr(x) - 0.06 and B.zs(x) + 0.05 < z < B.ttop(x, a) - 0.022: report((nm, 'inne i ruffen', mn), (x, y, z))
    # every loose piece of the part must touch something: a piece is what hangs together by its corners
    par = list(range(len(me.vertices)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for f in me.polygons:
        r = root(f.vertices[0])
        for vi in f.vertices[1:]: par[root(vi)] = r
    key = {}; grp = collections.defaultdict(list)
    for v in me.vertices: k = (round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)); (par.__setitem__(root(v.index), root(key[k])) if k in key else key.__setitem__(k, v.index))
    if nm == 'hull': continue
    for v in me.vertices: grp[root(v.index)].append(v.co.copy())
    G_ = list(grp.values()); others = [t for k, t in T.items() if k != o.name]
    for i, g in enumerate(G_):
        if len(g) < 4: continue
        lo = [min(p[k] for p in g) for k in range(3)]; hi = [max(p[k] for p in g) for k in range(3)]; near = lambda t, e: any((h := t.find_nearest(p, e))[0] is not None for p in g)
        if any(near(t, 0.006) for t in others): continue
        if any(j != i and all(lo[k] < max(p[k] for p in q) + 0.004 and hi[k] > min(p[k] for p in q) - 0.004 for k in range(3)) for j, q in enumerate(G_)): continue
        report((nm, 'svever', len(g)), g[0])
def inside(P, q, nr):
    s = 0
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; k = (b - a).cross(q - a).dot(nr)
        if abs(k) < 1e-9: return False
        if s == 0: s = 1 if k > 0 else -1
        elif (k > 0) != (s > 0): return False
    return True
for key, L in faces.items():
    if len(L) < 2 or len(L) > 900: continue
    for i, (on, mn, f, me, sg) in enumerate(L):
        for on2, mn2, g, me2, sg2 in L[i + 1:]:
            if sg != sg2 or (f.center - g.center).length > 1.2 or abs(f.normal.dot(f.center - g.center)) > 0.0006 or (mn == mn2 and on == on2 == 'hull'): continue
            P = [me.vertices[v].co for v in f.vertices]; R = [me2.vertices[v].co for v in g.vertices]
            if inside(P, g.center, f.normal) or inside(R, f.center, g.normal): report(('samme plan', on + ':' + mn, on2 + ':' + mn2), f.center)
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(60): print(c, k, ex[k][0], ex[k][len(ex[k]) // 2])
