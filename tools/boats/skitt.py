"""The dirt on a boat, shared by the boats' scripts (28.12.2026; Jonas: «se hvordan skitt og renninger lages i dag og om det kan forbedres på
en måte som er mer realistisk»). Until now it was only a colour in the hull's own corners (wear()), 5-15 cm apart, so a run a centimetre
wide came out as a soft cloud, and paint covered it. Here a run is a thin ribbon of its own just off the plate: its edges carry exactly
what lies under it and its middle the dirt, so it fades out to both sides, wanders, thins and forks as water does; a painted face keeps
its shade (PSH). No shader and no texture: it costs triangles in the near version only (about 4 a row).

Where it goes is the point: a run begins where water leaves the boat. Under drains and scuppers, ports, stanchions and rails (Practical
Sailor on black streaks: rain carries the grime out there), under rubber, that bleeds black, from steel fittings, that weep brown, under
the board where the fish is gutted, and along the waterline, where a brown and green stain settles, most at the bow.

    S = Skitt('skitt', wear); at = lambda x, z, o: (point, way out)          # the surface: along her, up, how far off the plate
    S.run(at, x, z, 0.3, 0.012, 'svart', 0.5, mat); S.outlet(...); S.fringe(...); S.tide(...); S.patch(...); obj = S.done()"""
import math
import bmesh
from mathutils import Vector as V, noise

KINDS = {'svart':(0.085, 0.085, 0.090), 'grums':(0.215, 0.195, 0.150), 'rust':(0.400, 0.200, 0.085), 'te':(0.400, 0.300, 0.185),
         'salt':(0.800, 0.815, 0.825), 'blod':(0.300, 0.105, 0.080), 'groent':(0.165, 0.205, 0.095)}
KEEP = {'salt':0.0, 'te':0.30, 'rust':0.40}           # how much of it a painted face shows as shade (the rest: 0.45; she has been to the yard)

def _h(k): return math.modf(abs(math.sin(k * 12.9898 + 4.1) * 43758.5453))[0]
def _n(x, y=0.0): return noise.noise(V((x, y, 3.7)))

