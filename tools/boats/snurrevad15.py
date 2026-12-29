"""The Danish seiner built for it (snurrevad15, steg 285a, 23.12.2026; docs/planer/snurrevad.md, docs/skipsmodeller/snurrevad15-grunnlag.md):
a 14.99 m steel boat with the seine net's drum on the gallows aft, the two rope drums on the foredeck before the wheelhouse, and a low
working deck between them under the open sky.

Drawn after what photographs of real 14.99 m boats of the last ten years show (the grunnlag, kap. 1; no picture is in the repository, and
no name or mark is in the model). The drums, the gallows and the stern roller are the boat's own (Jonas 23.12.2026: «Ja, fast på båten»);
the net and the ropes are gear, and nothing that can be bought is modelled in, only its place: no jigging machines (their mounting plates
on the port rail), no bleeding tub, no rafts, no ring buoys, no radar, no crane.

The hull is ONE surface (hullkit.shell). The three drums are parts of their own in the GLB ('drum', 'ropep', 'ropes'), each round its own
axle at the origin, so they can turn (steg 281); until then the game sets them in place (vessel3d.js glbModel, anchors drum and ropes).

    python3.11 tools/boats/snurrevad15.py [fast] [dry] | check      (as garnsjark.py)

Frame: x forward from the transom, y to port, z up from the keel's underside."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import bpyutil
from bpyutil import *
import fittings as F
import nameplaces
import hullkit as K
from havkit import calm_shade
from hullkit import rr, circle, lerp, rbox, sweep, lathe, bend, ss

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 14.99; BEAM = 6.55; DRAFT = 3.0; DISP = 102.0               # VESSELS.snurrevad15
AFT, FWD = 0.044, 0.019          # what is fixed outside the hull and is a part of the largest length: the fender and the stern roller, the stem bar (check)
W = 3.00; WL = W; WLE = W; XA = 0.0; XF = 14.50; XM = 7.50; HB = BEAM / 2      # XF the stem at the knuckle
ZD = W + 0.85                                                   # the working deck
XD0, XB, XO, XFD, CAP = 0.16, 7.90, 7.00, 14.10, 0.10           # the transom's thickness, the bulkhead under the foredeck, the after edge of the foredeck's overhang
X_KA = 2.00                                                     # the keel's after edge, the propeller's well abaft it
Z_AF = W + 0.05; Z_BT = W + 0.17; ZWK = W + 0.10

# ---------- the lines ----------
ZSF = K.smooth([(6.9, W + 3.28), (8.5, W + 3.30), (11.0, W + 3.42), (12.5, W + 3.58), (13.8, W + 3.82), (XF, W + 3.95)])
SW0, SW1 = 5.72, 6.98                                           # the sheer sweeps up from the working deck's bulwark to the foredeck
def zs(x): return lerp(W + 1.90, ZSF(x), ss(SW0, SW1, x))
zkn = K.smooth([(0, W + 1.17), (3.0, W + 1.20), (6.0, W + 1.36), (8.5, W + 1.62), (11.0, W + 1.98), (12.8, W + 2.32), (XF, W + 2.65)])      # the knuckle: the fender lies on it, the white side over it
ykn = K.smooth([(0, 2.30), (0.03, 2.45), (0.10, 2.60), (0.25, 2.76), (0.5, 2.88), (1.0, 3.00), (2.0, 3.12), (3.5, 3.205), (5.5, 3.235), (8.5, 3.225), (10.0, 3.13), (11.2, 2.93), (12.2, 2.58), (13.0, 2.12), (13.7, 1.52), (14.2, 0.86), (14.4, 0.42), (XF, 0.0)])
YW = K.smooth([(0, 2.05), (0.1, 2.20), (0.5, 2.42), (1.5, 2.68), (3.0, 2.86), (5.5, 2.94), (8.0, 2.92), (9.5, 2.76), (10.5, 2.48), (11.5, 2.02), (12.3, 1.50), (13.0, 0.92), (13.4, 0.50), (13.65, 0.20), (13.85, 0.05), (XF, 0.0)])
KB = K.smooth([(X_KA, 0.0), (9.5, 0.03), (11.0, 0.25), (12.0, 0.66), (12.75, 1.25), (13.25, 1.95), (13.62, 2.78), (13.9, 3.55), (14.2, 4.55), (XF, W + 2.645)])
ZB = K.smooth([(0, 2.65), (1.0, 2.35), (2.0, 1.95), (3.0, 1.45), (4.5, 0.85), (6.0, 0.62), (8.0, 0.55), (10.0, 0.60), (11.5, 0.80), (12.4, 1.20), (13.0, 1.75), (13.4, 2.35), (13.7, 3.00), (13.95, 3.70), (14.2, 4.552), (XF, W + 2.647)])
ZF_ = K.smooth([(XB, W + 3.00), (10.0, W + 3.00), (12.0, W + 3.12), (XFD, W + 3.32)])
def zb(x): return ZB(x)
def kb(x): return min(zb(x), KB(x)) if x >= X_KA else zb(x)
def wk(x): return min(0.11, 0.03 + 0.08 * min(1.0, (XF - x) / 1.6), 0.04 + 0.07 * max(0.0, min(1.0, (x - X_KA + 0.03) / 0.9)), 0.6 * ykn(x))
def yw(x): return max(wk(x), min(YW(x), ykn(x)))
def ysh(x): return max(0.0, ykn(x) + lerp(-0.03, 0.17 * min(1.0, ykn(x) / 0.8), ss(8.5, 12.0, x)))
def xof(p, z): return p + 0.325 * max(0.0, z - zkn(p)) * ss(9.5, XF, p)      # the stem carries its rake up through the white side
def side_y(x, z):
    """the outside's half-breadth over the waterline: nearly upright amidships, flared toward the bow; plumb over the knuckle"""
    k = zkn(x); s = zs(x)
    if z >= k: return lerp(ykn(x), ysh(x), min(1.0, (z - k) / max(1e-6, s - k)))
    zw = max(ZWK, zb(x)); u = max(0.0, min(1.0, (z - zw) / max(1e-6, k - zw))); return yw(x) + (ykn(x) - yw(x)) * u ** lerp(0.80, 1.40, ss(7.0, 12.0, x))
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]: t and b the hull, w the white side over the knuckle"""
    k, b, w, yb = kb(x), zb(x), wk(x), yw(x); s, kn = zs(x), zkn(x); zw = max(ZWK, b); P = [(0.0, k, 'b'), (w, k, 'b')]; n = 11 if fine else 3
    c = [(w, b), (w + (yb - w) * 0.52, b + 0.07 * (zw - b)), (yb - 0.05 * (yb - w), b + 0.40 * (zw - b)), (yb, zw)]
    for i in range(n + 1): t = i / n; f = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]; P.append((sum(f[q] * c[q][0] for q in range(4)), sum(f[q] * c[q][1] for q in range(4)), 'b'))
    P[-1] = P[-1][:2] + ('t',); m = 7 if fine else 2
    for i in range(1, m + 1): zz = lerp(zw, kn, i / m); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('w',)
    for i in range(1, (5 if fine else 2) + 1): zz = lerp(kn, s - 0.006, i / (5 if fine else 2)); P.append((side_y(x, zz), zz, 'w'))
    return P
def y_out(x, z):
    """the outside's half-breadth at any height (under the water too)"""
    if z >= ZWK: return side_y(x, z)
    P = section(x)
    for a, b in zip(P[2:], P[3:]):
        if a[1] <= z <= b[1] and b[1] > a[1]: return lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1]))
    return P[2][0]
def ZF(x): return ZF_(max(XB, min(x, XFD)))
def z_deck(x): return ZD if x < XB else ZF(x)
def ybw(x, zd=None): return side_y(x, z_deck(x) if zd is None else zd) - 0.095
def camber(x, y): return 0.05 * (1 - min(1.0, (y / 3.1) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def fd(x, y=0.0): return ZF(x) + camber(x, y)                   # the foredeck's top (its overhang aft too)
def capz(x): return zs(x) + 0.010
def cap_y(x): return ysh(x) - CAP * 0.52
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s - 0.006), (y - min(0.013, y * 0.2), s + 0.010), (y - c, s + 0.010), (y * 0.66, s + 0.010), (y * 0.33, s + 0.010), (0.0, s + 0.010)]
def yin(x, z):
    """the bulwark's inside at height z"""
    zd = z_deck(x); yi = ysh(x) - CAP; return lerp(min(ybw(x), yi - 0.004), yi, max(0.0, min(1.0, (z - zd - 0.045) / max(0.05, zs(x) - zd - 0.045))))
def at_x(X, z, f):
    """f(p) at the station whose point at height z stands at X along the boat (the stations lean forward at the bow, xof)"""
    lo, hi = X - 1.2, X
    for _ in range(40):
        m = (lo + hi) / 2
        if xof(m, z) < X: lo = m
        else: hi = m
    return f(lo)
def deckp(zf, fine=True):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); yi = y - CAP; b = min(ybw(x, zd), yi - 0.004)
        if not fine: return [(y, s - 0.006), (yi, s + 0.004), (b, zd + camber(x, b)), (0.0, zd + camber(x, 0.0))]
        return [(y, s - 0.006), (y - 0.013, s + 0.010), (yi + 0.012, s + 0.010), (yi, s - 0.002)] + [(lerp(yi, b, t), lerp(s, zd, t)) for t in (0.25, 0.5, 0.75)] + [(b, zd + 0.045), (b - 0.014, zd + 0.014 + camber(x, b)), (b - 0.05, zd + camber(x, b))] + [((b - 0.05) * t, zd + camber(x, (b - 0.05) * t)) for t in (0.86, 0.72, 0.58, 0.44, 0.30, 0.15, 0.0)]
    return f

C = {}
def colours():
    """a deep navy hull with a high white side over the fender, a white house under a navy visor, a red-oxide deck, red antifouling, bright
    stainless drums with red hydraulic motors (paint zones: 1 the hull, 2 the visor, 3 the white side and the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.40, 0.085, 0.06), 0.12); w('boot', (0.88, 0.88, 0.85), 0.4); w('hull', (0.045, 0.085, 0.185), 0.62, 1); w('strake', (0.90, 0.905, 0.89), 0.5, 3); w('stripe', (0.90, 0.905, 0.89), 0.5)
    w('house', (0.90, 0.905, 0.89), 0.5, 3); w('visor', (0.045, 0.085, 0.185), 0.55, 2); w('roof', (0.80, 0.81, 0.80), 0.35, 3); w('mast', (0.90, 0.905, 0.89), 0.5, 3); w('inner', (0.84, 0.85, 0.84), 0.32); w('cap', (0.86, 0.87, 0.86), 0.4)
    w('deck', (0.40, 0.155, 0.115), 0.18, 4); w('nonslip', (0.335, 0.13, 0.10), 0.07, 4); w('tread', (0.26, 0.28, 0.29), 0.12); w('mat', (0.075, 0.08, 0.085), 0.10); w('lin', (0.66, 0.60, 0.50), 0.35); w('wood', (0.50, 0.31, 0.16), 0.35)
    w('steel', (0.74, 0.76, 0.78), 0.8, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.68, 0.70, 0.72), 0.55, 0, 0.7); w('galv', (0.56, 0.58, 0.60), 0.4, 0, 0.6)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.045, 0.045, 0.05), 0.25); w('gasket', (0.03, 0.03, 0.035), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5)
    w('cush', (0.13, 0.14, 0.16), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.86, 0.86, 0.83), 0.35); w('plot', (0.10, 0.36, 0.42), 0.8, emit=0.25)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.10, 0.30, 0.42), 0.4); w('rope', (0.10, 0.12, 0.13), 0.12); w('rope2', (0.72, 0.66, 0.50), 0.10)
    w('orange', (0.93, 0.36, 0.05), 0.4); w('red', (0.70, 0.075, 0.055), 0.5); w('pvc', (0.30, 0.52, 0.33), 0.35); w('crate', (0.10, 0.30, 0.52), 0.4); w('tag', (0.93, 0.80, 0.12), 0.4); w('wire', (0.30, 0.31, 0.32), 0.5)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['house']

# ---------- the hull ----------
MARKS = [(9.3, 1, W + 0.32, 0.18), (3.05, -1, W + 0.30, 0.20), (6.4, 1, W + 0.30, 0.16), (3.30, -1, W + 0.30, 0.12), (7.7, -1, W + 0.34, 0.16)]
FREE = [(1.86, 0.52), (3.16, 0.52), (4.46, 0.52), (5.62, 0.46)]; ZFR, HFR = ZD + 0.105, 0.15        # the freeing ports along the working deck
NOTCH = (1.62, ZD + 0.52); HAWSE = (13.62, W + 3.02)             # the stern's opening for the net and the ropes (half breadth, sill); the fairleads in the bows
HOLD = (4.50, 5.80, -0.65, 0.65); HC = 5.15
PORTS = (8.75, 9.65, 10.55); ZPO = lambda x: zkn(x) + 0.80       # the cabins' portholes in the white side
BIN = (2.55, 4.21, -2.80, -0.92, 0.86)                          # the catch bin to starboard before the gallows: x0, x1, y0, y1, the walls' height
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, hull=('hull', 'strake'), marks=MARKS, rust=[x + l / 2 for x, l in FREE], work=[(4.95, -1.4, 0.9), (6.2, -1.8, 0.8), (3.4, 0.2, 0.9), (1.6, 0, 1.3), (6.0, 2.5, 0.7), (3.3, 2.4, 0.7), (7.7, 2.5, 0.8)], grime=0.16)

def stations(fine):
    sp = [XA, XD0, X_KA - 0.02, X_KA, XB, XFD, XF]
    if not fine: return sorted(sp + [0.05, 0.36, 1.0, 4.2, 5.7, 6.1, 6.6, 7.0, 9.6, 11.4, 12.6, 13.5, 14.38])
    sp += [0.010, 0.028, 0.055, 0.09, 0.125, 0.20, 0.25, 0.31, 0.38, 0.46, 0.55, 0.66, 0.80] + [SW0 + (SW1 - SW0) * k / 14 for k in range(15)] + [14.18, 14.25, 14.31, 14.36, 14.41, 14.45, 14.48]
    xs = [0.98 + 0.19 * i for i in range(69)]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.06 for s in sp)] + sp})
def hull_shell(M, fine=True):
    mats = {'t': C['hull'], 'b': C['hull'], 'w': C['strake']}; cp = [C['cap']] * 3; ins = cp + [C['inner']] * 6 + [C['deck']] * 7
    if not fine: q = [C['cap'], C['inner'], C['deck']]; K.shell(M, stations(False), lambda x: section(x, False), [(XA, XD0, lambda x: [flat(x)[0], (ysh(x) - CAP, zs(x) + 0.004), (0.0, zs(x) + 0.010)], [C['cap']] * 2, C['inner']), (XD0, XB, deckp(lambda x: ZD, False), q, C['inner']), (XB, XFD, deckp(ZF, False), q, C['inner']), (XFD, XF, lambda x: [flat(x)[0], (0.0, zs(x) + 0.010)], [C['cap']])], xof, mats, {'w': 3}); return
    zones = [(XA, XD0, flat, cp + [C['cap']] * 2, C['inner']), (XD0, XB, deckp(lambda x: ZD), ins, C['inner']), (XB, XFD, deckp(ZF), ins, C['inner']), (XFD, XF, flat, cp + [C['cap']] * 2)]
    K.shell(M, stations(fine), lambda x: section(x, fine), zones, xof, mats, {'w': 3})
def paint_transom(M):
    """the white side carried across the transom over the knuckle"""
    z = zkn(0); T = lambda f: f.normal.x < -0.99 and f.calc_center_median().x < 0.004
    g = [f for f in M.bm.faces if T(f)]; bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for f in M.bm.faces:
        f.normal_update()
        if T(f) and f.calc_center_median().z > z: f.material_index = M.mi(C['strake'])
def railing(*a, **k): K.rail(*a, seg=(8, 6, 8), **k)
def nrm_out(X, z, sg):
    """the outside's normal at (X along the boat, z) on the side sg"""
    y = lambda a, b: at_x(a, b, lambda p: y_out(p, b)); return V((-(y(X + 0.04, z) - y(X - 0.04, z)) / 0.08, 1.0, -(y(X, z + 0.04) - y(X, z - 0.04)) / 0.08)).normalized() * V((1, 1, 1)) if sg > 0 else V((-(y(X + 0.04, z) - y(X - 0.04, z)) / 0.08, -1.0, -(y(X, z + 0.04) - y(X, z - 0.04)) / 0.08)).normalized()
