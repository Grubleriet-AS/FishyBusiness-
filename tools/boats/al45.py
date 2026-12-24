"""The autoliner (autoliner), a 45 m longliner with a closed working deck, built new on the ocean fleet's shared parts (havkit.py). The
main measures are the general arrangement's Jonas showed on 06.10.2026 («45 m Longliner», 45.38 m over all, 10.45 m moulded, the decks at
4.75, 7.15 and 9.55 m); her look follows photographs of longliners at sea (docs/skipsmodeller/havflaaten-grunnlag.md): the hull closed all the
way up with portholes in two rows, a whaleback forecastle over the open well with the hatch and the crane, the raked foremast, the
wheelhouse amidships on a full deck of its own, the casing and the funnel aft of it to port.

She fishes from inside: the line is hauled through a port in the starboard side on the main deck (the plating open, a sliding door aft of
it, a roller in the sill, rub bars down the side under it), and set through a port in the transom and down a slide. The autoline hauler
is the game's (tools/gear/autoline.py), as are the rafts, the lifebuoys and the rescue boat (kit). Exterior only (CLAUDE.md).

    python3.11 tools/boats/al45.py check | fast | dry | export
Frame: x forward from the after perpendicular, y to port, z up from the base line; the waterline is z = 3.30."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import havkit as K
from havkit import *
from havkit import C

WL = 3.30; XA, XF = -2.00, 43.40; XM = (XA + XF) / 2; HB = 5.225
D1, D2, D3 = 4.75, 7.15, 9.55                   # the main deck (the factory and the hauling station), the 2nd deck, the weather deck
FX, FD = 30.6, 11.90                            # the forecastle: its after bulkhead and its deck
HX, HX2, HY, HZ = 10.6, 19.3, 4.10, 12.05       # the deckhouse on the weather deck and the bridge deck over it
WX0, WX1, WY, WF, WS, WH = 11.9, 18.9, 3.75, HZ, 13.12, 14.18   # the wheelhouse: its floor, the windows' sill and head
# the hauling station (H2d): the port in the starboard side, its floor and depth; the doorway, the fish chute and the slide astern
HP_X0, HP_X1, HP_Z0, HP_Z1 = 20.7, 23.5, 5.5, 7.05; HP_IN = 2.5; HP_FOOT = 22.1; DOOR = (0.05, 0.75); CHUTE = (0.80, 1.25)
SLIDE = ((-2.02, 4.85), (-3.0, 4.32)); SET = (-3.95, -2.85, 4.80, 5.95)
CR_AX = (20.6, -2.6, D3 + 1.6); CR_HEEL = (20.7, -2.6, D3 + 2.6); CR_PARK = (28.4, -2.4, D3 + 2.45)     # the well's crane (H2d2): its slewing axis, heel pin and parked tip
HX0, HX1, HY0, HY1 = 20.35, 22.85, 0.35, 2.85; HCH = 0.35                                                 # the cargo hatch's coaming
FM = (32.9, 20.75)                              # the foremast's top platform (x, z)
RM = 9.85                                       # the after masthead light's x on the radar mast

fd = lambda x: FD + 0.30 * ss(FX, 43.0, x)
def top(x, sg=1): return D3 + 1.00 + (FD + 0.20 - D3 - 1.00) * ss(27.4, 30.4, x) + 0.30 * ss(FX, 43.0, x)
def zs(x): return D3 + 0.02 + (FD - D3) * ss(24.0, 40.0, x)
def edge(x): return D3 - 0.10 + 1.35 * ss(20.0, 43.0, x) ** 1.4                                          # where the red ends and the white begins
S1 = lambda x: 7.62 + 1.55 * ss(20.0, 43.0, x) ** 1.4
S2 = lambda x: S1(x) + 0.13
AFZ, BTZ = 3.52, 3.80                           # the bottom paint's top and the white line over it

def paint(c, sg):
    x, z = c.x, c.z
    if z < AFZ: return C['af']
    if z < BTZ: return C['stripe']
    if z > edge(x): return C['white']
    if S1(x) < z < S2(x) and x < 39.5: return C['stripe']
    return C['hull']

H = Hull(WL=WL, XA=XA, XF=XF, XN=42.45, X_ENT=24.5,
    LOW=[(XA, 3.02), (-1.2, 2.62), (0.0, 2.15), (1.5, 1.58), (3.0, 0.98), (4.5, 0.42), (6.0, 0.03), (8.0, -0.18), (10.0, -0.24), (24.5, -0.20)],
    HBW=[(XA, 4.35), (-1.0, 4.75), (1.5, 5.05), (5.0, 5.20), (8.0, HB), (24.5, HB)], HBD=[(XA, 4.80), (-1.4, 4.98), (-0.5, 5.10), (1.5, 5.20), (4.0, HB), (24.5, HB)],
    NX=[(XA, 2.1), (0.4, 2.25), (3.0, 2.8), (7.0, 3.8), (11.0, 4.5), (24.5, 4.6)], ZS=[(-3.0, D3), (24.5, D3)],
    STEM=[(0.1, 37.8), (0.8, 38.9), (1.8, 39.7), (3.3, 40.45), (5.0, 40.95), (6.5, 41.35), (8.5, 42.02), (10.5, 42.75), (12.4, 43.4)],
    PW=[(0.0, 1.55), (2.0, 1.75), (WL, 2.05), (6.0, 2.6), (9.5, 3.3), (12.4, 3.7)],
    BULB=[(34.8, -0.4, 1.10, 1.62), (36.4, 0.48, 1.24, 1.62), (37.8, 0.86, 1.33, 1.66), (39.1, 1.02, 1.36, 1.68), (40.3, 1.02, 1.36, 1.70)], KF=0.6,
    top=top, mat=paint, lines=[(lambda x: AFZ, 3), (lambda x: BTZ, 1), (S1, 12), (S2, 1), (edge, 5)], NTOP=6, xtra=[27.6, 28.0, 28.4, 28.8, 29.2, 29.6, 30.0, 30.4])
hb = H.y

def colours(): palette(hull=(0.44, 0.045, 0.040), af=(0.10, 0.12, 0.15), trim=(0.92, 0.92, 0.90), deck=(0.24, 0.36, 0.30)); C['brim'] = mat('brimred', (0.44, 0.045, 0.040), 0.5, zone=2)

PH1 = [9.0 + 1.5 * k for k in range(6)] + [24.6 + 1.5 * k for k in range(8)]     # the portholes of the 2nd deck (the cabins and the mess)
PH2 = [25.4 + 1.7 * k for k in range(6)]                                          # and of the main deck forward
def holes():
    out = []
    for sg in (1, -1):
        out += [(sg, x - 0.20, x + 0.20, S1(x) + 0.73, S1(x) + 1.13, 0.2, 'glass', 0.05) for x in PH1] + [(sg, x - 0.18, x + 0.18, 5.92, 6.28, 0.18, 'glass', 0.05) for x in PH2 if sg > 0 or x > 27.5]
        out += [(sg, x - 0.36, x + 0.36, D3 + 0.05, D3 + 0.33, 0.10, 'thru', 0.1) for x in (1.6, 5.2, 8.8, 13.0, 17.0, 20.4, 23.6, 26.6)]   # the freeing ports
        out += [(sg, x - 0.24, x + 0.24, D3 + 0.50, D3 + 0.80, 0.14, 'thru', 0.1) for x in (0.2, 7.0, 25.0)]                                 # the mooring chocks
        out.append((sg, 38.15, 39.95, 7.55, 9.05, 0.25, 'pocket', 0.55))                                                                    # the anchor's pocket
    out += [(1, 14.2, 15.3, 5.05, 5.65, 0.08, 'louvre', 0.20), (1, 11.6, 12.0, 5.2, 5.5, 0.12, 'box', 0.3), (-1, 12.6, 13.0, 5.1, 5.35, 0.12, 'box', 0.3)]
    out.append((-1, HP_X0, HP_X1, HP_Z0, HP_Z1, 0.12, 'cut', 0.05)); return out

STREAK = [(x, s, D3 + 0.02, 0.22) for s in (1, -1) for x in (1.6, 8.8, 17.0, 23.6)] + [(38.9, 1, 7.5, 0.30), (39.2, -1, 7.5, 0.30), (11.8, 1, 5.2, 0.25), (12.8, -1, 5.1, 0.30), (21.6, -1, 5.4, 0.18), (22.6, -1, 5.4, 0.14)]

def hull():
    o = H.build(); A = Acc('hulltrim'); Hs = holes()
    if mid(): L = [h for h in Hs if fine() or h[6] in ('cut', 'pocket', 'thru')]
    else: L = []
    I = Acc('inside'); low = lambda x: D3
    for sg in (1, -1):
        H.inside(I, XA + 0.10, FX - 0.02, sg, low, lambda x: top(x), knees=1.5)
        H.inside(I, FX, XF - 0.25, sg, fd, lambda x: top(x), pipe=0.05)
    H.transom_in(I, D3, top(XA)); ins = I.done(35)
    if L: H.cut(o, L, depth=0.05, others=[ins])
    H.recess(A, o if mid() else None, *SET, 1.6)
    H.line(A, None, L, lambda x, z: C['white'] if z > edge(x) else C['hull'])
    if fine(): tint(o, hull_wear(WL, AFZ, STREAK))
    for sg in (1, -1):                                                            # the rubbing strakes, the knuckle at the weather deck
        H.strake(A, XA + 0.1, 35.5, lambda x: D2 + 0.08, sg, C['hull'], 0.085); H.strake(A, XA + 0.1, 39.0, lambda x: D3 - 0.02 + (edge(x) - D3 + 0.10), sg, C['white'], 0.06)
        if sg > 0: H.strake(A, 2.0, 30.0, lambda x: D1 + 0.05, sg, C['hull'], 0.085)
        else: H.strake(A, 2.0, HP_X0 - 0.4, lambda x: D1 + 0.05, sg, C['hull'], 0.085); H.strake(A, HP_X1 + 0.4, 30.0, lambda x: D1 + 0.05, sg, C['hull'], 0.085)
    zl = [(lambda x: 6.45, 0.0, 38.5), (lambda x: 4.35, 3.0, 37.5)]
    seams(A, H, [2.8 + 5.6 * k for k in range(7)], BTZ + 0.05, lambda x: edge(x) - 0.1, zl, keep=lambda x, z, sg: not (sg < 0 and HP_X0 - 0.4 < x < 27.4 and 3.6 < z < 7.4) and not any(h[0] == sg and h[1] - 0.15 < x < h[2] + 0.15 and h[3] - 0.15 < z < h[4] + 0.15 for h in Hs))
    marks(A, H, lambda z: H.x_stem(max(z, 2.6)) - 1.2, 0.6, 2.8, 4.2, thr=(33.9, 4.6), bulb=36.6, zm=4.55)
    if mid():                                                                      # the loading door in the port side, shut, with its hinges
        q = rrect(17.4, 6.0, 2.6, 1.9, 0.2, n=5); sweep(A, [H.at(x, z, 1, 0.015) for x, z in q], 0.035, C['hull'], 6, closed=True)
        for x in (16.7, 18.1): acyl(A, H.at(x - 0.14, 7.0, 1, 0.05), H.at(x + 0.14, 7.0, 1, 0.05), 0.05, lambda z: C['steel'], seg=8)
    return [o, ins, A.done(30)]

def station():
    """the hauling station behind the port: the floor, the walls and the roof, the doorway and the fish chute in its back wall, the lamp, the
    gaff; outside it the sill's roller, the sliding door on its rails, the bright doubling plate and the rub bars under the port"""
    A = Acc('station'); x0, x1, z0, z1 = HP_X0, HP_X1, HP_Z0, HP_Z1; y = hb(HP_FOOT, 6.2); yi = y - HP_IN; r = 0.06
    if not mid(): A.poly([(x0, -y - 0.03, z0), (x1, -y - 0.03, z0), (x1, -y - 0.03, z1), (x0, -y - 0.03, z1)], C['dark'], (0, -1, 0)); return [A.done(30)]
    o = y - 0.045
    for p, m, n in (([(x0, -o, D1), (x1, -o, D1), (x1, -yi, D1), (x0, -yi, D1)], 'work', (0, 0, 1)), ([(x0, -o, z1), (x1, -o, z1), (x1, -yi, z1), (x0, -yi, z1)], 'inner', (0, 0, -1)), ([(x0, -o, D1), (x0, -yi, D1), (x0, -yi, z1), (x0, -o, z1)], 'inner', (1, 0, 0)),
                    ([(x1, -o, D1), (x1, -yi, D1), (x1, -yi, z1), (x1, -o, z1)], 'inner', (-1, 0, 0)), ([(x0, -yi, D1), (x1, -yi, D1), (x1, -yi, z1), (x0, -yi, z1)], 'inner', (0, -1, 0)), ([(x0, -o + 0.02, D1), (x1, -o + 0.02, D1), (x1, -o + 0.02, z0), (x0, -o + 0.02, z0)], 'inner', (0, 1, 0))): quad(A, p, C[m], n, su=0.45)
    e = lambda xa, xb, za, zb, m, d=0.0: A.poly([(xa, -yi - 0.012 - d, za), (xb, -yi - 0.012 - d, za), (xb, -yi - 0.012 - d, zb), (xa, -yi - 0.012 - d, zb)], C[m], (0, -1, 0))
    for xa, xb, za, zb in ((x0 + DOOR[0], x0 + DOOR[1], D1, D1 + 1.95), (x0 + CHUTE[0], x0 + CHUTE[1], D1, D1 + 0.42), (HP_FOOT - 0.25, HP_FOOT + 0.25, D1 + 1.45, D1 + 1.95)):
        e(xa, xb, za, zb, 'dark')
        for ua, ub, va, vb in ((xa - r, xa, za, zb + r), (xb, xb + r, za, zb + r), (xa, xb, zb, zb + r)): abox(A, ua, ub, -yi - 0.045, -yi - 0.004, va, vb, C['steel'])
    abox(A, x0 + CHUTE[0], x0 + CHUTE[1], -yi - 0.30, -yi - 0.005, D1 + 0.004, D1 + 0.022, C['bright'])
    abox(A, HP_FOOT - 0.5, HP_FOOT + 0.5, -y + 0.55, -y + 0.72, z1 - 0.07, z1 - 0.004, C['lampW'])                                       # the lamp in the roof
    acyl(A, (x0 + 0.05, -y + 0.35, D1 + 1.9), (x0 + 0.05, -y + 0.35, D1 + 0.5), 0.016, lambda z: C['yellow'], seg=6)                    # a gaff on its hooks
    for z in (D1 + 1.05, ): acyl(A, (x1 - 0.05, -y + 0.25, z), (x1 - 0.05, -yi - 0.3, z), 0.022, lambda q: C['galv'], seg=6)             # a hand rail
    acyl(A, (HP_FOOT - 0.55, -y - 0.10, z0 + 0.06), (HP_FOOT + 0.55, -y - 0.10, z0 + 0.06), 0.085, lambda z: C['bright'], seg=seg(16))   # the roller in the sill
    for x in (HP_FOOT - 0.62, HP_FOOT + 0.62): obox(A, (x, -y - 0.07, z0 + 0.02), (0.025, 0, 0), (0, 0.10, 0), (0, 0, 0.13), C['steel'])
    abox(A, x0, x1, -y - 0.02, -y + 0.12, z0 - 0.035, z0 + 0.006, C['bright'])
    P = lambda x, z, d: V((x, -(hb(x, z) + d), z))
    for i, (xa, xb) in enumerate(zip(frange(x0 - 0.1, x1 + 0.1, 0.6), frange(x0 - 0.1, x1 + 0.1, 0.6)[1:])):                           # the doubling plate the fish and the line wear bright
        zz = frange(BTZ + 0.10, z0 - 0.05, 0.4)
        for za, zb in zip(zz, zz[1:]): A.poly([P(xa, za, 0.012), P(xb, za, 0.012), P(xb, zb, 0.012), P(xa, zb, 0.012)], C['galv'], (0, -1, 0))
    for x in frange(x0, x1, 0.56): sweep(A, [P(x, z, 0.0) for z in frange(BTZ - 0.1, z0 - 0.06, 0.5)], 0.055, C['galv'], 7)
    xd0, xd1 = x1 + 0.25, x1 + 0.25 + 3.0                                                                                                 # the sliding door, open, on its rails
    zz = frange(z0 - 0.12, z1 + 0.12, 0.45); xx = frange(xd0, xd1, 0.6)
    for a, b in zip(xx, xx[1:]):
        for c, d in zip(zz, zz[1:]): A.poly([P(a, c, 0.13), P(b, c, 0.13), P(b, d, 0.13), P(a, d, 0.13)], C['white'], (0, -1, 0))
        A.poly([P(a, zz[-1], 0.13), P(b, zz[-1], 0.13), P(b, zz[-1], 0.06), P(a, zz[-1], 0.06)], C['white'], (0, 0, 1)); A.poly([P(a, zz[0], 0.13), P(b, zz[0], 0.13), P(b, zz[0], 0.06), P(a, zz[0], 0.06)], C['white'], (0, 0, -1))
    for x, s in ((xd0, -1), (xd1, 1)): A.poly([P(x, zz[0], 0.13), P(x, zz[-1], 0.13), P(x, zz[-1], 0.06), P(x, zz[0], 0.06)], C['white'], (s, 0, 0))
    for x in frange(xd0 + 0.5, xd1 - 0.5, 1.0): beam(A, P(x, zz[0] + 0.08, 0.15), P(x, zz[-1] - 0.08, 0.15), 0.07, 0.05, C['white'], up=(0, -1, 0))
    for z in (zz[0] - 0.05, zz[-1] + 0.05): sweep(A, [P(x, z, 0.06) for x in frange(x0 - 0.2, xd1 + 0.15, 0.5)], 0.045, C['steel'], 6)
    for z in (6.2,): acyl(A, P(xd0 + 0.18, z - 0.2, 0.18), P(xd0 + 0.18, z + 0.2, 0.18), 0.02, lambda q: C['galv'], seg=6)
    (sx0, sz0), (sx1, sz1) = SLIDE; yw = 0.24                                                                                             # the slide astern the line runs down
    A.poly([(sx0 + 0.3, -3.4 - yw, sz0 + 0.02), (sx0 + 0.3, -3.4 + yw, sz0 + 0.02), (sx0, -3.4 + yw, sz0), (sx0, -3.4 - yw, sz0)], C['bright'], (0, 0, 1)); A.poly([(sx0, -3.4 - yw, sz0), (sx0, -3.4 + yw, sz0), (sx1, -3.4 + yw, sz1), (sx1, -3.4 - yw, sz1)], C['bright'], (-0.4, 0, 1)); A.poly([(sx0, -3.4 - yw, sz0 - 0.03), (sx0, -3.4 + yw, sz0 - 0.03), (sx1, -3.4 + yw, sz1 - 0.03), (sx1, -3.4 - yw, sz1 - 0.03)], C['steel'], (0.4, 0, -1))
    for s in (-1, 1):
        beam(A, (sx0, -3.4 + s * yw, sz0 + 0.05), (sx1, -3.4 + s * yw, sz1 + 0.05), 0.03, 0.18, C['bright']); acyl(A, (sx1 + 0.12, -3.4 + s * (yw - 0.03), sz1 - 0.02), (XA - 0.02, -3.4 + s * (yw - 0.03), sz1 - 0.62), 0.032, lambda z: C['steel'], seg=6)
    acyl(A, (sx1, -3.4 - yw, sz1 + 0.02), (sx1, -3.4 + yw, sz1 + 0.02), 0.05, lambda z: C['bright'], seg=12)
    obox(A, (XA - 0.04, (SET[0] + SET[1]) / 2, SET[3] + 0.68), (0.025, 0, 0), (0, (SET[1] - SET[0]) / 2 + 0.03, 0), (0, 0, 0.58), C['white'])   # the setting port's shutter, swung up flat on the transom
    for d in (-0.3, 0.3): obox(A, (XA - 0.08, (SET[0] + SET[1]) / 2 + d, SET[3] + 0.68), (0.025, 0, 0), (0, 0.035, 0), (0, 0, 0.55), C['white']); acyl(A, (XA - 0.05, -3.4 + d - 0.08, SET[3] + 0.09), (XA - 0.05, -3.4 + d + 0.08, SET[3] + 0.09), 0.045, lambda z: C['steel'], seg=8)
    return [A.done(30)]

