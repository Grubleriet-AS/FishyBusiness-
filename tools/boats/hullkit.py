"""Shared parts for the small boats' scripts (steg 272, 22.12.2026; docs/planer/nye-bater.md): what plast31.py, snekke26.py and skiff59.py
each carry a copy of, gathered once for teinekat.py, juksebat.py and garnsjark.py. The older scripts are left as they are.

    Mesh           one surface whose faces share their points
    shell          the hull as one surface: the outside from the sections, the transom, and the decks from the zones' inner profiles
    holes, tube    openings cut with a boolean, and their linings
    walls, roof    a wheelhouse with real windows and doors, and a roof with its sloping brim
    helm           the console with its screens, the wheel, the lever and the seat
    paint_lines, tint, wear_of   the paint's lines and the wear a corner at a time
    displacement   tonnes under a waterline from the sections
    smooth, sweep, lathe, rbox   a smooth curve through a table, a bent pipe, a turned part, a box with broken edges
    windows, mould_roof, mast_box   walls with round-cornered panes in rubber, a moulded roof with a visor, a moulded mast
    Wall   one flat wall between any four corners, for windows(); a pane may lean (steg 301)
    Sheet, tint_paint   plates whose corners carry a shade of their own, which stays under paint (steg 300, from skiff59.py)
    coil, fender, crate, rail   what lies and hangs on a working deck

Frame (as every boat script): x forward from the transom's top, y to port, z up from the keel's underside; metres."""
import math
import bpy, bmesh
from bpyutil import *
import fittings as F
from mathutils import noise


# ---------- small things ----------
def n3(x, y, z=0.0): return noise.noise(V((x, y, z)))
def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def circle(r, n=16): return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def rr(cx, cy, w, h, r, n=4): return rrect(cx, cy, w, h, max(0.004, min(r, w / 2 - 0.002, h / 2 - 0.002)), n=n)
def even(pts, n):
    """n + 1 points evenly by length along a polyline"""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    if L[-1] < 1e-9: return [pts[0]] * (n + 1)
    out = []; i = 1
    for k in range(n + 1):
        s = L[-1] * k / n
        while i < len(L) - 1 and L[i] < s - 1e-12: i += 1
        t = (s - L[i - 1]) / max(1e-12, L[i] - L[i - 1]); t = max(0.0, min(1.0, t)); a, b = pts[i - 1], pts[i]
        out.append(tuple(a[c] + (b[c] - a[c]) * t for c in range(len(a))))
    return out


# ---------- one surface ----------
class Mesh:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.d = {}; s.mats = []; s.ix = {}; s.kind = s.bm.faces.layers.int.new('kind')
    def mi(s, m):
        if m.name not in s.ix: s.ix[m.name] = len(s.mats); s.mats.append(m)
        return s.ix[m.name]
    def v(s, p):
        k = (round(p[0], 5), round(p[1], 5), round(p[2], 5)); q = s.d.get(k)
        if q is None: q = s.bm.verts.new(V(p)); s.d[k] = q
        return q
    def f(s, pts, m, out=None, kind=0):
        vs = []
        for p in pts:
            q = s.v(p)
            if q not in vs: vs.append(q)
        if len(vs) < 3: return None
        try: fc = s.bm.faces.new(vs)
        except ValueError: return None
        fc.normal_update()
        if fc.calc_area() < 1e-10: s.bm.faces.remove(fc); return None
        fc.material_index = s.mi(m); fc[s.kind] = kind
        if out is not None and fc.normal.dot(V(out)) < 0: fc.normal_flip()
        return fc
    def agree(s):
        """turn the faces that do not agree with their neighbours. f()'s `out` is a guess, and on a sliver nearly square to it (the under edge
        of a lap in the middle of a stern, a stem's narrow bands) it guesses wrong: such a sliver took the light and the baked
        shade of its other side, and stood out as a spot (the snekke, 28.12.2026). Each connected piece keeps the side most of its area has; returns how many"""
        s.bm.faces.index_update(); s.bm.faces.ensure_lookup_table(); seen = {}; turned = 0
        for f0 in s.bm.faces:
            if f0.index in seen: continue
            seen[f0.index] = 1; todo = [f0]; isl = [f0]
            while todo:
                f = todo.pop()
                for l in f.loops:
                    if len(l.edge.link_loops) != 2: continue
                    o = l.link_loop_radial_next
                    if o.face.index in seen: continue
                    seen[o.face.index] = seen[f.index] * (-1 if o.vert == l.vert else 1); isl.append(o.face); todo.append(o.face)
            keep = 1 if sum(seen[f.index] * f.calc_area() for f in isl) >= 0 else -1
            for f in isl:
                if seen[f.index] != keep: f.normal_flip(); turned += 1
        return turned
    def done(s, angle=30, agree=False):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts[:], dist=1e-5)
        bmesh.ops.dissolve_degenerate(s.bm, edges=s.bm.edges[:], dist=1e-6)
        if agree: s.agree()
        return shade(obj_from_bm(s.name, s.bm, s.mats), angle)


def shell(M, xs, section, zones, xof, mat_of, kind_of, transom=None):
    """the hull as one surface. section(x) -> the port half's outside [(y, z, k)] from the centre line to the sheer, the same count at
    every station; mat_of[k], kind_of.get(k, 1) its material and paint kind. zones: [(x0, x1, inner, mats)], inner(x) -> the port half's
    inside [(y, z)] from the sheer in to the centre line, mats the material of each leg; the first zone starts at the transom. Where two
    zones meet the difference between their profiles is closed with a bulkhead (its material: the after zone's 'end', in mats[-1] when a
    string is not given). xof(x, z) carries the transom's rake into the stations."""
    S = {x: [(xof(x, z), y, z, k) for y, z, k in section(x)] for x in xs}
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            A_, B_ = S[a], S[b]
            for j in range(len(A_) - 1):
                k = A_[j][3]; dy = A_[j + 1][1] - A_[j][1]; dz = A_[j + 1][2] - A_[j][2]
                out = (0, sg * dz, -dy) if abs(dy) + abs(dz) > 1e-7 else (0, sg, 0)
                M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], mat_of[k], out, kind_of.get(k, 1))
    def prof(fn, x): return [(xof(x, z), y, z) for y, z in fn(x)]
    first = True
    for zi, zn in enumerate(zones):
        x0, x1, fn, mats = zn[:4]
        st = [x for x in xs if x0 - 1e-9 <= x <= x1 + 1e-9]; R = [prof(fn, x) for x in st]
        for A_, B_ in zip(R, R[1:]):
            for j in range(len(A_) - 1):
                dy = A_[j + 1][1] - A_[j][1]; dz = A_[j + 1][2] - A_[j][2]
                if abs(dy) + abs(dz) < 1e-7: dy = B_[j + 1][1] - B_[j][1]; dz = B_[j + 1][2] - B_[j][2]
                for sg in (1, -1): M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], mats[j], (0, sg * dz, -dy))
        if first:
            # the transom: the outside's whole outline at the first station against the first zone's top, both halves in one face
            T = S[st[0]]; half = [(q[0], q[1], q[2]) for q in T]; top = R[0]
            ring = half + top[1:]; clean = []
            for p in ring:
                if not clean or math.dist(p, clean[-1]) > 1e-5: clean.append(p)
            m_ = transom or mat_of['t']
            for sg in (1, -1): M.f([(p[0], sg * p[1], p[2]) for p in clean], m_, (-1, 0, 0), 1)
            first = False
        if zi + 1 < len(zones):
            a = R[-1]; b = prof(zones[zi + 1][2], st[-1])
            za = sum(p[2] for p in even(a, 12)); zb = sum(p[2] for p in even(b, 12)); out = (1, 0, 0) if za > zb else (-1, 0, 0)
            end = zones[zi][4] if len(zones[zi]) > 4 else mats[-1]
            # (the two profiles run together from the sheer in over the cap: only what lies between them is closed. Where they part down
            # the bulwark's inside, the lower deck's foot and the upper one's, a narrow face of its own, so no face doubles back on itself)
            c = 0
            while c + 1 < min(len(a), len(b)) and math.dist(a[c + 1], b[c + 1]) < 1e-5: c += 1
            pa, pb = a[c:], b[c:]
            if len(pa) < 2 or len(pb) < 2: continue   # (the same profile on both sides)
            d1, d2 = V(pa[1]) - V(pa[0]), V(pb[1]) - V(pb[0]); slim = d1.length > 1e-6 and d2.length > 1e-6 and d1.angle(d2) < 0.15
            if slim: ring = pa[1:] + list(reversed(pb[1:]))
            else: ring = pa + list(reversed(pb))
            clean = []
            for p in ring:
                if not clean or math.dist(p, clean[-1]) > 1e-5: clean.append(p)
            while len(clean) > 1 and math.dist(clean[0], clean[-1]) < 1e-5: clean.pop()
            for sg in (1, -1):
                M.f([(p[0], sg * p[1], p[2]) for p in clean], end, out)
                if slim: M.f([(p[0], sg * p[1], p[2]) for p in (pa[0], pa[1], pb[1])], end, out)
    return S


def paint_lines(M, lines, mats, slope=0.0, xm=0.0, kind=1):
    """the paint's lines cut across the outside (the faces of kind): lines the heights from the bottom up, mats one more than lines"""
    n = V((-slope, 0, 1)).normalized(); at = lambda x, z: z + slope * (x - xm)
    for z in lines:
        g = [f for f in M.bm.faces if f[M.kind] == kind]; ge = list({e for f in g for e in f.edges}); gv = list({v for f in g for v in f.verts})
        bmesh.ops.bisect_plane(M.bm, geom=g + ge + gv, dist=1e-6, plane_co=(xm, 0, z), plane_no=n)
    for f in M.bm.faces:
        if f[M.kind] == kind:
            c = f.calc_center_median(); i = sum(1 for z in lines if c.z > at(c.x, z)); f.material_index = M.mi(mats[i])


# ---------- smooth lines and parts with soft edges (the second round of the catamaran, 22.12.2026: Jonas: «jeg synes båtene du har laget
# ser ganske dårlige ut»; measured against the photographs of real boats, a boat has almost no edge that is not broken or rounded) ----------
def smooth(tab):
    """f(x): a monotone cubic through the table's points (Fritsch-Carlson), level outside its ends. A closure, so nothing is cached by id()"""
    xs = [p[0] for p in tab]; ys = [p[1] for p in tab]; n = len(xs); d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = next(k for k in range(n - 1) if x <= xs[k + 1]); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t * t) * h * m[i + 1]
    return f

