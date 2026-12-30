"""The gillnetter (garnsjark, steg 272, 22.12.2026; docs/planer/nye-bater.md, docs/skipsmodeller/garnsjark-grunnlag.md): a 10.8 m sjark of
1986 built for the monkfish and the Greenland halibut on large-meshed nets: a heavy round-bilged fibreglass hull on a full keel with a
steep stem and a rounded stern, a low trunk cabin before an upright wheelhouse, a tall mast with a steep derrick, a low rail amidships
where the nets come in over the hauler, and aft what she is known by, the net bin behind a high white bulwark that runs round the stern,
with a wide roller in the transom that the nets run out over and a gallows across its forward end.

Second version, the same day: Jonas on the first, «jeg synes båtene du har laget ser ganske dårlige ut» and «se gjerne også på bilder av
ekte båter på nett». Drawn after what a photograph of a traditional sjark at anchor shows (the grunnlag, kap. 1; no picture is in the
repository, and no name or mark is in the model). The measures are a 35 ft fibreglass gillnetter's of the seventies and eighties
(10.64 x 3.50 m, a bin for 75 nets).

The hull is ONE surface (hullkit.shell). Nothing that can be bought is modelled in, only its place: no hauler, no jigging machines (only
their mounting plates on the cap), no nets, no tubs, no radar, no raft, no ring buoys. The plotter and the VHF are standard and part of her.

    python3.11 tools/boats/garnsjark.py [fast] [dry] | check      (as plast31.py)

Frame: x forward from the transom, y to port, z up from the keel's underside."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
import nameplaces
import hullkit as K
from havkit import calm_shade
from hullkit import rr, circle, lerp, rbox, sweep, lathe, bend

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 10.8; BEAM = 3.8; DRAFT = 1.7; DISP = 14.0                  # VESSELS.garnsjark
W = 1.70; WL = W; WLE = W; XA = 0.0; XF = 10.66; XB = 10.80; XM = 5.40; HB = BEAM / 2      # XF the stem at the strake, XB at the rail
ZN, ZD, ZS = W + 0.66, W + 0.36, W + 0.70                       # the net bin's deck, the working deck, the deck round the house
XD0, XN, XS, XFD = 0.14, 2.38, 5.50, 10.10; CAP = 0.105; TOE = 0.42
X_KA = 1.16                                                     # the keel's after edge, the propeller's well abaft it
Z_AF = W + 0.05; Z_BT = W + 0.13; ZWK = W + 0.10

# ---------- the lines ----------
BASE = K.smooth([(0, W + 1.06), (2.4, W + 0.99), (4.6, W + 1.00), (5.6, W + 1.05), (7.2, W + 1.215), (9.0, W + 1.48), (XF, W + 1.74)])     # the sheer without the bin's raised bulwark
def zbase(x): return BASE(x)
RAISE = 0.60
def zs(x): return zbase(x) + RAISE * (1 - K.ss(2.20, 2.56, x))
zkn = K.smooth([(0, W + 0.70), (2.4, W + 0.64), (4.6, W + 0.65), (5.6, W + 0.695), (7.2, W + 0.855), (9.0, W + 1.12), (XF, W + 1.37)])      # the strake's lower edge: the fender lies on it, the white over it
ykn = K.smooth([(0, 1.04), (0.02, 1.155), (0.055, 1.255), (0.11, 1.355), (0.20, 1.465), (0.33, 1.57), (0.52, 1.665), (0.87, 1.755), (1.5, 1.812), (2.8, 1.850), (4.8, 1.855), (6.2, 1.80), (7.4, 1.62), (8.5, 1.28), (9.4, 0.84), (10.1, 0.41), (10.45, 0.17), (XF, 0.0)])
YW = K.smooth([(0, 0.80), (0.055, 0.93), (0.20, 1.06), (0.5, 1.22), (1.3, 1.44), (2.6, 1.61), (4.8, 1.675), (6.2, 1.56), (7.4, 1.24), (8.5, 0.77), (9.2, 0.40), (9.6, 0.18), (9.9, 0.048), (10.2, 0.03), (XF, 0.0)])
KB = K.smooth([(X_KA, 0.0), (7.4, 0.015), (8.4, 0.22), (9.1, 0.66), (9.6, 1.22), (9.95, 1.82), (10.32, 2.46), (XF, W + 1.365)])
ZB = K.smooth([(0, 1.60), (0.9, 1.33), (2.4, 1.00), (4.8, 0.835), (7.2, 0.86), (8.4, 0.945), (9.1, 1.05), (9.6, 1.225), (9.95, 1.822), (10.32, 2.462), (XF, W + 1.367)])      # (forward it rises a little and runs into the stem: no shelf and no hump at the forefoot)
ZS2 = K.smooth([(XS, ZS), (7.2, W + 0.73), (8.3, W + 0.92), (9.4, W + 1.16), (XFD, W + 1.29)])
def zb(x): return ZB(x)
def kb(x): return min(zb(x), KB(x)) if x >= X_KA else zb(x)
def wk(x): return min(0.075, 0.02 + 0.055 * min(1.0, (XF - x) / 1.6), 0.03 + 0.045 * max(0.0, min(1.0, (x - X_KA + 0.03) / 0.9)), 0.6 * ykn(x))
def yw(x): return max(wk(x), min(YW(x), ykn(x)))
def ysh(x): return max(0.0, ykn(x) - 0.028 * min(1.0, ykn(x) / 0.5))
def xof(p, z): return p + 0.36 * max(0.0, z - zkn(p)) * K.ss(9.5, XF, p)      # the stem carries its rake up through the strake
def side_y(x, z):
    """the outside's half-breadth over the waterline: a soft flare up to the strake, nearly upright in the strake and the bin's bulwark"""
    k = zkn(x); s = zs(x)
    if z >= k: return lerp(ykn(x), ysh(x), min(1.0, (z - k) / max(1e-6, s - k)))
    zw = max(ZWK, zb(x)); u = max(0.0, min(1.0, (z - zw) / max(1e-6, k - zw))); return yw(x) + (ykn(x) - yw(x)) * u ** lerp(0.78, 1.45, K.ss(5.8, 9.4, x))
BAND = 0.075                                                    # the orange line under the cap
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]: t and b the hull, w the white strake, e the line under the cap"""
    k, b, w, yb = kb(x), zb(x), wk(x), yw(x); s, kn = zs(x), zkn(x); zw = max(ZWK, b); e = min(1.0, (XF - x) / 0.6 + 0.02); P = [(0.0, k, 'b'), (w, k, 'b')]; n = 11 if fine else 3
    c = [(w, b), (w + (yb - w) * 0.46, b + 0.10 * (zw - b)), (yb - 0.10 * (yb - w), b + 0.48 * (zw - b)), (yb, zw)]
    for i in range(n + 1): t = i / n; f = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]; P.append((sum(f[q] * c[q][0] for q in range(4)), sum(f[q] * c[q][1] for q in range(4)), 'b'))
    P[-1] = P[-1][:2] + ('t',); m = 8 if fine else 2
    for i in range(1, m + 1): zz = lerp(zw, kn, i / m); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('w',); top = s - min(BAND, (s - kn) * 0.4)
    for t in ((0.25, 0.5, 0.75, 1.0) if fine else (1.0,)): zz = lerp(kn, top, t); P.append((side_y(x, zz), zz, 'w'))
    P[-1] = P[-1][:2] + ('e',); P.append((ysh(x), s - 0.006, 'e')); return P
def z_deck(x): return ZN if x < XN else ZD if x < XS else ZS2(min(x, XFD))
def ybw(x, zd=None): return side_y(x, z_deck(x) if zd is None else zd) - 0.075
def camber(x, y): return 0.035 * (1 - min(1.0, (y / 1.75) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def capz(x): return zs(x) + 0.010
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s - 0.006), (y - min(0.013, y * 0.2), s + 0.010), (y - c, s + 0.010), (y * 0.66, s + 0.010), (y * 0.33, s + 0.010), (0.0, s + 0.010)]
def yin(x, z):
    """the bulwark's inside at height z"""
    zd = z_deck(x); yi = ysh(x) - CAP; return lerp(min(ybw(x), yi - 0.004), yi, max(0.0, min(1.0, (z - zd - 0.045) / max(0.05, zs(x) - zd - 0.045))))
