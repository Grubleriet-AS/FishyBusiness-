"""The 38.55 m purse seiner and Danish seiner (ringnot38), built on the ocean fleet's shared parts (havkit.py) in Jonas' round of 24.12.2026
(«Den eneste båten jeg er ganske fornøyd med er kystnotbåten 38, men selv denne vil jeg forbedre»). Her lines, her measures and her look
are the pilot model's: the build report and the side photograph measured on 30.10.2026 (docs/skipsmodeller/sulebas-pilot-grunnlag.md kap.
4.0): the sheer, the stem, the white stripe, the blue band under the roof, the closed net bin aft, the open working deck along the
starboard side and the casing to port of it. What is new is how the work goes through her (docs/skipsmodeller/havflaaten-grunnlag.md):

  the purse wires run from the purse winch on the casing's deck over the two blocks of the gallows at the starboard rail; the net winch
  with its three rollers beside it takes the net in over the rail and sends it aft along the side into the net chute; the net crane's
  power block draws it up through the chute's mouth and lays it down in the bin, corks to port and leads to starboard, where the crew
  stand and stack it; the seine goes out again over the rollers on the stern. The fish pump goes over the side in the fore crane, and
  the strainer box between the house and the forecastle parts the fish from the water, over the tanks' hatches. The two drums on the
  forecastle's house hold the seine ropes when she fishes with the Danish seine.

The net, the rafts and the lifebuoys are the game's (anchors.seine, kit); the winches, the cranes and the rescue boat are the ship's.
No real name, mark, logo or maker's name goes into the model. Exterior only.

    python3.11 tools/boats/ringnot38.py check | fast | dry | export
Frame: x forward from the transom's after face, y to port, z up from the base line; the waterline is z = 3.85."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import havkit as K
from havkit import *
from havkit import C

WL = 3.85; XA, XF = 0.0, 38.55; XM = XF / 2; HB = 4.75
ZS = [(-1.0, 7.42), (XA, 7.39), (2.0, 7.25), (4.0, 7.12), (6.0, 6.97), (8.0, 6.86), (10.0, 6.72), (12.0, 6.65), (14.0, 6.57), (15.5, 6.54), (17.0, 6.56), (18.2, 6.60), (20.0, 6.69), (22.0, 6.75),
      (24.0, 6.89), (26.0, 7.05), (28.0, 7.25), (30.0, 7.43), (32.5, 7.66), (34.5, 7.80), (36.4, 7.97), (37.7, 8.13), (XF, 8.25)]
def interp(T, x):
    if x <= T[0][0]: return T[0][1]
    for (a, u), (b, v) in zip(T, T[1:]):
        if x <= b: return u + (v - u) * (x - a) / (b - a)
    return T[-1][1]
z_sh = lambda x: interp(ZS, x)                                                    # the shelter deck: the working deck to starboard, the bin's floor
ZB = [(8.0, 8.68), (10.0, 8.62), (12.0, 8.54), (15.0, 8.44), (17.0, 8.49), (19.0, 8.55), (21.0, 8.61), (23.0, 8.70), (25.0, 8.84), (28.0, 8.95), (32.5, 9.08), (36.0, 9.14), (XF, 9.18)]
ZD = [(6.0, 8.66), (10.0, 8.56), (12.0, 8.48), (15.0, 8.40), (17.0, 8.43), (19.0, 8.49), (21.0, 8.55), (23.0, 8.61), (25.0, 8.66), (30.0, 8.70), (XF, 8.72)]
z_dk = lambda x: interp(ZD, x)                                                    # the upper deck: the casing's top and the forecastle
def top(x, sg=1):
    if sg > 0: return 9.85 + (interp(ZB, x) - 9.85) * ss(6.7, 7.7, x)
    lo = z_sh(x) + 0.35; return 9.85 + (lo - 9.85) * ss(5.6, 7.7, x) if x < 16 else lo + (interp(ZB, x) - lo) * ss(25.7, 27.0, x)
XB, FC = 6.42, 26.0                             # the bin's fore wall, the forecastle's after bulkhead over the working deck
HX, HX1, HY, HZ = 11.73, 20.35, 3.35, 11.05     # the deckhouse, the bridge deck
YC = -0.60                                      # the casing's starboard wall forward of the house
WX0, WX1, WY, WS, WH = 11.21, 20.80, 3.90, 11.95, 13.18
CH = ((9.70, -4.72, 13.05), (12.30, -4.72, 9.35), (10.65, -4.72, 11.6))           # the net chute: mouth, foot, its bend
NC = (7.16, 3.20); PB = (9.70, -4.72, 15.50)    # the net crane's foot, where its power block hangs
NW = (21.70, -4.08)                             # the net winch at the rail
GAL = (23.30, -4.46); PUR = (22.65, 23.95)      # the purse gallows, the purse winch's two drums
BOX = (22.10, 23.90, -2.80, -1.48)              # the strainer box
MB = (6.78, 10.28, 1.50)                        # the rescue boat: from, to, its middle
FM = (29.97, 17.69); SL = (14.5, 4.20, 13.97); SN = (0.35, 1.5, 11.60); FL = (20.0, 22.1)

STRIPE = [(2.7, 5.57), (4.6, 5.47), (6.5, 5.36), (8.3, 5.25), (10.2, 5.13), (12.05, 5.03), (13.9, 4.96), (15.8, 4.92), (17.65, 4.93), (19.5, 4.96), (21.4, 4.98), (23.2, 5.02), (25.1, 5.08), (27.0, 5.17), (28.8, 5.23), (30.5, 5.30)]
st = lambda x: interp(STRIPE, x)
AFZ, BTZ = WL + 0.20, WL + 0.33
def paint(c, sg):
    x, z = c.x, c.z
    if z > z_sh(x): return C['white']
    if 4.35 < x < 27.35 and st(x) - 0.33 < z < st(x): return C['stripe']
    if z < AFZ: return C['af']
    if z < BTZ: return C['stripe']
    return C['hull']

H = Hull(WL=WL, XA=XA, XF=XF, XN=37.15, X_ENT=28.0,
    LOW=[(XA, 3.40), (1.0, 3.35), (2.2, 3.28), (3.8, 3.05), (5.5, 1.95), (7.5, 0.95), (9.5, 0.36), (11.5, 0.09), (13.5, 0.0), (28.0, 0.0)],
    HBW=[(XA, 3.55), (1.5, 4.05), (4.0, 4.50), (8.0, 4.72), (28.0, 4.72)], HBD=[(XA, 4.15), (0.6, 4.45), (1.5, 4.64), (3.0, 4.74), (28.0, HB)],
    NX=[(XA, 2.0), (3.0, 2.3), (6.0, 2.7), (10.0, 3.3), (28.0, 3.4)], ZS=ZS,
    STEM=[(0.0, 32.4), (0.5, 33.3), (1.2, 34.1), (2.0, 34.6), (3.0, 34.95), (WL, 35.2), (4.6, 35.45), (5.5, 35.95), (6.36, 36.43), (7.22, 37.0), (8.2, 37.75), (9.18, XF)],
    PW=[(0.0, 1.25), (2.0, 1.4), (WL, 1.75), (6.6, 2.6), (9.3, 3.0)], BULB=[(29.5, -0.40, 1.30, 2.05), (30.8, 0.55, 1.50, 2.05), (31.8, 1.02, 1.74, 2.05), (32.8, 1.28, 1.86, 2.05), (33.8, 1.38, 1.90, 2.05), (34.6, 1.40, 1.90, 2.07), (35.4, 1.38, 1.86, 2.10)], KF=0.70, step=0.36,
    top=top, mat=paint, lines=[(lambda x: AFZ, 3), (lambda x: BTZ, 1), (lambda x: st(x) - 0.33, 4), (st, 1), (z_sh, 5)], NTOP=5, xtra=[5.6 + 0.19 * k for k in range(12)] + [25.7 + 0.2 * k for k in range(8)] + [4.35, 27.35], bands=(AFZ, BTZ))
hb = H.y; yi = lambda x, z: H.y(x, z) - 0.10

def colours():
    palette(hull=(0.06, 0.20, 0.55), af=(0.40, 0.07, 0.08), trim=(0.92, 0.92, 0.90), white=(0.91, 0.91, 0.89), deck=(0.42, 0.44, 0.44), accent=(0.92, 0.70, 0.10), machine=(0.72, 0.74, 0.75), rope=(0.16, 0.46, 0.22), hydr=(0.08, 0.20, 0.55))
    C['brim'] = mat('brim', (0.07, 0.24, 0.62), 0.5, zone=1); C['tarp'] = mat('tarp', (0.07, 0.20, 0.55), 0.3)          # (the bands follow the hull's paint, as on the pilot model)

SD = (6.65, 7.55, 7.28, 8.38)                   # the pilot's door in the port side
def holes():
    out = []; g = lambda x0, x1: (x0, x1)
    for sg in (1, -1):
        out.append((sg, 30.70, 32.30, 7.10, 8.02, 0.12, 'pocket', 0.55)); out += [(sg, 31.0 + 0.42 * k, 31.22 + 0.42 * k, 4.42, 4.64, 0.11, 'box', 0.1) for k in range(4)]
        out += [(sg, a, b, 8.74 if a < 30 else 8.70, 8.92, 0.09, 'thru', 0.1) for a, b in ((29.70, 30.16), (34.30, 34.76))]
        out += [(sg, 4.15 - 0.45 * k - 0.07, 4.15 - 0.45 * k + 0.07, 4.62, 5.12, 0.03, 'box', 0.12) for k in range(4)]
        out += [(sg, a, b, 5.76, 6.05, 0.06, 'louvre', 0.25) for a, b in ((26.15, 27.10), (23.87, 24.84), (22.84, 23.70), (21.33, 22.14), (20.40, 21.16), (9.90, 10.60), (8.60, 9.30))]
        out += [(sg, 7.75, 8.17, 6.55 - 0.38 * k, 6.65 - 0.38 * k, 0.02, 'box', 0.12) for k in range(5) if not 5.0 < 6.6 - 0.38 * k < 5.32]
    out += [(1, a, b, z, z + 0.70, 0.08, 'glass', 0.05) for a, b, z in ((13.03, 13.46, 7.22), (13.92, 14.36, 7.22), (9.35, 9.78, 7.38), (10.04, 10.47, 7.38), (16.9, 17.33, 7.22), (18.0, 18.43, 7.22), (22.2, 22.63, 7.40), (23.3, 23.73, 7.40))]
    out += [(1, 25.75, 27.05, 7.62, 8.42, 0.22, 'box', 0.9), (-1, 27.55, 28.75, 7.68, 8.44, 0.22, 'box', 0.9), (1, SD[0], SD[1], SD[2], SD[3], 0.06, 'cut', 0.04)]
    out += [(1, x - 0.13, x + 0.13, 8.86, 9.12, 0.06, 'thru', 0.1) for x in (0.7, 1.15, 1.6, 2.05, 2.5, 2.95, 3.4)] + [(-1, x - 0.36, x + 0.36, z_sh(x) + 0.03, z_sh(x) + 0.21, 0.06, 'thru', 0.1) for x in (8.6, 10.8, 13.0, 15.2, 17.4, 19.6, 25.0)]
    return out
STREAK = [(x, -1, z_sh(x) + 0.02, 0.22) for x in (8.6, 13.0, 17.4, 19.6)] + [(31.5, 1, 7.1, 0.34), (31.4, -1, 7.1, 0.34), (10.2, 1, 5.76, 0.24), (22.0, -1, 5.76, 0.26), (3.5, 1, 4.6, 0.2), (26.6, 1, 5.76, 0.26)]

def hull():
    o = H.build(); A = Acc('hulltrim'); w = C['white']; Hs = holes(); L = [h for h in Hs if fine() or h[6] in ('thru', 'pocket') and h[1] > 6 or h[1] in (25.75, 27.55)] if mid() else []; I = Acc('inside')
    for sg in (1, -1): H.inside(I, 0.1, XB, sg, z_sh, lambda x: top(x, sg), knees=1.05); H.inside(I, FC, XF - 0.25, sg, z_dk, lambda x: top(x, sg), knees=1.6, pipe=0.045)
    H.inside(I, XB, FC, -1, z_sh, lambda x: top(x, -1), pipe=0.05); H.inside(I, XB, FC, 1, z_dk, lambda x: top(x, 1), pipe=0.05); H.transom_in(I, z_sh(0.1), 9.85)
    ins = I.done(35)
    if L: H.cut(o, L, others=[ins])
    H.line(A, None, L, lambda x, z: w if z > z_sh(x) else C['hull'])
    if fine(): tint(o, hull_wear(WL, AFZ, STREAK, scuff=(0.5, 2.6)))
    for sg in (1, -1):
        H.strake(A, 0.2, 29.0, lambda x: st(x) - 0.50, sg, C['hull'], 0.08) if mid() else None
        # (no strake along the sheer: her side is smooth where the net runs over the rail)
        for a, b in ((2.58, 3.11), (3.16, 3.68), (3.78, 4.26), (27.44, 28.11), (28.25, 28.88), (29.07, 29.64)):                     # the stripe runs out in dashes at both ends
            s = 0.10 if a > 20 else -0.10
            if mid(): H.patch(A, [(a, st(a) - 0.33), (b, st(b) - 0.33), (b + s, st(b)), (a + s, st(a))], sg, C['stripe'], 0.007)
        if mid(): [H.patch(A, [(a, 6.75), (a + 0.4, 6.75), (a + 0.52, 7.25), (a + 0.12, 7.25)], sg, C['stripe'], 0.007) for a in (33.4, 33.95, 34.5)]
    if fine():                                                                     # the pilot's door in its recess
        x0, x1, z0, z1 = SD; P = lambda x, z, d: V((x, hb(x, z) - d, z)); q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        for (a, b), (c, d), n in zip(q, q[1:] + q[:1], ((0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0))): A.poly([P(a, b, 0.03), P(c, d, 0.03), P(c, d, 0.40), P(a, b, 0.40)], C['inner'], n)
        A.poly([P(x, z, 0.40) for x, z in q], C['inner'], (0, 1, 0)); obox(A, P((x0 + x1) / 2, (z0 + z1) / 2, 0.36), (0.36, 0, 0), (0, 0.03, 0), (0, 0, 0.48), w); [acyl(A, P(x1 - 0.16, z, 0.33), P(x1 - 0.16, z, 0.27), 0.025, lambda t: C['steel'], seg=8) for z in (z0 + 0.25, z0 + 0.55, z0 + 0.85)]
    seams(A, H, [2.4, 6.2, 12.4, 19.9, 25.6, 29.4], BTZ + 0.05, lambda x: z_sh(x) - 0.22, [(lambda x: st(x) - 0.62, 8.5, 28.5)], keep=lambda x, z, sg: not any(h[0] == sg and h[1] - 0.12 < x < h[2] + 0.12 and h[3] - 0.12 < z < h[4] + 0.12 for h in Hs) and not (4.2 < x < 27.5 and st(x) - 0.36 < z < st(x) + 0.03))
    marks(A, H, lambda z: H.x_stem(z) - 0.62, 1.6, 3.4, 5.0, thr=(33.4, 6.0), bulb=30.35, zm=4.62)
    # the ladder up the transom, the stern's rollers and the frame with the stern light on it
    zt = 9.85 + 0.05; ladder(A, -0.02, 3.15, WL + 0.35, 9.80, (-1, 0, 0), m='steel')
    if mid():
        for a, b in ((-3.7, -1.55), (-1.35, 0.45)):
            acyl(A, (0.06, a, zt + 0.23), (0.06, b, zt + 0.23), 0.19, lambda q: C['rubber'], seg=seg(20)); [obox(A, (0.06, y, zt + 0.13), (0.10, 0, 0), (0, 0.03, 0), (0, 0, 0.16), C['steel']) for y in (a - 0.05, b + 0.05)]
            if fine(): [acyl(A, (0.06, y - 0.02, zt + 0.23), (0.06, y + 0.02, zt + 0.23), 0.205, lambda q: C['dark'], seg=20) for y in frange(a + 0.2, b - 0.2, 0.3)]
        for x0, x1 in ((0.75, 2.65), (2.85, 4.75)):                                 # and over the quarter, where the lead line runs out
            y = lambda x: -(hb(x, 9.8) - 0.05); acyl(A, (x0, y(x0), zt + 0.23), (x1, y(x1), zt + 0.23), 0.17, lambda q: C['rubber'], seg=seg(18)); [obox(A, (x, y(x), zt + 0.12), (0.03, 0, 0), (0, 0.10, 0), (0, 0, 0.15), C['steel']) for x in (x0 - 0.05, x1 + 0.05)]
        a = (SN[0], SN[1], SN[2] - 0.13); [acyl(A, p, a, 0.045, lambda q: C['galv'], seg=seg(8)) for p in ((0.06, 0.75, zt), (0.06, 2.25, zt), (1.5, 1.5, 7.3))]; acyl(A, (0.12, 0.98, 10.4), (0.12, 2.02, 10.4), 0.03, lambda q: C['galv'], seg=seg(8))
    lamp(A, SN, 'lampW', 0.08, 0.2)
    return [o, ins, A.done(30)]

def decks():
    """the bin aft, the working deck to starboard, the casing with its deck, the forecastle; the walls between them and what hangs on the walls"""
    A = Acc('decks'); G = Acc('g1'); w = C['white']; lo, hi = -9.0, 9.0
    H.deck(A, 0.1, XB, z_sh, C['work'], inset=0.09); H.deck(A, XB, HX1, z_sh, C['work'], inset=0.09, ylim=(lo, -HY)); H.deck(A, HX1, FC, z_sh, C['work'], inset=0.09, ylim=(lo, YC))
    H.deck(A, XB, HX, z_dk, C['deck'], inset=0.09, ylim=(-HY, hi)); H.deck(A, HX, HX1, z_dk, C['deck'], inset=0.09, ylim=(HY - 0.02, hi)); H.deck(A, HX1, FC, z_dk, C['deck'], inset=0.09, ylim=(YC, hi)); H.deck(A, FC, XF - 0.3, z_dk, C['deck'], inset=0.09, cuts=[(27.4, 31.2, -2.0, 2.0)])
    # the walls: the bin's fore wall with the way through from the working deck, the casing's side, the house's front, the forecastle's bulkhead
    y1 = -(yi(XB, 8.0)); gp = (-4.38, -3.62); zw = lambda y: z_dk(XB)
    quad(A, [(XB, 3.0, z_sh(XB)), (XB, -HY, z_sh(XB)), (XB, -HY, zw(0)), (XB, 3.0, zw(0))], w, (-1, 0, 0))
    if mid():
        for a, b in ((-HY, gp[1]), (gp[0], y1)): abox(A, XB - 0.04, XB + 0.04, b, a, z_sh(XB), zw(0) + 0.02, w)
        abox(A, XB - 0.05, XB + 0.05, gp[0], gp[1], z_sh(XB), z_sh(XB) + 0.16, C['steel']); [abox(A, XB - 0.08, XB + 0.08, *sorted((y, y + d)), z_sh(XB) + 0.16, zw(0) + 0.06, C['steel']) for y, d in ((gp[0], -0.06), (gp[1], 0.06))]
        boards(A, 6.62, 7.40, -HY - 0.30, z_sh(7.0), 1.05, n=5)                       # the boards that shut the way when the bin is full
    for a, b in ((XB, HX), (HX, HX1)):
        X = frange(a, b, 1.6)
        for u, v in zip(X, X[1:]): t = z_dk if b == HX else (lambda x: HZ - 0.2); quad(A, [(u, -HY, z_sh(u)), (v, -HY, z_sh(v)), (v, -HY, t(v)), (u, -HY, t(u))], w, (0, -1, 0))
    X = frange(HX1, FC, 1.4)
    for u, v in zip(X, X[1:]): quad(A, [(u, YC, z_sh(u)), (v, YC, z_sh(v)), (v, YC, z_dk(v)), (u, YC, z_dk(u))], w, (0, -1, 0))
    quad(A, [(HX1, -HY, z_sh(HX1)), (HX1, YC, z_sh(HX1)), (HX1, YC, z_dk(HX1)), (HX1, -HY, z_dk(HX1))], w, (1, 0, 0)); y = -yi(FC, 8.0); quad(A, [(FC, YC, z_sh(FC)), (FC, y, z_sh(FC)), (FC, y, z_dk(FC)), (FC, YC, z_dk(FC))], w, (-1, 0, 0))
    S = Wall(A, G, (XB, -HY), (HX1, -HY)); S.door(S.u(x=9.2), z_sh(9.2), h=1.55, hood=False); S.door(S.u(x=12.75), z_sh(12.75)); S.wins([S.u(x=x) for x in (14.75, 15.75, 17.65, 18.65)], 7.45, 0.46, 0.66); S.wins([S.u(x=x) for x in (14.80, 15.32, 16.40, 16.94, 18.55, 19.10)], 9.74, 0.32, 0.76)
    B = Wall(A, G, (FC, YC), (FC, y)); B.door(B.u(y=-2.92), z_sh(FC), h=1.55, hood=False); B.port(B.u(y=-2.0), z_sh(FC) + 1.05); C_ = Wall(A, G, (HX1, YC), (FC, YC)); T = Wall(A, G, (HX1, -HY), (HX1, YC)); T.port(T.u(y=-2.9), z_sh(HX1) + 1.1)
    if mid():
        S.lamp(S.u(x=12.1), 8.95); S.lamp(S.u(x=17.1), 9.3); S.lamp(S.u(x=8.2), 8.35); B.lamp(B.u(y=-2.0), 8.46); C_.louvre(C_.u(x=25.1), 7.35, 0.9, 0.7)
    if fine():
        S.fit(z_sh(16), 9.3, [S.u(x=12.75)], u0=S.u(x=11.9), u1=S.u(x=20.2), keep=[(S.u(x=14.4), S.u(x=16.1)), (S.u(x=17.3), S.u(x=19.0))]); [S.fit(z_sh(9), 8.45, u0=S.u(x=a), u1=S.u(x=b)) for a, b in ((6.7, 8.65), (9.75, 11.6))]; S.hydrant(S.u(x=19.75), z_sh(19.75)); S.cabinet(S.u(x=11.2), z_sh(11) + 0.6); S.box(S.u(x=16.7), 7.35, 0.34, 0.5, 0.2, 'galv')
        C_.run(0.15, C_.L - 0.1, 7.75); T.jbox(T.u(y=-1.2), z_sh(HX1) + 1.1); C_.cabinet(C_.u(x=21.6), z_sh(21.6) + 0.55, w=0.5, h=0.6)
        gangway(A, (13.9, -HY - 0.10, 6.72), (18.9, -HY - 0.10, 6.75), 0.5)
    band(A, [(HX, -HY), (HX1, -HY), (HX1, HY), (HX, HY)], 9.88, 10.0, C['brim'])
    # the bin: battens on the floor for the net to drain on, the wall between the corks and the net, the trunk of the funnel, the ladder down
    if mid():
        for x0, x1 in ((0.25, 3.15), (3.35, 6.2)):
            for y in frange(-4.1, 3.9, 0.27 if fine() else 0.81):
                if abs(y) < min(hb(x0, 7.5), hb(x1, 7.5)) - 0.2 and not (y > 2.7 and x1 > 3.6) and abs(y - 0.95) > 0.12: beam(A, (x0, y, z_sh(x0) + 0.035), (x1, y, z_sh(x1) + 0.035), 0.13, 0.05, C['wood'])
        for x in (0.32, 2.9, 3.6, 6.1): abox(A, x - 0.03, x + 0.03, -min(4.0, hb(x, 7.5) - 0.2), 2.7 if x > 3 else 3.6, z_sh(x), z_sh(x) + 0.012, C['steel'], skip=('-z',))
    for d in (0.05, -0.05): quad(A, [(0.1, 0.95 + d, z_sh(0.1)), (XB, 0.95 + d, z_sh(XB)), (XB, 0.95 + d, 8.95), (0.1, 0.95 + d, 8.95)], C['inner'], (0, d, 0))
    abox(A, 0.1, XB, 0.88, 1.02, 8.93, 8.99, w)
    if fine(): [A.poly([(x + e, 0.90, z_sh(x)), (x + e, 0.72, z_sh(x)), (x + e, 0.86, 8.6), (x + e, 0.90, 8.6)], C['inner'], (e, 0, 0)) for x in (1.3, 2.6, 3.9, 5.2) for e in (0.012, -0.012)]
    ladder(A, XB - 0.02, -0.4, z_sh(6.3), z_dk(XB) + 0.05, (-1, 0, 0)); ladder(A, XB - 0.02, 1.9, z_sh(6.3), z_dk(XB) + 0.05, (-1, 0, 0))
    prism(A, [(3.70, 2.90), (XB, 2.90), (XB, yi(XB, 9.0)), (3.70, yi(3.7, 9.0))], lambda x, y: z_sh(x), 9.86, w)
    # the rails: along the top of the side, along the working deck's low bulwark (open where the net is hauled), the edges of the upper deck
    P = lambda a, b, sg, d=1.4: [(x, sg * max(0.03, hb(x, top(x, sg)) - 0.05), top(x, sg) + 0.02) for x in frange(a, b, d)]
    rail(A, P(8.0, 27.0, 1), h=1.0, every=1.4, foot=False); rail(A, P(27.0, 38.2, 1) + [(38.45, 0.0, top(38.4) + 0.02)] + P(27.1, 38.2, -1)[::-1], h=0.62, bars=2, every=1.3, foot=False)
    rail(A, P(8.0, 20.9, -1, 1.3), h=0.78, m='brim', bars=2, every=1.3, foot=False); rail(A, P(24.3, 25.6, -1, 1.3), h=0.78, m='brim', bars=2, every=1.3, foot=False); rail(A, [(XB + 0.05, 2.55, z_dk(XB)), (XB + 0.05, 2.25, z_dk(XB))]); rail(A, [(XB + 0.05, 1.55, z_dk(XB)), (XB + 0.05, -0.05, z_dk(XB))]); rail(A, [(XB + 0.05, -0.75, z_dk(XB)), (XB + 0.05, -HY + 0.05, z_dk(XB)), (HX - 0.05, -HY + 0.05, z_dk(HX))], every=1.3)
    rail(A, [(HX1 + 0.10, YC + 0.05, z_dk(HX1)), (FC - 0.02, YC + 0.05, z_dk(FC))], every=1.3); rail(A, [(FC + 0.05, -1.46, z_dk(FC)), (FC + 0.05, -yi(FC, 8.6) + 0.12, z_dk(FC))], every=1.1)
    stair(A, (24.25, -1.05, z_sh(24.25)), (FC, -1.05, z_dk(FC)), w=0.74)
    o = A.done(32); g = G.done(30); return [deck_wear(o, [(22.5, -3.6, 2.2), (24.6, -2.4, 1.8), (3.0, -1.5, 2.4), (22.0, 1.2, 2.0)]) if fine() else o] + ([g] if g else [])

def rollers():
    """the net winch at the rail: three rubber rollers in their cheeks on a turntable, the net going under, over and under them"""
    A = Acc('netwinch'); x, y = NW; z = z_sh(x); Y = C['yellow']; M = C['machine']; W = 1.02
    lathe(A, (x, y, z), (0, 0, 1), [(0.0, 0.50), (0.05, 0.50), (0.05, 0.36), (0.42, 0.30), (0.42, 0.42), (0.50, 0.42)], M, seg(22)); R = [(0.40, 0.90, 0.20), (0.02, 1.32, 0.23), (-0.40, 0.96, 0.21)]
    for e in (-1, 1):
        q = lambda u, h: V((x + e * (W / 2 + 0.05), y - u, z + h)); o = [(-0.62, 0.72), (-0.30, 0.50), (0.30, 0.50), (0.64, 0.68), (0.62, 1.12), (0.24, 1.58), (-0.20, 1.58), (-0.60, 1.20)]
        for t in (0.035, -0.035): A.poly([q(u, h) + V((e * t, 0, 0)) for u, h in o], Y, (e * t, 0, 0))
        for a, b in zip(o, o[1:] + o[:1]): A.poly([q(*a) + V((0.035, 0, 0)), q(*b) + V((0.035, 0, 0)), q(*b) - V((0.035, 0, 0)), q(*a) - V((0.035, 0, 0))], Y, q(*a) + q(*b) - q(0, 1.05) * 2)
    for u, h, r in R:
        c = V((x, y - u, z + h)); acyl(A, c - V((W / 2, 0, 0)), c + V((W / 2, 0, 0)), r, lambda q: C['rubber'], seg=seg(22))
        if fine():
            for k in range(12): t = 2 * math.pi * k / 12; d = V((0, math.cos(t), math.sin(t))); beam(A, c + d * (r + 0.008) - V((W / 2 - 0.03, 0, 0)), c + d * (r + 0.008) + V((W / 2 - 0.03, 0, 0)), 0.05, 0.03, C['dark'], up=tuple(d))
        if mid(): acyl(A, c + V((W / 2 + 0.08, 0, 0)), c + V((W / 2 + 0.34, 0, 0)), 0.12, lambda q: C['hydr'], seg=seg(14)); acyl(A, c - V((W / 2 + 0.11, 0, 0)), c - V((W / 2 + 0.08, 0, 0)), 0.10, lambda q: C['steel'], seg=seg(14))
    if mid(): beam(A, (x, y, z + 0.50), (x, y, z + 0.60), W, 0.55, M, up=(1, 0, 0)); ram(A, (x - W / 2 - 0.14, y + 0.30, z + 0.45), (x - W / 2 - 0.14, y - 0.10, z + 1.25), 0.05)
    if fine(): hoses(A, [(x + 0.72, y + 0.42, z + 1.30), (x + 0.86, y + 0.62, z + 0.7), (x + 0.6, y + 0.72, z + 0.05), (x - 0.4, y + 0.76, z + 0.03)], n=4)
    return [A.done(30)]

def gear():
    """the working gear: the purse winch and its gallows, the strainer box and the pump, the two cranes, the chute, the tanks under the platform"""
    A = Acc('gear'); w = C['white']; M = C['mast']; zu = z_dk(23.3)
    # the purse winch on the casing's deck, its wires straight out over the working deck to the gallows' blocks at the rail
    gx, gy = GAL; gz = zu + 1.08
    for x in PUR: drum(A, (x, 1.45, zu + 0.86), 0.70, 0.86, 0.22, ax=(1, 0, 0), foot=zu, wound='wire', fill=0.74, motor=1 if x > gx else -1, pitch=0.045, ribs=12)
    for d in (-0.80, 0.80):
        box_beam(A, (gx + d, gy, z_sh(gx)), (gx + d, gy, gz + 0.62), (0.26, 0.30), (0.22, 0.26), M, up=(1, 0, 0)); obox(A, (gx + d, gy, z_sh(gx) + 0.02), (0.22, 0, 0), (0, 0.19, 0), (0, 0, 0.02), M); box_beam(A, (gx + d, gy + 0.02, gz + 0.45), (gx + d, gy + 0.75, gz + 0.45), (0.18, 0.22), (0.14, 0.16), M) if mid() else None
    box_beam(A, (gx - 0.95, gy, gz + 0.62), (gx + 0.95, gy, gz + 0.62), (0.26, 0.28), (0.26, 0.28), M)
    for x in PUR: block(A, (gx + (x - gx) * 0.62, gy - 0.02, gz + 0.02), 0.24, (0, 0, -1), (1, 0, 0), 0.16, 'yellow')
    if mid():
        for x in PUR: b = V((gx + (x - gx) * 0.62, gy + 0.10, gz + 0.22)); acyl(A, (x, 0.85, zu + 1.36), b, 0.013, lambda q: C['wire'], seg=5)
        x0, x1 = gx - 0.72, gx + 0.72; ya = lambda x: -(hb(x, top(x, -1)) - 0.05); zr = top(gx, -1) + 0.20; acyl(A, (x0, ya(x0), zr), (x1, ya(x1), zr), 0.13, lambda q: C['bright'], seg=seg(18)); acyl(A, (20.98, ya(21.0), top(21.7, -1) + 0.20), (22.42, ya(22.4), top(21.7, -1) + 0.20), 0.13, lambda q: C['bright'], seg=seg(18)); [obox(A, (x, ya(x), zr - 0.08), (0.03, 0, 0), (0, 0.13, 0), (0, 0, 0.17), C['steel']) for x in (20.94, 22.46, x0 - 0.04, x1 + 0.04)]
        if fine(): panel(A, (24.6, 0.35, z_dk(24.6)), (-1, 0.5), levers=6)
    # the strainer box over the tanks' hatches: the grid the fish slide down, the water out through the bottom, the chutes to the hatches
    x0, x1, y0, y1 = BOX; zf = z_sh(23.0); z0, z1 = zf + 0.62, zf + 1.80; abox(A, x0, x1, y0, y1, z0, z1, C['galv'], skip=('+z',)); A.poly([(x0, y0, z1 - 0.28), (x1, y0, z1 - 0.28), (x1, y1, z1 - 0.10), (x0, y1, z1 - 0.10)], C['dark'], (0, 0, 1))
    if mid():
        for a, b, c, d in ((x0, x1, y0, y0 + 0.05), (x0, x1, y1 - 0.05, y1), (x0, x0 + 0.05, y0, y1), (x1 - 0.05, x1, y0, y1)): abox(A, a, b, c, d, z1 - 0.06, z1 + 0.05, C['galv'])
        for x in (x0 + 0.1, x1 - 0.1):
            for y in (y0 + 0.1, y1 - 0.1): beam(A, (x, y, zf - 0.03), (x, y, z0), 0.12, 0.12, C['galv'], up=(1, 0, 0))
        for y in frange(y0 + 0.12, y1 - 0.12, 0.11 if fine() else 0.44): beam(A, (x0 + 0.04, y, z1 - 0.23 + 0.18 * (y - y0) / (y1 - y0)), (x1 - 0.04, y, z1 - 0.23 + 0.18 * (y - y0) / (y1 - y0)), 0.03, 0.03, C['bright'])
        for x, y in ((24.75, -2.55), (20.95, -1.75)): flush_hatch(A, x - 0.42, x + 0.42, y - 0.42, y + 0.42, z_sh(x) + 0.0)
        A.poly([(x1, y0 + 0.15, z0 + 0.40), (24.55, y0 + 0.15 - 0.25, zf + 0.30), (24.55, y0 + 0.75 - 0.25, zf + 0.30), (x1, y0 + 0.75, z0 + 0.40)], C['galv'], (0, 0, 1)); [quad(A, [(x1, y0 + 0.15 + e, z0 + 0.40), (24.55, y0 - 0.10 + e, zf + 0.30), (24.55, y0 - 0.10 + e, zf + 0.52), (x1, y0 + 0.15 + e, z0 + 0.62)], C['galv'], (0, -1 if e == 0 else 1, 0), foot=False) for e in (0, 0.60)]
        s8 = seg(18); wa = [(22.6, y0 + 0.6, z0 + 0.02), (22.6, y0 + 0.6, zf)]; acyl(A, *wa, 0.17, lambda q: C['galv'], seg=s8)
        # the pipe the pump's hose is coupled to: down over the casing's edge into the box, from the separator pipe on the upper deck
        q = bend([(23.3, 3.05, zu + 0.32), (23.3, -0.35, zu + 0.32), (23.3, -1.75, zu + 0.32), (23.3, -1.75, z1 - 0.12)], 0.32, 6 if fine() else 2); sweep(A, q, 0.16, C['galv'], s8); [acyl(A, V(q[0]) + V((0, -d, 0)), V(q[0]) + V((0, -d - 0.05, 0)), 0.23, lambda t: C['steel'], seg=s8) for d in (0.0, 1.0, 2.1)]
        [obox(A, (23.3, y, zu + 0.10), (0.20, 0, 0), (0, 0.04, 0), (0, 0, 0.10), C['galv']) for y in (2.6, 0.2)]
        drum(A, (25.05, 2.20, z_dk(25) + 0.98), 0.90, 0.95, 0.34, ax=(1, 0, 0), foot=z_dk(25), wound='rope', fill=0.80, brake=False, ribs=8, pitch=0.24)   # the reel with the pump's hose, green as on the photographs
    pz = z_sh(25.2); lathe(A, (25.3, -3.95, pz + 0.06), (0, 0, 1), [(0.0, 0.32), (0.12, 0.35), (0.22, 0.26), (0.48, 0.26), (0.55, 0.32), (0.72, 0.32), (0.72, 0.22)], C['yellow'], seg(20)); acyl(A, (25.3, -3.95, pz + 0.75), (25.3, -3.95, pz + 1.10), 0.15, lambda z: C['hydr'], seg=seg(14)); acyl(A, (25.3, -3.95, pz + 0.52), (24.75, -3.95, pz + 0.52), 0.16, lambda z: C['bright'], seg=seg(16)); obox(A, (25.3, -3.95, pz + 0.03), (0.42, 0, 0), (0, 0.42, 0), (0, 0, 0.03), C['galv'])   # the fish pump on its cradle
    # the pump's vacuum tanks hang under the bridge deck's front, their manifolds between them (Jonas 30.10.2026)
    for y in (-1.55, -2.45, -3.35):
        lathe(A, (21.35, y, 9.36), (0, 0, 1), [(0.0, 0.10), (0.0, 0.26), (0.10, 0.40), (0.14, 0.42), (1.16, 0.42), (1.24, 0.38), (1.34, 0.36), (1.34, 0.02)], C['black'], seg(22), caps=False)
        if mid(): acyl(A, (21.35, y, 10.62), (21.35, y, 10.73), 0.37, lambda z: w, seg=seg(20)); [acyl(A, (21.35, y, z), (21.35, y, z + 0.04), 0.435, lambda q: C['steel'], seg=seg(22)) for z in (9.62, 10.30)]
        if fine(): acyl(A, (21.35, y, 9.20), (21.35, y, 9.36), 0.11, lambda z: C['steel'], seg=14); acyl(A, (20.98, y, 10.0), (20.45, y, 10.0), 0.05, lambda z: C['galv'], seg=8)
    if mid(): [acyl(A, (21.35, -1.0, z), (21.35, -3.85, z), 0.075, lambda q: C['steel'], seg=seg(10)) for z in (9.24, 10.52)]
    # the net chute at the rail beside the wheelhouse, its mouth aft and up under the power block
    if mid():
        F.net_funnel(A, *CH, 0.43, w, C['dark'], flare=0.9, seg=22 if fine() else 10, n=14 if fine() else 6); T_ = lambda t: V(CH[0]) * (1 - t) ** 2 + V(CH[2]) * 2 * t * (1 - t) + V(CH[1]) * t * t
        for t in (0.42, 0.62, 0.82): p = T_(t); d = (T_(t + 0.02) - T_(t - 0.02)).normalized(); r = 0.43 * (1 + 0.9 * (1 - t) ** 4); acyl(A, p - d * 0.03, p + d * 0.03, r + 0.035, lambda q: C['steel'], seg=seg(22), cap=False)
        for x, z in ((12.0, 9.95), (11.55, 10.55)): beam(A, (x, -4.32, z), (max(x, HX + 0.05), -HY, z), 0.10, 0.12, M)
    else: acyl(A, CH[0], CH[1], 0.55, lambda z: w, seg=6)
    net_crane(A); knuckle_crane(A, 26.95, -3.62, z_dk(27), 0.62, 181.5, 5.15, 4.0, 3.3, -166.0, s=0.34, col=0.36, head='mast', hook=False, ladder_=False)
    if mid(): c = (gx, -3.78, gz + 0.62); beam(A, (gx, gy, c[2]), c, 0.16, 0.18, M); obox(A, (gx, c[1], c[2] + 0.12), (0.12, 0, 0), (0, 0.26, 0), (0, 0, 0.03), M); [obox(A, (gx, c[1] + e * 0.25, c[2] + 0.28), (0.12, 0, 0), (0, 0.025, 0), (0, 0, 0.17), M) for e in (1, -1)]
    rescue(A); small_gear(A); return [A.done(30)]

def net_crane(A):
    """the net crane by the funnel: a plate tower off the upper deck, its head, the boom athwart over the deck and the jib down to the power
    block over the chute's mouth; slewed aft it lays the net down anywhere in the bin"""
    M = C['mast']; x, y = NC; z0 = z_dk(x); k = V((x, y, 15.9)); box_beam(A, (x, y, z0), (x, y, 11.4), (1.24, 1.12), (0.98, 0.92), M, up=(1, 0, 0)); box_beam(A, (x, y, 11.4), k, (0.98, 0.92), (0.84, 0.84), M, up=(1, 0, 0)); obox(A, (x, y, z0 + 0.02), (0.74, 0, 0), (0, 0.68, 0), (0, 0, 0.02), M)
    f = V((PB[0] - x, PB[1] - y, 0)); L = f.length; f = f.normalized(); r = V((-f.y, f.x, 0)); up = V((0, 0, 1)); acyl(A, k, k + up * 0.20, 0.60, lambda q: C['black'], seg=seg(26)); p = k + up * 1.35 - f * 0.28
    box_beam(A, k + up * 0.20, p + up * 0.22, (0.86, 1.0), (0.56, 0.62), M, up=tuple(f)); hd = p + f * (L - 1.35) + up * 1.05; tip = V((PB[0], PB[1], PB[2])); box_beam(A, p, hd, (0.46, 0.60), (0.36, 0.44), M); box_beam(A, hd, tip, (0.34, 0.42), (0.26, 0.30), M)
    if not mid(): acyl(A, tip - V((0.2, 0, 0.9)), tip - V((-0.2, 0, 0.9)), 0.6, lambda q: C['yellow'], seg=8); return
    for g, h_ in ((p, 0.33), (hd, 0.27)): acyl(A, g - r * h_, g + r * h_, 0.12, lambda z_: C['steel'], seg=seg(14))
    for e in (-1, 1): ram(A, k + up * 0.45 + f * 0.40 + r * e * 0.12, p.lerp(hd, 0.40) - up * 0.28 + r * e * 0.12, 0.075)
    ram(A, p.lerp(hd, 0.52) + up * 0.34, hd.lerp(tip, 0.50) + up * 0.18 + f * 0.24, 0.075); F.power_block(A, tuple(tip), tuple(f), 0.62, C['yellow'], C['rubber'], C['hydr'], m_hose=C['black'], fine=fine())
    ladder(A, x + 0.60, y, z0 + 0.1, 15.7, (1, 0, 0)); hoses(A, [k + up * 0.6 + r * 0.45, p + r * 0.34 + up * 0.25, p.lerp(hd, 0.5) + r * 0.27, hd + r * 0.27, hd.lerp(tip, 0.9) + r * 0.2], 0.024, 3, 0.06, side=tuple(f))
    if fine():
        for u in (0.90, 0.95): box_beam(A, p.lerp(hd, u), p.lerp(hd, u + 0.025), (0.385, 0.475), (0.38, 0.465), C['black'])
        flood(A, (x - 0.5, y - 0.2, 15.4), (-1, -0.5, -1.0), 1.4); flood(A, (x - 0.5, y + 0.2, 15.4), (-1, 0.1, -1.0), 1.4)