def on_side(X, z, sg, d=0.0): p = V((X, sg * at_x(X, z, lambda p: y_out(p, z)), z)); return p + nrm_out(X, z, sg) * d
def notch_ring(b, z0, top): return [(-b, z0 + 0.10), (-b + 0.03, z0 + 0.03), (-b + 0.10, z0), (b - 0.10, z0), (b - 0.03, z0 + 0.03), (b, z0 + 0.10), (b, top), (-b, top)]
def cutters():
    out = []
    for sg in (1, -1):
        for x0, l in FREE: xc = x0 + l / 2; out.append(((xc, sg * (side_y(xc, ZFR) + ybw(xc, ZFR)) / 2, ZFR), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HFR, 0.06, 5), 0.16))
        c = on_side(*HAWSE, sg); n = nrm_out(*HAWSE, sg); u = V((0, 0, 1)).cross(n).normalized(); out.append((c, u, n.cross(u), rr(0, 0, 0.34, 0.20, 0.095, 6), 0.22))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.028, 14), 0.05))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.02), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.05, 3), 0.08))
    b, z0 = NOTCH; out.append(((0.07, 0, 0), (0, 1, 0), (0, 0, 1), notch_ring(b, z0, zs(0) + 0.2), 0.13))
    return out
def ease_plates(h):
    """the plating round the portholes and the bow fairleads split fine, so the shade baked under their rings stays there and does not run
    out over the white side (seen in the game 23.12.2026: dark smears 0.3 m long); the new points are laid on the hull's own surface"""
    bm = bmesh.new(); bm.from_mesh(h.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=5e-4); bm.to_mesh(h.data); bm.free()   # (points a tenth of a millimetre apart where the shell's parts meet and at the cuts)
    key = lambda q: (round(q.x, 4), round(q.y, 4), round(q.z, 4)); old = {key(v.co) for v in h.data.vertices}
    bpyutil.ease_cut_fans(h, [(on_side(x, ZPO(x), sg), nrm_out(x, ZPO(x), sg), 0.22, 0.06) for sg in (1, -1) for x in PORTS] + [(on_side(*HAWSE, sg), nrm_out(*HAWSE, sg), 0.26, 0.06) for sg in (1, -1)], step=0.045, reach=0.36)
    for v in h.data.vertices:
        if key(v.co) in old: continue
        y = at_x(v.co.x, v.co.z, lambda p: y_out(p, v.co.z))
        if abs(abs(v.co.y) - y) < 0.015: v.co.y = math.copysign(y, v.co.y)
def linings(A):
    s = C['steel']
    for sg in (1, -1):
        for x0, l in FREE: K.scupper(A, side_y, lambda x, z: ybw(x, z), x0 + l / 2, ZFR, l, HFR, sg, C, r=0.06)
        # the oval fairleads in the bows: the lining through the plating, the rolled steel lip outside and inside
        c = on_side(*HAWSE, sg); n = nrm_out(*HAWSE, sg); u = V((0, 0, 1)).cross(n).normalized(); w = n.cross(u); R = [c + u * a + w * b for a, b in rr(0, 0, 0.34, 0.20, 0.095, 6)]
        K.tube(A, [p + n * 0.002 for p in R], -n, 0.125, s); sweep(A, [c + u * a * 1.06 + w * b * 1.1 + n * 0.006 for a, b in rr(0, 0, 0.34, 0.20, 0.095, 6)], 0.026, s, 10, closed=True); sweep(A, [c + u * a * 1.06 + w * b * 1.1 - n * 0.122 for a, b in rr(0, 0, 0.34, 0.20, 0.095, 6)], 0.022, s, 8, closed=True)
    for x, sg, z, _ in MARKS: K.outlet(A, side_y, x, z, sg, C, r=0.028)
    # the stern's opening plated with stainless where the net and the ropes run
    b, z0 = NOTCH; zt = capz(0); q = notch_ring(b, z0, zt); q = [q[-1]] + q[:-1]
    for (ya, za), (yb_, zb_) in zip(q, q[1:]): A.poly([(-0.004, ya, za), (-0.004, yb_, zb_), (XD0 + 0.004, yb_, zb_), (XD0 + 0.004, ya, za)], s, V((0, -(zb_ - za), yb_ - ya)))
    for x, d in ((-0.003, -1), (XD0 + 0.003, 1)):
        w = 0.09; qo = [(-b - w, zt), (-b - w, z0 + 0.03), (-b - 0.02, z0 - w + 0.02), (-b + 0.08, z0 - w), (b - 0.08, z0 - w), (b + 0.02, z0 - w + 0.02), (b + w, z0 + 0.03), (b + w, zt)]
        for k in range(7): A.poly([(x, *q[k]), (x, *q[k + 1]), (x, *qo[k + 1]), (x, *qo[k])], s, (d, 0, 0))

def rub_strakes(A, fine):
    """the fender on the knuckle right round from the stem to the stern; under it two white half-rounds along the side; the stem bar"""
    X = [0.0, 0.010, 0.028, 0.055, 0.09, 0.125, 0.16, 0.20, 0.25, 0.31, 0.38, 0.46, 0.55, 0.66, 0.80] + [1.1 + 0.35 * i for i in range(35)] + [13.3, 13.6, 13.85, 14.05, 14.2, 14.31, 14.39, 14.45, 14.488] if fine else [0.0, 0.31, 1.1, 3.6, 8.0, 10.4, 12.2, 13.5, 14.45]
    for sg in (1, -1):
        P = [V((-0.002, sg * y, zkn(0))) for y in ((0.0, 0.6, 1.2, 1.8, 2.2) if fine else (0.0, 2.0))] + [V((x, sg * (ykn(x) - 0.002), zkn(x) + 0.004)) for x in X]
        def nr(i, P=P, sg=sg): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; return V((-(b.y - a.y) * sg, (b.x - a.x) * sg, 0)) if i > 0 else V((-1, 0, 0))
        K.dfender(A, P, nr, C['rubber'], 0.050, 0.042)
        if not fine: continue
        for dz in (0.0, 0.17):
            xs = [0.75 + 0.30 * i for i in range(38)]; f = lambda x: W + 0.40 + 0.016 * x + dz
            sweep(A, [(x, sg * (side_y(x, f(x)) - 0.004), f(x)) for x in xs], 0.022, C['stripe'], prof=[(-0.026, -0.004), (-0.022, 0.010), (-0.009, 0.018), (0.009, 0.018), (0.022, 0.010), (0.026, -0.004)], up=(0, sg, 0))
    if fine:
        z1 = zs(XF); low = [V((x, 0, kb(x) - 0.004)) for x in [12.3 + 0.1 * k for k in range(22)]] + [V((XF, 0, zkn(XF)))]; cut = lambda z: next(a.lerp(b, (z - a.z) / (b.z - a.z)) for a, b in zip(low, low[1:]) if a.z <= z <= b.z)
        for za, zb_, m in ((low[0].z, Z_AF, 'af'), (Z_AF, Z_BT, 'boot'), (Z_BT, zkn(XF), 'hull')): sweep(A, [cut(za)] + [p for p in low if za + 0.01 < p.z < zb_ - 0.01] + [cut(zb_)], 0.030, C[m], 10)
        sweep(A, [(xof(XF, z), 0, z) for z in (zkn(XF), lerp(zkn(XF), z1, 0.5), z1 - 0.01)], 0.030, C['strake'], 10)


# ---------- the wheelhouse on the foredeck: seven panes round the front, leaning out over their sill, under a high sloping visor ----------
WX0, WX1, WY = 8.60, 10.95, 1.85; Z0 = W + 3.30; ZKN = Z0 + 0.90; LEAN = 0.17
PLAN = [(WX0, -WY), (10.15, -WY), (10.72, -1.32), (WX1, -0.66), (WX1, 0.66), (10.72, 1.32), (10.15, WY), (WX0, WY)]
H = K.House(PLAN, Z0, W + 2.97, Z0 + 0.96, Z0 + 1.80, Z0 + 2.06, lean=lambda x, z: LEAN * max(0.0, z - ZKN) * max(0.0, min(1.0, (x - 10.15) / 0.80)))
DU = (0.80, 1.44); DZ = 1.86; OVER, BRIM_H = 0.24, 0.44; DX = 10.15 - sum(DU) / 2       # the door in the port side, by the stairway's top
def panes():
    a, b = H.zs, H.zh; r = 0.10; n = lambda i, m=0.07: ('win', m, H.len(i) - m, a, b, r)
    return [[('win', 0.13, 0.70, a, b, r), ('win', 0.84, 1.44, a, b, r)], [n(1)], [n(2)], [('win', 0.06, 0.62, a, b, r), ('win', 0.70, 1.26, a, b, r)], [n(4)], [n(5)], [('win', 0.11, 0.66, a, b, r), ('door', DU[0], DU[1], Z0 + 0.002, Z0 + DZ)], [('win', 0.32, 1.22, a - 0.04, b, r), ('win', 1.38, 2.28, a - 0.04, b, r)]]
EXTRA = []; SKIP = (10.04, -0.33); WHEEL_Y = -0.33; XCON = 10.48; SCR = [(-0.02, 0.32, 0.10, 0.94), (0.38, 0.66, 0.16, 0.90)]
def house(A, G, fine=True):
    s = C['steel']; K.windows(A, G, H, panes(), C['house'], C['lin'], C['gasket'], C['glass'], fine, zk=ZKN); A.poly([(x, y, Z0) for x, y in H.inner()], C['tread'], (0, 0, 1))
    if fine: K.door(A, G, H, 6, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, handle=-1)
    else: K.door_leaf(A, G, H, 6, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, fine=False)
    top = [(p[0] + H.lean(p[0], H.zr), p[1]) for p in PLAN]
    crown = K.mould_roof(A, top, H.zr, BRIM_H, 0.07, C['visor'], C['roof'], C['lin'], over=OVER, r=[0.10, 0.24, 0.24, 0.24, 0.24, 0.24, 0.24, 0.10], fine=fine)
    pt, n = K.helm(A, Z0, XCON, -0.74, 0.74, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.09, scr=SCR)
    if not fine: return crown
    for ya, yb, ta, tb in SCR: q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4; A.poly([c + (p - c) * 0.80 + n * 0.0152 for p in q], C['plot'], n)
    for y in (SKIP[1], 0.52): F.helm_seat(A, (9.63, y, Z0), (1, 0, 0), 0.76, s, C['cush'])
    K.headliner(A, 10.50, 10.72, -0.80, 0.80, H.zr, C)
    rbox(A, 8.72, 9.24, -1.74, -0.40, Z0 + 0.002, Z0 + 0.44, C['lin'], 0.014); rbox(A, 8.73, 9.23, -1.73, -0.41, Z0 + 0.44, Z0 + 0.53, C['cush'], 0.022); rbox(A, 8.72, 8.84, -1.73, -0.41, Z0 + 0.53, Z0 + 0.86, C['cush'], 0.022)       # the settee aft
    rbox(A, 8.72, 9.16, 0.30, 1.20, Z0 + 0.002, Z0 + 0.86, C['lin'], 0.014)                                                              # the chart table's cupboard
    for w_, us in ((3, (0.34, 0.98)), (2, (0.35,)), (4, (0.35,)), (1, (0.39,)), (5, (0.39,))): K.wipers(A, H, [(w_, u, u + (0.10 if w_ != 5 else -0.10)) for u in us], C)
    # the grab rail along the front and the sides under the panes, the roof's rail right round
    for sg in (1, -1):
        P = [(8.74, sg * (WY + 0.055)), (10.12, sg * (WY + 0.055)), (10.755, sg * 1.365), (11.005, sg * 0.70), (11.005, sg * 0.02)] if sg < 0 else [(9.62, WY + 0.055), (10.12, WY + 0.055), (10.755, 1.365), (11.005, 0.70), (11.005, -0.02)]
        sweep(A, bend([(x, y, H.zs - 0.16) for x, y in P], 0.10), 0.016, s, 10)
        for x, y, nx, ny in ((8.80 if sg < 0 else 9.68, WY, 0, 1), (9.55 if sg < 0 else 10.00, WY, 0, 1), (10.435, 1.585, 0.68, 0.73), (10.835, 0.99, 0.945, 0.33), (WX1, 0.35, 1, 0)): sweep(A, [(x - nx * 0.004, sg * (y - ny * 0.004), H.zs - 0.16), (x + nx * 0.056, sg * (y + ny * 0.056), H.zs - 0.16)], 0.010, s, 8); K.foot(A, (x - nx * 0.001, sg * (y - ny * 0.001), H.zs - 0.16), 0.026, s, (nx, sg * ny, 0))
    R = [(8.62, 1.60), (9.45, 1.62), (10.20, 1.58), (10.76, 1.10), (10.98, 0.50)]; R = R + [(x, -y) for x, y in reversed(R)]; railing(A, [(x, y, crown(x, y) - 0.004) for x, y in R], 0.34, s, r=0.017, rp=0.013, mid=(0.5,), br=0.16)
    K.louvre(A, (WX0, -1.02, Z0 + 0.42), (-1, 0, 0), (0, 1, 0), 0.34, 0.30, C['house'], C['dark'])
    for y in (0.95, -0.30): K.flood(A, (WX0 - 0.16, y, H.zr - 0.095), (-1, 0, -0.55), C, H.zr - 0.03)
    # the life-buoy lamp, the deck telephone and the hydraulic control on the after wall: the winches are worked from here too
    rbox(A, WX0 - 0.09, WX0 + 0.004, 1.44, 1.70, Z0 + 0.62, Z0 + 0.94, C['galv'], 0.012)
    for k in range(3): y = 1.50 + 0.07 * k; lathe(A, (WX0 - 0.09, y, Z0 + 0.78), (-1, 0, 0), [(-0.002, 0.020), (0.012, 0.020), (0.018, 0.012)], C['dark'], 12); sweep(A, [(WX0 - 0.10, y, Z0 + 0.78), (WX0 - 0.15, y, Z0 + 0.90)], 0.007, s, 8); lathe(A, (WX0 - 0.148, y, Z0 + 0.893), (-0.4, 0, 1), [(0, 0.008), (0.008, 0.015), (0.026, 0.015), (0.034, 0.006)], C['red'] if k == 0 else C['black'], 12)
    # hydraulic pipes down the front between the panes' sill and the deck, one pair to each rope drum
    for sg in (1, -1):
        for k in (0, 1): y = sg * (0.36 + 0.07 * k); sweep(A, bend([(WX1 + 0.026, y, Z0 + 0.60), (WX1 + 0.026, y, fd(11, 0.4) + 0.05), (11.72, y, fd(11.7, 0.4) + 0.05), (11.72, sg * 0.88, fd(11.7, 0.9) + 0.05)], 0.09), 0.013, s, 8)
        rbox(A, WX1 - 0.004, WX1 + 0.06, sg * 0.30, sg * 0.49, Z0 + 0.60, Z0 + 0.68, C['galv'], 0.008)
    return crown