def decks():
    A = Acc('decks'); w = C['white']; flat = lambda x: D3
    H.deck(A, XA + 0.08, FX, flat, C['deck'], inset=0.09, cuts=[(HX0 + 0.05, HX1 - 0.05, HY0 + 0.05, HY1 - 0.05), (HX + 0.3, HX2 - 0.4, -HY + 0.3, HY - 0.3)])
    H.deck(A, FX - 0.05, XF - 0.35, fd, C['deck'], inset=0.09)
    # the forecastle's after bulkhead: two doors into the store, louvres, the stairs up on both sides, and the rail along the edge
    yb = lambda z: H.y(FX, z) - 0.09
    for a, b in zip(frange(-yb(D3), yb(D3), 1.3), frange(-yb(D3), yb(D3), 1.3)[1:]): quad(A, [(FX, a, D3), (FX, b, D3), (FX, b, fd(FX)), (FX, a, fd(FX))], w, (-1, 0, 0))
    W = Wall(A, None, (FX, 5.0), (FX, -5.0)); W.door(W.u(y=1.1), D3); W.door(W.u(y=-0.6), D3, hinge=-1); W.louvre(W.u(y=2.5), D3 + 1.1, 0.7, 0.6); W.cabinet(W.u(y=-1.9), D3 + 0.55); W.lamp(W.u(y=0.25), D3 + 2.12); W.lamp(W.u(y=3.4), D3 + 2.12); W.lamp(W.u(y=-3.4), D3 + 2.12)
    for sg in (1, -1): stair(A, (FX - 1.55, sg * 4.35, D3), (FX, sg * 4.35, fd(FX)))
    abox(A, FX - 0.07, FX + 0.02, -yb(FD), yb(FD), fd(FX) - 0.10, fd(FX) + 0.02, C['trim'])
    gap = 0.42; rail(A, [(FX + 0.03, -4.35 + gap, fd(FX)), (FX + 0.03, 4.35 - gap, fd(FX))])
    R = lambda sg: [(x, sg * max(0.02, H.y(x, top(x)) - 0.05), top(x) + 0.02) for x in frange(FX + 0.2, 42.2, 1.1)]
    P = R(-1) + [(43.05, -0.30, top(43.0) + 0.02), (43.05, 0.30, top(43.0) + 0.02)] + R(1)[::-1]; rail(A, P, h=0.98, every=1.35)
    for sg in (1, -1):                                                             # the rail on the after bulwark
        rail(A, [(x, sg * (hb(x, top(x)) - 0.05), top(x) + 0.04) for x in frange(-1.7, 9.6, 1.4)], h=0.34, bars=1, every=1.8)
    # the hatch: the coaming round the trunk, the hinge lugs and the dogs
    t = 0.07; z1 = D3 + HCH
    for a, b, c, d in ((HX0, HX1, HY0, HY0 + t), (HX0, HX1, HY1 - t, HY1), (HX0, HX0 + t, HY0 + t, HY1 - t), (HX1 - t, HX1, HY0 + t, HY1 - t)): abox(A, a, b, c, d, D3, z1, w)
    i0, i1, j0, j1, zb = HX0 + t, HX1 - t, HY0 + t, HY1 - t, D3 - 1.5
    for p, n in (([(i0, j0), (i1, j0)], (0, 1, 0)), ([(i0, j1), (i1, j1)], (0, -1, 0)), ([(i0, j0), (i0, j1)], (1, 0, 0)), ([(i1, j0), (i1, j1)], (-1, 0, 0))): quad(A, [(*p[0], zb), (*p[1], zb), (*p[1], z1 - 0.01), (*p[0], z1 - 0.01)], C['inner'], n, su=0.5)
    A.poly([(i0, j0, zb), (i1, j0, zb), (i1, j1, zb), (i0, j1, zb)], C['dark'], (0, 0, 1))
    if not mid(): abox(A, HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, HY1 + 0.05, z1, z1 + 0.12, w)
    if fine():
        for x in (HX0 + 0.45, (HX0 + HX1) / 2, HX1 - 0.45): abox(A, x - 0.08, x + 0.08, HY1, HY1 + 0.12, z1 - 0.14, z1 + 0.02, C['steel'])
        for x in (HX0 + 0.6, HX1 - 0.6): abox(A, x - 0.05, x + 0.05, HY0 - 0.10, HY0, z1 - 0.18, z1 - 0.02, C['steel'])
        for x in frange(HX0 + 0.25, HX1 - 0.25, 0.7): abox(A, x - 0.015, x + 0.015, HY0 - 0.10, HY0, D3, z1 - 0.05, w)
    o = A.done(32); return [deck_wear(o, [(21.6, 1.6, 2.2), (24.5, -0.5, 2.0), (3.0, 2.0, 2.0), (FX - 0.8, 0.2, 1.6)]) if fine() else o]

