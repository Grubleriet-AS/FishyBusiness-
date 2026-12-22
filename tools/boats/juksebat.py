"""The fast jigging boat (juksebåt, steg 272, 22.12.2026; docs/planer/nye-bater.md, docs/skipsmodeller/juksebat-grunnlag.md): a 9.6 m planing
fibreglass boat for the mackerel and the saithe: a sharp hull with a hard chine and a high bow, a long low cabin trunk in front of a raked
wheelhouse amidships, and an open working deck aft with the hold and four jigging places along the rails. Jonas 22.12.2026: boats made
for certain species; the players had asked for a fast small boat for the jig.

The measures are those of a 31 ft jigging boat of the 2010s described in the trade press (9.60 m, 3.0 m beam, 420 hp, three jigging
machines, twelve 380 l tubs in the hold; the source is in the grunnlag). No drawing and no photograph is in the repository, and the
lines here are drawn for the game.

The hull is ONE surface (hullkit.shell). Nothing that can be bought is modelled in, only its place: no hauler, no jigging machines, no
tubs, no radar, no raft, no ring buoys. The plotter and the VHF are standard (VESSELS.juksebat.std) and part of her.

    python3.11 tools/boats/juksebat.py [fast] [dry] | check      (as plast31.py)

Frame: x forward from the transom, y to port, z up from the propeller's lowest point."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
import hullkit as K
from hullkit import rr, circle, lerp

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 9.6; BEAM = 3.0; DRAFT = 1.1; DISP = 6.5                    # VESSELS.juksebat
W = 1.10; WL = W; WLE = W; XA = 0.0; XF = 9.60; XM = 4.80; HB = BEAM / 2
ZD, ZS = W + 0.42, W + 0.76                                     # the working deck, the side decks by the house
XD0, XS, XFD = 0.11, 4.20, 8.90; CAP = 0.08
Z_AF = W + 0.05; Z_BT = W + 0.11
up = lambda T: [(x, z + W) for x, z in T]
SHEER = up([(0, 0.98), (3, 1.00), (5, 1.07), (7, 1.27), (8.5, 1.50), (XF, 1.68)])
YS = [(0, 1.36), (2.5, 1.445), (5, 1.45), (6.6, 1.38), (7.8, 1.15), (8.7, 0.80), (9.3, 0.40), (XF, 0.07)]
YC = [(0, 1.24), (4.5, 1.27), (6.2, 1.16), (7.4, 0.86), (8.4, 0.46), (9.1, 0.19), (XF, 0.06)]
ZC_ = up([(0, -0.22), (4.5, -0.16), (6.3, 0.02), (7.6, 0.27), (8.5, 0.66), (9.1, 1.12), (XF, 1.68)])
ZK = up([(0, -0.50), (2, -0.54), (5.5, -0.54), (6.8, -0.45), (7.8, -0.24), (8.5, 0.06), (9.0, 0.55), (9.35, 1.10), (XF, 1.68)])
ZS2 = up([(XS, 0.76), (6.4, 0.78), (7.4, 0.98), (8.6, 1.36), (XFD, 1.45)])
def zs(x): return interp(SHEER, x)
def ysh(x): return interp(YS, x)
def zk(x): return interp(ZK, x)
def chine(x): return max(zk(x), interp(ZC_, x))
def side_y(x, z):
    """the side's half-breadth at height z: full aft, hollow and flared towards the bow"""
    zc, s = chine(x), zs(x); u = max(0.0, min(1.0, (z - zc) / max(1e-6, s - zc))); yc = min(interp(YC, x), ysh(x)); return yc + (ysh(x) - yc) * u ** lerp(0.7, 1.45, K.ss(5.5, 8.6, x))
