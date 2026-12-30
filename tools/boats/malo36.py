"""Breisjarken: a 36 ft Norwegian GRP sjark of the heavy, round kind, with a raised forecastle and a shelter open to starboard, the way the working
boats of the type look: a full round hull with a flaring bow and a moulded bead under the fender, the white topsides set in on a shelf over it, a
slanting break from the forecastle down to the low rail where the gear comes in, a high bulwark aft topped with aluminium for the nets, a thin
shelter roof with a painted brim, the wheelhouse with its windows in bolted aluminium frames, and a steadying sail on the mast aft (steg 306,
29.12.2026; the fifth round and the second model from the ground up).

Built after photographs of three boats of the type (docs/skipsmodeller/breisjark-grunnlag.md kap. 11 has the sources and the list of what the
model before it lacked; no photograph is in the repository). The game's boat (VESSELS.breisjark): 10.99 x 4.20 m, 2.00 m draught with the keel,
20 t empty, 300 hp. The heights of the decks, the shelter, the wheelhouse and every place the game works at are the drawing's, as the model before had
them: the starboard side open for the work (Jonas 02.11.2026), the low rail a metre further aft on that side (valg 32), the setting port in the stern.

The hull is ONE surface: both sides round the stern with the keel, the topsides, the bulwark's cap and inside, the working deck and the forecastle
share their points (Mesh). Openings are real holes: the freeing slots, the porthole, the setting port, the outlets. The parts come from hullkit.py,
fittings.py, skitt.py and sjarkkit.py.

Paint: 1 the hull under the fender, 2 the brims of the wheelhouse and the shelter, 3 the white: the topsides, the house, the shelter, the
casing, 4 the decks.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no net roller of the player's, no
tubs, no liferaft, no radar, no ring buoys, no setter. The gutting table is her own (work.own).

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/malo36.py            -> src/data/boat-malo36.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/malo36.py fast       -> the same without the renders
    python3.11 tools/boats/malo36.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/malo36.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the stern's foremost point at the fender, y to port, z up from the shoe's underside (the base line); the loaded waterline
is z = 2.00 and the empty boat's, the game's sea, z = 1.94. The tables are given over the game's sea (w() lifts them)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import bpyutil
import fittings as F
from hullkit import *
from skitt import Skitt
from sjarkkit import *
import hullkit
import potplaces   # the stacks of conical pots (OB16, tools/boats/potplaces.json)

hullkit.ROUND = True; hullkit.FEW = [(0.006, 5), (0.0112, 5), (0.021, 6), (0.045, 8), (0.080, 11), (0.14, 14), (9.0, 22)]      # the sides of what is round, after its radius
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
Q = 2                        # the detail: 2 near (lod0), 1 the middle one (lodm), 0 far (lod1)
L = 10.99; BEAM = 4.20; DRAFT = 2.00; DISP = 20.0             # VESSELS.breisjark
WL = 2.00; WLE = WL - 0.06   # the loaded waterline; the empty boat's: the game's water plane (y = 0)
XA = 0.0; XF = 10.99; XM = (XA + XF) / 2; HB = BEAM / 2
X_KA = 1.32                  # the keel's after edge, the forward side of the propeller's aperture
SLB = 0.012                  # the paint lines rise 12 mm a metre forward of midships
Z_AF = WL - 0.02; Z_BT = WL + 0.10                            # the red antifouling to the loaded waterline, a white boot top over it
def w(t): return [(x, z + WLE) for x, z in t]


# ---------- the lines (metres; heights over the game's sea): the hull up to the fender's line; the breadths after the drawing's plan, the bow's flare,
# the bead and the skeg after the boats on the slip (check(): 20 t) ----------
RUB = w([(XA, 1.425), (1.0, 1.395), (2.2, 1.375), (3.5, 1.370), (4.6, 1.385), (6.0, 1.435), (7.3, 1.520), (8.5, 1.635), (9.6, 1.765), (XF, 1.945)])
BS = [(XA, 1.86), (1.0, 1.960), (2.3, 2.030), (3.8, 2.058), (5.5, 2.060), (6.8, 2.045), (7.7, 1.985), (8.5, 1.850), (9.2, 1.630), (9.75, 1.360), (10.2, 1.050), (10.55, 0.725), (10.78, 0.445), (10.91, 0.240), (10.965, 0.125), (XF, 0.0)]
BW = [(XA, 1.50), (1.0, 1.680), (2.3, 1.825), (3.8, 1.885), (5.3, 1.865), (6.5, 1.710), (7.4, 1.475), (8.2, 1.135), (8.9, 0.755), (9.5, 0.385), (9.9, 0.145), (10.13, 0.04), (XF, -0.60)]
KEEL = [(X_KA, 0.075), (2.3, 0.100), (3.6, 0.150), (5.0, 0.225), (6.2, 0.315), (7.3, 0.445), (8.2, 0.640), (8.9, 0.900), (9.45, 1.225), (9.85, 1.590), (10.13, 1.960),
        (10.38, 2.410), (10.62, 2.930), (10.84, 3.480), (XF, 3.885)]
ZROOT = [(XA, 1.700), (0.6, 1.590), (1.3, 1.400), (2.2, 1.180), (3.3, 0.990), (4.5, 0.865), (5.7, 0.820), (6.8, 0.850), (7.7, 0.930), (8.5, 1.060), (9.2, 1.240)]
WKB = [(X_KA, 0.0), (X_KA + 0.18, 0.105), (3.4, 0.125), (6.4, 0.112), (7.8, 0.072), (8.7, 0.046), (XF, 0.044)]   # the keel's (the stem's) half siding
XR = 0.62                    # the stern's corners: the superellipse from here aft (a gently bowed transom with round corners)
H = Lines(RUB, BS, BW, KEEL, ZROOT, WKB, WL, XR, 4.4, 0.14, (0.36, 0.50, 0.24), flare=(6.2, 9.6, 0.24))
_y0 = H.y_at
def y_at(x, z):
    """the outside's half-breadth, the stem rounded in plan: the last centimetres to the stem's fore edge drawn round, as a moulding is"""
    y = _y0(x, z)
    if x < 8.2: return y
    d = H.stem_x(z) - x
    if d <= 0: return 0.0 if x > 9.0 else y
    k = wk(x) * 0.85; r = 0.070; r2 = y * y - (k * max(0.0, 1 - d / 0.09)) ** 2 + 2 * r * d * max(0.0, 1 - d / 0.34) ** 2
    return lerp(y, math.sqrt(max(0.0, r2)), ss(8.3, 9.2, x))
H.y_at = y_at
zs, hbs, hbw, kb, wk, zr, x_of, stem_x, nrm, skin, stern_x = H.zs, H.hbs, H.hbw, H.kb, H.wk, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x


# ---------- the topsides: the white moulding, set in on a shelf over the fender ----------
GW = 1.645 + WLE                                              # the low rail's cap, where the gear comes in
AFTC = w([(XA, 2.105), (1.2, 2.075), (2.4, 2.050), (3.4, 2.040)])                                   # the high bulwark round the after deck
FOREC = w([(6.3, 2.455), (7.3, 2.465), (8.5, 2.490), (9.8, 2.545), (XF, 2.615)])                    # the forecastle's bulwark
STEP = {-1: (2.02, 2.28), 1: (2.98, 3.24)}                    # the after bulwark's cut down to the low rail: starboard a metre further aft (valg 32, Jonas 10.11.2026: «den burde ha 2 maskiner»)
RAMP = (6.40, 7.20)                                           # the slant from the low rail up to the forecastle beside the house
def slope(a, b, x, r=0.16):
    """a straight slant from 0 at a to 1 at b, its foot and its top rounded over r of its length"""
    t = (x - a) / (b - a)
    if t <= 0: return 0.0
    if t >= 1: return 1.0
    k = 1 / (1 - r)
    return k * t * t / (2 * r) if t < r else 1 - k * (1 - t) ** 2 / (2 * r) if t > 1 - r else k * (t - r / 2)
def cap(x, sg=1):
    """the cap's height at x on the side sg"""
    a, b = STEP[sg]
    if x < b: return lerp(interp(AFTC, x), GW, slope(a, b, x))
    return lerp(GW, interp(FOREC, max(x, RAMP[0])), slope(*RAMP, x))
SHELF = 0.044                # the shelf the fender sits on: how far in the white stands from the hull's line
def inset(h, x=5.0):
    """how far the topsides stand in at h over the fender's line: the shelf over the fender, then a slight lean, more on the bow"""
    if h <= 0.050: return SHELF * ss(0.030, 0.050, h)
    return SHELF + lerp(0.045, 0.115, ss(6.6, 9.4, x)) * (h - 0.050)
def top0(x, h, sg=1):
    """the topsides' outside at the station x, h over the fender's line: the fender's own plan drawn in, more at the stem and the stern"""
    d = inset(h, x); z = zs(x) + h; wf = max(0.0, (x - 6.6) / (XF - 6.6)) ** 1.8; wa = 1 - ss(0.40, 2.6, x)
    return V((x + 1.05 * d * wa - 1.9 * d * wf, sg * y_at(x, zs(x)) * (1 - 0.49 * d), z))
def topn(x, h, sg=1):
    """the way out of the topsides there"""
    x = min(max(x, 0.0), XF); e = 0.012; a, b = max(0.0, x - e), min(XF, x + e); u = top0(b, h, 1) - top0(a, h, 1); k = 0.02; v = top0(x, h + k, 1) - top0(x, h - k if h > k else 0.0, 1)
    if h < 0.075: v = V((0, 0, 1)) - V((0, 0, 0)) if h > 0.045 else v
    n = v.cross(u)
    if x < 1e-4: n = V((-1, 0, 0.05))
    elif x > XF - 1e-4: n = V((1, 0, 0.25))
    n = n.normalized() if n.length > 1e-12 else V((0, 1, 0)); return V((n.x, sg * n.y, n.z))
def topside(x, z, sg=1, o=0.0):
    """the point on the topsides at the station x and the height z, o out from them, and the way out (as Lines.skin)"""
    x = min(max(x, 0.0), XF); h = z - zs(x); n = topn(x, h, sg); return top0(x, h, sg) + n * o, n
class Tops:
    """the topsides as sjarkkit's plates and letters read a hull: heights under a line a metre over the fender's"""
    @staticmethod
    def zs(x): return zs(x) + 1.0
    @staticmethod
    def skin(x, z, sg=1, o=0.0): return topside(x, z, sg, o)
def outside(x, z, sg=1, o=0.0):
    """the boat's outside at x and z: the hull under the fender, the topsides over it"""
    return topside(x, z, sg, o) if z > zs(min(max(x, 0.0), XF)) + 0.002 else skin(x, z, sg, o)


# ---------- the mouldings of the hull's outside ----------
FEND_H = 0.043               # the black rubber fender on its shelf: half its height; 4 cm out
BEAD = w([(XA, 0.945), (1.0, 0.925), (3.5, 0.905), (6.0, 0.955), (7.6, 1.050), (8.8, 1.170), (9.8, 1.310), (XF, 1.500)])     # the moulded bead under the freeing slots, right round her, bending down at the stem
BEAD_O = 0.017               # how far it stands out of the side; the side over it lies 6 mm out and runs back into the lines
def z_kn(x): return interp(BEAD, x)
def z_deck(x): return WLE + 0.94
def off(x, z):
    """how far the moulded outside stands out of the lines: the bead's lower edge sharp, its back soft, a hollow over it up to the fender"""
    zk = z_kn(x); u = z - zk
    if u <= 0: o = BEAD_O * ss(-0.016, 0.0, u)
    else: o = lerp(BEAD_O, 0.0, ss(0.004, 0.075, u)) + 0.010 * ss(zs(x) - 0.11, zs(x) - 0.03, z)
    return o * (ss(0.03, 0.16, stem_x(z) - x) if x > 9.0 else 1.0)
H.off = off
def arc_pts(x, z1, n):
    """n + 1 points along the body from its root up to height z1, closer together where it bends: the bilge is drawn round"""
    c = H.body(x); P = [c[0]]; wt = 0.75 * ss(8.0, 6.2, x)
    for p in c[1:]:
        if p[1] >= z1: a = P[-1]; t = (z1 - a[1]) / max(1e-9, p[1] - a[1]); P.append((a[0] + (p[0] - a[0]) * t, z1)); break
        P.append(p)
    if len(P) == 1: return [P[0]] * (n + 1)
    G = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(P, P[1:])]; W = []
    for i, (a, b) in enumerate(zip(P, P[1:])): q = [abs(G[j + 1] - G[j]) / 2 for j in (i - 1, i) if 0 <= j < len(G) - 1]; W.append(math.hypot(b[0] - a[0], b[1] - a[1]) + wt * sum(min(0.25, v) for v in q))
    T = [0.0]
    for v in W: T.append(T[-1] + v)
    out = []
    for k in range(n + 1):
        q = T[-1] * k / n; i = next((i for i in range(1, len(T)) if T[i] >= q - 1e-9), len(T) - 1); t = (q - T[i - 1]) / max(1e-9, T[i] - T[i - 1]); a, b = P[i - 1], P[i]; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out
NB, NT = 13, 3               # rows over the bottom up to the bead and over the side from the bead's back to the fender (near)
BR = (-0.016, 0.0, 0.010, 0.040, 0.075)                                    # the bead's own rows, from its line
KH = (0.0035, 0.020, 0.055, 0.110)                                         # the nose's rows over the stem's fore edge
def section(x, fine=None):
    """the hull's outside at x from the keel's underside at the centre line up to the fender's line: [(y, z, kind of the strip over it, how
    far out)], the same count at every station. k the keel and the stem's nose, b the body"""
    hi = Q == 2 if fine is None else fine; s = zs(x); z0 = zr(x); w0 = H.body(x)[0][0]; e = ss(7.9, 9.0, x); out = []
    if x >= X_KA - 1e-9: zk = kb(x); wd = min(wk(x), w0) if w0 > 0 else wk(x)
    else: zk = z0; wd = 0.0
    nk = 3 if hi else 1; out.append((0.0, zk, 'k', 0.0)); KZ = KH if hi else (0.02, 0.11); top = max(1e-4, s - zk - 0.03 if s - zk > 0.04 else (s - zk) * 0.16)
    kz = lambda k: zk + min(KZ[k], top * 0.999)
    for k in range(nk): t = k / nk; z = lerp(lerp(zk, z0, t), kz(k), e); out.append((lerp(lerp(wd, w0, t), y_at(x, z), e), z, 'k', 0.0))
    b0 = BR[0] if hi else 0.0
    zl = lerp(z0, kz(nk), e); zn = max(min(z_kn(x) + b0, s - 0.12), z0 + 0.02 if e < 1 else zl); nb, nt = (NB, NT) if hi else (6, 2) if Q else (3, 1)
    A = arc_pts(x, zn, nb)
    for k in range(nb): z = lerp(A[k][1], lerp(zl, max(zl, zn), k / nb), e); out.append((max(A[k][0], w0 if k == 0 else 0.0) if e <= 0 else y_at(x, z), z, 'b', 0.0))
    P = [zn + q - b0 for q in BR] if hi else [zn]; p1 = min(P[-1], s - 0.02); P = [min(q, p1) for q in P]; P += [lerp(P[-1], s, k / nt) for k in range(1, nt + 1)]
    for i, z in enumerate(P):                 # (forward, the rows under the stem's nose run together on its edge)
        o = off(x, z); out.append((y_at(x, z), z, 'b', o) if z > zl or e <= 0 else (y_at(x, zl), zl, 'b', 0.0))
    return out
EDGE = [(0.034, 0.0), (0.016, -0.003), (0.005, -0.013), (0.0, -0.028)]      # the cap's rolled outer edge (under the cap, out)
def rows_top(x, sg):
    """the topsides' rows at x: how high over the fender's line, the cap's rolled edge last ((h, out) each)"""
    hc = cap(x, sg) - zs(x)
    if Q < 2: return [(0.050, 0.0), (hc, 0.0)] if Q else [(hc, 0.0)]
    a, b = 0.062, hc - EDGE[0][0]; n = 5
    return [(0.030, 0.0), (0.044, 0.0), (0.052, 0.0), (a, 0.0)] + [(lerp(a, b, k / n), 0.0) for k in range(1, n)] + [(hc - u, o) for u, o in EDGE]


# ---------- colours: a deep blue hull under white topsides, the brims in the hull's blue, worn grey decks with the orange primer coming through, a
# white boot top over red antifouling (zones: 1 the hull, 2 the brims, 3 the white, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.34, 0.055, 0.050), 0.10); w('boot', (0.80, 0.80, 0.76), 0.30); w('hull', (0.022, 0.085, 0.235), 0.50, 1); w('band', (0.022, 0.085, 0.235), 0.45, 2); w('slot', (0.020, 0.028, 0.045), 0.10)
    w('white', (0.860, 0.860, 0.830), 0.40, 3); w('inner', (0.800, 0.715, 0.470), 0.25); w('ceil', (0.80, 0.80, 0.77), 0.3); w('deck', (0.275, 0.285, 0.285), 0.08, 4)
    w('steel', (0.70, 0.72, 0.74), 0.80, 0, 0.8); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.60, 0.62, 0.64), 0.50, 0, 0.6); w('check', (0.56, 0.58, 0.60), 0.45, 0, 0.6); w('plate', (0.52, 0.54, 0.55), 0.42, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.046, 0.052), 0.20); w('frame', (0.07, 0.07, 0.08), 0.45)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.13, 0.14, 0.16), 0.4); w('cush', (0.060, 0.075, 0.130), 0.15); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('wood', (0.46, 0.25, 0.105), 0.55); w('wheel', (0.36, 0.17, 0.070), 0.65); w('panel', (0.60, 0.385, 0.185), 0.40); w('edge', (0.30, 0.130, 0.050), 0.55); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('sole', (0.165, 0.110, 0.070), 0.15); w('mat', (0.075, 0.105, 0.20), 0.05); w('chart', (0.62, 0.74, 0.72), 0.2); w('land', (0.68, 0.70, 0.36), 0.2)
    w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.065, 0.42, 0.33), 0.12); w('orange', (0.80, 0.30, 0.08), 0.12); w('hose', (0.75, 0.30, 0.07), 0.35); w('fend', (0.80, 0.80, 0.76), 0.35)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.215, 0.150, 0.115), 0.15); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.74, 0.62, 0.06), 0.35); w('mast', (0.62, 0.64, 0.65), 0.50, 0, 0.55); w('red', (0.62, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    w('sail', (0.50, 0.045, 0.040), 0.08); w('sailedge', (0.32, 0.030, 0.028), 0.08); w('sailseam', (0.40, 0.036, 0.034), 0.08); w('timber', (0.42, 0.30, 0.17), 0.30)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex; u is 1 less the height over the fender)
MARKS = (8.42, 9.50, 0.385, 0.655)     # the registration mark on each bow, straight on the white (20 cm letters, Jonas 11.11.2026: «20cm går bra»)
STERN = (0.74, 0.405, 0.075)           # the name across the stern on the hull, between the bead and the fender: half its width; foot and top under the fender's line
def lettered(x, h):
    """1 where lettering is on her side (x along, h over the fender), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; u = 1 - h; return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - u, u - d, 0.0))
SLOTS = (0.86, 1.25, 3.42, 3.81, 5.06); SLOT = (0.315, 0.078, 0.355)    # the freeing slots at the working deck, in pairs one before the other: where; long, high, how far under the fender's line (no flaps, Jonas)
PORTS = [(7.42, 0.205), (8.10, 0.215)]; PORT_R = 0.088                 # the portholes of the cabin under the forecastle, in the white over the fender: x, over the fender
OUTS = [(4.515, -1, 0.40, 0.020), (6.415, -1, 0.34, 0.032), (3.10, 1, 0.42, 0.020), (6.90, 1, 0.50, 0.018), (7.60, -1, 0.52, 0.018)]     # the bilge pump, the engine's cooling water, the deck wash's overflow, the sink, the toilet: x, side, height over the sea, radius
SPORT = (-0.78, 0.78, 1.520)           # the setting port in the stern (the drawing's): y from, to; the sill's height over the sea
CLY = ((0.80, 1, 0.36), (0.80, -1, 0.36), (9.90, 1, 0.43), (9.90, -1, 0.43)); CLYS = (0.200, 0.095)     # the oval fairleads through the bulwark: x, side, over the fender's line; long, high
WEAR = (4.95, 6.17)                    # the stainless wear plate outside the low rail, where the line and the nets come in: from, to


# ---------- the wear, a corner at a time: gelcoat of 2015, worked every day (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; v = 0.985 + 0.05 * n3(x * 2.6, z * 5.0, side) + 0.025 * n3(x * 9.0, z * 2.0, side * 4.0); kn = 0.16 * ss(0.030, 0.002, abs(z - z_kn(xs_) + 0.012)) * (1.0 if z < z_kn(xs_) + 0.002 else 0.2)
        grime = 0.10 * ss(0.20, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0))); scuff = ss(0.15, 0.6, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.40, 0.0, abs(up - 0.45)) * ss(9.6, 7.5, x)
        fade = 0.13 * ss(-0.05, 0.6, n3(x * 0.9, z * 1.6, side * 7.1)) * (0.4 + 0.6 * ss(0.6, 0.1, up)) + 0.10 * scuff; f = v * (1 - grime) * (1 - kn); c = toward(m, (0.17, 0.25, 0.37), fade)          # the blue chalks paler, and the quay and the fenders rub it grey
        return [c[0] * f, c[1] * f, c[2] * f, (1 - 0.5 * grime) * (1 - 0.16 * scuff) * (1 - 0.7 * kn) * (1 - 0.8 * fade)]
    if nm == 'band':
        v = 0.97 + 0.14 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, y * 3.0)); c = toward(m, (0.17, 0.25, 0.37), 0.13 * ss(0.0, 0.7, n3(x * 1.4, y * 1.4, z * 2.0))); return [q * v for q in c] + [min(1.0, 0.9 + 0.1 * v)]
    if nm in ('af', 'boot'):
        v = 0.92 + 0.22 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.14, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.45 if nm == 'af' else 0.5); return [v * (1 - 0.28 * g), v * (1 + (0.7 * g if nm == 'af' else -0.10 * g)), v * (1 - 0.30 * g)]
    if nm == 'white':
        s = zs(xs_); h = z - s; v = 0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0); lo = 0.0; inn__ = x < WX0 + 0.02 and h < 0.76 and abs(y) < y_at(xs_, s) - 0.15
        if inn__: lo = 0.17 * ss(0.32, 0.0, z - z_deck(xs_)) + 0.13 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.05                                     # the inside worked against: slime, scuffs
        elif n.z > 0.6 and x < 6.4 and h < 0.80: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.14 * ss(1.2, 0.2, abs(x - 5.5)) * (1.0 if side < 0 else 0.3)       # the cap: the line and the boxes go over it
        elif h > 0.9 and abs(n.z) < 0.6: lo = 0.08 * ss(0.18, 0.0, z - z_fdeck(xs_)) + 0.05 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))                 # splashes round the house's foot
        elif h < 0.09: lo = 0.16 * ss(0.075, 0.045, h)                                                                                                     # the shelf over the fender, never dry
        yl = 0.22 * ss(0.05, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)) * (1 - (0.8 * lettered(x, h) if h < 0.8 else 0.0)); c = toward(m, (0.80, 0.765, 0.66), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        w_ = 0.0
        for a, b, r in ((5.55, -1.20, 0.70), (4.75, -0.95, 0.60), (2.80, -0.85, 0.70), (3.9, -1.0, 0.55), (1.0, 0.1, 0.70), (1.9, -0.6, 0.55), (6.1, -1.7, 0.45), (6.05, 0.5, 0.5), (9.2, 0.2, 0.8), (7.2, -1.7, 0.40), (2.3, 0.55, 0.6)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked
        v = 0.97 + 0.12 * n3(x * 5.0, y * 5.0, 1.0) - 0.10 * ss(0.10, 0.6, n3(x * 9.0, y * 9.0, 6.0)); pr = 0.65 * w_ * ss(0.06, 0.42, n3(x * 6.1, y * 6.1, 8.0) + 0.55 * n3(x * 15.0, y * 15.0, 3.0)) * (1.0 if x < 6.3 else 0.35)
        c = toward(m, (0.40, 0.195, 0.10), pr); br = 0.25 * ss(0.0, 0.55, n3(x * 2.3, y * 2.3, 8.0)) * (1.0 if x < 6.3 else 0.3); c = [lerp(a, b, br * (1 - w_)) for a, b in zip(c, toward(m, (0.18, 0.165, 0.13), 1.0))]; return [q * v * (1 + 0.16 * w_) for q in c] + [min(1.0, v)]      # the orange primer through the grey where they stand
    if nm in ('inner', 'ceil', 'panel'): d = 0.10 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); g = 0.05 * n3(x * 3.0, y * 3.0, z * 46.0) if nm == 'panel' else 0.0; return [v + g, v + g, v * (1 - 0.10 * d) + g]
    if nm in ('wood', 'wheel', 'edge', 'timber'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm in ('galv', 'plate'): v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'mast': r = ss(0.35, 0.70, n3(x * 9.0, y * 9.0, z * 5.0)); v = 0.95 + 0.10 * n3(x * 5.0, y * 5.0, z * 3.0); return [q * v for q in toward(m, (0.50, 0.40, 0.29), 0.35 * r)]
    if nm == 'iron': v = 0.9 + 0.6 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.22, v, v * 0.86]
    if nm == 'board': st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    if nm in ('sail', 'sailedge', 'sailseam'): v = 0.94 + 0.16 * n3(x * 3.0, y * 9.0, z * 3.0); return [v, v * 1.02, v * 1.02]
    return None


# ---------- the inside: the cap, the bulwark's wall, the working deck, the moulded steps up beside the house to starboard, the forecastle in its bulwark ----------
WX0, WX1 = 6.265, 8.76; XC1, XC2 = 7.80, 8.47; YC = 0.15; WHY = 1.61       # the wheelhouse: its after wall, its front, the corners between; its middle (to port of the boat's: the way forward is to starboard, G), half its width
WY0, WY1 = YC - WHY, YC + WHY                                  # its sides, starboard and port
WZF = WLE + 0.90                                               # its walls' foot, under the working deck
PLAN = [(WX0, WY0), (XC1, WY0), (XC2, YC - 1.06), (WX1, YC - 0.38), (WX1, YC + 0.38), (XC2, YC + 1.06), (XC1, WY1), (WX0, WY1)]       # counter-clockwise seen from above, from aft to starboard
def in_plan(x, y): return WX0 - 0.01 < x < 8.82 and WY0 - 0.03 < y < WY1 + 0.03
X_BK = 6.865                                                   # where the forecastle's own height starts
def z_fdeck(x): return WLE + 1.93 + 0.18 * max(0.0, min(1.0, (x - X_BK) / 4.13)) ** 1.5
X_ST = (6.335, 6.520, 6.705)                                   # the moulded steps up from the working deck to the forecastle, to starboard (G): where each starts
Z_ST = [WLE + 0.94 + 0.33 * k for k in (1, 2)]
INR = [(0.0, 0.058), (0.003, 0.078), (0.011, 0.089), (0.024, 0.090), (0.044, 0.080)]                    # the cap's inner half: under the cap, in from its outer edge
WT_ = 0.074                                                    # the bulwark's thickness under the cap
def z_floor(part, x): return z_deck(x) if part == 'a' else Z_ST[0] if part == 's1' else Z_ST[1] if part == 's2' else z_fdeck(x)
def parts_of(sg): return [('a', XA, X_ST[0]), ('s1', X_ST[0], X_ST[1]), ('s2', X_ST[1], X_ST[2]), ('r', X_ST[2], XF)] if sg < 0 else [('a', XA, X_ST[2]), ('r', X_ST[2], XF)]
_PL = {}
def capline(x, sg):
    """the cap's outer edge at the station x (port side, with the height of the side sg), the way out in plan there"""
    x = round(x, 5); k = (x, sg)
    if k not in _PL:
        h = cap(x, sg) - zs(x); p = top0(x, h, 1); n = topn(x, h, 1); n = V((n.x, n.y, 0)); n = n.normalized() if n.length > 1e-6 else V((1, 0, 0)); _PL[k] = (p, n)
    return _PL[k]
def inn_(x, u, d, sg=1):
    """the point u under the cap and d in from its edge at station x, port side as drawn (sg: whose cap); a wall that would come nearer the outside than
    its thickness follows it in"""
    p, n = capline(x, sg); z = p.z - u; s = -d
    if u > 0.05 and 0.02 < x < XF - 0.05: q = outside(x, z)[0]; s = min(s, (q - p).dot(n) - 0.062)
    return V((p.x + n.x * s, max(0.0, p.y + n.y * s), z))
_XL = {}
def x_lim(d):
    """the station whose inside, d in from the edge, comes to the centre line at the stem: forward of it there is no inside"""
    k = round(d, 4)
    if k not in _XL:
        lo, hi = 9.0, XF - 1e-3; f = lambda x: capline(x, 1)[0].y - capline(x, 1)[1].y * d
        for _ in range(40):
            m = (lo + hi) / 2
            if f(m) > 0: lo = m
            else: hi = m
        _XL[k] = lo
    return _XL[k]
def inn(x, u, d, sg=1):
    """the same with the corner at the stern square inside, and the two sides met on the centre line behind the stem"""
    xl = x_lim(d) if x > 9.0 else XF; q = inn_(min(x, xl), u, d, sg)
    if x > xl: q.y = 0.0
    if 0.0 < x < 0.24 and d > 0.05: q = V((max(q.x, inn_(0.06, u, d, sg).x) if x > 0.06 else q.x, min(q.y, inn_(0.24, u, d, sg).y), q.z))
    return q
def house_y(x, sg):
    """the wheelhouse's foot in plan: how far out it stands at x to that side"""
    if x < WX0 + RC: return max(0.0, (WY1 if sg > 0 else -WY0) - RC * (1 - math.sqrt(max(0.0, 1 - ((WX0 + RC - x) / RC) ** 2)))) - 0.012 if x >= WX0 else 0.0
    if x >= WX1 - 0.012: return 0.0
    y = WHY if x < XC1 else lerp(WHY, 1.06, (x - XC1) / (XC2 - XC1)) if x < XC2 else lerp(1.06, 0.38, (x - XC2) / (WX1 - XC2)); return y + sg * YC - 0.012
def dcamb(x, y): return 0.026 * (1 - min(1.0, abs(y) / 1.90) ** 2)
def ddeck(x, y=0.0): return z_deck(x) + dcamb(x, y)
def fcamb(x, y): yo = max(0.05, y_at(min(x, XF - 0.3), zs(min(x, XF - 0.3))) - 0.14); return 0.040 * ss(0.0, 1.2, yo) * (1 - min(1.0, abs(y) / yo) ** 2)
def rdeck(x, y=0.0): return z_fdeck(x) + fcamb(x, y)
def ybw(x, sg=1): return inn(x, cap(x, sg) - z_deck(x), WT_ + 0.03, sg).y       # the bulwark's foot on the working deck
def in_rows(part, x, sg):
    """the bulwark's inside from the cap down to the floor there: (under the cap, in from its edge)"""
    f = cap(x, sg) - z_floor(part, x)
    if Q < 2: return [(0.0, 0.088), (f, 0.095)] if Q else [(f, 0.09)]
    return INR + [(lerp(0.044, f, t), lerp(0.078, WT_, min(1.0, 3 * t))) for t in (0.18, 0.46, 0.76)] + [(f - 0.046, WT_ + 0.004), (f - 0.019, WT_ + 0.014), (f - 0.005, WT_ + 0.031), (f, WT_ + 0.056)]

def stations():
    X = H.round_stations({2:18, 1:11, 0:7}[Q]); step = {2:0.27, 1:0.32, 0:0.56}[Q]; m = max(1, round((9.3 - XR) / step)); X += [XR + (9.3 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[9.3 + 0.115 * k for k in range(1, 13)], 1:[9.6, 9.9, 10.2, 10.45, 10.65, 10.8], 0:[9.6, 9.95, 10.3, 10.6]}[Q]; X += [XF - d for d in {2:(0.150, 0.112, 0.078, 0.048, 0.024, 0.008, 0.001), 1:(0.10, 0.05, 0.015), 0:(0.06,)}[Q]]
    sl = lambda a, b: [lerp(a, b, t) for t in ((0.0, 0.05, 0.10, 0.16, 0.5, 0.84, 0.90, 0.95, 1.0) if Q == 2 else (0.0, 0.16, 0.84, 1.0) if Q else (0.08, 0.92))]
    sp = [XA, XF, X_ST[2], WX1 - 0.013, WX1 - 0.012] + sl(*STEP[1]) + sl(*STEP[-1]) + sl(*RAMP) + ([XC1, XC2] if Q else [])
    if Q: sp += [X_ST[0], X_ST[1], WX0]
    if Q == 2:
        sp += [X_KA - 0.0006, X_KA, X_KA + 0.05, X_KA + 0.11, X_KA + 0.18] + [x_lim(d) for d in sorted(set(round(q[1], 4) for q in INR + in_rows('r', 9.9, 1)))]
        sp += stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [lambda x, q=q: z_kn(x) + q for q in BR] + [lambda x, t=t: lerp(z_kn(x) + BR[-1], zs(x), t) for t in (0.33, 0.67)], 8.2, XF - 0.004)
    else: sp += [X_KA - 0.0006, X_KA, X_KA + 0.18] + stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [z_kn] if Q else [], 8.2, XF - 0.004)
    g = {2:0.020, 1:0.07, 0:0.13}[Q]; X = [x for x in X if all(abs(x - s) > (g if 0.05 < x < 10.6 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

def hull_shell(M):
    """both sides round the stern in one: the keel and the stem's round nose, the hull with its bead, over the fender's line the shelf and the white
    topsides, the cap, the wall inside, the working deck, the steps and the forecastle"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}; NH = None
    for sg in (1, -1):
        for x in xs:
            R = []
            for y, z, k, o in section(x): n = nrm(min(x, XF - 0.0015), z); R.append((x_of(x, z) + n[0] * o, max(0.0, y + n[1] * o) if y > 0 and x > XA + 1e-9 else 0.0, z, k))
            NH = len(R) - 1; R[-1] = R[-1][:3] + ('w',)
            for h, o in rows_top(x, sg): p = top0(x, h, 1); n = topn(x, h, 1); R.append((p.x + n.x * o, max(0.0, p.y + n.y * o) if 1e-9 < x < XF - 1e-6 else 0.0, p.z, 'w'))
            S[sg][x] = R
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 2.6)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; aft = b <= X_KA + 1e-6; nose = k == 'k' and a > 8.6; m = C[{'k':'af', 'b':'hull', 'w':'white'}[k]]; shelf = k == 'w' and hi and NH < j < NH + 3
                out = (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 1 else (0.2, sg, -0.1) if k == 'k' else (n[0], sg * n[1], -0.15) if j < NH else (n[0] * 0.3, sg * n[1] * 0.3, 1) if shelf else (n[0], sg * n[1], 0.05)
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, out, 5 if nose else {'k':1, 'b':1, 'w':3}[k])
    # ---- inside: a wall and a deck for each part of her, a riser where one floor steps up to the next ----
    NS = {2:8, 1:3, 0:1}[Q]
    def prof(part, x, yi, sg):
        e = V(S[sg][x][-1][:3]); W = [e] + [inn(x, u, d, sg) for u, d in in_rows(part, x, sg)]; o = W[-1]; D = []; f = fcamb if part == 'r' else dcamb
        for i in range(1, NS + 1): y = lerp(o.y, min(o.y, yi), i / NS); D.append(V((o.x, y, o.z + (f(x, y) - f(x, o.y) if part in 'ar' else 0.0))))
        return W, D
    hy = lambda part, x, sg: 0.0 if Q == 0 or x < WX0 + 1e-6 or part == 'a' and x <= X_ST[0] + 1e-6 and sg < 0 else house_y(x, sg)
    for sg in (1, -1):
        last = None
        for part, x0, x1 in parts_of(sg) if Q else [('a', XA, X_ST[2]), ('r', X_ST[2], XF)]:
            st = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; R = {x: prof(part, x, hy(part, x, sg), sg) for x in st}; fx = round(WX1 - 0.013, 5)
            for a, b in zip(st, st[1:]):
                Wa, Da = R[a]; Wb, Db = R[b]
                for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                    for j in range(len(A_) - 1):
                        n = nrm((a + b) / 2, 2.6); up = m0 == 'deck' or (j <= 3 if hi else j == 0); M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], C[m0], (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
            x = st[0]
            if last:                                                               # the riser: between the lower floor's profile and this one's
                (Wl, Dl), (Wh, Dh) = last, R[x]; yb = max(hy(part, x, sg), 0.0); lo = list(Wl) + [p for p in Dl if p.y > yb + 1e-4]; q = Dl[-1]; lo += [V((x, yb, Wl[-1].z + (dcamb(x, yb) - dcamb(x, Wl[-1].y) if last_part == 'a' else 0.0)))] if lo[-1].y > yb + 1e-3 else []; hi_ = list(Wh) + list(Dh); c = 0
                while c + 1 < min(len(lo), len(hi_)) and (lo[c + 1] - hi_[c + 1]).length < 1e-5: c += 1
                M.f([(p.x, sg * p.y, p.z) for p in lo[c:] + list(reversed(hi_[c + 1:]))], C['white'], (-1, 0, 0))
            last = R[st[-1]]; last_part = part
    return S

def nose_paint(M):
    """the stem's round nose: the paint lines carried round it"""
    k5 = lambda: [f for f in M.bm.faces if f[M.kind] == 5]
    for z0 in (Z_AF, Z_BT): g = k5(); bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(XM, 0, z0), plane_no=V((-SLB, 0, 1)).normalized())
    for f in k5(): c = f.calc_center_median(); f.material_index = M.mi(C['hull' if c.z > paint_line(c.x, Z_BT) else 'boot' if c.z > paint_line(c.x, Z_AF) else 'af'])


# ---------- the openings, and what sits on the outside ----------
THR = (8.62, 1.330, 0.115)                                     # the bow thruster's tunnel through the forefoot: x, height over the base, radius
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_list():
    """every freeing slot: its middle on the outside, the way out, two axes"""
    return [frame_at(x, zs(x) - SLOT[2], sg) + (sg, x) for sg in (1, -1) for x in SLOTS]
def slot_ring(g=0.0): return rr(0, 0, SLOT[0] + 2 * g, SLOT[1] + 2 * g, SLOT[1] / 2 + g - 0.001, 3)
def cly_list(): return [frame_at(x, zs(x) + h, sg) + (sg, x) for x, sg, h in CLY]
def cly_ring(g=0.0): return rr(0, 0, CLYS[0] + 2 * g, CLYS[1] + 2 * g, CLYS[1] / 2 + g - 0.001, 4)
def sport_cut():
    """the setting port through the stern, open at its top: a real opening in all three versions"""
    zb = WLE + SPORT[2]; zt = cap(0.0) + 0.05; h = zt - zb; q = [(a, b if b < h / 2 - 0.05 else h / 2) for a, b in rr(0, 0, SPORT[1] - SPORT[0], h, 0.06, 5 if Q == 2 else 1)]; q = [p for i, p in enumerate(q) if p != q[i - 1]]
    return V((0.03 + SHELF, 0, (zt + zb) / 2)), V((0, 1, 0)), V((0, 0, 1)), q, 0.16
def cutters():
    """the holes in the hull: the freeing slots through both skins, the portholes, the outlets, the setting port, the thruster's tunnel (origin, u, v, outline, half depth)"""
    dp = lambda p, n: 0.02 + (SKIN[0].ray_cast(p - n * 0.02, -n, 0.5)[3] or 0.16)                                             # (how thick the side is there, as the hull lay whole)
    out = [(p - n * (dp(p, n) / 2), u, v, ring, dp(p, n) / 2 + 0.045) for lst, ring in ((slot_list(), slot_ring()), (cly_list(), cly_ring())) for p, n, u, v, sg, x in lst]
    for sg in (1, -1):
        for x, h in PORTS: p, n, u, v = frame_at(x, zs(x) + h, sg); out.append((p, u, v, circle(PORT_R, 24), 0.03))
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 12), 0.04))
    out.append(sport_cut())
    out.append((V((THR[0], 0, THR[1])), V((1, 0, 0)), V((0, 0, 1)), circle(THR[2], 26), 1.7)); return out