# ---------- the masts: the main one on the roof with its two platforms, the foremast between the rope drums ----------
MX = 9.25; ZM = H.zr + BRIM_H; ZMH = W + 8.78; WHITE = (MX + 0.02, 0.0, ZMH + 0.10); LAMP = (9.92, H.zr - 0.135); ZPL = W + 6.98; ZP2 = W + 7.78; RXY = (MX + 0.46, 0.0); FISH = (MX - 0.44, W + 8.54, W + 7.47)
def box_mast(A, secs, m, fine): F.loft(A, [[(x + a, b, z) for a, b in rr(0, 0, d, w, min(d, w) * 0.22, 3 if fine else 1)] for x, z, d, w in secs], lambda i: m, cap0=False, cap1=True)
def lamp(A, c, m, fine, kind='all', sg=1):
    if fine and kind == 'all': F.allround_lantern(A, c, m, C['gasket'], R=0.05, H=0.09)
    elif fine: F.side_lantern(A, c, (1, 0, 0), (0, sg, 0), m, C['gasket'], C['black'], R=0.038, H=0.06)
    else: lathe(A, V(c) - V((0, 0, 0.05)), (0, 0, 1), [(0, 0.06), (0.10, 0.06)], m, 5)
def mast(A, crown, fine=True):
    m = C['mast']; s = C['steel']; z0 = crown(MX, 0) - 0.02
    box_mast(A, [(MX, z0, 0.34, 0.26), (MX, ZPL, 0.27, 0.21), (MX, ZP2, 0.20, 0.17), (MX + 0.02, ZMH, 0.11, 0.10)], m, fine); lamp(A, WHITE, C['lampW'], fine)
    rbox(A, MX + 0.02, RXY[0] + 0.36, -0.34, 0.34, ZPL - 0.035, ZPL, m, 0.010 if fine else 0.0); rbox(A, MX - 0.10, MX + 0.24, -0.62, 0.62, ZP2 - 0.030, ZP2, m, 0.008 if fine else 0.0)
    sweep(A, [(FISH[0], 0, FISH[2] - 0.30), (FISH[0], 0, FISH[1] - 0.09)], 0.022, m, 8 if fine else 4)
    for z, l in ((FISH[1], C['lampR']), (FISH[2], C['lampW'])): lamp(A, (FISH[0] - (0.10 if z == FISH[2] else 0.0), 0, z), l, fine)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):           # the side lights on the house under the visor, a black screen behind
        y = WY - 0.004; rbox(A, LAMP[0] - 0.24, LAMP[0] + 0.07, sg * y, sg * (y + 0.016), LAMP[1] - 0.070, LAMP[1] + 0.070, C['gasket'], 0.004 if fine else 0.0); lamp(A, (LAMP[0], sg * (y + 0.066), LAMP[1]), l, fine, 'side', sg)
    if not fine: return
    for x0, x1, z, d in ((MX + 0.10, RXY[0] + 0.28, ZPL, 0.36), (MX + 0.06, MX + 0.22, ZP2, 0.18)):
        for sg in (1, -1): F.prism_side(A, [(x0, z - 0.034), (x1, z - 0.034), (x0, z - d)], sg * 0.075 - 0.007, sg * 0.075 + 0.007, m)
    for sg in (1, -1): sweep(A, [(MX, sg * 0.05, ZP2 - 0.40), (MX + 0.06, sg * 0.56, ZP2 - 0.03)], 0.016, m, 8)
    railing(A, [(RXY[0] - 0.24, 0.31, ZPL - 0.002), (RXY[0] + 0.30, 0.31, ZPL - 0.002), (RXY[0] + 0.30, -0.31, ZPL - 0.002), (RXY[0] - 0.24, -0.31, ZPL - 0.002)], 0.10, s, r=0.010, rp=0.009, br=0.05, base=0.020)
    sweep(A, [(MX - 0.05, 0, FISH[2] - 0.22), (FISH[0], 0, FISH[2] - 0.22)], 0.018, m, 8); sweep(A, [(MX - 0.02, 0, FISH[1] - 0.24), (FISH[0], 0, FISH[1] - 0.24)], 0.016, m, 8); sweep(A, [(FISH[0], 0, FISH[2] - 0.12), (FISH[0] - 0.10, 0, FISH[2] - 0.12), (FISH[0] - 0.10, 0, FISH[2] - 0.075)], 0.012, m, 8)
    # the steps up the mast's after side, the backstays to the roof, the aerials on the upper platform, the radome, the horn, the lights
    for k in range(6): z = ZM + 0.32 + 0.30 * k; w = 0.17; sweep(A, bend([(MX - 0.11, -w / 2 - 0.02, z), (MX - 0.26, -w / 2 - 0.02, z), (MX - 0.26, w / 2 + 0.02, z), (MX - 0.11, w / 2 + 0.02, z)], 0.04), 0.010, s, 8)
    for sg in (1, -1):
        e = V((MX - 0.62, sg * 0.15, crown(8.63, 0.15))); t = V((MX - 0.03, sg * 0.07, ZP2 - 0.10)); sweep(A, [e, t], 0.020, m, 8); K.foot(A, e - V((0, 0, 0.004)), 0.05, m)
        F.whip(A, (MX + 0.06, sg * 0.55, ZP2 + 0.12), 1.55 if sg > 0 else 1.25, C['board'], r0=0.014, r1=0.005, m_joint=s, m_foot=s)
    F.gps(A, (MX + 0.17, 0.30, ZP2 - 0.002), C['board'], r=0.055, h=0.12, m_post=s); F.gps(A, (MX + 0.17, -0.30, ZP2 - 0.002), C['board'], r=0.045, h=0.16, m_post=s)
    F.radome(A, (9.98, 0.86, crown(9.98, 0.86) - 0.01), 0.26, C['board'], m_base=C['galv'])
    F.searchlight(A, (10.62, 0.0, crown(10.6, 0) - 0.006), (1, 0, 0), 0.13, C['galv'], C['lens'], C['galv']); K.horn(A, (10.32, -0.62, crown(10.3, 0.62) + 0.10), 0.38, s); sweep(A, [(10.38, -0.62, crown(10.38, 0.62) - 0.004), (10.38, -0.62, crown(10.38, 0.62) + 0.09)], 0.010, s, 6)
    for sg in (1, -1): K.flood(A, (MX - 0.17, sg * 0.20, ZPL - 0.16), (-1, 0, -0.7), C); sweep(A, [(MX - 0.12, sg * 0.05, ZPL - 0.10), (MX - 0.17, sg * 0.20, ZPL - 0.12)], 0.010, m, 6)
FX = 12.86; ZFM = W + 6.30
def foremast(A, fine=True):
    """the white foremast between the rope drums, its steps, the platform with the searchlight and the floodlights over the drums"""
    m = C['mast']; s = C['steel']; zf = fd(FX); box_mast(A, [(FX, zf - 0.01, 0.34, 0.30), (FX, zf + 1.4, 0.26, 0.23), (FX + 0.02, ZFM - 0.30, 0.18, 0.16), (FX + 0.02, ZFM, 0.16, 0.14)], m, fine); rbox(A, FX - 0.20, FX + 0.30, -0.27, 0.27, ZFM - 0.03, ZFM, m, 0.010 if fine else 0.0)
    if not fine: return
    rbox(A, FX - 0.24, FX + 0.24, -0.22, 0.22, zf - 0.004, zf + 0.014, m, 0.005)
    for a, b in ((1, 0), (-1, 0)): F.prism_side(A, [(FX + a * 0.15, zf + 0.012), (FX + a * 0.23, zf + 0.012), (FX + a * 0.14, zf + 0.26)], -0.008, 0.008, m)
    for k in range(9): z = zf + 0.42 + 0.29 * k; d = lerp(0.15, 0.09, k / 8); sweep(A, bend([(FX + d - 0.01, -0.10, z), (FX + d + 0.12, -0.10, z), (FX + d + 0.12, 0.10, z), (FX + d - 0.01, 0.10, z)], 0.04), 0.010, s, 8)
    railing(A, [(FX - 0.17, 0.25, ZFM - 0.002), (FX + 0.27, 0.25, ZFM - 0.002), (FX + 0.27, -0.25, ZFM - 0.002), (FX - 0.17, -0.25, ZFM - 0.002)], 0.12, s, r=0.010, rp=0.009, br=0.05, base=0.020)
    F.searchlight(A, (FX + 0.08, 0, ZFM - 0.004), (1, 0, 0), 0.115, C['galv'], C['lens'], C['galv'])
    for sg in (1, -1): K.flood(A, (FX - 0.08, sg * 0.34, ZFM - 0.10), (-0.5, sg * 0.4, -0.9), C); sweep(A, [(FX, sg * 0.05, ZFM - 0.08), (FX - 0.08, sg * 0.34, ZFM - 0.06)], 0.012, m, 6); K.flood(A, (FX + 0.24, sg * 0.18, ZFM - 0.10), (1, sg * 0.2, -0.6), C, ZFM - 0.02)


# ---------- the seine's own machinery: the gallows with the net drum, the rope drums, the davits that lead the ropes past the house ----------
GX, GY, GTX, ZGT, ZXB = 1.55, 2.76, 0.56, ZD + 3.90, ZD + 2.015  # the gallows: its posts' x and y, the top beam's x and height, the cross beam's middle
NDR = {'at': (GX, 0.0, ZD + 2.98), 'r': 0.72, 'core': 0.145, 'hw': 1.16}
RDR = {'x': 12.46, 'z': 0.80, 'r': 0.64, 'core': 0.16, 'y0': 1.04, 'y1': 2.04}
def rdr_at(sg): return (RDR['x'], sg * (RDR['y0'] + RDR['y1']) / 2, fd(RDR['x'], 1.5) + RDR['z'])
BLK = (GTX, 2.25, ZGT - 0.46); DAV = (11.36, 2.20, W + 5.10)    # the gallows' rope blocks (the sheave's middle); the davits' blocks
def net_drum(A, fine=True):
    """the net's drum about the origin, its axle along y: the barrel with its lashing bars, two open flanges of pipe with a plate round the hub"""
    s = C['steel']; r, c, w = NDR['r'], NDR['core'], NDR['hw']; seg = 28 if fine else 10
    lathe(A, (0, -w, 0), (0, 1, 0), [(0, c), (2 * w, c)], s, seg, caps=False)
    if not fine: [lathe(A, (0, sg * w - 0.01, 0), (0, 1, 0), [(0, 0.33), (0.02, 0.33)], s, 8) for sg in (1, -1)]
    for sg in (1, -1):
        if fine: lathe(A, (0, sg * w, 0), (0, sg, 0), [(-0.012, c - 0.01), (-0.012, 0.33), (0.0, 0.34), (0.012, 0.33), (0.012, 0.25), (0.012, 0.17), (0.012, 0.105), (0.055, 0.095), (0.055, 0.052), (0.115, 0.052)], s, seg)
        F.atorus(A, (0, sg * w, 0), (0, 1, 0), r - 0.024, 0.024, lambda a: s, seg=36 if fine else 10, rseg=7 if fine else 3)
        if not fine: continue
        F.atorus(A, (0, sg * w, 0), (0, 1, 0), 0.51, 0.013, lambda a: s, seg=36, rseg=6)
        for k in range(8): a = 2 * math.pi * (k + 0.5) / 8; e = V((math.cos(a), 0, math.sin(a))); sweep(A, [e * 0.30 + V((0, sg * w, 0)), e * (r - 0.03) + V((0, sg * w, 0))], 0.017, s, 8)
        for k in range(6): a = 2 * math.pi * k / 6; lathe(A, V((math.cos(a) * 0.20, sg * (w + 0.011), math.sin(a) * 0.20)), (0, sg, 0), [(0, 0.016), (0.012, 0.016), (0.015, 0.009)], C['galv'], 6)
    if fine:
        for k in range(4): a = math.pi / 2 * k + 0.4; e = V((math.cos(a), 0, math.sin(a))) * (c + 0.030); sweep(A, [e + V((0, -w + 0.05, 0)), e + V((0, w - 0.05, 0))], 0.012, s, 8); [sweep(A, [e * 0.8 + V((0, y, 0)), e + V((0, y, 0))], 0.012, s, 6) for y in (-0.7, 0.0, 0.7)]
def rope_drum(A, sg, fine=True):
    """a rope drum about the origin, its axle along y, the hub's flange inboard (toward -sg): solid flanges with a rolled rim, ribs outside;
    the flange in rings, so the shade baked at the hub stays there"""
    s = C['steel']; r, c = RDR['r'], RDR['core']; w = (RDR['y1'] - RDR['y0']) / 2; seg = 34
    lathe(A, (0, -w, 0), (0, 1, 0), [(0, c), (2 * w, c)], s, 20 if fine else 7, caps=False)
    if not fine: [lathe(A, (0, q * w - 0.012, 0), (0, 1, 0), [(0, r), (0.024, r)], s, 14) for q in (1, -1)]; return
    for q in (1, -1):
        lathe(A, (0, q * w, 0), (0, q, 0), [(0.0, c - 0.01), (0.0, 0.26), (0.0, 0.42), (0.0, r - 0.012), (0.012, r - 0.012), (0.012, 0.52), (0.012, 0.41), (0.012, 0.30), (0.012, 0.20), (0.012, 0.13), (0.028, 0.12), (0.028, 0.050), (0.075, 0.050)], s, seg)
        F.atorus(A, (0, q * (w + 0.006), 0), (0, 1, 0), r - 0.012, 0.016, lambda a: s, seg=seg, rseg=6)
        if not fine: continue
        for k in range(8): a = 2 * math.pi * k / 8 + 0.2; e = V((math.cos(a), 0, math.sin(a))); f = V((-e.z, 0, e.x)); K.obb(A, e * 0.375 + V((0, q * (w + 0.021), 0)), e * 0.235, f * 0.005, V((0, 0.011, 0)), s, 0.002)
        for k in range(8): a = 2 * math.pi * k / 8; lathe(A, V((math.cos(a) * 0.088, q * (w + 0.027), math.sin(a) * 0.088)), (0, q, 0), [(0, 0.011), (0.008, 0.011), (0.010, 0.006)], C['galv'], 6)
        # the shackle's eye in the flange where the rope's end is made fast, and the lashing hole's lip
        lathe(A, V((0.30, -q * -(w - 0.001), 0.33)), (0, -q, 0), [(0, 0.042), (0.006, 0.042), (0.010, 0.030), (0.002, 0.026), (0.002, 0.0)], [s, s, s, C['dark']], 14)
