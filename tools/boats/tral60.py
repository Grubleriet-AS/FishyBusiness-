"""The freezer trawler (bunntral), a 60 m stern trawler, built new on the ocean fleet's shared parts (havkit.py). The main measures are
the general arrangement's Jonas showed on 06.10.2026 («Fish processing vessel 60 m»: 60.3 m over all, 12.50 m moulded, the decks at 5.80,
8.60, 11.00 and 13.30 m); her look follows photographs of Norwegian factory trawlers (docs/skipsmodeller/havflaaten-grunnlag.md): the
accommodation forward under a closed whaleback, the split trawl winches in the lee under the shelter deck, the long open trawl deck with
the net drum, the fish hatches flush in it and the pound rails along it, the ramp through the transom between two casings, the gallows
the doors hang in over the stern, and the leaning tower aft of the wheelhouse with its arm out over the drum.

The work, from forward aft: winches - drum - fish hatches - ramp - doors. The warps run clear over the deck from the winches to the
gallows' blocks; those who shackle the doors on stand on the casings' tops beside them. The trawl, the doors and the codend are parts of
their own that the game moves (anchors.trawl); the rafts, the lifebuoys and the rescue boat are the game's (kit). Exterior only.

    python3.11 tools/boats/tral60.py check | fast | dry | export
Frame: x forward from the after perpendicular, y to port, z up from the base line; the waterline is z = 4.70."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import havkit as K
from havkit import *
from havkit import C

WL = 4.70; XA, XF = -3.20, 57.20; XM = (XA + XF) / 2; HB = 6.25
D1, D2, D3, D4 = 5.80, 8.60, 11.00, 13.40       # the factory, the accommodation, the trawl deck, the shelter deck
RY, RX, RZ = 2.10, 6.6, 5.70                    # the ramp: half its width, where it meets the trawl deck, its foot at the transom
BZ = D3 + 1.50                                  # the bulwark along the trawl deck
SA, SF = 22.2, 27.0                             # the shelter deck's after edge, the bulkhead forward in the winch room
CX, CZ = 3.2, D3 + 2.35                         # the casings beside the ramp: their fore side and their top
DR = (18.6, D3 + 2.02); WN = (24.3, 4.15, D3 + 1.20)     # the net drum's axis (x, z); the trawl winches
GX, GY, GZ = XA - 0.62, 3.55, 14.55             # where the doors hang
CW = (25.0, 27.0, -2.98, -2.12)                  # the companionway: the stair from the winch room up through the shelter deck
HX, HX1, HY, HZ = 29.4, 45.4, 5.0, 16.0         # the deckhouse on the shelter deck, the bridge deck
WX0, WX1, WY, WF, WS, WH = 30.6, 43.0, 4.95, HZ, 17.12, 18.32
FM = (50.2, 23.15); NUC = (22.70, 24.70); TW = (19.4, 27.75); SL = (39.6, 5.55, 18.92); SN = (XA + 0.75, 0.0, 17.5)

fd = lambda x: D4 + 1.05 * ss(36.0, 57.0, x)
def top(x, sg=1): return BZ + (D4 + 0.18 - BZ) * ss(19.4, 22.6, x) + 1.05 * ss(36.0, 57.0, x)
def edge(x): return 8.55 + 3.35 * ss(24.0, 58.0, x) ** 1.5                      # the green under it, the white above
L1 = lambda x: 6.55 + 0.25 * ss(20, 45, x); L2 = lambda x: 5.65
AFZ, BTZ = 4.95, 5.15
B0 = lambda x: top(x) - 1.02; B1 = lambda x: top(x) - 0.66                       # the band under the whaleback

def paint(c, sg):
    x, z = c.x, c.z
    if z < AFZ: return C['af']
    if z < BTZ: return C['stripe']
    if x > 24.0 and B0(x) < z < B1(x) and x < 50.0 - (B1(x) - z) * 1.2: return C['brim']
    if z > edge(x): return C['white']
    if L1(x) < z < L1(x) + 0.15 and x < 44.5: return C['stripe']
    if L2(x) < z < L2(x) + 0.12 and x < 33.0: return C['stripe']
    return C['hull']

H = Hull(WL=WL, XA=XA, XF=XF, XN=56.1, X_ENT=30.0,
    LOW=[(XA, 4.25), (-1.6, 3.80), (0.2, 3.15), (2.2, 2.30), (4.4, 1.35), (6.8, 0.55), (9.2, 0.12), (11.8, 0.0), (30.0, 0.0)],
    HBW=[(XA, 5.25), (-2.0, 5.65), (0.0, 5.95), (4.0, 6.18), (8.0, HB), (30.0, HB)], HBD=[(XA, 5.95), (-2.6, 6.08), (-1.6, 6.18), (0.4, HB), (30.0, HB)],
    NX=[(XA, 2.2), (0.4, 2.3), (4.0, 2.6), (9.0, 3.2), (14.0, 3.9), (30.0, 4.0)], ZS=[(-4.0, D3), (30.0, D3)],
    STEM=[(0.1, 49.2), (1.0, 50.6), (2.4, 51.7), (4.7, 53.0), (6.2, 53.95), (8.5, 54.65), (10.5, 55.25), (12.6, 56.2), (14.63, 57.2)],
    PW=[(0.0, 1.5), (2.5, 1.7), (WL, 2.05), (8.0, 2.75), (11.5, 3.4), (14.6, 3.8)],
    BULB=[(46.0, -0.4, 1.50, 2.25), (47.8, 0.65, 1.72, 2.25), (49.4, 1.18, 1.88, 2.30), (51.0, 1.42, 1.92, 2.34), (52.8, 1.42, 1.92, 2.38)], KF=0.8, step=0.5,
    top=top, mat=paint, notch=(RY, RZ), lines=[(lambda x: AFZ, 3), (lambda x: BTZ, 1), (L2, 1), (lambda x: L2(x) + 0.12, 1), (L1, 2), (lambda x: L1(x) + 0.15, 1), (edge, 6), (B0, 6), (B1, 1)], NTOP=2, xtra=[19.7, 20.1, 20.5, 20.9, 21.3, 21.7, 22.1, 22.5])
hb = H.y

def colours(): palette(hull=(0.020, 0.150, 0.105), af=(0.40, 0.075, 0.055), trim=(0.92, 0.92, 0.90), deck=(0.26, 0.33, 0.30), accent=(0.90, 0.60, 0.08))

W1 = [28.4, 29.6, 32.0, 33.2, 35.6, 36.8, 39.2, 40.4]; PW2 = [29.0 + 1.9 * k for k in range(9)]
def holes():
    out = []
    for sg in (1, -1):
        out += [(sg, x - 0.27, x + 0.27, 10.75 + 0.6 * ss(36, 57, x), 11.45 + 0.6 * ss(36, 57, x), 0.12, 'glass', 0.05) for x in W1]
        out += [(sg, x - 0.20, x + 0.20, edge(x) - 1.15, edge(x) - 0.75, 0.20, 'glass', 0.05) for x in PW2]
        out += [(sg, x - 0.42, x + 0.42, D3 + 0.05, D3 + 0.38, 0.12, 'thru', 0.1) for x in (5.2, 8.0, 10.8, 13.6, 16.4, 19.2)] + [(sg, x - 0.27, x + 0.27, D3 + 0.78, D3 + 1.12, 0.16, 'thru', 0.1) for x in (4.2, 15.2)]
        out += [(sg, x - 0.26, x + 0.26, fd(x) - 0.62, fd(x) - 0.28, 0.15, 'box', 0.3) for x in (46.5, 53.2)]                              # the closed chocks under the whaleback
        out.append((sg, 49.6, 51.7, 9.0, 10.7, 0.28, 'pocket', 0.6))
    out += [(-1, 13.0, 14.6, 7.1, 7.8, 0.08, 'louvre', 0.2), (1, 16.0, 17.6, 7.1, 7.8, 0.08, 'louvre', 0.2), (-1, 18.0, 18.6, 6.95, 7.35, 0.14, 'box', 0.3), (-1, 10.4, 10.8, 6.0, 6.35, 0.15, 'box', 0.3), (1, 11.4, 11.8, 6.0, 6.35, 0.15, 'box', 0.3)]; return out

STREAK = [(x, s, D3 + 0.02, 0.22) for s in (1, -1) for x in (5.2, 10.8, 16.4)] + [(50.6, 1, 9.0, 0.32), (50.9, -1, 9.0, 0.32), (18.3, -1, 6.95, 0.30), (10.6, -1, 6.0, 0.28), (11.6, 1, 6.0, 0.28)]
ramp = lambda x: RZ + (D3 - RZ) * max(0.0, min(1.0, (x - XA) / (RX - XA))) - 0.10 * math.sin(math.pi * max(0.0, min(1.0, (x - XA) / (RX - XA))))

def hull():
    o = H.build(); A = Acc('hulltrim'); Hs = holes(); L = [h for h in Hs if fine() or h[6] in ('thru', 'pocket')] if mid() else []; I = Acc('inside'); flat = lambda x: D3
    for sg in (1, -1):
        H.inside(I, CX - 0.05, SF, sg, flat, lambda x: min(top(x), D4 - 0.14) if x > SA else top(x), knees=1.6); H.inside(I, XA + 0.10, CX, sg, lambda x: CZ, lambda x: max(CZ, top(x))) if BZ > CZ else None
        H.inside(I, SA, XF - 0.3, sg, fd, lambda x: top(x), pipe=0.05)
    ins = I.done(35)
    if L: H.cut(o, L, others=[ins])
    H.line(A, None, L, lambda x, z: C['white'] if z > edge(x) else C['hull'])
    if fine(): tint(o, hull_wear(WL, AFZ, STREAK, scuff=(0.5, 3.0)))
    for sg in (1, -1):
        H.strake(A, XA + 0.1, 47.0, lambda x: D2 - 0.35 + (edge(x) - 8.55) * 0.8, sg, C['hull'], 0.10); H.strake(A, XA + 0.1, 40.0, lambda x: 7.45, sg, C['hull'], 0.085); H.strake(A, 1.0, 34.0, lambda x: D1 + 0.15 + 0.12, sg, C['hull'], 0.085)
        if mid():                                                                 # three dark darts swept back from the stem on the white, as the trawlers carry them
            for k in range(3):
                x1 = 55.7 - 0.45 * k; z = lambda x, k=k: edge(x) + 0.42 + 0.46 * k + (0.05 if k else 0); x0 = 49.6 + 1.25 * k; xx = frange(x0, x1, 0.4)
                for a, b in zip(xx, xx[1:]):
                    h = lambda x: 0.24 * min(1.0, (x - x0) / 1.4); A.poly([H.at(a, z(a), sg, 0.007), H.at(b, z(b), sg, 0.007), H.at(b, z(b) + h(b), sg, 0.007), H.at(a, z(a) + h(a), sg, 0.007)], C['brim'], (0, sg, 0))
    zl = [(lambda x: 6.05, 3.0, 50.0), (lambda x: 7.9, 0.0, 51.0)]
    seams(A, H, [3.4 + 6.4 * k for k in range(8)], BTZ + 0.05, lambda x: edge(x) + 0.0, zl, keep=lambda x, z, sg: not any(h[0] == sg and h[1] - 0.15 < x < h[2] + 0.15 and h[3] - 0.15 < z < h[4] + 0.15 for h in Hs))
    marks(A, H, lambda z: H.x_stem(max(z, 4.4)) - 1.3, 0.2, 4.4, 5.9, thr=(43.4, 6.6), bulb=48.6, zm=6.55)
    if mid():                                                                      # the loading door in the starboard side, shut, and the pilot door to port
        for sg, x, z, w, h in ((-1, 25.0, 7.55, 3.2, 2.0), (1, 25.6, 7.5, 1.3, 1.9)): sweep(A, [H.at(a, b, sg, 0.015) for a, b in rrect(x, z, w, h, 0.2, n=5)], 0.04, C['hull'], 6, closed=True); [acyl(A, H.at(x + d - 0.15, z + h / 2 + 0.05, sg, 0.06), H.at(x + d + 0.15, z + h / 2 + 0.05, sg, 0.06), 0.06, lambda q: C['steel'], seg=8) for d in (-w * 0.3, w * 0.3)]
    return [o, ins, A.done(30)]

def stern():
    """the ramp between the casings, the casings with the platforms on them, the gallows with the blocks the doors hang in"""
    A = Acc('stern'); w = C['white']; M = C['mast']; xs = frange(XA, RX, 0.55 if fine() else 1.6 if mid() else 9.8); ys = frange(-RY, RY, 0.7 if fine() else 4.2)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]): A.poly([(a, c, ramp(a)), (b, c, ramp(b)), (b, d, ramp(b)), (a, d, ramp(a))], C['work'], (-0.4, 0, 1))
        for sg in (1, -1): quad(A, [(a, sg * RY, ramp(a)), (b, sg * RY, ramp(b)), (b, sg * RY, D3), (a, sg * RY, D3)], C['galv'], (0, -sg, 0), su=9)
    if fine():
        for y in frange(-1.65, 1.65, 0.55): sweep(A, [(x, y, ramp(x) + 0.012) for x in frange(XA + 0.05, RX - 0.1, 0.6)], 0.03, C['bright'], 5)       # the wear bars the net slides on
    R0 = [(XA + 0.05, y) for y in (-RY, RY)]; acyl(A, (XA + 0.02, -RY, RZ - 0.02), (XA + 0.02, RY, RZ - 0.02), 0.16, lambda z: C['bright'], seg=seg(16)); acyl(A, (RX, -RY, D3 - 0.10), (RX, RY, D3 - 0.10), 0.14, lambda z: C['bright'], seg=seg(16))
    for sg in (1, -1):
        yo = lambda x, z: sg * (hb(x, z) - 0.02); yi = sg * (RY + 0.02)
        # the casing: its inner wall along the ramp, the fore wall with its door, the after wall in the transom's plane, the top
        for a, b in zip(frange(XA + 0.04, CX, 1.1), frange(XA + 0.04, CX, 1.1)[1:]):
            quad(A, [(a, yi, D3 - 0.02), (b, yi, D3 - 0.02), (b, yi, CZ), (a, yi, CZ)], w, (0, -sg, 0)); quad(A, [(a, yi, CZ), (b, yi, CZ), (b, yo(b, CZ), CZ), (a, yo(a, CZ), CZ)], C['deck'], (0, 0, 1), su=1.0, foot=False)
        for a, b in zip(frange(XA + 0.04, CX, 0.9), frange(XA + 0.04, CX, 0.9)[1:]): quad(A, [(a, yo(a, BZ - 0.02), BZ - 0.02), (b, yo(b, BZ - 0.02), BZ - 0.02), (b, yo(b, CZ), CZ), (a, yo(a, CZ), CZ)], w, (0, sg, 0), su=9)
        ye = abs(yo(XA + 0.01, CZ)); quad(A, [(XA + 0.0, yi, BZ - 0.02), (XA, sg * ye, BZ - 0.02), (XA, sg * ye, CZ), (XA, yi, CZ)], w, (-1, 0, 0)); yf = abs(yo(CX, CZ)); quad(A, [(CX, yi, D3), (CX, sg * yf, D3), (CX, sg * yf, CZ), (CX, yi, CZ)], w, (1, 0, 0))
        a_, b_ = (CX, min(yi, sg * yf)), (CX, max(yi, sg * yf)); W = Wall(A, None, a_, b_); W.door(W.u(y=sg * 4.55), D3, hinge=-sg); W.lamp(W.u(y=sg * 3.2), D3 + 2.1)
        ladder(A, CX, sg * 3.0, D3, CZ, (1, 0, 0))
        e = 0.07; rail(A, [(CX - e, sg * 3.35, CZ), (CX - e, sg * (abs(yo(CX, CZ)) - e), CZ), (0.3, sg * (abs(yo(0.3, CZ)) - e), CZ), (XA + e, sg * (abs(yo(XA + 0.05, CZ)) - e), CZ), (XA + e, sg * 4.95, CZ)], h=1.0); rail(A, [(CX - e, sg * 2.6, CZ), (CX - e, yi + sg * e, CZ), (XA + 1.5, yi + sg * e, CZ)], h=1.0)
        # the gallows: a leg each side of the door's place, the arm out over the stern and the hanging block; the ship's own
        gx = XA + 0.55
        for y in (GY - 1.12, GY + 1.12): box_beam(A, (gx, sg * y, CZ), (gx - 0.10, sg * y, GZ + 1.05), (0.42, 0.46), (0.36, 0.40), M, up=(1, 0, 0))
        box_beam(A, (gx - 0.10, sg * (GY - 1.32), GZ + 1.05), (gx - 0.10, sg * (GY + 1.32), GZ + 1.05), (0.46, 0.46), (0.46, 0.46), M, up=(1, 0, 0)); box_beam(A, (gx + 0.15, sg * GY, GZ + 1.08), (GX - 0.12, sg * GY, GZ + 1.12), (0.46, 0.44), (0.34, 0.30), M)
        block(A, (GX, sg * GY, GZ + 0.42), 0.36, (0, 0, -1), (0, 1, 0), 0.24, 'yellow'); acyl(A, (GX, sg * GY, GZ + 0.86), (GX, sg * GY, GZ + 1.02), 0.05, lambda z: C['steel'], seg=8)
        for y in (GY - 0.72, GY + 0.72): beam(A, (XA - 0.06, sg * y, BZ - 1.6), (XA - 0.06, sg * y, CZ - 0.05), 0.16, 0.10, C['rubber'], up=(1, 0, 0))                  # the rubbers the hanging door lies against
        flood(A, (gx + 0.32, sg * (GY - 0.5), GZ + 0.72), (1, 0, -0.7)); flood(A, (gx - 0.40, sg * (GY + 0.6), GZ + 0.78), (-1, 0, -0.8))
    # the gantry over the ramp between the gallows: the codend's and the gilsons' blocks hang in it, the stern light on it
    gx = XA + 0.75; portal(A, gx + 0.35, (-(RY + 0.42), RY + 0.42), CZ, 16.55, leg=(0.62, 0.50), top=(0.52, 0.42), beam_=(0.56, 0.62), rake=-0.35, knee=0.7, ext=0.2)
    for y in (-0.95, 0.95): block(A, (gx, y, 15.72), 0.24, (0, 0, -1), (0, 1, 0), 0.18, 'yellow')
    acyl(A, (gx, 0, 16.85), (gx, 0, SN[2] - 0.1), 0.05, lambda z: M, seg=seg(8)); lamp(A, SN, 'lampW', 0.09, 0.22)
    # the ramp's gate at its top, let down flat into the deck, and the hand holds beside it
    if mid():
        abox(A, RX + 0.06, RX + 0.62, -RY + 0.05, RY - 0.05, D3 + 0.0, D3 + 0.05, C['yellow'])
        for sg in (1, -1): beam(A, (RX + 0.35, sg * (RY + 0.14), D3), (RX + 0.35, sg * (RY + 0.14), D3 + 1.25), 0.22, 0.30, M, up=(1, 0, 0)); rail(A, [(CX, sg * (RY + 0.12), D3), (RX + 0.2, sg * (RY + 0.12), D3)], h=1.1, bars=3)
    return [A.done(30)]

def decks():
    A = Acc('decks'); w = C['white']; flat = lambda x: D3
    H.deck(A, CX, SF, flat, C['work'], inset=0.09, cuts=[(CX, RX, -RY, RY)]); H.deck(A, SA, XF - 0.35, fd, C['deck'], inset=0.09, cuts=[(HX + 0.4, HX1 - 0.6, -HY + 0.4, HY - 0.4), CW])
    y = lambda z: H.y(SF, z) - 0.09                                                # the bulkhead forward in the winch room, its doors, the deckhead over it
    for a, b in zip(frange(-y(D3), y(D3), 1.4), frange(-y(D3), y(D3), 1.4)[1:]): quad(A, [(SF, a, D3), (SF, b, D3), (SF, b, D4), (SF, a, D4)], w, (-1, 0, 0))
    H.deck(A, SA + 0.02, SF, lambda x: D4 - 0.14, C['ceil'], inset=0.09, cuts=[CW]); e = [f for f in A.bm.faces if f.material_index == A.mi(C['ceil'])]; bmesh.ops.reverse_faces(A.bm, faces=e)
    W = Wall(A, None, (SF, 6.0), (SF, -6.0)); W.door(W.u(y=1.4), D3); W.door(W.u(y=-1.4), D3, hinge=-1); W.cabinet(W.u(y=0.0), D3 + 0.7); W.lamp(W.u(y=2.6), D3 + 2.0); W.lamp(W.u(y=-3.3), D3 + 2.0); W.box(W.u(y=-0.75) - 0.1, D3 + 0.9, 0.4, 0.6, 0.18, 'galv')
    # the way from the trawl deck to the boats and the foredeck: a stair up through the deck by the bulkhead, a coaming and rails round the hole
    x0, x1, y0, y1 = CW; ym = (y0 + y1) / 2; stair(A, (x0 + 0.02, ym, D3), (x1 - 0.04, ym, D4), 0.70)
    for a, b in ((y0 - 0.04, y0), (y1, y1 + 0.04)): abox(A, x0 - 0.04, x1, a, b, D4 - 0.16, D4 + 0.04, C['trim'])
    abox(A, x0 - 0.04, x0, y0, y1, D4 - 0.16, D4 + 0.04, C['trim']); rail(A, [(x1 - 0.05, y0 - 0.02, D4), (x0 - 0.02, y0 - 0.02, D4), (x0 - 0.02, y1 + 0.02, D4), (x1 - 0.05, y1 + 0.02, D4)])
    ys = H.y(SA, D4) - 0.06; abox(A, SA - 0.10, SA + 0.02, -ys, ys, D4 - 0.30, D4 + 0.03, C['trim'])                                                 # the shelter deck's after edge, its rail
    rail(A, [(SA + 0.05, -ys + 0.05, D4), (SA + 0.05, -2.3 - 0.45, D4)]); rail(A, [(SA + 0.05, -2.3 + 0.45, D4), (SA + 0.05, ys - 0.05, D4)]); ladder(A, SA - 0.08, -2.3, D3, D4, (-1, 0, 0))
    R = lambda sg: [(x, sg * max(0.02, H.y(x, top(x)) - 0.06), top(x) + 0.02) for x in [SA + 0.05] + frange(SA + 1.4, 56.0, 1.35)]
    rail(A, R(-1) + [(56.85, -0.32, top(56.8) + 0.02), (56.85, 0.32, top(56.8) + 0.02)] + R(1)[::-1], h=1.0, every=1.4)
    # the trawl track: a low guard rail each side from the drum to the ramp with the deck drained outside it, the two fish hatches flush in it
    for sg in (1, -1):
        if mid(): sweep(A, [(x, sg * 2.45, D3 - 0.02) for x in (RX + 0.8, 11.0, 16.2)], 0.09, C['yellow'], 8 if fine() else 5)
    for x0, x1 in ((8.0, 10.1), (10.7, 12.8)): flush_hatch(A, x0, x1, -1.35, 1.35, D3, 'galv', 0.05)
    if fine():
        for x0 in (8.0, 10.7):
            for y_ in (-1.0, 1.0): ram(A, (x0 + 2.18, y_, D3 + 0.10), (x0 + 1.4, y_, D3 + 0.10), 0.05)
        for x in frange(7.6, 16.4, 2.2):                                            # the sockets of the pounds' stanchions, let into the deck (as posts they caught the men's feet)
            for sg in (1, -1): abox(A, x - 0.05, x + 0.05, sg * 2.62 - 0.05, sg * 2.62 + 0.05, D3, D3 + 0.03, C['galv'])
    o = A.done(32); return [deck_wear(o, [(RX + 1.0, 0, 2.6), (12.0, 0, 3.0), (16.5, 0, 2.4), (24.5, 0, 2.0)]) if fine() else o]

def deck_gear():
    A = Acc('gear'); w = C['white']; M = C['mast']
    # the net drum on its stands: the wide drum the trawl is wound on (the net itself is a part of its own)
    x, z = DR; drum(A, (x, 0, z), 1.72, 4.0, 0.42, foot=D3, wound=None, ribs=14, brake=True)
    if mid():
        for sg in (1, -1): beam(A, (x + 1.9, sg * 2.2, D3 + 0.04), (x - 1.9, sg * 2.2, D3 + 0.04), 0.26, 0.08, C['machine']); beam(A, (x + 1.75, sg * 2.2, D3 + 0.06), (x + 0.15, sg * 2.2, z - 0.1), 0.10, 0.20, C['machine'])
        abox(A, x + 1.70, x + 1.82, -2.2, 2.2, D3, D3 + 0.08, C['machine'])   # (low, as the skids: the men step over them)
    for sg in (1, -1):
        # the trawl winches in the lee of the shelter deck, the guide roller each warp leaves by, the gilson winches by the bulwarks
        drum(A, (WN[0], sg * WN[1], WN[2]), 0.96, 1.55, 0.34, foot=D3, wound='wire', fill=0.72, motor=-sg, pitch=0.06, ribs=12)
        drum(A, (14.4, sg * 5.35, D3 + 0.62), 0.46, 0.62, 0.16, foot=D3, wound='wire', fill=0.6, motor=1, ax=(1, 0, 0), brake=False, ribs=8, pitch=0.05)
        bollard(A, 5.6, sg * 5.45, D3); bollard(A, 17.0, sg * 5.45, D3); bollard(A, 47.6, sg * 3.3, fd(47.6), along=(1, -sg * 0.25)); bollard(A, 53.0, sg * 1.45, fd(53.0), along=(1, -sg * 0.4)); vent(A, 21.2, sg * 5.55, D3, 1.0, 0.14); vent(A, 11.6, sg * 5.7, D3, 0.7, 0.08, goose=True)
    # the cranes: the big one on the starboard casing for the codend and the stores, the lighter one to port, booms laid forward along the sides
    knuckle_crane(A, 1.6, -5.25, CZ, 1.35, 0.0, 5.6, 9.0, 3.6, -11.0, s=0.44, col=0.42, rest=(D3, 0.80)); knuckle_crane(A, 1.6, 5.25, CZ, 1.25, 0.0, 4.6, 10.0, 2.8, -13.0, s=0.36, col=0.36, rest=(D3, 0.80))
    # the winch room's small things, the lockers and the hose reels by the bulwark
    if fine():
        for sg in (1, -1):
            for x in (22.3, 26.9): beam(A, (x, sg * 5.95, D3), (x, sg * 5.95, D4 - 0.12), 0.20, 0.16, w, up=(1, 0, 0))
            for y in (2.75, 5.6): acyl(A, (SA + 0.12, sg * y, D3), (SA + 0.12, sg * y, D4 - 0.14), 0.10, lambda q: w, seg=12)
            flood(A, (SA - 0.22, sg * 5.0, D4 - 0.45), (-1, 0, -0.8)); flood(A, (SA - 0.22, sg * 1.6, D4 - 0.45), (-1, 0, -0.8))
        F.hose_reel(A, (21.0, -5.75, D3 + 0.95), (0, 1, 0), 0.30, 0.18, C['galv'], C['red'], C['rubber'])
        coil(A, 6.0, -4.4, D3); coil(A, 48.8, 0.9, fd(48.8)); coil(A, 46.8, -1.9, fd(46.8))
    # forward on the whaleback: the windlass, the ventilators, the escape hatch, the slim foremast with the masthead and the trawl lights
    windlass(A, 51.0, fd(51.0), y=1.05)
    for sg in (1, -1): vent(A, 46.4, sg * 2.4, fd(46.4), 0.95, 0.15); vent(A, 54.6, sg * 0.9, fd(54.6), 0.7, 0.08, goose=True)
    small_hatch(A, 47.8, 0.0, fd(47.8)); acyl(A, (56.45, 0, fd(56)), (56.45, 0, fd(56) + 1.9), 0.04, lambda q: w, seg=seg(8))
    fx, fz = FM; b = 48.9; fz0 = fd(b); tower(A, [(fz0 - 0.02, b + 0.1, 0, 0.70, 0.36), (18.4, b + 0.45, 0, 0.48, 0.28), (21.3, b + 0.9, 0, 0.30, 0.22)], 'mast', 0.12); platform(A, b + 0.35, b + 1.85, -0.75, 0.75, 21.3, h=0.85)
    acyl(A, (fx - 0.15, 0, 21.3), (fx - 0.15, 0, fz + 2.0), 0.07, lambda q: M, seg=seg(12)); lamp(A, (fx, 0, fz), 'lampW'); lamp(A, (fx, 0, fz + 2.0), 'lampG'); acyl(A, (fx - 0.15, 0, fz - 0.16), (fx, 0, fz - 0.16), 0.03, lambda q: M, seg=6)
    # the two all-round reds of rule 27 (not under command, aground), two metres apart on arms to starboard: the game lights them at 'fishW' and
    # 'fishR' (vessel3d.js lanterns twoReds); while she trawls the green and the white above are lit
    for z in NUC: lamp(A, (fx - 0.15, -0.45, z), 'lampR'); acyl(A, (fx - 0.15, 0, z - 0.16), (fx - 0.15, -0.45, z - 0.16), 0.03, lambda q: M, seg=6)
    if mid(): F.ladder(A, (b - 0.62, 0, fz0 + 0.1), (b + 0.58, 0, 21.2), 0.38, C['galv'], side=(0, 1, 0), away=(-1, 0, 0))
    if fine():
        for sg in (1, -1): flood(A, (b + 1.8, sg * 0.5, 21.08), (1, 0, -1)); F.searchlight(A, (b + 1.6, sg * 0.45, 21.72), (1, 0, -0.2), 0.19, w, C['lens'], m_yoke=C['dark'])
    small_gear(A); return [A.done(30)]

def small_gear(A):
    """what the crew use on the trawl deck and forward: the fire main along the bulwarks, the lashing eyes, the control stands at the winches
    and the drum, the shackles, and chains by the doors, the lines on the bollards, the air pipes, the baskets and the boards"""
    if not fine(): return
    flat = lambda x: D3
    for sg in (1, -1):
        wash(A, H, CX + 0.8, SA - 0.8, sg, flat); lashed(A, 5.6, sg * 5.45, D3); lashed(A, 17.0, sg * 5.45, D3); lashed(A, 47.6, sg * 3.3, fd(47.6), along=(1, -sg * 0.25)); eyes(A, [(x, sg * 3.3) for x in (5.0, 7.4, 9.8, 12.2, 15.4)], D3); eyes(A, [(30.2, sg * 4.6), (46.2, sg * 4.2), (49.6, sg * 1.9)], fd)
        air_head(A, 8.6, sg * 5.65, D3); air_head(A, 13.0, sg * 5.65, D3); air_head(A, 26.4, sg * 5.35, D3); air_head(A, 49.6, sg * 2.7, fd(49.6), 0.6); valve(A, 7.6, sg * 5.55, D3); valve(A, 12.0, sg * 5.55, D3)
        panel(A, (22.4, sg * 2.45, D3), (-1, 0)) ; hoses(A, [(26.0, sg * 5.55, D3 + 0.05), (24.4, sg * 5.62, D3 + 0.05), (22.0, sg * 5.62, D3 + 0.05), (15.2, sg * 5.70, D3 + 0.05)])
        for k in range(3): coil(A, 4.3, sg * (3.55 + 0.02 * k), D3 + 0.05 * k, 0.32 - 0.03 * k, 0.03, 3, 'steel')                             # the doors' pennants and chains, coiled at the casings' foot
        camera(A, (SA - 0.18, sg * 3.2, D4 - 0.42), (-1, -sg * 0.2, -0.5))
    panel(A, (16.2, 2.9, D3), (-1, 0.2)); boards(A, 9.0, 11.6, -5.72, D3 + 0.02, 0.62); boards(A, 9.0, 11.6, 5.45, D3 + 0.02, 0.62); baskets(A, 13.8, -4.6, D3, 4); baskets(A, 14.3, -4.75, D3, 2); baskets(A, 20.9, 4.7, D3, 3); bottles(A, 26.72, 3.3, D3, 4, along=(0, 1))
    gangway(A, (36.0, -5.72, D4 + 0.16), (42.0, -5.72, D4 + 0.16))

def tower_():
    """the leaning tower aft of the wheelhouse: a plate leg on the shelter deck raked aft, its arm out over the net drum with the hoists the
    net is lifted by, the platform on the arm with the after masthead light and the net sensor's dome; the exhausts come up through it"""
    A = Acc('tower'); M = C['mast']; T = C['brim']; z0, z1 = D4, 21.4
    loft(A, [octa(26.4, 0, z0, 1.75, 1.55, 0.35), octa(25.2, 0, 17.2, 1.60, 1.35, 0.32)], C['white'], cap1=False); loft(A, [octa(25.2, 0, 17.2, 1.60, 1.35, 0.32), octa(23.7, 0, z1, 1.40, 1.15, 0.28)], T, cap1=False)
    loft(A, [octa(23.7, 0, z1, 1.40, 1.15, 0.28), octa(23.45, 0, z1 + 0.95, 1.30, 1.05, 0.26)], M)
    for y in (-0.82, 0.82): box_beam(A, (23.2, y, z1 + 0.42), (18.2, y, z1 + 0.62), (0.42, 0.80), (0.30, 0.42), T)
    for x in (18.4, 20.4): abox(A, x - 0.13, x + 0.13, -1.0, 1.0, z1 + 0.40, z1 + 0.78, T)
    zp = z1 + 0.92; platform(A, 17.9, 22.2, -1.55, 1.55, zp, h=0.95)
    for y in (-0.82, 0.82):                                                       # the two hoists over the drum
        block(A, (18.9, y, z1 - 0.42), 0.26, (0, 0, -1), (0, 1, 0), 0.20, 'yellow')
        if mid(): acyl(A, (18.9, y, z1 - 0.72), (18.9, y, z1 - 2.6), 0.018, lambda q: C['wire'], seg=5); acyl(A, (18.9, y, z1 - 2.95), (18.9, y, z1 - 2.6), 0.10, lambda q: C['yellow'], seg=10); acyl(A, (18.9, y, z1 + 0.05), (18.9, y, z1 + 0.35), 0.03, lambda q: C['steel'], seg=6)
    if fine(): F.ladder(A, (25.45, -1.50, D4 + 0.2), (23.4, -1.12, z1 + 0.9), 0.38, C['galv'], side=(1, 0, 0), away=(0, -1, 0))
    for y, r in ((-0.45, 0.24), (0.45, 0.24), (0.0, 0.14)):
        q = bend([(23.9, y, z1 + 0.6), (23.9, y, z1 + 1.9), (23.15, y, z1 + 2.45)], r * 1.6, 6 if fine() else 2); sweep(A, q, r, C['steel'], seg(16)); d = (V(q[-1]) - V(q[-2])).normalized(); acyl(A, V(q[-1]) + d * 0.005, V(q[-1]) + d * 0.01, r * 0.88, lambda z: C['black'], seg=seg(14))
    x, zt = TW; tower(A, [(zp, x + 0.35, 0, 0.32, 0.30), (zp + 2.2, x + 0.18, 0, 0.20, 0.18)], 'mast', 0.1); acyl(A, (x + 0.18, 0, zp + 2.2), (x, 0, zt - 0.12), 0.06, lambda q: M, seg=seg(10)); lamp(A, (x, 0, zt), 'lampW')
    acyl(A, (21.3, 0.95, zp), (21.3, 0.95, zp + 0.7), 0.10, lambda q: M, seg=seg(10)); radome(A, (21.3, 0.95, zp + 0.7), 0.42)
    if fine():
        for sg in (1, -1): flood(A, (18.0, sg * 1.35, zp - 0.36), (-1, 0, -1.2)); flood(A, (20.0, sg * 1.45, zp - 0.36), (-0.3, sg * 0.6, -1.2)); whip(A, (21.9, sg * 1.45, zp + 0.9), 2.4)
    return A.done(30)

