"""The purse seiner and pelagic trawler (pelagisk), 75 m, built new on the ocean fleet's shared parts (havkit.py). The main lines are the
profile drawing's Jonas showed on 06.10.2026 («Denne kan både bruke ringnot og trål»): 75.5 m over all, the waterline 7.6 m over the
base line, the sheer, the stem and the bulb; her look and the way her decks are laid out follow photographs of Norwegian, Danish and
Faroese pelagic ships (docs/skipsmodeller/havflaaten-grunnlag.md): a dark hull under a white bulwark, the wheelhouse amidships, a low
foredeck with the fish pump's gear before it, the funnel to port and a leaning mast on the shelter deck, and aft of them the fishing
deck, laid out for two ways of fishing side by side:

  to port, the pelagic trawl: two net drums one over the other in a stair, the trawl winches in the lee under the shelter deck, the
  port half of the stern gate with its roller, the doors in the gallows on the side casings;
  to starboard, the purse seine: the purse winches by the gallows at the rail, the net crane with its power block, the net bin sunk
  behind its walls, the starboard half of the stern gate with its own roller.

The trawl, the doors, the codend and the seine are the game's (anchors.trawl, anchors.seine; view3d/20-trawl-seine.js), and so are the
rafts, the lifebuoys and the rescue boat (kit). The bin stands empty: the net is gear one buys. Exterior only.

    python3.11 tools/boats/not75.py check | fast | dry | export
Frame: x forward from the after perpendicular, y to port, z up from the base line; the waterline is z = 7.60."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import havkit as K
from havkit import *
from havkit import C

WL = 7.60; XA, XF = -2.85, 72.70; XM = (XA + XF) / 2; HB = 7.75
D2, D3 = 12.20, 14.95                           # the working deck, the shelter and boat deck
BZ = 13.75                                      # the bulwark along the working deck
CX, CZ = 3.3, 15.05                             # the side casings by the stern: their fore side and top
SY = 4.40; SZ = 12.32                           # the stern's opening between the casings: half its width, its sill
SA, HX, HX1, HY = 22.8, 27.0, 47.6, 6.20        # the shelter deck's after edge, the deckhouse
KX, KX1, KY, HZ = 29.6, 46.2, 5.45, 17.55       # the second house on the boat deck, the bridge deck over it
WX0, WX1, WY, WF, WS, WH = 31.4, 45.4, 5.35, HZ, 18.70, 20.00
FC = 55.6                                       # the forecastle's after bulkhead
DP = 2.30; DR = (14.4, D2 + 2.12); DU = (18.3, D2 + 3.62)       # the net drums: their middle to port, the lower's and the upper's axis (x, z)
WN = (24.5, 5.45, D2 + 1.32)                    # the trawl winches
GX, GY, GZ = XA - 0.62, 5.45, 18.30             # where the doors hang
BN = (4.5, 12.4, -7.05, -0.95); BH = 1.25       # the net bin: x, y, its walls' height
CRN = (16.3, -6.35); PB = (11.6, -5.0, 21.2)    # the net crane's foot, its power block
PU = (20.4, -7.95, D2 + 2.75)                   # the purse gallows' blocks
FM = (60.4, 24.85); TW = (22.1, 29.40); SL = (41.4, 6.00, 20.55); SN = (XA + 1.2, 0.0, 20.9)

fd = lambda x: 14.55 + 1.45 * ss(56.0, 71.0, x)
def top(x, sg=1):
    if x < 6.2: return CZ + (BZ - CZ) * ss(3.5, 6.2, x)
    return BZ - 0.15 * ss(26.0, 30.0, x) + 2.05 * ss(49.5, 56.5, x) + 1.45 * ss(56.0, 72.0, x)
def edge(x): return 12.45 - 0.25 * ss(5, 30, x) + 3.55 * ss(38.0, 72.7, x) ** 1.25      # the navy under it, the white bulwark above
AFZ, BTZ = 7.75, 8.05
LN = [(lambda x: 11.45 - 0.2 * ss(5, 30, x) + 1.6 * ss(38, 70, x), 0.13, 63.0), (lambda x: 10.75 - 0.1 * ss(5, 30, x) + 0.9 * ss(38, 70, x), 0.13, 52.0), (lambda x: 9.35, 0.16, 38.0)]       # three thin lines run forward from the stern
def paint(c, sg):
    x, z = c.x, c.z
    if z < AFZ: return C['af']
    if z < BTZ: return C['stripe']
    if z > edge(x): return C['white']
    for f, h, xe in LN:
        if f(x) < z < f(x) + h and x < xe: return C['stripe']
    return C['hull']

H = Hull(WL=WL, XA=XA, XF=XF, XN=71.9, X_ENT=40.0,
    LOW=[(XA, 6.75), (-1.0, 5.95), (1.0, 4.98), (3.4, 3.78), (6.0, 2.60), (9.0, 1.30), (12.0, 0.45), (15.0, 0.08), (18.0, 0.0), (40.0, 0.0)],
    HBW=[(XA, 6.45), (-1.0, 6.95), (2.0, 7.40), (6.0, 7.68), (10.0, HB), (40.0, HB)], HBD=[(XA, 7.28), (-1.8, 7.50), (0.5, 7.68), (4.0, HB), (40.0, HB)],
    NX=[(XA, 2.05), (1.0, 2.1), (6.0, 2.3), (12.0, 2.6), (20.0, 2.9), (40.0, 2.9)], ZS=[(-4.0, 12.2), (40.0, 12.2)],
    STEM=[(0.2, 62.4), (2.0, 64.2), (4.5, 66.4), (7.6, 69.0), (9.0, 69.6), (10.5, 70.0), (12.5, 70.7), (14.5, 71.6), (16.0, 72.35), (17.1, XF)],
    PW=[(0.0, 1.35), (4.0, 1.45), (WL, 1.75), (10.5, 2.4), (13.5, 3.1), (17.1, 3.7)],
    BULB=[(58.5, -0.6, 1.9, 3.5), (61.0, 0.85, 2.25, 3.5), (63.4, 1.62, 2.5, 3.6), (65.8, 2.0, 2.6, 3.75), (68.2, 2.0, 2.55, 3.95)], KF=1.0, step=0.6,
    top=top, mat=paint, notch=(SY, SZ), lines=[(lambda x: AFZ, 3), (lambda x: BTZ, 1), (LN[2][0], 2), (lambda x: LN[2][0](x) + LN[2][1], 1), (LN[1][0], 3), (lambda x: LN[1][0](x) + LN[1][1], 1), (LN[0][0], 2), (lambda x: LN[0][0](x) + LN[0][1], 1), (edge, 4)], NTOP=5, xtra=[3.6, 4.0, 4.4, 4.8, 5.2, 5.6, 6.0, 6.3])
hb = H.y

def colours(): palette(hull=(0.012, 0.030, 0.085), af=(0.33, 0.055, 0.045), trim=(0.92, 0.93, 0.93), white=(0.90, 0.905, 0.90), deck=(0.40, 0.44, 0.47), accent=(0.95, 0.42, 0.05), machine=(0.78, 0.79, 0.77), net=(0.11, 0.12, 0.15), net2=(0.19, 0.20, 0.23), door=(0.07, 0.08, 0.10))

PH = [29.2, 31.0, 34.6, 36.4, 40.0, 41.8, 45.4]; PF = [57.6, 59.2, 60.8]
def holes():
    out = []
    for sg in (1, -1):
        out += [(sg, x - 0.20, x + 0.20, 11.62, 12.02, 0.20, 'glass', 0.05) for x in PH] + [(sg, x - 0.20, x + 0.20, 12.9, 13.3, 0.20, 'glass', 0.05) for x in PF]
        out += [(sg, x - 0.42, x + 0.42, D2 + 0.05, D2 + 0.36, 0.12, 'thru', 0.1) for x in (7.0, 10.5, 14.0, 17.8, 23.6, 28.0, 33.0, 38.0, 43.0, 49.6, 52.8)] + [(sg, x - 0.27, x + 0.27, D2 + 0.80, D2 + 1.14, 0.16, 'thru', 0.1) for x in (8.6, 21.8 if sg > 0 else 24.8, 47.6)]
        out += [(sg, x - 0.27, x + 0.27, fd(x) + 0.42, fd(x) + 0.76, 0.16, 'thru', 0.1) for x in (59.0, 66.5)]
        out.append((sg, 65.2, 67.7, 11.35, 13.15, 0.30, 'pocket', 0.7))
    out += [(-1, 20.0, 21.8, 9.75, 10.45, 0.08, 'louvre', 0.2), (1, 20.0, 21.8, 9.75, 10.45, 0.08, 'louvre', 0.2), (-1, 30.0, 30.5, 9.7, 10.15, 0.14, 'box', 0.3), (1, 32.0, 32.5, 9.7, 10.15, 0.14, 'box', 0.3), (-1, 35.0, 35.4, 8.55, 8.95, 0.18, 'box', 0.3)]; return out
STREAK = [(x, s, D2 + 0.02, 0.22) for s in (1, -1) for x in (10.5, 23.6, 33.0, 43.0)] + [(66.3, 1, 11.4, 0.32), (66.6, -1, 11.4, 0.32), (30.2, -1, 9.7, 0.3), (32.2, 1, 9.7, 0.3)]

def hull():
    o = H.build(); A = Acc('hulltrim'); Hs = holes(); L = [h for h in Hs if fine() or h[6] in ('thru', 'pocket')] if mid() else []; I = Acc('inside')
    for sg in (1, -1): H.inside(I, CX - 0.05, FC, sg, lambda x: D2, top, knees=1.7, t=0.115); H.inside(I, FC, XF - 0.3, sg, fd, top, knees=2.0, pipe=0.05)
    ins = I.done(35)
    if L: H.cut(o, L, others=[ins])
    H.line(A, None, L, lambda x, z: C['white'] if z > edge(x) else C['hull'])
    if fine(): tint(o, hull_wear(WL, AFZ, STREAK, scuff=(0.8, 4.0)))
    for sg in (1, -1):
        H.strake(A, XA + 0.1, 60.0, lambda x: edge(x) - 0.16, sg, C['hull'], 0.11); H.strake(A, XA + 0.1, 46.0, lambda x: 10.05, sg, C['hull'], 0.095); H.strake(A, 4.0, 40.0, lambda x: BTZ + 0.42, sg, C['hull'], 0.09)
        if mid():                                                                 # the bow's mark: two sweeps of white on the navy, narrowing aft
            for k in range(2):
                x1, x0 = 71.2 - 0.6 * k, 62.6 + 1.7 * k; z = lambda x, k=k: edge(x) - 0.62 - 0.50 * k; xx = frange(x0, x1, 0.45); h = lambda x: 0.22 * min(1.0, (x - x0) / 2.2)
                for a, b in zip(xx, xx[1:]): A.poly([H.at(a, z(a), sg, 0.008), H.at(b, z(b), sg, 0.008), H.at(b, z(b) + h(b), sg, 0.008), H.at(a, z(a) + h(a), sg, 0.008)], C['trim'], (0, sg, 0))
    seams(A, H, [4.0 + 6.6 * k for k in range(10)], BTZ + 0.05, edge, [(lambda x: 9.0, 4.0, 66.0), (lambda x: 11.05, 2.0, 66.0)], keep=lambda x, z, sg: not any(h[0] == sg and h[1] - 0.15 < x < h[2] + 0.15 and h[3] - 0.15 < z < h[4] + 0.15 for h in Hs))
    marks(A, H, lambda z: H.x_stem(max(z, 7.2)) - 1.6, 0.3, 7.2, 9.4, thr=(57.6, 9.35), bulb=62.6, zm=9.3)
    return [o, ins, A.done(30)]

def stern():
    """the stern: the opening between the casings with its sill, the two gates that swing down with a roller on each and the hoops over them,
    the casings, the great gantry with the gallows the doors hang in"""
    A = Acc('stern'); w = C['white']; M = C['mast']
    quad(A, [(XA + 0.02, -SY, SZ), (XA + 0.02, SY, SZ), (XA + 0.45, SY, SZ), (XA + 0.45, -SY, SZ)], C['steel'], (0, 0, 1), foot=False); quad(A, [(XA + 0.45, -SY, D2), (XA + 0.45, SY, D2), (XA + 0.45, SY, SZ), (XA + 0.45, -SY, SZ)], C['white'], (1, 0, 0), foot=False)
    for sg in (1, -1):
        y0, y1 = sg * 0.10, sg * (SY - 0.06); a, b = min(y0, y1), max(y0, y1); x = XA + 0.30; zt = 13.62                                  # a gate: its plate, stiffeners, the roller along its top
        abox(A, x - 0.09, x + 0.09, a, b, SZ + 0.03, zt - 0.12, C['hull']); acyl(A, (x, a + 0.12, zt), (x, b - 0.12, zt), 0.17, lambda q: C['bright'], seg=seg(20))
        if mid():
            for y in (a + 0.05, b - 0.05): obox(A, (x, y, zt), (0.20, 0, 0), (0, 0.045, 0), (0, 0, 0.24), C['steel'])
            for y in frange(a + 0.35, b - 0.35, 0.72): abox(A, x - 0.17, x - 0.09, y - 0.04, y + 0.04, SZ + 0.05, zt - 0.16, C['hull']); abox(A, x + 0.09, x + 0.16, y - 0.04, y + 0.04, SZ + 0.05, zt - 0.16, C['hull'])
            for y in (a + 0.02, b - 0.02): sweep(A, bend([(x + 0.05, y, zt - 0.1), (x + 0.05, y, zt + 1.05), (XA - 0.50, y, zt + 1.05), (XA - 0.50, y, zt - 1.2), (x - 0.1, y, zt - 1.75)], 0.35, 5 if fine() else 2), 0.075, C['brim'], 8 if fine() else 5)      # the hoops that keep the net in the gate
            ram(A, (x + 1.25, (a + b) / 2, D2 + 0.10), (x + 0.14, (a + b) / 2, zt - 0.35), 0.085)
        yo = lambda q, z: sg * (hb(q, z) - 0.02); yi = sg * (SY + 0.02); X = frange(XA + 0.03, CX, 0.9)
        for p, q in zip(X, X[1:]):
            quad(A, [(p, yi, D2 - 0.02), (q, yi, D2 - 0.02), (q, yi, CZ), (p, yi, CZ)], w, (0, -sg, 0)); quad(A, [(p, yi, CZ), (q, yi, CZ), (q, yo(q, CZ - 0.03), CZ), (p, yo(p, CZ - 0.03), CZ)], C['deck'], (0, 0, 1), su=1.0, foot=False)
        yf = sg * (hb(CX, D2 + 0.5) - 0.02); quad(A, [(CX, yi, D2), (CX, yf, D2), (CX, yf, CZ), (CX, yi, CZ)], w, (1, 0, 0))
        W = Wall(A, None, (CX, min(yi, yf)), (CX, max(yi, yf))); W.door(W.u(y=sg * 5.5), D2, hinge=-sg); W.lamp(W.u(y=sg * 6.55), D2 + 2.35); ladder(A, CX, sg * 6.95, D2, CZ, (1, 0, 0)); W.jbox(W.u(y=sg * 4.78), D2 + 1.4)
        e = 0.07; rail(A, [(CX - e, sg * 6.65, CZ), (CX - e, yi + sg * e, CZ), (XA + 0.9, yi + sg * e, CZ)], h=1.05); rail(A, [(x_, sg * (hb(x_, CZ) - 0.09), CZ) for x_ in frange(CX - e, XA + 0.35, 1.1)], h=1.05)
        # the gantry's leg on the casing, heavy and rounded, with a ladder up to the beam; the gallows' arm out over the stern
        gx = 0.55; loft(A, [octa(gx + 0.25, sg * 5.45, CZ - 0.02, 0.95, 0.62, 0.22), octa(gx - 0.35, sg * 5.45, 18.6, 0.72, 0.56, 0.2)], M, cap1=False)
        if fine(): F.ladder(A, (gx + 1.22, sg * 5.45, CZ + 0.1), (gx + 0.40, sg * 5.45, 18.6), 0.40, C['galv'], side=(0, 1, 0), away=(1, 0, 0))
        for d in (-0.62, 0.62): box_beam(A, (gx - 0.7, sg * GY + d, 19.35), (GX - 0.05, sg * GY + d, 19.75), (0.30, 0.62), (0.22, 0.34), M)
        acyl(A, (GX, sg * GY - 0.74, 19.72), (GX, sg * GY + 0.74, 19.72), 0.09, lambda q: C['steel'], seg=seg(12)); block(A, (GX, sg * GY, GZ + 0.75), 0.42, (0, 0, -1), (0, 1, 0), 0.26, 'yellow'); acyl(A, (GX, sg * GY, GZ + 1.2), (GX, sg * GY, 19.66), 0.05, lambda z: C['steel'], seg=8)
        for y in (GY - 0.72, GY + 0.72): beam(A, (XA - 0.07, sg * y, CZ - 1.6), (XA - 0.07, sg * y, CZ - 0.1), 0.18, 0.12, C['rubber'], up=(1, 0, 0))
        flood(A, (gx - 0.9, sg * 6.4, 18.55), (-1, sg * 0.2, -0.9), 1.4); flood(A, (gx + 0.62, sg * 3.2, 18.55), (1, 0, -0.8), 1.4); flood(A, (gx + 0.62, sg * 6.2, 18.55), (1, 0, -0.8), 1.4)
        bollard(A, 1.9, sg * 6.6, CZ)
    # the beam across: deep, its ends rounded off, a walk with a rail on its top, the lifting blocks for the codend under it
    B = lambda y, h, w_: [(0.18 + a * w_, y, 19.25 + b * h) for a, b in ((-0.72, -0.5), (0.72, -0.5), (0.95, -0.22), (0.95, 0.30), (0.75, 0.5), (-0.75, 0.5), (-0.95, 0.30), (-0.95, -0.22))]
    loft(A, [B(-7.15, 0.55, 0.62), B(-6.75, 1.05, 0.85), B(-5.6, 1.45, 1.0), B(5.6, 1.45, 1.0), B(6.75, 1.05, 0.85), B(7.15, 0.55, 0.62)], M, cap0=True, cut=1.4)
    zt = 19.25 + 0.72; rail(A, [(-0.55, -5.5, zt), (-0.55, 5.5, zt), (0.90, 5.5, zt), (0.90, -5.5, zt)], h=1.0, every=1.3, closed=True)
    for y in (-2.9, -1.4, 1.4, 2.9): block(A, (0.1, y, 18.0), 0.30, (0, 0, -1), (0, 1, 0), 0.22, 'yellow'); acyl(A, (0.1, y, 18.35), (0.1, y, 18.55), 0.05, lambda q: C['steel'], seg=8) if mid() else None
    if fine():
        for y in (-4.2, 0.0, 4.2): abox(A, 0.96, 1.10, y - 0.32, y + 0.32, 19.0, 19.5, C['galv'])
        for sg in (1, -1): camera(A, (0.98, sg * 1.0, 18.62), (0.7, 0, -1)); camera(A, (-0.75, sg * 1.0, 18.62), (-0.5, 0, -1))
    box_beam(A, (-0.6, 0, zt - 0.05), (SN[0], 0, zt + 0.35), (0.2, 0.2), (0.14, 0.14), M); acyl(A, (SN[0], 0, zt + 0.3), (SN[0], 0, SN[2] - 0.1), 0.05, lambda z: M, seg=seg(8)); lamp(A, SN, 'lampW', 0.10, 0.24)
    return [A.done(30)]

def decks():
    A = Acc('decks'); w = C['white']; flat = lambda x: D2; x0, x1, y0, y1 = BN
    H.deck(A, CX, FC, flat, C['work'], inset=0.09, cuts=[(HX + 0.4, HX1 - 0.4, -HY + 0.4, HY - 0.4)]); quad(A, [(XA + 0.45, -SY, D2), (CX, -SY, D2), (CX, SY, D2), (XA + 0.45, SY, D2)], C['work'], (0, 0, 1), su=1.0, foot=False); H.deck(A, FC - 0.05, XF - 0.4, fd, C['deck'], inset=0.09)
    # the shelter deck over the trawl winches and the boat deck beside the house: over the whole breadth, its edge plate and the ceiling
    ys = lambda x: hb(x, BZ - 0.05) - 0.25; X = frange(SA, 49.2, 1.1)
    P = [(x, ys(x)) for x in X]
    for (a, ya), (b, yb) in zip(P, P[1:]):
        for sg in (1, -1):
            quad(A, [(a, sg * ya, D3 - 0.22), (b, sg * yb, D3 - 0.22), (b, sg * yb, D3), (a, sg * ya, D3)], C['trim'], (0, sg, 0), foot=False)
            n = 6 if fine() else 1
            for k in range(n):
                u, v = k / n, (k + 1) / n; A.poly([(a, sg * ya * u, D3), (b, sg * yb * u, D3), (b, sg * yb * v, D3), (a, sg * ya * v, D3)], C['deck'], (0, 0, 1)); A.poly([(a, sg * ya * u, D3 - 0.20), (b, sg * yb * u, D3 - 0.20), (b, sg * yb * v, D3 - 0.20), (a, sg * ya * v, D3 - 0.20)], C['ceil'], (0, 0, -1))
    for x, s in ((SA, -1), (49.2, 1)): yy = ys(x); quad(A, [(x, -yy, D3 - 0.22), (x, yy, D3 - 0.22), (x, yy, D3), (x, -yy, D3)], C['trim'], (s, 0, 0), foot=False)
    for sg in (1, -1):
        for x in (SA + 0.2, 25.2, 30.0, 35.0, 40.0, 45.0, 48.9): acyl(A, (x, sg * (ys(x) - 0.12), D2), (x, sg * (ys(x) - 0.12), D3 - 0.2), 0.10, lambda q: w, seg=seg(12)) if mid() else None
    e = 0.06; Y = ys(SA) - e; rail(A, [(SA + e, -Y, D3), (SA + e, -0.45 - 1.2, D3)]); rail(A, [(SA + e, -0.75, D3), (SA + e, Y, D3)] + [(x, ys(x) - e, D3) for x in X[1:]] + [(49.2 - e, ys(49.2) - e, D3), (49.2 - e, -ys(49.2) + e, D3)] + [(x, -ys(x) + e, D3) for x in X[:-1][::-1]] + [(SA + e, -Y, D3)])
    stair(A, (SA - 1.95, -1.2, D2), (SA - 0.02, -1.2, D3))
    # the net bin to starboard: high walls of plate, stiffened outside, capped with a pipe the net runs over; the opening by the drums' side
    t = 0.10; zt = D2 + BH
    for a, b, c, d in ((x0, x1, y1 - t, y1), (x0, x0 + t, y0, y1 - t), (x1 - t, x1, y0, y1 - t)): abox(A, a, b, c, d, D2, zt, w)
    if mid(): sweep(A, bend([(x0 + t / 2, y0, zt), (x0 + t / 2, y1 - t / 2, zt), (x1 - t / 2, y1 - t / 2, zt), (x1 - t / 2, y0, zt)], 0.3, 4 if fine() else 1), 0.10, C['galv'], 10 if fine() else 5)
    if fine():
        for x in frange(x0 + 0.6, x1 - 0.6, 1.05): A.poly([(x, y1, zt - 0.1), (x, y1 + 0.26, D2), (x, y1, D2)], w, (1, 0, 0)); A.poly([(x + 0.03, y1, zt - 0.1), (x + 0.03, y1 + 0.26, D2), (x + 0.03, y1, D2)], w, (-1, 0, 0))
        for x in frange(x0 + 0.5, x1 - 0.5, 0.62): abox(A, x - 0.03, x + 0.03, y0 + 0.25, y1 - 0.25, D2, D2 + 0.045, C['galv'])                   # the grating's bars on the bin's floor, so the net drains
    # the trawl's track to port: rounded coamings each side from the drums to the gate, the tank hatches flush in it
    for y in (DP - 2.05, DP + 2.05):
        if mid(): sweep(A, bend([(12.6, y, D2 + 0.05), (12.2, y, D2 + 0.42), (1.2, y, D2 + 0.42), (0.6, y, D2 + 0.05)], 0.3, 4 if fine() else 1), 0.11, C['galv'], 9 if fine() else 5); [acyl(A, (x, y, D2), (x, y, D2 + 0.42), 0.05, lambda q: C['galv'], seg=seg(8)) for x in frange(2.0, 11.4, 2.35)]
    for x in (3.9, 6.6, 9.3): flush_hatch(A, x, x + 2.0, DP - 1.2, DP + 1.2, D2, 'galv', 0.05)
    # the foredeck's end: the forecastle's bulkhead with its doors, the stairs up on both sides
    y = lambda z: H.y(FC, z) - 0.09
    for a, b in zip(frange(-y(D2), y(D2), 1.4), frange(-y(D2), y(D2), 1.4)[1:]): quad(A, [(FC, a, D2), (FC, b, D2), (FC, b, fd(FC)), (FC, a, fd(FC))], w, (-1, 0, 0))
    W = Wall(A, None, (FC, 6.5), (FC, -6.5)); W.door(W.u(y=1.5), D2); W.door(W.u(y=-1.5), D2, hinge=-1); W.lamp(W.u(y=2.5), D2 + 2.0); W.lamp(W.u(y=-2.5), D2 + 2.0); W.cabinet(W.u(y=0), D2 + 0.6); W.fit(D2, fd(FC), [W.u(y=1.5), W.u(y=-1.5)], u0=2.6, u1=9.3)
    abox(A, FC - 0.08, FC + 0.02, -y(14.4), y(14.4), fd(FC) - 0.12, fd(FC) + 0.02, C['trim'])
    for y_ in (4.6, -3.4): stair(A, (FC - 1.75, y_, D2), (FC, y_, fd(FC)))
    rail(A, [(FC + 0.05, -3.0, fd(FC)), (FC + 0.05, 4.2, fd(FC))]); rail(A, [(FC + 0.05, -6.3, fd(FC)), (FC + 0.05, -3.8, fd(FC))]); rail(A, [(FC + 0.05, 5.0, fd(FC)), (FC + 0.05, 6.3, fd(FC))]); R = lambda sg: [(x, sg * max(0.02, H.y(x, top(x)) - 0.06), top(x) + 0.02) for x in frange(57.0, 71.4, 1.5)]
    rail(A, R(-1) + [(72.2, -0.35, top(72.2) + 0.02), (72.2, 0.35, top(72.2) + 0.02)] + R(1)[::-1], h=0.45, bars=1, every=1.5)
    o = A.done(32); return [deck_wear(o, [(8.0, DP, 3.0), (17.0, -3.0, 2.6), (24.0, 0, 2.2), (51.0, 0, 2.6)]) if fine() else o]

def deck_gear():
    A = Acc('gear'); w = C['white']; M = C['mast']; Wd = 4.1
    # the two net drums in their stair: the lower with the trawl on it (a part of its own), the upper bare, its stands braced over the lower's
    for i, (x, z) in enumerate((DR, DU)):
        drum(A, (x, DP, z), 1.78, Wd, 0.44, foot=D2, wound=None, ribs=16, brake=True, motor=1)
        if mid():
            for e in (-1, 1): beam(A, (x + 1.6, DP + e * (Wd / 2 + 0.2), D2 + 0.05), (x + 0.1, DP + e * (Wd / 2 + 0.2), z - 0.15), 0.12, 0.24, C['machine'], up=(0, 1, 0))
    if fine():                                                                     # the upper drum's core with the bridles still on it
        for e, m in ((-0.72, 'rope'), (0.0, 'yellow'), (0.72, 'red')): lathe(A, (DU[0], DP + e * 1.9 - 0.35, DU[1]), (0, 1, 0), [(0.0, 0.44)] + [(0.02 + 0.055 * k, 0.60 + (0.03 if k % 2 else 0.0)) for k in range(13)] + [(0.72, 0.44)], C[m], 26, caps=False)
    for sg in (1, -1): drum(A, (WN[0], sg * WN[1], WN[2]), 1.10, 1.45, 0.36, foot=D2, wound='wire', fill=0.74, motor=-sg, pitch=0.06, ribs=14)
    # the purse winches, abreast on their own bed, the wire off to the gallows at the starboard rail
    for x in (18.9, 21.0): drum(A, (x, -3.9, D2 + 0.98), 0.80, 1.15, 0.28, ax=(1, 0, 0), foot=D2, wound='wire', fill=0.72, motor=1 if x > 20 else -1, pitch=0.05, ribs=12)
    px, py, pz = PU
    for d in (-0.95, 0.95): box_beam(A, (px + d, py + 1.05, D2), (px + d * 0.9, py + 0.75, pz + 0.55), (0.34, 0.40), (0.28, 0.32), M, up=(1, 0, 0)); box_beam(A, (px + d * 0.9, py + 0.85, pz + 0.52), (px + d * 0.9, py - 0.62, pz + 0.62), (0.28, 0.32), (0.20, 0.22), M)
    box_beam(A, (px - 1.05, py - 0.45, pz + 0.62), (px + 1.05, py - 0.45, pz + 0.62), (0.24, 0.26), (0.24, 0.26), M)
    for d in (-0.45, 0.45): block(A, (px + d, py - 0.45, pz), 0.34, (0, 0, -1), (1, 0, 0), 0.22, 'yellow')
    if mid(): acyl(A, (px - 1.3, -(hb(px, BZ) - 0.02), top(px) + 0.10), (px + 1.3, -(hb(px, BZ) - 0.02), top(px) + 0.10), 0.13, lambda q: C['bright'], seg=seg(16)); [obox(A, (px + d, -(hb(px, BZ) - 0.02), top(px) + 0.06), (0.04, 0, 0), (0, 0.18, 0), (0, 0, 0.20), C['steel']) for d in (-1.34, 1.34)]
    # the net crane to starboard: a high round tower off the deck, the boom up and aft over the bin, the power block at its end
    cx, cy = CRN; k = V((cx, cy, 18.4)); lathe(A, (cx, cy, D2), (0, 0, 1), [(0.0, 1.05), (0.06, 1.05), (0.06, 0.80), (1.2, 0.66), (6.2, 0.60)], M, seg(26), caps=False); acyl(A, k, k + V((0, 0, 0.22)), 0.80, lambda q: C['black'], seg=seg(26)); f = (V(PB) - V((cx, cy, 0))); f.z = 0; f = f.normalized(); r_ = V((-f.y, f.x, 0)); p = k + V((0, 0, 1.75)) - f * 0.25
    box_beam(A, k + V((0, 0, 0.22)), p + V((0, 0, 0.2)), (1.15, 1.25), (0.75, 0.8), M, up=f); hd = V((PB[0], PB[1], 0)) - f * 1.55 + V((0, 0, 23.9)); box_beam(A, p, hd, (0.62, 0.78), (0.46, 0.55), M); tip = V((PB[0], PB[1], PB[2] + 1.45)); box_beam(A, hd, tip, (0.44, 0.52), (0.32, 0.38), M)
    if mid():
        for g, h_ in ((p, 0.42), (hd, 0.34)): acyl(A, g - r_ * h_, g + r_ * h_, 0.15, lambda z_: C['steel'], seg=seg(14))
        ram(A, k + V((0, 0, 0.5)) + f * 0.55, p.lerp(hd, 0.42) - V((0, 0, 0.36)), 0.13); ram(A, p.lerp(hd, 0.55) + V((0, 0, 0.42)), hd.lerp(tip, 0.42) + V((0, 0, 0.34)), 0.10)
        F.power_block(A, tuple(tip), tuple(r_), 0.62, C['yellow'], C['rubber'], C['hydr'], m_hose=C['black'], fine=fine()); F.ladder(A, (cx + 0.72, cy, D2 + 0.2), (cx + 0.62, cy, 18.2), 0.4, C['galv'], side=(0, 1, 0), away=(1, 0, 0))
        hoses(A, [k + V((0, 0, 0.9)) + r_ * 0.5, p + r_ * 0.45 + V((0, 0, 0.3)), p.lerp(hd, 0.5) + r_ * 0.36, hd + r_ * 0.36, hd.lerp(tip, 0.9) + r_ * 0.26], 0.028, 3, 0.07, side=tuple(f))
    # the pump crane on the port casing, laid forward along the side, and the one on the foredeck that lifts the fish pump out to the seine
    knuckle_crane(A, 2.5, 6.55, CZ, 1.45, 0.0, 5.6, 9.0, 3.8, -14.0, s=0.44, col=0.42, head='mast', rest=(D2, 0.80))
    fore_gear(A); small_gear(A); return [A.done(30)]

def fore_gear(A):
    w = C['white']; M = C['mast']
    # the foredeck between the house and the forecastle: the strainer box the fish and the water part in, its chutes to the tanks, the pipes
    # to and from it, the pump on its cradle with its hose on the reel, and the crane that puts the pump over the side
    x0, x1, y0, y1, z0, z1 = 50.0, 53.0, -0.4, 2.8, D2 + 0.75, D2 + 1.95
    abox(A, x0, x1, y0, y1, z0, z1, C['galv']); A.poly([(x0 + 0.06, y0 + 0.06, z1 + 0.004), (x1 - 0.06, y0 + 0.06, z1 + 0.004), (x1 - 0.06, y1 - 0.06, z1 + 0.004), (x0 + 0.06, y1 - 0.06, z1 + 0.004)], C['dark'], (0, 0, 1))
    if mid():
        for x in (x0 + 0.15, x1 - 0.15):
            for y in (y0 + 0.15, y1 - 0.15): beam(A, (x, y, D2), (x, y, z0), 0.14, 0.14, C['galv'], up=(1, 0, 0))
        rail(A, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], h=0.95, every=1.1, closed=True)
        for y in frange(y0 + 0.25, y1 - 0.25, 0.22 if fine() else 0.9): abox(A, x0 + 0.1, x1 - 0.1, y - 0.02, y + 0.02, z1 - 0.05, z1 + 0.02, C['bright'])
        s8 = seg(18)
        for q, r in (([(x0, 0.6, D2 + 1.45), (48.6, 0.6, D2 + 1.45), (48.6, 0.6, D2)], 0.27), ([(x0, 1.9, D2 + 1.45), (48.6, 1.9, D2 + 1.45), (48.6, 1.9, D2)], 0.27), ([(x1, 1.2, D2 + 1.40), (54.4, 1.2, D2 + 1.40), (54.4, 1.2, D2)], 0.24), ([(51.5, y0, D2 + 1.5), (51.5, -1.7, D2 + 1.5), (51.5, -1.7, D2)], 0.24)):
            sweep(A, bend(q, 0.55, 6 if fine() else 2), r, C['galv'], s8)
            if fine(): [acyl(A, V(q[i]).lerp(V(q[i + 1]), t) - (V(q[i + 1]) - V(q[i])).normalized() * 0.03, V(q[i]).lerp(V(q[i + 1]), t) + (V(q[i + 1]) - V(q[i])).normalized() * 0.03, r * 1.35, lambda z: C['steel'], seg=18) for i in range(len(q) - 1) for t in (0.12, 0.88) if (V(q[i + 1]) - V(q[i])).length > 1.0]
        drum(A, (51.0, 4.75, D2 + 1.25), 1.15, 1.2, 0.42, ax=(1, 0, 0), foot=D2, wound='black', fill=0.75, brake=False, ribs=10, pitch=0.24)         # the reel with the pump's hose and hydraulics
        lathe(A, (48.9, -2.0, D2 + 0.10), (0, 0, 1), [(0.0, 0.42), (0.18, 0.46), (0.30, 0.34), (0.62, 0.34), (0.72, 0.42), (0.95, 0.42), (0.95, 0.30)], C['yellow'], seg(20)); acyl(A, (48.9, -2.0, D2 + 1.05), (48.9, -2.0, D2 + 1.55), 0.20, lambda z: C['hydr'], seg=seg(14)); acyl(A, (48.9, -2.0, D2 + 0.7), (48.9, -2.85, D2 + 0.7), 0.21, lambda z: C['bright'], seg=seg(16)); obox(A, (48.9, -2.0, D2 + 0.05), (0.6, 0, 0), (0, 0.6, 0), (0, 0, 0.05), C['galv'])      # the fish pump on its cradle
    # the foredeck's crane, its boom folded and laid down in a rest over the deck
    cx, cy = 53.9, -5.3; knuckle_crane(A, cx, cy, D2, 2.6, 172.0, 4.6, 6.0, 0.8, -60.0, s=0.44, col=0.46, head='mast', rest=(D2, 0.86))
    # on the forecastle: the windlass, the ventilators, the hatch, the raked foremast with its platforms, the masthead light on it
    windlass(A, 65.6, fd(65.6), y=1.25, r=0.40); small_hatch(A, 58.2, 1.9, fd(58.2), 0.9, 0.5)
    for sg in (1, -1): vent(A, 57.6, sg * 3.6, fd(57.6), 1.1, 0.18); vent(A, 63.4, sg * 3.4, fd(63.4), 0.8, 0.09, goose=True); bollard(A, 61.8, sg * 3.9, fd(61.8), along=(1, -sg * 0.2)); bollard(A, 69.4, sg * 1.55, fd(69.4), along=(1, -sg * 0.5))
    b = 61.6; z0 = fd(b); T = C['brim']; loft(A, [octa(b, 0, z0 - 0.02, 1.0, 0.45, 0.16), octa(b - 0.75, 0, 18.8, 0.72, 0.36, 0.14)], M, cap1=False); loft(A, [octa(b - 0.75, 0, 18.8, 0.72, 0.36, 0.14), octa(b - 1.55, 0, 22.3, 0.40, 0.26, 0.10)], T)
    platform(A, b - 1.95, b + 0.35, -1.25, 1.25, 18.9, h=0.95); platform(A, b - 2.25, b - 0.75, -0.80, 0.80, 22.32, h=0.85); acyl(A, (FM[0] - 0.25, 0, 22.3), (FM[0], 0, FM[1] - 0.12), 0.075, lambda q: M, seg=seg(12)); lamp(A, (FM[0], 0, FM[1]), 'lampW')
    # the green all-round light two metres over the white: rule 26 b, while she trawls (vessel3d.js lanterns 'trawlG'), on a pole abaft the white
    acyl(A, (FM[0] - 0.22, 0, 22.3), (FM[0] - 0.22, 0, FM[1] + 1.86), 0.055, lambda q: M, seg=seg(12)); acyl(A, (FM[0] - 0.22, 0, FM[1] + 1.84), (FM[0], 0, FM[1] + 1.84), 0.03, lambda q: M, seg=6); lamp(A, (FM[0], 0, FM[1] + 2.0), 'lampG')
    if fine():
        F.ladder(A, (b - 1.03, 0, z0 + 0.1), (b - 1.50, 0, 18.8), 0.4, C['galv'], side=(0, 1, 0), away=(-1, 0, 0)); F.ladder(A, (b - 1.50, 0, 18.95), (b - 1.98, 0, 22.2), 0.4, C['galv'], side=(0, 1, 0), away=(-1, 0, 0)); mast_cables(A, b - 1.03, z0 + 0.1, b - 1.95, 22.2, y=0.22)
        for sg in (1, -1): F.searchlight(A, (b + 0.1, sg * 0.8, 19.35), (1, 0, -0.2), 0.24, w, C['lens'], m_yoke=C['dark']); flood(A, (b - 1.9, sg * 0.9, 18.6), (-1, 0, -0.8), 1.4); flood(A, (b + 0.3, sg * 0.9, 18.6), (1, 0, -0.9), 1.4); whip(A, (b - 1.5, sg * 0.75, 22.32), 2.2); flood(A, (b - 2.2, sg * 0.4, 22.05), (-1, 0, -0.9))
        for sg in (1, -1): lashed(A, 61.8, sg * 3.9, fd(61.8), along=(1, -sg * 0.2)); chock(A, H, 63.0, sg, top(63.0)); eyes(A, [(x, sg * 2.6) for x in (59.6, 61.0, 63.8)], fd); air_head(A, 59.8, sg * 4.6, fd(59.8), 0.6)
    acyl(A, (71.6, 0, fd(71)), (71.6, 0, fd(71) + 2.3), 0.045, lambda q: w, seg=seg(8)); coil(A, 60.3, -2.0, fd(60.3)); coil(A, 67.9, 0.0, fd(67.9), 0.4)

def small_gear(A):
    """what the hands use on the fishing deck: the fire main, the control stands by the winches and the crane, the lashing eyes, the tanks' air
    pipes, bollards with their lines, the purse rings' bar, the brailer's pole, the bobbins and the spare floats"""
    if not fine(): return
    flat = lambda x: D2
    for sg in (1, -1):
        wash(A, H, 13.4 if sg < 0 else CX + 0.8, SA - 0.5, sg, flat); wash(A, H, 49.9, FC - 3.3, sg, flat); eyes(A, [(x, sg * 7.15) for x in (13.8, 15.4, 28.8, 31.0, 36.0, 41.0, 46.0)], D2); eyes(A, [(x, sg * 0.1) for x in (2.0, 5.0, 8.0, 11.0)], D2) if sg > 0 else None
        for x, y in ((13.3, 7.2), (26.0, 7.2), (48.4, 7.1), (53.2, 6.2)): air_head(A, x, sg * y, D2)
        valve(A, 22.2, sg * 7.1, D2); valve(A, 47.2, sg * 7.1, D2); chock(A, H, 24.8 if sg > 0 else 14.2, sg, top(20)); chock(A, H, 50.6, sg, top(50.6)); camera(A, (SA - 0.10, sg * 4.0, D3 - 0.36), (-1, -sg * 0.2, -0.5))
        for y in (1.6, 4.6, 6.7): flood(A, (SA - 0.14, sg * y, D3 - 0.38), (-1, 0, -0.8), 1.2)
        panel(A, (22.6, sg * 3.15 + (0.0 if sg > 0 else -0.35), D2), (-1, 0)); coil(A, 4.4, sg * 7.0, D2, 0.36, 0.03, 3, 'steel') if sg > 0 else None
    bollard(A, 11.8, 7.0, D2); lashed(A, 11.8, 7.0, D2); bollard(A, 48.6, 6.9, D2); lashed(A, 48.6, 6.9, D2); bollard(A, 52.7, -7.0, D2); lashed(A, 52.7, -7.0, D2)
    panel(A, (17.9, -5.6, D2), (-1, 0.6), levers=7); panel(A, (12.0, 5.05, D2), (-1, -0.2), levers=6); hoses(A, [(23.9, -3.4, D2 + 0.03), (22.4, -2.6, D2 + 0.03), (21.9, -3.2, D2 + 0.03)], n=4); hoses(A, [(23.6, 0.4, D2 + 0.03), (21.0, 0.0, D2 + 0.03), (17.4, -0.6, D2 + 0.03), (16.9, -5.4, D2 + 0.03)], n=4)
    # the ring bar: the purse rings threaded on a bar by the gallows, ready to go out with the net
    y = -6.35; [beam(A, (x, y, D2), (x, y, D2 + 1.05), 0.10, 0.10, C['galv'], up=(1, 0, 0)) for x in (19.35, 21.45)]; acyl(A, (19.2, y, D2 + 1.05), (21.6, y, D2 + 1.05), 0.045, lambda q: C['bright'], seg=10); [atorus(A, (19.6 + 0.085 * k, y, D2 + 0.93), (1, 0, 0.12 * (-1) ** k), 0.14, 0.018, lambda a: C['steel'], seg=14, rseg=6) for k in range(20)]
    for k in range(4): x = 15.2 + 0.95 * k; lathe(A, (x, 7.02, D2 + 0.46), (0, 0, 1), [(-0.44, 0.0), (-0.32, 0.26), (-0.10, 0.40), (0.10, 0.40), (0.32, 0.26), (0.44, 0.05), (0.55, 0.05), (0.55, 0.0)], C['orange' if k % 2 else 'yellow'], 18, caps=False)      # the pick-up buoys by the bulwark
    baskets(A, 13.4, 5.6, D2, 4); coil(A, 14.9, -5.2, D2, 0.4, m='orange'); coil(A, 13.8, -3.2, D2, 0.4); bottles(A, 26.6, 2.6, D2, 5, along=(0, 1)); locker(A, 26.0, 26.8, -2.9, -0.8, D2, 0.9)
    gangway(A, (31.0, 6.36, D2 + 0.9), (38.0, 6.36, D2 + 0.9))

def aft_top(A):
    """on the shelter deck: the funnel to port with the twin exhausts, the leaning mast on the centreline with the after masthead light"""
    M = C['mast']; T = C['brim']; G = Acc('g2')
    loft(A, [octa(25.6, 4.6, D3, 2.0, 1.45, 0.5), octa(24.6, 4.6, 19.2, 1.75, 1.25, 0.45)], C['white'], cap1=False); loft(A, [octa(24.6, 4.6, 19.2, 1.75, 1.25, 0.45), octa(24.15, 4.6, 20.9, 1.62, 1.15, 0.42)], T, cap1=False); loft(A, [octa(24.15, 4.6, 20.9, 1.62, 1.15, 0.42), octa(23.95, 4.6, 21.5, 1.56, 1.10, 0.4)], C['white'], cap1=False)
    loft(A, [octa(23.95, 4.6, 21.5, 1.56, 1.10, 0.4), octa(23.92, 4.6, 21.62, 1.60, 1.14, 0.4)], C['black'])
    for x, y, r, h in ((24.6, 4.15, 0.27, 1.15), (24.6, 5.05, 0.27, 1.15), (23.5, 4.35, 0.15, 0.8), (23.5, 4.9, 0.13, 0.8))[:4 if mid() else 2]:
        q = bend([(x, y, 21.4), (x - 0.1, y, 21.6 + h * 0.65), (x - 0.1 - h * 0.7, y, 21.6 + h)], r * 1.8, 6 if fine() else 2); sweep(A, q, r, C['steel'], seg(16)); d = (V(q[-1]) - V(q[-2])).normalized(); acyl(A, V(q[-1]) + d * 0.005, V(q[-1]) + d * 0.01, r * 0.88, lambda z: C['black'], seg=seg(14))
    W = Wall(A, G, (24.0, 3.15), (27.2, 3.15)); W.door(W.u(x=26.6), D3); W.louvre(W.u(x=25.2), D3 + 1.0, 0.9, 1.0)
    P = Wall(A, G, (27.2, 6.05), (24.0, 6.05)); P.louvre(P.u(x=26.2), D3 + 0.9, 1.1, 1.3); P.louvre(P.u(x=24.8), D3 + 0.9, 1.1, 1.3)
    loft(A, [octa(25.3, 0.35, D3, 1.05, 0.62, 0.24), octa(23.9, 0.17, 20.6, 0.82, 0.50, 0.2)], M, cap1=False); loft(A, [octa(23.9, 0.17, 20.6, 0.82, 0.50, 0.2), octa(22.75, 0, 25.4, 0.50, 0.34, 0.14)], T)
    platform(A, 21.3, 24.0, -1.45, 1.45, 23.2, h=0.95); platform(A, 21.5, 23.5, -0.85, 0.85, 25.42, h=0.85); acyl(A, (22.6, 0, 25.4), (TW[0], 0, TW[1] - 0.12), 0.09, lambda q: M, seg=seg(12), r1=0.055); lamp(A, (TW[0], 0, TW[1]), 'lampW')
    at = lambda z: 22.6 + (TW[0] - 22.6) * (z - 25.4) / (TW[1] - 25.4)
    for z, m in ((26.3, 'lampW'), (28.4, 'lampR')): lamp(A, (at(z) - 0.6, 0, z), m); acyl(A, (at(z), 0, z - 0.17), (at(z) - 0.6, 0, z - 0.17), 0.03, lambda q: M, seg=6)
    acyl(A, (22.0, 1.0, 23.2), (22.0, 1.0, 23.6), 0.10, lambda q: M, seg=seg(10)); radome(A, (22.0, 1.0, 23.6), 0.40); acyl(A, (22.0, -1.0, 23.2), (22.0, -1.0, 23.6), 0.10, lambda q: M, seg=seg(10)); radome(A, (22.0, -1.0, 23.6), 0.40)
    if fine():
        F.ladder(A, (26.35, 0.35, D3 + 0.1), (24.74, 0.17, 20.6), 0.4, C['galv'], side=(0, 1, 0), away=(1, 0, 0)); F.ladder(A, (24.74, 0.17, 20.6), (24.08, 0.08, 23.1), 0.4, C['galv'], side=(0, 1, 0), away=(1, 0, 0)); mast_cables(A, 24.30, D3 + 0.1, 23.10, 20.6, y=0.3)
        for sg in (1, -1): flood(A, (21.4, sg * 1.2, 22.9), (-1, 0, -1.1), 1.4); flood(A, (21.5, sg * 0.5, 25.15), (-1, 0, -1.2), 1.4); whip(A, (23.3, sg * 0.8, 25.42), 2.4); flood(A, (23.5, 4.6 + sg * 0.7, 21.2) if sg > 0 else (21.4, 0.0, 22.9), (-1, 0, -0.9))

def house():
    A = Acc('house'); G = Acc('glass'); w = C['white']; zt = HZ - 0.12
    prism(A, rplan(HX, HX1, -HY, HY, 0.6), D2, D3 - 0.18, w); st, po, af, fr = Wall(A, G, (HX, -HY), (HX1, -HY)), Wall(A, G, (HX1, HY), (HX, HY)), Wall(A, G, (HX, HY), (HX, -HY)), Wall(A, G, (HX1, -HY), (HX1, HY)); wx = (30.4, 32.0, 35.2, 36.8, 40.0, 41.6, 44.6)
    st.wins([st.u(x=x) for x in wx], D2 + 1.15, 0.72, 0.66); po.wins([po.u(x=x) for x in (40.0, 41.6, 44.6)], D2 + 1.15, 0.72, 0.66); po.wins([po.u(x=x) for x in (32.4, 34.4, 36.4)], D2 + 1.72, 0.72, 0.5)
    st.door(st.u(x=28.4), D2); po.door(po.u(x=28.4), D2, hinge=-1); st.door(st.u(x=46.4), D2, hinge=-1); po.door(po.u(x=46.4), D2); af.door(af.u(y=0.75), D2); fr.door(fr.u(y=-0.6), D2); fr.wins([fr.u(y=y) for y in (-4.6, -3.2, 3.2, 4.6)], D2 + 1.15, 0.76, 0.66)
    for W, xs in ((st, (29.4, 38.4, 45.4)), (po, (29.4, 38.8, 45.4)), (fr, ())): [W.lamp(W.u(x=x), D2 + 2.3) for x in xs]
    fr.lamp(fr.u(y=-1.7), D2 + 2.3); fr.lamp(fr.u(y=1.7), D2 + 2.3); af.lamp(af.u(y=1.9), D2 + 2.25); af.lamp(af.u(y=-1.9), D2 + 2.25)
    # the second house on the boat deck: its front sloping back, the bridge deck over it with its rail
    P0 = rplan(KX, KX1, -KY, KY, 0.8); n = len(P0); slope = lambda p: (p[0] - (1.4 if p[0] > KX1 - 1.0 else 0.0), p[1])
    for i in range(n):
        a, b = P0[i], P0[(i + 1) % n]; c, d = slope(a), slope(b); quad(A, [(a[0], a[1], D3), (b[0], b[1], D3), (d[0], d[1], zt), (c[0], c[1], zt)], w, (b[1] - a[1], -(b[0] - a[0]), 0))
    slant_wins(A, [(KX1, -KY + 0.8, D3), (KX1, KY - 0.8, D3), (KX1 - 1.4, KY - 0.8, zt), (KX1 - 1.4, -KY + 0.8, zt)], [1.0 + 1.325 * k for k in range(7)], 0.46, 0.80, 0.86)
    s2, p2, a2 = Wall(A, G, (KX, -KY), (KX1, -KY)), Wall(A, G, (KX1, KY), (KX, KY)), Wall(A, G, (KX, KY), (KX, -KY)); wy = (33.0, 34.4, 36.8, 38.2, 40.6, 42.0)
    s2.wins([s2.u(x=x) for x in wy], D3 + 1.05, 0.74, 0.74); p2.wins([p2.u(x=x) for x in wy], D3 + 1.05, 0.74, 0.74); s2.door(s2.u(x=31.0), D3); p2.door(p2.u(x=31.0), D3, hinge=-1); a2.door(a2.u(y=0.9), D3); a2.wins([a2.u(y=2.6), a2.u(y=-0.9)], D3 + 1.05, 0.72, 0.72)
    for W in (s2, p2): W.lamp(W.u(x=32.0), D3 + 2.15); W.lamp(W.u(x=39.4), D3 + 2.15)
    a2.lamp(a2.u(y=1.9), D3 + 2.15); a2.lamp(a2.u(y=-1.9), D3 + 2.15); a2.cabinet(a2.u(y=3.9), D3 + 0.6)
    BD = rplan(27.9, KX1 - 0.9, -KY - 1.35, KY + 1.35, 1.0); prism(A, BD, HZ - 0.20, HZ, C['trim'], bottom=C['ceil'], foot=False); cap(A, [(x, y, HZ) for x, y in BD], C['deck'], (0, 0, 1))
    if fine():
        for sg in (1, -1):
            for x in frange(KX + 0.4, KX1 - 2.4, 2.2):
                for e in (1, -1): A.poly([(x + 0.02 * e, sg * KY, HZ - 0.85), (x + 0.02 * e, sg * (KY + 1.15), HZ - 0.2), (x + 0.02 * e, sg * KY, HZ - 0.2)], w, (e, 0, 0))
    e = 0.07; xi, xo, yo = 27.9 + e, KX1 - 0.9 - e, KY + 1.35 - e; rail(A, [(xi, -3.35, HZ), (xi, -yo + 0.9, HZ), (xi + 0.9, -yo, HZ), (xo - 0.9, -yo, HZ), (xo, -yo + 0.9, HZ), (xo, yo - 0.9, HZ), (xo - 0.9, yo, HZ), (xi + 0.9, yo, HZ), (xi, yo - 0.9, HZ), (xi, -2.45, HZ)])
    stair(A, (25.95, -2.9, D3), (27.92, -2.9, HZ))
    for sg in (1, -1):
        for y in (KY + 0.9,): acyl(A, (28.6, sg * y, D3), (28.6, sg * y, HZ - 0.2), 0.08, lambda q: w, seg=seg(10))
    q = wheelhouse(A, G, WX0, WX1, WY, WF, WS, WH, a=3.4, e=2.6, lean=(0.60, 0.30, 0.34), brim=(0.95, 0.55, 0.65), hf=0.42, slope=(1.6, 0.62), pitch=1.4, doors=((1, 32.9, 33.75), (-1, 32.9, 33.75))); zr = q['zr']; ladder(A, WX0 - 0.10, 4.2, HZ, q['zt'], (-1, 0, 0)); side_lights(A, *SL)
    # on the roof: the sculpted radar mast, two raked plates that meet under the platform, the great domes on its wings, the pole over it
    mx = 36.6; T = C['brim']
    for sg in (1, -1): loft(A, [octa(mx + 0.3, sg * 1.75, zr - 0.02, 1.35, 0.36, 0.15), octa(mx - 0.75, sg * 1.15, zr + 2.3, 0.90, 0.30, 0.13)], C['mast'], cap1=False)
    z1 = zr + 2.55; loft(A, [[(mx + dx * a, dy * b, z) for dx, dy in ((-2.3, -1.6), (-1.6, -2.9), (0.5, -2.9), (1.1, -1.6), (1.1, 1.6), (0.5, 2.9), (-1.6, 2.9), (-2.3, 1.6))] for z, a, b in ((zr + 2.28, 0.86, 0.90), (z1, 1.0, 1.0))], C['trim'], cap0=True); platform(A, mx - 2.0, mx + 0.95, -2.6, 2.6, z1 + 0.16)
    z1 += 0.16
    for sg in (1, -1): acyl(A, (mx - 0.75, sg * 1.75, z1), (mx - 0.75, sg * 1.75, z1 + 0.5), 0.18, lambda z: C['mast'], seg=seg(14)); radome(A, (mx - 0.75, sg * 1.75, z1 + 0.5), 0.80)
    tower(A, [(z1, mx - 0.55, 0, 0.62, 0.46), (z1 + 2.7, mx - 1.25, 0, 0.36, 0.30)], 'brim', 0.14); z2 = z1 + 2.7; platform(A, mx - 2.1, mx - 0.1, -0.95, 0.95, z2, h=0.85); acyl(A, (mx - 1.25, 0, z2), (mx - 1.4, 0, 28.1), 0.06, lambda z: C['mast'], seg=seg(10))
    if mid(): scanner(A, (mx + 0.45, 0, z1), 2.9); scanner(A, (mx - 0.45, 0.0, z2), 2.0, turn=65); scanner(A, (WX1 - 3.0, 2.4, zr), 1.9, turn=-35)
    for W, c in ((s2, True), (p2, False)):
        d = [W.u(x=31.0)]; W.fit(D3, HZ - 0.2, d, u1=W.L - 1.9, keep=[tuple(sorted((W.u(x=35.0), W.u(x=36.2))))]); W.drain(W.u(x=32.4), D3, HZ - 0.15); W.drain(W.u(x=39.9), D3, HZ - 0.15)
    st.fit(D2, D3 - 0.2, [st.u(x=28.4), st.u(x=46.4)], keep=[(st.u(x=33.0), st.u(x=34.2)), (st.u(x=42.5), st.u(x=43.7))]); po.fit(D2, D3 - 0.2, [po.u(x=28.4), po.u(x=46.4)], keep=[(po.u(x=43.7), po.u(x=42.5)), (po.u(x=38.3), po.u(x=30.6))]); fr.fit(D2, D3 - 0.2, [fr.u(y=-0.6)], u0=0.9, u1=11.5); a2.fit(D3, HZ - 0.2, [a2.u(y=0.9)], u0=0.9, u1=a2.L - 0.5, keep=[(a2.u(y=4.4), a2.u(y=3.4)), (a2.u(y=-3.2), a2.u(y=-4.4))])
    st.hydrant(st.u(x=38.9), D2); s2.hydrant(s2.u(x=43.2), D3)
    roof_gear(A, q, WX1 - 4.6, y=1.1); mast_cables(A, mx - 1.0, z1 + 0.1, mx - 1.62, z2)
    if fine():
        ladder(A, mx - 1.30, 1.35, zr + 0.1, z1, (-1, 0, 0), w=0.36); ladder(A, mx - 1.45, 0, z1, z2, (-1, 0, 0), w=0.36)
        for sg in (1, -1):
            whip(A, (mx - 1.9, sg * 2.5, z1), 4.0); whip(A, (mx - 1.4, sg * 0.5, z2 + 0.85), 1.6); whip(A, (33.0, sg * 3.9, zr), 3.4); F.gps(A, (mx + 0.8, sg * 2.4, z1), C['mast'], m_post=C['mast'])
            F.searchlight(A, (WX1 - 0.9, sg * 2.0, zr + 0.5), (1, 0, -0.12), 0.25, w, C['lens'], m_yoke=C['dark']); flood(A, (WX1 - 0.6, sg * 0.8, zr + 0.18), (1, 0, -0.7), 1.4); flood(A, (WX1 - 2.6, sg * 3.7, zr + 0.18), (0.6, sg * 0.6, -0.7), 1.4); flood(A, (WX0 + 0.3, sg * 2.4, zr + 0.18), (-1, 0, -0.7), 1.4); flood(A, (WX0 + 0.3, sg * 3.9, zr + 0.18), (-1, sg * 0.3, -0.7), 1.4)
            camera(A, (28.05, sg * 4.4, HZ - 0.36), (-1, sg * 0.1, -0.5)); eyes(A, [(x, sg * 6.45) for x in (33.0, 35.0, 37.0, 39.0, 41.0)], HZ); eyes(A, [(x, sg * 6.9) for x in (30.2, 33.4, 36.6, 39.8, 43.0, 46.2)], D3)
    aft_top(A); return [A.done(30)], [G.done(30)]

def under():
    if not mid(): return []
    A = Acc('under'); skeg(A, H, 6.3, 20.0, -0.02, 0.36, 5.6, 2.45); screw(A, H, 5.4, 2.45, 2.15, blades=4, rud=(3.1, 0.12, 0.30, 4.6)); bilge_keel(A, H, 21.0, 46.0, 1.25, 0.45); tunnel(A, H, 57.6, 2.9, 0.98); tunnel(A, H, 10.4, 3.4, 0.80)
    if fine():
        for sg in (1, -1):
            for x in (14.0, 22.0, 30.0, 38.0, 46.0): p, n, t = H.surf(x, 4.0, sg); F.anode(A, p, n, t, C['anode'])
    return [A.done(35)]

def build(fine_=True):
    if not fine_: LV[0] = 0
    s = hull() + stern() + decks() + deck_gear() + under(); h, g = house()
    if not fine_: LV[0] = 2
    return [q for q in s + h if q], [q for q in g if q]

to_game, to_game_n = frame(WL, XM)
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; pi = math.pi; R = lambda v: round(v, 4)
    hw = lambda sg: {'fair':G(*H.at(66.45, 12.1, sg, 0.03)), 'pipe':G(67.7, sg * 1.25, fd(67.7) + 0.05)}; work = lambda x, y, z: [G(x, y, z), [1, 0.95, 0.85], 'work']
    door = lambda x, y, z, ix, iy, to, h: {'at':G(x, y, z), 'w':0.8, 'h':1.95, 'in':G(ix, iy, z), 'to':to, 'hinge':h}
    return {'bower':dict(hw(-1), kind='hall', kg=2400, gypsy=G(65.6, -1.25, fd(65.6) + 1.02), side=1, deck=True, spare=hw(1)),
            'eye':G(42.8, -1.0, WF + 1.75), 'skipperAt':G(42.4, -1.0, WF), 'hp':-0.10, 'fov':58,
            'crewSpots':[G(8.6, -0.2, D2) + [1.57], G(17.2, -2.3, D2) + [0.0], G(13.6, -4.4, D2) + [3.14], G(21.4, 5.9, D2) + [0.0]],
            'lights':[[G(FM[0], 0, FM[1]), [1, 0.95, 0.85], 'masthead'], [G(TW[0], 0, TW[1]), [1, 0.95, 0.85], 'masthead2'], [G(*SL), [1, 0.12, 0.1], 'port'], [G(SL[0], -SL[1], SL[2]), [0.1, 1, 0.35], 'stbd'], [G(*SN), [1, 0.95, 0.85], 'stern'],
                      [G(22.6 - 0.11 - 0.6, 0, 26.3), [1, 0.95, 0.85], 'fishW'], [G(22.6 - 0.375 - 0.6, 0, 28.4), [1, 0.12, 0.1], 'fishR'], work(0.9, 4.0, 18.5), work(0.9, -4.0, 18.5), work(SA - 0.2, 4.6, D3 - 0.4), work(SA - 0.2, -4.6, D3 - 0.4), work(59.6, 0, 18.6)],
            # (the first door is the one the hands come out of to the work: aft, on the working deck)
            'doors':[door(HX - 0.03, 0.75, D2, HX + 1.0, 0.75, 'mess', 'port'), door(28.4, -HY - 0.03, D2, 28.4, -HY + 1.0, 'mess', 'aft'), door(28.4, HY + 0.03, D2, 28.4, HY - 1.0, 'mess', 'aft'), door(46.4, -HY - 0.03, D2, 46.4, -HY + 1.0, 'mess', 'fwd'), door(46.4, HY + 0.03, D2, 46.4, HY - 1.0, 'mess', 'fwd'), door(HX1 + 0.03, -0.6, D2, HX1 - 1.0, -0.6, 'mess', 'stbd'),
                     door(CX + 0.03, 5.5, D2, CX - 0.8, 5.5, 'casing', 'port'), door(CX + 0.03, -5.5, D2, CX - 0.8, -5.5, 'casing', 'stbd'), door(FC - 0.03, 1.5, D2, FC + 1.0, 1.5, 'casing', 'port'), door(FC - 0.03, -1.5, D2, FC + 1.0, -1.5, 'casing', 'stbd'),
                     door(31.0, -KY - 0.03, D3, 31.0, -KY + 1.0, 'mess', 'aft'), door(31.0, KY + 0.03, D3, 31.0, KY - 1.0, 'mess', 'aft'), door(33.32, -WY - 0.03, WF, 33.32, -WY + 1.0, 'helm', 'aft'), door(33.32, WY + 0.03, WF, 33.32, WY - 1.0, 'helm', 'aft')],
            'nameHouse':brim_name(G, WX0, WX1, WY, WH, 3.4, 2.6, (0.60, 0.30), (0.95, 0.55), 0.42),
            'names':[strip(G, H, 1, 53.6, 61.8, lambda x: edge(x) - 1.75, lambda x: edge(x) - 0.65), strip(G, H, -1, 53.6, 61.8, lambda x: edge(x) - 1.75, lambda x: edge(x) - 0.65), across(G, XA - 0.03, 3.6, -3.6, 10.6, 11.6)],
            'deck':{'y':round(D2 - WL, 3), 'z':round(-(14.0 - XM), 3)}, 'gw':round(BZ - WL, 3), 'stern':round(XM - XA, 3), 'bow':round(-(XF - XM), 3), 'side':HB, 'beam':15.5, 'pl':30.0, 'rl':5.9, 'open':False, 'hand':False,
            'pole':G(0.2, 0, 19.98), 'hauler':G(20.4, -7.3, D2 + 1.0), 'filler':G(29.6, 7.1, D2 + 0.4), 'exhaust':G(23.8, 4.6, 22.8),
            'stairs':[{'from':G(SA - 2.35, -1.2, D2), 'to':G(SA + 0.42, -1.2, D3)}, {'from':G(25.55, -2.9, D3), 'to':G(28.35, -2.9, HZ)}, {'from':G(FC - 2.15, -3.4, D2), 'to':G(FC + 0.45, -3.4, fd(FC))}, {'from':G(FC - 2.15, 4.6, D2), 'to':G(FC + 0.45, 4.6, fd(FC))}],
            'kit':{'raft':[G(29.9, 5.75, HZ) + [R(pi / 2)], G(29.9, -5.75, HZ) + [R(pi / 2)]], 'mob':G(25.7, -5.55, D3) + [0, 1, 0],
                   'buoys':[G(33.6, -HY - 0.02, D2 + 0.62) + [R(pi / 2)], G(29.9, HY + 0.02, D2 + 1.4) + [R(-pi / 2)], G(43.1, -HY - 0.02, D2 + 1.4) + [R(pi / 2)], G(43.1, HY + 0.02, D2 + 1.4) + [R(-pi / 2)], G(35.6, -KY - 0.02, D3 + 1.35) + [R(pi / 2)], G(35.6, KY + 0.02, D3 + 1.35) + [R(-pi / 2)], G(KX - 0.02, -3.8, D3 + 1.35) + [0], G(HX1 + 0.02, -2.2, D2 + 1.45) + [R(pi)]]},
            'trawl':{'door':G(GX, GY, GZ), 'doorW':DOOR_W, 'doorH':DOOR_H, 'rampTop':G(XA + 1.5, DP, 13.75), 'rampFoot':G(XA + 0.3, DP, 13.72), 'drum':G(DR[0], DP, DR[1]), 'winch':G(*WN), 'block':G(0.1, 1.4, 18.0)},
            'seine':{'bin':G((BN[0] + BN[1]) / 2, (BN[2] + BN[3]) / 2, D2 + 1.0), 'stern':G(XA + 0.3, -DP, 13.79), 'block':G(*PB), 'purse':G(PU[0], PU[1] - 0.45, PU[2]), 'side':G(20.4, -HB, WL)}}

def check():
    out = []; H.check(out, 75.0, 15.5, 5000); lantern_rules(out, H, (FM[0], 0, FM[1]), (TW[0], 0, TW[1]), SL, SN, 75.55, 15.5, lambda x: D2)
    warp = lambda x: (WN[2] + 0.7) + (GZ + 0.55 - WN[2] - 0.7) * (WN[0] - x) / (WN[0] - GX)
    out.append(('varpen går klar: %.2f m under skjermdekkets underkant, %.2f m over akterhusene' % (D3 - 0.22 - warp(SA), warp(CX) - CZ), D3 - 0.22 - warp(SA) > 0.02 and warp(CX) - CZ > 1.0)); out.append(('høyeste punkt %.2f m over vannet (air 22,15)' % (TW[1] + 0.17 - WL), TW[1] + 0.17 - WL <= 22.15)); out.append(('fritt under skjermdekket %.2f m' % (D3 - 0.22 - D2), D3 - 0.22 - D2 >= 1.95)); return report(out)

def parts(): return trawl_parts(to_game)
def render_only():
    out = []
    for sg in (1, -1): d = trawl_door(); d.location = (GX, sg * GY, GZ - 0.70); d.rotation_euler = (0, 0, 0 if sg > 0 else math.pi); out.append(d)
    n = netroll(); n.location = (DR[0], DP, DR[1]); return out + [n]

EYE = (42.8, 1.0, WF + 1.75); ZC = D2; K5 = ((21.2, 5.8, D2 + 6.6), (5.0, -1.2, D2))
CLOSE = [('deck', (21.6, 1.0, 26.0), (6.0, -0.8, 12.6), 26, True, False), ('stern', (-28.0, -11.0, 18.0), (0.0, 0.0, 15.2), 40, True, False), ('winch', (4.5, -8.5, 20.0), (20.0, 0.0, 13.6), 26, True, False), ('fore', (72.0, -20.0, 30.0), (54.0, 0, 14.0), 42, True, False), ('house', (66.0, -30.0, 25.0), (38.0, 0, 18.0), 42, True, False), ('aftq', (2.0, 24.0, 30.0), (24.0, 0, 17.0), 35, True, False), ('bow', (98.0, -22.0, 12.0), (62.0, 0, 11.5), 45, True, False), ('purse', (16.0, -22.0, 20.0), (19.0, -4.0, 13.6), 40, True, False)]
CLOSE += K.views(type('m', (), dict(XA=XA, XF=XF, WL=WL)))

if __name__ == '__main__': K.run(sys.modules[__name__], 'not75', 'pelagisk', 'purse seiner and pelagic trawler 75 m', 75.0, 15.5, 7.5, (34.0, 15.0, 82.0), parts)
