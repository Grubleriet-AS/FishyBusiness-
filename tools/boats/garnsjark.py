"""The gillnetter (garnsjark, steg 272, 22.12.2026; docs/planer/nye-bater.md, docs/skipsmodeller/garnsjark-grunnlag.md): a 10.8 m sjark of
1986 built for the nets: a round, heavy hull on a full keel, the wheelhouse forward, the hold and the hauler's place amidships, and aft
the thing she is known by, the raised net bin behind high bulwarks with a wide roller in the transom that the nets run out over. A mast
with a boom on the roof for lifting the fish ashore. Jonas 22.12.2026: boats made for certain species; hers are the monkfish and the
halibut, on the wide-meshed nets.

The measures are those of the 35 ft net sjarks of 1976-1986 in the registers and the used-boat listings (10.6 x 3.5 m, 150 hp, a net deck
aft with a bin for 75 nets; the sources are in the grunnlag). No drawing and no photograph is in the repository, and the lines here are
drawn for the game.

The hull is ONE surface (hullkit.shell). Nothing that can be bought is modelled in, only its place: no hauler, no nets, no tubs, no
radar, no raft, no ring buoys. The plotter and the VHF are standard (VESSELS.garnsjark.std) and part of her.

    python3.11 tools/boats/garnsjark.py [fast] [dry] | check      (as plast31.py)

Frame: x forward from the transom, y to port, z up from the keel's underside."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
import hullkit as K
from hullkit import rr, circle, lerp

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 10.8; BEAM = 3.8; DRAFT = 1.7; DISP = 14.0                  # VESSELS.garnsjark
W = 1.70; WL = W; WLE = W; XA = 0.0; XF = 10.80; XM = 5.40; HB = BEAM / 2
ZN, ZD, ZS = W + 0.66, W + 0.36, W + 0.70                       # the net bin's deck, the working deck, the deck round the house
XD0, XN, XS, XFD = 0.14, 2.38, 5.55, 10.20; CAP = 0.10
X_KA = 1.16                                                     # the keel's after edge, the propeller's well abaft it
Z_AF = W + 0.05; Z_BT = W + 0.13; ZWK = W + 0.10
up = lambda T: [(x, z + W) for x, z in T]
BASE = up([(0, 1.02), (2.5, 0.95), (5.5, 1.03), (7.5, 1.35), (9.5, 1.84), (XF, 2.18)])                   # the sheer without the bin's raised bulwark
YS = [(0, 1.60), (2.5, 1.83), (5, 1.86), (7.2, 1.72), (8.8, 1.27), (9.8, 0.74), (10.5, 0.27), (XF, 0.07)]
YW = [(0, 1.24), (2.5, 1.60), (5, 1.67), (7, 1.40), (8.5, 0.84), (9.4, 0.36), (9.9, 0.12), (XF, 0.06)]
KB = [(X_KA, 0.0), (7.6, 0.02), (8.6, 0.30), (9.3, 0.90), (9.8, 1.62), (10.3, 2.62), (XF, W + 2.18)]
ZB = [(0, 1.52), (1.0, 1.25), (2.5, 0.96), (5, 0.82), (7.4, 0.88), (8.6, 1.10), (9.3, 1.44), (9.85, 1.98), (10.3, 2.72), (XF, W + 2.18)]
ZS2 = up([(XS, 0.70), (7.7, 0.72), (8.5, 1.06), (9.6, 1.52), (XFD, 1.74)])
def zbase(x): return interp(BASE, x)
def zs(x): return zbase(x) + 0.62 * (1 - K.ss(2.05, 2.62, x))
def ysh(x): return interp(YS, x)
def zb(x): return interp(ZB, x)
def kb(x): return min(zb(x), interp(KB, x)) if x >= X_KA else zb(x)
def wk(x): return min(0.075, 0.02 + 0.055 * min(1.0, (XF - x) / 1.6), 0.03 + 0.045 * max(0.0, min(1.0, (x - X_KA + 0.03) / 0.9)))
def yw(x): return max(wk(x), min(interp(YW, x), ysh(x)))
def side_y(x, z):
    zw = max(ZWK, zb(x)); u = max(0.0, min(1.0, (z - zw) / max(1e-6, zbase(x) - zw))); return yw(x) + (ysh(x) - yw(x)) * u ** lerp(0.8, 1.5, K.ss(6.0, 9.6, x))
STRK = (0.33, 0.17, 0.045); BAND = 0.10                          # the rubbing strake under the sheer's own line: from, to, standing out; the band under the cap
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]"""
    k, b, w, yb = kb(x), zb(x), wk(x), yw(x); s, B = zs(x), zbase(x); zw = max(ZWK, b); e = min(1.0, (XF - x) / 0.7 + 0.02); P = [(0.0, k, 'b'), (w, k, 'b')]; n = 10 if fine else 3
    c = [(w, b), (w + (yb - w) * 0.46, b + 0.12 * (zw - b)), (yb - 0.10 * (yb - w), b + 0.50 * (zw - b)), (yb, zw)]
    for i in range(n + 1): t = i / n; f = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]; P.append((sum(f[j] * c[j][0] for j in range(4)), sum(f[j] * c[j][1] for j in range(4)), 'b'))
    P[-1] = P[-1][:2] + ('t',); z = lambda d: max(zw, B - d * e); m = 6 if fine else 1; h = 1 - max(0.0, (x - 9.9) / 0.9) ** 2
    for i in range(1, m + 1): zz = lerp(zw, z(STRK[0]), i / m); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('r',)
    if fine: P += [(side_y(x, z(STRK[0] - 0.03)) + STRK[2] * h, z(STRK[0] - 0.03), 'r'), (side_y(x, z(STRK[1] + 0.03)) + STRK[2] * h, z(STRK[1] + 0.03), 'r')]
    else: P.append((side_y(x, z(0.25)) + STRK[2] * h, z(0.25), 'r'))
    P.append((side_y(x, z(STRK[1])), z(STRK[1]), 't')); top = max(z(STRK[1]), s - BAND * e)
    if fine: zz = (z(STRK[1]) + top) / 2; P.append((side_y(x, zz), zz, 't'))
    return P + [(side_y(x, top), top, 'e'), (ysh(x), s, 'e')]
