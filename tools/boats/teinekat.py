"""The pot catamaran (teinekatamaran, steg 272, 22.12.2026; docs/planer/nye-bater.md, docs/skipsmodeller/teinekat-grunnlag.md): a 9.2 m
moulded workboat with two hulls under one broad foredeck, a wide flat working deck low over the water, a white wheelhouse forward and two
115 hp outboards on a platform aft. Drawn for the shellfish fisheries: room for two stacks of conical pots abreast on a 3.4 m wide deck,
three catch tubs, the hauler's place at the starboard rail under the roof's after edge, a gate in the after bulwark to shoot the pots
through, and one man to work her. Jonas 22.12.2026: «vi kan sannsynligvis lage båter som er mer spisset inn mot spesifike arter».

Second version, the same day. Of the first Jonas said «jeg synes båtene du har laget ser ganske dårlige ut», and he was right: 31 000
triangles, two bare bows with a gap between them, one flat orange side, a black band for windows. This one is drawn after what the
photographs of a working 10 m potting catamaran show (the grunnlag, kap. 1): the bows hang under one straight nose, the stems are hollow
with a forefoot, a deep white bulwark stands on a black fender over the coloured side, and the panes are single, round-cornered, in rubber.

The hull is ONE surface (hullkit.shell and nose()): the tunnel's roof, both sides of both hulls, the platform, the bulwarks, the decks.
Nothing that can be bought is modelled in, only its place: no hauler, no pots, no tubs, no radar, no raft, no ring buoys. The plotter
and the VHF are standard (VESSELS.teinekat.std) and part of her.

    python3.11 tools/boats/teinekat.py [fast] [dry] | check      (as plast31.py)

Frame: x forward from the motors' notch less 0.8 m (the transom's top at x = 0.80), y to port, z up from the keels' underside."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
import potplaces, nameplaces
import hullkit as K
from havkit import calm_shade
from hullkit import rr, circle, lerp, rbox, sweep, lathe, bend

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 9.2; BEAM = 3.6; DRAFT = 0.5; DISP = 4.2                    # VESSELS.teinekat
WL = 0.50; XA = 0.80; XF = 9.11; XM = 4.60; HB = BEAM / 2       # the drawn waterline; the transom, the nose's corners; the game's middle
WLE = WL                                                        # the empty boat's waterline (check(): 4.2 t)
ZP = 0.96                                                       # the platform the outboards clamp on
ZD, ZFD = 1.05, 1.66                                            # the working deck, the raised foredeck
XR0, XR1 = 1.20, 1.36                                           # the after bulwark leans forward from the platform to its cap
XD0, XD1, XFD = 1.44, 7.30, 8.98                                # the working deck's ends, the foredeck's fore end
CAP = 0.09
Z_AF = WL + 0.05; Z_BT = WL + 0.13; Z_LN = WL + 0.175           # the antifouling's edge, the boot top's, the accent line's

# ---------- the lines ----------
SHEER = K.smooth([(XR1, 1.60), (3.4, 1.61), (5.4, 1.67), (7.0, 1.79), (8.2, 1.91), (XF, 2.00)])
ysh = K.smooth([(XA, 1.755), (5.2, 1.755), (6.6, 1.735), (7.6, 1.670), (8.4, 1.535), (XF, 1.285)])         # the sheer's half-breadth (the fender 3.5 cm outside it)
zc = K.smooth([(XA, 0.34), (4.6, 0.36), (6.2, 0.43), (7.2, 0.57), (8.0, 0.79), (8.6, 1.06), (9.0, 1.335), (XF, 1.455)])  # both chines, sweeping up to the nose's corners
zk = K.smooth([(XA, 0.02), (1.6, 0.0), (8.1, 0.0), (8.7, 0.03), (XF, 0.12)])                                # the keels
zt = K.smooth([(XA, 0.82), (5.4, 0.83), (7.0, 0.92), (8.0, 1.10), (8.7, 1.29), (XF, 1.455)])                # the tunnel's roof (1.44 put the nose's under edge on a design's line, glbm.test.mjs)
STEM = K.smooth([(-0.02, -0.80), (0.05, -0.44), (0.13, -0.27), (0.23, -0.20), (0.36, -0.22), (0.52, -0.31), (0.70, -0.385), (0.90, -0.40), (1.15, -0.33), (1.42, -0.20), (1.70, -0.08), (2.00, 0.0)])
AO_, AI_, WK = 0.435, 0.405, 0.030                              # the outer and the inner chine from the keel, the keel's half-breadth
XB0 = 5.0
def full(p): t = max(0.0, min(1.0, (p - XB0) / (XF - XB0))); return (1 - t ** 2.2) ** 0.92
def wk(p): u = max(0.0, (p - (XF - 0.10)) / 0.10); return WK * math.sqrt(max(0.0, 1 - u * u))
def bw(p): return max(0.0, (p - 6.9) / (XF - 6.9)) ** 2
def xof(p, z): return p + STEM(z) * bw(p)                       # the stems' profile, hollow over a forefoot, carried back into the hulls
def y0(p, z=0.5): return 1.20 + 0.085 * bw(p) * max(0.0, (z - 0.1) / 1.9)
def zs(p): return ZP if p <= XR0 else ZP + (SHEER(XR1) - ZP) * (p - XR0) / (XR1 - XR0) if p < XR1 else SHEER(p)
BAND, FEN, RAIL = 0.29, 0.07, 0.045                             # the white bulwark's height, the fender under it, the spray rail's breadth
def hh(p): return max(0.0, min(1.0, (zs(p) - ZP) / 0.5)) if p < XR1 else 1.0
def side_y(p, z):
    """the topside's half-breadth from the spray rail up to the sheer: full amidships, hollow forward"""
    a, s = zc(p) + 0.04, zs(p); u = max(0.0, min(1.0, (z - a) / max(1e-6, s - a))); e = lerp(0.75, 1.35, K.ss(6.4, 8.8, p)); yc = y0(p, a) + wk(p) + AO_ * full(p) + 0.004; return yc + (ysh(p) - yc) * u ** e
def outer(p, fine=True):
    """from the keel out to the sheer, [(y, z, kind, standing out)]"""
    c, s, k, g, w = zc(p), zs(p), zk(p), full(p), wk(p); h = hh(p); z = lambda d: max(c + 0.041, s - d * h); r = RAIL * min(1.0, 3 * g)
    P = [(y0(p, k) + w, k, 'b', 0)]; n = 12 if fine else 2
    for i in range(1, n + 1):
        t = i / n; zz = lerp(k, c, t) - 0.022 * g * math.sin(math.pi * t); P.append((y0(p, zz) + w + (AO_ * g - 0.004) * t, zz, 'b', 0))
    ye = y0(p, c) + w + AO_ * g
    if fine: P += [(ye + r, c - 0.004, 't', 0), (ye + r, c + 0.010, 't', 0)]
    P.append((side_y(p, c + 0.04), c + 0.04, 't', 0)); m = 7 if fine else 2; zf = z(BAND + FEN)
    for i in range(1, m + 1): zz = lerp(c + 0.04, zf, i / m); P.append((side_y(p, zz), zz, 't', 0))
    P[-1] = (P[-1][0], P[-1][1], 'r', 0)
    F_ = [(FEN - 0.008, 0.020), (FEN - 0.022, 0.034), (0.022, 0.034), (0.008, 0.020)] if fine else [(FEN * 0.5, 0.034)]
    for d, o in F_: zz = z(BAND + d); P.append((side_y(p, zz) + o * h, zz, 'r', o * h))
    q = (0.0, 0.10, 0.20, 0.272) if fine else (0.0,)
    for d in q: zz = z(BAND - d); P.append((side_y(p, zz), zz, 'e', 0))
    P.append((ysh(p) - 0.004, s - 0.006 * h, 'e', 0)); return P
RF = 0.12
def inner_side(p, fine=True):
    """from the tunnel's roof on the centre line, round its corner, down the inner side and to the keel"""
    z, c, g, w, k = zt(p), zc(p), full(p), wk(p), zk(p); rf = RF * min(1.0, max(0.0, (XF - p) / 1.1)); yt = y0(p, z) - w - (AI_ + 0.075) * g; yc = y0(p, c) - w - AI_ * g; r = RAIL * 0.8 * min(1.0, 3 * g)
    P = [(yt * q, z, 't') for q in ((0.0, 0.25, 0.5, 0.75) if fine else (0.0,))] + [(yt - rf, z, 't')]
    for a in ((22, 45, 68) if fine else ()): P.append((yt - rf + rf * math.sin(math.radians(a)), z - rf + rf * math.cos(math.radians(a)), 't'))
    zu = max(c + 0.035, z - rf); n = 4 if fine else 1
    for i in range(n + 1): t = i / n; P.append((lerp(yt, yc, t), lerp(zu, c + 0.03, t), 't'))
    if fine: P += [(yc - r, c + 0.008, 't'), (yc - r, c - 0.004, 't')]
    n = 11 if fine else 2
    for i in range(n + 1): t = i / n; zz = lerp(c, k, t) - 0.022 * g * math.sin(math.pi * t); P.append((y0(p, zz) - w - (AI_ * g - 0.004) * (1 - t), zz, 'b'))
    return P
