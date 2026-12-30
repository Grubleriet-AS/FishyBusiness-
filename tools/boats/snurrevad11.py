"""The small Danish seiner (snurrevad11, steg 285b, 23.12.2026; docs/planer/snurrevad.md, docs/skipsmodeller/snurrevad11-grunnlag.md): a
10.99 m boat with the seine net's drum high on the gallows over the stern, both rope drums side by side on one axle amidships aft, and the
wheelhouse forward. Under 11 m long, under 4.5 m wide and under 20 m3 of hold she may shoot inside the fjord lines (check() holds that).

Drawn after what photographs of real small seiners show (the grunnlag, kap. 1; no picture is in the repository, and no name or mark is in
the model). The drums, the gallows, the derrick and the stern roller are the boat's own (Jonas 23.12.2026: «Ja, fast på båten»); the net
and the ropes are gear, and nothing that can be bought is modelled in, only its place: no jigging machines (their mounting plates on the
port rail), no bleeding tub, no raft, no ring buoys, no radar.

The hull is ONE surface (hullkit.shell). The three drums are parts of their own in the GLB ('drum', 'ropep', 'ropes'), each round its own
axle at the origin, so they can turn (steg 281); until then the game sets them in place (vessel3d.js glbModel, anchors drum and ropes).

    python3.11 tools/boats/snurrevad11.py [fast] [dry] | check      (as garnsjark.py)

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
L = 10.99; BEAM = 4.35; DRAFT = 1.9; DISP = 22.0; HOLD_M3 = 18.0      # VESSELS.snurrevad11
AFT, FWD = 0.042, 0.0145          # what is fixed outside the hull and is a part of the largest length: the fender and the stern roller, the stem bar (check)
W = 1.90; WL = W; WLE = W; XA = 0.0; XF = 10.68; XM = 5.50; HB = BEAM / 2      # XF the stem at the knuckle
ZD = W + 0.50; ZS = W + 0.86                                    # the working deck, the deck round the house
XD0, XS, XFD, CAP = 0.13, 6.12, 10.26, 0.10                     # the transom's thickness, the step up to the side decks, the foredeck's end
X_KA = 1.30                                                     # the keel's after edge, the propeller's well abaft it
Z_AF = W + 0.04; Z_BT = W + 0.13; ZWK = W + 0.10

# ---------- the lines ----------
SW0, SW1 = 5.72, 6.80                                           # the sheer sweeps up from the working deck's bulwark to the forward one
ZSA = K.smooth([(0, W + 1.22), (3.0, W + 1.17), (5.0, W + 1.18), (SW1, W + 1.22)]); ZSF = K.smooth([(5.6, W + 1.60), (6.8, W + 1.66), (8.0, W + 1.79), (9.4, W + 1.97), (XF, W + 2.16)])
def zs(x): return lerp(ZSA(min(x, SW1)), ZSF(max(x, 5.6)), ss(SW0, SW1, x))
zkn = K.smooth([(0, W + 0.75), (3.0, W + 0.71), (5.0, W + 0.73), (7.0, W + 0.86), (9.0, W + 1.10), (XF, W + 1.36)])      # the knuckle: the fender lies on it, the white side over it
ykn = K.smooth([(0, 1.46), (0.02, 1.575), (0.055, 1.675), (0.11, 1.775), (0.20, 1.865), (0.33, 1.94), (0.52, 2.00), (0.87, 2.055), (1.5, 2.10), (2.8, 2.132), (4.8, 2.135), (6.2, 2.11), (7.4, 1.97), (8.5, 1.66), (9.4, 1.18), (10.1, 0.60), (10.45, 0.27), (XF, 0.0)])
YW = K.smooth([(0, 1.26), (0.055, 1.40), (0.20, 1.54), (0.5, 1.67), (1.3, 1.82), (2.6, 1.92), (4.8, 1.95), (6.2, 1.86), (7.4, 1.57), (8.5, 1.06), (9.2, 0.62), (9.6, 0.34), (9.9, 0.13), (10.2, 0.04), (XF, 0.0)])
KB = K.smooth([(X_KA, 0.0), (7.2, 0.015), (8.2, 0.20), (8.95, 0.64), (9.5, 1.24), (9.9, 1.92), (10.32, 2.66), (XF, W + 1.355)])
ZB = K.smooth([(0, 1.72), (0.9, 1.42), (2.4, 1.02), (4.8, 0.84), (7.2, 0.86), (8.2, 0.94), (8.95, 1.05), (9.5, 1.245), (9.9, 1.922), (10.32, 2.662), (XF, W + 1.357)])
ZS2 = K.smooth([(XS, ZS), (7.4, ZS), (8.7, W + 0.868), (9.4, W + 1.00), (XFD, W + 1.20)])      # (level under the house's floor, rising before it)
def zb(x): return ZB(x)
def kb(x): return min(zb(x), KB(x)) if x >= X_KA else zb(x)
def wk(x): return min(0.085, 0.02 + 0.065 * min(1.0, (XF - x) / 1.6), 0.03 + 0.055 * max(0.0, min(1.0, (x - X_KA + 0.03) / 0.9)), 0.6 * ykn(x))
def yw(x): return max(wk(x), min(YW(x), ykn(x)))
def ysh(x): return max(0.0, ykn(x) + lerp(-0.024, 0.09 * min(1.0, ykn(x) / 0.8), ss(6.4, 9.2, x)))
def xof(p, z): return p + 0.31 * max(0.0, z - zkn(p)) * ss(9.2, XF, p)      # the stem carries its rake up through the white side
def side_y(x, z):
    """the outside's half-breadth over the waterline: nearly upright amidships, flared toward the bow; plumb over the knuckle"""
    k = zkn(x); s = zs(x)
    if z >= k: return lerp(ykn(x), ysh(x), min(1.0, (z - k) / max(1e-6, s - k)))
    zw = max(ZWK, zb(x)); u = max(0.0, min(1.0, (z - zw) / max(1e-6, k - zw))); return yw(x) + (ykn(x) - yw(x)) * u ** lerp(0.78, 1.45, ss(5.8, 9.4, x))
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]: t and b the hull, w the white side over the knuckle"""
    k, b, w, yb = kb(x), zb(x), wk(x), yw(x); s, kn = zs(x), zkn(x); zw = max(ZWK, b); P = [(0.0, k, 'b'), (w, k, 'b')]; n = 11 if fine else 3
    c = [(w, b), (w + (yb - w) * 0.50, b + 0.09 * (zw - b)), (yb - 0.07 * (yb - w), b + 0.44 * (zw - b)), (yb, zw)]
    for i in range(n + 1): t = i / n; f = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]; P.append((sum(f[q] * c[q][0] for q in range(4)), sum(f[q] * c[q][1] for q in range(4)), 'b'))
    P[-1] = P[-1][:2] + ('t',); m = 7 if fine else 2
    for i in range(1, m + 1): zz = lerp(zw, kn, i / m); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('w',)
    for i in range(1, (4 if fine else 1) + 1): zz = lerp(kn, s - 0.006, i / (4 if fine else 1)); P.append((side_y(x, zz), zz, 'w'))
    return P
def y_out(x, z):
    """the outside's half-breadth at any height (under the water too)"""
    if z >= ZWK: return side_y(x, z)
    P = section(x)
    for a, b in zip(P[2:], P[3:]):
        if a[1] <= z <= b[1] and b[1] > a[1]: return lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1]))
    return P[2][0]
def z_deck(x): return ZD if x < XS else ZS2(min(x, XFD))
def ybw(x, zd=None): return side_y(x, z_deck(x) if zd is None else zd) - 0.085
def camber(x, y): return 0.035 * (1 - min(1.0, (y / 2.0) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def capz(x): return zs(x) + 0.010
def cap_y(x): return ysh(x) - CAP * 0.52
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s - 0.006), (y - min(0.013, y * 0.2), s + 0.010), (y - c, s + 0.010), (y * 0.66, s + 0.010), (y * 0.33, s + 0.010), (0.0, s + 0.010)]
def yin(x, z):
    """the bulwark's inside at height z"""
    zd = z_deck(x); yi = ysh(x) - CAP; return lerp(min(ybw(x), yi - 0.004), yi, max(0.0, min(1.0, (z - zd - 0.045) / max(0.05, zs(x) - zd - 0.045))))
def at_x(X, z, f):
    """f(p) at the station whose point at height z stands at X along the boat (the stations lean forward at the bow, xof)"""
    lo, hi = X - 0.9, X
    for _ in range(40):
        m = (lo + hi) / 2
        if xof(m, z) < X: lo = m
        else: hi = m
    return f(lo)
def deckp(zf, fine=True):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); yi = y - CAP; b = min(ybw(x, zd), yi - 0.004)
        if not fine: return [(y, s - 0.006), (yi, s + 0.004), (b, zd + camber(x, b)), (0.0, zd + camber(x, 0.0))]
        return [(y, s - 0.006), (y - 0.013, s + 0.010), (yi + 0.012, s + 0.010), (yi, s - 0.002)] + [(lerp(yi, b, t), lerp(s, zd, t)) for t in (0.33, 0.67)] + [(b, zd + 0.045), (b - 0.014, zd + 0.014 + camber(x, b)), (b - 0.05, zd + camber(x, b))] + [((b - 0.05) * t, zd + camber(x, (b - 0.05) * t)) for t in (0.84, 0.67, 0.5, 0.33, 0.17, 0.0)]
    return f

C = {}
def colours():
    """a bright blue hull with a high white side over the fender, a white house under a blue visor, a light grey deck, bare aluminium
    round the stern, red hydraulic motors (paint zones: 1 the hull, 2 the visor, 3 the white side and the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.36, 0.075, 0.055), 0.12); w('boot', (0.88, 0.88, 0.85), 0.4); w('hull', (0.17, 0.49, 0.69), 0.62, 1); w('strake', (0.90, 0.905, 0.89), 0.5, 3); w('stripe', (0.90, 0.905, 0.89), 0.5)
    w('house', (0.90, 0.905, 0.89), 0.5, 3); w('visor', (0.12, 0.42, 0.62), 0.55, 2); w('roof', (0.80, 0.81, 0.80), 0.35, 3); w('mast', (0.90, 0.905, 0.89), 0.5, 3); w('inner', (0.84, 0.85, 0.84), 0.32); w('cap', (0.88, 0.885, 0.87), 0.4)
    w('deck', (0.50, 0.53, 0.54), 0.18, 4); w('nonslip', (0.40, 0.43, 0.44), 0.07, 4); w('tread', (0.26, 0.28, 0.29), 0.12); w('mat', (0.16, 0.17, 0.175), 0.10); w('lin', (0.66, 0.60, 0.50), 0.35); w('wood', (0.50, 0.31, 0.16), 0.35)
    w('steel', (0.74, 0.76, 0.78), 0.8, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.66, 0.68, 0.70), 0.55, 0, 0.7); w('galv', (0.56, 0.58, 0.60), 0.4, 0, 0.6)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.045, 0.045, 0.05), 0.25); w('gasket', (0.03, 0.03, 0.035), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5)
    w('cush', (0.13, 0.14, 0.16), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.86, 0.86, 0.83), 0.35); w('plot', (0.10, 0.36, 0.42), 0.8, emit=0.25)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.10, 0.30, 0.42), 0.4); w('rope', (0.10, 0.12, 0.13), 0.12); w('rope2', (0.72, 0.66, 0.50), 0.10)
    w('orange', (0.93, 0.36, 0.05), 0.4); w('red', (0.70, 0.075, 0.055), 0.5); w('pvc', (0.30, 0.52, 0.33), 0.35); w('crate', (0.10, 0.30, 0.52), 0.4); w('wire', (0.30, 0.31, 0.32), 0.5)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['house']

# ---------- the hull ----------
MARKS = [(6.6, 1, W + 0.26, 0.18), (2.25, -1, W + 0.24, 0.20), (5.3, 1, W + 0.24, 0.16), (6.2, -1, W + 0.26, 0.16)]
FREE = [(1.12, 0.46), (2.06, 0.46), (3.00, 0.46), (3.94, 0.46), (4.88, 0.46)]; ZFR, HFR = ZD + 0.078, 0.095      # the freeing ports: slots just under the fender
NOTCH = (0.86, ZD + 0.40); HAWSE = (9.95, W + 1.62)             # the stern's opening for the net and the ropes (half breadth, sill); the fairleads in the bows
HOLD = (4.25, 5.42, -0.45, 0.45); HC = 4.835
BIN = (2.94, 3.80, -1.86, -0.68, 0.74)                          # the catch bin to starboard beside the rope drums: x0, x1, y0, y1, the walls' height. 0.45 m of deck between it and the hatch: one walks round the hatch on both sides, and a tub of the plant's stands to port while she lands (lossing.test.mjs)
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, hull=('hull', 'strake'), marks=MARKS, rust=[x + l / 2 for x, l in FREE], work=[(4.45, -0.95, 0.7), (5.5, -1.05, 0.6), (3.5, -0.1, 0.8), (1.25, 0, 1.0), (3.6, 1.4, 0.8), (5.5, 1.3, 0.7), (2.2, 1.45, 0.6), (2.2, -1.4, 0.6)], grime=0.16)

def stations(fine):
    sp = [XA, XD0, X_KA - 0.02, X_KA, XS, XFD, XF]
    if not fine: return sorted(sp + [0.045, 0.30, 0.8, 2.6, 4.6, 5.72, 6.45, 6.80, 8.0, 9.1, 9.8, 10.55])
    sp += [0.008, 0.02, 0.036, 0.055, 0.08, 0.105, 0.17, 0.21, 0.26, 0.32, 0.39, 0.47, 0.56, 0.68] + [SW0 + (SW1 - SW0) * k / 12 for k in range(13)] + [10.36, 10.44, 10.51, 10.57, 10.62, 10.655]
    xs = [0.84 + 0.18 * i for i in range(53)]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.06 for s in sp)] + sp})
def hull_shell(M, fine=True):
    mats = {'t': C['hull'], 'b': C['hull'], 'w': C['strake']}; cp = [C['cap']] * 3; ins = cp + [C['inner']] * 5 + [C['deck']] * 6
    if not fine: q = [C['cap'], C['inner'], C['deck']]; K.shell(M, stations(False), lambda x: section(x, False), [(XA, XD0, lambda x: [flat(x)[0], (ysh(x) - CAP, zs(x) + 0.004), (0.0, zs(x) + 0.010)], [C['cap']] * 2, C['inner']), (XD0, XS, deckp(lambda x: ZD, False), q, C['inner']), (XS, XFD, deckp(ZS2, False), q, C['inner']), (XFD, XF, lambda x: [flat(x)[0], (0.0, zs(x) + 0.010)], [C['cap']])], xof, mats, {'w': 3}); return
    zones = [(XA, XD0, flat, cp + [C['cap']] * 2, C['inner']), (XD0, XS, deckp(lambda x: ZD), ins, C['inner']), (XS, XFD, deckp(ZS2), ins, C['inner']), (XFD, XF, flat, cp + [C['cap']] * 2)]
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
    y = lambda a, b: at_x(a, b, lambda p: y_out(p, b)); return V((-(y(X + 0.04, z) - y(X - 0.04, z)) / 0.08, sg, -(y(X, z + 0.04) - y(X, z - 0.04)) / 0.08)).normalized()
def on_side(X, z, sg, d=0.0): p = V((X, sg * at_x(X, z, lambda p: y_out(p, z)), z)); return p + nrm_out(X, z, sg) * d
def notch_ring(b, z0, top): return [(-b, z0 + 0.08), (-b + 0.025, z0 + 0.025), (-b + 0.08, z0), (b - 0.08, z0), (b - 0.025, z0 + 0.025), (b, z0 + 0.08), (b, top), (-b, top)]
OVAL = rr(0, 0, 0.26, 0.15, 0.072, 6)
def cutters():
    out = []
    for sg in (1, -1):
        for x0, l in FREE: xc = x0 + l / 2; out.append(((xc, sg * (side_y(xc, ZFR) + ybw(xc, ZFR)) / 2, ZFR), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HFR, 0.040, 5), 0.13))
        c = on_side(*HAWSE, sg); n = nrm_out(*HAWSE, sg); u = V((0, 0, 1)).cross(n).normalized(); out.append((c, u, n.cross(u), OVAL, 0.18))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.022, 14), 0.05))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.02), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.05, 3), 0.08))
    b, z0 = NOTCH; out.append(((0.06, 0, 0), (0, 1, 0), (0, 0, 1), notch_ring(b, z0, zs(0) + 0.2), 0.11))
    return out
def ease_plates(h):
    """the plating round the bow fairleads split fine, so the shade baked under their lips stays there (snurrevad15.py ease_plates); the new
    points are laid on the hull's own surface"""
    bm = bmesh.new(); bm.from_mesh(h.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=5e-4); bm.to_mesh(h.data); bm.free()
    key = lambda q: (round(q.x, 4), round(q.y, 4), round(q.z, 4)); old = {key(v.co) for v in h.data.vertices}
    bpyutil.ease_cut_fans(h, [(on_side(*HAWSE, sg), nrm_out(*HAWSE, sg), 0.20, 0.05) for sg in (1, -1)], step=0.045, reach=0.28)
    bpyutil.ease_cut_fans(h, [(on_side(*HAWSE, sg, -0.112), nrm_out(*HAWSE, sg), 0.20, 0.05) for sg in (1, -1)], step=0.05, reach=0.30, grid=True)   # (the bulwark's inside, seen from the wheel: in even rows)
    x0, x1, y0, y1 = HOLD; bpyutil.ease_cut_fans(h, [(V((x, y, deck_z(x, y))), V((0, 0, 1)), 0.11, 0.05) for x in (x0, x1) for y in (y0, y1)], step=0.07, reach=0.32)   # (and the deck at the hatch's corners)
    for v in h.data.vertices:
        if key(v.co) in old: continue
        y = at_x(v.co.x, v.co.z, lambda p: y_out(p, v.co.z))
        if abs(abs(v.co.y) - y) < 0.015: v.co.y = math.copysign(y, v.co.y)
