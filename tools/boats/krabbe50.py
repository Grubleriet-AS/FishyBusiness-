"""The snow crab vessel (snokrabbe), 50 m, built new on the ocean fleet's shared parts (havkit.py) for Jonas' round of 24.12.2026. Her size
is the game's (VESSELS.snokrabbe: 50 x 11 m, 6.0 m draft, 1 800 t loaded, a crane of 5 t, freezer hold and RSW tanks); her look and the way
her decks are laid out follow photographs of the crab vessels of the last years (docs/skipsmodeller/havflaaten-grunnlag.md): the house and
the wheelhouse right forward on the forecastle, over a raked and flared bow with a bulb; aft of them a long pot deck laid with planks
between high sides, a gallery on each; the hauling station to starboard just aft of the house, where the side dips, with rubbing bars
slanting down the plating under it. Jonas' colours stand from 20.10.2026: anthracite and ochre, cream over it.

The work, as the pots go: the line comes up over the block on the portal's arm, round the hauler and down on deck; the pot is hooked, swung
in under the canopy and emptied on the sorting table; the keepers go down the hole to the factory, the small ones out through the side; the
pot goes aft on the conveyor in the lee of the starboard gallery to its stack, or on down the chute and out over the stern when the string
is set again. The crane to port lifts the stacks and the frozen cargo up through the hatch. The hauler, the pots, the line and the crabs are
the game's (anchors.snok, kit.pots; view3d/10-gear.js snoWork), and so are the rafts, the lifebuoys and the rescue boat (kit).

    python3.11 tools/boats/krabbe50.py check | fast | dry | export
Frame: x forward from the transom, y to port, z up from the base line; the waterline is z = 6.00."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import havkit as K
from havkit import *
from havkit import C
from mathutils import Matrix

WL = 6.00; XA, XF = 0.0, 50.0; XM = 25.0; HB = 5.50
DK, SD = 9.40, 12.30                            # the pot deck, the forecastle deck
PL = 0.035                                      # the planks on the pot deck
GW, CZ = 10.60, 11.95                           # the bulwark at the hauling station, the top of the high sides aft
CY, CX = 4.17, 20.4                             # the port casing's inner wall and its fore end
SY, SZ = 4.15, DK + 0.06                        # the opening in the stern: half its width, its sill
FC, FO = 28.5, 27.5                             # the forecastle's after bulkhead, the deck's edge over it
HX, HX1, HY, HZ = 33.4, 43.3, 4.15, 15.00       # the deckhouse, the bridge deck
WX0, WX1, WY, WF, WS, WH = 34.4, 42.7, 4.35, HZ, 16.12, 17.36
PORTAL = (23.55, 25.65); PT = DK + 5.25; BLOCK = (24.60, -6.45, PT - 0.55)
TABLE = (20.30, 23.40, -4.85, -2.95); TZ = DK + 0.95
CVY, CVW, CVZ = -3.95, 0.80, DK + 0.80; CVX = (1.75, 20.30)
CHUTE = ((CVX[0], CVY, CVZ), (XA - 1.35, -3.45, DK - 0.12))
HATCH = (21.20, 23.80, -0.25, 2.35); HCH = 0.45; HINGE = (0.0, HATCH[3] + 0.06, DK + HCH + 0.06)
RSW = [(25.35, 1.05), (26.55, 1.05)]
STACK_Y = [-2.03, -0.69, 0.65, 1.99, 3.33]; STACK_X = [1.68 + 1.38 * k for k in range(14)]
CR_AX = (25.90, 3.60, 13.60); CR_HEEL = (25.55, 3.60, 14.55); CR_PARK = (13.85, 3.85, 14.35)
GX = 12.90                                      # the goal post mast over the pot deck
FM = (38.3, 23.45); TW = (13.2, 27.98); SL = (39.2, 5.02, 17.92); SN = (XA + 0.25, 4.62, 13.9); FL = (24.4, 26.5)
SKIP = (39.55, -0.80)

fd = lambda x: SD + 1.75 * ss(40.0, 50.0, x)
def top(x, sg=1): return CZ - (CZ - GW) * ss(19.4, 21.0, x) + (13.30 - GW) * ss(26.4, 28.2, x) + 2.0 * ss(36.0, 49.5, x)
def edge(x): return 10.62 + 3.05 * ss(27.0, 50.0, x) ** 1.35                    # the anthracite under it, the cream above, the ochre line between
AFZ, BTZ = 6.25, 6.60
def paint(c, sg):
    x, z = c.x, c.z
    if z < AFZ: return C['af']
    if z < BTZ: return C['stripe']
    if z > edge(x): return C['white']
    if z > edge(x) - 0.20: return C['stripe']
    return C['hull']

H = Hull(WL=WL, XA=XA, XF=XF, XN=49.4, X_ENT=25.0,
    LOW=[(XA, 5.30), (1.4, 4.75), (3.2, 3.95), (5.2, 2.95), (7.6, 1.80), (10.2, 0.80), (12.8, 0.22), (15.4, 0.0), (25.0, 0.0)],
    HBW=[(XA, 4.55), (1.2, 4.90), (3.5, 5.25), (7.5, 5.42), (12.0, HB), (25.0, HB)], HBD=[(XA, 5.05), (1.0, 5.22), (2.6, 5.40), (5.0, HB), (25.0, HB)],
    NX=[(XA, 2.0), (2.0, 2.05), (6.0, 2.15), (10.0, 2.3), (15.0, 2.5), (25.0, 2.55)], ZS=[(-1.0, DK), (25.0, DK)],
    STEM=[(0.15, 43.2), (1.5, 44.4), (3.2, 45.6), (6.0, 47.2), (7.5, 47.65), (9.0, 47.95), (11.0, 48.45), (13.0, 49.1), (15.3, XF)],
    PW=[(0.0, 1.45), (3.0, 1.6), (WL, 1.95), (8.5, 2.8), (11.0, 3.9), (15.3, 5.6)],
    BULB=[(40.0, -0.5, 1.45, 2.6), (41.8, 0.62, 1.72, 2.6), (43.4, 1.15, 1.92, 2.7), (45.0, 1.40, 2.0, 2.8), (46.6, 1.40, 1.98, 2.9)], KF=0.9, step=0.42,
    top=top, mat=paint, notch=(SY, SZ), lines=[(lambda x: AFZ, 3), (lambda x: BTZ, 1), (lambda x: edge(x) - 0.20, 5), (edge, 1)], NTOP=5, xtra=[19.4 + 0.2 * k for k in range(9)] + [26.4 + 0.2 * k for k in range(10)])
hb = H.y; hi = lambda x, z=DK: H.y(x, z) - 0.10

def colours():
    palette(hull=(0.050, 0.055, 0.062), af=(0.085, 0.030, 0.026), trim=(0.86, 0.45, 0.05), white=(0.87, 0.85, 0.78), deck=(0.33, 0.35, 0.36), accent=(0.92, 0.62, 0.06), machine=(0.32, 0.35, 0.37))
    C['inox'] = mat('inox', (0.72, 0.74, 0.75), 0.7, metal=0.7); C['belt'] = mat('belt', (0.10, 0.20, 0.30), 0.25); [C.__setitem__('w%d' % k, mat('w%d' % k, q, 0.10)) for k, q in enumerate(((0.36, 0.26, 0.17), (0.42, 0.31, 0.21), (0.31, 0.22, 0.15), (0.39, 0.30, 0.22)))]

PH = [30.2, 32.2, 34.2, 36.2, 38.2, 40.2, 42.2]
def holes():
    out = []
    for sg in (1, -1):
        out += [(sg, x - 0.20, x + 0.20, 9.85 + 0.9 * ss(30, 48, x), 10.25 + 0.9 * ss(30, 48, x), 0.20, 'glass', 0.05) for x in PH]
        out += [(sg, x - 0.27, x + 0.27, fd(x) + 0.40, fd(x) + 0.74, 0.16, 'thru', 0.1) for x in (31.2, 44.3)]
        out.append((sg, 44.55, 46.45, 10.75, 12.25, 0.28, 'pocket', 0.6))
    out += [(-1, x - 0.42, x + 0.42, DK + 0.05, DK + 0.36, 0.12, 'thru', 0.1) for x in (2.4, 5.2, 8.0, 10.8, 14.6, 17.4, 24.6, 27.0)] + [(1, x - 0.42, x + 0.42, DK + 0.05, DK + 0.36, 0.12, 'thru', 0.1) for x in (21.6, 24.0, 26.8)]
    out += [(-1, 22.2 - 0.23, 22.2 + 0.23, DK + 0.36, DK + 0.82, 0.20, 'thru', 0.1), (-1, 18.4, 18.94, DK + 0.80, DK + 1.14, 0.16, 'thru', 0.1), (1, 22.6, 23.14, DK + 0.68, DK + 1.02, 0.16, 'thru', 0.1), (1, 2.2, 2.74, DK + 0.80, DK + 1.14, 0.15, 'box', 0.3)]
    out += [(-1, 29.6, 31.0, 7.5, 8.1, 0.08, 'louvre', 0.2), (1, 29.6, 31.0, 7.5, 8.1, 0.08, 'louvre', 0.2), (-1, 16.2, 16.6, 7.35, 7.75, 0.18, 'box', 0.3), (1, 14.0, 14.5, 7.4, 7.8, 0.14, 'box', 0.3), (1, 32.6, 33.0, 7.3, 7.7, 0.18, 'box', 0.3)]; return out
STREAK = [(x, -1, DK + 0.02, 0.22) for x in (2.4, 8.0, 14.6)] + [(24.0, 1, DK + 0.02, 0.22), (22.2, -1, DK + 0.36, 0.3), (45.4, 1, 10.8, 0.32), (45.7, -1, 10.8, 0.32), (16.4, -1, 7.35, 0.28), (14.2, 1, 7.4, 0.28)]

def hull():
    o = H.build(); A = Acc('hulltrim'); Hs = holes(); L = [h for h in Hs if fine() or h[6] in ('thru', 'pocket')] if mid() else []; I = Acc('inside')
    H.inside(I, 0.1, FC, -1, lambda x: DK, top, knees=1.38); H.inside(I, CX, FC, 1, lambda x: DK, top, knees=1.38)
    for sg in (1, -1): H.inside(I, FC, XF - 0.3, sg, fd, top, knees=1.8, pipe=0.05)
    ins = I.done(35)
    if L: H.cut(o, L, others=[ins])
    H.line(A, None, L, lambda x, z: C['white'] if z > edge(x) else C['hull'])
    if fine(): tint(o, hull_wear(WL, AFZ, STREAK, scuff=(0.6, 3.6)))
    for sg in (1, -1):
        H.strake(A, 0.1, 44.5, lambda x: DK - 0.18, sg, C['hull'], 0.11); H.strake(A, 0.1, 42.0, lambda x: 7.05, sg, C['hull'], 0.10); H.strake(A, 0.2, FO, lambda x: CZ - 0.14 if x < 19.2 else top(x) - 0.14, sg, C['white'], 0.05, step=0.4)
    if mid():
        for k in range(7): x = 19.9 + 0.98 * k; H.strake(A, x, x + 1.25, lambda q, x=x: 10.30 - (q - x) * 2.35, -1, C['galv'], 0.075, step=0.16)                     # the bars the pots slide up along
        for sg in (1, -1):                                                        # the bow's mark: ochre bars slanting up the cream
            for k in range(3):
                x0 = 28.55 + 0.52 * k; q = [(x0, edge(x0) + 0.22), (x0 + 0.30, edge(x0) + 0.22), (x0 + 1.05, 12.95), (x0 + 0.75, 12.95)]; H.patch(A, q, sg, C['stripe'], 0.007)
    seams(A, H, [3.6 + 6.2 * k for k in range(7)], BTZ + 0.05, lambda x: edge(x) - 0.22, [(lambda x: 8.15, 0.5, 45.0)], keep=lambda x, z, sg: not any(h[0] == sg and h[1] - 0.15 < x < h[2] + 0.15 and h[3] - 0.15 < z < h[4] + 0.15 for h in Hs) and not (sg < 0 and 19.6 < x < 27.6))
    marks(A, H, lambda z: H.x_stem(max(z, 5.6)) - 1.5, 0.25, 5.6, 7.3, thr=(38.2, 7.9), bulb=42.4, zm=7.85)
    return [o, ins, A.done(30)]

def aft():
    """the pot deck aft: the port casing with the gallery on it, the starboard gallery over the conveyor, the stern's gate, the goal post mast"""
    A = Acc('aft'); w = C['white']; M = C['mast']; X = frange(0.03, CX, 1.0 if fine() else 2.6 if mid() else 20)
    yo = lambda x: hb(x, CZ - 0.02) - 0.02
    for a, b in zip(X, X[1:]): quad(A, [(a, CY, DK - 0.02), (b, CY, DK - 0.02), (b, CY, CZ), (a, CY, CZ)], w, (0, -1, 0)); quad(A, [(a, CY, CZ), (b, CY, CZ), (b, yo(b), CZ), (a, yo(a), CZ)], C['deck'], (0, 0, 1), su=0.7, foot=False)
    yf = hb(CX, DK + 1.0) - 0.02; quad(A, [(CX, CY, DK), (CX, yf, DK), (CX, yf, CZ), (CX, CY, CZ)], w, (1, 0, 0))
    W = Wall(A, None, (CX, CY), (CX, yf)); W.door(W.u(y=4.72), DK, w=0.72); W.lamp(W.u(y=4.72), DK + 2.32)
    P = Wall(A, None, (0.1, CY), (CX, CY))
    if fine():
        for x in frange(0.95, 19.9, 0.69): A.poly([(x, CY - 0.13, DK), (x, CY, DK), (x, CY, CZ - 0.05), (x, CY - 0.13, CZ - 0.05)], w, (1, 0, 0)); A.poly([(x + 0.02, CY - 0.13, DK), (x + 0.02, CY, DK), (x + 0.02, CY, CZ - 0.05), (x + 0.02, CY - 0.13, CZ - 0.05)], w, (-1, 0, 0)); A.poly([(x, CY - 0.13, DK), (x + 0.02, CY - 0.13, DK), (x + 0.02, CY - 0.13, CZ - 0.05), (x, CY - 0.13, CZ - 0.05)], w, (0, -1, 0))
        for z in (DK + 0.75, DK + 1.55): beam(A, (0.6, CY - 0.10, z), (20.2, CY - 0.10, z), 0.06, 0.12, C['galv'], up=(0, 0, 1))                                    # the rails the stacks lean against
    e = 0.07; rail(A, [(CX - e, 4.95, CZ), (CX - e, CY + e, CZ), (GX + 0.45, CY + e, CZ)]); rail(A, [(GX - 0.45, CY + e, CZ), (0.2, CY + e, CZ), (0.2, yo(0.2) - 0.05, CZ)]); rail(A, [(x, yo(x) - 0.06, CZ) for x in frange(0.2, 18.9, 1.45)], h=1.05); ladder(A, CX, 5.18, DK, CZ, (1, 0, 0), w=0.32)
    # the starboard gallery: a grating on knees from the frames, in its lee the conveyor
    y1 = lambda x: -(hi(x, CZ - 0.05)); y0 = -4.50; X = frange(1.35, 19.2, 0.9 if fine() else 2.6)
    if mid():
        for a, b in zip(X, X[1:]): quad(A, [(a, y0, CZ - 0.06), (b, y0, CZ - 0.06), (b, y1(b), CZ - 0.06), (a, y1(a), CZ - 0.06)], C['galv'], (0, 0, 1), su=0.6, foot=False); quad(A, [(a, y0, CZ - 0.11), (b, y0, CZ - 0.11), (b, y1(b), CZ - 0.11), (a, y1(a), CZ - 0.11)], C['ceil'], (0, 0, -1), foot=False)
        abox(A, 1.35, 19.2, y0 - 0.02, y0 + 0.03, CZ - 0.20, CZ + 0.05, C['stripe'])
        for x in frange(1.5, 19.0, 1.38 if fine() else 4.2):
            for s in (0.012, -0.012): A.poly([(x + s, y0, CZ - 0.12), (x + s, y1(x), CZ - 0.12), (x + s, y1(x), CZ - 0.75)], w, (s, 0, 0))
    if fine():
        for x in frange(1.6, 19.0, 0.115): abox(A, x - 0.006, x + 0.006, y0 - 0.78, y0 - 0.04, CZ - 0.058, CZ - 0.030, C['galv'], skip=('-z',))      # the grating's bars
    rail(A, [(19.15, y1(19.0) + 0.06, CZ - 0.06), (19.15, y0 + 0.06, CZ - 0.06), (GX + 0.4, y0 + 0.06, CZ - 0.06)]); rail(A, [(GX - 0.4, y0 + 0.06, CZ - 0.06), (1.4, y0 + 0.06, CZ - 0.06)]); rail(A, [(x, -yo(x) + 0.06, CZ) for x in frange(0.2, 18.9, 1.45)]); ladder(A, 19.2, y0 - 0.32, DK, CZ, (1, 0, 0), w=0.36)
    # the stern: a closed corner to starboard, the sill, the gate in two leaves with its hinges and rams, the chute's opening beside it
    ye = lambda x: hb(x, CZ - 0.02) - 0.02
    quad(A, [(0.0, -SY - 0.02, DK), (1.35, -SY - 0.02, DK), (1.35, -SY - 0.02, CZ), (0.0, -SY - 0.02, CZ)], w, (0, 1, 0)); quad(A, [(1.35, -ye(1.35), DK), (1.35, -SY - 0.02, DK), (1.35, -SY - 0.02, CZ), (1.35, -ye(1.35), CZ)], w, (1, 0, 0)); quad(A, [(0.02, -ye(0.02), CZ), (0.02, -SY - 0.02, CZ), (1.35, -SY - 0.02, CZ), (1.35, -ye(1.35), CZ)], C['deck'], (0, 0, 1), foot=False)
    quad(A, [(0.0, -SY, SZ), (0.0, SY, SZ), (0.30, SY, SZ), (0.30, -SY, SZ)], C['steel'], (0, 0, 1), foot=False); quad(A, [(0.30, -SY, DK), (0.30, SY, DK), (0.30, SY, SZ), (0.30, -SY, SZ)], C['steel'], (1, 0, 0), foot=False)
    for a, b in ((-2.62, 0.72), (0.76, 4.10)):
        abox(A, 0.05, 0.13, a, b, SZ + 0.03, SZ + 1.22, C['hull']); acyl(A, (0.09, a, SZ + 1.24), (0.09, b, SZ + 1.24), 0.07, lambda z: C['stripe'], seg=seg(12))
        if fine():
            for y in frange(a + 0.12, b - 0.12, 0.62): abox(A, 0.13, 0.24, y - 0.03, y + 0.03, SZ + 0.05, SZ + 1.18, C['hull']); abox(A, -0.02, 0.05, y - 0.02, y + 0.02, SZ + 0.05, SZ + 1.18, C['hull'])
            for y in (a + 0.5, b - 0.5): acyl(A, (0.09, y - 0.14, SZ + 0.02), (0.09, y + 0.14, SZ + 0.02), 0.05, lambda z: C['steel'], seg=12)
            for y in (a + 0.06, b - 0.06): obox(A, (0.20, y, SZ + 1.05), (0.12, 0, 0), (0, 0.03, 0), (0, 0, 0.06), C['steel'])
    beam(A, (0.09, -2.72, SZ), (0.09, -2.72, SZ + 1.9), 0.16, 0.16, M, up=(1, 0, 0)); acyl(A, (0.02, -4.12, SZ + 0.03), (0.02, -2.80, SZ + 0.03), 0.09, lambda z: C['bright'], seg=seg(14))
    if mid(): sweep(A, bend([(0.09, -2.72, SZ + 1.85), (0.09, -SY - 0.1, SZ + 1.85)], 0.1, 2), 0.06, M, 8); sweep(A, [(0.09, y, CZ + 0.02) for y in (-SY - 0.1, SY + 0.1)], 0.075, C['stripe'], 10); [acyl(A, (0.09, y, SZ + 1.25), (0.09, y, CZ), 0.045, lambda z: M, seg=8) for y in (0.74,)]
    for sg in (1, -1): bollard(A, 0.75, sg * 4.66, CZ, gap=0.5)
    beam(A, (0.12, 4.62, CZ), (0.12, 4.62, SN[2] - 0.12), 0.09, 0.09, M, up=(1, 0, 0)); lamp(A, (SN[0], SN[1], SN[2]), 'lampW', 0.09, 0.22); obox(A, (0.18, 4.62, SN[2] - 0.13), (0.12, 0, 0), (0, 0.09, 0), (0, 0, 0.015), M)
    # the goal post mast: a leg on the casing, a leg from the deck beside the conveyor, the beam with the lights the deck is worked by, and
    # on its middle the pole that carries the after masthead light
    zb = 15.95; ys = -4.98
    for y, z in ((4.68, CZ), (ys, DK)): box_beam(A, (GX, y, z), (GX, y * 0.985, zb), (0.50, 0.58), (0.42, 0.50), M, up=(1, 0, 0)); obox(A, (GX, y, z + 0.02), (0.40, 0, 0), (0, 0.32, 0), (0, 0, 0.02), M)
    box_beam(A, (GX, ys - 0.25, zb), (GX, 4.95, zb), (0.52, 0.62), (0.52, 0.62), M)
    if mid():
        for y, s in ((4.45, -1), (ys + 0.25, 1)): A.poly([(GX - 0.05, y, zb - 0.3), (GX - 0.05, y + s * 0.9, zb - 0.3), (GX - 0.05, y, zb - 1.2)], M, (-1, 0, 0)); A.poly([(GX + 0.05, y, zb - 0.3), (GX + 0.05, y + s * 0.9, zb - 0.3), (GX + 0.05, y, zb - 1.2)], M, (1, 0, 0))
    loft(A, [octa(GX, 0, zb + 0.28, 0.42, 0.46, 0.16), octa(GX + 0.12, 0, 22.2, 0.27, 0.27, 0.10)], M); loft(A, [octa(GX + 0.12, 0, 22.2, 0.27, 0.27, 0.10), octa(GX + 0.18, 0, 23.2, 0.22, 0.22, 0.08)], C['stripe'])
    platform(A, GX - 1.05, GX + 0.85, -0.85, 0.85, 20.2, h=0.95); platform(A, GX - 0.75, GX + 0.80, -0.6, 0.6, 23.2, h=0.85); acyl(A, (GX + 0.2, 0, 23.2), (TW[0], 0, TW[1] - 0.12), 0.085, lambda q: M, seg=seg(12), r1=0.05); lamp(A, (TW[0], 0, TW[1]), 'lampW')
    for z, m in ((FL[0], 'lampW'), (FL[1], 'lampR')): lamp(A, (GX - 0.40, 0, z), m); acyl(A, (GX + 0.22, 0, z - 0.17), (GX - 0.40, 0, z - 0.17), 0.03, lambda q: M, seg=6)
    if fine():
        F.ladder(A, (GX + 0.44, 0, zb + 0.4), (GX + 0.40, 0, 20.1), 0.4, C['galv'], side=(0, 1, 0), away=(1, 0, 0)); F.ladder(A, (GX + 0.40, 0, 20.3), (GX + 0.40, 0, 23.1), 0.4, C['galv'], side=(0, 1, 0), away=(1, 0, 0)); F.ladder(A, (GX + 0.30, 4.67, CZ + 0.1), (GX + 0.28, 4.62, zb + 0.2), 0.36, C['galv'], side=(0, 1, 0), away=(1, 0, 0)); mast_cables(A, GX - 0.44, zb + 0.4, GX - 0.22, 22.0, y=0.12); rail(A, [(GX + 0.2, 0.62, zb + 0.31), (GX + 0.2, 4.5, zb + 0.31)], h=0.95, every=1.2); rail(A, [(GX - 0.2, 0.62, zb + 0.31), (GX - 0.2, 4.5, zb + 0.31)], h=0.95, every=1.2)
        for y in (-3.6, -1.8, 1.8, 3.6): flood(A, (GX - 0.34, y, zb - 0.42), (-1, 0, -0.9), 1.4); flood(A, (GX + 0.34, y, zb - 0.42), (1, 0, -0.9), 1.4)
        for sg in (1, -1): whip(A, (GX + 0.5, sg * 0.5, 23.2), 2.2); flood(A, (GX - 0.9, sg * 0.6, 19.95), (-1, 0, -1.1), 1.4); flood(A, (GX + 0.75, sg * 0.6, 19.95), (1, 0, -1.1), 1.4)
        camera(A, (GX - 0.3, 0.8, zb - 0.4), (-0.6, 0, -1)); camera(A, (GX + 0.3, 0.8, zb - 0.4), (0.6, 0, -1))
    knuckle_crane(A, 3.6, 4.70, CZ, 1.0, 0.0, 5.4, 6.0, 2.6, -8.0, s=0.36, col=0.36, head='yellow', rest=(CZ, 0.86))
    return [A.done(30)]