def block(A, c, R, hang, m=None):
    """a rope block, its sheave's middle at c and its axle along y: the grooved sheave between two red cheeks, the strap, the shackle up to hang"""
    s = C['steel']; m = m or C['red']; c = V(c); hw = 0.045
    lathe(A, c - V((0, hw * 0.8, 0)), (0, 1, 0), [(0, 0.03), (0.002, R), (0.012, R), (hw * 0.8, R - 0.035), (hw * 1.6 - 0.012, R), (hw * 1.6 - 0.002, R), (hw * 1.6, 0.03)], C['galv'], 26)
    for q in (1, -1):
        P = [(c.x + (R + 0.022) * math.cos(a), c.z + (R + 0.022) * math.sin(a)) for a in [math.pi * k / 10 - math.pi for k in range(11)]] + [(c.x + 0.075, c.z + R + 0.07), (c.x - 0.075, c.z + R + 0.07)]
        F.prism_side(A, P, c.y + q * hw, c.y + q * (hw + 0.010), m); lathe(A, (c.x, c.y + q * (hw + 0.009), c.z), (0, q, 0), [(0, 0.050), (0.012, 0.050), (0.018, 0.030)], s, 14)
    rbox(A, c.x - 0.05, c.x + 0.05, c.y - hw - 0.006, c.y + hw + 0.006, c.z + R + 0.035, c.z + R + 0.065, m, 0.006); z = c.z + R + 0.065; h = max(0.05, hang - z)
    sweep(A, bend([(c.x, c.y - 0.026, z), (c.x, c.y - 0.026, z + h), (c.x, c.y + 0.026, z + h), (c.x, c.y + 0.026, z)], 0.026, 4), 0.011, s, 8)
RP = lambda d, w, r: rr(0, 0, w, d, r, 3) if r > 0.02 else [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]                       # a box section: d along the sweep's up, w across
def gallows(A, fine=True):
    m = C['mast']; s = C['steel']; zf = ZD + 0.004; n = 5 if fine else 1
    for sg in (1, -1):                                          # the two legs, upright past the drum and then raking aft to the top beam
        P = bend([(GX, sg * GY, zf - 0.02), (GX, sg * GY, ZD + 3.02), (GTX, sg * GY, ZGT)], 0.45, n); sweep(A, P, 0.1, m, prof=RP(0.22, 0.17, 0.035 if fine else 0.02), up=(1, 0, 0))
        if fine:
            rbox(A, GX - 0.18, GX + 0.18, sg * GY - 0.13, sg * GY + 0.13, zf, zf + 0.018, m, 0.005)
            for d in (1, -1): F.prism_side(A, [(GX + d * 0.105, zf + 0.016), (GX + d * 0.17, zf + 0.016), (GX + d * 0.105, zf + 0.24)], sg * GY - 0.008, sg * GY + 0.008, m)
            sweep(A, [(GX + 0.09, sg * GY, ZD + 2.72), (GX + 0.74, sg * (cap_y(2.29) - 0.02), capz(2.29) + 0.02)], 0.036, m, 12); K.foot(A, (GX + 0.74, sg * (cap_y(2.29) - 0.02), capz(2.29) - 0.002), 0.065, m)      # the stay forward to the rail
            for k in range(5): z = ZD + 1.32 + 0.30 * k; sweep(A, bend([(GX - 0.10, sg * GY - 0.12, z), (GX - 0.23, sg * GY - 0.12, z), (GX - 0.23, sg * GY + 0.12, z), (GX - 0.10, sg * GY + 0.12, z)], 0.04), 0.010, s, 8) if sg > 0 else None
    sweep(A, [(GTX, -GY - 0.10, ZGT), (GTX, GY + 0.10, ZGT)], 0.1, m, prof=RP(0.20, 0.20, 0.035 if fine else 0.02), up=(0, 0, 1)); sweep(A, [(GX, -GY + 0.06, ZXB), (GX, GY - 0.06, ZXB)], 0.1, m, prof=RP(0.18, 0.22, 0.035 if fine else 0.02), up=(0, 0, 1))
    zr = NDR['at'][2]; yb = NDR['hw'] + 0.085
    for sg in (1, -1): F.prism_side(A, [(GX - 0.25, ZXB + 0.085), (GX + 0.25, ZXB + 0.085), (GX + 0.075, zr + 0.055), (GX + 0.045, zr + 0.085), (GX - 0.045, zr + 0.085), (GX - 0.075, zr + 0.055)], sg * yb - 0.014, sg * yb + 0.014, m)
    if not fine: return
    for sg in (1, -1):
        lathe(A, (GX, sg * (yb + 0.013), zr), (0, sg, 0), [(0, 0.105), (0.040, 0.105), (0.055, 0.090), (0.055, 0.060)], C['galv'], 20)
        K.obb(A, (GX, sg * (yb + 0.075), ZXB + 0.30), (0.012, 0, 0), (0, 0.070, 0), (0, 0, 0.215), m, 0.004); sweep(A, [(GX, sg * (GY - 0.08), ZXB + 0.62), (GX, sg * (GY - 0.62), ZXB + 0.08)], 0.030, m, 10)
    # the hydraulic motor with its gear on the port bearing, red; the hoses down the leg to the valve block by the man who works her
    y = yb + 0.068; lathe(A, (GX, y, zr), (0, 1, 0), [(0, 0.13), (0.10, 0.13), (0.115, 0.115), (0.13, 0.095), (0.30, 0.095), (0.315, 0.075), (0.315, 0.0)], C['red'], 24); K.obb(A, (GX, y + 0.235, zr + 0.105), (0.055, 0, 0), (0, 0.045, 0), (0, 0, 0.030), C['dark'], 0.006)
    for k in (0, 1): x = GX - 0.03 + 0.06 * k; sweep(A, bend([(x, y + 0.235, zr + 0.13), (x, y + 0.235, zr + 0.24), (x, GY - 0.12, zr + 0.16), (x, GY - 0.105, ZD + 2.2), (x, GY - 0.105, ZD + 1.24)], 0.12), 0.016, C['black'], 8)
    vy = GY - 0.085; rbox(A, GX - 0.16, GX + 0.16, vy - 0.16, vy, ZD + 0.98, ZD + 1.26, C['galv'], 0.012); K.obb(A, (GX, vy - 0.08, ZD + 1.275), (0.18, 0, 0), (0, 0.10, 0), (0, 0, 0.008), m, 0.004)   # on the leg's inboard side: forward of it the shoulder of the one resting at the rail (deck point z 5.5) went into it in a seaway
    for k in range(4): xv = GX - 0.12 + 0.08 * k; lathe(A, (xv, vy - 0.16, ZD + 1.12), (0, -1, 0), [(-0.002, 0.022), (0.014, 0.022), (0.020, 0.012)], C['dark'], 12); sweep(A, [(xv, vy - 0.175, ZD + 1.12), (xv, vy - 0.23, ZD + 1.24)], 0.007, s, 8); lathe(A, (xv, vy - 0.227, ZD + 1.233), (0, -0.4, 1), [(0, 0.008), (0.008, 0.016), (0.028, 0.016), (0.036, 0.006)], C['red'] if k == 0 else C['black'], 12)
    # under the top beam: a block for each rope, and the long roller the net runs over in the middle
    for sg in (1, -1): block(A, (BLK[0], sg * BLK[1], BLK[2]), 0.19, ZGT - 0.118); K.obb(A, (GTX, sg * BLK[1], ZGT - 0.115), (0.055, 0, 0), (0, 0.010, 0), (0, 0, 0.045), m, 0.003)
    zn = ZGT - 0.34; lathe(A, (GTX, -1.02, zn), (0, 1, 0), [(0, 0.040), (0.02, 0.085), (0.05, 0.080), (0.40, 0.070), (1.02, 0.066), (1.64, 0.070), (1.99, 0.080), (2.02, 0.085), (2.04, 0.040)], C['rubber'], 22)
    for y in (-1.06, 1.06): K.obb(A, (GTX, y, ZGT - 0.23), (0.055, 0, 0), (0, 0.010, 0), (0, 0, 0.165), m, 0.004); lathe(A, (GTX, y, zn), (0, 1 if y > 0 else -1, 0), [(-0.03, 0.03), (0.012, 0.045), (0.024, 0.045), (0.03, 0.02)], s, 14)
    wx, wy, wz = GX + 0.27, -1.86, ZXB + 0.02
    for d in (1, -1): K.obb(A, (GX + 0.20, wy + d * 0.17, wz), (0.13, 0, 0), (0, 0.009, 0), (0, 0, 0.085), m, 0.004)
    lathe(A, (wx, wy - 0.16, wz), (0, 1, 0), [(0, 0.03), (0.0, 0.125), (0.012, 0.125), (0.014, 0.062), (0.306, 0.062), (0.308, 0.125), (0.32, 0.125), (0.32, 0.03)], C['galv'], 22); lathe(A, (wx, wy - 0.105, wz), (0, 1, 0), [(0, 0.05), (0, 0.082)] + [(0.008 * k, 0.082 + (0.006 if k % 2 else 0.0)) for k in range(1, 22)] + [(0.176, 0.05)], C['wire'], 16)
    lathe(A, (wx, wy + 0.178, wz), (0, 1, 0), [(0, 0.085), (0.055, 0.085), (0.065, 0.062), (0.19, 0.062), (0.20, 0.045), (0.20, 0.0)], C['red'], 20); block(A, (GTX + 0.02, wy, ZGT - 0.40), 0.085, ZGT - 0.115)
    p0 = V((GTX + 0.105, wy, ZGT - 0.40)); sweep(A, [(wx - 0.088, wy, wz + 0.02), p0], 0.006, C['wire'], 6); hk = (GTX - 0.065, wy, ZD + 2.32); sweep(A, [(GTX - 0.065, wy, ZGT - 0.40), (hk[0], wy, hk[2] + 0.10)], 0.006, C['wire'], 6)
    lathe(A, (hk[0], wy, hk[2] + 0.12), (0, 0, -1), [(0, 0.012), (0.03, 0.034), (0.09, 0.034), (0.12, 0.014)], C['red'], 14); sweep(A, bend([(hk[0], wy, hk[2]), (hk[0], wy, hk[2] - 0.06), (hk[0] + 0.045, wy, hk[2] - 0.11), (hk[0], wy, hk[2] - 0.16), (hk[0] - 0.05, wy, hk[2] - 0.11)], 0.03), 0.010, s, 8)
    for y in (-1.62, 1.62): K.flood(A, (GTX - 0.02, y, ZGT - 0.17), (-1, 0, -0.9), C, ZGT - 0.08); K.flood(A, (GTX + 0.10, y * 0.9, ZGT + 0.17), (1, 0, -0.9), C, ZGT + 0.08)
    F.stern_lantern(A, (GTX - 0.15, 0, ZGT + 0.02), (-1, 0, 0), C['lampW'], C['gasket'], R=0.045, H=0.07); K.obb(A, (GTX - 0.115, 0, ZGT + 0.02), (0.02, 0, 0), (0, 0.04, 0), (0, 0, 0.05), C['galv'], 0.004)

def rope_station(A, sg, fine=True):
    """a rope drum's bed: two bearing frames on their beams, the motor inboard, the spooling gear on the side the rope comes from"""
    m = C['mast']; s = C['steel']; x, yc, z = rdr_at(sg); z0 = fd(x, 2.0) - 0.01; w = (RDR['y1'] - RDR['y0']) / 2; b = 0.010 if fine else 0.0
    for q in (1, -1):
        y = yc + q * (w + 0.075); F.prism_side(A, [(x - 0.46, z0 + 0.07), (x + 0.46, z0 + 0.07), (x + 0.10, z + 0.07), (x + 0.05, z + 0.11), (x - 0.05, z + 0.11), (x - 0.10, z + 0.07)], y - 0.011, y + 0.011, m)
        rbox(A, x - 0.62, x + 0.56, y - 0.045, y + 0.045, z0, z0 + 0.075, m, b)
    if not fine: return
    for q in (1, -1):
        y = yc + q * (w + 0.075); lathe(A, (x, y + q * 0.010, z), (0, q, 0), [(0, 0.095), (0.034, 0.095), (0.046, 0.080), (0.046, 0.0)], C['galv'], 20)
        for d in (1, -1): F.prism_side(A, [(x + d * 0.20, z0 + 0.074), (x + d * 0.212, z0 + 0.074), (x + d * 0.10, z - 0.06), (x + d * 0.088, z - 0.06)], y - 0.035, y + 0.035, m)
    for dx in (-0.56, 0.50): rbox(A, x + dx - 0.04, x + dx + 0.04, yc - w - 0.10, yc + w + 0.10, z0 + 0.002, z0 + 0.070, m, 0.010)
    y = yc - sg * (w + 0.075 + 0.055); lathe(A, (x, y, z), (0, -sg, 0), [(0, 0.15), (0.08, 0.15), (0.095, 0.13), (0.11, 0.09), (0.24, 0.09), (0.255, 0.07), (0.255, 0.0)], C['red'], 24); K.obb(A, (x - 0.02, y - sg * 0.18, z + 0.10), (0.05, 0, 0), (0, 0.035, 0), (0, 0, 0.026), C['dark'], 0.006)
    for k in (0, 1): sweep(A, bend([(x - 0.05 + 0.06 * k, y - sg * 0.18, z + 0.12), (x - 0.05 + 0.06 * k, y - sg * 0.18, z + 0.22), (x - 0.42 + 0.05 * k, y - sg * 0.12, z + 0.10), (x - 0.72, sg * 0.88, z0 + 0.06)], 0.10), 0.014, C['black'], 8)
    # the brake band's lever, and the spooling gear: two bars across before the drum's after side with the traveller and its rollers
    xs = x - 0.80; zsp = z + 0.30
    for q in (1, -1): y = yc + q * (w + 0.075); sweep(A, bend([(x - 0.07, y, z + 0.02), (xs, y, zsp - 0.05)], 0.02), 0.022, m, 8); rbox(A, xs - 0.05, xs + 0.05, y - 0.018, y + 0.018, zsp - 0.10, zsp + 0.10, m, 0.006); sweep(A, [(xs, y, zsp - 0.09), (x - 0.52, y, z0 + 0.06)], 0.020, m, 8)
    for dz in (-0.055, 0.055): sweep(A, [(xs, yc - w - 0.08, zsp + dz), (xs, yc + w + 0.08, zsp + dz)], 0.017, C['chrome'], 10)
    yt = yc + 0.12; rbox(A, xs - 0.055, xs + 0.055, yt - 0.10, yt + 0.10, zsp - 0.085, zsp + 0.085, C['red'], 0.010)
    for d in (1, -1): lathe(A, (xs - 0.02, yt + d * 0.055, zsp + 0.082), (0, 0, 1), [(0, 0.030), (0.012, 0.030), (0.02, 0.020), (0.15, 0.020), (0.158, 0.030), (0.17, 0.030)], s, 14)