def linings(A):
    s = C['steel']
    for sg in (1, -1):
        for x0, l in FREE: K.scupper(A, side_y, lambda x, z: ybw(x, z), x0 + l / 2, ZFR, l, HFR, sg, C, r=0.040)
        c = on_side(*HAWSE, sg); n = nrm_out(*HAWSE, sg); u = V((0, 0, 1)).cross(n).normalized(); w = n.cross(u); R = [c + u * a + w * b for a, b in OVAL]
        K.tube(A, [p + n * 0.002 for p in R], -n, 0.115, s); sweep(A, [c + u * a * 1.06 + w * b * 1.1 + n * 0.005 for a, b in OVAL], 0.020, s, 10, closed=True); sweep(A, [c + u * a * 1.06 + w * b * 1.1 - n * 0.112 for a, b in OVAL], 0.017, s, 8, closed=True)
    for x, sg, z, _ in MARKS: K.outlet(A, side_y, x, z, sg, C, r=0.022)
    # the stern's opening plated with stainless where the net and the ropes run
    b, z0 = NOTCH; zt = capz(0); q = notch_ring(b, z0, zt); q = [q[-1]] + q[:-1]
    for (ya, za), (yb_, zb_) in zip(q, q[1:]): A.poly([(-0.004, ya, za), (-0.004, yb_, zb_), (XD0 + 0.004, yb_, zb_), (XD0 + 0.004, ya, za)], s, V((0, -(zb_ - za), yb_ - ya)))
    for x, d in ((-0.003, -1), (XD0 + 0.003, 1)):
        w = 0.07; qo = [(-b - w, zt), (-b - w, z0 + 0.025), (-b - 0.015, z0 - w + 0.015), (-b + 0.06, z0 - w), (b - 0.06, z0 - w), (b + 0.015, z0 - w + 0.015), (b + w, z0 + 0.025), (b + w, zt)]
        for k in range(7): A.poly([(x, *q[k]), (x, *q[k + 1]), (x, *qo[k + 1]), (x, *qo[k])], s, (d, 0, 0))

def rub_strakes(A, fine):
    """the fender on the knuckle right round from the stem to the stern; under it one white half-round along the side; the stem bar"""
    X = [0.0, 0.008, 0.02, 0.036, 0.055, 0.08, 0.105, 0.13, 0.17, 0.21, 0.26, 0.32, 0.39, 0.47, 0.56, 0.68] + [0.95 + 0.33 * i for i in range(27)] + [9.75, 9.95, 10.12, 10.26, 10.38, 10.48, 10.56, 10.62, 10.668] if fine else [0.0, 0.21, 0.8, 2.8, 6.4, 8.4, 9.6, 10.3, 10.64]
    for sg in (1, -1):
        P = [V((-0.002, sg * y, zkn(0))) for y in ((0.0, 0.5, 1.0, 1.35) if fine else (0.0, 1.2))] + [V((x, sg * (ykn(x) - 0.002), zkn(x) + 0.004)) for x in X]
        def nr(i, P=P, sg=sg): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; return V((-(b.y - a.y) * sg, (b.x - a.x) * sg, 0)) if i > 0 else V((-1, 0, 0))
        K.dfender(A, P, nr, C['rubber'], 0.045, 0.040)
        if not fine: continue
        xs = [0.90 + 0.30 * i for i in range(29)]; f = lambda x: zkn(x) - lerp(0.385, 0.26, ss(3.0, 9.3, x))
        sweep(A, [(x, sg * (side_y(x, f(x)) - 0.004), f(x)) for x in xs], 0.022, C['stripe'], prof=[(-0.026, -0.004), (-0.022, 0.010), (-0.009, 0.018), (0.009, 0.018), (0.022, 0.010), (0.026, -0.004)], up=(0, sg, 0))
    if fine:
        z1 = zs(XF); low = [V((x, 0, kb(x) - 0.004)) for x in [8.6 + 0.1 * k for k in range(21)]] + [V((XF, 0, zkn(XF)))]; cut = lambda z: next(a.lerp(b, (z - a.z) / (b.z - a.z)) for a, b in zip(low, low[1:]) if a.z - 1e-5 <= z <= b.z + 1e-5)
        for za, zb_, m in ((low[0].z, Z_AF, 'af'), (Z_AF, Z_BT, 'boot'), (Z_BT, zkn(XF), 'hull')): sweep(A, [cut(za)] + [p for p in low if za + 0.01 < p.z < zb_ - 0.01] + [cut(zb_)], 0.024, C[m], 10)
        sweep(A, [(xof(XF, z), 0, z) for z in (zkn(XF), lerp(zkn(XF), z1, 0.5), z1 - 0.01)], 0.024, C['strake'], 10)


# ---------- the wheelhouse forward: seven panes round a front that rakes aft, a blue visor, the roof carried aft over the door ----------
WX0, WX1, WY = 6.15, 8.68, 1.30; Z0 = ZS + 0.05; ZKN = Z0 + 0.92; RAKE = 0.25; XC = 7.90
PLAN = [(WX0, -WY), (XC, -WY), (8.42, -1.02), (WX1, -0.52), (WX1, 0.52), (8.42, 1.02), (XC, WY), (WX0, WY)]
H = K.House(PLAN, Z0, ZS - 0.03, Z0 + 0.98, Z0 + 1.72, Z0 + 1.98, lean=lambda x, z: -RAKE * max(0.0, z - ZKN) * max(0.0, min(1.0, (x - 7.1) / (XC - 7.1))))
DU = (0.30, 0.95); DZ = 1.84; OVER, BRIM_H, AFT_O = 0.16, 0.20, 0.52; DY = WY - sum(DU) / 2      # the door in the after wall, to port of the middle
def panes():
    a, b = H.zs, H.zh; r = 0.10; n = lambda i, m=0.06: ('win', m, H.len(i) - m, a, b, r); ls = H.len(0); m = H.len(3) / 2; side = [('win', 0.16, 0.74, a, b, r), ('win', 0.88, ls - 0.12, a, b, r)]
    return [side, [n(1)], [n(2)], [('win', 0.05, m - 0.045, a, b, r), ('win', m + 0.045, 2 * m - 0.05, a, b, r)], [n(4)], [n(5)], [('win', ls - w[2], ls - w[1], *w[3:]) for w in reversed(side)], [('door', DU[0], DU[1], Z0 + 0.002, Z0 + DZ), ('win', 1.26, 2.12, a - 0.04, b, r)]]
EXTRA = []; SKIP = (7.50, -0.30); WHEEL_Y = -0.30; XCON = 8.00; SCR = [(-0.02, 0.28, 0.12, 0.92), (0.33, 0.54, 0.20, 0.86)]; EXH = (6.72, 1.00); SEATX = 7.10
def house(A, G, fine=True):
    s = C['steel']; K.windows(A, G, H, panes(), C['house'], C['lin'], C['gasket'], C['glass'], fine, zk=ZKN); A.poly([(x, y, Z0) for x, y in H.inner()], C['tread'], (0, 0, 1))
    if fine: K.door(A, G, H, 7, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, handle=1)
    else: K.door_leaf(A, G, H, 7, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, fine=False)
    top = [(p[0] + H.lean(p[0], H.zr) - (AFT_O if p[0] < WX0 + 0.01 else 0), p[1]) for p in PLAN]
    crown = K.mould_roof(A, top, H.zr, BRIM_H, 0.06, C['visor'], C['roof'], C['lin'], over=OVER, r=[0.10, 0.26, 0.26, 0.26, 0.26, 0.26, 0.26, 0.10], fine=fine)
    pt, n = K.helm(A, Z0, XCON, -0.60, 0.60, WHEEL_Y, C, fine, EXTRA, xw=8.55, scr=SCR)
    if not fine: return crown
    for ya, yb, ta, tb in SCR: q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4; A.poly([c + (p - c) * 0.80 + n * 0.0152 for p in q], C['plot'], n)
    F.helm_seat(A, (SEATX, SKIP[1], Z0), (1, 0, 0), 0.75, s, C['cush']); K.headliner(A, 7.90, 8.08, -0.66, 0.66, H.zr, C)
    rbox(A, 6.98, 7.74, 0.72, 1.22, Z0 + 0.002, Z0 + 0.42, C['lin'], 0.014); rbox(A, 6.99, 7.73, 0.73, 1.21, Z0 + 0.42, Z0 + 0.50, C['cush'], 0.020); rbox(A, 6.99, 7.09, 0.73, 1.21, Z0 + 0.50, Z0 + 0.84, C['cush'], 0.020)       # the seat for the other man, to port
    rbox(A, 6.27, 7.00, -1.22, -0.76, Z0 + 0.002, Z0 + 0.84, C['lin'], 0.014); rbox(A, 6.26, 7.01, -1.225, -0.75, Z0 + 0.835, Z0 + 0.865, C['wood'], 0.008)                                                       # the galley's bench aft to starboard
    for w_, us in ((3, (0.27, 0.77)), (2, (H.len(2) / 2,)), (4, (H.len(4) / 2,)), (1, (H.len(1) / 2,)), (5, (H.len(5) / 2,))): K.wipers(A, H, [(w_, u, u + (0.10 if w_ < 4 else -0.10)) for u in us], C)
    for sg in (1, -1):                                          # the grab rail along each side under the panes, on its brackets
        for x in (6.36, 7.05, 7.74): sweep(A, [(x, sg * (WY - 0.004), H.zs - 0.15), (x, sg * (WY + 0.056), H.zs - 0.15)], 0.009, s, 8); K.foot(A, (x, sg * (WY - 0.001), H.zs - 0.15), 0.024, s, (0, sg, 0))
        sweep(A, [(6.24, sg * (WY + 0.056), H.zs - 0.15), (7.86, sg * (WY + 0.056), H.zs - 0.15)], 0.016, s, 10)
        F.prism_side(A, [(WX0 + 0.004, H.zr - 0.30), (WX0 + 0.004, H.zr - 0.004), (WX0 - 0.42, H.zr - 0.004), (WX0 - 0.42, H.zr - 0.035)], sg * (WY - 0.075) - 0.012, sg * (WY - 0.075) + 0.012, C['house'])          # the knee under the roof's after end
    R = [(6.98, 1.10), (7.55, 1.10), (7.98, 0.80), (8.18, 0.36)]; R = R + [(x, -y) for x, y in reversed(R)]; railing(A, [(x, y, crown(x, y) - 0.004) for x, y in R], 0.28, s, r=0.015, rp=0.012, br=0.14)
    K.louvre(A, (WX0, WY - 1.70, Z0 + 0.36), (-1, 0, 0), (0, 1, 0), 0.30, 0.26, C['house'], C['dark'])
    lathe(A, (WX0 - 0.004, DY, H.zr - 0.055), (-1, 0, 0), [(0, 0.036), (0.030, 0.036), (0.036, 0.030), (0.052, 0.018)], C['lens'], 16)                # the lamp over the door
    K.hose_hank(A, WX0, -1.10, Z0 + 0.60, C, R=0.15)
    # the exhaust up through the roof in its lagging, its collar, two bands and the flap
    ex, ey = EXH; zr = crown(ex, ey); lathe(A, (ex, ey, zr - 0.006), (0, 0, 1), [(0, 0.13), (0.015, 0.13), (0.03, 0.105), (0.055, 0.092)], C['galv'], 20); lathe(A, (ex, ey, zr + 0.03), (0, 0, 1), [(0, 0.074), (0.56, 0.074), (0.57, 0.056), (0.92, 0.056), (0.92, 0.048), (0.84, 0.046)], [C['alu'], C['alu'], C['galv'], C['galv'], C['black']], 20)
    for z in (0.14, 0.34, 0.53): F.atorus(A, (ex, ey, zr + 0.03 + z), (0, 0, 1), 0.074, 0.006, lambda a: s, seg=20, rseg=5)
    obox(A, (ex - 0.024, ey, zr + 0.985), V((0.058, 0, 0.033)), V((0, 0.061, 0)), V((-0.002, 0, 0.004)), C['galv'])
    return crown