STRK = (0.215, 0.05, 0.04)                                       # the rubber strake under the sheer: from, to, standing out
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]"""
    zc, s, k = chine(x), zs(x), zk(x); yo = min(interp(YC, x), ysh(x)); e = min(1.0, (XF - x) / 0.5 + 0.02); wk = 0.035 * e; fl = 0.075 * e; P = [(0.0, k, 'b'), (wk, k, 'b')]; n = 5 if fine else 2
    for i in range(1, n + 1): t = i / n; P.append((lerp(wk, max(wk, yo - fl), t), lerp(k, zc - 0.012 * e, t) - 0.018 * math.sin(math.pi * t) * e, 'b'))
    P[-1] = P[-1][:2] + ('c',); P.append((yo, zc, 't')); h = 1 - max(0.0, (x - 9.0) / 0.6) ** 2; z = lambda d: max(zc, s - d * e); m = 7 if fine else 2
    for i in range(1, m + 1): zz = lerp(zc, z(STRK[0]), i / m); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('r',)
    if fine: P += [(side_y(x, z(STRK[0] - 0.02)) + STRK[2] * h, z(STRK[0] - 0.02), 'r'), (side_y(x, z(STRK[1] + 0.02)) + STRK[2] * h, z(STRK[1] + 0.02), 'r')]
    else: P.append((side_y(x, z(0.13)) + STRK[2] * h, z(0.13), 'r'))
    return P + [(side_y(x, z(STRK[1])), z(STRK[1]), 'e'), (ysh(x), s, 'e')]
def z_deck(x): return ZD if x < XS else interp(ZS2, min(x, XFD))
def ybw(x): return side_y(x, z_deck(x)) - 0.065
def camber(x, y): return 0.03 * (1 - min(1.0, (y / 1.4) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s), (y - min(0.012, y * 0.2), s + 0.010), (y - c, s + 0.010), (y * 0.35, s + 0.010), (0.0, s + 0.010)]
def deckp(zf):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); b = side_y(x, zd) - 0.065; return [(y, s), (y - 0.012, s + 0.010), (y - CAP, s + 0.010), (y - CAP - 0.004, s - 0.035), (b, zd + camber(x, b)), (b * 0.66, zd + camber(x, b * 0.66)), (b * 0.33, zd + camber(x, b * 0.33)), (0.0, zd + camber(x, 0))]
    return f

C = {}
def colours():
    """a graphite hull with a lime band under the sheer and round the roof, black antifouling, a pale grey house, grey decks
    (paint zones: 1 the hull, 2 the band, 3 the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.10, 0.11, 0.13), 0.15); w('boot', (0.86, 0.87, 0.86), 0.45); w('hull', (0.20, 0.23, 0.26), 0.8, 1); w('stripe', (0.52, 0.74, 0.13), 0.65, 2)
    w('house', (0.87, 0.88, 0.88), 0.65, 3); w('roof', (0.82, 0.83, 0.83), 0.45, 3); w('inner', (0.84, 0.85, 0.85), 0.35); w('cap', (0.80, 0.81, 0.81), 0.5)
    w('deck', (0.50, 0.54, 0.56), 0.2, 4); w('nonslip', (0.45, 0.49, 0.51), 0.10, 4); w('tread', (0.42, 0.45, 0.47), 0.2, 4); w('lin', (0.84, 0.85, 0.84), 0.3)
    w('steel', (0.78, 0.80, 0.82), 0.85, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.70, 0.72, 0.74), 0.6, 0, 0.7)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.05, 0.05, 0.06), 0.2); w('frame', (0.05, 0.05, 0.06), 0.55)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5); w('cush', (0.15, 0.16, 0.19), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.30, 0.32, 0.34), 0.35)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.12, 0.30, 0.62), 0.4)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['house']; C['whip'] = C['roof']

MARKS = [(2.35, -1, W + 0.24, 0.16), (1.2, 1, W + 0.22, 0.14)]
FREE = [(0.45, 0.40), (1.75, 0.40), (3.10, 0.40)]
HOLD = (1.55, 2.95, -0.62, 0.62); HC = 2.25
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, marks=MARKS, rust=[x + l / 2 for x, l in FREE], work=[(3.5, -0.9, 0.6), (2.6, -0.95, 0.5), (2.3, 0.95, 0.5), (1.0, -0.8, 0.5), (0.9, 0.8, 0.5)], grime=0.08)

def stations(fine):
    sp = [XA, XD0, XS, XFD, XF]
    xs = [0.16 * i for i in range(1, 50)] + [8.0 + 0.1 * i for i in range(16)] if fine else [1.4, 2.8, 5.4, 6.6, 7.6, 8.3, 9.2]
    if fine: sp += [XF - 0.03]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.03 for s in sp)] + sp})
MATS = {'t': 'hull', 'b': 'hull', 'c': 'hull', 'r': 'rubber', 'e': 'stripe'}; KIND = {'r': 3, 'e': 2}
def hull_shell(M, fine=True):
    mats = {k: C[v] for k, v in MATS.items()}; dk = [C['stripe'], C['cap'], C['inner'], C['inner']]
    zones = [(XA, XD0, flat, [C['stripe'], C['cap']] + [C['cap']] * 2, C['inner']), (XD0, XS, deckp(lambda x: ZD), dk + [C['deck']] * 3, C['inner']), (XS, XFD, deckp(z_deck), dk + [C['nonslip']] * 3, C['inner']), (XFD, XF, flat, [C['stripe'], C['cap']] + [C['cap']] * 2)]
    K.shell(M, stations(fine), lambda x: section(x, fine), zones, lambda x, z: x, mats, KIND)

def cutters():
    out = []
    for sg in (1, -1):
        for x0, l in FREE: xc = x0 + l / 2; out.append(((xc, sg * (ybw(xc) + 0.03), ZD + 0.085), (1, 0, 0), (0, 0, 1), rr(0, 0, l, 0.11, 0.03), 0.13))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.018, 14), 0.04))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.02), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.04, 3), 0.06))
    return out