def section(p, fine=True): return [q[:3] for q in inner_side(p, fine)] + [q[:3] for q in outer(p, fine)]
def z_deck(x): return ZP if x < XR1 else ZD if x < XD1 else ZFD
def camber(x, y): return 0.02 * (1 - min(1.0, (y / 1.7) ** 2))
def deck_z(x, y=0.0): return z_deck(x) + camber(x, y)
def foot_y(p, zd): return side_y(p, zd) - 0.075
def flat(p): y, s = ysh(p), zs(p); c = min(CAP, y * 0.7); return [(y - 0.004, s - 0.006 * hh(p)), (y - 0.016, s + 0.006), (y - c, s + 0.006), (y * 0.66, s + 0.006), (y * 0.33, s + 0.006), (0.0, s + 0.006)]
def deckp(zd):
    def f(p):
        y, s = ysh(p), zs(p); b = foot_y(p, zd); yi = y - CAP; q = [(y - 0.004, s - 0.006), (y - 0.016, s + 0.006), (yi + 0.012, s + 0.006), (yi, s - 0.004), (yi - 0.002, s - 0.045), (yi + 0.022, s - 0.052)]
        q += [(lerp(yi + 0.022, b, t), lerp(s - 0.052, zd + 0.05, t)) for t in (0.5, 1.0)] + [(b - 0.014, zd + 0.016 + camber(p, b)), (b - 0.05, zd + camber(p, b))]
        return q + [((b - 0.05) * t, zd + camber(p, (b - 0.05) * t)) for t in (0.86, 0.70, 0.54, 0.38, 0.20, 0.0)]
    return f

C = {}
def colours():
    """a slate grey-blue side between an orange line at the water and a black fender, a white bulwark and house, a slate visor, light grey
    decks (paint zones: 1 the hull, 2 the line and the visor, 3 the bulwark and the house, 4 the decks)"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.10, 0.12, 0.15), 0.15); w('boot', (0.035, 0.04, 0.05), 0.5); w('line', (0.93, 0.36, 0.05), 0.55, 2); w('hull', (0.22, 0.30, 0.37), 0.6, 1); w('band', (0.92, 0.93, 0.92), 0.55, 3)
    w('house', (0.93, 0.94, 0.93), 0.55, 3); w('visor', (0.22, 0.30, 0.37), 0.6, 2); w('roof', (0.86, 0.88, 0.88), 0.4, 3); w('inner', (0.80, 0.82, 0.82), 0.35); w('mast', (0.93, 0.94, 0.93), 0.55, 3)
    w('deck', (0.60, 0.63, 0.64), 0.25, 4); w('nonslip', (0.40, 0.43, 0.45), 0.08, 4); w('mat', (0.085, 0.09, 0.095), 0.10); w('tread', (0.66, 0.68, 0.70), 0.45, 0, 0.5); w('lin', (0.86, 0.87, 0.86), 0.3)
    w('steel', (0.78, 0.80, 0.82), 0.85, 0, 0.85); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('alu', (0.70, 0.72, 0.74), 0.6, 0, 0.7)
    w('dark', (0.12, 0.13, 0.14), 0.25); w('black', (0.04, 0.04, 0.05), 0.4); w('rubber', (0.045, 0.045, 0.05), 0.25); w('gasket', (0.03, 0.03, 0.035), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5)
    w('cush', (0.12, 0.13, 0.15), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('board', (0.88, 0.89, 0.88), 0.35); w('plot', (0.10, 0.36, 0.42), 0.8, emit=0.25)
    w('prop', (0.62, 0.64, 0.66), 0.8, 0, 0.8); w('anode', (0.55, 0.56, 0.55), 0.2); w('cowl', (0.075, 0.08, 0.09), 0.8); w('cband', (0.58, 0.60, 0.62), 0.6); w('leg', (0.10, 0.105, 0.115), 0.5)
    w('hose', (0.08, 0.28, 0.42), 0.4); w('rope', (0.16, 0.42, 0.38), 0.12); w('rope2', (0.72, 0.66, 0.50), 0.10); w('orange', (0.93, 0.36, 0.05), 0.4); w('crate', (0.10, 0.30, 0.52), 0.4); w('tag', (0.93, 0.80, 0.12), 0.4)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95); C['leaf'] = C['house']

OUTL = [(2.05, -1, 0.92, 0.10), (2.22, -1, 0.92, 0.18), (5.62, 1, 0.98, 0.22), (5.80, 1, 0.98, 0.10)]      # the pumps' and the drains' outlets (x, side, height, the stain's strength)
FREE = [(1.72, 0.40), (3.20, 0.40), (4.74, 0.40)]               # the freeing ports at the deck (from, length)
ZFR, HFR = ZD + 0.085, 0.125
wear = K.wear_of(WL, z_deck, lambda x: Z_BT, marks=OUTL, rust=[a + l / 2 for a, l in FREE], work=[(4.5, -1.0, 0.7), (3.4, -0.9, 0.6), (4.9, 0.1, 0.6), (2.0, 0.0, 0.6)])

def stations(fine):
    sp = [XA, XR0, XR1, XD0, XD1, XFD, XF]
    if not fine: return sorted(sp + [3.2, 5.0, 6.2, 7.9, 8.6, 9.08])
    xs = [XA + 0.08 * i for i in range(1, 80)] + [7.2 + 0.06 * i for i in range(30)]; sp += [XR0 + 0.04, XR0 + 0.09, 9.02, 9.055, 9.085, 9.108, 9.124, 9.134]
    return sorted({round(x, 5) for x in [x for x in xs if x < 8.95 and (x < 7.2 or round((x - 7.2) / 0.06, 6) % 1 < 1e-3) and all(abs(x - s) > 0.024 for s in sp)] + sp})

MATS = {'t': 'hull', 'b': 'hull', 'r': 'rubber', 'e': 'band'}; KIND = {'r': 3, 'e': 2}
def hull_shell(M, fine=True):
    mats = {k: C[v] for k, v in MATS.items()}; cap = [C['band']] * 3; ins = cap + [C['band']] * 2 + [C['inner']] * 4
    zones = [(XA, XR0, flat, cap[:2] + [C['tread']] * 3), (XR0, XR1, flat, cap[:2] + [C['band']] * 3), (XR1, XD0, flat, cap[:2] + [C['band']] * 3, C['inner']),
             (XD0, XD1, deckp(ZD), ins + [C['deck']] * 6, C['inner']), (XD1, XFD, deckp(ZFD), ins + [C['deck']] * 6, C['inner']), (XFD, XF, flat, [C['band']] * 5)]
    K.shell(M, stations(fine), lambda p: section(p, fine), zones, xof, mats, KIND); nose(M, mats, fine)
BULGE = 0.05
def nose(M, mats, fine):
    """the front: one face between the two stems from the tunnel's roof to the sheer, bowed a little, the fender and the bulwark carried round"""
    O = outer(XF, fine); j0 = max(j for j, q in enumerate(O) if q[1] <= zc(XF) + 1e-6); R = O[j0:]; f_ = [1.0, 0.975, 0.92, 0.80, 0.62, 0.42, 0.21, 0.0] if fine else [1.0, 0.5, 0.0]; f_ = f_ + [-f for f in reversed(f_[:-1])]
    def pt(q, f): y, z, _, o = q; return (xof(XF, z) + BULGE * (1 - f * f) + (o * min(1.0, (1 - abs(f)) / 0.02) if abs(f) < 1 else 0.0), (y - o) * f if abs(f) < 1 else y * f, z)
    for a, b in zip(R, R[1:]):
        for f, g in zip(f_, f_[1:]): M.f([pt(a, f), pt(a, g), pt(b, g), pt(b, f)], mats[a[2]], (1, 0, 0), KIND.get(a[2], 1))
    z0 = zc(XF); s = zs(XF); yb, ytp = R[0][0], R[-1][0]
    for f, g in zip(f_, f_[1:]):
        a, b = pt(R[0], f), pt(R[0], g); M.f([a, b, (xof(XF, z0), b[1], z0), (xof(XF, z0), a[1], z0)], C['hull'], (0, 0, -1), 1)
        a, b = pt(R[-1], f), pt(R[-1], g); e = lambda p: (max(XF, p[0] - 0.014), p[1], s + 0.006); c, d = e(a), e(b); M.f([a, b, d, c], C['band'], (0.6, 0, 1), 2); M.f([c, d, (XF, d[1], s + 0.006), (XF, c[1], s + 0.006)], C['band'], (0, 0, 1), 2)

GATE = 0.46                                                     # the gate's half-breadth
def cutters():
    out = []
    for sg in (1, -1):
        for x0, l in FREE: xc = x0 + l / 2; y = (side_y(xc, ZFR) + foot_y(xc, ZD)) / 2; out.append(((xc, sg * y, ZFR), (1, 0, 0), (0, 0, 1), rr(0, 0, l, HFR, 0.045, 5), 0.13))
    for x, sg, z, _ in OUTL: out.append(((x, sg * side_y(x, z), z), (1, 0, 0), (0, 0, 1), circle(0.020, 14), 0.04))
    out.append((((XR0 + XD0) / 2, 0, ZD + 0.45), (0, 1, 0), (0, 0, 1), rr(0, 0, 2 * GATE, 0.84, 0.005, 1), 0.30))
    return out