def rescue(A):
    """the ship's own rescue boat on its cradle aft of the house, with its davit"""
    x0, x1, y = MB; z = z_dk(8.5); O = C['orange']; bz = z + 0.74; hw = 0.62; r = 0.21
    if not mid(): return abox(A, x0 + 0.2, x1 - 0.2, y - 0.7, y + 0.7, bz - 0.3, bz + 0.2, O)
    n = 10 if fine() else 5; zz = lambda x: bz + 0.30 * max(0.0, (x - (x1 - 1.3)) / 1.3) ** 1.5; bow = [(x1 - 0.95 + 0.95 * math.sin(math.pi * k / n), y + hw * math.cos(math.pi * k / n)) for k in range(n + 1)]; P = [(x0 + 0.1, y + hw)] + [(x, y + hw) for x in frange(x0 + 0.6, x1 - 1.3, 0.6)] + bow + [(x, y - hw) for x in frange(x0 + 0.6, x1 - 1.3, 0.6)[::-1]] + [(x0 + 0.1, y - hw)]
    P = [V((a, b, zz(a))) for a, b in P]; sweep(A, P, r, O, seg(16)); [acyl(A, V((x0 + 0.1, y + e * hw, bz)), V((x0 - 0.12, y + e * hw, bz)), r, lambda q: O, seg=seg(16), r1=0.05) for e in (1, -1)]
    if fine(): sweep(A, [p + V((0, 0, r * 0.9)) for p in P], 0.022, C['black'], 6)
    X = frange(x0 + 0.05, x1 - 0.12, 0.5 if fine() else 1.6); hf = lambda x: (hw - 0.05) * min(1.0, max(0.02, ((x1 - 0.1 - x) / 1.2)) ** 0.6); kz = lambda x: bz - 0.44 + 0.42 * max(0.0, (x - (x1 - 1.5)) / 1.5) ** 2
    for a, b in zip(X, X[1:]):
        for e in (1, -1): A.poly([(a, y, kz(a)), (b, y, kz(b)), (b, y + e * hf(b), zz(b) - 0.12), (a, y + e * hf(a), zz(a) - 0.12)], O, (0, e, -0.8))
        A.poly([(a, y - hf(a), zz(a) - 0.06), (b, y - hf(b), zz(b) - 0.06), (b, y + hf(b), zz(b) - 0.06), (a, y + hf(a), zz(a) - 0.06)], C['dark'], (0, 0, 1))
    A.poly([(x0 + 0.05, y - hw + 0.05, bz - 0.12), (x0 + 0.05, y, bz - 0.44), (x0 + 0.05, y + hw - 0.05, bz - 0.12), (x0 + 0.05, y + hw - 0.05, bz + 0.12), (x0 + 0.05, y - hw + 0.05, bz + 0.12)], O, (-1, 0, 0))
    abox(A, x0 + 1.15, x0 + 1.65, y - 0.24, y + 0.24, bz - 0.06, bz + 0.52, C['white']); abox(A, x0 + 0.65, x0 + 1.05, y - 0.22, y + 0.22, bz - 0.06, bz + 0.28, C['black'])
    abox(A, x0 - 0.22, x0 + 0.10, y - 0.17, y + 0.17, bz + 0.10, bz + 0.52, C['black']); beam(A, (x0 - 0.08, y, bz + 0.10), (x0 - 0.16, y, bz - 0.50), 0.12, 0.10, C['black'], up=(0, 1, 0))
    for x in (x0 + 0.8, x1 - 1.1):
        beam(A, (x, y - 0.72, z + 0.06), (x, y + 0.72, z + 0.06), 0.10, 0.10, C['galv'], up=(0, 0, 1))
        for e in (1, -1): beam(A, (x, y + e * 0.10, z + 0.10), (x, y + e * 0.60, bz - 0.20), 0.10, 0.08, C['galv'], up=(1, 0, 0)); beam(A, (x, y + e * 0.60, z + 0.06), (x, y + e * 0.60, bz - 0.20), 0.07, 0.07, C['galv'], up=(1, 0, 0))
    if fine():
        atorus(A, (x0 + 1.12, y, bz + 0.46), (1, 0, 0.5), 0.14, 0.013, lambda a: C['black'], seg=18, rseg=6); a = V((x0 + 1.9, y, bz + 1.35)); [acyl(A, p, a, 0.012, lambda q: C['yellow'], seg=5) for p in ((x0 + 0.5, y + 0.5, bz + 0.1), (x0 + 0.5, y - 0.5, bz + 0.1), (x1 - 0.7, y, bz + 0.2))]; atorus(A, a + V((0, 0, 0.06)), (1, 0, 0), 0.06, 0.012, lambda q: C['steel'], seg=12, rseg=5)
    dx, dy = x0 + 1.9, y + 1.25; lathe(A, (dx, dy, z), (0, 0, 1), [(0.0, 0.26), (0.04, 0.26), (0.04, 0.16), (1.2, 0.13), (2.5, 0.12)], C['mast'], seg(16)); box_beam(A, (dx, dy + 0.12, z + 2.45), (dx, y - 0.02, z + 2.78), (0.16, 0.22), (0.12, 0.14), C['mast'])
    if fine(): acyl(A, (dx, y, z + 2.72), (dx, y, bz + 1.45), 0.010, lambda q: C['wire'], seg=5); abox(A, dx + 0.14, dx + 0.36, dy - 0.14, dy + 0.14, z + 0.95, z + 1.25, C['machine']); ram(A, (dx, dy - 0.10, z + 1.55), (dx, dy - 0.70, z + 2.50), 0.05)