def linings(A):
    for sg in (1, -1):
        for x0, l in FREE:
            xc = x0 + l / 2; ring = [V((p, sg * (side_y(p, q) + 0.001), q)) for p, q in rr(xc, ZD + 0.085, l, 0.11, 0.03, 4)]; K.tube(A, ring, (0, -sg, 0), side_y(xc, ZD + 0.085) - ybw(xc) + 0.002, C['inner'])
    for x, sg, z, _ in MARKS:
        K.tube(A, [(x + p, sg * (side_y(x + p, z + q) + 0.001), z + q) for p, q in circle(0.018, 14)], (0, -sg, 0), 0.04, C['dark'], C['black']); F.atorus(A, (x, sg * (side_y(x, z) + 0.006), z), (0, sg, 0), 0.026, 0.006, lambda a: C['steel'], seg=14, rseg=4)


# ---------- the wheelhouse amidships: the front raked hard back, the door aft ----------
WX0, WX1, WY = 4.28, 6.42, 1.00; RAKE = 0.62; Z0 = ZS + 0.042; Z_SILL = Z0 + 0.92
PLAN = [(WX0, -WY), (WX1 - 0.42, -WY), (WX1, -0.55), (WX1, 0.55), (WX1 - 0.42, WY), (WX0, WY)]
H = K.House(PLAN, Z0, ZS - 0.03, Z_SILL, Z0 + 1.78, Z0 + 1.98, lean=lambda x, z: -RAKE * max(0.0, z - Z_SILL) / 1.06 * max(0.0, min(1.0, (x - 5.0) / 1.0)))
DZ = 1.82; BRIM_O, BRIM_H, AFT_O = 0.12, 0.13, 0.42; DU = (0.98, 1.64)       # the door along the after wall (from port to starboard)
def bays():
    ls = H.len(0); lf = H.len(1); a = H.len(5); side = [(0.0, 0.16, 'band'), (0.16, 0.90, 'win'), (0.90, 0.97, 'band'), (0.97, ls - 0.16, 'win'), (ls - 0.16, ls, 'band')]
    front = [(0.0, 0.05, 'band'), (0.05, 0.525, 'win'), (0.525, 0.575, 'band'), (0.575, 1.05, 'win'), (1.05, 1.10, 'band')]; cor = [(0.0, 0.05, 'band'), (0.05, lf - 0.05, 'win'), (lf - 0.05, lf, 'band')]
    return [side, cor, front, cor, [(ls - b[1], ls - b[0], b[2]) for b in reversed(side)], [(0.0, 0.14, None), (0.14, 0.82, 'win'), (0.82, DU[0], None), DU + ('door', Z0 + 0.002, Z0 + DZ), (DU[1], a, None)]]
EXTRA = []; SKIP = (5.02, -0.24); WHEEL_Y = -0.24; XCON = 5.50; SCR = [(-0.06, 0.24, 0.16, 0.86), (0.30, 0.58, 0.16, 0.80)]
def house(A, G, fine=True):
    K.walls(A, G, H, bays(), C['house'], C['lin'], C['frame'], C['glass'], C['frame'], C['alu'], fine); A.poly([(x, y, Z0) for x, y in H.inner()], C['tread'], (0, 0, 1))
    K.door_leaf(A, G, H, 5, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, fine=fine, handle=-1); crown = K.roof(A, H, BRIM_O, BRIM_H, 0.05, C['stripe'], C['roof'], C['lin'], over_aft=AFT_O)
    K.helm(A, Z0, XCON, -0.62, 0.62, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.075, scr=SCR)
    if not fine: return crown
    F.helm_seat(A, (4.64, SKIP[1], Z0), (1, 0, 0), 0.74, C['steel'], C['cush'])
    vc = V((5.28, 0.40, H.zr - 0.065)); obox(A, vc, V((0.09, 0, 0)), V((0, 0.10, 0)), V((0, 0, 0.05)), C['dark']); A.poly([vc + V((-0.091, a, b)) for a, b in ((-0.08, -0.03), (0.08, -0.03), (0.08, 0.03), (-0.08, 0.03))], C['screen'], (-1, 0, 0))
    abox(A, 4.38, 5.30, 0.62, WY - 0.075, Z0, Z0 + 0.42, C['lin']); abox(A, 4.40, 5.28, 0.63, WY - 0.09, Z0 + 0.42, Z0 + 0.49, C['cush'])        # the bench to port
    for u in (0.29, 0.81):                                                                                                                 # the wipers
        p0 = H.P(2, u, H.zh + 0.05, -0.02); p1 = H.P(2, u + 0.09, H.zh - 0.42, -0.022); acyl(A, p0 - H.nrm(2) * 0.02, p0 + H.nrm(2) * 0.02, 0.02, lambda q: C['frame'], seg=8); acyl(A, p0, p1, 0.006, lambda q: C['frame'], seg=5); acyl(A, H.P(2, u + 0.09, H.zh - 0.2, -0.018), H.P(2, u + 0.09, H.zh - 0.62, -0.018), 0.007, lambda q: C['rubber'], seg=5)
    for sg in (1, -1):                                                                                                                      # the grab rails along the roof
        y = sg * (WY - 0.10); pts = [(4.62, y), (5.10, y), (5.58, y)]
        for x, y_ in pts: acyl(A, (x, y_, crown(x, y_) - 0.004), (x, y_, crown(x, y_) + 0.075), 0.011, lambda q: C['steel'], seg=6)
        acyl(A, (4.54, y, crown(5, y) + 0.075), (5.66, y, crown(5, y) + 0.075), 0.014, lambda q: C['steel'], seg=8)
    return crown