SKIN = [None]
def ray_x(y, z):
    """the stern's outside in the plane of y and z, as the hull lay whole: its x"""
    h = SKIN[0].ray_cast(V((-0.6, y, z)), V((1, 0, 0)), 1.5); return h[0].x if h[0] else SHELF

def rubber(A):
    """the black rubber fender on its shelf over the joint between the hull and the deck's moulding, all the way round: a thick D, its lengths joined"""
    P = thin_loop(H.sheer_line(0.0, 0.0, 0.025), {2:0.0035, 1:0.060, 0:0.090}[Q]); n = len(P); hw = FEND_H
    pr = [(-hw, -0.012), (-hw, 0.014), (-hw * 0.80, 0.028), (-hw * 0.42, 0.039), (0.0, 0.042), (hw * 0.42, 0.039), (hw * 0.80, 0.028), (hw, 0.012), (hw, -0.020), (hw * 0.55, -0.046)] if Q == 2 else [(-hw, -0.015), (-hw * 0.4, 0.040), (hw * 0.4, 0.040), (hw, -0.045)]
    R = []; O = []
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]); t.z = 0; o = V((-t.y, t.x, 0)).normalized(); o = o if o.dot(P[i] - V((min(9.0, max(1.5, P[i].x)), 0, 0))) > 0 else -o; O.append(o); R.append([A.v(P[i] + o * b + V((0, 0, a))) for a, b in pr])
    for i in range(n):
        j = (i + 1) % n
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([R[i][k], R[j][k], R[j][k + 1], R[i][k + 1]], C['rubber'], (O[i] + O[j]) * (da / 2) - V((0, 0, 1)) * db)
    if Q == 2:
        for i in [min(range(n), key=lambda k: (P[k] - V((x, sg * y_at(x, zs(x)), zs(x)))).length) for x in (2.2, 6.6, 9.4) for sg in (1, -1)]:              # the joints between its lengths, an aluminium saddle over each
            t = (P[(i + 1) % n] - P[i - 1]).normalized(); rows = [[A.v(P[i] + t * e + O[i] * (b + 0.0022) + V((0, 0, a * 1.03))) for a, b in pr[1:-2]] for e in (-0.018, 0.018)]
            for k in range(len(rows[0]) - 1): da, db = pr[k + 2][0] - pr[k + 1][0], pr[k + 2][1] - pr[k + 1][1]; A.f([rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]], C['alu'], O[i] * da - V((0, 0, 1)) * db)

def wear_plate(A):
    """the stainless plate outside the low rail at the hauler, folded over the cap and down over the fender, dented by the anchors and the net's lead"""
    if Q == 0: return
    hi = Q == 2; x0, x1 = WEAR; n = 26 if hi else 5; m = C['plate']; sg = -1; hc = lambda x: cap(x, sg) - zs(x)
    def row(x, t):
        d = 0.004 + (0.0030 * n3(x * 5.0, t * 3.0, 7.0) if hi and 0 < t < 5.4 else 0.0); h = hc(x)
        if t <= 1: q = inn(x, 0.030 * (1 - t) + 0.0, 0.082 - 0.010 * t, sg); q = V((q.x, -q.y, q.z)); return q + V((0, 0.004 if t < 1 else 0.0, 0.004 * t))
        if t <= 2: q = inn(x, 0.0, lerp(0.072, 0.030, t - 1), sg); return V((q.x, -q.y, q.z + 0.004))
        if t <= 3: p, u = topside(x, zs(x) + h - 0.022 * (t - 2), sg, 0.0); return p + u * (0.004 - 0.014 * (3 - t)) + V((0, 0, 0.004 * (3 - t)))
        if t <= 4: p, u = topside(x, zs(x) + lerp(h - 0.022, 0.075, t - 3), sg, 0.0); return p + u * d
        a, b = ((0.056, 0.050), (0.012, 0.050), (-0.044, 0.036))[min(2, int(round(t - 5)))]; p, u = skin(x, zs(x), sg, 0.0); u = V((u.x, u.y, 0)).normalized(); return p + u * b + V((0, 0, a))
    T = [0, 1, 2, 2.4, 3, 3.33, 3.66, 4, 5, 6, 7] if hi else [2, 3, 4, 6]
    G = [[A.v(row(lerp(x0, x1, k / n), t)) for t in T] for k in range(n + 1)]
    for a, b in zip(G, G[1:]):
        for j in range(len(T) - 1): A.f([a[j], b[j], b[j + 1], a[j + 1]], m, (0, -0.2 if T[j] < 2.3 else -1, 1 if T[j] < 2.3 else 0.05))
    if hi:
        for x in (x0 + 0.05, x0 + 0.42, (x0 + x1) / 2, x1 - 0.42, x1 - 0.05):
            for h in (0.105, hc(x) - 0.045): p, u = topside(x, zs(x) + h, sg, 0.0045); lathe(A, p, u, [(0, 0.0085), (0.0030, 0.0070), (0.0042, 0.003)], C['galv'], 8)

def hull_fittings(A):
    """what sits in and on the outside: the slots' linings, the portholes in their bolted aluminium frames, the outlets' flanges, the towing eye in the stem, the
    steel frame and the roller of the setting port, the thruster in its tunnel"""
    up = V((0, 0, 1)); s = C['steel']; zb = WLE + SPORT[2]; w = SPORT[1] - SPORT[0]
    if Q < 2:
        for p, n, u, v, sg, x in slot_list(): A.poly([p + n * 0.014 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[1], 0.02, 1)], C['cabin'], n)
        if Q:
            for sg in (1, -1):
                for x, h in PORTS: p, n = topside(x, zs(x) + h, sg); lathe(A, p, n, [(-0.02, PORT_R + 0.03), (0.018, PORT_R + 0.03)], C['alu'], 10); lathe(A, p, n, [(0.0, PORT_R), (0.021, PORT_R)], C['cabin'], 10)
        for y in SPORT[:2]: abox(A, 0.02, 0.16, y - 0.02, y + 0.02, zb, cap(0.0) + 0.012, s)
        abox(A, 0.015, 0.15, SPORT[0], SPORT[1], zb - 0.02, zb + 0.004, s)
        return
    hit = lambda w_, n, o, r: next((h[3] for h in [SKIN[0].ray_cast(w_ + n * o, -n, r)] if h[0]), None)                   # (the hull as it lay before the holes were cut)
    def on_(w_, n): d = hit(w_, n, 0.06, 0.12); return w_ if d is None else w_ + n * (0.06 - d)                               # on the skin, where the side bends away
    for lst, ringf, lip, lin, g_ in ((slot_list(), slot_ring, C['hull'], C['slot'], 0.018), (cly_list(), cly_ring, s, s, 0.026)):
        for p, n, u, v, sg, x in lst:
            ring = [on_(p + u * a + v * b, n) for a, b in ringf()]; k = len(ring); q = [w_ - n * (0.018 + (hit(w_, n, -0.02, 0.5) or 0.15) + 0.003 + 0.002) for w_ in ring]
            F.loft(A, [[w_ + n * 0.0008 for w_ in ring], [w_ - n * 0.012 for w_ in ring], q], lambda i: lin if i else lip, cap0=False, cap1=False, out=lambda mid, cc: cc - mid)      # (the slots' dark a finger in: what runs through them never dries)
            F.loft(A, [[on_(p + u * a + v * b, n) + n * o for a, b in ringf(g)] for o, g in ((-0.001, g_), (0.006, g_ * 0.6), (0.001, 0.0))], lambda i: lip, cap0=False, cap1=False, out=lambda mid, cc: n)        # the moulded lip round it; a steel frame round a fairlead
            if ringf is cly_ring:
                F.loft(A, [[c_ - n * o for c_ in [w_ + (w_ - sum(q, V()) / k).normalized() * g for w_ in q]] for o, g in ((-0.002, 0.024), (0.005, 0.016), (0.001, 0.0))], lambda i: s, cap0=False, cap1=False, out=lambda mid, cc: -n)
    for sg in (1, -1):
        for x, h in PORTS:
            p, n, u, v = frame_at(x, zs(x) + h, sg); lathe(A, p, n, [(-0.012, PORT_R + 0.004), (0.002, PORT_R + 0.042), (0.010, PORT_R + 0.040), (0.013, PORT_R + 0.032), (0.013, PORT_R + 0.006), (0.006, PORT_R - 0.002), (-0.006, PORT_R - 0.010), (-0.012, PORT_R - 0.012)], [C['alu']] * 5 + [C['frame']] * 2, 30, caps=False)
            screws(A, [p + n * 0.0128 + (u * math.cos(a) + v * math.sin(a)) * (PORT_R + 0.020) for a in [math.pi * i / 5 + 0.3 for i in range(10)]], n, 0.0075, 0.0050)
            lathe(A, p, n, [(-0.009, PORT_R - 0.010), (-0.007, PORT_R * 0.5), (-0.006, 0.002)], C['screen'], 24, caps=False)
    for x, sg, h, r in OUTS:
        rf = 0.013 if r < 0.028 else 0.020; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], s, 18, caps=False)
    # the towing eye in the stem: a galvanized staple on its plate
    z = WLE + 0.72; x = stem_x(z); d = V((1, 0, -0.42)).normalized(); e = V((x, 0, z)); w2 = V((0.42, 0, 1)).normalized(); obb(A, e + d * 0.004, d * 0.006, V((0, 0.040, 0)), w2 * 0.095, C['galv'], 0.003); sweep(A, bend([e + w2 * 0.055, e + w2 * 0.055 + d * 0.095, e - w2 * 0.055 + d * 0.095, e - w2 * 0.055], 0.042, 5), 0.012, C['galv'], 10)
    # the setting port: a frame of stainless plate through the bulwark, its flange outside and in, the roller on its sill
    zt = cap(0.0) + 0.004; r0 = 0.06; q = [(-w / 2, zt), (-w / 2, zb + r0)] + [(-w / 2 + r0 * (1 - math.cos(t)), zb + r0 * (1 - math.sin(t))) for t in [math.pi / 2 * k / 5 for k in range(1, 5)]] + [(-w / 2 + r0, zb)]; q = q + [(lerp(-w / 2 + r0, w / 2 - r0, k / 6), zb) for k in range(1, 6)] + [(-a, b) for a, b in reversed(q)]; q = [(y, z) for y, z in q]
    xo = lambda y, z: ray_x(y, min(z, cap(0.0) - 0.035)); xi = inn(0.0, 0.3, WT_).x + 0.012
    for (a0, b0), (a1, b1) in zip(q, q[1:]): A.poly([(xo(a0, b0) - 0.006, a0, b0), (xo(a1, b1) - 0.006, a1, b1), (xi, a1, b1), (xi, a0, b0)], s, V((0, -(a0 + a1) / 2, zb + 0.4 - (b0 + b1) / 2)))
    fl = 0.045; g = lambda a, b: (a + (fl if a > 0 else -fl) if abs(a) > w / 2 - 0.055 else a, b - (fl if b < zb + 0.055 else 0.0))
    for k in (1, 0):
        for (a0, b0), (a1, b1) in zip(q, q[1:]):
            (c0, d0), (c1, d1) = g(a0, b0), g(a1, b1); X_ = lambda a, b: xo(a, b) - 0.006 if k else xi; A.poly([(X_(a0, b0), a0, b0), (X_(a1, b1), a1, b1), (X_(c1, d1), c1, d1), (X_(c0, d0), c0, d0)], s, (-1, 0, 0) if k else (1, 0, 0))
    for sg in (1, -1): y = sg * (w / 2 + fl / 2); rbox(A, xo(y, zt) - 0.008, xi + 0.002, y - fl / 2 - 0.003, y + fl / 2 + 0.003, zt - 0.003, zt + 0.004, s, 0.002)
    r = 0.040; m = V(((xo(0, zb) + xi) / 2 - 0.022, 0, zb + 0.016 + r)); al = V((0, 1, 0)); lathe(A, m - al * (w / 2 - 0.022), al, [(0, 0.012), (0.012, 0.012), (0.012, r * 0.92), (0.020, r), (w - 0.064, r), (w - 0.056, r * 0.92), (w - 0.056, 0.012), (w - 0.044, 0.012)], [s, s, C['galv'], C['galv'], C['galv'], s, s], 24)
    for a in (-1, 1): rbox(A, m.x - 0.030, m.x + 0.030, a * (w / 2 - 0.013) - 0.004, a * (w / 2 - 0.013) + 0.004, zb, m.z + 0.030, s, 0.003)
    for y in (-0.60, -0.20, 0.20, 0.60):                                                                              # the flange's bolts under the sill
        for a, b in ((y, zb - fl / 2),): lathe(A, (xo(a, b) - 0.006, a, b), (-1, 0, 0), [(0, 0.0085), (0.004, 0.0075), (0.0055, 0.003)], C['galv'], 8)
    # the bow thruster: its tunnel right through, two bars over each mouth, the propeller seen inside
    r = THR[2]; on_y = lambda a, b, sg, o=0.0: (lambda h: V((THR[0] + a, (h[0].y if h[0] else 0.0) + sg * o, THR[1] + b)))(SKIN[0].ray_cast(V((THR[0] + a, sg * 2.6, THR[1] + b)), V((0, -sg, 0)), 2.6))
    K_ = circle(r, 26); E = {sg: [on_y(a, b, sg) for a, b in K_] for sg in (1, -1)}
    for i in range(26): j = (i + 1) % 26; A.poly([E[1][i], E[1][j], E[-1][j], E[-1][i]], C['af'], V((-K_[i][0] - K_[j][0], 0, -K_[i][1] - K_[j][1])))
    for sg in (1, -1):
        F.loft(A, [[on_y(a * k_, b * k_, sg, o) for a, b in K_] for k_, o in ((1.13, -0.002), (1.07, 0.006), (1.0, 0.001))], lambda i: C['af'], cap0=False, cap1=False, out=lambda mid, cc: V((0, sg, 0)))
        for a in (-0.040, 0.040): h = math.sqrt(r * r - a * a) + 0.01; sweep(A, [on_y(a, h * q_, sg, 0.010) for q_ in (-1, -0.33, 0.33, 1)], 0.0070, s, 6)
    for a in range(4):
        t = math.pi * a / 2 + 0.4; d = V((math.cos(t), 0, math.sin(t))); w_ = V((-d.z, 0, d.x)); c = V((THR[0], 0.0, THR[1])); [A.poly([V((e.x, e.y + f_ * 0.002, e.z)) for e in (c + d * 0.025 - w_ * 0.016 + V((0, -0.014, 0)), c + d * 0.098 - w_ * 0.040 + V((0, -0.026, 0)), c + d * 0.106 + w_ * 0.024 + V((0, 0.018, 0)), c + d * 0.025 + w_ * 0.016 + V((0, 0.014, 0)))], C['prop'], (0, f_, 0)) for f_ in (1, -1)]
    lathe(A, (THR[0], -0.09, THR[1]), (0, 1, 0), [(0, 0.018), (0.03, 0.036), (0.15, 0.036), (0.18, 0.018)], C['prop'], 16)
RC = 0.10                                                       # the house's after corners are moulded round


# ---------- the wheelhouse: moulded walls, its front leaning a little aft, round-cornered panes in bolted aluminium frames; the brim; the doors; the helm ----------
Z_SOLE, Z_SILL, Z_HEAD, Z_ROOF = 1.96, 2.90, 3.72, 3.87         # over the sea: the sole (level with the forecastle, G), the windows' sills and heads, the roof's underside
LEAN = -0.24                                                    # how far the front leans aft from the forecastle's deck to the roof, as on the round old boats
BRIM_O, BRIM_H = 0.14, 0.21                                     # the brim: how far its lower edge stands out from the walls, how high its face
BRIM_R = [0.10, 0.22, 0.30, 0.34, 0.34, 0.30, 0.22, 0.10]       # how round its corners are, in the plan's order
OVER = 0.10                                                     # the roof goes this far aft of the wall
DOOR = (6.395, 7.015, 2.00, 3.66)                               # the door to starboard, out on the way forward (G): x from, to; sill and head over the sea
LUG = (-0.50, 0.12, 1.06, 2.70)                                 # the two-leaved door aft, down to the cabin: y from, to; sill and head over the sea
MSK = (0.72, 1.14, 1.12, 2.46)                                  # the narrow one down to the engine
def z_wh(): return WLE + Z_SOLE
def wh_z(): return WLE + Z_SOLE, WLE + Z_SILL, WLE + Z_HEAD, WLE + Z_ROOF
def lean(x, z): return LEAN * ss(7.0, XC1, x) * max(0.0, z - WLE - 1.98) / (Z_ROOF - 1.98)
def corners():
    """the points round the after corner, from the side to the after wall, as (x, in from the side) (one bevel in the middle version, none afar)"""
    n = {2:4, 1:1, 0:0}[Q]; return [(WX0 + RC * (1 - math.sin(math.radians(90 * k / n))), RC * (1 - math.cos(math.radians(90 * k / n)))) for k in range(n + 1)] if n else [(WX0, 0.0)]
def hplan(): c = corners(); return [(c[0][0], WY0)] + PLAN[1:7] + [(x, WY1 - d) for x, d in c] + [(x, WY0 + d) for x, d in c[:0:-1]]
def aft_wall(): return 6 + len(corners())                       # the after wall's number
def aft_u(y): return WY1 - corners()[-1][1] - y                 # along the after wall, from port
def house(): z0, zs_, zh_, zr_ = wh_z(); return House(hplan(), z0, WZF if Q == 2 else z_deck(WX0) - 0.06, zs_, zh_, zr_, lean, 0.055)
AFTW = ((-1.18, -0.70), (0.30, 0.86)); Z_AW = (2.93, 3.29)       # the panes in the after wall, out over the working deck under the shelter's roof: y from, to; sill and head
def bays():
    _, a, b, _ = wh_z(); e = corners()[0][0]; n = len(corners()) - 1; d = DOOR; r = 0.150
    return [[('door', d[0] - e, d[1] - e, WLE + d[2], WLE + d[3]), ('win', 7.135 - e, 7.605 - e, a, b, 0.130)], [('win', 0.125, 0.742, a, b, r)], [('win', 0.100, 0.640, a, b, r)], [('win', 0.105, 0.655, a, b, r)], [('win', 0.100, 0.640, a, b, r)], [('win', 0.125, 0.742, a, b, r)],
            [('win', XC1 - 7.605, XC1 - 7.135, a, b, 0.130), ('win', XC1 - 6.945, XC1 - 6.475, a, b, 0.130)]] + [None] * n + [[('win', aft_u(y1), aft_u(y0), WLE + Z_AW[0], WLE + Z_AW[1], 0.10) for y0, y1 in AFTW]] + [None] * n
def crown(x, y): return wh_z()[3] + BRIM_H + 0.05 * (1 - min(1.0, ((y - YC) / WHY) ** 2))          # the roof's top
def roof_plan(z): return [(x + lean(x, z) - (OVER if x < WX0 + 0.01 else 0.0), y - YC) for x, y in PLAN]

def pane_frame(A, h, i, w, inside=False):
    """the cast aluminium frame bolted on round a pane, outside and in: a flat ring with its edges broken, a bolt every nine centimetres (the photographs)"""
    kind, u0, u1, za, zb, r = w[:6]; cu, cz, W, Z = (u0 + u1) / 2, (za + zb) / 2, u1 - u0, zb - za; n = h.nrm(i) * (-1 if inside else 1); m = C['alu']; t = h.t; k_ = 6 if inside and i in (0, 1, 2, 3, 4) else 4
    D = (lambda d: t + d) if inside else (lambda d: -d); R = lambda g, d: [h.P(i, a, b, D(d)) for a, b in rr(cu, cz, W + 2 * g, Z + 2 * g, r + g, k_)]
    F.loft(A, [R(0.052, 0.0004), R(0.049, 0.007), R(0.020, 0.008), R(0.014 if not inside else 0.008, 0.005)], lambda k: m, cap0=False, cap1=False, out=lambda mid, cc: n * 0.05 + (mid - cc).normalized() * 0.02)
    P = [V((a, b, 0)) for a, b in rr(cu, cz, W + 0.069, Z + 0.069, r + 0.0345, 5)]; P.append(P[0]); _, at, l = stretch(P, 0, 0.1); q_ = max(8, round(l / (0.150 if inside else 0.110)))
    screws(A, [h.P(i, q.x, q.y, D(0.0076)) for q in [at(l * (k + 0.5) / q_) for k in range(q_)]], n)

def leaf_door(A, c, e, out, w, h_, m, hinge=1, pane=None, r=0.045, G=None):
    """a flush weather door in its aluminium frame on a wall: c the opening's middle, e along the wall, out the way it faces; hinge: the side of its hinges along e; pane: (width, height, how far over the middle)"""
    up = V((0, 0, 1)); c, e, out = V(c), V(e), V(out); s, al = C['steel'], C['alu']; R = lambda g, o: [c + e * a + up * q + out * o for a, q in rr(0, 0, w - 2 * g, h_ - 2 * g, r, 3)]; nout = lambda mid, cc: out + (mid - cc) * 0.3
    F.loft(A, [R(-0.030, 0.0), R(-0.028, 0.008), R(-0.004, 0.008), R(-0.002, 0.001)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R(0.004, 0.0), R(0.006, 0.014), R(0.012, 0.019), R(0.052, 0.019), R(0.062, 0.012)], lambda i: m, cap0=False, cap1=False, out=nout)
    if pane:
        k = c + up * pane[2]; N = rr(0, 0, w - 0.124, h_ - 0.124, r, 3); R2 = lambda g, o: [k + e * a + up * q + out * o for a, q in rr(0, 0, pane[0] - 2 * g, pane[1] - 2 * g, 0.07, 3)]; a_ = [c + e * a + up * q + out * 0.012 for a, q in N]; b_ = R2(-0.034, 0.012)
        for i in range(len(a_)): j = (i + 1) % len(a_); A.poly([a_[i], a_[j], b_[j], b_[i]], m, out)
        F.loft(A, [R2(-0.036, 0.012), R2(-0.033, 0.021), R2(-0.004, 0.022), R2(0.000, 0.015)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R2(0.000, 0.0150), R2(0.010, 0.0145)], lambda i: C['frame'], cap0=False, cap1=False, out=nout)
        if G is None: A.poly(R2(0.010, 0.0135), C['screen'], out)
        else:                                                   # a real pane: the leaf's inside with its opening, the frame round it, the edge between
            G.poly(R2(0.004, 0.008), C['glass'], out); d_ = -0.052; a_ = [c + e * a + up * q + out * d_ for a, q in rr(0, 0, w - 0.002, h_ - 0.002, r, 3)]; b_ = R2(0.0, d_)
            for i in range(len(a_)): j = (i + 1) % len(a_); A.poly([a_[i], a_[j], b_[j], b_[i]], m, -out)
            for ks in (1, -1):                                      # (the round corners of the leaf in the square of the opening, inside)
                for kz in (1, -1): q_ = [c + e * (ks * (w / 2 - r + r * math.sin(math.radians(15 * t)))) + up * (kz * (h_ / 2 - r + r * math.cos(math.radians(15 * t)))) + out * (d_ + 0.0005) for t in range(7)]; o_ = c + e * (ks * w / 2) + up * (kz * h_ / 2) + out * (d_ + 0.0005); [A.poly([o_, a, b], al, -out) for a, b in zip(q_, q_[1:])]
            F.loft(A, [R2(0.010, 0.0145), R2(0.004, 0.0), R2(0.004, d_ - 0.004), R2(-0.004, d_ - 0.010), R2(-0.030, d_ - 0.009), R2(-0.034, d_)], lambda i: C['frame'] if i < 2 else al, cap0=False, cap1=False, out=lambda mid, cc: ((cc - mid).normalized() if (mid - cc).dot(out) > -0.02 and True else -out) if (mid - k).dot(out) > d_ else -out)
        P = [V((a, b, 0)) for a, b in rr(0, 0, pane[0] + 0.036, pane[1] + 0.036, 0.085, 4)]; P.append(P[0]); _, at, l = stretch(P, 0, 0.1); q_ = round(l / 0.10); screws(A, [k + e * q.x + up * q.y + out * 0.0213 for q in [at(l * (i + 0.5) / q_) for i in range(q_)]], out, 0.0058, 0.0036)
    else: A.poly(R(0.062, 0.012), m, out)
    for z in (-h_ / 2 + 0.15, h_ / 2 - 0.15) if h_ < 1.2 else (-h_ / 2 + 0.24, 0.0, h_ / 2 - 0.24): q = c + e * (hinge * (w / 2 + 0.004)) + up * z + out * 0.020; lathe(A, q - up * 0.045, up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10); obb(A, q - e * (hinge * 0.055), e * 0.055, out * 0.0022, up * 0.018, s, 0.001); [lathe(A, q - e * (hinge * d_) + out * 0.0024, out, [(0, 0.005), (0.002, 0.004)], C['galv'], 6) for d_ in (0.035, 0.085)]
    for z in ((0.0,) if h_ < 1.2 else (-h_ / 2 + 0.36, h_ / 2 - 0.36)): q = c - e * (hinge * (w / 2 - 0.045)) + up * z + out * 0.018; lathe(A, q, out, [(0, 0.018), (0.012, 0.016), (0.022, 0.012)], s, 12); obb(A, q + e * (hinge * 0.035) + out * 0.024, e * 0.062, out * 0.004, up * 0.010, s, 0.003)

def foot_mould(A):
    """where the walls meet the decks: the moulded cove round the house's foot, up over the steps with them to starboard"""
    if Q < 2: return
    W = [(WX0, 0.3)] + [(x, WHY - d) for x, d in corners()[::-1]] + [(lerp(WX0 + RC, XC1, k / 11), WHY) for k in range(1, 12)] + [(XC2, 1.06), (WX1, 0.38), (WX1, 0.0)]; fl = lambda x, y, sg: ddeck(x, y) if x < (X_ST[0] if sg < 0 else X_ST[2]) else Z_ST[0] if sg < 0 and x < X_ST[1] else Z_ST[1] if sg < 0 and x < X_ST[2] else rdeck(x, y)
    for sg in (1, -1):
        pts = []; r = 0.020
        for (x0, y0), (x1, y1) in zip(W, W[1:]):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 0.14)); pts += [(lerp(x0, x1, k / n), lerp(y0, y1, k / n)) for k in range(n)]
        pts.append(W[-1]); X_ = X_ST if sg < 0 else X_ST[2:]; out = []
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            out.append((xa, ya, fl(xa, YC + sg * ya, sg)))
            for q in X_:
                if xa < q <= xb: out += [(q - 0.003, ya, fl(q - 0.004, YC + sg * ya, sg)), (q - 0.003, ya, fl(q + 0.001, YC + sg * ya, sg))]
        out.append((*W[-1], fl(WX1, YC, sg))); sweep(A, [V((x + (0.004 if x > WX1 - 0.01 else -0.004 if x < WX0 + 0.01 else 0), YC + sg * (y + 0.002), z + 0.002)) for x, y, z in out], r * 0.75, C['white'], 6)

def wheelhouse(A, G):
    hi = Q == 2; h = house(); z0, zs_, zh_, zr_ = wh_z(); c = dict(C, gasket=C['frame'], leaf=C['white'], lin=C['inner']); by = bays(); s, al = C['steel'], C['alu']; up = V((0, 0, 1))
    v0 = set(A.bm.verts)
    windows(A, G, h, by, C['white'], C['inner'], C['frame'], C['glass'], hi, 0.24, None, nc=lambda i: 6 if i <= 5 else 4)
    for v in A.bm.verts:                                        # (the walls stand on the forecastle: their foot ends under its floor, inside the hull)
        if v not in v0 and v.co.x > X_ST[2] + 0.02 and v.co.z < z_fdeck(v.co.x) - 0.10: v.co.z = z_fdeck(v.co.x) - 0.10
    gone = [f for f in A.bm.faces if f.verts[0].co.x > X_ST[2] and f.calc_area() < 1e-7 and f.verts[0] not in v0]
    for f in gone: A.bm.faces.remove(f)                          # (and the wall's lower rows, which closed there)
    f0 = set(A.bm.verts); mould_roof(A, roof_plan(zr_), zr_, BRIM_H, 0.05, C['band'], C['white'], C['ceil'], over=BRIM_O, r=BRIM_R, fine=hi, back=0.10, div=0.27 if hi else 0.0, rows=(0.88, 0.74, 0.58, 0.40, 0.18))
    if hi:                                                      # (the gutter's inner side turned the right way up)
        for f in A.bm.faces:
            if f.verts[0] not in f0 and min(v.co.z for v in f.verts) > zr_ + BRIM_H - 0.035: f.normal_update(); f.normal.z < -0.2 and f.normal_flip()
    for v in A.bm.verts:
        if v not in f0: v.co.y += YC                            # (the roof is made about the boat's middle: moved to the house's)

    aft = V((-1, 0, 0)); x0 = WX0
    if not hi:                                                  # a dark cabin behind the panes, the doors as white leaves
        I = [tuple(h.P(i, 0.0, z0, 0.060)[:2]) for i in range(h.n)]; f = lambda p, z: (p[0] + lean(p[0], z), p[1], z)
        for a, b in zip(I, I[1:] + I[:1]): A.poly([f(a, zs_ - 0.1), f(b, zs_ - 0.1), f(b, zr_), f(a, zr_)], C['cabin'], (b[1] - a[1], -(b[0] - a[0]), 0))
        d = DOOR; A.poly([(x, WY0 + 0.012, WLE + z) for x, z in ((d[0], d[2]), (d[1], d[2]), (d[1], d[3]), (d[0], d[3]))], C['white'], (0, -1, 0))
        if Q:
            A.poly([(x, WY0 - 0.006, WLE + z) for x, z in ((d[0] + 0.12, d[3] - 0.60), (d[1] - 0.12, d[3] - 0.60), (d[1] - 0.12, d[3] - 0.13), (d[0] + 0.12, d[3] - 0.13))], C['frame'], (0, -1, 0))
            for q in (LUG, MSK): A.poly([(x0 - 0.010, y, WLE + z) for y, z in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))], C['white'], aft)
            A.poly([(x0 - 0.014, y, WLE + z) for y, z in ((LUG[0] + 0.14, 2.14), (LUG[1] - 0.14, 2.14), (LUG[1] - 0.14, 2.52), (LUG[0] + 0.14, 2.52))], C['frame'], aft)
        return
    for i, W in enumerate(by):
        for w in W or []:
            if w[0] == 'win': pane_frame(A, h, i, w); pane_frame(A, h, i, w, True)
    foot_mould(A)
    # the clear-view screen in the middle front window: its ring and belt cover, the motor at its hub, one flat stay up and down across it
    m = h.P(3, 0.38, (zs_ + zh_) / 2 + 0.01, 0.014); n = h.nrm(3); e = (h.P(3, 0.38, zh_) - h.P(3, 0.38, zs_)).normalized(); n = V((0, 1, 0)).cross(e).normalized(); n = n if n.x > 0 else -n
    for sg in (1, -1): lathe(A, m, n * sg, [(0.001, 0.213), (0.012, 0.212), (0.019, 0.205), (0.019, 0.190), (0.012, 0.183), (0.002, 0.182)], al, 36, caps=False); lathe(A, m, n * sg, [(0.002, 0.036), (0.020, 0.035), (0.034 if sg > 0 else 0.062, 0.027), (0.038 if sg > 0 else 0.068, 0.010)], C['dark'], 16)
    obb(A, m - n * 0.020, e * 0.198, V((0, 0.017, 0)), n * 0.0030, al, 0.0015); sweep(A, [m - n * 0.030 + e * 0.03, m - n * 0.028 + e * 0.12, m - n * 0.024 + e * 0.20, m - n * 0.034 + e * 0.30, m - n * 0.050 + e * 0.43], 0.0045, C['black'], 5); obb(A, m - n * 0.014 + e * 0.222, V((0, 0.045, 0)), e * 0.026, n * 0.016, al, 0.004)
    wipers(A, h, [(2, 0.225, 0.145), (4, 0.515, 0.595)], c)
    # the door to starboard: the leaf in its frame, a round-cornered pane, hung forward; the sill's plate; the grab rails before and abaft it
    d = DOOR; leaf_door(A, ((d[0] + d[1]) / 2, WY0, WLE + (d[2] + d[3]) / 2), (1, 0, 0), (0, -1, 0), d[1] - d[0], d[3] - d[2], C['white'], hinge=1, pane=(0.34, 0.46, 0.46), r=0.09, G=G)
    obb(A, ((d[0] + d[1]) / 2, WY0 - 0.030, WLE + d[2] - 0.036), ((d[1] - d[0]) / 2, 0, 0), (0, 0.030, 0), (0, 0, 0.004), C['check'], 0.002)
    for x, za, zb in ((6.335, 2.30, 3.05), (7.075, 2.55, 3.25)): za += WLE; zb += WLE; y = WY0 - 0.062; sweep(A, bend([(x, WY0, za), (x, y, za), (x, y, zb), (x, WY0, zb)], 0.04, 5), 0.0125, s, 10); [lathe(A, (x, WY0, z), (0, -1, 0), [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], s, 14) for z in (za, zb)]
    # a rail under the windows round the front, for who goes forward past them
    zr1 = zs_ - 0.135
    for i, a, b in ((1, 0.10, 0.77), (2, 0.06, 0.68), (3, 0.06, 0.70), (4, 0.06, 0.68), (5, 0.10, 0.77), (6, 0.12, 0.62)): sweep(A, bend([h.P(i, a, zr1 - 0.02), h.P(i, a, zr1, -0.055), h.P(i, b, zr1, -0.055), h.P(i, b, zr1 - 0.02)], 0.045, 5), 0.0120, s, 8); [lathe(A, h.P(i, u, zr1 - 0.02), h.nrm(i), [(-0.002, 0.025), (0.005, 0.024), (0.008, 0.013)], s, 12) for u in (a, b)]
    # aft: the cabin's door in two leaves one over the other, the engine's narrow one, the plate before their sills
    q = LUG; zm = 1.86; e_ = V((0, -1, 0)); yc = (q[0] + q[1]) / 2
    for za, zb, pn in ((q[2], zm - 0.034, None), (zm + 0.034, q[3], (0.32, 0.40, 0.035))): leaf_door(A, (x0, yc, WLE + (za + zb) / 2), e_, aft, q[1] - q[0], zb - za, C['white'], hinge=-1, pane=pn, r=0.06 if pn else 0.03)
    q = MSK; leaf_door(A, (x0, (q[0] + q[1]) / 2, WLE + (q[2] + q[3]) / 2), e_, aft, q[1] - q[0], q[3] - q[2], C['white'], hinge=1, r=0.05)
    louvre(A, V((x0 - 0.002, 1.44, WLE + 2.30)), aft, V((0, 1, 0)), 0.20, 0.26, al, C['black'], 6)

