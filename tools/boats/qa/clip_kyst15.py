"""The clip check for the coastal boat of 15 m (kyst15.py, second version 29.12.2026; docs/skipsmodeller/sulebas-bygging.md kap. 5 and 20; after
clip_malo36.py), part by part: what stands in the working room must not come out through her side, up through the shelter deck or down through the sole, what
stands on deck or on the roof must not go down through it or in through the house, nothing may hang loose, and no two faces may lie in the same plane (they
flicker in the game).
    python3.11 tools/boats/qa/clip_kyst15.py [1|2] [prov]     (1: the middle version; prov: with wrong boxes it must find)"""
import os, sys, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); ARG = sys.argv[1:]; Q = int(ARG[0]) if ARG and ARG[0].isdigit() else 2
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'kyst15.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy
from mathutils.bvhtree import BVHTree
from bpyutil import *
reset(); B.colours(); whole = B.build(True if Q == 2 else Q)[0]; hull = whole[0]
for o in whole[1:]: bpy.data.objects.remove(o, do_unlink=True)
G = B.Sheet('glass', B.wear); parts = []
for fn, g in [(f, 0) for f in B.SOLID] + [(f, 1) for f in (B.wheelhouse, B.helm, B.room)]:
    A = B.Sheet(fn.__name__, B.wear); fn(A, G) if g or fn is B.workdeck else fn(A); o = A.done(35)
    if o: parts.append(o)
shell = B.room_obj(); shell.name = 'rom'; H = B.house(); ZMD, CEIL = B.ZMD, B.CEIL
if 'prov' in ARG:
    m = B.C['black']; parts += [box('workdeck.p1', 3.0, 3.1, 2.95, 3.35, 4.9, 5.0, m), box('workdeck.p2', 2.0, 2.1, -0.1, 0.1, 5.7, 6.4, m), box('topdeck.p3', 4.8, 4.9, 0.0, 0.1, 5.6, 6.6, m),
                               box('topdeck.p4', 9.1, 9.7, 0.2, 0.3, 7.0, 7.2, m), box('room.p5', 10.0, 10.1, 0.5, 0.6, B.WR - 0.2, B.crown(10, .5) + 0.2, m), box('on_roof.p6', 10.6, 10.7, 1.2, 1.3, B.WR - 0.3, B.WR + 0.4, m),
                               box('foredeck.p7', 13.0, 13.1, 0.4, 0.5, 7.4, 7.5, m), box('room.p8', 10.6, 10.7, 3.0, 3.25, 6.25, 6.4, m)]
ROOM = ('workdeck',); INSIDE = ('helm', 'room'); DECK = ('topdeck', 'aft_gear', 'foredeck', 'after_mast')
def in_house(x, y, z, g):
    """whether the point is inside the house's plan, g in from its walls, at the height z (the front leans)"""
    P = [H.P(i, 0.0, z) for i in range(H.n)]; P = [(p.x, p.y) for p in P]
    return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > g * ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(P, P[1:] + P[:1]) if (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 > 1e-8)
sgn = lambda y: 1 if y > 0 else -1; OUT_ = ('dark', 'black', 'slot')
W = B.WELL; well = lambda x, y, g=0.03: W[0] - g < x < W[1] + g and W[2] - g < y < W[3] + g; port_ = lambda y, z: B.SPORT[0] - 0.05 < y < B.SPORT[1] + 0.05 and B.SPORT[2] - 0.08 < z < B.SPORT[3] + 0.05
op_ = lambda x, y, z: y < 0 and any(a - 0.05 < x < b + 0.05 for a, b in B.OPS) and z > B.SILL - 0.10
hits = collections.Counter(); ex = {}; n = 0
def report(k, p): hits[k] += 1; ex.setdefault(k, []).append(tuple(round(v, 3) for v in p))
def trees(objs):
    V_ = []; F_ = []
    for o in objs: k = len(V_); V_ += [v.co.copy() for v in o.data.vertices]; F_ += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V_, F_)