def planks(A):
    """the planks the stacks stand on: laid fore and aft in lengths that break joint, their colour from one to the next, steel bars across"""
    if not mid(): quad(A, [(0.6, -3.3, DK + PL), (27.3, -3.3, DK + PL), (27.3, 4.0, DK + PL), (0.6, 4.0, DK + PL)], C['w0'], (0, 0, 1), foot=False); return
    cut = [(HATCH[0] - 0.12, HATCH[1] + 0.12, HATCH[2] - 0.12, HATCH[3] + 0.12)] + [(x - 0.55, x + 0.55, y - 0.55, y + 0.55) for x, y in RSW] + [(CR_AX[0] - 0.85, CR_AX[0] + 0.85, CR_AX[1] - 0.85, 4.2)]
    bars = [0.6 + 2.76 * k for k in range(8)] + [CX + 0.35, 27.32]; W_ = 0.185 if fine() else 0.74; ys = frange(-3.30, 4.02, W_); k = 0
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        for xa, xb in zip(bars, bars[1:]):
            q = [(xa + 0.05, xb - 0.05)]
            for c in cut:
                if b > c[2] and a < c[3]: q = [r for u, v in q for r in ((u, min(v, c[0])), (max(u, c[1]), v)) if r[1] - r[0] > 0.12]
            for u, v in q:
                n = [u, u + (v - u) * (0.35 + 0.3 * ((i * 7 + int(xa)) % 5) / 4), v] if fine() and v - u > 1.6 else [u, v]
                for g, h in zip(n, n[1:]): k += 1; m = C['w%d' % ((i * 5 + k * 3) % 4)]; abox(A, g + 0.004, h - 0.004, a + 0.006, b - 0.006, DK + 0.002, DK + PL, m, skip=('-z',) if fine() else ('-z', '+x', '-x', '+y', '-y'))
    for x in bars: abox(A, x - 0.045, x + 0.045, -3.30, 4.02 if x < CX else 3.0, DK, DK + PL + 0.012, C['steel'], skip=('-z',)) if not (HATCH[0] < x < HATCH[1]) else None