def deckp(zf):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); yi = y - CAP; b = min(ybw(x, zd), yi - 0.004)
        return [(y, s - 0.006), (y - 0.013, s + 0.010), (yi + 0.012, s + 0.010), (yi, s - 0.002), (lerp(yi, b, 0.5), lerp(s, zd, 0.5)), (b, zd + 0.045), (b - 0.014, zd + 0.014 + camber(x, b)), (b - 0.05, zd + camber(x, b))] + [((b - 0.05) * t, zd + camber(x, (b - 0.05) * t)) for t in (0.80, 0.60, 0.40, 0.20, 0.0)]
    return f

C = {}
def colours():
    """an orange hull a little chalked by the years, a white strake and bulwark, the orange line under a varnished cap and round the roof,
    red antifouling, a white house, green-grey decks (paint zones: 1 the hull, 2 the line and the visor, 3 the strake and the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.33, 0.07, 0.05), 0.12); w('boot', (0.88, 0.88, 0.85), 0.4); w('hull', (0.80, 0.25, 0.05), 0.55, 1); w('strake', (0.92, 0.915, 0.88), 0.5, 3); w('stripe', (0.80, 0.25, 0.05), 0.5, 2)
    w('house', (0.92, 0.915, 0.88), 0.5, 3); w('visor', (0.80, 0.25, 0.05), 0.5, 2); w('roof', (0.86, 0.86, 0.83), 0.35, 3); w('mast', (0.92, 0.915, 0.88), 0.5, 3); w('inner', (0.86, 0.86, 0.83), 0.32); w('cap', (0.47, 0.27, 0.13), 0.5)
    w('deck', (0.40, 0.47, 0.44), 0.2, 4); w('nonslip', (0.33, 0.39, 0.37), 0.08, 4); w('tread', (0.33, 0.39, 0.37), 0.10); w('mat', (0.085, 0.09, 0.095), 0.10); w('lin', (0.70, 0.55, 0.37), 0.35); w('wood', (0.50, 0.31, 0.16), 0.35)
    w('steel', (0.76, 0.78, 0.80), 0.8, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.70, 0.72, 0.74), 0.6, 0, 0.7); w('galv', (0.60, 0.62, 0.63), 0.4, 0, 0.6)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.045, 0.045, 0.05), 0.25); w('gasket', (0.03, 0.03, 0.035), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5)
    w('cush', (0.33, 0.17, 0.11), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.86, 0.86, 0.83), 0.35); w('plot', (0.10, 0.36, 0.42), 0.8, emit=0.25)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.10, 0.36, 0.20), 0.4); w('rope', (0.20, 0.34, 0.58), 0.12); w('rope2', (0.72, 0.66, 0.50), 0.10)
    w('orange', (0.93, 0.36, 0.05), 0.4); w('crate', (0.10, 0.30, 0.52), 0.4); w('tag', (0.93, 0.80, 0.12), 0.4); w('wire', (0.30, 0.31, 0.32), 0.5)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['wood']

MARKS = [(3.4, -1, W + 0.26, 0.20), (2.8, 1, W + 0.26, 0.18), (6.6, 1, W + 0.34, 0.14), (3.58, -1, W + 0.26, 0.12)]
FREE = [(2.72, 0.44), (3.80, 0.44), (4.88, 0.44)]; ZFR, HFR = ZD + 0.085, 0.115; SCUP = (0.90, 0.24)          # the freeing ports along the working deck; the two scuppers through the transom out of the bin
HOLD = (3.24, 4.48, -0.66, 0.66); HC = 3.86; NOTCH = (0.84, W + 1.17)            # the hold; the transom's opening for the nets (half breadth, sill)
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, hull=('hull', 'strake'), marks=MARKS, rust=[x + l / 2 for x, l in FREE], yellow=0.16, work=[(4.9, -1.1, 0.7), (3.9, -0.9, 0.6), (2.9, -0.7, 0.6), (3.9, 1.0, 0.5), (1.2, 0, 1.0)], grime=0.13)

def stations(fine):
    sp = [XA, XD0, X_KA - 0.02, X_KA, XN, XS, XFD, XF]
    if not fine: return sorted(sp + [0.04, 0.32, 0.8, 2.22, 2.54, 4.0, 6.9, 8.2, 9.3, 10.35])
    sp += [0.008, 0.02, 0.036, 0.055, 0.08, 0.108, 0.17, 0.20, 0.24, 0.28, 0.33, 0.39, 0.46, 0.54, 2.20, 2.245, 2.29, 2.335, 2.425, 2.47, 2.515, 2.56, 10.2, 10.3, 10.38, 10.45, 10.51, 10.56, 10.60, 10.635]; xs = [0.12 * i for i in range(5, 85)]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.04 for s in sp)] + sp})
MATS = {'t': 'hull', 'b': 'hull', 'w': 'strake', 'e': 'stripe'}; KIND = {'w': 3, 'e': 2}
def hull_shell(M, fine=True):
    mats = {k: C[v] for k, v in MATS.items()}; cp = [C['cap']] * 3; ins = cp + [C['inner']] * 5
    zones = [(XA, XD0, flat, cp + [C['cap']] * 2, C['inner']), (XD0, XN, deckp(lambda x: ZN), ins + [C['deck']] * 5, C['inner']), (XN, XS, deckp(lambda x: ZD), ins + [C['deck']] * 5, C['inner']), (XS, XFD, deckp(z_deck), ins + [C['deck']] * 5, C['inner']), (XFD, XF, flat, cp + [C['cap']] * 2)]
    K.shell(M, stations(fine), lambda x: section(x, fine), zones, xof, mats, KIND)
def paint_transom(M):
    """the strake's white and the line under the cap carried across the transom"""
    for z, m in ((zkn(0), 'strake'), (zs(0) - BAND, 'stripe')):
        g = [f for f in M.bm.faces if f.normal.x < -0.99 and f.calc_center_median().x < 0.004]; bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(0, 0, z), plane_no=(0, 0, 1))
        for f in M.bm.faces:
            f.normal_update()
            if f.normal.x < -0.99 and f.calc_center_median().x < 0.004 and f.calc_center_median().z > z: f.material_index = M.mi(C[m])

def cutters():
    out = []
    for sg in (1, -1):
        out.append(((0.07, sg * SCUP[0], ZN + 0.10), (0, 1, 0), (0, 0, 1), rr(0, 0, SCUP[1], 0.10, 0.04, 5), 0.12))
        for x0, l in FREE: xc = x0 + l / 2; out.append(((xc, sg * (side_y(xc, ZFR) + ybw(xc, ZFR)) / 2, ZFR), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HFR, 0.045, 5), 0.14))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.020, 14), 0.04))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.02), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.04, 3), 0.06))
    b, z0 = NOTCH; out.append(((0.07, 0, 0), (0, 1, 0), (0, 0, 1), [(-b, z0 + 0.06), (-b + 0.02, z0 + 0.02), (-b + 0.06, z0), (b - 0.06, z0), (b - 0.02, z0 + 0.02), (b, z0 + 0.06), (b, zs(0) + 0.2), (-b, zs(0) + 0.2)], 0.12))
    return out