def small_gear(A):
    """what the hands use: the fire main, lashing eyes, the tanks' air pipes, valves, floodlights, cameras, the control stands, rope and floats"""
    if not fine(): return
    eyes(A, [(x, -4.42) for x in (8.0, 10.2, 14.2, 16.4, 18.6, 20.6)], z_sh); eyes(A, [(x, 4.25) for x in (10.6, 13.0, 15.4, 17.8, 20.2)], z_dk); eyes(A, [(x, -1.6) for x in (21.0, 24.6)], z_sh); eyes(A, [(x, y) for x in (1.2, 3.2, 5.2) for y in (-3.0, -0.6)], lambda x: z_sh(x) + 0.01)
    for x, y, z in ((8.6, 4.2, z_dk), (12.6, 4.35, z_dk), (18.9, 4.35, z_dk), (26.35, 4.2, z_dk), (25.6, 0.0, z_dk)): air_head(A, x, y, z(x), 0.6)
    y = lambda x: -(hb(x, z_sh(x) + 0.2) - 0.20); sweep(A, [(x, y(x), z_sh(x) + 0.22) for x in frange(8.0, 20.6, 1.4)], 0.04, C['red'], 8); [obox(A, (x, y(x), z_sh(x) + 0.12), (0.025, 0, 0), (0, 0.06, 0), (0, 0, 0.12), C['galv']) for x in frange(8.4, 20.2, 1.6)]; [wheel(A, (x, y(x) + 0.02, z_sh(x) + 0.44), (0, 0, 1), 0.07) or acyl(A, (x, y(x), z_sh(x) + 0.22), (x, y(x), z_sh(x) + 0.44), 0.03, lambda q: C['red'], seg=8) for x in (9.8, 15.6, 19.2)]
    valve(A, 24.35, -4.2, z_sh(24.4)); valve(A, 25.75, 3.75, z_dk(25.75)); panel(A, (20.75, -2.55, z_sh(20.7)), (0.4, -1), levers=6); panel(A, (8.55, -2.35, HZ), (-1, 0), levers=6)
    for x, y, z, d in ((HX1 + 0.5, -4.05, 10.60, (1, -0.3, -1)), (HX1 + 0.62, 2.4, 10.60, (1, 0, -0.9)), (HX1 + 0.62, 0.9, 10.60, (1, 0, -0.9)), (10.5, -2.2, 10.66, (-1, 0, -0.9)), (10.45, 2.6, 10.66, (-1, 0, -0.9)), (GAL[0] - 0.5, GAL[1] + 0.2, z_dk(23) + 1.52, (0, 0.6, -1)), (GAL[0] + 0.5, GAL[1] + 0.2, z_dk(23) + 1.52, (0, 0.6, -1))): flood(A, (x, y, z), d, 1.15)
    camera(A, (10.5, -1.4, 10.62), (-1, 0, -0.5)); camera(A, (HX1 + 0.45, -4.2, 10.62), (1, -0.1, -0.6)); coil(A, 7.6, -2.6, z_dk(7.6), 0.40); coil(A, 9.1, -2.75, z_dk(9.1), 0.34, m='orange'); locker(A, 10.9, 11.6, 2.7, 3.5 - 0.1, z_dk(11.2), 0.85); bottles(A, 11.52, 0.3, z_dk(11.5), 4, along=(0, 1)); baskets(A, 25.55, -1.80, z_sh(25.5), 4); baskets(A, 20.75, -0.95, z_sh(20.7), 4)
    hoses(A, [(22.2, 0.6, zu_(22)), (21.6, 0.2, zu_(21.6)), (20.6, 0.3, zu_(20.6))], n=4); hoses(A, [(26.6, -3.2, zu_(26.6)), (26.4, -2.2, zu_(26.4)), (26.9, -1.9, zu_(26.9)), (27.35, -1.9, zu_(27))], n=4)
    # the ring bar on the bin's starboard wall, where the purse rings are threaded in order before the next set
    P = [V((x, -(hb(x, 9.5) - 0.42), 9.35)) for x in (0.9, 5.3)]; acyl(A, P[0], P[1], 0.04, lambda q: C['bright'], seg=10); [beam(A, P[0].lerp(P[1], t), V((P[0].lerp(P[1], t).x, -(hb(P[0].lerp(P[1], t).x, 9.5) - 0.10), 9.35)), 0.06, 0.08, C['galv']) for t in (0.0, 0.5, 1.0)]
    [acyl(A, (13.6, HY + 0.10 + 0.05 * k, 9.55 + 0.12 * k), (17.6, HY + 0.10 + 0.05 * k, 9.55 + 0.12 * k), 0.018, lambda q: C['wood'], seg=7) for k in range(2)]