# ---------- the cabin trunk in front of the house, long and low, its dark panes flush along the sides ----------
TR = [(6.05, 0.96), (7.30, 0.80), (7.95, 0.50), (8.18, 0.22)]
def trunk_z(x): return interp([(6.0, W + 1.36), (7.2, W + 1.42), (8.0, W + 1.47), (8.3, W + 1.48)], x)
def trunk(A, G, fine=True):
    half = K.even(TR, 8) if fine else TR; P = [(x, -y) for x, y in half] + [(x, y) for x, y in reversed(half)]; inn = lambda d, dx: [(x - dx * K.ss(6.6, 8.1, x), y * (1 - d)) for x, y in P]; top = inn(0.10, 0.16); t2 = inn(0.17, 0.24); cr = lambda x, y: trunk_z(x) + 0.035 * (1 - min(1.0, (y / 0.95) ** 2))
    base = [(x, y, deck_z(x, y) - 0.03) for x, y in P]; r1 = [(x, y, cr(x, y) - 0.05) for x, y in top]; r2 = [(x, y, cr(x, y)) for x, y in t2]; n = len(P)
    for a, b, m in ((base, r1, 'house'), (r1, r2, 'house')):
        for i in range(n - 1): mid = (V(a[i]) + V(b[i + 1])) / 2; A.poly([a[i], a[i + 1], b[i + 1], b[i]], C[m], (mid.x - 6.9 if abs(mid.y) < 0.35 else 0.35 * max(0.0, mid.x - 6.9), mid.y, 0.15))
    k = n // 2
    for i in range(k - 1): A.poly([r2[i], r2[i + 1], r2[n - 2 - i], r2[n - 1 - i]], C['nonslip' if 0 < i < k - 2 else 'house'], (0, 0, 1))
    A.poly([r2[k - 1], r2[k], (r2[k][0] + 0.001, 0, r2[k][2])], C['house'], (0, 0, 1))
    if not fine: return cr
    for sg in (1, -1):
        for x0, x1 in ((6.28, 6.82), (6.90, 7.36)):
            q = []
            for x, u in ((x0, 0.38), (x1, 0.46), (x1 - 0.03, 0.80), (x0, 0.80)):
                yb = interp(TR, x); yt = yb * 0.90; zb, zt = deck_z(x, yb) - 0.03, cr(x, yt) - 0.05; q.append(V((x, sg * (lerp(yb, yt, u) + 0.006), lerp(zb, zt, u))))
            nn = (0, sg, 0.15); A.poly(q, C['frame'], nn); c = sum(q, V()) / 4; G.poly([c + (p - c) * 0.90 + V((0, sg * 0.003, 0)) for p in q], C['glass'], nn)
    F.hatch_lid(A, 7.18, 7.62, -0.24, 0.24, cr(7.4, 0) + 0.022, C['glass'], C['steel'], t=0.022); F.mushroom_vent(A, (6.75, 0.52, cr(6.75, 0.52) - 0.004), C['steel'], r=0.03, h=0.07)
    return cr