# ---------- the trunk cabin before the house: low, rounded, two portholes a side, a hatch and grab rails ----------
TX0, TX1 = 8.58, 9.60; TPL = [(TX0, -0.74), (9.16, -0.64), (TX1, -0.34), (TX1, 0.34), (9.16, 0.64), (TX0, 0.74)]; ZT = K.smooth([(TX0, W + 1.47), (TX1, W + 1.52)])
def trunk(A, G, fine=True):
    m = C['house']; s = C['steel']; n = 5 if fine else 1; ring = lambda o, z: [(x, y, z(x, y)) for x, y in K.round_plan(offset_poly(TPL, o), [0.03, 0.28, 0.20, 0.20, 0.28, 0.03], n)]; top = lambda x, y, d=0.0: ZT(x) + 0.045 * (1 - (y / 0.75) ** 2) - d
    R = [ring(0.012, lambda x, y: z_deck(x) - 0.02), ring(0.010, lambda x, y: z_deck(x) + 0.05), ring(0.0, lambda x, y: z_deck(x) + 0.06), ring(-0.03, lambda x, y: top(x, y, 0.075))] + ([ring(-0.045, lambda x, y: top(x, y, 0.035)), ring(-0.075, lambda x, y: top(x, y, 0.010))] if fine else []) + [ring(-0.12, top)]
    F.loft(A, R, lambda i: m, cap0=False, cap1=False, out=lambda mid, c: V((mid.x - c.x, mid.y - c.y, 0.3)))
    last = R[-1]; cx = 9.05; TR = [last] + [[(cx + (x - cx) * k, y * k, top(cx + (x - cx) * k, y * k)) for x, y, _ in last] for k in ((0.75, 0.5, 0.25) if fine else (0.5,))]; F.loft(A, TR, lambda i: C['roof'], cap0=False, cap1=True, out=lambda mid, c: V((0, 0, 1)))
    if not fine: return
    for sg in (1, -1):
        for x in (8.80,):                                       # the porthole: a steel ring with its bolts, the pane inside it
            t = (x - TX0) / (9.16 - TX0); y = lerp(0.74, 0.64, t) - 0.012; z = (z_deck(x) + top(x, 0.7)) / 2 + 0.01; nr = V((0.17, sg * 1.0, 0.05)).normalized(); c = V((x, sg * y, z)); lathe(A, c - nr * 0.01, nr, [(0, 0.112), (0.022, 0.112), (0.030, 0.104), (0.030, 0.088), (0.014, 0.084)], s, 28); u = nr.cross(V((0, 0, 1))).normalized(); w = u.cross(nr); G.poly([c + nr * 0.008 + u * (0.085 * math.cos(a)) + w * (0.085 * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]], C['glass'], nr)
            for k in range(6): a = math.pi / 6 + k * math.pi / 3; lathe(A, c + nr * 0.019 + (u * math.cos(a) + w * math.sin(a)) * 0.099, nr, [(0, 0.008), (0.006, 0.008), (0.009, 0.004)], s, 6)
        K.rail(A, [(x, sg * lerp(0.60, 0.50, (x - 8.75) / 0.45), top(x, 0.55) - 0.002) for x in (8.75, 8.98, 9.20)], 0.07, s, r=0.012, rp=0.010, br=0.05, base=0.022)
    zz = top(9.10, 0) + 0.02; rbox(A, 8.84, 9.34, -0.25, 0.25, zz - 0.06, zz + 0.012, C['alu'], 0.012); F.hatch_lid(A, 8.87, 9.31, -0.22, 0.22, zz + 0.026, C['glass'], s, t=0.016)


# ---------- the main mast on the roof: its two raking legs, the radar's shelf, the fishing lights on their arm, the long derrick aft ----------
MX = 6.62; ZM = H.zr + BRIM_H; ZMH = W + 6.14; WHITE = (MX, 0.0, ZMH + 0.10); LAMP = (7.60, H.zr - 0.115); ZPL = W + 3.98; RXY = (MX + 0.40, 0.0); FISH = (MX + 0.38, W + 5.89, W + 4.86)
BOOM = (V((MX - 0.14, 0, ZM + 0.32)), V((3.56, -0.62, W + 5.02)))
AMX, AMY, ZAM = 1.27, -1.62, W + 5.36                            # the after mast on the tower: its foot, its top
def lamp(A, c, m, fine, kind='all', sg=1):
    if fine and kind == 'all': F.allround_lantern(A, c, m, C['gasket'], R=0.04, H=0.08)
    elif fine: F.side_lantern(A, c, (1, 0, 0), (0, sg, 0), m, C['gasket'], C['black'], R=0.032, H=0.052)
    else: lathe(A, V(c) - V((0, 0, 0.05)), (0, 0, 1), [(0, 0.05), (0.10, 0.05)], m, 5)
def tackle(A, a, zh, m, r=0.05):
    """a wooden block under a, the fall down to the hook's block at zh, the hook"""
    a = V(a); c = a - V((0, 0, 0.10)); hk = V((a.x, a.y, zh)); w = C['wood']
    for q in (c, hk): lathe(A, q + V((0, -0.024, 0)), (0, 1, 0), [(0, r), (0.004, r + 0.006), (0.044, r + 0.006), (0.048, r)], w, 18)
    sweep(A, [a, c + V((0, 0, r))], 0.008, C['steel'], 6)
    for o in (-0.016, 0.016): sweep(A, [c + V((o * 2, 0, -0.03)), hk + V((o * 2, 0, 0.03))], 0.006, m, 6)
    sweep(A, bend([hk - V((0, 0, r)), hk - V((0, 0, 0.12)), hk - V((0.055, 0, 0.17)), hk - V((0.085, 0, 0.10))], 0.03), 0.010, C['steel'], 8)
def mast(A, crown, fine=True):
    m = C['mast']; s = C['steel']; z0 = crown(MX, 0) - 0.01; n = 14 if fine else 5
    lathe(A, (MX, 0, z0), (0, 0, 1), [(0, 0.17), (0.022, 0.17), (0.030, 0.11), (0.10, 0.085)], m, 20 if fine else 6)
    lathe(A, (MX, 0, z0 + 0.02), (0, 0, 1), [(0, 0.078), (1.60, 0.070), (2.45, 0.050), (ZMH - z0 - 0.02, 0.038)], m, n); lamp(A, WHITE, C['lampW'], fine)
    a, b = BOOM; d = (b - a).normalized(); acyl(A, a, b, 0.050, lambda q: m, seg=n, r1=0.036); sweep(A, [b - d * 0.05 + V((0, 0, 0.035)), (MX - 0.045, 0, ZMH - 0.16)], 0.007, C['wire'], 5)
    for sg in (1, -1): sweep(A, [(5.98, sg * 0.98, crown(5.98, 0.98) - 0.004), (MX - 0.04, sg * 0.045, ZM + 1.82)], 0.030, m, 10 if fine else 4)      # the two raking legs
    rbox(A, MX - 0.02, RXY[0] + 0.30, -0.28, 0.28, ZPL - 0.030, ZPL, m, 0.008 if fine else 0.0)
    sweep(A, [(FISH[0], 0, FISH[2] - 0.20), (FISH[0], 0, FISH[1] - 0.09)], 0.018, m, 8 if fine else 4)
    for z, l, dx in ((FISH[1], C['lampR'], 0.0), (FISH[2], C['lampW'], 0.09)): lamp(A, (FISH[0] + dx, 0, z), l, fine)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):           # the side lights on the house under the visor, a black screen behind
        y = WY - 0.004; rbox(A, LAMP[0] - 0.19, LAMP[0] + 0.06, min(sg * y, sg * (y + 0.014)), max(sg * y, sg * (y + 0.014)), LAMP[1] - 0.062, LAMP[1] + 0.062, C['gasket'], 0.004 if fine else 0.0); lamp(A, (LAMP[0], sg * (y + 0.054), LAMP[1]), l, fine, 'side', sg)
    top = V((MX, 0, ZMH - 0.06)); aft = V((AMX, AMY, ZAM - 0.05)); sweep(A, [aft.lerp(top, k / 6) - V((0, 0, 0.10 * math.sin(math.pi * k / 6))) for k in range(7)], 0.006, C['wire'], 5 if fine else 3)              # the line between the two mastheads
    if not fine: return
    for sg in (1, -1): F.prism_side(A, [(MX + 0.05, ZPL - 0.028), (RXY[0] + 0.20, ZPL - 0.028), (MX + 0.05, ZPL - 0.32)], sg * 0.055 - 0.006, sg * 0.055 + 0.006, m); K.foot(A, (5.98, sg * 0.98, crown(5.98, 0.98) - 0.006), 0.060, m)
    for z, dx in ((FISH[2] - 0.12, 0.09), (FISH[1] - 0.20, 0.0)): sweep(A, [(MX + 0.03, 0, z), (FISH[0], 0, z)], 0.015, m, 8)
    sweep(A, [(FISH[0], 0, FISH[2] - 0.12), (FISH[0] + 0.09, 0, FISH[2] - 0.12), (FISH[0] + 0.09, 0, FISH[2] - 0.06)], 0.011, m, 8)
    rbox(A, MX - 0.21, MX - 0.06, -0.060, 0.060, ZM + 0.25, ZM + 0.39, C['galv'], 0.010); lathe(A, (MX - 0.14, 0, ZM + 0.20), (0, 0, 1), [(0, 0.024), (0.23, 0.024), (0.24, 0.014)], s, 12)                    # the gooseneck
    # the derrick's lifting winch on the mast, red, its wire out along the boom; the two guys; the tackle over the bin
    lathe(A, (MX - 0.17, -0.11, ZM + 0.66), (0, 1, 0), [(0, 0.03), (0.0, 0.085), (0.010, 0.085), (0.012, 0.045), (0.208, 0.045), (0.210, 0.085), (0.22, 0.085), (0.22, 0.03)], C['galv'], 20); lathe(A, (MX - 0.17, -0.075, ZM + 0.66), (0, 1, 0), [(0, 0.04), (0, 0.062)] + [(0.008 * k, 0.062 + (0.005 if k % 2 else 0.0)) for k in range(1, 18)] + [(0.144, 0.04)], C['wire'], 14)
    lathe(A, (MX - 0.17, 0.115, ZM + 0.66), (0, 1, 0), [(0, 0.060), (0.05, 0.060), (0.06, 0.045), (0.15, 0.045), (0.155, 0.0)], C['red'], 18); rbox(A, MX - 0.12, MX - 0.05, -0.12, 0.12, ZM + 0.59, ZM + 0.73, m, 0.006)
    sweep(A, [(MX - 0.20, -0.02, ZM + 0.715), b - d * 0.10 + V((0, 0, 0.055))], 0.005, C['wire'], 5); tackle(A, b - d * 0.05 + V((0, 0, -0.035)), ZD + 2.40, C['rope2'])
    for e in ((WX0 - 0.10, 0.98, crown(6.05, 0.98)), (2.94, -(ysh(2.94) - 0.052), capz(2.94) + 0.34)): sweep(A, [b - d * 0.09, e], 0.006, C['rope2'], 5)
    # the steps, the crosstree with its aerials, the lights aft, the horn, the searchlight
    for k in range(5): z = ZM + 0.95 + 0.30 * k; w = 0.15; sweep(A, bend([(MX + 0.05, -w / 2 - 0.02, z), (MX + 0.16, -w / 2 - 0.02, z), (MX + 0.16, w / 2 + 0.02, z), (MX + 0.05, w / 2 + 0.02, z)], 0.04), 0.009, s, 8) if abs(z - ZPL) > 0.16 and abs(z - FISH[2] + 0.12) > 0.05 else None
    zc = ZM + 2.30; sweep(A, [(MX - 0.01, -0.58, zc), (MX - 0.01, 0.58, zc)], 0.018, m, 8)
    for y, h in ((0.55, 1.70), (-0.55, 1.35)): F.whip(A, (MX - 0.01, y, zc + 0.01), h, C['board'], r0=0.013, r1=0.005, m_joint=s, m_foot=s)
    F.gps(A, (MX - 0.01, 0.32, zc + 0.01), C['board'], r=0.055, h=0.09, m_post=s); F.gps(A, (MX - 0.01, -0.32, zc + 0.01), C['board'], r=0.042, h=0.13, m_post=s)
    for y in (0.16, -0.16): K.flood(A, (MX - 0.15, y, ZM + 1.40), (-1, 0, -0.75), C)
    sweep(A, [(MX - 0.075, -0.20, ZM + 1.455), (MX - 0.075, 0.20, ZM + 1.455)], 0.013, m, 8)
    F.searchlight(A, (7.98, 0.0, crown(7.98, 0) - 0.006), (1, 0, -0.05), 0.105, C['galv'], C['lens'], C['galv']); K.horn(A, (7.44, 0.84, crown(7.44, 0.84) + 0.085), 0.32, s); sweep(A, [(7.50, 0.84, crown(7.50, 0.84) - 0.004), (7.50, 0.84, crown(7.50, 0.84) + 0.075)], 0.009, s, 6)
    for y in (-0.80, 0.80): K.flood(A, (WX0 - AFT_O - OVER + 0.08, y, H.zr - 0.090), (-1, 0, -0.4), C, H.zr - 0.03)