def davits(A, fine=True):
    """a white davit inside the rail at each of the house's forward corners, bent inboard, the rope's block hanging from its end"""
    m = C['mast']; s = C['steel']; x, y, z = DAV
    for sg in (1, -1):
        yf = at_x(x, ZF(x) + 0.3, lambda p: yin(p, ZF(p) + 0.3)) - 0.135; zt = z + 0.40; P = bend([(x, sg * yf, fd(x, yf) - 0.01), (x, sg * yf, zt - 0.12), (x, sg * (yf - 0.18), zt), (x, sg * (y - 0.06), zt)], 0.30, 6 if fine else 1); sweep(A, P, 0.055, m, 14 if fine else 5)
        if not fine: continue
        K.foot(A, (x, sg * yf, fd(x, yf) + 0.010), 0.10, m); rbox(A, x - 0.12, x + 0.12, sg * yf - 0.10, sg * yf + 0.10, fd(x, yf) - 0.004, fd(x, yf) + 0.012, m, 0.004); sweep(A, [(x, sg * yf, zt - 0.62), (x, sg * (y + 0.26), zt - 0.03)], 0.022, m, 8)
        for dx in (0.10, -0.10): F.prism_side(A, [(x + dx * 0.4, fd(x, yf) + 0.01), (x + dx, fd(x, yf) + 0.01), (x + dx * 0.4, fd(x, yf) + 0.22)], sg * yf - 0.006, sg * yf + 0.006, m)
        block(A, (x, sg * y, z), 0.17, zt - 0.055)


# ---------- the shelter: the foredeck carried aft over the working deck, the bulkhead under it with its door, the stairway up to it ----------
CUT = (7.66, 2.27); STAIR = (6.32, 7.62, 2.40, 3.00)             # the stairwell in the overhang (forward edge, inboard edge); the stairway's foot, head, sides
BY = 3.10
class Bulk:
    """the bulkhead under the foredeck as a one-wall house for hullkit.windows: u runs from port to starboard, facing aft"""
    n = 1
    def __init__(s): s.t = 0.045; s.x = XB - 0.055; s.z0 = s.zf = ZD + 0.03; s.zr = W + 2.89; s.zs = ZD + 1.0; s.zh = ZD + 1.62
    def len(s, i): return 2 * BY
    def nrm(s, i): return V((-1, 0, 0))
    def P(s, i, u, z, d=0.0): return V((s.x + d, BY - u, z))
BK = Bulk(); BDOOR = (0.34, 0.98)                               # the door down to the cabins and the hold's machinery, a little to port of the middle (y)
def shelter(A, G, fine=True):
    yb = lambda x: yin(x, W + 2.95) + 0.006; X = [XO + (XB - XO) * k / (6 if fine else 1) for k in range((7 if fine else 2))]; yc = CUT[1]; n = 14 if fine else 2; zu = lambda x, y: fd(x, y) - 0.10
    def slab(xs, y0, y1, n):
        for xa, xb in zip(xs, xs[1:]):
            for k in range(n):
                q = [(x, lerp(y0(x), y1(x), (k + d) / n)) for x, d in ((xa, 0), (xb, 0), (xb, 1), (xa, 1))]; A.poly([(x, y, fd(x, y)) for x, y in q], C['deck'], (0, 0, 1)); A.poly([(x, y, zu(x, y)) for x, y in q], C['inner'], (0, 0, -1))
    slab(X, lambda x: -yb(x), lambda x: yc, n); slab([CUT[0]] + ([CUT[0] + 0.12] if fine else []) + [XB], lambda x: yc, yb, 3 if fine else 1)
    # the coaming round the overhang's edge: a rounded beam that stands 6 cm over the deck and 12 under the plating
    pr = [(-0.035, -0.20), (0.035, -0.20), (0.035, 0.045), (0.020, 0.060), (-0.020, 0.060), (-0.035, 0.045)]
    E = [(XO, -yb(XO), 0), (XO, -1.5, 0), (XO, 0.0, 0), (XO, yc - 0.0, 0)]; sweep(A, [(x, y, fd(x, y)) for x, y, _ in E], 0.03, C['inner'], prof=pr, up=(0, 0, 1)); sweep(A, [(XO + 0.036, yc, fd(XO, yc)), (CUT[0] + 0.034, yc, fd(XO, yc))], 0.03, C['inner'], prof=pr, up=(0, 0, 1)); sweep(A, [(CUT[0], yc + 0.036, fd(XO, yc)), (CUT[0], yb(CUT[0]), fd(XO, yb(CUT[0])))], 0.03, C['inner'], prof=pr, up=(0, 0, 1))
    if fine:
        K.windows(A, G, BK, [[('win', BY - 1.86, BY - 1.36, BK.zs, BK.zh, 0.10), ('door', BY - BDOOR[1], BY - BDOOR[0], ZD + 0.12, ZD + 1.92), ('win', BY + 1.10, BY + 1.60, BK.zs, BK.zh, 0.10)]], C['house'], C['black'], C['gasket'], C['glass'], True, step=0.30); K.door(A, G, BK, 0, BY - BDOOR[1], BY - BDOOR[0], ZD + 0.12, ZD + 1.92, C, handle=1)
        A.poly([(XB - 0.004, y, z) for y, z in ((-BY, ZD + 0.06), (BY, ZD + 0.06), (BY, W + 2.88), (-BY, W + 2.88))], C['black'], (-1, 0, 0))
        for y in (-2.45, -1.65, -0.85, -0.05, 0.75, 1.55): rbox(A, XO + 0.03, XB - 0.06, y - 0.022, y + 0.022, zu(7.4, y) - 0.085, zu(7.4, y) + 0.004, C['inner'], 0.006)      # the deck beams under the plating
        for y in (-2.05, -0.45, 1.15): K.flood(A, (XO + 0.16, y, zu(7.2, y) - 0.075), (-1, 0, -0.8), C, zu(7.2, y))
def stairway(A, fine=True):
    m = C['alu']; s = C['steel']; x0, x1, y0, y1 = STAIR; za, zz = ZD + camber(x0, 2.7), fd(7.7, 2.7); n = 8
    if not fine: A.poly([(x0, y0, za), (x1, y0, zz), (x1, y1, zz), (x0, y1, za)], m, (-1, 0, 1)); A.poly([(x0, y0, za), (x1, y0, zz), (x1, y1, zz), (x0, y1, za)], m, (1, 0, -1)); return
    d = V((x1 - x0, 0, zz - za)).normalized()
    for y in (y0 + 0.012, y1 - 0.012): F.prism_side(A, [(x0 - 0.04, za - 0.004), (x0 + 0.17, za - 0.004), (x1 + 0.02, zz - 0.16), (x1 + 0.02, zz + 0.0), (x1 - 0.07, zz + 0.0)], y - 0.010, y + 0.010, m)
    for k in range(1, n): t = k / n; x, z = lerp(x0 + 0.03, x1 - 0.01, t), lerp(za, zz, t); rbox(A, x - 0.055, x + 0.125, y0 + 0.022, y1 - 0.022, z - 0.028, z, m, 0.005 if fine else 0.0); rbox(A, x - 0.045, x + 0.115, y0 + 0.04, y1 - 0.04, z - 0.001, z + 0.005, C['mat'], 0.0015) if fine else None
    if not fine: return
    P = [(x0 + 0.02, y0 - 0.012, za + 0.12), (x0 + 0.02, y0 - 0.045, za + 0.92), (x1 + 0.02, y0 - 0.045, zz + 0.92), (CUT[0] + 0.12, y0 - 0.045, zz + 0.92), (CUT[0] + 0.12, y0 - 0.045, zz + 0.01)]; sweep(A, bend(P, 0.12), 0.019, s, 10); K.foot(A, (CUT[0] + 0.12, y0 - 0.045, zz - 0.012), 0.04, s)
    for t in (0.33, 0.68): x = lerp(x0 + 0.05, x1, t); z = lerp(za, zz, t); sweep(A, bend([(x + 0.06, y0 + 0.002, z), (x + 0.03, y0 - 0.045, z + 0.10), (x, y0 - 0.045, z + 0.89)], 0.05), 0.014, s, 8)
    yw_ = yin(6.9, ZD + 1.6) - 0.055; sweep(A, [(x0 + 0.45, yw_, za + 1.55), (x1 + 0.15, yw_, zz + 0.86 - 0.35)], 0.017, s, 10); [sweep(A, [(x, yw_ + 0.07, z), (x, yw_, z)], 0.010, s, 8) for x, z in ((x0 + 0.62, za + 1.55 + 0.17 * 0.918), )]


# ---------- the funnel, the bin, the table, and what stands on the decks ----------
FUN = (7.92, 8.35, -1.72, -1.16)
def funnel(A, fine=True):
    """the exhaust casing by the house's after corner: a white tower with a black top, two bright pipes bent aft out of it"""
    x0, x1, y0, y1 = FUN; xc, yc = (x0 + x1) / 2, (y0 + y1) / 2; zb_ = fd(xc, yc); zt = W + 5.46; n = 4 if fine else 1; R = lambda k, z: [(xc + a, yc + b, z) for a, b in rr(0, 0, (x1 - x0) * k, (y1 - y0) * k, 0.09, n)]
    F.loft(A, [R(1.0, zb_ - 0.01), R(1.0, zt - 0.34)], lambda i: C['house'], cap0=False, cap1=False); F.loft(A, [R(1.0, zt - 0.34), R(1.0, zt - 0.03), R(0.93, zt)], lambda i: C['black'], cap0=False, cap1=True)
    s = C['chrome']
    for y, h in ((yc - 0.13, 0.62), (yc + 0.13, 0.50)): sweep(A, bend([(xc, y, zt - 0.02), (xc, y, zt + h), (xc - 0.36, y, zt + h + 0.30)], 0.20, 7 if fine else 2), 0.066, s, 18 if fine else 6); lathe(A, V((xc - 0.36, y, zt + h + 0.30)), (-0.77, 0, 0.64), [(0.0, 0.058), (-0.05, 0.056)], C['black'], 16) if fine else None
    if not fine: return
    for z, h in ((zb_ + 0.55, 0.36), (zb_ + 1.45, 0.36)): K.louvre(A, (x0 - 0.001, yc, z), (-1, 0, 0), (0, 1, 0), 0.36, h, C['house'], C['dark'], k=6)
    for y in (yc - 0.13, yc + 0.13): lathe(A, (xc, y, zt - 0.004), (0, 0, 1), [(0, 0.10), (0.012, 0.10), (0.02, 0.078)], C['galv'], 18)
    rbox(A, x0 - 0.018, x1 + 0.018, y0 - 0.018, y1 + 0.018, zb_ - 0.004, zb_ + 0.05, C['house'], 0.012)
def bin_(A, fine=True):
    """the bin the bag is emptied in: galvanised plate with a rolled rim and ribs outside, a green lining, the gate forward to the bleeding tub"""
    x0, x1, y0, y1, h = BIN; g = C['galv']; t = 0.022
    if not fine:
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; A.poly([(x, y, ZD + h * 0.5) for x, y in q], C['pvc'], (0, 0, 1))
        for (xa, ya), (xb, yb_) in zip(q, q[1:] + q[:1]): [A.poly([(xa, ya, ZD), (xb, yb_, ZD), (xb, yb_, ZD + h), (xa, ya, ZD + h)], g, (sg * (yb_ - ya), -sg * (xb - xa), 0)) for sg in (1, -1)]
        return
    z0 = ZD + 0.01; zt = ZD + h; gy0, gy1 = -2.76, -2.14; b = 0.004 if fine else 0.0
    for y in (y0, y1): rbox(A, x0 - t, x1 + t, y - t, y + t, z0, zt, g, b)      # (the walls butt at the corners: two plates in one plane there drew a black line)
    for x, a, b_ in ((x0, y0 + t, y1 - t), (x1, y0 + t, gy0), (x1, gy1, y1 - t)): rbox(A, x - t, x + t, a, b_, z0, zt, g, b)
    rbox(A, x1 - t, x1 + t, gy0 - 0.001, gy1 + 0.001, z0, z0 + 0.20, g, b); rbox(A, x1 - 0.010, x1 + 0.010, gy0 - 0.01, gy1 + 0.01, z0 + 0.19, ZD + 0.73, C['steel'], b)                                       # the gate's sill and the gate in its channels
    if not fine: return
    loop = bend([(x1, gy0 - 0.02, zt), (x1, y0, zt), (x0, y0, zt), (x0, y1, zt), (x1, y1, zt), (x1, gy1 + 0.02, zt)], 0.12, 5); sweep(A, loop, 0.038, g, 12)
    A.poly([(x, y, ZD + 0.075 + 0.05) for x, y in ((x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t))], C['pvc'], (0, 0, 1)); q = t + 0.004
    for pts, n in (([(x0 + q, y0 + t), (x0 + q, y1 - t)], (1, 0, 0)), ([(x0 + t, y0 + q), (x1 - t, y0 + q)], (0, 1, 0)), ([(x0 + t, y1 - q), (x1 - t, y1 - q)], (0, -1, 0)), ([(x1 - q, gy1 + 0.03), (x1 - q, y1 - t)], (-1, 0, 0)), ([(x1 - q, y0 + t), (x1 - q, gy0 - 0.03)], (-1, 0, 0))):
        (xa, ya), (xb, yb_) = pts; m_ = max(1, round(math.hypot(xb - xa, yb_ - ya) / 0.3))
        for k in range(m_):
            for za, zb_ in ((ZD + 0.12, ZD + 0.42), (ZD + 0.42, zt - 0.05)): A.poly([(lerp(xa, xb, (k + d) / m_), lerp(ya, yb_, (k + d) / m_), z) for d, z in ((0, za), (1, za), (1, zb_), (0, zb_))], C['pvc'], n)
    for x in (x0 + 0.28, x0 + 0.83, x0 + 1.38): rbox(A, x - 0.018, x + 0.018, y1 + t - 0.002, y1 + t + 0.05, z0, zt - 0.03, g, 0.005)
    for y in (y0 + 0.35, y0 + 0.95, y0 + 1.52): rbox(A, x0 - t - 0.05, x0 - t + 0.002, y - 0.018, y + 0.018, z0, zt - 0.03, g, 0.005)
    for y in (gy0, gy1): rbox(A, x1 - 0.030, x1 + 0.030, y - 0.025, y + 0.025, z0, zt + 0.22, C['steel'], 0.006)
    rbox(A, x1 - 0.034, x1 - 0.020, gy0 - 0.02, gy1 + 0.02, ZD + 0.74, zt + 0.16, C['steel'], 0.004); sweep(A, bend([(x1 - 0.027, gy0 + 0.20, zt + 0.15), (x1 - 0.027, gy0 + 0.20, zt + 0.25), (x1 - 0.027, gy1 - 0.20, zt + 0.25), (x1 - 0.027, gy1 - 0.20, zt + 0.15)], 0.03), 0.012, C['steel'], 8)      # (the gate drawn up a hand's breadth, the fish slides forward under it)
    # the chute from the gate over the tub's edge
    A.poly([(x1 + 0.022, gy0 + 0.04, ZD + 0.79), (x1 + 0.022, gy1 - 0.04, ZD + 0.79), (x1 + 0.27, gy1 - 0.07, ZD + 0.74), (x1 + 0.27, gy0 + 0.07, ZD + 0.74)], C['steel'], (0, 0, 1)); rbox(A, x1 + 0.02, x1 + 0.24, gy0 + 0.03, gy0 + 0.05, ZD + 0.72, ZD + 0.86, C['steel'], 0.004); rbox(A, x1 + 0.02, x1 + 0.24, gy1 - 0.05, gy1 - 0.03, ZD + 0.72, ZD + 0.86, C['steel'], 0.004); rbox(A, x1 + 0.02, x1 + 0.235, gy0 + 0.05, gy1 - 0.05, ZD + 0.735, ZD + 0.750, C['steel'], 0.003)