def linings(A):
    for sg in (1, -1):
        for x0, l in FREE:                                       # through the bulwark, a stainless flange outside with its two bars
            xc = x0 + l / 2; P2 = rr(xc, ZFR, l, HFR, 0.045, 5); ring = [V((p, sg * (side_y(p, q) + 0.001), q)) for p, q in P2]; K.tube(A, ring, (0, -sg, 0), side_y(xc, ZFR) - foot_y(xc, ZD) + 0.004, C['inner'])
            sweep(A, [(p, sg * (side_y(p, q) + 0.002), q) for p, q in rr(xc, ZFR, l + 0.03, HFR + 0.03, 0.055, 5)], 0.014, C['steel'], closed=True, prof=[(-0.015, -0.002), (-0.012, 0.005), (0.012, 0.005), (0.015, -0.002)], up=(0, sg, 0))
            for dx in (-0.08, 0.08): sweep(A, [(xc + dx, sg * (side_y(xc, ZFR) - 0.012), ZFR - 0.068), (xc + dx, sg * (side_y(xc, ZFR) - 0.012), ZFR + 0.068)], 0.007, C['steel'], 8)
    for x, sg, z, _ in OUTL:
        ring = [(x + p, sg * (side_y(x + p, z + q) + 0.001), z + q) for p, q in circle(0.020, 14)]; K.tube(A, ring, (0, -sg, 0), 0.04, C['dark'], C['black'])
        F.atorus(A, (x, sg * (side_y(x, z) + 0.004), z), (0, sg, 0), 0.026, 0.008, lambda a: C['steel'], seg=18, rseg=6)
    # the gate: the cut's two sides and its sill, the channels, the board that drops in them (the boat's name is on it), its two hand holes
    zx = lambda z: XR0 + (XR1 - XR0) * (z - ZP) / (SHEER(XR1) - ZP); z0 = ZD + 0.03; zt_ = SHEER(XR1) + 0.006
    for sg in (1, -1):
        A.poly([(zx(z0), sg * GATE, z0), (XR1, sg * GATE, zt_), (XD0, sg * GATE, zt_), (XD0, sg * GATE, z0)], C['band'], (0, -sg, 0))
        rbox(A, XD0 - 0.052, XD0 - 0.004, sg * (GATE - 0.022), sg * (GATE + 0.004), z0, zt_ + 0.012, C['steel'], 0.004)
    A.poly([(zx(z0), GATE, z0), (XD0, GATE, z0), (XD0, -GATE, z0), (zx(z0), -GATE, z0)], C['steel'], (0, 0, 1))
    rbox(A, XBD, XBD + 0.024, -(GATE - 0.012), GATE - 0.012, z0 + 0.004, ZBD, C['band'], 0.006); rbox(A, XBD - 0.006, XBD + 0.030, -(GATE - 0.03), GATE - 0.03, ZBD - 0.012, ZBD + 0.016, C['steel'], 0.006)
    for y in (-0.36, 0.36): sweep(A, bend([(XBD + 0.026, y - 0.06, ZBD - 0.05), (XBD + 0.055, y - 0.06, ZBD - 0.05), (XBD + 0.055, y + 0.06, ZBD - 0.05), (XBD + 0.026, y + 0.06, ZBD - 0.05)], 0.02, 3), 0.007, C['steel'], 8)
XBD = XD0 - 0.040; ZBD = ZD + 0.46


# ---------- the wheelhouse forward: 2.1 m of it, white, its front raked back over the foredeck, the door aft to starboard of the seat ----------
WX0, WX1, WY = 5.45, 7.55, 1.06; RAKE = 0.40; YF, XCN = 0.66, 0.36
PLAN = [(WX0, -WY), (WX1 - XCN, -WY), (WX1, -YF), (WX1, YF), (WX1 - XCN, WY), (WX0, WY)]
Z0 = ZD + 0.022; ZKN = Z0 + 0.98
H = K.House(PLAN, Z0, ZD - 0.02, Z0 + 1.05, Z0 + 1.80, Z0 + 2.02, lean=lambda x, z: -RAKE * max(0.0, z - ZKN) / 1.04 * max(0.0, min(1.0, (x - 6.25) / (WX1 - XCN - 6.25))))
DU = (1.17, 1.83); DZ = 1.86                                    # the door along the after wall from port (its middle at y = WY - 1.50)
OVER, BRIM_H, AFT_O = 0.17, 0.17, 0.66
def panes():
    ls = H.len(0); lf = H.len(1); a, b = H.zs, H.zh
    side = [('win', 0.15, 0.80, a, b, 0.085), ('win', 0.93, ls - 0.13, a, b, 0.085)]; rev = [('win', ls - w[2], ls - w[1], *w[3:]) for w in reversed(side)]
    cor = [('win', 0.075, lf - 0.075, a, b, 0.075)]; m = H.len(2) / 2
    return [side, cor, [('win', 0.06, m - 0.045, a, b, 0.085), ('win', m + 0.045, 2 * m - 0.06, a, b, 0.085)], cor, rev, [('win', 0.20, 0.98, a, b - 0.02, 0.085), ('door', DU[0], DU[1], ZD + 0.001, ZD + DZ)]]