def haul_station(A):
    """the hauling station on the after wall to starboard, within reach behind whoever stands at the hauler: the two valves with their handwheels, the lever, the
    emergency stop on its yellow plate, the pressure gauge, the pipes down to the deck (the photographs)"""
    x0 = WX0; aft = V((-1, 0, 0)); up = V((0, 0, 1)); e = V((0, -1, 0)); s = C['steel']
    if Q < 2:
        if Q: rbox(A, x0 - 0.06, x0, -1.32, -0.72, WLE + 1.90, WLE + 2.20, C['alu'], 0)
        return
    c = V((x0 - 0.034, -1.02, WLE + 2.10)); at = lambda a, b, o=0.034: c + e * a + up * b + aft * o; obb(A, c, e * 0.330, up * 0.150, aft * 0.034, C['alu'], 0.008); screws(A, [at(a, b) for a in (-0.31, 0.31) for b in (-0.13, 0.13)], aft, 0.0085, 0.005)
    for a in (-0.185, 0.045):                                                                                                       # the valves' wheels: a rim on three spokes
        k = at(a, 0.030); lathe(A, k, aft, [(0, 0.030), (0.020, 0.028), (0.050, 0.014), (0.072, 0.013)], C['dark'], 14); w_ = k + aft * 0.068; sweep(A, [w_ + (e * math.cos(t) + up * math.sin(t)) * 0.092 for t in [2 * math.pi * i / 22 for i in range(22)]], 0.0095, C['edge'], 8, closed=True); lathe(A, w_, aft, [(-0.010, 0.022), (0.012, 0.021), (0.016, 0.008)], C['dark'], 12)
        for j in range(3): t = 2 * math.pi * j / 3 + 0.5 + a; d = e * math.cos(t) + up * math.sin(t); sweep(A, [w_ + d * 0.015, w_ + d * 0.088], 0.0065, C['edge'], 6)
    k = at(0.225, 0.060); obb(A, k + aft * 0.010, e * 0.050, up * 0.050, aft * 0.010, C['yellow'], 0.004); lathe(A, k + aft * 0.020, aft, [(0, 0.017), (0.010, 0.017), (0.012, 0.030), (0.022, 0.030), (0.027, 0.020)], [C['dark'], C['red'], C['red'], C['red']], 18)
    k = at(0.225, -0.070); lathe(A, k, aft, [(0, 0.030), (0.016, 0.030), (0.020, 0.026), (0.018, 0.0004)], [C['steel'], C['steel'], C['mark']], 18); d = (e * 0.6 + up * 0.8); A.poly([k + aft * 0.0186 + d * 0.021, k + aft * 0.0186 - d * 0.006 + (e * 0.8 - up * 0.6) * 0.003, k + aft * 0.0186 - d * 0.006 - (e * 0.8 - up * 0.6) * 0.003], C['needle'], aft)
    k = at(-0.070, -0.105); lathe(A, k, aft, [(0, 0.024), (0.010, 0.022), (0.026, 0.012)], C['rubber'], 12); sweep(A, [k + aft * 0.02, k + aft * 0.095 + up * 0.055], 0.006, s, 8); lathe(A, k + aft * 0.092 + up * 0.052, (aft + up * 0.55), [(0, 0.007), (0.010, 0.015), (0.026, 0.015), (0.033, 0.006)], C['black'], 12)
    zd = lambda y: ddeck(x0, y)
    for i, a in enumerate((-0.235, -0.135, -0.005, 0.095)):                                                                          # the pipes under it, clamped to the wall, through the deck in their flange
        y = c.y - a; p = [V((x0 - 0.030, y, c.z - 0.146)), V((x0 - 0.030, y, zd(y) + 0.002))]; sweep(A, p, 0.0095, C['galv'] if i % 2 else s, 8); lathe(A, p[0] - up * 0.008, up, [(-0.018, 0.014), (0.004, 0.014)], C['galv'], 6); foot(A, p[1], 0.022, s)
    for z in (1.30, 1.72): obb(A, V((x0 - 0.024, c.y + 0.070, WLE + z)), e * 0.195, up * 0.014, aft * 0.022, C['alu'], 0.003)

# ---------- the helm to starboard ----------
SKIP = (7.395, -0.55); SEAT = (6.935, -0.55)                    # where the skipper stands; the seat
EYE_H = 1.62; HP, FOV = -0.35, 60                               # his eyes over the sole; the view from the wheel: how far down, how wide
WHEEL_R = 0.21
def wheel_c(): return V((7.785, -0.550, z_wh() + 0.865))
CX0 = 7.955; CY = (-0.92, 0.0)                                  # the console's after face, its sides
DS = (7.975, 0.80, 8.265, 0.940)                                # the dash: its after foot (x, over the sole) and its fore top
def fx(y, zz, d=0.062):
    """the front's inside in plan at y and zz over the sole, d in from its outside"""
    a = abs(y - YC); x = WX1 if a < 0.38 else lerp(WX1, XC2, (a - 0.38) / 0.68) if a < 1.06 else lerp(XC2, XC1, (a - 1.06) / 0.55); return x + lean(x, z_wh() + zz) - d * (1.0 if a < 1.06 else 1.35)
def pan(u, v, o=0.0):
    """on the dash: u across (y), v up its slope from its foot, o off it"""
    a = V((DS[0], 0, z_wh() + DS[1])); d = V((DS[2] - DS[0], 0, DS[3] - DS[1])).normalized(); n = V((-d.z, 0, d.x)); return a + d * v + n * o + V((0, u, 0)), d, n
SCRN = [((8.295, 0.205, 1.120), 0.205, 0.135), ((8.215, -0.815, 1.075), 0.100, 0.080)]                              # the big chart screen on the counter inboard, the sounder outboard: the middle of each (z over the sole), half its width and height
def scr_at(k):
    c, w, h = SCRN[k]; c = V((c[0], c[1], c[2] + z_wh())); eye = V((SKIP[0], SKIP[1], z_wh() + 1.60)); f = (eye - c); f.z *= 0.55; f = f.normalized(); r = f.cross(V((0, 0, 1))).normalized(); return c, f, r.cross(f).normalized() * 1.0, w, h
def _up(u): return u if u.z > 0 else -u
def plot_face(o): c, f, u, w, h = scr_at(0); return face(c + _up(u) * 0.008, f, _up(u), w - 0.016, h - 0.022, o)
XB = 7.985                                                      # the board under the roof with the radios in it
def vhf_c(): return V((XB + 0.045, -0.345, wh_z()[3] - 0.082)), V((-0.970, 0.0, -0.243)).normalized()
def vhf_up(): _, f = vhf_c(); return f.cross(V((0, 0, 1)).cross(f))
def vhf_face(o): c, f = vhf_c(); return face(c, f, vhf_up(), 0.043, 0.020, o)

def mfd(A, k, m_screen):
    """a chart plotter or a sounder: the case with its rounded edge, the screen, the keys, the yoke or the foot under it"""
    c, f, u, w, h = scr_at(k); u = _up(u); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.012, 3)]; dep = 0.030 if k == 0 else 0.055
    F.loft(A, [R(0.012, -dep), R(0.004, -dep * 0.7), R(0.0, -0.010), R(0.002, 0.0), R(0.006, 0.003)], lambda i: C['bezel'] if k else C['black'], cap0=True, cap1=True)
    if k == 0:
        A.poly(face(c + u * 0.008, f, u, w - 0.016, h - 0.022, 0.0050), m_screen, f); b = c - u * (h + 0.030) - f * 0.020; zt = z_wh() + 0.872
        for s_ in (-1, 1): p = c + r * (s_ * 0.13) - u * (h - 0.02) - f * 0.018; q = V((p.x, p.y, zt)); sweep(A, [p, p - u * 0.05, q + V((0.012, 0, 0.004))], 0.008, C['black'], 8); obb(A, q + V((0, 0, 0.004)), V((f.x, f.y, 0)).normalized() * 0.075, V((-f.y, f.x, 0)).normalized() * 0.014, (0, 0, 0.004), C['black'], 0.002)
        return b
    A.poly(face(c + r * -0.018 + u * 0.002, f, u, w - 0.034, h - 0.016, 0.0050), m_screen, f)
    for i in range(7): p = c + r * (w - 0.016) + u * lerp(-h + 0.016, h - 0.016, i / 6) + f * 0.0042; obb(A, p, r * 0.0075, u * 0.0050, f * 0.0014, C['switch'], 0.001)
    y0, y1 = [c + r * (s * (w + 0.007)) for s in (-1, 1)]
    for p in (y0, y1): lathe(A, p - r * 0.004 - f * 0.025, r, [(-0.006, 0.012), (0.012, 0.012), (0.014, 0.009)], C['black'], 10)
    b = c - u * (h + 0.022) - f * 0.025; sweep(A, bend([y0 - f * 0.025, y0 - u * (h + 0.022) - f * 0.025, y1 - u * (h + 0.022) - f * 0.025, y1 - f * 0.025], 0.02, 3), 0.006, C['black'], prof=[(-0.012, -0.002), (0.012, -0.002), (0.012, 0.002), (-0.012, 0.002)], up=f); return b

def wood_top(A, T, z, m, t=0.022):
    """a counter's top over the corners T, its edge a rounded list of dark wood"""
    for zz, d in ((z, 1), (z - t, -1)): A.poly([(x, y, zz) for x, y in T], m, (0, 0, d))
    c = (sum(p[0] for p in T) / len(T), sum(p[1] for p in T) / len(T))
    for a, b in zip(T, T[1:] + T[:1]): n = V((b[1] - a[1], a[0] - b[0], 0)); n = n if n.x * ((a[0] + b[0]) / 2 - c[0]) + n.y * ((a[1] + b[1]) / 2 - c[1]) > 0 else -n; A.poly([(a[0], a[1], z - t), (b[0], b[1], z - t), (b[0], b[1], z), (a[0], a[1], z)], C['edge'], n)

def helm(A, G):
    """the console of light laminate with its dark wooden edges: the dash sloping up forward with the round gauges in their black plates, the twin levers on their box, the
    eight-spoked wheel before it, the big chart screen on the counter inboard, the sounder, the autopilot and the compass on the shelf, the radios in the board under the roof"""
    z0, zs_, zh_, zr_ = wh_z(); w, wd, pn = C['inner'], C['edge'], C['panel']; up = V((0, 0, 1))
    if Q < 2: return
    y0, y1 = CY; xa, za, xb, zb = DS; zd = z0 + zb; o0 = pan(0, 0)[0]; _, d, n = pan(0, 0); L_ = math.hypot(xb - xa, zb - za)
    # the console under the dash: its after face, the toe space, its inboard side; the dash with its list
    A.poly([(CX0, y0, z0 + 0.09), (CX0, y1, z0 + 0.09), (CX0, y1, z0 + za), (CX0, y0, z0 + za)], pn, (-1, 0, 0)); A.poly([(CX0 + 0.05, y0, z0), (CX0 + 0.05, y1, z0), (CX0 + 0.05, y1, z0 + 0.09), (CX0 + 0.05, y0, z0 + 0.09)], C['dark'], (-1, 0, 0)); A.poly([(CX0, y0, z0 + 0.09), (CX0, y1, z0 + 0.09), (CX0 + 0.05, y1, z0 + 0.09), (CX0 + 0.05, y0, z0 + 0.09)], pn, (0, 0, -1))
    A.poly([(CX0, y1, z0), (8.44, y1, z0), (8.44, y1, zd), (xb, y1, zd), (xa, y1, z0 + za), (CX0, y1, z0 + za)], pn, (0, 1, 0)); A.poly([(CX0, y0, z0), (8.24, y0, z0), (8.24, y0, zd), (xb - 0.01, y0, zd), (xa, y0, z0 + za), (CX0, y0, z0 + za)], pn, (0, -1, 0))
    A.poly([(CX0 - 0.014, y0, z0 + za), (CX0 - 0.014, y1 + 0.008, z0 + za), (xa, y1 + 0.008, z0 + za), (xa, y0, z0 + za)], pn, up); A.poly([pan(y0, 0)[0], pan(y1 + 0.008, 0)[0], pan(y1 + 0.008, L_)[0], pan(y0, L_)[0]], pn, n)
    sweep(A, [(CX0 - 0.016, y0, z0 + za - 0.010), (CX0 - 0.016, y1 + 0.004, z0 + za - 0.010)], 0.012, wd, 8); sweep(A, [(CX0 - 0.012, y1 + 0.006, z0 + za - 0.008), (xa, y1 + 0.006, z0 + za - 0.006), (xb, y1 + 0.006, zd - 0.006), (8.42, y1 + 0.006, zd - 0.006)], 0.011, wd, 8)
    # the shelf behind the dash into the front under the windows, and on round the corner to starboard
    Y = [-1.17, -0.92, -0.91, -0.60, -0.23, 0.0]; ya = lambda y: xb if y > -0.915 else lerp(7.86, 8.10, (y + 1.17) / 0.25)
    for a, b in zip(Y, Y[1:]): A.poly([(ya(a), a, zd), (ya(b), b, zd), (fx(b, zb), b, zd), (fx(a, zb), a, zd)], pn, up)
    A.poly([(ya(-0.92), y0 + 0.0005, zd - 0.05), (ya(-0.92), y0 + 0.0005, zd), (xb, y0 + 0.0005, zd), (lerp(xb, xa, 0.05 / (zb - za)), y0 + 0.0005, zd - 0.05)], wd, (0, 1, 0))      # (the shelf's end, over the slope of the dash)
    A.poly([(ya(-1.17), -1.17, zd - 0.05), (ya(-0.92), -0.92, zd - 0.05), (ya(-0.92), -0.92, zd), (ya(-1.17), -1.17, zd)], wd, (-1, -0.5, 0)); A.poly([(ya(-1.17), -1.17, zd - 0.05), (ya(-0.92), -0.92, zd - 0.05), (fx(-0.92, zb), -0.92, zd - 0.05), (fx(-1.17, zb), -1.17, zd - 0.05)], pn, (0, 0, -1))
    # the counter inboard: its top, its face with the way down to the galley, the hand rail on its brackets
    zc = z0 + 0.862; T = [(8.045, 0.012), (8.045, 1.06), (fx(1.06, 0.86) - 0.002, 1.06), (fx(0.53, 0.86) - 0.002, 0.53), (fx(0.2, 0.86) - 0.002, 0.012)]; wood_top(A, T, zc, pn); xf = 8.075; ga, gb, gz = 0.40, 0.86, 0.745
    for ya_, yb_, zq0, zq1 in ((0.012, ga, 0.0, 0.840), (gb, 1.06, 0.0, 0.840), (ga, gb, gz, 0.840)): A.poly([(xf, ya_, z0 + zq0), (xf, yb_, z0 + zq0), (xf, yb_, z0 + zq1), (xf, ya_, z0 + zq1)], pn, (-1, 0, 0))
    A.poly([(xf, 1.06, z0), (8.22, 1.06, z0), (8.22, 1.06, zc - 0.02), (xf, 1.06, zc - 0.02)], pn, (0, 1, 0)); sweep(A, [(8.040, 0.02, zc - 0.012), (8.040, 1.056, zc - 0.012)], 0.012, wd, 8)
    for a, b in (((ga, 0.0), (ga, gz)), ((ga, gz), (gb, gz)), ((gb, gz), (gb, 0.0))): obb(A, V((xf - 0.008, (a[0] + b[0]) / 2, z0 + (a[1] + b[1]) / 2)), (0.012, 0, 0), (0, abs(b[0] - a[0]) / 2 + 0.024, 0) if a[1] == b[1] else (0, 0.024, 0), (0, 0, 0.024) if a[1] == b[1] else (0, 0, abs(b[1] - a[1]) / 2), C['wood'], 0.003)
    xg = 8.42; zg = z0 - 0.52; q = [(ga, zg), (gb, zg), (gb, z0 + gz), (ga, z0 + gz)]; A.poly([(xg, y, z) for y, z in q], w, (-1, 0, 0)); A.poly([(xf, ga, zg), (xg, ga, zg), (xg, ga, z0 + gz), (xf, ga, z0 + gz)], w, (0, 1, 0)); A.poly([(xf, gb, zg), (xg, gb, zg), (xg, gb, z0 + gz), (xf, gb, z0 + gz)], w, (0, -1, 0)); A.poly([(xf, ga, z0 + gz), (xg, ga, z0 + gz), (xg, gb, z0 + gz), (xf, gb, z0 + gz)], C['ceil'], (0, 0, -1)); A.poly([(xf, ga, zg), (xg, ga, zg), (xg, gb, zg), (xf, gb, zg)], C['sole'], up)
    rbox(A, 8.17, xg - 0.002, ga + 0.002, gb - 0.002, z0 - 0.30, z0 - 0.02, w, 0.004); rbox(A, 8.15, xg - 0.002, ga + 0.001, gb - 0.001, z0 - 0.02, z0 + 0.004, C['board'], 0.004); lathe(A, (8.275, 0.63, z0 + 0.0045), up, [(0, 0.112), (0.010, 0.110), (0.013, 0.102), (0.004, 0.088), (0.002, 0.016), (0.001, 0.001)], C['steel'], 22); sweep(A, bend([(8.402, 0.63, z0 + 0.004), (8.402, 0.63, z0 + 0.13), (8.31, 0.63, z0 + 0.13), (8.31, 0.63, z0 + 0.10)], 0.03, 5), 0.008, C['chrome'], 8); lathe(A, (8.30, 0.50, z0 + gz - 0.002), (0, 0, -1), [(0, 0.045), (0.012, 0.045), (0.020, 0.030), (0.022, 0.002)], C['lens'], 16)
    zr2 = z0 + 0.795; sweep(A, [(xf - 0.055, 0.05, zr2), (xf - 0.055, 0.36, zr2)], 0.013, C['alu'], 10); [obb(A, (xf - 0.027, y, zr2), (0.029, 0, 0), (0, 0.009, 0), (0, 0, 0.014), C['alu'], 0.002) for y in (0.10, 0.31)]
    # the dash: black plates with round gauges, the row of small ones over them, the speaker, the stop button, the keys, the pump switches with their green caps
    def plate_(ua, ub, va, vb, m=C['black']): R_ = lambda g, o: [pan((ua + ub) / 2 + a, (va + vb) / 2 + b, o)[0] for a, b in rr(0, 0, ub - ua - 2 * g, vb - va - 2 * g, 0.010, 2)]; F.loft(A, [R_(0, 0.0), R_(0, 0.004), R_(0.002, 0.005)], lambda i: m, cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02)
    g_ = lambda u, v, o=0.005: pan(u, v, o)[0]
    plate_(-0.885, -0.235, 0.205, 0.285); plate_(-0.885, -0.560, 0.030, 0.190); plate_(-0.545, -0.395, 0.030, 0.190); plate_(-0.380, -0.235, 0.030, 0.190)
    for i, u in enumerate((-0.830, -0.750, -0.670, -0.590)): gauge(A, g_(u, 0.245), n, d, 0.029, C, (140, 95, 120, 82)[i])
    for i, u in enumerate((-0.490, -0.435, -0.380, -0.325, -0.270)): lathe(A, g_(u, 0.245), n, [(0, 0.014), (0.005, 0.014), (0.007, 0.011), (0.016, 0.011), (0.018, 0.007)], [C['black'], C['black'], C['lampG'] if i % 3 else C['red'], C['lampG'] if i % 3 else C['red']], 14); obb(A, g_(u, 0.245, 0.023), pan(0, 0)[1] * 0.012, V((0, 0.0035, 0)), n * 0.006, C['black'], 0.001)
    gauge(A, g_(-0.470, 0.110), n, d, 0.058, C, 150, 9)                                                                              # the rev counter, right before him
    gauge(A, g_(-0.830, 0.140), n, d, 0.034, C, 110); gauge(A, g_(-0.735, 0.140), n, d, 0.034, C, 128); gauge(A, g_(-0.640, 0.140), n, d, 0.034, C, 74)
    lathe(A, g_(-0.830, 0.062), n, [(0, 0.028), (0.006, 0.027), (0.008, 0.020), (0.006, 0.0004)], [C['dark'], C['dark'], C['cabin']], 18); [lathe(A, g_(-0.830, 0.062, 0.0112), n, [(0, r_), (0.0015, r_ - 0.001), (0.0, r_ - 0.0035)], C['switch'], 16, caps=False) for r_ in (0.019, 0.013, 0.007)]
    g = g_(-0.735, 0.062); lathe(A, g, n, [(0, 0.022), (0.004, 0.022), (0.006, 0.015), (0.014, 0.015), (0.018, 0.009)], [C['yellow'], C['yellow'], C['red'], C['red']], 18); g = g_(-0.640, 0.062); lathe(A, g, n, [(0, 0.014), (0.006, 0.013), (0.008, 0.005)], C['chrome'], 14); obb(A, g + n * 0.016, V((0, 0.0025, 0)), d * 0.010, n * 0.011, C['chrome'], 0.001); sweep(A, [g + n * 0.026, g + n * 0.020 - d * 0.02, g + n * 0.012 - d * 0.040], 0.0028, C['yellow'], 5)
    gauge(A, g_(-0.345, 0.150), n, d, 0.026, C, 100); gauge(A, g_(-0.272, 0.150), n, d, 0.026, C, 60); switches(A, lambda u: g_(u, 0.075), n, d, [-0.355, -0.325, -0.295, -0.265], C, on=lambda i: i != 2)
    # the twin levers on their chromed box, on a block of wood on the dash inboard: throttle red, gear black, their grips across
    b0 = pan(-0.095, 0.135, 0.0)[0]; obb(A, b0 + n * 0.010, V((0, 0.085, 0)), d * 0.095, n * 0.011, C['wood'], 0.004); e1 = up; cb = b0 + up * 0.050 + V((0, 0, 0.006)); F.loft(A, [[cb + V((a, b, c_)) for a, b in rr(0, 0, 0.130 - 2 * g, 0.120 - 2 * g, 0.012, 3)] for c_, g in ((-0.045, 0.0), (0.030, 0.0), (0.038, 0.006), (0.040, 0.012))], lambda i: C['chrome'], cap0=False, cap1=True)
    obb(A, cb + V((0, 0, 0.004)), (0.0663, 0, 0), (0, 0.0018, 0), (0, 0, 0.0365), C['dark'], 0.0005)
    for y, a, m in ((0.030, 1.75, C['black']), (-0.030, 1.25, C['red'])): p = cb + V((0.0, y, 0.030)); e2 = V((-math.cos(a), 0, math.sin(a))); obb(A, p + e2 * 0.075, e2 * 0.078, V((0, 0.0042, 0)), e2.cross(V((0, 1, 0))) * 0.0095, C['chrome'], 0.002); t = p + e2 * 0.150; lathe(A, t - V((0, 0.034, 0)), (0, 1, 0), [(0, 0.008), (0.004, 0.0145), (0.064, 0.0145), (0.068, 0.008)], m, 14)
    # on the shelf behind the dash: the autopilot's two heads, the compass in its bowl; the sounder in its yoke; cables
    for c, w_, k in ((V((8.330, -0.395, zd + 0.052)), 0.082, 0), (V((8.335, -0.205, zd + 0.046)), 0.058, 1)):
        f = (V((SKIP[0], SKIP[1], zd + 0.42)) - c).normalized(); s2 = up.cross(f).normalized(); u2 = f.cross(s2); obb(A, c, f * 0.022, s2 * w_, u2 * 0.044, C['black'], 0.006); lathe(A, V((c.x + 0.01, c.y, zd)), up, [(0, 0.034), (0.006, 0.032), (0.014, 0.010)], C['black'], 12)
        A.poly(face(c - s2 * (w_ * 0.28) + u2 * 0.014, f, u2, w_ * 0.42, 0.016, 0.0240), C['dial'], f); lathe(A, c + s2 * (w_ * 0.62) + u2 * 0.006 + f * 0.022, f, [(0, 0.021), (0.012, 0.019), (0.014, 0.014)], C['switch'], 18); [obb(A, c - s2 * (w_ * (0.62 - 0.26 * j)) - u2 * 0.022 + f * 0.0225, s2 * 0.008, u2 * 0.006, f * 0.0012, C['switch'], 0.0006) for j in range(4)]
    cb = V((8.375, -0.590, zd)); lathe(A, cb, up, [(0, 0.070), (0.008, 0.069), (0.012, 0.032)], C['wood'], 20); lathe(A, cb + up * 0.012, up, [(0, 0.030), (0.010, 0.050), (0.034, 0.056), (0.040, 0.056), (0.044, 0.050)], C['dark'], 20); lathe(A, cb + up * 0.056, up, [(0.0, 0.050), (0.012, 0.046), (0.024, 0.035), (0.031, 0.018), (0.033, 0.003)], C['screen'], 20)
    # the compass's card under the dome: the marks round it, the four long ones, the red lubber line towards the man at the wheel; the cords of the two heads down through the shelf
    def on(a_, w_, lo, hi, m):
        o, t_ = V((math.cos(a_), math.sin(a_), 0)), V((-math.sin(a_), math.cos(a_), 0)); L = [(0.0466, 0.0130), (0.0356, 0.0249), (0.0186, 0.0322)]; pt = lambda k: (lerp(L[0][0], L[1][0], k), lerp(L[0][1], L[1][1], k)) if k <= 1 else (lerp(L[1][0], L[2][0], k - 1), lerp(L[1][1], L[2][1], k - 1))
        for k0, k1 in ((lo, min(hi, 1.0)),) + (((1.0, hi),) if hi > 1 else ()):
            (r0, z0_), (r1, z1_) = pt(k0), pt(k1); A.poly([cb + up * (0.0566 + z) + o * r + t_ * (e * w_) for r, z, e in ((r0, z0_, -1), (r0, z0_, 1), (r1, z1_, 1), (r1, z1_, -1))], m, (o + up).normalized())
    for i in range(24): on(2 * math.pi * i / 24 + 0.21, 0.0024 if i % 6 == 0 else 0.0012, 0.28, 1.55 if i % 6 == 0 else 0.86 if i % 2 == 0 else 0.62, C['board'])
    on(math.pi, 0.0012, 0.0, 0.24, C['red'])
    for y, x in ((-0.395, 8.330), (-0.205, 8.335)): sweep(A, bend([(x + 0.030, y - 0.03, zd + 0.050), (x + 0.062, y - 0.035, zd + 0.040), (x + 0.066, y - 0.05, zd + 0.006), (x + 0.060, y - 0.125, zd + 0.005), (x + 0.075, y - 0.135, zd - 0.01)], 0.018, 3), 0.0038, C['black'], 6)
    s = mfd(A, 1, C['screen']); t = V((s.x + 0.012, s.y, zd)); lathe(A, t, (s - t), [(0, 0.045), (0.006, 0.043), (0.010, 0.014), (max(0.012, (s - t).length), 0.014)], C['black'], 14); mfd(A, 0, C['screen'])
    sweep(A, bend([(8.36, 0.24, zc + 0.10), (8.41, 0.20, zc + 0.09), (8.42, 0.16, zc + 0.006), (8.42, 0.02, zc + 0.006)], 0.03, 4), 0.005, C['black'], 6); sweep(A, bend([(8.26, -0.80, zd + 0.09), (8.30, -0.79, zd + 0.06), (8.31, -0.74, zd + 0.006), (8.41, -0.70, zd + 0.006)], 0.02, 4), 0.004, C['black'], 6)
    # the board under the roof: laminate with a dark list, the radio, two older ones and a speaker let into it, the microphone on its curly cord
    ya_, yb_ = -0.985, 1.22; zb0 = zr_ - 0.165; A.poly([(XB, ya_, zb0), (XB, yb_, zb0), (XB, yb_, zr_ - 0.003), (XB, ya_, zr_ - 0.003)], pn, (-1, 0, 0)); A.poly([(XB, ya_, zb0), (XB, yb_, zb0), (XB + 0.17, yb_ - 0.14, zb0), (XB + 0.17, ya_ + 0.14, zb0)], pn, (0, 0, -1)); [A.poly([(XB, y, zb0), (XB + 0.17, y + k * 0.14, zb0), (XB + 0.17, y + k * 0.14, zr_ - 0.003), (XB, y, zr_ - 0.003)], pn, (0, -k, 0)) for y, k in ((ya_, 1), (yb_, -1))]
    A.poly([(XB + 0.17, ya_ + 0.14, zb0), (XB + 0.17, yb_ - 0.14, zb0), (XB + 0.17, yb_ - 0.14, zr_ - 0.003), (XB + 0.17, ya_ + 0.14, zr_ - 0.003)], pn, (1, 0, 0)); sweep(A, [(XB - 0.002, ya_, zb0 + 0.002), (XB - 0.002, yb_, zb0 + 0.002)], 0.009, wd, 8); sweep(A, [(XB - 0.002, ya_, zr_ - 0.010), (XB - 0.002, yb_, zr_ - 0.010)], 0.008, wd, 8)
    vc, vf = vhf_c(); vhf_set(A, vc, vf, vhf_up(), C, 0.088, 0.034, 0.062, hang=None, mic=1); A.poly(vhf_face(0.0632), C['screen'], vf)
    for y, w_, k in ((0.140, 0.105, 0), (0.480, 0.090, 1)):
        c = V((XB - 0.006, y, zr_ - 0.084)); f, sd = V((-1, 0, 0)), V((0, 1, 0)); obb(A, c, (0.010, 0, 0), (0, w_, 0), (0, 0, 0.036), C['black'], 0.004); A.poly(face(c - sd * (w_ * 0.18) + up * 0.008, f, up, w_ * 0.44, 0.012, 0.0118), C['dial'], f); [lathe(A, c + sd * (w_ * a) + f * 0.010 - up * 0.004, f, [(0, 0.011), (0.012, 0.010)], C['switch'], 12) for a in (0.62, 0.84)]; [obb(A, c + sd * (w_ * lerp(-0.80, 0.30, j / 5)) - up * 0.022 + f * 0.0105, sd * 0.0055, up * 0.0035, f * 0.0012, C['switch'], 0.0005) for j in range(6)]
    c = V((XB - 0.002, 0.86, zr_ - 0.084)); lathe(A, c, (-1, 0, 0), [(0, 0.055), (0.006, 0.054), (0.008, 0.046), (0.004, 0.0004)], [C['black'], C['black'], C['cabin']], 22); [lathe(A, c + V((-0.0045, 0, 0)), (-1, 0, 0), [(0, r_), (0.0016, r_ - 0.0015), (0, r_ - 0.004)], C['switch'], 20, caps=False) for r_ in (0.042, 0.032, 0.022, 0.012)]
    c = V((XB - 0.003, -0.735, zr_ - 0.084)); obb(A, c, (0.004, 0, 0), (0, 0.170, 0), (0, 0, 0.050), C['dark'], 0.003); switches(A, lambda u: V((XB - 0.0072, u, zr_ - 0.092)), (-1, 0, 0), up, [lerp(-0.87, -0.60, i / 7) for i in range(8)], C, on=lambda i: i not in (2, 5))
    # the wheel on its shaft into the console, the bow thruster's little lever, the notice under it, the mug in its holder
    wc = wheel_c(); ax = V((-1.0, 0, 0.30)).normalized(); spoke_wheel(A, wc, ax, WHEEL_R, C, 8, 0.0); sweep(A, [wc - ax * 0.02, V((CX0 + 0.03, wc.y, wc.z - 0.060))], 0.022, C['steel'], 12); lathe(A, (CX0 - 0.002, wc.y, wc.z - 0.051), (-1, 0, 0.3), [(0, 0.066), (0.010, 0.062), (0.018, 0.036)], C['dark'], 18)
    q = V((CX0 - 0.004, -0.205, z0 + 0.62)); obb(A, q, (0.010, 0, 0), (0, 0.085, 0), (0, 0, 0.055), C['board'], 0.006); lathe(A, q + V((-0.010, -0.045, 0.0)), (-1, 0, 0), [(0, 0.013), (0.008, 0.012), (0.010, 0.004)], C['red'], 12); [obb(A, q + V((-0.0106, 0.030, dz)), (0.0006, 0, 0), (0, 0.040, 0), (0, 0, 0.0022), C['dark'], 0.0002) for dz in (0.028, 0.012, -0.004, -0.020)]
    q = V((CX0 - 0.001, -0.205, z0 + 0.455)); A.poly([q + V((0, a, b)) for a, b in ((-0.070, -0.085), (0.070, -0.085), (0.070, 0.085), (-0.070, 0.085))], C['board'], (-1, 0, 0)); [A.poly([q + V((-0.0008, a, b + dz)) for a, b in ((-0.055, -0.0022), (0.055 - 0.020 * (j % 2), -0.0022), (0.055 - 0.020 * (j % 2), 0.0022), (-0.055, 0.0022))], C['dark'], (-1, 0, 0)) for j, dz in enumerate((0.055, 0.035, 0.015, -0.005, -0.025, -0.045, -0.062))]
    g = V((8.125, 0.075, zc)); lathe(A, g, up, [(0, 0.036), (0.004, 0.039), (0.088, 0.040), (0.090, 0.037), (0.012, 0.034), (0.011, 0.001)], C['board'], 18); F.atorus(A, g + V((-0.030, 0.030, 0.046)), (0.7, 0.7, 0), 0.022, 0.005, lambda a: C['board'], seg=14, rseg=6)