def linings(A):
    for sg in (1, -1):
        K.tube(A, [(-0.001, sg * SCUP[0] + p, ZN + 0.10 + q) for p, q in rr(0, 0, SCUP[1], 0.10, 0.04, 5)], (1, 0, 0), XD0 + 0.002, C['inner'])
        for x0, l in FREE: K.scupper(A, side_y, lambda x, z: ybw(x, z), x0 + l / 2, ZFR, l, HFR, sg, C)
    for x, sg, z, _ in MARKS: K.outlet(A, side_y, x, z, sg, C)
    # the notch in the transom: its sill and its cheeks plated with steel where the nets run
    b, z0 = NOTCH; zt = capz(0); q = [(-b, zt), (-b, z0 + 0.06), (-b + 0.02, z0 + 0.02), (-b + 0.06, z0), (b - 0.06, z0), (b - 0.02, z0 + 0.02), (b, z0 + 0.06), (b, zt)]; cy = 0.0
    for (ya, za), (yb_, zb_) in zip(q, q[1:]): o = V((0, zb_ - za, -(yb_ - ya))) * -1; A.poly([(-0.004, ya, za), (-0.004, yb_, zb_), (XD0 + 0.004, yb_, zb_), (XD0 + 0.004, ya, za)], C['steel'], o)
    for x, d in ((-0.003, -1), (XD0 + 0.003, 1)):
        w = 0.055; qo = [(-b - w, zt), (-b - w, z0 + 0.02), (-b - 0.01, z0 - w + 0.01), (-b + 0.05, z0 - w), (b - 0.05, z0 - w), (b + 0.01, z0 - w + 0.01), (b + w, z0 + 0.02), (b + w, zt)]
        for k in range(7): A.poly([(x, *q[k]), (x, *q[k + 1]), (x, *qo[k + 1]), (x, *qo[k])], C['steel'], (d, 0, 0))


# ---------- the wheelhouse: upright, its front raking a little aft, round-cornered panes, a moulded roof with a visor ----------
WX0, WX1, WY = 5.52, 7.46, 1.10; Z0 = ZS + 0.050; RAKE = 0.20; ZKN = Z0 + 0.92; XCN, YF = 0.40, 0.62
PLAN = [(WX0, -WY), (WX1 - XCN, -1.02), (WX1, -YF), (WX1, YF), (WX1 - XCN, 1.02), (WX0, WY)]
H = K.House(PLAN, Z0, ZS - 0.03, Z0 + 1.00, Z0 + 1.70, Z0 + 1.96, lean=lambda x, z: -RAKE * max(0.0, z - ZKN) / 1.0 * max(0.0, min(1.0, (x - 6.3) / (WX1 - XCN - 6.3))))
def wall_y(x): return lerp(WY, 1.02, (x - WX0) / (WX1 - XCN - WX0))
DU = (0.92, 1.58); DZ = 1.84; OVER, BRIM_H, AFT_O = 0.15, 0.13, 0.42
def panes():
    ls = H.len(0); lf = H.len(1); a, b = H.zs, H.zh; side = [('win', 0.20, 0.60, a, b, 0.11), ('win', 0.76, ls - 0.13, a, b, 0.11)]; rev = [('win', ls - w[2], ls - w[1], *w[3:]) for w in reversed(side)]; m = H.len(2) / 2; cor = [('win', 0.08, lf - 0.08, a, b, 0.10)]
    return [side, cor, [('win', 0.06, m - 0.05, a, b, 0.10), ('win', m + 0.05, 2 * m - 0.06, a, b, 0.10)], cor, rev, [('win', 0.18, 0.76, a - 0.02, b, 0.10), ('door', DU[0], DU[1], Z0 + 0.002, Z0 + DZ)]]
EXTRA = []; SKIP = (6.16, -0.30); WHEEL_Y = -0.30; XCON = 6.64; SCR = [(0.00, 0.26, 0.12, 0.90)]; EXH = (6.02, 0.74)
def house(A, G, fine=True):
    s = C['steel']; K.windows(A, G, H, panes(), C['house'], C['lin'], C['gasket'], C['glass'], fine, zk=ZKN); A.poly([(x, y, Z0) for x, y in H.inner()], C['tread'], (0, 0, 1))
    if fine: K.door(A, G, H, 5, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, handle=1)
    else: K.door_leaf(A, G, H, 5, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, fine=False)
    top = [(p[0] + H.lean(p[0], H.zr) - (AFT_O if p[0] < WX0 + 0.01 else 0), p[1]) for p in PLAN]
    crown = K.mould_roof(A, top, H.zr, BRIM_H, 0.06, C['visor'], C['roof'], C['lin'], over=OVER, r=[0.10, 0.24, 0.24, 0.24, 0.24, 0.10], fine=fine)
    pt, n = K.helm(A, Z0, XCON, -0.60, 0.44, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.07, scr=SCR)
    if not fine: return crown
    for ya, yb, ta, tb in SCR: q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4; A.poly([c + (p - c) * 0.80 + n * 0.0152 for p in q], C['plot'], n)
    F.helm_seat(A, (5.94, SKIP[1], Z0), (1, 0, 0), 0.74, s, C['cush']); K.headliner(A, 6.62, 6.80, -0.66, 0.28, H.zr, C)
    rbox(A, 5.62, 6.52, 0.52, 0.96, Z0 + 0.002, Z0 + 0.42, C['lin'], 0.014); rbox(A, 5.63, 6.51, 0.53, 0.95, Z0 + 0.42, Z0 + 0.50, C['cush'], 0.020)                       # the settee to port
    K.wipers(A, H, [(2, 0.31, 0.43), (2, 2 * YF - 0.31, 2 * YF - 0.43), (1, H.len(1) / 2, H.len(1) / 2 - 0.10), (3, H.len(3) / 2, H.len(3) / 2 + 0.10)], C)
    for sg in (1, -1):                                          # the varnished grab rail along each side on its brackets; the rails on the roof; the name board's lamp
        for x in (5.72, 6.32, 6.92): rbox(A, x - 0.018, x + 0.018, min(sg * (wall_y(x) - 0.002), sg * (wall_y(x) + 0.050)), max(sg * (wall_y(x) - 0.002), sg * (wall_y(x) + 0.050)), H.zs - 0.175, H.zs - 0.130, C['wood'], 0.006)
        sweep(A, [(5.64, sg * (wall_y(5.64) + 0.056), H.zs - 0.15), (7.00, sg * (wall_y(7.0) + 0.056), H.zs - 0.15)], 0.019, C['wood'], 10)
        K.rail(A, [(x, sg * 0.90, crown(x, 0.90) - 0.002) for x in (5.40, 5.98, 6.56)], 0.085, s, r=0.012, rp=0.010, br=0.05, base=0.022)
    K.louvre(A, (WX0, 0.86, Z0 + 0.42), (-1, 0, 0), (0, 1, 0), 0.24, 0.26, C['house'], C['dark'])
    lathe(A, (WX0 - 0.004, WY - sum(DU) / 2, H.zr - 0.06), (-1, 0, 0), [(0, 0.040), (0.030, 0.040), (0.036, 0.034), (0.055, 0.020)], C['lens'], 16)                              # the lamp over the door
    # the dry exhaust up through the roof in its lagging, with a collar and a flap
    ex, ey = EXH; zr = crown(ex, ey); lathe(A, (ex, ey, zr - 0.006), (0, 0, 1), [(0, 0.115), (0.015, 0.115), (0.03, 0.095), (0.055, 0.082)], C['galv'], 20); lathe(A, (ex, ey, zr + 0.03), (0, 0, 1), [(0, 0.066), (0.46, 0.066), (0.47, 0.050), (0.78, 0.050), (0.78, 0.042), (0.70, 0.040)], [C['alu'], C['alu'], C['galv'], C['galv'], C['black']], 20)
    for z in (0.12, 0.30, 0.44): F.atorus(A, (ex, ey, zr + 0.03 + z), (0, 0, 1), 0.066, 0.006, lambda a: s, seg=20, rseg=5)
    obox(A, (ex - 0.022, ey, zr + 0.845), V((0.052, 0, 0.030)), V((0, 0.055, 0)), V((-0.002, 0, 0.004)), C['galv'])
    # the hauler's station on the after wall to starboard: the hydraulic valve block with its levers, a repeater, the stop
    ys_, zs_ = -0.82, Z0 + 0.62; rbox(A, WX0 - 0.10, WX0 + 0.004, ys_ - 0.13, ys_ + 0.13, zs_ - 0.10, zs_ + 0.10, C['galv'], 0.010)
    for k in range(3): y = ys_ - 0.075 + 0.075 * k; lathe(A, (WX0 - 0.10, y, zs_), (-1, 0, 0), [(-0.002, 0.022), (0.014, 0.022), (0.020, 0.012)], C['dark'], 12); sweep(A, [(WX0 - 0.115, y, zs_), (WX0 - 0.165, y, zs_ + 0.12)], 0.007, s, 8); lathe(A, (WX0 - 0.162, y, zs_ + 0.113), (-0.4, 0, 1), [(0, 0.008), (0.008, 0.015), (0.026, 0.015), (0.034, 0.006)], C['black'] if k else C['lampR'], 12)
    for k in range(3): y = ys_ - 0.07 + 0.07 * k; sweep(A, bend([(WX0 - 0.05, y, zs_ - 0.098), (WX0 - 0.05, y, zs_ - 0.22), (WX0 - 0.02, y, zs_ - 0.40), (WX0 - 0.02, y, ZD + 0.05)], 0.06), 0.011, C['black'], 8)
    return crown