EXTRA = []
SKIP = (6.28, 0.32); WHEEL_Y = 0.32; XCON = 6.76
SCR = [(-0.14, 0.12, 0.12, 0.92), (0.44, 0.70, 0.12, 0.92)]
def house(A, G, fine=True):
    s = C['steel']; K.windows(A, G, H, panes(), C['house'], C['lin'], C['gasket'], C['glass'], fine, zk=ZKN)
    K.panel(A, WX0 + 0.08, WX1 - 0.40, -(WY - 0.09), WY - 0.09, lambda x, y: Z0, 0.004, C['nonslip'], r=0.02, step=0.4)
    if fine: K.door(A, G, H, 5, DU[0], DU[1], ZD + 0.001, ZD + DZ, C, handle=-1)
    else: K.door_leaf(A, G, H, 5, DU[0], DU[1], ZD + 0.001, ZD + DZ, C, fine=False)
    top = [(p[0] + H.lean(p[0], H.zr) - (AFT_O if p[0] < WX0 + 0.01 else 0), p[1]) for p in PLAN]
    crown = K.mould_roof(A, top, H.zr, BRIM_H, 0.05, C['visor'], C['roof'], C['lin'], over=OVER, r=[0.16, 0.30, 0.30, 0.30, 0.30, 0.16], fine=fine)
    pt, n = K.helm(A, Z0, XCON, -0.30, 0.86, WHEEL_Y, C, fine, EXTRA, xw=WX1 - 0.065, scr=SCR)
    if not fine: return crown
    for ya, yb, ta, tb in SCR:                                   # the plotter's and the sounder's pictures
        q = [pt(ta, ya), pt(ta, yb), pt(tb, yb), pt(tb, ya)]; c = sum(q, V()) / 4; A.poly([c + (p - c) * 0.80 + n * 0.0152 for p in q], C['plot'], n)
    F.helm_seat(A, (5.88, SKIP[1], Z0), (1, 0, 0), 0.76, C['steel'], C['cush'])
    for sg in (1, -1): K.obb(A, (5.92, SKIP[1] + sg * 0.27, Z0 + 0.97), (0.15, 0, 0), (0, 0.03, 0), (0, 0, 0.02), C['cush'], 0.008); sweep(A, [(5.80, SKIP[1] + sg * 0.27, Z0 + 0.96), (5.78, SKIP[1] + sg * 0.20, Z0 + 0.78)], 0.012, s, 8)
    # the panel under the roof forward: the VHF with its microphone, two motor gauges, a row of switches
    rbox(A, 6.56, 6.74, -0.10, 0.74, H.zr - 0.17, H.zr - 0.02, C['lin'], 0.012); vc = V((6.552, 0.52, H.zr - 0.095)); K.obb(A, vc, (0.02, 0, 0), (0, 0.10, 0), (0, 0, 0.045), C['dark'], 0.006); A.poly([vc + V((-0.0205, a, b)) for a, b in ((-0.07, -0.02), (0.03, -0.02), (0.03, 0.03), (-0.07, 0.03))], C['plot'], (-1, 0, 0))
    K.obb(A, vc + V((-0.03, 0.16, -0.02)), (0.018, 0, 0), (0, 0.022, 0), (0, 0, 0.038), C['black'], 0.006); sweep(A, [vc + V((-0.03, 0.16, -0.06)), vc + V((-0.04, 0.12, -0.16)), vc + V((-0.03, 0.05, -0.13)), vc + V((-0.01, 0.02, -0.045))], 0.005, C['black'], 6)
    for y in (0.08, 0.22): lathe(A, (6.560, y, H.zr - 0.095), (-1, 0, 0), [(0, 0.052), (0.012, 0.052), (0.016, 0.046), (0.010, 0.044), (0.010, 0.0)], [C['chrome']] * 3 + [C['screen']], 18)
    for k in range(4): K.obb(A, (6.555, -0.05 - 0.0 + 0.0 * k, H.zr - 0.14 + 0.028 * k), (0.008, 0, 0), (0, 0.016, 0), (0, 0, 0.008), C['switch'], 0.003)
    rbox(A, 5.60, 5.98, WY - 0.42, WY - 0.09, Z0 + 0.004, Z0 + 0.62, C['lin'], 0.015)
    # the wipers: the motor's cap over the pane, the arm and its blade parked upright at the pane's side
    for w, u in ((2, 0.36), (2, 2 * YF - 0.36), (1, 0.30), (3, H.len(1) - 0.30)):
        q = lambda a, z, o: H.P(w, a, z, -o); n2 = H.nrm(w); lathe(A, q(u, H.zh + 0.085, -0.002), n2, [(0, 0.030), (0.018, 0.028), (0.030, 0.016)], C['gasket'], 14); a0, a1 = q(u, H.zh + 0.085, 0.026), q(u + 0.13, H.zh - 0.30, 0.020); sweep(A, [a0, a1], 0.007, C['gasket'], 6); K.obb(A, (a1 + q(u + 0.13, H.zh - 0.30, 0.012)) / 2, (q(u + 0.13, H.zh - 0.08, 0.012) - q(u + 0.13, H.zh - 0.52, 0.012)) / 2, (q(u + 0.14, H.zh - 0.3, 0.0) - q(u + 0.13, H.zh - 0.3, 0.0)), n2 * 0.010, C['rubber'], 0.003)
    # the grab rails along the sides under the panes, the brackets under the canopy, the sliding pane's bar on each side
    for sg in (1, -1):
        y = sg * (WY + 0.062); z = H.zs - 0.13; xs = (5.62, 6.30, 6.98); sweep(A, bend([(xs[0], sg * (WY - 0.002), z), (xs[0], y, z), (xs[2], y, z), (xs[2], sg * (WY - 0.002), z)], 0.05), 0.015, s, 10); sweep(A, [(xs[1], sg * (WY - 0.002), z), (xs[1], y, z)], 0.010, s, 8)
        for x in xs: lathe(A, (x, sg * (WY - 0.001), z), (0, sg, 0), [(0, 0.030), (0.006, 0.030), (0.010, 0.018)], s, 12)
        yb = sg * (WY - 0.13); zu = H.zr - 0.036; F.prism_side(A, [(WX0 + 0.004, zu), (WX0 + 0.004, zu - 0.40), (WX0 - 0.05, zu - 0.36), (WX0 - 0.42, zu - 0.045), (WX0 - 0.46, zu)], yb - 0.014, yb + 0.014, C['house'])
        u = 0.93 + 0.36; i = 0 if sg < 0 else 4; u = u if sg < 0 else H.len(0) - u; p, q = H.P(i, u, H.zs + 0.01, 0.004), H.P(i, u, H.zh - 0.01, 0.004); K.obb(A, (p + q) / 2, (q - p) / 2, (0.014, 0, 0), (0, 0.010, 0), C['gasket'], 0.003)
    # the after wall: the switch box, a loudspeaker, the boat hook and the brush in their clips along the port side of the canopy
    lathe(A, (WX0 - 0.004, 0.94, H.zr - 0.17), (-1, 0, 0), [(0, 0.05), (0.05, 0.05), (0.055, 0.044), (0.04, 0.02)], C['black'], 16)
    # the second station outside by the hauler, as the potting boats have it: a box on the after wall to starboard of the door with the two
    # motors' levers, the small steering wheel's knob, a repeater and the stop
    ys_, zs_ = -0.925, Z0 + 0.98; F.prism_side(A, [(WX0 + 0.004, zs_ - 0.16), (WX0 + 0.004, zs_ + 0.17), (WX0 - 0.07, zs_ + 0.17), (WX0 - 0.17, zs_ + 0.03), (WX0 - 0.17, zs_ - 0.10), (WX0 - 0.10, zs_ - 0.16)], ys_ - 0.115, ys_ + 0.115, C['house'])
    nn = V((-0.14, 0, 0.10)).normalized(); tt = V((0.10, 0, 0.14)).normalized(); cc = V((WX0 - 0.12, ys_, zs_ + 0.10)) + nn * 0.002; K.obb(A, cc + V((0, 0.045, 0)) + tt * 0.01, (0, 0.055, 0), tt * 0.045, nn * 0.006, C['bezel'], 0.003); q = cc + V((0, 0.045, 0)) + tt * 0.01 + nn * 0.0065; A.poly([q + V((0, a, 0)) + tt * b for a, b in ((-0.046, -0.036), (0.046, -0.036), (0.046, 0.036), (-0.046, 0.036))], C['plot'], nn)
    lathe(A, cc + V((0, -0.065, 0)) + tt * 0.025, nn, [(0, 0.018), (0.010, 0.018), (0.014, 0.024), (0.026, 0.024), (0.030, 0.016)], [C['tag'], C['tag'], C['lampR'], C['lampR']], 14)
    for dy in (-0.045, 0.045): lathe(A, (WX0 - 0.17, ys_ + dy, zs_ - 0.03), (-1, 0, 0), [(-0.002, 0.030), (0.010, 0.030), (0.016, 0.020), (0.030, 0.018)], C['dark'], 14); sweep(A, [(WX0 - 0.192, ys_ + dy, zs_ - 0.03), (WX0 - 0.215, ys_ + dy, zs_ + 0.09)], 0.007, s, 8); lathe(A, (WX0 - 0.213, ys_ + dy, zs_ + 0.08), (-0.18, 0, 1), [(0, 0.008), (0.010, 0.016), (0.030, 0.016), (0.040, 0.008)], C['black'], 12)
    K.louvre(A, (WX0, -0.94, Z0 + 0.32), (-1, 0, 0), (0, 1, 0), 0.17, 0.20, C['lin'], C['dark'])
    for sg in (1, -1): K.louvre(A, (5.80, sg * WY, Z0 + 0.36), (0, sg, 0), (1, 0, 0), 0.30, 0.18, C['lin'], C['dark'])
    lathe(A, (6.30, WY - 0.001, Z0 + 0.40), (0, 1, 0), [(0, 0.055), (0.010, 0.055), (0.016, 0.045), (0.030, 0.045), (0.034, 0.038)], [C['dark'], C['dark'], C['hose'], C['hose']], 18)   # the shore power inlet
    return crown


# ---------- the arch on the roof with the moulded mast: the radar's shelf, the antennas, the horns and the all-round white ----------
AX = 6.02; RXY = (AX + 0.40, 0.0); ZARCH = H.zr + BRIM_H + 0.50
WHITE = (AX - 0.13, 0.0, ZARCH + 1.12); LAMP = (6.62, H.zr - 0.115)
def arch(A, crown, fine=True):
    s = C['steel']; m = C['mast']; zr = lambda y: crown(AX, y) - 0.012
    path = [(AX, 0.80, zr(0.80)), (AX, 0.66, ZARCH - 0.06), (AX, -0.66, ZARCH - 0.06), (AX, -0.80, zr(0.80))]
    sweep(A, bend(path, 0.24, 7 if fine else 2), 0.05, m, prof=rr(0, 0, 0.12, 0.26, 0.035, 3 if fine else 1), up=(1, 0, 0))
    R = [(0.0, 0.30, 0.26), (0.06, 0.24, 0.25), (0.30, 0.19, 0.23), (0.62, 0.15, 0.19), (0.90, 0.11, 0.14), (0.93, 0.09, 0.12)]
    F.loft(A, [K.ring_box((AX - 0.02 - 0.12 * z, 0, ZARCH - 0.02 + z), w, d, 0.035, 4 if fine else 1, lean=0.0) for z, w, d in (R if fine else R[::5])], lambda i: m, cap0=False, cap1=True)
    rbox(A, AX + 0.08, RXY[0] + 0.27, -0.28, 0.28, ZARCH + 0.005, ZARCH + 0.045, m, 0.012)                                            # the radar's shelf forward of the mast
    acyl(A, (WHITE[0], 0, ZARCH + 0.90), (WHITE[0], 0, WHITE[2] - 0.06), 0.020, lambda q: s, seg=12 if fine else 5); F.allround_lantern(A, (WHITE[0], 0, WHITE[2]), C['lampW'], C['gasket'], R=0.04, H=0.08)
    for sg, l in ((1, C['lampR']), (-1, C['lampG'])):
        rbox(A, LAMP[0] - 0.09, LAMP[0] + 0.09, sg * (WY - 0.002), sg * (WY + 0.012), LAMP[1] - 0.06, LAMP[1] + 0.055, C['gasket'], 0.004); F.side_lantern(A, (LAMP[0] + 0.012, sg * (WY + 0.042), LAMP[1]), (1, 0, 0), (0, sg, 0), l, C['gasket'], C['black'], R=0.03, H=0.05)
    if not fine: return
    for sg in (1, -1):
        rbox(A, AX - 0.17, AX + 0.17, sg * 0.72, sg * 0.88, crown(AX, 0.80) - 0.02, crown(AX, 0.80) + 0.010, m, 0.006)              # the arch's feet, bolted
        for x in (-0.14, 0.14):
            for y in (0.735, 0.865): lathe(A, (AX + x, sg * y, crown(AX, 0.80) + 0.009), (0, 0, 1), [(0, 0.010), (0.007, 0.010), (0.009, 0.005)], s, 6)
        F.prism_side(A, [(AX + 0.07, ZARCH + 0.006), (AX + 0.40, ZARCH + 0.006), (AX + 0.07, ZARCH - 0.17)], sg * 0.16 - 0.010, sg * 0.16 + 0.010, m)  # the shelf's knees
        rbox(A, AX - 0.20, AX + 0.02, sg * 0.06, sg * 0.44, ZARCH + 0.50, ZARCH + 0.532, m, 0.010)                                     # the yard with its antennas
    F.whip(A, (AX - 0.08, 0.40, ZARCH + 0.532), 1.75, C['board'], r0=0.013, r1=0.005, m_joint=s, m_foot=s); F.whip(A, (AX - 0.08, -0.40, ZARCH + 0.532), 1.15, C['board'], r0=0.011, r1=0.005, m_joint=s, m_foot=s)
    F.gps(A, (AX - 0.12, 0.24, ZARCH + 0.532), C['board'], r=0.055, h=0.06, m_post=s); F.gps(A, (AX - 0.12, -0.24, ZARCH + 0.532), C['board'], r=0.045, h=0.10, m_post=s)
    for y, l in ((0.60, 0.30), (0.50, 0.23)): lathe(A, (AX + 0.10, y, ZARCH + 0.045), (1, 0, 0), [(0, 0.022), (0.05, 0.022), (0.055, 0.012), (l * 0.7, 0.017), (l * 0.92, 0.036), (l, 0.052), (l - 0.006, 0.046), (l * 0.8, 0.012)], s, 16)   # the twin horns
    lathe(A, (AX + 0.05, -0.56, ZARCH + 0.004), (0, 0, 1), [(0, 0.05), (0.03, 0.05), (0.035, 0.042), (0.07, 0.040), (0.10, 0.026), (0.11, 0.0)], [C['dark'], C['dark']] + [C['lens']] * 3, 16)                      # the camera's dome
    F.searchlight(A, (6.78, 0.0, crown(6.7, 0.0) - 0.006), (1, 0, -0.05), 0.085, C['dark'], C['lens'], s)
    # the hand rails along the roof, the lights over the working deck and the foredeck
    for sg in (1, -1):
        K.rail(A, [(x, sg * 0.90, crown(x, 0.90) - 0.002) for x in (5.02, 5.42, 5.74)], 0.09, s, r=0.013, rp=0.010, br=0.05, base=0.024)
        for y, aft in ((0.34, 1), (0.82, 1)):
            c = V((WX0 - AFT_O - 0.02, sg * y, H.zr - 0.085)); K.obb(A, c, (0.028, 0, 0), (0, 0.075, 0), (0, 0, 0.036), C['dark'], 0.008); A.poly([c + V((-0.0285, a, b)) for a, b in ((-0.062, -0.026), (0.062, -0.026), (0.062, 0.026), (-0.062, 0.026))], C['lens'], (-1, 0, -0.3)); sweep(A, [c + V((0.0, 0, 0.03)), (c.x + 0.01, c.y, H.zr - 0.03)], 0.012, s, 8)
        c = V((6.98, sg * 0.42, crown(6.98, 0.42) + 0.075)); K.obb(A, c, (0.035, 0, 0), (0, 0.085, 0), (0, 0, 0.038), C['dark'], 0.008); A.poly([c + V((0.0355, a, b)) for a, b in ((-0.072, -0.027), (0.072, -0.027), (0.072, 0.027), (-0.072, 0.027))], C['lens'], (1, 0, -0.2)); sweep(A, [(c.x, c.y, c.z - 0.03), (c.x, c.y, crown(6.98, 0.42) - 0.004)], 0.012, s, 8)