# ---------- the mast on the roof: its two legs, the radome's platform, the antennas and the all-round white; the side lights ----------
MX = 4.72; ZM = H.zr + BRIM_H; ZPL = ZM + 0.62; RXY = (MX + 0.30, 0.0); WHITE = (MX - 0.06, 0.0, ZM + 1.52); LAMP = (5.10, H.zr - 0.095)
def mast(A, crown, fine=True):
    m = C['house']; s = lambda q: C['steel']
    for sg in (1, -1): F.loft(A, [[(MX + a * 0.10 - 0.02, sg * 0.36 + b * 0.022, crown(MX, 0.36) - 0.01) for a, b in circle(1, 12)], [(MX + a * 0.06 - 0.05, sg * 0.20 + b * 0.020, ZPL) for a, b in circle(1, 12)]], lambda i: m, cap0=False)
    abox(A, MX - 0.10, RXY[0] + 0.28, -0.27, 0.27, ZPL - 0.005, ZPL + 0.03, m); acyl(A, (WHITE[0], 0, ZPL + 0.02), (WHITE[0], 0, WHITE[2] - 0.07), 0.026, lambda q: m, seg=10, r1=0.020); F.allround_lantern(A, WHITE, C['lampW'], C['frame'], R=0.04, H=0.08)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):
        obox(A, (LAMP[0], sg * (WY + 0.006), LAMP[1]), V((0.08, 0, 0)), V((0, 0.006, 0)), V((0, 0, 0.055)), C['frame']); F.side_lantern(A, (LAMP[0] + 0.012, sg * (WY + 0.042), LAMP[1]), (1, 0, 0), (0, sg, 0), l, C['frame'], C['black'], R=0.03, H=0.05)
    if not fine: return
    acyl(A, (WHITE[0], -0.42, ZPL + 0.40), (WHITE[0], 0.42, ZPL + 0.40), 0.018, lambda q: m, seg=8); F.whip(A, (WHITE[0], 0.40, ZPL + 0.41), 1.6, C['whip'], r0=0.012, r1=0.005, m_foot=C['steel']); F.gps(A, (WHITE[0], -0.40, ZPL + 0.41), C['whip'], r=0.06, h=0.08, m_post=C['steel'])
    F.searchlight(A, (5.42, -0.40, crown(5.42, 0.40) - 0.004), (1, 0, -0.05), 0.075, C['dark'], C['lens'], C['steel']); acyl(A, (5.36, 0.30, crown(5.4, 0.3) + 0.035), (5.52, 0.30, crown(5.4, 0.3) + 0.04), 0.022, s, seg=10, r1=0.045); acyl(A, (5.42, 0.30, crown(5.4, 0.3) - 0.004), (5.42, 0.30, crown(5.4, 0.3) + 0.03), 0.012, s, seg=6)
    for y in (-0.60, 0.60):
        c = V((WX0 - AFT_O + 0.10, y, H.zr - 0.072)); obox(A, c, V((0.03, 0, 0)), V((0, 0.07, 0)), V((0, 0, 0.032)), C['dark']); A.poly([c + V((-0.031, a, b)) for a, b in ((-0.055, -0.023), (0.055, -0.023), (0.055, 0.023), (-0.055, 0.023))], C['lens'], (-1, 0, -0.3))