# ---------- the seine's own machinery: the tower and the gallows with the net drum, the rope drums on one axle, the blocks over the stern ----------
GX, GY, ZTW, ZXB = 1.27, 1.86, ZD + 1.985, ZD + 2.075            # the gallows' x, the port post's y, the tower's top, the beam's middle
TW = (0.99, 1.55, -1.87, -1.39)                                  # the tower in the starboard quarter: x0, x1, y0, y1
NDR = {'at': (GX, 0.0, ZD + 2.80), 'r': 0.55, 'core': 0.11, 'hw': 0.85}
RDR = {'x': 2.12, 'z': ZD + 0.70, 'r': 0.575, 'core': 0.11, 'w': 0.66, 'gap': 0.12, 'yc': 0.20}
def rdr_at(sg): return (RDR['x'], RDR['yc'] + sg * (RDR['w'] + RDR['gap']) / 2, RDR['z'])
BLK = (0.42, 0.62, ZD + 2.07); XSP, ZSP = 2.98, ZD + 0.94        # the rope blocks (the sheave's middle); the spooling gear's bars
def net_drum(A, fine=True):
    """the net's drum about the origin, its axle along y: the barrel with its lashing bars, two open flanges of pipe with a plate round the hub"""
    s = C['steel']; r, c, w = NDR['r'], NDR['core'], NDR['hw']; seg = 26 if fine else 9
    lathe(A, (0, -w, 0), (0, 1, 0), [(0, c), (2 * w, c)], s, seg, caps=False)
    if not fine: [lathe(A, (0, sg * w - 0.01, 0), (0, 1, 0), [(0, 0.27), (0.02, 0.27)], s, 8) for sg in (1, -1)]
    for sg in (1, -1):
        if fine: lathe(A, (0, sg * w, 0), (0, sg, 0), [(-0.010, c - 0.01), (-0.010, 0.25), (0.0, 0.258), (0.010, 0.25), (0.010, 0.19), (0.010, 0.13), (0.010, 0.085), (0.045, 0.075), (0.045, 0.042), (0.095, 0.042)], s, seg)
        F.atorus(A, (0, sg * w, 0), (0, 1, 0), r - 0.021, 0.021, lambda a: s, seg=32 if fine else 10, rseg=7 if fine else 3)
        if not fine: continue
        F.atorus(A, (0, sg * w, 0), (0, 1, 0), 0.39, 0.011, lambda a: s, seg=32, rseg=6)
        for k in range(6): a = 2 * math.pi * (k + 0.5) / 6; e = V((math.cos(a), 0, math.sin(a))); sweep(A, [e * 0.23 + V((0, sg * w, 0)), e * (r - 0.028) + V((0, sg * w, 0))], 0.015, s, 8)
        for k in range(6): a = 2 * math.pi * k / 6; lathe(A, V((math.cos(a) * 0.155, sg * (w + 0.009), math.sin(a) * 0.155)), (0, sg, 0), [(0, 0.014), (0.010, 0.014), (0.013, 0.008)], C['galv'], 6)
    if fine:
        for k in range(4): a = math.pi / 2 * k + 0.4; e = V((math.cos(a), 0, math.sin(a))) * (c + 0.026); sweep(A, [e + V((0, -w + 0.05, 0)), e + V((0, w - 0.05, 0))], 0.010, s, 8); [sweep(A, [e * 0.8 + V((0, y, 0)), e + V((0, y, 0))], 0.010, s, 6) for y in (-0.5, 0.0, 0.5)]
def rope_drum(A, sg, fine=True):
    """a rope drum about the origin, its axle along y: solid flanges with a rolled rim, pressed ribs outside (sg: the side it stands on); the
    flange in rings, so the shade baked at the hub stays there"""
    s = C['steel']; r, c = RDR['r'], RDR['core']; w = RDR['w'] / 2; seg = 34
    lathe(A, (0, -w, 0), (0, 1, 0), [(0, c), (2 * w, c)], s, 20 if fine else 7, caps=False)
    if not fine: [lathe(A, (0, q * w - 0.012, 0), (0, 1, 0), [(0, r), (0.024, r)], s, 14) for q in (1, -1)]; return
    for q in (1, -1):
        lathe(A, (0, q * w, 0), (0, q, 0), [(0.0, c - 0.01), (0.0, 0.20), (0.0, 0.36), (0.0, r - 0.012), (0.010, r - 0.012), (0.010, 0.46), (0.010, 0.36), (0.010, 0.26), (0.010, 0.17), (0.010, 0.115), (0.022, 0.105), (0.022, 0.042), (0.048, 0.042)], s, seg)
        F.atorus(A, (0, q * (w + 0.005), 0), (0, 1, 0), r - 0.012, 0.014, lambda a: s, seg=seg, rseg=6)
        for k in range(8): a = 2 * math.pi * k / 8 + 0.2; e = V((math.cos(a), 0, math.sin(a))); f = V((-e.z, 0, e.x)); K.obb(A, e * 0.335 + V((0, q * (w + 0.016), 0)), e * 0.205, f * 0.005, V((0, 0.008, 0)), s, 0.002)
        lathe(A, V((0.27, q * (w - 0.001), 0.30)), (0, -q, 0), [(0, 0.036), (0.006, 0.036), (0.010, 0.026), (0.002, 0.022), (0.002, 0.0)], [s, s, s, C['dark']], 14)      # the shackle's eye where the rope's end is made fast
def block(A, c, R, hang, m=None, yaw=0.0):
    """a rope block, its sheave's middle at c and its axle along y: the grooved sheave between two red cheeks, the strap, the shackle up to hang;
    yaw: turned on the shackle toward where the rope goes"""
    n0 = len(A.bm.verts); s = C['steel']; m = m or C['red']; c = V(c); hw = 0.036
    lathe(A, c - V((0, hw * 0.8, 0)), (0, 1, 0), [(0, 0.025), (0.002, R), (0.010, R), (hw * 0.8, R - 0.028), (hw * 1.6 - 0.010, R), (hw * 1.6 - 0.002, R), (hw * 1.6, 0.025)], C['galv'], 24)
    for q in (1, -1):
        P = [(c.x + (R + 0.018) * math.cos(a), c.z + (R + 0.018) * math.sin(a)) for a in [math.pi * k / 10 - math.pi for k in range(11)]] + [(c.x + 0.055, c.z + R + 0.055), (c.x - 0.055, c.z + R + 0.055)]
        F.prism_side(A, P, c.y + q * hw, c.y + q * (hw + 0.008), m); lathe(A, (c.x, c.y + q * (hw + 0.007), c.z), (0, q, 0), [(0, 0.038), (0.010, 0.038), (0.015, 0.024)], s, 14)
    rbox(A, c.x - 0.04, c.x + 0.04, c.y - hw - 0.005, c.y + hw + 0.005, c.z + R + 0.028, c.z + R + 0.052, m, 0.005); z = c.z + R + 0.052; h = max(0.045, hang - z)
    sweep(A, bend([(c.x, c.y - 0.022, z), (c.x, c.y - 0.022, z + h), (c.x, c.y + 0.022, z + h), (c.x, c.y + 0.022, z)], 0.022, 4), 0.009, s, 8)
    if yaw:
        A.bm.verts.ensure_lookup_table(); ca, sa = math.cos(yaw), math.sin(yaw)
        for v in A.bm.verts[n0:]: dx, dy = v.co.x - c.x, v.co.y - c.y; v.co.x = c.x + dx * ca - dy * sa; v.co.y = c.y + dx * sa + dy * ca
RP = lambda d, w, r: rr(0, 0, w, d, r, 3) if r > 0.02 else [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]                       # a box section: d along the sweep's up, w across
def tower(A, fine=True):
    """the white equipment tower in the starboard quarter: it carries the gallows' beam and the after mast, the winches are worked from its
    forward side; the hydraulics are behind its door, the ventilation grille above"""
    x0, x1, y0, y1 = TW; m = C['house']; s = C['steel']; xc, yc = (x0 + x1) / 2, (y0 + y1) / 2; n = 4 if fine else 1; R = lambda o, z, c=0.0: [(xc + a, yc + b, z + (camber(xc, yc + b) if c else 0)) for a, b in rr(0, 0, x1 - x0 + 2 * o, y1 - y0 + 2 * o, 0.06, n)]
    F.loft(A, [R(0.0, ZD - 0.01, 1), R(0.0, ZTW - 0.02), R(-0.02, ZTW)], lambda i: m, cap0=False, cap1=True)
    lathe(A, (AMX, AMY, ZTW - 0.004), (0, 0, 1), [(0, 0.062), (ZAM - ZTW - 0.8, 0.052), (ZAM - ZTW, 0.030), (ZAM - ZTW + 0.03, 0.012)], C['mast'], 14 if fine else 5)
    if not fine: return
    rbox(A, x0 - 0.018, x1 + 0.018, y0 + 0.004, y1 + 0.018, ZD - 0.004, ZD + 0.075, C['alu'], 0.010)
    # the door on the inboard side in its rubber, two hinges, the lever; the grille over it
    dz0, dz1 = ZD + 0.16, ZD + 1.36; yd = y1 + 0.003; sweep(A, [(p, yd, q) for p, q in rr(xc, (dz0 + dz1) / 2, 0.43, dz1 - dz0, 0.06, 4)], 0.008, C['gasket'], 6, closed=True); rbox(A, xc - 0.205, xc + 0.205, y1 - 0.002, y1 + 0.012, dz0 + 0.010, dz1 - 0.010, m, 0.005)
    for z in (dz0 + 0.20, dz1 - 0.20): rbox(A, xc - 0.225, xc - 0.165, y1 + 0.010, y1 + 0.020, z - 0.03, z + 0.03, s, 0.003)
    lathe(A, (xc + 0.160, y1 + 0.011, ZD + 0.78), (0, 1, 0), [(0, 0.024), (0.010, 0.024), (0.016, 0.014)], s, 14); sweep(A, bend([(xc + 0.160, y1 + 0.022, ZD + 0.78), (xc + 0.160, y1 + 0.045, ZD + 0.78), (xc + 0.160, y1 + 0.045, ZD + 0.66)], 0.015), 0.009, s, 8)
    K.louvre(A, (xc, y1, ZD + 1.60), (0, 1, 0), (-1, 0, 0), 0.38, 0.28, m, C['dark'], k=6)
    # the valve block on the forward side with its five levers under a cover, the emergency stop, the hoses down and forward to the drums
    zv = ZD + 1.12; rbox(A, x1 - 0.004, x1 + 0.13, yc - 0.17, yc + 0.17, zv - 0.11, zv + 0.11, C['galv'], 0.012); K.obb(A, (x1 + 0.075, yc, zv + 0.150), (0.085, 0, -0.012), (0, 0.19, 0), (0.001, 0, 0.006), m, 0.003); [rbox(A, x1 - 0.002, x1 + 0.10, yc + q * 0.185 - 0.004, yc + q * 0.185 + 0.004, zv + 0.10, zv + 0.150, m, 0.002) for q in (1, -1)]
    for k in range(5): y = yc - 0.12 + 0.06 * k; lathe(A, (x1 + 0.13, y, zv), (1, 0, 0), [(-0.002, 0.018), (0.012, 0.018), (0.018, 0.010)], C['dark'], 12); sweep(A, [(x1 + 0.145, y, zv), (x1 + 0.205, y, zv + 0.10)], 0.006, s, 8); lathe(A, (x1 + 0.202, y, zv + 0.094), (0.5, 0, 1), [(0, 0.007), (0.007, 0.014), (0.024, 0.014), (0.031, 0.006)], C['red'] if k < 2 else C['black'], 12)
    lathe(A, (x1 - 0.002, yc + 0.11, ZD + 1.44), (1, 0, 0), [(0, 0.036), (0.020, 0.036), (0.022, 0.020), (0.036, 0.020), (0.038, 0.030), (0.052, 0.028)], [C['dark'], C['dark'], s, C['red'], C['red']], 16)
    for k in range(3): y = yc - 0.07 + 0.07 * k; sweep(A, bend([(x1 + 0.055, y, zv - 0.105), (x1 + 0.055, y, zv - 0.30), (x1 + 0.024, y, zv - 0.46), (x1 + 0.024, y, ZD + 0.05)], 0.07), 0.012, C['black'], 8)
    # the after mast: its foot, the stays to the rail fore and aft, the brace inboard to the beam, a crosstree with two lights and the aerial's foot
    m = C['mast']; lathe(A, (AMX, AMY, ZTW - 0.002), (0, 0, 1), [(0, 0.125), (0.014, 0.125), (0.02, 0.080), (0.09, 0.066)], m, 18)
    for x, y, zt in ((0.16, -(cap_y(0.16)), 0.30), (2.70, -cap_y(2.70), 0.30)): e = V((x, y, capz(x) + ALH)); t = V((AMX, AMY, ZAM - zt)); d = (t - e).normalized(); sweep(A, [e, t], 0.006, C['wire'], 5); sweep(A, [e + d * 0.03, e + d * 0.21], 0.012, s, 8)
    zb_ = ZTW + 0.98; sweep(A, [(AMX, AMY, zb_), (AMX, -1.14, ZXB + 0.09)], 0.024, m, 10); sweep(A, [(AMX - 0.03, AMY - 0.30, ZAM - 0.72), (AMX - 0.03, AMY + 0.30, ZAM - 0.72)], 0.014, m, 8)
    for q in (1, -1): K.flood(A, (AMX - 0.03 + q * 0.07, AMY + q * 0.24, ZAM - 0.80), (q, 0, -0.8), C, ZAM - 0.73)
    F.whip(A, (AMX - 0.03, AMY + 0.285, ZAM - 0.71), 1.05, C['board'], r0=0.011, r1=0.004, m_joint=s, m_foot=s)