# ---------- on deck ----------
POLE = (1.40, 1.02)                                             # the flag staff on the after bulwark's cap to port (x, y)
FIL = (2.55, 1.0)
GUT = (2.85, 3.42); ZG = ZD + 0.90                              # the boat's own sorting table over the starboard rail aft of the hauler
def cap_y(x): return ysh(x) - CAP * 0.52
def cap_z(x): return zs(x) + 0.006
def bolt(A, c, n, r=0.008): lathe(A, c, n, [(-0.002, r), (0.005, r), (0.007, r * 0.6)], C['steel'], 6)
def deck_fittings(A, fine=True):
    s = C['steel']; sf = lambda q: C['steel']
    # the flag staff with the stern light on its head
    px, py = POLE; zp = cap_z(px); acyl(A, (px, py, zp - 0.004), (px, py, zp + 0.12), 0.024, sf, seg=12 if fine else 5); acyl(A, (px, py, zp + 0.02), (px - 0.10, py, zp + 1.10), 0.014, lambda q: C['alu'], seg=10 if fine else 4); F.stern_lantern(A, (px - 0.105, py, zp + 1.15), (-1, 0, 0), C['lampW'], C['gasket'])
    if not fine: return
    # the rail round the foredeck, carried over the nose and open over the roller, a lower rail half way
    xs = [7.05, 7.62, 8.18, 8.68, 9.04]; Hh = 0.52
    for sg in (1, -1):
        ft = [(x, sg * cap_y(x), cap_z(x)) for x in xs[:-1]] + [(XF - 0.03, sg * (ysh(XF) - 0.10), cap_z(XF)), (XF + 0.012, sg * 0.70, cap_z(XF)), (XF + 0.03, sg * 0.30, cap_z(XF))]
        K.rail(A, ft, Hh, s, r=0.018, rp=0.014, posts=[1, 2, 3, 4, 5], mid=(0.52,), br=0.14, lean=lambda i, sg=sg: (0.0, 0.02 * sg, 0) if i < 4 else (0.03, 0, 0))
        # the rail on the port bulwark aft of the house, and a short one to starboard aft of the table: the hauler's side is open between
        a, b = ((1.75, 4.95) if sg > 0 else (1.72, 2.62)); n = 5 if sg > 0 else 3; K.rail(A, [(lerp(a, b, k / (n - 1)), sg * cap_y(lerp(a, b, k / (n - 1))), cap_z(lerp(a, b, k / (n - 1)))) for k in range(n)], 0.34, s, br=0.10)
        for x in (1.56, 5.18, 7.34, 8.44): F.cleat(A, (x, sg * (cap_y(x) - 0.004), cap_z(x)), (0, 0, 1), (0.1, sg * (cap_y(x + 0.05) - cap_y(x - 0.05)), 0), 0.23, C['alu'])
        # the guards that keep the lines off the motors, over the platform's outer corners
        yb = 1.20; P = [(XA + 0.06, sg * (yb - 0.42), ZP + 0.004), (XA - 0.02, sg * (yb - 0.42), ZP + 0.62), (XA - 0.02, sg * (yb + 0.42), ZP + 0.62), (XA + 0.06, sg * (yb + 0.42), ZP + 0.004)]
        sweep(A, bend(P, 0.12, 6), 0.019, s, 10); 
        for q in (P[0], P[3]): lathe(A, (q[0], q[1], ZP + 0.004), (0, 0, 1), [(0, 0.045), (0.008, 0.045), (0.012, 0.024)], s, 14)
        sweep(A, [(XA + 0.015, sg * (yb - 0.42), ZP + 0.34), (XR0 + 0.09, sg * (yb - 0.42), ZP + 0.36)], 0.014, s, 8); sweep(A, [(XA + 0.015, sg * (yb + 0.42), ZP + 0.34), (XR0 + 0.09, sg * (yb + 0.42), ZP + 0.36)], 0.014, s, 8)
        # the lashing rail along the deck with its eyes, the pipe rail on the bulwark's inside
        rbox(A, 1.70, 5.06, sg * 1.565, sg * 1.605, ZD + 0.004, ZD + 0.030, C['alu'], 0.005)
        for x in (1.90, 2.52, 3.14, 3.76, 4.38, 5.00): F.atorus(A, (x, sg * 1.585, ZD + 0.046), (0, 1, 0), 0.023, 0.006, lambda a: s, seg=14, rseg=6)
        # the steps up from the side decks to the foredeck, their treads in rubber; the lifting eyes on the platform
        for k, (xa, zz) in enumerate(((XD1 - 0.50, 0.21), (XD1 - 0.25, 0.42))): rbox(A, xa, XD1 + 0.01, sg * 1.13, sg * 1.545, ZD + 0.004, ZD + zz, C['inner'], 0.018); rbox(A, xa + 0.03, xa + 0.225, sg * 1.17, sg * 1.50, ZD + zz - 0.004, ZD + zz + 0.006, C['mat'], 0.004)
        F.atorus(A, (XR0 - 0.10, sg * 1.68, ZP + 0.03), (0, 1, 0), 0.032, 0.009, lambda a: s, seg=16, rseg=6); lathe(A, (XR0 - 0.10, sg * 1.68, ZP + 0.002), (0, 0, 1), [(0, 0.036), (0.008, 0.036), (0.012, 0.016)], s, 14)
    # the platform between the motors: tread plate; the bathing ladder folded on it
    F.tread_plate(A, XA + 0.04, XR0 - 0.02, -0.70, 0.70, ZP + 0.006, C['tread'], pitch=0.058, L=0.030, w=0.009)
    # the working deck: rubber mats with a clear strip between, two flush hatches to the hulls, the foredeck's non-slip panels and hatches
    zf = lambda x, y: deck_z(x, y)
    for x0, x1 in ((1.62, 2.86), (2.94, 4.18), (4.26, 5.36)):
        for y0_, y1_ in ((-1.50, -0.52), (-0.46, 0.46), (0.52, 1.50)): K.panel(A, x0, x1, y0_, y1_, zf, 0.012, C['mat'], r=0.04, step=0.20, edge=C['rubber'])
    for sg in (1, -1):
        K.panel(A, 5.50, 6.74, sg * 1.30 - 0.17, sg * 1.30 + 0.17, zf, 0.010, C['nonslip'], r=0.04)
        fy = lambda x: foot_y(x, ZFD) - 0.10; X8 = [7.66 + 0.1 * k for k in range(12)]; zn = lambda x, y: deck_z(x, y) + 0.008
        for xa, xb in zip(X8, X8[1:]):
            for ta, tb in ((0, 0.33), (0.33, 0.67), (0.67, 1.0)): q = [(x, lerp(0.30, fy(x), t)) for x, t in ((xa, ta), (xb, ta), (xb, tb), (xa, tb))]; A.poly([(x, sg * y, zn(x, y)) for x, y in q], C['nonslip'], (0, 0, 1))
        edge = [(X8[0], 0.30), (X8[-1], 0.30), (X8[-1], fy(X8[-1]))] + [(x, fy(x)) for x in reversed(X8[:-1])]
        for (xa, ya_), (xb, yb_) in zip(edge, edge[1:] + edge[:1]): A.poly([(xa, sg * ya_, zn(xa, ya_)), (xb, sg * yb_, zn(xb, yb_)), (xb, sg * yb_, zn(xb, yb_) - 0.014), (xa, sg * ya_, zn(xa, ya_) - 0.014)], C['nonslip'], ((xa + xb) / 2 - 8.2, sg * ((ya_ + yb_) / 2 - 0.75), 0))
        x0, x1, ya, yb = 7.86, 8.36, sg * 0.80 - 0.24, sg * 0.80 + 0.24; zz = ZFD + 0.022; rbox(A, x0 - 0.035, x1 + 0.035, ya - 0.035, yb + 0.035, zz - 0.02, zz + 0.020, C['alu'], 0.008); F.hatch_lid(A, x0, x1, ya, yb, zz + 0.030, C['house'], s, t=0.012)
        for y in (ya + 0.10, yb - 0.10): K.obb(A, (x0 + 0.015, y, zz + 0.036), (0.030, 0, 0), (0, 0.012, 0), (0, 0, 0.007), s, 0.003)
    for sg in (1, -1):
        zz = lambda x: zs(x) - BAND - FEN / 2; at = lambda x: V((xof(x, zz(x)), sg * side_y(x, zz(x)), zz(x))); c0 = V((xof(XF, zz(XF)), sg * side_y(XF, zz(XF)), zz(XF))); d = (at(9.03) - at(8.78)).normalized(); a0 = math.atan2(abs(d.y), d.x); T = []
        for x in (8.78, 8.795, 8.92, 9.03): T.append((at(x), a0))
        for k in range(7): T.append((c0, lerp(math.pi / 2 - a0, 0.0, k / 6)))
        T = [(q, math.pi / 2 - a0 if i < 4 else th) for i, (q, th) in enumerate(T)]                                     # th: the outward normal's angle from ahead towards the side
        for f in (0.92, 0.80, 0.70, 0.688): T.append((V((c0.x + BULGE * (1 - f * f), c0.y * f, c0.z)), 0.0))
        rings = [[q + V((math.cos(th), sg * math.sin(th), 0)) * o + V((0, 0, h)) for h, o in ([(-0.050, -0.02), (-0.046, 0.034), (-0.030, 0.048), (0.030, 0.048), (0.046, 0.034), (0.050, -0.02)] if 0 < i < len(T) - 1 else [(-0.040, -0.02), (-0.038, 0.026), (-0.028, 0.034), (0.028, 0.034), (0.038, 0.026), (0.040, -0.02)])] for i, (q, th) in enumerate(T)]
        F.loft(A, rings, lambda i: C['rubber'], cap0=True, cap1=True)
    # the bow roller, the anchor winch with its chain, the bitts abaft it
    zc_ = cap_z(XF); F.bow_roller(A, (XF - 0.34, 0, zc_ + 0.002), (XF + 0.10, 0, zc_ + 0.045), s, C['rubber'], R=0.045, W=0.13, deck=lambda x: zc_, x_end=XF + BULGE - 0.01)
    wx = 8.52; zd = ZFD + 0.02; rbox(A, wx - 0.17, wx + 0.17, -0.15, 0.15, zd - 0.01, zd + 0.045, C['alu'], 0.012); rbox(A, wx - 0.11, wx + 0.11, -0.10, 0.10, zd + 0.04, zd + 0.24, C['house'], 0.030)
    lathe(A, (wx, 0.10, zd + 0.15), (0, 1, 0), [(0, 0.05), (0.02, 0.05), (0.025, 0.085), (0.045, 0.085), (0.055, 0.050), (0.10, 0.045), (0.13, 0.075), (0.145, 0.075)], s, 18); lathe(A, (wx, -0.10, zd + 0.15), (0, -1, 0), [(0, 0.05), (0.02, 0.05), (0.025, 0.09), (0.040, 0.09), (0.048, 0.062), (0.066, 0.062), (0.074, 0.09), (0.089, 0.09), (0.095, 0.03)], s, 18)
    ch = [V((wx + 0.05, -0.157, zd + 0.215)), V((XF - 0.34, -0.03, zc_ + 0.075)), V((XF + 0.06, 0.0, zc_ + 0.092))]; tot = (ch[1] - ch[0]).length + (ch[2] - ch[1]).length; nl = int(tot / 0.034)
    for k in range(nl):
        d = tot * (k + 0.5) / nl; l0 = (ch[1] - ch[0]).length; a, b, e = (ch[0], ch[1], d) if d < l0 else (ch[1], ch[2], d - l0); t = (b - a).normalized(); c = a + t * e - V((0, 0, 0.02 * math.sin(math.pi * d / tot))); sd = t.cross(V((0, 0, 1))).normalized(); ud = sd.cross(t); w_ = sd if k % 2 else ud
        sweep(A, [c + t * (0.023 * math.cos(a_)) + w_ * (0.013 * math.sin(a_)) for a_ in [2 * math.pi * i / 8 for i in range(8)]], 0.0045, s, 5, closed=True)
    F.bitts(A, 7.78, 0.0, ZFD + 0.018, s, h=0.24, r=0.036, gap=0.22, along=(0, 1))
    # the sorting table over the starboard rail: a stainless tray with its lip, the drain at its outer edge, bearers, two braced legs, a shelf
    x0, x1 = GUT; yo, yi = -(ysh(x0) + 0.045), -1.11; rbox(A, x0, x1, yo, yi, ZG - 0.022, ZG, s, 0.006)
    for a, b, c, d in ((x0, x1, yi - 0.012, yi), (x0, x0 + 0.012, yo + 0.10, yi), (x1 - 0.012, x1, yo + 0.10, yi)): rbox(A, a, b, c, d, ZG - 0.02, ZG + 0.055, s, 0.004)
    sweep(A, [(x0, yi - 0.006, ZG + 0.056), (x1, yi - 0.006, ZG + 0.056)], 0.010, s, 8)
    for x in (x0 + 0.08, x1 - 0.08):
        g = -cap_y(x); rbox(A, x - 0.018, x + 0.018, yo + 0.06, yi - 0.02, ZG - 0.055, ZG - 0.020, s, 0.004); lathe(A, (x, g, cap_z(x) - 0.002), (0, 0, 1), [(0, 0.038), (0.007, 0.038), (0.011, 0.019)], s, 14); sweep(A, [(x, g, cap_z(x)), (x, g, ZG - 0.05)], 0.017, s, 10)
        zz = deck_z(x, 1.1) + 0.012; sweep(A, [(x, yi - 0.06, zz), (x, yi - 0.06, ZG - 0.05)], 0.017, s, 10); lathe(A, (x, yi - 0.06, zz - 0.002), (0, 0, 1), [(0, 0.040), (0.007, 0.040), (0.011, 0.019)], s, 14)
    sweep(A, [(x0 + 0.08, yi - 0.06, ZD + 0.34), (x1 - 0.08, yi - 0.06, ZD + 0.34)], 0.012, s, 8)
    for k in range(6): xx = x0 + 0.13 + 0.076 * k; K.obb(A, (xx, yo + 0.20, ZG + 0.003), (0.022, 0, 0), (0, 0.05, 0), (0, 0, 0.0035), C['dark'], 0.002)     # (the drain's slots)
    # the hose on its hanger on the after wall's port side, the bait crates against the house, the rope coils, a bucket
    hx, hy, hz = WX0 - 0.03, 0.885, Z0 + 0.60; rbox(A, WX0 - 0.10, WX0 + 0.004, hy - 0.035, hy + 0.035, hz + 0.13, hz + 0.165, s, 0.005)
    for k in range(5): R_ = 0.155 - 0.004 * k; sweep(A, [(hx - 0.012 - 0.030 * (k % 3) - 0.004 * k, hy + R_ * math.sin(a) * 0.80, hz + R_ * math.cos(a) * 1.15) for a in [2 * math.pi * i / 26 for i in range(26)]], 0.013, C['hose'], 8, closed=True)
    K.crate(A, (5.02, 1.39, deck_z(5.02, 1.39) + 0.012), 0.60, 0.40, 0.21, C['crate'], ang=0.0, m_in=C['crate']); K.crate(A, (5.02, 1.385, deck_z(5.02, 1.39) + 0.215), 0.60, 0.40, 0.21, C['orange'], ang=0.03, m_in=C['orange'])
    K.coil(A, (4.42, 1.36, deck_z(4.42, 1.36) + 0.012), 0.14, 0.011, 5, C['rope'], tail=(4.22, 1.55, ZD + 0.03)); K.coil(A, (7.95, 0.02, ZFD + 0.022), 0.13, 0.010, 4, C['rope2'], tail=(7.78, 0.11, ZFD + 0.05))
    # the fenders on the port rail, the fillers and the vents
    for x in (3.05, 4.55): y = cap_y(x); K.fender(A, (x, 1.555, cap_z(x) + 0.16), 0.50, 0.082, C['orange'], C['black'], C['rope2'], hang=0.05); sweep(A, [(x, 1.555, cap_z(x) + 0.155), (x + 0.01, y - 0.02, cap_z(x) + 0.335), (x + 0.02, y + 0.018, cap_z(x) + 0.345), (x + 0.025, y - 0.01, cap_z(x) + 0.30), (x + 0.02, 1.565, cap_z(x) + 0.15)], 0.0065, C['rope2'], 6)
    # the stainless wear plate where the pots come in over the starboard rail: down the bulwark's outside, over the cap, its bolts
    X_ = [4.14 + 0.10 * k for k in range(11)]
    prof_ = lambda x: [(side_y(x, zs(x) - d) + 0.003, zs(x) - d) for d in (0.284, 0.19, 0.10, 0.014)] + [(ysh(x) - 0.012, zs(x) + 0.0095), (ysh(x) - CAP + 0.010, zs(x) + 0.0095), (ysh(x) - CAP - 0.003, zs(x) - 0.004), (ysh(x) - CAP - 0.005, zs(x) - 0.046)]
    for xa, xb in zip(X_, X_[1:]):
        pa, pb = prof_(xa), prof_(xb)
        for (y1, z1), (y2, z2), (y3, z3), (y4, z4) in zip(pa, pa[1:], pb[1:], pb): A.poly([(xa, -y1, z1), (xa, -y2, z2), (xb, -y3, z3), (xb, -y4, z4)], s, (0, -(z2 - z1) if abs(z2 - z1) > abs(y2 - y1) and z2 > z1 else (z1 - z2) if z2 < z1 and abs(z2 - z1) > abs(y2 - y1) else 0, 1 if abs(y2 - y1) >= abs(z2 - z1) else 0))
    for x in X_[::2]:
        for d in (0.255, 0.045): bolt(A, (x if 0 < X_.index(x) < 10 else x + (0.025 if x == X_[0] else -0.025), -(side_y(x, zs(x) - d) + 0.003), zs(x) - d), (0, -1, 0.05), 0.007)
    fx = FIL[0]
    for sg, y in ((1, 1.50), (-1, 1.50)): lathe(A, (fx, sg * y, deck_z(fx, y) + 0.010), (0, 0, 1), [(0, 0.052), (0.006, 0.052), (0.008, 0.040), (0.004, 0.036), (0.012, 0.030), (0.012, 0.0)], [s, s, s, C['dark'], C['chrome']], 20)
    for sg in (1, -1): sweep(A, bend([(5.42, sg * 1.50, ZD + 0.004), (5.42, sg * 1.50, ZD + 0.40), (5.52, sg * 1.50, ZD + 0.40), (5.52, sg * 1.50, ZD + 0.30)], 0.05), 0.020, s, 10); lathe(A, (5.42, sg * 1.50, ZD + 0.004), (0, 0, 1), [(0, 0.045), (0.008, 0.045), (0.012, 0.022)], s, 14)

