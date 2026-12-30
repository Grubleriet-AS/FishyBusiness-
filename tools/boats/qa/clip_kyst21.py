"""The clip check for the coastal boat of 21 m (kyst21.py, second version 29.12.2026; docs/skipsmodeller/sulebas-bygging.md kap. 5 and 35; after clip_kyst15.py), part by part: what
stands inside the bulwark must not come out through her side, what stands on a deck must not go down through it, nothing may stand inside a house or the companion, what is inside the
wheelhouse must not come out of it, nothing may hang loose, and no two faces may lie in the same plane (they flicker in the game).
    python3.11 tools/boats/qa/clip_kyst21.py [1|2] [prov]     (1: the middle version; prov: with wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG and ARG[0].isdigit() else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'kyst21.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from mathutils.bvhtree import BVHTree
from bpyutil import *
reset(); B.colours(); whole = B.build(True if Q == 2 else Q)[0]; hull = whole[0]
for o in whole[1:]: bpy.data.objects.remove(o, do_unlink=True)
G = B.Sheet('glass', B.wear); parts = []
for fn, g in [(f, 0) for f in B.SOLID] + [(f, 1) for f in B.GLAZED]:
    A = B.Sheet(fn.__name__, B.wear); fn(A, G) if g else fn(A); o = A.done(35)
    if o: parts.append(o)
if 'prov' in ARG:
    m = B.C['black']; parts += [box('workdeck.p1', 12.0, 12.1, 3.2, 3.8, 5.0, 5.1, m), box('workdeck.p2', 10.4, 10.5, 1.8, 1.9, 4.2, 4.9, m), box('foredeck.p3', 18.0, 18.1, 0.9, 1.0, 4.7, 5.6, m), box('boatdeck.p4', 7.0, 7.1, 2.0, 2.1, 6.0, 6.6, m),
                               box('boatdeck.p5', 6.2, 6.8, 1.2, 1.3, 7.2, 7.3, m), box('helm.p6', 9.0, 9.1, 1.60, 1.95, 7.6, 7.7, m), box('room.p7', 7.0, 7.1, 0.5, 0.6, 8.7, 9.3, m), box('roof_gear.p8', 8.0, 8.1, 0.5, 0.6, 8.6, 9.2, m), box('workdeck.p9', 13.0, 13.1, 0.0, 0.1, 7.6, 7.7, m)]
H = B.house(); D = B.dhouse(); DECK = ('workdeck', 'foredeck', 'afterdeck'); INSIDE = ('helm', 'room'); sgn = lambda y: 1 if y > 0 else -1
def in_house(h, x, y, z, g):
    """whether the point is inside a house's plan, g in from its walls, at the height z"""
    P = [h.P(i, 0.0, z) for i in range(h.n)]; P = [(p.x, p.y) for p in P]
    return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > g * ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(P, P[1:] + P[:1]) if (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 > 1e-8)
pipe = lambda x, y: any(math.hypot(x - B.HPIPE[0], y - k * B.HPIPE[1]) < 0.26 for k in (1, -1))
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
            seen.add((vi, mn)); n += 1; x, y, z = me.vertices[vi].co; a = abs(y); xs = min(max(x, 0.05), B.XF - 0.02)
            if nm in DECK + ('fore_mast',) and 0.05 < x < B.XF and B.sdeck(x, y) < z < B.zs(xs) - 0.02 and a > (yo := abs(B.outside(xs, z, sgn(y))[0].y)) - 0.004: report((nm, 'ut gjennom sida', mn), (x, y, z, a - yo))
            if nm in DECK + ('fore_mast',) and 0.05 < x < B.XF and z < B.sdeck(x, y) - 0.030 and z > B.z_dk(xs) - 1.2 and a < abs(B.outside(xs, max(z, B.z_dk(xs) - 0.05), sgn(y))[0].y) - 0.10 and not pipe(x, y): report((nm, 'ned gjennom dekket', mn), (x, y, z, z - B.sdeck(x, y)))
            if nm in DECK + ('fore_mast', 'after_mast', 'roof_gear') and B.sdeck(x, y) + 0.02 < z < B.BDZ - 0.10 and in_house(D, x, y, z, 0.006): report((nm, 'inne i dekkshuset', mn), (x, y, z))
            if nm in DECK + ('fore_mast', 'after_mast', 'roof_gear', 'boatdeck') and B.ZWH < z < B.WR - 0.03 and in_house(H, x, y, z, 0.006): report((nm, 'inne i styrhuset', mn), (x, y, z))
            if nm in ('boatdeck', 'after_mast') and in_house(D, x, y, 5.5, 0.05) and B.BDZ - 0.4 < z < B.bz(x, y) - 0.040: report((nm, 'ned gjennom baatdekket', mn), (x, y, z))
            if nm in ('roof_gear', 'boatdeck', 'after_mast') and in_house(H, x, y, 7.0, 0.02) and B.WR + 0.03 < z < B.crown(x, y) - 0.06: report((nm, 'ned gjennom taket', mn), (x, y, z))
            if nm in INSIDE and B.ZWH + 0.02 < z < B.WR and not in_house(H, x, y, z, 0.008): report((nm, 'ut gjennom husveggen', mn), (x, y, z))
            if nm in INSIDE and z > B.crown(x, y) - 0.03: report((nm, 'opp gjennom taket', mn), (x, y, z))
            if nm in INSIDE and z < B.ZWH - 0.03: report((nm, 'ned gjennom dorken', mn), (x, y, z))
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
