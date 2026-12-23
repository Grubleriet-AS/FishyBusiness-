"""The clip check for snurrevad15.py (sulebas-bygging.md kap. 5, 11-13): the boat's parts built one by one, each as a mesh of its own, and
every pair of them tested triangle against triangle (BVH), beside the older scripts' check of points against the hull's side.
1. Part against part: where two parts meet by design (a foot on the deck, a rail on the cap, a brace in its post) the place stands in
   MEET; every other overlap is a clash.
2. Points against the hull: nothing but the fender, the half-rounds, the lanterns, the ladder and the rings of the openings outside her side,
   and nothing inside the bulwark's plating.
3. What the game sets on her and what moves: the drums turning (their swept cylinders), the seine rope's way from the gallows over the davit
   to its drum on both sides, the folded crane, the bleeding tub, the rafts, a ring buoy, a man at each of the crew's places, the hatch lid
   and the doors swinging open. None of them may touch anything they do not rest on.
    python3.11 tools/boats/qa/clip_snurrevad15.py [-v]"""
import os, sys, math, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); VERB = '-v' in sys.argv
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'snurrevad15.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
from bpyutil import *
import hullkit as K
reset(); B.colours(); G = Acc('glass'); P = {}
def part(nm, f):
    B.EXTRA.clear(); B.PARTS.clear(); B.PANES.clear(); A = Acc(nm); r = f(A); obs = [A.done(35)] + [q.done(35) for q in B.PARTS] + list(B.EXTRA); P[nm] = [o for o in obs if o]; return r
M = K.Mesh('hull'); B.hull_shell(M, True); h = M.done(30); K.cut_holes(h, B.cutters()); P['hull'] = [h]
crown = part('house', lambda A: B.house(A, G, True))
for nm, f in (('linings', B.linings), ('rub', lambda A: B.rub_strakes(A, True)), ('mast', lambda A: B.mast(A, crown)), ('foremast', B.foremast), ('shelter', lambda A: B.shelter(A, G)), ('stairway', B.stairway), ('gallows', B.gallows), ('funnel', B.funnel), ('bin', B.bin_), ('table', B.table),
              ('davits', B.davits), ('stations', lambda A: [B.rope_station(A, s) for s in (1, -1)]), ('fittings', B.deck_fittings), ('ladder', B.boarding), ('marks', B.marks), ('under', B.under)): part(nm, f)
for nm, o in B.drums(True).items(): P[nm] = [B.moved(o, B.DAT()[nm])]
def tree(obs):
    bm = bmesh.new()
    for o in obs: bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); T = BVHTree.FromBMesh(bm, epsilon=0.0); C = [[v.co.copy() for v in f.verts] for f in bm.faces]; bm.free(); return T, C
T = {k: tree(v) for k, v in P.items()}
def cross(ta, tb):
    """the middle of where two triangles meet: each one's edges against the other's face"""
    out = []
    for p, q in ((ta, tb), (tb, ta)):
        for k in range(3):
            a, b = p[k], p[(k + 1) % 3]; d = b - a; h_ = intersect_ray_tri(*q, d, a, True) if d.length > 1e-9 else None
            if h_ is not None and (h_ - a).dot(d) <= d.length_squared: out.append(h_)
    return sum(out, V()) / len(out) if out else None      # (None: coplanar or only touching)
def hits(a, b, keep=lambda p: True): Ta, Ca = a; Tb, Cb = b; return [p for p in (cross(Ca[i], Cb[j]) for i, j in Ta.overlap(Tb)) if p is not None and keep(p)]
def clusters(ps, d=0.35):
    out = []
    for p in ps:
        for c in out:
            if (c[0] - p).length < d: c[1] += 1; break
        else: out.append([p, 1])
    return out