def motors(A, U, fine=True):
    M = {k: C[k] for k in ('cowl', 'leg', 'steel', 'chrome', 'dark', 'rubber', 'anode', 'prop')}; M['band'] = C['cband']
    for sg in (1, -1):
        if not fine:                                             # far off: the cowl, its band and the leg down to the propeller, 100 triangles
            y = sg * 1.20; rg = lambda x0, x1, w, z: [((x0 + x1) / 2 + a, y + b, z) for a, b in rr(0, 0, x1 - x0, w, 0.12 * min(1, w / 0.4), 1)]
            F.loft(A, [rg(-0.05, 0.35, 0.22, 0.72), rg(-0.20, 0.56, 0.47, 1.06), rg(-0.21, 0.58, 0.50, 1.07)], lambda i: C['leg'], cap0=True, cap1=False); F.loft(A, [rg(-0.215, 0.585, 0.51, 1.06), rg(-0.215, 0.585, 0.51, 1.14)], lambda i: C['cband'], cap0=False, cap1=False)
            F.loft(A, [rg(-0.21, 0.57, 0.49, 1.14), rg(-0.21, 0.52, 0.46, 1.45), rg(-0.10, 0.34, 0.26, 1.67)], lambda i: C['cowl'], cap0=False, cap1=True); rbox(A, 0.02, 0.24, y - 0.05, y + 0.05, -0.34, 0.74, C['leg'], 0.0); rbox(A, 0.50, 0.86, y - 0.12, y + 0.12, 0.74, 1.05, C['dark'], 0.0); continue
        F.outboard(A, A, (XA, sg * 1.20, ZP), 115, M, shaft=0.86, fine=True)
        # the clamping block on the platform's edge, the rigging hose into its bulkhead fitting, the hydraulic lines beside it
        a = V((XA + 0.20, sg * 1.20 - 0.12, ZP + 0.0)); lathe(A, (XR0 + 0.06, sg * 0.98, ZP + 0.22), (-0.9, 0, 0.35), [(0, 0.05), (0.02, 0.05), (0.03, 0.032), (0.06, 0.030)], C['rubber'], 14)
        sweep(A, bend([(XA + 0.02, sg * 1.20 - 0.08, ZP + 0.02), (XA + 0.14, sg * 1.12, ZP + 0.05), (XR0 - 0.12, sg * 1.02, ZP + 0.14), (XR0 + 0.03, sg * 0.98, ZP + 0.235)], 0.08), 0.026, C['rubber'], 10)