def bend(pts, r=0.12, n=5):
    """a polyline with its corners rounded to the radius r (as a bent pipe)"""
    P = [V(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (a - b), (c - b); k = min(r, u.length * 0.48, w.length * 0.48); u.normalize(); w.normalize()
        if u.dot(w) < -0.999: out.append(b); continue
        for i in range(n + 1): t = i / n; out.append((b + u * k) * (1 - t) ** 2 + b * (2 * t * (1 - t)) + (b + w * k) * t * t)
    out.append(P[-1]); return out

FEW = None                   # a boat's budget for what is round: [(up to this radius, the most sides it gets), ...], the last for all the rest
ROUND = False                # a boat whose boxes' broken edges are shaded round, from the one big face to the next (bpyutil.mesh_arrays, BEV): 24 points a box, not 96
def round_off(A, rings):
    """a thin pipe's ends and bends are shaded as its side is (ROUND)"""
    if ROUND and hasattr(A, 'bev'): [f.__setitem__(A.bev, 1) for R in rings for v in R for f in v.link_faces]
def few(r, seg): return seg if FEW is None else min(seg, next((n for q, n in FEW if r <= q), seg))

def sweep(A, pts, r, m, seg=10, caps=True, closed=False, prof=None, up=None):
    """a pipe, a hose or a rope along the points with shared rings, so it reads as one bent length; prof: another section [(a, b)] in place
    of the circle (a along the side, b along up), up: the direction its b keeps to"""
    seg = few(r, seg); P = [V(p) for p in pts]; n = len(P); sec = prof or [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]; k_ = len(sec)
    T = [((P[(i + 1) % n] - P[i - 1]) if closed else (P[min(n - 1, i + 1)] - P[max(0, i - 1)])).normalized() for i in range(n)]
    s0 = T[0].cross(V((0, 0, 1)) if abs(T[0].z) < 0.9 else V((1, 0, 0))).normalized(); R = []
    for i in range(n):
        if up is not None: s0 = T[i].cross(V(up)).normalized()
        else: s0 = (s0 - T[i] * s0.dot(T[i])).normalized()
        u = s0.cross(T[i]).normalized(); R.append([A.v(P[i] + s0 * a + u * b) for a, b in sec])
    for i in range(n if closed else n - 1):
        a, b = R[i], R[(i + 1) % n]; c = (P[i] + P[(i + 1) % n]) / 2
        for k in range(k_): j = (k + 1) % k_; A.f([a[k], a[j], b[j], b[k]], m, (a[k].co + a[j].co + b[j].co + b[k].co) / 4 - c)
    if caps and not closed: A.f(list(R[0]), m, -T[0]); A.f(list(R[-1]), m, T[-1])
    if prof is None and r < 0.05: round_off(A, R)

def lathe(A, c, ax, prof, m, seg=18, caps=True):
    """a turned part: prof [(along, radius)] round the axis ax from c; m a material or a list, one per band"""
    seg = few(max(q for _, q in prof), seg); c = V(c); s, u, d = frame_of(ax); M_ = m if isinstance(m, list) else [m] * (len(prof) - 1)
    R = [[A.v(c + d * t + (s * math.cos(2 * math.pi * k / seg) + u * math.sin(2 * math.pi * k / seg)) * max(r, 1e-4)) for k in range(seg)] for t, r in prof]
    for i in range(len(R) - 1):
        dt, dr = prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]
        for k in range(seg):
            j = (k + 1) % seg; a = 2 * math.pi * (k + 0.5) / seg; A.f([R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], M_[i], (s * math.cos(a) + u * math.sin(a)) * dt - d * dr)
    if caps:
        if prof[0][1] > 2e-3: A.f(list(R[0]), M_[0], -d)
        if prof[-1][1] > 2e-3: A.f(list(R[-1]), M_[-1], d)
    if max(q for _, q in prof) < 0.021 and not isinstance(m, list): round_off(A, R)

def obb(A, c, ax, ay, az, m, b=0.010):
    """a box round c with half-extent vectors ax, ay, az, its edges and corners broken b"""
    if FEW and max(V(ax).length, V(ay).length, V(az).length) < 0.045 and min(V(ax).length, V(ay).length, V(az).length) < 0.008:                    # (a budget: what is as small as a hasp keeps its edges)
        if not (ROUND and hasattr(A, 'bev')): return obox(A, c, ax, ay, az, m)
        c, ax, ay, az = V(c), V(ax), V(ay), V(az); q = {(i, j, k): A.v(c + ax * i + ay * j + az * k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)}
        for s in (-1, 1): A.f([q[s, -1, -1], q[s, 1, -1], q[s, 1, 1], q[s, -1, 1]], m, ax * s); A.f([q[-1, s, -1], q[1, s, -1], q[1, s, 1], q[-1, s, 1]], m, ay * s); A.f([q[-1, -1, s], q[1, -1, s], q[1, 1, s], q[-1, 1, s]], m, az * s)
        return
    c = V(c); E = [V(ax), V(ay), V(az)]; L = [e.length for e in E]; D = [e / l for e, l in zip(E, L)]; b = min(b, min(L) * 0.6)
    P = lambda s, k: c + sum((D[i] * (s[i] * (L[i] - (0 if i == k else b))) for i in range(3)), V())   # (the corner of the face k)
    q = {}; vt = P; f = lambda pts, out: A.poly(pts, m, out)
    if ROUND and hasattr(A, 'bev'):
        def vt(s, k):
            t = (*s, k)
            if t not in q: q[t] = A.v(P(s, k))
            return q[t]
        def f(vs, out): A.f(vs, m, out)[A.bev] = 1
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        for s in (1, -1):
            w = []
            for si, sj in ((-1, -1), (1, -1), (1, 1), (-1, 1)): t = [0, 0, 0]; t[k], t[i], t[j] = s, si, sj; w.append(vt(t, k))
            f(w, D[k] * s)
        for si in (1, -1):
            for sj in (1, -1):                                  # the edge along k
                w = []
                for sk, g in ((-1, i), (1, i), (1, j), (-1, j)): t = [0, 0, 0]; t[k], t[i], t[j] = sk, si, sj; w.append(vt(t, g))
                f(w, D[i] * si + D[j] * sj)
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1): f([vt((sx, sy, sz), k) for k in range(3)], D[0] * sx + D[1] * sy + D[2] * sz)

def rbox(A, x0, x1, y0, y1, z0, z1, m, b=0.010):
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    obb(A, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, 0, 0), (0, (y1 - y0) / 2, 0), (0, 0, (z1 - z0) / 2), m, b)