# ---------- on deck ----------
def cap_y(x): return ysh(x) - CAP * 0.55
POLE = (0.055, 0.95); FIL = 3.85; HX = 3.52; GUT = (3.12, 3.72); ZG = ZD + 0.90
def deck_fittings(A, fine=True):
    s = lambda q: C['steel']; base = lambda p, r=0.026: acyl(A, (p[0], p[1], p[2] - 0.003), (p[0], p[1], p[2] + 0.008), r, s, seg=10)
    F.bow_roller(A, (8.98, 0, zs(8.98) + 0.002), (XF + 0.10, 0, zs(XF) + 0.05), C['steel'], C['rubber'], R=0.035, W=0.11, deck=lambda x: zs(x), x_end=XF - 0.02)
    K.hatch(A, *HOLD, deck_z, 0.20, C['cap'], C['alu'], C['steel'], C['black'], fine=fine)
    abox(A, XS - 0.30, XS - 0.001, -0.70, 0.06, ZD + 0.02, ZD + 0.19, C['tread'])                                                            # the step up to the door
    if fine:
        # the pulpit round the foredeck and the rail aft to the house, open by nothing: the fishers haul aft of the house
        xs = [4.60, 5.55, 6.50, 7.40, 8.20, 8.88]; hh = lambda x: 0.34 + 0.20 * K.ss(4.6, 7.4, x); y_ = lambda x: cap_y(x)
        for sg in (1, -1):
            P = [(x, sg * y_(x), zs(x) + 0.010) for x in xs]
            for p in P: base(p); acyl(A, p, (p[0], p[1], p[2] + hh(p[0])), 0.014, s, seg=8)
            F.pipe(A, [(P[0][0] - 0.20, P[0][1], P[0][2] + 0.02), (P[0][0], P[0][1], P[0][2] + hh(xs[0]))] + [(p[0], p[1], p[2] + hh(p[0])) for p in P[1:]] + [(9.34, sg * 0.30, zs(9.3) + 0.53), (9.44, sg * 0.10, zs(9.4) + 0.52)], 0.016, C['steel'], 8)
            F.pipe(A, [(p[0], p[1], p[2] + hh(p[0]) * 0.5) for p in P[2:]], 0.010, C['steel'], 6)
            acyl(A, (9.44, sg * 0.10, zs(9.4) + 0.52), (9.34, sg * 0.15, zs(9.34) + 0.004), 0.014, s, seg=8)
        for x in (0.32, 4.32, 7.02, 8.55):
            for sg in (1, -1): F.cleat(A, (x, sg * cap_y(x), zs(x) + 0.010), (0, 0, 1), (1, 0, 0), 0.20, C['steel'])
        # the low rail along the working deck's cap at the stern, between the jigging places
        for sg in (1, -1):
            P = [(x, sg * cap_y(x), zs(x) + 0.010) for x in (0.12, 0.44)]; 
            for p in P: base(p); acyl(A, p, (p[0], p[1], p[2] + 0.24), 0.014, s, seg=8)
            F.pipe(A, [(p[0], p[1], p[2] + 0.24) for p in P], 0.016, C['steel'], 8)
        F.pipe(A, [(0.12, cap_y(0.1), zs(0) + 0.25), (0.055, 0.98, zs(0) + 0.25), (0.055, -0.98, zs(0) + 0.25), (0.12, -cap_y(0.1), zs(0) + 0.25)], 0.016, C['steel'], 8)
        for y in (-0.55, 0.0, 0.55): base((0.055, y, zs(0) + 0.0)); acyl(A, (0.055, y, zs(0) - 0.002), (0.055, y, zs(0) + 0.25), 0.014, s, seg=8)
        # the deck plates' lids over the steering and the fuel, the hose on its hook by the door, the fuel filler
        for x0, x1, y0, y1 in ((0.42, 0.88, -0.30, 0.30), (3.22, 3.62, -0.28, 0.20)): F.hatch_lid(A, x0, x1, y0, y1, deck_z(x0, 0.2) + 0.014, C['alu'], C['steel'], t=0.02)
        for k in range(3): F.atorus(A, (WX0 - 0.03 - 0.03 * k, 0.80, Z0 + 0.35), (1, 0, 0), 0.13, 0.016, lambda a: C['hose'], seg=16, rseg=6)
        acyl(A, (WX0 + 0.002, 0.80, Z0 + 0.47), (WX0 - 0.11, 0.80, Z0 + 0.48), 0.012, s, seg=6)
    wx = 8.52; zd = deck_z(wx); obox(A, (wx, 0, zd + 0.08), V((0.13, 0, 0)), V((0, 0.12, 0)), V((0, 0, 0.085)), C['alu']); acyl(A, (wx, -0.12, zd + 0.15), (wx, 0.12, zd + 0.15), 0.09, lambda q: C['alu'], seg=16); F.atorus(A, (wx, -0.16, zd + 0.15), (0, 1, 0), 0.07, 0.02, lambda a: C['steel'], seg=16, rseg=6); acyl(A, (wx, -0.19, zd + 0.15), (wx, -0.12, zd + 0.15), 0.045, lambda q: C['steel'], seg=12); acyl(A, (wx, 0.12, zd + 0.15), (wx, 0.19, zd + 0.15), 0.06, lambda q: C['steel'], seg=12)
    px, py = POLE; zp = zs(0)
    acyl(A, (px, py, zp - 0.004), (px, py, zp + 0.12), 0.022, s, seg=10); acyl(A, (px, py, zp + 0.02), (px - 0.09, py, zp + 1.10), 0.013, lambda q: C['alu'], seg=8); F.stern_lantern(A, (px - 0.095, py, zp + 1.15), (-1, 0, 0), C['lampW'], C['frame'])
    if not fine: return
    fz = deck_z(FIL, 1.2); acyl(A, (FIL, 1.18, fz - 0.002), (FIL, 1.18, fz + 0.012), 0.045, s, seg=16); acyl(A, (FIL, 1.18, fz + 0.012), (FIL, 1.18, fz + 0.018), 0.032, s, seg=16)
    # the gutting board over the port rail
    x0, x1 = GUT; yo, yi = ysh(x0) + 0.05, 0.98; abox(A, x0, x1, yi, yo, ZG - 0.03, ZG, C['steel']); abox(A, x0, x1, yi, yi + 0.02, ZG, ZG + 0.05, C['steel'])
    for x in (x0, x1 - 0.02): abox(A, x, x + 0.02, yi + 0.021, yo - 0.10, ZG, ZG + 0.05, C['steel'])
    for x in (x0 + 0.07, x1 - 0.07):
        g = cap_y(x); base((x, g, zs(x) + 0.010), 0.03); acyl(A, (x, g, zs(x) + 0.006), (x, g, ZG - 0.03), 0.016, s, seg=8); zd = deck_z(x, 1.0); acyl(A, (x, yi + 0.05, zd - 0.004), (x, yi + 0.05, ZG - 0.03), 0.016, s, seg=8); acyl(A, (x, yi + 0.05, zd - 0.004), (x, yi + 0.05, zd + 0.006), 0.034, s, seg=10)