def house():
    A = Acc('house'); G = Acc('glass'); w = C['white']; z0 = D4 - 0.05; zt = HZ - 0.12
    # the deckhouse: its front sloping back from the whaleback, the sides straight, set in from the ship's sides
    P0 = rplan(HX, HX1 + 0.0, -HY, HY, 0.8); n = len(P0); slope = lambda p: (p[0] - (1.5 if p[0] > HX1 - 1.0 else 0.0), p[1])
    for i in range(n):
        a, b = P0[i], P0[(i + 1) % n]; c, d = slope(a), slope(b); quad(A, [(a[0], a[1], fd(a[0]) - 0.04), (b[0], b[1], fd(b[0]) - 0.04), (d[0], d[1], zt), (c[0], c[1], zt)], w, (b[1] - a[1], -(b[0] - a[0]), 0))
    slant_wins(A, [(HX1, -HY + 0.8, fd(HX1)), (HX1, HY - 0.8, fd(HX1)), (HX1 - 1.5, HY - 0.8, zt), (HX1 - 1.5, -HY + 0.8, zt)], [1.0 + 1.28 * k for k in range(6)], 0.42, 0.78, 0.82)
    st, po, af = Wall(A, G, (HX, -HY), (HX1, -HY)), Wall(A, G, (HX1, HY), (HX, HY)), Wall(A, G, (HX, HY), (HX, -HY))
    wx = (33.0, 34.4, 36.6, 38.0, 40.2, 41.6); st.wins([st.u(x=x) for x in wx], D4 + 1.1, 0.70, 0.72); po.wins([po.u(x=x) for x in wx], D4 + 1.1, 0.70, 0.72); st.door(st.u(x=31.1), D4); po.door(po.u(x=31.1), D4, hinge=-1); af.door(af.u(y=-3.4), D4); af.wins([af.u(y=1.6), af.u(y=3.2)], D4 + 1.1, 0.7, 0.72); af.louvre(af.u(y=-1.9), D4 + 1.0, 0.8, 0.9)
    for W in (st, po): W.lamp(W.u(x=32.0), D4 + 2.2); W.lamp(W.u(x=39.1), D4 + 2.2); W.cabinet(W.u(x=30.2), D4 + 0.6)
    af.lamp(af.u(y=-2.7), D4 + 2.2); af.lamp(af.u(y=4.2), D4 + 2.2)
    BD = rplan(HX - 1.3, HX1 - 1.0, -HY - 1.02, HY + 1.02, 0.9); prism(A, BD, HZ - 0.18, HZ, C['trim'], bottom=C['ceil'], foot=False); cap(A, [(x, y, HZ) for x, y in BD], C['deck'], (0, 0, 1))
    if fine():
        for sg in (1, -1):
            for x in frange(HX + 0.3, HX1 - 2.2, 2.1):
                for e in (1, -1): A.poly([(x + 0.02 * e, sg * HY, HZ - 0.72), (x + 0.02 * e, sg * (HY + 0.86), HZ - 0.18), (x + 0.02 * e, sg * HY, HZ - 0.18)], w, (e, 0, 0))
    e = 0.07; xi, xo, yo = HX - 1.3 + e, HX1 - 1.0 - e, HY + 1.02 - e; rail(A, [(xi, -4.35, HZ), (xi, -yo + 0.8, HZ), (xi + 0.8, -yo, HZ), (xo - 0.8, -yo, HZ), (xo, -yo + 0.8, HZ), (xo, yo - 0.8, HZ), (xo - 0.8, yo, HZ), (xi + 0.8, yo, HZ), (xi, yo - 0.8, HZ), (xi, -3.45, HZ)])
    stair(A, (HX - 3.15, -3.9, D4), (HX - 1.28, -3.9, HZ))
    q = wheelhouse(A, G, WX0, WX1, WY, WF, WS, WH, a=2.6, e=2.9, lean=(0.52, 0.26, 0.30), brim=(0.75, 0.42, 0.55), hf=0.38, slope=(1.25, 0.55), pitch=1.3, doors=((1, 32.0, 32.85), (-1, 32.0, 32.85))); zr = q['zr']; ladder(A, WX0 - 0.10, 3.9, HZ, q['zt'], (-1, 0, 0))
    side_lights(A, *SL)
    # the radar mast on the roof: a broad plate arch with two wings for the big domes, the scanners on its two platforms and the aerials
    mx = 35.0
    for sg in (1, -1): loft(A, [octa(mx, sg * 1.35, zr - 0.02, 1.05, 0.34, 0.14), octa(mx - 0.75, sg * 1.05, zr + 2.5, 0.72, 0.28, 0.12)], C['mast'], cap1=False)
    abox(A, mx - 1.65, mx + 0.25, -2.35, 2.35, zr + 2.5, zr + 2.66, C['trim']); platform(A, mx - 1.75, mx + 0.75, -2.45, 2.45, zr + 2.78)
    z1 = zr + 2.78
    for sg, R in ((1, 0.72), (-1, 0.72)): acyl(A, (mx - 0.9, sg * 1.62, z1), (mx - 0.9, sg * 1.62, z1 + 0.45), 0.16, lambda z: C['mast'], seg=seg(14)); radome(A, (mx - 0.9, sg * 1.62, z1 + 0.45), R)
    tower(A, [(z1, mx - 0.55, 0, 0.55, 0.45), (z1 + 3.0, mx - 1.15, 0, 0.34, 0.30)], 'mast', 0.14); z2 = z1 + 3.0; platform(A, mx - 1.9, mx - 0.1, -0.85, 0.85, z2, h=0.85); acyl(A, (mx - 1.15, 0, z2), (mx - 1.3, 0, z2 + 2.4), 0.06, lambda z: C['mast'], seg=seg(10))
    kp = lambda W: [(W.u(x=35.5) - 0.5, W.u(x=35.5) + 0.5)]; st.fit(D4, HZ - 0.18, [st.u(x=31.1)], keep=kp(st)); po.fit(D4, HZ - 0.18, [po.u(x=31.1)], keep=kp(po)); af.fit(D4, HZ - 0.18, [af.u(y=-3.4)], u0=0.9, u1=af.L - 0.6, keep=[(af.u(y=0.8), af.u(y=-0.2))]); po.hydrant(po.u(x=43.4), D4)
    for W in (st, po): W.drain(W.u(x=32.3), D4, HZ - 0.15); W.drain(W.u(x=39.0), D4, HZ - 0.15)
    roof_gear(A, q, WX1 - 4.0, y=1.0); mast_cables(A, mx - 0.9, z1 + 0.1, mx - 1.52, z2)
    for sg in (1, -1): camera(A, (HX - 1.2, sg * 2.0, HZ - 0.36), (-1, sg * 0.1, -0.5)); eyes(A, [(x, sg * 5.6) for x in (33.6, 35.4, 37.2, 39.0, 40.8)], HZ, (1, 0))
    if mid(): scanner(A, (mx + 0.25, 0, z1), 2.6); scanner(A, (mx - 0.42, 0.0, z2), 1.8, turn=65); scanner(A, (WX1 - 2.6, 2.3, zr), 1.8, turn=-35)
    if fine():
        ladder(A, mx - 1.10, 1.22, zr + 0.1, z1, (-1, 0, 0), w=0.36); ladder(A, mx - 1.36, 0, z1, z2, (-1, 0, 0), w=0.36)
        for sg in (1, -1):
            whip(A, (mx - 1.65, sg * 2.3, z1), 4.2); whip(A, (mx - 1.3, sg * 0.4, z2 + 0.9), 2.0); acyl(A, (mx - 1.24, 0, z2 + 1.2), (mx - 1.24, sg * 0.6, z2 + 1.2), 0.025, lambda z: C['mast'], seg=6); whip(A, (32.0, sg * 3.6, zr), 3.2); F.gps(A, (mx + 0.55, sg * 2.2, z1), C['mast'], m_post=C['mast'])
            F.searchlight(A, (WX1 - 0.55, sg * 1.8, zr + 0.45), (1, 0, -0.12), 0.23, w, C['lens'], m_yoke=C['dark']); flood(A, (WX1 - 0.25, sg * 0.7, zr + 0.16), (1, 0, -0.7)); flood(A, (WX1 - 1.6, sg * 3.5, zr + 0.16), (0.5, sg * 0.7, -0.7)); flood(A, (WX0 + 0.1, sg * 2.2, zr + 0.16), (-1, 0, -0.7)); flood(A, (WX0 + 0.1, sg * 3.6, zr + 0.16), (-1, sg * 0.2, -0.7))
    return [tower_(), A.done(30)], [G.done(30)]