def decks():
    A = Acc('decks'); w = C['white']; flat = lambda x: DK
    H.deck(A, 0.28, FC, flat, C['work'], inset=0.09); H.deck(A, FO, XF - 0.35, fd, C['deck'], inset=0.09, cuts=[(HX + 0.4, HX1 - 3.2, -HY + 0.3, HY - 0.3)]); planks(A)
    yy = hb(FO, SD) - 0.09; H.deck(A, FO + 0.02, FC, lambda x: SD - 0.14, C['ceil'], inset=0.09); e = [f for f in A.bm.faces if f.material_index == A.mi(C['ceil'])]; bmesh.ops.reverse_faces(A.bm, faces=e)
    quad(A, [(FO, -yy, SD - 0.24), (FO, yy, SD - 0.24), (FO, yy, SD + 0.02), (FO, -yy, SD + 0.02)], C['trim'], (-1, 0, 0), foot=False)
    y = lambda z: hb(FC, z) - 0.09
    for a, b in zip(frange(-y(DK), y(DK), 1.3), frange(-y(DK), y(DK), 1.3)[1:]): quad(A, [(FC, a, DK), (FC, b, DK), (FC, b, SD - 0.14), (FC, a, SD - 0.14)], w, (-1, 0, 0))
    W = Wall(A, A, (FC, 5.3), (FC, -5.3)); W.door(W.u(y=2.55), DK); W.door(W.u(y=-3.9), DK, hinge=-1); W.wins([W.u(y=0.9), W.u(y=-0.5)], DK + 1.15, 0.72, 0.62); W.lamp(W.u(y=1.85), DK + 2.2); W.lamp(W.u(y=-2.9), DK + 2.2); W.lamp(W.u(y=0.2), DK + 2.25); W.cabinet(W.u(y=4.6), DK + 0.6); W.hydrant(W.u(y=3.95), DK)
    W.fit(DK, SD - 0.24, [W.u(y=2.55), W.u(y=-3.9)], u0=0.3, u1=W.L - 0.3, keep=[(W.u(y=1.5), W.u(y=-1.8)), (W.u(y=5.2), W.u(y=3.35)), (W.u(y=-4.5), W.u(y=-5.2))])
    stair(A, (FO - 1.95, -1.9, DK + PL), (FO, -1.9, SD)); e = 0.06; rail(A, [(FC + 0.5, yy - 0.02, SD), (FO + e, yy - 0.02, SD), (FO + e, -1.48, SD)]); rail(A, [(FO + e, -2.32, SD), (FO + e, -yy + 0.02, SD), (FC + 0.5, -yy + 0.02, SD)])
    R = lambda sg: [(x, sg * max(0.02, hb(x, top(x)) - 0.06), top(x) + 0.02) for x in frange(36.0, 48.9, 1.45)]; rail(A, R(-1) + [(49.55, -0.30, top(49.5) + 0.02), (49.55, 0.30, top(49.5) + 0.02)] + R(1)[::-1], h=0.42, bars=1)
    o = A.done(32); return [deck_wear(o, [(24.0, -3.6, 2.4), (22.0, -2.2, 2.0), (26.0, 0, 2.0), (12.0, -3.0, 2.0)]) if fine() else o]

