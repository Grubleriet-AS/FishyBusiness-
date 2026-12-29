"""The fast jigging boat (juksebåt, steg 272, 22.12.2026; docs/planer/nye-bater.md, docs/skipsmodeller/juksebat-grunnlag.md): a 9.6 m planing
fibreglass boat for the mackerel and the saithe that move: a blunt, broad bow with a deep flare over a fine stem, a raised foredeck, a low
wheelhouse well forward whose roof runs aft over the hauler, a moulded arch with the side lights and the radar's shelf, a tall thin mast
in two stays, and a long open deck aft with the hold and six jigging places. Jonas 22.12.2026: boats made for certain species; the
players had asked for a fast small boat for the jig.

Second version, the same day: Jonas on the first, «jeg synes båtene du har laget ser ganske dårlige ut» and «se gjerne også på bilder av
ekte båter på nett». Drawn after what a photograph of a 10.65 m mackerel boat delivered to Bergen in 2021 shows (the grunnlag, kap. 1;
no picture is in the repository, and no name or mark is in the model). The measures are a 31 ft boat's of the same kind (9.60 m, 3.0 m
beam, 420 hp, twelve 380 l tubs in the hold).

The hull is ONE surface (hullkit.shell). Nothing that can be bought is modelled in, only its place: no hauler, no jigging machines (only
their mounting plates on the cap), no tubs, no radar, no raft, no ring buoys. The plotter and the VHF are standard and part of her.

    python3.11 tools/boats/juksebat.py [fast] [dry] | check      (as plast31.py)

Frame: x forward from the transom, y to port, z up from the propeller's lowest point."""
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
L = 9.6; BEAM = 3.0; DRAFT = 1.1; DISP = 6.5                    # VESSELS.juksebat
W = 1.10; WL = W; WLE = W; XA = 0.0; XF = 9.56; XM = 4.80; HB = BEAM / 2
ZD = W + 0.42                                                   # the working deck; the raised deck forward lies TOE under the sheer
XD0, XS, XFD = 0.11, 4.872, 9.26; CAP = 0.085; TOE = 0.075
Z_AF = W + 0.05; Z_BT = W + 0.11; Z_LN = W + 0.15

# ---------- the lines ----------
SHEER = K.smooth([(0, W + 0.92), (3.0, W + 0.93), (4.30, W + 0.955), (4.46, W + 0.975), (4.70, W + 1.27), (4.84, W + 1.385), (5.05, W + 1.42), (6.6, W + 1.47), (8.4, W + 1.52), (9.1, W + 1.505), (XF, W + 1.46)])
def zs(x): return SHEER(x)
zkn = K.smooth([(0, W + 0.74), (4.2, W + 0.79), (4.9, W + 1.07), (6.5, W + 1.10), (8.5, W + 1.15), (XF, W + 1.17)])                     # the knuckle: under the fender forward, faired out aft
_yk = K.smooth([(0, 1.375), (2.5, 1.445), (5.0, 1.455), (6.0, 1.45)])
def ykn(x):
    """the half-breadth at the knuckle: full a long way forward and round at the nose"""
    if x <= 6.0: return _yk(x)
    t = (x - 6.0) / (XF - 6.0); return 1.45 * max(0.0, 1 - t ** 2.7) ** 0.56
YC = K.smooth([(0, 1.24), (4.5, 1.27), (6.0, 1.19), (7.2, 0.93), (8.1, 0.60), (8.8, 0.27), (9.2, 0.10), (XF, 0.0)])
ZC_ = K.smooth([(0, W - 0.22), (4.5, W - 0.16), (6.3, W + 0.02), (7.6, W + 0.27), (8.5, W + 0.57), (9.1, W + 0.86), (XF, W + 1.17)])
zk = K.smooth([(0, W - 0.50), (2, W - 0.54), (5.5, W - 0.54), (6.8, W - 0.49), (7.8, W - 0.37), (8.5, W - 0.18), (8.95, W + 0.07), (9.22, W + 0.38), (9.40, W + 0.72), (XF, W + 1.165)])
def chine(x): return max(zk(x) + 1e-4, ZC_(x))
def ysh(x): return max(0.0, ykn(x) - 0.030 * min(1.0, ykn(x) / 0.5) * K.ss(4.4, 5.0, x) - 0.004)
def xof(p, z): return p - 0.10 * max(0.0, z - zkn(p)) / 0.35 * K.ss(8.6, XF, p)        # the nose leans in over the fender
def side_y(x, z):
    """the topside's half-breadth: full aft, a deep hollow flare forward under the knuckle, nearly upright over it"""
    zc, k, s = chine(x), zkn(x), zs(x)
    if z >= k: return lerp(ykn(x), ysh(x), min(1.0, (z - k) / max(1e-6, s - k)))
    u = max(0.0, min(1.0, (z - zc) / max(1e-6, k - zc))); return YC(x) + (ykn(x) - YC(x)) * u ** lerp(0.72, 1.55, K.ss(5.2, 8.6, x))
BAND = 0.10                                                     # the lime band under the cap
def section(x, fine=True):
    """the port half from the keel out to the sheer, [(y, z, kind)]"""
    zc, s, k, kn = chine(x), zs(x), zk(x), zkn(x); yo = YC(x); e = min(1.0, max(0.0, (XF - x) / 0.6)); wk = min(0.035, 0.30 * ykn(x)) * min(1.0, e * 3 + 0.02); P = [(0.0, k, 'b'), (wk, k, 'b')]; n = 7 if fine else 2; yo = max(yo, wk)
    for i in range(1, n + 1): t = i / n; P.append((lerp(wk, yo, t), lerp(k, zc, t) - 0.020 * math.sin(math.pi * t) * e, 'b'))
    if fine: r = 0.045 * e; P += [(yo + r, zc - 0.004 * e, 't'), (yo + r, zc + 0.012 * e, 't')]
    m = 9 if fine else 3
    for i in range(1, m + 1): zz = lerp(zc + 0.045 * e, kn, i / m) if i > 1 or not fine else zc + 0.045 * e; P.append((side_y(x, zz), zz, 't'))
    b = min(BAND, (s - kn) * 0.55); q = (0.5, 1.0) if fine else (1.0,)
    for t in q: zz = lerp(kn, s - b, t); P.append((side_y(x, zz), zz, 't'))
    P[-1] = P[-1][:2] + ('e',)
    if fine: P.append((side_y(x, s - b * 0.45), s - b * 0.45, 'e'))
    P.append((ysh(x), s - 0.006, 'e')); return P