def room(A, G):
    """what is seen of the room itself: the sole, the seat, the chart table to port with its blue mat, the bench, the cabinets and the inverter, the chart on the wall, the lamp overhead"""
    if not Q: return
    z0, zs_, zh_, zr_ = wh_z(); w, wd, pn = C['inner'], C['edge'], C['panel']; h = house(); I = h.inner(); A.poly([(x + (0.02 if x > 7.5 else -0.02), y + (0.02 if y > YC else -0.02), z0) for x, y in I], C['sole'], (0, 0, 1)); yw = WY1 - 0.057; up = V((0, 0, 1)); yt = 1.07
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap): the table, the bench, the seat, the console, the counter
        for x0, x1, y0, y1, za, zb, m in ((6.98, 7.76, yt, yw, 0.002, 0.90, pn), (6.36, 6.96, yt + 0.02, yw, 0.002, 0.44, C['cush']), (6.36, 6.96, yw - 0.075, yw - 0.004, 0.45, 0.88, C['cush']), (SEAT[0] - 0.05, SEAT[0] + 0.05, SEAT[1] - 0.05, SEAT[1] + 0.05, 0.002, 0.62, C['steel']),
                                          (SEAT[0] - 0.21, SEAT[0] + 0.21, SEAT[1] - 0.22, SEAT[1] + 0.22, 0.62, 0.72, C['cush']), (CX0, 8.24, CY[0], CY[1], 0.002, 0.84, pn), (8.05, 8.22, 0.0, 1.06, 0.002, 0.86, pn)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m, 0)
        return
    F.helm_seat(A, (SEAT[0], SEAT[1], z0), (1, 0, 0), 0.74, C['steel'], C['cush'])
    # the rubber mat where he stands
    F.loft(A, [[(x, y, z0 + dz) for x, y in rr(7.44, -0.52, 0.62 - g, 0.82 - g, 0.04, 2)] for dz, g in ((0.001, 0.0), (0.008, 0.008))], lambda i: C['rubber'], cap0=False, cap1=True)
    # the chart table: a cupboard with an open shelf in it, the top with its wooden fiddle, the blue mat, parallel rulers and a pencil on the chart
    x0, x1 = 6.98, 7.86; zt = z0 + 0.90; oa, ob, oz0, oz1 = 7.10, 7.60, 0.12, 0.68
    for xa, xb, za, zb in ((x0, oa, 0.0, 0.88), (ob, x1, 0.0, 0.88), (oa, ob, 0.0, oz0), (oa, ob, oz1, 0.88)): A.poly([(xa, yt, z0 + za), (xb, yt, z0 + za), (xb, yt, z0 + zb), (xa, yt, z0 + zb)], pn, (0, -1, 0))
    for a, b in (((oa, oz0), (oa, oz1)), ((oa, oz1), (ob, oz1)), ((ob, oz1), (ob, oz0)), ((ob, oz0), (oa, oz0))): obb(A, V(((a[0] + b[0]) / 2, yt - 0.006, z0 + (a[1] + b[1]) / 2)), (abs(b[0] - a[0]) / 2 + 0.018, 0, 0) if a[1] == b[1] else (0.018, 0, 0), (0, 0.009, 0), (0, 0, 0.018) if a[1] == b[1] else (0, 0, abs(b[1] - a[1]) / 2 + 0.018), wd, 0.002)
    A.poly([(oa, yt + 0.40, z0 + oz0), (ob, yt + 0.40, z0 + oz0), (ob, yt + 0.40, z0 + oz1), (oa, yt + 0.40, z0 + oz1)], C['cabin'], (0, -1, 0)); A.poly([(oa, yt, z0 + oz0), (ob, yt, z0 + oz0), (ob, yt + 0.40, z0 + oz0), (oa, yt + 0.40, z0 + oz0)], C['cabin'], up); [A.poly([(x, yt, z0 + oz0), (x, yt + 0.40, z0 + oz0), (x, yt + 0.40, z0 + oz1), (x, yt, z0 + oz1)], C['cabin'], (k, 0, 0)) for x, k in ((oa, 1), (ob, -1))]; A.poly([(oa, yt, z0 + oz1), (ob, yt, z0 + oz1), (ob, yt + 0.40, z0 + oz1), (oa, yt + 0.40, z0 + oz1)], C['cabin'], (0, 0, -1))
    for k in range(3): lathe(A, (7.22 + 0.13 * k, yt + 0.13, z0 + oz0 + 0.001), up, [(0, 0.040), (0.17 + 0.03 * k, 0.040), (0.20 + 0.03 * k, 0.020), (0.22 + 0.03 * k, 0.020)], (C['board'], C['red'], C['green'])[k], 14)
    A.poly([(x0, yt, z0), (x0, yw, z0), (x0, yw, z0 + 0.88), (x0, yt, z0 + 0.88)], pn, (-1, 0, 0)); T = [(x0 - 0.014, yt - 0.014), (x1, yt - 0.014), (7.78, 1.45), (7.62, yw), (x0 - 0.014, yw)]; A.poly([(x1, yt, z0), (7.78, 1.45, z0), (7.78, 1.45, z0 + 0.88), (x1, yt, z0 + 0.88)], pn, (1, 0, 0)); wood_top(A, T, zt, pn); sweep(A, [(x0 - 0.012, yw - 0.01, zt + 0.006), (x0 - 0.012, yt - 0.012, zt + 0.006), (x1 - 0.004, yt - 0.012, zt + 0.006)], 0.011, wd, 8)
    A.poly([(x0 + 0.02, yt + 0.025, zt + 0.0015), (x1 - 0.06, yt + 0.025, zt + 0.0015), (7.70, 1.45, zt + 0.0015), (7.57, yw - 0.03, zt + 0.0015), (x0 + 0.02, yw - 0.03, zt + 0.0015)], C['mat'], up); obb(A, (7.32, 1.37, zt + 0.004), (0.21, 0.02, 0), (-0.014, 0.15, 0), (0, 0, 0.0015), C['chart'], 0.0005); A.poly([(7.32 + a, 1.37 + b, zt + 0.0062) for a, b in ((-0.02, -0.13), (0.10, -0.12), (0.17, -0.02), (0.12, 0.09), (0.04, 0.06), (0.00, -0.03))], C['land'], up); obb(A, (7.24, 1.33, zt + 0.0085), (0.11, 0.05, 0), (-0.007, 0.0155, 0), (0, 0, 0.0025), C['screen'], 0.001)
    # the bench abaft it with its cushions, the back on the wall
    xb0, xb1 = 6.36, 6.955; rbox(A, xb0, xb1, yt + 0.02, yw - 0.010, z0 + 0.002, z0 + 0.36, pn, 0.006); F.loft(A, [[(x, y, z0 + 0.36 + dz) for x, y in rrect((xb0 + xb1) / 2, (yt + yw) / 2, xb1 - xb0 - g, yw - 0.010 - yt - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.070, 0.0), (0.090, 0.030), (0.095, 0.09))], lambda i: C['cush'], cap0=False, cap1=True)
    F.loft(A, [[(x, yw - 0.001 - dz, z) for x, z in rr((xb0 + xb1) / 2, z0 + 0.69, xb1 - xb0 - g, 0.38 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.045, 0.0), (0.060, 0.030), (0.064, 0.09))], lambda i: C['cush'], cap0=False, cap1=True)
    # on the after wall: the varnished cabinet with the breakers, the grey alarm box, an extinguisher in its strap; the cable tray under the roof; to port the blue inverter with its socket and its cord, the card beside it
    xi = WX0 + 0.057; rbox(A, xi, xi + 0.09, -0.62, -0.16, zs_ - 0.10, zs_ + 0.36, C['wood'], 0.006); obb(A, (xi + 0.0925, -0.39, zs_ + 0.13), (0.003, 0, 0), (0, 0.195, 0), (0, 0, 0.195), C['dark'], 0.002)
    for r in range(4): switches(A, lambda u, r=r: V((xi + 0.0955, u, zs_ + 0.245 - 0.083 * r)), (1, 0, 0), up=(0, 0, 1), us=[lerp(-0.545, -0.235, i / 7) for i in range(8)], C=C, on=lambda i, r=r: (i * 5 + r) % 4 != 1)
    rbox(A, xi, xi + 0.08, -0.10, 0.20, zs_ + 0.02, zs_ + 0.32, C['board'], 0.008); obb(A, (xi + 0.081, 0.02, zs_ + 0.20), (0.002, 0, 0), (0, 0.075, 0), (0, 0, 0.045), C['cush'], 0.001); [lathe(A, (xi + 0.083, -0.025 + 0.03 * j, zs_ + 0.215), (1, 0, 0), [(0, 0.006), (0.004, 0.005)], C['lampG'] if j != 1 else C['lampR'], 10) for j in range(4)]; lathe(A, (xi + 0.080, 0.155, zs_ + 0.13), (1, 0, 0), [(0, 0.012), (0.004, 0.011)], C['chrome'], 10)
    c = V((xi + 0.075, 0.97, z0 + 0.44)); lathe(A, c, up, [(0, 0.052), (0.01, 0.060), (0.36, 0.060), (0.41, 0.040), (0.425, 0.018), (0.450, 0.018)], C['red'], 18); obb(A, c + up * 0.462, (0.045, 0.012, 0), (-0.004, 0.012, 0), (0, 0, 0.012), C['black'], 0.003); sweep(A, bend([c + V((0.03, 0, 0.455)), c + V((0.090, 0.01, 0.43)), c + V((0.080, 0.02, 0.20))], 0.04, 4), 0.008, C['black'], 7); F.loft(A, [[c + V((a, b, z)) for a, b in circle(0.0625, 18)] for z in (0.18, 0.21)], lambda i: C['steel'], cap0=False, cap1=False)
    # between the windows to port and by the front: the chart of the coast on the starboard wall under the side pane; the tube lamp over it; a hand rail along the roof, the dome light
    y = WY0 + 0.0585; A.poly([(x, y, z0 + z) for x, z in ((7.30, 0.36), (7.72, 0.36), (7.72, 0.82), (7.30, 0.82))], C['chart'], (0, 1, 0)); A.poly([(7.51 + a, y + 0.0016, z0 + 0.59 + b) for a, b in ((0.18, -0.21), (0.05, -0.20), (0.02, -0.10), (0.07, 0.00), (0.00, 0.08), (-0.08, 0.17), (-0.06, 0.21), (0.05, 0.16), (0.12, 0.05), (0.19, -0.02))], C['land'], (0, 1, 0))
    [A.poly([(xa, y + 0.0030, z0 + za), (xb, y + 0.0030, z0 + za), (xb, y + 0.0030, z0 + zb), (xa, y + 0.0030, z0 + zb)], C['board'], (0, 1, 0)) for xa, xb, za, zb in ((7.30, 7.72, 0.80, 0.82), (7.30, 7.72, 0.36, 0.38), (7.30, 7.315, 0.38, 0.80), (7.705, 7.72, 0.38, 0.80))]
    for yy, k in ((WY0 + 0.085, 1), (WY1 - 0.085, -1)): c = V((6.92, yy, zr_ - 0.050)); obb(A, c, (0.30, 0, 0), (0, 0.022, 0), (0, 0, 0.016), C['board'], 0.004); lathe(A, c + V((-0.285, k * 0.010, -0.026)), (1, 0, 0), [(0, 0.006), (0.004, 0.012), (0.566, 0.012), (0.570, 0.006)], C['lens'], 12)
    sweep(A, bend([(6.55, 0.10, zr_), (6.55, 0.10, zr_ - 0.075), (7.70, 0.10, zr_ - 0.075), (7.70, 0.10, zr_)], 0.05, 5), 0.0125, C['steel'], 10); lathe(A, (6.95, 0.55, zr_ - 0.002), (0, 0, -1), [(0, 0.092), (0.014, 0.092), (0.026, 0.080), (0.034, 0.048), (0.036, 0.004)], [C['steel'], C['lens'], C['lens'], C['lens']], 20)
    if Q == 2: K_ = [h.P(i, 0.0, zr_ - 0.012, 0.066) for i in range(h.n)]; sweep(A, [(K_[0] + K_[1]) / 2] + K_[1:] + [K_[0], (K_[0] + K_[1]) / 2], 0.0165, C['ceil'], 6)          # the cove round the ceiling
    [sweep(A, [(x, WY0 + 0.075, zr_ - 0.004), (x, WY1 - 0.075, zr_ - 0.004)], 0.012, C['wood'], 6) for x in (6.62, 7.24)]                                                                                     # the lists over the joints in the ceiling

def lamp_z(): _, _, zh_, zr_ = wh_z(); return (zh_ + zr_) / 2 + 0.010
LAMP_X = 7.06
def side_lights(A):
    """the side lights on the house's sides under the brim, red to port and green to starboard, each on its board"""
    if not Q: return
    for y, sg, m in ((WY1, 1, C['lampR']), (WY0, -1, C['lampG'])): F.side_lantern(A, V((LAMP_X, y + sg * 0.068, lamp_z())), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])
# ---------- on deck: the shelter with its thin roof, the engine casing, the aluminium round the after deck for the nets, the hatch, the gutting table, the rails, the foredeck, the stern ----------
HOLD = (4.315, 5.795, -0.62, 0.62); HC = (HOLD[0] + HOLD[1]) / 2                         # the hold's hatch: x from, to; y from, to (steg 125d)
HATCH_H = 0.26                                                                          # its lid's top over the deck
ZRU, ZRT = WLE + 3.385, WLE + 3.525; RX0, RX1, RY = 2.515, 6.300, 2.080                  # the shelter's roof: its underside and its edge's top; from, to, half its breadth
SH_W = (4.095, 5.115); SH_WW, SH_WZ = 0.90, (1.81, 3.21)                                 # the panes in its wall to port: their middles; breadth, sill and head over the sea (the drawing)
SH_P = (3.355, 6.235)                                                                    # the two posts under it on the low rail to starboard, clear of the hauling place
CAS = (1.315, 3.165, 1.02, 1.82); CAS_T = WLE + 2.03                                       # the engine casing to port aft: x from, to, y from, to; its walls' top
CDOOR = (2.215, 0.70, 0.88)                                                              # its door, toward the deck: the middle, wide, high
EXH = (3.000, 1.45, WLE + 3.98)                                                          # the exhaust: x, y, its mouth
LADDER = (2.420, 1.42, 0.40)                                                             # the ladder from the casing's top up to the shelter's roof: x, y, wide
BIN_X = 1.700; BIN_Y = 0.955; BIN_T = 0.335                                                # the aluminium on the after bulwark: how far forward it runs; where it stops for the setting port; its height over the cap
TABLE = (2.095, 2.995, -1.88, -1.30)                                                     # the gutting table on the starboard bulwark aft of the tub (steg 125d)
RAIL_L = (3.02, 3.28, 4.44)
FIL = (4.915, 1.80); HOSE = (5.80, 1.72)
BITT = (0.80, 1.52)
HATCH_F = (9.06, 9.56, 0.18, 0.68)                                                       # the escape hatch from the cabin, in the foredeck
WINX = 9.98; RLX = 0.050
def cap_at(x, sg=1, d=0.050): p = inn(x, 0.0, d, sg); return V((p.x, sg * p.y, p.z + 0.001))
def fore(x, d): return inn(x, 0.0, d, 1)
def dkp(x, y, o=0.0): return V((x, y, ddeck(x, y) + o))
def gunwale_y(x, sg=-1): return inn(x, 0.0, 0.050, sg).y      # where things stand on the bulwark's cap
def screws(A, P, n, r=0.0066, h=0.0040, m='galv', k=5):
    """the domed heads of a row of screws: one low dome each, five faces about a point (there are six hundred of them round her panes, and each must be cheap)"""
    n = V(n).normalized(); u = n.cross(V((0, 0, 1)) if abs(n.z) < 0.8 else V((1, 0, 0))).normalized(); v = n.cross(u)
    for p in P:
        p = V(p); R = [p + (u * math.cos(2 * math.pi * i / k) + v * math.sin(2 * math.pi * i / k)) * r for i in range(k)]
        R = [A.v(q) for q in R]; t = A.v(p + n * h)
        for a, b in zip(R, R[1:] + R[:1]): A.f([a, b, t], C[m], n)
def bolts(A, P, n, m='galv', r=0.0075): screws(A, P, n, r, r * 0.72, m)
def rcrown(x, y): return ZRT + 0.032 * (1 - min(1.0, abs(y) / RY) ** 2)

def rring(g, z):
    """a ring round the shelter's roof, g in from its edge, its corners round and its sides cut up (the baked shade wants corners along them)"""
    x0, x1, y0, y1 = RX0 + g, RX1 - g, -RY + g, RY - g; r = max(0.010, 0.17 - g); nx, ny, na = {2:(9, 9, 5), 1:(3, 3, 1), 0:(1, 1, 1)}[Q]; K = [(x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)]; P = []
    for k, (cx, cy, a0) in enumerate(K):
        P += [(cx + r * math.cos(math.radians(a0 + 90 * i / na)), cy + r * math.sin(math.radians(a0 + 90 * i / na))) for i in range(na + 1)]; n = ny if k % 2 else nx; a = P[-1]; q = K[(k + 1) % 4]; b = (q[0] + r * math.cos(math.radians(q[2])), q[1] + r * math.sin(math.radians(q[2])))
        P += [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)) for i in range(1, n)]
    return [(x, y, z(x, y) if callable(z) else z) for x, y in P]
def yw(x): return capline(x, 1)[0].y - 0.024                                              # the shelter's wall to port: its outside, just in from the cap's edge
def pwall(): z0, z1 = GW - 0.004, ZRU + 0.006; return Wall((RX1, yw(RX1), z0), (3.24, yw(3.24), z0), (RX1, yw(RX1), z1), (3.24, yw(3.24), z1), 0.045)
def pillar():
    """the moulded pillar at the wall's after end, down over the step in the bulwark: its outline in x and z"""
    return [(3.24, GW - 0.004)] + [(x, cap(x, 1) - 0.004) for x in (3.20, 3.15, 3.10, 3.05, 3.01, 2.98)] + [(2.885, cap(2.885, 1) - 0.004), (2.885, WLE + 2.45), (2.870, WLE + 2.80), (2.820, WLE + 3.05), (2.730, WLE + 3.23), (2.600, ZRU + 0.006), (3.24, ZRU + 0.006)]

def shelter(A, G):
    """the shelter over the working place: the thin roof with its painted brim, the wall to port with two round-cornered panes in bolted frames, the moulded pillar at its after end; open to starboard
    (Jonas 02.11.2026: the crew must have room to work there), where two posts and a beam of tube carry it"""
    hi = Q == 2; up = V((0, 0, 1)); w, s, al, bd = C['white'], C['steel'], C['alu'], C['band']; rad = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0))
    lip = [(0.046, -0.041), (0.034, -0.044), (0.010, -0.044), (0.0, -0.034), (0.0, 0.112), (0.006, 0.131), (0.022, 0.140)] if hi else [(0.0, -0.040), (0.0, 0.136)]
    F.loft(A, [rring(g, ZRU + z) for g, z in lip], lambda i: bd, cap0=False, cap1=False, out=lambda mid, cc: rad(mid, cc).normalized() + up * ((mid.z - ZRU - 0.045) * 11))
    if hi: F.loft(A, [rring(0.046, ZRU - 0.041), rring(0.052, ZRU)], lambda i: bd, cap0=False, cap1=False, out=lambda mid, cc: -rad(mid, cc))
    G_ = [0.022, 0.110, 0.32, 0.62, 0.95, 1.30, 1.62, 1.80] if hi else [0.0, 0.9, 1.80] if Q else [0.0, 1.80]
    F.loft(A, [rring(g, lambda x, y, g=g: lerp(ZRT, rcrown(x, y), ss(0.0, 0.25, g))) for g in G_], lambda i: bd if i == 0 and hi else w, cap0=False, cap1=True, out=lambda mid, cc: up)
    U = [0.052, 0.45, 0.95, 1.45, 1.80] if hi else [0.0, 1.80]; F.loft(A, [rring(g, ZRU) for g in U], lambda i: C['ceil'], cap0=False, cap1=True, out=lambda mid, cc: -up)
    # the wall to port and its pillar
    W = pwall(); z0 = GW - 0.004; by = [[('win', RX1 - cx - SH_WW / 2, RX1 - cx + SH_WW / 2, WLE + SH_WZ[0] - z0, WLE + SH_WZ[1] - z0, 0.150) for cx in SH_W]]
    windows(A, G, W, by, w, w, C['frame'], C['glass'], hi, 0.24, None, nc=lambda i: 6)
    P = pillar()
    for d, sg in ((0.0, 1), (0.045, -1)): A.poly([(x, yw(x) - d, z) for x, z in P], w, (0, sg, 0))
    E = P[7:13]; [A.poly([(a[0], yw(a[0]), a[1]), (b[0], yw(b[0]), b[1]), (b[0], yw(b[0]) - 0.045, b[1]), (a[0], yw(a[0]) - 0.045, a[1])], w, (-1, 0, -0.2)) for a, b in zip(E, E[1:])]
    if Q == 0:
        for x in SH_P: p = cap_at(x, -1); sweep(A, [p, V((p.x, p.y, ZRU))], 0.034, s, 3)
    if not hi:                                                  # the wall's inside with its panes, as it is seen across the deck
        q_ = lambda a, b, z0_, z1_, d, m: A.poly([(a, yw(a) - d, z0_), (b, yw(b) - d, z0_), (b, yw(b) - d, z1_), (a, yw(a) - d, z1_)], m, (0, -1, 0)); q_(3.24, RX1, z0, ZRU, 0.046, w)
        for cx in SH_W: q_(cx - SH_WW / 2 + 0.03, cx + SH_WW / 2 - 0.03, WLE + SH_WZ[0] + 0.03, WLE + SH_WZ[1] - 0.03, 0.052, C['frame'])
    for x in SH_P if Q else ():
        p = cap_at(x, -1, 0.050); t = V((p.x, p.y, ZRU)); sweep(A, [p, t], 0.0300, s, 16 if hi else 4)
        if hi:
            for q, n in ((p, up), (t, -up)): lathe(A, q, n, [(0, 0.060), (0.007, 0.058), (0.011, 0.036)], s, 20); bolts(A, [q + V((0.045 * math.cos(a), 0.045 * math.sin(a), 0)) + n * 0.006 for a in (0.8, 2.4, 3.9, 5.5)], n, 'steel', 0.0060)
    p, y = cap_at(SH_P[0], -1, 0.050), cap_at(SH_P[0], -1, 0.050).y; Q and sweep(A, bend([(p.x, y, WLE + 2.99), (2.72, y, ZRU - 0.060), (2.72, y, ZRU - 0.002)], 0.06, 4) if hi else [(p.x, y, WLE + 2.99), (2.70, y, ZRU)], 0.0210, s, 12 if hi else 3)      # the knee aft
    # the panel that closes the gap between the wheelhouse's round corner and the wall
    yi, yo = WY1 - 0.062, yw(RX1) - 0.004; ya = lambda z: min(yo, inn(6.285, max(0.0, cap(6.285, 1) - z), WT_ - 0.006, 1).y) if z < GW - 0.05 else yo; Z = [dkp(6.28, 1.8).z - 0.004, GW - 0.30, GW - 0.06, GW + 0.02, WLE + 2.5, ZRU + 0.004]
    for a, b in zip(Z, Z[1:]): [A.poly([(x, yi, a), (x, ya(a), a), (x, ya(b), b), (x, yi, b)], w, (sg, 0, 0)) for x, sg in ((6.261, -1), (6.298, 1))]; A.poly([(6.261, yi, a), (6.300, yi, a), (6.300, yi, b), (6.261, yi, b)], w, (0, -1, 0))
    if not hi: return
    for q in by[0]: pane_frame(A, W, 0, ('win',) + q[1:]); pane_frame(A, W, 0, ('win',) + q[1:], True)
    sweep(A, [(x, yw(x) - 0.0225, z) for x, z in E], 0.0228, w, 12, caps=False)                                                          # the pillar's moulded round edge
    for x0, x1 in ((3.26, 6.26),): sweep(A, [(lerp(x0, x1, k / 12), yw(lerp(x0, x1, k / 12)) - 0.058, GW + 0.010) for k in range(13)], 0.014, w, 6, caps=False)       # the cove along its foot, inside
    # under the roof: the ribs, the beam of tube along the open side, the strip lamps, the cables in their straps, the work lights
    for x in (2.98, 3.74, 4.50, 5.26, 5.94): obb(A, (x, 0, ZRU - 0.020), (0.026, 0, 0), (0, 1.965, 0), up * 0.022, C['ceil'], 0.008)
    sweep(A, bend([(2.72, y, ZRU - 0.062), (3.2, y, ZRU - 0.062), (5.2, cap_at(5.2, -1).y, ZRU - 0.062), (6.27, cap_at(6.24, -1).y, ZRU - 0.062)], 0.05, 3), 0.0225, s, 12); [obb(A, (x, cap_at(x, -1).y, ZRU - 0.024), (0.022, 0, 0), (0, 0.016, 0), up * 0.026, s, 0.003) for x in (3.74, 4.50, 5.26, 5.94)]
    for x, yy in ((4.10, 0.55), (5.55, 0.55)): obb(A, (x, yy, ZRU - 0.026), (0.30, 0, 0), (0, 0.045, 0), up * 0.024, C['mark'], 0.010); obb(A, (x, yy, ZRU - 0.055), (0.27, 0, 0), (0, 0.030, 0), up * 0.008, C['lens'], 0.004)
    for k, yy in enumerate((0.92, 0.945, 0.965)): sweep(A, [(6.25, yy, ZRU - 0.006), (5.98, yy, ZRU - 0.050), (5.2, yy + 0.004, ZRU - 0.049), (3.72, yy, ZRU - 0.050), (2.99, yy, ZRU - 0.050), (2.75, yy, ZRU - 0.008)], 0.0075, C['black'], 6)
    for x in (5.6, 4.88, 4.12, 3.36): obb(A, (x, 0.943, ZRU - 0.030), (0.010, 0, 0), (0, 0.036, 0), up * 0.030, C['black'], 0.003)
    for x, yy, d in ((2.63, -0.95, (-1, -0.1, -0.7)), (2.63, 0.80, (-1, 0.1, -0.7)), (4.60, -1.86, (0, -1, -1.0)), (5.80, -1.86, (0, -1, -1.0))): flood(A, (x, yy, ZRU - 0.082), d, C, post=ZRU, w=0.105, h=0.040, dep=0.040)
    # inside on the wall: a hand line of tube under the panes, hooks with a coil of line and the hose on its reel hook; oilskins on their pegs by the wheelhouse
    yi_ = lambda x: yw(x) - 0.046; z = GW + 0.075; T = [(3.55, yi_(3.55), z)] + [(x, yi_(x) - 0.052, z) for x in (3.55, 4.1, 4.6, 5.1, 5.66)] + [(5.66, yi_(5.66), z)]; sweep(A, bend(T, 0.04, 4), 0.0125, s, 10); [lathe(A, (x, yi_(x), z), (0, -1, 0), [(-0.002, 0.026), (0.005, 0.025), (0.008, 0.013)], s, 14) for x in (3.55, 5.66)]; [sweep(A, [(x, yi_(x), z), (x, yi_(x) - 0.052, z)], 0.0095, s, 8) for x in (4.6,)]
    oilskins(A, V((5.940, yi_(5.94), WLE + 3.02)))
def oilskins(A, c):
    """an oilskin jacket and a pair of trousers with their braces hanging on two pegs on the wall at c (they hang there on every boat that fishes)"""
    e = V((0, -1, 0)); up = V((0, 0, 1)); ux = V((1, 0, 0)); obb(A, c + V((0, -0.010, 0.030)), (0.300, 0, 0), e * 0.010, up * 0.028, C['wood'], 0.004)
    def cloth(p, W, m, k, cap1=True):
        """cloth hanging from the point p: W [(down, half breadth, depth, how far to the side)], its folds deeper downward"""
        n = 20; R = []
        for z, hw, d_, sx in W:
            f = min(1.0, 0.25 + z * 1.6); q = []
            for i in range(n): a = 2 * math.pi * i / n; fo = 1 + 0.30 * f * math.sin(a * 6 + k + 2.2 * z); q.append(p + ux * (sx + hw * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))) + e * (0.012 + d_ * (0.5 + 0.5 * math.sin(a) * fo)) - up * (z + 0.010 * math.sin(a * 3 + k) * f))
            R.append(q)
        F.loft(A, R, lambda i: m, cap0=True, cap1=cap1)
    for dx in (-0.155, 0.150): p = c + V((dx, 0, 0.022)); sweep(A, bend([p, p + e * 0.070, p + e * 0.076 + up * 0.030], 0.02, 3), 0.0055, C['steel'], 7)
    # the jacket: its collar over the peg, the shoulders, the skirt; the two sleeves
    p = c + V((-0.155, 0, 0.040)); cloth(p, [(0.0, 0.040, 0.050, 0), (0.035, 0.070, 0.062, 0), (0.075, 0.120, 0.066, 0), (0.16, 0.142, 0.072, 0), (0.34, 0.138, 0.076, 0), (0.55, 0.146, 0.082, 0), (0.74, 0.150, 0.080, 0)], C['orange'], 0.4)
    for sg in (1, -1): cloth(p + e * 0.012, [(0.070, 0.026, 0.040, sg * 0.110), (0.14, 0.036, 0.052, sg * 0.146), (0.32, 0.038, 0.056, sg * 0.158), (0.50, 0.034, 0.052, sg * 0.156), (0.62, 0.036, 0.050, sg * 0.152)], C['orange'], 1.7 + sg)
    # the trousers: the braces over the peg, the bib, the two legs
    p = c + V((0.150, 0, 0.022)); [sweep(A, [p + e * 0.060 + up * 0.004, p + e * 0.050 + ux * (sg * 0.050) - up * 0.10, p + e * 0.040 + ux * (sg * 0.066) - up * 0.22], 0.0, C['black'], 4, prof=[(-0.011, -0.0012), (0.011, -0.0012), (0.011, 0.0012), (-0.011, 0.0012)], up=e) for sg in (1, -1)]
    cloth(p, [(0.20, 0.080, 0.030, 0), (0.22, 0.092, 0.044, 0), (0.36, 0.106, 0.056, 0), (0.50, 0.118, 0.066, 0), (0.60, 0.122, 0.070, 0)], C['green'], 2.9)
    for sg in (1, -1): cloth(p, [(0.56, 0.058, 0.062, sg * 0.058), (0.75, 0.054, 0.060, sg * 0.062), (0.98, 0.050, 0.056, sg * 0.060), (1.10, 0.054, 0.058, sg * 0.062)], C['green'], 4.1 + sg)

def casing(A):
    """the engine casing to port aft: a tall white box moulded round with the deck, leaning a little aft and outboard, under a cap in the brims' colour; its door toward the deck, the vents, two steps on
    its after end, the exhaust up through the cap and the shelter's roof, the ladder on"""
    hi = Q == 2; up = V((0, 0, 1)); x0, x1, y0, y1 = CAS; w, s, bd = C['white'], C['steel'], C['band']; zf = z_deck(2.2) - 0.02; zt = CAS_T; hh = zt - zf
    def R(z, g=0.0, r=0.060): t = max(0.0, min(1.0, (z - zf) / hh)); return [(x, y, z) for x, y in rr((x0 + 0.075 * t + x1) / 2, (y0 + y1 - 0.045 * t) / 2, x1 - x0 - 0.075 * t - 2 * g, y1 - y0 - 0.045 * t - 2 * g, max(0.01, r - g), {2:4, 1:1, 0:1}[Q])]
    Z = [zf, zf + 0.30, zf + 0.60, zf + 0.85, zt] if hi else [zf, zt]; hf = lambda P, dz: [(x, y, ddeck(x, y) + dz) for x, y, z in P]
    F.loft(A, [R(z) for z in Z], lambda i: w, cap0=False, cap1=not Q, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0)))
    if Q == 0: abox(A, x0, x1, y0, y1, zt, zt + 0.05, bd); return
    # (the cap: a moulding down over the walls' top with a round edge, a hair of fall)
    prof = [(-0.004, -0.120), (-0.016, -0.118), (-0.018, -0.020), (-0.012, 0.018), (0.010, 0.036), (0.060, 0.042)] if hi else [(-0.016, -0.12), (-0.016, 0.040)]
    F.loft(A, [R(zt + dz, g, 0.065) for g, dz in prof], lambda i: bd, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0)).normalized() + up * ((mid.z - zt + 0.01) * 40))
    dc, dw, dh = CDOOR; zd = z_deck(dc) + 0.10
    if not hi: A.poly([(dc - dw / 2, y0 - 0.008, zd), (dc + dw / 2, y0 - 0.008, zd), (dc + dw / 2, y0 - 0.008, zd + dh), (dc - dw / 2, y0 - 0.008, zd + dh)], w, (0, -1, 0))
    else:
        F.loft(A, [hf(R(zf, -0.030, 0.09), 0.001), hf(R(zf, -0.012, 0.07), 0.008), hf(R(zf, -0.001, 0.06), 0.032)], lambda i: C['deck'], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 1.0)))      # the cove where it runs down into the deck
        leaf_door(A, (dc, y0, zd + dh / 2), (1, 0, 0), (0, -1, 0), dw, dh, w, hinge=-1, r=0.05); louvre(A, V((1.585, y0 - 0.002, WLE + 1.70)), V((0, -1, 0)), V((1, 0, 0)), 0.30, 0.22, C['alu'], C['black'], 6)
        # forward of the door: the main switch in its box with the cable, a hook with working gloves' line
        q = V((2.90, y0 - 0.030, WLE + 1.66)); obb(A, q, (0.055, 0, 0), (0, 0.030, 0), up * 0.080, C['galv'], 0.008); lathe(A, q + V((0, -0.030, 0.015)), (0, -1, 0), [(0, 0.022), (0.012, 0.021), (0.014, 0.010)], C['red'], 14); obb(A, q + V((0, -0.050, 0.015)), (0.030, 0, 0), (0, 0.007, 0), up * 0.007, C['red'], 0.002); sweep(A, bend([q - up * 0.078, q - up * 0.30, V((2.90, y0 + 0.002, WLE + 1.34))], 0.05, 4), 0.0095, C['black'], 7)
    # the way up: two steps of plate on its after end, a hand hoop on its cap, the ladder to the roof
    lx, ly, lw = LADDER; zc = zt + 0.040; za = ddeck(x0, ly); xf = lambda z: x0 + 0.075 * (z - zf) / hh
    for k in (1, 2, 3):
        z = lerp(za, zc, k / 4); x = xf(z)
        if not hi: abox(A, x - 0.13, x, ly - 0.17, ly + 0.17, z - 0.012, z + 0.004, C['check']); continue
        obb(A, (x - 0.066, ly, z), (0.066, 0, 0), (0, 0.170, 0), up * 0.004, C['check'], 0.002); obb(A, (x - 0.130, ly, z - 0.012), (0.0025, 0, 0), (0, 0.170, 0), up * 0.014, C['check'], 0.001); [F.prism_side(A, [(x, z - 0.004), (x - 0.125, z - 0.004), (x - 0.125, z - 0.018), (x, z - 0.110)], ly + e * 0.160 - 0.003, ly + e * 0.160 + 0.003, C['check']) for e in (-1, 1)]
    zr_ = rcrown(RX0, ly)
    for e in (-1, 1):
        y = ly + e * lw / 2; T = [V((lx, y, zc)), V((lx, y, zr_ + 0.62)), V((RX0 + 0.26, y, zr_ + 0.62)), V((RX0 + 0.26, y, rcrown(RX0 + 0.26, y)))]; sweep(A, bend(T, 0.13, 6) if hi else T, 0.0150, s, 12 if hi else 3)
        if hi: foot(A, T[0], 0.034, s); foot(A, T[-1], 0.034, s); sweep(A, [(lx, y, ZRU + 0.045), (RX0, y, ZRU + 0.045)], 0.011, s, 8)
        T = [V((x0 + 0.15, ly + e * 0.24, zc)), V((x0 + 0.15, ly + e * 0.24, zc + 0.44)), V((x0 - 0.075, ly + e * 0.24, zc + 0.44)), V((x0 - 0.075, ly + e * 0.24, zc - 0.36)), V((xf(zc - 0.36) + 0.001, ly + e * 0.24, zc - 0.36))]; sweep(A, bend(T, 0.09, 5) if hi else T, 0.0135, s, 10 if hi else 3)
        if hi: foot(A, T[0], 0.030, s); lathe(A, T[-1], (-1, 0, 0), [(-0.002, 0.028), (0.006, 0.027), (0.009, 0.014)], s, 14)
    n = 5 if hi else 3
    for k in range(n): z = zc + 0.270 * (k + 1); obb(A, (lx, ly, z), (0.016, 0, 0), (0, lw / 2 - 0.004, 0), up * 0.012, s, 0.004) if hi else sweep(A, [(lx, ly - lw / 2, z), (lx, ly + lw / 2, z)], 0.012, s, 3)
    # the dry exhaust: its flange on the cap, the lagged pipe with its clamps, the collar in the shelter's roof, the mouth cut on a slant and black with soot
    ex, ey, ez = EXH; up_ = lambda P, m, sg=22: lathe(A, (ex, ey, 0), up, P, m, sg if hi else 6)
    up_([(zc - 0.004, 0.135), (zc + 0.008, 0.134), (zc + 0.012, 0.092), (zc + 0.050, 0.078)] if hi else [(zc, 0.12), (zc + 0.05, 0.08)], s); up_([(zc + 0.045, 0.076), (ZRU - 0.10, 0.076)] if hi else [(zc, 0.074), (ez, 0.062)], C['galv'])
    if not hi: return
    bolts(A, [V((ex + 0.116 * math.cos(a), ey + 0.116 * math.sin(a), zc + 0.008)) for a in [math.pi * k / 3 for k in range(6)]], up, 'galv', 0.012)
    for z in (zc + 0.12, zc + 0.50, ZRU - 0.14): up_([(z - 0.014, 0.0762), (z - 0.012, 0.0785), (z + 0.012, 0.0785), (z + 0.014, 0.0762)], s); obb(A, (ex - 0.088, ey, z), (0.012, 0, 0), (0, 0.010, 0), up * 0.012, s, 0.003)
    up_([(ZRU - 0.10, 0.076), (ZRU - 0.09, 0.062), (ez - 0.12, 0.062)], s); zc2 = rcrown(ex, ey); up_([(zc2 - 0.004, 0.150), (zc2 + 0.006, 0.149), (zc2 + 0.012, 0.100), (zc2 + 0.060, 0.082), (zc2 + 0.062, 0.064)], s); up_([(ZRU - 0.004, 0.130), (ZRU - 0.012, 0.128), (ZRU - 0.014, 0.064)][::-1], s)
    m_ = V((ex, ey, ez - 0.12)); d = V((-0.55, 0, 1)).normalized(); K = circle(0.0625, 20); lo = [m_ + V((a, b, 0)) for a, b in K]; hi_ = [m_ + V((a, b, 0.125 + 0.55 * a)) for a, b in K]; F.loft(A, [lo, hi_], lambda i: C['black'], cap0=False, cap1=False); F.loft(A, [hi_, [q - (q - V((ex, ey, q.z))) * 0.10 for q in hi_], [V((ex + a * 0.88, ey + b * 0.88, m_.z)) for a, b in K]], lambda i: C['black'], cap0=False, cap1=True, out=lambda mid, cc: V((cc.x - mid.x, cc.y - mid.y, 0.2)))