def station():
    """the hauling station and the way of the pots: the portal with its arm and canopy, the roller, the table, the conveyor, the chute; the
    hatch, the tanks' hatches, the crane's column and its boom's rest"""
    A = Acc('station'); w = C['white']; M = C['mast']; Y = C['yellow']; X = C['inox']; yl = -(hi(PORTAL[0]) - 0.24); mx = BLOCK[0]
    for x in PORTAL: box_beam(A, (x, yl, DK), (x, yl, PT + 0.20), (0.36, 0.40), (0.32, 0.36), M, up=(1, 0, 0)); obox(A, (x, yl, DK + 0.02), (0.30, 0, 0), (0, 0.24, 0), (0, 0, 0.02), M); box_beam(A, (x, yl, PT - 0.75), (x, yl, PT - 0.35), (0.37, 0.41), (0.36, 0.40), C['stripe'], up=(1, 0, 0), cap_=False)
    box_beam(A, (PORTAL[0] - 0.45, yl, PT + 0.04), (PORTAL[1] + 0.45, yl, PT + 0.04), (0.36, 0.44), (0.36, 0.44), M); box_beam(A, (mx, -2.7, PT + 0.05), (mx, BLOCK[1] - 0.35, PT + 0.05), (0.30, 0.40), (0.26, 0.30), Y)
    if mid():
        for x in PORTAL: beam(A, (x, yl, PT - 1.15), (mx, BLOCK[1] + 0.75, PT - 0.12), 0.14, 0.14, M)
        z0 = PT + 0.44; x0, x1, y0, y1 = 22.7, 26.5, -5.75, -2.45                 # the canopy: a plate on ribs, sloping to the side
        zc = lambda y: z0 + 0.16 * (y - y0) / (y1 - y0)
        for z, m, s in ((0.05, C['white'], 1), (0.0, C['ceil'], -1)): quad(A, [(x0, y0, zc(y0) + z), (x1, y0, zc(y0) + z), (x1, y1, zc(y1) + z), (x0, y1, zc(y1) + z)], m, (0, 0, s), foot=False)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): beam(A, (a[0], a[1], zc(a[1]) + 0.01), (b[0], b[1], zc(b[1]) + 0.01), 0.07, 0.16, C['trim'])
        for x in (PORTAL[0], mx, PORTAL[1]): beam(A, (x, y0 + 0.05, zc(y0) - 0.07), (x, y1 - 0.05, zc(y1) - 0.07), 0.10, 0.14, M)
        for x in PORTAL: beam(A, (x, yl + 0.1, PT - 0.9), (x, -3.4, zc(-3.4) - 0.14), 0.12, 0.12, M)
    acyl(A, (mx, BLOCK[1], PT - 0.10), (mx, BLOCK[1], BLOCK[2] + 0.36), 0.05, lambda q: C['steel'], seg=seg(10)); block(A, (mx, BLOCK[1], BLOCK[2]), 0.36, (0, 0, -1), (0, 1, 0), 0.24, 'yellow')
    hy = -(hi(24.6, GW - 0.02) - 0.42); obox(A, (mx, hy, (DK + GW) / 2), (0.28, 0, 0), (0, 0.28, 0), (0, 0, (GW - DK) / 2), M); obox(A, (mx, hy, GW), (0.36, 0, 0), (0, 0.36, 0), (0, 0, 0.02), C['steel'])
    if mid():
        yo, yi = -(hb(mx, GW - 0.02) + 0.03), -(hi(mx, GW - 0.02)); ym = (yo + yi) / 2; acyl(A, (PORTAL[0] + 0.28, ym, GW + 0.17), (PORTAL[1] - 0.28, ym, GW + 0.17), 0.13, lambda q: C['bright'], seg=seg(18)); acyl(A, (20.9, -(hb(21.8, GW - 0.02) - 0.03), GW + 0.12), (PORTAL[0] - 0.28, -(hb(22.8, GW - 0.02) - 0.03), GW + 0.12), 0.10, lambda q: C['bright'], seg=seg(16))
        for x in (PORTAL[0] + 0.24, PORTAL[1] - 0.24, 20.86, PORTAL[0] - 0.26): obox(A, (x, ym, GW + 0.12), (0.035, 0, 0), (0, 0.14, 0), (0, 0, 0.16), C['steel'])
    # the table: a stainless top in its rim, the hole to the factory, the discards' chute out through the side
    x0, x1, y0, y1 = TABLE; z = TZ; abox(A, x0, x1, y0, y1, z - 0.06, z, X)
    if mid():
        for a, b, c, d in ((x0, x1, y0, y0 + 0.04), (x0, x1, y1 - 0.04, y1), (x1 - 0.04, x1, y0, y1)): abox(A, a, b, c, d, z, z + 0.17, X)
        abox(A, x0 + 0.5, x0 + 1.1, y1 - 0.75, y1 - 0.12, z + 0.001, z + 0.004, C['black']); [abox(A, a, b, c, d, z, z + 0.08, X) for a, b, c, d in ((x0 + 0.45, x0 + 1.15, y1 - 0.80, y1 - 0.75), (x0 + 0.45, x0 + 1.15, y1 - 0.12, y1 - 0.07), (x0 + 0.45, x0 + 0.5, y1 - 0.75, y1 - 0.12), (x0 + 1.1, x0 + 1.15, y1 - 0.75, y1 - 0.12))]
        for xx in (x0 + 0.08, (x0 + x1) / 2, x1 - 0.08):
            for yy_ in (y0 + 0.08, y1 - 0.08): beam(A, (xx, yy_, DK), (xx, yy_, z - 0.06), 0.07, 0.07, X, up=(1, 0, 0))
            beam(A, (xx, y0 + 0.08, DK + 0.25), (xx, y1 - 0.08, DK + 0.25), 0.05, 0.05, X)
        cx = x0 + 1.9; acyl(A, (cx, y0 + 0.10, z - 0.05), (cx, -(hb(cx, DK + 0.6) + 0.06), DK + 0.56), 0.17, lambda q: X, seg=seg(18)); sweep(A, bend([(x1 + 0.06, y1 + 0.12, DK), (x1 + 0.06, y1 + 0.12, z + 0.85), (x1 - 0.25, y1 + 0.12, z + 0.85), (x1 - 0.25, y1 - 0.2, z + 0.70)], 0.12, 3), 0.025, C['galv'], 7)
    # the conveyor: the belt over its rollers, the side rails, legs, cleats, its drive
    a, b = CVY - CVW / 2, CVY + CVW / 2; xa, xb = CVX; z = CVZ
    quad(A, [(xa, a + 0.05, z), (xb, a + 0.05, z), (xb, b - 0.05, z), (xa, b - 0.05, z)], C['belt'], (0, 0, 1), foot=False); quad(A, [(xa, a + 0.05, z - 0.20), (xb, a + 0.05, z - 0.20), (xb, b - 0.05, z - 0.20), (xa, b - 0.05, z - 0.20)], C['belt'], (0, 0, -1), foot=False)
    for y in (a, b): abox(A, xa, xb, y - 0.025, y + 0.025, z - 0.24, z + 0.09, C['galv'])
    if mid():
        for x in (xa, xb): acyl(A, (x, a + 0.03, z - 0.10), (x, b - 0.03, z - 0.10), 0.10, lambda q: C['belt'], seg=seg(16))
        for x in frange(xa + 0.4, xb - 0.4, 1.45 if fine() else 3.7):
            for y in (a, b): beam(A, (x, y, DK), (x, y, z - 0.2), 0.08, 0.08, C['galv'], up=(1, 0, 0)); obox(A, (x, y, DK + 0.01), (0.09, 0, 0), (0, 0.09, 0), (0, 0, 0.01), C['galv'])
            beam(A, (x, a, DK + 0.28), (x, b, DK + 0.28), 0.05, 0.05, C['galv'])
    if fine():
        for x in frange(xa + 0.15, xb - 0.15, 0.31): abox(A, x - 0.012, x + 0.012, a + 0.07, b - 0.07, z, z + 0.018, C['rubber'], skip=('-z',))
        for x in frange(xa + 0.6, xb - 0.6, 0.72): acyl(A, (x, a + 0.02, z - 0.10), (x, b - 0.02, z - 0.10), 0.045, lambda q: C['steel'], seg=8)
        abox(A, xa + 0.10, xa + 0.62, b + 0.03, b + 0.30, z - 0.34, z - 0.02, C['machine']); acyl(A, (xa + 0.36, b + 0.30, z - 0.18), (xa + 0.36, b + 0.52, z - 0.18), 0.11, lambda q: C['hydr'], seg=14)
        sweep(A, [(xa + 0.6, a - 0.24, z + 0.52), (GX - 1.0, a - 0.24, z + 0.52)], 0.022, C['galv'], 6)
    # the chute: a stainless trough on rollers down over the sill and out over the stern
    p, q = V(CHUTE[0]), V(CHUTE[1]); d = (q - p).normalized(); s = V((0, 0, 1)).cross(d).normalized(); u = d.cross(s).normalized(); u = u if u.z > 0 else -u; g = 0.60
    for o, sg in ((0.0, 1), (-0.05, -1)): A.poly([p - s * g + u * o, q - s * g + u * o, q + s * g + u * o, p + s * g + u * o], X, u * sg)
    if mid():
        for e in (1, -1):
            for t in (0.0, 0.03): A.poly([p + s * e * (g + t) - u * 0.05, q + s * e * (g + t) - u * 0.05, q + s * e * (g + t) + u * 0.30, p + s * e * (g + t) + u * 0.30], X, s * e * (1 if t else -1))
            sweep(A, [p + s * e * (g + 0.015) + u * 0.31, q + s * e * (g + 0.015) + u * 0.31], 0.035, C['galv'], 7)
        acyl(A, q - s * g, q + s * g, 0.10, lambda z_: C['bright'], seg=seg(16))
        for t in ((0.12, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84) if fine() else ()): c = p.lerp(q, t) + u * 0.012; acyl(A, c - s * (g - 0.02), c + s * (g - 0.02), 0.03, lambda z_: C['bright'], seg=10)
        beam(A, p.lerp(q, 0.95) - u * 0.06, (0.02, -3.45, DK - 0.95), 0.09, 0.12, X, up=(0, 1, 0)); [beam(A, p + s * e * g - u * 0.05, (p.x, p.y + e * 0.55, DK), 0.07, 0.07, X, up=(1, 0, 0)) for e in (1, -1)]
    # the cargo hatch's coaming (its lid is a part), the tanks' hatches, the crane's column with its ladder, the rest its boom lies in
    x0, x1, y0, y1 = HATCH; t = 0.10
    for xa_, xb_, ya_, yb_ in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)): abox(A, xa_, xb_, ya_, yb_, DK, DK + HCH, w)
    if mid():
        quad(A, [(x0 + t, y0 + t, DK - 0.0), (x1 - t, y0 + t, DK), (x1 - t, y1 - t, DK), (x0 + t, y1 - t, DK)], C['black'], (0, 0, 1), foot=False)
        for x in frange(x0 + 0.35, x1 - 0.35, 0.63):
            for y, sg in ((y0, -1), (y1, 1)): A.poly([(x, y, DK + HCH - 0.06), (x, y + sg * 0.16, DK + HCH - 0.06), (x, y, DK)], w, (1, 0, 0)); A.poly([(x + 0.012, y, DK + HCH - 0.06), (x + 0.012, y + sg * 0.16, DK + HCH - 0.06), (x + 0.012, y, DK)], w, (-1, 0, 0))
    for cx, cy in RSW: small_hatch(A, cx, cy, DK, 0.86, 0.40)
    ax, ay, az = CR_AX; lathe(A, (ax, ay, DK), (0, 0, 1), [(0.0, 0.80), (0.06, 0.80), (0.06, 0.62), (0.9, 0.50), (az - DK - 0.12, 0.46), (az - DK - 0.12, 0.56), (az - DK, 0.56)], M, seg(26), caps=False)
    xr = 17.4; t = (CR_HEEL[0] - xr) / (CR_HEEL[0] - CR_PARK[0]); c = V(CR_HEEL).lerp(V(CR_PARK), t); zt = c.z - 0.26; box_beam(A, (xr, 4.52, CZ), (xr, c.y, zt - 0.05), (0.28, 0.32), (0.22, 0.26), M, up=(1, 0, 0)); obox(A, (xr, c.y, zt), (0.15, 0, 0), (0, 0.36, 0), (0, 0, 0.05), M)
    if mid(): [obox(A, (xr, c.y + e * 0.32, zt + 0.22), (0.15, 0, 0), (0, 0.035, 0), (0, 0, 0.26), M) for e in (1, -1)]; obox(A, (xr, c.y, zt + 0.055), (0.14, 0, 0), (0, 0.28, 0), (0, 0, 0.02), C['rubber'])
    if fine(): F.ladder(A, (ax, ay + 0.52, DK + 0.2), (ax, ay + 0.50, az - 0.25), 0.36, C['galv'], side=(1, 0, 0), away=(0, 1, 0))
    small_gear(A); return [A.done(30)]