zu_ = lambda x: z_dk(x) + 0.03

def fore():
    """the forecastle: the low house with the seine ropes' two drums and the foremast on it, the windlass, the bollards, the hatch"""
    A = Acc('fore'); w = C['white']; M = C['mast']; T = C['brim']; x0, x1, y1, zt = 27.4, 31.3, 2.05, 10.10
    prism(A, rplan(x0, x1, -y1, y1, 0.25), lambda x, y: z_dk(x), zt, w); cap(A, [(x, y, zt) for x, y in rplan(x0, x1, -y1, y1, 0.25)], C['deck'], (0, 0, 1)); W = Wall(A, A, (x0, y1), (x0, -y1))
    for sg in (1, -1): drum(A, (28.45, sg * 1.02, zt + 0.92), 0.76, 1.30, 0.24, foot=zt, wound='rope', fill=0.78, motor=sg, pitch=0.075, ribs=12)
    if fine():
        for sg in (1, -1): Q = Wall(A, A, (x0 + 0.3, -y1) if sg < 0 else (x1 - 0.3, y1), (x1 - 0.3, -y1) if sg < 0 else (x0 + 0.3, y1)); Q.louvre(1.0, z_dk(28.5) + 0.45, 0.7, 0.55); Q.port(2.4, z_dk(29) + 0.8); Q.grab(0.3, Q.L - 0.3, z_dk(29) + 1.18)
        W.cabinet(W.u(y=1.45), z_dk(x0) + 0.35, w=0.6, h=0.7); W.box(W.u(y=-1.3), z_dk(x0) + 0.35, 0.5, 0.6, 0.18, 'galv'); W.lamp(W.u(y=0.0), z_dk(x0) + 1.15)
    ladder(A, x0, -1.75, z_dk(x0), zt, (-1, 0, 0))
    # the foremast, its fore edge raked aft and its after edge near upright (measured), the two platforms, the masthead light
    el = lambda cx, z, hx, hy: [(cx + hx * math.cos(2 * math.pi * k / seg(18)), hy * math.sin(2 * math.pi * k / seg(18)), z) for k in range(seg(18))]; loft(A, [el((a + b) / 2, z, (a - b) / 2, h) for z, a, b, h in ((zt - 0.02, 31.22, 30.12, 0.40), (11.6, 30.98, 30.08, 0.37), (13.3, 30.70, 30.02, 0.32), (15.33, 30.30, 29.90, 0.22))], M)
    platform(A, 29.40, 31.70, -0.90, 0.90, 13.52, t=0.22, edge='brim'); platform(A, 29.40, 30.80, -0.60, 0.60, 15.42, t=0.20, edge='brim', h=0.8); acyl(A, (30.1, 0, 15.42), (FM[0], 0, FM[1] - 0.12), 0.095, lambda q: M, seg=seg(12), r1=0.055); lamp(A, (FM[0], 0, FM[1]), 'lampW')
    # the windlass with its chain pipes, the mooring gear, the hatch, the short bow mast
    windlass(A, 33.75, z_dk(33.75), y=0.72, r=0.27); small_hatch(A, 32.15, 0.0, z_dk(32), 0.72, 0.42); acyl(A, (37.9, 0, z_dk(37.9)), (37.9, 0, 11.0), 0.045, lambda q: M, seg=seg(8))
    for sg in (1, -1): bollard(A, 32.6, sg * 2.95, z_dk(32.6), along=(1, -sg * 0.35), gap=0.5, h=0.55, r=0.13); bollard(A, 36.0, sg * 1.42, z_dk(36), along=(1, -sg * 0.6), gap=0.42, h=0.5, r=0.11); bollard(A, 27.3 if sg > 0 else 9.6, 3.85 if sg > 0 else -4.28, z_dk(27.3) if sg > 0 else z_sh(9.6), gap=0.5, h=0.5, r=0.12); vent(A, 31.8, sg * 2.0, z_dk(31.8), 0.9, 0.13)
    if fine():
        for sg in (1, -1): lashed(A, 32.6, sg * 2.95, z_dk(32.6), along=(1, -sg * 0.35), gap=0.5, h=0.55, r=0.13); chock(A, H, 33.6, sg, top(33.6, sg)); chock(A, H, 36.4, sg, top(36.4, sg)); air_head(A, 28.6, sg * 3.3 if sg > 0 else -4.1, z_dk(28.6), 0.55); eyes(A, [(x, sg * 2.7) for x in (29.6, 31.0, 34.4)], z_dk); F.searchlight(A, (31.05, sg * 0.45, 13.95), (1, 0, -0.1), 0.24, w, C['lens'], m_yoke=C['dark']); flood(A, (31.4, sg * 0.65, 13.18), (1, 0, -0.8), 1.3); flood(A, (29.5, sg * 0.65, 13.18), (-1, 0, -0.9), 1.3); flood(A, (29.5, sg * 0.35, 15.1), (-1, 0, -1.0), 1.2); whip(A, (29.55, sg * 0.5, 15.42), 1.6)
        lashed(A, 27.3, 3.85, z_dk(27.3), gap=0.5, h=0.5, r=0.12); coil(A, 32.6, 1.75, z_dk(32.6), 0.36); coil(A, 35.0, 0.0, z_dk(35), 0.30); F.ladder(A, (30.07, 0, zt + 0.05), (29.99, 0, 13.35), 0.36, C['galv'], side=(0, 1, 0), away=(-1, 0, 0)); F.ladder(A, (29.99, 0, 13.6), (29.88, 0, 15.3), 0.36, C['galv'], side=(0, 1, 0), away=(-1, 0, 0)); mast_cables(A, 30.02, zt + 0.1, 29.90, 15.3, y=0.24); horn(A, (30.55, 0.0, 14.35)); hoses(A, [(28.45, 0.0, zt + 0.35), (27.9, 0.0, zt + 0.03), (27.45, 0.6, zt + 0.03)], n=4)
        whip(A, (37.9, 0, 11.0), 0.5)
    return [A.done(30)]