W, ZD = B.W, B.ZD; near = lambda v, t, d: abs(v - t) < d; deckz = lambda p: near(p.z, B.deck_z(p.x, p.y), 0.09); capz = lambda p: near(p.z, B.capz(min(max(p.x, 0), B.XF)) if p.x < 9 else B.at_x(p.x, p.z, B.capz), 0.07)
# where parts meet by design: (part, part): test(p)
MEET = {('fittings', 'hull'): lambda p: deckz(p) or capz(p) or near(p.z, B.capz(min(p.x, B.XF)), 0.20) and p.x > 13.7 or p.x < 0.25 or abs(abs(p.y) - B.ysh(min(p.x, B.XF)) + 0.05) < 0.16 or (p.x < 8 and abs(p.y) > B.yin(p.x, min(p.z, B.zs(p.x))) - 0.10),
        ('foremast', 'hull'): deckz, ('davits', 'hull'): lambda p: deckz(p) or abs(p.y) > 2.7, ('stations', 'hull'): deckz, ('gallows', 'hull'): lambda p: deckz(p) or capz(p), ('bin', 'hull'): deckz, ('table', 'hull'): lambda p: deckz(p) or (near(p.z, ZD + 0.22, 0.12) and p.y < -2.9),
        ('house', 'hull'): lambda p: near(p.z, B.fd(p.x, p.y), 0.14), ('funnel', 'hull'): lambda p: near(p.z, B.fd(p.x, p.y), 0.09), ('shelter', 'hull'): lambda p: abs(p.y) > 2.9 or p.x > B.XB - 0.13 or near(p.z, ZD, 0.1), ('stairway', 'hull'): lambda p: deckz(p) or p.y > 2.9 or p.x > B.XB - 0.1,
        ('linings', 'hull'): lambda p: True, ('rub', 'hull'): lambda p: True, ('marks', 'hull'): lambda p: True, ('under', 'hull'): lambda p: True, ('ladder', 'hull'): lambda p: p.x > -0.02, ('mast', 'house'): lambda p: p.z > W + 5.1,
        ('fittings', 'linings'): lambda p: p.x < 0.3 or (p.x > 13 and near(p.z, W + 3, 0.3)), ('gallows', 'fittings'): lambda p: capz(p) or deckz(p), ('fittings', 'house'): lambda p: near(p.z, B.fd(p.x, p.y), 0.24) and near(p.y, B.WY, 0.1), ('fittings', 'shelter'): lambda p: near(p.z, B.fd(B.XO, p.y), 0.09) or p.x > B.XB - 0.14 or near(p.z, B.fd(B.XO, p.y), 0.35) and abs(p.y) > 2.9,
        ('fittings', 'stairway'): lambda p: near(p.z, B.fd(p.x, p.y), 0.03), ('funnel', 'shelter'): lambda p: near(p.z, B.fd(p.x, p.y), 0.09), ('stairway', 'shelter'): lambda p: p.x > B.CUT[0] - 0.12, ('stations', 'fittings'): deckz, ('foremast', 'fittings'): deckz, ('davits', 'fittings'): lambda p: deckz(p), ('house', 'fittings'): deckz, ('table', 'fittings'): deckz, ('bin', 'fittings'): deckz,
        ('drum', 'gallows'): lambda p: near(p.x, B.NDR['at'][0], 0.14) and near(p.z, B.NDR['at'][2], 0.16) and near(abs(p.y), B.NDR['hw'] + 0.09, 0.07), ('ropep', 'stations'): lambda p: near(p.x, B.RDR['x'], 0.16) and near(p.z, B.rdr_at(1)[2], 0.16), ('ropes', 'stations'): lambda p: near(p.x, B.RDR['x'], 0.16) and near(p.z, B.rdr_at(1)[2], 0.16),
        ('house', 'foremast'): lambda p: False, ('house', 'stations'): lambda p: near(p.z, B.fd(11.7, 0.9) + 0.05, 0.08)}
total = 0; names = list(P)
def show(tag, ps):
    global total
    for c, n in clusters(ps): total += 1; print('%-26s %5d  x %6.2f  y %6.2f  z %6.2f' % (tag, n, *c))
for i, a in enumerate(names):
    for b in names[i + 1:]:
        ok = MEET.get((a, b)) or MEET.get((b, a)) or (lambda p: False); ps = [p for p in hits(T[a], T[b]) if not ok(p)]; show(a + ' / ' + b, ps)
# ---- points against the hull's side
OUTSIDE = {'anode', 'prop', 'af', 'rubber', 'stripe', 'lampR', 'lampG'}; cnt = collections.Counter(); ex = {}
for nm, obs in P.items():
    if nm in ('hull', 'rub', 'linings', 'marks', 'under', 'ladder'): continue
    for o in obs:
        for v in o.data.vertices:
            x, y, z = v.co
            if not 0.2 < x < 14.2 or z < W: continue
            p = B.at_x(x, z, lambda q: q) if x > 9 else x; s_ = B.zs(p); ya = B.y_out(p, min(z, s_))
            if z < s_ - 0.02 and abs(y) > ya + 0.022 and not (nm == 'fittings' and any(near(x, q, 0.24) for q in B.PORTS)): cnt[(nm, 'outside')] += 1; ex.setdefault((nm, 'outside'), tuple(round(q, 2) for q in v.co))
            zd = B.z_deck(p)
            if zd + 0.06 < z < s_ - 0.03 and B.yin(p, z) + 0.035 < abs(y) < ya - 0.012: cnt[(nm, 'in the bulwark')] += 1 - (nm == 'shelter' and x > B.XB - 0.13); ex.setdefault((nm, 'in the bulwark'), tuple(round(q, 2) for q in v.co))
for k, n in cnt.items():
    if n: total += 1; print(k, n, ex[k])
# ---- what moves and what the game sets there
def cyl(c, ax, r0, l, seg=48):
    A = Acc('c'); K.lathe(A, c, ax, [(0, r0), (l, r0)], B.C['steel'], seg); o = A.done(35); t = tree([o]); bpy.data.objects.remove(o); return t