def small_gear(A):
    """what the hands use on the pot deck: the fire main, the stands by the hauler and the crane, lashing eyes, air pipes, bollards with their
    lines, tubs, hoses, the poles they hook the buoys with, the floodlights under the canopy and the gallery"""
    if not fine(): return
    flat = lambda x: DK
    wash(A, H, 21.2, FC - 0.8, 1, flat); wash(A, H, 2.0, 11.9, -1, flat); wash(A, H, 13.7, 19.6, -1, flat); eyes(A, [(x, -4.75) for x in (3.2, 6.0, 8.8, 14.8, 17.6)], DK); eyes(A, [(x, 4.0) for x in (21.0, 22.4, 23.8)], DK); eyes(A, [(x, -2.7) for x in (24.6, 26.0)], DK + PL)
    for x, y in ((24.9, 5.05), (27.9, 4.9), (27.9, -4.95)): air_head(A, x, y, DK)
    bollard(A, 22.8, 4.85, DK, gap=0.5); lashed(A, 22.8, 4.85, DK, gap=0.5); bollard(A, 18.7, -4.98, DK, gap=0.5, h=0.55, r=0.12)
    panel(A, (26.35, -4.35, DK), (-1, 0.4), levers=6); panel(A, (24.55, 4.45, DK), (0.3, -1), levers=6); valve(A, 24.0, 4.95, DK); valve(A, 27.2, -5.0, DK)
    for x in (23.1, 24.1, 25.1, 26.1): flood(A, (x, -3.0, PT + 0.40), (0, -0.2, -1), 1.2)
    for x in frange(2.6, 18.6, 3.2): flood(A, (x, -4.62, CZ - 0.16), (0, 0.25, -1), 1.0)
    for x in (1.8, 7.6, 19.6): flood(A, (x, CY - 0.05, CZ - 0.18), (0, -1, -0.8), 1.2)
    camera(A, (PORTAL[1] + 0.3, -5.2, PT - 0.3), (-0.6, 0.4, -1)); camera(A, (FC - 0.1, 0.0, SD - 0.36), (-1, 0, -0.4))
    baskets(A, 26.9, -3.9, DK, 5); baskets(A, 26.95, -4.45, DK, 4); coil(A, 27.35, 3.9, DK, 0.36, 0.03, 4); coil(A, 21.6, 3.35, DK + PL, 0.40, m='orange')
    hoses(A, [(CR_AX[0] - 0.55, CR_AX[1], DK + 0.5), (CR_AX[0] - 0.9, CR_AX[1] + 0.2, DK + 0.05), (24.4, 4.5, DK + 0.05), (21.2, 4.4, DK + 0.05), (CX + 0.05, 4.25, DK + 0.05)], n=4); hoses(A, [(26.6, -4.5, DK + 0.03), (26.2, -4.95, DK + 0.03), (25.0, -4.7, DK + 0.05)], n=3)
    for k in range(3): acyl(A, (20.9 + 0.05 * k, -5.26 + 0.02 * k, DK + 1.02 - 0.12 * k), (23.4, -5.26 + 0.02 * k, DK + 1.02 - 0.12 * k), 0.018, lambda q: C['w1'], seg=7); acyl(A, (23.4, -5.26 + 0.02 * k, DK + 1.02 - 0.12 * k), (23.46, -5.20, DK + 0.98 - 0.12 * k), 0.012, lambda q: C['steel'], seg=6)
    locker(A, 8.4, 9.8, 4.42, 4.92, CZ, 0.7); locker(A, 14.4, 16.2, 4.55, 5.05, CZ, 0.7); bottles(A, 11.4, 4.62, CZ, 4); gangway(A, (5.2, -4.98, CZ + 0.02), (11.4, -4.98, CZ + 0.02)); [air_head(A, x, 5.0, CZ, 0.55) for x in (10.8, 13.8, 18.4)]