def house():
    """the deckhouse, the bridge deck, the casing with the funnel, and the wheelhouse with its mast"""
    A = Acc('house'); G = Acc('glass'); w = C['white']; r = 0.45
    P = rplan(HX, HX2, -HY, HY, r); prism(A, P, D3, HZ - 0.10, w)
    st, po, fr, af = Wall(A, G, (HX, -HY), (HX2, -HY)), Wall(A, G, (HX2, HY), (HX, HY)), Wall(A, G, (HX2, -HY), (HX2, HY)), Wall(A, G, (HX, HY), (HX, -HY))
    st.wins([st.u(x=x) for x in (12.9, 14.5, 16.1)], D3 + 1.15, 0.72, 0.62); po.wins([po.u(x=x) for x in (12.9, 14.5, 16.1)], D3 + 1.15, 0.72, 0.62); fr.wins([1.5, 3.1, 5.1, 6.7], D3 + 1.15, 0.78, 0.66)
    st.door(st.u(x=17.9), D3); po.door(po.u(x=17.9), D3, hinge=-1); af.door(af.u(y=-2.6), D3)
    for W in (st, po): W.lamp(W.u(x=11.7), D3 + 2.15); W.lamp(W.u(x=18.9) if W is st else W.u(x=18.9), D3 + 2.15); W.cabinet(W.u(x=11.5), D3 + 0.5, d=0.24)
    fr.cabinet(4.1, D3 + 0.35, 0.6, 0.75, 0.22, 'white'); fr.pipe(0.55, D3 + 0.1, HZ - 0.2); fr.pipe(7.7, D3 + 0.1, HZ - 0.2)
    # the bridge deck standing out over the side decks, its edge plate, its posts and the rail
    BD = rplan(HX - 0.7, HX2 + 0.75, -HY - 0.62, HY + 0.62, 0.7); prism(A, BD, HZ - 0.16, HZ, C['trim'], bottom=C['ceil'], foot=False); cap(A, [(x, y, HZ) for x, y in BD], C['deck'], (0, 0, 1))
    if fine():
        for sg in (1, -1):
            for x in frange(HX + 0.2, HX2 + 0.3, 1.9): A.poly([(x, sg * HY, HZ - 0.62), (x, sg * (HY + 0.52), HZ - 0.16), (x, sg * HY, HZ - 0.16)], w, (1, 0, 0)); A.poly([(x + 0.03, sg * HY, HZ - 0.62), (x + 0.03, sg * (HY + 0.52), HZ - 0.16), (x + 0.03, sg * HY, HZ - 0.16)], w, (-1, 0, 0))
    e = 0.06; yo = HY + 0.62 - e; xo, xi = HX2 + 0.75 - e, HX - 0.7 + e
    rail(A, [(xi, -2.3, HZ), (xi, -yo + 0.6, HZ), (xi + 0.6, -yo, HZ), (xo - 0.6, -yo, HZ), (xo, -yo + 0.6, HZ), (xo, yo - 0.6, HZ), (xo - 0.6, yo, HZ), (xi + 0.6, yo, HZ), (xi, yo - 0.6, HZ), (xi, 3.3, HZ)])
    stair(A, (HX - 2.45, -2.75, D3), (HX - 0.68, -2.75, HZ))
    # the engine casing aft of the house to port, and the funnel on it
    KX0, KX1, KY0, KY1, KZ = 5.0, HX - 0.02, -0.95, 3.05, D3 + 2.35
    prism(A, rplan(KX0, KX1 + 0.4, KY0, KY1, 0.3), D3, KZ, w); cap(A, [(x, y, KZ) for x, y in rplan(KX0 - 0.08, KX1 + 0.3, KY0 - 0.08, KY1 + 0.08, 0.3)], C['deck'], (0, 0, 1)); prism(A, rplan(KX0 - 0.08, KX1 + 0.3, KY0 - 0.08, KY1 + 0.08, 0.3), KZ - 0.10, KZ, C['trim'], bottom=C['ceil'], foot=False)
    cs, cp, ca = Wall(A, G, (KX0, KY0), (KX1, KY0)), Wall(A, G, (KX1, KY1), (KX0, KY1)), Wall(A, G, (KX0, KY1), (KX0, KY0))
    cs.door(cs.u(x=7.8), D3); cp.door(cp.u(x=7.8), D3, hinge=-1); cs.louvre(cs.u(x=6.1), D3 + 0.9, 1.1, 0.9); cp.louvre(cp.u(x=6.1), D3 + 0.9, 1.1, 0.9); ca.louvre(1.0, D3 + 1.0, 0.9, 0.8); ca.louvre(3.0, D3 + 1.0, 0.9, 0.8); ca.lamp(2.0, D3 + 2.05); cp.lamp(cp.u(x=8.8), D3 + 2.05); cs.lamp(cs.u(x=8.9), D3 + 2.05)
    rail(A, [(KX0, KY1, KZ), (KX1 - 0.6, KY1, KZ)]); rail(A, [(KX1 - 0.6, KY0, KZ), (KX0, KY0, KZ), (KX0, KY1, KZ)]); ladder(A, KX0, 2.3, D3, KZ, (-1, 0, 0))
    funnel(A, G, 6.1, 9.3, -0.15, 2.35, KZ, 15.6, rake=1.0, pinch=0.16, pipes=((0.45, 0.30, 0.20), (0.45, 0.70, 0.20), (0.75, 0.5, 0.12)), ph=0.95, r=0.45)
    # the wheelhouse
    q = wheelhouse(A, G, WX0, WX1, WY, WF, WS, WH, a=2.0, e=3.0, lean=(0.42, 0.20, 0.16), brim=(0.62, 0.32, 0.35), hf=0.32, slope=(0.95, 0.42), pitch=1.15, doors=((1, 13.1, 13.95), (-1, 13.1, 13.95))); zr = q['zr']
    wa = Wall(A, G, (WX0, WY), (WX0, -WY)); ladder(A, WX0 - 0.12, 2.9, HZ, q['zt'], (-1, 0, 0))
    # the radar mast on the roof's after part: a raked plate tower, two platforms, the domes, the scanners' pedestals and the lamps' pole
    mx = 12.9; tower(A, [(zr - 0.02, mx, 0, 1.00, 0.85), (zr + 1.9, mx - 0.60, 0, 0.78, 0.62), (zr + 4.2, mx - 1.32, 0, 0.55, 0.42), (zr + 6.6, RM + 0.80, 0, 0.36, 0.28)], 'mast', 0.2)
    z1, z2, z3 = zr + 1.95, zr + 4.2, zr + 6.6; platform(A, mx - 1.7, mx + 1.25, -1.75, 1.75, z1); platform(A, mx - 2.2, mx - 0.1, -1.05, 1.05, z2); platform(A, RM + 0.25, RM + 1.45, -0.62, 0.62, z3, h=0.7)
    if mid(): ladder(A, mx - 1.10, 0, zr + 0.1, z1, (-1, 0, 0), w=0.38); ladder(A, mx - 1.72, 0, z1, z2, (-1, 0, 0), w=0.38)
    for y, zz, R in ((1.25, z1 + 0.02, 0.48), (-1.25, z1 + 0.02, 0.48)):
        acyl(A, (mx + 0.75, y, z1), (mx + 0.75, y, z1 + 0.40), 0.10, lambda z: C['mast'], seg=seg(12)); radome(A, (mx + 0.75, y, z1 + 0.40), R)
    radome(A, (mx - 0.62, 0.62, z2 + 0.25), 0.36); acyl(A, (mx - 0.62, 0.62, z2), (mx - 0.62, 0.62, z2 + 0.25), 0.07, lambda z: C['mast'], seg=seg(10))
    if mid(): scanner(A, (mx + 0.7, 0, z1), 2.2); scanner(A, (mx - 0.35, -0.45, z2), 1.6, turn=70)
    px, zt = RM, 25.45; acyl(A, (RM + 0.62, 0, z3), (px, 0, zt - 0.12), 0.085, lambda z: C['mast'], seg=seg(12), r1=0.055); lamp(A, (px, 0, zt), 'lampW'); at = lambda z: RM + 0.62 * (zt - 0.12 - z) / (zt - 0.12 - z3)
    # the fishing lights, red over white 2.1 m apart on arms aft of the pole, all round (rule 26 c)
    for z, m in ((FL_W, 'lampW'), (FL_W + 2.1, 'lampR')): lamp(A, (px - 0.55, 0, z), m); acyl(A, (at(max(z, z3)) if z > z3 else RM + 0.75, 0, z - 0.16), (px - 0.55, 0, z - 0.16), 0.03, lambda q_: C['mast'], seg=6)
    if fine():
        for y in (-0.55, 0.55): acyl(A, (at(zt - 1.2), 0, zt - 1.2), (at(zt - 1.2), y, zt - 1.2), 0.03, lambda z: C['mast'], seg=6); whip(A, (at(zt - 1.2), y, zt - 1.2), 1.0)
        for sg in (1, -1): whip(A, (mx - 1.5, sg * 1.6, z1), 3.4); whip(A, (WX1 - 1.6, sg * 2.4, zr), 2.6); F.searchlight(A, (WX1 - 0.35, sg * 1.5, zr + 0.42), (1, 0, -0.12), 0.20, w, C['lens'], m_yoke=C['dark']); F.gps(A, (mx + 1.05, sg * 0.75, z1), C['mast'], m_post=C['mast'])
        for sg in (1, -1): flood(A, (mx - 1.75, sg * 1.3, z1 - 0.32), (-1, 0, -0.8)); flood(A, (WX1 - 0.1, sg * 0.6, zr + 0.16), (1, 0, -0.7)); flood(A, (WX1 - 0.9, sg * 2.7, zr + 0.16), (0.7, sg * 0.5, -0.7))
    side_lights(A, SL[0], SL[1], SL[2])
    # what the walls carry: hand rails, cables and pipes, the fire stations, the lights by the doors
    st.fit(D3, HZ - 0.16, [st.u(x=17.9)], keep=[(st.u(x=11.0), st.u(x=12.6)), (st.u(x=16.5), st.u(x=17.4))]); po.fit(D3, HZ - 0.16, [po.u(x=17.9)], keep=[(po.u(x=17.4), po.u(x=16.5)), (po.u(x=12.6), po.u(x=11.0))]); fr.fit(D3, HZ - 0.16, u0=0.8, u1=7.4, keep=[(3.7, 4.5)]); st.hydrant(st.u(x=10.9), D3); fr.hydrant(2.0, D3); cp.fit(D3, KZ, [cp.u(x=7.8)], u0=0.9, keep=[(cp.u(x=6.8), cp.u(x=5.4))]); cs.fit(D3, KZ, [cs.u(x=7.8)], keep=[(cs.u(x=6.8), cs.u(x=5.4))], u1=cs.L - 0.7)
    for W in (st, po): W.drain(W.u(x=14.0), D3, HZ - 0.12); W.drain(W.u(x=15.3), D3, HZ - 0.12)
    roof_gear(A, q, WX1 - 2.6); mast_cables(A, mx - 1.02, zr + 0.1, mx - 1.62, z1); mast_cables(A, mx - 1.40, z1 + 0.1, mx - 1.90, z2)
    for sg in (1, -1): camera(A, (HX - 0.55, sg * 3.4, HZ - 0.34), (-1, sg * 0.1, -0.5)); camera(A, (HX2 + 0.6, sg * 3.2, HZ - 0.34), (1, sg * 0.1, -0.5)); eyes(A, [(x, sg * 4.35) for x in (12.0, 13.6, 15.2, 16.8)], HZ, (0, 1))
    return [A.done(30)], [G.done(30)]