def panel(A, x0, x1, y0, y1, zf, h, m, r=0.05, step=0.22, edge=None):
    """a flat mat or a panel laid on a deck zf(x, y), h thick, its corners rounded, cut in a grid (so the baked shade stays local)"""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); X = [x0, x0 + r] + [lerp(x0 + r, x1 - r, i / nx) for i in range(1, nx)] + [x1 - r, x1]; Y = [y0, y0 + r] + [lerp(y0 + r, y1 - r, i / ny) for i in range(1, ny)] + [y1 - r, y1]
    def ins(x, y):                                               # (the four corner cells' outer corners drawn in)
        ox, oy = (x0 + r if x < x0 + 1e-6 else x1 - r if x > x1 - 1e-6 else None), (y0 + r if y < y0 + 1e-6 else y1 - r if y > y1 - 1e-6 else None)
        if ox is None or oy is None: return x, y
        return ox + (x - ox) * 0.72, oy + (y - oy) * 0.72
    q = {}
    def v(i, j, dz):
        if (i, j, dz) not in q: x, y = ins(X[i], Y[j]); q[i, j, dz] = A.v((x, y, zf(x, y) + dz))
        return q[i, j, dz]
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1): A.f([v(i, j, h), v(i + 1, j, h), v(i + 1, j + 1, h), v(i, j + 1, h)], m, (0, 0, 1))
    n, k = len(X) - 1, len(Y) - 1; ring = [(i, 0) for i in range(n)] + [(n, j) for j in range(k)] + [(i, k) for i in range(n, 0, -1)] + [(0, j) for j in range(k, 0, -1)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for a, b in zip(ring, ring[1:] + ring[:1]):
        pa, pb = ins(X[a[0]], Y[a[1]]), ins(X[b[0]], Y[b[1]]); A.f([v(a[0], a[1], h), v(b[0], b[1], h), v(b[0], b[1], -0.006), v(a[0], a[1], -0.006)], edge or m, (pb[1] - pa[1], -(pb[0] - pa[0]), 0))


# ---------- walls with round-cornered panes in black rubber, as on the photographs ----------
def windows(A, G, H, bays, m_wall, m_in, m_rub, m_glass, fine=True, step=0.22, zk=None, grime=None, nc=None, tight=False):
    """every wall of the house H as a grid with real openings. bays[i]: [('win', u0, u1, z0, z1, r) or ('door', u0, u1, z0, z1)] along
    wall i; what is between them is wall. The rubber stands proud round each pane, the glass lies 14 mm in, the reveal and the inside
    with its trim behind. zk: a height the grid must keep (the knuckle where the front starts to rake). A window's 7th and 8th: how far
    its left and its right edge lean, the head's u less the sill's. nc(i): how many pieces a pane's corner on wall i is drawn in (an even
    number): more where the skipper sits close behind it. tight: the piece round a pane reaches 12 cm out from it and no further, and the wall
    beside it is grid too (kyst21, 29.12.2026: round a porthole it reached the wall's corner, and the corner's shade lay in a hard-edged bar
    a metre along the wall)"""
    def pane(w):
        """the opening's outline, leaning, and the upright one it came from (what the wall round it is cut after)"""
        kind, u0, u1, z0, z1 = w[:5]; R0 = rrect((u0 + u1) / 2, (z0 + z1) / 2, u1 - u0, z1 - z0, w[5] if len(w) > 5 else 0.07, n_)
        if len(w) < 8: return R0, R0
        return [(pu + lerp(w[6], w[7], (pu - u0) / (u1 - u0)) * ((pz - z0) / (z1 - z0) - 0.5), pz) for pu, pz in R0], R0
    for i in range(H.n):
        n_ = nc(i) if nc and fine else 4 if fine else 2           # (an odd number left the wall's corners open: the piece round the pane has a point of its own there)
        L = H.len(i); nr = H.nrm(i); W = sorted(bays[i] or [], key=lambda w: w[1]); cut = [0.0] + [(a[2] + b[1]) / 2 for a, b in zip(W, W[1:])] + [L]
        def quadgrid(P, us, zs_, m, out):
            q = [[A.v(P(u, z)) for z in zs_] for u in us]
            for a in range(len(us) - 1):
                for b in range(len(zs_) - 1): A.f([q[a][b], q[a + 1][b], q[a + 1][b + 1], q[a][b + 1]], m, out)
        def split(a, b, keep=()):
            K_ = [a] + [k for k in sorted(keep) if a + 0.01 < k < b - 0.01] + [b]; out = [a]
            for p, q in zip(K_, K_[1:]): n = max(1, round((q - p) / step)) if fine else 1; out += [lerp(p, q, t / n) for t in range(1, n + 1)]
            return out
        for side in ((0, 1) if fine else (0,)):
            d = H.t if side else 0.0; out = -nr if side else nr; m = m_in if side else m_wall; zb = H.z0 + 0.004 if side else H.zf; zt = H.zr - (0.004 if side else 0.0); P = lambda u, z: H.P(i, u, z, d)
            if not W: quadgrid(P, split(0.0, L), split(zb, zt, [zk] if zk else []), m, out); continue
            for w, c0, c1 in zip(W, cut, cut[1:]):
                kind, u0, u1, z0, z1 = w[:5]; r = w[5] if len(w) > 5 else 0.07; g = 0.05
                if kind == 'door':
                    quadgrid(P, split(c0, u0), split(zb, zt, [z1]), m, out); quadgrid(P, split(u1, c1), split(zb, zt, [z1]), m, out); quadgrid(P, split(u0, u1), split(z1, zt), m, out)
                    if z0 > zb + 0.01: quadgrid(P, split(u0, u1), [zb, z0], m, out)
                    continue
                za, zc = z0 - g, z1 + g; b0 = u0 - 0.12 if tight and u0 - c0 > 0.34 else c0; b1 = u1 + 0.12 if tight and c1 - u1 > 0.34 else c1; kp = [b for b in (b0, b1) if tight]
                quadgrid(P, split(c0, c1, kp), split(zb, za, [zk] if zk else []), m, out); quadgrid(P, split(c0, c1, kp), split(zc, zt), m, out)
                for ba, bb in ((c0, b0), (b1, c1)):
                    if bb - ba < 0.01: continue
                    quadgrid(P, split(ba, bb), split(za, zc), m, out); bs = b0 if bb == b0 else b1
                    if fine: A.f([A.v(H.P(i, u, z, d - 0.0015 * (1 if side else -1))) for u, z in ((bs - 0.006, za), (bs + 0.006, za), (bs + 0.006, zc), (bs - 0.006, zc))], m, out)
                R, R0 = pane(w); k = n_ + 1; N = len(R); O = []
                box = [(b1, zc), (b0, zc), (b0, za), (b1, za)]                                  # (the corner each arc looks at, in rrect's order)
                for q, (pu, pz) in enumerate(R0):
                    a, t = q // k, (q % k) / max(1, n_); bu, bz = box[a]; su, sz = (bu, pz), (pu, bz); f0, f1 = (su, sz) if a in (0, 2) else (sz, su)
                    O.append((lerp(f0[0], bu, min(1, 2 * t)), lerp(f0[1], bz, min(1, 2 * t))) if t <= 0.5 else (lerp(bu, f1[0], 2 * t - 1), lerp(bz, f1[1], 2 * t - 1)))
                vi = [A.v(P(*p)) for p in R]; vo = [A.v(P(*p)) for p in O]
                if fine:                                    # a strip 1.5 mm behind the two seams, where the wall's points do not meet the frame's: the dark cabin showed through them as a row of dots
                    for z_ in (za, zc): A.f([A.v(H.P(i, u, z, d - 0.0015 * (1 if side else -1))) for u, z in ((c0, z_ - 0.006), (c1, z_ - 0.006), (c1, z_ + 0.006), (c0, z_ + 0.006))], m, out)
                for q in range(N): j = (q + 1) % N; A.f([vi[q], vi[j], vo[j], vo[q]], m, out)
        for w in W:
            kind, u0, u1, z0, z1 = w[:5]
            if kind == 'door':
                lo = H.z0 + 0.004; e = (H.P(i, u1, z1) - H.P(i, u0, z1)).normalized()
                for u, sg in ((u0, 1), (u1, -1)): A.poly([H.P(i, u, z0), H.P(i, u, z0, H.t), H.P(i, u, z1, H.t), H.P(i, u, z1)], m_in, e * sg)
                A.poly([H.P(i, u0, z1), H.P(i, u1, z1), H.P(i, u1, z1, H.t), H.P(i, u0, z1, H.t)], m_in, (0, 0, -1)); continue
            R = pane(w)[0]; cu, cz = (u0 + u1) / 2, (z0 + z1) / 2; N = len(R)
            def at(p, o, d):
                k = math.hypot(p[0] - cu, p[1] - cz) or 1; q = offs[p]; return H.P(i, p[0] + q[0] * o, p[1] + q[1] * o, d)
            offs = {}
            for q in range(N):
                a, b, c = R[q - 1], R[q], R[(q + 1) % N]; t = (c[0] - a[0], c[1] - a[1]); l = math.hypot(*t) or 1; offs[b] = (t[1] / l, -t[0] / l)
            G.poly([at(p, 0.004, 0.014) for p in R], m_glass, nr)
            if not fine: continue
            pr = [(-0.012, 0.014), (-0.013, -0.007), (-0.004, -0.013), (0.012, -0.012), (0.021, -0.005), (0.023, 0.002)]        # the rubber's section: (out from the hole's edge, depth)
            V_ = [[A.v(at(p, o, d)) for o, d in pr] for p in R]
            for q in range(N):
                j = (q + 1) % N
                for k in range(len(pr) - 1):
                    a, b = pr[k], pr[k + 1]; dirn = V((0, 0, 0)); o1 = (offs[R[q]][0] + offs[R[j]][0]) / 2, (offs[R[q]][1] + offs[R[j]][1]) / 2; eu = (H.P(i, u1, cz) - H.P(i, u0, cz)).normalized(); ez = (H.P(i, cu, z1) - H.P(i, cu, z0)).normalized(); od = eu * o1[0] + ez * o1[1]
                    A.f([V_[q][k], V_[j][k], V_[j][k + 1], V_[q][k + 1]], m_rub, nr * (b[0] - a[0]) + od * (b[1] - a[1]))
            a = [A.v(at(p, -0.012, 0.0146)) for p in R]; b = [A.v(at(p, 0.0, 0.0146)) for p in R]              # the rubber's inner lip seen from inside (open, it was a bright ring round the pane)
            for q in range(N): j = (q + 1) % N; A.f([a[q], a[j], b[j], b[q]], m_rub, -nr)
            for o0, d0, o1, d1, mm, dd in ((0.0, 0.014, 0.0, H.t, m_in, 0), (-0.004, H.t + 0.006, 0.014, H.t + 0.006, m_rub, 1)):    # the reveal, the trim inside
                a = [A.v(at(p, o0, d0)) for p in R]; b = [A.v(at(p, o1, d1)) for p in R]
                for q in range(N):
                    j = (q + 1) % N; mid = (a[q].co + b[j].co) / 2; A.f([a[q], a[j], b[j], b[q]], mm, -nr if dd else H.P(i, cu, cz, 0.03) - mid)


class Leaf:
    """a door's leaf as a wall of its own for windows(): wall i of the house H between u0 and u1, zlo and zhi, off m in from its outside"""
    n = 1
    def __init__(s, H, i, u0, u1, zlo, zhi, off=0.012, t=0.034): s.H, s.i, s.u0, s.w, s.off, s.t = H, i, u0, u1 - u0, off, t; s.z0 = s.zf = s.zs = zlo; s.zr = s.zh = zhi
    def len(s, i): return s.w
    def nrm(s, i): return s.H.nrm(s.i)
    def P(s, i, u, z, d=0.0): return s.H.P(s.i, s.u0 + u, z, s.off + d)

class Wall:
    """one flat wall for windows() between its foot a0 -> b0 and its head a1 -> b1 (seen from outside: left to right), u along the foot, z up the
    slope from 0 to h, the mean of its two ends; the lines between run straight, so a wall that narrows takes its panes with it"""
    n = 1
    def __init__(s, a0, b0, a1, b1, t=0.04):
        s.a0, s.b0, s.a1, s.b1 = V(a0), V(b0), V(a1), V(b1); s.t = t; s.w = (s.b0 - s.a0).length; s.h = ((s.a1 - s.a0).length + (s.b1 - s.b0).length) / 2
        s.nn = ((s.b0 - s.a0).normalized() + (s.b1 - s.a1).normalized()).cross((s.a1 - s.a0) + (s.b1 - s.b0)).normalized(); s.z0 = s.zf = 0.0; s.zr = s.h
    def len(s, i=0): return s.w
    def nrm(s, i=0): return s.nn
    def P(s, i, u, z, d=0.0): k, t = u / s.w, z / s.h; return s.a0.lerp(s.b0, k).lerp(s.a1.lerp(s.b1, k), t) - s.nn * d

def door(A, G, H, i, u0, u1, zlo, zhi, C, handle=1, pane=(0.50, 0.93), side=0.115, r=0.075):
    """a shut door in its opening: the black seal all round, the moulded leaf with a round-cornered pane in rubber, a kick plate, three hinges,
    the lever on its plate, a rain gutter over it and the steel sill. handle 1: at u1, -1: at u0"""
    n = H.nrm(i); g = 0.010; lf = Leaf(H, i, u0 + g, u1 - g, zlo + 0.045, zhi - g); hgt = zhi - zlo; P = lambda u, z, d=0.0: H.P(i, u, z, d); eu = (P(u1, zlo) - P(u0, zlo)).normalized()
    windows(A, G, lf, [[('win', side, lf.w - side, zlo + hgt * pane[0], zlo + hgt * pane[1], r)]], C['leaf'], C['lin'], C['gasket'], C['glass'], True, step=0.25)
    for a, b, o in (((u0 + g, zlo + 0.045), (u0 + g, zhi - g), -eu), ((u1 - g, zlo + 0.045), (u1 - g, zhi - g), eu), ((u0 + g, zhi - g), (u1 - g, zhi - g), V((0, 0, 1)))): A.poly([P(*a, 0.012), P(*b, 0.012), P(*b, 0.046), P(*a, 0.046)], C['leaf'], o)
    sweep(A, [P(u0 + 0.002, zlo + 0.02, 0.016), P(u0 + 0.002, zhi - 0.002, 0.016), P(u1 - 0.002, zhi - 0.002, 0.016), P(u1 - 0.002, zlo + 0.02, 0.016)], 0.010, C['gasket'], 6)
    pts = [P(u0 - 0.030, zlo + 0.03, 0.0), P(u0 - 0.030, zhi + 0.030, 0.0), P(u1 + 0.030, zhi + 0.030, 0.0), P(u1 + 0.030, zlo + 0.03, 0.0)]; sweep(A, bend(pts, 0.05, 4), 0.02, C['leaf'], prof=[(-0.028, -0.002), (-0.026, 0.010), (0.022, 0.010), (0.028, -0.002)], up=n)   # (the raised frame round the opening)
    obb(A, (P(u0, zlo + 0.022, 0.018) + P(u1, zlo + 0.022, 0.018)) / 2, eu * ((u1 - u0) / 2), n * 0.05, V((0, 0, 0.022)), C['steel'], 0.006)
    c = (P(u0, zlo + 0.17, 0.010) + P(u1, zlo + 0.17, 0.010)) / 2; obb(A, c, eu * ((u1 - u0) / 2 - 0.045), n * 0.002, V((0, 0, 0.085)), C['steel'], 0.001)
    uh, ux = (u1 - 0.058, u0 + 0.002) if handle > 0 else (u0 + 0.058, u1 - 0.002); sg = -1 if handle > 0 else 1; z = zlo + hgt * 0.43
    obb(A, P(uh, z, 0.008), eu * 0.020, n * 0.005, V((0, 0, 0.085)), C['steel'], 0.004); sweep(A, bend([P(uh, z + 0.03, 0.004), P(uh, z + 0.03, -0.045), P(uh + sg * 0.115, z + 0.03, -0.045)], 0.02, 4), 0.009, C['steel'], 8); lathe(A, P(uh, z - 0.045, 0.004), n, [(0, 0.012), (0.004, 0.012), (0.006, 0.008)], C['dark'], 10)
    for f in (0.14, 0.50, 0.86): q = P(ux, zlo + hgt * f, -0.006); lathe(A, q - V((0, 0, 0.045)), (0, 0, 1), [(0, 0.009), (0.003, 0.011), (0.087, 0.011), (0.090, 0.009)], C['steel'], 10); obb(A, P(ux + (0.03 if handle > 0 else -0.03), zlo + hgt * f, 0.008), eu * 0.026, n * 0.004, V((0, 0, 0.036)), C['steel'], 0.002)

def louvre(A, c, n, along, w, h, m, m_dark, k=5):
    """a ventilation grille on a wall at c: the dark behind, its frame and k sloping slats"""
    c, n, a = V(c), V(n).normalized(), V(along).normalized(); u = n.cross(a).normalized(); u = u if u.z >= 0 else -u
    obox(A, c + n * 0.002, a * (w / 2 - 0.008), n * 0.003, u * (h / 2 - 0.008), m_dark)
    for s in (1, -1): obb(A, c + u * (s * (h / 2 - 0.006)) + n * 0.006, a * (w / 2), n * 0.010, u * 0.007, m, 0.003); obb(A, c + a * (s * (w / 2 - 0.006)) + n * 0.006, a * 0.007, n * 0.010, u * (h / 2 - 0.013), m, 0.003)
    for i in range(k): obox(A, c + u * (-h / 2 + h * (i + 0.5) / k) + n * 0.009, a * (w / 2 - 0.012), n * 0.007 - u * 0.007, (n * 0.7 + u * 0.7) * 0.0015, m)


# ---------- pieces the three boats of steg 272 share ----------
def dfender(A, path, nrm, m, hw=0.040, out=0.038, closed=False):
    """a D-shaped rubber fender along path, nrm(i) its outward normal at each point (horizontal); tapered ends"""
    pr = [(-hw, -0.004), (-hw * 0.92, out * 0.62), (-hw * 0.5, out), (hw * 0.5, out), (hw * 0.92, out * 0.62), (hw, -0.004)]; n = len(path); R = []
    for i, p in enumerate(path): k = 0.55 if i in (0, n - 1) else 1.0; o = V(nrm(i)).normalized(); R.append([V(p) + o * (b * k if b > 0 else b) + V((0, 0, a * (0.75 + 0.25 * k))) for a, b in pr])
    F.loft(A, R, lambda i: m, cap0=True, cap1=True)

def flood(A, c, d, C, post=None, w=0.078, h=0.036, dep=0.030):
    """a work light at c shining along d: the case, the lens, its bracket to the height post"""
    c = V(c); d = V(d); f = V((d.x, d.y, 0)).normalized(); s = V((-f.y, f.x, 0)); obb(A, c, f * dep, s * w, (0, 0, h), C['dark'], 0.008)
    A.poly([c + f * (dep + 0.002) + s * a + V((0, 0, b)) for a, b in ((-w + 0.013, -h + 0.010), (w - 0.013, -h + 0.010), (w - 0.013, h - 0.010), (-w + 0.013, h - 0.010))], C['lens'], d)
    if post is not None: sweep(A, [(c.x, c.y, c.z + (h if post > c.z else -h)), (c.x, c.y, post)], 0.012, C['steel'], 8)

def wipers(A, H, lst, C):
    """a wiper on each pane of lst [(wall, u, the blade's u)]: the motor's cap over the pane, the arm, the blade parked upright"""
    for w, u, ub in lst:
        q = lambda a, z, o: H.P(w, a, z, -o); n = H.nrm(w); lathe(A, q(u, H.zh + 0.075, -0.002), n, [(0, 0.030), (0.018, 0.028), (0.030, 0.016)], C['gasket'], 14); zm = lerp(H.zs, H.zh, 0.50); hb = min(0.24, (H.zh - H.zs) * 0.34)
        sweep(A, [q(u, H.zh + 0.075, 0.026), q(ub, zm, 0.020)], 0.007, C['gasket'], 6); a, b = q(ub, zm + hb, 0.012), q(ub, zm - hb, 0.012); obb(A, (a + b) / 2, (a - b) / 2, q(ub + 0.01, zm, 0) - q(ub, zm, 0), n * 0.010, C['rubber'], 0.003)

def windlass(A, x, zd, C):
    """the anchor winch on the centre line at x: the bed, the gear case, the warping head to port, the chain's gypsy to starboard. Returns the gypsy's top"""
    s = C['steel']; rbox(A, x - 0.17, x + 0.17, -0.15, 0.15, zd - 0.01, zd + 0.045, C['alu'], 0.012); rbox(A, x - 0.11, x + 0.11, -0.10, 0.10, zd + 0.04, zd + 0.24, C['house'], 0.030)
    lathe(A, (x, 0.10, zd + 0.15), (0, 1, 0), [(0, 0.05), (0.02, 0.05), (0.025, 0.085), (0.045, 0.085), (0.055, 0.050), (0.10, 0.045), (0.13, 0.075), (0.145, 0.075)], s, 18)
    lathe(A, (x, -0.10, zd + 0.15), (0, -1, 0), [(0, 0.05), (0.02, 0.05), (0.025, 0.09), (0.040, 0.09), (0.048, 0.062), (0.066, 0.062), (0.074, 0.09), (0.089, 0.09), (0.095, 0.03)], s, 18); return V((x + 0.05, -0.157, zd + 0.215))

def chain(A, pts, m, pitch=0.034, sag=0.02, seg=8):
    """a chain along pts, its links in turn flat and on edge"""
    P = [V(p) for p in pts]; L_ = [(b - a).length for a, b in zip(P, P[1:])]; tot = sum(L_); n = int(tot / pitch)
    for k in range(n):
        d = tot * (k + 0.5) / n; i = 0; e = d
        while i < len(L_) - 1 and e > L_[i]: e -= L_[i]; i += 1
        t = (P[i + 1] - P[i]).normalized(); c = P[i] + t * e - V((0, 0, sag * math.sin(math.pi * d / tot))); sd = t.cross(V((0, 0, 1))).normalized(); w = sd if k % 2 else sd.cross(t)
        sweep(A, [c + t * (0.023 * math.cos(a)) + w * (0.013 * math.sin(a)) for a in [2 * math.pi * j / seg for j in range(seg)]], 0.0045, m, 5, closed=True)

def headliner(A, x0, x1, y0, y1, zr, C, vhf=0.75):
    """the panel under the wheelhouse's roof forward: the VHF with its microphone on a curly lead, two gauges, a row of switches"""
    rbox(A, x0, x1, y0, y1, zr - 0.17, zr - 0.02, C['lin'], 0.012); vy = lerp(y0, y1, vhf); vc = V((x0 - 0.008, vy, zr - 0.095)); obb(A, vc, (0.02, 0, 0), (0, 0.10, 0), (0, 0, 0.045), C['dark'], 0.006)
    A.poly([vc + V((-0.0205, a, b)) for a, b in ((-0.07, -0.02), (0.03, -0.02), (0.03, 0.03), (-0.07, 0.03))], C['plot'], (-1, 0, 0)); obb(A, vc + V((-0.03, 0.16, -0.02)), (0.018, 0, 0), (0, 0.022, 0), (0, 0, 0.038), C['black'], 0.006)
    sweep(A, [vc + V(q) for q in ((-0.03, 0.16, -0.06), (-0.04, 0.12, -0.16), (-0.03, 0.05, -0.13), (-0.01, 0.02, -0.045))], 0.005, C['black'], 6)
    for k in (0.24, 0.42): lathe(A, (x0, lerp(y0, y1, k), zr - 0.095), (-1, 0, 0), [(0, 0.052), (0.012, 0.052), (0.016, 0.046), (0.010, 0.044), (0.010, 0.0)], [C['chrome']] * 3 + [C['screen']], 18)
    for k in range(4): obb(A, (x0 - 0.005, y0 + 0.06, zr - 0.14 + 0.028 * k), (0.008, 0, 0), (0, 0.016, 0), (0, 0, 0.008), C['switch'], 0.003)

def hose_hank(A, x, y, z, C, R=0.155, turns=5):
    """a wash-down hose hung in a hank on its bracket on a wall that faces aft at x"""
    rbox(A, x - 0.10, x + 0.004, y - 0.035, y + 0.035, z + R * 0.84, z + R * 0.84 + 0.035, C['steel'], 0.005)
    for k in range(turns): r = R - 0.004 * k; sweep(A, [(x - 0.042 - 0.030 * (k % 3) - 0.004 * k, y + r * math.sin(a) * 0.80, z + r * math.cos(a) * 1.15) for a in [2 * math.pi * i / 26 for i in range(26)]], 0.013, C['hose'], 8, closed=True)

def scupper(A, sy, fy, xc, zc, l, h, sg, C, r=0.045):
    """a freeing port's lining through the bulwark (sy, fy: the outside's and the inside's half-breadth at (x, z)), its stainless flange and two bars"""
    P = rr(xc, zc, l, h, r, 5); ring = [V((p, sg * (sy(p, q) + 0.001), q)) for p, q in P]; tube(A, ring, (0, -sg, 0), sy(xc, zc) - fy(xc, zc) + 0.004, C['inner'])
    sweep(A, [(p, sg * (sy(p, q) + 0.002), q) for p, q in rr(xc, zc, l + 0.03, h + 0.03, r + 0.010, 5)], 0.014, C['steel'], closed=True, prof=[(-0.015, -0.002), (-0.012, 0.005), (0.012, 0.005), (0.015, -0.002)], up=(0, sg, 0))
    for dx in (-l * 0.2, l * 0.2): sweep(A, [(xc + dx, sg * (sy(xc, zc) - 0.012), zc - h / 2 - 0.004), (xc + dx, sg * (sy(xc, zc) - 0.012), zc + h / 2 + 0.004)], 0.007, C['steel'], 8)

def outlet(A, sy, x, z, sg, C, r=0.020):
    """a through-hull outlet with its flange"""
    tube(A, [(x + p, sg * (sy(x + p, z + q) + 0.001), z + q) for p, q in circle(r, 14)], (0, -sg, 0), 0.04, C['dark'], C['black']); F.atorus(A, (x, sg * (sy(x, z) + 0.004), z), (0, sg, 0), r + 0.006, 0.008, lambda a: C['steel'], seg=18, rseg=6)

def tabletop(A, x0, x1, yo, yi, z, zcap, zdeck, ycap, C, shelf=0.34):
    """the boat's own table over a rail: a stainless tray with its lip, the drain at the outer edge, two legs on the cap and two on the deck"""
    s = C['steel']; sg = 1 if yo > 0 else -1; lo, hi = min(yo, yi), max(yo, yi); rbox(A, x0, x1, lo, hi, z - 0.022, z, s, 0.006); yq = yi - sg * 0.006
    rbox(A, x0, x1, min(yq - 0.006, yq + 0.006), max(yq - 0.006, yq + 0.006), z - 0.02, z + 0.055, s, 0.004); sweep(A, [(x0, yq, z + 0.056), (x1, yq, z + 0.056)], 0.010, s, 8)
    for a in (x0, x1 - 0.012): rbox(A, a, a + 0.012, min(yo - sg * 0.10, yi), max(yo - sg * 0.10, yi), z - 0.02, z + 0.055, s, 0.004)
    for x in (x0 + 0.08, x1 - 0.08):
        rbox(A, x - 0.018, x + 0.018, min(yo - sg * 0.06, yi + sg * 0.02), max(yo - sg * 0.06, yi + sg * 0.02), z - 0.055, z - 0.020, s, 0.004)
        for y, zf in ((sg * ycap(x), zcap(x)), (yi + sg * 0.06, zdeck(x, yi))): lathe(A, (x, y, zf - 0.002), (0, 0, 1), [(0, 0.038), (0.007, 0.038), (0.011, 0.019)], s, 14); sweep(A, [(x, y, zf), (x, y, z - 0.05)], 0.017, s, 10)
    zl = zdeck((x0 + x1) / 2, yi) + shelf; sweep(A, [(x0 + 0.08, yi + sg * 0.06, zl), (x1 - 0.08, yi + sg * 0.06, zl)], 0.012, s, 8); n = max(3, int((x1 - x0 - 0.2) / 0.08))
    for k in range(n): obb(A, (lerp(x0 + 0.13, x1 - 0.13, k / (n - 1)), yo - sg * 0.20, z + 0.003), (0.022, 0, 0), (0, 0.05, 0), (0, 0, 0.0035), C['dark'], 0.002)

def horn(A, c, l, m):
    """a trumpet horn from c forward"""
    lathe(A, c, (1, 0, 0), [(0, 0.022), (0.05, 0.022), (0.055, 0.012), (l * 0.7, 0.017), (l * 0.92, 0.036), (l, 0.052), (l - 0.006, 0.046), (l * 0.8, 0.012)], m, 16)

def foot(A, p, r, m, n=(0, 0, 1)): lathe(A, p, n, [(-0.002, r), (0.006, r), (0.010, r * 0.5)], m, 14)

def blade(A, a, b, m, sg=1, n=4, seg=3):
    """a moulded fin between two level sections a and b = (x0, x1, y, z, thickness): lofted with rounded edges, bowed a little between them"""
    R = [];
    for i in range(n + 1): t = i / n; x0, x1, y, z, w = [lerp(p, q, t) for p, q in zip(a, b)]; R.append([(x, y_, z) for x, y_ in rrect((x0 + x1) / 2, y, x1 - x0, w, w * 0.42, seg)])
    F.loft(A, R, lambda i: m, cap0=False, cap1=True)


def round_plan(poly, r, n=5):
    """a convex counter-clockwise plan with its corners rounded (r one radius, or one per corner): the same count of points whatever r"""
    out = []; k = len(poly); R = r if isinstance(r, (list, tuple)) else [r] * k
    for i in range(k):
        a, b, c = V((*poly[i - 1], 0)), V((*poly[i], 0)), V((*poly[(i + 1) % k], 0)); u, w = a - b, c - b; q = min(R[i], u.length * 0.46, w.length * 0.46); u.normalize(); w.normalize()
        for j in range(n + 1): t = j / n; p = (b + u * q) * (1 - t) ** 2 + b * (2 * t * (1 - t)) + (b + w * q) * t * t; out.append((p.x, p.y))
    return out

def mould_roof(A, plan, zr, h, camber, m_visor, m_roof, m_in, over=0.16, r=0.18, fine=True, back=0.10, inset=0.10, drop=0.035, div=0.0, rows=None):
    """a moulded roof over plan (the walls' tops, the canopy aft included): the soffit, a rolled lower edge, the visor's face sloping in and
    up, a rolled upper edge, a shallow gutter and the crowned top panel (div: points along the straight sides at most so far apart,
    or the crown and the soot round a mast show the corners' diagonals as a star; rows: the top panel's inner rings, closer together under a mast's legs for the same reason). Returns crown(x, y), the top's height"""
    hw = max(p[1] for p in plan); zt = zr + h; n = 5 if fine else 1; crown = lambda x, y: zt + camber * (1 - min(1.0, (y / hw) ** 2))
    rp = lambda o: round_plan(offset_poly(plan, o), [max(0.02, q + o) for q in (r if isinstance(r, (list, tuple)) else [r] * len(plan))], n)
    b = rp(0.0); cut = [max(1, math.ceil(math.dist(p, b[(i + 1) % len(b)]) / div)) if div else 1 for i, p in enumerate(b)]
    def Q(o, z):
        P = rp(o); P = [(lerp(p[0], q[0], k / c), lerp(p[1], q[1], k / c)) for p, q, c in zip(P, P[1:] + P[:1], cut) for k in range(c)]; return [(x, y, z(x, y) if callable(z) else z) for x, y in P]
    lo = zr - drop; up = over * 0.32; S = [(-0.05, zr - 0.002, m_in), (over - 0.035, lo, m_visor), (over - 0.010, lo + 0.004, m_visor), (over, lo + 0.020, m_visor), (over - 0.004, lo + 0.040, m_visor)] if fine else [(-0.05, zr - 0.002, m_in), (over, lo + 0.01, m_visor)]
    S += [(lerp(over - 0.004, up, t), lerp(lo + 0.040, zt - 0.030, t), m_visor) for t in ((0.33, 0.66, 1.0) if fine else (1.0,))]
    if fine: S += [(up - 0.010, zt - 0.012, m_visor), (up - 0.030, zt - 0.004, m_visor), (up - 0.075, zt - 0.004, m_roof), (up - 0.095, lambda x, y: crown(x, y) - 0.010, m_roof), (up - 0.115, crown, m_roof)]
    else: S += [(up - 0.05, crown, m_roof)]
    rings = [Q(o, z) for o, z, _ in S]; F.loft(A, rings, lambda i: S[i + 1][2], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.2 if mid.z > lo + 0.03 else -3.0)))
    last = rings[-1]; cx = sum(p[0] for p in last) / len(last); K_ = (rows or (0.80, 0.58, 0.36, 0.16)) if fine else (0.5,)
    TR = [last] + [[(cx + (x - cx) * k, y * k, crown(0, y * k)) for x, y, _ in last] for k in K_]; F.loft(A, TR, lambda i: m_roof, cap0=False, cap1=True, out=lambda mid, cc: V((0, 0, 1)))
    A.poly([(x, y, zr - 0.002) for x, y, _ in rings[0]], m_in, (0, 0, -1)); return crown