def fore():
    A = Acc('fore'); G = Acc('glass'); w = C['white']; M = C['mast']; T = C['brim']; zt = HZ - 0.12
    P0 = nose_plan(HX, HX1, HY, 3.4, 2.5, 10 if fine() else 6 if mid() else 3)[0]; prism(A, P0, SD - 0.02, zt, w)
    xs = HX1 - 3.4; st, po, af = Wall(A, G, (HX, -HY), (xs, -HY)), Wall(A, G, (xs, HY), (HX, HY)), Wall(A, G, (HX, HY), (HX, -HY)); wx = (36.4, 37.8, 39.2)
    st.wins([st.u(x=x) for x in wx], SD + 1.05, 0.74, 0.72); po.wins([po.u(x=x) for x in wx], SD + 1.05, 0.74, 0.72); st.door(st.u(x=34.9), SD); po.door(po.u(x=34.9), SD, hinge=-1); af.door(af.u(y=-0.8), SD); af.wins([af.u(y=-2.2), af.u(y=2.45)], SD + 1.05, 0.72, 0.68)
    if mid():
        for a, b in zip(P0, P0[1:] + P0[:1]):
            if (b[0] + a[0]) / 2 > xs + 0.2 and math.dist(a, b) > 0.95: W = Wall(A, G, a, b); W.win(W.L / 2, SD + 1.20, 0.66, 0.62)
    for W, us in ((st, (35.6, 38.5)), (po, (35.6, 38.5))): [W.lamp(W.u(x=x), SD + 2.2) for x in us]
    af.lamp(af.u(y=0.1), SD + 2.2); af.lamp(af.u(y=-3.4), SD + 2.2); af.cabinet(af.u(y=1.5), SD + 0.6)
    st.fit(SD, HZ - 0.2, [st.u(x=34.9)], u1=st.L - 0.2); po.fit(SD, HZ - 0.2, [po.u(x=34.9)], u0=0.2); af.fit(SD, HZ - 0.2, [af.u(y=-0.8)], u0=0.5, u1=af.L - 0.5, keep=[(af.u(y=4.1), af.u(y=1.0))]); st.hydrant(st.u(x=39.75), SD); st.drain(st.u(x=33.7), SD, HZ - 0.15); po.drain(po.u(x=33.7), SD, HZ - 0.15)
    # the bridge deck round the wheelhouse, held by brackets, the stair up to it from aft
    Q0 = [(x, y) for x, y in offset(P0, lambda i: 1.15)]; Q0 = [(max(32.9, x), y) for x, y in Q0]; prism(A, Q0, HZ - 0.20, HZ, C['trim'], bottom=C['ceil'], foot=False); cap(A, [(x, y, HZ) for x, y in Q0], C['deck'], (0, 0, 1)); R = offset(Q0, -0.07); k = [i for i, p in enumerate(R) if p[0] < 33.2]
    a, b = min((R[i] for i in k), key=lambda p: p[1]), max((R[i] for i in k), key=lambda p: p[1]); fr = [p for p in R if p[0] >= 33.2]; fr = sorted([p for p in fr if p[1] < 0], key=lambda p: p[0]) + sorted([p for p in fr if p[1] >= 0], key=lambda p: -p[0])
    rail(A, [(a[0], -3.42, HZ), (a[0], a[1], HZ)] + [(x, y, HZ) for x, y in fr] + [(b[0], b[1], HZ), (b[0], -2.58, HZ)]); stair(A, (31.0, -3.0, SD), (32.92, -3.0, HZ))
    if fine():
        for sg in (1, -1):
            for x in frange(35.9, 39.9, 1.35):
                for e in (1, -1): A.poly([(x + 0.012 * e, sg * HY, HZ - 0.80), (x + 0.012 * e, sg * (HY + 1.05), HZ - 0.2), (x + 0.012 * e, sg * HY, HZ - 0.2)], w, (e, 0, 0))
    q = wheelhouse(A, G, WX0, WX1, WY, WF, WS, WH, a=2.9, e=2.7, lean=(0.52, 0.26, 0.28), brim=(0.85, 0.45, 0.50), hf=0.38, slope=(1.3, 0.55), pitch=1.3, doors=((1, 35.6, 36.4), (-1, 35.6, 36.4))); zr = q['zr']; ladder(A, WX0 - 0.10, 2.9, HZ, q['zt'], (-1, 0, 0)); side_lights(A, *SL); helm_desk(A, 40.15, SKIP[1], -2.4, 2.4, WF)
    # on the roof the radar mast: a raked pylon with its two platforms, the domes, the arrays, the pole with the masthead light
    mx = 37.6; loft(A, [octa(mx + 0.35, 0, zr - 0.02, 1.15, 0.95, 0.30), octa(mx - 0.10, 0, zr + 1.9, 0.75, 0.62, 0.22)], M, cap1=False); loft(A, [octa(mx - 0.10, 0, zr + 1.9, 0.75, 0.62, 0.22), octa(mx - 0.25, 0, zr + 2.4, 0.70, 0.58, 0.20)], T); z1 = zr + 2.4
    platform(A, mx - 1.75, mx + 1.35, -2.1, 2.1, z1 + 0.14); z1 += 0.14
    for sg in (1, -1): acyl(A, (mx - 0.9, sg * 1.45, z1), (mx - 0.9, sg * 1.45, z1 + 0.45), 0.15, lambda z: M, seg=seg(14)); radome(A, (mx - 0.9, sg * 1.45, z1 + 0.45), 0.62 if sg > 0 else 0.45)
    tower(A, [(z1, mx - 0.1, 0, 0.42, 0.36), (z1 + 1.55, mx + 0.15, 0, 0.28, 0.24)], 'mast', 0.10); z2 = z1 + 1.55; platform(A, mx - 0.75, mx + 1.0, -0.75, 0.75, z2, h=0.8); acyl(A, (mx + 0.35, 0, z2), (FM[0], 0, FM[1] - 0.12), 0.07, lambda z: M, seg=seg(12)); lamp(A, (FM[0], 0, FM[1]), 'lampW')
    if mid(): scanner(A, (mx + 0.75, 0, z1), 2.4); scanner(A, (mx - 0.30, 0.0, z2), 1.6, turn=60); scanner(A, (WX1 - 2.4, 1.9, zr), 1.6, turn=-30)
    roof_gear(A, q, WX1 - 3.4, y=0.9); mast_cables(A, mx - 0.85, zr + 0.1, mx - 0.95, z1 - 0.2)
    if fine():
        ladder(A, mx - 0.80, 0.0, zr + 0.1, z1, (-1, 0, 0), w=0.36); ladder(A, mx - 0.30, 0.0, z1, z2, (-1, 0, 0), w=0.32)
        for sg in (1, -1):
            whip(A, (mx - 1.6, sg * 1.95, z1), 3.6); whip(A, (35.2, sg * 3.2, zr), 3.2); whip(A, (mx - 0.6, sg * 0.6, z2), 1.8); F.gps(A, (mx + 1.2, sg * 1.9, z1), M, m_post=M); F.searchlight(A, (WX1 - 0.9, sg * 1.5, zr + 0.45), (1, 0, -0.12), 0.24, w, C['lens'], m_yoke=C['dark'])
            flood(A, (WX1 - 0.8, sg * 0.6, zr + 0.18), (1, 0, -0.7), 1.3); flood(A, (WX1 - 2.8, sg * 3.0, zr + 0.18), (0.4, sg * 0.8, -0.7), 1.3); flood(A, (WX0 + 0.4, sg * 1.7, zr + 0.18), (-1, 0, -0.7), 1.4); flood(A, (WX0 + 0.4, sg * 3.0, zr + 0.18), (-1, sg * 0.3, -0.7), 1.4); camera(A, (33.05, sg * 2.0, HZ - 0.34), (-1, 0, -0.5)); eyes(A, [(x, sg * 4.75) for x in (33.6, 36.0, 38.4)], SD)
    # the funnel between the rescue boat and the way to the house, its top band in the hull's colour, the exhausts bent aft
    loft(A, [octa(30.9, 0.55, SD, 1.45, 0.95, 0.35), octa(30.25, 0.55, 16.5, 1.25, 0.82, 0.30)], w, cap1=False); loft(A, [octa(30.25, 0.55, 16.5, 1.25, 0.82, 0.30), octa(30.10, 0.55, 17.4, 1.20, 0.79, 0.30)], C['stripe'], cap1=False); loft(A, [octa(30.10, 0.55, 17.4, 1.20, 0.79, 0.30), octa(29.95, 0.55, 18.2, 1.16, 0.76, 0.28)], T)
    for x, y, r, h in ((30.35, 0.25, 0.22, 1.0), (30.35, 0.85, 0.22, 1.0), (29.5, 0.35, 0.12, 0.7), (29.5, 0.75, 0.10, 0.7))[:4 if mid() else 2]:
        c = bend([(x, y, 18.1), (x - 0.05, y, 18.25 + h * 0.6), (x - 0.05 - h * 0.7, y, 18.25 + h)], r * 1.8, 6 if fine() else 2); sweep(A, c, r, C['steel'], seg(16)); d = (V(c[-1]) - V(c[-2])).normalized(); acyl(A, V(c[-1]) + d * 0.005, V(c[-1]) + d * 0.01, r * 0.88, lambda z: C['black'], seg=seg(14))
    Wf = Wall(A, G, (32.35, 1.5), (29.45, 1.5)); Wf.louvre(Wf.u(x=31.2), SD + 1.3, 0.8, 1.0); Ws = Wall(A, G, (29.45, -0.40), (32.35, -0.40)); Ws.door(Ws.u(x=31.4), SD, w=0.7); Ws.louvre(Ws.u(x=30.3), SD + 1.5, 0.7, 0.8)
    # the foredeck: the windlass, the hatch, ventilators, bollards, a short mast in the bow with its light
    windlass(A, 45.5, fd(45.5), y=0.85, r=0.32); small_hatch(A, 44.1, 2.3, fd(44.1), 0.75, 0.42); acyl(A, (49.0, 0, fd(49)), (49.0, 0, fd(49) + 2.6), 0.05, lambda q: M, seg=seg(8))
    for sg in (1, -1): vent(A, 44.0, sg * 3.25, fd(44.0), 0.8, 0.12); bollard(A, 46.9, sg * 1.72, fd(46.9), along=(1, -sg * 0.5), gap=0.5, h=0.5, r=0.12); bollard(A, 29.2, sg * 4.45, SD, gap=0.5) if sg < 0 else None
    if fine():
        for sg in (1, -1): chock(A, H, 47.6, sg, top(47.6)); lashed(A, 46.9, sg * 1.72, fd(46.9), along=(1, -sg * 0.5), gap=0.5, h=0.5, r=0.12); air_head(A, 43.3, sg * 3.5, fd(43.6), 0.6)
        coil(A, 46.9, 0.0, fd(46.9), 0.34); lashed(A, 29.2, -4.45, SD, gap=0.5); horn(A, (mx + 0.5, 0.55, z2 + 0.25)); flood(A, (49.0, 0, fd(49) + 2.45), (-1, 0, -0.7)); locker(A, 28.0, 28.6, -0.9, 0.9, SD, 0.8); bottles(A, 33.05, 0.55, SD, 4, along=(0, 1))
    return [A.done(30)], [G.done(30)]