# ---------- the trunk cabin before the house: low, rounded, with a porthole pair on each side, a hatch and grab rails ----------
TX0, TX1 = WX1 - 0.10, 8.92; TPL = [(TX0, -0.92), (8.30, -0.80), (TX1, -0.46), (TX1, 0.46), (8.30, 0.80), (TX0, 0.92)]; ZT = K.smooth([(TX0, W + 1.32), (TX1, W + 1.38)])
def trunk(A, G, fine=True):
    m = C['house']; n = 5 if fine else 1; ring = lambda o, z: [(x, y, z(x, y)) for x, y in K.round_plan(offset_poly(TPL, o), [0.03, 0.30, 0.24, 0.24, 0.30, 0.03], n)]; top = lambda x, y, d=0.0: ZT(x) + 0.05 * (1 - (y / 0.9) ** 2) - d
    R = [ring(0.012, lambda x, y: z_deck(x) - 0.02), ring(0.010, lambda x, y: z_deck(x) + 0.05), ring(0.0, lambda x, y: z_deck(x) + 0.06), ring(-0.03, lambda x, y: top(x, y, 0.075))] + ([ring(-0.045, lambda x, y: top(x, y, 0.035)), ring(-0.075, lambda x, y: top(x, y, 0.010))] if fine else []) + [ring(-0.12, top)]
    F.loft(A, R, lambda i: m, cap0=False, cap1=False, out=lambda mid, c: V((mid.x - c.x, mid.y - c.y, 0.3)))
    last = R[-1]; cx = 8.1; TR = [last] + [[(cx + (x - cx) * k, y * k, top(cx + (x - cx) * k, y * k)) for x, y, _ in last] for k in ((0.75, 0.5, 0.25) if fine else (0.5,))]; F.loft(A, TR, lambda i: C['roof'], cap0=False, cap1=True, out=lambda mid, c: V((0, 0, 1)))
    if not fine: return
    for sg in (1, -1):
        for x in (7.74, 8.14):                                  # the portholes: a steel ring with its bolts, the pane inside it
            t = (x - TX0) / (8.30 - TX0); y = lerp(0.92, 0.80, t) - 0.010; z = (z_deck(x) + top(x, 0.85)) / 2; nr = V((0.09, sg * 1.0, 0.05)).normalized(); c = V((x, sg * y, z)); lathe(A, c - nr * 0.01, nr, [(0, 0.112), (0.022, 0.112), (0.030, 0.104), (0.030, 0.088), (0.014, 0.084)], s_ := C['steel'], 28); u = nr.cross(V((0, 0, 1))).normalized(); w = u.cross(nr); G.poly([c + nr * 0.008 + u * (0.085 * math.cos(a)) + w * (0.085 * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]], C['glass'], nr)
            for k in range(6): a = math.pi / 6 + k * math.pi / 3; lathe(A, c + nr * 0.019 + (u * math.cos(a) + w * math.sin(a)) * 0.099, nr, [(0, 0.008), (0.006, 0.008), (0.009, 0.004)], s_, 6)
        K.rail(A, [(x, sg * lerp(0.76, 0.66, (x - 7.6) / 0.8), top(x, 0.72) - 0.002) for x in (7.62, 8.02, 8.42)], 0.075, C['wood'], r=0.016, rp=0.012, br=0.05, base=0.022)
    zz = top(8.28, 0) + 0.02; rbox(A, 8.02, 8.54, -0.26, 0.26, zz - 0.06, zz + 0.012, C['alu'], 0.012); F.hatch_lid(A, 8.05, 8.51, -0.23, 0.23, zz + 0.026, C['glass'], C['steel'], t=0.016)
    F.mushroom_vent(A, (7.62, 0.34, top(7.62, 0.34) - 0.004), C['steel'], r=0.045, h=0.10); F.mushroom_vent(A, (7.62, -0.34, top(7.62, 0.34) - 0.004), C['steel'], r=0.045, h=0.10)


