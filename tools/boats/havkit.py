"""The ocean fleet's shared parts (havkit): what the five ocean boats have in common, so each boat's own script holds only what makes her
hers: the lines, the arrangement for her fishery and the places the game uses.

    Hull        the hull as ONE surface after the pilot (ringnot38.py): the after body's sections, the bow drawn in to a raked stem, the
                bulb joined on with a smooth union, the top of the plating of its own on each side, a notch in the transom for a stern
                ramp, the openings cut as real holes and lined
    walls, prism, Wall (windows, portholes, doors, louvres on a flat wall), wheelhouse (raked windows, brim, sloped roof)
    rail, stair, tower, platform, funnel, portal (the gallows), knuckle_crane, winch, windlass, bollard, propeller nozzle and rudder

Everything is the ship's own: no gear that can be bought, no maker's or owner's name (CLAUDE.md). Three levels of detail from the same
script: LV 2 near (up to some 300 000 triangles), 1 the middle version (under 40 000) and 0 far (under 4 000).

Frame as in every boat script: x forward, y to port, z up from the base line."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
from hullkit import smooth, bend, sweep, lathe, rbox, obb, tint, n3, clip_area
from mathutils import noise

LV = [2]
def fine(): return LV[0] >= 2
def mid(): return LV[0] >= 1
def seg(n): return n if LV[0] >= 2 else max(6, int(n * 0.55)) if LV[0] == 1 else max(4, int(n * 0.34))
def ss(a, b, x): t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def frange(a, b, d): n = max(1, int(round((b - a) / d))); return [a + (b - a) * i / n for i in range(n + 1)]

C = {}
def palette(hull, af, trim, white=(0.90, 0.91, 0.90), deck=(0.30, 0.42, 0.36), mast=None, accent=(0.93, 0.72, 0.08), **over):
    """the materials, with the paint zones of 10j-paint.js: 1 the hull, 2 the stripes and the trim, 3 the superstructure, 4 the decks"""
    C.clear(); w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, over.get(n, rgb), g, zone=z, metal=metal, emit=emit))
    w('af', af, 0.15); w('hull', hull, 0.6, 1); w('stripe', trim, 0.55, 2); w('trim', trim, 0.5, 2); w('brim', hull, 0.5, 2)
    w('white', white, 0.5, 3); w('inner', tuple(c * 0.93 for c in white), 0.3, 3); w('roof', tuple(c * 0.86 for c in white), 0.25, 3)
    w('mast', mast or white, 0.5, 3); w('ceil', (0.72, 0.73, 0.71), 0.25)
    w('deck', deck, 0.10, 4); w('work', tuple(c * 0.82 for c in deck), 0.08, 4); w('wood', (0.46, 0.35, 0.24), 0.12)
    w('steel', (0.60, 0.62, 0.64), 0.7, 0, 0.7); w('galv', (0.62, 0.64, 0.64), 0.45, 0, 0.6); w('bright', (0.78, 0.79, 0.80), 0.8, 0, 0.8)
    w('dark', (0.09, 0.10, 0.11), 0.25); w('black', (0.04, 0.04, 0.05), 0.35); w('rubber', (0.05, 0.05, 0.055), 0.15)
    w('glass', (0.04, 0.08, 0.10), 0.95); w('pane', (0.035, 0.06, 0.075), 0.95); w('frame', (0.16, 0.17, 0.18), 0.4)
    w('prop', (0.70, 0.52, 0.27), 0.8, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('mark', (0.94, 0.94, 0.91), 0.4)
    w('machine', (0.20, 0.36, 0.30), 0.4); w('wire', (0.30, 0.30, 0.30), 0.45, 0, 0.5); w('rope', (0.24, 0.42, 0.58), 0.15); w('core', (0.42, 0.45, 0.46), 0.4, 0, 0.3)
    w('yellow', accent, 0.45); w('orange', (0.94, 0.36, 0.06), 0.45); w('red', (0.74, 0.09, 0.07), 0.45); w('green', (0.10, 0.42, 0.24), 0.35)
    w('hydr', (0.07, 0.08, 0.10), 0.3); w('rust', (0.36, 0.19, 0.11), 0.1); w('lens', (0.96, 0.95, 0.86), 0.9)
    w('lampR', (0.88, 0.08, 0.06), 0.8, 0, 0, 0.4); w('lampG', (0.08, 0.78, 0.28), 0.8, 0, 0, 0.4); w('lampW', (0.98, 0.96, 0.86), 0.8, 0, 0, 0.4)
    w('screen', (0.05, 0.16, 0.24), 0.9, 0, 0, 0.35)
    w('net', (0.13, 0.30, 0.18), 0.05); w('float', (0.92, 0.46, 0.08), 0.35); w('fish', (0.62, 0.66, 0.70), 0.6); w('net2', (0.20, 0.38, 0.26), 0.05); w('door', (0.60, 0.13, 0.08), 0.35)
    return C


# ---------- the hull ----------
class Hull:
    """LOW, HBW, HBD, NX, ZS: tables over x (the bottom on the centreline; the half-breadth at the turn of the bilge and at the sheer; the
    sections' fullness, a superellipse's exponent; the sheer line, where HBD is reached). STEM: (z, x) up the stem. X_ENT: the bow's
    section is drawn in to the stem from here, y = y0 (1 - s^p), p from PW over z (fine low down, full under the flare). BULB: (x,
    half-breadth, half-height, centre height), its nose half an ellipsoid from its last station to XN. top(x, sg): the plating's top on a
    side. RC: how high the bilge turns aft where the bottom has come up to the water. lines: [(z(x), rows)] up the side where the paint
    or the sheer needs a row, bands: heights cut level (the boot top). notch: (half width, z) of a stern ramp through the transom.
    mat(c, sg): the paint at a face's middle"""
    def __init__(s, **k):
        s.KF = 0.8; s.RC = 1.5; s.NLO = 34; s.NTOP = 6; s.lines = []; s.bands = []; s.notch = None; s.xtra = []; s.step = 0.45; s.__dict__.update(k)
        f = smooth; s.low, s.hbw, s.hbd, s.nx, s.zs = f(s.LOW), f(s.HBW), f(s.HBD), f(s.NX), f(s.ZS); s.x_stem = f(s.STEM); s.pw = f(s.PW)
        b = s.BULB; s.b1, s.b2, s.b3 = f([(q[0], q[1]) for q in b]), f([(q[0], q[2]) for q in b]), f([(q[0], q[3]) for q in b]); s.XB1 = b[-1][0]
        sec = s.body(s.X_ENT, 500); s.bz = np.array([p[1] for p in sec]); s.by = np.array([p[0] for p in sec])
        s.zz = np.linspace(-2.0, s.top(s.XF, 1) + 2.0, 1400); s.zx = np.array([s.x_stem(z) for z in s.zz]); s.zp = np.array([s.pw(z) for z in s.zz]); s._sec = {}; s._neck = None
    def body(s, x, n=60):
        """the section aft of X_ENT: a superellipse from the keel out to the turn of the bilge, the side up to the sheer, the bulwark"""
        zl, zs, bw, bd, nn = s.low(x), s.zs(x), s.hbw(x), s.hbd(x), s.nx(x); zt = max(s.top(x, 1), s.top(x, -1)) + 0.5; zb = zl + max(s.WL - zl, s.RC); P = []
        for k in range(n + 1):
            t = (math.pi / 2) * k / n; c, q = math.cos(t), math.sin(t); P.append((bw * (q ** (2 / nn) if q > 0 else 0.0), zl + (zb - zl) * (1 - (c ** (2 / nn) if c > 1e-12 else 0.0))))
        for k in range(1, 17):
            t = k / 16; P.append((bw + (bd - bw) * t ** 0.8, zb + (zs - zb) * t))
        P.append((bd, zt)); return P
    def own(s, x, z):
        """the signed half-breadth without the bulb for the heights z"""
        z = np.asarray(z, float)
        if x <= s.X_ENT:
            if x not in s._sec: q = s.body(x, 300); s._sec[x] = (np.array([p[1] for p in q]), np.array([p[0] for p in q]))
            a, b = s._sec[x]; return np.where(z < a[0], (z - a[0]) * 3.0, np.interp(z, a, b))
        y0 = np.interp(z, s.bz, s.by); xs = np.interp(z, s.zz, s.zx); p = np.interp(z, s.zz, s.zp); q = (x - s.X_ENT) / (xs - s.X_ENT)
        y = np.where(q < 1, y0 * (1 - np.clip(q, 0, 1) ** p), -(x - xs) * 1.2); return np.where(z < s.bz[0], np.minimum(y, (z - s.bz[0]) * 3.0), y)
    def bulb(s, x, z):
        z = np.asarray(z, float)
        if x <= s.XB1: ry, rz, zc = s.b1(x), s.b2(x), s.b3(x)
        else:
            t = (x - s.XB1) / (s.XN - s.XB1); r0, h0, zc0 = s.BULB[-1][1:]
            if t >= 1: ry, rz, zc = -(x - s.XN) * 1.5, h0 * 0.05, zc0 + 0.25
            else: f = math.sqrt(1 - t * t); ry, rz, zc = r0 * f ** 0.85, h0 * f, zc0 + 0.25 * t * t
        q = (z - zc) / rz
        if ry <= 0: return ry - np.abs(z - zc) * 0.5
        return np.where(np.abs(q) < 1, ry * np.sqrt(np.clip(1 - q * q, 0, 1)), -(np.abs(q) - 1) * rz)
    def hb(s, x, z):
        h = s.own(x, z)
        if x <= s.BULB[0][0]: return h
        b = s.bulb(x, z); k = s.KF; e = np.maximum(k - np.abs(h - b), 0.0) / k; return np.maximum(h, b) + e * e * k / 4
    def y(s, x, z): return max(0.0, float(s.hb(x, np.array([z]))[0]))
    def surf(s, x, z, sg, off=0.0):
        """the outside at (x, z) on side sg (1 port): the point, its outward normal, the direction forward along it"""
        p = lambda a, b: V((a, sg * (s.y(a, b) + off), b)); tx = p(x + 0.1, z) - p(x - 0.1, z); tz = p(x, z + 0.1) - p(x, z - 0.1); n = tx.cross(tz)
        if n.y * sg < 0: n = -n
        return p(x, z), n.normalized(), tx.normalized()
    def at(s, x, z, sg, off=0.0): return V((x, sg * (s.y(x, z) + off), z))
    def _cross(s, x, za, zb):
        lo, hi = za, zb
        for _ in range(30):
            m = (lo + hi) / 2
            if s.hb(x, [m])[0] > 0: hi = m
            else: lo = m
        return hi
    def pieces(s, x, sg=1):
        """the section from the bottom up as polylines [(y, z)] that start on the centreline: one, or forward of the neck the bulb and the bow"""
        zt = s.top(x, sg); z0 = min(s.low(min(x, s.X_ENT)), 0.0) - 0.8; z = np.append(np.arange(z0, zt, 0.006), zt); y = s.hb(x, z); pos = y > 0; out = []; i = 0; n = len(z)
        while i < n:
            if not pos[i]: i += 1; continue
            j = i
            while j + 1 < n and pos[j + 1]: j += 1
            za = s._cross(x, z[i - 1], z[i]) if i > 0 else z[0]; zb = s._cross(x, z[j + 1], z[j]) if j + 1 < n else None; g = np.geomspace(1e-6, 0.04, 30); q = [za + g, z[i:j + 1]]
            if zb is not None: q.append(zb - g)
            q = np.unique(np.concatenate(q)); q = q[(q > za) & (q < (zb if zb is not None else zt + 1e-9))]
            if zb is None: q = np.append(q[q < zt - 1e-6], zt)
            yy = np.maximum(s.hb(x, q), 0.0); poly = [(0.0, float(za))] + list(zip(yy.tolist(), q.tolist()))
            if zb is not None: poly.append((0.0, float(zb)))
            out.append(poly); i = j + 1
        return out
    @staticmethod
    def split(poly, z):
        for k in range(1, len(poly)):
            if poly[k][1] >= z:
                a, b = poly[k - 1], poly[k]; t = (z - a[1]) / max(1e-12, b[1] - a[1]); c = (a[0] + (b[0] - a[0]) * t, z); return poly[:k] + [c], [c] + poly[k:]
        return poly, [poly[-1]]
    def neck(s):
        if s._neck is None:
            lo, hi = s.BULB[0][0], s.XN - 0.05
            for _ in range(28):
                m = (lo + hi) / 2
                if len(s.pieces(m)) > 1: hi = m
                else: lo = m
            p = s.pieces(hi); s._neck = (lo, hi, (p[0][-1][1] + p[1][0][1]) / 2)
        return s._neck
    def rows(s, sg):
        x0, x1, zp = s.neck(); f = (1.0, 0.5, 0.2)[2 - LV[0]]; nl = max(5 if mid() else 3, int(s.NLO * f)); up = [(fn, max(1, int(round(n * f)))) for fn, n in s.lines if mid() or n > 1]; nt = max(1, int(s.NTOP * f))
        def ups(poly, x): z0 = poly[0][1]; return resample(poly, [(max(z0, fn(x)), n) for fn, n in up] + [(None, nt)])
        d = s.step * (1.0, 1.9, 7.0)[2 - LV[0]]; a = s.XA; st = [a, a + 0.05, a + 0.12, a + 0.22, a + 0.36] if fine() else [a, a + 0.15, a + 0.5] if mid() else [a, a + 0.6]
        st += [a + 0.36 + 0.3 * i for i in range(1, 20)] if fine() else [a + 0.6 * i for i in range(2, 11)] if mid() else [a + 2.5, a + 5.0]
        st += frange(a + 6.4, s.X_ENT, d) + frange(s.X_ENT, x0, d * 0.6) + (list(s.xtra) if mid() else list(s.xtra)[::3]); st = sorted(set(round(x, 4) for x in st if a <= x < x0 - 0.04))
        keep = [st[0]]
        for x in st[1:]:
            if x - keep[-1] > 0.035: keep.append(x)
        main = []
        for x in keep + [x0]:
            p = s.pieces(x, sg)[0]; lo, u = s.split(p, max(zp, p[0][1] + 0.25) if x < x0 else min(p, key=lambda q: q[0] if abs(q[1] - zp) < 0.6 else 9)[1]); main.append((x, resample(lo, [(None, nl)]), ups(u, x)))
        nb, nu = (20, 34) if fine() else (9, 14) if mid() else (4, 6); bulb, bow = [main[-1][1]], [main[-1][2]]; fx = lambda e, k, n: x1 + (e - x1) * (1 - (1 - k / n) ** 1.8)
        for k in range(1, nb): bulb.append(resample(s.pieces(fx(s.XN, k, nb), sg)[0], [(None, nl)]))
        zc = s.BULB[-1][3] + 0.25; bulb.append([(0.0, zc)] * (nl + 1))
        for k in range(1, nu): x = fx(s.XF, k, nu); bow.append(ups(s.pieces(x, sg)[-1], x))
        bow.append([(0.0, s.top(s.XF, sg))] * len(bow[-1])); xb = [x0] + [fx(s.XN, k, nb) for k in range(1, nb)] + [s.XN]; xu = [x0] + [fx(s.XF, k, nu) for k in range(1, nu)] + [s.XF]
        return ([[(x, y, z) for y, z in lo + u[1:]] for x, lo, u in main], [[(x, y, z) for y, z in r] for x, r in zip(xb, bulb)], [[(x, y, z) for y, z in r] for x, r in zip(xu, bow)])
    def build(s):
        bm = bmesh.new(); ends = {}
        for sg in (1, -1):
            for gi, G in enumerate(s.rows(sg)):
                vs = [[bm.verts.new((x, sg * y, z)) for x, y, z in r] for r in G]
                if gi == 0: ends[sg] = G[0]
                for i in range(len(G) - 1):
                    for j in range(len(G[0]) - 1):
                        q = [vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]]
                        if sg > 0: q.reverse()
                        u = []
                        for v in q:
                            if not u or (v.co - u[-1].co).length > 1e-6: u.append(v)
                        if len(u) > 2 and (u[0].co - u[-1].co).length < 1e-6: u.pop()
                        if len(u) < 3 or max(abs(v.co.y) for v in u) < 1e-4: continue
                        try: bm.faces.new(u)
                        except ValueError: pass
        # the transom: strips across between the two sides, cut in a grid (the shade is baked per corner), with the ramp's notch left out
        T = bmesh.new(); P = ends[1]
        for a, b in zip(P, P[1:]):
            pts = [(a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], -b[1], b[2]), (a[0], -a[1], a[2])]
            if a[1] < 1e-5: pts = pts[:3]
            if abs(b[2] - a[2]) < 1e-6: continue
            try: T.faces.new([T.verts.new(p) for p in pts])
            except ValueError: pass
        cy = [0.8 * k for k in range(-9, 10)] if fine() else [0.0]; cuts = [((0, y, 0), (0, 1, 0)) for y in cy]
        if s.notch: w, zf = s.notch; cuts += [((0, w, 0), (0, 1, 0)), ((0, -w, 0), (0, 1, 0)), ((0, 0, zf), (0, 0, 1))]
        for co, no in cuts: bmesh.ops.bisect_plane(T, geom=T.verts[:] + T.edges[:] + T.faces[:], dist=1e-5, plane_co=co, plane_no=no)
        if s.notch: bmesh.ops.delete(T, geom=[f for f in T.faces if abs(f.calc_center_median().y) < w and f.calc_center_median().z > zf], context='FACES')
        for f in T.faces:
            f.normal_update(); q = [bm.verts.new(v.co) for v in f.verts]
            if f.normal.x > 0: q.reverse()
            bm.faces.new(q)
        T.free(); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
        for zb in s.bands: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, 0, zb), plane_no=(0, 0, 1))
        mats = []; mi = {}
        for f in bm.faces:
            c = f.calc_center_median(); m = s.mat(c, 1 if c.y > 0 else -1)
            if m.name not in mi: mi[m.name] = len(mats); mats.append(m)
            f.material_index = mi[m.name]
        return shade(obj_from_bm('hull', bm, mats), 42)

    # ---- openings: real holes, cut and lined. (side, x0, x1, z0, z1, corner radius, kind, depth): 'thru' a bulwark's (its inside is cut
    #      too), 'box' into a dark space, 'louvre', 'glass' a porthole or a window, 'pocket' the anchor's, 'cut' only the hole ----
    def outline(s, h):
        sg, x0, x1, z0, z1, r = h[:6]; o = rrect((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, max(0.005, min(r, (x1 - x0) / 2 - 0.002, (z1 - z0) / 2 - 0.002)), n=5 if fine() else 2); out = []
        for a, b in zip(o, o[1:] + o[:1]): k = max(1, int(math.dist(a, b) / 0.22)) if fine() else 1; out += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
        return out
    def cut(s, target, H, depth=0.05, others=()):
        """the holes H cut through target, and the 'thru' ones through the others (the bulwark's inside) as well"""
        def tool(L, d):
            bm = bmesh.new()
            for h in L:
                sg = h[0]; o = s.outline(h); a = [bm.verts.new((x, sg * (s.y(x, z) + 0.35), z)) for x, z in o]; b = [bm.verts.new((x, sg * (s.y(x, z) - d), z)) for x, z in o]; n = len(o)
                for k in range(n): bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
                bm.faces.new(a); bm.faces.new(list(reversed(b)))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free()
            me.materials.append(bpy.data.materials.get('cutmat') or bpy.data.materials.new('cutmat')); return link(bpy.data.objects.new('cut', me))
        A_, B_ = [h for h in H if h[6] != 'thru'], [h for h in H if h[6] == 'thru']
        for L, d, T in ((A_, depth, [target]), (B_, 0.32, [target] + list(others))):
            if not L: continue
            t = tool(L, d)
            for o in T: s._bool(o, t)
            bpy.data.objects.remove(t)
    @staticmethod
    def _bool(target, tool):
        m = target.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = tool; m.material_mode = 'TRANSFER'
        try: m.use_hole_tolerant = True
        except AttributeError: pass
        ev = target.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); target.modifiers.clear(); old = target.data; target.data = me; bpy.data.meshes.remove(old)
        ci = [i for i, q in enumerate(me.materials) if q and q.name.startswith('cutmat')]; bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ci], context='FACES'); bm.to_mesh(me); bm.free()
        for i in reversed(ci): me.materials.pop(index=i)
    def line(s, A, G, H, paint):
        """the reveals and what is behind each hole; paint(x, z): the plate's material there"""
        for h in H:
            sg, x0, x1, z0, z1, r, kind, d = h; o = s.outline(h); n = len(o); P = lambda x, z, q: V((x, sg * (s.y(x, z) - q), z)); W = paint((x0 + x1) / 2, (z0 + z1) / 2); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            e = 0.10 if kind == 'thru' else 0.04 if kind == 'cut' else 0.05 if kind == 'glass' else d
            for a, b in zip(o, o[1:] + o[:1]):
                out = V((cx - (a[0] + b[0]) / 2, 0, cz - (a[1] + b[1]) / 2)); m = W if kind in ('thru', 'cut', 'glass', 'pocket') else C['dark']; A.poly([P(*a, 0.0), P(*b, 0.0), P(*b, e), P(*a, e)], m, out)
                if fine() and kind in ('glass', 'thru', 'cut', 'pocket') and (x1 - x0) < 6:                                      # the welded rim round it
                    w = 0.045 if kind != 'cut' else 0.07; q = lambda p: (p[0] + (p[0] - cx) / max(0.01, abs(p[0] - cx) + abs(p[1] - cz)) * w * 1.4, p[1] + (p[1] - cz) / max(0.01, abs(p[0] - cx) + abs(p[1] - cz)) * w * 1.4); a2, b2 = q(a), q(b); u = 0.018
                    A.poly([P(*a, -u), P(*b, -u), P(*b2, -u), P(*a2, -u)], W, (0, sg, 0)); A.poly([P(*a2, -u), P(*b2, -u), P(*b2, 0.004), P(*a2, 0.004)], W, -out); A.poly([P(*a, 0.0), P(*b, 0.0), P(*b, -u), P(*a, -u)], W, out)
            if kind in ('thru', 'cut'): continue
            back = {'box': 'dark', 'louvre': 'black', 'glass': 'pane', 'pocket': 'steel'}[kind]; c = P(cx, cz, e); q = [P(x, z, e) for x, z in o]
            for a, b in zip(q, q[1:] + q[:1]): A.poly([c, a, b], C[back], (0, sg, 0))
            if kind == 'louvre' and fine():
                k = max(2, int((z1 - z0) / 0.11))
                for t in range(k): zz = z0 + (z1 - z0) * (t + 0.5) / k; beam(A, P(x0 + 0.01, zz, 0.05), P(x1 - 0.01, zz, 0.05), 0.012, 0.09, W, up=(0, -sg * 0.7, 0.7))
            if kind == 'pocket':                                                                         # the stockless anchor's crown and flukes; the shank runs in to the pipe
                abox(A, cx - 0.62, cx + 0.62, *sorted((sg * (s.y(cx, cz) - 0.10), sg * (s.y(cx, cz) - 0.34))), cz - 0.30, cz - 0.02, C['black']); beam(A, P(cx, cz, 0.22), P(cx + 0.2, cz + 0.55, 0.42), 0.16, 0.16, C['black'])

    # ---- decks and the plating's inside ----
    def deck(s, A, x0, x1, zf, m, inset=0.06, cuts=(), step=0.8, lim=None, ylim=None, at_top=0.0):
        """a deck from side to side at the height zf(x): a grid (the baked shade stays local), the rectangles cuts (xa, xb, ya, yb) left out;
        lim(x): another half-breadth than the plating's inside"""
        d = step if fine() else step * 2.2 if mid() else 6.0; xs = frange(x0, x1, d); ys = [d * k for k in range(-int(9 / d) - 1, int(9 / d) + 2)] if mid() else [0.0]
        for a, b, c, e in cuts: xs += [a, b]; ys += [c, e]
        if ylim: ys += list(ylim)
        xs = sorted(x for x in set(round(x, 4) for x in xs) if x0 - 1e-6 <= x <= x1 + 1e-6); ys = sorted(set(round(y, 4) for y in ys)); E = {x: max(0.02, lim(x) if lim else s.y(x, zf(x) + at_top) - inset) for x in xs}
        for a, b in zip(xs, xs[1:]):
            if b - a < 0.004: continue
            lo, hi = (ylim if ylim else (-1e9, 1e9)); ea, eb = (max(-E[a], lo), min(E[a], hi)), (max(-E[b], lo), min(E[b], hi)); k = [y for y in ys if y > max(ea[0], eb[0]) + 0.03 and y < min(ea[1], eb[1]) - 0.03]; L = [ea[0]] + k + [ea[1]]; R = [eb[0]] + k + [eb[1]]
            for i in range(len(L) - 1):
                c = ((a + b) / 2, (L[i] + L[i + 1] + R[i] + R[i + 1]) / 4)
                if any(q[0] - 1e-6 < c[0] < q[1] + 1e-6 and q[2] - 1e-6 < c[1] < q[3] + 1e-6 for q in cuts): continue
                A.poly([(a, L[i], zf(a)), (b, R[i], zf(b)), (b, R[i + 1], zf(b)), (a, L[i + 1], zf(a))], m, (0, 0, 1))
    def inside(s, A, x0, x1, sg, z_lo, z_hi, m='inner', cap='white', t=0.10, knees=None, pipe=0.055, step=0.5):
        """the inside of the plating over a deck from z_lo(x) to z_hi(x), its cap with a round bar on it, and the frames that hold it"""
        d = step if fine() else 1.6 if mid() else 6.0; xs = sorted(set([round(x, 3) for x in frange(x0, x1, d)] + [x for x in s.xtra if x0 < x < x1 and mid()])); top = []
        for a, b in zip(xs, xs[1:]):
            la, lb, ha, hb_ = z_lo(a), z_lo(b), max(z_hi(a), z_lo(a)), max(z_hi(b), z_lo(b))
            if ha - la < 0.03 and hb_ - lb < 0.03: continue
            I = lambda x, z: V((min(x, s.x_stem(z) - 0.06), sg * max(0.0, s.y(x, z) - t), z)); k = max(1, int(round(max(ha - la, hb_ - lb) / 0.6))) if fine() else 1        # (never out through a raked stem: the plate's foot at the deck stood 0.4 m ahead of the seiner's)
            for i in range(k): A.poly([I(a, lerp(la, ha, i / k)), I(b, lerp(lb, hb_, i / k)), I(b, lerp(lb, hb_, (i + 1) / k)), I(a, lerp(la, ha, (i + 1) / k))], C[m], (0, -sg, 0))
            A.poly([I(a, ha), I(b, hb_), s.at(b, hb_, sg) + V((0, 0, 0.004)), s.at(a, ha, sg) + V((0, 0, 0.004))], C[cap], (0, 0, 1)); top.append((s.at(a, ha, sg, -t / 2), s.at(b, hb_, sg, -t / 2)))
        if pipe and mid() and top:
            pts = [top[0][0]] + [b for a, b in top]; sweep(A, [p + V((0, 0, pipe * 0.4)) for p in pts], pipe, C[cap], 8 if fine() else 5)
        if knees and fine():
            for x in frange(x0 + 0.4, x1 - 0.4, knees):
                la, ha = z_lo(x), z_hi(x)
                if ha - la < 0.5: continue
                p = s.at(x, la, sg, -t); q = s.at(x, ha - 0.08, sg, -t); f = p + V((0, -sg * 0.32, 0.0)); g = q + V((0, -sg * 0.10, 0.0))
                for e in (0.012, -0.012): A.poly([p + V((e, 0, 0)), f + V((e, 0, 0)), g + V((e, 0, 0)), q + V((e, 0, 0))], C[m], (e, 0, 0))
                A.poly([f + V((-0.04, 0, 0)), f + V((0.04, 0, 0)), g + V((0.04, 0, 0)), g + V((-0.04, 0, 0))], C[m], (0, -sg, 0.1))
    def transom_in(s, A, z0, zt, gap=None, t=0.10, m='inner', cap='white', pipe=0.055, xa=None):
        """the inside of the transom's bulwark over a deck at z0 and its cap; gap: (y0, y1) left open (a ramp, a stern gate)"""
        x = s.XA if xa is None else xa; w = lambda z: s.y(x + 0.001, z) - 0.02; e = w(zt)
        for a, b in ([(-e, gap[0]), (gap[1], e)] if gap else [(-e, e)]):
            quad(A, [(x + t, a, z0), (x + t, b, z0), (x + t, b, zt), (x + t, a, zt)], C[m], (1, 0, 0), su=0.9); quad(A, [(x - 0.004, a, zt + 0.004), (x - 0.004, b, zt + 0.004), (x + t, b, zt + 0.004), (x + t, a, zt + 0.004)], C[cap], (0, 0, 1), foot=False)
            if pipe and mid(): acyl(A, (x + t / 2, a, zt + pipe * 0.4), (x + t / 2, b, zt + pipe * 0.4), pipe, lambda z: C[cap], seg=8 if fine() else 5)
    def recess(s, A, target, y0, y1, z0, z1, d, m='inner', back='dark', floor='deck', r=0.10):
        """an opening through the transom into a space d deep, lined; the hole is cut in target when given"""
        if target is not None:
            o = rrect((y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0, r, n=4 if fine() else 1); bm = bmesh.new(); a = [bm.verts.new((s.XA - 0.3, y, z)) for y, z in o]; b = [bm.verts.new((s.XA + 0.012, y, z)) for y, z in o]; n = len(o)
            for k in range(n): bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
            bm.faces.new(a); bm.faces.new(list(reversed(b))); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials.get('cutmat') or bpy.data.materials.new('cutmat')); t = link(bpy.data.objects.new('cut', me)); s._bool(target, t); bpy.data.objects.remove(t)
        x, X = s.XA + 0.004, s.XA + d
        for p, mm, o in (([(x, y0, z0), (X, y0, z0), (X, y1, z0), (x, y1, z0)], floor, (0, 0, 1)), ([(x, y0, z1), (X, y0, z1), (X, y1, z1), (x, y1, z1)], m, (0, 0, -1)), ([(x, y0, z0), (X, y0, z0), (X, y0, z1), (x, y0, z1)], m, (0, 1, 0)), ([(x, y1, z0), (X, y1, z0), (X, y1, z1), (x, y1, z1)], m, (0, -1, 0)), ([(X, y0, z0), (X, y1, z0), (X, y1, z1), (X, y0, z1)], back, (-1, 0, 0))): quad(A, p, C[mm], o, su=0.5, foot=False)
        if mid(): sweep(A, [(s.XA - 0.012, y, z) for y, z in rrect((y0 + y1) / 2, (z0 + z1) / 2, y1 - y0 + 0.08, z1 - z0 + 0.08, r + 0.04, n=4)], 0.035, C['steel'], 6, closed=True)
    def strake(s, A, x0, x1, zf, sg, m, r=0.09, step=0.8, off=0.0):
        """a half-round rubbing bar along the side, tapered at its ends"""
        if not mid(): return
        xs = frange(x0, x1, step if fine() else 2.4); sweep(A, [s.at(x, zf(x), sg, off - 0.02 - (r if i in (0, len(xs) - 1) else 0.0)) for i, x in enumerate(xs)], r, m, 8 if fine() else 5)
    def patch(s, A, o, sg, m, off=0.006):
        """a mark laid on the side: the convex outline [(x, z)] filled in rings from its middle, every point on the surface"""
        cx, cz = sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o); D = []
        for a, b in zip(o, o[1:] + o[:1]): k = max(1, int(math.dist(a, b) / 0.25)) if fine() else 1; D += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
        R = 3 if fine() else 1; P = lambda q, f: s.at(cx + (q[0] - cx) * f, cz + (q[1] - cz) * f, sg, off)
        for a, b in zip(D, D[1:] + D[:1]):
            for i in range(R):
                q = [P(a, i / R), P(b, i / R), P(b, (i + 1) / R), P(a, (i + 1) / R)]; A.poly(q if i else [q[0], q[2], q[3]], m, (0, sg, 0))
    def text(s, A, x, z, sg, fn, *a, **k): p, n, t = s.surf(x, z, sg, off=0.006); fn(A, p, n, (0, 0, 1), *a, **k)

    # ---- the arithmetic ----
    def displacement(s, wl=None, n=300):
        wl = s.WL if wl is None else wl; xs = [s.XA + (max(s.XF, s.XN) - s.XA) * i / n for i in range(n + 1)]; z = np.arange(-2.0, wl, 0.02); A_ = [2 * float(np.sum(np.maximum(s.hb(x, z), 0)) * 0.02) for x in xs]; d = xs[1] - xs[0]; v = sum((a + b) / 2 * d for a, b in zip(A_, A_[1:]))
        return v * 1.025, max(A_)
    def check(s, out, L, B, D, tol=0.12):
        v, am = s.displacement(); xs = frange(s.XA, s.XF, 0.1); zb = (s.WL - 0.3, s.WL, s.WL + 1.5); w = [x for x in frange(s.XA, max(s.XF, s.XN), 0.05) if any(s.y(x, z) > 0 for z in frange(zb[0], zb[2], 0.3))]; ln = w[-1] - w[0]; br = 2 * max(s.y(x, z) for x in xs[::5] for z in zb)
        lw = [x for x in xs if s.y(x, s.WL) > 0]; lwl = lw[-1] - lw[0]; bw = 2 * max(s.y(x, s.WL) for x in xs[::5]); zk = s.low(s.X_ENT)
        out.append(('deplasement %.0f t mot %.0f (Cb %.2f, Cm %.2f, LWL %.1f, BWL %.2f)' % (v, D, v / 1.025 / (lwl * bw * (s.WL - zk)), am / (bw * (s.WL - zk)), lwl, bw), abs(v - D) / D < tol))
        out.append(('skroget i båndet rundt vannlinja %.2f x %.2f m mot %.2f x %.2f' % (ln, br, L, B), -0.055 < (ln - L) / L < 0.028 and abs(br - B) / B < 0.045)); worst = (0, 0, 0)
        for z in frange(1.0, s.WL + 4.0, 0.75):
            q = [x for x in frange(s.XA + 0.6, s.X_ENT + (s.x_stem(z) - s.X_ENT) * 0.93, 0.1) if s.low(min(x, s.X_ENT)) < z - max(0.9, 0.17 * s.WL)]; yv = [s.y(x, z) for x in q]; d = [b - a for a, b in zip(yv, yv[1:])]
            for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), q[i], z))
        out.append(('vannlinjene jevne: største endring i stigningen %.3f m per 10 cm (x %.1f, z %.1f)' % worst, worst[0] < 0.024)); return out