def ring_box(c, w, d, r, n=3, lean=0.0):
    """a rounded rectangle at c in the horizontal plane: d along x, w along y"""
    return [(c[0] + u, c[1] + v, c[2] + lean * u) for u, v in rrect(0, 0, d, w, r, n)]


# ---------- what lies and hangs on a working deck ----------
def coil(A, c, R, r, turns, m, seg=20, rs=6, tail=None):
    """a rope or a hose coiled flat on the deck: each turn on the last, the tail led off to tail"""
    c = V(c); P = []; n = int(turns * seg)
    for k in range(n + 1): a = 2 * math.pi * k / seg; t = k / seg; rr = R * (1 - 0.05 * (t % 2)) - 0.35 * r * math.sin(a * 0.7); P.append(c + V((rr * math.cos(a), rr * math.sin(a), r + 1.75 * r * t)))
    if tail is not None:
        e = V(tail); q = P[-1]
        for k in range(1, 7): t = k / 6; P.append(q.lerp(e, t) + V((0, 0, 0.0)) - V((0, 0, (q.z - e.z) * (t * (1 - t)))))
    sweep(A, P, r, m, rs)

def fender(A, top, L, r, m, m_eye, m_rope, hang=0.18, seg=16):
    """a long fender hanging by its line from top: the body with its rounded ends and ribs, the eye, the line"""
    t = V(top); z = V((0, 0, -1)); b = t + z * hang
    lathe(A, b, z, [(0.0, 0.018), (0.03, 0.028), (0.05, r * 0.62), (0.085, r * 0.90), (0.13, r), (L * 0.5, r * 1.02), (L - 0.13, r), (L - 0.085, r * 0.90), (L - 0.05, r * 0.62), (L - 0.03, 0.028), (L, 0.018)], [m_eye, m_eye] + [m] * 6 + [m_eye, m_eye], seg)
    sweep(A, [t, t + z * hang * 0.5 + V((0.004, 0.004, 0)), b + z * 0.01], 0.006, m_rope, 6)