FL_W = 21.3; SL = (15.8, 4.42, 14.72)
def deck_gear():
    A = Acc('gear'); w = C['white']; M = C['mast']; zf = fd(35.0)
    # the raked foremast on the forecastle: a plate box tapering up, a ladder, the platform, the pole with the masthead light
    x0, zt = 35.4, FM[1]; tower(A, [(fd(x0) - 0.02, x0, 0, 0.95, 0.42), (15.6, x0 - 1.0, 0, 0.62, 0.34), (18.2, FM[0] + 0.62, 0, 0.36, 0.26)], 'mast', 0.14); platform(A, FM[0] - 0.35, FM[0] + 1.35, -0.85, 0.85, 18.2, h=0.9)
    acyl(A, (FM[0] + 0.3, 0, 18.2), (FM[0], 0, zt - 0.12), 0.085, lambda z: M, seg=seg(12)); lamp(A, (FM[0], 0, zt), 'lampW')
    if mid(): F.ladder(A, (x0 - 0.99, 0, fd(x0) + 0.1), (FM[0] + 0.22, 0, 18.1), 0.38, C['galv'], side=(0, 1, 0), away=(-1, 0, 0))
    platform(A, x0 - 1.05, x0 + 0.95, -0.95, 0.95, 15.05, h=0.9)
    if fine():
        for sg in (1, -1): F.searchlight(A, (x0 + 0.6, sg * 0.6, 15.45), (1, 0, -0.2), 0.20, w, C['lens'], m_yoke=C['dark']); flood(A, (x0 - 0.95, sg * 0.75, 14.75), (-1, 0, -0.7)); flood(A, (FM[0] + 1.3, sg * 0.5, 18.0), (1, 0, -1)); whip(A, (FM[0] + 0.1, sg * 0.75, 18.2), 1.9)
    windlass(A, 37.6, fd(37.6), y=1.05); 
    for sg in (1, -1):
        bollard(A, 40.0, sg * 1.35, fd(40.0), along=(1, -sg * 0.35)); bollard(A, 32.4, sg * 3.95, fd(32.4)); bollard(A, -0.95 if sg < 0 else 2.6, sg * 4.25, D3); bollard(A, 25.2, sg * 4.35, D3); bollard(A, 7.4, sg * 4.35, D3)
        if fine():                                                                 # the roller fairleads on the forecastle's edge
            for x in (33.6, 40.9): p = H.at(x, top(x), sg, -0.10); abox(A, x - 0.42, x + 0.42, p.y - 0.14, p.y + 0.14, p.z - 0.02, p.z + 0.05, C['black']); [acyl(A, (x + d, p.y, p.z + 0.05), (x + d, p.y, p.z + 0.30), 0.10, lambda z: C['galv'], seg=12) for d in (-0.26, 0.0, 0.26)]
    vent(A, 32.0, 1.6, fd(32), 0.95, 0.14); vent(A, 32.0, -1.6, fd(32), 0.95, 0.14); small_hatch(A, 33.0, 2.5, fd(33)); vent(A, 36.6, 2.6, fd(36.6), 0.7, 0.08, goose=True); vent(A, 36.6, -2.6, fd(36.6), 0.7, 0.08, goose=True)
    acyl(A, (42.75, 0, fd(42.7)), (42.75, 0, fd(42.7) + 1.9), 0.035, lambda z: w, seg=seg(8)); coil(A, 34.0, -2.7, fd(34)); coil(A, 40.9, 0.0, fd(40.9), 0.34)
    # the well: the crane's column and its boom rest (the head, the boom and the block are parts of their own), the bait hatch, the lockers
    lathe(A, CR_AX[:2] + (D3,), (0, 0, 1), [(0.0, 0.66), (0.06, 0.66), (0.06, 0.52), (0.5, 0.44), (1.6, 0.44)], w, seg(24), caps=False)
    if fine():
        for k in range(8): t = math.pi * k / 4; d = V((math.cos(t), math.sin(t), 0)); q = V(CR_AX[:2] + (D3,)); A.poly([q + d * 0.44 + V((0, 0, 0.5)), q + d * 0.64 + V((0, 0, 0.06)), q + d * 0.44 + V((0, 0, 0.06))], w, d.cross(V((0, 0, 1)))); A.poly([q + d * 0.44 + V((0, 0, 0.5)), q + d * 0.64 + V((0, 0, 0.06)), q + d * 0.44 + V((0, 0, 0.06))], w, -d.cross(V((0, 0, 1))))
    if mid(): boom_rest(A, CR_HEEL, CR_PARK, 0.34, 0.42, (27.3, -2.43), D3, w, C['rubber'], brace=((27.3, -3.55, D3), (27.3, -1.35, D3)), fine=fine())
    small_hatch(A, 25.6, 1.7, D3, 0.9, 0.45); flush_hatch(A, 26.6, 27.6, -0.6, 0.6, D3); vent(A, 19.9, 4.55, D3, 0.9, 0.12); vent(A, 24.2, 4.6, D3, 0.75, 0.08, goose=True); vent(A, 24.6, -4.6, D3, 0.75, 0.08, goose=True); locker(A, 28.6, 29.9, 2.6, 3.4, D3, 0.75); coil(A, 28.0, 1.0, D3)
    if fine():                                                                     # the container fittings let into the well's deck, the pad eyes along the hatch
        for x in (23.8, 26.2, 28.4):
            for y in (-1.0, 0.9): abox(A, x - 0.09, x + 0.09, y - 0.09, y + 0.09, D3, D3 + 0.025, C['galv'])
    # aft: the crane on the port quarter, laid forward over the deck, the mooring winch, the ventilators, the stern's flagstaff and lamp
    knuckle_crane(A, 0.6, 3.35, D3, 1.9, 0.0, 4.1, 12.0, 2.6, -14.0, s=0.34, col=0.33, rest=(D3, 0.72))
    drum(A, (1.2, 0.35, D3 + 0.72), 0.52, 1.0, 0.18, foot=D3, wound='rope', fill=0.6)
    vent(A, 3.9, 0.7, D3, 1.0, 0.16); vent(A, 3.9, 1.9, D3, 1.0, 0.16); small_hatch(A, 3.0, 0.2, D3); locker(A, -1.55, -0.95, -0.9, 1.2, D3, 0.7); vent(A, 8.9, 4.75, D3, 0.7, 0.07, goose=True); vent(A, 8.9, -4.75, D3, 0.7, 0.07, goose=True)
    acyl(A, (XA + 0.32, 0.9, D3), (XA + 0.32, 0.9, SN[2] - 0.1), 0.035, lambda z: w, seg=seg(8)); lamp(A, SN, 'lampW', 0.08, 0.2); sweep(A, [(XA + 0.05, 0.0, top(XA)), (XA - 0.55, 0.0, top(XA) + 1.9)], 0.03, w, 6)
    if fine():
        for sg in (1, -1): p = (XA + 0.05, sg * 3.6, top(XA) + 0.03); [acyl(A, (p[0], p[1] + d, p[2]), (p[0], p[1] + d, p[2] + 0.26), 0.09, lambda z: C['galv'], seg=12) for d in (-0.2, 0.2)]
    small_gear(A); return [A.done(30)]