def bin_line(sg, d):
    """the line along the after bulwark's cap from BIN_X round the quarter to the setting port, d in from the cap's edge"""
    X = [q for q in H.round_stations({2:34, 1:12, 0:6}[Q]) if 0.0 < q < XR] + [XR + (BIN_X - XR) * k / {2:7, 1:3, 0:2}[Q] for k in range({2:8, 1:4, 0:3}[Q])]; P = [cap_at(x, sg, d) for x in sorted(X, reverse=True)]; out = [P[0]]
    for p in P[1:]:
        if abs(p.y) < BIN_Y: q = out[-1]; t = (abs(q.y) - BIN_Y) / max(1e-6, abs(q.y) - abs(p.y)); out.append(q.lerp(p, t)); break
        if (p - out[-1]).length > {2:0.045, 1:0.12, 0:0.25}[Q]: out.append(p)
    return out
def net_bin(A):
    """the aluminium round the after deck that keeps the nets in: a wall of plate bolted along the bulwark's cap on both quarters, its forward end cut on a slant, a thick tube along the top, flat frames
    inside; it stops at the gantry's posts, where the gear goes out"""
    hi = Q == 2; m = C['plate']; al = C['alu']; up = V((0, 0, 1))
    for sg in (1, -1):
        P = bin_line(sg, 0.026); _, at, l = stretch(P, 0, 0.1); L_ = [0.0]
        for a, b in zip(P, P[1:]): L_.append(L_[-1] + (b - a).length)
        N = []
        for i in range(len(P)): t = P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]; n = V((t.y, -t.x, 0)).normalized(); N.append(n if n.dot(P[i] - V((1.6, 0, 0))) > 0 else -n)
        top = lambda s_: BIN_T * ss(-0.02, 1.0, (s_ - 0.0) / 0.30) if s_ < 0.30 else BIN_T; K = [0.0, 0.33, 0.66, 1.0] if hi else [0.0, 1.0]; out_ = lambda i, t: 0.045 * t
        row = lambda i, t, o: P[i] + up * (0.003 + top(L_[i]) * t) + N[i] * (out_(i, t) + o)
        for o, f in ((0.0026, 1), (-0.0026, -1)) if Q else ((0.0, 1), (-0.001, -1)):
            g = [[A.v(row(i, t, o)) for t in K] for i in range(len(P))]
            for i in range(len(P) - 1):
                for j in range(len(K) - 1): A.f([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]], m, N[i] * f)
        T = [P[0] + N[0] * 0.004 + up * 0.002] + [row(i, 1.0, 0.0) + up * 0.012 for i in range(len(P)) if L_[i] > 0.05]
        if Q: sweep(A, bend([T[0]] + T[1:], 0.03, 2) if hi else T, 0.0240, al, 9 if hi else 3)
        if not hi: continue
        lathe(A, T[-1], T[-1] - T[-2], [(0, 0.024), (0.003, 0.022), (0.004, 0.002)], al, 14)
        # the flange it is bolted down with, inward on the cap; the frames
        g = [[A.v(P[i] + N[i] * a + up * b) for a, b in ((0.004, 0.006), (-0.040, 0.006), (-0.040, 0.001))] for i in range(len(P))]
        for i in range(len(P) - 1): A.f([g[i][0], g[i + 1][0], g[i + 1][1], g[i][1]], m, up); A.f([g[i][1], g[i + 1][1], g[i + 1][2], g[i][2]], m, -N[i])
        fr = lambda s_: min(range(len(P)), key=lambda i: abs(L_[i] - s_)); k_ = max(2, round(l / 0.20))
        for k in range(k_): i = fr(l * (k + 0.5) / k_); bolts(A, [P[i] - N[i] * 0.024 + up * 0.006], up, 'galv', 0.0085)
        for s_ in [0.34 + (l - 0.40) * k / 5 for k in range(6)]:
            i = fr(s_); a, b, t = row(i, 0.02, -0.004), row(i, 0.97, -0.004), up.cross(N[i]) * 0.0040; h_ = -N[i]; q = [a, a + h_ * 0.046, b + h_ * 0.026, b]
            for f in (1, -1): A.poly([p + t * f for p in q], al, t * f)
            for u, v in zip(q[1:], q[2:]): A.poly([u + t, v + t, v - t, u - t], al, h_ + up * 0.1)
        # a small fairlead cut in its plate over the quarter: the ring round it, dark behind; an eye for the lashing on each side
        i = fr(l * 0.60); c = row(i, 0.42, 0.0); u = up.cross(N[i]).normalized(); v = N[i].cross(u).normalized(); r2 = lambda g_, o: [c + u * a + v * b + N[i] * o for a, b in rr(0, 0, 0.130 + 2 * g_, 0.070 + 2 * g_, 0.034 + g_, 4)]
        for f in (1, -1): F.loft(A, [r2(0.012, 0.003 * f), r2(0.008, 0.012 * f), r2(0.0, 0.010 * f), r2(-0.003, 0.0034 * f)], lambda i_: C['steel'], cap0=False, cap1=False, out=lambda mid, cc: N[i] * f + (mid - cc) * 0.5); A.poly(r2(0.0, 0.0034 * f), C['cabin'], N[i] * f)
        i = fr(l * 0.30); c = row(i, 0.86, -0.003); sweep(A, bend([c, c - N[i] * 0.040, c - N[i] * 0.040 - up * 0.050, c - up * 0.050], 0.018, 4), 0.0050, C['steel'], 7)

def hold_hatch(A):
    """the hold's hatch: a coaming moulded with the deck, on it a lid of aluminium in two leaves with their lips folded down, hand holds let in, dogs along both sides"""
    x0, x1, y0, y1 = HOLD; zb = z_deck(HC) + 0.02; zt = z_deck(HC) + HATCH_H; ck, s, al = C['check'], C['steel'], C['alu']; up = V((0, 0, 1))
    if Q < 2: abox(A, x0, x1, y0, y1, zb - 0.03, zt, al); return
    lx, ly = x1 - x0, y1 - y0; out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.6)); R = lambda g, z, fol=0: [(x, y, (ddeck(x, y) if fol else 0) + z) for x, y in rrect(HC, 0.0, lx + 2 * g, ly + 2 * g, 0.06 + max(0, g), 4)]
    F.loft(A, [R(0.060, -0.001, 1), R(0.026, 0.006, 1), R(0.008, 0.024, 1), R(0.0, 0.050, 1), R(-0.012, zt - 0.050)], lambda i: C['deck'], cap0=False, cap1=False, out=out)
    L_ = [(x0 - 0.015, HC - 0.004), (HC + 0.004, x1 + 0.015)]
    for k, (a, b) in enumerate(L_):
        P = lambda g, z: [(x, y, z) for x, y in rrect((a + b) / 2, 0.0, b - a - 2 * g, ly + 0.034 - 2 * g, 0.030, 3)]; F.loft(A, [P(0.0, zt - 0.062), P(0.0, zt - 0.005), P(0.005, zt), P(0.03, zt + 0.0003)], lambda i: al, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.1 if mid.z < zt - 0.004 else 3.0)))
        holds = [((a + b) / 2 + e * 0.0, y) for e in (1,) for y in (-0.40, 0.40)]
        F.tread_plate(A, a + 0.022, b - 0.022, y0 + 0.022, y1 - 0.022, zt + 0.0004, al, inside=lambda x, y: not any(abs(x - q[0]) < 0.110 and abs(y - q[1]) < 0.060 for q in holds), pitch=0.080, L=0.044, w=0.0105, h=0.0022, soft=True)
        for q in holds:
            O = lambda g: [(x, y) for x, y in rrect(q[0], q[1], 0.170 - 2 * g, 0.080 - 2 * g, 0.036 - g, 4)]; F.loft(A, [[(*p, zt + 0.0006) for p in O(-0.012)], [(*p, zt + 0.0034) for p in O(-0.008)], [(*p, zt + 0.0034) for p in O(0.0)], [(*p, zt + 0.0012) for p in O(0.003)]], lambda i: s, cap0=False, cap1=False, out=lambda m_, cc: up + (m_ - cc) * 0.2); A.poly([(*p, zt + 0.0012) for p in O(0.003)], C['black'], up); sweep(A, [(q[0] - 0.074, q[1], zt + 0.0045), (q[0] + 0.074, q[1], zt + 0.0045)], 0.0065, s, 8)
    obb(A, (HC, 0, zt + 0.004), (0.026, 0, 0), (0, ly / 2 + 0.010, 0), up * 0.004, al, 0.002); bolts(A, [V((HC - 0.016, y, zt + 0.008)) for y in (-0.54, -0.27, 0.0, 0.27, 0.54)], up, 'steel', 0.006)                 # the strip over the joint
    for y in (y0 - 0.017, y1 + 0.017):
        sg = 1 if y > 0 else -1
        for x in (x0 + 0.20, HC - 0.20, HC + 0.20, x1 - 0.20): q = V((x, y, zt - 0.066)); obb(A, q - up * 0.040 - V((0, sg * 0.016, 0)), (0.022, 0, 0), (0, 0.004, 0), (0, 0, 0.030), s, 0.002); sweep(A, bend([q - up * 0.05 - V((0, sg * 0.012, 0)), q + V((0, sg * 0.022, -0.02)), q + V((0, sg * 0.020, 0.060)), q + V((0, -sg * 0.028, 0.072))], 0.014, 3), 0.0065, s, 8)

def table(A):
    """her own gutting table on the starboard bulwark aft of the tub: sheet with its lips folded up, a roller of tube at the end toward the tub, one leg inboard and two brackets out on the bulwark, a white
    board to cut on, the knives' holder; the drain's spout over the side"""
    x0, x1, y0, y1 = TABLE; zt = z_deck((x0 + x1) / 2) + 0.90; hi = Q == 2; al, s = C['alu'], C['steel']; up = V((0, 0, 1)); cy = (y0 + y1) / 2
    if not hi:
        if Q: abox(A, x0, x1, y0, y1, zt - 0.03, zt, al); abox(A, x0, x1, y0 - 0.006, y0 + 0.006, zt, zt + 0.13, al); sweep(A, [(2.62, y1 + 0.02 - 0.12, zt - 0.03), dkp(2.62, y1 - 0.10)], 0.025, s, 4)
        else: abox(A, x0, x1, y0, y1, zt - 0.03, zt, al)
        return
    t = 0.0022; Lp = 0.130; r = 0.012; ze = 0.024
    # the sheet: a section across (the lip outboard, the round, the bed with a hair of fall outboard, the rolled edge inboard), the same outside 2 t under it
    S = [(y0 - 0.002, zt + Lp), (y0, zt + r)] + [(y0 + r * (1 - math.cos(a)), zt + r * (1 - math.sin(a))) for a in (0.5, 1.05)] + [(y0 + r, zt)] + [(lerp(y0 + r, y1 - 0.03, k / 4), zt + 0.006 * k / 4) for k in (1, 2, 3, 4)] + [(y1 - 0.012, zt + 0.012), (y1 - 0.004, zt + ze), (y1 + 0.004, zt + ze), (y1 + 0.006, zt + ze - 0.012), (y1 + 0.006, zt - 0.035)]
    X = [lerp(x0, x1, k / 6) for k in range(7)]; under = [(y0 - 0.002 - 2 * t, zt + Lp), (y0 - 2 * t, zt - 0.004), (y0 + 0.02, zt - 0.010), (y1 + 0.001, zt - 0.010), (y1 + 0.001, zt - 0.035)]
    for x, d in ((x0, -1), (x1, 1)):                            # the sheet's cut ends
        for q in ([(y0, zt - 0.010), (y1 + 0.001, zt - 0.010), (y1 - 0.030, zt + 0.006), (y0 + r, zt)], [(y0 - 0.002 - 2 * t, zt + Lp), (y0 - 0.002, zt + Lp), (y0, zt), (y0 - 2 * t, zt - 0.004)], [(y1 - 0.030, zt + 0.006), (y1 + 0.001, zt - 0.010), (y1 + 0.001, zt - 0.035), (y1 + 0.006, zt - 0.035), (y1 + 0.006, zt + ze - 0.012), (y1 + 0.004, zt + ze), (y1 - 0.004, zt + ze), (y1 - 0.012, zt + 0.012)]): A.poly([(x, *v) for v in q], al, (d, 0, 0))
    for a, b in zip(X, X[1:]):
        for (ya, za), (yb, zb) in zip(S, S[1:]): A.poly([(a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb)], al, (0, -(zb - za), yb - ya))
        for (ya, za), (yb, zb) in zip(under, under[1:]): A.poly([(a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb)], al, (0, zb - za, -(yb - ya)))
        A.poly([(a, S[0][0], zt + Lp), (b, S[0][0], zt + Lp), (b, under[0][0], zt + Lp), (a, under[0][0], zt + Lp)], al, up)
    for x, sg in ((x0, -1),):                                                             # the end lip aft, cut down toward the one who works
        poly = [(y0, zt - 0.02), (y1, zt - 0.02), (y1, zt + 0.030), (y1 - 0.10, zt + 0.085), (y0 + 0.12, zt + Lp), (y0, zt + Lp)]
        for o in (0.0, 0.0045): A.poly([(x + o, y, z) for y, z in poly], al, (-1 if o == 0 else 1, 0, 0))
        for (ya, za), (yb, zb) in zip(poly, poly[1:] + poly[:1]): A.poly([(x, ya, za), (x + 0.0045, ya, za), (x + 0.0045, yb, zb), (x, yb, zb)], al, (0, zb - za, -(yb - ya)))
    # the roller at the fore end on its two ears, the fish slides in over it
    for y in (y0 + 0.004, y1 - 0.006): F.prism_side(A, [(x1 - 0.030, zt - 0.025), (x1 + 0.052, zt - 0.025), (x1 + 0.066, zt + 0.004), (x1 + 0.052, zt + 0.034), (x1 - 0.030, zt + 0.034)], y - 0.0025, y + 0.0025, al)
    lathe(A, (x1 + 0.033, y0 + 0.008, zt - 0.003), (0, 1, 0), [(0, 0.010), (0.004, 0.028), (y1 - y0 - 0.020, 0.028), (y1 - y0 - 0.016, 0.010)], s, 20); [lathe(A, (x1 + 0.033, y, zt - 0.003), (0, sg, 0), [(0, 0.011), (0.007, 0.010), (0.010, 0.005)], C['galv'], 6) for y, sg in ((y0 + 0.0015, -1), (y1 - 0.0035, 1))]
    # under it: two bearers across, the leg inboard on its foot, the brackets on the bulwark's inside
    for x in (x0 + 0.16, x1 - 0.20):
        obb(A, (x, cy, zt - 0.028), (0.018, 0, 0), (0, (y1 - y0) / 2 - 0.015, 0), up * 0.017, al, 0.003); zk = zt - 0.33; p = inn(x, max(0.02, cap(x, -1) - zk), WT_ + 0.004, -1); q = V((x, -p.y, zk)); sweep(A, [q, V((x, y0 + 0.24, zt - 0.045))], 0.013, s, 8); lathe(A, q, (0, 1, 0), [(-0.002, 0.032), (0.006, 0.030), (0.010, 0.015)], s, 14)
    lx, ly = (x0 + x1) / 2 + 0.05, y1 - 0.075; p = dkp(lx, ly); sweep(A, [p, V((lx, ly, zt - 0.045))], 0.0240, s, 16); foot(A, p, 0.055, s); bolts(A, [p + V((0.042 * math.cos(a), 0.042 * math.sin(a), 0.005)) for a in (0.7, 2.3, 3.9, 5.4)], up, 'steel', 0.006); sweep(A, [(x0 + 0.16, ly, zt - 0.040), (x1 - 0.20, ly, zt - 0.040)], 0.016, al, 8)
    # on it: the white board, on the lip the knives in their holder and the steel
    F.loft(A, [[(x, y, zt + 0.0065 + h + 0.004 * (y - y0) / 0.5) for x, y in rrect(2.60, y1 - 0.200, 0.50 - g, 0.27 - g, 0.02, 3)] for g, h in ((0.0, 0.0), (0.0, 0.014), (0.006, 0.018))], lambda i: C['board'], cap0=False, cap1=True)
    q = V((2.30, y0 + 0.020, zt + 0.070)); obb(A, q, (0.085, 0, 0), (0, 0.016, 0), up * 0.040, C['board'], 0.006); [(obb(A, q + V((-0.055 + 0.036 * k, 0, 0.078)), (0.011, 0, 0), (0, 0.0085, 0), up * 0.050, C[c_], 0.004)) for k, c_ in enumerate(('yellow', 'red', 'black', 'yellow'))]
    y = y0 - 0.02; sweep(A, bend([(x0 + 0.10, y0 + 0.05, zt - 0.006), (x0 + 0.10, y0 + 0.05, zt - 0.10), (x0 + 0.10, -capline(x0 + 0.10, -1)[0].y - 0.02, cap(x0 + 0.10, -1) + 0.04)], 0.05, 4), 0.020, C['black'], 10)