# ---------- the mast on the roof with its steep derrick over the hold, the radar's shelf, the lamps; the gallows over the bin ----------
MX = 5.72; ZM = H.zr + BRIM_H; ZMH = ZM + 2.35; WHITE = (MX, 0.0, ZMH + 0.10); LAMP = (6.62, H.zr - 0.115); ZPL = ZM + 1.02; RXY = (MX + 0.36, 0.0)
BOOM = (V((MX - 0.13, 0, ZM + 0.30)), V((3.92, 0, ZM + 1.62)))
def mast(A, crown, fine=True):
    m = C['mast']; s = C['steel']; z0 = crown(MX, 0) - 0.01
    lathe(A, (MX, 0, z0), (0, 0, 1), [(0, 0.15), (0.022, 0.15), (0.030, 0.10), (0.10, 0.078)], C['galv'], 20 if fine else 8)
    F.loft(A, [[(MX + a, b, z) for a, b in rr(0, 0, 2 * r1, 2 * r2, 0.03, 3 if fine else 1)] for z, r1, r2 in ((z0 + 0.02, 0.080, 0.070), (ZM + 0.9, 0.070, 0.060), (ZM + 1.7, 0.050, 0.044), (ZMH, 0.036, 0.034))], lambda i: m, cap0=False, cap1=True); F.allround_lantern(A, WHITE, C['lampW'], C['gasket'], R=0.04, H=0.08)
    a, b = BOOM; d = (b - a).normalized(); acyl(A, a, b, 0.046, lambda q: m, seg=14 if fine else 6, r1=0.034); sweep(A, [b - d * 0.03 + V((0, 0, 0.035)), (MX - 0.045, 0, ZMH - 0.16)], 0.007, C['wire'], 5)
    rbox(A, MX - 0.02, RXY[0] + 0.28, -0.26, 0.26, ZPL - 0.028, ZPL, m, 0.008 if fine else 0.0)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):           # the side lights on the house under the visor, a black screen behind
        y = wall_y(LAMP[0]) - 0.004; rbox(A, LAMP[0] - 0.17, LAMP[0] + 0.06, min(sg * y, sg * (y + 0.014)), max(sg * y, sg * (y + 0.014)), LAMP[1] - 0.060, LAMP[1] + 0.060, C['gasket'], 0.004); F.side_lantern(A, (LAMP[0], sg * (y + 0.052), LAMP[1]), (1, 0, 0), (0, sg, 0), l, C['gasket'], C['black'], R=0.03, H=0.05)
    gallows(A, fine)
    if not fine: return
    for sg in (1, -1): F.prism_side(A, [(MX + 0.05, ZPL - 0.026), (RXY[0] + 0.18, ZPL - 0.026), (MX + 0.05, ZPL - 0.30)], sg * 0.05 - 0.006, sg * 0.05 + 0.006, m)
    rbox(A, MX - 0.20, MX - 0.06, -0.055, 0.055, ZM + 0.235, ZM + 0.36, C['galv'], 0.010); lathe(A, (MX - 0.13, 0, ZM + 0.20), (0, 0, 1), [(0, 0.022), (0.20, 0.022), (0.21, 0.014)], s, 12)                  # the gooseneck
    # the derrick's tackle: a block at its head, one at the hook, the fall made fast at the mast, and the light under it
    c = b - d * 0.05 + V((0, 0, -0.10)); hk = V((MX - 0.62, 0, ZM + 0.62))
    lathe(A, c + V((0, -0.024, 0)), (0, 1, 0), [(0, 0.052), (0.004, 0.058), (0.044, 0.058), (0.048, 0.052)], C['wood'], 18); sweep(A, [b - d * 0.05 + V((0, 0, -0.03)), c + V((0, 0, 0.05))], 0.008, s, 6)
    for o in (-0.014, 0.014): sweep(A, [c + V((0, o, -0.04)), hk + V((0, o, 0.05))], 0.006, C['rope2'], 6)
    lathe(A, hk + V((0, -0.022, 0)), (0, 1, 0), [(0, 0.046), (0.004, 0.052), (0.040, 0.052), (0.044, 0.046)], C['wood'], 18); sweep(A, bend([hk - V((0, 0, 0.045)), hk - V((0, 0, 0.12)), hk - V((0.055, 0, 0.15)), hk - V((0.075, 0, 0.09))], 0.03), 0.009, s, 8); sweep(A, [hk - V((0, 0, 0.12)), (MX - 0.10, 0.03, ZM + 0.24)], 0.006, C['rope2'], 6)
    K.flood(A, (MX - 0.15, 0.16, ZM + 1.30), (-1, 0, -0.75), C, None); K.flood(A, (MX - 0.15, -0.16, ZM + 1.30), (-1, 0, -0.75), C, None); sweep(A, [(MX - 0.10, -0.20, ZM + 1.36), (MX - 0.10, 0.20, ZM + 1.36)], 0.014, m, 8)
    for x, y, zt in ((WX0 - 0.10, 0.86, 0.10), (WX0 - 0.10, -0.86, 0.10), (6.98, 0.0, 0.14)):                                                       # the shrouds with their bottle screws, the forestay
        e = V((x, y, crown(x, y) + 0.02)); t = V((MX, 0, ZMH - zt)); dd = (t - e).normalized(); sweep(A, [e + dd * 0.02, t], 0.005, C['wire'], 5); sweep(A, [e + dd * 0.04, e + dd * 0.20], 0.011, s, 8); F.atorus(A, e, (0, 1, 0), 0.020, 0.006, lambda q: s, seg=12, rseg=5); K.foot(A, (x, y, crown(x, y) - 0.004), 0.034, s)
    sweep(A, [(MX, -0.46, ZM + 1.62), (MX, 0.46, ZM + 1.62)], 0.017, m, 8); F.whip(A, (MX, 0.43, ZM + 1.63), 1.85, C['board'], r0=0.013, r1=0.005, m_joint=s, m_foot=s); F.gps(A, (MX, -0.43, ZM + 1.63), C['board'], r=0.055, h=0.08, m_post=s); F.gps(A, (MX, -0.24, ZM + 1.63), C['board'], r=0.040, h=0.12, m_post=s)
    F.searchlight(A, (6.86, 0.0 - 0.34, crown(6.86, 0.34) - 0.006), (1, 0, -0.05), 0.095, C['galv'], C['lens'], C['galv']); K.horn(A, (6.52, 0.30, crown(6.52, 0.30) + 0.075), 0.30, s); sweep(A, [(6.58, 0.30, crown(6.58, 0.30) - 0.004), (6.58, 0.30, crown(6.58, 0.3) + 0.065)], 0.009, s, 6)
    for y in (-0.72, 0.72): K.flood(A, (WX0 - AFT_O - OVER + 0.06, y, H.zr - 0.085), (-1, 0, -0.3), C, H.zr - 0.03)
GX = 2.12; ZGT = ZN + 2.12
def gallows(A, fine=True):
    """the pipe frame across the bin's forward end, on the high bulwark: the nets are led over its bar, the lights for the setting hang from it"""
    m = C['alu']; n = 5 if fine else 1; yf = cap_y(GX); P = bend([(GX, -yf, capz(GX) - 0.002), (GX, -yf + 0.04, ZGT - 0.02), (GX, -yf + 0.10, ZGT), (GX, yf - 0.10, ZGT), (GX, yf - 0.04, ZGT - 0.02), (GX, yf, capz(GX) - 0.002)], 0.22, n); sweep(A, P, 0.036, m, 12 if fine else 5)
    if not fine: return
    s = C['steel']
    for sg in (1, -1):
        rbox(A, GX - 0.09, GX + 0.09, min(sg * (yf - 0.046), sg * (yf + 0.046)), max(sg * (yf - 0.046), sg * (yf + 0.046)), capz(GX) - 0.003, capz(GX) + 0.012, m, 0.004); sweep(A, [(GX - 0.03, sg * (yf - 0.035), capz(GX) + 0.62), (1.50, sg * cap_y(1.50), capz(1.5) + 0.01)], 0.020, m, 10); K.foot(A, (1.50, sg * cap_y(1.5), capz(1.5) - 0.002), 0.040, m)
        sweep(A, [(GX, sg * (yf - 0.05), ZGT - 0.34), (GX, sg * (yf - 0.42), ZGT - 0.01)], 0.018, m, 8)
        K.flood(A, (GX - 0.07, sg * 0.95, ZGT - 0.075), (-1, 0, -0.9), C, ZGT - 0.02); K.flood(A, (GX + 0.07, sg * 0.55, ZGT - 0.075), (1, 0, -0.9), C, ZGT - 0.02)
    lathe(A, (GX, -0.42, ZGT - 0.105), (0, 1, 0), [(0, 0.062), (0.03, 0.062), (0.05, 0.040), (0.79, 0.040), (0.81, 0.062), (0.84, 0.062)], C['rubber'], 20)                                                # the roller the nets are led over
    for y in (-0.44, 0.44): obox(A, (GX, y, ZGT - 0.07), V((0.030, 0, 0)), V((0, 0.008, 0)), V((0, 0, 0.075)), m)