def under():
    if not mid(): return []                                                        # (under water, unseen from where the far model stands)
    A = Acc('under'); skeg(A, H, 4.9, 17.0, -0.02, 0.30, 4.7, 1.95); screw(A, H, 4.1, 1.95, 1.75, blades=4, rud=(2.3, 0.10, 0.25, 3.05)); bilge_keel(A, H, 17.0, 36.0, 1.05, 0.40); tunnel(A, H, 43.4, 2.0, 0.80); tunnel(A, H, 7.6, 2.9, 0.62)
    if fine():
        for sg in (1, -1):
            for x in (10.0, 17.0, 24.0, 31.0, 38.0): p, n, t = H.surf(x, 2.6, sg); F.anode(A, p, n, t, C['anode'])
    return [A.done(35)]

def build(fine_=True):
    if not fine_: LV[0] = 0
    s = hull() + stern() + decks() + deck_gear() + under(); h, g = house()
    if not fine_: LV[0] = 2
    return [q for q in s + h if q], [q for q in g if q]

to_game, to_game_n = frame(WL, XM)
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; pi = math.pi; R = lambda v: round(v, 4); sy = 5.85
    hw = lambda sg: {'fair':G(*H.at(50.65, 9.7, sg, 0.03)), 'pipe':G(53.1, sg * 1.05, fd(53.1) + 0.05)}; hx = HX
    work = lambda x, y, z: [G(x, y, z), [1, 0.95, 0.85], 'work']
    return {'bower':dict(hw(-1), kind='hall', kg=1800, gypsy=G(51.0, -1.05, fd(51.0) + 0.96), side=1, deck=True, spare=hw(1)),
            'eye':G(41.0, -0.9, WF + 1.72), 'skipperAt':G(40.6, -0.9, WF), 'hp':-0.12, 'fov':58,
            'crewSpots':[G(8.4, 3.2, D3) + [1.57], G(15.6, -3.4, D3) + [0.0], G(6.0, -3.4, D3) + [3.14], G(20.8, 3.4, D3) + [0.0]],
            'lights':[[G(FM[0], 0, FM[1]), [1, 0.95, 0.85], 'masthead'], [G(TW[0], 0, TW[1]), [1, 0.95, 0.85], 'masthead2'], [G(*SL), [1, 0.12, 0.1], 'port'], [G(SL[0], -SL[1], SL[2]), [0.1, 1, 0.35], 'stbd'], [G(*SN), [1, 0.95, 0.85], 'stern'],
                      [G(FM[0] - 0.15, -0.45, NUC[0]), [1, 0.12, 0.1], 'fishW'], [G(FM[0] - 0.15, -0.45, NUC[1]), [1, 0.12, 0.1], 'fishR'],
                      work(XA + 0.9, 3.0, 15.3), work(XA + 0.9, -3.0, 15.3), work(SA - 0.2, 5.0, D4 - 0.45), work(SA - 0.2, -5.0, D4 - 0.45), work(18.0, 0, 21.9)],
            'doors':[{'at':G(SF - 0.03, 1.4, D3), 'w':0.8, 'h':1.95, 'in':G(SF + 1.0, 1.4, D3), 'to':'mess', 'hinge':'port'}, {'at':G(SF - 0.03, -1.4, D3), 'w':0.8, 'h':1.95, 'in':G(SF + 1.0, -1.4, D3), 'to':'mess', 'hinge':'stbd'},
                     {'at':G(CX + 0.03, -4.55, D3), 'w':0.8, 'h':1.95, 'in':G(CX - 0.8, -4.55, D3), 'to':'casing', 'hinge':'stbd'}, {'at':G(CX + 0.03, 4.55, D3), 'w':0.8, 'h':1.95, 'in':G(CX - 0.8, 4.55, D3), 'to':'casing', 'hinge':'port'},
                     {'at':G(31.1, -HY - 0.03, D4), 'w':0.8, 'h':1.95, 'in':G(31.1, -HY + 1.0, D4), 'to':'mess', 'hinge':'aft'}, {'at':G(31.1, HY + 0.03, D4), 'w':0.8, 'h':1.95, 'in':G(31.1, HY - 1.0, D4), 'to':'mess', 'hinge':'aft'}, {'at':G(HX - 0.03, -3.4, D4), 'w':0.8, 'h':1.95, 'in':G(HX + 1.0, -3.4, D4), 'to':'mess', 'hinge':'stbd'},
                     {'at':G(32.42, -WY - 0.03, WF), 'w':0.8, 'h':1.95, 'in':G(32.42, -WY + 1.0, WF), 'to':'helm', 'hinge':'aft'}, {'at':G(32.42, WY + 0.03, WF), 'w':0.8, 'h':1.95, 'in':G(32.42, WY - 1.0, WF), 'to':'helm', 'hinge':'aft'}],
            'nameHouse':brim_name(G, WX0, WX1, WY, WH, 2.6, 2.9, (0.52, 0.26), (0.75, 0.42), 0.38),
            'names':[strip(G, H, 1, 41.6, 48.6, lambda x: edge(x) - 1.65, lambda x: edge(x) - 0.65), strip(G, H, -1, 41.6, 48.6, lambda x: edge(x) - 1.65, lambda x: edge(x) - 0.65), across(G, XA - 0.03, 5.2, 2.5, 7.35, 8.2)],
            # the gutting bench and the bleeding tub: each side of the trawl's track, clear of the winches by the bulwarks
            'work':{'table':G(14.0, 4.4, D3), 'tub':G(13.5, -4.0, D3)},
            'deck':{'y':round(D3 - WL, 3), 'z':round(-(14.0 - XM), 3)}, 'gw':round(BZ - WL, 3), 'stern':round(XM - XA, 3), 'bow':round(-(XF - XM), 3), 'side':HB, 'beam':12.5, 'pl':24.0, 'rl':4.7, 'open':False, 'hand':False,
            'pole':G(XA + 0.75, 0, 17.4), 'hauler':G(16.0, -5.9, D3 + 1.0), 'filler':G(20.6, 5.9, D3 + 0.4), 'exhaust':G(23.2, 0, 24.0),
            'stairs':[{'from':G(CW[0] - 0.25, (CW[2] + CW[3]) / 2, D3), 'to':G(CW[1] + 0.25, (CW[2] + CW[3]) / 2, D4)}, {'from':G(HX - 3.5, -3.9, D4), 'to':G(HX - 0.9, -3.9, HZ)}],
            'kit':{'raft':[G(29.58, 5.25, HZ) + [R(pi / 2)], G(29.58, -5.25, HZ) + [R(pi / 2)]], 'mob':G(25.4, 3.60, D4) + [0, -1, 0],
                   'buoys':[G(35.5, -HY - 0.02, D4 + 1.35) + [R(pi / 2)], G(35.5, HY + 0.02, D4 + 1.35) + [R(-pi / 2)], G(CX + 0.02, -5.52, D3 + 1.35) + [R(pi)], G(CX + 0.02, 5.52, D3 + 1.35) + [R(pi)], G(HX - 0.02, 0.3, D4 + 1.35) + [0], G(SF - 0.02, -3.6, D3 + 1.3) + [0]]},
            'trawl':{'door':G(GX, GY, GZ), 'doorW':DOOR_W, 'doorH':DOOR_H, 'rampTop':G(RX, 0, D3 + 0.1), 'rampFoot':G(XA, 0, ramp(XA)), 'drum':G(DR[0], 0, DR[1]), 'winch':G(WN[0], WN[1], WN[2]), 'block':G(18.9, 0, 21.0)}}

