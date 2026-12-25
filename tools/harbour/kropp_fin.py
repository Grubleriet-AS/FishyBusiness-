"""The people's rounding (25.12.2026, Jonas: «Om båtene har 150k trekanter, burde jo mannskapet ha litt mer enn 6400 tror du ikke??»): the
garments, the hair, the hats and the shoes are built on few rings and columns (kropp_plagg.py, kropp_hode.py), and their outlines
showed the corners. Here an edge that cuts a corner is split, and its middle laid on the curve that the surface turns along there. Flat cloth
gets nothing, so the triangles go where a corner was to be seen. The places that were there stay where they were.

  refine(M, eps, angle)   a kropp_plagg.Mesh, finer. eps: how far (m) an edge may lie from its curve before it is split; angle: what
                          is a crease and stays one (as mesh_obj's)
  seam                    where two parts meet edge to edge (the sleeve and the armhole) both must split alike: the middles the first
                          part gave its open edges, by place, which the next ones take"""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _orient(M):
    """the faces turned the way they look (as kropp_bygg.mesh_obj does), so that their pieces need no reference point"""
    out = []
    for ids, m, ref, inside in M.f:
        p = [M.v[i] for i in ids]; n = _nor(p); c = sum(p) / len(p); flip = (n @ (c - ref) < 0) != inside
        out.append((tuple(reversed(ids)) if flip else tuple(ids), m))
    return out


def _nor(p): return np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else np.cross(p[2] - p[0], p[3] - p[1])