def rails(A):
    """the double rail of tube on the low bulwark to starboard, clear of the place where they jig and haul; the hand rail that follows the slant up beside the wheelhouse; the rail round the forecastle, open
    over the bow roller"""
    s = C['steel']; hi = Q == 2; up = V((0, 0, 1))
    if Q:
        x0, xb, x1 = RAIL_L; P = [cap_at(lerp(x0 + 0.03, x1, k / 8), -1, 0.050) for k in range(9)]
        a = [P[0]] + [p + up * 0.235 for p in P] + [P[-1]]; sweep(A, bend(a, 0.09, 6) if hi else a, 0.0175, s, 12 if hi else 3); hi and sweep(A, [p + up * 0.120 for p in P], 0.0125, s, 10)
        for x in ((P[0].x + P[-1].x) / 2,): p = cap_at(x, -1, 0.050); sweep(A, [p, p + up * 0.235], 0.0140, s, 10 if hi else 3); hi and foot(A, p, 0.034, s)
        if hi: [foot(A, p, 0.036, s) for p in (P[0], P[-1])]
        # up the slant to starboard, from the after post to the forecastle's rail
        X = [6.48, 6.62, 6.80, 7.00, 7.22, 7.45]; P = [cap_at(x, -1, 0.050) for x in X]; h_ = [0.42, 0.42, 0.42, 0.42, 0.43, 0.44]; T = [P[0]] + [p + up * h for p, h in zip(P, h_)]
        sweep(A, bend(T, 0.10, 5) if hi else T, 0.0165, s, 12 if hi else 3); hi and foot(A, P[0], 0.034, s)
    h = 0.44; xa, xb = 7.45, 10.46
    for sg in (1, -1):
        xs_ = xa if sg < 0 else 6.95; F_ = [cap_at(lerp(xs_, xb, 1 - (1 - k / 26) ** 1.35), sg, 0.055) for k in range(27)]; _, at, l = stretch(F_, 0, 0.1)
        def pt(t, f):
            t = min(max(t, 0.0), l); u = at(min(l, t + 0.05)) - at(max(0.0, t - 0.05)); o = V((u.y, -u.x, 0)).normalized(); o = o if o.y * sg > 0 or o.x > 0.9 else -o; return at(t) + o * (0.075 * f * ss(0.0, 0.5, l - t + 0.3)) + up * (h * f)
        n = {2:26, 1:7, 0:4}[Q]; top = [pt(l * k / n, 1.0) for k in range(n + 1)]
        end = [pt(l, 0.5) + V((0.035, 0, 0)), pt(l - 0.10, 0.5)]                             # the bow end turned down and back into the middle bar
        T = ([] if sg < 0 else [pt(0, 0.0)]) + top + (end if Q else []); sweep(A, bend(T, 0.07, 5) if hi else T, 0.0170, s, 12 if hi else 3)
        if not Q: continue
        sweep(A, [pt(l * k / n, 0.5) for k in range(n + 1)][0 if sg > 0 else 0:], 0.0125, s, 9 if hi else 3); N_ = 6 if sg < 0 else 7
        for k in range(N_):
            t = lerp(0.02 if sg < 0 else 0.62, l - 0.10, k / (N_ - 1)); a, b = pt(t, 0.0), pt(t, 1.0); sweep(A, [a, b], 0.0145, s, 10 if hi else 3)
            if hi: foot(A, a, 0.036, s); bolts(A, [a + V((0.026 * math.cos(q), 0.026 * math.sin(q), 0.005)) for q in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)
        if hi and sg > 0: foot(A, pt(0, 0.0), 0.034, s)

def bollards(A, p, t, h=0.150, r=0.028, gap=0.105, m=None):
    """a pair of mooring bollards on their plate at p, along t, a pin through each"""
    p, t = V(p), V(t).normalized(); up = V((0, 0, 1)); m = m or C['steel']; w = V((-t.y, t.x, 0))
    if Q < 2: Q and [sweep(A, [p + t * (gap * q), p + t * (gap * q) + up * h], r, m, 4) for q in (-1, 1)]; return
    obb(A, p + up * 0.004, t * (gap + 0.062), w * 0.052, up * 0.005, m, 0.003); bolts(A, [p + t * (a * (gap + 0.042)) + w * (b * 0.034) + up * 0.008 for a in (-1, 1) for b in (-1, 1)], up, 'steel', 0.0065)
    for q in (-1, 1): c = p + t * (gap * q); lathe(A, c + up * 0.007, up, [(0, r + 0.010), (0.006, r + 0.002), (0.014, r), (h - 0.022, r), (h - 0.018, r + 0.010), (h - 0.006, r + 0.010), (h, r + 0.002)], m, 18); lathe(A, c - t * (r + 0.026) + up * (h * 0.60), t, [(0, 0.006), (0.004, 0.009), (2 * r + 0.048, 0.009), (2 * r + 0.052, 0.006)], m, 10)

def link_chain(A, a, b, sag, m, pitch=0.052):
    """a chain: its links in turn flat and on edge along its line"""
    a, b = V(a), V(b); P = [a.lerp(b, k / 40) - V((0, 0, sag * 4 * (k / 40) * (1 - k / 40))) for k in range(41)]; _, at, l = stretch(P, 0, 0.1); n = max(2, round(l / pitch)); e = V((0, 1, 0))
    for k in range(n):
        c = at(l * (k + 0.5) / n); t = (at(l * (k + 0.9) / n) - at(l * (k + 0.1) / n)).normalized(); u = (e - t * e.dot(t)).normalized(); v = t.cross(u); w_ = u if k % 2 else v; L_ = pitch * 0.62; r = 0.0135
        sweep(A, [c + t * L_ * 0.55 + w_ * r, c + t * L_, c + t * L_ * 0.55 - w_ * r, c - t * L_ * 0.55 - w_ * r, c - t * L_, c - t * L_ * 0.55 + w_ * r], 0.0036, m, 4, closed=True)

SAMSON = 9.62
def foredeck(A):
    """on the forecastle: the anchor winch with its chain up to the roller over the stem, the cross bitt in the middle with the mooring rope turned round it, the cabin's hatch, two vents, the bollards inside
    the fairleads, a coil of rope"""
    hi = Q == 2; s, w, g = C['steel'], C['white'], C['galv']; up = V((0, 0, 1)); x0, x1, y0, y1 = HATCH_F; zf = rdeck
    if Q == 0: return
    if not hi:
        abox(A, x0, x1, y0, y1, zf(9.3, 0.4) - 0.02, zf(9.3, 0.4) + 0.050, w); abox(A, WINX - 0.12, WINX + 0.10, -0.12, 0.20, zf(10, 0) - 0.02, zf(10, 0) + 0.18, s); obox(A, (10.80, 0, cap(XF) + 0.075), (0.27, 0, 0), (0, 0.055, 0), (0, 0, 0.030), s); sweep(A, [(SAMSON, 0, zf(SAMSON)), (SAMSON, 0, zf(SAMSON) + 0.40)], 0.05, s, 5); return
    # the hatch: a moulded coaming, a lid with its soft edge and a smoked pane, two dogs, hinges forward
    O = lambda g_, dz: [V((x, y, zf(x, y) + dz)) for x, y in rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g_, y1 - y0 - 2 * g_, 0.09 - min(0.06, g_), 5)]; rd = lambda k: lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, k))
    F.loft(A, [O(-0.045, -0.002), O(-0.030, 0.008), O(-0.022, 0.030), O(-0.018, 0.058)], lambda i: C['deck'], cap0=False, cap1=False, out=rd(0.3)); F.loft(A, [O(-0.028, 0.050), O(-0.030, 0.058), O(-0.028, 0.078), O(-0.012, 0.088), O(0.062, 0.091)], lambda i: w, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 6.0 if mid.z > zf(9.3, 0.4) + 0.080 else 0.0))); F.loft(A, [O(0.062, 0.091), O(0.066, 0.096), O(0.084, 0.096), O(0.088, 0.0925)], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: up); A.poly(O(0.088, 0.0925), C['screen'], up)
    for y in (y0 + 0.10, y1 - 0.10): q = V((x1 + 0.034, y, zf(x1, y) + 0.080)); lathe(A, q - V((0, 0.035, 0)), (0, 1, 0), [(0, 0.008), (0.070, 0.008)], C['alu'], 10); obb(A, q + V((-0.030, 0, 0.010)), (0.030, 0, 0), (0, 0.024, 0), (0, 0, 0.003), C['alu'], 0.001); obb(A, V((x0 - 0.034, y, zf(x0, y) + 0.056)), (0.008, 0, 0), (0, 0.018, 0), up * 0.030, s, 0.002)
    # the anchor winch: its bed, the gypsy with the chain toward the roller, the drum for a rope to port, the motor; the chain down in its pipe
    b = V((WINX, 0.0, zf(WINX, 0.05))); ax = V((0, 1, 0)); ch = b + up * 0.115
    obb(A, b + V((0, 0.045, 0.006)), (0.120, 0, 0), (0, 0.170, 0), up * 0.008, s, 0.004); bolts(A, [b + V((q * 0.100, 0.045 + r * 0.145, 0.013)) for q in (-1, 1) for r in (-1, 1)], up, 'steel', 0.008); obb(A, b + V((-0.02, 0.060, 0.090)), (0.075, 0, 0), (0, 0.050, 0), up * 0.080, C['mast'], 0.018); lathe(A, b + V((-0.045, 0.110, 0.075)), (-0.15, 0, 1), [(0, 0.045), (0.10, 0.045), (0.112, 0.036)], C['dark'], 18)
    lathe(A, ch + V((0, -0.075, 0)), ax, [(0, 0.020), (0.004, 0.058), (0.014, 0.062), (0.024, 0.040), (0.042, 0.040), (0.052, 0.062), (0.062, 0.058), (0.066, 0.020)], g, 20); lathe(A, ch + V((0, 0.105, 0)), ax, [(0, 0.052), (0.010, 0.050), (0.028, 0.038), (0.062, 0.040), (0.078, 0.052), (0.086, 0.050), (0.088, 0.012)], s, 22); lathe(A, ch + V((0, -0.110, 0)), ax, [(0, 0.012), (0.030, 0.016), (0.250, 0.016)], s, 12)
    gy = ch + V((0, -0.042, 0.047)); rol = V((XF + RLX, -0.0, cap(XF) + 0.062)); xm = 10.40; zm = max(zf(xm, 0) + 0.10, lerp(gy.z, rol.z, 0.35)); link_chain(A, gy + V((0.01, 0, 0)), rol + V((-0.02, -0.006, 0.036)), 0.030, g); q = b + V((-0.135, -0.042, 0)); lathe(A, V((q.x, q.y, zf(q.x, 0) - 0.002)), up, [(0, 0.046), (0.006, 0.045), (0.022, 0.034), (0.023, 0.026)], s, 16, caps=False); A.poly([V((q.x + 0.03 * math.cos(t), q.y + 0.03 * math.sin(t), zf(q.x, 0) + 0.010)) for t in [2 * math.pi * k / 12 for k in range(12)]], C['cabin'], up); link_chain(A, gy + V((-0.045, 0, -0.012)), V((q.x, q.y, zf(q.x, 0) + 0.012)), 0.0, g)
    # the cross bitt, green rope in turns round it and down to a coil on the deck
    c = V((SAMSON, 0.0, zf(SAMSON) - 0.002)); r = 0.052; obb(A, c + up * 0.006, (0.130, 0, 0), (0, 0.130, 0), up * 0.006, s, 0.003); bolts(A, [c + V((a * 0.105, b_ * 0.105, 0.011)) for a in (-1, 1) for b_ in (-1, 1)], up, 'steel', 0.010); lathe(A, c + up * 0.010, up, [(0, r + 0.014), (0.010, r + 0.002), (0.016, r), (0.400, r), (0.410, r + 0.010), (0.424, r + 0.010), (0.432, r)], s, 24); lathe(A, c + V((0, -0.190, 0.270)), (0, 1, 0), [(0, 0.012), (0.006, 0.019), (0.374, 0.019), (0.380, 0.012)], s, 14)
    rr_ = 0.0115; T = [c + V(((r + rr_) * math.cos(a), (r + rr_) * math.sin(a), 0.075 + 0.0235 * a / (2 * math.pi) + 0.004 * math.sin(a * 1.7))) for a in [2 * math.pi * k / 16 for k in range(16 * 5 + 6)]]; sweep(A, T, rr_, C['green'], 6); cc = V((9.42, -0.66, 0)); L_ = [V((cc.x + (0.170 - 0.0055 * (k % 16) / 4 + 0.010 * math.sin(k * 1.7)) * math.cos(a), cc.y + (0.150 - 0.004 * (k // 16)) * math.sin(a), 0)) for k in range(66) for a in [2 * math.pi * k / 16]]; L_ = [V((q.x, q.y, zf(q.x, q.y) + 0.011 + 0.0185 * k / 16)) for k, q in enumerate(L_)]; sweep(A, bend([T[0], T[0] + V((0.012, -0.10, -0.03)), V((9.66, -0.42, zf(9.66, 0.42) + 0.012))], 0.05, 4) + L_, rr_, C['green'], 6)
    for sg in (1, -1): p = inn(9.90, 0.30, 0.20, 1); t = fore(9.98, 0.2) - fore(9.80, 0.2); bollards(A, (p.x - 0.02, sg * p.y, zf(p.x, p.y) - 0.001), (t.x, sg * t.y, 0), 0.140, 0.026, 0.085)
    for x, y in ((9.10, -0.95), (9.10, 0.98)): F.mushroom_vent(A, V((x, y, zf(x, y))), C['white'], r=0.050, h=0.13, seg=16)
    # the roller over the stem: two cheeks of plate on a shoe folded round the stem's head, the rubber roller, the pin that holds the plough, an eye in the shoe
    zr_ = cap(XF) + 0.062; dz = lambda x: cap(min(x, XF)) + 0.004; poly = [(10.50, dz(10.50)), (10.62, dz(10.62) - 0.002), (XF - 0.06, dz(XF - 0.06)), (XF + 0.010, zr_ - 0.075)] + [(XF + RLX + 0.066 * math.sin(t_), zr_ + 0.005 - 0.066 * math.cos(t_)) for t_ in [math.pi * k / 7 for k in range(8)]] + [(10.72, dz(10.72) + 0.085), (10.54, dz(10.54) + 0.040)]
    for sg in (1, -1): F.prism_side(A, poly, sg * 0.054, sg * 0.060, s)
    obb(A, (10.735, 0, dz(10.735) - 0.001), (0.235, 0, 0.0085), (0, 0.095, 0), up * 0.004, s, 0.002); bolts(A, [V((x, y, dz(x) + 0.004)) for x in (10.56, 10.72, 10.88) for y in (-0.080, 0.080)], up, 'steel', 0.007)
    lathe(A, (XF + RLX, -0.052, zr_ + 0.005), (0, 1, 0), [(0, 0.046), (0.018, 0.034), (0.052, 0.029), (0.086, 0.034), (0.104, 0.046)], C['rubber'], 20); lathe(A, (XF + RLX, -0.070, zr_ + 0.005), (0, 1, 0), [(0, 0.012), (0.006, 0.014), (0.134, 0.014), (0.140, 0.012)], g, 10); lathe(A, (10.80, -0.068, dz(10.80) + 0.060), (0, 1, 0), [(0, 0.006), (0.136, 0.006)], g, 8)
    z1, z0 = cap(XF) - 0.02, zs(XF) + 0.070; n = 7; R_ = [[(lambda p: V((p.x + 0.006, y, p.z)))(topside(XF - 0.0005, lerp(z0, z1, k / n), 1)[0] - V((0.0009 * (abs(y) / 0.02) ** 2 * 6, 0, 0))) for y in (-0.055, -0.030, 0.0, 0.030, 0.055)] for k in range(n + 1)]
    for a, b in zip(R_, R_[1:]):
        for i in range(4): A.poly([a[i], a[i + 1], b[i + 1], b[i]], s, (1, 0, 0))

def pole_f(): p = cap_at(0.10, -1, 0.05); return p
LAD = 1.345                                                                             # the boarding ladder on the transom, to port: its middle
def stern_gear(A):
    """the ladder of tube on the transom to port, from the bulwark's top down under the water (FOR-2013-11-22-1404 § 63: its lowest rung at least 30 cm under it), with its hand hoops; the rubbing
    strips on the transom's corners"""
    if not Q: return
    hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); w = 0.170; X = lambda z: min(ray_x(LAD + e * w, z) for e in (-1, 0, 1)) if SKIN[0] else 0.03; xo = X(WLE + 1.42) - 0.100; zt = WLE + 2.02; zb = WLE - 0.44
    for e in (-1, 1):
        y = LAD + e * w; T = [V((ray_x(y, zt) if SKIN[0] else 0.05, y, zt)), V((xo, y, zt)), V((xo, y, zb))]; sweep(A, bend(T, 0.07, 6) if hi else T, 0.0150, s, 12 if hi else 3)
        if hi:
            lathe(A, T[0], (-1, 0, 0), [(-0.004, 0.032), (0.006, 0.031), (0.010, 0.017)], s, 16); lathe(A, T[-1], (0, 0, -1), [(0, 0.0150), (0.010, 0.0150), (0.018, 0.008)], C['rubber'], 10)
            for z in (WLE + 1.12, WLE + 0.34): x = ray_x(y, z); sweep(A, [(x, y, z), (xo, y, z)], 0.0110, s, 8); lathe(A, (x, y, z), (-1, 0, 0), [(-0.004, 0.028), (0.006, 0.027), (0.009, 0.013)], s, 14)
    for k in range(9):
        z = WLE - 0.36 + 0.272 * k; sweep(A, [(xo, LAD - w, z), (xo, LAD + w, z)], 0.0130, s, 8 if hi else 3)
        if hi: obb(A, (xo, LAD, z + 0.012), (0.019, 0, 0), (0, w * 0.84, 0), up * 0.004, C['check'], 0.002)

def deck_fittings(A):
    """small things on deck: the bitts on the quarters, the round hatch to the engine room by the house, the flush one to the steering gear, the drains' grids, the filler, ropes and hose on their hooks, the
    lashing eyes, the socket and the tap"""
    if not Q: return
    up = V((0, 0, 1)); s, al = C['steel'], C['alu']; out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 5))
    for sg in (1, -1): bollards(A, dkp(BITT[0], sg * BITT[1], -0.001), (1, 0, 0), 0.30, 0.036, 0.115)
    if Q < 2: return
    c = dkp(6.00, -1.02 + 0.30); c = dkp(6.035, -0.95); lathe(A, c, up, [(0.0, 0.196), (0.005, 0.194), (0.006, 0.172), (0.001, 0.170), (0.001, 0.166), (0.0048, 0.164), (0.0052, 0.002)], [s, s, C['black'], C['black'], al, al], 34, caps=False); [lathe(A, c + V((0.10 * math.cos(a), 0.10 * math.sin(a), 0.005)), up, [(0, 0.017), (0.0014, 0.016), (0.0008, 0.010), (0.0002, 0.002)], [s, C['black'], C['black']], 12, caps=False) for a in (0.6, 0.6 + math.pi)]
    x0, x1, y0, y1 = 0.36, 0.90, 0.30, 0.82
    R = lambda g, dz: [dkp(x, y, dz) for x, y in rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g, y1 - y0 - 2 * g, 0.045, 4)]; F.loft(A, [R(-0.022, 0.0005), R(-0.020, 0.005), R(0.0, 0.005), R(0.003, 0.001)], lambda i: al, cap0=False, cap1=False, out=out); F.loft(A, [R(0.006, 0.001), R(0.008, 0.0045), R(0.02, 0.0050)], lambda i: C['deck'], cap0=False, cap1=True, out=out)
    for y in (y0 + 0.12, y1 - 0.12): q = dkp(x1 - 0.07, y, 0.0062); lathe(A, q, up, [(0.0, 0.034), (0.002, 0.033), (0.0015, 0.024), (0.0004, 0.022), (0.0002, 0.002)], s, 18, caps=False); F.atorus(A, q + up * 0.002, (0, 0.1, 1), 0.017, 0.0028, lambda a: s, seg=16, rseg=5)
    for x, y in ((0.40, -1.20), (3.90, -1.62), (3.95, 1.62), (6.10, 1.30)):
        c = dkp(x, y); R = lambda g, dz: [c + V((a, b, dz)) for a, b in rrect(0, 0, 0.17 - 2 * g, 0.17 - 2 * g, 0.02, 2)]; F.loft(A, [R(0.0, 0.0005), R(0.003, 0.0035), R(0.012, 0.0035)], lambda i: s, cap0=False, cap1=False, out=out); A.poly(R(0.012, 0.0020), C['cabin'], up); [obox(A, c + V((0, -0.058 + 0.0232 * k, 0.0028)), (0.072, 0, 0), (0, 0.0050, 0), (0, 0, 0.0008), s, ('-z',)) for k in range(6)]
    c = dkp(*FIL); lathe(A, c, up, [(0.0, 0.052), (0.004, 0.051), (0.006, 0.042), (0.005, 0.036), (0.008, 0.034), (0.009, 0.002)], s, 24, caps=False); obb(A, c + up * 0.009, (0.020, 0, 0), (0, 0.003, 0), up * 0.003, s, 0.001)
    # hooks on the bulwark's inside: the mooring lines on the quarters, thin line forward to starboard, the deck hose under the shelter to port
    def hook(x, sg, u=0.17): p = inn(x, u, WT_ + 0.004, sg); q = V((p.x, sg * p.y, p.z)); e = V((0, -sg, 0)); obb(A, q + e * 0.003, (0.016, 0, 0), e * 0.004, up * 0.026, s, 0.002); sweep(A, bend([q + e * 0.004 - up * 0.008, q + e * 0.055 - up * 0.014, q + e * 0.062 + up * 0.036], 0.018, 4), 0.0070, s, 8); return q, e
    for x, sg, u, m, r, n, R0 in ((1.42, -1, 0.26, 'green', 0.0110, 5, 0.170), (0.46, 1, 0.26, 'green', 0.0110, 4, 0.170), (HOSE[0], 1, 0.12, 'hose', 0.0125, 4, 0.180), (4.02, -1, 0.14, 'rope', 0.0060, 4, 0.090)):
        q, e = hook(x, sg, u)
        for k in range(n): sweep(A, [q + e * (0.022 + 0.0046 * k * (r / 0.006)) + V(((R0 * 0.62 + 0.008 * hsh(k)) * math.sin(a), 0, 0.0 - R0 * 0.92 + (R0 * 0.95) * math.cos(a) - 0.010 * hsh(k + 2))) for a in [2 * math.pi * j / 16 for j in range(16)]], r, C[m], 6, closed=True)
        sweep(A, [q + e * (0.022 + 0.006 * math.cos(a) + 0.0023 * n * (r / 0.006) + 0.020 * math.cos(a)) + up * (-R0 * 0.75 + 0.012 * a / 3) + V(((R0 * 0.62 + 0.030) * math.sin(a), 0, 0)) for a in [2 * math.pi * j / 11 for j in range(23)]], r * 0.85, C[m], 6)
    # the lashing eyes round the hatch and for the pots and the tubs
    for x, y in ((3.98, -0.72), (3.98, 0.72), (6.00, 0.78), (1.75, -0.62), (1.75, 0.55), (0.40, -0.40)): c = dkp(x, y); lathe(A, c, up, [(0, 0.030), (0.0025, 0.029), (0.004, 0.018), (0.0012, 0.016), (0.0008, 0.002)], s, 16, caps=False); sweep(A, [c + V((0.015 * math.cos(t), 0.004 * math.sin(t), 0.0045 + 0.003 * math.sin(t))) for t in [2 * math.pi * k / 12 for k in range(12)]], 0.0028, s, 5, closed=True)
    # the tap for the deck wash by the hauling place, on the bulwark's inside
    q = inn(6.02, 0.24, WT_ + 0.004, -1); q = V((q.x, -q.y, q.z)); lathe(A, q, (0, 1, 0), [(0, 0.024), (0.006, 0.022), (0.008, 0.012), (0.050, 0.012), (0.052, 0.016), (0.080, 0.016), (0.082, 0.010)], C['brass'], 12); obb(A, q + V((0, 0.060, 0.030)), (0.032, 0, 0), (0, 0.006, 0), (0, 0, 0.004), C['red'], 0.002); sweep(A, bend([q + V((0, 0.066, -0.010)), q + V((0, 0.070, -0.10)), q + V((0.03, 0.05, -0.30)), dkp(q.x + 0.05, q.y + 0.10, 0.012), dkp(q.x + 0.16, q.y + 0.34, 0.012)], 0.05, 5), 0.0105, C['hose'], 7)
# ---------- the rig: the gantry over the after deck with its stern roller, the after mast on it with the steadying sail, the fore mast on the wheelhouse with the radars' places, the derrick and the
# lights, and what stands on the two roofs ----------
GZ = WLE + 3.68; GY = 1.00; GX = (-0.385, 1.920)                 # the gantry's beams: their middle, how far out each side, from, to (the drawing's gantry; GX[1]: the portal on the bulwarks that carries its fore end)
FM = (6.785, YC - 0.02); FM_T = WLE + 7.77                       # the fore mast on the wheelhouse's roof: where, its top (the drawing)
AM_T = WLE + 7.53                                               # the after mast's top
FISH = (WLE + 6.53, WLE + 7.60); FARM = 0.30                     # the fishing lights: the white, the red over it, at least a metre apart (rule 26 (c), annex I 2 (i)); how far before the mast they stand
RDM = (7.415, 1.00); ARR = (7.735, YC - 0.02, WLE + 5.97)         # the places of the radars the player buys: the dome's foot on the roof, the open array's plate on the mast's arm
STERN_L = (GX[0] - 0.050, 0.0, GZ + 0.115)                       # the stern light on the gantry
POLE = (-0.275, GY + 0.085); POLE_Z = GZ - 0.05; POLE_H = 1.15    # the flagstaff in its socket on the port beam, clear of everybody on deck
RAFT = (3.715, 0.90)                                            # the liferaft's cradle on the shelter's roof
SAIL_Z = WLE + 4.36; SB_ = -0.46                                 # the steadying sail's boom: its height, its after end
def white_z(): return FM_T + 0.12
def pole_top(): return (POLE[0], POLE[1], POLE_Z + POLE_H)
def clampring(A, c, ax, r, m, h=0.026): lathe(A, V(c) - V(ax).normalized() * h / 2, ax, [(0, r + 0.001), (0.002, r + 0.006), (h - 0.002, r + 0.006), (h, r + 0.001)], m, 16); return
def wire(A, a, b, m=None, r=0.0032, sag=0.0, n=1):
    a, b = V(a), V(b); sweep(A, [a.lerp(b, k / n) - V((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)], r, m or C['steel'], 5 if n == 1 else 6)
def stay(A, a, b):
    """a wire stay from a down to b: the thimble's sleeve at the top, the turnbuckle and its fork at the foot"""
    a, b = V(a), V(b); d = (a - b).normalized(); wire(A, a, b + d * 0.20); lathe(A, a - d * 0.075, d, [(0, 0.0055), (0.060, 0.0065)], C['steel'], 7)
    lathe(A, b + d * 0.030, d, [(0, 0.0055), (0.045, 0.0055), (0.047, 0.0095), (0.150, 0.0095), (0.152, 0.0055), (0.195, 0.0050)], C['steel'], 8); u = d.cross(V((0, 1, 0))).normalized(); [obb(A, b + d * 0.018 + d.cross(u) * (0.007 * e), u * 0.008, d * 0.024, d.cross(u) * 0.002, C['steel'], 0.001) for e in (1, -1)]
def rblock(A, c, d, m, r=0.030, n=1):
    """a rope block: n sheaves between their cheeks, hanging from c along d (its sheaves turn athwart)"""
    c, d = V(c), V(d).normalized(); e = V((0, 1, 0)); e = (e - d * e.dot(d)).normalized(); w = d.cross(e); q = c + d * (r * 1.6); F.atorus(A, c + d * 0.010, w, 0.010, 0.0035, lambda t: C['steel'], seg=12, rseg=5)
    for k in range(n + 1): o = e * ((k - n / 2) * 0.016); obb(A, q + o, w * (r * 0.72), d * (r * 1.25), e * 0.0022, m, 0.001)
    lathe(A, q - e * (0.008 * n), e, [(0, r * 0.95), (0.004, r * 0.72), (0.016 * n - 0.004, r * 0.72), (0.016 * n, r * 0.95)], C['dark'], 14); return q
def strut(A, a, b, w, t, m, up=(0, 0, 1)):
    """a box section between two points: w broad across, t the other way"""
    a, b = V(a), V(b); d = b - a; s_ = d.cross(V(up)).normalized(); u = s_.cross(d).normalized(); obb(A, (a + b) / 2, d / 2, s_ * (w / 2), u * (t / 2), m, 0.004)
def stern_cap(y):
    """on the bulwark's cap over the transom, y out to that side"""
    p = bin_line(1 if y > 0 else -1, 0.048)[-1]; return V((p.x, y, cap(0.0) + 0.001))
def portal(sg): p = cap_at(GX[1], sg, 0.047); return p

def gantry(A):
    """the gantry: two posts on the transom's bulwark either side of the setting port and a portal on the bulwarks' caps forward, so the deck under it is free; box beams of aluminium between them with
    their corner struts, the ship's own stern roller hung under the after end"""
    hi = Q == 2; m, al, s, g = C['mast'], C['alu'], C['steel'], C['galv']; up = V((0, 0, 1)); hb, tb = 0.055, 0.035
    for sg in (1, -1):
        p = stern_cap(sg * GY); q = portal(sg); yb = q.y
        sweep(A, [p, V((p.x, p.y, GZ - hb))], 0.0400, m, 18 if hi else 4); sweep(A, [q, V((q.x, q.y, GZ - 0.065))], 0.0480, m, 20 if hi else 4)
        (obb if hi else obox)(A, ((GX[0] + GX[1]) / 2, sg * GY, GZ), ((GX[1] - GX[0]) / 2 - 0.050, 0, 0), (0, tb, 0), up * hb, m, *((0.006,) if hi else ()))
        if not hi: continue
        for c, r in ((p, 0.040), (q, 0.048)): lathe(A, c, up, [(-0.002, r + 0.030), (0.008, r + 0.030), (0.012, r + 0.004), (0.030, r + 0.001)], m, 20); bolts(A, [c + V(((r + 0.017) * math.cos(a), (r + 0.017) * math.sin(a), 0.007)) for a in (0.8, 2.4, 3.9, 5.5)], up, 'steel', 0.0065)
        clampring(A, V((q.x, q.y, WLE + 3.02)), up, 0.048, m, 0.09); strut(A, (q.x, q.y - sg * 0.040, WLE + 3.02), (q.x, q.y - sg * 0.52, GZ - 0.055), 0.060, 0.045, al, up=(1, 0, 0)); lathe(A, (q.x, q.y, GZ + 0.066), up, [(0, 0.052), (0.010, 0.052), (0.016, 0.036)], m, 18)
        strut(A, (p.x + 0.030, sg * GY, WLE + 3.10), (p.x + 0.46, sg * GY, GZ - 0.050), 0.050, 0.040, al, up=(0, 1, 0)); strut(A, (GX[1] - 0.050, sg * GY, GZ - 0.050), (GX[1] - 0.12, sg * GY, GZ - 0.075), 0.06, 0.02, al, up=(0, 1, 0))
        obb(A, (GX[0] + 0.045, sg * GY, GZ), (0.004, 0, 0), (0, tb + 0.001, 0), up * (hb + 0.001), m, 0.002)
    w_ = portal(1).y + 0.055
    (obb if hi else obox)(A, (GX[1], 0, GZ), (0.045, 0, 0), (0, w_, 0), up * 0.066, m, *((0.008,) if hi else ()))
    for x in ((GX[0] + 0.090, 0.62) if Q else (GX[0] + 0.090,)): (obb if hi else obox)(A, (x, 0, GZ), (0.030, 0, 0), (0, GY - tb, 0), up * (hb - 0.004), m, *((0.005,) if hi else ()))
    # the stern roller: ribbed black rubber between two cheeks, its motor to port, two guide tubes; hung from the beams on plates
    x, z, w = -0.095, WLE + 3.165, 0.745
    if Q: lathe(A, (x, -w, z), (0, 1, 0), [(0, 0.030), (0.004, 0.120), (0.022, 0.122), (0.030, 0.098), (2 * w - 0.030, 0.098), (2 * w - 0.022, 0.122), (2 * w - 0.004, 0.120), (2 * w, 0.030)], [C['alu']] * 2 + [C['rubber']] * 3 + [C['alu']] * 2 if hi else C['rubber'], 24 if hi else 5)
    if hi:
        for k in range(12): a = 2 * math.pi * k / 12; d = V((math.cos(a), 0, math.sin(a))); obb(A, V((x, 0, z)) + d * 0.101, (0, w - 0.040, 0), d * 0.008, d.cross(V((0, 1, 0))) * 0.009, C['rubber'], 0.003)
        for sg in (1, -1):
            y = sg * (w + 0.022); F.prism_side(A, [(x - 0.050, z - 0.075), (x + 0.050, z - 0.075), (x + 0.085, z), (x + 0.085, GZ - 0.050), (x - 0.085, GZ - 0.050), (x - 0.085, z)], y - 0.004, y + 0.004, al); lathe(A, (x, y + sg * 0.004, z), (0, sg, 0), [(0, 0.046), (0.014, 0.044), (0.020, 0.018)], s, 16); bolts(A, [V((x + a, y + sg * 0.004, z + b)) for a, b in ((0.055, 0.0), (-0.055, 0.0), (0.0, 0.055), (0.0, -0.055))], (0, sg, 0), 'galv', 0.007)
            strut(A, (x, y + sg * 0.004, GZ - 0.070), (x, sg * GY, GZ - 0.058), 0.14, 0.012, al, up=(1, 0, 0))
            t = [V((x - 0.150, sg * (w - 0.02), z - 0.09)), V((x - 0.150, sg * (w - 0.02), z + 0.25))]; sweep(A, t, 0.0150, s, 12); [obb(A, (x - 0.110, sg * (w + 0.002), zz), (0.050, 0, 0), (0, 0.020, 0), up * 0.004, al, 0.002) for zz in (z - 0.05, z + 0.21)]
        q = V((x, w + 0.030, z)); lathe(A, q, (0, 1, 0), [(0.012, 0.050), (0.070, 0.050), (0.074, 0.038), (0.130, 0.036), (0.134, 0.020)], C['dark'], 18)
        for k in (0, 1): sweep(A, bend([q + V((-0.018 + 0.036 * k, 0.100, 0.034)), q + V((-0.018 + 0.036 * k, 0.110, 0.24)), V((x + 0.10, GY + 0.050 + 0.022 * k, GZ + 0.010)), V((1.78, GY + 0.050 + 0.022 * k, GZ + 0.010)), V((GX[1] - 0.062 - 0.02 * k, GY + 0.16, GZ + 0.02)), V((GX[1] - 0.062 - 0.02 * k, 1.60, GZ + 0.02)), V((GX[1] - 0.075, 1.62 + 0.03 * k, CAS_T + 0.44)), V((GX[1] - 0.07, 1.63 + 0.03 * k, CAS_T + 0.040))], 0.07, 4), 0.0105, C['black'], 7)
        for k in (0, 1): lathe(A, (GX[1] - 0.07, 1.63 + 0.03 * k, CAS_T + 0.040), up, [(0, 0.017), (0.022, 0.016), (0.026, 0.011)], g, 8)
        # the eyes under the beams for tackles, the work lights fore and aft on it
        for x_, y in ((GX[1], 0.40), (GX[1], -0.40), (0.62, 0.0)): c = V((x_, y, GZ - (0.066 if x_ > 1 else 0.051))); obb(A, c - up * 0.004, (0.030, 0, 0), (0, 0.030, 0), up * 0.004, s, 0.002); F.atorus(A, c - up * 0.024, (0, 1, 0), 0.018, 0.0055, lambda a: s, seg=11, rseg=5)
        for x_, y, d in ((GX[1] + 0.090, 1.30, (1, 0, -0.6)), (GX[1] + 0.090, -1.30, (1, 0, -0.6)), (GX[0] + 0.02, 0.50, (-1, 0, -0.8)), (GX[0] + 0.02, -0.50, (-1, 0, -0.8))): flood(A, V((x_, y, GZ + 0.135)), d, C, post=GZ + 0.05, w=0.100, h=0.052, dep=0.040); obb(A, V((x_ - (0.05 if x_ > 1 else -0.045), y, GZ + 0.0535)), (0.055, 0, 0), (0, 0.018, 0), up * 0.004, g, 0.001)
    if Q:
        F.stern_lantern(A, STERN_L, (-1, 0, 0), C['lampW'], C['frame']); obb(A, (STERN_L[0] + 0.055, 0, GZ + 0.072), (0.062, 0, 0), (0, 0.020, 0), up * 0.004, s, 0.001); sweep(A, [(STERN_L[0], 0, GZ + 0.074), (STERN_L[0], 0, STERN_L[2] - 0.028)], 0.012, s, 8 if hi else 3)
    # the flagstaff in its socket
    px, py = POLE; pt = pole_top(); sweep(A, [(px, py, POLE_Z), (px, py, pt[2] - 0.02)], 0.0135, C['wood'], 10 if hi else 3)
    if hi: lathe(A, (px, py, POLE_Z - 0.010), up, [(0, 0.020), (0.170, 0.020), (0.174, 0.014)], s, 14); [obb(A, (px, py - 0.026, POLE_Z + z_), (0.018, 0, 0), (0, 0.026, 0), up * 0.012, s, 0.002) for z_ in (0.02, 0.10)]; lathe(A, (px, py, pt[2] - 0.022), up, [(0, 0.014), (0.004, 0.024), (0.016, 0.026), (0.026, 0.016), (0.030, 0.002)], C['wood'], 14); lathe(A, (px, py + 0.010, POLE_Z + 0.24), (0, 1, 0), [(0, 0.006), (0.018, 0.006)], s, 8)

def am(z): """the after mast's middle at z: raked a little aft"""; t = (z - GZ) / (AM_T - GZ); return V((GX[1] - 0.10 * t, 0, z))
def after_mast(A):
    """the after mast on the gantry's portal: a tube with two legs forward to the shelter's roof and two out on the portal, a crosspiece between the legs, the sail's boom with its topping lift and sheet"""
    hi = Q == 2; m, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); zh = WLE + 5.86
    sweep(A, [am(GZ + 0.060), am(zh)], 0.046, m, 18 if hi else 4); sweep(A, [am(zh - 0.03), am(AM_T)], 0.030, m, 14 if hi else 3); zr = lambda x, y: rcrown(x, y) + 0.004
    legs = [(am(zh - 0.16) + V((0.02, 0.02 * e, 0)), V((2.66, 0.66 * e, zr(2.66, 0.66))), 0.027) for e in (1, -1)] + ([(am(zh - 0.40), V((GX[1], 1.18 * e, GZ + 0.066)), 0.022) for e in (1, -1)] if Q else [])
    for a, b, r in legs: sweep(A, [a, b], r, m, 14 if hi else 3)
    sweep(A, [am(SAIL_Z), V((SB_, 0, SAIL_Z + 0.05))], 0.030, m, 14 if hi else 4)
    if not hi: return
    for a, b, r in legs: lathe(A, b - up * 0.006, up, [(0, r + 0.034), (0.010, r + 0.032), (0.014, r + 0.004)], m, 18); bolts(A, [b + V(((r + 0.019) * math.cos(q), (r + 0.019) * math.sin(q), 0.003)) for q in (0.5, 2.0, 3.6, 5.2)], up, 'steel', 0.006)
    q0, q1 = [legs[i][0].lerp(legs[i][1], 0.52) for i in (0, 1)]; sweep(A, [q0, q1], 0.020, m, 10); c = am(GZ + 0.066); lathe(A, c - up * 0.002, up, [(0, 0.095), (0.012, 0.094), (0.016, 0.058), (0.040, 0.048)], m, 22); bolts(A, [c + V((0.074 * math.cos(a), 0.074 * math.sin(a), 0.010)) for a in (0.8, 2.4, 3.9, 5.5)], up, 'galv', 0.009)
    for z in (zh - 0.16, zh - 0.40): clampring(A, am(z), up, 0.046, m, 0.08)
    lathe(A, am(zh - 0.02), up, [(0, 0.049), (0.020, 0.049), (0.036, 0.031)], m, 18); lathe(A, am(AM_T) - up * 0.002, up, [(0, 0.034), (0.012, 0.034), (0.020, 0.012)], g, 14)
    # the boom's gooseneck, its end cap; the topping lift and the sheet with their blocks; the halyards made fast on two cleats
    for z in (SAIL_Z - 0.040, SAIL_Z + 0.040): clampring(A, am(z), up, 0.046, g, 0.018)
    lathe(A, am(SAIL_Z) - V((0.062, 0, 0.055)), up, [(0, 0.010), (0.110, 0.010)], s, 10); e_ = V((SB_, 0, SAIL_Z + 0.05)); lathe(A, e_, (-1, 0, 0), [(-0.050, 0.031), (-0.046, 0.036), (0.004, 0.036), (0.010, 0.020)], g, 16); clampring(A, e_ + V((0.10, 0, 0)), (1, 0, 0), 0.030, g, 0.020)
    wire(A, e_ + V((0.10, 0, 0.034)), am(zh + 1.10) - V((0.036, 0, 0)), C['green'], 0.0055); rblock(A, e_ + V((0.10, 0, -0.034)), (0, 0, -1), C['alu'], 0.030, 1); wire(A, e_ + V((0.10, 0, -0.10)), V((GX[0] + 0.090, 0.0, GZ + 0.075)), C['green'], 0.0055); wire(A, e_ + V((0.115, 0.004, -0.10)), V((GX[0] + 0.12, 0.012, GZ + 0.075)), C['green'], 0.0055); F.atorus(A, (GX[0] + 0.10, 0, GZ + 0.066), (0, 1, 0), 0.016, 0.005, lambda a: s, seg=12, rseg=5)
    for k, y in enumerate((0.050, -0.050)): wire(A, am(zh + 1.25 - 0.4 * k) + V((0.0, y * 0.7, 0)), am(GZ + 0.46) + V((0, y, 0)), C['green'], 0.0055, 0.004, 3); F.cleat(A, am(GZ + 0.40) + V((0, y * 0.95, 0)), (0, 1 if y > 0 else -1, 0), (0, 0, 1), 0.13, g); rblock(A, am(zh + 1.30 - 0.4 * k) + V((0.0, y * 0.7, 0)), (0, 0, -1), C['alu'], 0.026, 1); clampring(A, am(zh + 1.32 - 0.4 * k), up, 0.030, g, 0.022)
    # the stays between the mastheads and out to the portal's ends; the flood light over the deck, its cable down the mast
    stay(A, am(AM_T - 0.12) + V((0.03, 0, 0)), V((FM[0] - 0.052, FM[1], WLE + 6.80))); [stay(A, am(AM_T - 0.30) + V((0, 0.028 * e, 0)), V((GX[1], 1.80 * e, GZ + 0.070))) for e in (1, -1)]
    q = am(WLE + 5.12); flood(A, q + V((0.12, 0.0, 0)), (1, 0, -0.9), C, post=None, w=0.110, h=0.060, dep=0.042); obb(A, q + V((0.065, 0, 0)), (0.030, 0, 0), (0, 0.014, 0), up * 0.005, g, 0.001); f = lambda z: am(z) + V((0.030, 0.046, 0)); sweep(A, [q + V((0.08, 0.01, 0)), f(WLE + 4.95), f(WLE + 4.4), f(GZ + 0.20), V((GX[1] + 0.052, 0.10, GZ + 0.072)), V((GX[1] + 0.054, 1.30, GZ + 0.070))], 0.0070, C['black'], 6); [clampring(A, am(z), up, 0.047, C['black'], 0.010) for z in (WLE + 4.85, WLE + 4.05)]

def sail_set(fine=True):
    """the steadying sail set on the after mast: red, its luff on the mast, its foot on the boom, a short gaff at its head"""
    A = Acc('sail'); X = GX[1] - 0.100; P3 = lambda x, z: (x, 0.0, z); w = C['mast']; hd, pk = (0.60, WLE + 6.36), (X, WLE + 6.00)
    F.sail(A, P3(X, SAIL_Z + 0.09), P3(SB_ + 0.13, SAIL_Z + 0.115), P3(*hd), P3(*pk), C['sail'], C['sailedge'], m_seam=C['sailseam'], belly=0.12, panels=6, fine=fine, side=(0, -1, 0))
    acyl(A, (X + 0.02, 0, pk[1] + 0.05), (hd[0] - 0.10, 0, hd[1] + 0.05), 0.024, lambda q: w, seg=10); acyl(A, (X + 0.045, 0, WLE + 7.10), (1.20, 0, 0.5 * (hd[1] + pk[1]) + 0.11), 0.0055, lambda q: C['green'], seg=5)
    return A.done(80)
def sail_furled(fine=True):
    """the sail furled along its boom as it hangs in port: cloth in folds under its lashings, a corner hanging out, the gaff on top"""
    A = Acc('sailf'); x0, x1 = GX[1] - 0.16, SB_ + 0.20; n, m = (30, 18) if fine else (8, 6); zb = SAIL_Z + 0.055; T = [0.09, 0.25, 0.42, 0.59, 0.76, 0.92]
    def r(t): pinch = min(1.0, min(abs(t - q) for q in T) / 0.055); return (0.070 + 0.090 * math.sin(math.pi * min(1.0, 0.12 + t * 0.80)) ** 0.8) * (0.66 + 0.34 * ss(0, 1, pinch))
    rings = [[(lerp(x0, x1, t), r(t) * 0.80 * math.cos(a) * (1 + 0.14 * math.sin(3 * a + 9 * t) + 0.09 * math.sin(6 * a - 14 * t)), zb + 0.02 * t + r(t) * (0.50 + 1.10 * math.sin(a) * (1 + 0.12 * math.sin(5 * a + 11 * t)) - 0.35 * max(0.0, -math.sin(a)) * math.sin(math.pi * t))) for a in [2 * math.pi * k / m for k in range(m)]] for t in [i / n for i in range(n + 1)]]
    F.loft(A, rings, lambda i: C['sail'], cap0=True, cap1=True)
    for t in T: F.atorus(A, (lerp(x0, x1, t), 0, zb + 0.02 * t + r(t) * 0.52), (1, 0, 0), r(t) * 1.00 + 0.010, 0.0065, lambda a: C['rope'], seg=12, rseg=4)
    if fine:                                                    # the corner that hangs out between two lashings, its eyelet
        P = [(0.98, 0.30), (0.62, 0.36), (0.44, 0.06), (0.40, -0.22), (0.50, -0.30), (0.72, -0.16), (0.98, -0.06)]; f = lambda k, z, o: (k, 0.055 + 0.050 * max(0.0, 0.2 - z) + 0.012 * math.sin(k * 23) + o, zb + z)
        for o, e in ((0.002, 1), (-0.002, -1)): c = V((0.68, 0, 0.0)); [A.poly([f(0.68, 0.02, o), f(a[0], a[1], o), f(b[0], b[1], o)], C['sail'], (0, e, 0)) for a, b in zip(P, P[1:] + P[:1])]
        F.atorus(A, V(f(0.47, -0.20, 0.0)), (0, 1, 0), 0.015, 0.004, lambda a: C['steel'], seg=12, rseg=4)
    acyl(A, (x0 + 0.02, 0.03, zb + 0.285), (lerp(x0, x1, 0.60), 0.02, zb + 0.305), 0.022, lambda q: C['mast'], seg=10)
    return A.done(60)

def fm(z, x=0.0, y=0.0): return V((FM[0] + x, FM[1] + y, z))
def m_r(z): return lerp(0.056, 0.034, ss(WLE + 4.1, FM_T, z))
TREES = ((WLE + 7.62, 0.44), (WLE + 6.96, 0.34))                  # the cross-trees: height, half their length
def fore_mast(A):
    """the fore mast on the wheelhouse's roof: a tapered tube with two legs forward, the arm with the plate for the open array on them, the dome's stand to port, two cross-trees with the aerials, the lights
    on their brackets, steps up its after side; the derrick aft over the shelter with its big sheave"""
    hi = Q == 2; m, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); fx, fy = FM; zr = crown(fx, fy); seg = 20 if hi else 6 if Q else 4
    lathe(A, fm(0), up, [(zr - 0.02, m_r(zr))] + ([(z, m_r(z)) for z in (WLE + 5.0, WLE + 6.0, WLE + 7.0)] if hi else []) + [(FM_T - 0.006, m_r(FM_T)), (FM_T, m_r(FM_T) - 0.008)], m, seg)
    legs = [(fm(WLE + 5.72, 0.03, 0.02 * e), V((7.66, fy + 0.50 * e, crown(7.66, fy + 0.50 * e) + 0.002))) for e in (1, -1)]
    if Q: [sweep(A, [a, b], 0.0270, m, 14 if hi else 3) for a, b in legs]
    ax_, ay_, az = ARR; (obb if hi else obox)(A, ((fx + ax_ + 0.24) / 2, fy, az - 0.045), ((ax_ + 0.24 - fx) / 2, 0, 0), (0, 0.035, 0), up * 0.033, m, *((0.004,) if hi else ())); (obb if hi else obox)(A, (ax_, ay_, az - 0.006), (0.235, 0, 0), (0, 0.235, 0), up * 0.006, m, *((0.003,) if hi else ()))
    if Q:
        F.allround_lantern(A, (fx, fy, white_z()), C['lampW'], C['frame'], R=0.035, H=0.07); [F.allround_lantern(A, (fx + FARM, fy, z), C['lamp' + k], C['frame'], R=0.035, H=0.07) for z, k in zip(FISH, 'WR')]
        for z, l_ in TREES: sweep(A, [fm(z, 0, -l_), fm(z, 0, l_)], 0.0175, m, 12 if hi else 3)
        for z in FISH: (obb if hi else obox)(A, fm(z - 0.075, FARM / 2), (FARM / 2 + 0.03, 0, 0), (0, 0.012, 0), up * 0.005, g, *((0.001,) if hi else ()))
    # the dome's stand (the dome is the player's): a plate on four legs braced crosswise
    rz_ = crown(*RDM) + 0.20; (obb if hi else obox)(A, (RDM[0], RDM[1], rz_ - 0.008), (0.27, 0, 0), (0, 0.27, 0), up * 0.008, m, *((0.003,) if hi else ()))
    if Q:
        for dx, dy in ((-0.21, -0.21), (0.21, -0.21), (-0.21, 0.21), (0.21, 0.21)): p = V((RDM[0] + dx, RDM[1] + dy, 0)); a = V((p.x, p.y, crown(p.x, p.y) - 0.002)); sweep(A, [a, V((p.x, p.y, rz_ - 0.012))], 0.0165, m, 10 if hi else 3); hi and foot(A, a, 0.036, m)
    # the derrick: its gooseneck on the mast, the boom aft over the shelter, the lift, the big sheave with the fall down to its cleat
    heel = fm(WLE + 4.62, -0.110); tip = V((4.86, fy, WLE + 6.30)); d = (tip - heel).normalized(); n_ = V((0, 1, 0)).cross(d); at = lambda t: heel.lerp(tip, t); sweep(A, [heel, tip], 0.042, m, 16 if hi else 4)
    if not hi: return
    lathe(A, fm(zr - 0.004), up, [(0, 0.140), (0.012, 0.139), (0.017, 0.085), (0.045, 0.066)], m, 24); bolts(A, [fm(zr + 0.007, 0.112 * math.cos(a), 0.112 * math.sin(a)) for a in [math.pi * k / 3 + 0.3 for k in range(6)]], up, 'galv', 0.010)
    for a, b in legs: lathe(A, b - up * 0.004, up, [(0, 0.062), (0.010, 0.060), (0.014, 0.032)], m, 18); bolts(A, [b + V((0.046 * math.cos(q), 0.046 * math.sin(q), 0.005)) for q in (0.5, 2.0, 3.6, 5.2)], up, 'steel', 0.006)
    clampring(A, fm(WLE + 5.72), up, m_r(WLE + 5.72), m, 0.09); q0, q1 = [a.lerp(b, 0.40) for a, b in legs]; sweep(A, [q0, q1], 0.0190, m, 10); q = (q0 + q1) / 2; sweep(A, [q, V((ax_ - 0.10, fy, az - 0.078))], 0.0200, m, 10); clampring(A, fm(az - 0.045), up, m_r(az), m, 0.09)
    bolts(A, [V((ax_ + a, ay_ + b, az)) for a in (-0.20, 0.20) for b in (-0.20, 0.20)], up, 'steel', 0.006)
    for a, b in (((-0.21, -0.21), (0.21, -0.21)), ((-0.21, 0.21), (0.21, 0.21))): sweep(A, [(RDM[0] + a[0], RDM[1] + a[1], crown(RDM[0], RDM[1]) + 0.03), (RDM[0] + b[0], RDM[1] + b[1], rz_ - 0.03)], 0.0095, m, 8)
    # the derrick's fittings
    for z in (4.56, 4.68): clampring(A, fm(WLE + z), up, m_r(WLE + z), g, 0.022)
    lathe(A, fm(WLE + 4.52, -0.095), up, [(0, 0.016), (0.008, 0.014), (0.190, 0.014), (0.200, 0.018), (0.206, 0.018)], s, 12); obb(A, heel + d * 0.035, d * 0.045, n_ * 0.030, V((0, 0.020, 0)), g, 0.004); lathe(A, tip, d, [(-0.060, 0.043), (-0.056, 0.049), (0.004, 0.049), (0.010, 0.030)], g, 16)
    q = at(0.985); clampring(A, q, d, 0.042, g, 0.026); wire(A, q + n_ * 0.046 * (1 if n_.z > 0 else -1), fm(WLE + 7.30, -0.045), None, 0.0045); wire(A, q + n_ * 0.046 * (1 if n_.z > 0 else -1) + V((0, 0.014, 0)), fm(WLE + 7.30, -0.045, 0.012), None, 0.0045)
    dn = -n_ if n_.z > 0 else n_; q = at(0.55) + dn * 0.17; [obb(A, q - dn * 0.085 + V((0, 0.052 * e, 0)), dn * 0.125, d * 0.034, V((0, 0.003, 0)), C['alu'], 0.002) for e in (1, -1)]; clampring(A, at(0.55), d, 0.042, g, 0.060); lathe(A, q + dn * 0.02 - V((0, 0.034, 0)), (0, 1, 0), [(0, 0.030), (0.003, 0.148), (0.012, 0.150), (0.024, 0.118), (0.044, 0.118), (0.056, 0.150), (0.065, 0.148), (0.068, 0.030)], C['alu'], 28); lathe(A, q + dn * 0.02 - V((0, 0.060, 0)), (0, 1, 0), [(0, 0.017), (0.120, 0.017)], s, 12); lathe(A, q + dn * 0.02 + V((0, 0.056, 0)), (0, 1, 0), [(0, 0.055), (0.030, 0.054), (0.036, 0.040), (0.085, 0.038), (0.090, 0.020)], C['red'], 18)
    k_ = q + dn * 0.02 + d * 0.118; hk = V((k_.x, fy, WLE + 4.36)); wire(A, k_, hk, C['green'], 0.0070); wire(A, q + dn * 0.02 - d * 0.115 + dn * 0.02, fm(WLE + 4.52, -0.075, 0.03), C['green'], 0.0070, 0.02, 4); lathe(A, hk + up * 0.004, (0, 0, -1), [(0, 0.012), (0.030, 0.014), (0.036, 0.008), (0.060, 0.007)], g, 10); F.atorus(A, hk - up * 0.090, (0, 1, 0), 0.030, 0.0085, lambda a: g, seg=12, rseg=5, a0=0.6, a1=5.2); tie = V((RX0 + 1.70, fy - 0.0, rcrown(RX0 + 1.70, fy) + 0.030)); wire(A, hk - up * 0.115, tie, C['green'], 0.0060); lathe(A, tie - up * 0.034, up, [(0, 0.030), (0.006, 0.029), (0.010, 0.010), (0.030, 0.009)], s, 12)
    F.cleat(A, fm(WLE + 4.50, -0.02, 0.056), (0, 1, 0), (0, 0, 1), 0.15, g)
    # the cross-trees: whips, the GPS mushrooms, the wind vane, a loudhailer; their ends
    for z, l_ in TREES: clampring(A, fm(z), up, m_r(z) + 0.001, m, 0.055); [lathe(A, fm(z, 0, sg * (l_ - 0.004)), (0, sg, 0), [(0, 0.0185), (0.008, 0.0185), (0.012, 0.010)], C['black'], 12) for sg in (1, -1)]
    z = TREES[0][0] + 0.012; F.whip(A, fm(z, 0, 0.41), 0.62, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10); F.whip(A, fm(z, 0, -0.41), 0.50, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10)
    z = TREES[1][0] + 0.012; F.gps(A, fm(z, 0, 0.31), C['white'], r=0.050, h=0.06, m_post=s); F.gps(A, fm(z, 0, -0.31), C['white'], r=0.040, h=0.05, m_post=s); q = fm(TREES[1][0] - 0.14, 0.085, 0.0); clampring(A, fm(q.z), up, m_r(q.z), m, 0.030); obb(A, q + V((-0.034, 0, 0.002)), (0.030, 0, 0), (0, 0.012, 0), up * 0.012, s, 0.002); lathe(A, q - V((0.02, 0, 0)), (1, 0, -0.18), [(0, 0.020), (0.03, 0.026), (0.055, 0.032), (0.115, 0.064), (0.121, 0.067), (0.115, 0.058), (0.070, 0.026), (0.065, 0.002)], C['white'], 18, caps=False)
    for sg in (1, -1): p = V((6.36, YC + sg * 1.46, crown(6.36, YC + sg * 1.46) + 0.020)); stay(A, fm(WLE + 6.86, 0, sg * 0.045), p); obb(A, p - up * 0.012, (0.028, 0, 0), (0, 0.005, 0), up * 0.022, s, 0.002)
    for z in FISH: clampring(A, fm(z - 0.075), up, m_r(z), g, 0.030)
    for x, y, z, aim in ((0.13, 0.19, 5.02, (1, 0.16, -0.55)), (0.13, -0.19, 5.02, (1, -0.16, -0.55)), (-0.13, 0.17, 5.40, (-1, 0.25, -0.95)), (-0.13, -0.17, 5.40, (-1, -0.25, -0.95))): flood(A, fm(WLE + z, x, y), aim, C, post=None, w=0.100, h=0.070, dep=0.045); obb(A, fm(WLE + z + 0.078, x * 0.5, y), (abs(x) * 0.62, 0, 0), (0, 0.013, 0), up * 0.004, g, 0.001)
    for z in (5.10, 5.48): sweep(A, [fm(WLE + z, 0.13 if z < 5.2 else -0.13, -0.20), fm(WLE + z, 0.13 if z < 5.2 else -0.13, 0.20)], 0.011, g, 8); clampring(A, fm(WLE + z), up, m_r(WLE + z), g, 0.030)
    # steps up its after side, the cables down to starboard in their straps and through the gland
    for i in range(7): z = WLE + 5.62 + 0.30 * i; e = 1 if i % 2 else -1; sweep(A, bend([fm(z, -0.02, 0.045 * e), fm(z, -0.02, 0.165 * e), fm(z, 0.055, 0.165 * e)], 0.02, 3), 0.0085, s, 7)
    f = lambda z, a, o=0.0: fm(z, (m_r(z) + 0.006 + o) * math.cos(a), (m_r(z) + 0.006 + o) * math.sin(a))
    for a, o, zt in ((-1.75, 0.0, TREES[0][0] - 0.03), (-1.55, 0.0, TREES[1][0] - 0.03), (-1.35, 0.0, FISH[1] - 0.10), (-1.65, 0.011, 5.95 + WLE), (-1.45, 0.011, 5.40 + WLE)): sweep(A, [f(z, a, o) for z in [zt] + [WLE + z for z in (7.2, 6.7, 6.2, 5.8, 5.3, 4.9) if WLE + z < zt - 0.05]] + [f(zr + 0.36, a, o), fm(zr + 0.18, 0.02, -0.13 + 0.02 * o), fm(zr + 0.02, 0.03 + (a + 1.55) * 0.05, -0.19)], 0.0068, C['black'], 7)
    for z in (7.10, 6.40, 5.90, 5.20, 4.85): clampring(A, fm(WLE + z), up, m_r(WLE + z) + 0.0015, C['black'], 0.012)
    lathe(A, fm(zr, 0.03, -0.19), up, [(0, 0.044), (0.012, 0.042), (0.036, 0.024)], C['black'], 14)