def gallows(A, fine=True):
    """the gallows over the stern: the beam from the tower to the port post, the net drum's bearings on it, two arms aft with the rope blocks"""
    m = C['mast']; s = C['steel']; b = 0.03 if fine else 0.0; zr = NDR['at'][2]; yb = NDR['hw'] + 0.070; zt = ZXB + 0.088
    lathe(A, (GX, GY, ZD + 0.004), (0, 0, 1), [(0, 0.066), (ZXB - 0.08 - ZD, 0.066)], m, 16 if fine else 6); sweep(A, [(GX, -1.80, ZXB), (GX, GY + 0.085, ZXB)], 0.1, m, prof=RP(0.17, 0.18, b), up=(0, 0, 1))
    for sg in (1, -1):
        F.prism_side(A, [(GX - 0.20, zt - 0.004), (GX + 0.20, zt - 0.004), (GX + 0.060, zr + 0.045), (GX + 0.036, zr + 0.068), (GX - 0.036, zr + 0.068), (GX - 0.060, zr + 0.045)], sg * yb - 0.011, sg * yb + 0.011, m)
        sweep(A, [(GX - 0.05, sg * BLK[1], ZXB + 0.02), (BLK[0] - 0.06, sg * BLK[1], ZD + 2.345)], 0.1, m, prof=RP(0.075, 0.075, 0.021 if fine else 0.0), up=(0, 0, 1))
    if not fine: return
    K.foot(A, (GX, GY, ZD + 0.012), 0.075, m); rbox(A, GX - 0.13, GX + 0.13, GY - 0.12, GY + 0.055, ZD - 0.002, ZD + 0.020, m, 0.005); [F.prism_side(A, [(GX + d * 0.055, ZD + 0.016), (GX + d * 0.12, ZD + 0.016), (GX + d * 0.055, ZD + 0.20)], GY - 0.006, GY + 0.006, m) for d in (1, -1)]
    sweep(A, [(GX, GY - 0.02, ZD + 1.52), (GX, GY - 0.46, ZXB - 0.075)], 0.026, m, 10); sweep(A, [(GX + 0.04, GY, ZD + 1.72), (GX + 0.66, cap_y(1.93), capz(1.93) + ALH + 0.012)], 0.026, m, 10); K.foot(A, (GX + 0.66, cap_y(1.93), capz(1.93) + ALH + 0.012), 0.042, m)
    for sg in (1, -1):
        lathe(A, (GX, sg * (yb + 0.010), zr), (0, sg, 0), [(0, 0.082), (0.030, 0.082), (0.042, 0.070), (0.042, 0.046)], C['galv'], 20); K.obb(A, (GX, sg * (yb + 0.060), zt + 0.19), (0.010, 0, 0), (0, 0.052, 0), (0, 0, 0.17), m, 0.004)
        q = rope_line(sg); block(A, (BLK[0], sg * BLK[1], BLK[2]), 0.120, ZD + 2.300, yaw=math.atan2(q[1].y - q[0].y, q[1].x - q[0].x)); K.obb(A, (BLK[0], sg * BLK[1], ZD + 2.285), (0.040, 0, 0), (0, 0.008, 0), (0, 0, 0.034), m, 0.003)
    # the net drum's motor and gear on the port bearing, red; the hoses along the beam to the tower
    y = yb + 0.050; lathe(A, (GX, y, zr), (0, 1, 0), [(0, 0.105), (0.08, 0.105), (0.092, 0.092), (0.104, 0.076), (0.25, 0.076), (0.262, 0.060), (0.262, 0.0)], C['red'], 22); K.obb(A, (GX, y + 0.195, zr + 0.084), (0.044, 0, 0), (0, 0.036, 0), (0, 0, 0.024), C['dark'], 0.005)
    for k in (0, 1): x = GX - 0.024 + 0.048 * k; sweep(A, bend([(x, y + 0.195, zr + 0.10), (x, y + 0.195, zr + 0.19), (x, y + 0.40, zr + 0.13), (x, y + 0.40, zt + 0.016), (x, y + 0.10, zt + 0.016)], 0.09), 0.012, C['black'], 8)
    for k in (0, 1): sweep(A, bend([(GX - 0.024 + 0.048 * k, y + 0.10, zt + 0.016), (GX + 0.115, y + 0.02, ZXB + 0.06 - 0.03 * k), (GX + 0.106, -1.30, ZXB + 0.05 - 0.03 * k)], 0.05), 0.012, C['black'], 8)
    # the pipe between the arms' ends with the stern light, the lights over the stern and over the deck
    xe, ze = BLK[0] - 0.05, ZD + 2.385; sweep(A, [(xe, -0.74, ze), (xe, 0.74, ze)], 0.022, m, 10)
    F.stern_lantern(A, (xe - 0.085, 0, ze + 0.045), (-1, 0, 0), C['lampW'], C['gasket'], R=0.036, H=0.06); K.obb(A, (xe - 0.045, 0, ze + 0.030), (0.018, 0, 0), (0, 0.034, 0), (0, 0, 0.040), C['galv'], 0.004)
    for y_ in (-0.36, 0.36): K.flood(A, (xe - 0.03, y_, ze - 0.075), (-1, 0, -0.9), C, ze - 0.01)
    for y_ in (-1.12, 1.40): K.flood(A, (GX + 0.16, y_, ZXB - 0.105), (1, 0, -0.8), C, ZXB - 0.03); sweep(A, [(GX + 0.07, y_, ZXB - 0.03), (GX + 0.165, y_, ZXB - 0.03)], 0.012, m, 6)

def rope_station(A, fine=True):
    """the bed of the two rope drums: three bearing frames of aluminium plate on two beams, a low drip coaming round it, the motor to
    starboard, the spooling gear before them with a traveller for each drum"""
    m = C['alu']; s = C['steel']; x, z, w, g, yc = RDR['x'], RDR['z'], RDR['w'], RDR['gap'], RDR['yc']; b = 0.008 if fine else 0.0; Y = [yc - g / 2 - w - 0.066, yc, yc + g / 2 + w + 0.066]
    for i, y in enumerate(Y):
        F.prism_side(A, [(x - 0.54, ZD + 0.02), (x + 0.90, ZD + 0.02), (x + 0.90, ZD + 0.34), (x + 0.42, ZD + 0.40), (x + 0.085, z + 0.055), (x + 0.045, z + 0.090), (x - 0.045, z + 0.090), (x - 0.085, z + 0.055), (x - 0.40, ZD + 0.36), (x - 0.54, ZD + 0.34)], y - 0.007, y + 0.007, m)
    for xb in (x - 0.55, x + 0.91): rbox(A, xb - 0.010, xb + 0.010, Y[0], Y[2], ZD + 0.015, ZD + 0.30, m, b)
    if not fine: return
    for y in Y:                                                 # the plates' flanged edges, the bearings
        sweep(A, [(p, y, q) for p, q in ((x - 0.56, ZD + 0.34), (x - 0.40, ZD + 0.36), (x - 0.085, z + 0.055), (x - 0.045, z + 0.090), (x + 0.045, z + 0.090), (x + 0.085, z + 0.055), (x + 0.42, ZD + 0.40), (x + 0.92, ZD + 0.34))], 0.02, m, prof=[(-0.022, -0.004), (0.022, -0.004), (0.022, 0.004), (-0.022, 0.004)], up=(0, 0, 1))
        lathe(A, (x, y - 0.026, z), (0, 1, 0), [(0, 0.055), (0.002, 0.075), (0.050, 0.075), (0.052, 0.055)], C['galv'], 20)
        rbox(A, x - 0.575, x + 0.935, y - 0.035, y + 0.035, ZD + 0.004, ZD + 0.024, m, 0.004)
    for xb in (x - 0.55, x + 0.91): sweep(A, [(xb, Y[0] - 0.02, ZD + 0.305), (xb, Y[2] + 0.02, ZD + 0.305)], 0.014, m, 8)
    y = Y[0] - 0.024; lathe(A, (x, y, z), (0, -1, 0), [(0, 0.12), (0.06, 0.12), (0.072, 0.10), (0.084, 0.072), (0.175, 0.072), (0.187, 0.056), (0.187, 0.0)], C['red'], 22); K.obb(A, (x, y - 0.130, z + 0.080), (0.042, 0, 0), (0, 0.034, 0), (0, 0, 0.022), C['dark'], 0.005)
    for k in (0, 1): sweep(A, bend([(x - 0.024 + 0.048 * k, y - 0.130, z + 0.095), (x - 0.024 + 0.048 * k, y - 0.130, z + 0.19), (x - 0.30 + 0.05 * k, y - 0.120, z + 0.02), (x - 0.42 + 0.05 * k, y - 0.10, ZD + 0.05), (x - 0.66, y - 0.10 - 0.05 * k, ZD + 0.03)], 0.10), 0.012, C['black'], 8)
    # the clutch lever of each drum by its bearing, the spooling gear: two bars across, the traveller with its two standing rollers, the chain case
    for y_, q in ((Y[2] + 0.030, 1), (Y[1], 1)): sweep(A, [(x + 0.10, y_, z - 0.02), (x + 0.16, y_, z + 0.26)], 0.010, s, 8); lathe(A, (x + 0.157, y_, z + 0.245), (0.2, 0, 1), [(0, 0.010), (0.008, 0.018), (0.040, 0.018), (0.050, 0.008)], C['red'], 12)
    for y_ in Y: sweep(A, bend([(x + 0.62, y_, ZD + 0.36), (XSP, y_, ZSP - 0.10)], 0.02), 0.020, m, 8); rbox(A, XSP - 0.045, XSP + 0.045, y_ - 0.014, y_ + 0.014, ZSP - 0.12, ZSP + 0.09, m, 0.005)
    for dz in (-0.050, 0.050): sweep(A, [(XSP, Y[0] - 0.05, ZSP + dz), (XSP, Y[2] + 0.05, ZSP + dz)], 0.014, C['chrome'], 10)
    for sg, o in ((1, 0.10), (-1, -0.12)):
        yt = rdr_at(sg)[1] + o; rbox(A, XSP - 0.045, XSP + 0.045, yt - 0.080, yt + 0.080, ZSP - 0.075, ZSP + 0.075, C['red'], 0.010)
        for d in (1, -1): lathe(A, (XSP - 0.014, yt + d * 0.044, ZSP + 0.072), (0, 0, 1), [(0, 0.024), (0.010, 0.024), (0.016, 0.016), (0.125, 0.016), (0.132, 0.024), (0.142, 0.024)], s, 14)
    F.prism_side(A, [(XSP + 0.04, ZSP - 0.05), (XSP + 0.04, ZSP + 0.05), (XSP - 0.04, ZSP + 0.07), (x + 0.02, z + 0.12), (x - 0.10, z + 0.04), (x - 0.08, z - 0.08), (x + 0.04, z - 0.11), (XSP - 0.06, ZSP - 0.08)], Y[2] + 0.050, Y[2] + 0.095, C['galv'])
ALH = 0.31; AX = 3.92                                            # the raised aluminium bulwark on the cap: its height, its forward end
def al_path(sg, fine=True):
    """its way along the middle of the cap from amidships aft, round the quarter and in along the transom to the stern's opening: the hull's
    own outline drawn in by half the cap"""
    X = [AX, 3.4, 2.8, 2.2, 1.6, 1.05, 0.80, 0.62, 0.48, 0.37, 0.28, 0.21, 0.15, 0.10, 0.06, 0.03, 0.012, 0.0] if fine else [AX, 2.8, 1.05, 0.48, 0.15, 0.0]; b = NOTCH[0] + 0.135
    O = [(x, ysh(x), capz(x)) for x in X] + [(0.0, y, capz(0.0)) for y in ((1.32, 1.18, b) if fine else (b,))]; P = []
    for i, (x, y, z) in enumerate(O): (xa, ya, _), (xb, yb_, _) = O[max(0, i - 1)], O[min(len(O) - 1, i + 1)]; l = math.hypot(xb - xa, yb_ - ya); P.append(V((x - (yb_ - ya) / l * 0.054, sg * (y + (xb - xa) / l * 0.054), z)))
    return P
def coaming(A, fine=True):
    """the aluminium plate that raises the bulwark round the stern to a metre over the deck: the plate, the pipe on its edge, its flange on
    the cap and its knees inside"""
    m = C['alu']; up = V((0, 0, 1))
    for sg in (1, -1):
        P = al_path(sg, fine); q = P[0].lerp(P[1], 0.42); B = [P[0], q] + P[1:]; T = [P[0] + up * 0.04, q + up * ALH] + [p + up * ALH for p in P[1:]]
        for s_ in (1, -1):                                      # the plate's two sides, each one strip
            R = []
            for i in range(len(B)): a, b = B[max(0, i - 1)], B[min(len(B) - 1, i + 1)]; o = V((b.y - a.y, -(b.x - a.x), 0)).normalized() * (0.004 * s_); R.append((A.v(B[i] + o), A.v(T[i] + o), o))
            for (a, b, o), (c, d, _) in zip(R, R[1:]): A.f([a, c, d, b], m, o)
        pipe = bend([P[0] - up * 0.004, P[0].lerp(P[1], 0.36) + up * ALH, T[2]], 0.09, 5 if fine else 1) + T[3:-1] + bend([T[-2].lerp(T[-1], 0.2), T[-1], P[-1] - up * 0.004], 0.07, 5 if fine else 1)[0:]; sweep(A, pipe, 0.021, m, 10 if fine else 4)
        if not fine: continue
        sweep(A, [p + up * 0.004 for p in P], 0.02, m, prof=[(-0.030, -0.004), (0.030, -0.004), (0.030, 0.004), (-0.030, 0.004)], up=(0, 0, 1))
        for x in (3.42, 2.86, 2.30, 1.74, 1.02, 0.60):          # (the knees on the cap's inner half)
            y = cap_y(x); K_ = lambda x_: [A.v((x_, sg * p, q_)) for p, q_ in ((y - 0.004, capz(x) + 0.004), (y - 0.046, capz(x) + 0.004), (y - 0.004, capz(x) + ALH - 0.05))]; a, b = K_(x - 0.005), K_(x + 0.005)
            A.f(a, m, (-1, 0, 0)); A.f(b, m, (1, 0, 0)); A.f([a[1], a[2], b[2], b[1]], m, (0, -sg, 0.2))
def net_pound(A, fine=True):
    """the pound over the stern for what does not go on the drum: aluminium boards in their channels right across forward of it, open to port"""
    m = C['alu']; xb = 0.85; y0, y1 = -1.835, 1.20
    for k in range(2): rbox(A, xb - 0.018, xb + 0.018, y0, y1, ZD + 0.030 + 0.215 * k, ZD + 0.238 + 0.215 * k, m, 0.006 if fine else 0.0)
    if not fine: return
    for y in (y0 + 0.02, -0.62, 0.62, y1): rbox(A, xb - 0.036, xb + 0.036, y - 0.024, y + 0.024, deck_z(xb, y) - 0.004, ZD + 0.50, C['galv'], 0.005)
    for sg in (1, -1):
        for z in (0.20, 0.42): sweep(A, [(x, sg * (yin(x, ZD + z) - 0.012), ZD + z) for x in (0.30, 0.40, 0.55, 0.70, 0.86)], 0.02, C['wood'], prof=[(-0.050, -0.010), (-0.050, 0.008), (-0.044, 0.014), (0.044, 0.014), (0.050, 0.008), (0.050, -0.010)], up=(0, -sg, 0))