def crate(A, c, L, W, H_, m, ang=0.0, wall=0.022, lip=0.018, m_in=None, handles=True):
    """a fish box: tapered, open, with its rim, the ribs down its sides and the hand holds; c the middle of its bottom, L along ang"""
    c = V(c); u = V((math.cos(ang), math.sin(ang), 0)); v = V((-u.y, u.x, 0)); z = V((0, 0, 1)); mi = m_in or m
    R = lambda l, w, h, r=0.035: [c + u * a + v * b + z * h for a, b in rrect(0, 0, l, w, r, 2)]
    F.loft(A, [R(L - 0.06, W - 0.06, 0.0), R(L - 0.045, W - 0.045, 0.012), R(L - 2 * lip, W - 2 * lip, H_ - 0.035), R(L, W, H_ - 0.032), R(L, W, H_ - 0.004), R(L - 0.008, W - 0.008, H_), R(L - 2 * lip - 2 * wall + 0.02, W - 2 * lip - 2 * wall + 0.02, H_)], lambda i: m, cap0=True, cap1=False, out=lambda mid, cc: (mid - cc) + z * (0.6 if (mid - c).z > H_ - 0.01 else 0))
    F.loft(A, [R(L - 2 * lip - 2 * wall + 0.02, W - 2 * lip - 2 * wall + 0.02, H_), R(L - 0.09, W - 0.09, 0.02)], lambda i: mi, cap0=False, cap1=False, out=lambda mid, cc: cc - mid); A.poly(R(L - 0.09, W - 0.09, 0.02), mi, z)
    for s in (1, -1):
        for k in range(-2, 3): obox(A, c + u * (k * L * 0.18) + v * (s * (W / 2 - 0.018)) + z * (H_ * 0.48), u * 0.010, v * 0.007, z * (H_ * 0.38), m)
        if handles: obox(A, c + u * (s * (L / 2 - 0.016)) + z * (H_ * 0.66), u * 0.006, v * 0.06, z * 0.016, mi)