def check():
    out = []; H.check(out, 60.3, 12.5, 2200); lantern_rules(out, H, (FM[0], 0, FM[1]), (TW[0], 0, TW[1]), SL, SN, 60.3, 12.5, lambda x: D3)
    warp = lambda x: (WN[2] + 0.7) + (GZ + 0.55 - WN[2] - 0.7) * (WN[0] - x) / (WN[0] - GX)
    out.append(('varpen går klar: %.2f m under skjermdekkets underkant, %.2f m over akterhusene' % (D4 - 0.30 - warp(SA), warp(CX) - CZ), D4 - 0.30 - warp(SA) > 0.02 and warp(CX) - CZ > 1.0)); out.append(('høyeste punkt %.2f m over vannet (air 24,3)' % (TW[1] + 0.2 - WL), TW[1] + 0.2 - WL <= 24.3))
    out.append(('slippen %.0f grader, foten %.2f m over vannet' % (math.degrees(math.atan2(D3 - RZ, RX - XA)), RZ - WL), True)); out.append(('fritt under skjermdekket %.2f m' % (D4 - 0.14 - D3), D4 - 0.14 - D3 >= 1.9)); return report(out)

def parts(): return trawl_parts(to_game)
def render_only():
    """for the pictures: the doors hanging in the gallows and the trawl on its drum, as the game sets them out"""
    out = []
    for sg in (1, -1): d = trawl_door(); d.location = (GX, sg * GY, GZ - 0.70); d.rotation_euler = (0, 0, 0 if sg > 0 else math.pi); out.append(d)
    n = netroll(); n.location = (DR[0], 0, DR[1]); return out + [n]

