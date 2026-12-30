"""The clip check for the broad sjark (malo36.py, second version 29.12.2026; docs/skipsmodeller/sulebas-bygging.md kap. 5 and 19; after clip_hs11.py), part
by part: what stands inside her must not come out through her side or the house's walls, what stands on deck or on the roof must not go down through it or in
through the house, nothing may hang loose, and no two faces may lie in the same plane (they flicker in the game).
    python3.11 tools/boats/qa/clip_malo36.py [1|2] [prov]     (1: the middle version; prov: with wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG and ARG[0].isdigit() else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'malo36.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from mathutils.bvhtree import BVHTree
from bpyutil import *
reset(); B.colours(); whole = B.build(True if Q == 2 else Q)[0]; hull = whole[0]
for o in whole[1:]: bpy.data.objects.remove(o, do_unlink=True)
G = B.Sheet('glass', B.wear); parts = []
for fn, g in [(f, 0) for f in B.SOLID] + [(f, 1) for f in (B.wheelhouse, B.helm, B.room)]:
    A = B.Sheet(fn.__name__, B.wear); fn(A, G) if g or fn is B.shelter else fn(A); o = A.done(35)
    if o: parts.append(o)
if 'prov' in ARG:
    m = B.C['black']; parts += [box('helm.p1', 7.9, 8.1, 1.75, 1.95, 4.2, 4.3, m), box('room.p2', 6.9, 7.0, 0.0, 0.1, B.wh_z()[3] - 0.2, B.wh_z()[3] + 0.3, m), box('deck_fittings.p3', 2.6, 2.7, 0.0, 0.1, B.z_deck(2.6) - 0.3, B.z_deck(2.6) + 0.2, m),
                               box('fore_mast.p4', 7.4, 7.5, 0.2, 0.3, 4.4, 6.2, m), box('on_roofs.p5', 7.6, 7.7, 0.5, 0.6, 7.2, 7.4, m), box('casing.p6', 1.6, 1.7, 1.85, 2.40, B.z_deck(1.6) + 0.2, B.z_deck(1.6) + 0.3, m)]
INSIDE = ('helm', 'room'); DECK = ('casing', 'net_bin', 'hold_hatch', 'table', 'rails', 'foredeck', 'deck_fittings', 'stern_gear', 'haul_station'); z0, zs_, zh_, zr_ = B.wh_z(); PLAN = B.hplan()
def in_house(x, y, z, g):
    """whether the point is inside the house's plan, g in from its walls, at the height z (the front leans)"""
    P = [(a + B.lean(a, z), b) for a, b in PLAN]
    return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > g * ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(P, P[1:] + P[:1]) if (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 > 1e-8)
sgn = lambda y: 1 if y > 0 else -1; OUT_ = ('dark', 'black', 'slot')
floor_ = lambda x, y, s=1: B.ddeck(x, y) if x < B.X_ST[2] else B.rdeck(x, y)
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
            if nm in INSIDE + DECK and 0.10 < x < 9.9 and B.z_deck(x) + 0.03 < z < B.cap(x, sgn(y)) - 0.03 and a > (yo := abs(B.outside(x, z, sgn(y))[0].y)) + 0.012 and mn not in OUT_: report((nm, 'ut gjennom sida', mn), (x, y, z, a - yo))
            if nm in INSIDE and z0 < z < zr_ + 0.05 and z > B.z_fdeck(B.X_BK) - 0.01 and not in_house(x, y, z, 0.022 if z > zs_ - 0.02 else 0.008): report((nm, 'ut gjennom husveggen', mn), (x, y, z))
            if nm in INSIDE and z > zr_ + 0.020: report((nm, 'opp gjennom taket', mn), (x, y, z))
            if nm in DECK + ('fore_mast', 'after_mast', 'on_roofs', 'side_lights', 'shelter') and B.z_deck(x) < z < zr_ - 0.02 and in_house(x, y, z, 0.042 if nm == 'shelter' else 0.004): report((nm, 'inne i huset', mn), (x, y, z))
            if nm in DECK and 0.15 < x < 10.2 and not in_house(x, y, z, -0.02) and a < abs(B.outside(x, max(z, B.z_deck(x)), sgn(y))[0].y) - 0.12 and z < floor_(x, a, sgn(y)) - 0.030: report((nm, 'ned gjennom dekket', mn), (x, y, z, z - floor_(x, a, sgn(y))))
            if nm in ('fore_mast', 'on_roofs') and in_house(x, y, zr_, 0.0) and zr_ + 0.02 < z < B.crown(x, y) - 0.10: report((nm, 'ned gjennom taket', mn), (x, y, z))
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
            if sg != sg2 or (f.center - g.center).length > 1.2 or abs(f.normal.dot(f.center - g.center)) > 0.0006 or (mn == mn2 and on == on2 and mn in ('green', 'rope', 'hose', 'white', 'hull', 'deck')): continue
            P = [me.vertices[v].co for v in f.vertices]; R = [me2.vertices[v].co for v in g.vertices]
            if inside(P, g.center, f.normal) or inside(R, f.center, g.normal): report(('samme plan', on + ':' + mn, on2 + ':' + mn2), f.center)
print(n, 'punkter;', sum(hits.values()), 'treff')
for k, c in hits.most_common(60): print(c, k, *ex[k][:6])