def small_gear(A):
    """what the crew use on these decks: the fire main along the bulwarks, the lashing eyes, the tanks' air pipes, the lines on the bollards,
    the crane's and the winch's control stands, the buoys, dan poles and tubs of the longline, the gangway, the bottles"""
    if not fine(): return
    flat = lambda x: D3
    for sg in (1, -1):
        wash(A, H, 19.9, FX - 2.2, sg, flat); wash(A, H, -1.2, 9.4, sg, flat); lashed(A, 25.2, sg * 4.35, D3); lashed(A, 7.4, sg * 4.35, D3); lashed(A, 32.4, sg * 3.95, fd(32.4))
        eyes(A, [(x, sg * 3.9) for x in (1.8, 3.6, 5.4, 7.0, 21.4, 23.0, 26.6, 28.2)], D3); eyes(A, [(x, sg * 2.2) for x in (33.9, 35.4, 38.9)], fd); air_head(A, 20.6, sg * 4.75, D3); air_head(A, 28.9, sg * 4.75, D3); air_head(A, 2.4, sg * 4.75, D3); air_head(A, 38.9, sg * 2.6, fd(38.9), 0.6); valve(A, 21.9, sg * 4.72, D3); valve(A, 6.6, sg * 4.72, D3)
        chock(A, H, 8.4, sg, top(8.4)); chock(A, H, 26.4, sg, top(26.4))
    panel(A, (26.2, -1.9, D3), (0.3, -1.0)); panel(A, (2.6, 1.15, D3), (1.0, -0.2)); hoses(A, [(26.0, -1.9, D3 + 0.1), (26.2, -2.3, D3 + 0.03), (26.6, -3.0, D3 + 0.03), CR_AX[:2] + (D3 + 0.3,)][:3] + [(CR_AX[0] - 0.1, CR_AX[1] + 0.6, D3 + 0.05)]) if abs(CR_AX[1]) > 2 else None
    bottles(A, 9.2, -1.13, D3, 4)
    for k in range(4): x = 3.5 + 0.86 * k; lathe(A, (x, 4.32, D3 + 0.42), (0, 0, 1), [(-0.40, 0.0), (-0.30, 0.24), (-0.10, 0.37), (0.10, 0.37), (0.30, 0.24), (0.40, 0.05), (0.52, 0.05), (0.52, 0.0)], C['orange' if k % 2 else 'red'], 18, caps=False)                              # the line's big buoys in a row by the bulwark
    for k in range(5):                                                                  # the dan poles with their flags, laid on brackets on the bulwark's inside
        y = -(H.y(7.4, D3 + 0.9) - 0.20 - 0.075 * k); z = D3 + 0.86; acyl(A, (5.4, y, z), (9.6, y, z), 0.020, lambda q: C['wood'], seg=7); obox(A, (9.1, y, z + 0.20), (0.18, 0, 0), (0, 0.004, 0), (0, 0, 0.18), C['black']); acyl(A, (9.62, y, z), (9.80, y, z), 0.045, lambda q: C['orange'], seg=8)
    for x in (6.0, 8.6): y = -H.y(x, D3 + 0.8); abox(A, x - 0.03, x + 0.03, y + 0.06, y + 0.60, D3 + 0.78, D3 + 0.835, C['galv']); abox(A, x - 0.03, x + 0.03, y + 0.56, y + 0.60, D3 + 0.835, D3 + 0.92, C['galv'])
    for x in (23.7, 26.9): tub(A, x, 3.55, D3)
    baskets(A, 3.4, 2.9, D3, 4); baskets(A, 25.6, 3.3, D3, 3); coil(A, 22.9, -3.7, D3, 0.36); coil(A, 6.4, -2.2, D3, 0.36, m='orange'); coil(A, 26.2, -0.9, D3, 0.34)