EYE = (41.0, 0.9, WF + 1.72); ZC = D3; K5 = ((20.9, -4.6, D3 + 5.6), (6.0, 0.6, D3))
CLOSE = [('deck', (17.6, -3.4, 20.6), (5.0, 0.4, 11.0), 20, True, False), ('stern', (-24.0, -9.0, 14.0), (0.0, 0.0, 11.5), 38, True, False), ('winch', (9.0, -4.5, 14.0), (24.0, 0.8, 12.2), 26, True, False), ('fcsl', (66.0, -15.0, 24.0), (47.5, 0, 14.5), 38, True, False), ('house', (56.0, -24.0, 21.0), (35.0, 0, 16.5), 42, True, False), ('tower', (6.0, -16.0, 24.0), (24.0, 0, 18.5), 35, True, False), ('bow', (80.0, -18.0, 9.0), (50.0, 0, 9.5), 45, True, False), ('door', (-14.0, 11.0, 14.5), (-2.0, 2.4, 13.5), 35, True, False)]
CLOSE += K.views(type('m', (), dict(XA=XA, XF=XF, WL=WL)))

if __name__ == '__main__': K.run(sys.modules[__name__], 'tral60', 'bunntral', 'stern trawler 60 m', 60.3, 12.5, 4.7, (27.0, 12.0, 66.0), parts)