def _corner_normals(V, F, rep, cosa):
    """for each face the smooth normals of its corners (a crease parts them), and for each edge (by place) its faces and whether it is smooth"""
    fn = []; E = {}
    for k, (ids, _) in enumerate(F):
        n = _nor([V[i] for i in ids]); l = np.linalg.norm(n); fn.append(n / l if l > 1e-14 else n)
        for q in range(len(ids)):
            a, b = rep[ids[q]], rep[ids[(q + 1) % len(ids)]]
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append(k)
    smooth = {e: len(f) == 2 and float(fn[f[0]] @ fn[f[1]]) > cosa for e, f in E.items()}; par = {}
    def find(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    for (a, b), f in E.items():
        if smooth[(a, b)]:
            for v in (a, b): par[find((f[0], v))] = find((f[1], v))
    S = {}
    for k, (ids, _) in enumerate(F):
        for q in range(len(ids)):
            a = V[ids[q - 1]] - V[ids[q]]; b = V[ids[(q + 1) % len(ids)]] - V[ids[q]]; l = np.linalg.norm(a) * np.linalg.norm(b)
            if l > 1e-14: r = find((k, rep[ids[q]])); S[r] = S.get(r, 0) + fn[k] * math.acos(max(-1.0, min(1.0, float(a @ b) / l)))
    def cn(k, v): n = S.get(find((k, v))); return fn[k] if n is None or np.linalg.norm(n) < 1e-9 else n / np.linalg.norm(n)
    return cn, E, smooth


def _middles(V, F, eps, cosa, seam=None, lay=None, least=0.007):
    """the edges to split, by place: (a, b) -> the middle. lay(p, a, b): where a middle belongs that lies on something (kropp_plagg.Mesh.lay)"""
    key = {}; rep = [key.setdefault(tuple(np.round(p, 6)), i) for i, p in enumerate(V)]; cn, E, smooth = _corner_normals(V, F, rep, cosa); out = {}
    line = {}                                                         # the creases and the open edges, as lines: what each place on one goes on to
    for (a, b), s in smooth.items():
        if not s: line.setdefault(a, []).append(b); line.setdefault(b, []).append(a)
    def tangent(a, b):          # the line's way at a, on its way to b: along the neighbours on each side; at a corner or an end straight to b
        d = V[b] - V[a]; l = np.linalg.norm(d); best = None
        for c in line.get(a, []):
            if c == b: continue
            e = V[a] - V[c]; k = float(e @ d) / max(np.linalg.norm(e) * l, 1e-12)
            if k > 0.5 and (best is None or k > best[0]): best = (k, e / np.linalg.norm(e))
        if best is None: return d
        t = best[1] + d / l; return t / np.linalg.norm(t) * l
    for (a, b), f in E.items():
        A, B = V[a], V[b]; d = B - A; l = np.linalg.norm(d); mid = (A + B) / 2; sk = None
        if seam is not None and len(f) == 1:
            sk = tuple(sorted((tuple(np.round(A, 5) + 0.0), tuple(np.round(B, 5) + 0.0))))
            if sk in seam:
                if seam[sk] is not None: out[(a, b)] = seam[sk]
                continue
        if lay: q = lay(mid, a, b)
        elif smooth[(a, b)]: na, nb = cn(f[0], a), cn(f[0], b); q = mid - ((d @ na) * na - (d @ nb) * nb) / 8
        else: q = mid + (tangent(a, b) + tangent(b, a)) / 8
        s = q - mid; g = np.linalg.norm(s)
        if g > 0.16 * l: q = mid + s * (0.16 * l / g)
        go = g > eps and l > least
        if go: out[(a, b)] = q
        if sk is not None: seam[sk] = q if go else None
    return rep, out


def _split(M, F, rep, mids):
    """the faces F cut by the middles: the pieces, every edge the same from both its sides"""
    new = {}; res = []
    def at(i, j):
        e = (min(rep[i], rep[j]), max(rep[i], rep[j]))
        if e not in mids: return None
        k = (min(i, j), max(i, j))
        if k not in new:
            new[k] = M.add(mids[e], (M.s[i] + M.s[j]) / 2); M.src.append(mixed(M.src, (i, j)))
            if i in M.under or j in M.under: M.under[new[k]] = [w for v in (i, j) for w in M.under.get(v, [])]
            if i in M.lay and j in M.lay: n = M.lay[i][0] + M.lay[j][0]; M.lay[new[k]] = (n / np.linalg.norm(n), (M.lay[i][1] + M.lay[j][1]) / 2)
            if i in M.cloth and j in M.cloth: M.cloth.add(new[k])
        return new[k]
    for ids, m in F:
        n = len(ids)
        if n > 4: res.append((ids, m)); continue
        h = [at(ids[q], ids[(q + 1) % n]) for q in range(n)]; k = sum(x is not None for x in h)
        if not k: res.append((ids, m)); continue
        if n == 3:
            q = next(i for i in range(3) if (h[i] is not None) and (k != 2 or h[i - 1] is None)); a, b, c = (ids[(q + i) % 3] for i in range(3)); x, y, z = (h[(q + i) % 3] for i in range(3))          # (the first of the split ones first)
            res += [((a, x, c), m), ((x, b, c), m)] if k == 1 else [((x, b, y), m), ((a, x, y, c), m)] if k == 2 else [((a, x, z), m), ((x, b, y), m), ((z, y, c), m), ((x, y, z), m)]
        elif k == 4:
            v = sum(M.v[x] for x in h) / 2 - sum(M.v[i] for i in ids) / 4; c = M.add(v, sum(M.s[i] for i in ids) / 4); M.src.append(mixed(M.src, ids)); u = [w for i in ids for w in M.under.get(i, [])]
            if u: M.under[c] = u
            if all(i in M.cloth for i in ids): M.cloth.add(c)
            if all(i in M.lay for i in ids): q = sum(M.lay[i][0] for i in ids); M.lay[c] = (q / np.linalg.norm(q), sum(M.lay[i][1] for i in ids) / 4)
            res += [((ids[q], h[q], c, h[q - 1]), m) for q in range(4)]
        else:
            q = next(i for i in range(4) if (h[i] is not None and (h[(i + 2) % 4] is not None if k == 3 or (k == 2 and h[(i + 1) % 4] is None and h[i - 1] is None) else (k == 1 or h[(i + 1) % 4] is not None)) and (k != 3 or h[(i + 1) % 4] is not None)))
            a, b, c, d = (ids[(q + i) % 4] for i in range(4)); x, y, z = (h[(q + i) % 4] for i in range(3))
            if k == 1: res += [((a, x, d), m), ((x, b, c), m), ((x, c, d), m)]
            elif k == 3: res += [((a, x, z, d), m), ((x, b, y), m), ((x, y, z), m), ((y, c, z), m)]
            elif z is not None: res += [((a, x, z, d), m), ((x, b, c, z), m)]
            else: res += [((x, b, y), m), ((a, x, d), m), ((x, y, d), m), ((y, c, d), m)]
    return res


def mixed(src, ids): h = {}; [h.__setitem__(k, h.get(k, 0.0) + w / len(ids)) for i in ids for k, w in src[i].items()]; return h


def refine(M, eps=0.0008, angle=72, it=2, seam=None):
    # what each vertex is made of among the first ones: the new ones take their bones' weights from those (kropp_bygg.fine_weights), so the
    # cloth bends as it did, only rounder (weighed by their own place, a raised arm drew the finer rows of the shoulder out six times)
    M.coarse = (np.array(M.v), np.array([(f[0][0], f[0][i], f[0][i + 1]) for f in M.f for i in range(1, len(f[0]) - 1)], int)); M.src = [{i: 1.0} for i in range(len(M.v))]
    M.lay = {i: (np.array(n, float), off) for i, (n, off) in getattr(M, 'lay', {}).items()}; M.cloth = set(getattr(M, 'cloth', ())); cosa = math.cos(math.radians(angle))
    F = _orient(M); on = [f for f in F if all(i in M.lay for i in f[0])]; F = [f for f in F if not all(i in M.lay for i in f[0])]
    for _ in range(it):
        rep, mids = _middles(M.v, F, eps, cosa, seam)
        if not mids: break
        F = _split(M, F, rep, mids)
    if on:                                                            # what lies on the cloth (pockets, the zip, buttons) follows the finer cloth
        cl = [f[0] for f in F if all(i in M.cloth for i in f[0])]; bv = BVHTree.FromPolygons([tuple(map(float, p)) for p in M.v], cl)
        def down(p, n, off):
            h = bv.ray_cast(Vector(p + n * 0.02), Vector(-n), 0.04); return p if h[0] is None else np.array(h[0]) + n * off
        for i, (n, off) in M.lay.items(): M.v[i] = down(M.v[i], n, off)
        def lay(mid, a, b): n = M.lay[a][0] + M.lay[b][0]; return down(mid, n / np.linalg.norm(n), (M.lay[a][1] + M.lay[b][1]) / 2)
        for _ in range(it):
            rep, mids = _middles(M.v, on, eps, cosa, None, lay)
            if not mids: break
            on = _split(M, on, rep, mids)
        for i, (n, off) in list(M.lay.items()): M.v[i] = down(M.v[i], n, off)
    M.f = []
    for ids, m in F + on: p = [M.v[i] for i in ids]; M.f.append((ids, m, sum(p) / len(p) - _nor(p) * 1e3, False))
    return M


def refine_pair(A, B, eps, angle, seam):
    """two parts that go on in each other (the sleeve's two halves, the trouser leg's), refined as one: each alone would not see the bend at the seam"""
    import kropp_plagg as G
    M = G.Mesh(); own = []
    for q, P in enumerate((A, B)):
        n = len(M.v); M.v += P.v; M.s += P.s; M.under.update({n + a: [n + b for b in w] for a, w in P.under.items()})
        M.f += [(tuple(n + i for i in ids), (m, q), ref, inside) for ids, m, ref, inside in P.f]
    parts = [(np.array(P.v), np.array([(f[0][0], f[0][i], f[0][i + 1]) for f in P.f for i in range(1, len(f[0]) - 1)], int)) for P in (A, B)]; refine(M, eps, angle, seam=seam)
    for q in (0, 1):
        P = G.Mesh(); P.v = M.v; P.s = M.s; P.under = M.under; P.f = [(ids, m[0], ref, inside) for ids, m, ref, inside in M.f if m[1] == q]; n = q * len(A.v); P.src = [{k - n: w for k, w in h.items()} for h in M.src]; P.compact(); P.coarse = parts[q]; own.append(P)
    return own
