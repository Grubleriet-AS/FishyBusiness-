"""The clip check for snurrevad11.py (sulebas-bygging.md kap. 5, 11-13): the boat's parts built one by one, each as a mesh of its own, and
every pair of them tested triangle against triangle (BVH), beside the older scripts' check of points against the hull's side.
1. Part against part: where two parts meet by design (a foot on the deck, a rail on the cap, a brace in its post) the place stands in
   MEET; every other overlap is a clash.
2. Points against the hull: nothing but the fender, the half-rounds, the lanterns, the ladder and the rings of the openings outside her side,
   and nothing inside the bulwark's plating.
3. What the game sets on her and what moves: the drums turning (their swept cylinders), the seine rope's way from the block over the stern
   over its drum to the traveller, the bleeding tub, the raft, the ring buoys, a man at each of the crew's places, the hatch lid and the
   door swinging open. None of them may touch anything they do not rest on.
    python3.11 tools/boats/qa/clip_snurrevad11.py [-v]"""
import os, sys, math, importlib.util, collections
BOATS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, BOATS); VERB = '-v' in sys.argv
spec = importlib.util.spec_from_file_location('B', os.path.join(BOATS, 'snurrevad11.py')); B = importlib.util.module_from_spec(spec); sys.argv = ['x', 'fast', 'dry']; spec.loader.exec_module(B)
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
from bpyutil import *
import hullkit as K
reset(); B.colours(); G = Acc('glass'); P = {}
def part(nm, f):
    B.EXTRA.clear(); A = Acc(nm); r = f(A); obs = [A.done(35)] + list(B.EXTRA); P[nm] = [o for o in obs if o]; return r
M = K.Mesh('hull'); B.hull_shell(M, True); h = M.done(30); K.cut_holes(h, B.cutters()); P['hull'] = [h]
crown = part('house', lambda A: B.house(A, G, True))
for nm, f in (('linings', B.linings), ('rub', lambda A: B.rub_strakes(A, True)), ('trunk', lambda A: B.trunk(A, G)), ('mast', lambda A: B.mast(A, crown)), ('tower', B.tower), ('gallows', B.gallows), ('station', B.rope_station), ('coaming', B.coaming),
              ('pound', B.net_pound), ('bin', B.bin_), ('fittings', B.deck_fittings), ('ladder', B.boarding), ('marks', B.marks), ('under', B.under)): part(nm, f)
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
alz = lambda p: near(p.z, B.capz(max(0, p.x)) + B.ALH, 0.06); atp = lambda p, q, d: math.dist(p, q) < d
MEET = {('fittings', 'hull'): lambda p: deckz(p) or capz(p) or near(p.z, B.capz(min(p.x, B.XF)), 0.20) and p.x > 10.0 or p.x < 0.2 or (p.x < 6 and abs(p.y) > B.yin(p.x, min(p.z, B.zs(p.x))) - 0.06) or near(p.x, B.XS, 0.04),
        ('tower', 'hull'): lambda p: deckz(p) or capz(p), ('station', 'hull'): deckz, ('gallows', 'hull'): lambda p: deckz(p), ('pound', 'hull'): lambda p: deckz(p) or abs(p.y) > B.yin(p.x, p.z) - 0.04, ('bin', 'hull'): deckz, ('coaming', 'hull'): capz,
        ('house', 'hull'): lambda p: near(p.z, B.deck_z(p.x, p.y), 0.14) or near(p.x, B.XS, 0.05), ('trunk', 'hull'): deckz, ('trunk', 'house'): lambda p: near(p.x, B.WX1, 0.16),
        ('linings', 'hull'): lambda p: True, ('rub', 'hull'): lambda p: True, ('marks', 'hull'): lambda p: True, ('under', 'hull'): lambda p: True, ('ladder', 'hull'): lambda p: p.x > -0.02, ('mast', 'house'): lambda p: p.z > B.H.zr - 0.17 or near(p.x, B.LAMP[0], 0.22) and near(p.z, B.LAMP[1], 0.08), ('mast', 'tower'): lambda p: p.z > B.ZAM - 0.12,
        ('fittings', 'linings'): lambda p: p.x < 0.25, ('gallows', 'fittings'): deckz, ('fittings', 'house'): lambda p: near(p.z, B.deck_z(p.x, p.y), 0.05) or near(p.x, B.WX0, 0.06), ('station', 'fittings'): deckz, ('bin', 'fittings'): deckz, ('trunk', 'fittings'): deckz, ('tower', 'fittings'): deckz, ('pound', 'fittings'): deckz, ('coaming', 'fittings'): lambda p: capz(p) or alz(p),
        ('coaming', 'linings'): capz, ('coaming', 'tower'): alz, ('coaming', 'gallows'): alz, ('coaming', 'ladder'): alz, ('coaming', 'mast'): alz, ('tower', 'gallows'): lambda p: near(p.z, B.ZXB, 0.14),
        ('drum', 'gallows'): lambda p: near(p.x, B.NDR['at'][0], 0.12) and near(p.z, B.NDR['at'][2], 0.13) and near(abs(p.y), B.NDR['hw'] + 0.075, 0.06), ('ropep', 'station'): lambda p: near(p.x, B.RDR['x'], 0.12) and near(p.z, B.RDR['z'], 0.12), ('ropes', 'station'): lambda p: near(p.x, B.RDR['x'], 0.12) and near(p.z, B.RDR['z'], 0.12)}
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
            if not 0.2 < x < 10.4 or z < W: continue
            p = B.at_x(x, z, lambda q: q) if x > 9 else x; s_ = B.zs(p); ya = B.y_out(p, min(z, s_))
            if z < s_ - 0.02 and abs(y) > ya + 0.022 and not (nm == 'fittings' and B.BIN[0] - 0.15 < x < B.BIN[1] + 0.1 and y < 0): cnt[(nm, 'outside')] += 1; ex.setdefault((nm, 'outside'), tuple(round(q, 2) for q in v.co))
            zd = B.z_deck(p)
            if zd + 0.06 < z < s_ - 0.03 and B.yin(p, z) + 0.035 < abs(y) < ya - 0.012: cnt[(nm, 'in the bulwark')] += 1; ex.setdefault((nm, 'in the bulwark'), tuple(round(q, 2) for q in v.co))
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
    c = B.rdr_at(sg); w = B.RDR['w'] / 2; against('rope drum turning ' + nm, cyl((c[0], c[1] - w - 0.016, c[2]), (0, 1, 0), B.RDR['r'] + 0.015, 2 * w + 0.032), (nm,))
    a, b, d = B.rope_line(sg); q = a + (b - a).normalized() * 0.12; against('rope block-drum ' + nm, tube([q, b], 0.02)); e = (d - b).normalized(); against('rope drum-traveller ' + nm, tube([b, d - e * 0.10], 0.02))