def under(A, fine=True):
    if not fine: return
    for sg in (1, -1):
        for x in (1.7, 4.6): yc = y0(x) - WK - AI_ * 0.62; F.anode(A, (x, sg * yc, lerp(zk(x), zc(x), 0.62) - 0.030), (0, -sg * 0.62, -0.78), (1, 0, 0), C['anode'], L=0.24, w=0.07, t=0.03, m_strap=C['steel'])
    acyl(A, (3.0, 1.35, 0.06), (3.0, 1.35, 0.16), 0.045, lambda q: C['dark'], seg=16)                                                 # the sounder's transducer

def build(fine=True):
    EXTRA.clear(); M = K.Mesh('hull'); hull_shell(M, fine); bmesh.ops.remove_doubles(M.bm, verts=M.bm.verts[:], dist=6e-4)   # (the chine's rail shrinks to 0.1 mm forward)
    # (and the nose's lower corners, where the inner side, the bottom and the topsides run together in triangles of some millimetres: one
    # point each, or a design's line that follows the topsides' lower edge cuts there at a float32's last digits, tests/unit/glbm.test.mjs)
    for sg in (1, -1): bmesh.ops.remove_doubles(M.bm, verts=[v for v in M.bm.verts if v.co.y * sg > 1.21 and 1.395 < v.co.z < 1.475 and v.co.x > 8.88], dist=0.014)
    K.paint_lines(M, [Z_AF, Z_BT, Z_LN], [C['af'], C['boot'], C['line'], C['hull']])
    h = M.done(28)
    if fine: K.cut_holes(h, cutters())
    K.tint(h, wear); A = Acc('fit'); G = Acc('glass'); U = Acc('under')
    if fine: linings(A)
    crown = house(A, G, fine); arch(A, crown, fine); deck_fittings(A, fine); motors(U, U, fine); under(U, fine)
    out = [h, A.done(35, tint=wear), U.done(35)] + EXTRA; g = G.done(35)
    return [o for o in out if o], [g]


def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
NAMEX = (5.55, 6.85); NAMEZ = (0.92, 1.22)
def names(G):
    out = []; a, b = NAMEX
    for sg, xs in ((1, [b - (b - a) * k / 12 for k in range(13)]), (-1, [a + (b - a) * k / 12 for k in range(13)])): out.append([[G(x, sg * (side_y(x, z) + 0.012), z) for x in xs] for z in NAMEZ])
    ys = [0.40 - 0.80 * k / 12 for k in range(13)]; out.append([[G(XBD - 0.012, y, z) for y in ys] for z in (ZD + 0.13, ZD + 0.39)]); return out