# ---------- under water: the skeg, the shaft in its bracket, the propeller, the rudder, two trim tabs, the anodes ----------
PROP = (0.86, 0.0, 0.26); PR = 0.26
def under(A, fine=True):
    s = lambda q: C['steel']; bot = lambda x, y: lerp(zk(x), chine(x), abs(y) / interp(YC, x)) - 0.02
    F.loft(A, [[(x, y * 0.045, 0.24 + max(0.0, 2.9 - x) * 0.0) for x, y in ((2.05, 0), (2.4, 1), (5.2, 1), (5.75, 0), (5.2, -1), (2.4, -1))], [(x, y * 0.06, zk(x) + 0.03) for x, y in ((1.95, 0), (2.4, 1), (5.6, 1), (6.4, 0), (5.6, -1), (2.4, -1))]], lambda i: C['af'], cap0=True, cap1=False)
    px, py, pz = PROP; sl = (zk(3.0) + 0.10 - pz) / (3.6 - px); acyl(A, (px + 0.05, 0, pz + 0.05 * sl), (2.9, 0, pz + (2.9 - px) * sl), 0.021, s, seg=10)
    for sg in (1, -1): obox(A, (V((px + 0.24, sg * 0.0, pz + 0.24 * sl)) + V((px + 0.24, sg * 0.16, zk(px) + 0.0))) / 2, (V((px + 0.24, sg * 0.16, zk(px) + 0.03)) - V((px + 0.24, 0, pz + 0.24 * sl))) / 2, V((0.05, 0, 0)), V((0, 0.008, 0)), C['prop'])
    acyl(A, (px + 0.12, 0, pz + 0.12 * sl), (px + 0.34, 0, pz + 0.34 * sl), 0.042, lambda q: C['prop'], seg=12); F.propeller(A, PROP, (1, 0, sl), PR, C['prop'], n=4, hub=0.20, pitch=1.05, skew=0.25, cpp=False, fine=fine)
    F.foil_rudder(A, (0.46, 0.0), 0.04, 1.0, 0.36, C['af'], thick=0.12, top=lambda x: zk(max(x, 0.0)) - 0.02, n=10 if fine else 5, rows=5 if fine else 2); acyl(A, (0.41, 0, 0.12), (0.41, 0, zk(0.4) + 0.06), 0.024, s, seg=10)
    if not fine: return
    for sg in (1, -1):
        obox(A, (-0.14, sg * 0.58, bot(0, 0.58) + 0.015), V((0.15, 0, 0.012)), V((0, 0.22, 0.22 * (chine(0) - zk(0)) / interp(YC, 0) * sg)), V((0, 0, 0.005)), C['steel']); acyl(A, (-0.004, sg * 0.58, bot(0, 0.58) + 0.24), (-0.16, sg * 0.58, bot(0, 0.58) + 0.03), 0.014, s, seg=8)
        F.anode(A, (0.004, sg * 0.20, W - 0.30), (-1, 0, 0), (0, 1, 0), C['anode'], L=0.18, w=0.06, t=0.025, m_strap=C['steel'])
    acyl(A, (3.9, 0.42, bot(3.9, 0.42) - 0.03), (3.9, 0.42, bot(3.9, 0.42) + 0.05), 0.05, lambda q: C['dark'], seg=14)

def build(fine=True):
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT], [C['af'], C['boot'], C['hull']]); h = M.done(30)
    if fine: K.cut_holes(h, cutters())
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A)
    crown = house(A, G, fine); trunk(A, G, fine); mast(A, crown, fine); deck_fittings(A, fine); under(U, fine); out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    return [o for o in out if o], [g]


def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (6.55, 7.95); NAMEZ = (W + 0.40, W + 0.70)
def names(G):
    out = []; a, b = NAMEX
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(x, sg * (side_y(x, z) + 0.014), z) for x in xs] for z in NAMEZ])
    out.append([[G(-0.014, 0.75 - 1.5 * k / 12, z) for k in range(13)] for z in (W + 0.42, W + 0.72)]); return out