def under():
    if not mid(): return []
    A = Acc('under'); skeg(A, H, 5.0, 15.0, -0.02, 0.28, 4.4, 1.85); screw(A, H, 4.2, 1.85, 1.50, blades=4, rud=(2.45, 0.12, 0.24, 3.5)); bilge_keel(A, H, 16.0, 32.0, 1.05, 0.40); tunnel(A, H, 37.6, 2.4, 0.80); tunnel(A, H, 8.4, 2.6, 0.62)
    if fine():
        for sg in (1, -1):
            for x in (11.0, 17.0, 23.0, 29.0): p, n, t = H.surf(x, 3.2, sg); F.anode(A, p, n, t, C['anode'])
    return [A.done(35)]

def build(fine_=True):
    if not fine_: LV[0] = 0
    s = hull() + aft() + decks() + station() + under(); h, g = fore()
    if not fine_: LV[0] = 2
    return [q for q in s + h if q], [q for q in g if q]

def hatch_lid():
    A = Acc('hatch_lid'); w = C['white']; x0, x1, y0, y1 = HATCH[0] - 0.05, HATCH[1] + 0.05, HATCH[2] - 0.05, HATCH[3] + 0.05; z0 = DK + HCH
    quad(A, [(x0, y0, z0 + 0.14), (x1, y0, z0 + 0.14), (x1, y1, z0 + 0.14), (x0, y1, z0 + 0.14)], w, (0, 0, 1), su=0.5); abox(A, x0, x1, y0, y1, z0 + 0.02, z0 + 0.14, w, skip=('+z',)); abox(A, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, z0, z0 + 0.02, C['rubber'])
    for k in range(5): x = x0 + 0.25 + (x1 - x0 - 0.5) * k / 4; abox(A, x - 0.035, x + 0.035, y0 + 0.06, y1 - 0.06, z0 + 0.14, z0 + 0.24, w)
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5): acyl(A, (x - 0.07, HINGE[1], HINGE[2]), (x + 0.07, HINGE[1], HINGE[2]), 0.06, lambda z: C['steel'], seg=10); abox(A, x - 0.05, x + 0.05, y1 - 0.10, HINGE[1], z0 + 0.06, z0 + 0.14, C['steel'])
    acyl(A, (x0 + 0.3, HINGE[1], HINGE[2]), (x1 - 0.3, HINGE[1], HINGE[2]), 0.025, lambda z: C['steel'], seg=8)
    for x in (x0 + 0.6, x1 - 0.6): abox(A, x - 0.06, x + 0.06, y0 - 0.06, y0 + 0.02, z0 - 0.05, z0 + 0.10, C['steel']); atorus(A, (x, y0 + 0.5, z0 + 0.20), (1, 0, 0), 0.09, 0.016, lambda a: C['yellow'], seg=14, rseg=6)
    return A.done(25)

def crane_parts():
    """each in its own frame for the game: the slewing head from the axis on the column's top (it turns about the game's y), the boom from
    its heel pin lying straight aft as it is parked (the game aims it at the load), the hook block from the eye it hangs by"""
    M = C['mast']; Y = C['yellow']; pd = (V(CR_PARK) - V(CR_HEEL)).normalized(); L = (V(CR_PARK) - V(CR_HEEL)).length; ax, ay, az = CR_AX; h = V(CR_HEEL); s = V((0, 0, 1)).cross(pd).normalized(); u = pd.cross(s).normalized()
    Q = Acc('crane_head'); acyl(Q, CR_AX, (ax, ay, az + 0.14), 0.62, lambda z: C['black'], seg=28); box_beam(Q, (ax, ay, az + 0.14), (h.x + 0.20, h.y, h.z - 0.28), (0.72, 0.84), (0.54, 0.60), M, up=(1, 0, 0))
    for e in (-1, 1): obox(Q, (h.x + 0.10, h.y + e * 0.28, h.z - 0.16), (0.30, 0, 0), (0, 0.025, 0), (0, 0, 0.36), M)
    abox(Q, ax + 0.36, ax + 0.72, ay - 0.36, ay + 0.36, az + 0.28, az + 1.0, C['machine']); abox(Q, ax - 0.30, ax + 0.30, ay - 1.05, ay - 0.45, az + 0.16, az + 0.21, C['galv']); abox(Q, ax - 0.12, ax + 0.25, ay - 0.98, ay - 0.58, az + 0.55, az + 0.63, C['black']); abox(Q, ax + 0.20, ax + 0.27, ay - 0.98, ay - 0.58, az + 0.63, az + 1.15, C['black']); acyl(Q, (ax, ay - 0.78, az + 0.2), (ax, ay - 0.78, az + 0.55), 0.05, lambda z: C['steel'], seg=10); sweep(Q, bend([(ax - 0.28, ay - 1.03, az + 0.2), (ax - 0.28, ay - 1.03, az + 1.1), (ax - 0.28, ay - 0.47, az + 1.1), (ax - 0.28, ay - 0.47, az + 0.2)], 0.1, 3), 0.02, C['yellow'], 7)
    B = Acc('crane_boom'); box_beam(B, h - pd * 0.12, h + pd * L * 0.50, (0.42, 0.52), (0.38, 0.46), Y); box_beam(B, h + pd * L * 0.485, h + pd * L * 0.80, (0.32, 0.38), (0.30, 0.34), Y); box_beam(B, h + pd * L * 0.79, h + pd * L, (0.24, 0.28), (0.22, 0.25), M)
    acyl(B, h - s * 0.34, h + s * 0.34, 0.09, lambda z: C['steel'], seg=14); t = h + pd * (L - 0.1) - u * 0.12; acyl(B, t - s * 0.10, t + s * 0.10, 0.17, lambda z: C['steel'], seg=18); ram(B, h + pd * L * 0.10 + u * 0.34, h + pd * L * 0.52 + u * 0.31, 0.08, 0.6); ram(B, h + pd * L * 0.46 + u * 0.30, h + pd * L * 0.78 + u * 0.24, 0.06, 0.6)
    for e in (-1, 1): sweep(B, [h + pd * 0.2 + s * e * 0.23 + u * 0.1, h + pd * L * 0.3 + s * e * 0.23, h + pd * L * 0.6 + s * e * 0.19 + u * 0.05], 0.022, C['rubber'], 6)
    acyl(B, h + pd * 0.9 - u * 0.30, t - u * 0.06, 0.012, lambda z: C['wire'], seg=5)
    for k in (0.93, 0.965): box_beam(B, h + pd * L * k, h + pd * L * (k + 0.018), (0.235, 0.27), (0.235, 0.27), C['black'])
    T = Acc('crane_block'); acyl(T, (-0.09, 0, -0.16), (0.09, 0, -0.16), 0.16, lambda z: C['steel'], seg=16)
    for e in (-1, 1): abox(T, e * 0.10 - 0.014, e * 0.10 + 0.014, -0.15, 0.15, -0.38, 0.02, Y)
    acyl(T, (0, 0, -0.36), (0, 0, -0.48), 0.035, lambda z: C['steel'], seg=8); sweep(T, [(0, 0, -0.46), (0, 0.02, -0.54), (0, 0.09, -0.62), (0, 0.02, -0.70), (0, -0.08, -0.66), (0, -0.10, -0.58)], 0.028, C['steel'], 8)
    return Q.done(30), B.done(30), T.done(30)