# ---------- the bin, the table, and what stands on the decks ----------
def bin_(A, fine=True):
    """the bin the bag is emptied in: aluminium plate with a rolled rim and ribs outside, a green lining, the gate forward to the bleeding tub"""
    x0, x1, y0, y1, h = BIN; g = C['alu']; t = 0.018
    if not fine:
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; A.poly([(x, y, ZD + h * 0.5) for x, y in q], C['pvc'], (0, 0, 1))
        for (xa, ya), (xb, yb_) in zip(q, q[1:] + q[:1]): [A.poly([(xa, ya, ZD), (xb, yb_, ZD), (xb, yb_, ZD + h), (xa, ya, ZD + h)], g, (sg * (yb_ - ya), -sg * (xb - xa), 0)) for sg in (1, -1)]
        return
    z0 = ZD + 0.004; zt = ZD + h; gy0, gy1 = -1.80, -1.32; b = 0.004
    for y in (y0, y1): rbox(A, x0 - t, x1 + t, y - t, y + t, z0, zt, g, b)      # (the walls butt at the corners: two plates in one plane there drew a black line)
    for x, a, b_ in ((x0, y0 + t, y1 - t), (x1, y0 + t, gy0), (x1, gy1, y1 - t)): rbox(A, x - t, x + t, a, b_, z0, zt, g, b)
    rbox(A, x1 - t, x1 + t, gy0 - 0.001, gy1 + 0.001, z0, z0 + 0.18, g, b); rbox(A, x1 - 0.008, x1 + 0.008, gy0 - 0.01, gy1 + 0.01, z0 + 0.17, ZD + 0.62, C['steel'], b)
    loop = bend([(x1, gy0 - 0.02, zt), (x1, y0, zt), (x0, y0, zt), (x0, y1, zt), (x1, y1, zt), (x1, gy1 + 0.02, zt)], 0.10, 5); sweep(A, loop, 0.030, g, 12)
    A.poly([(x, y, ZD + 0.105) for x, y in ((x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t))], C['pvc'], (0, 0, 1)); q = t + 0.004
    for pts, n in (([(x0 + q, y0 + t), (x0 + q, y1 - t)], (1, 0, 0)), ([(x0 + t, y0 + q), (x1 - t, y0 + q)], (0, 1, 0)), ([(x0 + t, y1 - q), (x1 - t, y1 - q)], (0, -1, 0)), ([(x1 - q, gy1 + 0.03), (x1 - q, y1 - t)], (-1, 0, 0))):
        (xa, ya), (xb, yb_) = pts; m_ = max(1, round(math.hypot(xb - xa, yb_ - ya) / 0.3))
        for k in range(m_):
            for za, zb_ in ((ZD + 0.10, ZD + 0.38), (ZD + 0.38, zt - 0.04)): A.poly([(lerp(xa, xb, (k + d) / m_), lerp(ya, yb_, (k + d) / m_), z) for d, z in ((0, za), (1, za), (1, zb_), (0, zb_))], C['pvc'], n)
    for x in (x0 + 0.24, x0 + 0.62): rbox(A, x - 0.014, x + 0.014, y1 + t - 0.002, y1 + t + 0.038, z0, zt - 0.03, g, 0.004)
    for y in (y0 + 0.32, y0 + 0.92): rbox(A, x0 - t - 0.038, x0 - t + 0.002, y - 0.014, y + 0.014, z0, zt - 0.03, g, 0.004)
    for y in (gy0, gy1): rbox(A, x1 - 0.026, x1 + 0.026, y - 0.020, y + 0.020, z0, zt + 0.18, C['steel'], 0.005)
    rbox(A, x1 - 0.028, x1 - 0.016, gy0 - 0.02, gy1 + 0.02, ZD + 0.63, zt + 0.13, C['steel'], 0.004); ym = (gy0 + gy1) / 2; sweep(A, bend([(x1 - 0.022, ym - 0.10, zt + 0.12), (x1 - 0.022, ym - 0.10, zt + 0.21), (x1 - 0.022, ym + 0.10, zt + 0.21), (x1 - 0.022, ym + 0.10, zt + 0.12)], 0.03), 0.010, C['steel'], 8)      # (the gate drawn up a hand's breadth, the fish slides forward under it)
    # the chute from the gate over the tub's edge
    a0, a1 = gy0 + 0.03, gy1 - 0.03; A.poly([(x1 + 0.018, a0, ZD + 0.685), (x1 + 0.018, a1, ZD + 0.685), (x1 + 0.30, a1 - 0.02, ZD + 0.635), (x1 + 0.30, a0 + 0.02, ZD + 0.635)], C['steel'], (0, 0, 1)); rbox(A, x1 + 0.016, x1 + 0.28, a0 - 0.012, a0 + 0.004, ZD + 0.625, ZD + 0.745, C['steel'], 0.004); rbox(A, x1 + 0.016, x1 + 0.28, a1 - 0.004, a1 + 0.012, ZD + 0.625, ZD + 0.745, C['steel'], 0.004); rbox(A, x1 + 0.016, x1 + 0.275, a0, a1, ZD + 0.620, ZD + 0.633, C['steel'], 0.003)
TAB = (5.10, 5.94, -2.08, -1.40); ZG = ZD + 0.92
POLE = (0.054, -1.22); FIL = (7.02, 1.66); JIG = [(-1, 4.28), (-1, 5.30)]; WLX = 9.98; PARTS = []
def stern_roller(A, fine):
    b, z0 = NOTCH; zr = z0 + 0.128; s = C['steel']; w = 2 * b - 0.12
    q = [(0.0, 0.05), (0.025, 0.095)] + [(0.025 + (w - 0.05) * k / 8, 0.095 + 0.012 * abs(2 * k / 8 - 1) ** 3) for k in range(1, 8)] + [(w - 0.025, 0.095), (w, 0.05)]
    lathe(A, (0.066, -b + 0.06, zr), (0, 1, 0), q if fine else [(0, 0.095), (w, 0.095)], s, 26 if fine else 8)
    for sg in (1, -1):
        rbox(A, -0.040, 0.160, min(sg * (b - 0.040), sg * (b - 0.020)), max(sg * (b - 0.040), sg * (b - 0.020)), z0 + 0.004, zr + 0.120, C['galv'], 0.004 if fine else 0.0)
        if fine:
            lathe(A, (0.066, sg * (b - 0.066), zr), (0, sg, 0), [(0, 0.028), (0.050, 0.028), (0.058, 0.018)], C['dark'], 14)
            lathe(A, (0.066, sg * (b + 0.066), capz(0) - 0.002), (0, 0, 1), [(0, 0.056), (0.012, 0.056), (0.020, 0.038), (0.36, 0.038), (0.372, 0.050), (0.392, 0.050), (0.40, 0.024)], s, 18)     # the standing rollers that keep the ropes in the opening
def deck_fittings(A, fine=True):
    s = C['steel']; g = C['galv']; px, py = POLE; zp = capz(0) + ALH + 0.018
    sweep(A, [(px, py, zp - 0.02), (px, py, zp + 0.10)], 0.022, g, 10); sweep(A, [(px, py, zp + 0.02), (px - 0.09, py, zp + 1.05)], 0.014, C['mast'], 8)
    zl = K.hatch(A, *HOLD, deck_z, 0.30, C['inner'], C['alu'], g, C['black'], fine=fine); stern_roller(A, fine); xe = xof(XF, zs(XF))
    for sg in (1, -1):                                          # the rail round the foredeck and along the side decks
        X = [6.86, 7.55, 8.22, 8.86, 9.42, 9.88, 10.20]; ft = [(xof(x, zs(x)), sg * cap_y(x), capz(x)) for x in X] + [(xof(10.46, zs(10.46)) - 0.02, sg * 0.13, capz(10.46))]
        if fine: railing(A, ft, 0.60, s, r=0.019, rp=0.015, mid=(0.36, 0.69), br=0.14, lean=lambda i, n=len(ft), sg=sg: (0.04 * max(0, i - n + 5) / 4, 0.035 * sg * (1 if i < n - 1 else 0.3), 0))
        else: sweep(A, [V(p) + V((0, 0, 0.60)) for p in ft[::3] + ft[-1:]], 0.022, s, 3)
    if not fine: return
    for sg in (1, -1):
        for x in [1.90, 2.45, 3.00, 3.55, 4.10, 4.65, 5.15, 5.62]:                       # the bulwark's frames inside
            if sg < 0 and (BIN[0] - 0.1 < x < BIN[1] + 0.1): continue
            P = lambda d, z: V((0, sg * (yin(x, z) - d), z)); zt = zs(x) - 0.05; q = [P(-0.01, ZD + 0.17), P(0.060, ZD + 0.17), P(0.028, zt), P(-0.01, zt)]
            a = [A.v((x - 0.006, p.y, p.z)) for p in q]; b_ = [A.v((x + 0.006, p.y, p.z)) for p in q]; A.f(a, C['inner'], (-1, 0, 0)); A.f(b_, C['inner'], (1, 0, 0)); [A.f([a[k], a[(k + 1) % 4], b_[(k + 1) % 4], b_[k]], C['inner'], (0, -sg if k == 1 else 0, 1 if k == 2 else -1 if k == 0 else 0)) for k in range(3)]
        for x in (4.02 if sg > 0 else 4.10, 5.66, 7.90, 9.66): F.cleat(A, (xof(x, zs(x)), sg * (cap_y(x) - 0.002), capz(x)), (0, 0, 1), (0.1, sg * (cap_y(x + 0.05) - cap_y(x - 0.05)), zs(x + 0.05) - zs(x - 0.05)), 0.24, g)
        F.bitts(A, 9.62, sg * 0.60, deck_z(9.62, 0.6) - 0.004, g, h=0.28, r=0.045, gap=0.17, along=(1, 0)); F.bitts(A, *BIT[:1], sg * BIT[1], deck_z(*BIT) - 0.004, g, h=0.40, r=0.045, gap=0.17, along=(1, 0))
        # the way up from the working deck to the side deck: a step on each side of the house, a grab rail on the house's corner
        rbox(A, XS - 0.29, XS + 0.004, min(sg * 1.36, sg * 1.84), max(sg * 1.36, sg * 1.84), ZD + 0.004, ZD + 0.190, C['inner'], 0.014); rbox(A, XS - 0.265, XS - 0.03, min(sg * 1.40, sg * 1.80), max(sg * 1.40, sg * 1.80), ZD + 0.186, ZD + 0.197, C['mat'], 0.004)
    railing(A, [(x, -cap_y(x), capz(x)) for x in (4.30, 4.62, 4.94)], 0.30, s, r=0.018, rp=0.014, br=0.09)
    XP = [BIN[0] - 0.10 + 0.15 * k for k in range(8)]            # where the bag comes in over the starboard rail: the cap plated, half-round bars down the outside
    for xa, xb in zip(XP, XP[1:]):
        f = lambda x: [V((x, -(ysh(x) - CAP - 0.004), zs(x) - 0.13)), V((x, -(ysh(x) - CAP - 0.004), capz(x) + 0.004)), V((x, -(ysh(x) - 0.012), capz(x) + 0.004)), V((x, -(ysh(x) + 0.004), zs(x) - 0.008)), V((x, -(ysh(x) + 0.004), zs(x) - 0.065))]
        for k, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 1), (0, -1, 0))): p, r_ = f(xa), f(xb); A.poly([p[k], r_[k], r_[k + 1], p[k + 1]], s, o)
    for k in range(5): x = BIN[0] - 0.02 + 0.23 * k; sweep(A, [(x, -(side_y(x, z) + 0.002), z) for z in (zkn(x) + 0.065, lerp(zkn(x), zs(x), 0.5), zs(x) - 0.045)], 0.02, s, prof=[(-0.020, -0.006), (-0.017, 0.009), (-0.007, 0.015), (0.007, 0.015), (0.017, 0.009), (0.020, -0.006)], up=(0, -1, 0))
    for sd, x in JIG:                                           # the mounting plates for the jigging machines on the port rail
        y = -sd * cap_y(x); rbox(A, x - 0.12, x + 0.12, y - 0.050, y + 0.050, capz(x) - 0.004, capz(x) + 0.014, C['alu'], 0.005); lathe(A, (x, y, capz(x) + 0.013), (0, 0, 1), [(0, 0.032), (0.05, 0.032), (0.05, 0.026), (0.01, 0.026)], s, 16)
        for a in (-0.09, 0.09):
            for q_ in (-0.032, 0.032): lathe(A, (x + a, y + q_, capz(x) + 0.013), (0, 0, 1), [(0, 0.010), (0.007, 0.010), (0.009, 0.005)], s, 6)
    for xa, xb in ((HOLD[0] + 0.08, HC - 0.09), (HC + 0.09, HOLD[1] - 0.08)): K.panel(A, xa, xb, HOLD[2] + 0.09, HOLD[3] - 0.09, lambda x, y: zl, 0.008, C['nonslip'], r=0.04, step=0.3)
    # the step and the mat at the door, the rubber mats where they work
    rbox(A, WX0 - 0.33, WX0 - 0.034, DY - 0.36, DY + 0.36, ZD + 0.02, ZD + 0.215, C['alu'], 0.010); rbox(A, WX0 - 0.305, WX0 - 0.06, DY - 0.33, DY + 0.33, ZD + 0.212, ZD + 0.222, C['mat'], 0.004)
    mt = lambda *q: K.panel(A, *q, deck_z, 0.012, C['mat'], r=0.05, step=0.40, edge=C['rubber'])
    for q in ((1.66, 2.32, -1.80, -1.14), (2.98, 3.80, -0.50, 0.24), (3.88, 4.96, -1.20, -0.70), (5.12, 5.76, -1.36, -0.70)): mt(*q)
    for q in ((0.99, 1.50, -1.24, -0.06), (0.99, 1.50, 0.02, 1.62), (1.64, 3.04, 1.12, 1.92), (3.12, 4.12, 1.12, 1.92), (3.12, 4.12, 0.34, 1.04), (4.20, 5.74, 0.70, 1.92), (0.24, 0.86, -1.10, 0.62)): K.panel(A, *q, deck_z, 0.006, C['nonslip'], r=0.06, step=0.35)
    fy = lambda x: at_x(x, z_deck(x), lambda p: yin(p, z_deck(p) + 0.05)) - 0.09; zn = lambda x, y: deck_z(x, y) + 0.007
    for sg in (1, -1):                                          # the non-slip fields round the house and on the foredeck
        XQ = [6.24 + 0.16 * k for k in range(25)]
        for xa, xb in zip(XQ, XQ[1:]):
            inn = lambda x: WY + 0.09 if x < XC else lerp(WY + 0.09, 1.11, (x - XC) / 0.52) if x < 8.42 else lerp(1.11, 0.86, (x - 8.42) / 0.20) if x < 8.62 else lerp(0.84, 0.73, (x - 8.62) / 0.54) if x < 9.16 else lerp(0.73, 0.44, (x - 9.16) / 0.44) if x < 9.60 else 0.24
            if fy(xb) - inn(xb) < 0.12 or fy(xa) - inn(xa) < 0.12: continue
            A.poly([(x, sg * y, zn(x, y)) for x, y in ((xa, inn(xa)), (xb, inn(xb)), (xb, fy(xb)), (xa, fy(xa)))], C['nonslip'], (0, 0, 1))
    gy = K.windlass(A, WLX, deck_z(WLX) - 0.004, C); zc = capz(XF); F.bow_roller(A, (xe - 0.46, 0, zc - 0.03), (xe + 0.10, 0, zc + 0.05), s, C['rubber'], R=0.045, W=0.13, deck=lambda x: zc - 0.03, x_end=xe - 0.01); K.chain(A, [gy, (xe - 0.44, -0.03, zc + 0.05), (xe + 0.06, 0, zc + 0.10)], s)
    # the boat's own gutting table over the starboard rail, the fuel filler, the tank vents, the hose, crates, ropes, fenders
    K.tabletop(A, TAB[0], TAB[1], TAB[2], TAB[3], ZG, lambda x: capz(x), lambda x, y: deck_z(x, y) + 0.010, cap_y, C)
    lathe(A, (FIL[0], FIL[1], deck_z(*FIL) + 0.006), (0, 0, 1), [(0, 0.052), (0.006, 0.052), (0.008, 0.040), (0.004, 0.036), (0.012, 0.030), (0.012, 0.0)], [s, s, s, C['dark'], C['chrome']], 20)
    for sg in (1, -1): sweep(A, bend([(6.36, sg * 1.40, deck_z(6.36, 1.4)), (6.36, sg * 1.40, deck_z(6.36, 1.4) + 0.44), (6.46, sg * 1.40, deck_z(6.36, 1.4) + 0.44), (6.46, sg * 1.40, deck_z(6.36, 1.4) + 0.34)], 0.045), 0.020, C['mast'], 10); F.mushroom_vent(A, (9.30, sg * 0.86, deck_z(9.30, 0.86) - 0.004), s, r=0.045, h=0.09)
    K.crate(A, (2.61, -1.55, deck_z(2.61, -1.55) + 0.018), 0.60, 0.40, 0.21, C['crate'], ang=math.pi / 2, m_in=C['crate']); K.crate(A, (2.605, -1.545, deck_z(2.61, -1.55) + 0.221), 0.60, 0.40, 0.21, C['orange'], ang=math.pi / 2 + 0.03, m_in=C['orange'])
    moored(A); K.coil(A, (9.84, -0.36, deck_z(9.84, 0.36) + 0.008), 0.12, 0.011, 4, C['rope2'], tail=(9.98, -0.56, deck_z(9.98, 0.5) + 0.02))
    for sg, x, m_ in ((1, 7.30, 'orange'), (1, 8.20, 'orange'), (-1, 7.95, 'orange')): yf = yin(x + 0.05, z_deck(x) + 0.35) - 0.10; K.fender(A, (x, sg * yf, z_deck(x) + 0.58), 0.46, 0.088, C[m_], C['black'], C['rope2'], hang=0.07); sweep(A, [(x, sg * yf, z_deck(x) + 0.58), (x, sg * (cap_y(x) - 0.04), capz(x) + 0.012)], 0.006, C['rope2'], 6)