def rail(A, foot, h, m, r=0.017, rp=0.014, posts=None, mid=(), ends=True, br=0.10, base=0.032, lean=None, seg=(10, 8, 12)):
    """a bent guard rail over the feet [(x, y, z)]: posts at them (or at the indices posts) with their flanges, the top rail one bent length,
    down to the deck at both ends; mid: the heights of the lower rails; lean(i): how far the rail stands out from its foot; seg: the sides of
    the top rail, of the posts and lower rails, and of the flanges (a boat with much rail takes fewer)"""
    P = [V(p) for p in foot]; z = V((0, 0, 1)); ln = lean or (lambda i: V((0, 0, 0))); n = len(P); T = [p + z * h + V(ln(i)) for i, p in enumerate(P)]
    top = ([P[0]] if ends else []) + T + ([P[-1]] if ends else []); sweep(A, bend(top, br), r, m, seg[0])
    for i in (range(1, n - 1) if posts is None else posts): sweep(A, [P[i], T[i]], rp, m, seg[1])
    for q in P: lathe(A, q - z * 0.002, z, [(0, base), (0.006, base), (0.010, base * 0.55)], m, seg[2])
    for f in mid: sweep(A, bend([p + (t - p) * f for p, t in zip(P, T)], br), rp * 0.85, m, seg[1])


# ---------- openings ----------
def cut_holes(target, cutters):
    """cutters: [(origin, u, v, polygon in u and v, half depth)] taken out of the target, the cut's own faces dropped"""
    bm = bmesh.new()
    for o, u, v, poly, d in cutters:
        o, u, v = V(o), V(u).normalized(), V(v).normalized(); n = u.cross(v).normalized()
        a = [bm.verts.new(o + u * p + v * q - n * d) for p, q in poly]; b = [bm.verts.new(o + u * p + v * q + n * d) for p, q in poly]; k = len(poly)
        for i in range(k): bm.faces.new([a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]])
        bm.faces.new(a); bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free()
    cm = bpy.data.materials.get('cutmat') or bpy.data.materials.new('cutmat'); me.materials.append(cm)
    c = link(bpy.data.objects.new('cut', me))
    m = target.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c; m.material_mode = 'TRANSFER'
    try: m.use_hole_tolerant = True
    except AttributeError: pass
    dg = bpy.context.evaluated_depsgraph_get(); ev = target.evaluated_get(dg)
    me2 = bpy.data.meshes.new_from_object(ev); target.modifiers.clear(); old = target.data; target.data = me2; bpy.data.meshes.remove(old)
    ci = [i for i, mt in enumerate(me2.materials) if mt and mt.name.startswith('cutmat')]
    bm = bmesh.new(); bm.from_mesh(me2); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ci], context='FACES'); bm.to_mesh(me2); bm.free()
    for i in reversed(ci): me2.materials.pop(index=i)
    bpy.data.objects.remove(c)

def tube(A, ring, d, depth, m, m_end=None):
    """the inside of a hole, from its outline ring along d, depth deep, its faces turned in; closed at the end with m_end (else open)"""
    d = V(d).normalized(); P = [V(p) for p in ring]; c = sum(P, V()) / len(P); n = len(P); Q = [p + d * depth for p in P]
    for k in range(n):
        j = (k + 1) % n; mid = (P[k] + Q[j]) / 2; A.poly([P[k], P[j], Q[j], Q[k]], m, (c + d * depth / 2) - mid)
    if m_end is not None: A.poly(Q, m_end, -d)


# ---------- a hatch with its coaming ----------
def hatch(A, x0, x1, y0, y1, zdk, h, m_coam, m_lid, m_fit, m_dark, depth=0.45, r=0.04, fine=True):
    """a hatch: the hole's reveal down into the hold, the coaming h over the deck (zdk(x, y)), the lid lying on it with its lip, the dogs
    and two lifting rings. Returns the lid's top"""
    cx, cy, w, l = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; o = rr(cx, cy, w, l, r, 3); oi = rr(cx, cy, w - 0.06, l - 0.06, r / 2, 3); zt = zdk(cx, 0) + h
    foot = [(x, y, zdk(x, y) - 0.03) for x, y in o]
    tube(A, foot, (0, 0, -1), depth, m_coam, m_dark)
    F.loft(A, [foot, [(x, y, zt) for x, y in o]], lambda i: m_coam, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0)))
    F.loft(A, [[(x, y, zt) for x, y in oi], [(x, y, zdk(x, y) - 0.03) for x, y in oi]], lambda i: m_coam, cap0=False, cap1=False, out=lambda mid, cc: V((cc.x - mid.x, cc.y - mid.y, 0)))
    for k in range(len(o)):
        a, b, c_, d_ = o[k], o[(k + 1) % len(o)], oi[(k + 1) % len(oi)], oi[k]; A.poly([(q[0], q[1], zt) for q in (a, b, c_, d_)], m_coam, (0, 0, 1))
    lo = rr(cx, cy, w + 0.06, l + 0.06, r + 0.02, 3)
    F.loft(A, [[(x, y, zt - 0.06) for x, y in lo], [(x, y, zt + 0.01) for x, y in lo], [(x, y, zt + 0.045) for x, y in rr(cx, cy, w + 0.02, l + 0.02, r + 0.01, 3)]], lambda i: m_lid, cap0=True, cap1=True)
    if fine:
        for x in (x0 + 0.2, x1 - 0.2):
            for y in (y0 - 0.035, y1 + 0.035): obox(A, (x, y, zt - 0.05), (0.02, 0, 0), (0, 0.006, 0), (0, 0, 0.04), m_fit)
        for y in (cy - l * 0.28, cy + l * 0.28): atorus(A, (cx, y, zt + 0.048), (0, 0, 1), 0.035, 0.006, lambda a: m_fit, 14, 5)
    return zt + 0.045


# ---------- the wheelhouse ----------
class House:
    """plan: the walls' outside at the foot, counter-clockwise seen from above, starting aft to starboard; z0 the sole, zf the walls' foot,
    zs and zh the windows' sill and head, zr the roof's underside; lean(x, z) how far a point leans forward (the front); t the walls'"""
    def __init__(s, plan, z0, zf, zs, zh, zr, lean=lambda x, z: 0.0, t=0.06):
        s.plan, s.z0, s.zf, s.zs, s.zh, s.zr, s.lean, s.t = plan, z0, zf, zs, zh, zr, lean, t
        s.n = len(plan)
    def edge(s, i): return s.plan[i], s.plan[(i + 1) % s.n]
    def nrm(s, i):
        a, b = s.edge(i); L = math.dist(a, b); return V(((b[1] - a[1]) / L, -(b[0] - a[0]) / L, 0))
    def len(s, i): return math.dist(*s.edge(i))
    def P(s, i, u, z, d=0.0):
        """the point u metres along wall i at height z, d metres in from its outside (the ends mitred to the neighbours)"""
        a, b = s.edge(i); L = s.len(i); n = s.nrm(i)
        if d:
            for q, sgn in ((i - 1, 0), (i + 1, 1)):
                m = s.nrm(q % s.n); c = n.x * m.x + n.y * m.y; tr = d * math.tan(math.acos(max(-1, min(1, c))) / 2)
                u = max(u, tr) if sgn == 0 else min(u, L - tr)
        x = a[0] + (b[0] - a[0]) * u / L; y = a[1] + (b[1] - a[1]) * u / L
        return V((x + s.lean(x, z) - n.x * d, y - n.y * d, z))
    def inner(s): return [tuple(s.P(i, 0.0, s.z0, s.t)[:2]) for i in range(s.n)]