# ---------- on deck ----------
def cap_y(x): return ysh(x) - CAP * 0.52
POLE = (0.085, 1.02); FIL = 5.16; HX = 4.90; GUT = (2.62, 3.20); ZG = ZD + 0.92; JIG = [(-1, 3.02), (-1, 4.30)]
def deck_fittings(A, fine=True):
    s = C['steel']; g = C['galv']; px, py = POLE; zp = capz(0)
    lathe(A, (px, py, zp - 0.004), (0, 0, 1), [(0, 0.040), (0.010, 0.040), (0.014, 0.026), (0.13, 0.026)], g, 12); sweep(A, [(px, py, zp + 0.02), (px - 0.09, py, zp + 1.10)], 0.015, C['wood'], 8); F.stern_lantern(A, (px - 0.095, py, zp + 1.15), (-1, 0, 0), C['lampW'], C['gasket'])
    # the fender on the strake's lower edge, right round from the stem to the stern
    X = [0.0, 0.008, 0.02, 0.036, 0.055, 0.08, 0.108, 0.14, 0.17, 0.20, 0.24, 0.28, 0.33, 0.39, 0.46, 0.54, 0.65, 0.9] + [1.3 + 0.35 * i for i in range(24)] + [9.7, 9.95, 10.15, 10.30, 10.42, 10.52, 10.60, 10.65] if fine else [0.0, 0.24, 0.9, 2.8, 7.0, 8.8, 10.0, 10.62]
    for sg in (1, -1):
        P = [V((-0.002, sg * y, zkn(0))) for y in ((0.0, 0.5, 0.95) if fine else (0.0, 1.0))] + [V((x, sg * (ykn(x) - 0.002), zkn(x) + 0.004)) for x in X]
        def nr(i, P=P, sg=sg): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; return V((-(b.y - a.y) * sg, (b.x - a.x) * sg, 0)) if i > 0 else V((-1, 0, 0))
        K.dfender(A, P, nr, C['rubber'], 0.044, 0.042)
    zl = K.hatch(A, *HOLD, deck_z, 0.28, C['inner'], C['board'], g, C['black'], fine=fine)
    # the wide roller in the transom that the nets run out over, between its two cheeks, a standing roller at each side of it
    b, z0 = NOTCH; zr = z0 + 0.115; q = [(0.0, 0.05), (0.03, 0.085)] + [(0.03 + (2 * b - 0.18) * k / 8, 0.085 + 0.012 * abs(2 * k / 8 - 1) ** 2) for k in range(1, 8)] + [(2 * b - 0.15, 0.085), (2 * b - 0.12, 0.05)]
    lathe(A, (0.035, -b + 0.06, zr), (0, 1, 0), q if fine else [(0, 0.085), (2 * b - 0.12, 0.085)], s, 24 if fine else 8)
    for sg in (1, -1):
        rbox(A, -0.045, 0.115, min(sg * (b - 0.040), sg * (b - 0.022)), max(sg * (b - 0.040), sg * (b - 0.022)), z0 + 0.004, zr + 0.105, g, 0.004); lathe(A, (0.035, sg * (b - 0.065), zr), (0, sg, 0), [(0, 0.026), (0.052, 0.026), (0.060, 0.018)], C['dark'], 14)
        if fine: lathe(A, (0.070, sg * (b + 0.050), capz(0) - 0.002), (0, 0, 1), [(0, 0.050), (0.012, 0.050), (0.02, 0.034), (0.30, 0.034), (0.312, 0.046), (0.33, 0.046)], s, 18)
    if not fine: return
    # the bin's rail on the high bulwark, both sides round the quarter; the low open rail amidships; the rail round the foredeck
    for sg in (1, -1):
        K.rail(A, [(x, sg * cap_y(x), capz(x)) for x in (0.10, 0.44, 0.96, 1.44)], 0.30, s, r=0.018, rp=0.014, br=0.09)
        xs = [6.05, 6.90, 7.75, 8.55, 9.25, 9.85, 10.26]; ft = [(xof(x, zs(x)), sg * cap_y(x), capz(x)) for x in xs] + [(xof(10.48, zs(10.48)) - 0.02, sg * 0.10, capz(10.48))]
        K.rail(A, ft, 0.52, s, r=0.018, rp=0.014, posts=[1, 2, 3, 4, 5, 6], mid=(0.52,), br=0.14, lean=lambda i, sg=sg: (0.03 * max(0, i - 3) / 4, 0.035 * sg * (1 if i < 7 else 0.3), 0))
        for x in (0.70, 2.86 if sg < 0 else 2.72, 5.42, 7.30, 9.55): F.cleat(A, (xof(x, zs(x)), sg * (cap_y(x) - 0.002), capz(x)), (0, 0, 1), (0.1, sg * (cap_y(x + 0.05) - cap_y(x - 0.05)), zs(x + 0.05) - zs(x - 0.05)), 0.23, g)
        # the way up from the working deck to the side deck: a moulded step on each side of the house
        rbox(A, XS - 0.27, XS + 0.004, min(sg * 1.16, sg * 1.62), max(sg * 1.16, sg * 1.62), ZD + 0.004, ZD + 0.185, C['inner'], 0.016); rbox(A, XS - 0.245, XS - 0.03, min(sg * 1.20, sg * 1.58), max(sg * 1.20, sg * 1.58), ZD + 0.18, ZD + 0.191, C['mat'], 0.004)
        # the bin's side battens, bent along the bulwark's inside, and the loose boards in their channels across its forward end
        for z in (0.20, 0.42, 0.64): sweep(A, [(x, sg * (yin(x, ZN + z) - 0.012), ZN + z) for x in (0.42, 0.56, 0.75, 1.0, 1.3, 1.65, 2.0, 2.18)], 0.02, C['wood'], prof=[(-0.055, -0.010), (-0.055, 0.008), (-0.049, 0.014), (0.049, 0.014), (0.055, 0.008), (0.055, -0.010)], up=(0, -sg, 0))
        for k in range(2): rbox(A, XN - 0.058, XN - 0.022, min(sg * 0.50, sg * 1.62), max(sg * 0.50, sg * 1.62), ZN + 0.035 + 0.215 * k, ZN + 0.240 + 0.215 * k, C['wood'], 0.006)
        for y in (0.48, 1.62): rbox(A, XN - 0.070, XN - 0.010, sg * y - 0.022, sg * y + 0.022, ZN + 0.004, ZN + 0.49, g, 0.005)
        rbox(A, 2.80, 5.10, min(sg * 1.655, sg * 1.690), max(sg * 1.655, sg * 1.690), ZD + 0.004, ZD + 0.028, C['alu'], 0.004)                              # the lashing rail with its eyes
        for x in (3.05, 3.60, 4.15, 4.70): F.atorus(A, (x, sg * 1.672, ZD + 0.044), (0, 1, 0), 0.022, 0.006, lambda a: s, seg=14, rseg=6)
        for x, zz in ((8.62, 0.62), (7.30, 1.26)): F.mushroom_vent(A, (x, sg * zz * 1.0, deck_z(x, zz) - 0.004), s, r=0.045, h=0.09)
    K.rail(A, [(x, cap_y(x), capz(x)) for x in (3.36, 3.66, 3.96)], 0.26, s, r=0.016, rp=0.013, br=0.08); K.rail(A, [(x, cap_y(x), capz(x)) for x in (4.64, 4.92, 5.20)], 0.26, s, r=0.016, rp=0.013, br=0.08)
    for sd, x in JIG:                                           # the mounting plates for the jigging machines
        y = -sd * cap_y(x); rbox(A, x - 0.12, x + 0.12, y - 0.050, y + 0.050, capz(x) - 0.004, capz(x) + 0.014, C['alu'], 0.005); lathe(A, (x, y, capz(x) + 0.013), (0, 0, 1), [(0, 0.032), (0.05, 0.032), (0.05, 0.026), (0.01, 0.026)], s, 16)
        for a in (-0.09, 0.09):
            for q_ in (-0.032, 0.032): lathe(A, (x + a, y + q_, capz(x) + 0.013), (0, 0, 1), [(0, 0.010), (0.007, 0.010), (0.009, 0.005)], s, 6)
    for xa, xb in ((HOLD[0] + 0.07, HC - 0.09), (HC + 0.09, HOLD[1] - 0.07)): K.panel(A, xa, xb, HOLD[2] + 0.08, HOLD[3] - 0.08, lambda x, y: zl, 0.008, C['nonslip'], r=0.04, step=0.3)
    # the wear plate over the starboard rail where the nets come in
    XP = [HX - 0.42 + 0.14 * k for k in range(7)]
    for a, b_ in zip(XP, XP[1:]):
        f = lambda x: [V((x, -(ysh(x) - CAP - 0.004), zs(x) - 0.10)), V((x, -(ysh(x) - CAP - 0.004), capz(x) + 0.004)), V((x, -(ysh(x) - 0.012), capz(x) + 0.004)), V((x, -(ysh(x) + 0.004), zs(x) - 0.008)), V((x, -(side_y(x, zkn(x) + 0.06) + 0.004), zkn(x) + 0.06))]
        for k, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 1), (0, -1, 0))): p, r_ = f(a), f(b_); A.poly([p[k], r_[k], r_[k + 1], p[k + 1]], s, o)
    # the step at the door, the step up to the bin, the rubber mats
    dy = WY - sum(DU) / 2; rbox(A, WX0 - 0.30, WX0 - 0.002, dy - 0.40, dy + 0.40, ZD + 0.02, ZD + 0.215, C['wood'], 0.010); rbox(A, WX0 - 0.275, WX0 - 0.03, dy - 0.36, dy + 0.36, ZD + 0.212, ZD + 0.222, C['mat'], 0.004); rbox(A, XN + 0.004, XN + 0.24, -0.38, 0.38, ZD + 0.02, ZD + 0.165, C['wood'], 0.010)
    for x0, x1, y0, y1 in ((2.66, 3.16, 0.40, 1.60), (3.24, 4.48, 0.76, 1.60), (4.56, 5.18, 0.28, 1.60), (2.66, 3.16, -1.00, -0.42), (3.24, 4.48, -1.60, -0.76), (4.56, 5.18, -1.60, -0.58)): K.panel(A, x0, x1, y0, y1, deck_z, 0.012, C['mat'], r=0.04, step=0.20, edge=C['rubber'])
    for y0, y1 in ((-1.10, -0.40), (-0.34, 0.34), (0.40, 1.10)): K.panel(A, 0.34, 2.24, y0, y1, deck_z, 0.012, C['mat'], r=0.05, step=0.20, edge=C['rubber'])
    # the foredeck: non-slip fields, the winch and the roller, a bitt; the side decks
    fy = lambda x: ybw(x) - 0.11; zn = lambda x, y: deck_z(x, y) + 0.008
    for sg in (1, -1):
        XQ = [5.80 + 0.16 * k for k in range(26)]
        for xa, xb in zip(XQ, XQ[1:]):
            inn = lambda x: (wall_y(min(x, 7.06)) + 0.09) if x < 7.20 else (1.06 if x < TX0 + 0.05 else lerp(1.01, 0.89, (x - TX0) / 0.94)) if x < 8.30 else lerp(0.89, 0.55, (x - 8.30) / 0.62) if x < 8.92 else 0.20
            if fy(xb) - inn(xb) < 0.12 or fy(xa) - inn(xa) < 0.12: continue
            A.poly([(x, sg * y, zn(x, y)) for x, y in ((xa, inn(xa)), (xb, inn(xb)), (xb, fy(xb)), (xa, fy(xa)))], C['nonslip'], (0, 0, 1))
    wx = 9.34; gy = K.windlass(A, wx, deck_z(wx) - 0.004, C); xe = xof(XF, zs(XF)); zc = capz(XF); F.bow_roller(A, (xe - 0.46, 0, zc - 0.03), (xe + 0.16, 0, zc + 0.05), s, C['rubber'], R=0.045, W=0.13, deck=lambda x: zc - 0.03, x_end=xe - 0.01); K.chain(A, [gy, (xe - 0.44, -0.03, zc + 0.05), (xe + 0.12, 0, zc + 0.10)], s)
    F.bitts(A, 9.80, 0.0, deck_z(9.80) - 0.004, g, h=0.26, r=0.045, gap=0.16, along=(0, 1))
    # the boat's own gutting table over the starboard rail, the fuel filler, the deck hose, crates, ropes, fenders, the bilge pump's handle
    K.tabletop(A, *GUT, -ysh(GUT[0]) - 0.05, -1.13, ZG, lambda x: capz(x), lambda x, y: deck_z(x, y) + 0.010, cap_y, C)
    lathe(A, (FIL, 1.40, deck_z(FIL, 1.4) + 0.010), (0, 0, 1), [(0, 0.052), (0.006, 0.052), (0.008, 0.040), (0.004, 0.036), (0.012, 0.030), (0.012, 0.0)], [s, s, s, C['dark'], C['chrome']], 20)
    for sg in (1, -1): sweep(A, bend([(5.30, sg * 1.08, ZD + 0.004), (5.30, sg * 1.08, ZD + 0.36), (5.40, sg * 1.08, ZD + 0.36), (5.40, sg * 1.08, ZD + 0.27)], 0.045), 0.018, s, 10)
    K.crate(A, (2.80, 1.32, ZD + 0.03), 0.60, 0.40, 0.21, C['crate'], ang=math.pi / 2, m_in=C['crate']); K.crate(A, (2.80, 1.315, ZD + 0.233), 0.60, 0.40, 0.21, C['orange'], ang=math.pi / 2 + 0.03, m_in=C['orange'])
    K.coil(A, (5.02, 0.92, deck_z(5.02, 0.9) + 0.014), 0.15, 0.012, 5, C['rope'], tail=(4.74, 1.10, ZD + 0.03)); K.coil(A, (9.02, 0.40, deck_z(9.02, 0.4) + 0.010), 0.14, 0.011, 4, C['rope2'], tail=(9.45, 0.34, deck_z(9.45, 0.34) + 0.02))
    for x in (6.45, 7.10): yf = yin(x + 0.09, ZS2(x) + 0.3) - 0.10; K.fender(A, (x, yf, ZS2(x) + 0.47), 0.42, 0.080, C['orange'], C['black'], C['rope2'], hang=0.05); sweep(A, [(x, yf, ZS2(x) + 0.47), (x, cap_y(x) - 0.045, capz(x) + 0.012)], 0.006, C['rope2'], 6)
    # the transom: two lifting eyes, the folded ladder to port under the bulwark
    for sg in (1, -1): lathe(A, (0.002, sg * 0.86, W + 0.42), (-1, 0, 0), [(0, 0.036), (0.008, 0.036), (0.012, 0.016)], s, 14); F.atorus(A, (-0.030, sg * 0.86, W + 0.42), (0, 1, 0), 0.028, 0.008, lambda a: s, seg=16, rseg=6)
    ladder(A)