LY = (1.02, 1.30)
def helm_box(A):
    """the outside steering place hung on the port bulwark abaft the hatch, where the skipper has the ropes and the gallows before his eyes:
    a moulded white box with a hood, the two levers with red grips, the joystick for the thruster, the small wheel on its after face"""
    x0, x1 = 3.44, 3.80; yo = min(yin(x, ZD + 0.60) for x in (x0, x1)) - 0.004; yi = yo - 0.40; zb, zp = ZD + 0.44, ZD + 0.86; ym = (yi + yo) / 2; w = C['house']
    rbox(A, x0, x1, yi, yo, zb, zp, w, 0.040)
    side = [(x0 + 0.05, zp - 0.02), (x1 - 0.012, zp - 0.02), (x1 - 0.012, zp + 0.235), (x1 - 0.045, zp + 0.250), (x1 - 0.12, zp + 0.235), (x0 + 0.13, zp + 0.09)]
    for y, d in ((yi + 0.010, 0.022), (yo - 0.032, 0.022)): F.prism_side(A, side, y, y + d, w)
    rbox(A, x1 - 0.040, x1 - 0.010, yi + 0.012, yo - 0.012, zp - 0.02, zp + 0.248, w, 0.010)
    for y in (yi + 0.09, yo - 0.09): rbox(A, x0 + 0.05, x1 - 0.05, y - 0.02, y + 0.02, zb - 0.035, zb + 0.01, C['galv'], 0.004); sweep(A, [(x1 - 0.10, y, zb - 0.02), (x1 - 0.10, yo + 0.004, zb - 0.16)], 0.014, C['galv'], 8)
    for y in (ym - 0.085, ym + 0.085):
        rbox(A, x0 + 0.075, x0 + 0.205, y - 0.032, y + 0.032, zp - 0.004, zp + 0.045, C['black'], 0.010)
        sweep(A, [(x0 + 0.14, y, zp + 0.035), (x0 + 0.155, y, zp + 0.125)], 0.011, C['black'], 8); rbox(A, x0 + 0.130, x0 + 0.182, y - 0.045, y + 0.045, zp + 0.112, zp + 0.146, C['red'], 0.012)
    rbox(A, x0 + 0.235, x0 + 0.295, ym - 0.03, ym + 0.03, zp - 0.004, zp + 0.012, C['black'], 0.004); sweep(A, [(x0 + 0.265, ym, zp + 0.008), (x0 + 0.265, ym, zp + 0.062)], 0.009, C['black'], 8)
    F.helm_wheel(A, (x0 - 0.075, ym, ZD + 0.67), (-1, 0, 0.22), 0.145, C['black'], C['steel'], C['steel'], n=3, knob=False, dish=0.030)
BIT = (0.46, 1.62)                                              # the stern bitts, close in to the bulwark: at 1.50 they stood in the way, and the crew went over them
def moored(A):
    """the stern line made fast on the port bitts: five turns round the pair, one on the other, the end laid along the bulwark"""
    zb = deck_z(*BIT) + 0.030; h, R = 0.085, 0.045 + 0.014; P = []
    for k in range(5 * 16 + 1):
        a = 2 * math.pi * k / 16; P.append((BIT[0] + math.copysign(h, math.cos(a)) * (abs(math.cos(a)) > 1e-6) + R * math.cos(a), BIT[1] + R * math.sin(a), zb + 0.0225 * k / 16))
    x, y, z = P[0]; T = [(x + 0.56 - 0.045 * k, BIT[1] + 0.055 + 0.045 * math.cos(k * 0.62)) for k in range(12)]
    sweep(A, [(u, v, deck_z(u, v) + 0.014) for u, v in T] + [(x + 0.03, BIT[1] - 0.025, (z + deck_z(*BIT) + 0.014) / 2)] + P, 0.012, C['rope2'], 6)
def boarding(A):
    """the fixed ladder on the transom to port of the opening: its stiles up over the rail as handrails and down into the water, the lowest
    rung 36 cm under (FOR-2013-11-22-1404 § 63: at least 30 cm)"""
    s = C['steel']; zt = capz(0)
    for y in LY:
        sweep(A, bend([(-0.085, y, W - 0.42), (-0.085, y, zt + ALH + 0.34), (-0.02, y, zt + ALH + 0.34), (0.03, y, zt + ALH + 0.19), (0.064, y, zt + ALH + 0.015)], 0.07), 0.015, s, 10)
        for z in (W + 1.02, W + 0.20): sweep(A, [(0.004, y, z), (-0.085, y, z)], 0.010, s, 8); K.foot(A, (0.0, y, z), 0.026, s, (-1, 0, 0))
    for k in range(7): z = W - 0.36 + 0.262 * k; rbox(A, -0.104, -0.066, LY[0], LY[1], z - 0.010, z + 0.010, C['alu'], 0.004)
def marks(A):
    """the draught marks fore and aft"""
    for sg in (1, -1): F.draft_scale(A, lambda z: (on_side(9.05 + 0.30 * (z - 1.6), z, sg, 0.004), nrm_out(9.05 + 0.30 * (z - 1.6), z, sg), (1, 0, 0)), 1.6, 2.4, C['stripe'], h=0.075); F.draft_scale(A, lambda z: (on_side(0.60, z, sg, 0.004), nrm_out(0.60, z, sg), (1, 0, 0)), 1.8, 2.2, C['stripe'], h=0.075)


# ---------- under water ----------
RX = 0.62; PROP = (1.04, 0.0, 0.62); PR = 0.47
def under(A, fine=True):
    s = lambda q: C['galv']; rbox(A, RX - 0.12, X_KA + 0.22, -0.052, 0.052, -0.004, 0.065, C['af'], 0.008 if fine else 0.0); F.foil_rudder(A, (RX, 0.0), 0.10, 1.62, 0.62, C['af'], thick=0.13, top=lambda x: zb(max(x, 0.0)) - 0.035, n=12 if fine else 5, rows=6 if fine else 2); acyl(A, (RX - 0.05, 0, 0.055), (RX - 0.05, 0, zb(RX) + 0.06), 0.036, s, seg=10 if fine else 5)
    px, py, pz = PROP
    if not fine: return
    lathe(A, (X_KA + 0.08, 0, pz), (-1, 0, 0), [(0, 0.12), (0.08, 0.11), (0.14, 0.085), (0.17, 0.078)], C['af'], 18); acyl(A, (px + 0.05, 0, pz), (X_KA, 0, pz), 0.032, s, seg=10); F.propeller(A, PROP, (1, 0, 0), PR, C['prop'], n=4, hub=0.21, pitch=0.76, skew=0.26, cpp=True, m_hub=C['prop'], m_bolt=C['steel'], fine=fine)
    for sg in (1, -1):
        for x, z in ((1.85, 0.44), (2.6, 0.40)): F.anode(A, (x, sg * (wk(x) + 0.004), z), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.10, t=0.035, m_strap=C['steel'])
        P = [(x, sg * y_out(x, zq), zq) for x, zq in [(3.2 + 0.28 * k, 1.22 - 0.03 * math.sin(math.pi * k / 11)) for k in range(12)]]; sweep(A, [V(p) + V((0, sg * 0.035, -0.035)) for p in P], 0.02, C['af'], prof=[(-0.005, -0.08), (-0.008, 0.075), (0.008, 0.075), (0.005, -0.08)], up=(0, -sg, 0.9))   # the bilge keels
    acyl(A, (5.0, 0.56, zb(5.0) + 0.14), (5.0, 0.56, zb(5.0) - 0.03), 0.065, lambda q: C['dark'], seg=14)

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
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT], [C['af'], C['boot'], C['hull']]); paint_transom(M); h = M.done(30)
    if fine: K.cut_holes(h, cutters()); ease_plates(h)
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A); boarding(A); helm_box(A); marks(A)
    rub_strakes(A, fine); crown = house(A, G, fine); trunk(A, G, fine); mast(A, crown, fine); tower(A, fine); gallows(A, fine); rope_station(A, fine); coaming(A, fine); net_pound(A, fine); bin_(A, fine); deck_fittings(A, fine); under(U, fine)
    out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    if not fine: out += [moved(o, DAT()[nm]) for nm, o in drums(False).items()]      # (the far model has no parts of its own: the drums are baked in)
    return [o for o in out if o], [g]


# ---------- the game ----------
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (8.45, 9.70); NAMEZ = (0.24, 0.54)                       # the name on the white side forward: along the boat, over the knuckle
def names(G):
    out = []; a, b = NAMEX; f = lambda x, d, sg: on_side(x, zkn(x) + d + 0.02 * (x - a), sg, 0.014)
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(*f(x, d, sg)) for x in xs] for d in NAMEZ])
    out.append([[G(-0.014, 0.85 - 1.7 * k / 12, z) for k in range(13)] for z in (W + 0.36, W + 0.64)]); return out