class Skitt:
    def __init__(s, name, wear, fine=True, step=0.030):
        """wear(p, m, n): the boat's own, so the ribbon's edges are the plate's colour; fine False: the middle version, big runs only; step: how
        far apart a run's rows are (a bigger boat with longer runs takes a longer one); rag: how ragged a patch's edge is (under 1 rounder); many: a share of the drips fringe() gives"""
        s.name, s.wear, s.fine, s.step = name, wear, fine, step; s.rag = s.many = 1.0; s.bm = bmesh.new(); s.mats = []; s.ix = {}; s.k = 0
        L = s.bm.verts.layers.float; s.a = L.new('a'); s.c = s.bm.verts.layers.float_vector.new('c'); s.q = L.new('q'); s.lv = s.bm.faces.layers.int.new('lv')      # (lv: how high the ribbon lies, 0-13)
    def _off(s): s.k += 1; return 0.0009 + 0.00005 * (s.k % 14)                              # each a hair further out than the last: never two in one plane
    def _v(s, p, a, kind): v = s.bm.verts.new(p); v[s.a] = max(0.0, min(0.95, a)); v[s.c] = V(KINDS[kind]); v[s.q] = KEEP.get(kind, 0.45); return v
    def _f(s, vs, m, out):
        P = [v.co for v in vs]; L = max((P[i] - P[j]).length for i in range(len(P)) for j in range(i))
        if (P[2] - P[0]).cross(P[-1] - P[1] if len(P) > 3 else P[1] - P[0]).length < 0.0002 * L: return      # a needle, where a run peters out: no way it faces, and the smooth shade of its neighbours would take that (29.12.2026)
        f = s.bm.faces.new(vs); f.normal_update()
        if f.normal.dot(out) < 0: f.normal_flip()
        if m.name not in s.ix: s.ix[m.name] = len(s.mats); s.mats.append(m)
        f.material_index = s.ix[m.name]; f[s.lv] = s.k % 14

    def run(s, at, u, z, ln, w, kind, k, mat, seed=0.0, lean=0.0, rim=0.0, cuts=(), fork=True, floor=None):
        """one run from (u, z) down ln: w its half width at the head, k its strength, lean how far along it drifts on its way (aft under
        way), rim: pale salt along both edges (what an outlet leaves), mat the plate's material (or mat(p)), cuts: heights where that
        changes, floor: where it must stop"""
        if floor is not None: ln = min(ln, z - floor)
        if ln < 0.012 or (not s.fine and (ln < 0.16 or k < 0.3)): return
        r = lambda i: _h(seed * 3.17 + u * 91.7 + i * 7.13); o = s._off(); n = max(3, int(round(ln / (s.step if s.fine else 0.09))))
        T = sorted(set([i / n for i in range(n + 1)] + [round((z - c) / ln, 6) for c in cuts if 0.0004 < z - c < ln - 0.0004])); skew = 0.5 * (r(1) - 0.5)
        E = [(-1.0, 0.0, kind), (-0.62, rim, 'salt'), (skew * 0.4, 1.0, kind), (0.62, rim, 'salt'), (1.0, 0.0, kind)] if rim and s.fine else [(-1.0, 0.0, kind), (skew, 1.0, kind), (1.0, 0.0, kind)]
        last = None
        for i, t in enumerate(T):
            c = u + lean * t + (0.035 * ln + 0.004) * _n(t * ln * 7.0 + r(2) * 40, r(3) * 9) * min(1.0, t * 3)
            ww = w * (0.75 + 0.55 * min(1.0, t * 3.5)) * (1 - 0.75 * t ** 2.2) * (1 + 0.45 * _n(t * ln * 26 + r(4) * 30, 5.0))
            a = k * (1 - t) ** 0.75 * (0.92 + 0.55 * _n(t * ln * 17 + r(5) * 50, 9.0)) * (1.0 if t < 0.999 else 0.0)
            row = [];
            for e, f, kd in E: p, q = at(c + e * ww, z - ln * t, o); row.append(s._v(p, a * f, kd))
            if last:
                pm = (last[1].co + row[1].co) / 2; m = mat(pm) if callable(mat) else mat
                for j in range(len(row) - 1): s._f([last[j], last[j + 1], row[j + 1], row[j]], m, q)
            last = row
        if fork and s.fine and ln > 0.14 and r(6) > 0.45:                                        # it parts on the way: a thinner arm to one side
            t = 0.18 + 0.35 * r(7); d = (1 if r(8) > 0.5 else -1) * w * 1.1
            for c in cuts: t = (z - c + 0.012) / ln if abs(z - ln * t - c) < 0.012 else t       # (not off the very edge it runs over)
            s.run(at, u + lean * t + d * 0.6, z - ln * t, ln * (0.25 + 0.45 * r(9)), w * 0.55, kind, k * 0.62, mat, seed + 1.7, lean * 0.6 + d * 1.6, 0.0, cuts, False, floor)

    def outlet(s, at, u, z, ln, w, kind, k, mat, seed=0.0, lean=0.0, cuts=(), floor=None, rim=0.45):
        """under a drain, a scupper or a bilge outlet: one broad run with a salt rim, and two to four thin ones that left the lip beside it"""
        s.run(at, u, z, ln, w, kind, k, mat, seed, lean, rim, cuts, True, floor)
        if s.fine:
            for i in range(2 + int(2.9 * _h(seed + u * 13))):
                q = _h(seed * 5 + i * 3.3 + u); s.run(at, u + (q - 0.5) * 3.4 * w, z + 0.002, ln * (0.25 + 0.55 * _h(seed + i * 9.1)), w * (0.22 + 0.25 * _h(i + seed)), kind, k * (0.45 + 0.4 * q), mat, seed + 10 + i, lean * 0.6, 0.0, cuts, False, floor)

    def fringe(s, at, u0, u1, z, per_m, ln, kind, k, mat, seed=0.0, w=0.006, clear=(), lean=0.0, cuts=(), floor=None):
        """what drips off an edge (a fender, a strake, a rail) along u0..u1: z(u) the edge, per_m how many a metre, most of them short and a
        few up to ln long, gathered where the noise has it; clear: the stretches (from, to) to leave alone (a name, a mark)"""
        n = int((u1 - u0) * per_m * s.many); zf = z if callable(z) else (lambda u: z); fl = floor if callable(floor) else (lambda u: floor)
        for i in range(n):
            r = [_h(seed * 7.7 + i * 1.913 + q * 0.37) for q in range(5)]; u = u0 + (u1 - u0) * (i + r[0]) / n
            if any(a < u < b for a, b in clear) or _n(u * 2.6 + seed * 5, 2.0) < -0.12: continue
            l = ln * (0.10 + 0.90 * r[1] ** 3.0); f = fl(u) if floor is not None else None
            s.run(at, u, zf(u), l, w * (0.55 + 0.9 * r[2]), kind, k * (0.45 + 0.55 * r[3]), mat, seed + i, lean * l, 0.0, cuts(u) if callable(cuts) else cuts, True, f)

    def tide(s, at, u0, u1, z, h, kind, k, mat, seed=0.0, step=0.035):
        """the stain along the waterline: z(u) its foot, h(u) how high it reaches, its upper edge ragged and its strength patchy"""
        step *= s.step / 0.030 if s.fine else 4
        z0, h0 = z, h; z = z0 if callable(z0) else (lambda u: z0); h = h0 if callable(h0) else (lambda u: h0)
        o = s._off(); n = max(2, int((u1 - u0) / step)); last = None
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; j = 0.55 + 0.9 * _n(u * 5.0, seed) + 0.75 * _n(u * 19.0, seed + 4) + (0.45 * _h(i * 3.7 + seed) if s.fine else 0.2); hh = max(0.006, h(u) * max(0.12, j)); a = k * (0.78 + 0.5 * _n(u * 3.1, seed + 9)); row = []
            for f, g in ((0.0, 1.0), (0.42, 0.62), (1.0, 0.0)): p, q = at(u, z(u) + hh * f, o); row.append(s._v(p, a * g, kind))
            if last:
                m = mat((last[1].co + row[1].co) / 2) if callable(mat) else mat
                for j in range(2): s._f([last[j], row[j], row[j + 1], last[j + 1]], m, q)
            last = row

    def patch(s, at, u, v, r, kind, k, mat, seed=0.0, sx=1.0, sy=1.0, seg=11):
        """a stain on a flat (blood by the gutting board, a trodden mark): ragged, darkest in the middle; sx, sy its stretch"""
        if not s.fine: return
        o = s._off(); p, q = at(u, v, o); c = s._v(p, k, kind); R = []
        for f, g in ((0.55, 0.72), (1.0, 0.0)):
            R.append([]);
            for i in range(seg): a = 2 * math.pi * i / seg; g_ = s.rag; d = r * f * (1 - 0.28 * g_ + g_ * (0.55 * _h(seed + i * 2.3) + 0.35 * _n(i * 0.9, seed))); R[-1].append(s._v(at(u + d * sx * math.cos(a), v + d * sy * math.sin(a), o)[0], k * g, kind))
        for i in range(seg):
            j = (i + 1) % seg; m = mat(p) if callable(mat) else mat; s._f([c, R[0][i], R[0][j]], m, q); s._f([R[0][i], R[1][i], R[1][j], R[0][j]], m, q)

    def done(s):
        """the object, smooth, its corners' TINT the boat's own wear mixed toward the dirt, its PSH the shade that stays under paint; None when empty"""
        bm = s.bm
        if not len(bm.faces): bm.free(); return None
        import bpy
        T = bm.loops.layers.float_color.new('TINT'); S = bm.loops.layers.float_color.new('PSH'); W = bm.loops.layers.float_color.new('FILM')
        for f in bm.faces:
            m = s.mats[f.material_index]; b = m['rgb']; f.normal_update(); f.smooth = True
            for l in f.loops:
                v = l.vert; t = s.wear(v.co, m, f.normal) or [1.0, 1.0, 1.0]; a = v[s.a]; c = [v[s.c][i] / max(b[i], 1e-3) for i in range(3)]; k = v[s.q] * a
                h = max(0.45, min(1.0, (t[3] if len(t) > 3 else 1.0) * (1 - k)))
                l[T] = (*[t[i] + (c[i] - t[i]) * a for i in range(3)], 1.0); l[S] = (h, h, h, 1.0); l[W] = (*[c[i] * a for i in range(3)], a)
        L = bm.verts.layers; L.float.remove(L.float['a']); L.float.remove(L.float['q']); L.float_vector.remove(L.float_vector['c'])
        me = bpy.data.meshes.new(s.name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(o)
        for m in s.mats: me.materials.append(m)
        o['film'] = 1; return o

def lay(film, boat):
    """after the boat's shade is baked (bpyutil.bake_ao): each corner of the film takes the colour, the paint's shade and the baked shade of the
    very triangle under it, mixed toward the dirt by its own strength, so an edge of strength 0 cannot be told from the plate. (With the
    wear worked out at the film's own points, finer than the plate's corners, every edge showed as a line.) Where a ribbon lies over another
    (an arm that parts from a run, a run down through the stain at the water), it takes the lower one's colour the same way: its clean edge
    cut a pale sliver out of the dirt under it (the plastsjark, 28.12.2026)"""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    me = boat.data; me.calc_loop_triangles(); names = [m.name for m in me.materials]; want = {m.name for m in film.data.materials}; P = [v.co.copy() for v in me.vertices]
    A, T, S = (me.color_attributes.get(k) for k in ('AO', 'TINT', 'PSH')); tris = {}
    for t in me.loop_triangles:
        n = names[t.material_index]
        if n in want: tris.setdefault(n, []).append(t)
    tree = {n: BVHTree.FromPolygons(P, [tuple(t.vertices) for t in L]) for n, L in tris.items()}
    fm = film.data
    if 'AO' not in fm.color_attributes: fm.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER')
    fA, fT, fS, fW = (fm.color_attributes[k] for k in ('AO', 'TINT', 'PSH', 'FILM')); far = 0
    lv = [d.value for d in fm.attributes['lv'].data] if 'lv' in fm.attributes else [0] * len(fm.polygons); fm.calc_loop_triangles(); FP = [v.co.copy() for v in fm.vertices]; FT = list(fm.loop_triangles); mi = [p.material_index for p in fm.polygons]
    ribbons = BVHTree.FromPolygons(FP, [tuple(t.vertices) for t in FT]); lie = 0
    def below(q, l, m):
        """the highest ribbon under this one at q: its triangle and the weights there, or None"""
        best = None
        for co, _, i, d in ribbons.find_nearest_range(q, 0.0011):
            t = FT[i]; k = lv[t.polygon_index]
            if k < l and mi[t.polygon_index] == m and (best is None or k > best[0]): best = (k, t, co)
        return best and (best[1], poly_3d_calc([FP[i] for i in best[1].vertices], best[2]))
    for f in sorted(fm.polygons, key=lambda f: lv[f.index]):
        n = fm.materials[f.material_index].name
        for li in f.loop_indices:
            q = fm.vertices[fm.loops[li].vertex_index].co; hit = tree[n].find_nearest(q, 0.012) if n in tree else (None,)
            if hit[0] is None: far += 1; fA.data[li].color = (1, 1, 1, 1); continue
            t = tris[n][hit[2]]; w = poly_3d_calc([P[i] for i in t.vertices], hit[0]); g = lambda C: [sum(w[k] * C.data[t.loops[k]].color[i] for k in range(3)) for i in range(4)]
            ao = g(A)[0]; fA.data[li].color = (ao, ao, ao, 1.0); W = fW.data[li].color; a = W[3]; o = below(q, lv[f.index], f.material_index)
            gf = o and (lambda C: [sum(o[1][k] * C.data[o[0].loops[k]].color[i] for k in range(3)) for i in range(4)]); lie += bool(o)
            if T:
                c = gf(fT) if o else g(T); c = c if c[3] > 0.5 else [1.0, 1.0, 1.0, 1.0]; fT.data[li].color = (*[c[i] * (1 - a) + W[i] for i in range(3)], 1.0)
            if S and g(S)[3] > 0.5 and (a < 0.02 or o): h = (gf(fS) if o else g(S))[0]; h = min(h, fS.data[li].color[0]) if a >= 0.02 else h; fS.data[li].color = (h, h, h, 1.0)
    fm.color_attributes.remove(fm.color_attributes['FILM']); print('film: %d corners, %d over nothing, %d over another ribbon' % (len(fm.loops), far, lie))
    if 'lv' in fm.attributes: fm.attributes.remove(fm.attributes['lv'])