def z_deck(x): return ZN if x < XN else ZD if x < XS else interp(ZS2, min(x, XFD))
def ybw(x): return side_y(x, z_deck(x)) - 0.075
def camber(x, y): return 0.04 * (1 - min(1.0, (y / 1.75) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s), (y - min(0.012, y * 0.2), s + 0.012), (y - c, s + 0.012), (y * 0.35, s + 0.012), (0.0, s + 0.012)]
def deckp(zf):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); b = side_y(x, zd) - 0.075; return [(y, s), (y - 0.012, s + 0.012), (y - CAP, s + 0.012), (y - CAP - 0.004, s - 0.04), (b, zd + camber(x, b)), (b * 0.66, zd + camber(x, b * 0.66)), (b * 0.33, zd + camber(x, b * 0.33)), (0.0, zd + camber(x, 0))]
    return f

C = {}
def colours():
    """a dark green hull with an ochre band at the sheer and round the roof, red antifouling, a white house and oxide red decks
    (paint zones: 1 the hull, 2 the band, 3 the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.44, 0.10, 0.08), 0.12); w('boot', (0.90, 0.90, 0.87), 0.35); w('hull', (0.05, 0.29, 0.18), 0.5, 1); w('stripe', (0.86, 0.58, 0.13), 0.45, 2)
    w('house', (0.91, 0.90, 0.85), 0.45, 3); w('roof', (0.86, 0.85, 0.80), 0.3, 3); w('inner', (0.86, 0.85, 0.80), 0.3); w('cap', (0.50, 0.30, 0.15), 0.35)
    w('deck', (0.44, 0.20, 0.14), 0.15, 4); w('nonslip', (0.40, 0.18, 0.13), 0.10, 4); w('tread', (0.40, 0.18, 0.13), 0.10, 4); w('lin', (0.62, 0.44, 0.27), 0.35); w('board', (0.50, 0.33, 0.18), 0.4)
    w('steel', (0.76, 0.78, 0.80), 0.8, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.68, 0.70, 0.72), 0.5, 0, 0.7); w('galv', (0.60, 0.62, 0.63), 0.4, 0, 0.6)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.05, 0.05, 0.06), 0.2); w('frame', (0.10, 0.10, 0.11), 0.4); w('wood', (0.55, 0.36, 0.19), 0.3)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5); w('cush', (0.33, 0.17, 0.11), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.10, 0.36, 0.20), 0.4); w('rope', (0.30, 0.42, 0.62), 0.15); w('orange', (0.92, 0.42, 0.10), 0.35)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['wood']; C['whip'] = C['roof']

MARKS = [(3.4, -1, W + 0.28, 0.20), (2.8, 1, W + 0.26, 0.18), (6.6, 1, W + 0.38, 0.14)]
FREE = [(2.75, 0.45), (3.75, 0.45), (4.75, 0.45)]; SCUP = (1.18, 0.30)         # the freeing ports along the working deck, and the two scuppers through the transom out of the bin
HOLD = (3.10, 4.50, -0.70, 0.70); HC = 3.80; NOTCH = (0.86, W + 1.16)           # the hold; the transom's opening for the nets (half breadth, sill)
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, marks=MARKS, rust=[x + l / 2 for x, l in FREE], work=[(4.9, -1.1, 0.7), (3.9, 1.0, 0.6), (2.8, 0, 0.6), (1.2, 0, 1.0)], grime=0.13)

def stations(fine):
    sp = [XA, XD0, X_KA - 0.02, X_KA, XN, XS, XFD, XF]
    xs = [0.17 * i for i in range(1, 52)] + [8.9 + 0.11 * i for i in range(17)] + [2.05, 2.15, 2.25, 2.48, 2.56, 2.66] if fine else [2.08, 2.62, 4.0, 6.6, 7.7, 8.7, 9.5]
    if fine: sp += [XF - 0.03]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.03 for s in sp)] + sp})
MATS = {'t': 'hull', 'b': 'hull', 'r': 'rubber', 'e': 'stripe'}; KIND = {'r': 3, 'e': 2}
def hull_shell(M, fine=True):
    mats = {k: C[v] for k, v in MATS.items()}; mats['r'] = C['cap']; dk = [C['stripe'], C['cap'], C['inner'], C['inner']]
    zones = [(XA, XD0, flat, [C['stripe'], C['cap']] + [C['cap']] * 2, C['inner']), (XD0, XN, deckp(lambda x: ZN), dk + [C['deck']] * 3, C['inner']), (XN, XS, deckp(lambda x: ZD), dk + [C['deck']] * 3, C['inner']), (XS, XFD, deckp(z_deck), dk + [C['nonslip']] * 3, C['inner']), (XFD, XF, flat, [C['stripe'], C['cap']] + [C['cap']] * 2)]
    K.shell(M, stations(fine), lambda x: section(x, fine), zones, lambda x, z: x, mats, KIND)

def cutters():
    out = []
    for sg in (1, -1):
        out.append(((0.07, sg * SCUP[0], ZN + 0.10), (0, 1, 0), (0, 0, 1), rr(0, 0, SCUP[1], 0.11, 0.03), 0.12))
        for x0, l, zd in [(a, b, ZD) for a, b in FREE]: xc = x0 + l / 2; out.append(((xc, sg * (side_y(xc, zd + 0.1) - 0.05), zd + 0.10), (1, 0, 0), (0, 0, 1), rr(0, 0, l, 0.13, 0.03), 0.14))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.02, 14), 0.04))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.03), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.04, 3), 0.07))
    b, z0 = NOTCH; out.append(((0.07, 0, 0), (0, 1, 0), (0, 0, 1), [(-b, z0), (b, z0), (b, zs(0) + 0.2), (-b, zs(0) + 0.2)], 0.12))
    return out
def linings(A):
    for sg in (1, -1):
        K.tube(A, [(-0.001, sg * SCUP[0] + p, ZN + 0.10 + q) for p, q in rr(0, 0, SCUP[1], 0.11, 0.03, 4)], (1, 0, 0), XD0 + 0.002, C['inner'])
        for x0, l, zd in [(a, b, ZD) for a, b in FREE]:
            xc = x0 + l / 2; ring = [V((p, sg * (side_y(p, q) + 0.001), q)) for p, q in rr(xc, zd + 0.10, l, 0.13, 0.03, 4)]; K.tube(A, ring, (0, -sg, 0), side_y(xc, zd + 0.10) - (side_y(xc, zd) - 0.075) + 0.004, C['inner'])
    for x, sg, z, _ in MARKS:
        K.tube(A, [(x + p, sg * (side_y(x + p, z + q) + 0.001), z + q) for p, q in circle(0.02, 14)], (0, -sg, 0), 0.04, C['dark'], C['black']); F.atorus(A, (x, sg * (side_y(x, z) + 0.006), z), (0, sg, 0), 0.028, 0.007, lambda a: C['steel'], seg=14, rseg=4)
    # the notch in the transom: its sill and its two cheeks, plated with steel where the nets run
    b, z0 = NOTCH; zt = zs(0); A.poly([(0, -b, z0), (0, b, z0), (XD0, b, z0), (XD0, -b, z0)], C['steel'], (0, 0, 1))
    for sg in (1, -1): A.poly([(0, sg * b, z0), (XD0, sg * b, z0), (XD0, sg * b, zt), (0, sg * b, zt)], C['steel'], (0, -sg, 0))


# ---------- the wheelhouse forward: upright and square, its front windows leaning a little out over the foredeck ----------
WX0, WX1, WY = 5.68, 7.72, 1.12; Z0 = ZS + 0.052; Z_SILL = Z0 + 0.98; LEAN = 0.15
PLAN = [(WX0, -WY), (WX1 - 0.40, -1.04), (WX1, -0.64), (WX1, 0.64), (WX1 - 0.40, 1.04), (WX0, WY)]
H = K.House(PLAN, Z0, ZS - 0.03, Z_SILL, Z0 + 1.70, Z0 + 1.98, lean=lambda x, z: LEAN * max(0.0, z - Z_SILL) / 1.0 * max(0.0, min(1.0, (x - 6.9) / 0.6)))
def wall_y(x): return lerp(WY, 1.04, (x - WX0) / (WX1 - 0.40 - WX0))
DZ = 1.82; BRIM_O, BRIM_H, AFT_O = 0.10, 0.12, 0.30; DU = (1.12, 1.78)
def bays():
    ls = H.len(0); lf = H.len(1); a = H.len(5); side = [(0.0, 0.20, None), (0.20, 0.78, 'win'), (0.78, 0.98, None), (0.98, 1.50, 'win'), (1.50, ls, None)]
    front = [(0.0, 0.06, None), (0.06, 0.41, 'win'), (0.41, 0.465, None), (0.465, 0.815, 'win'), (0.815, 0.87, None), (0.87, 1.22, 'win'), (1.22, 1.28, None)]; cor = [(0.0, 0.07, None), (0.07, lf - 0.07, 'win'), (lf - 0.07, lf, None)]
    return [side, cor, front, cor, [(ls - b[1], ls - b[0], b[2]) for b in reversed(side)], [(0.0, 0.22, None), (0.22, 0.80, 'win'), (0.80, DU[0], None), DU + ('door', Z0 + 0.002, Z0 + DZ), (DU[1], a, None)]]
EXTRA = []; SKIP = (6.42, -0.24); WHEEL_Y = -0.24; XCON = 6.90; SCR = [(0.02, 0.28, 0.16, 0.84)]
def house(A, G, fine=True):
    K.walls(A, G, H, bays(), C['house'], C['lin'], C['frame'], C['glass'], C['frame'], C['wood'], fine); A.poly([(x, y, Z0) for x, y in H.inner()], C['tread'], (0, 0, 1))
    K.door_leaf(A, G, H, 5, DU[0], DU[1], Z0 + 0.002, Z0 + DZ, C, glass=(0.55, 0.88), fine=fine, handle=-1); crown = K.roof(A, H, BRIM_O, BRIM_H, 0.06, C['stripe'], C['roof'], C['lin'], over_aft=AFT_O)
    K.helm(A, Z0, XCON, -0.62, 0.40, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.065, scr=SCR)
    if not fine: return crown
    F.helm_seat(A, (6.02, SKIP[1], Z0), (1, 0, 0), 0.72, C['galv'], C['cush'])
    vc = V((6.66, 0.36, H.zr - 0.065)); obox(A, vc, V((0.09, 0, 0)), V((0, 0.10, 0)), V((0, 0, 0.05)), C['dark']); A.poly([vc + V((-0.091, a, b)) for a, b in ((-0.08, -0.03), (0.08, -0.03), (0.08, 0.03), (-0.08, 0.03))], C['screen'], (-1, 0, 0))
    abox(A, 5.78, 6.80, 0.62, 0.985, Z0, Z0 + 0.42, C['lin']); abox(A, 5.80, 6.78, 0.63, 0.975, Z0 + 0.42, Z0 + 0.49, C['cush'])
    for u in (0.235, 1.045): p0 = H.P(2, u, H.zh + 0.05, -0.02); p1 = H.P(2, u + 0.06, H.zh - 0.34, -0.022); acyl(A, p0 - H.nrm(2) * 0.02, p0 + H.nrm(2) * 0.02, 0.02, lambda q: C['frame'], seg=8); acyl(A, p0, p1, 0.006, lambda q: C['frame'], seg=5); acyl(A, H.P(2, u + 0.06, H.zh - 0.14, -0.018), H.P(2, u + 0.06, H.zh - 0.52, -0.018), 0.007, lambda q: C['rubber'], seg=5)
    for sg in (1, -1):                                                                                                                      # the teak grab rail along each side, on its brackets
        for x in (5.86, 6.50, 7.14): acyl(A, (x, sg * (wall_y(x) - 0.002), H.zs - 0.13), (x, sg * (wall_y(x) + 0.055), H.zs - 0.13), 0.012, lambda q: C['wood'], seg=6)
        acyl(A, (5.80, sg * (wall_y(5.8) + 0.058), H.zs - 0.13), (7.20, sg * (wall_y(7.2) + 0.058), H.zs - 0.13), 0.018, lambda q: C['wood'], seg=8)
    # the exhaust up through the roof with its lagging and flap
    ex, ey = EXH; zr = crown(ex, ey); acyl(A, (ex, ey, zr - 0.004), (ex, ey, zr + 0.05), 0.085, lambda q: C['galv'], seg=14); acyl(A, (ex, ey, zr + 0.05), (ex, ey, zr + 0.72), 0.05, lambda q: C['galv'], seg=12); acyl(A, (ex, ey, zr + 0.72), (ex - 0.09, ey, zr + 0.84), 0.05, lambda q: C['dark'], seg=12)
    return crown
EXH = (6.10, 0.78)

# ---------- the mast on the roof with the boom out over the hold; the all-round white at its head; the side lights ----------
MX = 5.98; ZM = H.zr + BRIM_H; ZMH = ZM + 2.35; WHITE = (MX, 0.0, ZMH + 0.10); LAMP = (6.86, H.zr - 0.10); ZPL = ZM + 0.95; RXY = (MX + 0.34, 0.0)
BOOM = (V((MX - 0.10, 0, ZM + 0.42)), V((3.35, 0, ZM + 1.12)))
def mast(A, crown, fine=True):
    m = C['stripe']; w = C['house']; s = lambda q: C['galv']; z0 = crown(MX, 0) - 0.01
    acyl(A, (MX, 0, z0), (MX, 0, z0 + 0.03), 0.13, s, seg=16); acyl(A, (MX, 0, z0 + 0.02), (MX, 0, ZMH), 0.060, lambda q: w, seg=14, r1=0.036); F.allround_lantern(A, WHITE, C['lampW'], C['frame'], R=0.04, H=0.08)
    a, b = BOOM; acyl(A, a, b, 0.045, lambda q: w, seg=12, r1=0.034); obox(A, a + V((0.06, 0, 0)), V((0.06, 0, 0)), V((0, 0.03, 0)), V((0, 0, 0.05)), C['galv']); acyl(A, b + V((0.02, 0, 0.03)), (MX - 0.03, 0, ZMH - 0.18), 0.008, s, seg=5)
    acyl(A, b + V((0.05, 0, -0.02)), b + V((0.05, 0, -0.12)), 0.007, s, seg=5); acyl(A, b + V((0.05, -0.022, -0.17)), b + V((0.05, 0.022, -0.17)), 0.055, lambda q: C['wood'], seg=14)
    abox(A, MX - 0.02, RXY[0] + 0.28, -0.26, 0.26, ZPL - 0.03, ZPL, w)
    for y in (-0.16, 0.16): acyl(A, (RXY[0] + 0.12, y, ZPL - 0.03), (MX + 0.03, y * 0.2, ZPL - 0.42), 0.014, lambda q: w, seg=6)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):
        yl = wall_y(LAMP[0]); obox(A, (LAMP[0], sg * (yl + 0.006), LAMP[1]), V((0.10, 0, 0)), V((0, 0.006, 0)), V((0, 0, 0.06)), C['frame']); F.side_lantern(A, (LAMP[0] + 0.012, sg * (yl + 0.042), LAMP[1]), (1, 0, 0), (0, sg, 0), l, C['frame'], C['black'], R=0.03, H=0.05)
    if not fine: return
    for x, y, zt in ((WX0 + 0.04, 0.92, 0.0), (WX0 + 0.04, -0.92, 0.0), (7.40, 0.0, 0.0)): z = crown(x, y); F.atorus(A, (x, y, z + 0.02), (0, 1, 0), 0.025, 0.007, lambda q: C['galv'], seg=10, rseg=5); acyl(A, (x, y, z + 0.03), (MX, 0, ZMH - 0.12), 0.006, s, seg=5)   # the shrouds and the stay
    acyl(A, (MX, -0.44, ZM + 1.55), (MX, 0.44, ZM + 1.55), 0.016, lambda q: w, seg=8); F.whip(A, (MX, 0.42, ZM + 1.56), 1.9, C['whip'], r0=0.012, r1=0.005, m_foot=C['steel']); F.gps(A, (MX, -0.42, ZM + 1.56), C['whip'], r=0.06, h=0.08, m_post=C['steel'])
    F.searchlight(A, (7.30, -0.42, crown(7.3, 0.42) - 0.004), (1, 0, -0.05), 0.09, C['galv'], C['lens'], C['galv'])
    for y in (-0.70, 0.70):
        c = V((WX0 - AFT_O + 0.10, y, H.zr - 0.072)); obox(A, c, V((0.03, 0, 0)), V((0, 0.07, 0)), V((0, 0, 0.032)), C['dark']); A.poly([c + V((-0.031, a, b)) for a, b in ((-0.055, -0.023), (0.055, -0.023), (0.055, 0.023), (-0.055, 0.023))], C['lens'], (-1, 0, -0.3))
    acyl(A, (MX - 0.05, 0, ZM + 1.30), (MX - 0.16, 0, ZM + 1.26), 0.045, lambda q: C['dark'], seg=12); acyl(A, (MX - 0.16, 0, ZM + 1.26), (MX - 0.165, 0, ZM + 1.258), 0.040, lambda q: C['lens'], seg=12)       # the deck light on the mast


# ---------- on deck ----------
def cap_y(x): return ysh(x) - CAP * 0.55
POLE = (0.07, 1.30); FIL = 5.20; HX = 4.86; GUT = (3.52, 4.20); ZG = ZD + 0.92
def deck_fittings(A, fine=True):
    s = lambda q: C['galv']; base = lambda p, r=0.028: acyl(A, (p[0], p[1], p[2] - 0.003), (p[0], p[1], p[2] + 0.008), r, s, seg=10)
    F.bow_roller(A, (10.22, 0, zs(10.22) + 0.002), (XF + 0.10, 0, zs(XF) + 0.06), C['galv'], C['rubber'], R=0.045, W=0.14, deck=lambda x: zs(x), x_end=XF - 0.02)
    K.hatch(A, *HOLD, deck_z, 0.28, C['inner'], C['wood'], C['galv'], C['black'], fine=fine)
    abox(A, XS - 0.32, XS - 0.001, -0.94, -0.02, ZD + 0.02, ZD + 0.21, C['wood']); abox(A, XN + 0.001, XN + 0.26, -0.40, 0.40, ZD + 0.02, ZD + 0.17, C['wood'])   # the steps up to the door and to the bin
    # the wide roller in the transom that the nets run out over, on its two cheeks
    b, z0 = NOTCH; zr = z0 + 0.085
    acyl(A, (0.02, -b + 0.05, zr), (0.02, b - 0.05, zr), 0.075, lambda q: C['steel'], seg=20)
    for sg in (1, -1): obox(A, (0.03, sg * (b - 0.02), zr), V((0.075, 0, 0)), V((0, 0.014, 0)), V((0, 0, 0.09)), C['galv']); acyl(A, (0.02, sg * (b - 0.05), zr), (0.02, sg * (b - 0.001), zr), 0.02, s, seg=10)
    # the bin's rail on the raised bulwark, both sides, and its corner rollers so the nets never catch the cap
    for sg in (1, -1):
        P = [(x, sg * cap_y(x), zs(x) + 0.012) for x in (0.30, 1.10, 1.95)]
        for p in P: base(p); acyl(A, p, (p[0], p[1], p[2] + 0.36), 0.017, s, seg=8)
        F.pipe(A, [(0.07, sg * (cap_y(0) - 0.06), zs(0) + 0.0), (0.07, sg * (cap_y(0) - 0.06), zs(0) + 0.36)] + [(p[0], p[1], p[2] + 0.36) for p in P] + [(2.42, sg * cap_y(2.42), zs(2.42) + 0.02)], 0.019, C['galv'], 8)
        if fine: acyl(A, (0.07, sg * (b + 0.06), zs(0) - 0.002), (0.07, sg * (b + 0.06), zs(0) + 0.34), 0.035, lambda q: C['steel'], seg=14)
    if fine:
        # the bin's boards: the planks along the bulwark's inside and the two loose boards in their channels across its front
        for sg in (1, -1):
            for k in range(3):
                za = ZN + 0.16 + 0.22 * k
                for x0, x1 in ((1.02, 2.30),): A.poly([(x0, sg * (side_y(x0, za) - 0.092), za), (x1, sg * (side_y(x1, za) - 0.092), za), (x1, sg * (side_y(x1, za + 0.18) - 0.092), za + 0.18), (x0, sg * (side_y(x0, za + 0.18) - 0.092), za + 0.18)], C['wood'], (0, -sg, 0))
        for y0, y1 in ((-1.55, -0.52), (0.52, 1.55)):
            abox(A, XN - 0.05, XN - 0.012, y0, y1, ZN + 0.02, ZN + 0.44, C['wood'])
            for y in (y0, y1): abox(A, XN - 0.065, XN + 0.002, y - 0.02, y + 0.02, ZN - 0.01, ZN + 0.50, C['galv'])
        # the pipe rail round the foredeck
        xs = [7.90, 8.60, 9.35, 10.05]; hh = 0.44
        for sg in (1, -1):
            P = [(x, sg * cap_y(x), zs(x) + 0.012) for x in xs]
            for p in P: base(p); acyl(A, p, (p[0], p[1], p[2] + hh), 0.016, s, seg=8)
            F.pipe(A, [(7.62, P[0][1] + sg * 0.02, zs(7.62) + 0.02), (7.76, P[0][1] + sg * 0.01, zs(7.76) + hh)] + [(p[0], p[1], p[2] + hh) for p in P] + [(10.50, sg * 0.20, zs(10.5) + hh)], 0.018, C['galv'], 8); F.pipe(A, [(p[0], p[1], p[2] + hh * 0.5) for p in P], 0.011, C['galv'], 6)
            acyl(A, (10.50, sg * 0.20, zs(10.5) + hh), (10.44, sg * 0.21, zs(10.44) + 0.004), 0.015, s, seg=8)
        for x in (2.86, 5.34, 8.25):
            for sg in (1, -1): F.cleat(A, (x, sg * cap_y(x), zs(x) + 0.012), (0, 0, 1), (1, 0, 0), 0.24, C['galv'])
        for sg in (1, -1): F.cleat(A, (0.52, sg * cap_y(0.52), zs(0.52) + 0.012), (0, 0, 1), (1, 0, 0), 0.24, C['galv'])
        F.bitts(A, 9.62, 0.0, deck_z(9.62), C['galv'], h=0.24, r=0.045, gap=0.16, along=(0, 1))
        F.hatch_lid(A, 8.02, 8.52, -0.26, 0.26, deck_z(8.27) + 0.13, C['wood'], C['galv'], t=0.03); F.loft(A, [[(x, y, deck_z(8.05) - 0.03) for x, y in rr(8.27, 0, 0.46, 0.48, 0.03, 3)], [(x, y, deck_z(8.27) + 0.104) for x, y in rr(8.27, 0, 0.46, 0.48, 0.03, 3)]], lambda i: C['house'], cap0=False)
        for sg in (1, -1): F.mushroom_vent(A, (8.62, sg * 0.45, deck_z(8.62, 0.45) - 0.004), C['house'], r=0.04, h=0.14)
        for k in range(4): F.atorus(A, (2.72, 1.24, ZD + 0.05 + 0.04 * k), (0, 0, 1), 0.19 - 0.012 * k, 0.021, lambda a: C['rope'], seg=18, rseg=6)
        for x in (6.15, 6.95): acyl(A, (x, 1.42, ZS + 0.11), (x + 0.44, 1.38, ZS + 0.115), 0.09, lambda q: C['orange'], seg=12)
    wx = 9.05; zd = deck_z(wx); obox(A, (wx, 0, zd + 0.10), V((0.16, 0, 0)), V((0, 0.15, 0)), V((0, 0, 0.105)), C['hull']); acyl(A, (wx, -0.15, zd + 0.19), (wx, 0.15, zd + 0.19), 0.105, lambda q: C['galv'], seg=16); F.atorus(A, (wx, -0.20, zd + 0.19), (0, 1, 0), 0.08, 0.024, lambda a: C['galv'], seg=16, rseg=6); acyl(A, (wx, -0.24, zd + 0.19), (wx, -0.15, zd + 0.19), 0.055, lambda q: C['galv'], seg=12); acyl(A, (wx, 0.15, zd + 0.19), (wx, 0.26, zd + 0.19), 0.075, lambda q: C['galv'], seg=14)
    px, py = POLE; zp = zs(0)
    acyl(A, (px, py, zp - 0.004), (px, py, zp + 0.12), 0.024, s, seg=10); acyl(A, (px, py, zp + 0.02), (px - 0.09, py, zp + 1.10), 0.015, lambda q: C['wood'], seg=8); F.stern_lantern(A, (px - 0.095, py, zp + 1.15), (-1, 0, 0), C['lampW'], C['frame'])
    if not fine: return
    fz = deck_z(FIL, 1.5); acyl(A, (FIL, 1.50, fz - 0.002), (FIL, 1.50, fz + 0.012), 0.05, s, seg=16); acyl(A, (FIL, 1.50, fz + 0.012), (FIL, 1.50, fz + 0.018), 0.035, s, seg=16)
    x0, x1 = GUT; yo, yi = ysh(x0) + 0.06, 1.24; abox(A, x0, x1, yi, yo, ZG - 0.03, ZG, C['steel']); abox(A, x0, x1, yi, yi + 0.02, ZG, ZG + 0.05, C['steel'])
    for x in (x0, x1 - 0.02): abox(A, x, x + 0.02, yi + 0.021, yo - 0.10, ZG, ZG + 0.05, C['steel'])
    for x in (x0 + 0.07, x1 - 0.07):
        g = cap_y(x); base((x, g, zs(x) + 0.012), 0.03); acyl(A, (x, g, zs(x) + 0.008), (x, g, ZG - 0.03), 0.016, s, seg=8); zd = deck_z(x, 1.29); acyl(A, (x, yi + 0.05, zd - 0.004), (x, yi + 0.05, ZG - 0.03), 0.016, s, seg=8); acyl(A, (x, yi + 0.05, zd - 0.004), (x, yi + 0.05, zd + 0.006), 0.034, s, seg=10)

# ---------- under water: the shoe, the rudder on its stock, the propeller in its well, the anodes, the transducer ----------
RX = 0.50; PROP = (0.90, 0.0, 0.60); PR = 0.36
def under(A, fine=True):
    s = lambda q: C['galv']; abox(A, RX - 0.10, X_KA + 0.20, -0.045, 0.045, -0.006, 0.05, C['prop']); F.foil_rudder(A, (RX, 0.0), 0.09, 1.4, 0.56, C['af'], thick=0.13, top=lambda x: zb(max(x, 0.0)) - 0.035, n=12 if fine else 5, rows=6 if fine else 2); acyl(A, (RX - 0.04, 0, 0.05), (RX - 0.04, 0, zb(RX) + 0.06), 0.030, s, seg=10)
    px, py, pz = PROP; acyl(A, (px + 0.06, 0, pz), (X_KA + 0.05, 0, pz), 0.024, s, seg=10); acyl(A, (X_KA - 0.05, 0, pz), (X_KA + 0.05, 0, pz), 0.06, lambda q: C['prop'], seg=14, r1=0.07); F.propeller(A, PROP, (1, 0, 0), PR, C['prop'], n=3, hub=0.20, pitch=0.75, skew=0.25, cpp=False, fine=fine)
    if not fine: return
    for sg in (1, -1): F.anode(A, (2.1, sg * (wk(2.1) + 0.004), 0.40), (0, sg, 0), (1, 0, 0), C['anode'], L=0.28, w=0.09, t=0.035, m_strap=C['steel'])
    acyl(A, (4.4, 0.52, zb(4.4) + 0.02), (4.4, 0.52, zb(4.4) + 0.14), 0.055, lambda q: C['dark'], seg=14)

def build(fine=True):
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT], [C['af'], C['boot'], C['hull']]); h = M.done(30)
    if fine: K.cut_holes(h, cutters())
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A)
    crown = house(A, G, fine); mast(A, crown, fine); deck_fittings(A, fine); under(U, fine); out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    return [o for o in out if o], [g]


def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (7.55, 9.05); NAMEZ = (W + 0.40, W + 0.70)
def names(G):
    out = []; a, b = NAMEX
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(x, sg * (side_y(x, z) + 0.014), z) for x in xs] for z in NAMEZ])
    out.append([[G(-0.014, 0.80 - 1.6 * k / 12, z) for k in range(13)] for z in (W + 0.40, W + 0.72)]); return out
JIG = [(1, 3.45), (-1, 2.95)]; TUB = (4.02, -1.18); HP, FOV = -0.34, 62
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.03; dy = WY - sum(DU) / 2
    kit = {'raft': [G(6.80, 0.0, ZM + 0.05) + [r(q)]], 'buoys': [G(WX0 - 0.03, 0.62, Z0 + 0.55) + [0.0], G(1.52, -(cap_y(1.5) + 0.03), zs(1.5) + 0.20) + [r(q)]], 'radar': G(RXY[0], 0, ZPL), 'garn': {'at': G(1.25, 0.0, ZN + 0.04), 'ry': 0.0}, 'stamps': {'at': G(2.78, 0.55, zw), 'ry': r(q)}, 'cargo': [G(2.74, -0.55, zw) + [0.0]]}
    return {'bower': {'kind': 'plog', 'kg': 20, 'fair': G(XF + 0.10, 0, zs(XF) + 0.11), 'gypsy': G(9.05, -0.20, deck_z(9.05) + 0.21), 'side': 0, 'deck': True},
            'eye': G(SKIP[0], SKIP[1], Z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(HX - 0.05, -1.20, zw) + [1.57], G(3.86, 0.94, zw) + [-1.57], G(2.78, -0.05, zw) + [3.14], G(5.20, 0.45, zw) + [3.14]],
            'lights': [[G(*WHITE), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + 0.012, wall_y(LAMP[0]) + 0.072, LAMP[1]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + 0.012, -(wall_y(LAMP[0]) + 0.072), LAMP[1]), [0.1, 1, 0.35], 'stbd'], [G(px - 0.095, py, zs(0) + 1.158), [1, 0.95, 0.85], 'stern'], [G(WX0 - AFT_O + 0.06, 0.0, H.zr - 0.09), [1, 0.95, 0.85], 'work'], [G(MX - 0.17, 0, ZM + 1.25), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, dy, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(WX0 + 0.45, dy, Z0), 'to': 'helm', 'hinge': 'stbd'}], 'stairs': [{'from': G(WX0 - 0.68, dy, zw), 'to': G(WX0 + 0.36, dy, Z0)}],
            'names': names(G), 'work': {'table': G(sum(GUT) / 2, 1.50, zw), 'tub': G(TUB[0], TUB[1], zw), 's': 0.85, 'own': True, 'top': r(ZG - WLE), 'gut': G(3.86, 0.94, zw) + [-1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.325), 'bunk': G(8.3, 0.4, W + 0.3), 'exhaust': G(EXH[0] - 0.10, EXH[1], ZM + 0.92),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.6, 'rl': 1.6, 'open': False, 'hand': False,
            'pole': G(px - 0.09, py, zs(0) + 1.10), 'hauler': G(HX, -(cap_y(HX) - 0.02), zs(HX) + 0.42), 'filler': G(FIL, 1.50, deck_z(FIL, 1.5) + 0.05), 'kit': kit}

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; v, am, lcb = K.displacement(outline, XA, XF, WLE)
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje mot %.1f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05))
    out.append(('lengde %.2f m mot %.1f' % (XF - XA, L), abs(XF - XA - L) / L < 0.01)); b = 2 * max(ysh(x) + STRK[2] for x in (3, 4, 5, 6)); out.append(('bredde %.2f m med fenderlista mot %.1f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.05))
    out.append(('dypgang %.2f m til kjølens underkant mot %.1f' % (W, DRAFT), abs(W - DRAFT) < 0.02)); tip = zb(PROP[0]) - PROP[2] - PR; out.append(('propellen %.3f m klar av bunnen, %.3f av skoen' % (tip, PROP[2] - PR - 0.05), tip >= 0.05 and PROP[2] - PR - 0.05 >= 0.03))
    out.append(('arbeidsdekket %.2f m over vannet, skansekledningen %.2f høy der, %.2f rundt bingen; fribord ved baugen %.2f' % (ZD - W, zs(4) - ZD, zs(1) - ZN, zs(XF) - W), ZD - W > 0.3 and 0.5 < zs(4) - ZD < 0.8))
    out.append(('garnbingen: %.2f x %.2f m, %.1f m3 opp til rullen' % (XN - XD0, 2 * ybw(1.2), (XN - XD0) * 2 * ybw(1.2) * (NOTCH[1] - ZN)), True))
    out.append(('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.8)); ey = Z0 + 1.65; out.append(('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.04))
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); out.append(('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)); out.append(('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55))
    out.append(('fri høyde under takets akterkant over arbeidsdekket %.2f m, under bommen %.2f' % (H.zr - 0.03 - ZD, BOOM[1].z - 0.23 - ZD), H.zr - 0.03 - ZD >= 1.85))
    K.rules(out, WLE, {'white': WHITE[2], 'side': LAMP[1], 'side_x': LAMP[0], 'mast_x': WHITE[0], 'pole': (POLE[0], zs(0) + 1.16)}, zbase, names=NAMEZ[1])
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
    export_boat(build, to_game, to_game_n, OUT, 'garnsjark.glb', os.path.join(ROOT, 'src', 'data', 'boat-garnsjark.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-garnsjark-side.b64'), 5.4, 3.2, 12.4), dry='dry' in sys.argv)

if __name__ == '__main__': main()