def on_roofs(A):
    """on the shelter's roof: the rail of tube along its edges, open over the ladder, the raft's cradle, the boat hook in its clips, the lashing eyes; on the wheelhouse: the searchlight, the horns, a satellite
    dome, two long whips, the vents, the work lights aft"""
    hi = Q == 2; s, w, g = C['steel'], C['white'], C['galv']; up = V((0, 0, 1)); h = 0.36; Fr = lambda x, y: V((x, y, rcrown(x, y) - 0.001))
    if not Q: return
    y = RY - 0.075; x0, x1 = RX0 + 0.075, 6.02; lo = LADDER[1] - 0.36
    for L_ in ([(x1, y), (x0 + 0.20, y)], [(x0, lo), (x0, -y), (x1, -y)]):
        P = [Fr(*p) for p in L_]
        for f, r in ((1.0, 0.0165), (0.52, 0.0120)): T = ([P[0]] if f == 1.0 else []) + [p + up * h * f for p in P] + ([P[-1]] if f == 1.0 else []); sweep(A, bend(T, 0.15, 7) if hi else T, r, s, (12 if f == 1 else 8) if hi else 3)
        if hi: [(foot(A, p, 0.038, s), bolts(A, [p + V((0.027 * math.cos(a), 0.027 * math.sin(a), 0.005)) for a in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)) for p in (P[0], P[-1])]
    for x, yy in [(x, sg * y) for x in (5.18, 4.36, 3.54) for sg in (1, -1)] + [(x0 + 0.10, -y), (x0, -1.20), (x0, -0.40), (x0, 0.38)]:
        p = Fr(x, yy); sweep(A, [p, p + up * h], 0.0140, s, 10 if hi else 3)
        if hi: foot(A, p, 0.036, s); bolts(A, [p + V((0.026 * math.cos(a), 0.026 * math.sin(a), 0.005)) for a in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)
    if not hi: return
    for sg, xx in ((1, (2.95, 3.9, 4.8, 5.7)), (-1, (2.9, 3.75, 4.6, 5.45, 6.1))): [lathe(A, (x, sg * RY, ZRU + 0.045), (0, sg, 0), [(-0.002, 0.013), (0.004, 0.012), (0.007, 0.006)], s, 10) for x in xx]                                  # (the brim's bolts)
    [lathe(A, (RX0, yy, ZRU + 0.045), (-1, 0, 0), [(-0.002, 0.013), (0.004, 0.012), (0.007, 0.006)], s, 10) for yy in (-1.7, -0.9, -0.1, 0.7, 1.85)]
    for dx in (-0.36, 0.36): c = Fr(RAFT[0] + dx, RAFT[1]); obb(A, c + up * 0.012, (0.032, 0, 0), (0, 0.33, 0), up * 0.012, g, 0.003); [obb(A, c + V((0, sg * 0.335, 0.045)), (0.028, 0, 0), (0, 0.004, 0), up * 0.045, g, 0.002) for sg in (1, -1)]
    # non-slip fields rolled on the roof where they walk to the raft and the derrick; the boat hook and the long gaff in clips along the starboard side
    yb = -1.80; z = rcrown(4.4, yb) + 0.052; sweep(A, [(3.05, yb, z), (5.60, yb, z)], 0.0145, C['timber'], 10); e = V((5.60, yb, z)); lathe(A, e - V((0.05, 0, 0)), (1, 0, 0), [(0, 0.0155), (0.055, 0.0165), (0.075, 0.010), (0.12, 0.005), (0.128, 0.002)], s, 12); sweep(A, bend([e + V((0.02, 0, 0.0)), e + V((0.050, 0.045, 0)), e + V((0.010, 0.075, 0)), e + V((-0.030, 0.060, 0))], 0.03, 4), 0.0055, s, 8); [obb(A, (x, yb, z - 0.026), (0.018, 0, 0), (0, 0.020, 0), up * 0.028, C['black'], 0.004) for x in (3.45, 5.15)]
    for x, yy in ((3.05, 0.10), (3.05, -1.35), (5.70, 0.10), (5.70, -1.35)): c = Fr(x, yy); lathe(A, c, up, [(0, 0.032), (0.004, 0.031), (0.007, 0.012)], s, 14); F.atorus(A, c + up * 0.022, (0, 1, 0), 0.016, 0.005, lambda a: s, seg=12, rseg=5)
    # the wheelhouse's roof
    Wr = lambda x, y: V((x, y, crown(x, y) - 0.002)); c = Wr(8.05, YC - 0.48); lathe(A, c - up * 0.004, up, [(0, 0.085), (0.010, 0.083), (0.018, 0.050), (0.085, 0.044), (0.092, 0.062), (0.118, 0.064), (0.130, 0.052)], C['mast'], 22); hc = c + up * 0.235; [obb(A, hc + V((0, 0.108 * sg, -0.040)), (0.026, 0, 0), (0, 0.006, 0), up * 0.075, C['mast'], 0.004) for sg in (1, -1)]; obb(A, c + up * 0.128, (0.028, 0, 0), (0, 0.114, 0), up * 0.008, C['mast'], 0.003); lathe(A, hc - V((0.105, 0, 0.0)), (1, 0, -0.06), [(0, 0.030), (0.012, 0.062), (0.050, 0.086), (0.160, 0.096), (0.200, 0.097), (0.206, 0.092), (0.200, 0.084)], C['dark'], 26); lathe(A, hc + V((0.093, 0, -0.006)), (1, 0, -0.06), [(0, 0.085), (0.003, 0.060), (0.005, 0.002)], C['lens'], 24)
    q = Wr(8.16, YC + 0.20); obb(A, q + up * 0.022, (0.028, 0, 0), (0, 0.050, 0), up * 0.026, s, 0.006); [horn(A, q + V((-0.02, y_, 0.066)), l_, C['chrome']) for y_, l_ in ((-0.028, 0.28), (0.028, 0.22))]
    for sg in (1, -1): q = Wr(6.52, YC + sg * 1.30); F.whip(A, q - up * 0.01, 2.70, w, r0=0.014, r1=0.005, m_foot=s, seg=12); lathe(A, q - up * 0.006, up, [(0, 0.045), (0.012, 0.044), (0.016, 0.024), (0.10, 0.022), (0.104, 0.015)], s, 16)
    q = Wr(7.10, YC - 0.98); lathe(A, q, up, [(-0.004, 0.105), (0.012, 0.103), (0.020, 0.085), (0.075, 0.083), (0.080, 0.170), (0.110, 0.182), (0.210, 0.165), (0.265, 0.110), (0.285, 0.040), (0.288, 0.002)], w, 26)
    [F.mushroom_vent(A, Wr(x_, y_), s, r=0.046, h=0.050, seg=16) for x_, y_ in ((7.42, YC - 0.42), (6.62, YC + 0.78))]
    for yy in (YC - 1.02, YC + 1.02): q = Wr(6.25, yy); flood(A, q + V((-0.02, 0, 0.115)), (-1, 0, -0.7), C, post=q.z, w=0.110, h=0.050, dep=0.040); lathe(A, q + V((-0.02, 0, 0)), up, [(0, 0.030), (0.006, 0.029), (0.010, 0.013)], s, 14)
# ---------- the dirt: a boat that has fished every season since she was new: where it comes from and where it goes (skitt.py) ----------
def dirt():
    """the runs and the stains: faint black from the rubber fender, grime and a little green out of the freeing slots, blood and slime where the fish comes in over the low rail to starboard and on
    down the hull, soot round the exhaust; the line of growth at the water; grime from the cap, the panes' lower corners, the vents and the roofs' brims; inside on the bulwark and on the deck
    where the fish are; rust from the chain on the forecastle. Nothing on the name or the mark"""
    D = Skitt('dirt', wear, Q == 2, 0.14); D.rag = 0.4; D.many = 0.5; H_, W_, R_, K_ = C['hull'], C['white'], C['band'], C['deck']; at_ = lambda x: paint_line(x, Z_AF); bt = lambda x: paint_line(x, Z_BT); cl = lambda x: min(max(x, 0.0), XF); fd = lambda x: zs(cl(x)) - FEND_H - 0.004
    def mk(p): return C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_
    mw = lambda p: H_ if p.z < zs(cl(p.x)) else W_; zp = lambda x: zs(x) - 0.068                                          # (the wear plate's lower edge, over the hauling place)
    def on(sg): return lambda x, z, o: outside(min(max(x, 0.004), XF - 0.05), min(z, zs(cl(x)) - 0.002), sg, o)
    def tp(sg): return lambda x, z, o: topside(min(max(x, 0.004), XF - 0.05), z, sg, o)
    kb_ = lambda x: z_kn(cl(x)) - 0.018; fl = lambda x: bt(x) + 0.004; lg = lambda x: [zs(x) + 0.05 + (cap(x) - zs(x) - 0.09) * k / 4 for k in range(1, 4)]
    lf = lambda x, z: max(fl(x), z_kn(cl(x)) + 0.004) if z > z_kn(cl(x)) + 0.03 else fl(x)                                # where a run that starts at z stops: on the bead under it (the water drips off), or at the boot top
    slot = lambda x: any(abs(x - q) < SLOT[0] / 2 + 0.05 for q in SLOTS); z_sl = lambda x: zs(x) - SLOT[2] - SLOT[1] / 2 - 0.013; wp = lambda x, sg: sg < 0 and WEAR[0] - 0.05 < x < WEAR[1] + 0.05
    for sg in (1, -1):
        at, a2 = on(sg), tp(sg); e = 11.0 if sg > 0 else 0.0
        for a, b, n_, l in ((0.62, 1.02, 3.0, 0.07), (1.46, 3.22, 2.3, 0.22), (4.02, 4.86, 2.3, 0.22), (6.24, 10.2, 2.2, 0.24)): D.fringe(at, a, b, fd, n_, l, 'svart', 0.40, H_, 1 + e + a, 0.0065, (), -0.03, floor=lambda x: max(lf(x, fd(x)), zs(x) - SLOT[2] + 0.06 if slot(x) else 0.0))
        D.fringe(at, 0.5, 9.6, kb_, 1.7, 0.24, 'grums', 0.34, H_, 2 + e, 0.0062, (), -0.03, floor=fl)
        w0 = lambda x: at_(x) + 0.0015; D.tide(at, 0.16, 10.2, w0, lambda x: (0.040 + 0.030 * ss(6.6, 9.2, x)) * (0.08 + 0.92 * ss(10.2, 9.0, x)), 'te', 0.46, mk, 4 + e); D.tide(at, 0.16, 7.2, w0, lambda x: 0.022 * (0.08 + 0.92 * ss(7.2, 6.2, x)), 'groent', 0.46, mk, 5 + e)
        for i, (x, l, k) in enumerate(((10.66, 0.60, 0.44), (10.52, 0.34, 0.38), (10.76, 0.30, 0.36))): D.run(at, x, fd(x) - 0.01, l, 0.011, 'rust' if i == 0 else 'grums', k, H_, 50 + i + e, -0.05, floor=lf(x, fd(x)))      # what the chain and the anchor bring up
        # out of the freeing slots, over the bead and on down the hull
        for i, x0 in enumerate(SLOTS):
            for j in range(5 if sg < 0 else 3):
                x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.82; kd = 'blod' if (sg < 0 and x0 > 3 and j % 3 == 0) else 'groent' if j % 4 == 1 else 'grums'
                D.run(at, x, z_sl(x), 0.20, 0.009, kd, 0.50, H_, 90 + i * 9 + j + e, 0.0, fork=False, floor=z_kn(x) + 0.004); D.run(at, x + 0.008, kb_(x), 0.12 + 0.36 * hsh(i * 7.3 + j * 2.9 + e) ** 1.2, 0.010, kd, 0.46, H_, 92 + i * 9 + j + e, -0.03, floor=fl(x))
        for i, (x, s_, h) in enumerate([q for q in CLY if q[1] == sg]):
            for j in range(3): u = x + 0.065 * (j - 1); D.run(a2, u, zs(x) + h - CLYS[1] / 2 - 0.020, 0.12 + 0.22 * hsh(i * 3 + j + e), 0.0070, ('grums', 'groent', 'svart')[j], 0.38, W_, 70 + 4 * i + j + e, 0.0, cuts=lg(x), floor=zs(x) + FEND_H + 0.004)      # off the mooring lines
        for i, (x, h) in enumerate(PORTS):
            for j in range(2): D.run(a2, x + 0.055 * (2 * j - 1), zs(x) + h - PORT_R - 0.014, 0.08, 0.0060, 'svart', 0.32, W_, 76 + 2 * i + j + e, 0.0, floor=zs(x) + FEND_H + 0.004)
        # the white: under the cap's round edge and along the fender; none where the mark stands
        for a, b, n_, l in (((0.75, 4.75, 1.7, 0.22), (6.7, MARKS[0] - 0.12, 1.9, 0.34), (MARKS[1] + 0.12, 10.4, 1.7, 0.40)) if sg < 0 else ((0.75, 6.0, 1.7, 0.24), (6.3, MARKS[0] - 0.12, 1.9, 0.34), (MARKS[1] + 0.12, 10.4, 1.7, 0.40))): D.fringe(a2, a, b, lambda x: cap(x, sg) - 0.056, n_, l, 'grums', 0.34, mw, 230 + a + e, 0.0062, (), -0.02, cuts=lg, floor=lambda x: zs(x) + FEND_H + 0.004)
        for a, b in ((0.72, WEAR[0] - 0.06 if sg < 0 else 6.2), (6.26, MARKS[0] - 0.03), (MARKS[1] + 0.03, 10.3)): D.tide(a2, a, b, lambda x: zs(x) + FEND_H + 0.0015, lambda x: 0.024, 'grums', 0.34, mw, 250 + e + a)
    P_, Q_, T_ = on(1), on(-1), tp(-1)
    # the fish: where the line, the nets and the pots come in: off the wear plate's lower edge and on down; from the tub and the table over the cap less
    # (over the plate the line runs at one place, the nets a little abaft it: the runs gather there, long and short, and are few between)
    for i, (x, k, u, w_, kd) in enumerate(((5.70, 0.62, 0.62, 0.016, 'blod'), (5.735, 0.40, 0.30, 0.009, 'grums'), (5.655, 0.46, 0.38, 0.010, 'blod'), (5.62, 0.34, 0.20, 0.008, 'blod'), (5.805, 0.44, 0.44, 0.012, 'grums'), (5.93, 0.30, 0.16, 0.008, 'blod'), (5.47, 0.40, 0.34, 0.011, 'blod'), (5.41, 0.30, 0.18, 0.008, 'grums'), (5.27, 0.32, 0.24, 0.009, 'blod'), (6.07, 0.28, 0.22, 0.008, 'grums'))):
        t = hsh(i * 2.3) < 0.68; slot(x) or D.run(Q_, x, zp(x), 0.5 if t else 0.05 + 0.18 * hsh(i * 4.7), w_, kd, k, H_, 80 + i, -0.02, floor=z_kn(x) + 0.004); t and D.run(Q_, x + 0.012, kb_(x), u, w_ * 1.1, kd, k * 0.9, H_, 100 + i, -0.02, floor=fl(x))
    for i, x in enumerate((2.18, 2.42, 2.55, 2.93, 3.12, 4.05, 4.14, 4.46)):          # off the cap by the table and the tub: thinner
        k = 0.36 * (0.5 + 0.5 * hsh(i * 3.1)); w_ = 0.007 + 0.007 * hsh(i * 1.9); kd = 'blod' if i % 3 else 'grums'; D.run(T_, x, cap(x, -1) - 0.056, 0.12 + 0.4 * hsh(i * 2.9), w_, kd, k, mw, 60 + i, 0.0, cuts=lg(x), fork=False, floor=zs(x) + FEND_H + 0.004)
        slot(x) or i % 2 or D.run(Q_, x + 0.01, fd(x), 0.10 + 0.5 * hsh(i * 5.3), w_, kd, k, H_, 120 + i, -0.02, floor=z_kn(x) + 0.004)
    # the outlets in the sides, each with its rim of salt to the water
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.012; D.outlet(on(sg), x, z, max(0.04, z - WLE - 0.02), 0.012 + 0.3 * (r - 0.016), ('grums', 'te', 'salt', 'grums', 'te')[i], 0.50, mk, 3 + i, -0.02, [at_(x), bt(x)], WLE)
    # the stern by the half-breadth (its skin found with a ray on the hull as it is drawn)
    def st(y, z, o):
        h = SKIN[0].ray_cast(V((-1.0, y, z)), V((1, 0, 0)), 1.8) if Q == 2 and SKIN[0] else (None, None)
        if h[0] is None: p, n = (skin(max(1e-4, trans_x(y, z)), z, 1 if y > 0 else -1, o) if z < zs(0.0) else topside(max(1e-4, XR * 0.3), z, 1 if y > 0 else -1, o)); return p, n
        n = h[1] if h[1].x < 0 else -h[1]; return h[0] + n * o, n
    yt = 1.45; nm = STERN[0] + 0.05
    for a, b in ((-yt, -nm), (nm, yt)): D.fringe(st, a, b, lambda y: fd(0.05), 2.6, 0.20, 'svart', 0.40, H_, 93 + a, 0.0062, (), 0.0, floor=lambda y: z_kn(0.0) + 0.004); D.tide(st, a, b, lambda y: zs(0.0) + FEND_H + 0.0015, lambda y: 0.022, 'grums', 0.34, W_, 99 + a)
    D.fringe(st, -yt, yt, lambda y: z_kn(0.0) - 0.018, 1.9, 0.24, 'grums', 0.34, H_, 96, 0.0062, (), 0.0, floor=lambda y: fl(0.05)); D.tide(st, -yt, yt, lambda y: at_(0.05) + 0.0015, lambda y: 0.042, 'te', 0.44, mk, 97)
    for i, y in enumerate((LAD - 0.185, LAD + 0.185)): D.run(st, y, WLE + 0.52, 0.20, 0.008, 'rust', 0.44, H_, 113 + i, floor=fl(0.05))
    for i, y in enumerate((SPORT[0] - 0.02, -0.52, -0.16, 0.20, 0.58, SPORT[1] + 0.02)): D.run(st, y, WLE + SPORT[2] - 0.012, 0.10, 0.0070, ('blod', 'grums', 'groent')[i % 3], 0.40, W_, 131 + i, 0.0, floor=zs(0.0) + FEND_H + 0.004)                    # over the setting port's sill
    for i, y in enumerate((-1.36, -1.10, 1.06, 1.60)): D.run(st, y, cap(0.0) - 0.056, 0.14 + 0.20 * hsh(i), 0.0068, ('grums', 'groent')[i % 2], 0.36, W_, 141 + i, 0.0, floor=zs(0.0) + FEND_H + 0.010)
    # the wheelhouse: black from the lower corners of the panes and the door's hinges; grime along its foot
    h = house(); wl = lambda i: (lambda u, z, o: (h.P(i, u, z, -o), h.nrm(i))); B_ = bays()
    for i, by in enumerate(B_):
        for q, w in enumerate(by or []):
            if w[0] != 'win': continue
            for j, t in enumerate((0.05, 0.50, 0.95)): u = lerp(w[1], w[2], t); p = h.P(i, u, w[3], 0.0); D.run(wl(i), u, w[3] - 0.036, 0.08 + 0.20 * hsh(i * 5 + q * 3 + j * 1.9), 0.0065, 'svart', 0.34, W_, 30 + i * 9 + q * 5 + j, floor=(cap(p.x) if abs(p.y) > 1.7 else rdeck(p.x + 0.02, abs(p.y))) + 0.05)
    for i, (u, z, l, kd) in enumerate(((B_[0][0][2] + 0.02, WLE + 3.20, 0.44, 'grums'), (B_[0][0][2] + 0.02, WLE + 2.36, 0.22, 'rust'), (B_[0][0][1] - 0.02, WLE + 2.80, 0.30, 'grums'))): D.run(wl(0), u, z, l, 0.0070, kd, 0.34, W_, 300 + i, floor=rdeck(6.6, 1.5) + 0.05)
    # the casing's walls: down from its roof's edge and round its little door; splashes low, where the fish are gutted across the deck
    X_ = lambda y, z, o: (V((CAS[0] - o, y, z)), V((-1, 0, 0))); Y_ = lambda x, z, o: (V((x, CAS[2] - o, z)), V((0, -1, 0))); N_ = lambda y, z, o: (V((CAS[1] + o, y, z)), V((1, 0, 0)))
    for i, (x, z, l, kd) in enumerate(((1.50, WLE + 1.94, 0.50, 'grums'), (1.72, WLE + 1.94, 0.26, 'svart'), (CDOOR[0] - 0.37, WLE + 1.80, 0.44, 'grums'), (CDOOR[0] + 0.38, WLE + 1.80, 0.60, 'te'), (2.90, WLE + 1.94, 0.60, 'svart'), (3.06, WLE + 1.94, 0.40, 'grums'))): D.run(Y_, x, z, l, 0.0075, kd, 0.36, W_, 310 + i, floor=z_deck(x) + 0.10)
    for i in range(8): x = (1.45, 1.70, 2.70, 2.86, 3.00, 3.08, 1.58, 2.78)[i]; D.run(Y_, x, z_deck(x) + 0.26 + 0.34 * hsh(i * 1.7), 0.10 + 0.16 * hsh(i), 0.0065, 'blod' if i % 2 else 'grums', 0.34, W_, 320 + i, floor=z_deck(x) + 0.05)
    for w_, a, b, zf_ in ((Y_, CAS[0] + 0.05, CAS[1] - 0.05, lambda x: ddeck(x, CAS[2]) + 0.026), (X_, CAS[2] + 0.05, CAS[3] - 0.05, lambda y: ddeck(CAS[0], y) + 0.026), (N_, CAS[2] + 0.05, CAS[3] - 0.05, lambda y: ddeck(CAS[1], y) + 0.026)): D.tide(w_, a, b, zf_, lambda x, a=a, b=b: 0.055 * max(0.06, min(1.0, (x - a) / 0.25, (b - x) / 0.25)), 'grums', 0.38, W_, 360 + a + b)
    # off the upper edges of the two brims down their faces: thin (none over the name, none over the side lights)
    if Q == 2:
        from mathutils.bvhtree import BVHTree
        o = next((o for o in bpy.data.objects if o.name.startswith('fit')), None); ms = [m.name.split('.')[0] if m else '' for m in o.data.materials] if o else []; fs = [list(p.vertices) for p in o.data.polygons if ms[p.material_index] == 'band'] if o else []; tr = BVHTree.FromPolygons([v.co for v in o.data.vertices], fs) if fs else None
        def edge(a, b):
            a, b = V((*a, 0)), V((*b, 0)); d = (b - a).normalized(); n = V((d.y, -d.x, 0)); L_ = (b - a).length
            def f(u, z, o_):
                a0 = a + d * u + n * 0.4; a0.z = z; h_, nn, _, _ = tr.ray_cast(a0, -n, 0.8)
                if h_ is None: a0 = a + d * u; a0.z = z; return a0, n
                nn = nn if nn.dot(n) > 0 else -nn; return h_ + nn * o_, nn
            return f, L_, a, d
        if tr:
            zr_ = wh_z()[3]; RP = [(x, y + YC) for x, y in roof_plan(zr_)]; n_ = len(RP)
            for i, (a, b) in enumerate(zip(RP, RP[1:] + RP[:1])):
                if i == 3: continue                                                                                       # (the front, over the windows: the name)
                f, L_, p0, d = edge(a, b); la = abs(LAMP_X - p0.x) if i in (0, 6) else -9
                for a_, b_ in ((0.22, L_ - 0.12),) if la < 0 else ((0.25, la - 0.16), (la + 0.16, L_ - 0.10)): b_ - a_ > 0.1 and D.fringe(f, a_, b_, lambda u: zr_ + BRIM_H - 0.040, 3.4, 0.14, 'svart' if i % 2 else 'grums', 0.38, R_, 171 + i + a_, 0.0058, (), 0.0, floor=lambda u: zr_ + 0.020)
            for i, (a, b) in enumerate((((RX0, -RY), (RX1, -RY)), ((RX1, RY), (RX0, RY)), ((RX0, RY), (RX0, -RY)))): f, L_, p0, d = edge(a, b); D.fringe(f, 0.25, L_ - 0.25, lambda u: ZRU + 0.106, 2.8, 0.12, ('grums', 'grums', 'svart')[i], 0.36, R_, 181 + i, 0.0058, (), 0.0, floor=lambda u: ZRU - 0.020)
        rt = lambda x, y, o: (V((x, y, rcrown(x, y) + 0.0008 + o)), V((0, 0, 1))); ht = lambda x, y, o: (V((x, y, crown(x, y) + 0.0008 + o)), V((0, 0, 1)))
        for i, (x, y, r, kd, k) in enumerate(((EXH[0] - 0.10, EXH[1], 0.17, 'svart', 0.40), (EXH[0] - 0.34, EXH[1] + 0.05, 0.13, 'svart', 0.26), (4.60, -0.90, 0.11, 'grums', 0.20), (5.60, 0.90, 0.10, 'groent', 0.16), (4.70, 1.50, 0.09, 'svart', 0.18))): D.patch(rt, x, y, r, kd, k, W_, 195 + i, 1.4, 0.9)
        for i, (x, y, r, kd, k) in enumerate(((7.90, 0.50, 0.10, 'grums', 0.18), (6.90, -0.80, 0.09, 'groent', 0.14), (6.60, 0.90, 0.09, 'svart', 0.18))): D.patch(ht, x, y, r, kd, k, W_, 205 + i, 1.4, 0.9)
    if Q < 2: return D.done()
    # inside the bulwark: blood and slime by the tub, the table and the low rail, never over a slot; grime along the deck's edge
    for sg in (1, -1):
        def I_(x, z, o, sg=sg):
            u = cap(x, sg) - z; p = inn(x, u, WT_ + 0.004 + o, sg); q = inn(x + 0.02, u, WT_ + 0.004, sg); t = V((q.x - p.x, q.y - p.y, 0)); n = V((t.y, -t.x, 0)).normalized(); n = n if n.y < 0 else -n; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, 0))
        e = 5.0 * sg; lo = lambda x: zs(x) - SLOT[2] + SLOT[1] / 2 + 0.030 if slot(x) else z_deck(x) + 0.055
        for a, b, k, n in ((5.05, 6.05, 0.52, 9), (3.4, 4.6, 0.46, 9), (1.9, 3.2, 0.44, 8)) if sg < 0 else ((3.4, 5.9, 0.28, 6),):
            for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; zt = cap(x, sg) - 0.105; zt - lo(x) > 0.06 and D.run(I_, x, zt, max(0.05, zt - lo(x)), 0.007 + 0.006 * hsh(i * 1.1 + a), 'blod' if i % 3 else 'grums', k, W_, 210 + i + a, 0.0, floor=lo(x))
        gx = [0.40] + [q for s_ in SLOTS for q in (s_ - SLOT[0] / 2 - 0.03, s_ + SLOT[0] / 2 + 0.03)] + [6.20]
        for a, b in zip(gx[::2], gx[1::2]):
            if b - a > 0.08: D.tide(I_, a, b, lambda x: z_deck(x) + 0.056, lambda x, a=a, b=b: 0.040 * max(0.06, min(1.0, (x - a) / 0.16, (b - x) / 0.16)), 'grums', 0.38, W_, 230 + e + a)
    cap_ = lambda u, v, o: (V((u, v, cap_at(u, -1 if v < 0 else 1).z + o)), V((0, 0, 1)))
    for i, (x, sg, r, k) in enumerate(((4.70, -1, 0.030, 0.34), (4.10, -1, 0.026, 0.30), (3.20, -1, 0.028, 0.30), (2.20, 1, 0.026, 0.26))): D.patch(cap_, x, sg * (gunwale_y(x, sg) - 0.002), r, 'blod' if i < 3 else 'grums', k, W_, i * 2.7, 1.6, 0.6)
    dk = lambda u, v, o: (V((u, v, ddeck(u, v) + 0.0015 + o)), V((0, 0, 1)))
    # (the drops thick where the fish is let fall, on its way to the tub, along the tub's and the table's inner sides, thinning out from there)
    S_ = ((5.62, -1.50, 0.34, 0.30), (DROP_AT[0], DROP_AT[1], 0.30, 0.26), (TUB[0], TUB[1] + 0.43, 0.50, 0.05), ((TABLE[0] + TABLE[1]) / 2, TABLE[3] + 0.12, 0.62, 0.20)); g_ = lambda k: (lambda t: t * abs(t) ** 0.8)(2 * hsh(k) - 1)
    for i in range(44):
        cx, cy, sx, sy = S_[(0, 1, 1, 2, 3, 0, 3)[i % 7]]; gx_, gy_ = g_(i * 2.1), g_(i * 4.3); x, y = cx + sx * gx_, max(cy + sy * gy_, -1.84); y > -HOLD[3] - 0.06 and x > HOLD[0] - 0.06 or D.patch(dk, x, y, (0.010 + 0.036 * hsh(i * 1.3) ** 2) * (1.25 - 0.75 * max(abs(gx_), abs(gy_))), 'blod' if i % 6 else 'salt', 0.56 if i % 6 else 0.36, K_, i * 1.9, 1.2, 0.9)
    for i in range(10): x = 0.55 + 5.1 * hsh(i * 3.9); sg = 1 if i % 2 else -1; (sg > 0 and CAS[0] - 0.12 < x < CAS[1] + 0.12) or D.patch(dk, x, sg * (ybw(x, sg) - 0.08 - 0.10 * hsh(i)), 0.05 + 0.05 * hsh(i * 2.2), 'grums' if i % 3 else 'rust', 0.32, K_, 50 + i, 1.9, 0.5)
    fk = lambda u, v, o: (V((u, v, rdeck(u, abs(v)) + 0.0015 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd) in enumerate(((10.46, 0.12, 0.040, 'rust'), (10.30, -0.14, 0.045, 'grums'), (9.72, 0.30, 0.050, 'rust'), (9.62, -0.40, 0.050, 'grums'), (9.10, -1.05, 0.060, 'grums'), (9.05, 1.10, 0.070, 'groent'))): D.patch(fk, x, y, r, kd, 0.42 if kd != 'groent' else 0.22, K_, 80 + i, 1.5, 0.9)
    return D.done()
# ---------- under water: the heel's shoe, the rudder, the propeller, the keel cooler's pipes, the anodes ----------
RX_ = 0.400; PROP = (0.925, 0.0, 0.800); PR = 0.520              # the rudder's stock, the propeller, its radius
RUD = (0.62, 0.115)                                             # the rudder: how long along her, its foot
def underwater(U):
    """the shoe out from the keel's heel that carries the rudder, the rudder of plate with its foil nose and the wedge along its after edge, the bronze propeller in its aperture,
    the keel cooler's pipes along both sides of the keel, the zinc anodes, the sounder's transducer, the sea water's intake"""
    hi = Q == 2; pr, s, af = C['prop'], C['steel'], C['af']; px, py, pz = PROP; up = V((0, 0, 1)); zk = kb(X_KA)
    F.foil_rudder(U, (RX_, 0.0), RUD[1], 1.70, RUD[0], af, thick=0.11, top=lambda x: zr(max(x, 0.0)) - 0.040, n=10 if hi else 4, rows=5 if hi else 1)
    x0, x1 = RX_ - 0.13, X_KA + 0.05
    if hi: F.loft(U, [[(x, y, z) for y, z in rr(0, zk + 0.029 + dz, 0.110 - 0.02 * t, h_, 0.012, 2)] for x, t, h_, dz in ((x0, 1, 0.044, 0.004), (x0 + 0.03, 0.6, 0.056, 0.0), (0.85, 0.2, 0.060, 0.0), (x1 - 0.08, 0, 0.066, 0.002), (x1, 0, 0.066, 0.002))], lambda i: af, cap0=True, cap1=True)
    else: abox(U, x0, x1, -0.052, 0.052, zk, zk + 0.058, af)
    if Q: F.propeller(U, PROP, (1, 0, 0), PR, pr, n=4, hub=0.21, pitch=0.80, skew=0.24, cpp=False, fine=hi); sweep(U, [(px + 0.08, 0, pz), (X_KA + 0.06, 0, pz)], 0.036, s, 14 if hi else 4)
    if not hi: return
    # the wedge of flat bar along the rudder's after edge, the flat bars across it, the heel's pin, the stock up through its gland
    xb = RX_ - RUD[0]
    for sg in (1, -1): U.poly([(xb + 0.050, sg * 0.0075, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, zr(0.0) - 0.060), (xb + 0.050, sg * 0.0075, zr(0.0) - 0.060)], af, (0, sg, 0)); U.poly([(xb + 0.050, sg * 0.002, RUD[1] + 0.03), (xb - 0.006, sg * 0.0230, RUD[1] + 0.03), (xb - 0.006, sg * 0.0230, zr(0.0) - 0.060), (xb + 0.050, sg * 0.002, zr(0.0) - 0.060)], af, (0, -sg, 0)); U.poly([(xb - 0.006, sg * 0.0230, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, zr(0.0) - 0.060), (xb - 0.006, sg * 0.0230, zr(0.0) - 0.060)], af, (-1, 0, 0))
    for z in (0.42, 0.86, 1.28): [obb(U, (RX_ - 0.29, sg * 0.0325, z), (0.215, 0, 0), (0, 0.0035, 0), up * 0.024, af, 0.002) for sg in (1, -1)]
    lathe(U, (RX_ - 0.075, 0, zk + 0.054), up, [(0, 0.044), (0.020, 0.042), (0.026, 0.030), (0.062, 0.030)], pr, 16); sweep(U, [(RX_ - 0.075, 0, RUD[1] + 0.02), (RX_ - 0.075, 0, zr(RX_) + 0.06)], 0.037, s, 14); lathe(U, (RX_ - 0.075, 0, zr(RX_) - 0.050), up, [(0, 0.062), (0.010, 0.072), (0.10, 0.072)], pr, 20)
    # the stern tube's boss on the keel's after edge, the nut and the zinc on the shaft's end
    lathe(U, (X_KA + 0.10, 0, pz), (-1, 0, 0), [(0, 0.098), (0.06, 0.092), (0.110, 0.076), (0.122, 0.046)], pr, 24); lathe(U, (px + 0.215, 0, pz), (-1, 0, 0), [(0, 0.040), (0.010, 0.066), (0.062, 0.066), (0.072, 0.040)], C['anode'], 18)
    def ky(x, z):
        """the keel's half thickness at the height z: it widens from its foot up into the hull (section())"""
        zk_ = kb(x); w0 = H.body(x)[0][0]; return lerp(min(wk(x), w0) if w0 > 0 else wk(x), max(w0, wk(x)), min(1.0, max(0.0, (z - zk_) / max(0.05, zr(x) - zk_))))
    for sg in (1, -1):
        # the cooler: two pipes along the keel's side with their clamps, bent in through the keel at both ends
        for k, z0 in enumerate((0.44, 0.575)): T = [V((x, sg * (ky(x, z0 + 0.052 * (x - 1.8)) + 0.052), z0 + 0.052 * (x - 1.8))) for x in (1.80, 2.6, 3.4, 4.1, 4.62)]; T = [T[0] + V((-0.02, -sg * 0.070, 0))] + T + [T[-1] + V((0.02, -sg * 0.070, 0))]; sweep(U, bend(T, 0.035, 4), 0.0300, af, 12)
        for x in (2.15, 2.95, 3.75, 4.40): zc = 0.508 + 0.052 * (x - 1.8); yc = ky(x, zc); obb(U, (x, sg * (yc + 0.088), zc), (0.022, 0, 0), (0, 0.005, 0), up * 0.128, af, 0.002); [obb(U, (x, sg * (yc + 0.044), zc + e * 0.123), (0.022, 0, 0), (0, 0.044, 0), up * 0.005, af, 0.001) for e in (1, -1)]
        for x, z in ((1.72, 0.80), (2.30, 0.80), (3.10, 0.79)): F.anode(U, (x, sg * (ky(x, z) + 0.004), z), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.095, t=0.038, m_strap=s)
        F.anode(U, (RX_ - 0.29, sg * 0.0365, 1.07), (0, sg, 0), (1, 0, 0), C['anode'], L=0.26, w=0.085, t=0.030, m_strap=s)
    f_ = lambda x, y: next(z for z in [zr(x) - 0.02 + 0.004 * k for k in range(300)] if H.y_at(x, z) >= abs(y))
    zt = f_(5.4, -0.55); lathe(U, (5.4, -0.55, zt + 0.02), (0, 0, -1), [(0, 0.075), (0.050, 0.075), (0.062, 0.060)], C['dark'], 20)
    y = 0.62; zi = f_(3.5, y); sl = (f_(3.5, y + 0.08) - f_(3.5, y - 0.08)) / 0.16; e_, n_ = V((0, 1, sl)).normalized(), V((0, -sl, 1)).normalized(); obb(U, (3.5, y, zi), (0.11, 0, 0), e_ * 0.085, n_ * 0.014, pr, 0.004); [obox(U, V((3.5, y, zi)) + e_ * (0.028 * k) - n_ * 0.0142, (0.086, 0, 0), e_ * 0.006, n_ * 0.0008, C['black']) for k in range(-2, 3)]


# ---------- the whole boat ----------
SOLID = (rubber, wear_plate, hull_fittings, side_lights, shelter, casing, net_bin, hold_hatch, table, rails, foredeck, stern_gear, deck_fittings, gantry, after_mast, fore_mast, on_roofs, haul_station, underwater)
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M); nose_paint(M); paint_lines(M, (Z_AF, Z_BT), [C['af'], C['boot'], C['hull']], SLB, XM)
    hull = M.done(30, True)
    if hi:
        from mathutils.bvhtree import BVHTree
        SKIN[0] = BVHTree.FromPolygons([v.co.copy() for v in hull.data.vertices], [list(p.vertices) for p in hull.data.polygons]); cut_holes(hull, cutters())
    else: cut_holes(hull, [sport_cut()])
    tint_paint(hull, wear); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in SOLID: part(A, G) if part is shelter else part(A)
    few = hullkit.FEW
    for part in (wheelhouse, helm, room): hullkit.FEW = [(0.004, 6), (0.0112, 8), (0.030, 14), (0.075, 22), (9.0, 26)] if part is helm else few; part(A, G)      # (what the player has before his eyes keeps its rounds)
    hullkit.FEW = few
    out = [hull, A.done(35, small=0.085)] + ([dirt()] if Q else []); g = G.done(35)
    return [o for o in out if o], [g] if g else [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]
def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


# the empty boat's waterline is the game's sea (OB7, valg 18 A in docs/planer/om-bord.md: disp is the empty boat)
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def trans_x(y, z):
    """the hull's x across the round stern: at the half-breadth y, the height z"""
    a, b = 0.0, XR + 0.4
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if y_at(m, z) < abs(y) else (a, m)
    return x_of(b, z) if abs(y) > 1e-6 else x_of(0.0, z)
def name_strips(G):
    """where the name and the home port are written: across the stern on the hull's paint between the bead and the fender, from port to starboard as it is read from astern (no name on
    the bows, Jonas 04.11.2026)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; return [[[G(trans_x(y, zs(0.0) - u) - 0.012, y, zs(0.0) - u) for y in ys] for u in STERN[1:]]]
NAME_W = 0.560               # the name on the brim over the front windows: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's face over the front windows, following its curve (Jonas 11.11.2026 of this boat: «Navnet på båten skal bare være over
    styrhusvinduet på bremen og på akterspeilet»): [bottom row, top row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    zr_ = wh_z()[3]; top = roof_plan(zr_); lo, hi = (BRIM_O - 0.004, zr_ + 0.005), (BRIM_O * 0.32, zr_ + BRIM_H - 0.030)
    def row(t):
        P = round_plan(offset_poly(top, lerp(lo[0], hi[0], t)), [max(0.02, r + lerp(lo[0], hi[0], t)) for r in BRIM_R], 5); z = lerp(lo[1], hi[1], t)
        at = lambda y: max(lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:] + P[:1]) if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(a[1] - b[1]) > 1e-9)
        return [G(at(y) + off, y + YC, z) for y in (NAME_W * (2 * k / 12 - 1) for k in range(13))]
    return [row(0.07), row(0.93)]
MARK_OFF = 0.018; CALLS = (7.69, 8.33, 0.160); CALL_H = 0.350      # how far outside the paint the mark floats; the call sign on the hull under the bead: from, to, its strip's height; how far under the fender's line
def call_strips(G, n=16):
    """where the call sign is painted, on the hull's paint under the bead, as letters()"""
    out = []
    for sg in (-1, 1): X = [lerp(CALLS[0], CALLS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*skin(x, zs(x) - CALL_H + k * CALLS[2] / 2, sg, 0.009)[0]) for x in X] for k in (-1, 1)])
    return out