to_game, to_game_n = frame(WL, XM)
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; pi = math.pi; R = lambda v: round(v, 4); Z = DK + PL; hy = -(hi(24.6, GW - 0.02) - 0.42)
    hw = lambda sg: {'fair':G(*H.at(45.5, 11.5, sg, 0.03)), 'pipe':G(47.6, sg * 0.85, fd(47.6) + 0.05)}; work = lambda x, y, z: [G(x, y, z), [1, 0.95, 0.85], 'work']
    door = lambda x, y, z, ix, iy, to, h, w=0.8: {'at':G(x, y, z), 'w':w, 'h':1.95, 'in':G(ix, iy, z), 'to':to, 'hinge':h}
    return {'bower':dict(hw(-1), kind='hall', kg=1300, gypsy=G(45.5, -0.85, fd(45.5) + 0.94), side=1, deck=True, spare=hw(1)), 'eye':G(SKIP[0], SKIP[1], WF + 1.68), 'skipperAt':G(SKIP[0], SKIP[1], WF), 'hp':-0.18, 'fov':60,
            # the hands on deck: at the hauler, at the table (two), along the conveyor (two), by the crane and the hatch
            'crewSpots':[G(24.15, -4.30, DK) + [1.57], G(22.1, -2.58, Z) + [-1.57], G(20.9, -2.58, Z) + [-1.57], G(12.0, -3.02, Z) + [-1.57], G(4.0, -3.02, Z) + [-1.57], G(25.0, 2.45, Z) + [3.14]],
            'lights':[[G(FM[0], 0, FM[1]), [1, 0.95, 0.85], 'masthead'], [G(TW[0], 0, TW[1]), [1, 0.95, 0.85], 'masthead2'], [G(*SL), [1, 0.12, 0.1], 'port'], [G(SL[0], -SL[1], SL[2]), [0.1, 1, 0.35], 'stbd'], [G(*SN), [1, 0.95, 0.85], 'stern'], [G(GX - 0.40, 0, FL[1]), [1, 0.12, 0.1], 'fishR'], [G(GX - 0.40, 0, FL[0]), [1, 0.95, 0.85], 'fishW'],
                      work(24.6, -3.2, PT + 0.2), work(GX - 0.4, -1.8, 15.4), work(GX + 0.4, 1.8, 15.4), work(WX0 + 0.2, 0, 18.4), work(7.0, -4.5, CZ - 0.3)],
            'doors':[door(FC - 0.03, 2.55, DK, FC + 1.0, 2.55, 'mess', 'port'), door(FC - 0.03, -3.9, DK, FC + 1.0, -3.9, 'casing', 'stbd'), door(CX + 0.03, 4.72, DK, CX - 0.8, 4.72, 'casing', 'port', 0.72), door(HX - 0.03, -0.8, SD, HX + 1.0, -0.8, 'mess', 'port'), door(34.9, -HY - 0.03, SD, 34.9, -HY + 1.0, 'mess', 'aft'), door(34.9, HY + 0.03, SD, 34.9, HY - 1.0, 'mess', 'aft'),
                     door(36.0, -WY - 0.03, WF, 36.0, -WY + 1.0, 'helm', 'aft'), door(36.0, WY + 0.03, WF, 36.0, WY - 1.0, 'helm', 'aft')],
            'nameHouse':brim_name(G, WX0, WX1, WY, WH, 2.9, 2.7, (0.52, 0.26), (0.85, 0.45), 0.38),
            'names':[strip(G, H, 1, 31.2, 38.2, lambda x: edge(x) + 0.42, lambda x: edge(x) + 1.32), strip(G, H, -1, 31.2, 38.2, lambda x: edge(x) + 0.42, lambda x: edge(x) + 1.32), across(G, XA - 0.03, 3.3, -3.3, 8.2, 9.0)],
            # the company's logo between the two rubbing strakes, aft of the bars the pots slide up along and clear of the outlets
            'logos':[strip(G, H, -1, 17.4, 18.6, 7.33, 8.53), strip(G, H, 1, 17.4, 18.6, 7.33, 8.53)],
            'deck':{'y':round(DK - WL, 3), 'z':round(-(18.0 - XM), 3)}, 'gw':round(GW - WL, 3), 'stern':round(XM - XA, 3), 'bow':round(-(XF - XM), 3), 'side':HB, 'beam':11.0, 'pl':20.0, 'rl':4.2, 'open':False, 'hand':False,
            'pole':G(0.12, 3.9, CZ + 0.1), 'hauler':G(24.6, hy, GW + 0.02), 'filler':G(27.9, 4.35, DK + 0.3), 'exhaust':G(29.6, 0.55, 19.4),
            'stairs':[{'from':G(FO - 2.35, -1.9, Z), 'to':G(FO + 0.95, -1.9, SD)}, {'from':G(30.6, -3.0, SD), 'to':G(33.35, -3.0, HZ)}],
            'kit':{'pots':{'kind':'kon', 'spot':G(22.55, -3.85, TZ), 'at':[G(x, y, Z) + [round((x * 7 + y * 3) % 6.28, 3)] for y in STACK_Y for x in STACK_X]}, 'raft':[G(33.75, 3.9, HZ) + [0], G(33.75, -4.15, HZ) + [0]], 'mob':G(30.25, 3.60, SD) + [0, -1, 0],
                   'buoys':[G(36.1, -HY - 0.02, SD + 0.62) + [R(pi / 2)], G(36.1, HY + 0.02, SD + 0.62) + [R(-pi / 2)], G(HX - 0.02, 3.5, SD + 1.35) + [0], G(FC - 0.02, -1.33, DK + 1.45) + [0], G(15.6, CY - 0.16, DK + 2.05) + [R(pi / 2)], G(6.0, CY - 0.16, DK + 2.05) + [R(pi / 2)]]},
            'snok':{'hauler':G(24.6, hy, GW + 0.02), 'block':G(*BLOCK), 'hook':G(24.6, -(hi(24.6, GW - 0.02) - 0.6), GW + 1.2), 'table':G((TABLE[0] + TABLE[1]) / 2, (TABLE[2] + TABLE[3]) / 2, TZ), 'tsize':[round(TABLE[3] - TABLE[2], 3), round(TABLE[1] - TABLE[0], 3)],
                    'conv':[G(CVX[1], CVY, CVZ), G(CVX[0], CVY, CVZ)], 'chute':[G(*CHUTE[0]), G(*CHUTE[1])], 'rsw':[G(x, y, DK + 0.52) for x, y in RSW], 'stackPitch':0.16, 'stackN':12},
            'hatch':{'at':G((HATCH[0] + HATCH[1]) / 2, (HATCH[2] + HATCH[3]) / 2, DK + HCH), 'deck':round(DK - WL, 3), 'size':[round(HATCH[3] - HATCH[2] - 0.2, 3), round(HATCH[1] - HATCH[0] - 0.2, 3)], 'hinge':G(*HINGE), 'open':1.85, 'axis':[0, 0, 1]},
            'crane':{'axis':G(*CR_AX), 'heel':G(*CR_HEEL), 'len':round((V(CR_PARK) - V(CR_HEEL)).length - 0.1, 3), 'park':G(*CR_PARK), 'hang':1.0, 'clear':round(PT + 0.65 - WL, 3)}}

def check():
    out = []; H.check(out, 50.0, 11.0, 1800); lantern_rules(out, H, (FM[0], 0, FM[1]), (TW[0], 0, TW[1]), SL, SN, 50.0, 11.0, lambda x: DK)
    out.append(('fiskelanternene: hvit %.2f m over sidelanternene (minst to ganger avstanden mellom dem, %.1f)' % (FL[0] - SL[2], 2 * (FL[1] - FL[0])), FL[0] - SL[2] >= 2 * (FL[1] - FL[0]) - 1e-6)); out.append(('høyeste punkt %.2f m over vannet (air 22,25)' % (TW[1] + 0.17 - WL), TW[1] + 0.17 - WL <= 22.25))
    out.append(('gangen langs transportbåndet %.2f m bred' % ((STACK_Y[0] - 0.65) - (CVY + 0.65)), (STACK_Y[0] - 0.65) - (CVY + 0.65) >= 0.6)); out.append(('fritt over en teine på båndet under galleriet %.2f m' % (CZ - 0.75 - CVZ - 0.6), CZ - 0.75 - CVZ - 0.6 > 0.25)); return report(out)

def parts():
    hg = to_game(HINGE); P = []; CP = lambda: P[0] if P else (P.append(crane_parts()) or P[0])
    return [{'name':'hatch', 'obj':hatch_lid, 'xf_p':lambda p: tuple(a - b for a, b in zip(to_game(p), hg)), 'ao':True, 'show':True}] + [{'name':n, 'obj':(lambda i=i: CP()[i]), 'xf_p':(lambda p, o=o: tuple(a - b for a, b in zip(to_game(p), o))), 'ao':True, 'show':True} for i, (n, o) in enumerate((('crane_head', to_game(CR_AX)), ('crane_boom', to_game(CR_HEEL)), ('crane_block', to_game((0.0, 0.0, 0.0)))))]
def render_only():
    """for the pictures only: the hatch's lid, the crane parked, and rough stand-ins for some of the pots the game stacks"""
    q, b, t = crane_parts(); t.location = V(CR_PARK) - V((-0.1, 0, 0.5)); S = Acc('pots')
    for x in STACK_X[:9]:
        for y in STACK_Y:
            for k in range(8): lathe(S, (x, y, DK + PL + 0.16 * k), (0, 0, 1), [(0.0, 0.64), (0.05, 0.65), (0.10, 0.62), (0.16, 0.60)], C['rope' if k % 2 else 'black'], 14, caps=False)
            lathe(S, (x, y, DK + PL + 1.28), (0, 0, 1), [(0.0, 0.62), (0.45, 0.33), (0.50, 0.33)], C['rope'], 14)
    return [hatch_lid(), q, b, t, S.done(30)]

EYE = (SKIP[0], SKIP[1], WF + 1.68); ZC = DK; K5 = ((14.5, -3.0, DK + 1.75), (24.0, -4.2, DK + 1.2))
CLOSE = [('haul', (31.0, -20.0, 18.0), (22.6, -3.8, 11.0), 36, True, False), ('deck', (26.8, 1.6, 21.5), (10.0, 0.0, 9.4), 24, True, False), ('stern', (-18.0, -9.0, 15.5), (0.0, 0.0, 11.0), 42, True, False), ('house', (56.0, -20.0, 22.0), (36.5, 0, 14.8), 40, True, False), ('aftq', (16.0, 18.0, 25.0), (30.0, 0, 14.0), 35, True, False), ('bow', (72.0, -17.0, 9.0), (43.0, 0, 9.5), 45, True, False), ('helm', (38.3, -0.8, WF + 1.75), (40.6, -0.7, WF + 0.95), 20, False, False)]
CLOSE += K.views(type('m', (), dict(XA=XA, XF=XF, WL=WL)))

if __name__ == '__main__': K.run(sys.modules[__name__], 'krabbe50', 'snokrabbe', 'snow crab vessel 50 m', 50.0, 11.0, 6.0, (25.0, 11.0, 56.0), parts)