TAB = (5.62, 6.76, -2.94, -2.30); ZG = ZD + 0.92
def table(A):
    """her own gutting table under the bulwark, forward of the bleeding tub: a stainless tray on legs, the board, the trough and its pipe out"""
    x0, x1, y0, y1 = TAB; s = C['steel']; rbox(A, x0, x1, y0, y1, ZG - 0.028, ZG, s, 0.006)
    for a, b, c_, d in ((x0, x1, y1 - 0.012, y1), (x0, x1, y0, y0 + 0.012), (x0, x0 + 0.012, y0, y1), (x1 - 0.012, x1, y0, y1)): rbox(A, a, b, c_, d, ZG - 0.02, ZG + (0.07 if d == y1 else 0.16), s, 0.004)
    sweep(A, [(x0, y1 - 0.006, ZG + 0.07), (x1, y1 - 0.006, ZG + 0.07)], 0.011, s, 8); rbox(A, x0 + 0.10, x0 + 0.62, y0 + 0.20, y1 - 0.05, ZG + 0.001, ZG + 0.024, C['board'], 0.006)
    for x in (x0 + 0.07, x1 - 0.07):
        for y in (y0 + 0.06, y1 - 0.06): z = deck_z(x, y); sweep(A, [(x, y, z), (x, y, ZG - 0.02)], 0.020, s, 10); K.foot(A, (x, y, z), 0.045, s)
        sweep(A, [(x, y0 + 0.06, ZD + 0.34), (x, y1 - 0.06, ZD + 0.34)], 0.013, s, 8)
    sweep(A, [(x0 + 0.07, (y0 + y1) / 2, ZD + 0.34), (x1 - 0.07, (y0 + y1) / 2, ZD + 0.34)], 0.013, s, 8)
    lathe(A, (x1 - 0.24, (y0 + y1) / 2 - 0.02, ZG - 0.026), (0, 0, -1), [(0, 0.12), (0.10, 0.075), (0.18, 0.06)], s, 18); sweep(A, bend([(x1 - 0.24, (y0 + y1) / 2 - 0.02, ZG - 0.18), (x1 - 0.24, (y0 + y1) / 2 - 0.02, ZD + 0.30), (x1 - 0.24, -yin(x1 - 0.24, ZD + 0.22) - 0.01, ZD + 0.22)], 0.10), 0.055, C['pvc'], 14); lathe(A, (x1 - 0.24, (y0 + y1) / 2 - 0.02, ZG + 0.001), (0, 0, 1), [(0, 0.13), (0.006, 0.125), (0.002, 0.105), (0.001, 0.0)], [s, s, C['black']], 20)
    sweep(A, bend([(x0 + 0.84, y0 + 0.02, ZG + 0.10), (x0 + 0.84, y0 + 0.02, ZG + 0.40), (x0 + 0.84, y0 + 0.24, ZG + 0.40), (x0 + 0.84, y0 + 0.24, ZG + 0.32)], 0.06), 0.013, s, 10)           # the sea water tap
POLE = (0.085, 2.06); FIL = (9.0, -2.55); JIG = [(-1, 2.66), (-1, 3.61), (-1, 4.56), (-1, 5.51)]; WLX = 13.52
def stern_roller(A, fine):
    b, z0 = NOTCH; zr = z0 + 0.165; s = C['steel']; w = 2 * b - 0.14
    q = [(0.0, 0.06), (0.03, 0.125)] + [(0.03 + (w - 0.06) * k / 10, 0.125 + 0.014 * abs(2 * k / 10 - 1) ** 3) for k in range(1, 10)] + [(w - 0.03, 0.125), (w, 0.06)]
    lathe(A, (0.098, -b + 0.07, zr), (0, 1, 0), q if fine else [(0, 0.125), (w, 0.125)], s, 28 if fine else 8)
    for sg in (1, -1):
        rbox(A, -0.042, 0.208, sg * (b - 0.050), sg * (b - 0.024), z0 + 0.004, zr + 0.15, C['galv'], 0.005 if fine else 0.0)
        if fine:
            lathe(A, (0.098, sg * (b - 0.080), zr), (0, sg, 0), [(0, 0.034), (0.060, 0.034), (0.070, 0.022)], C['dark'], 14)
            lathe(A, (0.085, sg * (b + 0.090), capz(0) - 0.002), (0, 0, 1), [(0, 0.075), (0.014, 0.075), (0.024, 0.050), (0.42, 0.050), (0.434, 0.064), (0.46, 0.064), (0.47, 0.030)], s, 20)     # the standing rollers that keep the ropes in the opening
def deck_fittings(A, fine=True):
    s = C['steel']; g = C['galv']; px, py = POLE; zp = capz(0)
    lathe(A, (px, py, zp - 0.004), (0, 0, 1), [(0, 0.040), (0.010, 0.040), (0.014, 0.028), (0.15, 0.028)], g, 12); sweep(A, [(px, py, zp + 0.02), (px - 0.12, py, zp + 1.35)], 0.016, C['mast'], 8)
    zl = K.hatch(A, *HOLD, deck_z, 0.34, C['inner'], C['alu'], g, C['black'], fine=fine); stern_roller(A, fine); xe = xof(XF, zs(XF))
    # the foredeck's rail on the toe, both sides, and across the overhang's after edge to the crane's place
    for sg in (1, -1):
        X = [7.92, 8.7, 9.5, 10.3, 11.05, 11.72, 12.4, 13.0, 13.5, 13.9, 14.18] if sg > 0 else [7.10, 7.9, 8.7, 9.5, 10.3, 11.05, 11.72, 12.4, 13.0, 13.5, 13.9, 14.18]
        ft = [(xof(x, zs(x)), sg * cap_y(x), capz(x)) for x in X] + [(xof(14.43, zs(14.43)) - 0.02, sg * 0.17, capz(14.43))]
        if fine: railing(A, ft, 0.72, s, r=0.021, rp=0.017, mid=(0.36, 0.70), br=0.16, lean=lambda i, n=len(ft), sg=sg: (0.05 * max(0, i - n + 5) / 4, 0.04 * sg * (1 if i < n - 1 else 0.3), 0))
        else: sweep(A, [V(p) + V((0, 0, 0.72)) for p in ft[::3] + ft[-1:]], 0.024, s, 3)
    if fine: railing(A, [(XO + 0.075, y, fd(XO, y) - 0.002) for y in (0.42, 1.02, 1.62, 2.195)], 1.02, s, r=0.021, rp=0.017, mid=(0.36, 0.68), br=0.12); railing(A, [(XO + 0.075, y, fd(XO, y) - 0.002) for y in (-3.0, -2.42)], 1.02, s, r=0.021, rp=0.017, posts=[], mid=(0.36, 0.68), br=0.12)
    if fine: railing(A, [(x, CUT[1] - 0.075, fd(XO, 2.3) - 0.002) for x in (XO + 0.16, CUT[0] - 0.10)], 1.02, s, r=0.021, rp=0.017, posts=[], mid=(0.36, 0.68), br=0.12)
    if not fine: return
    # the after bulwark: frames inside, the bent pipe rails on the cap, the wear plate where the bag comes in over the side
    for sg in (1, -1):
        for x in [0.62, 1.20] + [2.06 + 0.60 * k for k in range(7)] + ([] if sg > 0 else [6.95]):
            if sg < 0 and BIN[0] - 0.1 < x < BIN[1] + 0.1: continue
            P = lambda d, z: V((0, sg * (yin(x, z) - d), z)); zt = min(zs(x) - 0.07, W + 2.75); q = [P(-0.01, ZD + 0.10), P(0.085, ZD + 0.10), P(0.040, zt), P(-0.01, zt)]
            a = [A.v((x - 0.006, p.y, p.z)) for p in q]; b_ = [A.v((x + 0.006, p.y, p.z)) for p in q]; A.f(a, C['inner'], (-1, 0, 0)); A.f(b_, C['inner'], (1, 0, 0)); [A.f([a[k], a[(k + 1) % 4], b_[(k + 1) % 4], b_[k]], C['inner'], (0, -sg if k == 1 else 0, 1 if k == 2 else -1 if k == 0 else 0)) for k in range(3)]
        for xa, xb in ((0.24, 1.36),) + (() if sg > 0 else ((4.75, 5.55),)): railing(A, [(x, sg * cap_y(x), capz(x)) for x in (xa, (xa + xb) / 2, xb)], 0.30, s, r=0.021, rp=0.016, br=0.12, base=0.04)
        for x in (0.42 if sg < 0 else 0.46, 3.13 if sg > 0 else 4.52, 7.35, 10.68, 13.25): F.cleat(A, (xof(x, zs(x)), sg * (cap_y(x) - 0.002), capz(x)), (0, 0, 1), (0.1, sg * (cap_y(x + 0.05) - cap_y(x - 0.05)), zs(x + 0.05) - zs(x - 0.05)), 0.30, g)
        F.bitts(A, 13.05 if sg > 0 else 13.05, sg * 0.62, fd(13.05, 0.6) - 0.004, g, h=0.32, r=0.060, gap=0.24, along=(1, 0)); F.bitts(A, 0.62, sg * 2.36, deck_z(0.62, 2.36) - 0.004, g, h=0.50, r=0.060, gap=0.24, along=(1, 0))
    XP = [BIN[0] - 0.10 + 0.17 * k for k in range(12)]           # where the ropes and the bag come in over the starboard rail: the cap plated, half-round bars down the outside
    for xa, xb in zip(XP, XP[1:]):
        f = lambda x: [V((x, -(ysh(x) - CAP - 0.004), zs(x) - 0.16)), V((x, -(ysh(x) - CAP - 0.004), capz(x) + 0.004)), V((x, -(ysh(x) - 0.012), capz(x) + 0.004)), V((x, -(ysh(x) + 0.004), zs(x) - 0.008)), V((x, -(ysh(x) + 0.004), zs(x) - 0.075))]
        for k, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 1), (0, -1, 0))): p, r_ = f(xa), f(xb); A.poly([p[k], r_[k], r_[k + 1], p[k + 1]], s, o)
    for k in range(7): x = BIN[0] + 0.02 + 0.28 * k; sweep(A, [(x, -(side_y(x, z) + 0.002), z) for z in (zkn(x) + 0.075, lerp(zkn(x), zs(x), 0.5), zs(x) - 0.05)], 0.02, s, prof=[(-0.024, -0.006), (-0.020, 0.010), (-0.008, 0.017), (0.008, 0.017), (0.020, 0.010), (0.024, -0.006)], up=(0, -1, 0))
    for sd, x in JIG:                                           # the mounting plates for the jigging machines on the port rail
        y = -sd * cap_y(x); rbox(A, x - 0.14, x + 0.14, y - 0.050, y + 0.050, capz(x) - 0.004, capz(x) + 0.014, C['alu'], 0.005); lathe(A, (x, y, capz(x) + 0.013), (0, 0, 1), [(0, 0.034), (0.05, 0.034), (0.05, 0.028), (0.01, 0.028)], s, 16)
        for a in (-0.11, 0.11):
            for q_ in (-0.034, 0.034): lathe(A, (x + a, y + q_, capz(x) + 0.013), (0, 0, 1), [(0, 0.010), (0.007, 0.010), (0.009, 0.005)], s, 6)
    for xa, xb in ((HOLD[0] + 0.09, HC - 0.10), (HC + 0.10, HOLD[1] - 0.09)): K.panel(A, xa, xb, HOLD[2] + 0.10, HOLD[3] - 0.10, lambda x, y: zl, 0.008, C['nonslip'], r=0.04, step=0.3)
    # the portholes in the white side, bolted rings with the pane in them
    G_ = PANES
    for sg in (1, -1):
        for x in PORTS:
            z = ZPO(x); c = on_side(x, z, sg); nr = nrm_out(x, z, sg); lathe(A, c - nr * 0.012, nr, [(0, 0.155), (0.026, 0.155), (0.036, 0.145), (0.036, 0.124), (0.016, 0.118)], s, 30); u = nr.cross(V((0, 0, 1))).normalized(); w = u.cross(nr); G_.append(([c + nr * 0.008 + u * (0.12 * math.cos(a)) + w * (0.12 * math.sin(a)) for a in [2 * math.pi * k / 26 for k in range(26)]], nr))
            for k in range(8): a = math.pi / 8 + k * math.pi / 4; lathe(A, c + nr * 0.022 + (u * math.cos(a) + w * math.sin(a)) * 0.138, nr, [(0, 0.010), (0.007, 0.010), (0.010, 0.005)], g, 6)
            sweep(A, [c + nr * 0.004 + (u * math.cos(a) + w * math.sin(a)) * 0.19 for a in [math.pi * (0.08 + 0.84 * k / 10) for k in range(11)]], 0.012, C['strake'], 8)
    # the mats and the non-slip fields
    mt = lambda *q: K.panel(A, *q, deck_z, 0.012, C['mat'], r=0.05, step=0.42, edge=C['rubber'])
    for q in ((0.36, 1.32, -2.2, -0.76), (0.36, 1.32, -0.70, 0.70), (0.36, 1.32, 0.76, 2.2), (1.80, 2.44, -2.4, -0.76), (1.80, 2.44, -0.70, 0.70), (1.80, 2.44, 0.76, 2.6), (2.70, 4.40, -0.70, 0.86), (2.70, 4.40, 0.92, 2.7), (4.42, 5.90, 0.82, 2.7), (4.42, 5.52, -1.86, -0.80), (5.60, 6.86, -2.20, -0.80), (5.98, 6.22, -0.74, 0.76), (6.94, 7.76, -2.75, -0.80), (6.94, 7.76, -0.74, 0.74), (6.94, 7.76, 0.80, 2.30)): mt(*q)
    zn = lambda x, y: fd(x, y) + 0.007; fy = lambda x: at_x(x, ZF(x), lambda p: yin(p, ZF(p) + 0.05)) - 0.10
    for sg in (1, -1):
        XQ = [7.72 + 0.16 * k for k in range(36)]
        for xa, xb in zip(XQ, XQ[1:]):
            inn = lambda x: 1.97 if x < 10.15 else lerp(1.97, 1.44, (x - 10.15) / 0.57) if x < 10.72 else lerp(1.44, 0.72, (x - 10.72) / 0.23) if x < 10.95 else 0.10 if x < 11.60 else 9.0 if x < 13.10 else 0.40
            if fy(xb) - inn(xb) < 0.12 or fy(xa) - inn(xa) < 0.12: continue
            A.poly([(x, sg * y, zn(x, y)) for x, y in ((xa, inn(xa)), (xb, inn(xb)), (xb, fy(xb)), (xa, fy(xa)))], C['nonslip'], (0, 0, 1))
        K.panel(A, 11.74, 13.16, min(sg * 0.32, sg * 0.86), max(sg * 0.32, sg * 0.86), fd, 0.007, C['nonslip'], r=0.05, step=0.2)
    K.panel(A, 7.72, 8.50, -0.98, 2.24, fd, 0.007, C['nonslip'], r=0.05, step=0.22); K.panel(A, 7.08, 7.60, 0.30, 2.18, fd, 0.007, C['nonslip'], r=0.05, step=0.22)
    # the windlass (the kit's, half as big again), its chain over the bow roller, the way up into the house, the step at the door
    B = Acc('windlass'); gy = K.windlass(B, WLX, fd(WLX) - 0.004, C); c0 = V((WLX, 0, fd(WLX) - 0.004)); k = 1.55
    for v in B.bm.verts: v.co = c0 + (v.co - c0) * k
    PARTS.append(B); gy = c0 + (gy - c0) * k; zc = capz(XF); F.bow_roller(A, (xe - 0.62, 0, zc - 0.04), (xe + 0.10, 0, zc + 0.07), s, C['rubber'], R=0.060, W=0.18, deck=lambda x: zc - 0.04, x_end=xe - 0.01); K.chain(A, [gy, (xe - 0.60, -0.03, zc + 0.07), (xe + 0.05, 0, zc + 0.145)], s, pitch=0.066)
    rbox(A, DX - 0.42, DX + 0.42, WY + 0.012, WY + 0.33, fd(9, 2.0) - 0.004, fd(9, 2.0) + 0.17, C['alu'], 0.010); rbox(A, DX - 0.39, DX + 0.39, WY + 0.03, WY + 0.31, fd(9, 2.0) + 0.168, fd(9, 2.0) + 0.178, C['mat'], 0.003)
    # vents, fuel fillers, the hatch on the foredeck, the hose under the shelter, crates, ropes, fenders, the ring buoys' brackets
    for sg in (1, -1): F.mushroom_vent(A, (11.12, sg * 2.38, fd(11.12, 2.4) - 0.004), s, r=0.06, h=0.16)
    for sg in (1, -1): sweep(A, bend([(8.06, sg * 2.52 if sg < 0 else 0.90, fd(8.06, 2.5)), (8.06, sg * 2.52 if sg < 0 else 0.90, fd(8, 2) + 0.66), (8.18, sg * 2.52 if sg < 0 else 0.90, fd(8, 2) + 0.66), (8.18, sg * 2.52 if sg < 0 else 0.90, fd(8, 2) + 0.52)], 0.055), 0.034, C['mast'], 12)
    lathe(A, (FIL[0], FIL[1], fd(*FIL) + 0.006), (0, 0, 1), [(0, 0.062), (0.006, 0.062), (0.008, 0.050), (0.004, 0.046), (0.012, 0.038), (0.012, 0.0)], [s, s, s, C['dark'], C['chrome']], 20)
    K.hose_hank(A, XB - 0.056, -2.30, ZD + 1.30, C, R=0.19); rbox(A, XB - 0.46, XB - 0.07, -1.02, -0.36, ZD + 0.03, ZD + 0.52, C['inner'], 0.016); rbox(A, XB - 0.48, XB - 0.06, -1.04, -0.34, ZD + 0.515, ZD + 0.55, C['wood'], 0.010)        # (the bench box by the door)
    for q, c_, a in (((7.42, 1.98, ZD + 0.05), 'crate', 0.0), ((7.42, 1.985, ZD + 0.253), 'orange', 0.03), ((7.41, 1.975, ZD + 0.456), 'crate', -0.02)): K.crate(A, q, 0.60, 0.40, 0.21, C[c_], ang=math.pi / 2 + a, m_in=C[c_])
    K.coil(A, (0.80, 1.52, deck_z(0.8, 1.5) + 0.014), 0.20, 0.014, 5, C['rope2'], tail=(0.62, 2.12, ZD + 0.05)); K.coil(A, (11.32, -1.55, fd(11.3, 1.5) + 0.010), 0.20, 0.015, 4, C['rope2'], tail=(11.62, -1.10, fd(11.6, 1.1) + 0.02))
    for sg, x, m_ in ((1, 8.45, 'orange'), (1, 10.25, 'orange'), (-1, 8.45, 'orange'), (-1, 9.65, 'orange')): yf = at_x(x, ZF(x) + 0.5, lambda p: yin(p, zs(p))) - 0.02; K.fender(A, (x, sg * (yf - 0.10), fd(x, 2.8) + 0.86), 0.52, 0.115, C[m_], C['black'], C['rope2'], hang=0.12); sweep(A, [(x, sg * (yf - 0.10), fd(x, 2.8) + 0.86), (x, sg * (yf + 0.10), capz(x) + 0.50)], 0.007, C['rope2'], 6)