SN = (XA + 0.32, 0.9, D3 + 2.0)

def under():
    if not mid(): return []                                                        # (under water, unseen from where the far model stands)
    A = Acc('under'); skeg(A, H, 3.7, 14.0, -0.24, 0.24, 3.55, 1.42); screw(A, H, 3.05, 1.42, 1.28, blades=4, rud=(1.75, 0.10, 0.10, 2.35)); bilge_keel(A, H, 13.0, 27.0, 0.62, 0.32); tunnel(A, H, 33.9, 1.35, 0.60); tunnel(A, H, 5.6, 2.05, 0.48)
    if fine():
        for sg in (1, -1):
            for x in (8.0, 14.0, 20.0, 26.0): p, n, t = H.surf(x, 1.6, sg); F.anode(A, p, n, t, C['anode'])
    return [A.done(35)]

def build(fine_=True):
    if not fine_: LV[0] = 0
    s = hull() + station() + decks() + deck_gear() + (under() if True else []); h, g = house()
    if not fine_: LV[0] = 2
    return [q for q in s + h if q], [q for q in g if q]


# ---------- the parts of their own: the hatch's lid and the crane's head, boom and block (H2d, H2d2) ----------
HINGE = (0.0, HY1 + 0.06, D3 + HCH + 0.06)
def hatch_lid():
    A = Acc('hatch_lid'); w = C['white']; x0, x1, y0, y1 = HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, HY1 + 0.05; z0 = D3 + HCH
    quad(A, [(x0, y0, z0 + 0.14), (x1, y0, z0 + 0.14), (x1, y1, z0 + 0.14), (x0, y1, z0 + 0.14)], w, (0, 0, 1), su=0.5); abox(A, x0, x1, y0, y1, z0 + 0.02, z0 + 0.14, w, skip=('+z',)); abox(A, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, z0, z0 + 0.02, C['rubber'])
    for k in range(5): x = x0 + 0.25 + (x1 - x0 - 0.5) * k / 4; abox(A, x - 0.035, x + 0.035, y0 + 0.06, y1 - 0.06, z0 + 0.14, z0 + 0.24, w)
    for y in (y0 + 0.08, y1 - 0.08): abox(A, x0 + 0.20, x1 - 0.20, y - 0.03, y + 0.03, z0 + 0.14, z0 + 0.22, w)
    for x in (HX0 + 0.45, (HX0 + HX1) / 2, HX1 - 0.45): acyl(A, (x - 0.07, HINGE[1], HINGE[2]), (x + 0.07, HINGE[1], HINGE[2]), 0.06, lambda z: C['steel'], seg=10); abox(A, x - 0.05, x + 0.05, y1 - 0.10, HINGE[1], z0 + 0.06, z0 + 0.14, C['steel'])
    acyl(A, (HX0 + 0.3, HINGE[1], HINGE[2]), (HX1 - 0.3, HINGE[1], HINGE[2]), 0.025, lambda z: C['steel'], seg=8)
    for x in (HX0 + 0.6, HX1 - 0.6): abox(A, x - 0.06, x + 0.06, y0 - 0.06, y0 + 0.02, z0 - 0.05, z0 + 0.10, C['steel']); atorus(A, (x, y0 + 0.5, z0 + 0.20), (1, 0, 0), 0.09, 0.016, lambda a: C['yellow'], seg=14, rseg=6)
    return A.done(25)