LY = (0.28, 0.56)
def ladder(A):
    s = C['steel']
    for y in LY:
        sweep(A, bend([(0.004, y, W + 0.58), (-0.085, y, W + 0.58), (-0.085, y, W + 0.02)], 0.03), 0.014, s, 10); sweep(A, [(0.004, y, W + 0.12), (-0.085, y, W + 0.12)], 0.011, s, 8); K.foot(A, (0.0, y, W + 0.58), 0.032, s, (-1, 0, 0))
        yi = y + (0.02 if y < 0.4 else -0.02); sweep(A, bend([(-0.115, yi, W + 0.05), (-0.115, yi, W + 0.55)], 0.02), 0.011, s, 8)
    for z in (0.08, 0.28, 0.48): rbox(A, -0.103, -0.067, LY[0], LY[1], W + z - 0.010, W + z + 0.010, C['alu'], 0.004)
    for z in (0.18, 0.38): rbox(A, -0.132, -0.098, LY[0] + 0.02, LY[1] - 0.02, W + z - 0.010, W + z + 0.010, C['alu'], 0.004)


# ---------- under water: the shoe, the rudder on its stock, the propeller in its well, the bilge keels, the anodes, the transducer ----------
RX = 0.50; PROP = (0.90, 0.0, 0.60); PR = 0.36
def under(A, fine=True):
    s = lambda q: C['galv']; rbox(A, RX - 0.10, X_KA + 0.20, -0.045, 0.045, -0.006, 0.05, C['prop'], 0.008 if fine else 0.0); F.foil_rudder(A, (RX, 0.0), 0.09, 1.4, 0.56, C['af'], thick=0.13, top=lambda x: zb(max(x, 0.0)) - 0.035, n=12 if fine else 5, rows=6 if fine else 2); acyl(A, (RX - 0.04, 0, 0.05), (RX - 0.04, 0, zb(RX) + 0.06), 0.030, s, seg=10)
    px, py, pz = PROP
    if not fine: return                                          # (nobody sees the screw from afar: the far model stays under 4 000)
    acyl(A, (px + 0.06, 0, pz), (X_KA + 0.05, 0, pz), 0.024, s, seg=10); acyl(A, (X_KA - 0.05, 0, pz), (X_KA + 0.05, 0, pz), 0.06, lambda q: C['prop'], seg=14, r1=0.07); F.propeller(A, PROP, (1, 0, 0), PR, C['prop'], n=3, hub=0.20, pitch=0.75, skew=0.25, cpp=False, fine=fine)
    for sg in (1, -1): F.anode(A, (2.1, sg * (wk(2.1) + 0.004), 0.40), (0, sg, 0), (1, 0, 0), C['anode'], L=0.28, w=0.09, t=0.035, m_strap=C['steel'])
    acyl(A, (4.4, 0.52, zb(4.4) + 0.02), (4.4, 0.52, zb(4.4) + 0.14), 0.055, lambda q: C['dark'], seg=14)