PANES = []; PARTS = []
LY = (-2.17, -1.87)
def boarding(A):
    """the fixed ladder on the transom to starboard of the opening: its stiles up over the rail as handrails and down into the water, the lowest
    rung 36 cm under (FOR-2013-11-22-1404 § 63: at least 30 cm)"""
    s = C['steel']; zt = capz(0); xc = 0.055
    for y in LY:
        sweep(A, bend([(xc, y, zt - 0.004), (xc, y, zt + 0.62), (-0.10, y, zt + 0.62), (-0.10, y, W - 0.42)], 0.09), 0.017, s, 10); K.foot(A, (xc, y, zt), 0.036, s)
        for z in (W + 0.98, W + 0.22): sweep(A, [(0.004, y, z), (-0.10, y, z)], 0.011, s, 8); K.foot(A, (0.0, y, z), 0.030, s, (-1, 0, 0))
    for k in range(9): z = W - 0.36 + 0.265 * k; rbox(A, -0.120, -0.080, LY[0], LY[1], z - 0.011, z + 0.011, C['alu'], 0.004)
def marks(A):
    """the draught marks fore and aft, the thruster symbols, the load line's welded bead is left to the bigger boats"""
    for sg in (1, -1):
        F.draft_scale(A, lambda z: (on_side(13.02 + 0.22 * (z - 2.0), z, sg, 0.004), nrm_out(13.02 + 0.22 * (z - 2.0), z, sg), (1, 0, 0)), 2.6, 4.0, C['stripe'], h=0.085); F.draft_scale(A, lambda z: (on_side(0.62, z, sg, 0.004), nrm_out(0.62, z, sg), (1, 0, 0)), 3.2, 3.8, C['stripe'], h=0.085)
        for x, z in ((11.62, W + 1.02),): F.thruster_symbol(A, on_side(x, z, sg, 0.004), nrm_out(x, z, sg), (0, 0, 1), 0.15, C['stripe'])


# ---------- under water ----------
RX = 1.02; PROP = (1.50, 0.0, 0.96); PR = 0.75
def under(A, fine=True):
    s = lambda q: C['galv']; rbox(A, 0.30, X_KA + 0.30, -0.075, 0.075, -0.004, 0.10, C['af'], 0.010 if fine else 0.0); F.foil_rudder(A, (RX, 0.0), 0.135, 2.55, 0.90, C['af'], thick=0.14, top=lambda x: zb(max(x, 0.0)) - 0.05, n=12 if fine else 5, rows=7 if fine else 2); acyl(A, (RX - 0.16, 0, 0.09), (RX - 0.16, 0, zb(RX) + 0.08), 0.055, s, seg=12 if fine else 5)
    px, py, pz = PROP
    if not fine: return
    lathe(A, (X_KA + 0.10, 0, pz), (-1, 0, 0), [(0, 0.19), (0.12, 0.175), (0.24, 0.135), (0.30, 0.125)], C['af'], 22); acyl(A, (px + 0.06, 0, pz), (X_KA, 0, pz), 0.055, s, seg=12); F.propeller(A, PROP, (1, 0, 0), PR, C['prop'], n=4, hub=0.22, pitch=0.78, skew=0.28, cpp=True, m_hub=C['prop'], m_bolt=C['steel'], fine=fine)
    for sg in (1, -1):
        for x, z in ((2.40, 0.62), (3.3, 0.55)): F.anode(A, (x, sg * (wk(x) + 0.004), z), (0, sg, 0), (1, 0, 0), C['anode'], L=0.36, w=0.11, t=0.04, m_strap=C['steel'])
        F.anode(A, (RX - 0.42, sg * 0.052, 1.35), (0, sg, 0), (1, 0, 0), C['anode'], L=0.28, w=0.09, t=0.03, m_strap=C['steel'])
        c = on_side(11.62, 1.62, sg); F.thruster_tunnel(A, c, nrm_out(11.62, 1.62, sg), 0.235, C['black'], C['galv'], C['prop']); F.thruster_tunnel(A, (2.62, sg * (wk(2.62) + 0.002), 1.22), (0, sg, 0), 0.20, C['black'], C['galv'], C['prop'])
        P = [(x, sg * y_out(x, zq), zq) for x, zq in [(4.6 + 0.35 * k, 1.12 - 0.035 * math.sin(math.pi * k / 12)) for k in range(13)]]; sweep(A, [V(p) + V((0, sg * 0.05, -0.05)) for p in P], 0.02, C['af'], prof=[(-0.006, -0.11), (-0.010, 0.10), (0.010, 0.10), (0.006, -0.11)], up=(0, -sg, 0.9))   # the bilge keels
    for x, y in ((6.6, 0.62), (7.0, -0.62)): acyl(A, (x, y, zb(x) + 0.14), (x, y, zb(x) - 0.06), 0.085, lambda q: C['dark'], seg=16)

def drums(fine=True):
    """the three drums as objects of their own, each about its axle: {name: object}"""
    out = {}
    for nm, f in (('drum', lambda A: net_drum(A, fine)), ('ropep', lambda A: rope_drum(A, 1, fine)), ('ropes', lambda A: rope_drum(A, -1, fine))): A = Acc(nm); f(A); out[nm] = A.done(35)
    return out
DAT = lambda: {'drum': NDR['at'], 'ropep': rdr_at(1), 'ropes': rdr_at(-1)}
def moved(o, at):
    for v in o.data.vertices: v.co = v.co + V(at)
    return o
def render_only():
    """the drums in their places, for the pictures (the game sets them there itself)"""
    return [moved(o, DAT()[nm]) for nm, o in drums(True).items()]
def build(fine=True):
    EXTRA.clear(); PANES.clear(); PARTS.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT], [C['af'], C['boot'], C['hull']]); paint_transom(M); h = M.done(30)
    if fine: K.cut_holes(h, cutters()); ease_plates(h)
    for q in h.data.polygons:                                   # (the bulkhead under the foredeck is one flat face: its own normals to the corners)
        if abs(q.normal.x) > 0.99 and abs(q.center.x - XB) < 0.01:
            for li in q.loop_indices: h.data.edges[h.data.loops[li].edge_index].use_edge_sharp = True
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A); boarding(A); marks(A); table(A)
    rub_strakes(A, fine); crown = house(A, G, fine); mast(A, crown, fine); foremast(A, fine); shelter(A, G, fine); stairway(A, fine); gallows(A, fine); funnel(A, fine); bin_(A, fine); davits(A, fine); deck_fittings(A, fine); under(U, fine)
    for sg in (1, -1): rope_station(A, sg, fine)
    for pts, n in PANES: G.poly(pts, C['glass'], n)
    out = [h, A.done(35, tint=wear), U.done(35)] + [B.done(35) for B in PARTS] + EXTRA; g = G.done(35)
    if not fine: out += [moved(o, DAT()[nm]) for nm, o in drums(False).items()]      # (the far model has no parts of its own: the drums are baked in)
    return [o for o in out if o], [g]


# ---------- the game ----------
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (11.30, 12.75); NAMEZ = (0.47, 0.83)                     # the name on the white side forward of the cabins' portholes: along the boat, over the knuckle
def names(G):
    out = []; a, b = NAMEX; f = lambda x, d, sg: on_side(x, zkn(x) + d + 0.02 * (x - a), sg, 0.014)
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(*f(x, d, sg)) for x in xs] for d in NAMEZ])
    out.append([[G(-0.014, 0.95 - 1.9 * k / 12, z) for k in range(13)] for z in (W + 0.62, W + 1.02)]); return out