def bridge():
    A = Acc('house'); G = Acc('glass'); w = C['white']; M = C['mast']; T = C['brim']; n = 10 if fine() else 6 if mid() else 3; zt = HZ - 0.32
    # the deckhouse on the casing (its starboard wall comes up from the working deck, decks())
    p = [(HX, -HY), (HX1, -HY)] + [(HX1 - 0.4 + 0.4 * math.cos(t), HY - 0.4 + 0.4 * math.sin(t)) for t in ((0.0, 0.52, 1.05, 1.57) if mid() else (0.0, 1.57))] + [(HX + 0.4 - 0.4 * math.sin(t), HY - 0.4 + 0.4 * math.cos(t)) for t in ((0.0, 0.52, 1.05, 1.57) if mid() else (0.0, 1.57))]
    prism(A, p, lambda x, y: z_dk(x) - 0.02, HZ - 0.2, w, skip=(0,)); po = Wall(A, G, (HX1, HY), (HX, HY)); fr = Wall(A, G, (HX1, -HY), (HX1, HY)); af = Wall(A, G, (HX, HY), (HX, -HY))
    po.wins([po.u(x=x) for x in (14.80, 15.32, 16.40, 16.94, 18.55, 19.10)], 9.74, 0.32, 0.76); po.door(po.u(x=13.0), z_dk(13.0)); fr.door(fr.u(y=2.35), z_dk(HX1)); fr.wins([fr.u(y=y) for y in (-0.55, 0.55)], 9.72, 0.5, 0.76); af.door(af.u(y=-2.2), z_dk(HX)); af.win(af.u(y=-0.6), 9.60, 0.6, 0.66)
    if mid(): po.lamp(po.u(x=13.9), 10.45); po.lamp(po.u(x=17.7), 10.45); fr.lamp(fr.u(y=1.45), 10.45); af.lamp(af.u(y=-1.35), 10.45); af.cabinet(af.u(y=1.35), z_dk(HX) + 0.6)
    if fine(): po.fit(z_dk(16), HZ - 0.36, [po.u(x=13.0)], u0=0.5, u1=po.L - 0.5, keep=[(po.u(x=19.5), po.u(x=18.2)), (po.u(x=17.2), po.u(x=14.4))]); af.fit(z_dk(HX), HZ - 0.36, [af.u(y=-2.2)], u0=0.5, u1=af.L - 0.4, keep=[(af.u(y=2.2), af.u(y=-1.1))]); fr.jbox(fr.u(y=1.35), z_dk(HX1) + 1.0); po.drain(po.u(x=12.2), z_dk(12.2), HZ - 0.34)
    # the bridge deck round the wheelhouse with its high edge plate, cut in beside the net chute, carried aft to starboard over the working place at the bin
    BY = 4.66; f = [q for q in nose_plan(10.28, 21.22, BY, 2.1, 3.2, n)[0]][1:]; Q = [(8.30, -3.40), (10.32, -3.40), (10.32, -3.98), (13.30, -3.98), (13.30, -BY)] + f + [(10.28, -0.86), (8.30, -0.86)]
    prism(A, Q, zt, HZ + 0.30, w, bottom=C['ceil'], foot=False); cap(A, [(x, y, HZ) for x, y in offset(Q, -0.04)], C['deck'], (0, 0, 1)); R = offset(Q, -0.05)
    for i in range(len(Q)):
        a, b, c, d = Q[i], Q[(i + 1) % len(Q)], R[(i + 1) % len(Q)], R[i]; A.poly([(*d, HZ + 0.30), (*c, HZ + 0.30), (*c, HZ), (*d, HZ)], C['inner'], (a[1] - b[1], b[0] - a[0], 0)); A.poly([(*a, HZ + 0.30), (*b, HZ + 0.30), (*c, HZ + 0.30), (*d, HZ + 0.30)], w, (0, 0, 1))
    E = [(x, y, HZ + 0.30) for x, y in offset(Q, -0.025)]; k = next(i for i, q in enumerate(Q) if q == (10.28, -0.86)); rail(A, E[4:k] + [(10.305, 0.03, HZ + 0.30)], h=0.75, every=1.1, bars=2); rail(A, [E[k + 1]] + E[:5], h=0.75, every=1.1, bars=2); rail(A, [E[k], E[k + 1]], h=0.75, every=1.0, bars=2)
    stair(A, (8.50, -0.42, z_dk(8.5)), (10.28, -0.42, HZ), w=0.72)
    if mid():
        for y in (-3.2, -1.05): beam(A, (8.55, y, z_dk(8.55)), (8.55, y, zt), 0.11, 0.11, M, up=(1, 0, 0)); obox(A, (8.55, y, z_dk(8.55) + 0.01), (0.12, 0, 0), (0, 0.12, 0), (0, 0, 0.01), M)
        for sg in (1, -1):
            for x in frange(14.2, 18.8, 1.5):
                for e in (0.012, -0.012): A.poly([(x + e, sg * HY, zt - 0.55), (x + e, sg * (BY - 0.1), zt), (x + e, sg * HY, zt)], w, (e, 0, 0))
    # the wheelhouse as measured: the glass leaning out all round, the blue band, the roof sloping in to the compass deck
    q = wheelhouse(A, G, WX0, WX1, WY, HZ, WS, WH, a=1.75, e=3.2, lean=(0.30, 0.25, 0.36), brim=(0.64, 0.30, 0.28), hf=0.20, slope=(0.85, 0.59), pitch=1.15, doors=((1, 11.62, 12.32), (-1, 13.55, 14.25))); zr = q['zr']; side_lights(A, *SL); ladder(A, WX0 - 0.12, 2.6, HZ, q['zt'], (-1, 0, 0))
    for sg in (1, -1):                                                             # the boards for the call sign on the roof's slope
        abox(A, 11.05, 13.60, *sorted((sg * 4.10, sg * 4.15)), 13.86, 14.90, w); [acyl(A, (x, sg * 4.07, 13.5), (x, sg * 4.07, 14.8), 0.03, lambda z: C['steel'], seg=6) for x in (11.4, 13.25)] if mid() else None
    # the mast on the roof: a plate tower to the wide platform, the column to the dome's, the ladder mast with the fishing lights
    tower(A, [(zr - 0.02, 12.7, 0, 1.05, 0.95), (16.76, 12.6, 0, 0.55, 0.60)], c=0.20); platform(A, 11.60, 15.85, -1.40, 1.40, 17.0, t=0.24, edge='brim'); tower(A, [(17.0, 13.75, 0, 0.46, 0.44), (18.95, 13.85, 0, 0.32, 0.32)], c=0.10); platform(A, 12.95, 14.75, -0.85, 0.85, 19.1, t=0.16, edge='brim', h=0.7); radome(A, (14.05, 0, 19.1), 0.62)
    acyl(A, (11.95, 0.85, 17.0), (11.95, 0.85, 17.5), 0.12, lambda z: M, seg=seg(12)); radome(A, (11.95, 0.85, 17.5), 0.50); acyl(A, (11.95, -0.85, 17.0), (11.95, -0.85, 17.4), 0.10, lambda z: M, seg=seg(12)); radome(A, (11.95, -0.85, 17.4), 0.36)
    for y in (-0.22, 0.22): acyl(A, (12.75, y, 17.0), (12.65, y, 22.35), 0.042, lambda z: M, seg=seg(8))
    for z, m in ((FL[0], 'lampW'), (FL[1], 'lampR')): lamp(A, (12.15, 0, z), m); acyl(A, (12.7, 0, z - 0.17), (12.15, 0, z - 0.17), 0.028, lambda q: M, seg=seg(6))
    if mid():
        [beam(A, (12.66, -0.55, z), (12.66, 0.55, z), 0.05, 0.05, M) for z in (18.9, 21.2, 22.3)]; abox(A, 15.85, 16.55, -0.32, 0.32, zr, 15.35, M); scanner(A, (16.2, 0, 15.35), 3.4, turn=12); scanner(A, (15.25, 0, 17.0), 1.8, turn=55)
        for x, y, h in ((17.1, -1.9, 4.6), (16.0, 2.0, 5.2), (13.7, 0.7, 5.6)): whip(A, (x, y, zr if abs(y) > 1 else 19.1), h if abs(y) > 1 else 3.0)
    roof_gear(A, q, 18.1, y=1.0); mast_cables(A, 11.62, zr + 0.1, 12.02, 16.7, y=0.2)
    if fine():
        ladder(A, 11.72, -0.1, zr + 0.1, 17.0, (-1, 0, 0), w=0.36); [acyl(A, (12.74 - 0.018 * (z - 17), -0.22, z), (12.74 - 0.018 * (z - 17), 0.22, z), 0.014, lambda t: C['galv'], seg=6) for z in frange(17.4, 22.1, 0.30)]
        for sg in (1, -1): F.gps(A, (15.6, sg * 1.2, 17.0), M, m_post=M); F.searchlight(A, (19.35, sg * 0.95, zr + 0.42), (1, 0, -0.1), 0.23, w, C['lens'], m_yoke=C['dark']); flood(A, (19.5, sg * 0.35, zr + 0.18), (1, 0, -0.7), 1.2); flood(A, (17.8, sg * 2.7, zr + 0.18), (0.5, sg * 0.8, -0.7), 1.2); flood(A, (11.35, sg * 1.6, zr + 0.18), (-1, 0, -0.75), 1.3); flood(A, (11.35, sg * 2.5, zr + 0.18), (-1, sg * 0.2, -0.75), 1.3); whip(A, (12.66, sg * 0.5, 22.3), 1.4); camera(A, (10.75, sg * 2.0, 13.5), (-1, 0, -0.6))
    # the funnel out of its trunk in the bin's port corner, flush with the side, the blue cap and the two exhausts bent aft
    F0 = [(3.72, 2.92), (6.60, 2.92), (6.60, hb(6.6, 9.6) - 0.02), (3.72, hb(3.7, 9.6) - 0.02)]; F1 = [(4.45, 2.98), (5.90, 2.98), (5.90, 4.50), (4.45, 4.50)]; L = lambda t: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(F0, F1)]
    r3 = lambda t, z: [(*v, z) for v in L(t)]; loft(A, [r3(0.0, 9.80), r3(1.0, 12.14)], w, cap1=False); loft(A, [[(x + (0.05 if x > 5 else -0.05), y + (0.05 if y > 3.5 else -0.05), z) for x, y, _ in r3(1.0, 0)] for z in (12.14, 12.45)], T, cap0=True)
    for y, r, h in ((3.42, 0.19, 1.25), (4.08, 0.19, 1.05)):
        c = bend([(5.25, y, 12.4), (5.2, y, 12.45 + h * 0.62), (4.42, y, 12.45 + h)], 0.36, 6 if fine() else 2); sweep(A, c, r, C['steel'], seg(16)); d = (V(c[-1]) - V(c[-2])).normalized(); acyl(A, V(c[-1]) + d * 0.004, V(c[-1]) + d * 0.010, r * 0.88, lambda z: C['black'], seg=seg(14))
    if fine():
        V_ = Wall(A, G, (3.75, 2.90), (XB, 2.90)); V_.louvre(1.3, z_sh(5) + 1.2, 0.9, 0.8); V_.door(V_.u(x=5.85), z_sh(5.85), w=0.66, h=1.6, hood=False)
        [beam(A, (4.65, 2.93, 10.55 + 0.14 * i), (5.75, 2.93, 10.55 + 0.14 * i), 0.05, 0.03, w) for i in range(6)]
    return [A.done(30)], [G.done(30)]