HX = 4.62; TUBS = [(2.42, 0.0)]                                 # the hauler's station on the starboard rail under the roof's after edge
KAR = [(3.50, 0.98, 0.0), (3.50, -0.04, 0.0), (4.73, 1.10, 0.0)]                 # (1.0 m across, 1.2 along: clear of each other, tests/unit/dekkplan)
JIG = [(1, 4.20), (-1, 5.20), (1, 2.30), (-1, 2.60)]
HP, FOV = -0.34, 62
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); q = math.pi / 2; px = POLE[0]; dy = WY - sum(DU) / 2; ztop = H.zr + BRIM_H + 0.05
    kit = {'raft': [G(5.24, 0.0, ztop) + [r(q)]], 'buoys': [G(WX0 - 0.03, 0.30, Z0 + 0.58) + [0.0], G(XD0 + 0.03, 1.06, ZD + 0.36) + [r(math.pi)]], 'radar': G(RXY[0], RXY[1], ZARCH + 0.045),
           'tubs': [G(x, y, ZD + 0.03) + [r(a), 460, -1] for x, y, a in KAR], 'garn': {'at': G(2.10, 0.0, ZD + 0.03), 'ry': 0.0}, 'iskasse': G(5.02, 0.30, ZD + 0.03) + [0.0, 0.45], 'stamps': {'at': G(2.05, 0.40, ZD + 0.03), 'ry': r(q)}, 'cargo': [G(2.15, 0.0, ZD + 0.03) + [0.0]]}
    return {'bower': {'kind': 'plog', 'kg': 12, 'fair': G(XF + 0.10, 0, cap_z(XF) + 0.09), 'gypsy': G(8.52, -0.157, ZFD + 0.21), 'side': 0, 'deck': True},
            'eye': G(SKIP[0], SKIP[1], Z0 + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], Z0), 'hp': HP, 'fov': FOV,
            'crewSpots': [G(HX - 0.05, -1.08, ZD + 0.03) + [1.57], G(3.13, -0.90, ZD + 0.03) + [1.57], G(5.05, 0.10, ZD + 0.03) + [3.14]],
            'lights': [[G(WHITE[0], 0, WHITE[2]), [1, 0.95, 0.85], 'allround'], [G(LAMP[0] + 0.012, WY + 0.072, LAMP[1]), [1, 0.12, 0.1], 'port'], [G(LAMP[0] + 0.012, -(WY + 0.072), LAMP[1]), [0.1, 1, 0.35], 'stbd'],
                       [G(px - 0.105, POLE[1], cap_z(px) + 1.15), [1, 0.95, 0.85], 'stern'], [G(WX0 - AFT_O - 0.06, 0.0, H.zr - 0.09), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, dy, ZD), 'w': 0.66, 'h': DZ, 'in': G(WX0 + 0.55, dy, Z0), 'to': 'helm', 'hinge': 'stbd'}],
            'names': names(G), 'nameHouse': nameplaces.name_house('teinekat'), 'work': {'table': G(sum(GUT) / 2, -1.38, ZD), 'tub': G(3.73, -1.27, ZD + 0.03), 's': 0.58, 'own': True, 'top': r(ZG - WLE), 'gut': G(3.13, -0.90, ZD + 0.03) + [1.571], 'solo': True, 'nopack': True},
            'jigZ': [[sd, r(XM - x)] for sd, x in JIG], 'deck': {'y': r(ZD + 0.03 - WLE), 'z': r(-(3.0 - XM))}, 'gw': r(zs(3.0) - WLE),
            'stern': r(XM - XA), 'bow': r(-(XF + BULGE - XM)), 'side': HB, 'beam': BEAM, 'pl': 3.4, 'rl': 1.2, 'open': False, 'hand': False,
            'pole': G(px - 0.10, POLE[1], cap_z(px) + 1.10), 'hauler': G(HX, -(cap_y(HX) - 0.02), cap_z(HX) + 0.42), 'filler': G(FIL[0], 1.50, deck_z(FIL[0], 1.5) + 0.05), 'kit': dict(kit, **potplaces.kit('teinekat'))}


def volume(wl, n=300, m=24):
    """(tonnes, the centre's x, the largest section) under wl, with the stems' hollow carried into the stations"""
    dp = (XF - XA) / n; dz = wl / m; v = mx = 0.0; best = 0.0
    for i in range(n):
        p = XA + (i + 0.5) * dp; P = [q[:2] for q in section(p)] + [(0.0, zs(p))]; a = [K.clip_area(P, dz * j) for j in range(m + 1)]; s = 0.0
        for j in range(m): z = dz * (j + 0.5); jx = (xof(p + 1e-3, z) - xof(p - 1e-3, z)) / 2e-3; q = 2 * (a[j + 1] - a[j]) * jx * dp; s += q; mx += q * xof(p, z)
        v += s; best = max(best, 2 * a[-1])
    return v * 1.025, mx / v, best
def check():
    out = []; v, lcb, am = volume(WLE)
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje (%.2f m over kjølene) mot %.1f t; største snitt %.2f m2, oppdriftens midte %.2f m' % (v, WLE, DISP, am, lcb), abs(v - DISP) / DISP < 0.05))
    aft = XA - (0.52 + 0.338) * (115 / 60) ** 0.3; fwd = XF + BULGE + 0.034; out.append(('lengde med motorene %.2f m (%.2f til %.2f) mot %.1f' % (fwd - aft, aft, fwd, L), -0.06 <= (fwd - aft - L) / L <= 0.03))
    b = 2 * max(ysh(x) + 0.034 for x in (3, 4, 5, 6)); out.append(('bredde %.2f m med fenderlista mot %.1f' % (b, BEAM), abs(b - BEAM) / BEAM < 0.05))
    out.append(('dekket %.2f m over vannet, tunnelens tak %.2f, fribord ved baugen %.2f' % (ZD - WLE, zt(4) - WLE, zs(XF) - WLE), ZD - WLE > 0.4 and zt(4) - WLE > 0.28))
    out.append(('styrehuset: %.2f m under taket' % (H.zr - Z0), H.zr - Z0 >= 1.8)); ey = Z0 + 1.65; out.append(('øyet %.2f m over karmen, %.2f under vinduets overkant' % (ey - H.zs, H.zh - ey), ey - H.zs > 0.4 and H.zh - ey > 0.05))
    u = SKIP[1] + YF; w = panes()[2][1]; out.append(('skipperen midt bak babord frontrute (%.2f mot %.2f-%.2f)' % (u, w[1], w[2]), w[1] + 0.15 < u < w[2] - 0.15))
    ang = math.degrees(math.atan2(ey - (Z0 + 0.94), XCON + 0.16 - SKIP[0])); out.append(('dashbordet %.0f grader under øyet, synsfeltet ned til %.0f' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2))
    out.append(('rattet %.2f m forut for øyet' % (XCON - 0.08 - SKIP[0]), 0.3 <= XCON - 0.08 - SKIP[0] <= 0.55)); out.append(('fri høyde under takets akterkant %.2f m (dekkskartet: 1.85)' % (H.zr - 0.035 - ZD), H.zr - 0.035 - ZD >= 1.85))
    S = [x for x in (XA + 0.1 * i for i in range(82))]; bul = max(abs(side_y(a, z) - 2 * side_y(b_, z) + side_y(c, z)) for z in (0.8, 1.0, 1.2) for a, b_, c in zip(S, S[1:], S[2:]) if zc(c) + 0.05 < z < zs(a) and a > 1.5); out.append(('sidas jevnhet langs vannlinjene: største bule %.1f mm (høyst 20)' % (bul * 1000), bul < 0.02))
    K.rules(out, WLE, {'white': WHITE[2], 'side': LAMP[1], 'side_x': LAMP[0], 'mast_x': AX, 'pole': (POLE[0], cap_z(POLE[0]) + 1.16)}, zs, names=NAMEZ[1])
    for s, o in out: print(('OK   ' if o else 'FEIL ') + s)
    return all(o for _, o in out)

EYE = (SKIP[0], SKIP[1], Z0 + 1.65); ZC = ZD
K5 = ((1.0, 0.9, 3.2), (5.2, -0.4, 1.4))
SHOTS = [('bow3q', (17.0, -9.0, 3.4), (4.6, 0, 1.4), 38), ('stern3q', (-7.0, 7.5, 3.8), (4.2, 0, 1.4), 35)]
CLOSE = [('c_helm', (5.75, -0.55, 2.75), (6.95, 0.35, 2.0), 26, False, False), ('c_wh', (1.6, -3.4, 3.4), (5.6, 0.0, 2.2), 30, True, False), ('c_stern', (-2.4, -2.4, 2.2), (0.9, 0, 1.0), 32, True, False),
         ('c_bow', (12.6, -3.4, 2.3), (8.5, -0.2, 1.4), 34, True, False), ('c_under', (11.5, -2.0, 0.1), (7.0, 0, 0.7), 30, False, False), ('c_work', (3.0, 1.6, 4.4), (4.2, -0.9, 1.2), 28, False, False), ('c_mast', (9.4, -3.0, 4.6), (6.1, 0, 3.7), 45, False, False), ('c_door', (3.2, -1.7, 2.9), (5.4, -0.35, 2.0), 32, False, False), ('c_nose', (10.4, -3.4, 2.5), (8.8, -1.2, 1.6), 50, True, False), ('c_fdeck', (6.9, -2.6, 4.2), (8.5, 0.0, 1.7), 30, False, False), ('c_tunnel', (12.5, 0.3, 0.75), (6.0, 0, 0.7), 40, True, False), ('c_plate', (3.6, -4.2, 2.6), (4.6, -1.7, 1.5), 40, True, False)]

def main():
    os.makedirs(OUT, exist_ok=True); ok = check()
    if 'check' in sys.argv: sys.exit(0 if ok else 1)
    reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'tkat', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'teinekat', 'name': 'Teinekatamaran 9,2 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    export_boat(build, to_game, to_game_n, OUT, 'teinekat.glb', os.path.join(ROOT, 'src', 'data', 'boat-teinekat.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-teinekat-side.b64'), 4.5, 2.0, 11.0), dry='dry' in sys.argv,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o)))

if __name__ == '__main__': main()