def crane_parts():
    """each in its own frame for the game: the slewing head from the axis on the column's top (it turns about the game's y), the boom from
    its heel pin lying straight forward (the game aims it at the load), the hook block from the eye it hangs by"""
    M = C['mast']; Y = C['yellow']; L = (V(CR_PARK) - V(CR_HEEL)).length; ax, ay, az = CR_AX; hx, hy, hz = CR_HEEL
    Q = Acc('crane_head'); acyl(Q, CR_AX, (ax, ay, az + 0.14), 0.52, lambda z: C['black'], seg=24); box_beam(Q, (ax, ay, az + 0.14), (hx - 0.18, hy, hz - 0.25), (0.62, 0.74), (0.46, 0.50), M, up=(1, 0, 0))
    for s in (-1, 1): Q.poly([(hx - 0.40, hy + s * 0.21, hz - 0.55), (hx + 0.16, hy + s * 0.21, hz - 0.45), (hx + 0.16, hy + s * 0.21, hz + 0.14), (hx - 0.30, hy + s * 0.21, hz + 0.18)], M, (0, s, 0)); Q.poly([(hx - 0.40, hy + s * 0.25, hz - 0.55), (hx + 0.16, hy + s * 0.25, hz - 0.45), (hx + 0.16, hy + s * 0.25, hz + 0.14), (hx - 0.30, hy + s * 0.25, hz + 0.18)], M, (0, -s, 0)); Q.poly([(hx + 0.16, hy + s * 0.21, hz - 0.45), (hx + 0.16, hy + s * 0.25, hz - 0.45), (hx + 0.16, hy + s * 0.25, hz + 0.14), (hx + 0.16, hy + s * 0.21, hz + 0.14)], M, (1, 0, 0))
    abox(Q, ax - 0.62, ax - 0.34, ay - 0.30, ay + 0.30, az + 0.30, az + 0.95, M); acyl(Q, (ax - 0.36, ay + 0.52, az + 0.42), (ax - 0.36, ay + 0.52, az + 0.95), 0.045, lambda z: C['steel'], seg=8); abox(Q, ax - 0.55, ax - 0.15, ay + 0.30, ay + 0.78, az + 0.40, az + 0.45, C['galv'])
    B = Acc('crane_boom'); box_beam(B, (hx - 0.10, hy, hz), (hx + L * 0.62, hy, hz), (0.34, 0.42), (0.31, 0.36), Y); box_beam(B, (hx + L * 0.60, hy, hz), (hx + L, hy, hz), (0.25, 0.29), (0.23, 0.25), Y)
    acyl(B, (hx, hy - 0.27, hz), (hx, hy + 0.27, hz), 0.075, lambda z: C['steel'], seg=12); acyl(B, (hx + L - 0.1, hy - 0.10, hz - 0.12), (hx + L - 0.1, hy + 0.10, hz - 0.12), 0.17, lambda z: C['steel'], seg=16)
    for s in (-1, 1): abox(B, hx + L - 0.30, hx + L + 0.04, hy + s * 0.125 - 0.012, hy + s * 0.125 + 0.012, hz - 0.30, hz + 0.10, Y); sweep(B, [(hx + 0.2, hy + s * 0.18, hz + 0.10), (hx + L * 0.3, hy + s * 0.19, hz + 0.02), (hx + L * 0.6, hy + s * 0.18, hz + 0.05)], 0.022, C['rubber'], 6)
    ram(B, (hx + L * 0.16, hy, hz + 0.30), (hx + L * 0.66, hy, hz + 0.28), 0.07, 0.62); acyl(B, (hx + 0.9, hy, hz - 0.30), (hx + L - 0.2, hy, hz - 0.20), 0.012, lambda z: C['wire'], seg=5)
    for u in (0.90, 0.95): box_beam(B, (hx + L * u, hy, hz), (hx + L * (u + 0.022), hy, hz), (0.255, 0.285), (0.253, 0.28), C['black'])
    T = Acc('crane_block'); acyl(T, (-0.09, 0, -0.16), (0.09, 0, -0.16), 0.16, lambda z: C['steel'], seg=16)
    for s in (-1, 1): abox(T, s * 0.10 - 0.014, s * 0.10 + 0.014, -0.15, 0.15, -0.38, 0.02, Y)
    acyl(T, (0, 0, -0.36), (0, 0, -0.48), 0.035, lambda z: C['steel'], seg=8); sweep(T, [(0, 0, -0.46), (0, 0.02, -0.54), (0, 0.09, -0.62), (0, 0.02, -0.70), (0, -0.08, -0.66), (0, -0.10, -0.58)], 0.028, C['steel'], 8)
    return Q.done(30), B.done(30), T.done(30)