def lantern_rules(out, H, fwd, aft, side, stern, L, B, up):
    """the lanterns against FOR-1975-12-01-5 (rule 23 and annex I: heights over the hull, the two white ones apart, the sidelights)"""
    need = min(12.0, max(6.0, B)); h = fwd[2] - up(fwd[0]); out.append(('fremre topplanterne %.2f m over dekket (minst %.1f)' % (h, need), h >= need - 1e-3))
    if aft: out.append(('aktre topplanterne %.2f m høyere (minst 4,5) og %.1f m aktenfor (minst halve lengden, %.1f)' % (aft[2] - fwd[2], fwd[0] - aft[0], L / 2), aft[2] - fwd[2] >= 4.5 and fwd[0] - aft[0] >= L / 2 - 0.5)); out.append(('fremre topplanterne %.1f m fra stevnen (høyst en firedel, %.1f)' % (H.XF - fwd[0], L / 4), H.XF - fwd[0] <= L / 4 + 0.5))
    hs = side[2] - up(side[0]); out.append(('sidelanternene %.2f m over dekket (høyst tre firedeler av toppens %.2f), %.2f m fra midten' % (hs, h, abs(side[1])), hs <= 0.75 * h and abs(side[1]) > B * 0.3)); return out


# ---------- flat walls and what is on them ----------
def quad(A, p, m, out, su=1.6, foot=True):
    """a flat plate through the four corners p (along the foot, then along the top back), cut so the baked shade stays by the edges"""
    P = [V(q) for q in p]; h = max((P[3] - P[0]).length, (P[2] - P[1]).length); w = max((P[1] - P[0]).length, (P[2] - P[3]).length)
    if not fine(): A.poly(P, m, out); return
    nu = max(1, round(w / su)); vs = [0.0, 1.0] if h < 0.9 or not foot else sorted({0.0, 0.35 / h, 1 - 0.35 / h, 1.0} | ({0.5} if h > 1.9 else set()) | ({0.3, 0.7} if h > 4 else set()))
    G = [[A.v(P[0].lerp(P[1], i / nu).lerp(P[3].lerp(P[2], i / nu), t)) for t in vs] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(len(vs) - 1): A.f([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], m, out)

def prism(A, plan, z0, z1, m, top=None, bottom=None, skip=(), foot=True):
    """upright walls on a counter-clockwise plan; z0, z1 numbers or functions of (x, y); top, bottom: a material for the ends"""
    f = z0 if callable(z0) else (lambda x, y: z0); g = z1 if callable(z1) else (lambda x, y: z1); n = len(plan)
    for i in range(n):
        if i in skip: continue
        a, b = plan[i], plan[(i + 1) % n]; quad(A, [(a[0], a[1], f(*a)), (b[0], b[1], f(*b)), (b[0], b[1], g(*b)), (a[0], a[1], g(*a))], m, (b[1] - a[1], -(b[0] - a[0]), 0), foot=foot)
    if top: cap(A, [(x, y, g(x, y)) for x, y in plan], top, (0, 0, 1))
    if bottom: cap(A, [(x, y, f(x, y)) for x, y in plan], bottom, (0, 0, -1))

def cap(A, P, m, out, cell=1.0):
    """a flat plate over an outline, cut in a grid so its shade is local"""
    if not fine(): A.poly(P, m, out); return
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in P]); X = [p[0] for p in P]; Y = [p[1] for p in P]
    for lo, hi, no in ((min(X), max(X), (1, 0, 0)), (min(Y), max(Y), (0, 1, 0))):
        n = int((hi - lo) / cell)
        for k in range(1, n + 1): c = lo + (hi - lo) * k / (n + 1); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(c if no[0] else 0, c if no[1] else 0, 0), plane_no=no)
    for f in bm.faces: A.poly([v.co.copy() for v in f.verts], m, out)
    bm.free()