WY = 0.98; YW = WY - 0.022; XW = 6.86                          # the wheelhouse's half-breadth; the well its floor lies in, sunk in the raised deck
def z_deck(x): return ZD if x < XS else zs(min(x, XFD)) - TOE
def ybw(x, zd=None): return side_y(x, z_deck(x) if zd is None else zd) - 0.062
def camber(x, y): return 0.03 * (1 - min(1.0, (y / 1.4) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def capz(x): return zs(x) + 0.008
def flat(x): y, s = ysh(x), zs(x); c = min(CAP, y * 0.7); return [(y, s - 0.006), (y - min(0.013, y * 0.2), s + 0.008), (y - c, s + 0.008), (y * 0.66, s + 0.008), (y * 0.33, s + 0.008), (0.0, s + 0.008)]
def deckp(zf, well=False):
    def f(x):
        y, s, zd = ysh(x), zs(x), zf(x); b = min(ybw(x, zd), y - CAP - 0.002) if x > XS + 1e-6 or zf(x) > ZD + 0.1 else ybw(x, zd); yi = y - CAP
        q = [(y, s - 0.006), (y - 0.013, s + 0.008), (yi + 0.012, s + 0.008), (yi, s - 0.002), (lerp(yi, b, 0.5), lerp(s, zd, 0.5)), (b, zd + 0.045), (b - 0.014, zd + 0.014 + camber(x, b)), (b - 0.05, zd + camber(x, b))]
        if well: return q + [(YW, zd + camber(x, YW)), (YW, lerp(zd, ZF, 0.5)), (YW, ZF), (YW * 0.5, ZF), (0.0, ZF)]
        return q + [((b - 0.05) * t, zd + camber(x, (b - 0.05) * t)) for t in (0.80, 0.60, 0.40, 0.20, 0.0)]
    return f

C = {}
def colours():
    """a sea-green hull with a lime band under the cap and a lime visor, a white house, arch and mast, grey decks
    (paint zones: 1 the hull, 2 the band and the visor, 3 the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.33, 0.05, 0.04), 0.15); w('boot', (0.86, 0.87, 0.86), 0.45); w('line', (0.66, 0.80, 0.16), 0.6, 2); w('hull', (0.045, 0.30, 0.20), 0.75, 1); w('band', (0.66, 0.80, 0.16), 0.6, 2)
    w('house', (0.93, 0.94, 0.93), 0.55, 3); w('visor', (0.66, 0.80, 0.16), 0.6, 2); w('roof', (0.88, 0.89, 0.89), 0.4, 3); w('mast', (0.93, 0.94, 0.93), 0.55, 3); w('inner', (0.82, 0.84, 0.84), 0.35); w('cap', (0.88, 0.89, 0.89), 0.45)
    w('deck', (0.60, 0.63, 0.64), 0.25, 4); w('nonslip', (0.38, 0.41, 0.43), 0.08, 4); w('mat', (0.085, 0.09, 0.095), 0.10); w('lin', (0.86, 0.87, 0.86), 0.3); w('tread', (0.38, 0.41, 0.43), 0.10)
    w('steel', (0.78, 0.80, 0.82), 0.85, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.70, 0.72, 0.74), 0.6, 0, 0.7)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.045, 0.045, 0.05), 0.25); w('gasket', (0.03, 0.03, 0.035), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5)
    w('cush', (0.12, 0.13, 0.15), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.88, 0.89, 0.88), 0.35); w('plot', (0.10, 0.36, 0.42), 0.8, emit=0.25)
    w('prop', (0.72, 0.58, 0.30), 0.75, 0, 0.75); w('anode', (0.55, 0.56, 0.55), 0.2); w('hose', (0.08, 0.28, 0.42), 0.4); w('rope', (0.16, 0.42, 0.38), 0.12); w('rope2', (0.72, 0.66, 0.50), 0.10)
    w('orange', (0.93, 0.36, 0.05), 0.4); w('crate', (0.10, 0.30, 0.52), 0.4); w('tag', (0.93, 0.80, 0.12), 0.4); w('wire', (0.30, 0.31, 0.32), 0.5)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['house']

MARKS = [(2.35, -1, W + 0.24, 0.16), (2.52, -1, W + 0.24, 0.10), (1.2, 1, W + 0.22, 0.14)]
FREE = [(0.50, 0.40), (1.95, 0.40), (3.62, 0.40)]; ZFR, HFR = ZD + 0.085, 0.115
PORTS = [(5.72, 0.56), (6.62, 0.56)]; HPO = 0.115                # the cabin's two long panes in the raised topside (their middle, their length)
def zpo(x): return lerp(zkn(x), zs(x), 0.44)
HOLD = (1.72, 2.92, -0.55, 0.55); HC = 2.32
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, marks=MARKS, rust=[x + l / 2 for x, l in FREE], work=[(4.2, -0.9, 0.6), (3.2, -0.95, 0.5), (2.3, 0.95, 0.5), (1.0, -0.8, 0.5), (0.9, 0.8, 0.5)], grime=0.06)

def stations(fine):
    sp = [XA, XD0, XS, XW, XFD, XF]
    if not fine: return sorted(sp + [2.4, 4.40, 4.72, 5.9, 7.7, 8.4, 8.9, 9.46])
    sp += [4.46, 4.54, 4.62, 4.70, 4.78, 5.05, 9.36, 9.43, 9.48, 9.515, 9.54, 9.552]; xs = [0.10 * i for i in range(1, 92)]
    return sorted({round(x, 5) for x in [x for x in xs if all(abs(x - s) > 0.034 for s in sp)] + sp})
MATS = {'t': 'hull', 'b': 'hull', 'e': 'band'}; KIND = {'e': 2}
def hull_shell(M, fine=True):
    mats = {k: C[v] for k, v in MATS.items()}; cp = [C['cap']] * 3; ins = cp + [C['inner']] * 5
    zones = [(XA, XD0, flat, cp + [C['cap']] * 2, C['inner']), (XD0, XS, deckp(lambda x: ZD), ins + [C['deck']] * 5, C['house']), (XS, XW, deckp(z_deck, True), ins + [C['deck'], C['lin'], C['lin'], C['nonslip'], C['nonslip']], C['lin']),
             (XW, XFD, deckp(z_deck), ins + [C['deck']] * 5, C['inner']), (XFD, XF, flat, cp + [C['cap']] * 2)]
    K.shell(M, stations(fine), lambda x: section(x, fine), zones, xof, mats, KIND)

def cutters():
    out = []
    for sg in (1, -1):
        for x0, l in FREE: xc = x0 + l / 2; out.append(((xc, sg * (side_y(xc, ZFR) + ybw(xc, ZFR)) / 2, ZFR), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HFR, 0.045, 5), 0.13))
        for xc, l in PORTS: out.append(((xc, sg * side_y(xc, zpo(xc)), zpo(xc)), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HPO, 0.05, 5), 0.05))
    for x, sg, z, _ in MARKS: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.020, 14), 0.04))
    x0, x1, y0, y1 = HOLD; out.append((((x0 + x1) / 2, 0, ZD + 0.02), (1, 0, 0), (0, 1, 0), rr(0, 0, x1 - x0, y1 - y0, 0.04, 3), 0.06))
    return out
def linings(A, G):
    for sg in (1, -1):
        for x0, l in FREE: K.scupper(A, side_y, lambda x, z: ybw(x, z), x0 + l / 2, ZFR, l, HFR, sg, C)
        for xc, l in PORTS:
            P = rr(xc, zpo(xc), l, HPO, 0.05, 5); K.tube(A, [V((p, sg * (side_y(p, q) + 0.001), q)) for p, q in P], (0, -sg, 0), 0.022, C['gasket']); G.poly([V((p, sg * (side_y(p, q) - 0.014), q)) for p, q in P], C['glass'], (0, sg, 0))
            sweep(A, [(p, sg * (side_y(p, q) + 0.001), q) for p, q in rr(xc, zpo(xc), l + 0.022, HPO + 0.022, 0.06, 5)], 0.012, C['steel'], closed=True, prof=[(-0.012, -0.002), (-0.010, 0.006), (0.010, 0.006), (0.012, -0.002)], up=(0, sg, 0))
    for x, sg, z, _ in MARKS: K.outlet(A, side_y, x, z, sg, C)


# ---------- the wheelhouse well forward, low on the raised deck, its floor sunk near the working deck's height ----------
WX0, WX1 = 4.86, 7.62; RAKE = 0.62; Z0 = ZD + 0.075; ZF = ZD + 0.065; YF, XCN = 0.56, 0.50; ZKN = W + 1.52
PLAN = [(WX0, -WY), (WX1 - XCN, -WY), (WX1, -YF), (WX1, YF), (WX1 - XCN, WY), (WX0, WY)]
H = K.House(PLAN, Z0, ZD - 0.02, W + 1.60, Z0 + 1.80, Z0 + 2.00, lean=lambda x, z: -RAKE * max(0.0, z - ZKN) / 0.92 * max(0.0, min(1.0, (x - 5.9) / (WX1 - XCN - 5.9))))
DU = (0.96, 1.60); DZ = 1.86                                    # the door along the after wall from port
OVER, BRIM_H, AFT_O = 0.17, 0.12, 1.46
def panes():
    ls = H.len(0); lf = H.len(1); a, b = H.zs, H.zh; side = [('win', 0.20, 0.72, a, b, 0.075), ('win', 0.86, ls - 0.16, a, b, 0.075)]; rev = [('win', ls - w[2], ls - w[1], *w[3:]) for w in reversed(side)]; m = H.len(2) / 2
    cor = [('win', 0.075, lf - 0.075, a, b, 0.075)]
    return [side, cor, [('win', 0.055, m - 0.045, a, b, 0.075), ('win', m + 0.045, 2 * m - 0.055, a, b, 0.075)], cor, rev, [('win', 0.18, 0.82, W + 1.44, H.zh - 0.02, 0.08), ('door', DU[0], DU[1], ZD + 0.001, ZD + DZ)]]
EXTRA = []; SKIP = (6.02, -0.28); WHEEL_Y = -0.28; XCON = 6.50; SCR = [(-0.02, 0.26, 0.12, 0.92), (0.32, 0.58, 0.12, 0.92)]
def house(A, G, fine=True):
    s = C['steel']; K.windows(A, G, H, panes(), C['house'], C['lin'], C['gasket'], C['glass'], fine, zk=ZKN)
    if fine: K.door(A, G, H, 5, DU[0], DU[1], ZD + 0.001, ZD + DZ, C, handle=1)
    else: K.door_leaf(A, G, H, 5, DU[0], DU[1], ZD + 0.001, ZD + DZ, C, fine=False)
    top = [(p[0] + H.lean(p[0], H.zr) - (AFT_O if p[0] < WX0 + 0.01 else 0), p[1]) for p in PLAN]
    crown = K.mould_roof(A, top, H.zr, BRIM_H, 0.05, C['visor'], C['roof'], C['lin'], over=OVER, r=[0.14, 0.34, 0.34, 0.34, 0.34, 0.14], fine=fine)
    pt, n = K.helm(A, Z0, XCON, -0.84, 0.84, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.075, scr=SCR); canopy(A, fine)
    if not fine: return crown
    for ya, yb, ta, tb in SCR: q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4; A.poly([c + (p - c) * 0.80 + n * 0.0152 for p in q], C['plot'], n)
    F.helm_seat(A, (5.62, SKIP[1], Z0), (1, 0, 0), 0.76, s, C['cush'])
    for sg in (1, -1): K.obb(A, (5.66, SKIP[1] + sg * 0.27, Z0 + 0.97), (0.15, 0, 0), (0, 0.03, 0), (0, 0, 0.02), C['cush'], 0.008); sweep(A, [(5.54, SKIP[1] + sg * 0.27, Z0 + 0.96), (5.52, SKIP[1] + sg * 0.20, Z0 + 0.78)], 0.012, s, 8)
    K.headliner(A, 6.42, 6.60, -0.66, 0.28, H.zr, C)
    rbox(A, 5.02, 6.10, 0.50, YW - 0.03, Z0 + 0.002, Z0 + 0.42, C['lin'], 0.014); rbox(A, 5.03, 6.09, 0.51, YW - 0.04, Z0 + 0.42, Z0 + 0.50, C['cush'], 0.020); rbox(A, 5.03, 6.09, YW - 0.12, YW - 0.045, Z0 + 0.52, Z0 + 0.86, C['cush'], 0.020)     # the settee to port
    K.wipers(A, H, [(2, 0.31, 0.43), (2, 2 * YF - 0.31, 2 * YF - 0.43), (1, H.len(1) / 2, H.len(1) / 2 - 0.10), (3, H.len(3) / 2, H.len(3) / 2 + 0.10)], C)
    for sg in (1, -1):                                          # the grab rails along the roof's edge, the vents low on the house's sides, the sliding panes' bars
        K.rail(A, [(x, sg * 0.84, crown(x, 0.84) - 0.002) for x in (5.36, 5.90, 6.44)], 0.075, s, r=0.012, rp=0.010, br=0.05, base=0.022)
        i = 0 if sg < 0 else 4; u = (0.86 + H.len(0) - 0.16) / 2 if sg < 0 else H.len(0) - (0.86 + H.len(0) - 0.16) / 2; p, q = H.P(i, u, H.zs + 0.01, 0.004), H.P(i, u, H.zh - 0.01, 0.004); K.obb(A, (p + q) / 2, (q - p) / 2, (0.014, 0, 0), (0, 0.010, 0), C['gasket'], 0.003)
    K.louvre(A, (WX0, -0.80, Z0 + 0.34), (-1, 0, 0), (0, 1, 0), 0.20, 0.22, C['lin'], C['dark']); K.hose_hank(A, WX0, 0.62, Z0 + 0.64, C)
    lathe(A, (WX0 - 0.004, 0.02 - 0.10, H.zr - 0.17), (-1, 0, 0), [(0, 0.045), (0.045, 0.045), (0.05, 0.04), (0.035, 0.018)], C['black'], 16)
    # the second station by the hauler, on the after wall to starboard of the door: the throttle and thruster levers, a repeater, the stop
    ys_, zs_ = -0.80, Z0 + 0.98; F.prism_side(A, [(WX0 + 0.004, zs_ - 0.16), (WX0 + 0.004, zs_ + 0.17), (WX0 - 0.06, zs_ + 0.17), (WX0 - 0.15, zs_ + 0.03), (WX0 - 0.15, zs_ - 0.10), (WX0 - 0.09, zs_ - 0.16)], ys_ - 0.11, ys_ + 0.11, C['house'])
    nn = V((-0.14, 0, 0.09)).normalized(); tt = V((0.09, 0, 0.14)).normalized(); cc = V((WX0 - 0.105, ys_, zs_ + 0.10)) + nn * 0.002; K.obb(A, cc + V((0, 0.04, 0)) + tt * 0.01, (0, 0.05, 0), tt * 0.042, nn * 0.006, C['bezel'], 0.003); q = cc + V((0, 0.04, 0)) + tt * 0.01 + nn * 0.0065
    A.poly([q + V((0, a, 0)) + tt * b for a, b in ((-0.042, -0.034), (0.042, -0.034), (0.042, 0.034), (-0.042, 0.034))], C['plot'], nn); lathe(A, cc + V((0, -0.065, 0)) + tt * 0.02, nn, [(0, 0.018), (0.010, 0.018), (0.014, 0.024), (0.026, 0.024), (0.030, 0.016)], [C['tag'], C['tag'], C['lampR'], C['lampR']], 14)
    for dy in (-0.045, 0.045): lathe(A, (WX0 - 0.15, ys_ + dy, zs_ - 0.03), (-1, 0, 0), [(-0.002, 0.028), (0.010, 0.028), (0.016, 0.018), (0.028, 0.016)], C['dark'], 14); sweep(A, [(WX0 - 0.172, ys_ + dy, zs_ - 0.03), (WX0 - 0.195, ys_ + dy, zs_ + 0.08)], 0.007, s, 8); lathe(A, (WX0 - 0.193, ys_ + dy, zs_ + 0.07), (-0.18, 0, 1), [(0, 0.008), (0.010, 0.015), (0.030, 0.015), (0.040, 0.008)], C['black'], 12)
    return crown

# ---------- the canopy: the roof carried aft over the hauling place on a moulded frame, to port closed with a long pane, to starboard open ----------
PX = 3.62                                                        # the after pillars' foot on the cap
def canopy(A, fine=True):
    m = C['house']; zu = H.zr - 0.02; G2 = lambda sg, x, t: V((x, sg * lerp(cap_y(x) - 0.004, WY - 0.03, t), lerp(capz(x) - 0.004, zu, t)))
    for sg in (1, -1):
        n = 5 if fine else 1
        R = []
        for i in range(n + 1): t = i / n; c = G2(sg, PX - 0.03 * t, t); w = lerp(0.105, 0.085, t) + 0.05 * (2 * t - 1) ** 4; R.append([(c.x + a, c.y + b, c.z) for a, b in rr(0, 0, 2 * w, 0.075, 0.03, 3 if fine else 1)])
        F.loft(A, R, lambda i: m, cap0=False, cap1=False)
        # the frame's head along the roof's edge and its knee against the house
        a, b = V((PX - 0.06, sg * (WY - 0.03), zu - 0.055)), V((WX0 + 0.01, sg * (WY - 0.03), zu - 0.055)); K.obb(A, (a + b) / 2, (b - a) / 2, (0, 0.034, 0), (0, 0, 0.06), m, 0.012 if fine else 0.0)
        if not fine: continue
        for x, e in ((PX + 0.05, 1), (WX0, -1)): F.prism_side(A, [(x, zu - 0.10), (x + e * 0.22, zu - 0.10), (x + e * 0.10, zu - 0.15), (x + e * 0.03, zu - 0.21), (x, zu - 0.32)], sg * (WY - 0.03) - 0.016, sg * (WY - 0.03) + 0.016, m)
    if not fine: return
    # the port side's wind screen between the pillar and the house: its coaming on the cap, a clear pane in a rubber edge
    xs = (PX + 0.075, WX0 - 0.002); zl, zt = W + 1.60, zu - 0.14
    def at(x, z): return G2(1, x, (z - capz(x) + 0.004) / (zu - capz(x) + 0.004))
    X = [lerp(*xs, k / 10) for k in range(11)]; q = [at(xs[0] + 0.02, zl), at(xs[1] - 0.02, zl), at(xs[1] - 0.02, zt), at(xs[0] + 0.02, zt)]
    lo = [G2(1, x, 0.0) for x in X]; hi = [at(x, zl) for x in X]
    for a, b, c, d in zip(lo, lo[1:], hi[1:], hi):
        for o in (0.012, -0.012): A.poly([p + V((0, o, 0)) for p in (a, b, c, d)], m, (0, o, 0))
    for a, b in zip(hi, hi[1:]): A.poly([a + V((0, 0.012, 0)), b + V((0, 0.012, 0)), b - V((0, 0.012, 0)), a - V((0, 0.012, 0))], m, (0, 0, 1))
    sweep(A, q, 0.014, C['gasket'], 8, closed=True); global PANE; PANE = q
PANE = None

# ---------- the arch on the roof: two swept fins with the side lights, the wing between them with the radar's shelf, the mast in its stays ----------
AX = 4.86; ZR = H.zr + BRIM_H; ZWG = ZR + 0.62; YA = 0.70; RXY = (AX + 0.02, 0.0); WHITE = (AX - 0.42, 0.0, ZWG + 1.42); LAMP = (AX + 0.02, ZR + 0.30)
def arch(A, crown, fine=True):
    m, s = C['mast'], C['steel']; yl = lambda z: lerp(YA, YA - 0.13, (z - ZR) / 0.62)
    for sg in (1, -1):
        K.blade(A, (AX - 0.26, AX + 0.42, sg * YA, crown(AX, YA) - 0.02, 0.13), (AX - 0.44, AX - 0.02, sg * (YA - 0.13), ZWG + 0.02, 0.10), m, sg, 5 if fine else 1, 3 if fine else 1)
        l = C['lampR'] if sg > 0 else C['lampG']; y = sg * (yl(LAMP[1]) + 0.058); rbox(A, LAMP[0] - 0.17, LAMP[0] + 0.05, min(y, y + sg * 0.010), max(y, y + sg * 0.010), LAMP[1] - 0.065, LAMP[1] + 0.065, C['gasket'], 0.004); F.side_lantern(A, (LAMP[0], y + sg * 0.042, LAMP[1]), (1, 0, 0), (0, sg, 0), l, C['gasket'], C['black'], R=0.03, H=0.05)
    F.loft(A, [[(x, y, z) for x, z in ((AX - 0.43, ZWG - 0.045 + dz), (AX - 0.41, ZWG + 0.02 + dz), (AX - 0.12, ZWG + 0.03 + dz), (AX - 0.02, ZWG - 0.01 + dz), (AX - 0.10, ZWG - 0.05 + dz))] for y, dz in ((-YA + 0.16, -0.005), (-0.3, 0.02), (0.0, 0.025), (0.3, 0.02), (YA - 0.16, -0.005))], lambda i: m, cap0=False, cap1=False)
    rbox(A, AX - 0.20, RXY[0] + 0.27, -0.27, 0.27, ZWG + 0.045, ZWG + 0.080, m, 0.012 if fine else 0.0)
    acyl(A, (WHITE[0] + 0.04, 0, ZWG + 0.02), (WHITE[0], 0, WHITE[2] - 0.06), 0.028, lambda q: m, seg=12 if fine else 5, r1=0.020); F.allround_lantern(A, WHITE, C['lampW'], C['gasket'], R=0.04, H=0.08)
    if not fine: return
    F.prism_side(A, [(AX - 0.02, ZWG + 0.046), (AX + 0.26, ZWG + 0.046), (AX - 0.02, ZWG - 0.06)], -0.010, 0.010, m)
    # the mast's arms: the GPS mushrooms, the camera, the wind vane; the whips on the wing's ends; the two stays down to the roof forward
    for z, w in ((0.62, 0.26), (1.02, 0.20)): sweep(A, [(WHITE[0] + 0.015, -w, ZWG + z), (WHITE[0] + 0.015, w, ZWG + z)], 0.014, m, 8)
    F.gps(A, (WHITE[0] + 0.015, 0.25, ZWG + 0.63), C['board'], r=0.055, h=0.07, m_post=s); F.gps(A, (WHITE[0] + 0.015, -0.25, ZWG + 0.63), C['board'], r=0.045, h=0.10, m_post=s); F.gps(A, (WHITE[0] + 0.01, 0.19, ZWG + 1.03), C['board'], r=0.035, h=0.05, m_post=s)
    sweep(A, [(WHITE[0] + 0.01, -0.19, ZWG + 1.03), (WHITE[0] + 0.01, -0.19, ZWG + 1.13)], 0.006, s, 6); sweep(A, [(WHITE[0] - 0.09, -0.19, ZWG + 1.13), (WHITE[0] + 0.09, -0.19, ZWG + 1.13)], 0.005, s, 6); A.poly([(WHITE[0] - 0.10, -0.19, ZWG + 1.10), (WHITE[0] - 0.05, -0.19, ZWG + 1.13), (WHITE[0] - 0.10, -0.19, ZWG + 1.17)], C['dark'], (0, 1, 0))
    F.whip(A, (AX - 0.30, YA - 0.18, ZWG + 0.03), 1.95, C['board'], r0=0.013, r1=0.005, m_joint=s, m_foot=s); F.whip(A, (AX - 0.30, -(YA - 0.18), ZWG + 0.03), 1.55, C['board'], r0=0.013, r1=0.005, m_joint=s, m_foot=s)
    for sg in (1, -1):
        e = V((6.52, sg * 0.46, crown(6.5, 0.46) + 0.015)); t = V((WHITE[0] + 0.022, sg * 0.022, ZWG + 1.06)); sweep(A, [t, e], 0.0045, C['wire'], 5); d = (t - e).normalized(); sweep(A, [e + d * 0.03, e + d * 0.17], 0.010, s, 8); F.atorus(A, e, (0, 1, 0), 0.018, 0.005, lambda a: s, seg=12, rseg=5); K.foot(A, (e.x, e.y, crown(6.5, 0.46) - 0.004), 0.030, s)
        sweep(A, [(WHITE[0] + 0.03, sg * 0.02, ZWG + 0.80), (AX - 0.16, sg * (YA - 0.20), ZWG + 0.03)], 0.0045, C['wire'], 5)
        for y in (0.30, 0.86): K.flood(A, (WX0 - AFT_O - 0.015, sg * y, H.zr - 0.085), (-1, 0, -0.3), C, H.zr - 0.03)
        K.flood(A, (6.74, sg * 0.40, crown(6.74, 0.40) + 0.075), (1, 0, -0.2), C, crown(6.74, 0.40) - 0.004)
    F.searchlight(A, (6.52, 0.0, crown(6.52, 0) - 0.006), (1, 0, -0.05), 0.095, C['board'], C['lens'], s); K.horn(A, (AX + 0.04, 0.46, crown(AX, 0.46) + 0.07), 0.30, s); K.horn(A, (AX + 0.04, 0.36, crown(AX, 0.36) + 0.07), 0.23, s)
    for y in (0.46, 0.36): sweep(A, [(AX + 0.10, y, crown(AX, y) - 0.004), (AX + 0.10, y, crown(AX, y) + 0.06)], 0.009, s, 6)
    lathe(A, (AX + 0.08, -0.42, crown(AX, 0.42) - 0.004), (0, 0, 1), [(0, 0.05), (0.03, 0.05), (0.035, 0.042), (0.07, 0.040), (0.10, 0.026), (0.11, 0.0)], [C['dark'], C['dark']] + [C['tag']] * 3, 16)     # the rotating light


# ---------- on deck ----------
def cap_y(x): return ysh(x) - CAP * 0.52
POLE = (0.055, 0.95); FIL = 4.42; HX = 4.14; GUT = (1.15, 1.75); ZG = ZD + 0.90; JIG = [(1, 2.05), (-1, 2.10), (1, 0.60), (-1, 0.85), (1, 3.56), (-1, 3.50)]
def deck_fittings(A, fine=True):
    s = C['steel']; sf = lambda q: s; px, py = POLE; zp = zs(0)
    acyl(A, (px, py, zp - 0.004), (px, py, zp + 0.12), 0.022, sf, seg=10); acyl(A, (px, py, zp + 0.02), (px - 0.09, py, zp + 1.10), 0.013, lambda q: C['alu'], seg=8); F.stern_lantern(A, (px - 0.095, py, zp + 1.15), (-1, 0, 0), C['lampW'], C['gasket'])
    # the fender forward, on the knuckle from the raised deck's after end round the nose; a lower one aft
    X = [4.90, 4.92] + ([5.2 + 0.2 * i for i in range(17)] + [8.6, 8.75, 8.9, 9.03, 9.15, 9.25, 9.34, 9.41, 9.46, 9.50, 9.525, 9.545, 9.555] if fine else [6.4, 7.8, 8.7, 9.2, 9.45, 9.545]); zf = lambda x: zkn(x) + 0.006
    P = [V((x, ykn(x) - 0.002, zf(x))) for x in X]; P += [V((XF, 0, zf(XF)))] + [V((p.x, -p.y, p.z)) for p in reversed(P)]
    def nr(i): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; return V((-(b.y - a.y), b.x - a.x, 0))
    K.dfender(A, P, nr, C['rubber'], 0.046, 0.042)
    X = [0.03, 0.05] + [0.4 * i for i in range(1, 11)] + [4.14, 4.16] if fine else [0.03, 2.2, 4.16]
    for sg in (1, -1): P2 = [V((x, sg * (side_y(x, W + 0.565) - 0.002), W + 0.565)) for x in X]; K.dfender(A, P2, lambda i, sg=sg: (0, sg, 0), C['rubber'], 0.036, 0.034)
    if not fine: K.hatch(A, *HOLD, deck_z, 0.20, C['cap'], C['alu'], s, C['black'], fine=False); return
    # the rail round the foredeck: tall, two bars, leaning out at the nose, open over the roller
    xs = [6.02, 6.70, 7.38, 8.04, 8.62, 9.04, 9.28]
    for sg in (1, -1):
        ft = [(xof(x, zs(x)), sg * cap_y(x), capz(x)) for x in xs] + [(xof(9.44, zs(9.44)), sg * (ysh(9.44) - 0.05), capz(9.44)), (xof(9.50, zs(9.5)) - 0.03, sg * 0.17, capz(9.5))]
        K.rail(A, ft, 0.60, s, r=0.018, rp=0.014, posts=[1, 2, 3, 4, 5, 6, 7], mid=(0.52,), br=0.16, lean=lambda i, sg=sg: (0.05 * max(0, i - 3) / 5, 0.05 * sg * (1 if i < 7 else 0.3), 0))
        # the low rail along the after bulwark's top between the jigging places, and the mounting plates for the jigging machines
        K.rail(A, [(x, sg * cap_y(x), capz(x)) for x in ((2.62, 2.90, 3.18) if sg < 0 else (2.62, 2.96, 3.30))], 0.26, s, r=0.015, rp=0.012, br=0.08)
        for x in (0.30, 3.30 if sg < 0 else 1.46, 5.42, 7.72, 8.86): F.cleat(A, (xof(x, zs(x)), sg * (cap_y(x) - 0.002), capz(x)), (0, 0, 1), (0.1, sg * (cap_y(x + 0.05) - cap_y(x - 0.05)), zs(x + 0.05) - zs(x - 0.05)), 0.21, C['alu'])
        # the way up from the working deck to the raised one: two moulded steps against the bulkhead on each side of the house
        for k, (xa, zz) in enumerate(((XS - 0.46, 0.29), (XS - 0.23, 0.58))): rbox(A, xa, XS + 0.004, sg * (1.02 + 0.006 * k), sg * (1.352 - 0.006 * k), ZD + (0.004 if k == 0 else 0.20), ZD + zz, C['inner'], 0.016); rbox(A, xa + 0.03, xa + 0.205, sg * 1.055, sg * 1.315, ZD + zz - 0.004, ZD + zz + 0.006, C['mat'], 0.004)
        rbox(A, 0.62, 3.95, sg * 1.265, sg * 1.300, ZD + 0.004, ZD + 0.028, C['alu'], 0.004)                                                    # the lashing rail with its eyes
        for x in (0.90, 1.55, 2.20, 2.85, 3.50): F.atorus(A, (x, sg * 1.282, ZD + 0.044), (0, 1, 0), 0.022, 0.006, lambda a: s, seg=14, rseg=6)
        for x in (5.18, 5.66): sweep(A, bend([(x, sg * (WY + 0.002), W + 1.52), (x, sg * (WY + 0.055), W + 1.52)], 0.02), 0.010, s, 8)
        sweep(A, [(5.10, sg * (WY + 0.055), W + 1.52), (7.00, sg * (WY + 0.055), W + 1.52)], 0.014, s, 10); sweep(A, [(6.90, sg * (WY + 0.002), W + 1.52), (6.90, sg * (WY + 0.055), W + 1.52)], 0.010, s, 8)
    for sd, x in JIG:
        g = -sd; y = g * cap_y(x); rbox(A, x - 0.12, x + 0.12, y - 0.055, y + 0.055, capz(x) - 0.004, capz(x) + 0.014, C['alu'], 0.005)
        for a in (-0.09, 0.09):
            for b in (-0.035, 0.035): lathe(A, (x + a, y + b, capz(x) + 0.013), (0, 0, 1), [(0, 0.010), (0.007, 0.010), (0.009, 0.005)], s, 6)
        lathe(A, (x, y, capz(x) + 0.013), (0, 0, 1), [(0, 0.032), (0.05, 0.032), (0.05, 0.026), (0.01, 0.026)], s, 16)                              # (the pedestal's socket)
    K.rail(A, [(0.055, y, zs(0) + 0.006) for y in (0.84, 0.30, -0.30, -0.84, -1.18)], 0.26, s, r=0.016, rp=0.013, br=0.08)
    # the hold's hatch in its coaming, the rubber mats round it
    K.hatch(A, *HOLD, deck_z, 0.20, C['cap'], C['alu'], s, C['black'], fine=True)
    for x0, x1, y0, y1 in ((0.24, 1.42, -1.18, -0.42), (0.24, 1.42, -0.36, 0.36), (0.24, 1.42, 0.42, 1.18), (1.50, 3.02, 0.67, 1.20), (1.50, 3.02, -1.20, -0.67), (3.08, 4.34, 0.42, 1.20), (3.08, 4.34, -0.36, 0.36), (3.08, 4.34, -1.20, -0.42)):
        K.panel(A, x0, x1, y0, y1, deck_z, 0.012, C['mat'], r=0.04, step=0.20, edge=C['rubber'])
    # the foredeck: non-slip fields that follow the toe rail, the cabin's skylight, a vent, the winch and the roller, a bitt
    fy = lambda x: min(ybw(x), ysh(x) - CAP) - 0.09; zn = lambda x, y: deck_z(x, y) + 0.008
    for sg in (1, -1):
        X8 = [7.74 + 0.1 * k for k in range(13)]
        for xa, xb in zip(X8, X8[1:]):
            for ta, tb in ((0, 0.5), (0.5, 1.0)): q = [(x, lerp(0.34, max(0.36, fy(x)), t)) for x, t in ((xa, ta), (xb, ta), (xb, tb), (xa, tb))]; A.poly([(x, sg * y, zn(x, y)) for x, y in q], C['nonslip'], (0, 0, 1))
        for xa, xb in zip([5.0 + 0.2 * k for k in range(11)], [5.2 + 0.2 * k for k in range(11)]): A.poly([(x, sg * y, zn(x, y)) for x, y in ((xa, WY + 0.09), (xb, WY + 0.09), (xb, fy(xb) + 0.03), (xa, fy(xa) + 0.03))], C['nonslip'], (0, 0, 1))
        F.mushroom_vent(A, (7.96, sg * 0.78, deck_z(7.96, 0.78) - 0.004), s, r=0.045, h=0.07)
    zz = deck_z(8.0) + 0.03; rbox(A, 7.72, 8.24, -0.26, 0.26, zz - 0.045, zz + 0.012, C['alu'], 0.012); F.hatch_lid(A, 7.75, 8.21, -0.23, 0.23, zz + 0.026, C['glass'], s, t=0.016)
    wx = 8.62; g = K.windlass(A, wx, deck_z(wx) - 0.004, C); zc = capz(XF); xe = xof(XF, zs(XF)); F.bow_roller(A, (xe - 0.40, 0, zc + 0.002), (xe + 0.17, 0, zc + 0.05), s, C['rubber'], R=0.042, W=0.12, deck=lambda x: zc, x_end=xe - 0.01); K.chain(A, [g, (xe - 0.38, -0.03, zc + 0.075), (xe + 0.13, 0, zc + 0.10)], s)
    # the boat's own gutting table over the starboard rail abaft the tub, the fuel filler, the deck lights' post; crates and rope
    K.tabletop(A, *GUT, -ysh(GUT[0]) - 0.05, -0.98, ZG, capz, lambda x, y: deck_z(x, y) + 0.010, cap_y, C)
    fz = deck_z(0.5, 0.0); lathe(A, (FIL, 1.20, deck_z(FIL, 1.2) - 0.002), (0, 0, 1), [(0, 0.052), (0.006, 0.052), (0.008, 0.040), (0.004, 0.036), (0.012, 0.030), (0.012, 0.0)], [s, s, s, C['dark'], C['chrome']], 20)
    K.crate(A, (4.63, 0.72, ZD + 0.03), 0.60, 0.40, 0.21, C['crate'], ang=math.pi / 2, m_in=C['crate']); K.crate(A, (4.63, 0.715, ZD + 0.233), 0.60, 0.40, 0.21, C['orange'], ang=math.pi / 2 + 0.03, m_in=C['orange'])
    K.coil(A, (3.98, 1.02, deck_z(3.98, 1.0) + 0.012), 0.14, 0.011, 5, C['rope'], tail=(3.72, 1.16, ZD + 0.03)); K.coil(A, (8.20, -0.62, deck_z(8.2, 0.62) + 0.010), 0.13, 0.010, 4, C['rope2'], tail=(8.62, -0.70, deck_z(8.6, 0.7) + 0.02))
    for x, sg in ((3.98, 1),): K.fender(A, (x, sg * 1.235, capz(x) + 0.10), 0.46, 0.078, C['orange'], C['black'], C['rope2'], hang=0.05); sweep(A, [(x, sg * 1.235, capz(x) + 0.095), (x, sg * (cap_y(x) - 0.03), capz(x) + 0.012)], 0.006, C['rope2'], 6)
    for sg in (1, -1): sweep(A, bend([(0.24, sg * 1.18, ZD + 0.004), (0.24, sg * 1.18, ZD + 0.34), (0.34, sg * 1.18, ZD + 0.34), (0.34, sg * 1.18, ZD + 0.25)], 0.045), 0.018, s, 10); K.foot(A, (0.24, sg * 1.18, ZD + 0.018), 0.04, s)
    # the transom: the exhaust with its flap, two lifting eyes, the hinged bathing steps' brackets are the ladder's own
    for y in (-0.72,): lathe(A, (0.004, y, W + 0.16), (-1, 0, 0), [(0, 0.085), (0.012, 0.085), (0.016, 0.066), (0.07, 0.064), (0.07, 0.054), (0.01, 0.052), (0.01, 0.0)], [s, s, s, s, C['dark'], C['black']], 24)
    for sg in (1, -1): lathe(A, (0.002, sg * 1.26, W + 0.80), (-1, 0, 0), [(0, 0.036), (0.008, 0.036), (0.012, 0.016)], s, 14); F.atorus(A, (-0.030, sg * 1.26, W + 0.80), (0, 1, 0), 0.028, 0.008, lambda a: s, seg=16, rseg=6)
    # the boarding ladder folded up on the transom to port (a man in the water reaches its lowest rung and pulls it down)
    for y in (0.90, 1.18):
        sweep(A, bend([(0.004, y, W + 0.66), (-0.07, y, W + 0.66), (-0.07, y, W + 0.02)], 0.03), 0.013, s, 10); sweep(A, [(0.004, y, W + 0.12), (-0.07, y, W + 0.12)], 0.010, s, 8); K.foot(A, (0.0, y, W + 0.66), 0.030, s, (-1, 0, 0))
        sweep(A, bend([(-0.10, y + (0.02 if y < 1 else -0.02), W + 0.05), (-0.10, y + (0.02 if y < 1 else -0.02), W + 0.62)], 0.02), 0.011, s, 8)
    for z in (0.08, 0.30, 0.52): rbox(A, -0.088, -0.052, 0.90, 1.18, W + z - 0.010, W + z + 0.010, C['alu'], 0.004)
    for z in (0.20, 0.42): rbox(A, -0.117, -0.083, 0.92, 1.16, W + z - 0.010, W + z + 0.010, C['alu'], 0.004)

# ---------- under water: the skeg, the shaft in its bracket, the propeller, the rudder, two trim tabs, the anodes ----------
PROP = (0.86, 0.0, 0.26); PR = 0.26
def under(A, fine=True):
    s = lambda q: C['steel']; bot = lambda x, y: lerp(zk(x), chine(x), abs(y) / YC(x)) - 0.02
    F.loft(A, [[(x, y * 0.045, 0.24) for x, y in ((2.05, 0), (2.4, 1), (5.2, 1), (5.75, 0), (5.2, -1), (2.4, -1))], [(x, y * 0.06, zk(x) + 0.03) for x, y in ((1.95, 0), (2.4, 1), (5.6, 1), (6.4, 0), (5.6, -1), (2.4, -1))]], lambda i: C['af'], cap0=True, cap1=False)
    px, py, pz = PROP; sl = (zk(3.0) + 0.10 - pz) / (3.6 - px); acyl(A, (px + 0.05, 0, pz + 0.05 * sl), (2.9, 0, pz + (2.9 - px) * sl), 0.021, s, seg=10)
    for sg in (1, -1): obox(A, (V((px + 0.24, sg * 0.0, pz + 0.24 * sl)) + V((px + 0.24, sg * 0.16, zk(px) + 0.0))) / 2, (V((px + 0.24, sg * 0.16, zk(px) + 0.03)) - V((px + 0.24, 0, pz + 0.24 * sl))) / 2, V((0.05, 0, 0)), V((0, 0.008, 0)), C['prop'])
    acyl(A, (px + 0.12, 0, pz + 0.12 * sl), (px + 0.34, 0, pz + 0.34 * sl), 0.042, lambda q: C['prop'], seg=12); F.propeller(A, PROP, (1, 0, sl), PR, C['prop'], n=4, hub=0.20, pitch=1.05, skew=0.25, cpp=False, fine=fine)
    F.foil_rudder(A, (0.46, 0.0), 0.04, 1.0, 0.36, C['af'], thick=0.12, top=lambda x: zk(max(x, 0.0)) - 0.02, n=10 if fine else 5, rows=5 if fine else 2); acyl(A, (0.41, 0, 0.12), (0.41, 0, zk(0.4) + 0.06), 0.024, s, seg=10)
    if not fine: return
    for sg in (1, -1):
        obox(A, (-0.14, sg * 0.58, bot(0, 0.58) + 0.015), V((0.15, 0, 0.012)), V((0, 0.22, 0.22 * (chine(0) - zk(0)) / YC(0) * sg)), V((0, 0, 0.005)), C['steel']); acyl(A, (-0.004, sg * 0.58, bot(0, 0.58) + 0.24), (-0.16, sg * 0.58, bot(0, 0.58) + 0.03), 0.014, s, seg=8)
        F.anode(A, (0.004, sg * 0.20, W - 0.30), (-1, 0, 0), (0, 1, 0), C['anode'], L=0.18, w=0.06, t=0.025, m_strap=C['steel'])
    acyl(A, (3.9, 0.42, bot(3.9, 0.42) - 0.03), (3.9, 0.42, bot(3.9, 0.42) + 0.05), 0.05, lambda q: C['dark'], seg=14)

def build(fine=True):
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); K.paint_lines(M, [Z_AF, Z_BT, Z_LN], [C['af'], C['boot'], C['line'], C['hull']]); h = M.done(30)
    if fine: K.cut_holes(h, cutters())
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A, G)
    crown = house(A, G, fine); arch(A, crown, fine)
    if fine: G.poly([p + V((0, 0.003, 0)) for p in PANE], C['glass'], (0, 1, 0))
    deck_fittings(A, fine); under(U, fine); out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    return [o for o in out if o], [g]


def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (6.0, 7.4); NAMEZ = (W + 0.44, W + 0.74)
def names(G):
    out = []; a, b = NAMEX
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(x, sg * (side_y(x, z) + 0.014), z) for x in xs] for z in NAMEZ])
    out.append([[G(-0.014, 0.75 - 1.5 * k / 12, z) for k in range(13)] for z in (W + 0.42, W + 0.72)]); return out
TUB = (2.72, -0.95); HP, FOV = -0.34, 62
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px, py = POLE; zw = ZD + 0.02
    kit = {'raft': [G(5.86, 0.0, ZR + 0.055) + [r(q)]], 'buoys': [G(WX0 - 0.03, 0.40, Z0 + 0.62) + [0.0], G(0.03, 0.40, zs(0) + 0.16) + [0.0]], 'radar': G(RXY[0], 0, ZWG + 0.082), 'garn': {'at': G(0.85, 0.0, zw), 'ry': 0.0}, 'stamps': {'at': G(0.43, 1.03, zw), 'ry': r(q)}, 'cargo': [G(1.05, 0.0, zw) + [0.0]]}
    return {'bower': {'kind': 'plog', 'kg': 14, 'fair': G(xof(XF, zs(XF)) + 0.17, 0, capz(XF) + 0.10), 'gypsy': G(8.67, -0.157, deck_z(8.62) + 0.21), 'side': 0, 'deck': False},
            'eye': G(SKIP[0], SKIP[1], Z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(HX - 0.05, -0.92, zw) + [1.57], G(1.50, -0.72, zw) + [1.57], G(3.30, 0.60, zw) + [3.14]],
            'lights': [[G(*WHITE), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + 0.012, YA + 0.07, LAMP[1]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + 0.012, -(YA + 0.07), LAMP[1]), [0.1, 1, 0.35], 'stbd'], [G(px - 0.095, py, zs(0) + 1.158), [1, 0.95, 0.85], 'stern'], [G(WX0 - AFT_O - 0.05, 0.0, H.zr - 0.09), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, WY - sum(DU) / 2, Z0), 'w': r(DU[1] - DU[0]), 'h': DZ, 'in': G(WX0 + 0.55, WY - sum(DU) / 2, Z0), 'to': 'helm', 'hinge': 'stbd'}], 'stairs': [{'from': G(WX0 - 0.62, WY - sum(DU) / 2, zw), 'to': G(WX0 + 0.40, WY - sum(DU) / 2, Z0)}],
            'names': names(G), 'nameHouse': nameplaces.name_house('juksebat'), 'work': {'table': G(sum(GUT) / 2, -1.22, zw), 'tub': G(TUB[0], TUB[1], zw), 's': 0.9, 'own': True, 'top': r(ZG - WLE), 'gut': G(1.50, -0.72, zw) + [1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'hatchSize': [r(HOLD[3] - HOLD[2]), r(HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, deck_z(HC) + 0.245), 'bunk': G(8.1, 0.4, W + 0.55),
            'deck': {'y': r(zw - WLE), 'z': r(-(HC - XM))}, 'gw': r(zs(HC) - WLE), 'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.4, 'rl': 1.4, 'open': False, 'hand': False,
            'pole': G(px - 0.09, py, zs(0) + 1.10), 'hauler': G(HX, -(cap_y(HX) - 0.02), zs(HX) + 0.42), 'filler': G(FIL, 1.18, deck_z(FIL, 1.2) + 0.05), 'kit': kit}

def outline(x): return [p[:2] for p in section(x)] + [(0.0, zs(x))]
def check():
    out = []; v, am, lcb = K.displacement(outline, XA, XF, WLE)
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje mot %.1f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, DISP, am, lcb), abs(v - DISP) / DISP < 0.05))
    out.append(('lengde %.2f m mot %.1f' % (XF - XA, L), abs(XF - XA - L) / L < 0.01)); b = 2 * max(ykn(x) + 0.040 for x in (5, 5.5, 6)); out.append(('bredde %.2f m med fenderlista mot %.1f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.05))
    out.append(('dypgang %.2f m til propellens underkant mot %.1f; V-bunnen %.0f grader midtskips' % (W - (PROP[2] - PR), DRAFT, math.degrees(math.atan2(chine(4.5) - zk(4.5), YC(4.5)))), abs(W - PROP[2] + PR - DRAFT) < 0.03))
    out.append(('propellen %.3f m klar av bunnen' % (zk(PROP[0]) - PROP[2] - PR), zk(PROP[0]) - PROP[2] - PR >= 0.03)); out.append(('arbeidsdekket %.2f m over vannet, skansekledningen %.2f høy der; fribord ved baugen %.2f' % (ZD - W, zs(2) - ZD, zs(XF) - W), ZD - W > 0.35 and 0.5 < zs(2) - ZD < 0.8))
    out.append(('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.8)); ey = Z0 + 1.65; out.append(('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.05))
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); out.append(('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)); out.append(('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55))
    out.append(('fri høyde under takets akterkant over arbeidsdekket %.2f m' % (H.zr - 0.03 - ZD), H.zr - 0.03 - ZD >= 1.85)); t = ey - (zs(XF) + 0.05); d = (ey - W) / t * (XF - SKIP[0]) - (XF - SKIP[0]); out.append(('over baugen ser han vannet fra %.0f m foran den' % d, d < 12)); u = SKIP[1] + YF; w = panes()[2][0]; out.append(('skipperen bak styrbord frontrute (%.2f mot %.2f-%.2f)' % (u, w[1], w[2]), w[1] + 0.12 < u < w[2] - 0.12))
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
    export_boat(build, to_game, to_game_n, OUT, 'juksebat.glb', os.path.join(ROOT, 'src', 'data', 'boat-juksebat.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-juksebat-side.b64'), 4.8, 2.5, 11.0), dry='dry' in sys.argv,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o)))

if __name__ == '__main__': main()