to_game, to_game_n = frame(WL, XM)
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; hy = hb(HP_FOOT, 6.2); pi = math.pi; R = lambda v: round(v, 4)
    hw = lambda sg: {'fair':G(*H.at(39.05, 8.15, sg, 0.03)), 'pipe':G(39.70, sg * 1.05, fd(39.7) + 0.05)}
    return {'bower':dict(hw(-1), kind='hall', kg=1100, gypsy=G(37.6, -1.05, fd(37.6) + 0.96), side=1, deck=True, spare=hw(1)),
            'eye':G(17.2, -0.8, WF + 1.72), 'skipperAt':G(16.8, -0.8, WF), 'hp':-0.12, 'fov':58,
            'crewSpots':[G(3.4, -0.9, D3) + [1.57], G(24.4, -0.6, D3) + [0.0], G(-0.6, -2.4, D3) + [3.14], G(28.9, 0.6, D3) + [0.0]],
            'lights':[[G(FM[0], 0, FM[1]), [1, 0.95, 0.85], 'masthead'], [G(RM, 0, 25.45), [1, 0.95, 0.85], 'masthead2'], [G(SL[0], SL[1], SL[2]), [1, 0.12, 0.1], 'port'], [G(SL[0], -SL[1], SL[2]), [0.1, 1, 0.35], 'stbd'], [G(*SN), [1, 0.95, 0.85], 'stern'],
                      [G(RM - 0.55, 0, FL_W), [1, 0.95, 0.85], 'fishW'], [G(RM - 0.55, 0, FL_W + 2.1), [1, 0.12, 0.1], 'fishR'], [G(FX - 0.3, 3.4, D3 + 2.1), [1, 0.95, 0.85], 'work'], [G(FX - 0.3, -3.4, D3 + 2.1), [1, 0.95, 0.85], 'work'], [G(HX2 + 0.3, 0.6, 15.0), [1, 0.95, 0.85], 'work'], [G(11.1, -1.2, 16.5), [1, 0.95, 0.85], 'work']],
            # (the first door is the one the hands come out of to the work: from the factory to the hauling station)
            'doors':[{'at':G(HP_X0 + (DOOR[0] + DOOR[1]) / 2, -(hy - HP_IN) - 0.03, D1), 'w':round(DOOR[1] - DOOR[0], 2), 'h':1.95, 'in':G(HP_X0 + (DOOR[0] + DOOR[1]) / 2, -(hy - HP_IN) + 1.0, D1), 'to':'casing', 'hinge':'aft'},
                     {'at':G(17.9, -HY - 0.03, D3), 'w':0.8, 'h':1.95, 'in':G(17.9, -HY + 1.0, D3), 'to':'mess', 'hinge':'aft'}, {'at':G(17.9, HY + 0.03, D3), 'w':0.8, 'h':1.95, 'in':G(17.9, HY - 1.0, D3), 'to':'mess', 'hinge':'aft'},
                     {'at':G(HX - 0.03, -2.6, D3), 'w':0.8, 'h':1.95, 'in':G(HX + 1.0, -2.6, D3), 'to':'mess', 'hinge':'stbd'}, {'at':G(7.8, -0.98, D3), 'w':0.8, 'h':1.95, 'in':G(7.8, 0.2, D3), 'to':'casing', 'hinge':'aft'}, {'at':G(FX - 0.03, 1.1, D3), 'w':0.8, 'h':1.95, 'in':G(FX + 1.0, 1.1, D3), 'to':'casing', 'hinge':'port'},
                     {'at':G(13.52, -WY - 0.03, WF), 'w':0.8, 'h':1.95, 'in':G(13.52, -WY + 1.0, WF), 'to':'helm', 'hinge':'aft'}, {'at':G(13.52, WY + 0.03, WF), 'w':0.8, 'h':1.95, 'in':G(13.52, WY - 1.0, WF), 'to':'helm', 'hinge':'aft'}],
            'names':[strip(G, H, 1, 31.6, 37.6, lambda x: S2(x) + 0.35, lambda x: S2(x) + 1.25), strip(G, H, -1, 31.6, 37.6, lambda x: S2(x) + 0.35, lambda x: S2(x) + 1.25), across(G, XA - 0.03, 2.9, -2.9, 7.95, 8.8)],
            'deck':{'y':round(D1 - WL, 3), 'z':round(-(22.0 - XM), 3)}, 'gw':round(top(20.0) - WL, 3), 'stern':round(XM - XA, 3), 'bow':round(-(XF - XM), 3), 'side':HB, 'beam':10.45, 'pl':18.0, 'rl':4.0, 'open':False, 'hand':False,
            'pole':G(XA + 0.32, 0.9, SN[2]), 'hauler':G(HP_FOOT, -(hy - 0.5), 6.2), 'filler':G(8.6, 4.9, D3 + 0.4), 'exhaust':G(6.4, 1.1, 16.5),
            'stairs':[{'from':G(HX - 2.75, -2.75, D3), 'to':G(HX - 0.35, -2.75, HZ)}, {'from':G(FX - 1.85, -4.35, D3), 'to':G(FX + 0.4, -4.35, fd(FX))}, {'from':G(FX - 1.85, 4.35, D3), 'to':G(FX + 0.4, 4.35, fd(FX))}],
            # the life-saving gear the game sets out: a raft each side on the bridge deck, the rescue boat to starboard aft, the lifebuoys on the walls
            'kit':{'raft':[G(11.0, 3.72, HZ) + [R(pi / 2)], G(11.0, -3.64, HZ) + [R(pi / 2)]], 'mob':G(2.75, -2.95, D3) + [0, 1, 0],
                   'buoys':[G(12.2, -HY - 0.02, D3 + 0.62) + [R(pi / 2)], G(12.2, HY + 0.02, D3 + 0.62) + [R(-pi / 2)], G(16.95, -HY - 0.02, D3 + 0.62) + [R(pi / 2)], G(16.95, HY + 0.02, D3 + 0.62) + [R(-pi / 2)], G(FX - 0.02, -2.9, D3 + 1.55) + [0], G(5.0 - 0.02, 1.05, D3 + 1.45) + [0]]},
            'aline':{'foot':G(HP_FOOT, -(hy - 1.0), D1), 'sill':G(HP_FOOT, -hy, HP_Z0), 'top':G(HP_FOOT, -hy, HP_Z1), 'x0':G(HP_X0, -hy, HP_Z0), 'x1':G(HP_X1, -hy, HP_Z0), 'chute':G(XA, -3.4, D1 + 0.1), 'slide':G(SLIDE[1][0], -3.4, SLIDE[1][1]), 'in':HP_IN,
                     'door':G(HP_X0 + (DOOR[0] + DOOR[1]) / 2, -(hy - HP_IN), D1), 'fish':G(HP_X0 + (CHUTE[0] + CHUTE[1]) / 2, -(hy - HP_IN), D1)},
            'hatch':{'at':G((HX0 + HX1) / 2, (HY0 + HY1) / 2, D3 + HCH), 'deck':round(D3 - WL, 3), 'size':[round(HY1 - HY0 - 0.14, 3), round(HX1 - HX0 - 0.14, 3)], 'hinge':G(*HINGE), 'open':1.85, 'axis':[0, 0, 1]},
            'crane':{'axis':G(*CR_AX), 'heel':G(*CR_HEEL), 'len':round((V(CR_PARK) - V(CR_HEEL)).length - 0.1, 3), 'park':G(*CR_PARK), 'hang':1.0, 'clear':round(top(22.0) + 0.45 - WL, 3)}}

def check():
    out = []; H.check(out, 45.4, 10.45, 1050); lantern_rules(out, H, (FM[0], 0, FM[1]), (RM, 0, 25.45), SL, SN, 45.4, 10.45, lambda x: D3)
    out.append(('fiskelanternene: hvit %.2f m over sidelanternene (minst to ganger avstanden mellom dem, 4,2)' % (FL_W - SL[2]), FL_W - SL[2] >= 4.2)); out.append(('høyeste punkt %.2f m over vannet (air 23)' % (25.6 - WL), 25.6 - WL <= 23.0))
    out.append(('linehalestasjonen: port %.2f x %.2f m, %.2f m dyp, dørken %.2f m over vannet' % (HP_X1 - HP_X0, HP_Z1 - HP_Z0, HP_IN, D1 - WL), True)); out.append(('sidegangen %.2f m bred' % (hb(15, D3 + 0.5) - 0.1 - HY), hb(15, D3 + 0.5) - 0.1 - HY > 0.85)); return report(out)

def parts():
    hg = to_game(HINGE); P = []; CP = lambda: P[0] if P else (P.append(crane_parts()) or P[0])
    return [{'name':'hatch', 'obj':hatch_lid, 'xf_p':lambda p: tuple(a - b for a, b in zip(to_game(p), hg)), 'ao':True, 'show':True}] + [{'name':n, 'obj':(lambda i=i: CP()[i]), 'xf_p':(lambda p, o=o: tuple(a - b for a, b in zip(to_game(p), o))), 'ao':True, 'show':True} for i, (n, o) in enumerate((('crane_head', to_game(CR_AX)), ('crane_boom', to_game(CR_HEEL)), ('crane_block', to_game((0.0, 0.0, 0.0)))))]
def render_only():
    """for the pictures only: the hatch's lid and the crane parked, as the game sets them out"""
    q, b, t = crane_parts(); d = V(CR_PARK) - V(CR_HEEL); b.data.transform(Matrix.Translation(V(CR_HEEL)) @ V((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(-V(CR_HEEL))); t.location = V(CR_PARK) - V((0.1, 0, 0.5)); return [hatch_lid(), q, b, t]
from mathutils import Matrix

EYE = (17.2, 0.8, WF + 1.72); ZC = D3
K5 = ((29.8, -3.6, D3 + 4.6), (21.0, 0.6, D3))
CLOSE = [('haul', (27.5, -14.0, 7.6), (22.6, -5.0, 6.0), 35, True, False), ('aftdeck', (-7.0, 9.0, 17.5), (5.0, 0.0, 10.0), 32, True, False), ('stern', (-20.0, -7.0, 7.5), (0.0, -0.6, 7.5), 40, True, False), ('well', (31.0, -14.0, 18.0), (24.0, 0.0, 9.6), 35, True, False), ('fcsl', (50.0, -12.0, 19.0), (36.5, 0, 12.0), 38, True, False), ('house', (30.0, -17.0, 15.5), (15.0, 0, 13.0), 40, True, False), ('mast', (24.0, -9.0, 19.5), (11.8, 0, 18.0), 42, True, False), ('bow', (62.0, -13.0, 6.0), (38.0, 0, 6.5), 45, True, False)]

CLOSE += K.views(type('m', (), dict(XA=XA, XF=XF, WL=WL)))

if __name__ == '__main__': K.run(sys.modules[__name__], 'al45', 'autoliner', 'autoliner 45 m', 45.38, 10.45, 3.55, (20.7, 8.0, 50.0), parts)