def under():
    if not mid(): return []
    A = Acc('under'); skeg(A, H, 3.9, 11.5, 0.0, 0.24, 3.45, 1.55); screw(A, H, 3.02, 1.55, 1.32, blades=4, rud=(1.95, 0.12, 0.16, 3.05)); bilge_keel(A, H, 13.0, 25.0, 0.62, 0.32); tunnel(A, H, 31.2, 1.75, 0.60); tunnel(A, H, 7.6, 1.75, 0.52)
    if fine():
        for sg in (1, -1):
            for x in (10.0, 15.0, 20.0, 25.0): p, n, t = H.surf(x, 2.0, sg); F.anode(A, p, n, t, C['anode'])
    return [A.done(35)]

def build(fine_=True):
    if not fine_: LV[0] = 0
    s = hull() + decks() + rollers() + gear() + fore() + under(); h, g = bridge()
    if not fine_: LV[0] = 2
    return [q for q in s + h if q], [q for q in g if q]

to_game, to_game_n = frame(WL, XM)
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; pi = math.pi; R = lambda v: round(v, 4); work = lambda x, y, z: [G(x, y, z), [1, 0.95, 0.85], 'work']
    hw = lambda sg: {'fair':G(*H.at(31.5, 7.55, sg, 0.03)), 'pipe':G(35.82, sg * 0.72, z_dk(35.8) + 0.05)}; door = lambda x, y, z, ix, iy, to, h, w=0.8, hh=1.95: {'at':G(x, y, z), 'w':w, 'h':hh, 'in':G(ix, iy, z), 'to':to, 'hinge':h}
    oc, lw = nose_plan(WX0, WX1, WY, 1.75, 3.2, 10); fr = sorted([(p[1], p[0]) for p, q in zip(oc, lw) if q > 0.35]); ys = [fr[0][0] + (fr[-1][0] - fr[0][0]) * k / 12 for k in range(13)]; xf = lambda y: interp(fr, y) + 0.04
    zg, zf = z_sh(22.6), z_dk(22.6)
    return {'bower':dict(hw(-1), kind='hall', kg=900, gypsy=G(33.75, -0.72, z_dk(33.75) + 0.89), side=1, deck=False, spare=hw(1)), 'eye':G(17.0, 1.0, HZ + 1.65), 'skipperAt':G(17.0, 1.0, HZ), 'hp':-0.10, 'fov':58,
            # the hands: at the net winch, by the strainer box, two in the bin stacking the net
            'crewSpots':[G(21.45, -3.05, z_sh(21.45)) + [-1.57], G(24.45, -3.55, z_sh(24.45)) + [0.0], G(3.4, -1.8, z_sh(3.4) + 0.06) + [3.14], G(5.2, -3.3, z_sh(5.2) + 0.06) + [0.0]],
            'lights':[[G(FM[0], 0, FM[1]), [1, 0.95, 0.85], 'masthead'], [G(*SL), [1, 0.12, 0.1], 'port'], [G(SL[0], -SL[1], SL[2]), [0.1, 1, 0.35], 'stbd'], [G(*SN), [1, 0.95, 0.85], 'stern'], [G(12.15, 0, FL[1]), [1, 0.12, 0.1], 'fishR'], [G(12.15, 0, FL[0]), [1, 0.95, 0.85], 'fishW'],
                      work(31.4, 0.0, 13.1), work(29.5, 0.0, 13.1), work(HX1 + 0.6, 0.9, 10.5), work(6.66, 3.2, 15.3), work(11.3, 0.0, 14.2)],
            # (the first door is the one the hands come out of to the work: in the passage to starboard)
            'doors':[door(12.75, -HY - 0.03, z_sh(12.75), 12.75, -HY + 1.0, 'mess', 'aft'), door(11.97, WY + 0.03, HZ, 11.97, WY - 1.0, 'helm', 'aft', 0.7), door(13.90, -WY - 0.03, HZ, 13.90, -WY + 1.0, 'helm', 'aft', 0.7), door(13.0, HY + 0.03, z_dk(13), 13.0, HY - 1.0, 'mess', 'aft'), door(HX - 0.03, -2.2, z_dk(HX), HX + 1.0, -2.2, 'mess', 'port'), door(HX1 + 0.03, 2.35, z_dk(HX1), HX1 - 1.0, 2.35, 'cabin', 'port'),
                     door(9.2, -HY - 0.03, z_sh(9.2), 9.2, -HY + 1.0, 'casing', 'aft', 0.8, 1.55), door(FC - 0.03, -2.92, z_sh(FC), FC + 1.0, -2.92, 'casing', 'port', 0.8, 1.55)],
            'names':[strip(G, H, 1, 30.5, 34.2, 8.28, 8.98), strip(G, H, -1, 30.5, 34.2, 8.28, 8.98), across(G, XA - 0.03, 2.4, -2.4, 8.1, 9.0), strip(G, H, 1, 2.2, 5.6, 8.0, 8.72), strip(G, H, -1, 2.2, 5.6, 8.1, 8.9), [[G(xf(y), y, WS - 0.55) for y in ys], [G(xf(y), y, WS - 0.15) for y in ys]]],
            # the name on the brim over the front windows; the gutting bench and the bleeding tub in the well to starboard, clear of the net
            # winch, the strainer box and the bollards
            'nameHouse':brim_name(G, WX0, WX1, WY, WH, 1.75, 3.2, (0.30, 0.25), (0.64, 0.30), 0.20),
            'work':{'table':G(21.225, -1.7, zg), 'tub':G(23.275, -3.7, zg)},
            'deck':{'y':round(zg - WL, 3), 'z':round(-(22.6 - XM), 3)}, 'gw':round(zg + 0.35 - WL, 3), 'stern':round(XM - XA, 3), 'bow':round(-(XF - XM), 3), 'side':HB, 'beam':9.5, 'pl':20.0, 'rl':4.2, 'open':True, 'hand':False,
            'pole':G(0.3, -3.9, 9.95), 'hauler':G(PB[0], PB[1], PB[2] - 1.3), 'filler':G(24.6, -4.35, z_sh(24.6) + 0.5), 'exhaust':G(4.2, 3.75, 13.75),
            'stairs':[{'from':G(23.85, -1.05, z_sh(23.85)), 'to':G(FC + 0.45, -1.05, z_dk(FC))}, {'from':G(8.1, -0.42, z_dk(8.1)), 'to':G(10.60, -0.42, HZ)}],
            'kit':{'raft':[G(21.95, 4.05, z_dk(22)) + [R(pi / 2)], G(23.95, 4.05, z_dk(24)) + [R(pi / 2)]], 'buoys':[G(FC - 0.02, -3.82, z_sh(FC) + 1.02) + [0], G(10.26, 2.6, HZ - 0.02) + [0], G(20.0, HY + 0.02, z_dk(20) + 1.12) + [R(-pi / 2)], G(XB - 0.02, -1.3, z_sh(6.4) + 1.2) + [0]]},
            'seine':{'bin':G(3.2, -1.6, z_sh(3.2) + 0.7), 'stern':G(0.06, -1.6, 10.34), 'block':G(PB[0], PB[1], PB[2] - 1.3), 'purse':G(GAL[0], GAL[1] - 0.05, zf + 1.1), 'side':G(21.7, -HB, WL)}}