def build(fine=True):
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT], [C['af'], C['boot'], C['hull']]); paint_transom(M); h = M.done(30)
    if fine: K.cut_holes(h, cutters())
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A)
    crown = house(A, G, fine); trunk(A, G, fine); mast(A, crown, fine); deck_fittings(A, fine); under(U, fine); out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    return [o for o in out if o], [g]


def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (7.35, 8.85); NAMEZ = (W + 0.44, W + 0.74)
def names(G):
    out = []; a, b = NAMEX
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(x, sg * (side_y(x, z) + 0.014), z) for x in xs] for z in NAMEZ])
    out.append([[G(-0.014, 0.75 - 1.5 * k / 12, z) for k in range(13)] for z in (W + 0.77, W + 1.07)]); return out
TUB = (3.86, -1.27); HP, FOV = -0.34, 62
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.03; zq = ZN + 0.03; dy = WY - sum(DU) / 2; xb = xof(XF, zs(XF)); ly = wall_y(LAMP[0]) + 0.072; gm = r(sum(GUT) / 2)
    kit = {'raft': [G(6.52, 0.0, ZM + 0.055) + [r(q)]], 'buoys': [G(WX0 - 0.03, 0.55, Z0 + 1.02) + [0.0], G(1.20, -(yin(1.2, ZN + 0.62) - 0.04), ZN + 0.62) + [r(-q)]], 'radar': G(RXY[0], 0, ZPL), 'garn': {'at': G(1.25, 0.62, zq), 'ry': 0.0}, 'stamps': {'at': G(2.01, -0.46, zq), 'ry': 0.0}, 'cargo': [G(1.25, 0.62, zq) + [0.0]]}
    return {'bower': {'kind': 'plog', 'kg': 20, 'fair': G(xb + 0.16, 0, capz(XF) + 0.10), 'gypsy': G(9.39, -0.157, deck_z(9.34) + 0.21), 'side': 0, 'deck': False},
            'eye': G(SKIP[0], SKIP[1], Z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(HX - 0.05, -1.20, zw) + [1.57], G(gm, -0.86, zw) + [1.57], G(4.90, 0.45, zw) + [3.14], G(3.86, 1.10, zw) + [-1.57]],
            'lights': [[G(*WHITE), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + 0.012, ly, LAMP[1]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + 0.012, -ly, LAMP[1]), [0.1, 1, 0.35], 'stbd'], [G(px - 0.095, py, capz(0) + 1.158), [1, 0.95, 0.85], 'stern'], [G(WX0 - AFT_O - 0.05, 0.0, H.zr - 0.09), [1, 0.95, 0.85], 'work'], [G(GX - 0.08, 0.0, ZGT - 0.09), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, dy, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(WX0 + 0.45, dy, Z0), 'to': 'helm', 'hinge': 'stbd'}], 'stairs': [{'from': G(WX0 - 0.68, dy, zw), 'to': G(WX0 + 0.36, dy, Z0)}],
            'names': names(G), 'nameHouse': nameplaces.name_house('garnsjark'), 'work': {'table': G(gm, -1.45, zw), 'tub': G(TUB[0], TUB[1], zw), 's': 0.85, 'own': True, 'top': r(ZG - WLE), 'gut': G(gm, -0.86, zw) + [1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.325), 'bunk': G(8.1, 0.4, W + 0.3), 'exhaust': G(EXH[0] - 0.05, EXH[1], ZM + 0.90),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(xb - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.6, 'rl': 1.6, 'open': False, 'hand': False,
            'pole': G(px - 0.09, py, capz(0) + 1.10), 'hauler': G(HX, -(cap_y(HX) - 0.02), zs(HX) + 0.42), 'filler': G(FIL, 1.40, deck_z(FIL, 1.4) + 0.05), 'kit': kit}

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; v, am, lcb = K.displacement(outline, XA, XF, WLE); xb = xof(XF, zs(XF))
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje mot %.1f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05))
    out.append(('lengde %.2f m mot %.1f' % (xb - XA, L), abs(xb - XA - L) / L < 0.01)); b = 2 * max(ykn(x) + 0.040 for x in (3, 4, 5, 6)); out.append(('bredde %.2f m med fenderlista mot %.1f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.05))
    out.append(('dypgang %.2f m til kjølens underkant mot %.1f' % (W, DRAFT), abs(W - DRAFT) < 0.02)); tip = zb(PROP[0]) - PROP[2] - PR; out.append(('propellen %.3f m klar av bunnen, %.3f av skoen' % (tip, PROP[2] - PR - 0.05), tip >= 0.05 and PROP[2] - PR - 0.05 >= 0.03))
    out.append(('arbeidsdekket %.2f m over vannet, ripa %.2f høy der, %.2f rundt bingen; fribord ved baugen %.2f' % (ZD - W, zs(4) - ZD, zs(1) - ZN, zs(XF) - W), ZD - W > 0.3 and 0.5 < zs(4) - ZD < 0.8))
    out.append(('garnbingen: %.2f x %.2f m, %.1f m3 opp til rullen' % (XN - XD0, 2 * ybw(1.2), (XN - XD0) * 2 * ybw(1.2) * (NOTCH[1] - ZN)), True))
    out.append(('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.8)); ey = Z0 + 1.65; out.append(('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.04))
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); out.append(('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)); out.append(('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55))
    out.append(('fri høyde under takets akterkant over arbeidsdekket %.2f m, under bommen %.2f, under galgens rulle over bingens dekk %.2f' % (H.zr - 0.03 - ZD, BOOM[1].z - 0.2 - ZD, ZGT - 0.17 - ZN), H.zr - 0.03 - ZD >= 1.85 and ZGT - 0.17 - ZN >= 1.85))
    t = ey - (zs(XF) + 0.05); d = (ey - W) / t * (XF - SKIP[0]) - (XF - SKIP[0]) if t > 0 else 999; out.append(('over baugen ser han vannet fra %.0f m foran den' % d, d < 60)); u = SKIP[1] + YF; w = panes()[2][0]; out.append(('skipperen bak styrbord frontrute (%.2f mot %.2f-%.2f)' % (u, w[1], w[2]), w[1] + 0.12 < u < w[2] - 0.12))
    K.rules(out, WLE, {'white': WHITE[2], 'side': LAMP[1], 'side_x': LAMP[0], 'mast_x': WHITE[0], 'pole': (POLE[0], capz(0) + 1.16)}, zbase, names=NAMEZ[1])
    for s, o in out: print(('OK   ' if o else 'FEIL ') + s)
    return all(o for _, o in out)

EYE = (SKIP[0], SKIP[1], Z0 + 1.65); ZC = ZD
K5 = ((0.4, 0.9, ZN + 1.9), (4.9, -0.4, ZD + 0.6))
SHOTS = [('bow3q', (18.4, -9.8, 5.0), (5.2, 0, 2.6), 38), ('stern3q', (-7.6, 8.2, 5.6), (4.8, 0, 2.6), 35)]
CLOSE = [('c_helm', (5.90, 0.35, 4.10), (7.20, -0.30, 3.4), 26, False, False), ('c_wh', (1.6, -4.0, 5.2), (6.2, 0.0, 3.8), 30, True, False), ('c_stern', (-3.6, -2.8, 4.4), (1.0, 0, 2.7), 32, True, False),
         ('c_bow', (13.8, -3.2, 4.4), (9.3, 0, 3.2), 32, True, False), ('c_under', (-3.0, -2.6, 0.3), (1.6, 0, 1.0), 30, False, False), ('c_work', (1.0, 2.2, 5.6), (3.9, -0.5, 2.3), 28, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True); ok = check()
    if 'check' in sys.argv: sys.exit(0 if ok else 1)
    reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'garn', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'garnsjark', 'name': 'Garnsjark 10,8 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    export_boat(build, to_game, to_game_n, OUT, 'garnsjark.glb', os.path.join(ROOT, 'src', 'data', 'boat-garnsjark.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-garnsjark-side.b64'), 5.4, 3.2, 12.4), dry='dry' in sys.argv,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o)))

if __name__ == '__main__': main()