TUB = (4.92, -2.50); GUT = (6.00, -1.92); TEND = (3.75, -0.45); BLEED = (4.92, -0.93); DROP = (4.20, -0.70);   # the way of the fish (docs/planer/arbeidsceller.md): the bin's inboard side, the bleeder by the gate, the tub, the gutter, the hatch
CR = (7.40, -0.75, math.pi / 2); HP, FOV = -0.34, 62
def rope_line(sg):
    """the seine rope's way from the gallows' block over the davit's to the drum's spooling gear"""
    x, y, z = rdr_at(sg); return [V((BLK[0], sg * BLK[1], BLK[2] + 0.17)), V((DAV[0], sg * DAV[1], DAV[2] + 0.15)), V((x - 0.82, y + 0.12, z + 0.44))]
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.03; dx = DX; xb = xof(XF, zs(XF)); ly = WY + 0.062; gx = 6.19; zfd = fd(7.8, 2.6) + 0.004; dy = sum(BDOOR) / 2; zg = ZGT - 0.17
    kit = {'raft': [G(8.98, -0.88, ZM + 0.075) + [0.0], G(8.98, 0.88, ZM + 0.075) + [0.0]], 'buoys': [G(WX0 - 0.03, -1.40, Z0 + 0.62) + [0.0], G(1.05, yin(1.05, ZD + 0.66) - 0.05, ZD + 0.66) + [r(q)]], 'radar': G(RXY[0], 0, ZPL), 'cargo': [G(3.35, 0.9, zw) + [0.0]],
           'crane': {'at': G(CR[0], CR[1], fd(CR[0], CR[1])), 'ry': r(CR[2]), 's': 1.0}}
    L_ = lambda p, c, t: [G(*p), c, t]; wc = [1, 0.95, 0.85]
    return {'bower': {'kind': 'plog', 'kg': 90, 'fair': G(xb + 0.18, 0, capz(XF) + 0.11), 'gypsy': G(WLX, -0.24, fd(WLX) + 0.32), 'side': 0, 'deck': False},
            'eye': G(*EYE), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV, 'leanY': None,
            'crewSpots': [G(*BLEED, zw) + [1.57], G(*TEND, zw) + [1.57], G(*GUT, zw) + [1.57], G(1.98, 2.10, zw) + [3.14], G(3.4, 0.35, zw) + [1.57]],
            'lights': [L_(WHITE, wc, 'masthead'), L_((LAMP[0] + 0.012, ly, LAMP[1]), [1, 0.12, 0.1], 'port'), L_((LAMP[0] + 0.012, -ly, LAMP[1]), [0.1, 1, 0.35], 'stbd'), L_((GTX - 0.15, 0, ZGT + 0.05), wc, 'stern'), L_((FISH[0], 0, FISH[1] + 0.03), [1, 0.12, 0.1], 'fishR'), L_((FISH[0] - 0.10, 0, FISH[2] + 0.03), wc, 'fishW'),
                       L_((GTX + 0.10, 1.46, ZGT + 0.17), wc, 'work'), L_((GTX + 0.10, -1.46, ZGT + 0.17), wc, 'work'), L_((XO + 0.14, -0.45, fd(XO, 0.45) - 0.19), wc, 'work'), L_((FX - 0.08, 0.34, ZFM - 0.12), wc, 'work')],
            'doors': [{'at': G(dx, WY + 0.03, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(dx, 1.30, Z0), 'to': 'helm', 'hinge': 'aft'}, {'at': G(XB - 0.06, dy, ZD + 0.12), 'w': r(BDOOR[1] - BDOOR[0]), 'h': 1.80, 'in': G(XB + 0.4, dy, ZD + 0.12), 'to': 'cabin', 'hinge': 'stbd'}],
            'stairs': [{'from': G(STAIR[0] - 0.28, 2.70, zw), 'to': G(7.86, 2.68, zfd)}, {'from': G(dx, 2.42, fd(dx, 2.4) + 0.007), 'to': G(dx, 1.36, Z0)}],
            'names': names(G), 'nameHouse': nameplaces.name_house('snurrevad15'), 'work': {'table': G(gx, -2.62, zw), 'tub': G(TUB[0], TUB[1], zw), 's': 0.85, 'own': True, 'top': r(ZG - WLE), 'gut': G(*GUT, zw) + [1.571], 'bleed': G(*BLEED, zw), 'drop': G(*DROP, zw), 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.385), 'bunk': G(9.6, 1.6, W + 1.2), 'exhaust': G(FUN[0] - 0.14, sum(FUN[2:]) / 2, W + 6.32),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(xb - XM)), 'side': HB, 'beam': BEAM, 'pl': 6.0, 'rl': 2.5, 'open': False, 'hand': False,
            'hauler': G(TEND[0] + 0.20, TEND[1] - 0.55, ZD + BIN[4]), 'haulerFoot': G(TEND[0] + 0.20, TEND[1] - 0.55, zw), 'ladder': {'low': r(W - 0.36 - WLE), 'top': r(capz(0) + 0.62 - WLE)},   # (hauler: the bin's rim, where one minds the bag being emptied; she has no hauler on the rail)
            'pole': G(px - 0.09, py, capz(0) + 1.10), 'filler': G(FIL[0], FIL[1], fd(*FIL) + 0.05),
            'seine': {'stern': G(0.098, 0, NOTCH[1] + 0.31), 'side': G(3.45, -(BEAM / 2 + 0.02), WL), 'block': G(BLK[0], -BLK[1], BLK[2]), 'bin': G((BIN[0] + BIN[1]) / 2, (BIN[2] + BIN[3]) / 2, ZD + 0.30), 'purse': G(DAV[0], -DAV[1], DAV[2] + 0.15)},
            'drum': G(*NDR['at']), 'ropes': [G(*rdr_at(1)), G(*rdr_at(-1))], 'lead': [[G(*p) for p in rope_line(sg)] for sg in (1, -1)], 'kit': kit}
EYE = (SKIP[0], SKIP[1], Z0 + 1.65)

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; add = lambda s, ok: out.append((s, ok)); v, am, lcb = K.displacement(outline, XA, XF, WLE); xb = xof(XF, zs(XF))
    add('deplasement %.1f t ved den tomme båtens vannlinje mot %.0f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05)
    loa = xb - XA + AFT + FWD; add('største lengde %.3f m med skansen, hekkrullen og fenderlista (forskrift 30.06.2015 nr. 823 § 2) mot %.2f, skroget %.2f' % (loa, L, xb - XA), L - 0.012 < loa <= L); b = 2 * max(ykn(x) + 0.040 for x in (3, 4, 5, 6, 7)); add('bredde %.2f m med fenderlista mot %.2f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.02)
    add('dypgang %.2f m til kjølens underkant mot %.1f' % (W, DRAFT), abs(W - DRAFT) < 0.02); tip = zb(PROP[0]) - PROP[2] - PR; add('propellen %.3f m klar av bunnen, %.3f av skoen' % (tip, PROP[2] - PR - 0.10), tip >= 0.10 * 2 * PR and PROP[2] - PR - 0.10 >= 0.05)
    add('arbeidsdekket %.2f m over vannet, ripa %.2f høy der; fordekket %.2f over vannet, ripa %.2f høy der, fribord ved baugen %.2f' % (ZD - W, zs(4) - ZD, ZF(9) - W, zs(9) - ZF(9), zs(XF) - W), ZD - W > 0.5 and 1.0 <= zs(4) - ZD < 1.2)
    add('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.95); ey = EYE[2]; add('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.04)
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); add('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2); add('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55)
    zr = min(NDR['at'][2] - NDR['r'], ZXB - 0.09); add('fri høyde under nettrommelen og tverrbjelken %.2f m, under lyets bjelker %.2f, under taublokkene %.2f, under notrullen %.2f' % (zr - ZD - 0.05, fd(XO, 3) - 0.20 - ZD - 0.05, BLK[2] - 0.26 - ZD, ZGT - 0.42 - ZD), min(zr - ZD - 0.05, fd(XO, 3) - 0.20 - ZD - 0.05) >= 1.86)
    d = rdr_at(1); t = ey - (d[2] + RDR['r']); z0 = (ey - W) / t * (d[0] - SKIP[0]) + SKIP[0] - xb if t > 0 else 9e9; add('over tautromlene (overkant %.2f m under øyet) ser han vannet fra %.0f m foran baugen' % (t, z0), 0 < z0 < 60)
    t = ey - (zs(XF) + 0.05); d_ = (ey - W) / t * (XF - SKIP[0]) - (XF - SKIP[0]) if t > 0 else 999; add('over baugen ser han vannet fra %.0f m foran den' % d_, d_ < 60); u = SKIP[1] + 0.66; w = panes()[3][0]; add('skipperen bak styrbord frontrute (%.2f mot %.2f-%.2f)' % (u, w[1], w[2]), w[1] + 0.12 < u < w[2] + 0.02)
    # the rope's way: over a man's head on the decks, outside the house and under its visor, clear of the crane's place, the funnel and the stairway
    for sg in (1, -1):
        A_, B_, D_ = rope_line(sg); at = lambda x: A_.lerp(B_, (x - A_.x) / (B_.x - A_.x)); p = at(7.05); h = min(at(x).z - fd(x, 2.2) for x in (7.0, 8.0, 9.0, 10.0, 11.0)); e = at(9.4)
        add('tauet på %s side: %.2f m over arbeidsdekket ved lyets kant, %.2f over fordekket, %.2f utenfor husveggen, %.2f under takskjegget' % ('babord' if sg > 0 else 'styrbord', p.z - ZD, h, abs(e.y) - WY, H.zr - 0.03 - at(10.5).z), h > 1.72 and abs(e.y) - WY > 0.30 and H.zr - 0.03 - at(10.5).z > 0.05)
    p = rope_line(-1)[0].lerp(rope_line(-1)[1], (CR[0] - BLK[0]) / (DAV[0] - BLK[0])); add('styrbords tau %.2f m utenfor kranas knekk (foldet, 1,19 m fra foten) og %.2f m utenfor eksostårnet' % (abs(p.y) - abs(CR[1]) - 1.19, abs(p.y) - abs(FUN[2])), abs(p.y) - abs(CR[1]) - 1.19 > 0.2 and abs(p.y) - abs(FUN[2]) > 0.3)
    yo = RDR['y1'] + 0.075 + 0.11; yi = at_x(RDR['x'] + 0.5, ZF(12.9) + 0.3, lambda q: yin(q, ZF(q) + 0.3)); add('tautromlenes ytre ramme til y %.2f, skansen innvendig %.2f der framme' % (yo, yi), yi - yo > 0.05)
    vol = math.pi * (RDR['r'] ** 2 - RDR['core'] ** 2) * (RDR['y1'] - RDR['y0']); add('tautrommelen tar %.2f m3 tau: %.0f m 25 mm tau pakket 70 prosent' % (vol, vol * 0.7 / (math.pi * 0.0125 ** 2)), vol * 0.7 / (math.pi * 0.0125 ** 2) > 1500)
    vol = math.pi * (NDR['r'] ** 2 - NDR['core'] ** 2) * 2 * NDR['hw']; add('nettrommelen tar %.1f m3' % vol, vol > 3.0)
    # the lanterns: forskrift 1. desember 1975 nr. 5, a power-driven vessel of 12-20 m, and the fishing lights of regel 26 c
    top, sl, hr = WHITE[2], LAMP[1], zs(MX); add('topplanterna %.2f m over ripa (minst 2,5)' % (top - hr), top - hr >= 2.5); add('sidelanternene %.2f m over skroget, høyst tre firedeler av topplanternas %.2f' % (sl - zs(LAMP[0]), top - hr), sl - zs(LAMP[0]) <= 0.75 * (top - hr))
    fr, fw = FISH[1], FISH[2]; add('fiskelysene: rødt %.2f m over hvitt (minst 1), hvitt %.2f over ripa (minst 2) og %.2f over sidelanternene (minst %.2f)' % (fr - fw, fw - hr, fw - sl, 2 * (fr - fw)), fr - fw >= 1.0 and fw - hr >= 2.0 and fw - sl >= 2 * (fr - fw))
    add('topplanterna er høyere enn flaggstanga og står %.1f m fra den' % (MX - POLE[0]), top > capz(0) + 1.35)
    gap = min(b_[1] - a_[1] for a_, b_ in zip(JIG, JIG[1:])); add('juksaplassene %.2f m fra hverandre, ripa %.2f m over dekket' % (gap, zs(4) - ZD), gap >= 0.949 and 0.35 < zs(4) - ZD < 1.3)
    for s, o in out: print(('OK   ' if o else 'FEIL ') + s)
    return all(o for _, o in out)

ZC = ZD
K5 = ((0.55, 2.0, ZD + 1.72), (5.6, -0.6, ZD + 0.75))
SHOTS = [('bow3q', (25, -13.5, 7.5), (7.3, 0, 4.4), 38), ('stern3q', (-11, 11.5, 8.6), (6.6, 0, 4.6), 35)]
NIGHT_SUN = 0.02; NIGHT_FLOODS = [((GTX + 0.10, y, ZGT + 0.17), (1, 0, -0.9)) for y in (1.46, -1.46)] + [((XO + 0.14, -0.45, ZF(XO) - 0.18), (-1, 0, -0.8)), ((FX - 0.08, 0.34, ZFM - 0.12), (-0.5, 0.4, -0.9)), ((FX - 0.08, -0.34, ZFM - 0.12), (-0.5, -0.4, -0.9))]
CLOSE = [('c_night', (-11.5, -14.0, 9.0), (7.0, 0, 6.2), 42, True, True), ('c_full', (25.5, -15.5, 8.6), (7.4, 0, 6.2), 46, True, False), ('c_fullb', (-11.5, 14.0, 10.0), (7.0, 0, 6.0), 42, True, False), ('c_stem', (20.0, -8.0, 5.6), (13.0, -0.6, 5.2), 50, True, False), ('c_helm', (9.0, 0.9, Z0 + 1.7), (11.0, -0.45, Z0 + 0.95), 24, False, False), ('c_wh', (3.2, 7.5, 9.6), (9.4, 0.0, 7.0), 40, True, False), ('c_stern', (-5.6, -4.2, 6.6), (1.4, 0, 5.4), 32, True, False), ('c_galge', (5.2, 0.8, 6.0), (1.1, 0, 6.2), 24, False, False),
         ('c_bow', (18.8, -5.4, 9.2), (12.6, 0, 6.4), 36, True, False), ('c_drum', (10.9, 3.4, 8.4), (12.7, 1.2, 6.6), 30, False, False), ('c_under', (-4.2, -3.8, 0.4), (2.2, 0, 1.5), 32, False, False), ('c_work', (0.9, 2.3, 7.9), (5.0, -1.2, 3.9), 26, False, False), ('c_shelter', (3.6, 0.3, ZD + 1.7), (8.0, 0.0, ZD + 1.0), 22, False, False), ('c_side', (7.5, -13, 6.4), (7.5, 0, 4.6), 30, True, False)]

def main():
    os.makedirs(OUT, exist_ok=True); ok = check()
    if 'check' in sys.argv: sys.exit(0 if ok else 1)
    reset(); colours(); T = drums(True).values(); bpyutil.LODM_TRIS = 40000 - sum(len(q.vertices) - 2 for o in T for q in o.data.polygons)   # (the game sets the three drums on the middle version too)
    for o in list(T): bpy.data.objects.remove(o)
    solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'snurrevad15', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'snurrevad15', 'name': 'Snurrevadbåt 14,99 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': {k: v for k, v in anchors().items() if v is not None}}
    D = {}                                                       # each drum made and shaded in its place on the boat, written about its own axle
    def part(nm):
        def f():
            if not D: D.update({k: moved(o, DAT()[k]) for k, o in drums(True).items()})
            return D[nm]
        g = to_game(DAT()[nm]); return {'name': nm, 'obj': f, 'xf_p': lambda p: tuple(a - b for a, b in zip(to_game(p), g)), 'xf_n': to_game_n, 'ao': True, 'show': True}
    export_boat(build, to_game, to_game_n, OUT, 'snurrevad15.glb', os.path.join(ROOT, 'src', 'data', 'boat-snurrevad15.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-snurrevad15-side.b64'), 7.45, 5.6, 17.5), dry='dry' in sys.argv,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o)), more=[part(n) for n in ('drum', 'ropep', 'ropes')])

if __name__ == '__main__': main()