BUOY = {-1:(6.96, 0.42), 1:(7.60, 0.42)}                         # the lifebuoys, one on each side of the house (x, the height over the deck there), where nobody walks or sits against them (measured: 12 000 ticks of the crew)
TUB = (4.50, -1.58); TS = 0.82; GUT = (5.52, -1.04); TEND = (3.45, -0.15); BLEED = (4.10, -0.80, -0.524); SPOT = (4.25, -0.90); DROP = (4.05, -0.10)       # the way of the fish (docs/planer/arbeidsceller.md): the bin's inboard side, the bleeder by the gate, the tub, the gutter, the hatch
HP, FOV = -0.34, 62; EYE = (SKIP[0], SKIP[1], Z0 + 1.65)
def rope_line(sg):
    """the seine rope's way from the block over the stern, over its drum, to the traveller before it (from there it lies on the drum)"""
    x, y, z = rdr_at(sg); return [V((BLK[0], sg * BLK[1], BLK[2] + 0.10)), V((x, lerp(sg * BLK[1], y, 0.66), ZD + 1.52)), V((XSP, y + (0.10 if sg > 0 else -0.12), ZSP + 0.17))]
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.03; xb = xof(XF, zs(XF)); ly = WY + 0.050; zst = deck_z(6.5, 1.6) + 0.004; tx = sum(TAB[:2]) / 2
    kit = {'raft': [G(7.48, 0.0, ZM + 0.055) + [r(q)]], 'buoys': [G(BUOY[sg][0], sg * (WY + 0.03), Z0 + BUOY[sg][1]) + [r(-sg * q)] for sg in (-1, 1)], 'radar': G(RXY[0], 0, ZPL), 'cargo': [G(3.62, 1.00, zw) + [0.0]]}
    L_ = lambda p, c, t: [G(*p), c, t]; wc = [1, 0.95, 0.85]
    return {'bower': {'kind': 'plog', 'kg': 25, 'fair': G(xb + 0.12, 0, capz(XF) + 0.10), 'gypsy': G(WLX + 0.05, -0.157, deck_z(WLX) + 0.21), 'side': 0, 'deck': False},
            'eye': G(*EYE), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(*TEND, zw) + [1.57], G(*SPOT, zw) + [1.57], G(*GUT, zw) + [1.57], G(1.24, 0.60, zw) + [3.14]],
            'lights': [L_(WHITE, wc, 'allround'), L_((LAMP[0] + 0.012, ly, LAMP[1]), [1, 0.12, 0.1], 'port'), L_((LAMP[0] + 0.012, -ly, LAMP[1]), [0.1, 1, 0.35], 'stbd'), L_((BLK[0] - 0.135, 0, ZD + 2.46), wc, 'stern'), L_((FISH[0], 0, FISH[1] + 0.03), [1, 0.12, 0.1], 'fishR'), L_((FISH[0] + 0.09, 0, FISH[2] + 0.03), wc, 'fishW'),
                       L_((GX + 0.17, 0.10, ZXB - 0.12), wc, 'work'), L_((WX0 - AFT_O - 0.10, 0.0, H.zr - 0.10), wc, 'work'), L_((MX - 0.17, 0.0, ZM + 1.38), wc, 'work')],
            'doors': [{'at': G(WX0 - 0.03, DY, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(WX0 + 0.45, DY, Z0), 'to': 'helm', 'hinge': 'stbd'}],
            'stairs': [{'from': G(WX0 - 0.70, DY, zw), 'to': G(WX0 + 0.36, DY, Z0)}, {'from': G(XS - 0.52, 1.60, zw), 'to': G(XS + 0.42, 1.60, zst)}, {'from': G(XS - 0.24, -1.60, ZD + 0.20), 'to': G(XS + 0.42, -1.60, zst)}],
            'names': names(G), 'nameHouse': nameplaces.name_house('snurrevad11'), 'work': {'table': G(tx, sum(TAB[2:]) / 2, zw), 'tub': G(TUB[0], TUB[1], zw), 's': TS, 'own': True, 'top': r(ZG - WLE), 'gut': G(*GUT, zw) + [1.571], 'bleed': G(*BLEED[:2], zw) + [BLEED[2]], 'drop': G(*DROP, zw), 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.345), 'bunk': G(8.9, 0.4, W + 0.6), 'exhaust': G(EXH[0] - 0.05, EXH[1], ZM + 1.06),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(xb - XM)), 'side': HB, 'beam': BEAM, 'pl': 4.2, 'rl': 1.7, 'open': False, 'hand': False,
            'hauler': G(TEND[0] + 0.15, BIN[3] - 0.03, ZD + BIN[4]), 'haulerFoot': G(TEND[0] + 0.15, BIN[3] - 0.03, zw), 'ladder': {'low': r(W - 0.36 - WLE), 'top': r(capz(0) + ALH + 0.34 - WLE)},   # (hauler: the bin's rim, where one minds the bag being emptied; she has no hauler on the rail)
            'pole': G(px - 0.09, py, capz(0) + ALH + 1.02), 'filler': G(FIL[0], FIL[1], deck_z(*FIL) + 0.05),
            'seine': {'stern': G(0.066, 0, NOTCH[1] + 0.235), 'side': G((BIN[0] + BIN[1]) / 2, -(BEAM / 2 + 0.02), WL), 'block': G(BLK[0], -BLK[1], BLK[2]), 'bin': G((BIN[0] + BIN[1]) / 2, (BIN[2] + BIN[3]) / 2, ZD + 0.28), 'purse': G(XSP, rdr_at(-1)[1] - 0.12, ZSP + 0.15)},
            'drum': G(*NDR['at']), 'ropes': [G(*rdr_at(1)), G(*rdr_at(-1))], 'lead': [[G(*p) for p in rope_line(sg)] for sg in (1, -1)], 'kit': kit}

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; add = lambda s, ok: out.append((s, ok)); v, am, lcb = K.displacement(outline, XA, XF, WLE); xb = xof(XF, zs(XF))
    add('deplasement %.1f t ved den tomme båtens vannlinje mot %.0f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05)
    loa = xb - XA + AFT + FWD; add('største lengde %.3f m mot %.2f, skroget med skansen %.2f' % (loa, L, xb - XA), L - 0.012 < loa <= L); b = 2 * max(ykn(x) + 0.038 for x in (2, 3, 4, 5, 6)); add('bredde %.2f m med fenderlista mot %.2f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.02)
    # høstingsforskriften § 32 d: inside the fjord lines only under 11 m, narrower than 4.5 m and with less than 20 m3 of hold
    # (the largest length is measured with the bulwark, the stern roller and a fixed fender: forskrift 30.06.2015 nr. 823 § 2, lovdata.no; the
    # ladder on the transom and the roller for the anchor in the bow are not on its list. qa/clip_snurrevad11.py measures it on the model)
    hold = 2 * K.clip_area([(y, z) for y, z, _ in section(4.6)] + [(0.0, zs(4.6))], ZD - 0.12); room = hold - 2 * wk(4.6) * (zb(4.6) - kb(4.6)); add('§ 32 d: %.2f m langt med skansen, hekkrullen og fenderlista (under 11), %.2f m bredt med fenderlista (under 4,5), lasterom %.0f m3 (under 20); %.1f m2 under dekk midtskips, så rommet er %.1f m langt' % (max(L, loa), max(b, BEAM), HOLD_M3, room, HOLD_M3 / (room * 0.90)), max(L, loa) < 11.0 and max(b, BEAM) < 4.5 and HOLD_M3 < 20 and HOLD_M3 / (room * 0.90) < 4.6)
    add('dypgang %.2f m til kjølens underkant mot %.1f' % (W, DRAFT), abs(W - DRAFT) < 0.02); tip = zb(PROP[0]) - PROP[2] - PR; add('propellen %.3f m klar av bunnen, %.3f av skoen' % (tip, PROP[2] - PR - 0.065), tip >= 0.10 * 2 * PR and PROP[2] - PR - 0.065 >= 0.04)
    add('arbeidsdekket %.2f m over vannet, ripa %.2f høy der og %.2f med aluminiumen akter; dekket ved huset %.2f over vannet, ripa %.2f høy der, fribord ved baugen %.2f' % (ZD - W, zs(4) - ZD, zs(2) + ALH - ZD, z_deck(7) - W, zs(7) - z_deck(7), zs(XF) - W), ZD - W > 0.336 and zs(2) + ALH - ZD >= 0.95 and zs(7) - z_deck(7) > 0.6)
    add('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.95); ey = EYE[2]; add('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.04)
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); add('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2); add('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55)
    add('fri høyde under galgens bjelke %.2f m, under nettrommelen %.2f, under taublokkene %.2f, under taket akter %.2f, under løfteblokka %.2f' % (ZXB - 0.085 - ZD, NDR['at'][2] - NDR['r'] - ZD, BLK[2] - 0.138 - ZD, H.zr - 0.04 - ZD, 2.40 - 0.17), min(ZXB - 0.085, NDR['at'][2] - NDR['r'], BLK[2] - 0.138, H.zr - 0.04) - ZD - 0.035 >= 1.86)
    t = ey - (zs(XF) + 0.05); d_ = (ey - W) / t * (XF - SKIP[0]) - (XF - SKIP[0]) if t > 0 else 999; add('over baugen ser han vannet fra %.0f m foran den' % d_, d_ < 60); u = SKIP[1] + 0.52; w = panes()[3][0]; add('skipperen bak styrbord frontrute (%.2f mot %.2f-%.2f)' % (u, w[1], w[2]), w[1] + 0.12 < u < w[2] - 0.05)
    # the rope's way over the drum to the traveller; the drums; the ways past them
    for sg in (1, -1):
        a, m_, e = rope_line(sg); d = rdr_at(sg); add('tauet på %s side: %.2f m over trommelens kant, %.2f m under galgens bjelke' % ('babord' if sg > 0 else 'styrbord', m_.z - d[2] - RDR['r'], ZXB - 0.085 - a.lerp(m_, (GX - a.x) / (m_.x - a.x)).z), m_.z - d[2] - RDR['r'] > 0.10 and ZXB - 0.085 - a.lerp(m_, (GX - a.x) / (m_.x - a.x)).z > 0.04)
    vol = math.pi * (RDR['r'] ** 2 - RDR['core'] ** 2) * RDR['w']; add('tautrommelen tar %.2f m3 tau: %.0f m 25 mm tau pakket 70 prosent (minst 880)' % (vol, vol * 0.7 / (math.pi * 0.0125 ** 2)), vol * 0.7 / (math.pi * 0.0125 ** 2) > 880)
    vol = math.pi * (NDR['r'] ** 2 - NDR['core'] ** 2) * 2 * NDR['hw']; add('nettrommelen tar %.1f m3' % vol, vol > 1.4); add('nettrommelen %.2f m klar av bjelken, taublokkenes armer %.2f av trommelen' % (NDR['at'][2] - NDR['r'] - ZXB - 0.085, min(math.dist((GX, NDR['at'][2]), (lerp(GX - 0.05, BLK[0] - 0.06, k / 20), lerp(ZXB + 0.02, ZD + 2.345, k / 20))) for k in range(21)) - NDR['r'] - 0.04), NDR['at'][2] - NDR['r'] - ZXB - 0.085 > 0.05)
    yp = RDR['yc'] + RDR['gap'] / 2 + RDR['w'] + 0.066 + 0.095; ys_ = RDR['yc'] - RDR['gap'] / 2 - RDR['w'] - 0.066 - 0.21; add('gangen forbi tautromlene: %.2f m på babord side, %.2f på styrbord; %.2f m mellom tårnet og motoren, %.2f mellom noteskottet og tromlene' % (yin(2.1, ZD + 0.5) - yp, yin(2.1, ZD + 0.5) + ys_, abs(TW[3]) + ys_, RDR['x'] - RDR['r'] - 0.95), yin(2.1, ZD + 0.5) - yp >= 0.70 and abs(TW[3]) + ys_ >= 0.42 and RDR['x'] - RDR['r'] - 0.95 >= 0.55)
    fr, fw, sl = FISH[1], FISH[2], LAMP[1]; add('fiskelysene: rødt %.2f m over hvitt (minst 1), hvitt %.2f over ripa (minst 2) og %.2f over sidelanternene (minst %.2f)' % (fr - fw, fw - zs(MX), fw - sl, 2 * (fr - fw)), fr - fw >= 1.0 and fw - zs(MX) >= 2.0 and fw - sl >= 2 * (fr - fw))
    gap = min(b_[1] - a_[1] for a_, b_ in zip(JIG, JIG[1:])); add('juksaplassene %.2f m fra hverandre, ripa %.2f m over dekket' % (gap, zs(4) - ZD), gap >= 0.949 and 0.35 < zs(4) - ZD < 1.3)
    K.rules(out, WLE, {'white': WHITE[2], 'side': LAMP[1], 'side_x': LAMP[0], 'mast_x': WHITE[0], 'pole': (POLE[0], capz(0) + ALH + 1.07)}, zs)
    for s, o in out: print(('OK   ' if o else 'FEIL ') + s)
    return all(o for _, o in out)

ZC = ZD
K5 = ((0.35, 1.5, ZD + 1.75), (4.3, -0.5, ZD + 0.6))
SHOTS = [('bow3q', (18.6, -10.2, 5.6), (5.3, 0, 3.4), 38), ('stern3q', (-8.0, 8.6, 6.6), (4.9, 0, 3.4), 35)]
NIGHT_SUN = 0.02; NIGHT_FLOODS = [((GX + 0.17, y, ZXB - 0.12), (1, 0, -0.8)) for y in (-1.12, 1.40)] + [((MX - 0.17, 0.0, ZM + 1.38), (-1, 0, -0.75))]
CLOSE = [('c_night', (-8.4, -10.2, 6.6), (5.0, 0, 4.3), 42, True, True), ('c_full', (18.8, -11.4, 6.2), (5.4, 0, 4.0), 46, True, False), ('c_fullb', (-8.4, 10.2, 7.2), (5.0, 0, 4.0), 42, True, False), ('c_stem', (15.2, -6.0, 3.9), (9.6, -0.4, 3.5), 50, True, False), ('c_helm', (6.7, 0.55, Z0 + 1.68), (8.6, -0.40, Z0 + 0.95), 24, False, False), ('c_wh', (2.0, 6.0, 6.8), (6.9, 0.0, 4.7), 40, True, False), ('c_stern', (-4.4, -3.2, 5.0), (1.0, 0, 3.7), 32, True, False), ('c_galge', (3.7, 1.2, 4.3), (1.0, -0.1, 4.2), 24, False, False),
         ('c_bow', (14.0, -4.2, 6.2), (9.2, 0, 3.9), 36, True, False), ('c_drum', (3.9, 1.9, 4.5), (2.2, 0.1, 3.0), 28, False, False), ('c_ratt', (2.0, 0.35, 4.55), (3.62, 1.62, 3.05), 34, False, False), ('c_puller', (1.55, 0.45, 3.75), (0.46, 1.62, 2.50), 36, False, False), ('c_under', (-3.2, -2.9, 0.3), (1.7, 0, 1.0), 32, False, False), ('c_work', (1.4, 2.2, 5.9), (4.0, -0.8, 2.7), 28, False, False), ('c_side', (5.5, -9.8, 4.6), (5.5, 0, 3.4), 30, True, False), ('c_deck', (5.1, 1.1, 4.75), (2.0, -0.5, 2.8), 26, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True); ok = check()
    if 'check' in sys.argv: sys.exit(0 if ok else 1)
    reset(); colours(); T = drums(True).values(); bpyutil.LODM_TRIS = 40000 - sum(len(q.vertices) - 2 for o in T for q in o.data.polygons)   # (the game sets the three drums on the middle version too)
    for o in list(T): bpy.data.objects.remove(o)
    solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'snurrevad11', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'snurrevad11', 'name': 'Snurrevadbåt 10,99 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': {k: v for k, v in anchors().items() if v is not None}}
    D = {}                                                       # each drum made and shaded in its place on the boat, written about its own axle
    def part(nm):
        def f():
            if not D: D.update({k: moved(o, DAT()[k]) for k, o in drums(True).items()})
            return D[nm]
        g = to_game(DAT()[nm]); return {'name': nm, 'obj': f, 'xf_p': lambda p: tuple(a - b for a, b in zip(to_game(p), g)), 'xf_n': to_game_n, 'ao': True, 'show': True}
    export_boat(build, to_game, to_game_n, OUT, 'snurrevad11.glb', os.path.join(ROOT, 'src', 'data', 'boat-snurrevad11.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-snurrevad11-side.b64'), 5.5, 4.05, 12.8), dry='dry' in sys.argv,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o)), more=[part(n) for n in ('drum', 'ropep', 'ropes')])

if __name__ == '__main__': main()