s = B.TS; tx, ty = B.TUB; against('the tub', box(tx - 0.54 * s, tx + 0.54 * s, ty - 0.36 * s, ty + 0.36 * s, ZD + 0.07, ZD + 0.61))
against('the raft', box(7.48 - 0.36, 7.48 + 0.36, -0.6, 0.6, B.ZM + 0.09, B.ZM + 0.50)); against('the buoy at the house', cyl((6.96, -B.WY - 0.012, B.Z0 + 0.42), (0, -1, 0), 0.37, 0.10)); against('the buoy inside the rail', cyl((B.BUOY, B.yin(B.BUOY, ZD + 0.62) - 0.080, ZD + 0.62), (0, -1, 0), 0.37, 0.10))
XM = B.XM; back = lambda q: (XM - q[2], -q[0], q[1] + B.WLE); an = B.anchors()
for i, q in enumerate(an['crewSpots']): x, y, z = back(q); against('man at %d (%.1f, %.1f)' % (i, x, y), cyl((x, y, z + 0.06), (0, 0, 1), 0.24, 1.72, 20))
x, y, z = back(an['skipperAt']); against('the skipper', cyl((x, y, z + 0.06), (0, 0, 1), 0.17, 1.66, 20))
x0, x1, y0, y1 = B.HOLD; against('the hatch lid up', box(x0, x1, y1 - 0.02, y1 + 0.05, ZD + 0.52, ZD + 0.42 + (y1 - y0)))
# the door swung a quarter aft from its hinge to starboard, over the step
u0, u1 = B.DU; yh = B.WY - u0; against('the door open', box(B.WX0 - 0.05 - (u1 - u0), B.WX0 - 0.05, yh + 0.005, yh + 0.045, B.Z0 + 0.03, B.Z0 + B.DZ - 0.02))
# the largest length on the model itself (forskrift 30.06.2015 nr. 823 § 2: deck, bulwark, stern roller and a fixed fender count; the ladder,
# the flagstaff and the anchor's roller in the bow are not on the list)
def xs(nm, but=()): return [(o.matrix_world @ o.data.vertices[i].co).x for o in P[nm] for f in o.data.polygons if o.data.materials[f.material_index].name not in but for i in f.vertices]
HL = [x for nm in ('hull', 'linings', 'rub', 'coaming', 'pound', 'gallows') if nm in P for x in xs(nm)] + [x for x in xs('fittings', ('mast',)) if x < 0.5]; loa = max(HL) - min(HL)
print('largest length %.3f m (%.3f to %.3f), %.2f at the most' % (loa, min(HL), max(HL), B.L), 'OK' if loa <= B.L + 0.0005 else 'FEIL'); total += loa > B.L + 0.0005
print('TOTAL', total)