JIG = [(1, 2.30), (-1, 2.10), (1, 0.95), (-1, 0.85)]; TUB = (2.86, -0.98); HP, FOV = -0.34, 62
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.02
    kit = {'raft': [G(5.38, 0.0, ZM + 0.045) + [r(q)]], 'buoys': [G(WX0 - 0.03, 0.40, Z0 + 0.62) + [0.0], G(0.03, 0.40, zs(0) + 0.16) + [0.0]], 'radar': G(RXY[0], 0, ZPL + 0.03), 'garn': {'at': G(1.00, 0.0, zw), 'ry': 0.0}, 'stamps': {'at': G(1.05, 0.30, zw), 'ry': r(q)}, 'cargo': [G(1.05, 0.0, zw) + [0.0]]}
    return {'bower': {'kind': 'plog', 'kg': 14, 'fair': G(XF + 0.10, 0, zs(XF) + 0.09), 'gypsy': G(8.52, -0.16, deck_z(8.52) + 0.17), 'side': 0, 'deck': True},
            'eye': G(SKIP[0], SKIP[1], Z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(HX - 0.05, -0.92, zw) + [1.57], G(3.42, 0.66, zw) + [-1.57], G(1.25, -0.75, zw) + [3.14]],
            'lights': [[G(*WHITE), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + 0.012, WY + 0.072, LAMP[1]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + 0.012, -(WY + 0.072), LAMP[1]), [0.1, 1, 0.35], 'stbd'], [G(px - 0.095, py, zs(0) + 1.158), [1, 0.95, 0.85], 'stern'], [G(WX0 - AFT_O + 0.06, 0.0, H.zr - 0.09), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, WY - sum(DU) / 2, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(WX0 + 0.55, WY - sum(DU) / 2, Z0), 'to': 'helm', 'hinge': 'stbd'}], 'stairs': [{'from': G(WX0 - 0.62, WY - sum(DU) / 2, zw), 'to': G(WX0 + 0.40, WY - sum(DU) / 2, Z0)}],
            'names': names(G), 'work': {'table': G(sum(GUT) / 2, 1.22, zw), 'tub': G(TUB[0], TUB[1], zw), 's': 0.75, 'own': True, 'top': r(ZG - WLE), 'gut': G(3.42, 0.66, zw) + [-1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.245), 'bunk': G(7.1, 0.4, W + 0.45),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.4, 'rl': 1.4, 'open': False, 'hand': False,
            'pole': G(px - 0.09, py, zs(0) + 1.10), 'hauler': G(HX, -(cap_y(HX) - 0.02), zs(HX) + 0.42), 'filler': G(FIL, 1.18, deck_z(FIL, 1.2) + 0.05), 'kit': kit}

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; v, am, lcb = K.displacement(outline, XA, XF, WLE)
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje mot %.1f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05))
    out.append(('lengde %.2f m mot %.1f' % (XF - XA, L), abs(XF - XA - L) / L < 0.01)); b = 2 * max(ysh(x) + STRK[2] for x in (3, 4, 5, 6)); out.append(('bredde %.2f m med fenderlista mot %.1f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.05))
    out.append(('dypgang %.2f m til propellens underkant mot %.1f; V-bunnen %.0f grader midtskips' % (W - (PROP[2] - PR), DRAFT, math.degrees(math.atan2(chine(4.5) - zk(4.5), interp(YC, 4.5)))), abs(W - PROP[2] + PR - DRAFT) < 0.03))
    out.append(('propellen %.3f m klar av bunnen' % (zk(PROP[0]) - PROP[2] - PR), zk(PROP[0]) - PROP[2] - PR >= 0.03)); out.append(('arbeidsdekket %.2f m over vannet, skansekledningen %.2f høy der; fribord ved baugen %.2f' % (ZD - W, zs(2) - ZD, zs(XF) - W), ZD - W > 0.35 and 0.5 < zs(2) - ZD < 0.8))
    out.append(('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.8)); ey = Z0 + 1.65; out.append(('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.05))
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); out.append(('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)); out.append(('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55))
    out.append(('fri høyde under takets akterkant over arbeidsdekket %.2f m' % (H.zr - 0.03 - ZD), H.zr - 0.03 - ZD >= 1.85)); d = ey - trunk_z(8.0); out.append(('over ruffen ser han vannet fra %.0f m foran baugen' % ((ey - W) / ((ey - zs(XF)) / (XF - SKIP[0])) - (XF - SKIP[0])), d > 0.6))
    K.rules(out, WLE, {'white': WHITE[2], 'side': LAMP[1], 'side_x': LAMP[0], 'mast_x': WHITE[0], 'pole': (POLE[0], zs(0) + 1.16)}, zs, names=NAMEZ[1])
    for s, o in out: print(('OK   ' if o else 'FEIL ') + s)
    return all(o for _, o in out)

EYE = (SKIP[0], SKIP[1], Z0 + 1.65); ZC = ZD
K5 = ((0.3, 0.8, ZD + 2.0), (3.9, -0.3, ZD + 0.5))
SHOTS = [('bow3q', (17.0, -9.0, 4.0), (4.8, 0, 1.9), 38), ('stern3q', (-7.0, 7.5, 4.4), (4.4, 0, 1.9), 35)]
CLOSE = [('c_helm', (4.50, 0.35, 3.40), (5.80, -0.30, 2.7), 26, False, False), ('c_wh', (0.6, -3.4, 4.2), (4.8, 0.0, 2.9), 30, True, False), ('c_stern', (-3.2, -2.4, 2.8), (0.6, 0, 1.6), 32, True, False),
         ('c_bow', (12.4, -2.8, 3.4), (8.4, 0, 2.3), 32, True, False), ('c_under', (-3.0, -2.2, 0.1), (1.4, 0, 0.7), 30, False, False), ('c_work', (0.6, 1.8, 4.6), (2.9, -0.5, 1.7), 28, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True); ok = check()
    if 'check' in sys.argv: sys.exit(0 if ok else 1)
    reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'juks', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'juksebat', 'name': 'Rask juksebåt 9,6 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    export_boat(build, to_game, to_game_n, OUT, 'juksebat.glb', os.path.join(ROOT, 'src', 'data', 'boat-juksebat.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-juksebat-side.b64'), 4.8, 2.5, 11.0), dry='dry' in sys.argv)

if __name__ == '__main__': main()