def box(x0, x1, y0, y1, z0, z1): A = Acc('b'); K.rbox(A, x0, x1, y0, y1, z0, z1, B.C['steel'], 0.0); o = A.done(35); t = tree([o]); bpy.data.objects.remove(o); return t
def tube(pts, r): A = Acc('t'); K.sweep(A, pts, r, B.C['steel'], 10); o = A.done(35); t = tree([o]); bpy.data.objects.remove(o); return t
def against(tag, t, skip=(), keep=lambda p: True):
    for nm in names:
        if nm not in skip: show(tag + ' / ' + nm, [p for p in hits(t, T[nm]) if keep(p)])
g = B.NDR; against('the net drum turning', cyl((g['at'][0], -g['hw'] - 0.02, g['at'][2]), (0, 1, 0), g['r'] + 0.02, 2 * g['hw'] + 0.04), ('drum',))
for sg, nm in ((1, 'ropep'), (-1, 'ropes')):
    c = B.rdr_at(sg); w = (B.RDR['y1'] - B.RDR['y0']) / 2; against('rope drum turning ' + nm, cyl((c[0], c[1] - w - 0.018, c[2]), (0, 1, 0), B.RDR['r'] + 0.02, 2 * w + 0.036), (nm,))
    a, b, d = B.rope_line(sg); q = a + (b - a).normalized() * 0.16; q2 = b - (b - a).normalized() * 0.16; against('rope aft-davit ' + nm, tube([q, q2], 0.05)); e = (d - b).normalized(); against('rope davit-drum ' + nm, tube([b + e * 0.26, d - e * 0.14], 0.03))
cx, cy, _ = B.CR; zf = B.fd(cx, cy); deckonly = lambda p: p.z > zf + 0.06
against('the crane\'s foot', box(cx - 0.33, cx + 0.33, cy - 0.33, cy + 0.33, zf + 0.03, zf + 0.44), keep=deckonly); against('the crane folded', box(cx - 0.40, cx + 0.45, cy - 1.20, cy + 0.98, zf + 0.44, zf + 1.92))
s = 0.85; tx, ty = B.TUB; against('the tub', box(tx - 0.54 * s, tx + 0.54 * s, ty - 0.36 * s, ty + 0.36 * s, ZD + 0.07, ZD + 0.68))
for sg in (1, -1): against('a raft', box(8.98 - 0.36, 8.98 + 0.36, sg * 0.88 - 0.6, sg * 0.88 + 0.6, B.ZM + 0.10, B.ZM + 0.62))
XM = B.XM; back = lambda q: (XM - q[2], -q[0], q[1] + B.WLE); an = B.anchors()
for i, q in enumerate(an['crewSpots']): x, y, z = back(q); against('man at %d (%.1f, %.1f)' % (i, x, y), cyl((x, y, z + 0.06), (0, 0, 1), 0.24, 1.72, 20))
x, y, z = back(an['skipperAt']); against('the skipper', cyl((x, y, z + 0.06), (0, 0, 1), 0.17, 1.66, 20))
x0, x1, y0, y1 = B.HOLD; against('the hatch lid up', box(x0, x1, y1 - 0.02, y1 + 0.05, ZD + 0.52, ZD + 0.42 + (y1 - y0)))
# the doors swung a quarter: the leaf's place out from its hinge
u0, u1 = B.DU; xa, xb = 10.15 - u1, 10.15 - u0; against('the wheelhouse door open', box(xa - 0.045, xa - 0.005, B.WY + 0.05, B.WY + 0.05 + (u1 - u0), B.Z0 + 0.20, B.Z0 + B.DZ - 0.02)); against('the cabin door open', box(B.XB - 0.10 - 0.62, B.XB - 0.10, B.BDOOR[0] - 0.05, B.BDOOR[0] - 0.01, ZD + 0.16, ZD + 1.90))
# the largest length on the model itself (forskrift 30.06.2015 nr. 823 § 2: deck, bulwark, stern roller and a fixed fender count; the ladder,
# the flagstaff and the anchor's roller in the bow are not on the list)
def xs(nm, but=()): return [(o.matrix_world @ o.data.vertices[i].co).x for o in P[nm] for f in o.data.polygons if o.data.materials[f.material_index].name not in but for i in f.vertices]
HL = [x for nm in ('hull', 'linings', 'rub', 'coaming', 'pound', 'gallows') if nm in P for x in xs(nm)] + [x for x in xs('fittings', ('mast',)) if x < 0.5]; loa = max(HL) - min(HL)
print('largest length %.3f m (%.3f to %.3f), %.2f at the most' % (loa, min(HL), max(HL), B.L), 'OK' if loa <= B.L + 0.0005 else 'FEIL'); total += loa > B.L + 0.0005
print('TOTAL', total)