def walls(A, G, H, bays, m_wall, m_in, m_band, m_glass, m_frame, m_sill=None, fine=True):
    """bays[i]: wall i's bays along it [(u0, u1, kind, ...)]: None solid, 'band' solid with the black window band, ('win' [, zlo, zhi]) a pane in
    a real opening with its frame and reveal, ('door', zlo, zhi) an opening (the door's leaf is the script's, doorleaf)"""
    for i in range(H.n):
        n = H.nrm(i); L = H.len(i); B = bays[i] if bays[i] else [(0.0, L, None)]
        for b in B:
            u0, u1, k = b[0], b[1], b[2]; Q = lambda za, zb, m, d=0.0, o=1: A.poly([H.P(i, u0, za, d), H.P(i, u1, za, d), H.P(i, u1, zb, d), H.P(i, u0, zb, d)], m, n * o)
            if k is None: Q(H.zf, H.zr, m_wall); Q(H.z0 + 0.005, H.zr - 0.005, m_in, H.t, -1); continue
            if k == 'band': Q(H.zf, H.zs, m_wall); Q(H.zs, H.zh, m_band); Q(H.zh, H.zr, m_wall); Q(H.z0 + 0.005, H.zr - 0.005, m_in, H.t, -1); continue
            zl, zu = (b[3], b[4]) if len(b) > 4 else (H.zs, H.zh)
            if zl > H.zf + 0.001: Q(H.zf, zl, m_wall); Q(H.z0 + 0.005, zl, m_in, H.t, -1)
            Q(zu, H.zr, m_wall); Q(zu, H.zr - 0.005, m_in, H.t, -1)
            lo, hi = (H.z0 + 0.005 if k == 'door' and zl <= H.zf + 0.001 else zl), zu
            e = (H.P(i, u1, zu) - H.P(i, u0, zu)).normalized()
            for u, sg in ((u0, 1), (u1, -1)): A.poly([H.P(i, u, max(lo, zl)), H.P(i, u, max(lo, zl), H.t), H.P(i, u, hi, H.t), H.P(i, u, hi)], m_in, e * sg)
            A.poly([H.P(i, u0, hi), H.P(i, u1, hi), H.P(i, u1, hi, H.t), H.P(i, u0, hi, H.t)], m_in, (0, 0, -1))
            if k != 'door': A.poly([H.P(i, u0, lo), H.P(i, u1, lo), H.P(i, u1, lo, H.t), H.P(i, u0, lo, H.t)], m_in, (0, 0, 1))
            if k == 'win': G.poly([H.P(i, u0, zl, 0.022), H.P(i, u1, zl, 0.022), H.P(i, u1, zu, 0.022), H.P(i, u0, zu, 0.022)], m_glass, n)
            if k == 'win' or k == 'door':
                C_ = [H.P(i, u0, zl), H.P(i, u1, zl), H.P(i, u1, zu), H.P(i, u0, zu)]; mf = m_frame if k == 'win' else (m_sill or m_frame); w = 0.024
                for a, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    if not fine and k == 'win': continue
                    if k == 'door' and a == 0: continue
                    p, q = C_[a], C_[b_]; d = q - p; l = d.length; d.normalize(); c = n.cross(d).normalized()
                    obox(A, (p + q) / 2 + n * 0.004, d * (l / 2 + w), c * w, n * 0.010, mf)

def door_leaf(A, G, H, i, u0, u1, zlo, zhi, M, glass=(0.45, 0.95), depth=0.030, fine=True, handle=1):
    """a door shut in its opening: the leaf's frame, a panel under and the pane over, the handle, the steel sill"""
    n = H.nrm(i); P = lambda u, z, d=depth: H.P(i, u, z, d); W = 0.07; zg0 = zlo + (zhi - zlo) * glass[0]; zg1 = zlo + (zhi - zlo) * glass[1]
    obox(A, (P(u0, zlo + 0.03, 0.02) + P(u1, zlo + 0.03, 0.02)) / 2, (P(u1, zlo) - P(u0, zlo)) / 2, n * 0.045, V((0, 0, 0.03)), M['steel'])
    def pan(ua, ub, za, zb, m): 
        c = (P(ua, za) + P(ub, zb)) / 2; obox(A, c, (P(ub, za) - P(ua, za)) / 2, (P(ua, zb) - P(ua, za)) / 2, n * 0.014, m)
    pan(u0, u1, zlo + 0.06, zg0, M['leaf']); pan(u0, u1, zg1, zhi, M['leaf']); pan(u0, u0 + W, zg0, zg1, M['leaf']); pan(u1 - W, u1, zg0, zg1, M['leaf'])
    G.poly([P(u0 + W, zg0), P(u1 - W, zg0), P(u1 - W, zg1), P(u0 + W, zg1)], M['glass'], n)
    if fine:
        uh = u1 - W / 2 if handle > 0 else u0 + W / 2; c = P(uh, zlo + (zhi - zlo) * 0.52, depth - 0.045)
        obox(A, c, V((0, 0, 0.07)), (P(u1, zlo) - P(u0, zlo)).normalized() * 0.012, n * 0.012, M['steel'])

def roof(A, H, over, h, camber, m_brim, m_roof, m_in, lip=0.03, drop=0.03, over_aft=None, levels=(-0.8, -0.4, 0.0, 0.4, 0.8)):
    """the roof with a sloping brim all round (Jonas 09.11.2026): the lower edge stands over out from the walls' tops, a flat soffit back to
    them, the face slopes in up to the roof's edge h higher, the top is cambered; over_aft: farther out aft (a shelter over the door).
    Returns crown(x, y), the top's height"""
    b0 = [(p[0] + H.lean(p[0], H.zr), p[1]) for p in H.plan]; hw = max(p[1] for p in b0); lv = sorted({round(l * hw, 4) for l in levels} | {round(p[1], 4) for p in b0})
    T = []                                                     # where along each of the plan's edges the levels are crossed
    for i in range(len(b0)):
        a, b = b0[i], b0[(i + 1) % len(b0)]; dy = b[1] - a[1]; T.append([] if abs(dy) < 0.02 else sorted((y - a[1]) / dy for y in lv if min(a[1], b[1]) + 1e-3 < y < max(a[1], b[1]) - 1e-3))
    def dens(P):
        """the ring's points, with the same number more along each edge in every ring, so the brim's bands meet"""
        out = []
        for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; out.append(a); out += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in T[i]]
        return out
    xa = min(p[0] for p in b0); aft = lambda P, d: [((p[0] - d) if p[0] < xa + 0.08 else p[0], p[1]) for p in P]
    ex = (over_aft - over) if over_aft else 0.0
    rb = dens(offset_poly(b0, 0.004)); ro = dens(aft(offset_poly(b0, over), ex)); rt = dens(aft(offset_poly(b0, 0.02), ex)); ri = dens(aft(offset_poly(b0, -0.03), ex)); n = len(rb)
    assert len(ro) == len(rt) == len(ri) == n, (len(rb), len(ro), len(rt), len(ri))
    zb = H.zr - drop; zt = H.zr + h; crown = lambda x, y: zt + camber * (1 - min(1.0, (y / hw) ** 2))
    inn = dens(offset_poly(b0, -0.02)); A.poly([(x, y, H.zr - 0.003) for x, y in inn], m_in, (0, 0, -1))
    for i in range(n):
        j = (i + 1) % n; a, b, c, d = rb[i], rb[j], ro[j], ro[i]; e, f, g, k = rt[j], rt[i], ri[j], ri[i]; nx, ny = c[1] - d[1], -(c[0] - d[0])
        A.poly([(d[0], d[1], zb), (c[0], c[1], zb), (b[0], b[1], zb), (a[0], a[1], zb)], m_brim, (0, 0, -1))
        A.poly([(d[0], d[1], zb), (c[0], c[1], zb), (c[0], c[1], zb + lip), (d[0], d[1], zb + lip)], m_brim, (nx, ny, 0))
        A.poly([(d[0], d[1], zb + lip), (c[0], c[1], zb + lip), (e[0], e[1], crown(*e) - 0.012), (f[0], f[1], crown(*f) - 0.012)], m_brim, (nx, ny, 0.6))
        A.poly([(f[0], f[1], crown(*f) - 0.012), (e[0], e[1], crown(*e) - 0.012), (g[0], g[1], crown(*g)), (k[0], k[1], crown(*k))], m_roof, (0, 0, 1))
    ys = sorted({round(p[1], 4) for p in ri})
    def span(y):
        X = []
        for i in range(n):
            a, b = ri[i], ri[(i + 1) % n]
            if min(a[1], b[1]) - 1e-4 <= y <= max(a[1], b[1]) + 1e-4:
                if abs(b[1] - a[1]) < 1e-3: X += [a[0], b[0]]
                else: X.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
        return min(X), max(X)
    for y0, y1 in zip(ys, ys[1:]):
        (a0, b0_), (a1, b1) = span(y0), span(y1)
        A.poly([(a0, y0, crown(0, y0)), (b0_, y0, crown(0, y0)), (b1, y1, crown(0, y1)), (a1, y1, crown(0, y1))], m_roof, (0, 0, 1))
    return crown


# ---------- the helm ----------
def helm(A, z0, xf, y0, y1, wheel_y, M, fine=True, extra=None, dash=(0.86, 1.02), dx=(0.0, 0.32), xw=None, scr=None):
    """a console against the front: its after face at xf - 0.02, the dash from (xf + dx[0], z0 + dash[0]) sloping up forward to (xf + dx[1],
    z0 + dash[1]); the screens (scr: name -> (ya, yb, ta, tb) on the dash), two gauges, the switch panel, the compass, the wheel and the lever.
    xw: where the console's top meets the front wall's inside"""
    w = M['inner']; xa = xf - 0.02; (dx0, dz0), (dx1, dz1) = (xf + dx[0], z0 + dash[0]), (xf + dx[1], z0 + dash[1]); xw = xw or dx1 + 0.2
    pt = lambda t, y: V((dx0 + (dx1 - dx0) * t, y, dz0 + (dz1 - dz0) * t)); n = V((-(dz1 - dz0), 0, dx1 - dx0)).normalized()
    A.poly([(xa, y0, z0), (xa, y1, z0), (xa, y1, dz0), (xa, y0, dz0)], w, (-1, 0, 0)); A.poly([(xa, y0, dz0), (xa, y1, dz0), (dx0, y1, dz0), (dx0, y0, dz0)], w, (0, 0, 1))
    A.poly([(dx0, y0, dz0), (dx0, y1, dz0), (dx1, y1, dz1), (dx1, y0, dz1)], M['board'], n)
    for y, sg in ((y0, -1), (y1, 1)): A.poly([(xa, y, z0), (xw, y, z0), (xw, y, dz1), (dx1, y, dz1), (dx0, y, dz0), (xa, y, dz0)], w, (0, sg, 0))
    A.poly([(dx1, y0, dz1), (dx1, y1, dz1), (xw, y1, dz1), (xw, y0, dz1)], w, (0, 0, 1))
    if not fine: return pt, n
    for ya, yb, ta, tb in (scr or []):
        q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4
        F.loft(A, [[p + n * 0.002 for p in q], [p + n * 0.014 for p in q]], lambda i: M['bezel'], cap0=False, cap1=False); A.poly([p + n * 0.014 for p in q], M['bezel'], n)
        A.poly([c + (p - c) * 0.86 + n * 0.0145 for p in q], M['screen'], n)
    for yg in (wheel_y - 0.075, wheel_y + 0.075):
        F.atorus(A, pt(0.30, yg) + n * 0.004, n, 0.035, 0.004, lambda a: M['chrome'], seg=16, rseg=4)
        A.poly([pt(0.30, yg) + n * 0.003 + V(p) for p in [(0.02, -0.03, -0.012), (0.02, 0.03, -0.012), (-0.02, 0.03, 0.006), (-0.02, -0.03, 0.006)]], M['screen'], n)
    up = (pt(1, 0) - pt(0, 0)).normalized(); cp = pt(0.14, y0 + 0.13) + n * 0.003
    obox(A, cp, V((0, 0.07, 0)), up * 0.03, n * 0.004, M['switch'])
    for k in range(4): obox(A, cp + n * 0.005 + V((0, -0.05 + 0.033 * k, 0)), V((0, 0.009, 0)), up * 0.009, n * 0.004, M['lampG'] if k < 3 else M['lampR'])
    cb = V((dx1 + 0.08, wheel_y + 0.30, dz1)); acyl(A, cb - V((0, 0, 0.004)), cb + V((0, 0, 0.05)), 0.07, lambda q: M['dark'], seg=16)
    if extra is not None: extra.append(sphere('compass', cb + V((0, 0, 0.085)), 0.06, M['glass'], (1, 1, 0.7)))
    ax = V((-1.0, 0, 0.55)); wc = V((xf - 0.08, wheel_y, z0 + 0.98)); F.helm_wheel(A, wc, ax, 0.21, M['cush'], M['steel'], M['dark'])
    acyl(A, wc - ax.normalized() * 0.14, (xa + 0.004, wheel_y, z0 + 0.86), 0.028, lambda q: M['dark'], seg=10)
    F.single_lever(A, (xa + 0.12, y1, z0 + 0.74), (0, 1, 0), (1, 0, 0), M['dark'], M['steel'], M['black'])
    return pt, n