T = {o.name: trees([o]) for o in parts + [hull, shell]}
faces = collections.defaultdict(list)
for o in parts + [hull, shell]:
    me = o.data; mats = [m.name for m in me.materials]; seen = set(); nm = o.name.split('.')[0]
    for f in me.polygons:
        mn = mats[f.material_index] if mats else '?'; c = f.center; nr = f.normal; d = nr.dot(c); sg = 1 if (nr.x, nr.y, nr.z) > (0, 0, 0) else -1
        if f.area > 1.5e-4: faces[(round(sg * nr.x, 2), round(sg * nr.y, 2), round(sg * nr.z, 2), round(sg * d / 0.002))].append((nm, mn, f, me, sg))
        if nm in ('hull', 'rom'): continue
        for vi in f.vertices:
            if (vi, mn) in seen: continue
            seen.add((vi, mn)); n += 1; x, y, z = me.vertices[vi].co; a = abs(y); xs = min(max(x, 0.0), B.XF)
            if nm in ROOM and 0.02 < x < B.XS1 + 0.10 and not op_(x, y, z) and a > (yo := abs(B.outside(min(max(x, 0.05), B.XF), z, sgn(y))[0].y)) - 0.004: report((nm, 'ut gjennom sida', mn), (x, y, z, a - yo))
            if nm in ROOM and x < 0.0 and not port_(y, z): report((nm, 'ut gjennom speilet', mn), (x, y, z))
            if nm in ROOM and z > B.sdeck(x, y) + 0.004 and not well(x, y) and not any(p <= x <= q and r <= y <= s for p, q, r, s in getattr(B, 'HATCHES', ())): report((nm, 'opp gjennom shelterdekket', mn), (x, y, z))
            if nm in ROOM and z < ZMD - 0.03 and not (B.HOLD[0] - 0.05 < x < B.HOLD[1] + 0.05 and B.HOLD[2] - 0.05 < y < B.HOLD[3] + 0.05): report((nm, 'ned gjennom dorken', mn), (x, y, z))
            if nm in INSIDE and z > B.ZWH + 0.02 and z < B.WR and not in_house(x, y, z, 0.010): report((nm, 'ut gjennom husveggen', mn), (x, y, z))
            if nm in INSIDE and x < B.XF and z < B.cap(x) - 0.02 and a > (yo := abs(B.outside(x, z, sgn(y))[0].y)) - 0.012: report((nm, 'ut gjennom sida', mn), (x, y, z, a - yo))
            if nm in INSIDE and z > B.crown(x, y) - 0.03: report((nm, 'opp gjennom taket', mn), (x, y, z))
            if nm in INSIDE and z < B.ZWH - 0.03 and not (B.PCH[0] - 0.10 < x < B.PCH[1] + 0.10 and B.PCH[2] - 0.10 < y < B.PCH[3] + 0.10): report((nm, 'ned gjennom dorken', mn), (x, y, z))
            if nm in DECK + ('fore_mast', 'portal', 'on_roof', 'side_lights') and B.sdeck(x, y) < z < B.WR - 0.02 and in_house(x, y, z, 0.004): report((nm, 'inne i huset', mn), (x, y, z))
            if nm in DECK and x < 9.2 and 0.05 < x and a < abs(B.outside(max(x, 0.05), max(z, B.z_sd(x)), sgn(y))[0].y) - 0.12 and z < B.sdeck(x, y) - 0.030 and not well(x, y): report((nm, 'ned gjennom dekket', mn), (x, y, z, z - B.sdeck(x, y)))
            if nm == 'foredeck' and 12.7 < x < B.XF and z < B.sdeck(x, y) - 0.030 and a < abs(B.outside(x, max(z, B.z_sd(x)), sgn(y))[0].y) - 0.12: report((nm, 'ned gjennom fordekket', mn), (x, y, z, z - B.sdeck(x, y)))
            if nm in ('fore_mast', 'portal', 'on_roof') and in_house(x, y, B.WR, 0.0) and B.WR + 0.02 < z < B.crown(x, y) - 0.10: report((nm, 'ned gjennom taket', mn), (x, y, z))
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
    if nm in ('hull', 'rom'): continue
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