def check():
    out = []; H.check(out, 38.55, 9.5, 800); lantern_rules(out, H, (FM[0], 0, FM[1]), None, SL, SN, 38.55, 9.5, z_sh)
    out.append(('fiskelanternene: hvit %.2f m over sidelanternene (minst to ganger avstanden mellom dem, %.1f)' % (FL[0] - SL[2], 2 * (FL[1] - FL[0])), FL[0] - SL[2] >= 2 * (FL[1] - FL[0]) - 1e-6))
    out.append(('gangen langs styrbord %.2f m bred, %.2f m mellom notvinsjen og silekassen' % (yi(16, 6.7) - HY, BOX[2] - NW[1] - 0.45), yi(16, 6.7) - HY >= 1.1)); w = z_dk(23.3) + 1.3 - z_sh(23.3); out.append(('snurpewirene %.2f m over arbeidsdekket' % w, w > 2.2)); return report(out)
def parts(): return []

EYE = (17.0, 1.0, HZ + 1.65); ZC = 6.75; K5 = ((21.0, -2.0, 8.3), (24.0, -4.0, 7.6))
CLOSE = [('fdeck', (36.5, -11.0, 17.5), (26.0, 0.0, 8.8), 32, True, False), ('work', (31.0, -14.0, 14.5), (22.4, -2.4, 7.9), 40, True, False), ('bin', (12.0, -10.5, 21.0), (3.5, 0.0, 8.6), 32, True, False), ('stern', (-15.0, -8.0, 12.0), (2.0, 0.0, 8.4), 42, True, False),
         ('house', (38.0, -17.0, 16.0), (17.5, 0, 10.6), 40, True, False), ('bow', (54.0, -13.0, 6.5), (33.0, 0, 6.6), 45, True, False), ('aftq', (2.0, 13.0, 19.5), (12.0, 0, 11.0), 34, True, False), ('fcsl', (45.0, 9.0, 14.5), (33.0, 0, 9.4), 40, True, False)]
CLOSE += K.views(type('m', (), dict(XA=XA, XF=XF, WL=WL)))

if __name__ == '__main__': K.run(sys.modules[__name__], 'ringnot38', 'ringnot38', 'purse seiner and Danish seiner 38.55 m', 38.55, 9.5, 3.85, (XM, 9.0, 44.0), None)