# ---------- the wear, a corner at a time ----------
def toward(m, rgb, k):
    base = m['rgb']; return [1 + (rgb[i] / max(base[i], 1e-3) - 1) * k for i in range(3)]

def wear_of(WL, zdeck, boot, hull=('hull',), marks=(), rust=(), yellow=0.0, work=(), grime=0.10, bare=None):
    """the wear for tint(): the hull dirty over the boot top and scuffed at quay height, a stain under each outlet (marks: (x, side, height,
    strength)), a streak under each freeing port (rust: the middle x), a white gelcoat yellowed (yellow 0..1), the deck worn where they work
    (work: (x, y, radius)), bare: the name of a bare metal (streaked upright, never yellowed)"""
    def f(p, m, n):
        x, y, z = p; nm = m.name; side = 1 if y > 0 else -1
        if nm in hull:
            g = 0.97 + 0.04 * n3(x * 3.0, z * 6.0, side); g *= 1 - grime * ss(0.14, 0.0, z - boot(x))
            g *= 1 - 0.07 * ss(0.3, 0.75, n3(x * 5.0, z * 2.0, side * 3.3)) * ss(0.35, 0.0, abs(z - (WL + 0.55))) * (abs(n.y) > 0.5)
            for xo, so, zo, k in marks:
                if side == so and z < zo: g *= 1 - k * ss(0.02 + (zo - z) * 0.04, 0.004, abs(x - xo)) * ss(WL, WL + 0.12, z)
            for xr in rust: g *= 1 - 0.10 * ss(0.05, 0.0, abs(x - xr) - 0.15) * ss(zdeck(x) - 0.03, zdeck(x) - 0.6, z) * (z > WL + 0.2)
            if nm == bare: g *= 0.96 + 0.07 * n3(x * 11.0, z * 1.2, side * 2.0); return [g, g, g * 1.01]
            c = toward(m, (0.82, 0.80, 0.72), yellow * ss(0.2, 0.7, n3(x * 1.2, z * 3.0, side * 7.1))) if yellow else [1, 1, 1]
            return [c[i] * g for i in range(3)]
        if nm in ('stripe', 'boot'): v = 0.93 + 0.08 * n3(x * 4.0, z * 9.0, side) - 0.08 * ss(WL + 0.06, WL - 0.02, z); return [v, v, v]
        if nm == 'af':
            v = 0.86 + 0.14 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.08, WL + 0.02, z) * (0.5 + 0.5 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1)))
            return [v * (1 - 0.30 * g), v * (1 + 0.15 * g), v * (1 - 0.25 * g)]
        if nm in ('white', 'roof', 'inner', 'cap', 'house'):
            v = 0.95 + 0.05 * n3(x * 5.0, y * 5.0, z * 5.0)
            if nm == 'inner': v -= 0.10 * ss(0.15, 0.0, z - zdeck(x))
            return [v, v, v]
        if nm in ('deck', 'nonslip', 'tread'):
            v = 0.92 + 0.10 * n3(x * 5.0, y * 5.0, 1.0)
            for xw, yw, r in work: v *= 1 - 0.14 * ss(r, 0.0, math.hypot(x - xw, y - yw))
            return [v, v, v]
        return None
    return f

def tint(o, f):
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.loops.layers.float_color.new('TINT'); mats = [s.material for s in o.material_slots]
    for fc in bm.faces:
        m = mats[fc.material_index]; fc.normal_update()
        for l in fc.loops:
            t = f(l.vert.co, m, fc.normal); l[lay] = (t[0], t[1], t[2], 1.0) if t is not None else (1.0, 1.0, 1.0, 1.0)
    bm.to_mesh(o.data); bm.free(); return o


class Sheet(Acc):
    """an Acc whose points carry a shade, kk at the time they are made (a seam, a rope's lay, a tread pattern): done() gives each corner
    wear(p, m, n) times that (TINT), and the shade that stays under paint (PSH; wear's fourth, else 1)"""
    def __init__(s, name, wear): super().__init__(name); s.wear = wear; s.k = s.bm.verts.layers.float.new('K'); s.bev = s.bm.faces.layers.int.new('BEV'); s.kk = 1.0
    def v(s, p): q = s.bm.verts.new(p); q[s.k] = s.kk; return q
    def done(s, angle=35, small=0.0):
        """small: what is no bigger than this (a bolt, a hasp, a hinge) is shaded round, with one shade at each of its points: its hard edges cannot be
        seen, and each cost the file a point of its own for every face that met there"""
        if not len(s.bm.faces): s.bm.free(); return None
        s.bm.faces.layers.int.new('WEE'); wee, bev = (s.bm.faces.layers.int[n] for n in ('WEE', 'BEV')); seen = set()
        for f0 in s.bm.faces if small else ():
            if f0 in seen: continue
            isl = [f0]; seen.add(f0)
            for f in isl: [(seen.add(g), isl.append(g)) for v in f.verts for g in v.link_faces if g not in seen]
            P = [v.co for f in isl for v in f.verts]
            if not f0[bev] and max(max(p[k] for p in P) - min(p[k] for p in P) for k in range(3)) < small: [f.__setitem__(wee, 1) for f in isl]
        T = s.bm.loops.layers.float_color.new('TINT'); S = s.bm.loops.layers.float_color.new('PSH')
        for fc in s.bm.faces:
            m = s.mats[fc.material_index]; fc.normal_update(); nn = V((0, 0, 1)) if fc[wee] else fc.normal
            for l in fc.loops:
                t = s.wear(l.vert.co, m, nn) or [1.0, 1.0, 1.0]; k = l.vert[s.k]; h = max(0.5, min(1.0, (t[3] if len(t) > 3 else 1.0) * min(1.0, k)))
                l[T] = (t[0] * k, t[1] * k, t[2] * k, 1.0); l[S] = (h, h, h, 1.0)
        s.bm.verts.layers.float.remove(s.k)
        for n, on in (('WEE', small), ('BEV', ROUND)):
            if not on: s.bm.faces.layers.int.remove(s.bm.faces.layers.int[n])
        o = shade(obj_from_bm(s.name, s.bm, s.mats), angle)
        if small:
            me = o.data; W = me.attributes['WEE'].data; sh = me.attributes.get('sharp_edge'); ek = {e.key: e.index for e in me.edges}
            for p in me.polygons:
                if W[p.index].value and sh: [setattr(sh.data[ek[k]], 'value', False) for k in p.edge_keys]
        return o

def tint_paint(o, f):
    """tint() with the shade that stays under paint too: f may give a fourth number, the share of the light left on a painted face"""
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.loops.layers.float_color.new('TINT'); psh = bm.loops.layers.float_color.new('PSH'); mats = [s.material for s in o.material_slots]
    for fc in bm.faces:
        m = mats[fc.material_index]; fc.normal_update()
        for l in fc.loops:
            t = f(l.vert.co, m, fc.normal) or [1.0, 1.0, 1.0]; k = max(0.5, min(1.0, t[3])) if len(t) > 3 else 1.0
            l[lay] = (t[0], t[1], t[2], 1.0); l[psh] = (k, k, k, 1.0)
    bm.to_mesh(o.data); bm.free(); return o


# ---------- the checks' arithmetic ----------
def clip_area(P, wl):
    """the area of a closed polygon [(y, z)] under the height wl"""
    Q = []
    for a, b in zip(P, P[1:] + P[:1]):
        ia, ib = a[1] <= wl, b[1] <= wl
        if ia: Q.append(a)
        if ia != ib: t = (wl - a[1]) / (b[1] - a[1]); Q.append((a[0] + (b[0] - a[0]) * t, wl))
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))) / 2 if len(Q) > 2 else 0.0

def displacement(half, xa, xf, wl, n=400):
    """(tonnes of sea water under wl, the largest section, the centre of buoyancy's x); half(x) -> the port half's closed outline [(y, z)]"""
    xs = [xa + (xf - xa) * i / n for i in range(n + 1)]; A_ = [2 * clip_area(half(x), wl) for x in xs]; dx = (xf - xa) / n
    v = sum((A_[i] + A_[i + 1]) / 2 * dx for i in range(n)); m = sum((A_[i] * xs[i] + A_[i + 1] * xs[i + 1]) / 2 * dx for i in range(n))
    return v * 1.025, max(A_), m / v if v else 0.0

def rules(out, WLE, lamps, sheer, beam_at_mark=None, names=None):
    """the checks every boat script shares. lamps: {'white': z, 'side': z, 'side_x': x, 'mast_x': x, 'pole': (x, z)}; sheer(x)"""
    w, l = lamps['white'], lamps['side']
    out.append(('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (w - l), w - l >= 1.0))
    hs, hw = l - sheer(lamps['side_x']), w - sheer(lamps['mast_x'])
    out.append(('sidelanternene %.2f m over skroget, den hvite %.2f (vedlegg I 2(g): høyst tre firedeler så høyt, %.2f)' % (hs, hw, 0.75 * hw), hs <= 0.75 * hw))
    px, pz = lamps['pole']; out.append(('masta står %.1f m fra flaggstanga, og den hvite er over den' % abs(lamps['mast_x'] - px), abs(lamps['mast_x'] - px) > 1.0 and w > pz))
    if names is not None: out.append(('navnefeltet på baugen går til %.2f m over vannet (registreringsmerket fra rundt 0,71 m; høyst 5 cm overlapp)' % (names - WLE), names - WLE <= 0.755))
    return out