def rplan(x0, x1, y0, y1, r=0.35): return rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, r, n=5 if fine() else 2 if mid() else 1)
def nose_plan(x0, x1, y, a=1.8, e=3.2, n=None):
    """a wheelhouse's plan from the after starboard corner, counter-clockwise: straight sides and a broad front of n facets, nearly flat over
    the middle and turned at the corners; with each corner's weight on the front (1 at its middle, 0 on the sides and aft)"""
    n = n or 8; P = [(x0, -y)]; w = [0.0]
    for k in range(n + 1): t = -math.pi / 2 + math.pi * k / n; c, q = math.cos(t), math.sin(t); P.append((x1 - a + a * abs(c) ** (2 / e), y * math.copysign(abs(q) ** (2 / e), q))); w.append(abs(c) ** 0.8)
    P.append((x0, y)); w.append(0.0); return P, w
def normals(P):
    out = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u = (b[1] - a[1], -(b[0] - a[0])); v = (c[1] - b[1], -(c[0] - b[0])); lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1; q = (u[0] / lu + v[0] / lv, u[1] / lu + v[1] / lv); d = q[0] ** 2 + q[1] ** 2 or 1; out.append((q[0] * 2 / d, q[1] * 2 / d))
    return out   # (mitred: an offset d along it moves both walls d)
def offset(P, d): N = normals(P); f = d if callable(d) else (lambda i: d); return [(p[0] + n[0] * f(i), p[1] + n[1] * f(i)) for i, (p, n) in enumerate(zip(P, N))]
def band(A, plan, z0, z1, m, out=0.006): prism(A, offset(plan, out), z0, z1, m, foot=False)

class Wall:
    """a flat wall from a to b in plan (counter-clockwise round the house, so its outside is to the right), for what is set on it:
    u runs along it from a"""
    def __init__(s, A, G, a, b): s.A, s.G = A, G; s.a = V((a[0], a[1], 0)); d = V((b[0] - a[0], b[1] - a[1], 0)); s.L = d.length; s.d = d.normalized(); s.n = V((s.d.y, -s.d.x, 0))
    def P(s, u, z, o=0.0): q = s.a + s.d * u + s.n * o; return V((q.x, q.y, z))
    def u(s, x=None, y=None): return (x - s.a.x) / s.d.x if x is not None else (y - s.a.y) / s.d.y
    def ring(s, A, o, i, m, d0, d1):
        """a raised frame between the outlines o and i, d1 proud, closed at its outer and inner edges"""
        for k in range(len(o)):
            j = (k + 1) % len(o); a, b, c, d = o[k], o[j], i[j], i[k]; cx = V(s.P(*a)) - V(s.P(*d)); A.poly([s.P(*a, d1), s.P(*b, d1), s.P(*c, d1), s.P(*d, d1)], m, s.n); A.poly([s.P(*a, d0), s.P(*b, d0), s.P(*b, d1), s.P(*a, d1)], m, cx); A.poly([s.P(*d, d1), s.P(*c, d1), s.P(*c, 0.004), s.P(*d, 0.004)], m, -cx)
    def win(s, u, z, w, h, r=0.10, f=0.055, m='frame'):
        """a window (u its middle, z its sill): the dark pane, its glass and the frame proud of the plate; round when r is half its size"""
        n = 4 if fine() else 1; r = min(r, w / 2 - 0.002, h / 2 - 0.002); i = rrect(u, z + h / 2, w, h, r, n=n)
        s.A.poly([s.P(p[0], p[1], 0.012) for p in i], C['pane'], s.n)
        if mid(): o = rrect(u, z + h / 2, w + 2 * f, h + 2 * f, r + f, n=n); s.ring(s.A, o, i, C[m], 0.0, 0.035)
    def wins(s, us, z, w, h, **k):
        for u in us: s.win(u, z, w, h, **k)
    def port(s, u, z, d=0.38): s.win(u, z - d / 2, d, d, r=d / 2, f=0.05, m='galv')
    def door(s, u, z, w=0.8, h=1.95, m='white', sill=0.18, hood=True, hinge=1):
        """a weathertight steel door: the frame and its sill, the leaf with a round pane, the six dogs and their bar, the hinges, a gutter over it"""
        A = s.A; B = lambda u0, u1, z0, z1, d0, d1, mm: obox(A, s.P((u0 + u1) / 2, (z0 + z1) / 2, (d0 + d1) / 2), s.d * ((u1 - u0) / 2), s.n * ((d1 - d0) / 2), (0, 0, (z1 - z0) / 2), C[mm])
        if not mid(): return
        if not fine(): B(u - w / 2, u + w / 2, z + sill, z + h, 0, 0.05, m); return
        B(u - w / 2 - 0.09, u - w / 2, z, z + h + 0.09, 0, 0.07, m); B(u + w / 2, u + w / 2 + 0.09, z, z + h + 0.09, 0, 0.07, m); B(u - w / 2, u + w / 2, z + h, z + h + 0.09, 0, 0.07, m); B(u - w / 2, u + w / 2, z, z + sill, 0, 0.09, 'steel')
        o = rrect(u, z + (sill + h) / 2, w - 0.03, h - sill - 0.03, 0.14, n=4); q = [s.P(*p, 0.05) for p in o]; A.poly(q, C[m], s.n)
        for a, b in zip(o, o[1:] + o[:1]): A.poly([s.P(*a, 0.05), s.P(*b, 0.05), s.P(*b, 0.0), s.P(*a, 0.0)], C[m], s.P(*a) - s.P(u, z + h / 2))
        c = s.P(u, z + h * 0.74, 0.05); acyl(A, c, c + s.n * 0.03, 0.17, lambda z_: C['galv'], seg=18); acyl(A, c + s.n * 0.031, c + s.n * 0.034, 0.13, lambda z_: C['pane'], seg=18)
        k = u + hinge * (w / 2 - 0.10)
        for zz in (0.30, 0.55, 0.88): acyl(A, s.P(k - 0.05, z + h * zz, 0.085), s.P(k + 0.09, z + h * zz, 0.085), 0.018, lambda z_: C['galv'], seg=6)
        acyl(A, s.P(k, z + h * 0.30, 0.075), s.P(k, z + h * 0.88, 0.075), 0.014, lambda z_: C['galv'], seg=6); acyl(A, s.P(k, z + h * 0.52, 0.075), s.P(k - hinge * 0.20, z + h * 0.52, 0.13), 0.016, lambda z_: C['steel'], seg=6)
        for zz in (0.24, 0.80): B(u - hinge * (w / 2 + 0.02) - 0.05, u - hinge * (w / 2 + 0.02) + 0.05, z + h * zz - 0.07, z + h * zz + 0.07, 0.05, 0.09, 'galv')
        if hood: obox(A, s.P(u, z + h + 0.17, 0.09), s.d * (w / 2 + 0.16), s.n * 0.09, (0, 0, 0.012), C[m])
    def box(s, u, z, w, h, d, m, o=0.0): obox(s.A, s.P(u, z + h / 2, o + d / 2), s.d * (w / 2), s.n * (d / 2), (0, 0, h / 2), C[m] if isinstance(m, str) else m)
    def louvre(s, u, z, w, h, m='white'):
        if not mid(): return
        s.A.poly([s.P(u - w / 2, z, 0.008), s.P(u + w / 2, z, 0.008), s.P(u + w / 2, z + h, 0.008), s.P(u - w / 2, z + h, 0.008)], C['dark'], s.n)
        if not fine(): return
        for a, b, c, d in ((u - w / 2 - 0.05, u - w / 2, z - 0.05, z + h + 0.05), (u + w / 2, u + w / 2 + 0.05, z - 0.05, z + h + 0.05), (u - w / 2, u + w / 2, z - 0.05, z), (u - w / 2, u + w / 2, z + h, z + h + 0.05)): s.box((a + b) / 2, c, b - a, d - c, 0.06, m)
        k = max(2, int(h / 0.10))
        for t in range(k): zz = z + h * (t + 0.5) / k; obox(s.A, s.P(u, zz, 0.035), s.d * (w / 2), (s.n * 0.030) + V((0, 0, -0.026)), s.n.cross(s.d) * 0.004, C[m])
    def cabinet(s, u, z, w=0.7, h=0.8, d=0.26, m='red'):
        s.box(u, z, w, h, d, m)
        if fine(): s.box(u, z + h * 0.42, w * 0.6, h * 0.10, 0.006, 'mark', o=d); s.box(u + w * 0.36, z + h * 0.45, 0.03, 0.12, 0.03, 'galv', o=d)
    def lamp(s, u, z, down=0.7):
        """a working light on its bracket"""
        if not mid(): return
        flood(s.A, s.P(u, z, 0.26), s.n + V((0, 0, -down)))
        if fine(): acyl(s.A, s.P(u, z + 0.03, 0.0), s.P(u, z + 0.03, 0.24), 0.022, lambda z_: C['galv'], seg=6)
    def grab(s, u0, u1, z, m='white'):
        """a hand rail along the wall on its brackets"""
        if not fine(): return
        sweep(s.A, bend([s.P(u0, z, 0.0), s.P(u0, z, 0.075), s.P(u1, z, 0.075), s.P(u1, z, 0.0)], 0.04, 3), 0.017, C[m], 6)
        for u in frange(u0, u1, 1.1)[1:-1]: acyl(s.A, s.P(u, z - 0.03, 0.0), s.P(u, z, 0.075), 0.011, lambda z_: C[m], seg=6)
    def run(s, u0, u1, z, rs=(0.035, 0.05, 0.028), m=('galv', 'white', 'galv'), o=0.10):
        """pipes along the wall, one over the other, with their clamps and flanges"""
        if not fine(): return
        zz = z
        for r, mm in zip(rs, m):
            zz += r; acyl(s.A, s.P(u0, zz, o), s.P(u1, zz, o), r, lambda z_, mm=mm: C[mm], seg=8)
            for u in frange(u0 + 0.3, u1 - 0.3, 2.6): acyl(s.A, s.P(u - 0.025, zz, o), s.P(u + 0.025, zz, o), r * 1.65, lambda z_: C['galv'], seg=10)
            zz += r + 0.045
        for u in frange(u0 + 0.12, u1 - 0.12, 1.5): s.box(u, z - 0.02, 0.04, zz - z, 0.035, 'galv', o=0.02)
    def tray(s, u0, u1, z, n=4):
        """a cable tray along the wall and the cables in it"""
        if not fine(): return
        s.box((u0 + u1) / 2, z, u1 - u0, 0.016, 0.20, 'galv')
        for e in (0.0, 0.19): s.box((u0 + u1) / 2, z, u1 - u0, 0.05, 0.010, 'galv', o=e)
        for k in range(n): acyl(s.A, s.P(u0 - 0.02, z + 0.035, 0.035 + 0.04 * k), s.P(u1 + 0.02, z + 0.035, 0.035 + 0.04 * k), 0.013 + 0.004 * (k % 2), lambda z_: C['black'], seg=6)
        for u in frange(u0 + 0.2, u1 - 0.2, 0.9): s.box(u, z - 0.09, 0.04, 0.09, 0.03, 'galv'); s.box(u, z + 0.045, 0.025, 0.012, 0.18, 'galv', o=0.01)
    def jbox(s, u, z, w=0.22, h=0.28, drop=0.7):
        """a junction box, its lid's screws, its glands and the cables down from it"""
        if not fine(): return
        s.box(u, z, w, h, 0.12, 'galv'); s.box(u, z + 0.02, w - 0.03, h - 0.04, 0.012, 'white', o=0.12)
        for a in (-1, 1):
            for b in (0.05, h - 0.05): acyl(s.A, s.P(u + a * (w / 2 - 0.035), z + b, 0.132), s.P(u + a * (w / 2 - 0.035), z + b, 0.142), 0.012, lambda z_: C['steel'], seg=6)
            acyl(s.A, s.P(u + a * 0.05, z, 0.06), s.P(u + a * 0.05, z - 0.05, 0.06), 0.020, lambda z_: C['black'], seg=8); sweep(s.A, bend([s.P(u + a * 0.05, z - 0.05, 0.06), s.P(u + a * 0.05, z - 0.14, 0.03), s.P(u + a * 0.05, z - drop, 0.03)], 0.04, 2), 0.010, C['black'], 5)
    def hydrant(s, u, z):
        """a fire station: the hydrant's valve with its hand wheel on the riser, and the hose box beside it"""
        s.cabinet(u + 0.55, z + 0.55, 0.62, 0.66, 0.22)
        if not fine(): return
        acyl(s.A, s.P(u, z, 0.13), s.P(u, z + 0.92, 0.13), 0.042, lambda z_: C['red'], seg=10); acyl(s.A, s.P(u, z + 0.92, 0.13), s.P(u, z + 1.06, 0.13), 0.070, lambda z_: C['red'], seg=12); acyl(s.A, s.P(u, z + 0.98, 0.13), s.P(u, z + 0.94, 0.33), 0.045, lambda z_: C['bright'], seg=10); acyl(s.A, s.P(u, z + 0.94, 0.33), s.P(u, z + 0.94, 0.36), 0.062, lambda z_: C['bright'], seg=12)
        wheel(s.A, s.P(u, z + 1.16, 0.13), (0, 0, 1), 0.085, 'red'); acyl(s.A, s.P(u, z + 1.06, 0.13), s.P(u, z + 1.16, 0.13), 0.012, lambda z_: C['steel'], seg=6)
        for zz in (0.25, 0.75): s.box(u, z + zz, 0.14, 0.04, 0.13, 'galv')
    def cage(s, u, z):
        """a round bulkhead light in its wire guard"""
        if not fine(): return
        c = s.P(u, z); acyl(s.A, c, c + s.n * 0.05, 0.11, lambda z_: C['galv'], seg=14); lathe(s.A, c + s.n * 0.05, s.n, [(0.0, 0.085), (0.05, 0.078), (0.085, 0.045), (0.095, 0.005)], C['lens'], 14, caps=False)
        for q in (s.d, V((0, 0, 1))): sweep(s.A, [c + s.n * 0.05 + q * 0.105, c + s.n * 0.11 + q * 0.085, c + s.n * 0.14, c + s.n * 0.11 - q * 0.085, c + s.n * 0.05 - q * 0.105], 0.006, C['galv'], 5)
        atorus(s.A, c + s.n * 0.075, s.n, 0.10, 0.006, lambda a: C['galv'], seg=14, rseg=5)
    def drain(s, u, z0, z1):
        """a down pipe from a deck's scupper, with its bends"""
        if fine(): sweep(s.A, bend([s.P(u, z1, 0.0), s.P(u, z1 - 0.12, 0.08), s.P(u, z0 + 0.22, 0.08), s.P(u, z0 + 0.06, 0.20)], 0.09, 3), 0.038, C['white'], 8); [s.box(u, zz, 0.12, 0.035, 0.09, 'galv') for zz in frange(z0 + 0.6, z1 - 0.4, 1.1)]
    def fit(s, z0, z1, doors=(), u0=0.4, u1=None, grab=True, keep=()):
        """the small things every deckhouse wall carries, between the doors (their u): a hand rail in reach, the cable tray and the pipes up
        under the deck over it, a caged light and a junction box by each door"""
        if not fine(): return
        u1 = s.L - 0.4 if u1 is None else u1; s.tray(u0, u1, z1 - 0.30); s.run(u0 + 0.1, u1 - 0.1, z1 - 0.62, rs=(0.03, 0.045), m=('galv', 'white')); e = sorted(doors)
        for d in e: s.cage(d, z0 + 2.32) if z1 - z0 > 2.95 else None; s.jbox(d + 0.78, z0 + 1.45)
        if grab:
            cut = sorted([(d - 0.62, d + 0.62) for d in e] + list(keep)); a = u0 + 0.15
            for b0, b1 in cut + [(u1 - 0.15, u1)]:
                if b0 - a > 0.7: s.grab(a, b0, z0 + 1.02)
                a = max(a, b1)
    def pipe(s, u, z0, z1, r=0.05, m='white', o=0.09):
        if fine():
            acyl(s.A, s.P(u, z0, o), s.P(u, z1, o), r, lambda z_: C[m] if isinstance(m, str) else m, seg=8)
            for zz in frange(z0 + 0.4, z1 - 0.3, 1.4): s.box(u, zz, r * 2 + 0.05, 0.04, o, 'galv')