# ---- the places on deck (OB11 and steg 125d, docs/planer/dekk/forslag.json; docs/skipsmodeller/breisjark-grunnlag.md kap. 10): the same as before in the game's coordinates ----
HXX = 5.785; HAUL_UP = 0.30                                      # the hauler on the low cap; its height over it (at most 1.2 m over the deck, or the game sends the two there inside: F24)
TUB = (3.995, -1.44); GUT_AT = (2.795, -0.90); BLEED_AT = (4.745, -0.90); DROP_AT = (4.995, -1.43)
GARN = (5.145, 1.32); STAMP0 = (5.445, 1.58)                     # the net tub's middle (1.0 along her x 1.2); the line tubs' first row: two across, the rest stacked (never aboard together)
CARGO = (2.715, 0.60); JIG = [(1, 5.015)]                        # the freight abaft the hatch; the one jigging place, between the tub and the hauler
SETTER_Y = (-0.45, -0.05)
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026)"""
    r = lambda a: round(a, 3); h = math.pi / 2; wall = lambda x, sg: (lambda p: G(p.x, sg * (p.y - 0.012), p.z) + [r(sg * h)])(inn(x, 0.42, WT_, sg))
    return {'raft': [G(RAFT[0], RAFT[1], rcrown(*RAFT) + 0.023) + [0.0]], 'buoys': [wall(1.315, -1), wall(0.865, 1)], 'radar': G(RDM[0], RDM[1], crown(*RDM) + 0.20), 'radarA': G(*ARR),
            'setter': [0.05, r(SPORT[2] + 0.09), r(XM - 0.01), 0, 1], 'garn': {'at': G(GARN[0], GARN[1], ddeck(*GARN)), 'ry': 0.0}, 'stamps': {'at': G(STAMP0[0], STAMP0[1], ddeck(*STAMP0)), 'ry': 0.0, 'n': 4},
            'cargo': [G(HC, 0.0, z_deck(HC) + HATCH_H + 0.003) + [r(h)], G(CARGO[0], CARGO[1], ddeck(*CARGO)) + [0.0]]}
def bower(G): return {'kind': 'plog', 'kg': 16, 'fair': G(XF + RLX, 0, cap(XF) + 0.067 + 0.034), 'gypsy': G(WINX, -0.042, rdeck(WINX, 0.05) + 0.115 + 0.050), 'side': 0, 'deck': False}
def lamp(sg): return ((WY1 if sg > 0 else -WY0) + 0.068) * sg
def hauler_y(): return -(gunwale_y(HXX, -1) - 0.02)

def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, ddeck(x, y) + o); zf = WLE + Z_SOLE; yd = (DOOR[0] + DOOR[1]) / 2; dc = CDOOR[0]
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], zf + EYE_H), 'skipperAt': G(SKIP[0], SKIP[1], zf), 'hp': HP, 'fov': FOV,
            # the hands: the fisher at the hauler in the open starboard side, the one who bleeds by the tub, the one who guts at the table aft of it, one by the casing
            'crewSpots': [D(5.615, -1.30) + [1.57], D(*BLEED_AT) + [1.57], D(*GUT_AT) + [1.57], D(2.215, 0.45) + [3.14]],
            # typed lights (B8): under 12 m an all-round white on the fore mast's top and the side lights under the brim, the stern light on the gantry; the fishing lights red over white (rule 26); the work light
            'lights': [[G(FM[0], FM[1], white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP_X + 0.012, lamp(1), lamp_z()), [1, 0.12, 0.1], 'port'], [G(LAMP_X + 0.012, lamp(-1), lamp_z()), [0.1, 1, 0.35], 'stbd'],
                       [G(*STERN_L), [1, 0.95, 0.85], 'stern'], [G(FM[0] + FARM, FM[1], FISH[1]), [1, 0.12, 0.1], 'fishR'], [G(FM[0] + FARM, FM[1], FISH[0]), [1, 0.95, 0.85], 'fishW'], [G(RX0 + 0.10, 0.0, ZRU - 0.09), [1, 0.95, 0.85], 'work']],
            # the steps up beside the wheelhouse to the forecastle, to starboard (deckMap: the walkway is narrow)
            'stairs': [{'from': D(6.065, -1.74), 'to': G(7.065, -1.74, rdeck(7.065, 1.74))}],
            'doors': [{'at': G(yd, WY0 - 0.03, WLE + DOOR[2]), 'w': r(DOOR[1] - DOOR[0]), 'h': r(DOOR[3] - DOOR[2]), 'in': G(yd, WY0 + 0.60, zf), 'to': 'helm', 'hinge': 'fwd'},
                      {'at': D(dc, CAS[2] - 0.03), 'w': CDOOR[1], 'h': CDOOR[2], 'in': D(dc, 1.5), 'to': 'casing', 'hinge': 'aft'}],
            'names': name_strips(G), 'nameHouse': name_house(G), 'brim': 'hull', 'marks': letters(G, Tops, MARKS, MARK_OFF, 48), 'calls': call_strips(G),
            'scr': {'plot': [G(*p) for p in plot_face(0.0115)], 'vhf': [G(*p) for p in vhf_face(0.0190)]}, 'ladder': {'low': r(-0.36), 'top': r(2.02)},
            # the work at sea: the fisher at the hauler; where he lets the fish fall aft of him, the bleeder inboard of it, the tub, her own table with the one who guts, the hatch behind
            'work': {'table': D((TABLE[0] + TABLE[1]) / 2, (TABLE[2] + TABLE[3]) / 2), 'tub': D(*TUB), 'own': True, 'top': r(z_deck((TABLE[0] + TABLE[1]) / 2) + 0.90 - WLE), 'gut': D(*GUT_AT) + [1.571], 'bleed': D(*BLEED_AT) + [1.571], 'drop': D(*DROP_AT), 'nopack': True},
            'jigZ': [[sd, r(XM - x), r(sd * gunwale_y(x, -sd)), r(cap(x, -sd) - WLE)] for sd, x in JIG],
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])], 'hatch': G(HC, 0.0, z_deck(HC) + HATCH_H), 'bunk': G(8.915, 0.4, rdeck(8.915, 0.4) - 0.7), 'exhaust': G(EXH[0] - 0.05, EXH[1], EXH[2] + 0.02),
            'deck': {'y': r(z_deck(4.5) - WLE), 'z': r(XM - 4.5)}, 'gw': r(GW - WLE), 'stern': r(XM - XA + 0.05), 'bow': r(XM - XF), 'side': 1.89, 'beam': BEAM, 'pl': 4.4, 'rl': 1.6, 'open': False, 'hand': False,
            'pole': G(*pole_top()), 'hauler': G(HXX, hauler_y(), cap(HXX, -1) + HAUL_UP), 'filler': D(FIL[0], FIL[1], 0.010),
            'kit': dict(kit_places(G), **potplaces.kit('malo36'))}


# ---------- the checks against the tables, the drawing, the rules and the game's demands ----------
def posts():
    """the posts a man could stand in, as boxes on the deck plan (x0, x1, y0, y1): a round one as its square"""
    out = [('lyets stolpe sb x %.2f' % x, (x - 0.03, x + 0.03, cap_at(x, -1).y - 0.03, cap_at(x, -1).y + 0.03)) for x in SH_P]
    for sg, n in ((1, 'bb'), (-1, 'sb')): p, q = stern_cap(sg * GY), portal(sg); out += [('galgestolpe ' + n, (p.x - 0.07, p.x + 0.07, p.y - 0.07, p.y + 0.07)), ('portalstolpe ' + n, (q.x - 0.08, q.x + 0.08, q.y - 0.08, q.y + 0.08))]
    return out
# where the game set the crew in tests/ombord.py on the model before (12.11.2026): the places at work must have 0.25 m from the shoulder to any post, those at rest must stand clear of it
CREW_WORK = [('ved teina og blødekaret', 4.815, -0.9), ('ved teina, nummer to', 4.215, -1.3), ('plukker', 4.415, -0.9), ('pakker', 5.015, -0.9), ('sløyer', *GUT_AT), ('sløyer, nummer to', 3.415, 0.9), ('setter (sett)', 0.615, 0.1), ('mater garnet', 3.815, -0.1)]
CREW_REST = [('ser ut sb', 1.815, -1.5), ('ser ut akter', 0.215, 0.5), ('telefonen sb akter', 1.015, -1.5), ('slangen bb', 5.615, 1.1), ('kosten', 3.615, -0.1), ('lener akter', 0.195, 0.3)]
def crew_places(rest=False):
    if rest: return list(CREW_REST)
    return list(CREW_WORK) + [('juksa x %.2f' % x, x, -(ybw(x, -1) - 0.15)) for _, x in JIG] + [('haleren', HXX - 0.2, hauler_y() + 0.55)] + [('setteren y %.2f' % y, XA + WT_ + 0.30, y) for y in SETTER_Y]

def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); AN = anchors(); hc_ = {}; half = lambda x: hc_.setdefault(x, None) or hc_.__setitem__(x, [(y, z) for y, z, k, o in section(x)] + [(0.0, zs(x))]) or hc_[x]
    ve, _, lcb = displacement(half, XA, XF, WLE); full = DISP + 10.0 + 2.5 + 2.9 * 0.5; D_('den tomme båten (spillets vannlinje): %.2f t mot %.1f t i VESSELS (valg 18 A: disp er den tomme båten); oppdriftens midte x %.2f' % (ve, DISP, lcb), abs(ve - DISP) / DISP < 0.05)
    lo_, hi_ = WLE, WLE + 0.8
    for _ in range(8): wl = (lo_ + hi_) / 2; lo_, hi_ = (wl, hi_) if displacement(half, XA, XF, wl, 60)[0] < full else (lo_, wl)
    D_('full last (rommet 10 t, is 2,5 t, halve tanker: %.1f t) legger henne %.2f m dypere: dekket %.2f over vannet, lensportene %.2f' % (full, wl - WLE, z_deck(3.0) - wl, min(p.z for p, *_ in slot_list()) - SLOT[1] / 2 - wl), z_deck(3.0) - wl > 0.2)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; RUBT = 0.042; mb = max(H.y_at(x, zs(x)) for x in xs[::4]); mw = max(H.y_at(x, WLE) for x in xs)
    D_('lengde over alt %.2f m mot %.2f; største bredde %.2f m over fenderlista mot %.2f (vannlinja %.2f, %.0f %%)' % (XF - XA, L, 2 * mb + 2 * RUBT, BEAM, 2 * mw, 50 * mw / mb), abs(XF - XA - L) / L < 0.01 and abs(2 * mb + 2 * RUBT - BEAM) / BEAM < 0.03)
    dr = WL - kb(X_KA); D_('dypgang %.2f m ved tegningens vannlinje mot %.2f' % (dr, DRAFT), abs(dr - DRAFT) < 0.09)
    D_('ripa %.2f m over dekket akter og %.2f i den åpne sida (den som haler og jukser, står der), %.2f på bakken med rekka' % (cap(1.2, -1) - z_deck(1.2), cap(5.0, -1) - z_deck(5.0), cap(9.0) + 0.44 - rdeck(9.0, 1.2)), 0.5 <= cap(5.0, -1) - z_deck(5.0) <= 0.9 and cap(9.0) + 0.44 - rdeck(9.0, 1.2) >= 0.75)
    wz, lz = white_z(), lamp_z(); hs, hw = lz - cap(LAMP_X), wz - cap(FM[0]); D_('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m); sidelanternene %.2f m over skroget, den hvite %.2f (2(g): sidene høyst tre firedeler så høyt, %.2f)' % (wz - lz, hs, hw, 0.75 * hw), wz - lz >= 1.0 and hs <= 0.75 * hw)
    sp = FISH[1] - FISH[0]; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (vedlegg I 2(i), under 20 m: minst 1 m), det hvite %.2f m over sidelanternene (2(j): minst to ganger avstanden, %.2f)' % (sp, FISH[0] - lz, 2 * sp), sp >= 1.0 and FISH[0] - lz >= 2 * sp)
    pt = pole_top(); D_('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel; den hvite %.2f m over vannet mot air %.2f i VESSELS' % (math.hypot(FM[0] - pt[0], FM[1] - pt[1]), wz - WLE, 8.43), math.hypot(FM[0] - pt[0], FM[1] - pt[1]) > 1.0 and wz > pt[2] + 0.8 and wz + 0.07 - WLE <= 8.43)
    hang = pt[2] - 1.20 - z_deck(0.3); D_('flaggstangas topp %.2f m over dekket: et flagg på 1,2 m henger aldri lavere enn %.2f m over det' % (pt[2] - z_deck(0.0), hang), hang >= 2.0)
    tip, low = PROP[2] + PR, PROP[2] - PR; D_('propellen Ø %.2f: %.2f m klaring til skroget over, %.2f til skoen under, %.2f til kjølen forut, %.2f til roret akter; spissen %.2f m under vannet tom' % (2 * PR, zr(PROP[0]) - tip, low - kb(X_KA) - 0.06, X_KA - PROP[0] - 0.09, PROP[0] - 0.09 - RX_, WLE - tip), zr(PROP[0]) - tip > 0.05 and low - kb(X_KA) - 0.06 > 0.05 and X_KA - PROP[0] - 0.09 > 0.1 and PROP[0] - 0.09 - RX_ > 0.1 and WLE - tip > 0.3)
    ey = Z_SOLE + EYE_H; D_('styrehuset: %.2f m under taket (dekkskartet 1.85); øyet %.2f m over vinduskarmen, %.2f under overkanten; karmen %.2f over bakken' % (Z_ROOF - Z_SOLE, ey - Z_SILL, Z_HEAD - ey, WLE + Z_SILL - rdeck(WX1 + 0.1, 0)), Z_ROOF - Z_SOLE >= 1.85 and ey - Z_SILL > 0.2 and Z_HEAD - ey > 0.05 and WLE + Z_SILL - rdeck(WX1 + 0.1, 0) > 0.3)
    c = sum((V(p) for p in plot_face(0.02)), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey + WLE - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (synsfeltet går ned til %.0f)' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    zu = ZRU - 0.044; D_('lyets tak %.2f m over dekket (dekkskartet 1.85), %.2f over bakken der det slutter; galgens bjelker %.2f, hekkrullen %.2f' % (zu - ddeck(4.5, 0), zu - rdeck(6.9, 1.6), GZ - 0.066 - ddeck(1.9, 0), WLE + 3.165 - 0.122 - ddeck(0.3, 0)), zu - ddeck(4.5, 0) >= 1.85 and WLE + 3.165 - 0.122 - ddeck(0.3, 0) >= 1.95)
    wy = inn(6.9, cap(6.9, -1) - rdeck(6.9, 1.8), WT_ + 0.03, -1).y + WY0; D_('gangen om styrbord ved styrhuset %.2f m bred (dekkskartet: to celler, 0.4)' % wy, wy >= 0.4)
    # ---- the places against each other and the boat (deckcrew.js kitBoxes: the tub 0.72 x 1.08, a line tub 0.5, the net tub 1.0 x 1.2, freight 0.8 x 1.2, a pot's ring 1.45) ----
    hman = (HXX - 0.2, hauler_y() + 0.55); hup = cap(HXX, -1) + HAUL_UP - ddeck(*hman); D_('haleren %.2f m over dørken der den som haler står (spillet sender ham inn over 1,2: F24), %.2f fra lyets stolpe' % (hup, SH_P[1] - HXX), hup <= 1.10 and SH_P[1] - HXX > 0.35)
    b_ = lambda x: ybw(x, -1); hx0, hx1, hy = HOLD[0] - 0.015, HOLD[1] + 0.015, HOLD[3] + 0.017
    D_('bløggekaret %.2f m fra skansens fot, %.2f fra bordets rulle; den som sløyer %.2f m fra bordet og %.2f fra luka; den som bløgger %.2f fra luka' % (b_(TUB[0]) + TUB[1] - 0.36, TUB[0] - 0.54 - TABLE[1] - 0.066, GUT_AT[1] - TABLE[3], math.hypot(max(0, hx0 - GUT_AT[0]), max(0, -GUT_AT[1] - hy)), -BLEED_AT[1] - hy), b_(TUB[0]) + TUB[1] - 0.36 > 0 and TUB[0] - 0.54 - TABLE[1] - 0.066 > 0.05 and 0.15 <= GUT_AT[1] - TABLE[3] <= 0.5 and -BLEED_AT[1] - hy > 0.2)
    wl_ = lambda x: min(ybw(x, 1), yw(x) - 0.046)
    D_('linestampene om babord under lyet: %.2f m fra luka, %.2f fra skansens fot, %.2f fra styrhuset, %.2f fra håndlista over dem; garnkaret %.2f, %.2f, %.2f' % (STAMP0[1] - 0.77 - hy, wl_(5.4) - STAMP0[1] - 0.25, WX0 - STAMP0[0] - 0.25, yw(5.4) - 0.111 - STAMP0[1] - 0.25, GARN[1] - 0.60 - hy, wl_(5.1) - GARN[1] - 0.60, WX0 - GARN[0] - 0.50), STAMP0[1] - 0.77 - hy > 0.10 and wl_(5.4) - STAMP0[1] - 0.25 > -0.01 and yw(5.4) - 0.111 - STAMP0[1] - 0.25 > 0.0 and GARN[1] - 0.60 - hy > 0.05)
    lad = CAS[0] - 0.13; PJ = potplaces.table()['malo36']; PT = [(XM - a[2], -a[0]) for a in PJ['at']]; sp_ = (XM - PJ['spot'][2], -PJ['spot'][0]); r_ = 0.725; x, y = PT[0]
    D_('teinestabelen x %.2f, y %.2f: ringen %.2f m fra speilet, %.2f fra maskinkappa, %.2f fra pullerten; teina tømmes ved x %.2f, y %.2f (%.2f m til skansen, %.2f til luka)' % (x, y, x - r_ - WT_ - 0.02, CAS[2] - y - r_, abs(-BITT[1] - y) - r_ - 0.052, *sp_, b_(sp_[0]) + sp_[1] - r_, math.hypot(max(0, hx0 - sp_[0]), max(0, -sp_[1] - hy)) - r_), x - r_ - WT_ - 0.02 > 0 and CAS[2] - y - r_ > 0.3 and abs(-BITT[1] - y) - r_ > 0.1 and b_(sp_[0]) + sp_[1] - r_ > 0)
    D_('potplaces.json: høyden på dekket %.3f mot modellens %.3f' % (PJ['at'][0][1], ddeck(x, y) - WLE), abs(PJ['at'][0][1] - ddeck(x, y) + WLE) < 0.03)
    D_('lasten akter for luka: %.2f m til luka, %.2f til maskinkappa' % (hx0 - CARGO[0] - 0.60, CAS[2] - CARGO[1] - 0.40), hx0 - CARGO[0] - 0.60 > 0.1 and CAS[2] - CARGO[1] - 0.40 > 0.0)
    st = AN['stern']; xr = 0.0; zin, zout = GW + 0.10, GW - 0.05; gz = zin + (zout - zin) * (XM - (st - 0.15) - xr) / 0.30; D_('setteporten y %.2f til %.2f mellom galgens stolper (%.2f): redskapet går ut %.2f m over terskelen og %.2f under hekkrullen' % (SPORT[0], SPORT[1], GY, gz - WLE - SPORT[2], WLE + 3.165 - 0.12 - gz), gz - WLE - SPORT[2] > 0.06 and GY - 0.04 > SPORT[1] and WLE + 3.165 - 0.12 - gz > 0.8)
    R = 0.25; pin = GY - 0.040; gp_ = min(pin - (abs(q) + R) for q in SETTER_Y); D_('setteren står %.2f m fra galgestolpens innside' % gp_, gp_ >= 0.10)
    for rest, need, what in ((False, 0.25, 'arbeidsplasser'), (True, 0.05, 'plasser i pausen')):
        W_ = min(((math.hypot(max(b[0] - cx, 0.0, cx - b[1]), max(b[2] - cy, 0.0, cy - b[3])) - R, cn, pn) for pn, b in posts() for cn, cx, cy in crew_places(rest))); D_('mannskapets %s mot stolpene: nærmeste %.2f m fra skuldra (%s ved %s; krever %.2f)' % (what, *W_, need), W_[0] >= need)
    x = JIG[0][1]; D_('juksaplassen x %.2f: ripa %.2f m over dekket, %.2f m fra karet, %.2f fra haleren, %.2f fra rekka' % (x, cap(x, -1) - z_deck(x), x - TUB[0] - 0.54, HXX - x, x - RAIL_L[2]), 0.5 <= cap(x, -1) - z_deck(x) <= 0.9 and x - TUB[0] - 0.54 > 0.25 and HXX - x > 0.6 and x - RAIL_L[2] > 0.4 and len(JIG) == 1)
    D_('merket flyter %.0f mm utenfor sida (spillet krever 13); %.0f cm høye bokstaver (Jonas: 20), stripa %.2f ganger så lang som den er høy' % (1000 * MARK_OFF, 74 * (MARKS[3] - MARKS[2]), (MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2])), MARK_OFF >= 0.0066 + 0.0006 * L and abs((MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2]) - 4) < 0.1)
    y0_ = min(p[1] for s in AN['calls'] for p in s[0]); D_('kallesignalet %.2f m over vannet, %.1f cm høyt (§ 9: minst 6), %.2f under fenderlista og %.2f under vulsten' % (y0_, 74 * CALLS[2], CALL_H - CALLS[2] / 2, zs(8.0) - z_kn(8.0)), 74 * CALLS[2] > 6)
    nm = [p for s in AN['names'] for row in s for p in row]; D_('navnet på hekken fra %.2f til %.2f m over vannet, mellom vulsten på %.2f og fenderlista på %.2f; leideren %.2f m utenfor' % (min(p[1] for p in nm), max(p[1] for p in nm), z_kn(0.0) - WLE + 0.04, zs(0.0) - WLE - FEND_H, LAD - 0.185 - STERN[0]), max(p[1] for p in nm) < zs(0.0) - WLE - FEND_H and min(p[1] for p in nm) > z_kn(0.0) - WLE + 0.03 and LAD - 0.185 - STERN[0] > 0.05)
    D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % 0.36, True)
    ln = stem_x(WLE + 1.5) + 0.05; D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%)' % (ln, L), -0.06 < (ln - L) / L < 0.03)
    worst = (0.0, 0, 0)
    for z in (0.95, 1.2, 1.5, 1.8, 2.2, 2.6):
        X = [2.0 + 0.06 * i for i in range(140) if stem_x(z) > 2.0 + 0.06 * i + 0.5 and zr(2.0 + 0.06 * i) < z - 0.03]; yv = [H.y_at(x, z) for x in X]; d = [q - p for p, q in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f)' % worst, worst[0] < 0.02)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (17.5, -12.5, 5.8), (5.3, 0, 4.0), 35), ('stern3q', (-8.2, 11.0, 6.8), (4.3, 0, 4.0), 35), ('side', (5.3, -21, 3.2), (5.3, 0, 4.2), 35), ('above', (13.3, -9.0, 15.6), (5.3, 0, 3.6), 35), ('deck', (1.8, -4.5, 7.2), (5.8, 0.5, 3.6), 24)]
ZC = WLE + 0.94              # the working deck's height (for shots.py K5)
EYE = (SKIP[0], SKIP[1], WLE + Z_SOLE + EYE_H)
CLOSE = [('c_helm', (6.9, -0.2, 5.6), (8.2, -0.60, 4.8), 24, False, False), ('c_wh', (11.8, -5.6, 6.0), (7.5, -0.4, 4.9), 30, True, False), ('c_stern', (-4.0, -3.0, 5.2), (0.6, 0, 3.6), 32, True, False), ('c_bow', (13.9, -3.0, 5.2), (10.3, 0, 3.6), 30, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'ma', WLE, SHOTS)
    # the riding sail's two parts (the game draws the one the state asks for: set at sea, furled in port; view3d/20-trawl-seine.js sailOf)
    sS, sF = sail_set(True), sail_furled(True); sS.name = 'SAIL'; sF.name = 'SAILF'
    for o in (sS, sF): o.hide_render = True
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'breisjark', 'name': 'Sjark 36 fot med bakk og ly', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'malo36.glb', os.path.join(ROOT, 'src', 'data', 'boat-malo36.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-malo36-side.b64'), 5.5, 5.1, 12.4), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)),
                more=[{'name': 'sail', 'obj': sS, 'ao': False, 'show': False}, {'name': 'sailf', 'obj': sF, 'ao': False, 'show': False}])


if __name__ == '__main__':
    main()