def slant_wins(A, p, us, v0, v1, w, wipers=False):
    """windows in a sloping plate: p its corners (foot left, foot right, top right, top left seen from outside), us the windows' middles in metres
    along the foot, v0 and v1 their sill and head as shares of its height"""
    P = [V(q) for q in p]; L = (P[1] - P[0]).length; d = (P[1] - P[0]).normalized(); up = ((P[3] + P[2]) / 2 - (P[0] + P[1]) / 2); n = d.cross(up).normalized(); H_ = up.length
    f = lambda u, v, o: P[0] + d * u + up * v + n * o
    for u in us:
        r = 0.10; h = (v1 - v0) * H_; q = lambda W_, H2, o, rr: [f(u + a, v0 + (b + h / 2) / H_, o) for a, b in rrect(0, 0, W_, H2, rr, n=4 if fine() else 1)]
        A.poly(q(w, h, 0.012, r), C['pane'], n)
        if mid():
            a, b = q(w + 0.11, h + 0.11, 0.035, r + 0.05), q(w, h, 0.035, r); a0, b0 = q(w + 0.11, h + 0.11, 0.0, r + 0.05), q(w, h, 0.004, r)
            for i in range(len(a)): j = (i + 1) % len(a); A.poly([a[i], a[j], b[j], b[i]], C['frame'], n); A.poly([a0[i], a0[j], a[j], a[i]], C['frame'], a[i] - (a[0] + a[len(a) // 2]) / 2); A.poly([b[i], b[j], b0[j], b0[i]], C['frame'], (a[0] + a[len(a) // 2]) / 2 - a[i])

def flood(A, c, aim, k=1.0):
    """a floodlight: the housing with its cooling ribs, the yoke and the lens, aimed along aim"""
    c = V(c); d = V(aim).normalized(); r = d.cross(V((0, 0, 1))); r = r.normalized() if r.length > 1e-3 else V((0, 1, 0)); u = r.cross(d).normalized(); w, h, e = 0.19 * k, 0.13 * k, 0.07 * k
    obox(A, c, r * w, d * e, u * h, C['dark']); q = c + d * (e + 0.004); A.poly([q - r * w * 0.88 - u * h * 0.84, q + r * w * 0.88 - u * h * 0.84, q + r * w * 0.88 + u * h * 0.84, q - r * w * 0.88 + u * h * 0.84], C['lens'], d)
    if fine():
        for i in range(4): obox(A, c - d * (e + 0.02) + r * w * (-0.7 + 0.467 * i), r * 0.006, d * 0.022, u * h * 0.8, C['dark'])
        for e_ in (-1, 1): obox(A, c + r * (w + 0.012) * e_ - u * h * 0.2, r * 0.006, d * 0.022, u * h * 0.9, C['galv'])

def lamp(A, c, m, r=0.10, h=0.24):
    """a ship's lantern on its foot"""
    c = V(c); acyl(A, c - V((0, 0, h / 2)), c + V((0, 0, h / 2)), r, lambda z: C[m], seg=seg(12))
    if mid(): acyl(A, c + V((0, 0, h / 2)), c + V((0, 0, h / 2 + 0.05)), r * 1.25, lambda z: C['black'], seg=seg(12)); acyl(A, c - V((0, 0, h / 2 + 0.06)), c - V((0, 0, h / 2)), r * 1.25, lambda z: C['black'], seg=seg(12))

def side_lights(A, x, y, z):
    """the sidelights in their screens, red to port and green to starboard"""
    for sg, m in ((1, 'lampR'), (-1, 'lampG')):
        lamp(A, (x, sg * y, z), m, 0.09, 0.2)
        if mid(): abox(A, x - 0.52, x + 0.36, *sorted((sg * (y - 0.16), sg * (y - 0.14))), z - 0.24, z + 0.24, C['black']); abox(A, x - 0.54, x - 0.52, *sorted((sg * (y - 0.16), sg * (y + 0.12))), z - 0.24, z + 0.24, C['black']); abox(A, x - 0.52, x + 0.36, *sorted((sg * (y - 0.16), sg * (y + 0.12))), z - 0.26, z - 0.24, C['black'])


# ---------- the small gear of a working ship, on the near model only ----------
def wheel(A, c, ax, R, m='red', n=4):
    """a valve's hand wheel"""
    if not fine(): return
    c = V(c); a = V(ax).normalized(); u = a.cross(V((0.3, 0.9, 0.2))).normalized(); v = a.cross(u); atorus(A, c, a, R, R * 0.13, lambda q: C[m], seg=14, rseg=6); acyl(A, c - a * R * 0.16, c + a * R * 0.16, R * 0.22, lambda q: C[m], seg=8)
    for k in range(n): t = 2 * math.pi * k / n; acyl(A, c, c + (u * math.cos(t) + v * math.sin(t)) * R, R * 0.09, lambda q: C[m], seg=5, cap=False)
def valve(A, x, y, z, m='red', h=0.42):
    """a deck valve: the body on its flange, the spindle and the hand wheel"""
    if fine(): lathe(A, (x, y, z), (0, 0, 1), [(0.0, 0.10), (0.03, 0.10), (0.03, 0.055), (0.10, 0.075), (0.18, 0.055), (0.18, 0.085), (0.21, 0.085), (0.21, 0.015), (h, 0.015)], C['galv'], 12, caps=False); wheel(A, (x, y, z + h), (0, 0, 1), 0.10, m)
def pad_eye(A, x, y, z, along=(1, 0), m='steel'):
    """a lashing eye in the deck: its plate and the ring lying over"""
    if fine(): a = V((along[0], along[1], 0)).normalized(); s = V((-a.y, a.x, 0)); obox(A, (x, y, z + 0.008), a * 0.09, s * 0.06, (0, 0, 0.008), C[m]); acyl(A, V((x, y, z + 0.03)) - s * 0.05, V((x, y, z + 0.03)) + s * 0.05, 0.022, lambda q: C[m], seg=6); atorus(A, V((x, y, z + 0.035)) + a * 0.055, (a * 0.25 + V((0, 0, 1))).normalized(), 0.055, 0.011, lambda q: C[m], seg=12, rseg=5)
def eyes(A, pts, z, along=(1, 0)):
    for x, y in pts: pad_eye(A, x, y, z(x) if callable(z) else z, along)
def air_head(A, x, y, z, h=0.78, m='white'):
    """a tank's air pipe with its float head, and the sounding cap beside it"""
    if not fine(): return
    acyl(A, (x, y, z), (x, y, z + h), 0.055, lambda q: C[m], seg=10); lathe(A, (x, y, z + h), (0, 0, 1), [(0.0, 0.055), (0.0, 0.115), (0.05, 0.125), (0.15, 0.125), (0.20, 0.10), (0.23, 0.04), (0.23, 0.0)], C[m], 14, caps=False); acyl(A, (x, y, z), (x, y, z + 0.02), 0.11, lambda q: C[m], seg=12); acyl(A, (x + 0.24, y, z), (x + 0.24, y, z + 0.035), 0.055, lambda q: C['bright'], seg=10)
def horn(A, c, aim=(1, 0, 0), L=0.55):
    """the ship's whistle: the trumpet and its driver on a foot"""
    if fine(): c = V(c); d = V(aim).normalized(); lathe(A, c, d, [(-0.16, 0.0), (-0.16, 0.075), (0.0, 0.075), (0.0, 0.03), (L * 0.55, 0.05), (L * 0.85, 0.09), (L, 0.15), (L - 0.01, 0.135), (L * 0.7, 0.05)], C['red'], 16, caps=False); acyl(A, c - V((0, 0, 0.30)), c, 0.028, lambda q: C['galv'], seg=6)
def camera(A, c, aim):
    """a deck camera in its hood, the wheelhouse's eyes on the work"""
    if fine(): c = V(c); d = V(aim).normalized(); r_ = d.cross(V((0, 0, 1))).normalized(); u = r_.cross(d); obox(A, c, d * 0.13, r_ * 0.05, u * 0.05, C['white']); obox(A, c + u * 0.062 + d * 0.03, d * 0.17, r_ * 0.065, u * 0.006, C['white']); acyl(A, c + d * 0.13, c + d * 0.135, 0.036, lambda q: C['black'], seg=12); acyl(A, c - u * 0.05, c - u * 0.16, 0.02, lambda q: C['galv'], seg=6)
def compass(A, x, y, z):
    """the magnetic compass on the wheelhouse roof: the binnacle, its hood and the two iron spheres"""
    if not fine(): return
    lathe(A, (x, y, z), (0, 0, 1), [(0.0, 0.20), (0.03, 0.20), (0.03, 0.13), (0.55, 0.12), (0.62, 0.16), (0.80, 0.16), (0.90, 0.11), (0.95, 0.0)], C['white'], 16, caps=False)
    for sg in (1, -1): lathe(A, (x, y + sg * 0.27, z + 0.62), (0, 0, 1), [(-0.09, 0.0), (-0.064, 0.064), (0.0, 0.09), (0.064, 0.064), (0.09, 0.0)], C['green'] if sg < 0 else C['red'], 12, caps=False); acyl(A, (x, y + sg * 0.10, z + 0.62), (x, y + sg * 0.20, z + 0.62), 0.018, lambda q: C['steel'], seg=6)
def chock(A, H, x, sg, zt, w=0.72):
    """a roller chock on the bulwark's top, for the mooring lines"""
    if not fine(): return
    z0 = min(zt, H.top(x, sg)) - 0.02; p = H.at(x, z0, sg, -0.07); q0, q1 = H.at(x - 0.4, z0, sg), H.at(x + 0.4, z0, sg); a = V((q1.x - q0.x, q1.y - q0.y, 0)).normalized(); s = V((-a.y, a.x, 0)); P = lambda u, z: V((p.x, p.y, z)) + a * u
    obox(A, P(0, zt + 0.02), a * w / 2, s * 0.10, (0, 0, 0.022), C['steel'])
    for d in (-1, 1): acyl(A, P(d * w * 0.24, zt + 0.04), P(d * w * 0.24, zt + 0.30), 0.075, lambda q: C['bright'], seg=12); acyl(A, P(d * w * 0.24, zt + 0.30), P(d * w * 0.24, zt + 0.33), 0.10, lambda q: C['steel'], seg=12); beam(A, P(d * w * 0.47, zt), P(d * w * 0.43, zt + 0.24), 0.05, 0.18, C['steel'], up=tuple(a))
def lashed(A, x, y, z, along=(1, 0), m='rope', gap=0.62, h=0.62, r=0.15, turns=5):
    """a mooring line belayed in figures of eight on the bollard pair at (x, y)"""
    if not fine(): return
    a = V((along[0], along[1], 0)).normalized(); s = V((-a.y, a.x, 0)); P = []
    for k in range(turns * 16 + 1): t = 2 * math.pi * k / 16; q = math.cos(t / 1.0); P.append(V((x, y, z + 0.16 + 0.30 * k / (turns * 16))) + a * (math.sin(t) * (gap / 2 + r + 0.03)) + s * (math.sin(2 * t) * (r + 0.05)))
    sweep(A, P, 0.028, C[m], 6)
def gangway(A, a, b, w=0.62):
    """the aluminium gangway stowed on its edge: the two stringers, the rungs' tread and the folded stanchions, a to b its lower edge"""
    if not mid(): return
    a, b = V(a), V(b); d = (b - a); L = d.length; d = d / L; up = V((0, 0, 1)); o = d.cross(up).normalized()
    for z in (0.0, w): beam(A, a + up * z, b + up * z, 0.10, 0.06, C['galv'], up=o)
    if fine():
        for k in range(1, int(L / 0.32)): q = a + d * (0.32 * k); beam(A, q, q + up * w, 0.035, 0.035, C['galv'], up=o)
        A.poly([a + up * 0.04 - o * 0.02, b + up * 0.04 - o * 0.02, b + up * (w - 0.04) - o * 0.02, a + up * (w - 0.04) - o * 0.02], C['steel'], -o); A.poly([a + up * 0.04 - o * 0.021, b + up * 0.04 - o * 0.021, b + up * (w - 0.04) - o * 0.021, a + up * (w - 0.04) - o * 0.021], C['steel'], o)
        for k in range(1, int(L / 1.2)): q = a + d * (1.2 * k) + o * 0.07; acyl(A, q + up * 0.06, q + up * 0.06 + d * 0.95, 0.016, lambda z: C['galv'], seg=6)
        for t in (0.18, 0.82): q = a + d * L * t; sweep(A, [q - up * 0.05 + o * 0.09, q + up * (w + 0.05) + o * 0.09, q + up * (w + 0.05) - o * 0.09, q - up * 0.05 - o * 0.09], 0.012, C['orange'], 5, closed=True)
def bottles(A, x, y, z, n=4, along=(1, 0), m=('red', 'black', 'galv')):
    """gas bottles upright in their rack"""
    if not fine(): return
    a = V((along[0], along[1], 0)).normalized(); s = V((-a.y, a.x, 0)); c = V((x, y, z))
    for k in range(n): q = c + a * (0.27 * (k - (n - 1) / 2)); lathe(A, q, (0, 0, 1), [(0.02, 0.0), (0.02, 0.112), (1.12, 0.112), (1.24, 0.075), (1.29, 0.04), (1.36, 0.04), (1.36, 0.055), (1.46, 0.055), (1.48, 0.0)], C[m[k % len(m)]], 12, caps=False)
    for zz in (0.35, 0.95):
        for e in (-1, 1): beam(A, c - a * (0.27 * n / 2 + 0.03) + s * 0.13 * e + V((0, 0, zz)), c + a * (0.27 * n / 2 + 0.03) + s * 0.13 * e + V((0, 0, zz)), 0.05, 0.02, C['galv'])
    for e in (-1, 1): beam(A, c + a * (0.27 * n / 2 + 0.03) * e, c + a * (0.27 * n / 2 + 0.03) * e + V((0, 0, 1.2)), 0.06, 0.28, C['galv'], up=a)
def hoses(A, P, r=0.018, n=3, gap=0.05, m='black', side=(0, 1, 0)):
    """hydraulic hoses side by side along the points"""
    if fine():
        s = V(side) * gap; q = [V(p) for p in P]; q = bend(q, 0.18, 4) if len(q) > 2 else q
        for k in range(n): sweep(A, [p + s * (k - (n - 1) / 2) for p in q], r, C[m], 6)
def panel(A, c, out, m='galv', levers=5):
    """a winch's control stand: the post, the sloping desk with its levers and the gauge, facing out"""
    if not mid(): return
    c = V(c); o = V((out[0], out[1], 0)).normalized(); s = V((-o.y, o.x, 0)); obox(A, c + V((0, 0, 0.45)), o * 0.10, s * 0.16, (0, 0, 0.45), C['white']); u = (V((0, 0, 1)) + o * 0.45).normalized(); f = s.cross(u); obox(A, c + V((0, 0, 0.98)), f * 0.22, s * 0.32, u * 0.07, C['white'])
    if not fine(): return
    for k in range(levers): q = c + V((0, 0, 0.98)) + u * 0.07 + s * (0.11 * (k - (levers - 1) / 2)); acyl(A, q, q + u * 0.15, 0.009, lambda z: C['steel'], seg=5); acyl(A, q + u * 0.14, q + u * 0.18, 0.018, lambda z: C['red' if k == 0 else 'black'], seg=8)
    q = c + V((0, 0, 0.98)) + u * 0.071 - f * 0.15; acyl(A, q, q + u * 0.02, 0.045, lambda z: C['black'], seg=12)
def boards(A, x0, x1, y, z0, h, n=5, m='wood'):
    """pound boards stacked on edge along x"""
    if fine(): [abox(A, x0, x1, y + 0.05 * k, y + 0.05 * k + 0.04, z0, z0 + h * (1 - 0.06 * (k % 2)), C[m]) for k in range(n)]
def baskets(A, x, y, z, n=3, m='orange'):
    """fish baskets stacked one in the other"""
    if fine(): [lathe(A, (x, y, z + 0.11 * k), (0, 0, 1), [(0.02, 0.0), (0.02, 0.17), (0.30, 0.235), (0.34, 0.25), (0.34, 0.225), (0.10, 0.165), (0.06, 0.0)], C[m if k % 2 == 0 else 'yellow'], 16, caps=False) for k in range(n)]
def tub(A, x, y, z, w=1.2, d=1.0, h=0.76, m='yellow'):
    """an insulated fish tub on its skids"""
    if not mid(): return
    o = rrect(x, y, w, d, 0.10, n=3 if fine() else 1); i = rrect(x, y, w - 0.14, d - 0.14, 0.07, n=3 if fine() else 1); prism(A, o, z + 0.12, z + h, C[m], foot=False)
    for a, b, c_, d_ in zip(o, o[1:] + o[:1], i[1:] + i[:1], i): A.poly([(*a, z + h), (*b, z + h), (*c_, z + h), (*d_, z + h)], C[m], (0, 0, 1)); A.poly([(*d_, z + h), (*c_, z + h), (*c_, z + 0.20), (*d_, z + 0.20)], C[m], (x - d_[0], y - d_[1], 0))
    A.poly([(*p, z + 0.20) for p in i], C[m], (0, 0, 1)); [abox(A, x - w / 2 + 0.06, x + w / 2 - 0.06, y + e * (d / 2 - 0.12) - 0.07, y + e * (d / 2 - 0.12) + 0.07, z, z + 0.12, C[m]) for e in (-1, 0, 1)]
def wash(A, H, x0, x1, sg, zf, every=2.4):
    """the fire main and the deck wash along the bulwark's inside: the pipe on its clamps, a branch with a valve now and then"""
    if not fine(): return
    y = lambda x: sg * (H.y(x, zf(x) + 0.30) - 0.24); xs = frange(x0, x1, 1.2); sweep(A, [(x, y(x), zf(x) + 0.30) for x in xs], 0.045, C['red'], 8); sweep(A, [(x, y(x) - sg * 0.0, zf(x) + 0.42) for x in xs], 0.026, C['galv'], 6)
    for x in frange(x0 + 0.4, x1 - 0.4, 1.6): obox(A, (x, y(x), zf(x) + 0.24), (0.03, 0, 0), (0, 0.08, 0), (0, 0, 0.24), C['galv'])
    for x in frange(x0 + 1.0, x1 - 1.0, every * 2.2): acyl(A, (x, y(x), zf(x) + 0.30), (x, y(x), zf(x) + 0.62), 0.036, lambda q: C['red'], seg=8); acyl(A, (x, y(x), zf(x) + 0.55), (x, y(x) - sg * 0.16, zf(x) + 0.52), 0.036, lambda q: C['bright'], seg=8); wheel(A, (x, y(x), zf(x) + 0.70), (0, 0, 1), 0.07, 'red')
def roof_gear(A, q, x, y=1.4):
    """what stands on a wheelhouse roof besides the mast: the compass, the horns, a loud hailer, the cameras, the cable trays to the mast"""
    if not fine(): return
    z = q['zr']; compass(A, x, 0.0, z); horn(A, (x + 0.9, -y, z + 0.42), (1, 0, 0)); horn(A, (x + 0.9, -y - 0.35, z + 0.36), (1, 0, 0), 0.42)
    for sg in (1, -1): camera(A, (x + 0.6, sg * (y + 0.7), z + 0.34), (0.8, sg * 0.5, -0.4)); abox(A, x - 1.9, x - 0.4, sg * 0.75 - 0.10, sg * 0.75 + 0.10, z + 0.08, z + 0.10, C['galv']); [acyl(A, (x - 1.9, sg * 0.75 + d, z + 0.115), (x - 0.4, sg * 0.75 + d, z + 0.115), 0.015, lambda z_: C['black'], seg=6) for d in (-0.06, -0.02, 0.025, 0.065)]; [abox(A, xx - 0.03, xx + 0.03, sg * 0.75 - 0.09, sg * 0.75 + 0.09, z, z + 0.08, C['galv']) for xx in (x - 1.7, x - 0.6)]
def mast_cables(A, x0, z0, x1, z1, y=0.16, n=3):
    """the cables up the after side of a mast on their ladder"""
    if fine(): [acyl(A, (x0, y + 0.035 * k, z0), (x1, y + 0.035 * k, z1), 0.012, lambda z: C['black'], seg=5, cap=False) for k in range(n)]; [obox(A, V((x0, y + 0.035, z0)).lerp(V((x1, y + 0.035, z1)), t), (0.02, 0, 0), (0, 0.07, 0), (0, 0, 0.012), C['galv']) for t in frange(0.05, 0.95, 0.12)]


# ---------- rails, stairs, ladders ----------
def rail(A, pts, h=1.05, m='white', every=1.5, bars=3, r=0.024, closed=False, foot=True):
    """a pipe rail along the points: posts, the hand rail with rounded corners and the bars under it (foot: a flange under each post;
    off where they stand on a rounded bulwark cap, or its edge comes out through the cap)"""
    if not mid(): return
    m = C[m] if isinstance(m, str) else m; P = [V(p) for p in pts] + ([V(pts[0])] if closed else [])
    if not fine(): every *= 1.8; bars = min(bars, 2)
    for i in range(bars): z = V((0, 0, h * (1 - i / bars))); sweep(A, [p + z for p in P], r * (1.15 if i == 0 else 0.75), m, 6 if fine() else 4)
    done = []
    for a, b in zip(P, P[1:]):
        n = max(1, int(round((b - a).length / every)))
        for k in range(n + 1):
            q = a.lerp(b, k / n)
            if any((q - d).length < 0.3 for d in done): continue
            done.append(q); acyl(A, q, q + V((0, 0, h)), r, lambda z: m, seg=6 if fine() else 4, cap=False)
            if fine() and h > 0.5 and foot: acyl(A, q - V((0, 0, 0.004)), q + V((0, 0, 0.014)), r * 2.1, lambda z: m, seg=8)
            if fine() and h > 0.5: acyl(A, q + V((0, 0, 0.014)), q + V((0, 0, 0.05)), r * 1.35, lambda z: m, seg=8, cap=False)

def stair(A, p0, p1, w=0.75, m='white', tread='galv', rails=True):
    """an inclined ladder from its foot p0 (the middle of its breadth) up to p1: two stringers, the treads, a hand rail on each side"""
    if not mid(): return
    a, b = V(p0), V(p1); d = b - a; f = V((d.x, d.y, 0)).normalized(); s = V((-f.y, f.x, 0)) * (w / 2); n = max(3, int(abs(d.z) / 0.23)); M = C[m]
    for e in (s, -s):
        beam(A, a + e, b + e, 0.035, 0.18, M)
        if rails and fine(): sweep(A, bend([a + e + V((0, 0, 0.1)), a + e + V((0, 0, 0.95)), b + e + V((0, 0, 0.95)), b + e + f * 0.25 + V((0, 0, 0.95))], 0.12, 4), 0.022, M, 6); acyl(A, a.lerp(b, 0.5) + e, a.lerp(b, 0.5) + e + V((0, 0, 0.95)), 0.018, lambda z: M, seg=6)
    for k in range(1, n if fine() else n // 2): t = k / (n if fine() else n // 2); q = a.lerp(b, t); obox(A, q, f * 0.10, s * 0.96, (0, 0, 0.013), C[tread])

def ladder(A, x, y, z0, z1, away, m='galv', w=0.4, cage=False):
    """an upright ladder on a wall, away the side it is climbed from"""
    if fine(): s = (0, 1, 0) if abs(away[0]) > 0.5 else (1, 0, 0); F.ladder(A, (x, y, z0), (x, y, z1), w, C[m], side=s, away=away, cage=cage)
    elif mid():
        s = V((0, 1, 0)) if abs(away[0]) > 0.5 else V((1, 0, 0))
        for e in (-1, 1): q = V((x, y, 0)) + s * (w / 2 * e) + V(away) * 0.1; beam(A, q + V((0, 0, z0)), q + V((0, 0, z1)), 0.05, 0.05, C[m], up=(1, 0, 0) if abs(away[0]) < 0.5 else (0, 1, 0))


# ---------- the wheelhouse ----------
def wheelhouse(A, G, x0, x1, y, zf, ws, wh, a=1.8, e=3.2, n=None, lean=(0.45, 0.22, 0.30), brim=(0.60, 0.30, 0.30), hf=0.34, slope=(0.9, 0.5), pitch=1.25, doors=(), trim='brim', roof_rail=True, mullion=0.10):
    """a wheelhouse in glass all round: from its floor zf a plate up to the sill ws, the windows to the head wh leaning out (front, side,
    aft), the brim over them standing out (front, side, aft) with its band hf high, and the roof sloping in (how far in, how high) to its
    flat top. doors: (side, x0, x1) in the straight sides. Returns the flat top's plan and height, and the plan at the sill"""
    oc, lw = nose_plan(x0, x1, y, a, e, n or (10 if fine() else 6 if mid() else 4)); N = normals(oc); aft = lambda i: i in (0, len(oc) - 1); wt = lambda t, i: t[2] if aft(i) else t[0] * lw[i] + t[1] * (1 - lw[i]); w = C['white']
    def at(i, z): d = wt(lean, i) * max(0.0, min(z, wh) - ws) / (wh - ws); return V((oc[i][0] + N[i][0] * d, oc[i][1] + N[i][1] * d, z))
    k = len(oc)
    for i in range(k):
        j = (i + 1) % k; nr = (oc[j][1] - oc[i][1], -(oc[j][0] - oc[i][0]), 0); quad(A, [at(i, zf), at(j, zf), at(j, ws), at(i, ws)], w, nr)
        q0, q1, r0, r1 = at(i, ws), at(j, ws), at(i, wh), at(j, wh); L = (q1 - q0).length; side = abs(oc[i][1] - oc[j][1]) < 1e-6; m_ = max(1, round(L / pitch)); ts = [t / m_ for t in range(m_ + 1)]; dr = []
        for sg, xa, xb in doors:
            if side and oc[i][1] * sg > 0: ta, tb = sorted(((xa - oc[i][0]) / (oc[j][0] - oc[i][0]), (xb - oc[i][0]) / (oc[j][0] - oc[i][0]))); ts = sorted([t for t in ts if t < ta - 0.03 or t > tb + 0.03] + [ta, tb]); dr.append((ta, tb))
        for t0, t1 in zip(ts, ts[1:]):
            p = [q0.lerp(q1, t0), q0.lerp(q1, t1), r0.lerp(r1, t1), r0.lerp(r1, t0)]
            if any(abs(t0 - d[0]) < 1e-6 for d in dr):
                A.poly(p, w, nr)
                if fine():                                                                                # the door in the side: its leaf from the floor to the head with a tall pane
                    f0, f1 = at(i, zf).lerp(at(j, zf), t0), at(i, zf).lerp(at(j, zf), t1); d = (f1 - f0); o = V(nr).normalized(); c = lambda u, z: (f0 + d * u) + V((0, 0, z - zf)) + o * (wt(lean, i) * max(0, z - ws) / (wh - ws))
                    for u0, u1, z0, z1, h_, mm in ((0.0, 1.0, zf + 0.12, wh - 0.02, 0.05, 'white'), (0.22, 0.78, ws + 0.05, wh - 0.12, 0.056, 'pane')):
                        A.poly([c(u0, z0) + o * h_, c(u1, z0) + o * h_, c(u1, z1) + o * h_, c(u0, z1) + o * h_], C[mm], nr)
                        for (a0, b0), (a1, b1) in (((u0, z0), (u0, z1)), ((u1, z0), (u1, z1)), ((u0, z1), (u1, z1)), ((u0, z0), (u1, z0))): A.poly([c(a0, b0), c(a1, b1), c(a1, b1) + o * h_, c(a0, b0) + o * h_], C[mm], c(a0, b0) + c(a1, b1) - c(0.5, zf + 1) * 2)
                    acyl(A, c(0.88, zf + 0.95) + o * 0.05, c(0.88, zf + 1.12) + o * 0.05, 0.02, lambda z: C['steel'], seg=6)
            else: G.poly(p, C['glass'], nr)
        if mid():
            for t in ts[:-1]: a_, b_ = q0.lerp(q1, t), r0.lerp(r1, t); beam(A, a_ - V((0, 0, 0.02)), b_ + V((0, 0, 0.02)), mullion, 0.09, w, up=nr)
        beam(A, q0, q1, 0.11, 0.09, w); beam(A, r0, r1, 0.11, 0.10, w)
    zb = wh + 0.05; zt = zb + hf; zr = zt + slope[1]; head = [at(i, wh)[:2] for i in range(k)]; ro = [(head[i][0] + N[i][0] * wt(brim, i), head[i][1] + N[i][1] * wt(brim, i)) for i in range(k)]; ri = [(ro[i][0] - N[i][0] * (slope[0] if not aft(i) else slope[0] * 0.6), ro[i][1] - N[i][1] * slope[0]) for i in range(k)]
    for i in range(k):
        j = (i + 1) % k; nr = (ro[j][1] - ro[i][1], -(ro[j][0] - ro[i][0]), 0); L = math.dist(ro[i], ro[j])
        quad(A, [(*head[i], zb), (*head[j], zb), (*ro[j], zb), (*ro[i], zb)], C['inner'], (0, 0, -1), foot=False); quad(A, [(*ro[i], zb), (*ro[j], zb), (*ro[j], zt), (*ro[i], zt)], C[trim], nr, foot=False); quad(A, [(*ro[i], zt), (*ro[j], zt), (*ri[j], zr), (*ri[i], zr)], C['white'], (nr[0], nr[1], L), foot=False)
    cap(A, [(p[0], p[1], zr) for p in ri], C['roof'], (0, 0, 1))
    if mid(): lining(A, oc, offset(oc, -0.22), zf + 0.02, ws, wh, zb, lambda p, z, i: tuple(at(oc.index(p), z)), C['dark'])
    if roof_rail: rail(A, [(x, y_, zr) for x, y_ in offset(ri, -0.12)], h=0.95, every=1.2, closed=True, r=0.02)
    if fine():                                                                                            # the wipers over the front windows
        for i in range(1, k - 2):
            if lw[i] + lw[i + 1] < 1.2: continue
            a_, b_ = at(i, wh), at(i + 1, wh); c = a_.lerp(b_, 0.5); o = V((N[i][0], N[i][1], 0)).normalized() * 0.05; dn = (at(i, ws) - a_).normalized(); acyl(A, c + o, c + o + dn * 0.62, 0.012, lambda z: C['black'], seg=5); beam(A, c + o + dn * 0.35 + (b_ - a_).normalized() * 0.02, c + o + dn * 0.95, 0.03, 0.02, C['black'])
    return {'roof':ri, 'zr':zr, 'plan':oc, 'edge':ro, 'zb':zb, 'zt':zt, 'w':lw}


def brim_name(G, x0, x1, y, wh, a, e, lean, brim, hf, w=None):
    """where the name stands on the wheelhouse: a strip on the brim's band across the front (anchors.nameHouse: [bottom row, top row] from the
    reader's left, who stands ahead), for a brim so broad that the game's own search over the windows finds no place"""
    oc, lw = nose_plan(x0, x1, y, a, e, 10); ro = offset(oc, lambda i: (lean[0] + brim[0]) * lw[i] + (lean[1] + brim[1]) * (1 - lw[i])); fr = sorted((p[1], p[0]) for p, q in zip(ro, lw) if q > 0.35); w = w or fr[-1][0] * 0.62
    m, h = wh + 0.05 + hf / 2, hf * 0.42; ys = [-w + 2 * w * k / 12 for k in range(13)]; return [[G(interp(fr, v) + 0.014, v, m + s * h) for v in ys] for s in (-1, 1)]


def helm_desk(A, x, ys, y0, y1, zf):
    """the console under the front windows, for a boat whose own the game draws from the helm: the desk from y0 to y1 with its sloping top, the
    screens, the lever and the small wheel before the helmsman's place at ys, the chair behind it"""
    if not mid(): return
    D = C['dark']; n = V((-0.28, 0, 0.58)).normalized(); T = lambda u, y, o=0.0: V((x + 0.58 * u, y, zf + 0.82 + 0.28 * u)) + n * o
    quad(A, [(x, y0, zf), (x, y1, zf), (x, y1, zf + 0.82), (x, y0, zf + 0.82)], C['core'], (-1, 0, 0), foot=False); A.poly([T(0, y0), T(0, y1), T(1, y1), T(1, y0)], D, n)
    for y, sg in ((y0, -1), (y1, 1)): A.poly([(x, y, zf), (x + 0.58, y, zf), (x + 0.58, y, zf + 1.10), (x, y, zf + 0.82)], C['core'], (0, sg, 0))
    quad(A, [(x + 0.58, y0, zf + 1.10), (x + 0.58, y1, zf + 1.10), (x + 1.0, y1, zf + 1.10), (x + 1.0, y0, zf + 1.10)], D, (0, 0, 1), foot=False)
    k = max(3, int((y1 - y0) / 0.72)); w = (y1 - y0 - 0.12) / k
    for i in range(k):
        a = y0 + 0.06 + w * i + 0.05; b = a + w - 0.10
        if a - 0.05 < ys < b + 0.05: continue
        A.poly([T(0.14, a, 0.006), T(0.14, b, 0.006), T(0.92, b, 0.006), T(0.92, a, 0.006)], C['black'], n); A.poly([T(0.20, a + 0.03, 0.010), T(0.20, b - 0.03, 0.010), T(0.86, b - 0.03, 0.010), T(0.86, a + 0.03, 0.010)], C['screen'], n)
    if fine():
        c = T(0.0, ys) + V((-0.10, 0, -0.02)); atorus(A, c, (1, 0, 0.35), 0.19, 0.016, lambda a: C['black'], seg=24, rseg=8); acyl(A, c, T(0.05, ys, -0.02), 0.03, lambda z: C['steel'], seg=10); [acyl(A, c, c + V((0, math.cos(t), math.sin(t))) * 0.18, 0.011, lambda z: C['steel'], seg=6) for t in (0.5, 2.6, 4.7)]
        for d in (0.30, 0.40): acyl(A, T(0.45, ys - d), T(0.45, ys - d, 0.16), 0.012, lambda z: C['steel'], seg=6); obox(A, T(0.45, ys - d, 0.17), (0.025, 0, 0), (0, 0.03, 0), (0, 0, 0.025), C['red' if d > 0.35 else 'black'])
        for i in range(9): obox(A, T(0.55, ys + 0.18 + 0.05 * (i % 3), 0.01) + V((0.07 * (i // 3), 0, 0.034 * (i // 3))), (0.016, 0, 0), (0, 0.016, 0), n * 0.012, C[('red', 'green', 'yellow')[i % 3]])
    cx = x - 1.45; acyl(A, (cx, ys, zf), (cx, ys, zf + 0.42), 0.06, lambda z: C['steel'], seg=seg(12)); acyl(A, (cx, ys, zf), (cx, ys, zf + 0.03), 0.30, lambda z: C['steel'], seg=seg(18)); abox(A, cx - 0.25, cx + 0.27, ys - 0.26, ys + 0.26, zf + 0.42, zf + 0.56, D); obox(A, (cx - 0.30, ys, zf + 0.98), (0.06, 0, -0.01), (0, 0.25, 0), (-0.05, 0, 0.40), D)
    for e in (-1, 1): abox(A, cx - 0.22, cx + 0.16, *sorted((ys + e * 0.29, ys + e * 0.35)), zf + 0.68, zf + 0.74, C['black'])

# ---------- masts, funnels, gallows ----------
def octa(xc, yc, z, hx, hy, c=0.25):
    if not mid(): return [(xc - hx, yc - hy, z), (xc + hx, yc - hy, z), (xc + hx, yc + hy, z), (xc - hx, yc + hy, z)]
    c = min(c, hx * 0.7, hy * 0.7); return [(xc - hx + c, yc - hy, z), (xc + hx - c, yc - hy, z), (xc + hx, yc - hy + c, z), (xc + hx, yc + hy - c, z), (xc + hx - c, yc + hy, z), (xc - hx + c, yc + hy, z), (xc - hx, yc + hy - c, z), (xc - hx, yc - hy + c, z)]
def loft(A, R, m, cap0=False, cap1=True, cut=1.6):
    """closed rings of equal length joined with plates (cut up along their length, so the shade is local)"""
    R = [[V(p) for p in r] for r in R]; Q = [R[0]]
    for a, b in zip(R, R[1:]):
        k = max(1, int(max((q - p).length for p, q in zip(a, b)) / cut)) if fine() else 1; Q += [[p.lerp(q, t / k) for p, q in zip(a, b)] for t in range(1, k + 1)]
    vs = [[A.v(p) for p in r] for r in Q]; n = len(vs[0])
    for i in range(len(vs) - 1):
        c = sum((v.co for v in vs[i]), V()) / n
        for k in range(n): j = (k + 1) % n; A.f([vs[i][k], vs[i][j], vs[i + 1][j], vs[i + 1][k]], m, (vs[i][k].co + vs[i][j].co) / 2 - c)
    up = (sum(Q[-1], V()) - sum(Q[0], V())).normalized()
    if cap0: A.poly(list(reversed(Q[0])), m, -up)
    if cap1: A.poly(list(Q[-1]), m, up)
def tower(A, secs, m='mast', c=0.22):
    """a plate mast: (z, x, y, half length, half breadth) from the foot up, its corners cut"""
    loft(A, [octa(x, y, z, hx, hy, c) for z, x, y, hx, hy in secs], C[m])
def platform(A, x0, x1, y0, y1, z, t=0.14, edge='trim', h=0.95, m='mast', open_=(), rail_=True):
    """a mast's platform: its edge plate, the grating, brackets under it and the rail round it"""
    abox(A, x0, x1, y0, y1, z - t, z, C[edge]); A.poly([(x0 + 0.03, y0 + 0.03, z + 0.004), (x1 - 0.03, y0 + 0.03, z + 0.004), (x1 - 0.03, y1 - 0.03, z + 0.004), (x0 + 0.03, y1 - 0.03, z + 0.004)], C['deck'], (0, 0, 1))
    if rail_: rail(A, [(x0 + 0.04, y0 + 0.04, z), (x1 - 0.04, y0 + 0.04, z), (x1 - 0.04, y1 - 0.04, z), (x0 + 0.04, y1 - 0.04, z)], h=h, every=0.9, bars=2, r=0.02, closed=True, m=m)
def radome(A, c, R, h=None):
    if not mid(): lathe(A, c, (0, 0, 1), [(0.0, R * 0.7), (R * 0.9, R), (R * 1.9, R * 0.35)], C['mast'], 6, caps=False); return
    F.radome(A, c, R, C['mast'], m_base=C['galv'], h=h, seg=seg(22), rings=6 if fine() else 4 if mid() else 3)
def whip(A, c, h):
    if mid(): F.whip(A, c, h, C['mast'], m_joint=C['black'], m_foot=C['galv'])

def scanner(A, c, L, turn=20):
    """a ship's radar: the turning unit on its pedestal and the open array"""
    c = V(c); acyl(A, c, c + V((0, 0, 0.28)), 0.11, lambda z: C['mast'], seg=seg(12)); abox(A, c.x - 0.17, c.x + 0.17, c.y - 0.15, c.y + 0.15, c.z + 0.28, c.z + 0.56, C['mast']); t = math.radians(turn); d = V((math.sin(t), math.cos(t), 0)); obox(A, c + V((0, 0, 0.66)), d * (L / 2), V((d.y, -d.x, 0)) * 0.075, (0, 0, 0.075), C['white'])

def funnel(A, G, x0, x1, y0, y1, z0, z1, rake=0.8, pinch=0.25, z_foot=None, pipes=((0.35, 0.5, 0.22),), ph=1.0, band_=(0.55, 0.85), r=0.35, trim='brim'):
    """a funnel: a casing raked aft (its fore side more), drawn in a little at the top, a band in the trim's colour, a dark top with the
    exhausts turned aft, louvres in its sides and a door at its foot. pipes: (share along, share across, radius)"""
    P0 = rplan(x0, x1, y0, y1, r); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; at = lambda p, t: (p[0] - rake * t * (0.35 + 0.65 * (p[0] - x0) / (x1 - x0)), cy + (p[1] - cy) * (1 - pinch * t * 0.5)); zs = [0.0, band_[0], band_[1], 1.0]
    R = [[(*at(p, t), lerp(z0, z1, t)) for p in P0] for t in zs]
    for a, b, m in zip(R, R[1:], ('white', trim, 'white')): loft(A, [a, b], C[m], cap1=False)
    top = [(*at(p, 1.0), z1) for p in P0]; cc = V((sum(p[0] for p in top) / len(top), cy, 0)); rim = [V((p[0], p[1], z1 + 0.10)) for p in top]; inn = [V((cc.x + (p[0] - cc.x) * 0.90, cc.y + (p[1] - cc.y) * 0.86, z1 + 0.10)) for p in top]; low = [p - V((0, 0, 0.35)) for p in inn]
    for i in range(len(top)):
        j = (i + 1) % len(top); o = V(top[i]) - V((cc.x, cc.y, z1)); A.poly([top[i], top[j], rim[j], rim[i]], C['black'], o); A.poly([rim[i], rim[j], inn[j], inn[i]], C['black'], (0, 0, 1)); A.poly([inn[i], inn[j], low[j], low[i]], C['black'], -o)
    A.poly(low, C['black'], (0, 0, 1))
    for fx, fy, rr in pipes:
        x, y = lerp(top[0][0] if False else min(p[0] for p in top), max(p[0] for p in top), fx), lerp(min(p[1] for p in top), max(p[1] for p in top), fy); q = bend([(x, y, z1 - 0.3), (x, y, z1 + ph * 0.7), (x - ph * 0.55, y, z1 + ph)], rr * 1.6, 6 if fine() else 2); sweep(A, q, rr, C['steel'], seg(16)); e, d = V(q[-1]), (V(q[-1]) - V(q[-2])).normalized()
        if mid(): acyl(A, e, e + d * 0.02, rr * 1.12, lambda z: C['steel'], seg=seg(16)); acyl(A, e + d * 0.021, e + d * 0.024, rr * 0.9, lambda z: C['black'], seg=seg(16))
    return at

def portal(A, x, ys, z0, z1, leg=(0.7, 0.6), top=(0.6, 0.45), beam_=(0.55, 0.7), m='mast', rake=0.0, knee=0.9, ext=0.0):
    """a gallows across the ship: two box legs tapering up from (z0) to the cross beam at z1, with knees; ys the legs' middles, rake how far
    aft (minus) the top leans, ext how far the beam reaches past the legs"""
    M = C[m]; ch = 0.10
    for y in ys: loft(A, [octa(x, y, z0, leg[0] / 2, leg[1] / 2, ch), octa(x + rake, y, z1, top[0] / 2, top[1] / 2, ch)], M, cap1=False)
    w, h = beam_; a, b = min(ys) - ext, max(ys) + ext; xb = x + rake; P = [(-w / 2 + ch, -h / 2), (w / 2 - ch, -h / 2), (w / 2, -h / 2 + ch), (w / 2, h / 2 - ch), (w / 2 - ch, h / 2), (-w / 2 + ch, h / 2), (-w / 2, h / 2 - ch), (-w / 2, -h / 2 + ch)]
    loft(A, [[(xb + p[0], yy, z1 + p[1]) for p in P] for yy in (a, b)], M, cap0=True, cut=1.4)
    if mid() and knee:
        for y, s in ((min(ys), 1), (max(ys), -1)):
            for e in (-0.05, 0.05): A.poly([(xb + e, y + s * top[1] / 2, z1 - h / 2 - knee), (xb + e, y + s * (top[1] / 2 + knee), z1 - h / 2), (xb + e, y + s * top[1] / 2, z1 - h / 2)], M, (e, 0, 0))
            A.poly([(xb - 0.05, y + s * top[1] / 2, z1 - h / 2 - knee), (xb + 0.05, y + s * top[1] / 2, z1 - h / 2 - knee), (xb + 0.05, y + s * (top[1] / 2 + knee), z1 - h / 2), (xb - 0.05, y + s * (top[1] / 2 + knee), z1 - h / 2)], M, (0, s, -1))

def block(A, c, R, d=(0, 0, -1), ax=(1, 0, 0), w=0.16, m='yellow'):
    """a hanging block: two cheek plates, the sheave between them, the shackle over it"""
    if not mid(): return
    c = V(c); d = V(d).normalized(); a = V(ax).normalized(); s = a.cross(d).normalized()
    acyl(A, c - a * w * 0.32, c + a * w * 0.32, R * 0.86, lambda z: C['steel'], seg=seg(18))
    for e in (-1, 1): obox(A, c + a * e * w * 0.45 - d * R * 0.25, a * 0.014, s * R * 0.62, d * R * 1.15, C[m])
    if fine(): acyl(A, c - a * w * 0.6, c + a * w * 0.6, R * 0.16, lambda z: C['galv'], seg=10); atorus(A, c - d * R * 1.55, a, R * 0.22, R * 0.06, lambda z: C['galv'], seg=12, rseg=6)


# ---------- winches and drums ----------
def drum(A, c, R, W, r, ax=(0, 1, 0), foot=None, m='machine', wound='wire', fill=0.75, motor=1, brake=True, ribs=10, pitch=0.07, spur=True):
    """a winch drum: two flanges with radial ribs on their outer faces, the core and what is wound on it (wound None: bare), its two bearing
    stands down to the bed at the height foot, the gear case and the hydraulic motor at one end, the brake band and its lever"""
    c = V(c); a = V(ax).normalized(); s = a.cross(V((0, 0, 1))).normalized(); M = C[m]; n = seg(28); h = W / 2
    if not mid(): acyl(A, c - a * h, c + a * h, R * 0.92, lambda z: M, seg=8); return R * 0.92
    for e in (-1, 1):
        lathe(A, c + a * e * h, a * e, [(0.0, 0.02), (0.0, R * 0.97), (0.02, R), (0.06, R), (0.075, R * 0.97), (0.075, R * 0.9), (0.045, R * 0.88), (0.045, 0.02)] if fine() else [(0.0, 0.02), (0.0, R), (0.07, R), (0.07, 0.02)], M, n, caps=False)
        if fine():
            for k in range(ribs): t = 2 * math.pi * k / ribs; d = s * math.cos(t) + V((0, 0, 1)) * math.sin(t); beam(A, c + a * e * (h + 0.055) + d * r * 0.6, c + a * e * (h + 0.055) + d * R * 0.89, 0.03, 0.05, M, up=a)
    rw = r + (R - r) * fill if wound else r
    if wound and fine():
        k = max(4, min(46, int(W / pitch))); lathe(A, c - a * h * 0.985, a, [(W * 0.985 * i / (2 * k), rw + (pitch * 0.28 if i % 2 else 0.0)) for i in range(2 * k + 1)], C[wound], n, caps=False)
    else: acyl(A, c - a * h, c + a * h, rw, lambda z: C[wound] if wound else C['core'], seg=n, cap=False)
    z = foot if foot is not None else c.z - R * 1.1
    for e in (-1, 1):
        q = c + a * e * (h + 0.20); w0, w1 = R * 0.62, 0.16; B = lambda u, zz, t: V((q.x, q.y, zz)) + s * u + a * t
        for t in (-0.045, 0.045): A.poly([B(-w0, z, t), B(w0, z, t), B(w1, c.z + 0.12, t), B(-w1, c.z + 0.12, t)], M, a * t)
        A.poly([B(-w0, z, -0.045), B(-w0, z, 0.045), B(-w1, c.z + 0.12, 0.045), B(-w1, c.z + 0.12, -0.045)], M, -s); A.poly([B(w0, z, -0.045), B(w0, z, 0.045), B(w1, c.z + 0.12, 0.045), B(w1, c.z + 0.12, -0.045)], M, s); A.poly([B(-w1, c.z + 0.12, -0.045), B(w1, c.z + 0.12, -0.045), B(w1, c.z + 0.12, 0.045), B(-w1, c.z + 0.12, 0.045)], M, (0, 0, 1))
        if mid(): acyl(A, q - a * 0.09, q + a * 0.09, 0.15, lambda z_: C['steel'], seg=seg(14))
    if mid():
        q = c + a * motor * (h + 0.44); obox(A, q, a * 0.16, s * R * 0.42, (0, 0, R * 0.42), M); acyl(A, q + a * 0.16, q + a * 0.62, 0.17, lambda z_: C['hydr'], seg=seg(14)); beam(A, V((q.x, q.y, z)), V((q.x, q.y, c.z - R * 0.4)), 0.22, 0.22, M, up=s)
        for u in (-1, 1): beam(A, V((c.x, c.y, z + 0.06)) - a * (h + 0.3) + s * u * R * 0.55, V((c.x, c.y, z + 0.06)) + a * (h + 0.3) + s * u * R * 0.55, 0.14, 0.12, M)
    if fine() and brake:
        q = c - a * motor * (h + 0.10); lathe(A, q, a * -motor, [(-0.06, R * 0.80), (-0.06, R * 0.86), (0.05, R * 0.86), (0.05, R * 0.80)], C['dark'], n, caps=False); beam(A, q + s * R * 0.86 + V((0, 0, -R * 0.3)), q + s * R * 1.02 + V((0, 0, R * 0.55)), 0.05, 0.05, C['yellow'], up=a)
    return rw

def warping(A, c, ax, r=0.24, L=0.46, m='bright'):
    """a warping head at the end of a shaft, from c out along ax"""
    lathe(A, c, ax, [(0.0, r * 0.95), (0.04, r), (0.10, r * 0.78), (L * 0.5, r * 0.66), (L - 0.10, r * 0.78), (L - 0.04, r * 1.05), (L, r * 1.05), (L, 0.02)], C[m], seg(18), caps=False)

def windlass(A, x, z, y=1.05, r=0.34):
    """the anchor windlass on the forecastle: a gypsy, a mooring drum and a warping head to each side of a gear case in the middle, on a
    bed, with the chain stoppers and the deck pipes forward of them. The gypsy's top at (x, +-y, z + 0.62 + r)"""
    M = C['machine']; za = z + 0.62; abox(A, x - 0.55, x + 0.55, -y - 1.25, y + 1.25, z, z + (0.12 if mid() else 0.9), M)
    if not mid(): return
    if mid(): abox(A, x - 0.40, x + 0.40, -0.42, 0.42, z + 0.12, z + 1.10, M); acyl(A, (x - 0.40, 0, z + 0.55), (x - 0.95, 0, z + 0.55), 0.20, lambda q: C['hydr'], seg=seg(14))
    acyl(A, (x, -y - 1.25, za), (x, y + 1.25, za), 0.09, lambda q: C['steel'], seg=seg(12))
    for sg in (1, -1):
        s = lambda t: (x, sg * t, za); lathe(A, s(y - 0.16), (0, sg, 0), [(0.0, r * 1.05), (0.05, r * 1.05), (0.10, r * 0.72), (0.22, r * 0.72), (0.27, r * 1.05), (0.32, r * 1.05), (0.32, 0.05)], C['steel'], seg(16), caps=False)
        for t in (y - 0.32, y + 0.30, y + 1.02): beam(A, (x, sg * t, z + 0.12), (x, sg * t, za + 0.1), 0.10, 0.46, M, up=(1, 0, 0))
        acyl(A, s(y + 0.36), s(y + 0.94), r * 0.62, lambda q: C['rope'], seg=seg(16))
        for t in (y + 0.36, y + 0.94): acyl(A, s(t - 0.02), s(t + 0.02), r * 1.12, lambda q: M, seg=seg(18))
        warping(A, s(y + 1.10), (0, sg, 0), r * 0.72, 0.42)
        if mid(): abox(A, x + 1.05, x + 1.45, *sorted((sg * (y - 0.20), sg * (y + 0.20))), z, z + 0.26, C['steel']); acyl(A, (x + 2.05, sg * y, z - 0.02), (x + 2.10, sg * y, z + 0.24), 0.24, lambda q: C['steel'], seg=seg(16)); acyl(A, (x + 2.10, sg * y, z + 0.241), (x + 2.10, sg * y, z + 0.243), 0.18, lambda q: C['black'], seg=seg(16))

def bollard(A, x, y, z, along=(1, 0), h=0.62, r=0.15, gap=0.62):
    """a pair of mooring bollards on their bed"""
    if not mid(): return
    a = V((along[0], along[1], 0)).normalized(); s = V((-a.y, a.x, 0)); c = V((x, y, z)); obox(A, c + V((0, 0, 0.03)), a * (gap / 2 + r * 1.9), s * r * 1.7, (0, 0, 0.03), C['black'])
    for e in (-1, 1):
        q = c + a * gap / 2 * e; acyl(A, q + V((0, 0, 0.06)), q + V((0, 0, h)), r, lambda z_: C['black'], seg=seg(14)); acyl(A, q + V((0, 0, h)), q + V((0, 0, h + 0.05)), r * 1.22, lambda z_: C['black'], seg=seg(14))
        if fine(): acyl(A, q + V((0, 0, h * 0.62)) - s * r * 1.5, q + V((0, 0, h * 0.62)) + s * r * 1.5, 0.028, lambda z_: C['black'], seg=8)


# ---------- cranes ----------
def box_beam(A, a, b, s0, s1, m, up=(0, 0, 1), cap_=True):
    """a tapered box girder from a (w, h) = s0 to b s1, its long corners cut"""
    a, b = V(a), V(b); d = (b - a).normalized(); s = d.cross(V(up)).normalized(); u = s.cross(d).normalized()
    def R(c, q):
        w, h = q[0] / 2, q[1] / 2; k = min(w, h) * 0.30
        if not mid(): return [c + s * x + u * y for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]
        return [c + s * x + u * y for x, y in ((-w + k, -h), (w - k, -h), (w, -h + k), (w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k))]
    loft(A, [R(a, s0), R(b, s1)], m, cap0=cap_, cap1=cap_, cut=1.5)
def ram(A, a, b, r=0.09, k=0.58):
    """a hydraulic cylinder from its foot a to its rod's eye b"""
    a, b = V(a), V(b); m = a.lerp(b, k); acyl(A, a, m, r, lambda z: C['hydr'], seg=seg(12)); acyl(A, m, b, r * 0.58, lambda z: C['bright'], seg=seg(10))
    if fine(): acyl(A, m - (b - a).normalized() * 0.08, m, r * 1.15, lambda z: C['hydr'], seg=12)

def knuckle_crane(A, x, y, z, h, slew, L1, e1, L2, e2, s=0.42, m='mast', head='yellow', hook=True, col=0.42, cab=False, ladder_=True, rest=None):
    """a knuckle boom crane: the round pedestal from the deck z to the slewing ring h over it, the king post, the main boom (length, elevation in
    degrees), the jib from its head (e2 measured from level, negative back under the boom), the cylinders, the hoses and the hook.
    slew: the heading in degrees (0 forward, 90 to port). rest: (deck height, share of the boom) for a boom rest. Returns the points"""
    M = C[m]; t = math.radians(slew); f = V((math.cos(t), math.sin(t), 0)); r = V((-math.sin(t), math.cos(t), 0)); up = V((0, 0, 1)); o = V((x, y, z)); k = o + up * h
    lathe(A, o, up, [(0.0, col * 1.55), (0.05, col * 1.55), (0.05, col * 1.18), (h * 0.35, col), (h, col)], M, seg(22), caps=False); acyl(A, k, k + up * 0.16, col * 1.22, lambda q: C['black'], seg=seg(22)) if mid() else None; p = k + up * (0.16 + s * 2.6) - f * s * 0.5
    box_beam(A, k + up * 0.16, p + up * s * 0.35, (s * 2.0, s * 2.2), (s * 1.25, s * 1.3), M, up=f)
    a1 = math.radians(e1); a2 = math.radians(e2); d1 = f * math.cos(a1) + up * math.sin(a1); d2 = f * math.cos(a2) + up * math.sin(a2); n1 = d1.cross(r).normalized(); n1 = n1 if n1.z < 0 else -n1; q = p + d1 * L1; e = q + d2 * L2
    box_beam(A, p, q, (s * 0.95, s * 1.15), (s * 0.80, s * 0.85), C[head]); jo = r * s * 0.0; box_beam(A, q + jo, e + jo, (s * 0.62, s * 0.75), (s * 0.45, s * 0.5), C[head])
    if mid():
        for g, w in ((p, s * 0.62), (q, s * 0.55)): acyl(A, g - r * w, g + r * w, s * 0.26, lambda z_: C['steel'], seg=seg(14))
        ram(A, k + up * 0.45 + f * s * 0.9, p + d1 * L1 * 0.36 + n1 * s * 0.55, s * 0.24)
        ram(A, p + d1 * L1 * 0.52 - n1 * s * 0.75, q + d2 * L2 * 0.16 - n1 * s * 0.70, s * 0.19)
        if hook:
            acyl(A, e, e - up * 0.7, 0.018, lambda z_: C['wire'], seg=5); abox(A, e.x - 0.11, e.x + 0.11, e.y - 0.09, e.y + 0.09, e.z - 1.0, e.z - 0.7, C['yellow']); acyl(A, e - up * 1.0, e - up * 1.16, 0.035, lambda z_: C['steel'], seg=6)
    if fine():
        for w in (0.30, 0.44): sweep(A, bend([k + up * 0.8 + r * s * w * 1.5 - f * s, p + r * s * w * 1.6 - d1 * s * 0.4, p + d1 * L1 * 0.3 + r * s * w * 1.45 - n1 * 0.02, q - d1 * 0.4 + r * s * w * 1.35, q + d2 * L2 * 0.35 + r * s * w], 0.35, 5), 0.026, C['rubber'], 6)
        for u in (0.86, 0.93): box_beam(A, q + d2 * L2 * u, q + d2 * L2 * (u + 0.03), (s * 0.50, s * 0.60), (s * 0.49, s * 0.58), C['black'])
        if ladder_: g = o - f * (col + 0.02); F.ladder(A, g + up * 0.1, g + up * (h - 0.1), 0.36, C['galv'], side=tuple(r), away=tuple(-f))
    if rest is not None and mid():
        zd, u = rest; c = p + d1 * L1 * u; w = s * 0.75; top = c.z - s * 0.62; beam(A, (c.x, c.y, zd), (c.x, c.y, top), 0.22, 0.22, M, up=tuple(f)); obox(A, (c.x, c.y, zd + 0.02), f * 0.28, r * 0.28, (0, 0, 0.02), M)
        obox(A, (c.x, c.y, top + 0.04), f * 0.14, r * w, (0, 0, 0.05), M)
        for g in (-1, 1): obox(A, V((c.x, c.y, top + 0.28)) + r * w * g, f * 0.14, r * 0.035, (0, 0, 0.26), M)
        obox(A, (c.x, c.y, top + 0.10), f * 0.13, r * w * 0.9, (0, 0, 0.03), C['rubber'])
    return {'pin':p, 'head':q, 'tip':e}


# ---------- the trawl's parts, drawn by the game (view3d/20-trawl-seine.js): each about its own origin ----------
DOOR_W, DOOR_H = 2.2, 3.6
def trawl_door():
    """one trawl door: the origin at the bracket where the warp is made fast, the door hanging under it, its face across y (the starboard
    one is the same turned round): cambered foils with open slots between them in a frame, stiffeners on the back, the shoe worn bright,
    rust over it, the bracket and the backstrops"""
    A = Acc('door'); m = C['door']; n = 14; T = 0.14; P = lambda u, v, s=0.0: (-0.20 - 0.28 * (1 - u * u) + s, u * DOOR_W / 2, -0.55 - v * DOOR_H); vs = [0.0, 0.20, 0.25, 0.45, 0.50, 0.70, 0.75, 0.90, 1.0]; us = [-1 + 2 * k / n for k in range(n + 1)]
    for i, (a, b) in enumerate(zip(vs, vs[1:])):
        if i in (1, 3, 5): continue
        mm = C['rust'] if i == 7 else m; t = 0.10 if i < 7 else 0.0                                      # (each foil set a little at an angle, as the slots work)
        for u, w in zip(us, us[1:]): A.poly([P(u, a), P(w, a), P(w, b, t), P(u, b, t)], mm, (-1, 0, 0)); A.poly([P(u, a, T), P(w, a, T), P(w, b, T + t), P(u, b, T + t)], mm, (1, 0, 0)); A.poly([P(u, a), P(w, a), P(w, a, T), P(u, a, T)], mm, (0, 0, 1)); A.poly([P(u, b, t), P(w, b, t), P(w, b, T + t), P(u, b, T + t)], mm, (0, 0, -1))
    for u in (-1.0, 1.0): beam(A, P(u, -0.01, 0.10), P(u, 1.0, 0.10), 0.07, 0.34, C['steel'], up=(1, 0, 0))
    for v in (0.10, 0.35, 0.60, 0.83):
        for u, w in zip(us[1:-1], us[2:-1]): A.poly([P(u, v - 0.012, T), P(w, v - 0.012, T), P(w, v - 0.012, T + 0.16), P(u, v - 0.012, T + 0.16)], C['steel'], (0, 0, 1)); A.poly([P(u, v + 0.012, T), P(w, v + 0.012, T), P(w, v + 0.012, T + 0.16), P(u, v + 0.012, T + 0.16)], C['steel'], (0, 0, -1)); A.poly([P(u, v - 0.012, T + 0.16), P(w, v - 0.012, T + 0.16), P(w, v + 0.012, T + 0.16), P(u, v + 0.012, T + 0.16)], C['steel'], (1, 0, 0))
    for u in (-0.36, 0.36): beam(A, P(u, 0.0, T + 0.10), P(u, 1.0, T + 0.10), 0.05, 0.14, C['steel'], up=(1, 0, 0))
    for u, w in zip(us, us[1:]): a, b = V(P(u, 1.0, 0.12)), V(P(w, 1.0, 0.12)); beam(A, a - V((0, 0, 0.09)), b - V((0, 0, 0.09)), 0.34, 0.18, C['bright'])
    for u in (-0.36, 0.36): acyl(A, (0, 0, 0), P(u, 0.10, T + 0.05), 0.035, lambda z: C['steel'], seg=8); acyl(A, (0, 0, 0), P(u * 1.6, 0.35, 0.0), 0.022, lambda z: C['galv'], seg=6)
    atorus(A, (0, 0, 0.02), (1, 0, 0), 0.10, 0.032, lambda a: C['steel'], seg=16, rseg=8); return A.done(38)

def codend():
    """the codend full of fish as it comes up the ramp: a fat bag of mesh 8 m long, its mouth at the origin, lying along -x (aft): the fish
    bulging between the meshes, the round straps that hold it, the chafer under it, the lifting becket and the cod line"""
    A = Acc('codend'); n = 18; ns = 32; R = []
    for i in range(ns + 1):
        t = i / ns; r = 0.50 + 0.78 * math.sin(math.pi * min(1.0, t * 1.12)) ** 0.7 * (1 - 0.30 * t); r = 0.20 if i == ns else r * (1 - 0.055 * (i % 4 == 0)); R.append([(-8.0 * t, r * math.cos(2 * math.pi * k / n), r + r * 0.84 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    vs = [[A.v(p) for p in q] for q in R]
    for i in range(ns):
        for k in range(n):
            j = (k + 1) % n; low = k in (11, 12, 13, 14, 15); m = C['float'] if low and i % 2 else C['net'] if (i + k) % 2 == 0 or i % 4 == 0 else C['fish']; a = R[i][k]; A.f([vs[i][k], vs[i][j], vs[i + 1][j], vs[i + 1][k]], m, (0, a[1], a[2] - 0.6))
    A.poly(list(reversed(R[-1])), C['net'], (-1, 0, 0))
    for i in range(4, ns, 4): sweep(A, [V((p[0], p[1] * 1.02, p[2] * 1.01)) for p in R[i]], 0.035, C['rope'], 6, closed=True)
    sweep(A, [(-0.2, 0.0, 1.05), (-2.0, 0.0, 2.35), (-4.0, 0.0, 2.45), (-6.2, 0.0, 1.75)], 0.04, C['rope'], 6); sweep(A, [(-8.0, 0, 0.3), (-8.35, 0.1, 0.16), (-8.7, -0.05, 0.08)], 0.035, C['orange'], 6); return A.done(48)

def netroll(W=3.8, R=1.25):
    """the trawl wound on its drum round the drum's axis (y): the netting lying in uneven folds, the headline's floats and the bobbins'
    rubber showing in it. The game draws it in as the net pays out"""
    A = Acc('netroll'); n = 28; k = 22; ys = [-W / 2 + W * i / k for i in range(k + 1)]; r = lambda i, a: R * (0.93 + 0.05 * math.sin(i * 2.4 + 1.3 * math.sin(a * 2)) + 0.025 * math.sin(a * 5 + i)) if 0 < i < k else R * 0.86; P = [[(r(i, 2 * math.pi * j / n) * math.cos(2 * math.pi * j / n), y, r(i, 2 * math.pi * j / n) * math.sin(2 * math.pi * j / n)) for j in range(n)] for i, y in enumerate(ys)]; vs = [[A.v(p) for p in q] for q in P]
    for i in range(k):
        for j in range(n): h = (j + 1) % n; a = P[i][j]; A.f([vs[i][j], vs[i][h], vs[i + 1][h], vs[i + 1][j]], C['net'] if (i * 3 + j // 5) % 7 else C['net2'], (a[0], 0, a[2]))
    for q, s in ((P[0], -1), (P[-1], 1)): A.poly(q if s < 0 else list(reversed(q)), C['net'], (0, s, 0))
    for j in range(9):
        a = 0.5 + 0.21 * j; y = -1.5 + 0.36 * j; c = V((R * 0.98 * math.cos(a), y, R * 0.98 * math.sin(a))); lathe(A, c - V((0, 0.13, 0)), (0, 1, 0), [(0.0, 0.03), (0.04, 0.10), (0.13, 0.135), (0.22, 0.10), (0.26, 0.03)], C['float'], 12, caps=False)
    for j in range(7): a = 3.3 + 0.24 * j; y = 1.4 - 0.45 * j; acyl(A, (R * 0.96 * math.cos(a), y - 0.10, R * 0.96 * math.sin(a)), (R * 0.96 * math.cos(a), y + 0.10, R * 0.96 * math.sin(a)), 0.17, lambda z: C['rubber'], seg=14)
    return A.done(45)

def trawl_parts(tg):
    return [{'name':n, 'obj':f, 'xf_p':lambda p: (-p[1], p[2], -p[0]), 'ao':True, 'show':False} for n, f in (('door', trawl_door), ('codend', codend), ('netroll', netroll))]


# ---------- under water ----------
def screw(A, H, x, z, R, blades=4, nozzle=True, stock=None, rud=None, tip='af', y=0.0, skeg=None, rw=0.34):
    """the propeller on its shaft, in a nozzle when asked, and the rudder aft of it. rud: (leading edge, trailing edge, foot, head)"""
    F.propeller(A, (x, y, z), (1, 0, 0), R, C['prop'], n=blades, hub=0.24, cpp=True, m_hub=C['prop'], m_bolt=C['steel'], m_guard=C['af'], fine=fine())
    if nozzle:
        L = R * 1.02; P = [(-0.5, 1.07, ), (-0.35, 1.075), (0.0, 1.05), (0.25, 1.06), (0.42, 1.12), (0.5, 1.20), (0.46, 1.27), (0.30, 1.30), (0.0, 1.27), (-0.3, 1.19), (-0.5, 1.10)]; n = seg(30); rings = []
        for i in range(n): t = 2 * math.pi * i / n; rings.append([V((x + q[0] * L, y + q[1] * R * math.cos(t), z + q[1] * R * math.sin(t))) for q in P])
        vs = [[A.v(p) for p in r] for r in rings]; k = len(P)
        for i in range(n):
            j = (i + 1) % n; c = V((x, y, z))
            for a in range(k): b = (a + 1) % k; f = (vs[i][a].co + vs[j][b].co) / 2; rad = V((0, f.y - y, f.z - z)); o = rad if a >= 4 else -rad; A.f([vs[i][a], vs[j][a], vs[j][b], vs[i][b]], C[tip], o)
        top = H.low(x) + 0.3
        if mid(): beam(A, (x, y, z + R * 1.24), (x, y, top), L * 0.6, 0.18, C[tip], up=(0, 1, 0))
    if rud:
        le, te, z0, z1 = rud; ch = le - te; n = 14 if fine() else 5; us = [0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]; yt = lambda u, k: 5 * 0.18 * ch * k * (0.2969 * math.sqrt(u) - 0.1260 * u - 0.3516 * u * u + 0.2843 * u ** 3 - 0.1036 * u ** 4)
        foil = lambda zz, k: [(le - ch * (1 - k) / 2 - ch * k * u, y + yt(u, k), zz) for u in us] + [(le - ch * (1 - k) / 2 - ch * k * u, y - yt(u, k), zz) for u in reversed(us[1:-1])]
        loft(A, [foil(z0, 0.94), foil(z0 + 0.12, 1.0), foil(z1, 1.0)], C[tip], cap0=True, cut=9); abox(A, te - 0.05, le + 0.05, y - ch * 0.13, y + ch * 0.13, z0 - 0.05, z0, C[tip]); xs = le - ch * 0.30; acyl(A, (xs, y, z1 - 0.1), (xs, y, H.low(xs) + 0.3), 0.17, lambda q: C[tip], seg=seg(14))

def skeg(A, H, x0, x1, z0, half, xb, zc):
    """the deadwood under the run that carries the stern tube, and the boss at its after end"""
    xs = frange(x0, x1, 0.6 if fine() else 2.0); w = lambda x: half * (1.0 if x < x1 - 3.0 else max(0.02, (x1 - x) / 3.0)); low = lambda x: z0 + max(0.0, (x0 + 1.4 - x)) * 0.9 + max(0.0, H.low(x) - z0) * ss(x1 - 5, x1, x)
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]): quad(A, [(a, sg * w(a), low(a)), (b, sg * w(b), low(b)), (b, sg * w(b) * 1.3, H.low(b) + 0.25), (a, sg * w(a) * 1.3, H.low(a) + 0.25)], C['af'], (0, sg, 0), foot=False)
    for a, b in zip(xs, xs[1:]): A.poly([(a, -w(a), low(a)), (b, -w(b), low(b)), (b, w(b), low(b)), (a, w(a), low(a))], C['af'], (0, 0, -1))
    A.poly([(x0, -w(x0), low(x0)), (x0, w(x0), low(x0)), (x0, w(x0) * 1.3, H.low(x0) + 0.25), (x0, -w(x0) * 1.3, H.low(x0) + 0.25)], C['af'], (-1, 0, 0)); lathe(A, (xb, 0, zc), (1, 0, 0), [(0.0, 0.30), (0.05, 0.36), (1.6, 0.46), (2.6, 0.30)], C['af'], seg(16))

def bilge_keel(A, H, x0, x1, z, w=0.35):
    for sg in (1, -1):
        P = [H.surf(x, z, sg) for x in frange(x0, x1, 0.8 if fine() else 3.0)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            f = lambda k: w * min(1.0, (k + 0.02) / 2, (len(P) - 1 - k + 0.02) / 2); n = (a[1] + V((0, 0, -0.5))).normalized(); q = [a[0] - n * 0.02, b[0] - n * 0.02, b[0] + n * f(i + 1), a[0] + n * f(i)]
            A.poly(q, C['af'], (0, sg, 0.4)); A.poly(q, C['af'], (0, -sg, -0.4))

def tunnel(A, H, xc, zc, r):
    """a thruster tunnel's two mouths laid on the hull: the dark opening, its rim and the bars"""
    for sg in (1, -1):
        on = lambda x, z, o: H.at(x, z, sg, o); n = seg(28); R = [(xc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for a, b in zip(R, R[1:] + R[:1]):
            for i in range(2):
                q = [on(xc + (p[0] - xc) * g, zc + (p[1] - zc) * g, 0.008) for p, g in ((a, i / 2), (b, i / 2), (b, (i + 1) / 2), (a, (i + 1) / 2))]; A.poly(q if i else [q[0], q[2], q[3]], C['black'], (0, sg, 0))
        if not mid(): continue
        sweep(A, [on(p[0], p[1], 0.012) for p in R], 0.045, C['af'], 6, closed=True)
        if fine():
            for i in range(1, 6): d = -r + 2 * r * i / 6; h = math.sqrt(r * r - d * d); sweep(A, [on(xc + d, zc - h + 2 * h * k / 6, 0.03) for k in range(7)], 0.02, C['af'], 5)

def marks(A, H, xb, xs, z0, z1, thr=(), bulb=None, zm=None):
    """the marks on the hull: the draft scales forward (xb(z)) and aft (xs), the thrusters' and the bulb's symbols"""
    if not fine(): return
    for sg in (1, -1):
        g = lambda x: (lambda z: (lambda p, n, t: (p, n, -sg * t))(*H.surf(x(z) if callable(x) else x, z, sg, off=0.008))); F.draft_scale(A, g(xb), z0, z1, C['mark'], h=0.14); F.draft_scale(A, g(xs), z0, z1, C['mark'], h=0.14)
        for x in thr: p, n, t = H.surf(x, zm, sg, off=0.008); F.thruster_symbol(A, p, n, (0, 0, 1), 0.34, C['mark'])
        if bulb: p, n, t = H.surf(bulb, zm, sg, off=0.008); F.bulb_symbol(A, p, n, (0, 0, 1), 0.6, C['mark'], fwd=sg)

def seams(A, H, xs, z0, z1, zl, keep=lambda x, z, sg: True, m='hull'):
    """the plating's weld seams: butts at xs from z0 to z1(x), long seams at the heights zl [(z(x), x0, x1)]"""
    if not fine(): return
    for sg in (1, -1):
        nf = lambda q: H.surf(q.x, q.z, sg)[1]
        def run(P):
            cur = []
            for p in P + [None]:
                if p is not None and keep(p[0], p[1], sg): cur.append(H.at(p[0], p[1], sg)); continue
                if len(cur) > 1: F.seam(A, cur, nf, C[m], w=0.028, h=0.006)
                cur = []
        for x in xs: run([(x, lerp(z0, z1(x), k / 12)) for k in range(13)])
        for f, a, b in zl: run([(x, f(x)) for x in frange(a, b, 0.7)])


# ---------- small things on deck ----------
def vent(A, x, y, z, h=0.9, r=0.11, m='white', goose=False, aft=True):
    """a ventilator: a mushroom head on its trunk, or a gooseneck"""
    if not mid(): return
    if goose: s = -1 if aft else 1; sweep(A, bend([(x, y, z), (x, y, z + h), (x + s * r * 3.0, y, z + h), (x + s * r * 3.0, y, z + h - 0.35)], r * 1.5, 6 if fine() else 2), r, C[m], seg(12))
    else: acyl(A, (x, y, z), (x, y, z + h), r, lambda q: C[m], seg=seg(12)); lathe(A, (x, y, z + h - 0.06), (0, 0, 1), [(0.0, r * 1.1), (0.0, r * 1.9), (0.10, r * 1.9), (0.18, r * 1.2), (0.21, 0.02)], C[m], seg(14), caps=False)
def small_hatch(A, x, y, z, w=0.75, h=0.45, m='white'):
    """an escape hatch: its coaming, the lid with a handwheel"""
    if not mid(): return
    prism(A, rplan(x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0.16), z, z + h, C[m]); prism(A, rplan(x - w / 2 - 0.05, x + w / 2 + 0.05, y - w / 2 - 0.05, y + w / 2 + 0.05, 0.18), z + h, z + h + 0.07, C[m], top=C[m])
    if fine(): atorus(A, (x, y, z + h + 0.16), (0, 0, 1), 0.13, 0.014, lambda a: C['red'], seg=16, rseg=6); acyl(A, (x, y, z + h + 0.07), (x, y, z + h + 0.16), 0.02, lambda q: C['steel'], seg=6)
def flush_hatch(A, x0, x1, y0, y1, z, m='deck', h=0.035):
    """a flush deck hatch over a tank: a frame ring let into the deck, the lid and its bolts"""
    if not mid(): return
    prism(A, rplan(x0, x1, y0, y1, 0.12), z, z + h * 0.6, C['galv'], top=C['galv'], foot=False); prism(A, rplan(x0 + 0.07, x1 - 0.07, y0 + 0.07, y1 - 0.07, 0.09), z, z + h, C[m], top=C[m], foot=False)
def locker(A, x0, x1, y0, y1, z, h, m='white'):
    """a steel locker with a lid"""
    if mid(): prism(A, rplan(x0, x1, y0, y1, 0.04), z + 0.06, z + h, C[m]); prism(A, rplan(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, 0.05), z + h, z + h + 0.05, C[m], top=C[m], foot=False); abox(A, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, z, z + 0.06, C['dark'])
def coil(A, x, y, z, R=0.42, r=0.035, turns=4, m='rope'):
    """a coil of mooring rope flaked on deck"""
    if not fine(): return
    P = []
    for k in range(turns * 14 + 1): t = 2 * math.pi * k / 14; q = R - 0.10 * (k / (turns * 14)) + 0.02 * math.sin(k * 2.1); P.append((x + q * math.cos(t), y + q * math.sin(t), z + r + 0.055 * (k // 14) + 0.055 * (k % 14) / 14))
    sweep(A, P, r, C[m], 5)
def hawser_reel(A, x, y, z, R=0.55, W=0.9, m='rope'):
    """a mooring rope on its reel stand"""
    drum(A, (x, y, z + R + 0.12), R, W, 0.16, foot=z, m='galv', wound=m, fill=0.72, motor=1, brake=False, ribs=6, pitch=0.09)


# ---------- wear, frame, export ----------
def hull_wear(WL, boot, streaks=(), scuff=(0.4, 2.2)):
    """the hull as she looks after some seasons: dull over the boot top, scuffed at quay height, rust weeping under the openings (streaks:
    (x, side, height, strength)), the bottom paint faded in patches with growth at the waterline"""
    def f(p, m, n):
        x, y, z = p; s = 1 if y > 0 else -1; nm = m.name
        if nm in ('hull', 'stripe', 'white'):
            g = 0.975 + 0.05 * n3(x * 0.55, z * 1.3, s * 2.0) + 0.02 * n3(x * 2.7, z * 3.1, s); g *= 1 - 0.10 * ss(boot + 0.35, boot, z); g *= 1 - 0.07 * ss(0.15, 0.6, n3(x * 0.9, z * 2.2, s * 3.3)) * ss(WL + scuff[1] + 0.5, WL + scuff[1], z) * ss(WL + scuff[0] - 0.3, WL + scuff[0], z); c = [g, g, g]
            for xo, so, zo, k in streaks:
                if so != s or z > zo: continue
                e = k * ss(0.05 + (zo - z) * 0.05, 0.0, abs(x - xo - 0.05 * n3(z * 1.5, xo))) * ss(zo - 3.2, zo - 0.1, z)
                if e > 0.004: base = m['rgb']; c = [c[i] * (1 - e) + e * (0.42, 0.24, 0.14)[i] / max(base[i], 0.03) * 0.9 for i in range(3)]
            return c
        if nm == 'af': v = 0.88 + 0.16 * n3(x * 0.8, z * 1.6, y); g = ss(WL - 0.5, WL, z) * (0.4 + 0.6 * ss(-0.3, 0.4, n3(x * 1.1, s * 1.3, 4.1))); return [v * (1 - 0.28 * g), v * (1 + 0.12 * g), v * (1 - 0.18 * g)]
        return None
    return f
def deck_wear(o, spots=()):
    """the decks worn where the work is (spots: (x, y, radius)), otherwise a little uneven"""
    def f(p, m, n):
        if m.name not in ('deck', 'work', 'wood'): return None
        v = 0.95 + 0.10 * n3(p.x * 0.9, p.y * 0.9, 1.0) + 0.04 * n3(p.x * 3.0, p.y * 3.0, 5.0)
        for x, y, r in spots: v *= 1 - 0.16 * ss(r, 0.0, math.hypot(p.x - x, p.y - y))
        return [v * 1.01, v, v * 0.985]
    return tint(o, f)

def frame(WL, XM): return (lambda p: (-p[1], p[2] - WL, -(p[0] - XM))), (lambda n: (-n[1], n[2], -n[0]))
def strip(G, H, sg, xa, xb, z0, z1, off=0.03):
    """a strip on the side for the name: two rows of 13 points, left to right seen from outside"""
    xs = [xb - (xb - xa) * k / 12 for k in range(13)] if sg > 0 else [xa + (xb - xa) * k / 12 for k in range(13)]; f, g = (z0, z1) if callable(z0) else ((lambda x: z0), (lambda x: z1))
    return [[G(*H.at(x, f(x), sg, off)) for x in xs], [G(*H.at(x, g(x), sg, off)) for x in xs]]
def across(G, x, ya, yb, z0, z1): ys = [ya + (yb - ya) * k / 12 for k in range(13)]; return [[G(x, y, z0) for y in ys], [G(x, y, z1) for y in ys]]

MIN_TRIS = 119588       # what the 38 m seiner had to begin with: no boat of the ocean fleet has fewer near by (Jonas 24.12.2026)
def views(m):
    """the cameras the ocean boats are judged from, besides the planliste's: both quarters, the drone and from ahead and astern"""
    x = (m.XA + m.XF) / 2; L = m.XF - m.XA; z = m.WL + 0.105 * L; c = lambda a, d, h: (x + d * L * math.cos(math.radians(a)), d * L * math.sin(math.radians(a)), m.WL + h * L)
    return [('v1', c(-38, 2.2, 0.16), (x, 0, z), 72, True, False), ('v2', c(142, 2.2, 0.22), (x, 0, z), 72, True, False), ('v3', c(-142, 2.0, 0.55), (x, 0, z), 66, True, False), ('v4', c(38, 2.0, 0.55), (x, 0, z), 66, True, False), ('v5', c(-8, 2.2, 0.12), (x, 0, z), 90, True, False), ('v6', c(-90, 2.2, 0.10), (x, 0, z), 66, True, False), ('t1', (m.XA + 0.27 * L, -6.0, m.WL + 60), (m.XA + 0.27 * L, 0, m.WL + 6), ('o', 0.56 * L), False, False), ('t2', (m.XA + 0.73 * L, -6.0, m.WL + 60), (m.XA + 0.73 * L, 0, m.WL + 6), ('o', 0.56 * L), False, False), ('vn', c(-38, 2.2, 0.16), (x, 0, z), 72, True, True)]

def clash(m, ob='BOAT0', more=()):
    """what stands in the way of what the game puts aboard and of the crew: the model's plates against a box round the rescue boat, the
    rafts, the lifebuoys, the space in front of each door, each crew place and both ends of each stair. Prints what it finds"""
    from mathutils.bvhtree import BVHTree
    A = m.anchors(); me = bpy.data.objects[ob].data; T = BVHTree.FromPolygons([m.to_game(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]); mats = [q.name for q in me.materials]; bad = 0
    def test(name, at, ry, lo, hi):
        nonlocal bad
        c, s_ = math.cos(ry), math.sin(ry); V8 = [(at[0] + x * c + z * s_, at[1] + y, at[2] - x * s_ + z * c) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; F_ = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        hit = {i for i, _ in T.overlap(BVHTree.FromPolygons(V8, F_))}; mid_ = [(lo[k] + hi[k]) / 2 for k in range(3)]
        for v in me.vertices:
            g = m.to_game(v.co); dx, dz = g[0] - at[0], g[2] - at[2]
            if abs(dx) > 4 or abs(dz) > 4: continue
            x, z = dx * c - dz * s_, dx * s_ + dz * c
            if lo[0] < x < hi[0] and lo[1] < g[1] - at[1] < hi[1] and lo[2] < z < hi[2]: hit.add(-1 - v.index)
        if hit:
            bad += 1; w = {}
            for i in hit:
                if i >= 0: k = mats[me.polygons[i].material_index]; w[k] = w.get(k, 0) + 1
            q = [me.polygons[i].center for i in hit if i >= 0][:400]; b = [(round(min(p[k] for p in q), 1), round(max(p[k] for p in q), 1)) for k in range(3)] if q else ''
            print('KLASJ %s: %d flater, %s, skriptets x y z %s' % (name, len(hit), dict(sorted(w.items(), key=lambda t: -t[1])[:4]), b))
    kit = A.get('kit', {}); hy = lambda n: math.atan2(n[0], n[2])
    if kit.get('mob'): q = kit['mob']; test('mannskapsbåten', q, q[3], (-1.08, 0.10, -2.65), (1.08, 2.1, 2.65))
    for i, q in enumerate(kit.get('raft', [])): test('flåte %d' % i, q, q[3] if len(q) > 3 else 0, (-0.85, 0.06, -0.42), (0.85, 0.95, 0.42))
    for i, q in enumerate(kit.get('buoys', [])): test('livbøye %d' % i, q, q[3], (-0.34, -0.34, 0.05), (0.34, 0.34, 0.15))
    for i, d in enumerate(A.get('doors', [])): n = [a - b for a, b in zip(d['at'], d['in'])]; test('døra %d (%s)' % (i, d['to']), d['at'], hy(n), (-0.34, 0.24, 0.40 if d['to'] == 'helm' else 0.16), (0.34, 1.85, 0.66))
    for i, q in enumerate(A.get('crewSpots', [])): test('arbeidsplass %d' % i, q, 0, (-0.25, 0.12, -0.25), (0.25, 1.85, 0.25))
    for i, q in enumerate(A.get('stairs', [])):
        for e in ('from', 'to'): test('trapp %d %s' % (i, e), q[e], 0, (-0.22, 0.12, -0.22), (0.22, 1.85, 0.22))
    for nm, at, ry, lo, hi in more: test(nm, at, ry, lo, hi)
    print('klasjsjekken: %s' % ('ingenting i veien' if not bad else '%d i veien' % bad)); return bad

def report(out):
    for s, ok in out: print(('OK   ' if ok else 'FEIL ') + s)
    return all(o for _, o in out)

def calm_shade(o, big=0.30, side=0.04, off=0.10, dist=0.9, rays=48, inset=0.02):
    """the baked shade of the large faces, taken again from off metres over the plate and used where it is lighter. The shade is baked per
    corner (bpyutil.bake_ao): a weld rim or a seam a centimetre proud covered the plate's corners beside it, and the plate's long triangles
    drew that dark a metre out over the side, as black spikes round the windows and over the hatch (seen in the game from 18 m,
    24.12.2026). What is really in the lee (a corner between a deck and a wall, a side under a deck) is as dark from 10 cm out.
    big: the longest edge of a face that counts as large; side: the same for one that looks freely out from the ship (the side, the walls),
    whose small plates round an opening or under the rail's foot showed as dark patches too; inset: how far in on its face a corner is taken
    (kyst21, 29.12.2026: at 2 cm the corners of the deckhouse's after wall lay in the side's 12 mm plate, and were black beside light ones)"""
    from mathutils.bvhtree import BVHTree
    me = o.data; M = o.matrix_world; P = [M @ v.co for v in me.vertices]; R = M.to_3x3(); T = BVHTree.FromPolygons(P, [tuple(f.vertices) for f in me.polygons]); lay = me.color_attributes['AO'].data
    D = [(math.sqrt((k + 0.5) / rays), 2.399963 * k) for k in range(rays)]; D = [(r * math.cos(t), r * math.sin(t), math.sqrt(1 - r * r)) for r, t in D]     # (spread as the light falls: even over the disc under the half sphere)
    seen = {}; n = 0
    for f in me.polygons:
        vs = list(f.vertices); k = len(vs)
        e = max((P[vs[i]] - P[vs[i - 1]]).length for i in range(k)); nn = (R @ f.normal).normalized()
        if e < side or min(lay[li].color[0] for li in f.loop_indices) > 0.97: continue
        if e < big and (abs(nn.z) > 0.8 or T.ray_cast(sum((P[v] for v in vs), nn * 0) / k + nn * 0.02, nn, 6.0)[0] is not None): continue
        u = nn.orthogonal().normalized(); w = nn.cross(u)
        for i, li in enumerate(f.loop_indices):
            old = lay[li].color[0]
            if old > 0.97: continue
            key = (vs[i], round(nn.x, 1), round(nn.y, 1), round(nn.z, 1)); a = seen.get(key)
            if a is None:
                q = P[vs[i]]; inn = (P[vs[i - 1]] + P[vs[(i + 1) % k]]) / 2 - q; q = q + nn * off + (inn.normalized() * inset if inn.length > 1e-6 else inn)
                a = seen[key] = sum(1 for x, y, z in D if T.ray_cast(q, u * x + w * y + nn * z, dist)[0] is None) / rays
            if a > old: lay[li].color = (a, a, a, 1.0); n += 1
    print('skyggen lettet i %d hjørner av de store flatene' % n)

def lifesaving(mod):
    """the rafts, the lifebuoys and the rescue boat with her davit, simple, at the places the game puts the real ones aboard your own boat
    (kit in anchors()), for another's ship near by: her cradles stood empty, and the real ones are 39 000-87 000 triangles, more than the
    ship herself at that distance. A part of its own (lsa), which vessel3d.js npcModel puts on the middle model of another's ship: the
    middle model is also the deck the crew walk (deckMap), and there a raft's or a boat's roof became a floor and the bow lines were made
    fast on the bridge deck (the review of 24.12.2026)"""
    K = mod.anchors().get('kit', {}); A = Acc('lifesaving'); O = C['orange']; W = C['white']
    def place(q):
        c, s_ = math.cos(q[3] if len(q) > 3 else 0), math.sin(q[3] if len(q) > 3 else 0)
        return lambda x, y, z: V((mod.XM - (q[2] - x * s_ + z * c), -(q[0] + x * c + z * s_), q[1] + y + mod.WL))
    for q in K.get('raft', []): P = place(q); lathe(A, P(-0.64, 0.395, 0), P(1, 0, 0) - P(0, 0, 0), [(0.0, 0.30), (1.28, 0.30)], W, 8)
    for q in K.get('buoys', []):
        P = place(q); r = [[P(m * math.sin(k * math.pi / 3), m * math.cos(k * math.pi / 3), 0.12) for k in range(6)] for m in (0.31, 0.19)]; o = P(0, 0, 1) - P(0, 0, 0)
        for k in range(6): A.poly([r[0][k - 1], r[0][k], r[1][k], r[1][k - 1]], O, o)
    if K.get('mob'):
        q = K['mob']; P = place(q); t = q[4] if len(q) > 4 else 1; dz = 0.4 + (q[5] if len(q) > 5 else 0); R = []
        for z, w, k in ((-2.45, 0.10, 1.0), (-1.45, 0.80, 0.62), (1.95, 0.80, 0.55)): R.append([P(0, k, z), P(w * 0.8, k + 0.25, z), P(w, 1.38, z), P(0, 1.95 if w > 0.5 else 1.5, z), P(-w, 1.38, z), P(-w * 0.8, k + 0.25, z)])
        mid_ = P(0, 1.1, 0)
        for a, b in zip(R, R[1:]):
            for k in range(6): f = [a[k - 1], a[k], b[k], b[k - 1]]; A.poly(f, O, sum(f, V((0, 0, 0))) / 4 - mid_)
        A.poly(R[-1], O, R[-1][0] - R[0][0])
        beam(A, P(1.75 * t, 0, dz), P(1.75 * t, 3.3, dz), 0.24, 0.24, W, up=(1, 0, 0)); beam(A, P(1.75 * t, 3.4, dz), P(0, 3.45, 0), 0.18, 0.22, W)
    return [A.done(35)]

def run(mod, name, typ, title, L, B, T, side, parts=None, shots=(), prefix=None):
    """the command line every ocean boat's script shares: check | fast | dry | export (without export nothing is written to src/data)"""
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True); a = sys.argv[1:]
    if 'check' in a: reset(); mod.colours(); sys.exit(0 if mod.check() else 1)
    reset(); mod.colours(); LV[0] = 2; o, g = mod.build(True); join(o, 'BOAT0'); join(g, 'GLASS0'); nt = sum(len(f.vertices) - 2 for n_ in ('BOAT0', 'GLASS0') for f in bpy.data.objects[n_].data.polygons); print('near %d triangles (at least %d): %s' % (nt, MIN_TRIS, 'OK' if nt >= MIN_TRIS else 'FEIL'))
    clash(mod)
    if 'export' in a and nt < MIN_TRIS: sys.exit('for få trekanter: modellen eksporteres ikke')
    if 'fast' not in a: beauty(out, prefix or name, mod.WL, list(shots))
    if 'export' not in a and 'dry' not in a: return
    def middle():
        LV[0] = 1; s, gl = mod.build(True); LV[0] = 2
        for q in gl: bpy.data.objects.remove(q, do_unlink=True)
        return s
    tg, tn = mod.to_game, mod.to_game_n; ex = {'frame':'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type':typ, 'name':title, 'len':L, 'beam':B, 'draft':T, 'anchors':mod.anchors()}; d = os.path.join(root, 'src', 'data')
    export_boat(mod.build, tg, tn, out, name + '.glb', os.path.join(d, 'boat-%s.b64' % name), ex, side=(os.path.join(d, 'boat-%s-side.b64' % name), *side), dry='export' not in a, more=(parts() if parts else []) + [{'name':'lsa', 'obj':lambda: join([q for q in lifesaving(mod) if q], 'LSA'), 'ao':True}], mid=middle, shade_fix=calm_shade)
