"""The 14.99 m coastal vessel with cabins (kyst15): a Norwegian shelter-decker built to the 15 m limit, the way the boats of the type look: a broad, full
hull with nearly straight sides, a high flaring bow whose colour sweeps up in an S abaft the wheelhouse's front, a flat transom with the big opening the gear
goes out through, the working deck under the shelter deck open to starboard in two long ports, a solid bulwark with its frames round the shelter deck, the
crane and the exhaust on it, the wheelhouse forward the full width of her under a roof with a deep painted brim, the boxed mast, and a steadying sail on the
tripod mast aft (steg 307, 29.12.2026; the second model from the ground up).

Built after photographs of four boats of the type (docs/skipsmodeller/kyst15-grunnlag.md kap. 11 has the sources and the list of what the model before it
lacked; no photograph is in the repository). The game's boat (VESSELS.kyst15): 14.99 x 6.60 m, 3.0 m draught with the keel, 75 t empty, 750 hp, glassfibre.
The heights of the decks and every place the game works at are the model's before (OB12 and steg 125d, clarified with Jonas): the hauling station to
starboard under the shelter deck, the after hatch for the jigging machines, the setting port in the transom, the companion ladder, the crane aft to port,
the wheelhouse the full width.

The hull is ONE surface: both sides round the transom with the keel, up to the bulwark's cap, its inside and the shelter deck share their points (Mesh).
Openings are real holes: the two ports, the setting port, the freeing slots, the portholes, the outlets, the companion's well, the thrusters' tunnels.
The parts come from hullkit.py, fittings.py, skitt.py and sjarkkit.py.

Paint: 1 the hull under the sweep, 2 the wheelhouse roof's brim, 3 the white: the topsides, the house, the masts, 4 the decks.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft, no radar, no ring
buoys, no crane, no setter. The gutting table is her own (work.own).

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/kyst15.py            -> src/data/boat-kyst15.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/kyst15.py fast       -> the same without the renders
    python3.11 tools/boats/kyst15.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/kyst15.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the transom, y to port, z up from the keel's underside (the base line); the empty boat's waterline, the game's sea, is z = 3.00.
The tables are given over the game's sea (w() lifts them)."""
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

hullkit.ROUND = True; hullkit.FEW = [(0.0126, 4), (0.0145, 5), (0.021, 6), (0.034, 7), (0.050, 8), (0.080, 10), (0.14, 13), (9.0, 20)]      # the sides of what is round, after its radius
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
Q = 2                        # the detail: 2 near (lod0), 1 the middle one (lodm), 0 far (lod1)
L = 14.99; BEAM = 6.60; DRAFT = 3.00; DISP = 75.0             # VESSELS.kyst15
WL = WLE = 3.00              # the empty boat's waterline: the game's water plane (y = 0)
XA = 0.0; XF = 14.99; XM = (XA + XF) / 2; HB = BEAM / 2
X_KA = 1.75                  # the keel's after edge, the forward side of the propeller's aperture
SLB = 0.010                  # the paint lines rise 10 mm a metre forward of midships
Z_AF = WL + 0.05; Z_BT = WL + 0.16                            # the antifouling, a white boot top over it
def w(t): return [(x, z + WLE) for x, z in t]


# ---------- the lines (metres; heights over the game's sea): the hull up to the bulwark's cap ----------
SHEER = w([(XA, 3.620), (2.5, 3.590), (6.0, 3.585), (8.5, 3.600), (9.8, 3.640), (10.8, 3.710), (11.8, 3.830), (12.8, 3.985), (13.8, 4.170), (14.5, 4.310), (XF, 4.410)])
BS = [(XA, 2.960), (1.0, 3.130), (2.5, 3.235), (4.5, 3.260), (8.5, 3.260), (10.0, 3.235), (11.0, 3.160), (12.0, 2.965), (12.8, 2.665), (13.5, 2.230), (14.0, 1.780), (14.4, 1.300), (14.7, 0.820), (14.87, 0.450), (14.95, 0.215), (XF, 0.0)]
BW = [(XA, 2.560), (1.0, 2.750), (2.5, 2.890), (4.5, 2.945), (6.8, 2.930), (8.4, 2.790), (9.6, 2.520), (10.6, 2.120), (11.5, 1.600), (12.3, 1.050), (13.0, 0.500), (13.45, 0.165), (13.62, 0.06), (XF, -0.80)]
KEEL = [(X_KA, 0.020), (3.0, 0.070), (5.0, 0.180), (7.0, 0.350), (9.0, 0.620), (10.4, 0.960), (11.4, 1.340), (12.3, 1.830), (13.0, 2.350), (13.45, 2.790), (13.80, 3.280), (14.15, 3.980), (14.45, 4.800), (14.72, 5.800), (14.90, 6.750), (XF, 7.410)]
ZROOT = [(XA, 2.800), (0.7, 2.530), (1.5, 2.110), (2.6, 1.690), (3.8, 1.390), (5.2, 1.250), (7.5, 1.200), (9.5, 1.255), (10.8, 1.410), (12.0, 1.780)]
WKB = [(X_KA, 0.0), (X_KA + 0.22, 0.130), (3.4, 0.155), (8.0, 0.150), (10.4, 0.110), (11.8, 0.075), (12.8, 0.055), (XF, 0.052)]   # the keel's (the stem's) half siding
XR = 0.46                    # the transom's corners: a flat transom, its corners round
H = Lines(SHEER, BS, BW, KEEL, ZROOT, WKB, WL, XR, 4.6, 0.10, (0.46, 0.545, 0.18), flare=(8.5, 12.6, 0.30))
_y0 = H.y_at
def y_at(x, z):
    """the outside's half-breadth at x and z, the stem rounded in plan: the last centimetres to the stem's fore edge drawn round"""
    y = _y0(x, z)
    if x < 11.6: return y
    d = H.stem_x(z) - x
    if d <= 0: return 0.0 if x > 12.6 else y
    k = wk(x) * 0.85; r = 0.085; r2 = y * y - (k * max(0.0, 1 - d / 0.11)) ** 2 + 2 * r * d * max(0.0, 1 - d / 0.42) ** 2
    return lerp(y, math.sqrt(max(0.0, r2)), ss(11.7, 12.7, x))
H.y_at = y_at
zs, hbs, hbw, kb, wk, zr, x_of, stem_x, nrm, skin, stern_x = H.zs, H.hbs, H.hbw, H.kb, H.wk, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x

# ---------- the decks, and the lines along the sides ----------
ZMD = 3.90                   # the working deck under the shelter deck (0.90 over the water)
SDK = [(XA, 6.10), (4.0, 6.05), (8.0, 6.05), (11.0, 6.10), (13.0, 6.20), (XF, 6.30)]
def z_sd(x): return interp(SDK, x)                                                         # the shelter deck at the side
def cap(x, sg=1): return zs(x)                                                             # the top of its bulwark
BORD = w([(XA, 1.400), (3.0, 1.360), (6.0, 1.350), (7.9, 1.370), (8.6, 1.440), (9.2, 1.620), (9.8, 2.000), (10.4, 2.560), (10.95, 3.080), (11.4, 3.430), (11.8, 3.685), (12.2, 3.905)])   # where the hull's colour ends: level aft, up in an S to the bow's cap
def z_red(x):
    """the height where the hull's colour ends at x; over the cap where the whole side is in it"""
    return pch(x) if x < 12.2 else cap(x) + 0.2
_K = [p[0] for p in BORD]; _Z = [p[1] for p in BORD]
def pch(x):
    """a smooth curve through BORD (monotone cubic)"""
    n = len(_K); d = [(_Z[i + 1] - _Z[i]) / (_K[i + 1] - _K[i]) for i in range(n - 1)]; m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]
    x = min(max(x, _K[0]), _K[-1]); i = next((i for i in range(n - 1) if x <= _K[i + 1]), n - 2); h = _K[i + 1] - _K[i]; t = (x - _K[i]) / h
    return (2 * t ** 3 - 3 * t * t + 1) * _Z[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (-2 * t ** 3 + 3 * t * t) * _Z[i + 1] + (t ** 3 - t * t) * h * m[i + 1]
def x_red_top():
    """where the hull's colour comes up to the cap"""
    lo, hi = 11.0, 12.2
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if z_red(m) < cap(m) - 0.045 else (lo, m)
    return hi

def arc_pts(x, z1, n):
    """n + 1 points along the body from its root up to height z1, closer together where it bends: the bilge is drawn round"""
    c = H.body(x); P = [c[0]]; wt = 0.9 * ss(11.5, 9.0, x)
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
ZB = w([(XA, 1.000), (8.0, 1.000), (10.5, 1.150), (12.5, 1.450), (14.0, 1.800), (XF, 2.200)])      # up to here the rows follow the body's own length, over it they run between this line and the cap
NB, NR, NU = 12, 5, 4                                                      # rows: up the body to ZB, on to the colour's edge, on to the cap
XRT = x_red_top()
def z_edge(x):
    """the row of the skin that lies on the colour's edge; forward of where it comes up to the cap the row sinks again (all is one colour there)"""
    return min(z_red(x), cap(x) - 0.045) if x <= XRT else lerp(cap(x) - 0.045, cap(x) - 1.15, ss(XRT, XRT + 1.3, x))
KH = (0.004, 0.024, 0.065, 0.130)                                          # the nose's rows over the stem's fore edge
EDGE = [(0.036, 0.0), (0.016, -0.004), (0.005, -0.014), (0.0, -0.030)]      # the cap's rolled outer edge (under the cap, out)
def section(x, fine=None):
    """the hull's outside at x from the keel's underside at the centre line up to the cap: [(y, z, kind of the strip over it, how far out)], the same count at every
    station. k the keel and the stem's nose, b the body, u what lies over the colour's edge"""
    hi = Q == 2 if fine is None else fine; s = zs(x); z0 = zr(x); w0 = H.body(x)[0][0]; e = ss(11.2, 12.6, x); out = []
    if x >= X_KA - 1e-9: zk = kb(x); wd = min(wk(x), w0) if w0 > 0 else wk(x)
    else: zk = z0; wd = 0.0
    nk = 3 if hi else 1; out.append((0.0, zk, 'k', 0.0)); KZ = KH if hi else (0.03, 0.13); top = max(1e-4, s - zk - 0.03 if s - zk > 0.04 else (s - zk) * 0.16)
    kz = lambda k: zk + min(KZ[k], top * 0.999)
    for k in range(nk): t = k / nk; z = lerp(lerp(zk, z0, t), kz(k), e); out.append((lerp(lerp(wd, w0, t), y_at(x, z), e), z, 'k', 0.0))
    zl = lerp(z0, kz(nk), e); nb, nr_, nu = (NB, NR, NU) if hi else (6, 2, 2) if Q else (3, 1, 1); zn = max(min(interp(ZB, x), s - 0.20), z0 + 0.02 if e < 1 else zl)
    A = arc_pts(x, zn, nb)
    for k in range(nb): z = lerp(A[k][1], lerp(zl, max(zl, zn), k / nb), e); out.append((max(A[k][0], w0 if k == 0 else 0.0) if e <= 0 else y_at(x, z), z, 'b', 0.0))
    zt = s - (EDGE[0][0] if hi else 0.0)
    ze = max(zn + 0.01, z_edge(x))
    for k in range(nr_ + nu + 1):
        z = lerp(zn, ze, k / nr_) if k < nr_ else lerp(ze, zt, (k - nr_) / nu); kd = 'b' if k < nr_ else 'u'; out.append((y_at(x, z), z, kd, 0.0) if z > zl or e <= 0 else (y_at(x, zl), zl, kd, 0.0))
    if hi: out += [(y_at(x, s - u), s - u, 'u', o) for u, o in EDGE[1:]]
    return out


# ---------- colours: a red hull that sweeps up over the bow, white over it, the roof's brim in the hull's red, worn grey decks with the brown primer coming
# through where they stand, a white boot top over black antifouling (zones: 1 the hull, 2 the brim, 3 the white, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.060, 0.064, 0.070), 0.10); w('boot', (0.80, 0.80, 0.76), 0.30); w('hull', (0.560, 0.036, 0.032), 0.50, 1); w('band', (0.560, 0.036, 0.032), 0.45, 2); w('slot', (0.020, 0.028, 0.045), 0.10)
    w('white', (0.860, 0.860, 0.830), 0.40, 3); w('inner', (0.745, 0.770, 0.760), 0.22); w('ceil', (0.80, 0.80, 0.77), 0.3); w('deck', (0.330, 0.345, 0.325), 0.08, 4)
    w('steel', (0.70, 0.72, 0.74), 0.80, 0, 0.8); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.60, 0.62, 0.64), 0.50, 0, 0.6); w('check', (0.56, 0.58, 0.60), 0.45, 0, 0.6); w('plate', (0.52, 0.54, 0.55), 0.42, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.046, 0.052), 0.20); w('frame', (0.07, 0.07, 0.08), 0.45)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.13, 0.14, 0.16), 0.4); w('cush', (0.040, 0.040, 0.046), 0.45); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('wood', (0.46, 0.25, 0.105), 0.55); w('wheel', (0.36, 0.17, 0.070), 0.65); w('panel', (0.520, 0.285, 0.105), 0.45); w('edge', (0.355, 0.165, 0.055), 0.55); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('sole', (0.055, 0.060, 0.075), 0.08); w('mat', (0.225, 0.330, 0.225), 0.05); w('chart', (0.62, 0.74, 0.72), 0.2); w('land', (0.68, 0.70, 0.36), 0.2)
    w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.065, 0.42, 0.33), 0.12); w('blue', (0.030, 0.110, 0.330), 0.45); w('tarp', (0.045, 0.230, 0.150), 0.15); w('rust', (0.170, 0.085, 0.052), 0.12); w('kar', (0.60, 0.62, 0.60), 0.25); w('orange', (0.80, 0.30, 0.08), 0.12); w('hose', (0.75, 0.30, 0.07), 0.35); w('fend', (0.80, 0.80, 0.76), 0.35)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.215, 0.150, 0.115), 0.15); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.74, 0.62, 0.06), 0.35); w('mast', (0.850, 0.855, 0.835), 0.45, 3); w('red', (0.62, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    w('sail', (0.50, 0.045, 0.040), 0.08); w('sailedge', (0.32, 0.030, 0.028), 0.08); w('sailseam', (0.40, 0.036, 0.034), 0.08); w('timber', (0.42, 0.30, 0.17), 0.30)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex)
MARKS = (8.06, 9.14, 5.330, 5.600)     # the registration mark on each side, on the white aft of the sweep: x from, to; z from, to (20 cm letters, Jonas 11.11.2026: «20cm går bra»)
STERN = (1.17, 5.760, 6.320)           # the name across the transom, over the setting port: half its width; its foot and its top
def lettered(x, z):
    """1 where lettering is on her side (x along, z up), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - z, z - d, 0.0))
SILL = ZMD + 0.95; HEAD = 5.82; CEIL = 5.94      # the openings to starboard: the sill (the bulwark's top at the work: jigRail 0.35-1.3), the head under the shelter deck; the ceiling, 2.04 m over the working deck
OP0, OP1 = 4.60, 7.80                  # the hauling station's opening
AH0, AH1 = 2.00, 4.20                  # the after one, for the jigging machines and the light (OB12)
OPR = 0.13                             # how round their corners are
SPORT = (-2.25, 0.15, ZMD + 0.58, ZMD + 1.62)    # the setting port in the transom: y from, y to, its sill and its head (10-gear.js sets at y -0.45); wide, as on the photographs
SPORT_AT = -0.45                       # where the gear goes out
SLOTS = (0.95, 1.40, 2.42, 2.86, 3.52, 5.10, 5.54, 6.52, 6.96, 7.52); SLOT = (0.300, 0.066, (4.005, 4.125))    # the freeing slots at the working deck, two over each other: x; long, high; the heights (no flaps, Jonas)
FREE = [(1.55, 1), (3.35, 1), (5.15, 1), (6.95, 1), (8.55, 1), (12.95, 0)]; FREES = (0.400, 0.130, 0.110)    # the oval freeing ports through the shelter deck's bulwark: x; long, high, how far over the deck
PORTS = [(9.72, 5.62), (10.58, 5.02), (11.42, 5.10)]; PORT_R = 0.115    # the portholes of the cabins under the wheelhouse: the first in the white, two in the red under the sweep
OUTS = [(8.62, -1, 0.34, 0.050), (6.05, 1, 0.42, 0.024), (3.30, 1, 0.46, 0.020), (9.30, 1, 0.52, 0.020), (2.10, -1, 0.40, 0.024)]     # the engine's cooling water, the bilge pumps, the deck wash, the galley: x, side, height over the sea, radius
CLY = [(0.70, 1, 5.02), (0.70, -1, 5.02), (13.28, 1, 0.0), (13.28, -1, 0.0)]; CLYS = (0.230, 0.110)     # the oval fairleads through the side: x, side, height (0: in the bulwark forward, under its cap); long, high
CLYT = (1.05, 5.10)                    # and the one in the transom to port: y, z
LADDER = (7.02, 7.72, -1.56, -0.96)    # the companion ladder up to the shelter deck at the station's inboard forward corner (its foot aft, rising forward)
WELL = (LADDER[0] - 0.02, LADDER[1] + 0.02, LADDER[2] - 0.02, LADDER[3] + 0.02)


# ---------- the wear, a corner at a time: a boat of 2012, worked every day (what runs and stains is dirt()) ----------
def in_room(p): return p[2] < 5.96 and p[0] < 7.86 and abs(p[1]) < y_at(min(max(p[0], 0.5), XF), min(p[2], 6.0)) - 0.045
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = min(z_red(xs_), cap(xs_)) - z; v = 0.985 + 0.05 * n3(x * 2.2, z * 4.0, side) + 0.025 * n3(x * 7.0, z * 1.6, side * 4.0)
        grime = 0.10 * ss(0.22, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0))); scuff = ss(0.15, 0.6, n3(x * 5.0, z * 1.8, side * 3.3)) * ss(0.55, 0.0, abs(z - 3.95)) * ss(11.0, 9.0, x)
        fade = 0.15 * ss(-0.05, 0.6, n3(x * 0.8, z * 1.3, side * 7.1)) * (0.4 + 0.6 * ss(1.0, 0.1, up)) + 0.10 * scuff; f = v * (1 - grime); c = toward(m, (0.60, 0.23, 0.20), fade)          # the red chalks pink, and the quay and the fenders rub it
        return [c[0] * f, c[1] * f, c[2] * f, (1 - 0.5 * grime) * (1 - 0.16 * scuff) * (1 - 0.8 * fade)]
    if nm == 'band':
        v = 0.97 + 0.14 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, y * 3.0)); c = toward(m, (0.60, 0.23, 0.20), 0.14 * ss(0.0, 0.7, n3(x * 1.4, y * 1.4, z * 2.0))); return [q * v for q in c] + [min(1.0, 0.9 + 0.1 * v)]
    if nm in ('af', 'boot'):
        v = 0.92 + 0.22 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.14, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.9 if nm == 'af' else 0.5); return [v * (1 - 0.28 * g), v * (1 + (0.9 * g if nm == 'af' else -0.10 * g)), v * (1 - 0.30 * g)]
    if nm == 'white':
        v = 0.98 + 0.05 * n3(x * 3.0, y * 3.0, z * 3.0); lo = 0.0; s = cap(xs_); zd = z_sd(xs_); inn__ = zd - 0.02 < z < s - 0.01 and abs(y) < y_at(xs_, min(z, s)) - 0.045
        if in_room(p): lo = 0.16 * ss(0.8, 0.0, z - ZMD - 0.4) + 0.14 * ss(0.05, 0.55, n3(x * 6.0, y * 6.0, z * 4.0)) + 0.05                                  # the walls of the working deck: slime, scuffs
        elif inn__: lo = 0.15 * ss(0.22, 0.0, z - zd) + 0.10 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.04                                       # the bulwark's inside
        elif n.z > 0.6 and z < s + 0.03: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0))
        elif z > s and abs(n.z) < 0.6 and z < 7.2: lo = 0.09 * ss(0.22, 0.0, z - max(s, zd)) + 0.05 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))         # splashes round the house's foot
        yl = 0.20 * ss(0.05, 0.7, n3(x * 1.2, y * 1.2, z * 1.6 + 5)) * (1 - 0.8 * lettered(x, z)); c = toward(m, (0.80, 0.765, 0.66), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        lowr = z < 5.0; w_ = 0.0
        for a, b, r in (((7.0, -2.35, 0.75), (6.3, -2.2, 0.65), (5.4, -1.9, 0.65), (4.7, -2.2, 0.6), (3.3, -2.3, 0.7), (1.35, -0.5, 0.8), (2.6, 0.5, 0.6), (6.45, -1.2, 0.5), (1.0, -1.7, 0.6)) if lowr else ((8.6, -1.4, 0.7), (7.2, -2.3, 0.7), (5.0, -2.45, 0.8), (3.0, -2.3, 0.7), (2.2, 0.3, 0.8), (4.4, 0.6, 0.7), (13.1, 0.6, 0.7), (13.6, -0.4, 0.6))): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked
        v = 0.97 + 0.12 * n3(x * 4.0, y * 4.0, 1.0) - 0.10 * ss(0.10, 0.6, n3(x * 8.0, y * 8.0, 6.0)); pr = (0.60 if lowr else 0.32) * w_ * ss(0.04, 0.40, n3(x * 5.1, y * 5.1, 8.0) + 0.55 * n3(x * 13.0, y * 13.0, 3.0))
        c = toward(m, (0.33, 0.185, 0.090), pr); br = 0.25 * ss(0.0, 0.55, n3(x * 1.9, y * 1.9, 8.0)) * (1.0 if lowr else 0.7); c = [lerp(a, b, br * (1 - w_)) for a, b in zip(c, toward(m, (0.18, 0.165, 0.13), 1.0))]; return [q * v * (1 + 0.14 * w_) for q in c] + [min(1.0, v)]      # the brown primer through the grey where they stand
    if nm in ('inner', 'ceil', 'panel'): d = 0.10 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); g = 0.05 * n3(x * 3.0, y * 3.0, z * 46.0) if nm == 'panel' else 0.0; return [v + g, v + g, v * (1 - 0.10 * d) + g]
    if nm in ('wood', 'wheel', 'edge', 'timber'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm in ('galv', 'plate'): v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'mast': r = ss(0.38, 0.72, n3(x * 7.0, y * 7.0, z * 4.0)); v = 0.96 + 0.08 * n3(x * 4.0, y * 4.0, z * 2.4); return [q * v for q in toward(m, (0.62, 0.49, 0.36), 0.30 * r)] + [1 - 0.2 * r]
    if nm == 'rust': v = 0.75 + 0.9 * ss(-0.2, 0.55, n3(x * 6.0, y * 6.0, z * 6.0)); return [v * 1.15, v, v * 0.9]
    if nm == 'iron': v = 0.9 + 0.6 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.22, v, v * 0.86]
    if nm == 'board': st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    if nm in ('sail', 'sailedge', 'sailseam'): v = 0.94 + 0.16 * n3(x * 3.0, y * 9.0, z * 3.0); return [v, v * 1.02, v * 1.02]
    return None


# ---------- the hull's inside: the cap, the bulwark round the shelter deck, the shelter deck itself ----------
INR = [(0.0, 0.058), (0.003, 0.080), (0.012, 0.092), (0.026, 0.093), (0.046, 0.082)]                    # the cap's inner half: under the cap, in from its outer edge
WT_ = 0.074                                                    # the bulwark's thickness under the cap
WX0, WXF = 9.25, 12.60                                         # the wheelhouse on the shelter deck: its after wall, its front (at the floor)
def outside(x, z, sg=1, o=0.0): return skin(x, z, sg, o)
_PL = {}
def capline(x):
    """the cap's outer edge at the station x, port side, and the way out in plan there"""
    x = round(x, 5)
    if x not in _PL:
        s = zs(x); n = nrm(x, s); _PL[x] = (V((x_of(x, s), y_at(x, s), s)), V((n[0], n[1], 0)))
    return _PL[x]
def inn_(x, u, d):
    """the point u under the cap and d in from its edge at station x, port side; a wall that would come nearer the outside than its thickness follows it in"""
    p, n = capline(x); z = p.z - u; s = -d
    if u > 0.05 and 0.02 < x < XF - 0.05: q = outside(x, z)[0]; s = min(s, (q - p).dot(n) - 0.062)
    return V((p.x + n.x * s, max(0.0, p.y + n.y * s), z))
_XL = {}
def x_lim(d, u=0.0):
    """the station whose inside, u under the cap and d in from its edge, comes to the centre line at the stem: forward of it there is no inside at that height"""
    k = (round(d, 4), round(u, 3))
    if k not in _XL:
        lo, hi = 12.5, XF - 1e-3; d_, u_ = k; f = lambda x: (u_ < 0.05 or kb(x) < cap(x) - u_ - 0.05) and (capline(x)[0].y - capline(x)[1].y * d_ > 0 if u_ < 0.05 else inn_(x, u_, d_).y > 0.004)
        for _ in range(40):
            m = (lo + hi) / 2
            if f(m): lo = m
            else: hi = m
        _XL[k] = lo
    return _XL[k]
XSQ = 0.50                                                     # inside, the corner aft is square: the stations up to here go across the stern
def inn(x, u, d):
    """the same with the corner at the stern square inside, and the two sides met on the centre line behind the stem: each row's points drawn aft toward the bow, so all come there together"""
    t = max(0.0, (x - 13.0) / (XF - 13.0)); q = inn_(x - (XF - x_lim(d, u)) * t * t if t > 0 else x, u, d)
    if t > 1 - 1e-5: q.y = 0.0
    if 0.0 < x < XSQ and d > 0.05: q = V((max(q.x, inn_(0.05, u, d).x) if x > 0.05 else q.x, min(q.y, inn_(XSQ, u, d).y), q.z))
    return q
def camber(x, y): yo = max(0.3, y_at(min(x, XF - 0.4), z_sd(min(x, XF - 0.4))) - 0.14); return 0.045 * ss(0.0, 1.4, yo) * (1 - min(1.0, abs(y) / yo) ** 2)
def sdeck(x, y=0.0): return z_sd(x) + camber(x, y)
def ddeck(x, y=0.0): return sdeck(x, y)
def in_rows(x):
    """the bulwark's inside from the cap down to the shelter deck: (under the cap, in from its edge)"""
    f = cap(x) - z_sd(x)
    if Q < 2: return [(0.0, 0.088), (f, 0.095)] if Q else [(f, 0.09)]
    return INR + [(lerp(0.046, f, t), WT_) for t in (0.45,)] + [(f - 0.042, WT_ + 0.004), (f - 0.014, WT_ + lerp(0.014, 0.006, ss(13.4, 14.3, x))), (f, WT_ + lerp(0.046, 0.010, ss(13.4, 14.3, x)))]
def cap_at(x, sg=1, d=0.050): p = inn(x, 0.0, d); return V((p.x, sg * p.y, p.z + 0.001))
def bulw(x, z, sg=1):
    """the bulwark's inside at x, z, and the way in"""
    q = inn(x, cap(x) - z, WT_); n = capline(x)[1]; return V((q.x, sg * q.y, z)), V((-n.x, -sg * n.y, 0))

def stations():
    X = H.round_stations({2:18, 1:9, 0:6}[Q]); step = {2:0.44, 1:0.60, 0:1.05}[Q]; m = max(1, round((9.4 - XR) / step)); X += [XR + (9.4 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[9.4 + 0.26 * k for k in range(1, 14)] + [12.99 + 0.17 * k for k in range(0, 11)], 1:[9.9, 10.4, 10.9, 11.4, 11.9, 12.4, 12.9, 13.3, 13.7, 14.1, 14.4, 14.65], 0:[10.4, 11.4, 12.4, 13.3, 14.0, 14.5]}[Q]; X += [XF - d for d in {2:(0.170, 0.125, 0.088, 0.055, 0.028, 0.009, 0.001), 1:(0.12, 0.05, 0.015), 0:(0.07,)}[Q]]
    sp = [XA, XF, XRT] + ([XSQ] if Q else [])
    if Q == 2:
        sp += [X_KA - 0.0006, X_KA, X_KA + 0.06, X_KA + 0.14, X_KA + 0.22]
        sp += stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [lambda x, t=t: lerp(3.2, zs(x), t) for t in (0.2, 0.4, 0.6, 0.8)], 12.0, XF - 0.004)
    else: sp += [X_KA - 0.0006, X_KA, X_KA + 0.22] + (stem_stations(lambda x: kb(x) + KH[3] if x >= X_KA else 0.0, [lambda x: lerp(3.2, zs(x), 0.5)], 12.0, XF - 0.004) if Q else [])
    g = {2:0.024, 1:0.09, 0:0.18}[Q]; X = [x for x in X if all(abs(x - s) > (g if 0.05 < x < 14.4 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

def hull_shell(M):
    """both sides round the transom in one: the keel and the stem's round nose, the hull up to the cap with the colour's edge as a row of its own, the cap, the
    bulwark's inside and the shelter deck"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}
    for sg in (1, -1):
        for x in xs:
            R = []
            for y, z, k, o in section(x): n = nrm(min(x, XF - 0.0015), z); R.append((x_of(x, z) + n[0] * o, max(0.0, y + n[1] * o) if y > 0 and x > XA + 1e-9 else 0.0, z, k))
            S[sg][x] = R
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 4.0); wh = b <= XRT + 1e-6
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; aft = b <= X_KA + 1e-6; nose = k == 'k' and a > 12.0; m = C[{'k':'af', 'b':'hull', 'u':'white' if wh else 'hull'}[k]]
                out = (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 1 else (0.2, sg, -0.1) if k == 'k' else (n[0], sg * n[1], -0.15)
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, out, 5 if nose else {'k':1, 'b':1, 'u':3 if wh else 1}[k])
    NS = {2:7, 1:4, 0:1}[Q]
    for sg in (1, -1):
        R = {}
        for x in xs:
            W = [V(S[sg][x][-1][:3])] + [inn(x, u, d) for u, d in in_rows(x)]; o = W[-1]; R[x] = (W, [V((o.x, o.y * (1 - i / NS), o.z + camber(x, o.y * (1 - i / NS)) - camber(x, o.y))) for i in range(1, NS + 1)])
        for a, b in zip(xs, xs[1:]):
            (Wa, Da), (Wb, Db) = R[a], R[b]; wh = b <= XRT + 1e-6
            for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                for j in range(len(A_) - 1):
                    n = nrm((a + b) / 2, 6.2); up = m0 == 'deck' or (j <= 3 if hi else j == 0); mm = C['white'] if m0 == 'white' and (wh or not (hi and j < 2)) else C['hull'] if m0 == 'white' else C[m0]
                    M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], mm, (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
    return S

def nose_paint(M):
    """the stem's round nose: the paint lines carried round it"""
    k5 = lambda: [f for f in M.bm.faces if f[M.kind] == 5]
    for z0 in (Z_AF, Z_BT): g = k5(); bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(XM, 0, z0), plane_no=V((-SLB, 0, 1)).normalized())
    for f in k5(): c = f.calc_center_median(); f.material_index = M.mi(C['hull' if c.z > paint_line(c.x, Z_BT) else 'boot' if c.z > paint_line(c.x, Z_AF) else 'af'])


# ---------- the working deck under the shelter deck: one floor from the transom to the station's forward end (OB12), its walls following the hull's inside ----------
WO = 0.085                                                     # the side's thickness there, with its frames plated in
YA, YB = 1.05, -0.90                                           # the after part's inboard wall, the hauling station's
XS0, XS1 = OP0 - 0.04, OP1 + 0.04                              # the station: from, to
def yin(x, z): return y_at(max(x, XSQ), z) - WO                # the side's inside
def xin(z): return x_of(0.0, z) + 0.075                        # the transom's
ZW = [ZMD, ZMD + 0.42, SILL, 5.34, HEAD, CEIL]                 # the walls' rows
def side_path(n):
    """round the open side of the room, seen from above: from the transom's inside to port, out to the corner, forward along the side to the station's end: fn(z)"""
    P = [lambda z, y=y: V((xin(z), y, z)) for y in [YA, 0.45, -0.20, -0.85, -1.50, -2.05][:: 1 if Q == 2 else 5]] + [lambda z: V((xin(z), -2.40, z)), lambda z: V((0.20, -yin(XSQ, z) + 0.10, z))]
    return P + [lambda z, x=x: V((x, -yin(x, z), z)) for x in [lerp(XSQ, XS1, k / n) for k in range(n + 1)]]
def workroom(M):
    hi = Q == 2; Z = ZW if hi else [ZMD, SILL, CEIL]; P = side_path(20 if hi else 7); c = V((3.0, -1.2, 5.0)); W, K_ = C['inner'], C['deck']
    def wall(fs, out=None):
        for a, b in zip(fs, fs[1:]):
            for z0, z1 in zip(Z, Z[1:]):
                q = [a(z0), b(z0), b(z1), a(z1)]; mid = sum(q, V()) / 4; o = out or (c - mid); M.f(q, K_ if hi and z1 < ZMD + 0.5 else W, V((o[0], o[1], 0)), 0)
    wall(P)
    L_ = lambda x0, y0, x1, y1, n: [lambda z, t=t: V((lerp(x0, x1, t), lerp(y0, y1, t), z)) for t in [k / n for k in range(n + 1)]]
    e = P[-1]; wall([lambda z, t=t: V((XS1, lerp(e(z).y, YB, t), z)) for t in ([0, 0.33, 0.67, 1] if hi else [0, 1])], (-1, 0)); wall(L_(XS1, YB, XS0, YB, 6 if hi else 1), (0, -1)); wall(L_(XS0, YB, XS0, YA, 4 if hi else 1), (-1, 0)); wall([lambda z, t=t: V((lerp(XS0, xin(z), t), YA, z)) for t in [k / (9 if hi else 1) for k in range((9 if hi else 1) + 1)]], (0, -1))
    # the floor and the ceiling, in rows across from the side to the inboard wall
    F_ = P[7 if hi else 2:]                                    # (the corner aft and on)
    for z, up in ((ZMD, 1), (CEIL, -1)):
        nr = 7 if hi else 2; m = K_ if up > 0 else W; pts = [f(z) for f in F_]; aft = [f(z) for f in P[:7 if hi else 2]] + [pts[0]]
        rows = [[V((p.x, lerp(p.y, YA if p.x <= XS0 + 1e-6 else YB, t), z)) for t in [k / nr for k in range(nr + 1)]] for p in pts]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            if a[0].x < XS0 - 1e-6 < b[0].x: pass
            for j in range(nr): M.f([a[j], b[j], b[j + 1], a[j + 1]], m, (0, 0, up))
        for j in range(len(aft) - 1):                          # (the strip along the transom)
            a, b = aft[j], aft[j + 1]; t0, t1 = (a.y - YA) / (pts[0].y - YA), (b.y - YA) / (pts[0].y - YA); M.f([a, b, V((pts[0].x, lerp(YA, pts[0].y, t1), z)), V((pts[0].x, lerp(YA, pts[0].y, t0), z))], m, (0, 0, up))


# ---------- the openings, and what sits on the outside ----------
THR = (12.30, 2.290, 0.130)                                    # the bow thruster's tunnel through the forefoot: x, height over the base, radius
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_list():
    """every freeing slot at the working deck: its middle on the outside, the way out, two axes"""
    return [frame_at(x, z, sg) + (sg, x) for sg in (1, -1) for x in SLOTS for z in SLOT[2]]
def slot_ring(g=0.0): return rr(0, 0, SLOT[0] + 2 * g, SLOT[1] + 2 * g, SLOT[1] / 2 + g - 0.001, 2)
def free_list(): return [frame_at(x, z_sd(x) + FREES[2], sg) + (sg, x) for sg in (1, -1) for x, _ in FREE]
def free_ring(g=0.0): return rr(0, 0, FREES[0] + 2 * g, FREES[1] + 2 * g, FREES[1] / 2 + g - 0.001, 3)
def cly_list(): return [frame_at(x, z or cap(x) - 0.190, sg) + (sg, x) for x, sg, z in CLY]
def cly_ring(g=0.0): return rr(0, 0, CLYS[0] + 2 * g, CLYS[1] + 2 * g, CLYS[1] / 2 + g - 0.001, 3)
def port_ring(o, g=0.0, n=5):
    """an opening's outline (a, b), a from its middle"""
    return rr(0, 0, o[1] - o[0] + 2 * g, HEAD - SILL + 2 * g, OPR + g, n)
OPS = ((AH0, AH1), (OP0, OP1))
def side_cut(o): x = (o[0] + o[1]) / 2; return V((x, -y_at(x, 5.3) + 0.05, (SILL + HEAD) / 2)), V((1, 0, 0)), V((0, 0, 1)), port_ring(o, 0, 5 if Q == 2 else 1), 0.36
def sport_ring(g=0.0, n=5): y0, y1, z0, z1 = SPORT; return rr((y0 + y1) / 2, (z0 + z1) / 2, y1 - y0 + 2 * g, z1 - z0 + 2 * g, 0.12 + g, n)
def sport_cut(): return V((0.06, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), sport_ring(0, 5 if Q == 2 else 1), 0.17
def well_cut(): x0, x1, y0, y1 = WELL; return V(((x0 + x1) / 2, (y0 + y1) / 2, 6.0)), V((1, 0, 0)), V((0, 1, 0)), rr(0, 0, x1 - x0, y1 - y0, 0.04, 3 if Q == 2 else 1), 0.30
def pch_cut(): x0, x1, y0, y1 = PCH; return V(((x0 + x1) / 2, (y0 + y1) / 2, 6.11)), V((1, 0, 0)), V((0, 1, 0)), rr(0, 0, x1 - x0 + 0.01, y1 - y0 + 0.01, 0.02, 1), 0.10      # the companion through the deck under the wheelhouse
def big_cuts(): return [side_cut(o) for o in OPS] + [sport_cut(), well_cut()]
def slot_cuts(sides=(1, -1)): return [(p - n * 0.05, u, v, slot_ring(), 0.115) for p, n, u, v, sg, x in slot_list() if sg in sides]
def cutters():
    """the holes in the hull (origin, u, v, outline, half depth)"""
    out = big_cuts() + slot_cuts()
    for lst, ring, d in ((free_list(), free_ring(), 0.12), (cly_list(), cly_ring(), 0.12)): out += [(p - n * 0.045, u, v, ring, d) for p, n, u, v, sg, x in lst]
    for sg in (1, -1):
        for x, z in PORTS: p, n, u, v = frame_at(x, z, sg); out.append((p, u, v, circle(PORT_R, 24), 0.035))
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 14), 0.04))
    out.append((V((0.045, CLYT[0], CLYT[1])), V((0, 1, 0)), V((0, 0, 1)), cly_ring(), 0.10))
    out.append((V((THR[0], 0, THR[1])), V((1, 0, 0)), V((0, 0, 1)), circle(THR[2], 26), 1.7)); return out
SKIN = [None]
def ray_x(y, z):
    """the transom's outside in the plane of y and z, as the hull lay whole: its x"""
    h = SKIN[0].ray_cast(V((-0.8, y, z)), V((1, 0, 0)), 1.5) if SKIN[0] else (None,); return h[0].x if h[0] else x_of(0.0, z)
def ring_strip(A, rows, m, out, mf=None):
    """a band between closed rings of points, shared edges"""
    G = [[A.v(p) for p in r] for r in rows]; n = len(G[0])
    for i, (a, b) in enumerate(zip(G, G[1:])):
        for k in range(n): j = (k + 1) % n; A.f([a[k], a[j], b[j], b[k]], mf(i) if mf else m, out((rows[i][k] + rows[i][j] + rows[i + 1][k] + rows[i + 1][j]) / 4))

def linings(A):
    """the openings' reveals from the skin to the room's wall with a raised, rounded frame round them outside; the slots', the fairleads' and the ovals' rims; the portholes; the
    outlets; the companion's well; the thruster in its tunnel"""
    up = V((0, 0, 1)); s, w_ = C['steel'], C['white']; hi = Q == 2; ydir = V((0, 1, 0))
    if Q == 0:                                                  # afar: the openings as dark panels on the skin
        for a, b in OPS: A.poly([V((x, -y_at(x, z) - 0.02, z)) for x, z in ((a, SILL), (b, SILL), (b, HEAD), (a, HEAD))], C['cabin'], (0, -1, 0))
        y0, y1, z0, z1 = SPORT; A.poly([V((x_of(0, z) - 0.02, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))], C['cabin'], (-1, 0, 0)); return
    n_ = 5 if hi else 1
    for o in OPS:
        xm = (o[0] + o[1]) / 2; R = lambda g, d: [V((xm + a, -(y_at(xm + a, (SILL + HEAD) / 2 + b) + d), (SILL + HEAD) / 2 + b)) for a, b in dense(port_ring(o, g, n_), 0.42 if hi else 9)]; In = [V((p.x, -yin(p.x, p.z) + 0.001, p.z)) for p in R(0, 0)]; cc = V((xm, 0, (SILL + HEAD) / 2))
        inw = lambda mid: V((cc.x - mid.x, 0, cc.z - mid.z)) if False else (V((1, 0, 0)) if mid.x < o[0] + 0.06 else V((-1, 0, 0)) if mid.x > o[1] - 0.06 else V((0, 0, 1 if mid.z < cc.z else -1)))
        ring_strip(A, [R(0, 0.012 if hi else 0.0), R(0, -0.02), In], w_, inw)
        if hi:
            ring_strip(A, [R(0, 0.012), R(0.006, 0.017), R(0.038, 0.017), R(0.052, 0.010), R(0.058, -0.002)], w_, lambda mid: V(((mid.x - cc.x) * 0.02, -1, (mid.z - cc.z) * 0.02)))        # the moulded frame round the opening
            ring_strip(A, [In, [V((p.x + (p.x - cc.x) / (o[1] - o[0]) * 0.07, p.y + 0.006, p.z + (p.z - cc.z) / (HEAD - SILL) * 0.07)) for p in In]], C['alu'], lambda mid: ydir)
    y0, y1, z0, z1 = SPORT; yc, zc = (y0 + y1) / 2, (z0 + z1) / 2; R = lambda g, d: [V((x_of(0.0, z) - d if not hi else ray_x(y, z) - d, y, z)) for y, z in dense(sport_ring(g, n_), 0.42 if hi else 9)]; In = [V((xin(p.z) + 0.001, p.y, p.z)) for p in R(0, 0)]
    ring_strip(A, [R(0, 0.012 if hi else 0), R(0, -0.02), In], w_, lambda mid: V((0, 1, 0)) if mid.y < y0 + 0.06 else V((0, -1, 0)) if mid.y > y1 - 0.06 else V((0, 0, 1 if mid.z < zc else -1)))
    if hi: ring_strip(A, [R(0, 0.012), R(0.006, 0.017), R(0.040, 0.017), R(0.054, 0.010), R(0.060, -0.002)], w_, lambda mid: V((-1, (mid.y - yc) * 0.02, (mid.z - zc) * 0.02))); ring_strip(A, [In, [V((p.x + 0.006, p.y + (p.y - yc) / (y1 - y0) * 0.07, p.z + (p.z - zc) / (z1 - z0) * 0.07)) for p in In]], C['alu'], lambda mid: V((1, 0, 0)))
    # the companion's well: its lining down to the ceiling, the coaming round it on the shelter deck
    x0, x1, wy0, wy1 = WELL; ring = rr((x0 + x1) / 2, (wy0 + wy1) / 2, x1 - x0, wy1 - wy0, 0.04, 3 if hi else 1); wc = V(((x0 + x1) / 2, (wy0 + wy1) / 2, 6.0)); inw = lambda mid: V((wc.x - mid.x, wc.y - mid.y, 0)).normalized() * 0.2 + (V((1, 0, 0)) if abs(mid.x - x0) < 0.02 else V((-1, 0, 0)) if abs(mid.x - x1) < 0.02 else V((0, 1 if mid.y < wc.y else -1, 0)))
    h_ = 0.10; ring_strip(A, [[V((x, y, CEIL - 0.002)) for x, y in ring], [V((x, y, sdeck(x, y) + h_)) for x, y in ring]], w_, inw)
    ro = rr(wc.x, wc.y, x1 - x0 + 0.09, wy1 - wy0 + 0.09, 0.08, 3 if hi else 1); ring_strip(A, [[V((x, y, sdeck(x, y) + h_)) for x, y in ring], [V((x, y, sdeck(x, y) + h_)) for x, y in ro]], w_, lambda mid: up); ring_strip(A, [[V((x, y, sdeck(x, y) + h_)) for x, y in ro], [V((x, y, sdeck(x, y) - 0.01)) for x, y in ro]], w_, lambda mid: V((mid.x - wc.x, mid.y - wc.y, 0)))
    if not hi:
        for p, n, u, v, sg, x in slot_list()[::1]: A.poly([p + n * 0.012 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[1], 0.02, 1)], C['cabin'], n)
        for sg in (1, -1):
            for x, z in PORTS: p, n = outside(x, z, sg); lathe(A, p, n, [(-0.02, PORT_R + 0.03), (0.018, PORT_R + 0.03)], C['alu'], 10); lathe(A, p, n, [(0.0, PORT_R), (0.021, PORT_R)], C['cabin'], 10)
        return
    hit = lambda q, n, o, r: next((h[3] for h in [SKIN[0].ray_cast(q + n * o, -n, r)] if h[0]), None)                   # (the hull as it lay before the holes were cut)
    def on_(q, n): d = hit(q, n, 0.06, 0.12); return q if d is None else q + n * (0.06 - d)
    for lst, ringf, lip, lin, g_, dp in ((slot_list(), slot_ring, 'c', C['slot'], 0.016, 0.086), (free_list(), free_ring, s, s, 0.026, None), (cly_list(), cly_ring, s, s, 0.030, None)):
        for p, n, u, v, sg, x in lst:
            m_ = lip if lip != 'c' else C['hull']; ring = [on_(p + u * a + v * b, n) for a, b in ringf()]; k = len(ring); d_ = [dp if dp else 0.018 + (hit(q, n, -0.02, 0.5) or 0.06) + 0.003 for q in ring]; q_ = [a - n * (b + 0.002) for a, b in zip(ring, d_)]; cc = sum(ring, V()) / k
            if dp and sg > 0: q_ = [a - n * 0.050 for a in ring]; A.poly(q_, C['cabin'], n)                      # (to port there is a closed room behind: dark)
            ring_strip(A, [[a + n * (0.004 if dp else 0.0008) for a in ring], [a - n * 0.012 for a in ring], q_], None, lambda mid: cc - mid, lambda i: lin if i else m_)
            ring_strip(A, [[on_(p + u * a + v * b, n) + n * o for a, b in ringf(g)] for o, g in (((-0.001, g_), (0.004, 0.0)) if dp else ((-0.001, g_), (0.006, g_ * 0.6), (0.001, 0.0)))], m_, lambda mid: n)
            if not dp: ci = sum(q_, V()) / k; ring_strip(A, [[c_ - n * o for c_ in [a + (a - ci).normalized() * g for a in q_]] for o, g in ((-0.002, 0.024), (0.004, 0.0))], s, lambda mid: -n)
    for sg in (1, -1):
        for x, z in PORTS:
            p, n, u, v = frame_at(x, z, sg); lathe(A, p, n, [(0.0, PORT_R + 0.047), (0.012, PORT_R + 0.043), (0.014, PORT_R + 0.006), (0.004, PORT_R - 0.004), (-0.012, PORT_R - 0.012)], [C['alu']] * 3 + [C['frame']], 30, caps=False)
            screws(A, [p + n * 0.0138 + (u * math.cos(a) + v * math.sin(a)) * (PORT_R + 0.022) for a in [math.pi * i / 3 + 0.3 for i in range(6)]], n, 0.0085, 0.0055); lathe(A, p, n, [(-0.009, PORT_R - 0.010), (-0.007, PORT_R * 0.5), (-0.006, 0.002)], C['screen'], 24, caps=False)
    for x, sg, h, r in OUTS:
        rf = 0.014 if r < 0.028 else 0.024; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], s, 18, caps=False)
    # the transom's fairlead to port: a steel oval with a dark throat
    ring = [V((ray_x(CLYT[0] + a, CLYT[1] + b), CLYT[0] + a, CLYT[1] + b)) for a, b in cly_ring()]; cc = sum(ring, V()) / len(ring); n = V((-1, 0, 0)); ring_strip(A, [ring, [q + V((0.09, 0, 0)) for q in ring]], s, lambda mid: V((0, cc.y - mid.y, cc.z - mid.z))); A.poly([q + V((0.09, 0, 0)) for q in ring], C['cabin'], n)
    ring_strip(A, [[V((ray_x(CLYT[0] + a, CLYT[1] + b) - o, CLYT[0] + a, CLYT[1] + b)) for a, b in cly_ring(g)] for o, g in ((-0.001, 0.034), (0.010, 0.026), (0.014, 0.012), (0.0, 0.0))], s, lambda mid: n)
    # the bow thruster: its tunnel right through, bars over each mouth, the propeller seen inside
    r = THR[2]; on_y = lambda a, b, sg, o=0.0: (lambda h: V((THR[0] + a, (h[0].y if h[0] else 0.0) + sg * o, THR[1] + b)))(SKIN[0].ray_cast(V((THR[0] + a, sg * 2.6, THR[1] + b)), V((0, -sg, 0)), 2.6))
    K_ = circle(r, 26); E = {sg: [on_y(a, b, sg) for a, b in K_] for sg in (1, -1)}
    for i in range(26): j = (i + 1) % 26; A.poly([E[1][i], E[1][j], E[-1][j], E[-1][i]], C['af'], V((-K_[i][0] - K_[j][0], 0, -K_[i][1] - K_[j][1])))
    for sg in (1, -1):
        ring_strip(A, [[on_y(a * k_, b * k_, sg, o) for a, b in K_] for k_, o in ((1.13, -0.002), (1.07, 0.006), (1.0, 0.001))], C['af'], lambda mid: V((0, sg, 0)))
        for a in (-0.045, 0.045): h = math.sqrt(r * r - a * a) + 0.01; sweep(A, [on_y(a, h * q_, sg, 0.010) for q_ in (-1, -0.33, 0.33, 1)], 0.0075, s, 6)
    for a in range(4):
        t = math.pi * a / 2 + 0.4; d = V((math.cos(t), 0, math.sin(t))); wd = V((-d.z, 0, d.x)); c = V((THR[0], 0.0, THR[1])); [A.poly([V((e.x, e.y + f_ * 0.002, e.z)) for e in (c + d * 0.025 - wd * 0.016 + V((0, -0.014, 0)), c + d * 0.110 - wd * 0.045 + V((0, -0.028, 0)), c + d * 0.120 + wd * 0.026 + V((0, 0.020, 0)), c + d * 0.025 + wd * 0.016 + V((0, 0.014, 0)))], C['prop'], (0, f_, 0)) for f_ in (1, -1)]
    lathe(A, (THR[0], -0.09, THR[1]), (0, 1, 0), [(0, 0.018), (0.03, 0.036), (0.15, 0.036), (0.18, 0.018)], C['prop'], 16)
def dense(P, step):
    """a closed outline with its long straights divided"""
    out = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, round(math.dist(a, b) / step)); out += [(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)) for k in range(n)]
    return out

# ---------- on the outside: the bead along the colour's edge, the rubber fenders with their steel shoes, the wear plate, what the transom carries ----------
FENZ = lambda x: z_red(min(x, 7.0)) - 0.118                    # the fender along the working deck: just under the colour's edge
FEN = [(0.30, 8.30, FENZ, 0.062, 0.088)]                       # x from, to, its height, half its height, how far out
FEN2 = (0.44, 9.02, lambda x: 5.955, 0.034, 0.036)             # the lighter one at the shelter deck's edge, over the openings
FENB = (11.42, lambda x: cap(x) - 0.440, 0.062, 0.068)         # the one round the bow, high on the flare: from; its height, half its height, how far out
def dpro(hw, out): return [(-hw, -0.014), (-hw, out * 0.34), (-hw * 0.78, out * 0.68), (-hw * 0.42, out * 0.93), (0.0, out), (hw * 0.42, out * 0.93), (hw * 0.78, out * 0.68), (hw, out * 0.34), (hw, -0.014)] if Q == 2 else [(-hw, -0.010), (-hw * 0.45, out), (hw * 0.45, out), (hw, -0.010)]
def shoe(A, p, n, t, hw, out):
    """the cast shoe on a fender's end: tapered down to the skin along t"""
    up = n.cross(t).normalized(); up = up if up.z > 0 else -up; pr = dpro(hw + 0.007, out + 0.006); R = [[p + t * a + n * (b * k) + up * (h_ * (0.55 + 0.45 * k)) for h_, b in pr] for a, k in ((-0.075, 1.0), (0.0, 1.0), (0.045, 0.80), (0.115, 0.10))]
    F.loft(A, R, lambda i: C['steel'], cap0=False, cap1=False, out=lambda mid, cc: n + (mid - cc) * 0.5); screws(A, [p + t * -0.038 + n * (out + 0.006)], n, 0.0095, 0.006, 'galv', 6)
def strip(A, x0, x1, zf, hw, out, sg, m, step=0.40, ends=(True, True)):
    n = max(2, round((x1 - x0) / (step if Q == 2 else 1.6))); X = [lerp(x0, x1, k / n) for k in range(n + 1)]; pr = dpro(hw, out); R = []
    for x in X: p, d = outside(x, zf(x), sg); u = V((0, 0, 1)); d = V((d.x, d.y, 0)).normalized(); R.append([p + d * b + u * a for a, b in pr])
    G = [[A.v(q) for q in r] for r in R]
    for i in range(n):
        d = outside(X[i], zf(X[i]), sg)[1]
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([G[i][k], G[i + 1][k], G[i + 1][k + 1], G[i][k + 1]], m, V((d.x, d.y, 0)) * da - V((0, 0, 1)) * db)
    if Q == 2:
        for on, x, e in ((ends[0], x0, -1), (ends[1], x1, 1)):
            if on: p, d = outside(x, zf(x), sg); d = V((d.x, d.y, 0)).normalized(); t = V((-d.y, d.x, 0)); t = t if t.x * e > 0 else -t; shoe(A, p, d, t, hw, out)
def fenders(A):
    if Q == 0: return
    hi = Q == 2; rb = C['rubber']
    for sg in (1, -1):
        for x0, x1, f, hw, out in FEN: strip(A, x0, x1, f, hw, out, sg, rb)
        x0, x1, f, hw, out = FEN2; strip(A, x0, x1, f, hw, out, sg, rb)
    # round the bow in one, from side to side
    x0, zf, hw, out = FENB; lo, hi_ = 13.0, XF
    for _ in range(40):
        m = (lo + hi_) / 2
        if kb(m) < zf(m): lo = m
        else: hi_ = m
    xe = hi_; X = [x0 + (xe - x0) * (1 - (1 - k / 14) ** 1.6) for k in range(14)] + [xe - 0.03, xe - 0.012, xe - 0.004] if hi else [x0 + (xe - x0) * t for t in (0, 0.3, 0.6, 0.85, 0.97)]
    P = []
    for x in X: p, d = outside(x, zf(x), 1); P.append((p, V((d.x, d.y, 0)).normalized()))
    L_ = P + [(V((xe, 0, zf(xe))), V((1, 0, 0)))] + [(V((p.x, -p.y, p.z)), V((d.x, -d.y, 0))) for p, d in reversed(P)]; pr = dpro(hw, out); G = [[A.v(p + d * b + V((0, 0, a))) for a, b in pr] for p, d in L_]
    for i in range(len(L_) - 1):
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([G[i][k], G[i + 1][k], G[i + 1][k + 1], G[i][k + 1]], rb, (L_[i][1] + L_[i + 1][1]) * (da / 2) - V((0, 0, 1)) * db)
    if not hi: return
    for p, d, t in ((P[0][0], P[0][1], 1), (V((P[0][0].x, -P[0][0].y, P[0][0].z)), V((P[0][1].x, -P[0][1].y, 0)), -1)): q = V((-d.y, d.x, 0)); shoe(A, p, d, q if q.x < 0 else -q, hw, out)
    # the moulded bead along the colour's edge: level aft, up the sweep to the cap; across the transom
    for sg in (1, -1): X = [0.0] + [XR * t for t in (0.03, 0.10, 0.22, 0.40, 0.65, 1.0)] + [XR + (8.0 - XR) * k / 14 for k in range(1, 15)] + [8.0 + (XRT - 8.0) * k / 26 for k in range(1, 27)]; sweep(A, [outside(x, min(pch(x) if x < 12.2 else 99, cap(x) - 0.012) + 0.004, sg, 0.002)[0] for x in X], 0.0150, C['white'], 7)
    for z in (5.560,): pass

def outside_gear(A):
    """the stainless plate where the line and the nets come in, the towing eye, the draft marks, and on the transom: the boarding ladder in two lengths, the embossed plate over the
    gland, the setting port's roller"""
    if Q == 0: return
    hi = Q == 2; s, pl, g = C['steel'], C['plate'], C['galv']; up = V((0, 0, 1)); aft = V((-1, 0, 0))
    # the wear plate under the hauler: from the sill down to the fender, dented
    x0, x1 = 6.78, 7.74; n, m = (12, 5) if hi else (2, 1); G = [[A.v(V((x, -(y_at(x, z) + 0.004 + (0.0035 * n3(x * 5.0, z * 5.0, 7.0) if hi else 0.004)), z))) for z in [lerp(FENZ(7.0) + 0.068, SILL - 0.056, k / m) for k in range(m + 1)]] for x in [lerp(x0, x1, k / n) for k in range(n + 1)]]
    for a, b in zip(G, G[1:]):
        for k in range(m): A.f([a[k], b[k], b[k + 1], a[k + 1]], pl, (0, -1, 0))
    # the ladder up the transom to port: its lower length on the red, the upper on the white, each in the colour it stands on
    y = 2.16; w = 0.19; zs_ = [3.32 + 0.285 * k for k in range(12)]; X = lambda z: x_of(0.0, z) + stern_off(y, z) - 0.095
    for m_, za, zb in ((C['hull'], 3.21, z_red(0) - 0.05), (C['white'], z_red(0) + 0.05, 6.42)):
        for e in (1, -1): sweep(A, bend([V((X(za) + 0.095, y + e * w, za)), V((X(za), y + e * w, za + 0.05)), V((X(zb), y + e * w, zb - 0.05)), V((X(zb) + 0.095, y + e * w, zb))], 0.05, 4) if hi else [V((X(za), y + e * w, za)), V((X(zb), y + e * w, zb))], 0.0185, m_, 9 if hi else 4)
        for z in zs_:
            if za + 0.06 < z < zb - 0.04: sweep(A, [V((X(z), y - w, z)), V((X(z), y + w, z))], 0.0135, m_, 8 if hi else 4)
    # its foot, drawn out of the stiles and hung down into the sea: the lowest rung more than 30 cm under (FOR-2013-11-22-1404 paragraph 63)
    for e in (1, -1): sweep(A, [V((X(3.55) - 0.030, y + e * (w - 0.028), 3.56)), V((X(3.30) - 0.030, y + e * (w - 0.028), 2.610))], 0.0125, s, 8 if hi else 3)
    for z in (2.640, 2.915, 3.190): sweep(A, [V((X(3.30) - 0.030, y - w + 0.028, z)), V((X(3.30) - 0.030, y + w - 0.028, z))], 0.0125, s, 8 if hi else 3)
    if not hi: return
    screws(A, [V((x, -(y_at(x, z) + 0.004), z)) for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05) for z in (FENZ(7.0) + 0.09, SILL - 0.085)], (0, -1, 0), 0.0095, 0.006)
    # the embossed plate: a lid pressed to a low cross, its bolts, its hinge
    yc, zc, hw, hh = 0.86, 4.90, 0.42, 0.25; q = lambda a, b, o: V((ray_x(yc + a, zc + b) - o, yc + a, zc + b)); E = rr(0, 0, 2 * hw, 2 * hh, 0.03, 2); ring_strip(A, [[q(a, b, 0.0) for a, b in E], [q(a, b, 0.009) for a, b in E], [q(a * 0.985, b * 0.975, 0.011) for a, b in E]], C['white'], lambda mid: V((-0.4, mid.y - yc, mid.z - zc))); I = rr(0, 0, 2 * hw * 0.985, 2 * hh * 0.975, 0.03, 2)
    for a, b in zip(I, I[1:] + I[:1]): A.poly([q(*a, 0.011), q(*b, 0.011), q(0, 0, 0.036)], C['white'], aft)
    screws(A, [q(a * hw * 0.92, b * hh * 0.88, 0.0125) for a, b in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))], aft, 0.010, 0.006)
    # the moulding across the transom at the shelter deck's height, and the two steel eyes under the cap
    for y in (-2.45, 2.62): k = V((ray_x(y, 6.30), y, 6.30)); obb(A, k + aft * 0.004, V((0, 0.045, 0)), up * 0.045, aft * 0.005, s, 0.002); F.atorus(A, k + aft * 0.034, (0, 1, 0), 0.030, 0.0080, lambda a: s, seg=14, rseg=6)
    # the setting port's roller between its cheeks, two upright guide rollers, the plate over the sill
    y0, y1, z0, z1 = SPORT; xr = 0.075; r = 0.045; obb(A, (0.055, (y0 + y1) / 2, z0 + 0.004), (0.085, 0, 0), (0, (y1 - y0) / 2 - 0.11, 0), up * 0.004, s, 0.001)
    lathe(A, (xr, y0 + 0.13, z0 + r + 0.012), (0, 1, 0), [(0, 0.012), (0.012, 0.012), (0.012, r * 0.94), (0.020, r), (y1 - y0 - 0.280, r), (y1 - y0 - 0.272, r * 0.94), (y1 - y0 - 0.272, 0.012), (y1 - y0 - 0.260, 0.012)], [s, s, g, g, g, s, s], 22)
    for y in (y0 + 0.118, y1 - 0.118): F.prism_side(A, [(xr - 0.045, z0 + 0.006), (xr + 0.045, z0 + 0.006), (xr + 0.030, z0 + 2 * r + 0.035), (xr - 0.030, z0 + 2 * r + 0.035)], y - 0.005, y + 0.005, s); lathe(A, (xr, y + (0.0285 if y < -1 else -0.0285), z0 + 2 * r + 0.02), up, [(0, 0.010), (0.010, 0.024), (0.40, 0.024), (0.410, 0.010)], g, 14)
    # the towing eye in the stem
    z = WLE + 0.80; x = stem_x(z); d = V((1, 0, -0.34)).normalized(); e = V((x, 0, z)); w2 = V((0.34, 0, 1)).normalized(); obb(A, e + d * 0.004, d * 0.006, V((0, 0.044, 0)), w2 * 0.105, g, 0.003); sweep(A, bend([e + w2 * 0.060, e + w2 * 0.060 + d * 0.105, e - w2 * 0.060 + d * 0.105, e - w2 * 0.060], 0.046, 5), 0.014, g, 10)
    # the draft marks: forward, and on the transom
    for sg in (1, -1): F.draft_scale(A, lambda zq, sg=sg: (lambda p, n: (p - n * 0.003, n, V((0, 0, 1)).cross(n).normalized()))(*outside(stem_x(zq) - 0.42, zq, sg)), WL - 0.45, WL + 0.75, C['mark'])
    F.draft_scale(A, lambda zq: (V((ray_x(-0.75, zq) + 0.003, -0.75, zq)), aft, V((0, -1, 0))), WL + 0.02, WL + 0.75, C['mark'])
def stern_off(y, z):
    """how far the transom's outside at y stands forward of its middle"""
    lo, hi = 0.0, XR
    for _ in range(36):
        m = (lo + hi) / 2
        if y_at(m, z) < abs(y): lo = m
        else: hi = m
    return x_of(hi, z) - x_of(0.0, z)
def screws(A, P, n, r=0.0066, h=0.0040, m='galv', k=5):
    """round heads on a face: a cone of k sides each"""
    n = V(n).normalized(); a = n.cross(V((0, 0, 1)) if abs(n.z) < 0.9 else V((1, 0, 0))).normalized(); b = n.cross(a)
    for p in P:
        p = V(p); q = [A.v(p + (a * math.cos(2 * math.pi * i / k) + b * math.sin(2 * math.pi * i / k)) * r) for i in range(k)]; t = A.v(p + n * h)
        for i in range(k): A.f([q[i], q[(i + 1) % k], t], C[m], n)
def bolts(A, P, n, m='galv', r=0.0075): screws(A, P, n, r, r * 0.72, m)
def hull_obj():
    """the hull with its openings cut; SKIN keeps it as it lay whole"""
    from mathutils.bvhtree import BVHTree
    M = Mesh('hull'); hull_shell(M); nose_paint(M); paint_lines(M, (Z_AF, Z_BT), [C['af'], C['boot'], C['hull']], SLB, XM); o = M.done(30, True)
    if Q: SKIN[0] = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]); cut_holes(o, cutters() + [pch_cut()] if Q == 2 else big_cuts())
    tint_paint(o, wear); return o
def room_obj():
    if Q == 0: return None
    M = Mesh('rom'); workroom(M); o = M.done(30, False); cut_holes(o, big_cuts() + (slot_cuts((-1,)) if Q == 2 else [])); tint_paint(o, wear); return o


# ---------- the wheelhouse on the shelter deck: its side walls stand on the cap, the front nearly upright; panes in black rubber; the deep brim; oak inside (the photographs) ----------
ZWH, WS, WH, WR = 6.230, 7.12, 8.05, 8.30                       # the sole (a sill over the shelter deck's crown), the windows' sills and heads, the roof's underside
WXS, WFY = 11.95, 1.25                                          # where the sides turn in to the corner panes; half the front
RC = 0.10                                                       # the after corners' radius
LEAN = -0.10                                                    # how far the front leans aft from the sole to the roof
BRIM_O, BRIM_H = 0.19, 0.30                                     # the brim: out from the walls, how high its face
def z_wh(): return ZWH
def lean(x, z): return LEAN * ss(WXS, WXF, x) * max(0.0, z - ZWH) / (WR - ZWH)
def hy(x): return y_at(x, zs(x)) - 0.022                        # the side wall's outside: just inside the cap's edge
HX = [WX0, 10.40, 11.30, WXS]
def corners():
    """the points round the after corner, from the side to the after wall, as (x, in from the side)"""
    n = {2:4, 1:1, 0:0}[Q]; return [(WX0 + RC * (1 - math.sin(math.radians(90 * k / n))), RC * (1 - math.cos(math.radians(90 * k / n)))) for k in range(n + 1)] if n else [(WX0, 0.0)]
def hplan():
    c = corners(); y0 = hy(WX0); S = [(x, hy(x)) for x in HX[1:]] + [(WXF, WFY)]
    return [(c[0][0], -y0)] + [(x, -y) for x, y in S] + [(x, y) for x, y in S[::-1]] + [(x, y0 - d) for x, d in c] + [(x, -y0 + d) for x, d in c[:0:-1]]
def aft_wall(): return 8 + len(corners())                       # the after wall's number
def aft_u(y): return hy(WX0) - corners()[-1][1] - y             # along the after wall, from port
def house(): return House(hplan(), ZWH, z_sd(WXF) - 0.06, WS, WH, WR, lean, 0.055)
ADOOR = (-1.78, -1.06); ADZ = (ZWH + 0.012, 8.17)               # the door in the after wall to starboard, onto the shelter deck, hooked open: y from, to; sill and head
CDOOR = (0.44, 1.10); CDZ = (ZWH + 0.05, 8.10)                  # the one in the port corner, onto the foredeck, shut: along the corner's wall from forward
AFTP = (-0.10, 0.52, 7.22, 7.94)                                # the pane in the after wall over the shelter deck: y from, to; sill and head
def bays():
    r = 0.085; h = hplan(); L = [math.dist(h[i], h[i + 1]) for i in range(8)]; n = len(corners()) - 1; W = lambda a, b: ('win', a, b, WS, WH, r); m = lambda i, B: [('win', L[i] - w[2], L[i] - w[1], *w[3:]) for w in B[::-1]]
    s0 = [W(0.10, 0.46), W(0.59, 0.95)]; s1 = [W(0.12, 0.79)]; s2 = [W(0.11, L[2] - 0.11)]
    return [s0, s1, s2, [W(0.13, 0.85), W(0.98, 1.70)], [W(0.10, 0.80), W(0.90, 1.60), W(1.70, 2.40)], [('door', *CDOOR, *CDZ), W(1.24, 1.70)], m(6, s2), m(7, s1), m(0, s0) and [('win', hx_(WX0 + 0.10 + 0.95), hx_(WX0 + 0.10 + 0.59), WS, WH, r), ('win', hx_(WX0 + 0.10 + 0.46), hx_(WX0 + 0.10 + 0.10), WS, WH, r)]] + [None] * n + \
           [[('win', aft_u(AFTP[1]), aft_u(AFTP[0]), AFTP[2], AFTP[3], r), ('door', aft_u(ADOOR[1]), aft_u(ADOOR[0]), *ADZ)]] + [None] * n
def hx_(x): return (HX[1] - x) * math.dist((HX[0] + RC, 0), (HX[1], hy(HX[0]) - hy(HX[1]))) / (HX[1] - HX[0] - RC)      # along the port side's last wall, from forward
ZRT = WR + BRIM_H
def crown(x, y): return ZRT + 0.055 * (1 - min(1.0, (y / 3.0) ** 2))          # the roof's top
def rcrown(x, y): return crown(x, y)
def roof_plan(z): p = hplan(); c = len(corners()); q = [(WX0, -hy(WX0))] + p[1:8] + [(WX0, hy(WX0))]; return [(x + lean(x, z), y) for x, y in q]

def inside_z(x, y):
    """how low a point of the wheelhouse's walls may go at x, y and still be inside the hull's skin (under the cap)"""
    c = cap(x) - 0.030; f = lambda z: y_at(x, z) - 0.034 >= y
    if not f(c): return c
    lo, hi = 5.9, c
    if f(lo): return lo
    for _ in range(22):
        m = (lo + hi) / 2
        if f(m): hi = m
        else: lo = m
    return hi
def wheelhouse(A, G):
    hi = Q == 2; h = house(); c = dict(C, gasket=C['rubber'], leaf=C['white'], lin=C['panel']); by = bays(); s, al = C['steel'], C['alu']; up = V((0, 0, 1)); x0 = WX0; aft = V((-1, 0, 0))
    v0 = set(A.bm.verts); f0 = set(A.bm.faces)
    windows(A, G, h, by, C['white'], C['panel'], C['rubber'], C['glass'], hi, 0.42, None, nc=lambda i: 4)
    for v in A.bm.verts:                                        # (the sides stand on the cap: their foot ends under it, inside the bulwark; the corners' come down along its inside)
        if v not in v0: v.co.z = max(v.co.z, inside_z(v.co.x, abs(v.co.y)))
    for f in [f for f in A.bm.faces if f not in f0 and f.calc_area() < 1e-7]: A.bm.faces.remove(f)
    if Q:                                                       # at the front corners, where the wall comes down off the cap to the foredeck, and at the after ones: closed down to the deck
        for sg, i in ((-1, 3), (1, 5)):
            u = (lambda t: t) if sg < 0 else (lambda t: h.len(5) - t); U = [0.02, 0.06, 0.11, 0.17, 0.24, 0.32, 0.42]
            for a, b in zip(U, U[1:]): pa, pb = h.P(i, u(a), 6.5), h.P(i, u(b), 6.5); A.poly([h.P(i, u(a), max(6.08, inside_z(pa.x, abs(pa.y))), -0.0015), h.P(i, u(b), max(6.08, inside_z(pb.x, abs(pb.y))), -0.0015), h.P(i, u(b), cap(WXS) + 0.02, -0.0015), h.P(i, u(a), cap(WXS) + 0.02, -0.0015)], C['white'], h.nrm(i))
            U = [2.76 + (hy(x0) - RC - 2.762) * k / 4 for k in range(5)]
            for a, b in zip(U, U[1:]): A.poly([V((x0 - 0.0015, sg * y, z)) for y, z in ((a, max(6.02, inside_z(x0, a))), (b, max(6.02, inside_z(x0, b))), (b, cap(x0) + 0.05), (a, cap(x0) + 0.05))], C['white'], aft)
    v1 = set(A.bm.faces); mould_roof(A, roof_plan(WR), WR, BRIM_H, 0.055, C['band'], C['mast'], C['ceil'], over=BRIM_O, r=[0.16, 0.5, 0.5, 0.34, 0.34, 0.34, 0.34, 0.5, 0.5, 0.16][:len(roof_plan(WR))] if len(roof_plan(WR)) != 9 else [0.16, 0.5, 0.5, 0.36, 0.36, 0.36, 0.36, 0.5, 0.16], fine=hi, back=0.10, div=0.42 if hi else 0.0, rows=(0.86, 0.68, 0.46, 0.20))
    if hi:                                                      # (the gutter's inner side turned the right way up)
        for f in A.bm.faces:
            if f not in v1 and min(v.co.z for v in f.verts) > ZRT - 0.035: f.normal_update(); f.normal.z < -0.2 and f.normal_flip()
    if not hi:
        I = [tuple(h.P(i, 0.0, ZWH, 0.060)[:2]) for i in range(h.n)]; f = lambda p, z: (p[0] + lean(p[0], z), p[1], z)
        for a, b in zip(I, I[1:] + I[:1]): A.poly([f(a, WS - 0.1), f(b, WS - 0.1), f(b, WR), f(a, WR)], C['cabin'], (b[1] - a[1], -(b[0] - a[0]), 0))
        A.poly([h.P(5, u, z, 0.012) for u, z in ((CDOOR[0], CDZ[0]), (CDOOR[1], CDZ[0]), (CDOOR[1], CDZ[1]), (CDOOR[0], CDZ[1]))], C['white'], h.nrm(5))
        if not Q: A.poly([(x0 + 0.012, y, z) for y, z in ((ADOOR[0], ADZ[0]), (ADOOR[1], ADZ[0]), (ADOOR[1], ADZ[1]), (ADOOR[0], ADZ[1]))], C['cabin'], aft); return
        rbox(A, x0 - 0.075, x0 - 0.035, ADOOR[1] + 0.03, ADOOR[1] + 0.75, ADZ[0] + 0.02, ADZ[1] - 0.02, C['white'], 0); A.poly([h.P(5, u, z, 0.004) for u, z in ((CDOOR[0] + 0.12, 7.42), (CDOOR[1] - 0.12, 7.42), (CDOOR[1] - 0.12, 7.95), (CDOOR[0] + 0.12, 7.95))], C['frame'], h.nrm(5)); return
    wipers(A, h, [(3, 1.34, 1.50), (4, 0.45, 0.62), (4, 1.25, 1.42), (4, 2.05, 2.22)], c)
    # the drip moulding over the panes, the hand rail along the sides under them
    for i, a, b in ((0, 0.14, 0.98), (1, 0.06, 0.86), (2, 0.05, 0.60), (6, 0.06, 0.62), (7, 0.05, 0.85), (8, 0.08, 0.92), (3, 0.10, 1.72), (4, 0.10, 2.40)):
        z = WS - 0.105; sweep(A, bend([h.P(i, a, z - 0.03), h.P(i, a, z, -0.062), h.P(i, b, z, -0.062), h.P(i, b, z - 0.03)], 0.045, 4), 0.0135, s, 7); [lathe(A, h.P(i, u, z - 0.03), h.nrm(i), [(-0.002, 0.026), (0.006, 0.024)], s, 10) for u in (a, b)]
    for i in range(9):
        B = [w for w in by[i] if w[0] == 'win']
        for w in B: sweep(A, [h.P(i, w[1] - 0.02, WH + 0.052, -0.012), h.P(i, w[2] + 0.02, WH + 0.052, -0.012)], 0.008, C['white'], 5)
    # the moulded cove where the walls meet the cap and the foredeck
    W = [(x0 + 0.02 + (HX[1] - x0 - 0.02) * k / 4, 0) for k in range(5)] + [(lerp(HX[1], WXS, k / 6), 0) for k in range(1, 7)]
    for sg in (1, -1):
        sweep(A, [V((x, sg * (hy(x) + 0.001) if not HX[0] < x < HX[1] else sg * (lerp(hy(HX[0]), hy(HX[1]), (x - HX[0]) / (HX[1] - HX[0])) + 0.001), cap(x) + 0.003)) for x, _ in W], 0.012, C['white'], 6)
        i = 3 if sg < 0 else 5; u = (lambda t: t) if sg < 0 else (lambda t: h.len(5) - t); P = [h.P(i, u(t), 6.5) for t in (0.56, 0.75, 1.0, 1.4, h.len(i) - 0.001)]; sweep(A, [V((p.x, p.y, sdeck(p.x, p.y) + 0.004)) for p in P] + [V((WXF + 0.001, sg * WFY * k / 3, sdeck(WXF, WFY * k / 3) + 0.004)) for k in (2, 1, 0)], 0.020, C['white'], 6)
    # the port corner's door: the leaf with its long pane, its hinges, its two dogs, the step before it
    c4 = [[h.P(5, u, z) for u in CDOOR] for z in CDZ]; um = (CDOOR[0] + CDOOR[1]) / 2; e5 = ((c4[0][1] - c4[0][0]) + (c4[1][1] - c4[1][0])).normalized(); u5 = ((c4[1][0] - c4[0][0]) + (c4[1][1] - c4[0][1])).normalized(); n5 = e5.cross(u5).normalized(); n5 = n5 if n5.dot(h.nrm(5)) > 0 else -n5; u5 = n5.cross(e5); u5 = u5 if u5.z > 0 else -u5
    c5 = (c4[0][0] + c4[0][1] + c4[1][0] + c4[1][1]) / 4; c5 += n5 * (max((q - c5).dot(n5) for r_ in c4 for q in r_) + 0.002)            # (the wall is a little twisted: the door's plane lies on its proudest corner)
    leaf_door(A, c5, e5, n5, CDOOR[1] - CDOOR[0], CDZ[1] - CDZ[0], C['white'], hinge=1, pane=(0.36, 0.62, 0.42), r=0.07, G=G, upv=u5)
    p = h.P(5, um, 6.5, -0.17); obb(A, V((p.x, p.y, sdeck(p.x, p.y) + 0.055)), e5 * 0.27, n5 * 0.13, up * 0.012, C['check'], 0.004); [sweep(A, [V((q.x, q.y, sdeck(q.x, q.y) + 0.045)), V((q.x, q.y, sdeck(q.x, q.y) - 0.004))], 0.012, s, 6) for q in [p + e5 * a + n5 * b for a in (-0.24, 0.24) for b in (-0.10, 0.10)]]
    # the after wall: its door stands hooked back on the wall inboard, the frame round the opening
    y0, y1 = ADOOR; w = y1 - y0; hz = ADZ[1] - ADZ[0]; zc = (ADZ[0] + ADZ[1]) / 2; e = V((0, -1, 0)); R = lambda g, o: [V((x0 - o, (y0 + y1) / 2 + a, zc + b)) for a, b in rr(0, 0, w + 2 * g, hz + 2 * g, 0.03, 3)]
    cc_ = V((x0, (y0 + y1) / 2, zc)); ring_strip(A, [R(0.0, -0.002), R(0.0, 0.020)], al, lambda mid: V((0, cc_.y - mid.y, (cc_.z - mid.z) * 0.3))); ring_strip(A, [R(0.0, 0.020), R(0.010, 0.024), R(0.044, 0.016), R(0.050, -0.001)], al, lambda mid: aft + (mid - cc_) * 0.1)
    oc = V((x0 - 0.052, y1 + 0.052 + w / 2, zc)); leaf_door(A, oc, V((0, 1, 0)), aft, w - 0.01, hz - 0.01, C['white'], hinge=-1, pane=(0.40, 0.62, 0.42), r=0.07, G=G, frame=False); back = [V((x0 - 0.018, oc.y + a, zc + b)) for a, b in rr(0, 0, w - 0.02, hz - 0.02, 0.06, 3)]; front = [V((x0 - 0.052, q.y, q.z)) for q in back]; ring_strip(A, [back, front], C['white'], lambda mid: V((0, mid.y - oc.y, mid.z - zc)))
    for z in (ADZ[0] + 0.30, ADZ[1] - 0.30): obb(A, V((x0 - 0.030, y1 + 0.020, z)), (0.026, 0, 0), (0, 0.034, 0), up * 0.045, s, 0.002)
    q = V((x0 - 0.030, y1 + 0.052 + w + 0.02, zc + 0.10)); obb(A, q, (0.028, 0, 0), (0, 0.020, 0), up * 0.030, s, 0.003); sweep(A, [q + V((-0.028, 0.0, 0.02)), q + V((-0.060, -0.012, 0.02)), q + V((-0.062, -0.050, 0.02))], 0.006, s, 6)
    obb(A, V((x0 - 0.075, (y0 + y1) / 2, ADZ[0] - 0.030)), (0.085, 0, 0), (0, w / 2, 0), up * 0.006, C['check'], 0.002)
    for za in ((ADZ[0] + 0.75, ADZ[0] + 1.35),): y = y0 - 0.12; sweep(A, bend([(x0, y, za[0]), (x0 - 0.07, y, za[0]), (x0 - 0.07, y, za[1]), (x0, y, za[1])], 0.045, 5), 0.0135, s, 10); [lathe(A, (x0, y, z), aft, [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], s, 14) for z in za]
def leaf_door(A, c, e, out, w, h_, m, hinge=1, pane=None, r=0.045, G=None, frame=True, upv=None):
    """a flush weather door in its frame on a wall: c the opening's middle, e along the wall, out the way it faces; hinge: the side of its hinges along e; pane: (width, height, how far over the middle)"""
    up = V(upv) if upv else V((0, 0, 1)); c, e, out = V(c), V(e), V(out); s, al = C['steel'], C['alu']; R = lambda g, o: [c + e * a + up * q + out * o for a, q in rr(0, 0, w - 2 * g, h_ - 2 * g, r, 3)]; nout = lambda mid, cc: out + (mid - cc) * 0.3
    if frame: ring_strip(A, [R(-0.031, -0.012), R(-0.030, 0.004), R(-0.027, 0.008), R(-0.004, 0.008)], al, lambda mid: out + (mid - c) * 0.05); ring_strip(A, [R(-0.004, 0.008), R(-0.002, -0.004)], al, lambda mid: c - mid)
    if not frame: ring_strip(A, [R(0.004, -0.0365), R(0.004, 0.0)], m, lambda mid: mid - c)                     # (a leaf that stands open shows its edge)
    F.loft(A, [R(0.004, 0.0), R(0.006, 0.014), R(0.012, 0.019), R(0.052, 0.019), R(0.062, 0.012)], lambda i: m, cap0=False, cap1=False, out=nout)
    k = c + up * pane[2]; N = rr(0, 0, w - 0.124, h_ - 0.124, r, 3); R2 = lambda g, o: [k + e * a + up * q + out * o for a, q in rr(0, 0, pane[0] - 2 * g, pane[1] - 2 * g, 0.09, 3)]; a_ = [c + e * a + up * q + out * 0.012 for a, q in N]; b_ = R2(-0.034, 0.012)
    for i in range(len(a_)): j = (i + 1) % len(a_); A.poly([a_[i], a_[j], b_[j], b_[i]], m, out)
    F.loft(A, [R2(-0.036, 0.012), R2(-0.033, 0.021), R2(-0.004, 0.022), R2(0.000, 0.015)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R2(0.000, 0.0150), R2(0.010, 0.0145)], lambda i: C['frame'], cap0=False, cap1=False, out=nout)
    G.poly(R2(0.004, 0.008), C['glass'], out); d_ = -0.036; a_ = [c + e * a + up * q + out * d_ for a, q in rr(0, 0, w - 0.002, h_ - 0.002, r, 3)]; b_ = R2(0.0, d_)
    for i in range(len(a_)): j = (i + 1) % len(a_); A.poly([a_[i], a_[j], b_[j], b_[i]], m, -out)
    for ks in (1, -1) if frame else ():                                       # (the round corners of the leaf in the square of the opening, inside)
        for kz in (1, -1): q_ = [c + e * (ks * (w / 2 - r + r * math.sin(math.radians(15 * t)))) + up * (kz * (h_ / 2 - r + r * math.cos(math.radians(15 * t)))) + out * (d_ + 0.0005) for t in range(7)]; o_ = c + e * (ks * w / 2) + up * (kz * h_ / 2) + out * (d_ + 0.0005); [A.poly([o_, a, b], al, -out) for a, b in zip(q_, q_[1:])]
    F.loft(A, [R2(0.010, 0.0145), R2(0.004, 0.0), R2(0.004, d_ - 0.004), R2(-0.004, d_ - 0.010), R2(-0.030, d_ - 0.009), R2(-0.034, d_)], lambda i: C['frame'] if i < 2 else al, cap0=False, cap1=False, out=lambda mid, cc: ((cc - mid).normalized() if (mid - cc).dot(out) > -0.02 else -out) if (mid - k).dot(out) > d_ else -out)
    P = [V((a, b, 0)) for a, b in rr(0, 0, pane[0] + 0.036, pane[1] + 0.036, 0.105, 4)]; P.append(P[0]); _, at, l = stretch(P, 0, 0.1); q_ = round(l / 0.12); screws(A, [k + e * q.x + up * q.y + out * 0.0213 for q in [at(l * (i + 0.5) / q_) for i in range(q_)]], out, 0.0058, 0.0036)
    for z in (-h_ / 2 + 0.24, 0.0, h_ / 2 - 0.24): q = c + e * (hinge * (w / 2 + 0.004)) + up * z + out * 0.020; lathe(A, q - up * 0.045, up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10); obb(A, q - e * (hinge * 0.055), e * 0.055, out * 0.0022, up * 0.018, s, 0.001); [lathe(A, q - e * (hinge * t) + out * 0.0024, out, [(0, 0.005), (0.002, 0.004)], C['galv'], 6) for t in (0.035, 0.085)]
    for z in (-h_ / 2 + 0.36, h_ / 2 - 0.36): q = c - e * (hinge * (w / 2 - 0.045)) + up * z + out * 0.018; lathe(A, q, out, [(0, 0.018), (0.012, 0.016), (0.022, 0.012)], s, 12); obb(A, q + e * (hinge * 0.035) + out * 0.024, e * 0.062, out * 0.004, up * 0.010, s, 0.003)

RLAD = (0.92, 0.17)                                             # the ladder up the after wall to the roof: its middle's y, half its width
def aft_gear(A):
    """on the after wall over the shelter deck: the ladder to the roof, the engine room's louvred intake with its hood, the goosenecks, the work lights under the brim, the
    shore power's box, the safety sign, the cable pipe; the clear of ring buoys and rafts is the game's"""
    x0 = WX0; aft = V((-1, 0, 0)); up = V((0, 0, 1)); s, w_ = C['steel'], C['white']
    if Q < 2:
        if Q: y, hw = RLAD; [sweep(A, [(x0 - 0.17, y + sg * hw, sdeck(x0, y)), (x0 - 0.17, y + sg * hw, ZRT + 0.5)], 0.02, w_, 4) for sg in (1, -1)]
        return
    y, hw = RLAD; xl = x0 - 0.215; zf = sdeck(xl, y); zt = ZRT + 0.62
    for sg in (1, -1):
        sweep(A, bend([(xl, y + sg * hw, zf + 0.003), (xl, y + sg * hw, zt), (x0 + 0.12, y + sg * hw, zt), (x0 + 0.12, y + sg * hw, rcrown(x0, y) - 0.004)], 0.10, 6), 0.0190, w_, 10); foot(A, V((xl, y + sg * hw, zf + 0.002)), 0.034, w_)
        for z in (6.62, 7.55): obb(A, V(((xl + x0) / 2, y + sg * hw, z)), ((x0 - xl) / 2, 0, 0), (0, 0.004, 0), up * 0.020, w_, 0.001)
    k = 0; z = zf + 0.27
    while z < zt - 0.22: sweep(A, [(xl, y - hw, z), (xl, y + hw, z)], 0.0135, w_, 8); z += 0.285
    # the engine room's intake: a box with louvres on its after face
    c = V((x0 - 0.110, 1.62, 7.30)); obb(A, c, (0.110, 0, 0), (0, 0.300, 0), up * 0.330, w_, 0.012); louvre(A, c + aft * 0.1102, aft, V((0, 1, 0)), 0.52, 0.56, C['alu'], C['black'], 9); screws(A, [c + aft * 0.111 + V((0, a, b)) for a in (-0.283, 0.283) for b in (-0.30, 0.0, 0.30)], aft, 0.0065)
    # the pipes up the wall in their clamps, the junction box, the shore power's socket under its lid
    for y, z1, r in ((-0.30 + 0.98, WR - 0.02, 0.014), (0.63, WR - 0.02, 0.011)): sweep(A, [(x0 - 0.026, y, sdeck(x0, y) + 0.002), (x0 - 0.026, y, z1)], r, C['galv'] if r > 0.012 else w_, 8); [obb(A, V((x0 - 0.018, y, z)), (0.020, 0, 0), (0, r + 0.012, 0), up * 0.010, s, 0.002) for z in (6.45, 7.05, 7.70)]
    c = V((x0 - 0.050, -2.08, 7.52)); obb(A, c, (0.050, 0, 0), (0, 0.085, 0), up * 0.120, C['alu'], 0.008); obb(A, c + aft * 0.052 - up * 0.02, (0.006, 0, 0), (0, 0.045, 0), up * 0.050, C['blue'], 0.003); sweep(A, bend([c - up * 0.12, c - up * 0.40, c - up * 0.44 + V((0.05, 0, 0))], 0.04, 4), 0.011, C['black'], 7)
    # the green rescue sign and the red fire sign (the photographs), without text
    for y, z, m in ((-2.36, 7.72, C['green']), (-2.36, 7.50, C['red'])): obb(A, V((x0 - 0.004, y, z)), (0.003, 0, 0), (0, 0.075, 0), up * 0.075, m, 0.001); A.poly([V((x0 - 0.0076, y + a, z + b)) for a, b in ((-0.045, -0.012), (0.012, -0.012), (0.012, -0.034), (0.050, 0.0), (0.012, 0.034), (0.012, 0.012), (-0.045, 0.012))], C['board'], aft)
    for yy in (-2.55, -0.55, 0.62, 2.35): F.work_light(A, (x0 - 0.12, yy, WR + 0.004), (-0.72, 0, -0.62), C['dark'], C['lens'])


# ---------- the helm to starboard. Written in its own frame: x over HO[0], y over HO[1] ----------
SKIP = (11.38, -1.05); SEAT = (10.94, -1.05)                    # where the skipper stands; the chair
HO = (3.985, -0.500)
EYE_H = 1.65; HP, FOV = -0.30, 60                               # his eyes over the sole; the view from the wheel: how far down, how wide
WHEEL_R = 0.19
CX0 = 7.955; CY = (-0.92, 0.0)                                  # the console's after face, its sides
DS = (7.975, 0.80, 8.265, 0.940)                                # the dash: its after foot (x, over the sole) and its fore top
def moved(f):
    """a part written in the helm's own frame, moved to its place"""
    def g(A, *a):
        S = [q for q in (A,) + a if hasattr(q, 'bm')]; V0 = [set(q.bm.verts) for q in S]; f(A, *a)
        for q, v0 in zip(S, V0):
            for v in q.bm.verts:
                if v not in v0: v.co.x += HO[0]; v.co.y += HO[1]
    return g
def wheel_c(): return V((7.785, -0.550, ZWH + 0.865))
def fx(y, zz, d=0.062):
    """the front's inside in plan at y and zz over the sole, d in from its outside (the helm's frame)"""
    a = abs(y + HO[1]); x = WXF if a < WFY else lerp(WXF, WXS, (a - WFY) / (hy(WXS) - WFY)); return x + lean(x, ZWH + zz) - d * (1.0 if a < WFY else 1.07) - HO[0]
def pan(u, v, o=0.0):
    """on the dash: u across (y), v up its slope from its foot, o off it"""
    a = V((DS[0], 0, ZWH + DS[1])); d = V((DS[2] - DS[0], 0, DS[3] - DS[1])).normalized(); n = V((-d.z, 0, d.x)); return a + d * v + n * o + V((0, u, 0)), d, n
SCRN = [((8.310, 0.115, 1.120), 0.215, 0.135), ((8.225, -1.010, 1.105), 0.170, 0.115), ((8.150, 0.330, 1.880), 0.150, 0.115)]     # the chart's screen inboard, the sounder's outboard, the radar's hung under the roof: the middle of each (z over the sole), half its width and height
def scr_at(k):
    c, w, h = SCRN[k]; c = V((c[0], c[1], c[2] + ZWH)); eye = V((SKIP[0] - HO[0], SKIP[1] - HO[1], ZWH + EYE_H - 0.05)); f = (eye - c); f.z *= 0.55; f = f.normalized(); r = f.cross(V((0, 0, 1))).normalized(); return c, f, r.cross(f).normalized(), w, h
def _up(u): return u if u.z > 0 else -u
def out_(P): return [V((p.x + HO[0], p.y + HO[1], p.z)) for p in P]
def plot_face(o): c, f, u, w, h = scr_at(0); return out_(face(c + _up(u) * 0.008, f, _up(u), w - 0.016, h - 0.022, o))
XB = 8.060                                                      # the oak board under the roof with the radios in it
def vhf_c(): return V((XB + 0.045, -0.345, WR - 0.082)), V((-0.970, 0.0, -0.243)).normalized()
def vhf_up(): _, f = vhf_c(); return f.cross(V((0, 0, 1)).cross(f))
def vhf_face(o): c, f = vhf_c(); return out_(face(c, f, vhf_up(), 0.043, 0.020, o))

def screen(A, k, m_screen):
    """a flat screen: the case with its rounded edge, the pane, its foot on the desk or its arm from the roof"""
    c, f, u, w, h = scr_at(k); u = _up(u); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.012, 3)]
    F.loft(A, [R(0.030, -0.045), R(0.012, -0.030), R(0.002, -0.022), R(0.0, -0.006), R(0.002, 0.0), R(0.006, 0.003)], lambda i: C['black'], cap0=True, cap1=True); A.poly(face(c + u * 0.008, f, u, w - 0.016, h - 0.022, 0.0050), m_screen, f)
    [lathe(A, c + r * (w - 0.03 - 0.016 * j) - u * (h - 0.0075) + f * 0.003, f, [(0, 0.0032), (0.0012, 0.0028)], C['lampG'] if j == 0 else C['switch'], 8) for j in range(4)]
    if k < 2:
        b = c - f * 0.040; zt = ZWH + (0.872 if k == 0 else 0.940); fh = V((f.x, f.y, 0)).normalized(); q = V((b.x, b.y, zt)); sweep(A, [b, V((b.x, b.y, b.z - 0.05)) - fh * 0.012, q + V((0, 0, 0.014))], 0.02, C['black'], prof=[(-0.028, -0.007), (0.028, -0.007), (0.028, 0.007), (-0.028, 0.007)], up=fh)
        F.loft(A, [[q + r * a + fh * e + V((0, 0, o)) for a, e in rr(0, 0, 0.23 - 2 * g, 0.15 - 2 * g, 0.03, 3)] for o, g in ((0.0, 0.0), (0.007, 0.0), (0.014, 0.012))], lambda i: C['black'], cap0=False, cap1=True)
    else: b = c - f * 0.040; t = V((b.x + 0.04, b.y, WR - 0.004)); sweep(A, [b, b - f * 0.04 + V((0, 0, 0.05)), t], 0.013, C['black'], 8); lathe(A, t, (0, 0, -1), [(0, 0.045), (0.006, 0.043), (0.010, 0.015)], C['black'], 14)

def wood_top(A, T, z, m, t=0.022):
    """a counter's top over the corners T, its edge a rounded list of dark wood"""
    for zz, d in ((z, 1), (z - t, -1)): A.poly([(x, y, zz) for x, y in T], m, (0, 0, d))
    c = (sum(p[0] for p in T) / len(T), sum(p[1] for p in T) / len(T))
    for a, b in zip(T, T[1:] + T[:1]): n = V((b[1] - a[1], a[0] - b[0], 0)); n = n if n.x * ((a[0] + b[0]) / 2 - c[0]) + n.y * ((a[1] + b[1]) / 2 - c[1]) > 0 else -n; A.poly([(a[0], a[1], z - t), (b[0], b[1], z - t), (b[0], b[1], z), (a[0], a[1], z)], C['edge'], n)
def field(A, c, e, n, w, h, m=None):
    """a raised oak field in a cupboard's door: its bevelled edge, its knob"""
    up = V((0, 0, 1)); R = lambda g, o: [V(c) + V(e) * a + up * b + V(n) * o for a, b in rr(0, 0, w - 2 * g, h - 2 * g, 0.006, 1)]; F.loft(A, [R(0.0, 0.0), R(0.0, 0.012), R(0.034, 0.012), R(0.042, 0.004), R(0.062, 0.010)], lambda i: C['panel'] if i != 2 else C['edge'], cap0=False, cap1=True, out=lambda mid, cc: V(n) + (mid - cc) * 0.2); lathe(A, V(c) + V(e) * (w / 2 - 0.022) + up * (h * 0.30) + V(n) * 0.012, n, [(0, 0.006), (0.010, 0.006), (0.014, 0.012), (0.022, 0.010), (0.024, 0.004)], C['brass'], 12)

@moved
def helm(A, G):
    """the oak console: the dash sloping up forward with the round gauges in their black plate, the levers on their box, the little ship's wheel before it, the green mats on
    the desk, the two screens on it and the one under the roof, the compass, the radios in the oak board (photograph 77)"""
    z0, zr_ = ZWH, WR; w, wd, pn = C['panel'], C['edge'], C['panel']; up = V((0, 0, 1))
    if Q < 2: return
    y0, y1 = CY; xa, za, xb, zb = DS; zd = z0 + zb; _, d, n = pan(0, 0); L_ = math.hypot(xb - xa, zb - za)
    A.poly([(CX0, y0, z0 + 0.09), (CX0, y1, z0 + 0.09), (CX0, y1, z0 + za), (CX0, y0, z0 + za)], pn, (-1, 0, 0)); A.poly([(CX0 + 0.05, y0, z0), (CX0 + 0.05, y1, z0), (CX0 + 0.05, y1, z0 + 0.09), (CX0 + 0.05, y0, z0 + 0.09)], C['dark'], (-1, 0, 0)); A.poly([(CX0, y0, z0 + 0.09), (CX0, y1, z0 + 0.09), (CX0 + 0.05, y1, z0 + 0.09), (CX0 + 0.05, y0, z0 + 0.09)], pn, (0, 0, -1))
    for yc, w_ in ((-0.735, 0.33), (-0.180, 0.33)): field(A, (CX0, yc, z0 + 0.41), (0, 1, 0), (-1, 0, 0), w_, 0.56)
    A.poly([(CX0, y1, z0 + 0.09), (CX0 + 0.05, y1, z0 + 0.09), (CX0 + 0.05, y1, z0), (8.52, y1, z0), (8.52, y1, zd), (xb, y1, zd), (xa, y1, z0 + za), (CX0, y1, z0 + za)], pn, (0, 1, 0)); A.poly([(CX0, y0, z0 + 0.09), (CX0 + 0.05, y0, z0 + 0.09), (CX0 + 0.05, y0, z0), (8.24, y0, z0), (8.24, y0, zd), (xb - 0.01, y0, zd), (xa, y0, z0 + za), (CX0, y0, z0 + za)], pn, (0, -1, 0))
    A.poly([(CX0 - 0.014, y0, z0 + za), (CX0 - 0.014, y1 + 0.008, z0 + za), (xa, y1 + 0.008, z0 + za), (xa, y0, z0 + za)], pn, up); A.poly([pan(y0, 0)[0], pan(y1 + 0.008, 0)[0], pan(y1 + 0.008, L_)[0], pan(y0, L_)[0]], pn, n)
    sweep(A, [(CX0 - 0.016, y0, z0 + za - 0.010), (CX0 - 0.016, y1 + 0.004, z0 + za - 0.010)], 0.014, wd, 8); sweep(A, [(CX0 - 0.012, y1 + 0.006, z0 + za - 0.008), (xa, y1 + 0.006, z0 + za - 0.006), (xb, y1 + 0.006, zd - 0.006), (8.50, y1 + 0.006, zd - 0.006)], 0.012, wd, 8)
    # the desk behind the dash into the front under the windows, and on round the corner to starboard along the side; the green mat on it
    Y = [-1.70, -1.40, -1.17, -0.92, -0.91, -0.60, -0.23, 0.0]; ya = lambda y: xb if y > -0.915 else interp([(-1.70, 7.10), (-1.40, 7.62), (-1.17, 7.86), (-0.92, 8.10)], y)
    for a, b in zip(Y, Y[1:]): A.poly([(ya(a), a, zd), (ya(b), b, zd), (fx(b, zb), b, zd), (fx(a, zb), a, zd)], pn, up)
    M_ = [(8.300, -0.84), (8.300, -0.10), (8.500, -0.10), (8.500, -0.72), (8.440, -0.84)]; F.loft(A, [[(x + (0.004 * k_ if x < 8.4 else -0.004 * k_), y + (0.004 * k_ if y < -0.5 else -0.004 * k_), zd + o) for x, y in M_] for o, k_ in ((0.0005, 0), (0.003, 0), (0.004, 1))], lambda i: C['mat'], cap0=False, cap1=True)
    A.poly([(ya(-0.92), y0 + 0.0005, zd - 0.05), (ya(-0.92), y0 + 0.0005, zd), (xb, y0 + 0.0005, zd), (lerp(xb, xa, 0.05 / (zb - za)), y0 + 0.0005, zd - 0.05)], wd, (0, 1, 0))
    for a, b in ((-1.70, -1.40), (-1.40, -1.17), (-1.17, -0.92)): nn = V((-(b - a), ya(b) - ya(a), 0)); A.poly([(ya(a), a, zd - 0.05), (ya(b), b, zd - 0.05), (ya(b), b, zd), (ya(a), a, zd)], wd, nn); A.poly([(ya(a) + 0.03, a, z0), (ya(b) + 0.03, b, z0), (ya(b) + 0.03, b, zd - 0.05), (ya(a) + 0.03, a, zd - 0.05)], pn, nn); A.poly([(ya(a), a, zd - 0.05), (ya(b), b, zd - 0.05), (fx(b, zb), b, zd - 0.05), (fx(a, zb), a, zd - 0.05)], pn, (0, 0, -1))
    # the desk goes on aft along the starboard side under the panes, with drawers in its end
    xs0, ys0, ys1 = 6.30, -1.70, -2.36; A.poly([(xs0, ys0, zd), (ya(-1.70), ys0, zd), (fx(-1.70, zb), ys0, zd), (fx(-2.33, zb), -2.33, zd), (7.60, ys1 - 0.02, zd), (xs0, ys1 - 0.06, zd)], pn, up); A.poly([(xs0, ys0, zd - 0.05), (ya(-1.70), ys0, zd - 0.05), (ya(-1.70), ys0, zd), (xs0, ys0, zd)], wd, (0, 1, 0)); A.poly([(xs0, ys0 - 0.03, z0), (ya(-1.70), ys0 - 0.03, z0), (ya(-1.70), ys0 - 0.03, zd - 0.05), (xs0, ys0 - 0.03, zd - 0.05)], pn, (0, 1, 0)); A.poly([(xs0, ys0, zd - 0.05), (ya(-1.70), ys0, zd - 0.05), (ya(-1.70), ys0 - 0.03, zd - 0.05), (xs0, ys0 - 0.03, zd - 0.05)], pn, (0, 0, -1))
    A.poly([(xs0, ys0 - 0.03, z0), (xs0, ys1 - 0.06, z0), (xs0, ys1 - 0.06, zd - 0.05), (xs0, ys0 - 0.03, zd - 0.05)], pn, (-1, 0, 0)); A.poly([(xs0, ys0, zd - 0.05), (xs0, ys1 - 0.06, zd - 0.05), (xs0, ys1 - 0.06, zd), (xs0, ys0, zd)], wd, (-1, 0, 0))
    for zc_ in (0.20, 0.45, 0.70): field(A, (6.72, ys0 - 0.03, z0 + zc_), (1, 0, 0), (0, 1, 0), 0.62, 0.22)
    F.loft(A, [[(x, y, zd + o) for x, y in rr(6.95, -2.02, 1.05 - g, 0.46 - g, 0.02, 2)] for o, g in ((0.0005, 0), (0.003, 0), (0.004, 0.008))], lambda i: C['mat'], cap0=False, cap1=True)
    obb(A, (7.25, -1.98, zd + 0.016), (0.052, 0, 0.004), (0, 0.17, 0), up * 0.009, C['black'], 0.004); [obb(A, (7.215 + 0.0235 * r_, -1.98, zd + 0.027 + 0.0018 * r_), (0.0095, 0, 0.0008), (0, 0.158, 0), up * 0.0022, C['switch'], 0.001) for r_ in range(4)]      # the keyboard
    # the counter inboard: lower, with cupboards under it, on past the middle to the companion down; the chart's green mat
    zc = z0 + 0.862; T = [(8.045, 0.012), (8.045, 1.06), (fx(1.06, 0.86) - 0.002, 1.06), (fx(0.012, 0.86) - 0.002, 0.012)]; wood_top(A, T, zc, pn); xf = 8.075
    A.poly([(xf, 0.012, z0), (xf, 1.06, z0), (xf, 1.06, z0 + 0.840), (xf, 0.012, z0 + 0.840)], pn, (-1, 0, 0)); field(A, (xf, 0.285, z0 + 0.42), (0, 1, 0), (-1, 0, 0), 0.47, 0.70); field(A, (xf, 0.790, z0 + 0.42), (0, -1, 0), (-1, 0, 0), 0.47, 0.70)
    A.poly([(xf, 1.06, z0), (fx(1.06, 0), 1.06, z0), (fx(1.06, 0.8), 1.06, zc - 0.02), (xf, 1.06, zc - 0.02)], pn, (0, 1, 0)); F.loft(A, [[(x, y, zc + o) for x, y in rr(8.255, 0.72, 0.33 - g, 0.56 - g, 0.02, 2)] for o, g in ((0.0005, 0), (0.003, 0), (0.004, 0.008))], lambda i: C['mat'], cap0=False, cap1=True)
    # the dash: a black plate of round gauges on each side of the wheel, the small ones and the lamps between
    def plate_(ua, ub, va, vb, m=C['black']): R_ = lambda g, o: [pan((ua + ub) / 2 + a, (va + vb) / 2 + b, o)[0] for a, b in rr(0, 0, ub - ua - 2 * g, vb - va - 2 * g, 0.010, 2)]; F.loft(A, [R_(0, 0.0), R_(0, 0.004), R_(0.002, 0.005)], lambda i: m, cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02); screws(A, [pan(u, v, 0.005)[0] for u in (ua + 0.012, ub - 0.012) for v in (va + 0.012, vb - 0.012)], n, 0.0035, 0.002)
    g_ = lambda u, v, o=0.005: pan(u, v, o)[0]
    plate_(-0.890, -0.500, 0.028, 0.292); plate_(-0.480, -0.250, 0.028, 0.292)
    gauge(A, g_(-0.800, 0.205), n, d, 0.062, C, 150, 9); gauge(A, g_(-0.620, 0.205), n, d, 0.062, C, 118, 9)                          # revolutions and pitch, right before him
    for i, u in enumerate((-0.840, -0.750, -0.660, -0.570)): gauge(A, g_(u, 0.088), n, d, 0.030, C, (110, 128, 74, 96)[i])
    for i, (u, v) in enumerate(((-0.428, 0.232), (-0.365, 0.232), (-0.302, 0.232))): gauge(A, g_(u, v), n, d, 0.022, C, (100, 60, 135)[i], 5)
    for i, u in enumerate((-0.440, -0.402, -0.364, -0.326, -0.288)): lathe(A, g_(u, 0.158), n, [(0, 0.012), (0.004, 0.012), (0.006, 0.009), (0.011, 0.007)], [C['chrome'], C['chrome'], C['lampG'] if i != 3 else C['lampR'], C['lampG'] if i != 3 else C['lampR']], 12)
    switches(A, lambda u: g_(u, 0.078), n, d, [-0.440, -0.402, -0.364, -0.326, -0.288], C, on=lambda i: i != 2)
    # the levers on their chromed box: speed red, pitch black, their grips across
    b0 = pan(-0.110, 0.135, 0.0)[0]; obb(A, b0 + n * 0.010, V((0, 0.090, 0)), d * 0.100, n * 0.011, wd, 0.004); cb = b0 + up * 0.056; F.loft(A, [[cb + V((a, b, c_)) for a, b in rr(0, 0, 0.130 - 2 * g, 0.120 - 2 * g, 0.012, 3)] for c_, g in ((-0.045, 0.0), (0.030, 0.0), (0.038, 0.006), (0.040, 0.012))], lambda i: C['chrome'], cap0=False, cap1=True); obb(A, cb + V((0, 0, 0.004)), (0.0663, 0, 0), (0, 0.0018, 0), (0, 0, 0.0365), C['dark'], 0.0005)
    for y, a, m in ((0.030, 1.75, C['black']), (-0.030, 1.25, C['red'])): p = cb + V((0.0, y, 0.030)); e2 = V((-math.cos(a), 0, math.sin(a))); obb(A, p + e2 * 0.075, e2 * 0.078, V((0, 0.0042, 0)), e2.cross(V((0, 1, 0))) * 0.0095, C['chrome'], 0.002); t = p + e2 * 0.150; lathe(A, t - V((0, 0.034, 0)), (0, 1, 0), [(0, 0.008), (0.004, 0.0145), (0.064, 0.0145), (0.068, 0.008)], m, 14)
    # on the desk behind the dash: the autopilot's head, the compass in its bowl with its card, the cords down through the desk
    zm = zd + 0.004; c, w_ = V((8.400, -0.250, zm + 0.052)), 0.082; f = (V((SKIP[0] - HO[0], SKIP[1] - HO[1], zd + 0.42)) - c).normalized(); s2 = up.cross(f).normalized(); u2 = f.cross(s2); obb(A, c, f * 0.022, s2 * w_, u2 * 0.044, C['black'], 0.006); lathe(A, V((c.x + 0.01, c.y, zm)), up, [(0, 0.034), (0.006, 0.032), (0.014, 0.010)], C['black'], 12)
    A.poly(face(c - s2 * (w_ * 0.28) + u2 * 0.014, f, u2, w_ * 0.42, 0.016, 0.0240), C['dial'], f); lathe(A, c + s2 * (w_ * 0.62) + u2 * 0.006 + f * 0.022, f, [(0, 0.021), (0.012, 0.019), (0.014, 0.014)], C['switch'], 18); [obb(A, c - s2 * (w_ * (0.62 - 0.26 * j)) - u2 * 0.022 + f * 0.0225, s2 * 0.008, u2 * 0.006, f * 0.0012, C['switch'], 0.0006) for j in range(4)]
    cb = V((8.420, -0.550, zm)); lathe(A, cb, up, [(0, 0.070), (0.008, 0.069), (0.012, 0.032)], C['wood'], 20); lathe(A, cb + up * 0.012, up, [(0, 0.030), (0.010, 0.050), (0.034, 0.056), (0.040, 0.056), (0.044, 0.050)], C['dark'], 20); lathe(A, cb + up * 0.056, up, [(0.0, 0.050), (0.012, 0.046), (0.024, 0.035), (0.031, 0.018), (0.033, 0.003)], C['screen'], 20)
    def on(a_, w_, lo, hi, m):
        o, t_ = V((math.cos(a_), math.sin(a_), 0)), V((-math.sin(a_), math.cos(a_), 0)); L = [(0.0466, 0.0130), (0.0356, 0.0249), (0.0186, 0.0322)]; pt = lambda k: (lerp(L[0][0], L[1][0], k), lerp(L[0][1], L[1][1], k)) if k <= 1 else (lerp(L[1][0], L[2][0], k - 1), lerp(L[1][1], L[2][1], k - 1))
        for k0, k1 in ((lo, min(hi, 1.0)),) + (((1.0, hi),) if hi > 1 else ()): (r0, z0_), (r1, z1_) = pt(k0), pt(k1); A.poly([cb + up * (0.0566 + z) + o * r + t_ * (e * w_) for r, z, e in ((r0, z0_, -1), (r0, z0_, 1), (r1, z1_, 1), (r1, z1_, -1))], m, (o + up).normalized())
    for i in range(24): on(2 * math.pi * i / 24 + 0.21, 0.0024 if i % 6 == 0 else 0.0012, 0.28, 1.55 if i % 6 == 0 else 0.86 if i % 2 == 0 else 0.62, C['board'])
    on(math.pi, 0.0012, 0.0, 0.24, C['red'])
    sweep(A, bend([(8.430, -0.28, zm + 0.050), (8.480, -0.30, zm + 0.040), (8.486, -0.32, zm + 0.004), (8.480, -0.40, zm + 0.004), (8.505, -0.41, zm - 0.01)], 0.018, 3), 0.0038, C['black'], 6)
    screen(A, 0, C['screen']); screen(A, 1, C['screen']); screen(A, 2, C['screen'])
    sweep(A, bend([(8.36, 0.12, zc + 0.12), (8.47, 0.10, zc + 0.10), (8.48, 0.08, zc + 0.006), (8.48, 0.02, zc + 0.006)], 0.03, 4), 0.005, C['black'], 6); sweep(A, bend([(8.28, -1.03, zd + 0.10), (8.34, -1.02, zd + 0.06), (8.35, -0.98, zd + 0.006), (8.42, -0.90, zd + 0.006)], 0.02, 4), 0.004, C['black'], 6)
    # the board under the roof: oak with a dark list, the radio, two older ones and a speaker let into it, the microphone on its curly cord, the red night lamp
    ya_, yb_ = -1.10, 1.45; zb0 = zr_ - 0.165; A.poly([(XB, ya_, zb0), (XB, yb_, zb0), (XB, yb_, zr_ - 0.003), (XB, ya_, zr_ - 0.003)], pn, (-1, 0, 0)); A.poly([(XB, ya_, zb0), (XB, yb_, zb0), (XB + 0.17, yb_ - 0.14, zb0), (XB + 0.17, ya_ + 0.14, zb0)], pn, (0, 0, -1)); [A.poly([(XB, y, zb0), (XB + 0.17, y + k * 0.14, zb0), (XB + 0.17, y + k * 0.14, zr_ - 0.003), (XB, y, zr_ - 0.003)], pn, (0, -k, 0)) for y, k in ((ya_, 1), (yb_, -1))]
    A.poly([(XB + 0.17, ya_ + 0.14, zb0), (XB + 0.17, yb_ - 0.14, zb0), (XB + 0.17, yb_ - 0.14, zr_ - 0.003), (XB + 0.17, ya_ + 0.14, zr_ - 0.003)], pn, (1, 0, 0)); sweep(A, [(XB - 0.002, ya_, zb0 + 0.002), (XB - 0.002, yb_, zb0 + 0.002)], 0.010, wd, 8); sweep(A, [(XB - 0.002, ya_, zr_ - 0.010), (XB - 0.002, yb_, zr_ - 0.010)], 0.009, wd, 8)
    vc, vf = vhf_c(); vhf_set(A, vc, vf, vhf_up(), C, 0.088, 0.034, 0.062, hang=None, mic=1); q_ = vc + vf * 0.0632; A.poly([q for q in face(vc, vf, vhf_up(), 0.043, 0.020, 0.0632)], C['screen'], vf)
    for y, w_, k in ((0.62, 0.105, 0), (0.92, 0.090, 1)):
        c = V((XB - 0.006, y, zr_ - 0.084)); f, sd = V((-1, 0, 0)), V((0, 1, 0)); obb(A, c, (0.010, 0, 0), (0, w_, 0), (0, 0, 0.036), C['black'], 0.004); A.poly(face(c - sd * (w_ * 0.18) + up * 0.008, f, up, w_ * 0.44, 0.012, 0.0118), C['dial'], f); [lathe(A, c + sd * (w_ * a) + f * 0.010 - up * 0.004, f, [(0, 0.011), (0.012, 0.010)], C['switch'], 12) for a in (0.62, 0.84)]; [obb(A, c + sd * (w_ * lerp(-0.80, 0.30, j / 5)) - up * 0.022 + f * 0.0105, sd * 0.0055, up * 0.0035, f * 0.0012, C['switch'], 0.0005) for j in range(6)]
    c = V((XB - 0.002, 1.24, zr_ - 0.084)); lathe(A, c, (-1, 0, 0), [(0, 0.055), (0.006, 0.054), (0.008, 0.046), (0.004, 0.0004)], [C['black'], C['black'], C['cabin']], 22); [lathe(A, c + V((-0.0045, 0, 0)), (-1, 0, 0), [(0, r_), (0.0016, r_ - 0.0015), (0, r_ - 0.004)], C['switch'], 20, caps=False) for r_ in (0.042, 0.032, 0.022, 0.012)]
    c = V((XB - 0.003, -0.830, zr_ - 0.084)); obb(A, c, (0.004, 0, 0), (0, 0.170, 0), (0, 0, 0.050), C['dark'], 0.003); switches(A, lambda u: V((XB - 0.0072, u, zr_ - 0.092)), (-1, 0, 0), up, [lerp(-0.965, -0.695, i / 7) for i in range(8)], C, on=lambda i: i not in (2, 5))
    # the wheel on its shaft into the console, the bow thruster's lever, the notice, the mug
    wc = wheel_c(); ax = V((-1.0, 0, 0.30)).normalized(); spoke_wheel(A, wc, ax, WHEEL_R, C, 8, 0.0); sweep(A, [wc - ax * 0.02, V((CX0 + 0.03, wc.y, wc.z - 0.060))], 0.022, C['brass'], 12); lathe(A, (CX0 - 0.002, wc.y, wc.z - 0.051), (-1, 0, 0.3), [(0, 0.066), (0.010, 0.062), (0.018, 0.036)], wd, 18)
    q = V((CX0 - 0.015, -0.180, z0 + 0.735)); obb(A, q, (0.010, 0, 0), (0, 0.085, 0), (0, 0, 0.045), C['dark'], 0.006); lathe(A, q + V((-0.010, -0.045, 0.0)), (-1, 0, 0), [(0, 0.013), (0.008, 0.012), (0.010, 0.004)], C['red'], 12); lathe(A, q + V((-0.010, 0.035, 0.0)), (-1, 0, 0), [(0, 0.018), (0.006, 0.017), (0.008, 0.006), (0.040, 0.005), (0.044, 0.010), (0.054, 0.008)], C['black'], 12)
    g = V((8.400, 0.88, zc + 0.004)); lathe(A, g, up, [(0, 0.036), (0.004, 0.039), (0.088, 0.040), (0.090, 0.037), (0.012, 0.034), (0.011, 0.001)], C['board'], 18); F.atorus(A, g + V((-0.030, 0.030, 0.046)), (0.7, 0.7, 0), 0.022, 0.005, lambda a: C['board'], seg=14, rseg=6)

def chair(A, x, y, z, f, m, nc=3):
    """the skipper's leather chair: the foot plate, the post, the seat with its rolled edge, the high back with its head rest, two arms"""
    up = V((0, 0, 1)); f = V((f[0], f[1], 0)).normalized(); sd = V((-f.y, f.x, 0)); o = V((x, y, z)); s, bl = C['steel'], C['black']; at = lambda a, b, c: o + f * a + sd * b + up * c
    obb(A, at(0, 0, 0.008), f * 0.22, sd * 0.20, up * 0.008, bl, 0.003); lathe(A, at(0, 0, 0.016), up, [(0, 0.10), (0.03, 0.080), (0.05, 0.050), (0.30, 0.048), (0.31, 0.036), (0.52, 0.036)], bl, 14)
    R = lambda cx, l, w, h, r=0.09: [at(cx + a, b, h) for a, b in rr(0, 0, l, w, r, nc)]; F.loft(A, [R(0.0, 0.42, 0.44, 0.560), R(0.0, 0.50, 0.52, 0.600), R(0.0, 0.49, 0.51, 0.665), R(0.0, 0.42, 0.44, 0.690), R(0.0, 0.20, 0.22, 0.6915)], lambda i: m, cap0=True, cap1=True, out=lambda mid, cc: up if mid.z > z + 0.666 else mid - cc)
    tl = 0.20; e = (up - f * tl).normalized(); n = f * 1.0 + up * tl; b0 = at(-0.255, 0, 0.66); K = lambda w, h, c, d, r=0.09: [b0 + sd * a + e * (c + b) + n * d for a, b in rr(0, 0, w, h, r, nc)]
    for w, h, c, r in ((0.50, 0.52, 0.27, 0.12), (0.32, 0.17, 0.612, 0.07)): F.loft(A, [K(w * 0.80, h * 0.86, c, -0.055, r), K(w, h, c, -0.020, r), K(w * 0.97, h * 0.98, c, 0.035, r), K(w * 0.78, h * 0.84, c, 0.050, r), K(w * 0.40, h * 0.46, c, 0.040, r * 0.5)], lambda i: m, cap0=True, cap1=True, out=lambda mid, cc: n if (mid - b0).dot(n) > 0.036 else mid - cc)
    for k in (1, -1): sweep(A, bend([at(-0.235, k * 0.285, 0.66), at(-0.250, k * 0.295, 0.885), at(0.10, k * 0.295, 0.875)], 0.05, 4), 0.012, bl, 8); a = at(-0.03, k * 0.295, 0.895); F.loft(A, [[a + f * (t * 0.17) + sd * b + up * c for b, c in rr(0, 0, 0.060 * q, 0.036 * q, 0.014 * q, 2)] for t, q in ((-1.0, 0.6), (-0.94, 1.0), (0.94, 1.0), (1.0, 0.6))], lambda i: m, cap0=True, cap1=True)

PCH = (9.62, 10.42, 1.15, 1.95)                                 # the companion down to the cabins, aft to port in the wheelhouse: x and y from, to
def room(A, G):
    """the room itself: the sole with its mats, the skipper's chair, the bench and its table to port, the chart desk forward to port with the second chair, the rail round the
    companion down, the breakers and the coat on the after wall, the lamps overhead"""
    if not Q: return
    z0, zr_ = ZWH, WR; w, wd, pn = C['panel'], C['edge'], C['panel']; h = house(); I = h.inner(); up = V((0, 0, 1)); xa, xb, ya, yb = PCH; yw = hy(10.0) - 0.062
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap)
        A.poly([(x, math.copysign(min(abs(y), y_at(x, z0) - 0.08), y), z0) for x, y in I], C['sole'], up)
        for x0, x1, y0, y1, za, zb, m in ((CX0 + HO[0], 12.42, CY[0] + HO[1], CY[1] + HO[1], 0.002, 0.92, pn), (12.03, 12.40, -0.49, 0.56, 0.002, 0.86, pn), (10.28, 11.9, -2.58, -2.20, 0.002, 0.94, pn), (SEAT[0] - 0.06, SEAT[0] + 0.06, SEAT[1] - 0.06, SEAT[1] + 0.06, 0.002, 0.56, C['steel']), (SEAT[0] - 0.24, SEAT[0] + 0.24, SEAT[1] - 0.25, SEAT[1] + 0.25, 0.56, 0.68, C['cush']), (SEAT[0] - 0.33, SEAT[0] - 0.24, SEAT[1] - 0.25, SEAT[1] + 0.25, 0.66, 1.35, C['cush']),
                                          (xa - 0.02, xb + 0.02, ya - 0.02, yb + 0.02, 0.002, 0.86, pn), (9.36, 10.72, yw - 0.62, yw - 0.22, 0.002, 0.45, C['cush']), (9.32, 9.60, -0.92, 0.95, 0.002, 1.05, pn)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m, 0)
        return
    # the sole with the hole for the companion, its lists; the walls under the panes in upright oak boards are windows()'s own inside
    X = [I[0][0]] ; poly = [(x + (0.02 if x > 11 else 0.0), y) for x, y in I]; ys_ = lambda x: min(hy(min(max(x, WX0), WXS)), y_at(x, z0) - 0.03) - 0.05
    A.poly([(9.30, -ys_(9.3), z0), (xa, -ys_(xa), z0), (xa, ys_(xa), z0), (9.30, ys_(9.3), z0)], C['sole'], up); A.poly([(xb, -ys_(xb), z0), (11.30, -ys_(11.3), z0), (11.98, -ys_(11.98), z0), (12.50, -1.26, z0), (12.50, 1.26, z0), (11.98, ys_(11.98), z0), (11.30, ys_(11.3), z0), (xb, ys_(xb), z0)], C['sole'], up)
    A.poly([(xa, -ys_(xa), z0), (xb, -ys_(xb), z0), (xb, ya, z0), (xa, ya, z0)], C['sole'], up); A.poly([(xa, yb, z0), (xb, yb, z0), (xb, ys_(xb), z0), (xa, ys_(xa), z0)], C['sole'], up)
    for y0, y1 in ((-ys_(9.3), ADOOR[0] - 0.02), (ADOOR[1] + 0.02, ys_(9.3))): A.poly([(9.314, y0, z0), (9.314, y1, z0), (9.314, y1, z0 + 0.18), (9.314, y0, z0 + 0.18)], pn, (1, 0, 0))
    # her bulwark inside the room is lined with the same boards, with a sill of oak over its cap
    for sg in (1, -1):
        L_ = [(inn(x, cap(x) - z0 + 0.002, 0.114), inn(x, -0.014, 0.112), inn(x, -0.014, 0.050)) for x in (9.31, 9.9, 10.4, 10.9, 11.3, 11.86)]
        for a, b in zip(L_, L_[1:]):
            q = lambda p: (p.x, sg * p.y, p.z); A.poly([q(a[0]), q(b[0]), q(b[1]), q(a[1])], pn, (0, -sg, 0)); A.poly([q(a[1]), q(b[1]), q(b[2]), q(a[2])], wd, up)
    # the companion: its shaft of oak, four treads, the coaming and the rail round three sides, open forward
    zd = z0 - 0.95
    for q, n in ((((xa, ya), (xb, ya)), (0, 1, 0)), (((xb, yb), (xa, yb)), (0, -1, 0)), (((xa, ya), (xa, yb)), (1, 0, 0)), (((xb, ya), (xb, yb)), (-1, 0, 0))): A.poly([(q[0][0], q[0][1], zd), (q[1][0], q[1][1], zd), (q[1][0], q[1][1], z0), (q[0][0], q[0][1], z0)], pn, n)
    A.poly([(xa, ya, zd), (xb, ya, zd), (xb, yb, zd), (xa, yb, zd)], C['cabin'], up)
    for k in range(4): x = xb - 0.12 - 0.17 * k; z = z0 - 0.20 * (k + 1); rbox(A, x - 0.13, x + 0.11, ya + 0.02, yb - 0.02, z - 0.03, z, w, 0.005); obb(A, (x - 0.125, (ya + yb) / 2, z - 0.012), (0.008, 0, 0), (0, (yb - ya) / 2 - 0.02, 0), up * 0.014, C['brass'], 0.002)
    P = [V((xb + 0.02, ya - 0.02, z0)), V((xa - 0.02, ya - 0.02, z0)), V((xa - 0.02, yb + 0.02, z0)), V((xb + 0.02, yb + 0.02, z0))]
    for q_, (a, b) in enumerate(zip(P, P[1:])): e = (b - a); obb(A, (a + b) / 2 + up * 0.03, e / 2 + e.normalized() * (0.018 if q_ % 2 else -0.018), up.cross(e).normalized() * 0.018, up * 0.03, wd, 0.004); [sweep(A, [a + e * t + up * 0.05, a + e * t + up * 0.84], 0.011, wd, 8) for t in [k / 6 for k in range(1, 6)]]
    for p in P: lathe(A, p, up, [(0, 0.030), (0.10, 0.030), (0.12, 0.022), (0.74, 0.022), (0.78, 0.030), (0.88, 0.030), (0.90, 0.036), (0.93, 0.030), (0.945, 0.012)], wd, 10)
    sweep(A, [p + up * 0.86 for p in P], 0.022, wd, 8)
    chair(A, SEAT[0], SEAT[1], z0, (1, 0), C['cush']); chair(A, 11.36, 1.62, z0, (1, 0.25), C['cush'], 2)
    for cx, cy, l, b in ((11.43, -1.05, 0.60, 0.95),): F.loft(A, [[(x, y, z0 + dz) for x, y in rr(cx, cy, l - g, b - g, 0.04, 2)] for dz, g in ((0.001, 0.0), (0.008, 0.008))], lambda i: C['rubber'], cap0=False, cap1=True)
    # to port the bench along the side with its black cushions, the back under the panes, the table before it on its post
    x0, x1 = 9.34, 10.72; yi = yw - 0.56; yo = lambda x, dz=0.0: min(yw - 0.03, y_at(x, z0 + dz) - 0.075); F.loft(A, [[(x0, yi, z0 + dz), (x1, yi, z0 + dz)] + [(x, yo(x, dz), z0 + dz) for x in (x1, 10.2, 9.8, x0)] for dz in (0.002, 0.34)], lambda i: pn, cap0=False, cap1=True)      # (its back follows her side, which draws in downwards and forward)
    for k in range(3):
        a, b = lerp(x0, x1, k / 3), lerp(x0, x1, (k + 1) / 3); F.loft(A, [[(x, min(y, yo(x, 0.34 + dz) + 0.02), z0 + 0.34 + dz) for x, y in rrect((a + b) / 2, (yi + yw) / 2 - 0.01, b - a - 0.012 - g, yw - yi - 0.05 - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.080, 0.0), (0.100, 0.030), (0.106, 0.10))], lambda i: C['cush'], cap0=False, cap1=True)
        F.loft(A, [[(x, min(yw - 0.004, y_at(x, z) - 0.030) - 1.4 * dz, z) for x, z in rr((a + b) / 2, z0 + 0.645, b - a - 0.012 - g, 0.36 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.060, 0.0), (0.078, 0.030), (0.084, 0.10))], lambda i: C['cush'], cap0=False, cap1=True)
    # forward to port the chart desk under the panes: the top with its fiddle, the green mat, the chart and the rulers; drawers under it
    T = [(11.62, 2.06), (12.02, 1.10), (12.44, 1.10), (12.44, 1.27), (11.90, 2.70), (11.62, 2.78)]; zt = z0 + 0.88; wood_top(A, T, zt, pn); D_ = [(11.66, 2.05), (12.05, 1.12)]; dn = V((D_[1][1] - D_[0][1], -(D_[1][0] - D_[0][0]), 0)).normalized(); A.poly([(D_[0][0], D_[0][1], z0), (D_[1][0], D_[1][1], z0), (D_[1][0], D_[1][1], zt - 0.02), (D_[0][0], D_[0][1], zt - 0.02)], pn, dn)
    m_ = V(((D_[0][0] + D_[1][0]) / 2, (D_[0][1] + D_[1][1]) / 2, z0)); ed = V((D_[1][0] - D_[0][0], D_[1][1] - D_[0][1], 0)).normalized(); [field(A, m_ + ed * a + up * 0.43, ed, dn, 0.42, 0.72) for a in (-0.235, 0.235)]; A.poly([(11.66, 2.05, z0), (11.66, 2.74, z0), (11.66, 2.74, zt - 0.02), (11.66, 2.05, zt - 0.02)], pn, (-1, 0, 0)); A.poly([(12.05, 1.12, z0), (12.44, 1.12, z0), (12.44, 1.12, zt - 0.02), (12.05, 1.12, zt - 0.02)], pn, (0, -1, 0))
    A.poly([(11.68, 2.12, zt + 0.0015), (12.06, 1.20, zt + 0.0015), (12.34, 1.20, zt + 0.0015), (11.86, 2.60, zt + 0.0015), (11.68, 2.66, zt + 0.0015)], C['mat'], up); c = V((11.95, 1.90, zt + 0.004)); obb(A, c, ed * 0.26, dn * 0.165, up * 0.0015, C['chart'], 0.0005); A.poly([c + ed * a - dn * b + up * 0.0022 for a, b in ((-0.18, -0.12), (0.04, -0.13), (0.10, -0.03), (0.22, 0.02), (0.20, 0.12), (0.06, 0.08), (-0.05, 0.03))], C['land'], up); obb(A, c + ed * 0.02 + dn * 0.05 + up * 0.0045, (ed + dn * 0.3) * 0.13, (dn - ed * 0.3) * 0.017, up * 0.0025, C['screen'], 0.001)
    # on the after wall: the oak cupboard with the breakers over it by the door, the grey alarm box, an extinguisher, oilskins on their hooks
    xi = WX0 + 0.057; rbox(A, xi, xi + 0.30, -0.92, 0.95, z0 + 0.002, z0 + 0.86, pn, 0.006); wood_top(A, [(xi, -0.94), (xi + 0.32, -0.94), (xi + 0.32, 0.97), (xi, 0.97)], z0 + 0.885, pn); [field(A, (xi + 0.300, lerp(-0.92, 0.95, (k + 0.5) / 4), z0 + 0.44), (0, 1, 0), (1, 0, 0), 0.44, 0.74) for k in range(4)]
    rbox(A, xi, xi + 0.09, -0.86, -0.22, 7.28, 7.92, C['wood'], 0.006); obb(A, (xi + 0.0925, -0.54, 7.60), (0.003, 0, 0), (0, 0.285, 0), (0, 0, 0.285), C['dark'], 0.002); [switches(A, lambda u, r=r: V((xi + 0.0955, u, 7.770 - 0.165 * r)), (1, 0, 0), up=(0, 0, 1), us=[lerp(-0.76, -0.32, i / 7) for i in range(8)], C=C, on=lambda i, r=r: (i * 5 + r) % 4 != 1) for r in range(3)]
    rbox(A, xi, xi + 0.08, 0.64, 0.94, 7.42, 7.72, C['board'], 0.008); obb(A, (xi + 0.081, 0.79, 7.62), (0.002, 0, 0), (0, 0.075, 0), (0, 0, 0.045), C['cush'], 0.001); [lathe(A, (xi + 0.083, 0.745 + 0.03 * j, 7.52), (1, 0, 0), [(0, 0.006), (0.004, 0.005)], C['lampG'] if j != 1 else C['lampR'], 10) for j in range(4)]
    c = V((xi + 0.075, -2.02, z0 + 0.42)); lathe(A, c, up, [(0, 0.052), (0.01, 0.060), (0.36, 0.060), (0.41, 0.040), (0.425, 0.018), (0.450, 0.018)], C['red'], 18); obb(A, c + up * 0.462, (0.045, 0.012, 0), (-0.004, 0.012, 0), (0, 0, 0.012), C['black'], 0.003); sweep(A, bend([c + V((0.03, 0, 0.455)), c + V((0.090, 0.01, 0.43)), c + V((0.080, 0.02, 0.20))], 0.04, 4), 0.008, C['black'], 7); F.loft(A, [[c + V((a, b, z)) for a, b in circle(0.0625, 18)] for z in (0.18, 0.21)], lambda i: C['steel'], cap0=False, cap1=False)
    # the lamps along the roof, the hand rail under it amidships, the dark lists over the joints and round the ceiling's edge
    for yy in (-1.95, 1.95): c = V((10.45, yy, zr_ - 0.028)); obb(A, c, (0.45, 0, 0), (0, 0.045, 0), (0, 0, 0.024), C['board'], 0.006); obb(A, c - up * 0.026, (0.43, 0, 0), (0, 0.030, 0), (0, 0, 0.008), C['lens'], 0.003)
    sweep(A, bend([(9.75, -0.18, zr_), (9.75, -0.18, zr_ - 0.075), (11.65, -0.18, zr_ - 0.075), (11.65, -0.18, zr_)], 0.05, 5), 0.0140, C['brass'], 10); lathe(A, (11.10, -1.05, zr_ - 0.002), (0, 0, -1), [(0, 0.075), (0.014, 0.075), (0.024, 0.062), (0.030, 0.030), (0.031, 0.004)], [C['steel'], C['lens'], C['lens'], C['lens']], 20)
    K_ = [h.P(i, 0.0, zr_ - 0.014, 0.066) for i in range(h.n)]; sweep(A, [(K_[0] + K_[1]) / 2] + K_[1:] + [K_[0], (K_[0] + K_[1]) / 2], 0.018, wd, 6); [sweep(A, [(x, -hy(x) + 0.09, zr_ - 0.004), (x, hy(x) - 0.09, zr_ - 0.004)], 0.012, wd, 6) for x in (9.95, 10.65, 11.35)]
    # the list along the foot of the panes, and the brown frame round each of them inside (photograph 77)
    for i in range(9):
        for q in bays()[i]:
            if q[0] != 'win': continue
            a, b = q[1], q[2]; R = lambda g, d: [h.P(i, u, z, h.t + d) for u, z in rr((a + b) / 2, (q[3] + q[4]) / 2, b - a + 2 * g, q[4] - q[3] + 2 * g, 0.085 + g, 4)]; nn = -h.nrm(i); mc = h.P(i, (a + b) / 2, (q[3] + q[4]) / 2, h.t); ring_strip(A, [R(0.012, 0.003), R(0.020, 0.018), R(0.054, 0.012)], wd, lambda mid: nn); ring_strip(A, [R(0.054, 0.012), R(0.058, 0.0)], wd, lambda mid: mid - mc)


# ---------- the working deck, the shelter deck and the foredeck ----------
HXX = 7.30                             # the hauler, on the sill at the opening's forward end
HFOOT = 0.20                           # its post's foot this far inside the wall
IDOOR = (6.10, 6.80)                   # the door from the working deck in to the cabins, in the inboard wall: x from, to
TABLE = (4.78, 5.78, -1.52, -0.96)     # her own gutting table along the inboard wall
HOLD = (5.30, 6.10, -2.80, -2.20)      # the hold's hatch under the opening
GARN = (2.25, -0.45); STAMP = (4.06, 0.86)      # the net tub's place and the line tubs'
CRANE = (3.2, 1.65); REST = (1.15, 1.65); CARGO = [(x, y) for x in (5.2, 6.5, 7.8) for y in (1.7, 0.6)]
RAIL_H = 1.00; POSTS = (0.62, 1.75, 3.05, 4.35, 5.65, 7.00, 8.10, 9.10)       # the tube rail over the shelter deck's bulwark: its height over the deck, its posts
LIDH = (4.15, 5.40, -1.90, -0.80)      # the big lid over the hatch down to the working deck
SLUICE = (2.40, 3.25, -1.62, -0.80)    # the aluminium hopper
PLATE = (5.90, 6.55, -0.98, -0.28)     # the bolted plate over the engine
BOX = (8.42, 8.98, -0.66, 0.16)        # the silencer in its box
EXH = (8.900, 2.05)                    # the exhaust up along the wheelhouse's after wall
WINX = 13.18                           # the anchor winch
def dkp(x, y, o=0.0): return V((x, y, sdeck(x, y) + o))
def side_in(x, z, d=0.0): return V((x, -(yin(x, z) - d), z))                              # the working deck's side wall to starboard, d in from it
def tbar(A, a, b, d, m, dep=0.075, fl=0.050):
    """a T-bar on a plate from a to b, standing out along d"""
    a, b, d = V(a), V(b), V(d).normalized(); c, h = (a + b) / 2, (b - a) / 2; s = h.cross(d).normalized(); obox(A, c + d * (dep / 2 - 0.002), h, d * (dep / 2 + 0.002), s * 0.004, m, ('-y',)); obox(A, c + d * (dep + 0.003), h, d * 0.004, s * (fl / 2), m)
def bollards(A, p, t, h=0.150, r=0.028, gap=0.105, m=None):
    """a pair of mooring bollards on their plate at p, along t, a pin through each"""
    p, t = V(p), V(t).normalized(); up = V((0, 0, 1)); m = m or C['steel']; w = V((-t.y, t.x, 0))
    if Q < 2: Q and [sweep(A, [p + t * (gap * q), p + t * (gap * q) + up * h], r, m, 4) for q in (-1, 1)]; return
    obb(A, p + up * 0.005, t * (gap + r + 0.040), w * (r + 0.030), up * 0.007, m, 0.003); bolts(A, [p + t * (a * (gap + r + 0.022)) + w * (b * (r + 0.012)) + up * 0.011 for a in (-1, 1) for b in (-1, 1)], up, 'galv', 0.009)
    for q in (-1, 1): c = p + t * (gap * q); lathe(A, c + up * 0.009, up, [(0, r + 0.010), (0.008, r), (h - 0.022, r), (h - 0.016, r + 0.010), (h - 0.004, r + 0.009)], m, 18)
    lathe(A, p - t * (gap + r + 0.055) + up * (h * 0.62), t, [(0, 0.012), (2 * (gap + r + 0.055), 0.012)], m, 10)
def link_chain(A, a, b, sag, m, pitch=0.060, r=0.0045):
    """a chain: its links in turn flat and on edge along its line"""
    a, b = V(a), V(b); P = [a.lerp(b, k / 40) - V((0, 0, sag * 4 * (k / 40) * (1 - k / 40))) for k in range(41)]; _, at, l = stretch(P, 0, 0.1); n = max(2, round(l / pitch)); e = V((0, 1, 0))
    for k in range(n):
        c = at(l * (k + 0.5) / n); t = (at(l * (k + 0.9) / n) - at(l * (k + 0.1) / n)).normalized(); u = (e - t * e.dot(t)).normalized(); v = t.cross(u); w_ = u if k % 2 else v; L_ = pitch * 0.62; q = pitch * 0.26
        sweep(A, [c + t * L_ * 0.55 + w_ * q, c + t * L_, c + t * L_ * 0.55 - w_ * q, c - t * L_ * 0.55 - w_ * q, c - t * L_, c - t * L_ * 0.55 + w_ * q], r, m, 4, closed=True)
def rope_coil(A, x, y, R, r, n, m, f=None):
    """a rope laid down in a flat coil on the deck, a little untidy"""
    f = f or sdeck; P = []
    for k in range(int(n * 13) + 1): a = 2 * math.pi * k / 13; g = R - 0.7 * r * (k // 13 % 4) + 0.045 * R * math.sin(k * 1.3) + 0.03 * R * math.sin(a * 2.3); q = (x + g * math.cos(a), y + 0.86 * g * math.sin(a)); P.append(V((q[0], q[1], f(*q) + r + 1.55 * r * (k / 13))))
    sweep(A, P, r, m, 5)
def hank(A, p, n, along, r, turns, R, m):
    """a rope or a hose hung in a hank over a hook at p on a wall that faces n"""
    p, n, u = V(p), V(n).normalized(), V(along).normalized(); up = V((0, 0, 1)); s = C['steel']; obb(A, p + n * 0.004, u * 0.022, n * 0.005, up * 0.040, s, 0.002); sweep(A, bend([p - up * 0.010, p + n * 0.095 - up * 0.014, p + n * 0.105 + up * 0.045], 0.02, 3), 0.0085, s, 7)
    for k in range(turns):
        o = 0.022 + r + (0.062 * k / max(1, turns - 1)); g = 1 + 0.10 * math.sin(k * 2.1); sweep(A, [p + n * (o + 0.5 * r * math.sin(a * 2 + k)) + u * (R * 0.66 * g * math.sin(a) * (1 - 0.35 * math.cos(a))) - up * (R * g - R * g * math.cos(a) + r * 0.2) for a in [2 * math.pi * i / 14 for i in range(14)]], r, m, 5, closed=True)

def corr(A, a, b, z0, z1, n, m, k=11, d=0.028):
    """a bin's wall of corrugated aluminium between a and b, facing n"""
    a, b, n = V(a), V(b), V(n); up = V((0, 0, 1)); p = (z1 - z0) / k; W = []
    for i in range(k): W += [(z0 + p * i, 0.0), (z0 + p * (i + 0.36), 0.0), (z0 + p * (i + 0.50), d), (z0 + p * (i + 0.86), d)]
    W.append((z1, 0.0)); L_ = [[A.v(V((q.x, q.y, z)) + n * o) for q in (a, b)] for z, o in W]
    for i, (r0, r1) in enumerate(zip(L_, L_[1:])): dz, do = W[i + 1][0] - W[i][0], W[i + 1][1] - W[i][1]; A.f([r0[0], r0[1], r1[1], r1[0]], m, n * dz - up * do)

def workdeck(A, G):
    """what is fast in the closed working deck to starboard, seen through the two openings and by those who work there: beams and frames, the corrugated bin wall, pipes and hoses under the ceiling, the valves
    at the hauler, the door in to the cabins, the ladder up, the table, the hold's lid, the rolled curtains over the openings"""
    if Q == 0: return
    hi = Q == 2; up = V((0, 0, 1)); s, al, w, d_ = C['steel'], C['alu'], C['white'], C['dark']; sb = V((0, -1, 0)); fw = V((1, 0, 0)); x0, x1, y0, y1 = HOLD; tx0, tx1, ty0, ty1 = TABLE; zt = ZMD + 0.90; lx0, lx1, ly0, ly1 = LADDER; ztop = sdeck(7.5, -1.2)
    if not hi:
        abox(A, x0, x1, y0, y1, ZMD - 0.01, ZMD + 0.13, al); abox(A, tx0, tx1, ty0, ty1, zt - 0.05, zt, s); [abox(A, x - 0.03, x + 0.03, y - 0.03, y + 0.03, ZMD, zt - 0.05, s) for x in (tx0 + 0.06, tx1 - 0.06) for y in (ty0 + 0.06,)]
        A.poly([V((x, YB - 0.012, z)) for x, z in ((IDOOR[0], ZMD + 0.1), (IDOOR[1], ZMD + 0.1), (IDOOR[1], ZMD + 1.95), (IDOOR[0], ZMD + 1.95))], C['alu'], sb)
        for k in range(1, 8): xk = lerp(lx0 + 0.08, lx1 - 0.02, k / 8); zk = lerp(ZMD, ztop, k / 8); abox(A, xk - 0.07, xk + 0.07, ly0 + 0.03, ly1 - 0.03, zk - 0.03, zk, al)
        hr = [(HXX - 0.36, SILL + 0.05), (HXX + 0.36, SILL + 0.05)]; sweep(A, [side_in(x, z, -0.03) for x, z in hr], 0.055, s, 6); return
    # beams under the ceiling, frames up the side between the openings and under their sills, clear of the freeing slots
    for x in [0.72 + 0.52 * k for k in range(14)]:
        yo = YB if x > XS0 else YA; xx = x + (0.12 if abs(x - XS0) < 0.08 else 0); tbar(A, (xx, -yin(xx, CEIL) + 0.02, CEIL), (xx, WELL[2] - 0.045 if WELL[0] < xx < WELL[1] else yo, CEIL), -up, C['ceil'], 0.070, 0.055)
    tbar(A, (6.99, WELL[2] - 0.045, CEIL), (XS1, WELL[2] - 0.045, CEIL), -up, C['ceil'], 0.070, 0.055)                                                        # (the hatch over the ladder: its beam cut and headed)
    for x, z1 in [(1.18, CEIL), (1.72, CEIL)] + [(q, SILL - 0.05) for q in (2.64, 3.20, 3.86, 4.86, 5.32, 5.80, 6.26, 6.76, 7.24)] + [(4.28, CEIL), (4.52, CEIL)]:
        Z_ = [ZMD, SILL - 0.05] + ([HEAD, CEIL] if z1 > SILL else [])
        for a, b in zip(Z_, Z_[1:]): tbar(A, side_in(x, a), side_in(x, b), (0, 1, 0), w, 0.052, 0.040)
    for a, b in ((0.60, XS1 - 0.02),): sweep(A, [side_in(lerp(a, b, k / 14), SILL - 0.045, -0.003) for k in range(15)], 0.0, w, 4, prof=[(-0.030, 0.0), (0.030, 0.0), (0.030, 0.030), (0.022, 0.034), (-0.022, 0.034), (-0.030, 0.030)], up=(0, 1, 0))       # the stringer under the sills
    # the sills' wear strips of stainless plate, folded down on both sides
    for o in OPS:
        a, b = o[0] + 0.15, o[1] - 0.15; n = max(4, round((b - a) / 0.3)); X = [lerp(a, b, k / n) for k in range(n + 1)]; Pf = lambda x: [V((x, -(y_at(x, SILL - 0.05) + 0.019), SILL - 0.05)), V((x, -(y_at(x, SILL) + 0.019), SILL + 0.0045)), V((x, -(yin(x, SILL) - 0.010), SILL + 0.0045)), V((x, -(yin(x, SILL) - 0.010), SILL - 0.045))]
        R = [Pf(x) for x in X]
        for r0, r1 in zip(R, R[1:]):
            for j, nn in enumerate((sb, up, -sb)): A.poly([r0[j], r1[j], r1[j + 1], r0[j + 1]], s, nn)
        screws(A, [V((lerp(a, b, (k + 0.5) / (2 * n)), -(yin(lerp(a, b, (k + 0.5) / (2 * n)), SILL) - 0.0105), SILL - 0.025)) for k in range(2 * n)], -sb, 0.0070, 0.0040, 'galv')
        # the green curtains rolled up under the opening's head, tied with straps
        a, b = o[0] + 0.05, o[1] - 0.05; n = round((b - a) / 0.09); zc = HEAD - 0.004; q = lambda x, e=0.0: V((x, -(yin(x, zc) - 0.062 - e), zc)); R = []
        for k in range(n + 1): x = lerp(a, b, k / n); st = min(abs(((x - a) / 0.62) % 1.0 - 0.5) * 0.62, 0.15); r = 0.046 - 0.010 * ss(0.07, 0.0, st) + 0.004 * math.sin(k * 1.9) + 0.003 * math.sin(k * 0.7); R.append([q(x) + V((0, r * math.cos(t), r * math.sin(t) * 1.06)) for t in [2 * math.pi * i / 11 for i in range(11)]])
        F.loft(A, R, lambda i: C['tarp'], cap0=True, cap1=True); m_ = int((b - a) / 0.62)
        for k in range(m_): x = a + 0.62 * (k + 0.5); sweep(A, [q(x) + V((0, 0.0385 * math.cos(t), 0.041 * math.sin(t))) for t in [2 * math.pi * i / 8 for i in range(8)]], 0.0, C['black'], 4, closed=True, prof=[(-0.013, -0.001), (0.013, -0.001), (0.013, 0.002), (-0.013, 0.002)], up=(1, 0, 0)); sweep(A, bend([q(x) + V((0, 0.040, 0)), q(x) + V((0.004, 0.045, -0.055)), q(x) + V((0.012, 0.040, -0.105))], 0.02, 2), 0.0035, C['black'], 5)
    # the hauling roller on the sill between its cheeks, a standing roller at each end
    yr = -(y_at(HXX, SILL) + yin(HXX, SILL)) / 2; zr = SILL + 0.058; rx0, rx1 = HXX - 0.36, HXX + 0.36
    for x in (rx0, rx1): F.prism_side(A, [(yr - 0.075, SILL - 0.045), (yr + 0.075, SILL - 0.045), (yr + 0.075, SILL + 0.050), (yr + 0.040, SILL + 0.120), (yr - 0.040, SILL + 0.120), (yr - 0.075, SILL + 0.050)], x - 0.005, x + 0.005, s, ax=(1, 0, 0)) if False else obb(A, (x, yr, SILL + 0.036), (0.006, 0, 0), (0, 0.075, 0), up * 0.080, s, 0.004)
    lathe(A, (rx0 + 0.008, yr, zr), fw, [(0, 0.016), (0.002, 0.046), (0.020, 0.052), (0.352, 0.047), (0.684, 0.052), (0.702, 0.046), (0.704, 0.016)], C['rubber'], 22); [lathe(A, (x, yr, zr), (sg, 0, 0), [(0.005, 0.020), (0.014, 0.019), (0.018, 0.010)], C['galv'], 6) for x, sg in ((rx0, -1), (rx1, 1))]
    for x in (rx0 + 0.035, rx1 - 0.035): c = V((x, yr - 0.095, SILL + 0.012)); lathe(A, c, up, [(0, 0.024), (0.004, 0.024), (0.010, 0.018), (0.150, 0.018), (0.156, 0.024), (0.162, 0.022), (0.164, 0.006)], s, 14); obb(A, c + V((0, 0.045, -0.004)), (0.022, 0, 0), (0, 0.060, 0), up * 0.004, s, 0.002)
    # the bin's corrugated wall along the inboard side aft, its posts and its top rail
    za, zb = ZMD + 0.05, ZMD + 1.10; bx0, bx1 = 0.40, XS0 - 0.06; corr(A, (bx0, YA - 0.012, 0), (bx1, YA - 0.012, 0), za, zb, sb, al, 11)
    for k in range(5): x = lerp(bx0, bx1, k / 4); obb(A, (x, YA - 0.036, (ZMD + zb) / 2 + 0.01), (0.030, 0, 0), (0, 0.024, 0), up * ((zb - ZMD) / 2 + 0.01), al, 0.004); bolts(A, [V((x, YA - 0.0605, z)) for z in (ZMD + 0.15, ZMD + 0.55, ZMD + 0.95)], sb, 'galv', 0.010)
    obb(A, ((bx0 + bx1) / 2, YA - 0.030, zb + 0.022), ((bx1 - bx0) / 2 + 0.03, 0, 0), (0, 0.032, 0), up * 0.012, al, 0.004)
    # under the ceiling by the inboard wall: the yellow hose in its hangers, two pipes, the black cables; down to the valves
    yp = YB - 0.115; zp = CEIL - 0.115; n = 30; xe = 6.86; sweep(A, [V((lerp(0.07, xe - 0.16, k / n), yp - 0.015 * math.sin(k * 0.9), zp - 0.012 - 0.014 * abs(math.sin(k * math.pi / 4.0)))) for k in range(n + 1)] + [V((xe - 0.05, yp + 0.015, zp)), V((xe, yp + 0.060, zp)), V((xe + 0.015, YB - 0.002, zp))], 0.0260, C['yellow'], 9)            # (through the wall before the hatch over the ladder)
    for y, r, m_ in ((YB - 0.175, 0.0110, s), (YB - 0.205, 0.0110, s), (YB - 0.240, 0.0080, C['black']), (YB - 0.258, 0.0070, C['black'])): sweep(A, [V((0.07, y, zp + 0.005)), V((2.6, y - 0.003, zp + 0.001))] + bend([V((4.6, y, zp + 0.003)), V((xe + 0.45 * (YB - y), y, zp + 0.005)), V((xe + 0.45 * (YB - y), YB - 0.002, zp + 0.005))], 0.05, 3), r, m_, 7)
    obb(A, (xe + 0.065, YB - 0.006, zp), (0.115, 0, 0), (0, 0.006, 0), up * 0.050, s, 0.002)
    for x in [0.80 + 1.04 * k for k in range(6)]: obb(A, (x, YB - 0.185, zp + 0.026), (0.011, 0, 0), (0, 0.100, 0), up * 0.004, C['blue'] if x > 4 else C['black'], 0.002); [obb(A, (x, y, zp + 0.052), (0.004, 0, 0), (0, 0.004, 0), up * 0.028, s, 0.001) for y in (YB - 0.10, YB - 0.27)]
    # the valves with their levers on the wall forward, the hoses down and up from them, the box with the emergency stop
    xw = XS1 - 0.001; v0 = V((xw - 0.055, -2.42, ZMD + 1.20)); af = -fw; bl = C['blue']; obb(A, v0 + V((0.045, 0, 0)), (0.010, 0, 0), (0, 0.210, 0), up * 0.120, s, 0.004); obb(A, v0, (0.045, 0, 0), (0, 0.150, 0), up * 0.050, bl, 0.012)
    for k in range(4):
        y = v0.y - 0.112 + 0.075 * k; c = V((v0.x - 0.010, y, v0.z)); lathe(A, c + up * 0.045, up, [(0, 0.025), (0.020, 0.025), (0.026, 0.016), (0.040, 0.013)], bl, 14); t = c + up * 0.080; e = t + V((-0.050, 0.004 * (k - 1.5), 0.115 + 0.012 * (k % 2))); sweep(A, [t, e], 0.0048, s, 7); lathe(A, e, (e - t), [(-0.004, 0.006), (0.004, 0.014), (0.016, 0.016), (0.027, 0.011), (0.031, 0.002)], C['red'] if k == 0 else C['black'], 12)
        for q, dz in ((-0.018, -1), (0.018, -1)):
            p = V((v0.x - 0.012, y + q, v0.z - 0.050)); lathe(A, p, -up, [(-0.004, 0.0125), (0.018, 0.0125), (0.020, 0.0100), (0.040, 0.0100)], C['galv'], 6); g = 0.05 * math.sin(k * 2.0 + q * 60)
            sweep(A, bend([p - up * 0.03, p - up * 0.20 + V((-0.02 - 0.02 * (k % 2), g * 0.3, 0)), V((xw - 0.040 - 0.018 * (k % 2), -2.66 + 0.022 * (2 * k + (q > 0)), ZMD + 0.62)), V((xw - 0.030, -2.70 + 0.020 * (2 * k + (q > 0)), ZMD + 0.02))], 0.10, 4), 0.0098, C['black'], 7)
    for k in range(5): y = v0.y + 0.165 + 0.024 * k; sweep(A, bend([V((xw - 0.018, y + 0.02, ZMD + 0.02)), V((xw - 0.020, y + 0.012, v0.z - 0.10)), V((xw - 0.030, y, v0.z + 0.16)), V((xw - 0.028, y + 0.012, CEIL - 0.24)), V((xw - 0.10, y + 0.02, CEIL - 0.105)), V((xw - 0.42, -2.16 + 0.022 * k, CEIL - 0.100))], 0.10, 4), 0.0098, C['black'], 7)
    [obb(A, (xw - 0.028, v0.y + 0.215, z), (0.018, 0, 0), (0, 0.075, 0), up * 0.010, bl, 0.003) for z in (v0.z + 0.24, v0.z + 0.44)]
    c = V((xw - 0.050, -1.92, ZMD + 1.36)); obb(A, c, (0.048, 0, 0), (0, 0.090, 0), up * 0.130, C['kar'], 0.010); lathe(A, c + V((-0.048, 0.0, 0.060)), af, [(0, 0.034), (0.003, 0.034), (0.004, 0.018), (0.022, 0.018), (0.024, 0.027), (0.034, 0.026), (0.038, 0.016)], [C['yellow']] * 2 + [C['red']] * 4, 18); [lathe(A, c + V((-0.048, dy, -0.040)), af, [(0, 0.014), (0.010, 0.012), (0.012, 0.004)], C[m_], 12) for dy, m_ in ((-0.040, 'lampG'), (0.0, 'black'), (0.040, 'black'))]; sweep(A, [c + V((0.02, 0.03, 0.13)), V((xw - 0.02, -1.89, CEIL - 0.05))], 0.008, C['black'], 6)
    # the door in to the cabins, a step of plate under it
    c = V(((IDOOR[0] + IDOOR[1]) / 2, YB, ZMD + 1.045)); A.poly([c + fw * a + up * (0.42 + b) + sb * 0.004 for a, b in rr(0, 0, 0.34, 0.46, 0.09, 3)], C['cabin'], sb); leaf_door(A, c, (1, 0, 0), sb, 0.66, 1.82, C['white'], hinge=1, pane=(0.32, 0.44, 0.42), r=0.08, G=G)
    q = c + sb * 0.024 - fw * 0.255; lathe(A, q, sb, [(0, 0.030), (0.006, 0.028), (0.020, 0.013), (0.040, 0.012)], s, 14); sweep(A, bend([q + sb * 0.036, q + sb * 0.040 - up * 0.02, q + sb * 0.040 + fw * 0.02 - up * 0.13], 0.02, 3), 0.0075, s, 8); obb(A, (c.x, YB - 0.075, ZMD + 0.060), (0.34, 0, 0), (0, 0.075, 0), up * 0.010, C['check'], 0.004)
    # the ladder up: two stringers of plate, the treads, a hand rail of tube on each side
    a, b = V((lx0 + 0.03, 0, ZMD)), V((lx1 - 0.03, 0, ztop - 0.02)); dr = (b - a).normalized(); nl = V((-dr.z, 0, dr.x))
    for y in (ly0 + 0.030, ly1 - 0.030): obb(A, (a + b) / 2 + V((0, y, 0)), (b - a) / 2, (0, 0.005, 0), nl * 0.062, al, 0.002)
    for k in range(1, 8):
        p = a.lerp(b, k / 8.0); obb(A, (p.x, (ly0 + ly1) / 2, p.z), (0.080, 0, 0), (0, (ly1 - ly0) / 2 - 0.036, 0), up * 0.011, C['check'], 0.003); [obox(A, (p.x - 0.052 + 0.026 * i, (ly0 + ly1) / 2, p.z + 0.0125), (0.004, 0, 0), (0, (ly1 - ly0) / 2 - 0.06, 0), up * 0.0016, C['alu'], ('-z',)) for i in range(5)]
    for y in (ly0 + 0.012, ly1 - 0.012): h0 = a + V((-0.02, y, 0.86)); h1 = b + V((-0.10, y, 0.66)); sweep(A, bend([a + V((0.05, y, 0.16)), h0, V((h1.x, y, CEIL - 0.10)) if h1.z > CEIL - 0.10 else h1], 0.10, 4), 0.0150, s, 10); foot(A, a + V((0.05, y - math.copysign(0.0, y), 0.16)), 0.022, s)
    # the hold's hatch: a low coaming, the lid of tread plate, its lifting rings let in, hinges
    out = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.6)); R = lambda g, z: [(x, y, ZMD + z) for x, y in rr((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 2 * g, y1 - y0 + 2 * g, 0.05, 3)]
    F.loft(A, [R(0.030, -0.001), R(0.012, 0.010), R(0.0, 0.040), R(0.0, 0.080)], lambda i: C['deck'], cap0=False, cap1=False, out=out); F.loft(A, [R(0.014, 0.068), R(0.016, 0.118), R(0.012, 0.125), R(-0.020, 0.1252)], lambda i: al, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.1 if mid.z < ZMD + 0.122 else 5)))
    H_ = [((x0 + x1) / 2 + q, (y0 + y1) / 2) for q in (-0.26, 0.26)]; F.tread_plate(A, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, ZMD + 0.1252, al, inside=lambda x, y: not any(math.hypot(x - a_, y - b_) < 0.075 for a_, b_ in H_), pitch=0.075, L=0.042, w=0.0105, h=0.0022, soft=True)
    for q in H_: c = V((*q, ZMD + 0.126)); lathe(A, c, up, [(0.0, 0.048), (0.0022, 0.046), (0.0014, 0.036), (0.0002, 0.034), (0.0001, 0.002)], [s, s, C['dark'], C['dark']], 18, caps=False); F.atorus(A, c + up * 0.004, (0, 0.1, 1), 0.024, 0.0040, lambda t: s, seg=14, rseg=5)
    for x in (x0 + 0.16, x1 - 0.16): lathe(A, (x - 0.05, y1 + 0.026, ZMD + 0.108), fw, [(0, 0.010), (0.003, 0.012), (0.097, 0.012), (0.100, 0.010)], s, 10); obb(A, (x, y1 - 0.02, ZMD + 0.1275), (0.040, 0, 0), (0, 0.045, 0), up * 0.0025, s, 0.001)
    # the round-ended manhole down to the tanks, bolted flat on the deck
    mx, my = 3.62, -1.42; R = lambda g, z: [(x, y, ZMD + z) for x, y in rr(mx, my, 0.62 - 2 * g, 0.42 - 2 * g, 0.208 - g, 7)]; F.loft(A, [R(0.0, 0.0002), R(0.002, 0.010), R(0.008, 0.012)], lambda i: C['plate'], cap0=False, cap1=True, out=out); Pm = [V(p) for p in R(0.030, 0.012)]; bolts(A, Pm[::2], up, 'galv', 0.0105)
    # her own gutting table: a tray of stainless sheet with its lips, a rolled front edge, legs of tube, a shelf's rail, the white board, the knives; the spray hose over it
    cy = (ty0 + ty1) / 2; obb(A, ((tx0 + tx1) / 2, cy, zt - 0.006), ((tx1 - tx0) / 2, 0, 0), (0, (ty1 - ty0) / 2, 0), up * 0.006, s, 0.002); obb(A, ((tx0 + tx1) / 2, ty1 - 0.004, zt + 0.075), ((tx1 - tx0) / 2, 0, 0), (0, 0.003, 0), up * 0.080, s, 0.002); [obb(A, (x, cy, zt + 0.040), (0.003, 0, 0), (0, (ty1 - ty0) / 2, 0), up * 0.045, s, 0.002) for x in (tx0 + 0.003, tx1 - 0.003)]
    sweep(A, [(tx0, ty0 + 0.004, zt + 0.006), (tx1, ty0 + 0.004, zt + 0.006)], 0.0125, s, 10); [obb(A, (x, cy, zt - 0.032), (0.018, 0, 0), (0, (ty1 - ty0) / 2 - 0.03, 0), up * 0.020, s, 0.003) for x in (tx0 + 0.07, tx1 - 0.07)]
    for x in (tx0 + 0.07, tx1 - 0.07):
        for y in (ty0 + 0.06, ty1 - 0.06): sweep(A, [(x, y, ZMD), (x, y, zt - 0.05)], 0.0190, s, 12); foot(A, V((x, y, ZMD)), 0.042, s)
        sweep(A, [(x, ty0 + 0.06, ZMD + 0.30), (x, ty1 - 0.06, ZMD + 0.30)], 0.0125, s, 8)
    sweep(A, [(tx0 + 0.07, cy, ZMD + 0.30), (tx1 - 0.07, cy, ZMD + 0.30)], 0.0125, s, 8)
    F.loft(A, [[(x, y, zt + h) for x, y in rr(5.40, ty0 + 0.20, 0.52 - g, 0.28 - g, 0.02, 3)] for g, h in ((0.0, 0.001), (0.0, 0.014), (0.006, 0.018))], lambda i: C['board'], cap0=False, cap1=True); q = V((4.96, ty1 - 0.028, zt + 0.09)); obb(A, q, (0.085, 0, 0), (0, 0.016, 0), up * 0.040, C['board'], 0.006); [obb(A, q + V((-0.055 + 0.036 * k, 0, 0.078)), (0.011, 0, 0), (0, 0.0085, 0), up * 0.050, C[c_], 0.004) for k, c_ in enumerate(('yellow', 'red', 'black', 'yellow'))]
    sweep(A, bend([(tx0 + 0.12, ty0 + 0.10, zt - 0.01), (tx0 + 0.12, ty0 + 0.10, zt - 0.16), (tx0 + 0.12, ty0 + 0.20, ZMD + 0.30), (tx0 + 0.12, ty0 + 0.22, ZMD + 0.06)], 0.06, 4), 0.0240, C['kar'], 12); hank(A, V((5.10, YB - 0.001, ZMD + 1.62)), sb, fw, 0.0110, 4, 0.150, C['hose']); sweep(A, bend([V((5.52, YB - 0.03, zp)), V((5.52, YB - 0.030, ZMD + 1.40)), V((5.40, YB - 0.04, ZMD + 1.22)), V((5.18, YB - 0.05, ZMD + 1.33))], 0.06, 3), 0.0100, C['hose'], 7)
    # on the wall across aft: the yellow hose in its hank, the first aid box, the extinguisher; cans by the bin's wall
    xa = XS0 + 0.0005; hank(A, V((xa, -0.52, ZMD + 1.62)), af, sb, 0.0155, 4, 0.175, C['yellow']); obb(A, (xa - 0.045, -0.10, ZMD + 1.55), (0.045, 0, 0), (0, 0.115, 0), up * 0.095, C['green'], 0.010); [obox(A, (xa - 0.0910, -0.10, ZMD + 1.55), (0.0012, 0, 0), (0, a_, 0), up * b_, C['mark']) for a_, b_ in ((0.045, 0.014), (0.014, 0.045))]
    c = V((xa - 0.085, 0.30, ZMD + 1.08)); lathe(A, c, up, [(0, 0.050), (0.012, 0.068), (0.34, 0.068), (0.385, 0.046), (0.40, 0.020), (0.43, 0.020)], C['red'], 18); obb(A, c + up * 0.440 + V((-0.02, 0, 0)), (0.050, 0, 0), (0, 0.012, 0), up * 0.016, C['black'], 0.004); sweep(A, bend([c + up * 0.44 + V((0, 0.02, 0)), c + up * 0.42 + V((-0.02, 0.085, 0)), c + up * 0.10 + V((-0.01, 0.082, 0))], 0.04, 4), 0.0085, C['black'], 7); [obb(A, c + V((0.040, 0, z)), (0.045, 0, 0), (0, 0.071, 0), up * 0.010, s, 0.003) for z in (0.09, 0.28)]
    for k, m_ in enumerate(('dark', 'dark', 'red')):
        c = V((0.60 + 0.235 * k, YA - 0.24, ZMD)); F.loft(A, [[(x, y, ZMD + z) for x, y in rr(c.x, c.y, 0.170 - 2 * g, 0.290 - 2 * g, 0.040, 3)] for z, g in ((0.002, 0.012), (0.014, 0.0), (0.285, 0.0), (0.325, 0.018), (0.335, 0.045))], lambda i: C[m_], cap0=True, cap1=True); lathe(A, c + V((0, 0.085, 0.328)), up, [(0, 0.030), (0.004, 0.032), (0.026, 0.031), (0.029, 0.026)], C['red'] if m_ == 'dark' else C['black'], 14); sweep(A, bend([c + V((0, 0.040, 0.325)), c + V((0, 0.030, 0.365)), c + V((0, -0.095, 0.365)), c + V((0, -0.105, 0.318))], 0.02, 3), 0.0110, C[m_], 7)
    # the strip lamps between the beams, the work lights
    for x, y in ((2.02, -1.55), (4.10, -1.55), (5.66, -1.75), (7.22, -1.85)): obb(A, (x, y, CEIL - 0.028), (0.060, 0, 0), (0, 0.310, 0), up * 0.028, C['kar'], 0.010); obb(A, (x, y, CEIL - 0.062), (0.046, 0, 0), (0, 0.290, 0), up * 0.012, C['lens'], 0.006)
    for x, y, d in ((6.90, -2.25, (0.3, -0.6, -1)), (5.05, -1.35, (0, -0.2, -1)), (1.45, -0.55, (-0.5, 0, -1))): F.work_light(A, (x, y, CEIL - 0.002), d, C['dark'], C['lens'])

def topdeck(A):
    """on the shelter deck aft of the wheelhouse: the bulwark's frames with the tube rail on short posts over it, the companion's guard and its lid, the big hatch, the aluminium hopper, the bolted plate, the
    silencer in its box with the exhaust up the wheelhouse's wall, blue bollards, air pipes, ropes; the crane's and the cargo's places and the way along starboard free"""
    if Q == 0: abox(A, LIDH[0], LIDH[1], LIDH[2], LIDH[3], 6.08, 6.50, C['white']); abox(A, *BOX, 6.08, 6.60, C['rust']); sweep(A, [(EXH[0], EXH[1], 6.1), (EXH[0], EXH[1], WR + 1.0), (EXH[0] - 0.34, EXH[1], WR + 1.25)], 0.075, C['iron'], 5); return
    hi = Q == 2; up = V((0, 0, 1)); s, al, w, bl = C['steel'], C['alu'], C['white'], C['blue']; fw = V((1, 0, 0)); radial = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0))
    # the tube rail: along starboard and across the stern to the boarding ladder, and along port
    ra = lambda x, sg: (lambda p: V((p.x, p.y, z_sd(x) + RAIL_H)))(cap_at(x, sg)); xt = cap_at(0.02, 1).x; yc = abs(cap_at(0.62, 1).y); zt = z_sd(0.3) + RAIL_H; X = [9.12, 8.1, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.2, 0.62]; dn = lambda p: V((p.x, p.y, cap(max(0.0, p.x)) + 0.002)); lg = 2.52       # (lg: the ladder's side of the gap)
    a = [dn(ra(9.12, -1))] + [ra(x, -1) for x in X] + [V((xt, -yc + 0.02, zt)), V((xt, 0, zt)), V((xt, 1.80, zt)), V((xt, 1.80, cap(0.05) + 0.002))]; b = [dn(ra(9.12, 1))] + [ra(x, 1) for x in X] + ([V((xt, yc - 0.02, zt)), V((xt, lg, zt)), V((xt, lg, cap(0.05) + 0.002))])
    for T in (a, b): sweep(A, bend(T, 0.17, 5) if hi else T, 0.0240, w, 10 if hi else 3)
    for sg in (1, -1):
        for x in POSTS[:-1]:
            p = ra(x, sg); q = dn(p); sweep(A, [q, p], 0.0190, w, 10 if hi else 3)
            if hi: lathe(A, q - up * 0.003, up, [(0, 0.044), (0.010, 0.041)], w, 14)
    for y in (-1.95, -0.95, 0.05, 1.0): sweep(A, [(xt, y, cap(0.05)), (xt, y, zt)], 0.0190, w, 10 if hi else 3)
    if hi:
        for p in [(xt, y) for y in (-1.95, -0.95, 0.05, 1.0, 1.80, lg)] + [(q.x, q.y) for q in (ra(9.12, 1), ra(9.12, -1))]: lathe(A, V((p[0], p[1], cap(max(0.0, p[0])) - 0.002)), up, [(0, 0.044), (0.010, 0.041)], w, 14)
        # the frames: a knee of plate from the deck up under the cap
        for sg in (1, -1):
            for x in (1.02, 2.15, 2.72, 3.95, 4.55, 5.75, 6.35, 7.55, 8.05, 9.02):
                zd = z_sd(x) - 0.01; zc = cap(x) - 0.028; Z_ = [zd, zd + 0.10, zd + 0.30, zc]; P = [bulw(x, z, sg) for z in Z_]; D = [0.150, 0.095, 0.062, 0.050]; I = [p + d * k for (p, d), k in zip(P, D)]; O_ = [p - d * 0.006 for p, d in P]
                for i in range(3): [A.poly([O_[i] + fw * e, I[i] + fw * e, I[i + 1] + fw * e, O_[i + 1] + fw * e], w, fw * e) for e in (0.005, -0.005)]; obox(A, (I[i] + I[i + 1]) / 2, (I[i + 1] - I[i]) / 2, fw * 0.022, (I[i + 1] - I[i]).cross(fw).normalized() * 0.003, w, ('-x', '+x'))
    # the companion: the guard round its well, the lid thrown open against it
    x0, x1, y0, y1 = WELL; g = 0.028; zz = lambda x, y: sdeck(x, y) + 0.10; hh = 0.92; F_ = [(x1 + 0.0, y0 - g), (x0 - g, y0 - g), (x0 - g, y1 + g), (x1 + 0.0, y1 + g)]; K_ = [V((x, y, zz(x, y))) for x, y in F_]
    sweep(A, bend([K_[0]] + [k + up * hh for k in K_] + [K_[3]], 0.13, 6) if hi else [K_[0]] + [k + up * hh for k in K_] + [K_[3]], 0.0190, s, 12 if hi else 3)
    if hi: sweep(A, bend([k + up * 0.46 for k in K_], 0.10, 5), 0.0130, s, 8); [sweep(A, [k, k + up * (hh - 0.05)], 0.0165, s, 10) for k in (K_[1] + V((0.05, 0, 0)), K_[2] + V((0.05, 0, 0)))]; [foot(A, k, 0.036, s) for k in (K_[0], K_[3], K_[1] + V((0.05, 0, 0)), K_[2] + V((0.05, 0, 0)))]
    lc = V(((x0 + x1) / 2, y1 + 0.085, zz(7.3, -1) + 0.335)); obb(A, lc, ((x1 - x0) / 2 + 0.03, 0, 0), (0, 0.020, 0), up * 0.325, w, 0.012 if hi else 0)
    if hi: [lathe(A, (lc.x + dx - 0.045, lc.y - 0.004, lc.z - 0.330), fw, [(0, 0.011), (0.003, 0.013), (0.087, 0.013), (0.09, 0.011)], s, 10) for dx in (-0.22, 0.22)]; [obb(A, (lc.x + dx, lc.y + 0.024, lc.z + dz), (0.014, 0, 0), (0, 0.006, 0), up * 0.034, s, 0.003) for dx in (-0.27, 0.27) for dz in (0.20, -0.10)]
    # the big hatch: a coaming, a lid of white plate with its lip, hinges to port, dogs, two lifting eyes
    x0, x1, y0, y1 = LIDH; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = lambda g, dz: [(x, y, (sdeck(x, y) if dz < 0.05 else sdeck(cx, cy)) + dz) for x, y in rr(cx, cy, x1 - x0 - 2 * g, y1 - y0 - 2 * g, 0.06, 4 if hi else 1)]
    F.loft(A, [R(0.0, -0.003), R(0.022, 0.012), R(0.030, 0.032), R(0.030, 0.34)] if hi else [R(0.03, 0.0), R(0.03, 0.34)], lambda i: w, cap0=False, cap1=False, out=radial); F.loft(A, [R(0.030, 0.300), R(0.0, 0.300), R(0.0, 0.392), R(0.006, 0.400), R(0.10, 0.408), R(0.40, 0.418)] if hi else [R(0, 0.30), R(0, 0.41)], lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: -up if mid.z < sdeck(cx, cy) + 0.301 else radial(mid, cc) * 0.2 + up * (0.0 if mid.z < sdeck(cx, cy) + 0.394 else 1))
    if hi:
        zl = sdeck(cx, cy) + 0.408
        for x in (x0 + 0.24, x1 - 0.24): lathe(A, (x - 0.06, y1 + 0.016, zl - 0.030), fw, [(0, 0.013), (0.003, 0.016), (0.117, 0.016), (0.120, 0.013)], s, 12); obb(A, (x, y1 - 0.06, zl + 0.004), (0.045, 0, 0), (0, 0.080, 0), up * 0.004, s, 0.002); bolts(A, [V((x + a_, y, zl + 0.008)) for a_ in (-0.025, 0.025) for y in (y1 - 0.11, y1 - 0.05)], up, 'galv', 0.009); obb(A, (x, y0 - 0.010, zl - 0.115), (0.016, 0, 0), (0, 0.009, 0), up * 0.055, s, 0.003); lathe(A, (x, y0 - 0.020, zl - 0.150), -up, [(-0.02, 0.008), (0.03, 0.008), (0.032, 0.018), (0.046, 0.018), (0.048, 0.006)], C['galv'], 8)
        for x in (cx - 0.30, cx + 0.30): sweep(A, bend([V((x - 0.045, cy, zl + 0.004)), V((x - 0.045, cy, zl + 0.062)), V((x + 0.045, cy, zl + 0.062)), V((x + 0.045, cy, zl + 0.004))], 0.030, 4), 0.0075, s, 8)
        [obb(A, (cx, cy + q, zl + 0.008), ((x1 - x0) / 2 - 0.14, 0, 0), (0, 0.016, 0), up * 0.007, w, 0.004) for q in (-0.34, 0.26)]
    # the hopper of aluminium sheet: its body, the sloping half of its lid, the open half, its angle round the rim, the hose piece out of its side
    x0, x1, y0, y1 = SLUICE; z0 = sdeck(2.8, -1.2) - 0.02; za, zb = z0 + 0.30, z0 + 0.44; xm = lerp(x0, x1, 0.42)
    if not hi: abox(A, x0, x1, y0, y1, z0, za, al)
    else:
        for (ax_, ay), (bx, by), n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
            h = lambda x: lerp(zb, za, (x - x0) / (x1 - x0)); A.poly([(ax_, ay, z0), (bx, by, z0), (bx, by, h(bx)), (ax_, ay, h(ax_))], al, n); i_ = V(n) * -0.006; A.poly([V((ax_, ay, z0 + 0.03)) + i_, V((bx, by, z0 + 0.03)) + i_, V((bx, by, h(bx))) + i_, V((ax_, ay, h(ax_))) + i_], al, -V(n)); sweep(A, [V((ax_, ay, h(ax_))), V((bx, by, h(bx)))], 0.0125, al, 8)
        h = lambda x: lerp(zb, za, (x - x0) / (x1 - x0)); A.poly([(x0, y0, z0 + 0.03), (x1, y0, z0 + 0.03), (x1, y1, z0 + 0.03), (x0, y1, z0 + 0.03)], al, up); obb(A, V(((xm + x1) / 2, (y0 + y1) / 2, h((xm + x1) / 2) + 0.016)), V(((x1 - xm) / 2 + 0.01, 0, (h(x1) - h(xm)) / 2)), (0, (y1 - y0) / 2 + 0.012, 0), up * 0.006, al, 0.003); [obb(A, V((lerp(xm, x1, t), (y0 + y1) / 2, h(lerp(xm, x1, t)) + 0.026)), (0.014, 0, (h(x1) - h(xm)) / (x1 - xm) * 0.014), (0, (y1 - y0) / 2 - 0.05, 0), up * 0.006, al, 0.003) for t in (0.12, 0.88)]; bolts(A, [V((lerp(xm + 0.08, x1 - 0.05, k / 4), y, h(lerp(xm + 0.08, x1 - 0.05, k / 4)) + 0.022)) for k in range(5) for y in (y0 + 0.02, y1 - 0.02)], up, 'galv', 0.008)
        for x, y in ((x0 + 0.05, y0 - 0.03), (x1 - 0.05, y0 - 0.03), (x0 + 0.05, y1 + 0.03), (x1 - 0.05, y1 + 0.03)): obb(A, dkp(x, y, 0.004), (0.035, 0, 0), (0, 0.032, 0), up * 0.005, al, 0.002); bolts(A, [dkp(x, y + math.copysign(0.008, y - (y0 + y1) / 2), 0.009)], up, 'galv', 0.010)
    # the bolted plate over the engine on its low frame with the brackets standing out
    x0, x1, y0, y1 = PLATE; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; zp = sdeck(cx, cy) + 0.130
    if not hi: abox(A, x0, x1, y0, y1, zp - 0.15, zp, C['rust'])
    else:
        for sx in (-1, 1): obb(A, (cx + sx * (x1 - x0) / 2, cy, zp - 0.066), (0.006, 0, 0), (0, (y1 - y0) / 2 + 0.02, 0), up * 0.064, w, 0.002)
        for sy in (-1, 1): obb(A, (cx, cy + sy * (y1 - y0) / 2, zp - 0.066), ((x1 - x0) / 2, 0, 0), (0, 0.006, 0), up * 0.064, w, 0.002)
        obb(A, (cx, cy, zp + 0.004), ((x1 - x0) / 2 - 0.02, 0, 0), (0, (y1 - y0) / 2 - 0.02, 0), up * 0.008, C['rust'], 0.004); bolts(A, [V((cx + a_ * ((x1 - x0) / 2 - 0.05), lerp(y0 + 0.05, y1 - 0.05, k / 4), zp + 0.012)) for a_ in (-1, 1) for k in range(5)] + [V((lerp(x0 + 0.05, x1 - 0.05, k / 4), cy + a_ * ((y1 - y0) / 2 - 0.05), zp + 0.012)) for a_ in (-1, 1) for k in (1, 2, 3)], up, 'galv', 0.012)
        for sx, sy, d in [(a_, b_, (0, 1)) for a_ in (-0.24, 0.0, 0.24) for b_ in (-1, 1)] + [(a_, b_, (1, 0)) for a_ in (-1, 1) for b_ in (-0.22, 0.22)]:
            o = V((cx + (sx if d[1] else sx * (x1 - x0) / 2), cy + (sy * (y1 - y0) / 2 if d[1] else sy), 0)); e = V((0, sy, 0)) if d[1] else V((sx, 0, 0)); zd = sdeck(o.x, o.y) - 0.006; t = V((-e.y, e.x, 0)) * 0.005; P = [(0.0, zp - 0.012), (0.0, zd), (0.150, zd), (0.150, zd + 0.022)]
            for q in (1, -1): A.poly([V((o.x, o.y, z)) + e * a_ + t * q for a_, z in P], w, t * q)
            A.poly([V((o.x, o.y, P[0][1])) + t, V((o.x, o.y, P[0][1])) - t, V((o.x, o.y, P[3][1])) + e * 0.15 - t, V((o.x, o.y, P[3][1])) + e * 0.15 + t], w, e + up); A.poly([V((o.x, o.y, z)) + e * 0.15 + t * q for q, z in ((1, zd), (-1, zd), (-1, zd + 0.022), (1, zd + 0.022))], w, e)
    # the silencer: a rusty box on feet, straps over it; the pipe across to port and up the wheelhouse's wall, a sleeve where hands may touch it, the kink aft at its top
    x0, x1, y0, y1 = BOX; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; z0 = sdeck(cx, cy); ru, ir = C['rust'], C['iron']; zc = z0 + 0.37; Pp = [V((cx + 0.10, y1 - 0.03, zc)), V((cx + 0.10, EXH[1] - 0.02, zc)), V((EXH[0], EXH[1], zc + 0.12)), V((EXH[0], EXH[1], WR + 1.02)), V((EXH[0] - 0.36, EXH[1], WR + 1.24))]
    if not hi: abox(A, x0, x1, y0, y1, z0 - 0.02, z0 + 0.54, ru); sweep(A, [Pp[0], V((cx + 0.10, EXH[1], zc)), V((EXH[0], EXH[1], zc + 0.1))] + Pp[3:], 0.070, ir, 6)
    else:
        obb(A, (cx, cy, z0 + 0.31), ((x1 - x0) / 2, 0, 0), (0, (y1 - y0) / 2, 0), up * 0.215, ru, 0.012); obb(A, (cx, cy, z0 + 0.535), ((x1 - x0) / 2 + 0.018, 0, 0), (0, (y1 - y0) / 2 + 0.018, 0), up * 0.012, ru, 0.004); bolts(A, [V((cx + a_ * ((x1 - x0) / 2 - 0.02), lerp(y0 + 0.06, y1 - 0.06, k / 4), z0 + 0.547)) for a_ in (-1, 1) for k in range(5)], up, 'iron', 0.010)
        for x in (x0 + 0.05, x1 - 0.05):
            for y in (y0 + 0.07, y1 - 0.07): obb(A, (x, y, z0 + 0.045), (0.022, 0, 0), (0, 0.030, 0), up * 0.056, ru, 0.004)
        for y in (cy - 0.20, cy + 0.20): obb(A, (x0 - 0.004, y, z0 + 0.31), (0.004, 0, 0), (0, 0.020, 0), up * 0.215, ir, 0.001)
        P = bend(Pp[:1] + [V((cx + 0.10, EXH[1], zc)), V((EXH[0], EXH[1], zc + 0.10))] + Pp[3:], 0.13, 6); sweep(A, P[:-1] + [P[-1]], 0.0700, ir, 20, caps=False); e = (P[-1] - P[-2]).normalized(); lathe(A, P[-1] - e * 0.012, e, [(0.0, 0.0705), (0.012, 0.0715), (0.013, 0.064), (-0.07, 0.062), (-0.072, 0.002)], [ir, ir, C['black'], C['black']], 20, caps=False); lathe(A, (cx + 0.10, y1 - 0.004, zc), (0, 1, 0), [(0, 0.115), (0.014, 0.115), (0.016, 0.074)], ir, 20, caps=False); bolts(A, [V((cx + 0.10 + 0.098 * math.cos(t), y1 + 0.010, zc + 0.098 * math.sin(t))) for t in [math.pi * k / 3 for k in range(6)]], (0, 1, 0), 'iron', 0.010)
        lathe(A, (EXH[0], EXH[1], z0 + 0.66), up, [(0, 0.071), (0.0, 0.094), (1.10, 0.094), (1.10, 0.071)], C['galv'], 22, caps=False); [lathe(A, (EXH[0], EXH[1], z0 + 0.66 + q), up, [(0, 0.095), (0.001, 0.099), (0.019, 0.099), (0.020, 0.095)], s, 22, caps=False) for q in (0.08, 0.54, 1.00)]
        for z in (7.02, 7.72): obb(A, ((EXH[0] + WX0) / 2 + 0.045, EXH[1], z), ((WX0 - EXH[0]) / 2 - 0.045, 0, 0), (0, 0.018, 0), up * 0.012, w, 0.003)
        lathe(A, (EXH[0], EXH[1], WR + 0.30), up, [(0, 0.072), (0.001, 0.078), (0.029, 0.078), (0.030, 0.072)], s, 22, caps=False); [sweep(A, [V((EXH[0] + 0.05, EXH[1], WR + 0.315)), V((9.42, EXH[1] + dy, WR + 0.04))], 0.0095, s, 7) for dy in (-0.42, 0.34)]
    # blue bollards on the quarters and forward of the freeing ports; the winding posts' ropes; air pipes with their caps by the bulwark
    for x, y in ((0.98, 2.52), (0.98, -2.52), (8.42, 2.72), (8.42, -2.62)): bollards(A, dkp(x, y, -0.002), (1, 0, 0), 0.26, 0.042, 0.120, bl)
    if not hi: return
    rope_coil(A, 1.70, 2.42, 0.235, 0.0135, 3.3, C['green'])
    for x, sg, u_, m_, r, n, R0 in ((2.42, 1, 0.12, 'green', 0.0120, 4, 0.165), (6.02, 1, 0.12, 'rope', 0.0090, 4, 0.150), (5.45, -1, 0.10, 'hose', 0.0125, 4, 0.165)): p, d = bulw(x, cap(x) - u_, sg); hank(A, p, d, fw, r, n, R0, C[m_])
    for x, sg, h, r in ((3.62, 1, 0.42, 0.030), (3.76, 1, 0.42, 0.030), (6.62, -1, 0.40, 0.030), (7.92, 1, 0.46, 0.038)):
        p, d = bulw(x, z_sd(x) + 0.2, sg); c = V((p.x, p.y + d.y * 0.125, 0)); c.z = sdeck(c.x, c.y) - 0.003; T = bend([c, c + up * h, c + up * h + d * (3.4 * r), c + up * (h - 2.6 * r) + d * (3.4 * r)], 1.65 * r, 5); sweep(A, T, r, w, 12, caps=False); lathe(A, c, up, [(0, r + 0.030), (0.008, r + 0.030), (0.010, r)], w, 16, caps=False); lathe(A, T[-1] - up * 0.034, up, [(0, r * 0.7), (0.001, r + 0.012), (0.044, r + 0.012), (0.046, r)], C['galv'], 16)
    # the filler and two flush covers, the lashing eyes in the deck round the cargo's places, the drains' grids by the ovals, the tap
    c = dkp(8.90, 2.60); lathe(A, c, up, [(0.0, 0.052), (0.004, 0.051), (0.006, 0.042), (0.005, 0.036), (0.008, 0.034), (0.009, 0.002)], C['brass'], 22, caps=False); obb(A, c + up * 0.009, (0.020, 0, 0), (0, 0.003, 0), up * 0.003, C['brass'], 0.001)
    for x, y in ((1.86, -0.30), (7.40, -2.30)): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.176), (0.005, 0.174), (0.006, 0.152), (0.001, 0.148), (0.0048, 0.144), (0.0052, 0.002)], [s, s, C['black'], C['black'], al], 26, caps=False); [lathe(A, c + V((0.09 * math.cos(t), 0.09 * math.sin(t), 0.005)), up, [(0, 0.015), (0.0014, 0.014), (0.0008, 0.009), (0.0002, 0.002)], [s, C['black'], C['black']], 10, caps=False) for t in (0.6, 0.6 + math.pi)]
    for x in (4.55, 5.86, 7.15, 8.30):
        for y in (0.02, 1.14, 2.30): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.036), (0.005, 0.032)], s, 10); F.atorus(A, c + V((0.012, 0, 0.011)), (0.25, 0.1, 1), 0.022, 0.0050, lambda t: s, seg=8, rseg=3)
    p, d = bulw(4.95, z_sd(4.95) + 0.36, 1); lathe(A, p, d, [(-0.004, 0.030), (0.006, 0.029), (0.010, 0.014), (0.045, 0.014), (0.047, 0.020), (0.075, 0.020), (0.078, 0.010)], C['brass'], 14); lathe(A, p + d * 0.060 + up * 0.016, up, [(0, 0.008), (0.022, 0.008), (0.024, 0.026), (0.034, 0.026), (0.036, 0.010)], C['red'], 12)

def bow_cap(x): return cap(min(x, XF)) + 0.004
RLX = 0.045                                                                           # the bow roller's axle, forward of the stem's head
def foredeck(A):
    """before the wheelhouse: the anchor winch with its chain up to the heavy roller over the stem between two horns, the bollards, a rope laid down, vents, the short rail over the bulwark"""
    if Q == 0: return
    hi = Q == 2; s, w, g, bl = C['steel'], C['white'], C['galv'], C['blue']; up = V((0, 0, 1)); zf = sdeck; fw = V((1, 0, 0)); zr_ = cap(XF) + 0.075; rx = XF + RLX
    for sg in (1, -1):                                          # the rail
        X = [12.72, 13.20, 13.70, 14.10, 14.42]; P = [cap_at(x, sg, 0.050) for x in X]; T = [P[0]] + [p + up * 0.27 for p in P] + [P[-1]]; sweep(A, bend(T, 0.10, 5) if hi else T, 0.0190, w, 12 if hi else 3)
        for p in (P[1:-1] if hi else P[2:3]): sweep(A, [p, p + up * 0.27], 0.0155, w, 10 if hi else 3)
        if hi: [lathe(A, p - up * 0.003, up, [(0, 0.040), (0.007, 0.040), (0.010, 0.021)], w, 14) for p in P]
    for sg in (1, -1): U_ = lambda x: inn(x, cap(x) - z_sd(x) - 0.05, WT_) - V((nrm(x, z_sd(x))[0], nrm(x, z_sd(x))[1], 0)) * 0.21; p = U_(13.50); q = U_(13.68) - U_(13.32); bollards(A, (p.x, sg * p.y, zf(p.x, p.y) - 0.002), (q.x, sg * q.y, 0), 0.24, 0.036, 0.105, bl)
    b = V((WINX, 0.0, zf(WINX, 0.05)))
    if not hi: abox(A, WINX - 0.20, WINX + 0.18, -0.28, 0.30, b.z - 0.02, b.z + 0.36, s); obb(A, (rx - 0.16, 0, zr_ - 0.03), (0.30, 0, 0.0), (0, 0.10, 0), up * 0.055, s, 0); return
    # the winch: its bed, the two side plates, the gypsy with the brake's wheel, the drums out on the shaft, the hydraulic motor
    ax = V((0, 1, 0)); ch = b + up * 0.245; obb(A, b + V((0, 0, 0.012)), (0.215, 0, 0), (0, 0.300, 0), up * 0.014, g, 0.004); bolts(A, [b + V((q * 0.185, r * 0.27, 0.026)) for q in (-1, 1) for r in (-1, 0, 1)], up, 'galv', 0.012)
    for y in (-0.135, 0.035, 0.150):
        for e in (0.007, -0.007): A.poly([b + V((x, y + e, z)) for x, z in [(-0.170, 0.020), (0.170, 0.020), (0.085, 0.240)] + [(0.085 * math.cos(t), 0.245 + 0.085 * math.sin(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(-0.085, 0.240)]], bl, (0, e, 0))
        E_ = [(-0.170, 0.020), (-0.085, 0.240)] + [(0.085 * math.cos(t), 0.245 + 0.085 * math.sin(t)) for t in [math.pi * k / 8 for k in range(7, 0, -1)]] + [(0.085, 0.240), (0.170, 0.020)]
        for (xa, za), (xb, zb) in zip(E_, E_[1:]): A.poly([b + V((xa, y - 0.007, za)), b + V((xa, y + 0.007, za)), b + V((xb, y + 0.007, zb)), b + V((xb, y - 0.007, zb))], bl, (za - zb, 0, xb - xa) if xb > xa else (-1, 0, 0.3))
    lathe(A, ch + V((0, -0.455, 0)), ax, [(0, 0.014), (0.004, 0.024), (0.850, 0.024), (0.854, 0.014)], s, 14)
    lathe(A, ch + V((0, -0.110, 0)), ax, [(0, 0.030), (0.004, 0.115), (0.020, 0.118), (0.034, 0.070), (0.064, 0.070), (0.078, 0.118), (0.094, 0.115), (0.098, 0.030)], g, 24)
    for y, sg in ((-0.170, -1), (0.185, 1)): lathe(A, ch + V((0, y, 0)), ax * sg, [(0, 0.092), (0.012, 0.090), (0.045, 0.062), (0.150, 0.058), (0.195, 0.066), (0.225, 0.090), (0.238, 0.090), (0.242, 0.020)], g, 22)
    lathe(A, b + V((-0.060, 0.060, 0.120)), ax, [(0, 0.052), (0.006, 0.058), (0.070, 0.058), (0.076, 0.050)], C['dark'], 18); lathe(A, b + V((-0.16, -0.185, 0.135)), (-0.7, 0, 0.7), [(0, 0.010), (0.110, 0.010), (0.112, 0.004)], s, 8); c = b + V((-0.16, -0.185, 0.135)) + V((-0.7, 0, 0.7)).normalized() * 0.105; F.atorus(A, c, (-0.7, 0, 0.7), 0.068, 0.0085, lambda t: C['red'], seg=20, rseg=7); [sweep(A, [c - V((0, 1, 0)) * (0.066 * math.sin(t)) - V((0.7, 0, 0.7)) * (0.066 * math.cos(t) * 0.99), c + V((0, 1, 0)) * (0.066 * math.sin(t)) + V((0.7, 0, 0.7)) * (0.066 * math.cos(t) * 0.99)], 0.0055, C['red'], 6) for t in (0.3, 1.87)]
    for k, y in enumerate((0.075, 0.110)): sweep(A, bend([b + V((-0.110, y, 0.120)), b + V((-0.200, y, 0.110)), b + V((-0.260, y + 0.02, 0.020)), b + V((-0.62, 0.32 + 0.03 * k, zf(12.56, 0.3) - b.z + 0.012))], 0.07, 4), 0.0110, C['black'], 7)
    # the chain: over the gypsy, up to the roller; down in its pipe
    gy = ch + V((0, -0.061, 0.084)); rol = V((rx, -0.004, zr_ + 0.052)); link_chain(A, gy + V((0.02, 0, 0)), rol + V((-0.02, 0, 0.006)), 0.055, g, 0.082, 0.0070); q = b + V((-0.250, -0.061, 0)); lathe(A, V((q.x, q.y, zf(q.x, 0) - 0.003)), up, [(0, 0.082), (0.008, 0.080), (0.060, 0.060), (0.066, 0.050), (0.040, 0.044)], s, 18, caps=False); A.poly([V((q.x + 0.046 * math.cos(t), q.y + 0.046 * math.sin(t), zf(q.x, 0) + 0.036)) for t in [2 * math.pi * k / 14 for k in range(14)]], C['cabin'], up); link_chain(A, gy + V((-0.100, 0, -0.030)), V((q.x, q.y, zf(q.x, 0) + 0.036)), 0.0, g, 0.082, 0.0070)
    # the roller over the stem: a shoe folded over the cap, two heavy cheeks drawn up to horns that keep the chain in, the roller, the stopper's pin
    XQ = 14.34; pq = V((XQ + 0.030, 0, sdeck(XQ + 0.03, 0))); hq = bow_cap(XQ + 0.03) - 0.022 - pq.z; [obb(A, pq + V((0, y, hq / 2)), (0.028, 0, 0), (0, 0.006, 0), up * (hq / 2), s, 0.002) for y in (-0.072, 0.072)]; obb(A, pq + up * 0.006, (0.060, 0, 0), (0, 0.120, 0), up * 0.007, s, 0.003); obb(A, pq + up * (hq * 0.55), (0.006, 0, 0), (0, 0.070, 0), up * 0.040, s, 0.002)
    poly = [(XQ, bow_cap(XQ) - 0.02), (14.70, bow_cap(14.70) - 0.02), (XF - 0.03, bow_cap(XF) - 0.03), (XF + 0.012, zr_ - 0.095)] + [(rx + 0.092 * math.sin(t), zr_ - 0.092 * math.cos(t)) for t in [math.pi * k / 7 * 0.62 for k in range(1, 8)]] + [(rx + 0.105, zr_ + 0.160), (rx + 0.090, zr_ + 0.200), (rx + 0.055, zr_ + 0.200), (rx - 0.010, zr_ + 0.100), (rx - 0.090, zr_ + 0.055), (14.66, bow_cap(14.66) + 0.105), (XQ, bow_cap(XQ) + 0.050)]
    for sg in (1, -1):
        F.prism_side(A, poly, min(sg * 0.078, sg * 0.090), max(sg * 0.078, sg * 0.090), s); lathe(A, (rx, sg * 0.090, zr_), (0, sg, 0), [(-0.001, 0.040), (0.008, 0.038), (0.010, 0.022), (0.022, 0.021), (0.024, 0.008)], g, 16)
        sweep(A, [(rx + 0.0725, sg * 0.084, zr_ + 0.200), (rx + 0.110, sg * 0.140, zr_ + 0.262), (rx + 0.120, sg * 0.190, zr_ + 0.285)], 0.0150, s, 12)
    lathe(A, (rx, -0.076, zr_), (0, 1, 0), [(0, 0.030), (0.002, 0.072), (0.012, 0.074), (0.052, 0.046), (0.100, 0.046), (0.140, 0.074), (0.150, 0.072), (0.152, 0.030)], C['rubber'], 22); lathe(A, (14.76, -0.110, bow_cap(14.76) + 0.082), (0, 1, 0), [(0, 0.014), (0.006, 0.010), (0.214, 0.010), (0.220, 0.014)], g, 10)
    n = 6; R_ = [[V((x, y, max(bow_cap(x) + 0.001, 0) - 0.0 * abs(y))) for y in (-0.078, 0.0, 0.078)] for x in [lerp(XQ, XF - 0.035, k / n) for k in range(n + 1)]]
    for r0, r1 in zip(R_, R_[1:]): [A.poly([r0[i], r0[i + 1], r1[i + 1], r1[i]], s, up) for i in (0, 1)]
    # the vents, a rope laid down, the light socket
    for x, y in ((12.86, -1.62), (13.92, 0.62)): F.mushroom_vent(A, V((x, y, zf(x, y))), w, r=0.062, h=0.24, seg=12)
    rope_coil(A, 12.98, -0.92, 0.225, 0.0140, 3.3, C['green'], zf)
# ---------- the rig: the boxed mast on the wheelhouse roof with its two platforms and the lights, the portal of square tube abaft it, the rail round the roof, the tripod mast aft with the ladder in its
# legs, the boom and the steadying sail, the flagstaff ----------
MZ0, MZ1 = ZRT + 0.045, 11.98                                    # the mast: its foot, the plate on its top
def mx_(z): return lerp(10.235, 9.950, (z - MZ0) / (MZ1 - MZ0))   # raked aft
def mh(z): t = max(0.0, (z - MZ0) / (MZ1 - MZ0)); return lerp(0.215, 0.070, t ** 0.92), lerp(0.170, 0.062, t ** 0.92)      # half its section along her and across
MX = 9.95; M_TOP = 12.15
def white_z(): return M_TOP + 0.10                               # the masthead light over it (12-20 m: rule 23, 225 degrees forward)
FISH = (10.84, 11.90); FARM = 0.560                              # the fishing lights: the white, the red over it (rule 26); how far before MX they stand
RAD_P = (10.985, 9.34)                                           # the open array's plate: x, its top
LAMP_X = 11.70                                                   # the side lights on the walls under the brim
def lamp_y(sg): return sg * (h_y(LAMP_X) + 0.070)
def h_y(x): return interp([(HX[2], hy(HX[2])), (HX[3], hy(HX[3]))], x)
def lamp_z(): return 8.195
GX = 9.600; GY = 1.45; GZ = ZRT + 1.02                           # the portal: where along her, its legs out from the middle, its beam's middle
AM = (0.700, 0.0); AM_TOP = 12.0; BOOM_Z = 7.46; BOOM_X = -1.98   # the mast aft, the boom's height and its after end
STERN_L = (cap_at(0.02, 1).x - 0.070, -0.45, z_sd(0.3) + RAIL_H + 0.105)     # the stern light on the rail over the transom
POLE = (cap_at(0.02, 1).x - 0.046, 1.40); POLE_H = 1.95          # the flagstaff strapped to the rail over the transom: its height over the cap
def pole_top(): return (POLE[0] - 0.12, POLE[1], cap(0.05) + 0.04 + POLE_H)
def clampring(A, c, ax, r, m, h=0.026): lathe(A, V(c) - V(ax).normalized() * h / 2, ax, [(0, r + 0.001), (0.002, r + 0.006), (h - 0.002, r + 0.006), (h, r + 0.001)], m, 16); return
def wire(A, a, b, m=None, r=0.0036, sag=0.0, n=1):
    a, b = V(a), V(b); sweep(A, [a.lerp(b, k / n) - V((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)], r, m or C['steel'], 5 if n == 1 else 6)
def stay(A, a, b):
    """a wire stay from a down to b: the thimble's sleeve at the top, the turnbuckle and its fork at the foot"""
    a, b = V(a), V(b); d = (a - b).normalized(); wire(A, a, b + d * 0.24); lathe(A, a - d * 0.085, d, [(0, 0.0065), (0.070, 0.0075)], C['steel'], 7)
    lathe(A, b + d * 0.034, d, [(0, 0.0065), (0.050, 0.0065), (0.052, 0.0115), (0.175, 0.0115), (0.177, 0.0065), (0.235, 0.0060)], C['steel'], 8); u = d.cross(V((0, 1, 0))).normalized(); [obb(A, b + d * 0.020 + d.cross(u) * (0.008 * e), u * 0.010, d * 0.028, d.cross(u) * 0.0025, C['steel'], 0.001) for e in (1, -1)]
def rblock(A, c, d, m, r=0.030, n=1):
    """a rope block: n sheaves between their cheeks, hanging from c along d (its sheaves turn athwart)"""
    c, d = V(c), V(d).normalized(); e = V((0, 1, 0)); e = (e - d * e.dot(d)).normalized(); w = d.cross(e); q = c + d * (r * 1.6); F.atorus(A, c + d * 0.010, w, 0.010, 0.0035, lambda t: C['steel'], seg=12, rseg=5)
    for k in range(n + 1): o = e * ((k - n / 2) * 0.016); obb(A, q + o, w * (r * 0.72), d * (r * 1.25), e * 0.0022, m, 0.001)
    lathe(A, q - e * (0.008 * n), e, [(0, r * 0.95), (0.004, r * 0.72), (0.016 * n - 0.004, r * 0.72), (0.016 * n, r * 0.95)], C['dark'], 14); return q
def strut(A, a, b, w, t, m, up=(0, 0, 1)):
    """a box section between two points: w broad across, t the other way"""
    a, b = V(a), V(b); d = b - a; s_ = d.cross(V(up)).normalized(); u = s_.cross(d).normalized(); obb(A, (a + b) / 2, d / 2, s_ * (w / 2), u * (t / 2), m, 0.004)
def baseplate(A, c, wx, wy, m, n='galv'):
    """a welded foot of plate on the roof, bolted in its corners"""
    c = V(c); obb(A, c + V((0, 0, 0.004)), (wx, 0, 0), (0, wy, 0), (0, 0, 0.008), m, 0.003); bolts(A, [c + V((sx * (wx - 0.028), sy * (wy - 0.028), 0.012)) for sx in (1, -1) for sy in (1, -1)], (0, 0, 1), n, 0.0085)

def side_lights(A):
    """the side lights on the walls under the brim, red to port and green to starboard, each on its board"""
    if not Q: return
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])): F.side_lantern(A, V((LAMP_X, lamp_y(sg), lamp_z())), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])

def wing(A, z, xs, m):
    """a platform on the mast: a plate with a folded keel under it, deep at the mast and thin at its tip. xs: [(x, half its width, how deep)]"""
    P = [[(x, w, z), (x, w, z - 0.030), (x, w * 0.45, z - max(d, 0.036)), (x, -w * 0.45, z - max(d, 0.036)), (x, -w, z - 0.030), (x, -w, z)] for x, w, d in xs]; F.loft(A, P, lambda i: m, cap0=True, cap1=True)
def fore_mast(A):
    """the mast: a box of plate raked aft, tapering, on a bolted foot; the lower platform forward for the open array, the upper one aft with a satellite compass and floodlights, the shield-shaped plate on the
    top with the masthead light; the fishing lights on arms, rungs up its port side, the cables down its after side"""
    hi = Q == 2; m, g, s, w = C['mast'], C['galv'], C['steel'], C['white']; up = V((0, 0, 1)); fw = V((1, 0, 0))
    def ring(z, o=0.0): a, b = mh(z); a += o; b += o; x = mx_(z); c = min(0.030, b * 0.35); return [(x + p, q, z) for p, q in ((a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c))]
    F.loft(A, [ring(z) for z in ([MZ0 - 0.02, 9.0, 9.6, 10.4, 11.2, MZ1] if hi else [MZ0 - 0.02, MZ1])], lambda i: m, cap0=False, cap1=True)
    if not Q: obox(A, (10.80, 0, RAD_P[1] - 0.06), (0.48, 0, 0), (0, 0.24, 0), up * 0.06, m); obox(A, (9.98, 0, MZ1), (0.24, 0, 0), (0, 0.28, 0), up * 0.05, m); return
    xm = mx_(9.2) + mh(9.2)[0]; wing(A, RAD_P[1], [(mx_(9.3), 0.150, 0.46), (xm + 0.04, 0.205, 0.42), (xm + 0.34, 0.285, 0.21), (RAD_P[0] + 0.26, 0.275, 0.060), (RAD_P[0] + 0.33, 0.225, 0.040)], m)
    zu = 10.42; xa = mx_(zu) - mh(zu)[0]; wing(A, zu, [(mx_(zu), 0.100, 0.34), (xa - 0.02, 0.150, 0.31), (xa - 0.22, 0.250, 0.17), (xa - 0.50, 0.245, 0.055), (xa - 0.56, 0.200, 0.040)], m)
    # the top: a shield of plate on its folded keels
    T = [(0.33, 0.12), (0.33, -0.12), (0.10, -0.36), (-0.24, -0.33), (-0.31, -0.20), (-0.31, 0.20), (-0.24, 0.33), (0.10, 0.36)]; cx = MX; a, b = mh(MZ1 - 0.25)
    B = [(a if x > 0 else -a, max(-b, min(b, y))) for x, y in T]; R_ = [[(mx_(MZ1 - 0.25) + x, y, MZ1 - 0.25) for x, y in B], [(cx + x * 0.98, y * 0.98, MZ1 + 0.005) for x, y in T], [(cx + x, y, MZ1 + 0.012) for x, y in T], [(cx + x, y, MZ1 + 0.040) for x, y in T]]; F.loft(A, R_, lambda i: m, cap0=False, cap1=True)
    zt = MZ1 + 0.040; F.allround_lantern(A, (MX, 0, white_z()), C['lampW'], C['frame'], R=0.040, H=0.08); sweep(A, [(MX, 0, zt - 0.002), (MX, 0, white_z() - 0.045)], 0.020, s, 10 if hi else 3)
    for z, k in zip(FISH, 'WR'):
        p = V((MX + FARM, 0, z)); F.allround_lantern(A, p, C['lamp' + k], C['frame'], R=0.035, H=0.07); q = V((mx_(z) + mh(z)[0] - 0.004, 0, z - 0.080)); (strut(A, q, p + V((0.035, 0, -0.080)), 0.060, 0.010, m) if hi else obox(A, (q + p - up * 0.080) / 2, (p - q) / 2, (0, 0.03, 0), up * 0.005, m))
        if hi: strut(A, q - up * 0.13, p + V((-0.03, 0, -0.086)), 0.030, 0.008, m); sweep(A, [p - up * 0.076, p - up * 0.030], 0.016, s, 10)
    if not hi: return
    # its foot, the access plate low on its after side and the one higher up, the rungs to port
    c = V((mx_(MZ0), 0, crown(10.2, 0) - 0.002)); baseplate(A, c, 0.30, 0.25, m)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): d = V((sx, sy, 0)); a, b = mh(MZ0); o = c + d * (a if sx else b); t = V((-d.y, d.x, 0)) * 0.004; [A.poly([o + d * p + up * q + t * e for p, q in ((-0.004, 0.012), (0.075, 0.012), (0.075, 0.024), (-0.006, 0.130))], m, t * e) for e in (1, -1)]; A.poly([o + d * 0.075 + up * 0.024 + t, o + d * 0.075 + up * 0.024 - t, o - d * 0.006 + up * 0.130 - t, o - d * 0.006 + up * 0.130 + t], m, d + up)
    for z0, z1, k in ((8.86, 9.12, 0.62), (9.62, 10.02, 0.60)):
        zc = (z0 + z1) / 2; f = lambda z, y: V((mx_(z) - mh(z)[0] - 0.001, y, z)); wd = mh(zc)[1] * k; u = (f(z1, 0) - f(z0, 0)) / 2; n = V((-u.z, 0, u.x)).normalized(); n = n if n.x < 0 else -n; obb(A, f(zc, 0) + n * 0.003, u, (0, wd, 0), n * 0.003, m, 0.002); screws(A, [f(lerp(z0, z1, t), sy * (wd - 0.014)) + n * 0.006 for t in (0.08, 0.36, 0.64, 0.92) for sy in (1, -1)], n, 0.0062)
    for i in range(9): z = 8.98 + 0.31 * i; b = mh(z)[1] - 0.004; x = mx_(z); sweep(A, bend([(x - 0.13, b, z), (x - 0.13, b + 0.085, z), (x + 0.13, b + 0.085, z), (x + 0.13, b, z)], 0.028, 4), 0.0095, s, 7)
    # the open array's bolted plate; on the upper wing the satellite compass on its three-armed foot and two floodlights aft; on the top the wind vane, the GPS and a small whip
    bolts(A, [V((RAD_P[0] + a, b, RAD_P[1])) for a in (-0.14, 0.14) for b in (-0.11, 0.11)], up, 'steel', 0.008)
    o = V((xa - 0.27, 0, zu)); lathe(A, o, up, [(0, 0.045), (0.008, 0.044), (0.012, 0.022), (0.085, 0.020)], w, 16)
    for k in range(3): a = 2 * math.pi * k / 3 + math.pi; d = V((math.cos(a), math.sin(a), 0)); sweep(A, [o + up * 0.092, o + d * 0.135 + up * 0.112], 0.0165, w, 9); lathe(A, o + d * 0.150 + up * 0.095, up, [(0, 0.030), (0.006, 0.052), (0.028, 0.055), (0.044, 0.042), (0.050, 0.004)], w, 18)
    for sg in (1, -1): p = V((xa - 0.47, sg * 0.185, zu + 0.075)); flood(A, p, (-1, 0.12 * sg, -1.0), C, post=zu, w=0.100, h=0.052, dep=0.040)
    for sg in (1, -1): p = V((RAD_P[0] + 0.02, sg * 0.36, RAD_P[1] - 0.045)); flood(A, p, (1, 0.18 * sg, -0.75), C, post=None, w=0.095, h=0.055, dep=0.042); obb(A, p + V((-0.02, -sg * 0.075, 0.056)), (0.020, 0, 0), (0, 0.095, 0), up * 0.004, g, 0.001)
    q = V((MX - 0.20, 0.22, zt)); sweep(A, [q, q + up * 0.12], 0.0085, s, 8); obb(A, q + V((0.030, 0, 0.125)), (0.075, 0, 0), (0, 0.004, 0), up * 0.005, C['black'], 0.001); obb(A, q + V((-0.030, 0, 0.135)), (0.028, 0, 0), (0, 0.0025, 0), up * 0.026, C['black'], 0.001); [lathe(A, q + V((0.035 * math.cos(a), 0.035 * math.sin(a), 0.085)), up, [(0, 0.004), (0.004, 0.014), (0.022, 0.016), (0.024, 0.004)], C['black'], 9) for a in (0.4, 2.5, 4.6)]; [sweep(A, [q + up * 0.097, q + V((0.033 * math.cos(a), 0.033 * math.sin(a), 0.097))], 0.0025, C['black'], 4) for a in (0.4, 2.5, 4.6)]
    F.gps(A, V((MX - 0.18, -0.20, zt)), w, r=0.045, h=0.06, m_post=s); F.gps(A, V((MX + 0.16, 0.18, zt)), w, r=0.040, h=0.05, m_post=s)
    # the cables down its after side in their straps, and through the gland
    f = lambda z, y, o=0.0: V((mx_(z) - mh(z)[0] - 0.009 - o, y, z))
    for y, z1 in ((0.022, 11.60), (0.006, 11.60), (-0.010, 10.02), (-0.026, 11.60)): Z = [z for z in (z1, 10.75, 10.20, 9.50, 8.95) if z <= z1]; sweep(A, [f(z, y * (mh(z)[1] / 0.12), 0.008 if 8.8 < z < 10.1 else 0.0) for z in Z] + [V((mx_(8.75) - 0.30, y - 0.16, ZRT + 0.13)), V((mx_(8.75) - 0.33, y - 0.17, ZRT + 0.03))], 0.0065, C['black'], 6)
    for z in (11.15, 10.68, 10.14, 9.40, 9.20): obb(A, f(z, 0.0, 0.002 if z > 10.1 else 0.010), (0.010, 0, 0), (0, 0.034, 0), up * 0.007, C['black'], 0.001)
    lathe(A, (mx_(8.75) - 0.33, -0.172, crown(9.9, 0) - 0.002), up, [(0, 0.055), (0.012, 0.053), (0.040, 0.032)], C['black'], 14)

def portal(A):
    """the portal of square tube across the roof abaft the mast: two legs with their feet, the deep beam with sloping ends, what stands on it: a television's dome, whips, floodlights, a loudhailer"""
    hi = Q == 2; m, g, s, w = C['mast'], C['galv'], C['steel'], C['white']; up = V((0, 0, 1))
    if not Q: obox(A, (GX, 0, GZ), (0.05, 0, 0), (0, GY + 0.05, 0), up * 0.08, m); [obox(A, (GX, sg * GY, (GZ + ZRT) / 2), (0.05, 0, 0), (0, 0.05, 0), up * (GZ - ZRT) / 2, m) for sg in (1, -1)]; return
    P = [(-GY - 0.30, GZ + 0.085), (-GY - 0.30, GZ + 0.030), (-GY - 0.055, GZ - 0.085), (GY + 0.055, GZ - 0.085), (GY + 0.30, GZ + 0.030), (GY + 0.30, GZ + 0.085)]
    F.loft(A, [[(GX + dx, y * k, lerp(GZ, z, k)) for y, z in P] for dx, k in (((-0.055, 0.998), (-0.050, 1.0), (0.050, 1.0), (0.055, 0.998)) if hi else ((-0.052, 1.0), (0.052, 1.0)))], lambda i: m, cap0=True, cap1=True)
    for sg in (1, -1):
        z0 = crown(GX, GY); (obb if hi else obox)(A, (GX, sg * GY, (z0 + GZ - 0.08) / 2), (0.050, 0, 0), (0, 0.055, 0), up * ((GZ - 0.08 - z0) / 2), m, *((0.006,) if hi else ()))
        if hi: baseplate(A, (GX, sg * GY, z0 - 0.002), 0.115, 0.120, m); strut(A, (GX, sg * (GY - 0.045), GZ - 0.34), (GX, sg * (GY - 0.34), GZ - 0.075), 0.050, 0.040, m, up=(1, 0, 0)); strut(A, (GX + 0.045, sg * GY, z0 + 0.55), (GX + 0.42, sg * GY, crown(GX + 0.4, GY) + 0.006), 0.045, 0.035, m, up=(0, 1, 0)); baseplate(A, (GX + 0.43, sg * GY, z0 - 0.003), 0.055, 0.055, m)
    zt = GZ + 0.085
    if not hi: lathe(A, (GX, -1.02, zt + 0.02), up, [(0, 0.10), (0.06, 0.17), (0.20, 0.17), (0.32, 0.02)], w, 6); return
    for sg in (1, -1): obb(A, (GX, sg * (GY + 0.302), GZ + 0.057), (0.045, 0, 0), (0, 0.003, 0), up * 0.024, m, 0.002)
    c = V((GX, -1.02, zt)); lathe(A, c, up, [(-0.004, 0.075), (0.012, 0.073), (0.018, 0.045), (0.060, 0.045), (0.066, 0.165), (0.090, 0.180), (0.200, 0.180), (0.265, 0.150), (0.310, 0.090), (0.330, 0.004)], w, 26)
    for y, l, r in ((-1.66, 2.35, 0.0150), (1.66, 2.20, 0.0150), (1.12, 1.55, 0.0125), (-0.52, 1.30, 0.0110)): F.whip(A, (GX, y, zt - 0.004), l, w, r0=r, r1=r * 0.36, m_foot=s, seg=10); lathe(A, (GX, y, zt - 0.002), up, [(0, 0.034), (0.010, 0.033), (0.014, 0.020), (0.085, 0.019), (0.090, 0.014)], s, 14)
    for y, h_, r in ((0.74, 0.30, 0.040), (0.92, 0.42, 0.036)): lathe(A, (GX, y, zt - 0.002), up, [(0, 0.030), (0.008, 0.029), (0.012, 0.014), (h_, 0.013)], s, 12); lathe(A, (GX, y, zt + h_ - 0.004), up, [(0, 0.018), (0.004, r), (0.020, r * 1.06), (0.040, r * 0.7), (0.046, 0.003)], w, 18)
    for y, d in ((-1.30, (-1, -0.12, -0.85)), (1.30, (-1, 0.12, -0.85)), (0.22, (-1, 0, -0.85))): flood(A, V((GX - 0.115, y, GZ + 0.005)), d, C, post=None, w=0.105, h=0.060, dep=0.042); obb(A, (GX - 0.090, y, GZ + 0.071), (0.045, 0, 0), (0, 0.018, 0), up * 0.004, g, 0.001)
    p = V((GX - 0.055, -0.24, GZ)); obb(A, p + V((-0.020, 0, 0.0)), (0.022, 0, 0), (0, 0.014, 0), up * 0.030, s, 0.003); lathe(A, p + V((-0.030, 0, 0)), (-1, 0, -0.15), [(0, 0.024), (0.05, 0.030), (0.075, 0.036), (0.150, 0.080), (0.158, 0.084), (0.150, 0.074), (0.085, 0.030), (0.080, 0.002)], w, 20, caps=False)
    # the cables along it and down the starboard leg
    for k in (0, 1, 2): sweep(A, bend([V((GX - 0.060, 1.25 - 0.5 * k, GZ - 0.045 + 0.016 * k)), V((GX - 0.060, -GY + 0.02 - 0.014 * k, GZ - 0.045 + 0.016 * k)), V((GX - 0.060, -GY + 0.02 - 0.014 * k, ZRT + 0.10)), V((GX - 0.10, -GY + 0.08, ZRT + 0.045))], 0.04, 4), 0.0060, C['black'], 6)
    [obb(A, (GX - 0.056, y, GZ - 0.030), (0.008, 0, 0), (0, 0.007, 0), up * 0.030, C['black'], 0.001) for y in (0.9, 0.35, -0.15, -0.75, -1.2)]; [obb(A, (GX - 0.056, -GY + 0.006, z), (0.008, 0, 0), (0, 0.026, 0), up * 0.007, C['black'], 0.001) for z in (9.35, 9.0, 8.78)]

def on_roof(A):
    """on the wheelhouse's roof: the rail round its front and sides, the searchlight on it, the floodlights on its posts, the horns, the escape hatch, the vents; the cradles' beds under the rafts"""
    hi = Q == 2; s, w, g = C['steel'], C['white'], C['galv']; up = V((0, 0, 1)); R = lambda x, y: V((x, y, crown(x, y) - 0.002)); h = 0.62
    if not Q: return
    O = offset_poly(roof_plan(WR), 0.02); fr = [V((*p, 0)) for p in O if p[0] > 11.0]; a = V((*O[1], 0)); xs = 10.72; e0 = lerp(a.y, fr[0].y, (xs - a.x) / (fr[0].x - a.x)); pts = [V((xs, e0, 0))] + fr + [V((xs, -e0, 0))]; at = lambda p: R(p.x, p.y)
    P = [at(p) for p in pts]
    for f, r in ((1.0, 0.0205), (0.54, 0.0145)): T = ([P[0]] if f == 1 else []) + [p + up * h * f for p in P] + ([P[-1]] if f == 1 else []); sweep(A, bend(T, 0.16, 7) if hi else T, r, w, (12 if f == 1 else 8) if hi else 3)
    ps = [P[1], P[2], P[2].lerp(P[3], 0.5), P[3] + V((0.0, 0.10, 0)), P[3].lerp(P[4], 0.5), P[4] - V((0.0, 0.10, 0)), P[4].lerp(P[5], 0.5), P[5], P[6]]
    for p in ps: p = R(p.x, p.y); sweep(A, [p, p + up * h], 0.0170, w, 10 if hi else 3); hi and (lathe(A, p, up, [(0, 0.042), (0.010, 0.039)], w, 14), bolts(A, [p + V((0.031 * math.cos(q), 0.031 * math.sin(q), 0.007)) for q in (0.6, 2.7, 4.8)], up, 'steel', 0.005))
    if hi: [lathe(A, p, up, [(0, 0.044), (0.010, 0.041)], w, 14) for p in (P[0], P[-1])]
    # the searchlight amidships on its stand before the rail's middle post
    c = R(12.05, 0.0)
    if not hi: lathe(A, c + V((-0.08, 0, 0.72)), (1, 0, 0), [(0, 0.05), (0.03, 0.11), (0.20, 0.12), (0.201, 0.01)], C['dark'], 6); sweep(A, [c, c + up * 0.62], 0.035, w, 4); return
    lathe(A, c, up, [(0, 0.095), (0.012, 0.093), (0.018, 0.045), (0.560, 0.043), (0.566, 0.070), (0.600, 0.072), (0.615, 0.056)], w, 20); hc = c + up * 0.745; [obb(A, hc + V((0, 0.128 * e, -0.052)), (0.026, 0, 0), (0, 0.006, 0), up * 0.082, C['mast'], 0.004) for e in (1, -1)]; obb(A, c + up * 0.614, (0.028, 0, 0), (0, 0.134, 0), up * 0.008, C['mast'], 0.003)
    lathe(A, hc - V((0.115, 0, 0.0)), (1, 0, -0.08), [(0, 0.034), (0.012, 0.072), (0.055, 0.100), (0.180, 0.112), (0.225, 0.114), (0.232, 0.108), (0.225, 0.098)], C['dark'], 26); lathe(A, hc + V((0.104, 0, -0.008)), (1, 0, -0.08), [(0, 0.099), (0.003, 0.070), (0.005, 0.002)], C['lens'], 24)
    for e in (1, -1):                                           # the floodlights over the foredeck on the rail's posts, the horns under them
        q = R(P[3].x, e * 1.02) + up * (h + 0.085); flood(A, q, (1, 0.10 * e, -0.7), C, post=q.z - 0.085, w=0.120, h=0.065, dep=0.045)
    q = R(12.14, 0.52); obb(A, q + up * 0.024, (0.030, 0, 0), (0, 0.055, 0), up * 0.028, s, 0.006); [horn(A, q + V((-0.02, y_, 0.072)), l_, C['chrome']) for y_, l_ in ((-0.032, 0.34), (0.032, 0.26))]
    # the escape hatch with its wheel, the vents, the lashing eyes, the beds for the cradles
    c = R(11.35, 1.32); L = lambda g_, z: [(x, y, z) for x, y in rr(c.x, c.y, 0.62 - 2 * g_, 0.62 - 2 * g_, 0.08, 4)]; F.loft(A, [L(0.030, c.z - 0.03), L(0.030, c.z + 0.090), L(0.0, c.z + 0.090), L(0.0, c.z + 0.118), L(0.010, c.z + 0.126)], lambda i: w, cap0=False, cap1=True); [obb(A, (c.x - 0.33, c.y + d, c.z + 0.100), (0.050, 0, 0), (0, 0.022, 0), up * 0.012, s, 0.004) for d in (-0.17, 0.17)]; obb(A, (c.x + 0.24, c.y, c.z + 0.140), (0.012, 0, 0), (0, 0.075, 0), up * 0.006, s, 0.003); [obb(A, (c.x + 0.24, c.y + d, c.z + 0.130), (0.010, 0, 0), (0, 0.006, 0), up * 0.010, s, 0.001) for d in (-0.06, 0.06)]
    [F.mushroom_vent(A, R(x_, y_), w, r=r_, h=h_, seg=12) for x_, y_, r_, h_ in ((11.20, -0.62, 0.062, 0.20), (10.82, -1.95, 0.050, 0.16), (10.85, 0.62, 0.050, 0.16))]
    for sg in (1, -1):
        for dx in (-0.42, 0.42): c = R(RAFT[0] + dx, sg * RAFT[1]); obb(A, V((c.x, c.y, c.z + 0.004)), (0.045, 0, 0), (0, 0.40, 0), (0, 0, 0.010), g, 0.003)
        for x_, y_ in ((RAFT[0] - 0.36, 2.58), (RAFT[0] + 0.36, 2.58)): c = R(x_, sg * y_); lathe(A, c, up, [(0, 0.032), (0.006, 0.029)], s, 12); F.atorus(A, c + up * 0.020, (0, 1, 0), 0.016, 0.005, lambda q_: s, seg=9, rseg=4)
RAFT = (9.99, 2.05)                                               # the liferafts' cradles, one a side by the edge so that they float free
def raft_z(): return crown(*RAFT) + 0.013

def am(z): return V((AM[0], AM[1], z))
def am_r(z): return lerp(0.092, 0.050, ss(7.5, AM_TOP, z))
def after_mast(A):
    """the tripod mast aft: a tube from the shelter deck, a ladder of two stiles with its rungs as the one leg, a single tube as the other, the crosspiece on its head; the boom out over the transom with its
    topping lift, sheet and halyards; wires from the head to the bulwarks"""
    hi = Q == 2; m, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); zd = sdeck(*AM); zl = 10.30
    lathe(A, am(0), up, [(zd - 0.004, am_r(zd))] + ([(z, am_r(z)) for z in (7.5, 8.6, 9.6, 10.6, 11.4)] if hi else [(9.0, am_r(9.0))] if Q else []) + [(AM_TOP - 0.006, am_r(AM_TOP)), (AM_TOP, am_r(AM_TOP) - 0.008)], m, 20 if hi else 6 if Q else 4)
    F_ = [V((1.86, -0.60, 0)), V((1.80, -0.96, 0))]; F_ = [V((p.x, p.y, sdeck(p.x, p.y))) for p in F_]; H_ = [am(zl) + V((0.045, 0.02, 0)), am(zl - 0.02) + V((0.02, -0.13, 0))]; pl = V((1.80, 0.78, sdeck(1.80, 0.78))); ph = am(zl) + V((0.04, 0.05, 0))
    [sweep(A, [a, b], 0.030, m, 12 if hi else 3) for a, b in zip(F_, H_)]; sweep(A, [pl, ph], 0.038, m, 14 if hi else 3); sweep(A, [am(BOOM_Z), V((BOOM_X, 0, BOOM_Z + 0.07))], 0.046, m, 14 if hi else 4)
    if Q: F.stern_lantern(A, STERN_L, (-1, 0, 0), C['lampW'], C['frame'], R=0.034, H=0.06)
    px, py = POLE; pt = pole_top(); z0 = cap(0.05) + 0.02
    if Q: sweep(A, [(px, py, z0), pt[:2] + (pt[2] - 0.02,)], 0.0145, C['wood'], 10 if hi else 3)
    if not hi: return
    n = 11
    for i in range(1, n): t = i / (n + 0.35); a, b = F_[0].lerp(H_[0], t), F_[1].lerp(H_[1], t); sweep(A, [a, b], 0.0125, m, 8)
    for p, r in ((F_[0], 0.030), (F_[1], 0.030), (pl, 0.038)): lathe(A, p - up * 0.004, up, [(0, r + 0.052), (0.010, r + 0.050), (0.014, r + 0.004)], m, 18); bolts(A, [p + V(((r + 0.030) * math.cos(q), (r + 0.030) * math.sin(q), 0.006)) for q in (0.5, 2.0, 3.6, 5.2)], up, 'galv', 0.008)
    lathe(A, am(zd - 0.004), up, [(0, 0.200), (0.014, 0.198), (0.020, 0.110), (0.060, 0.094)], m, 26); bolts(A, [am(zd + 0.010) + V((0.160 * math.cos(q), 0.160 * math.sin(q), 0)) for q in [math.pi * k / 4 + 0.2 for k in range(8)]], up, 'galv', 0.011)
    for k in range(4): a = math.pi * k / 2 + 0.58; d = V((math.cos(a), math.sin(a), 0)); t = V((-d.y, d.x, 0)) * 0.005; o = am(zd); [A.poly([o + d * p + up * q + t * e for p, q in ((0.085, 0.016), (0.175, 0.016), (0.175, 0.030), (0.085, 0.190))], m, t * e) for e in (1, -1)]; A.poly([o + d * 0.175 + up * 0.030 + t, o + d * 0.175 + up * 0.030 - t, o + d * 0.085 + up * 0.190 - t, o + d * 0.085 + up * 0.190 + t], m, d + up)
    clampring(A, am(zl), up, am_r(zl), m, 0.16); sweep(A, [am(AM_TOP - 0.05) + V((0, -0.40, 0)), am(AM_TOP - 0.05) + V((0, 0.40, 0))], 0.022, m, 10); [lathe(A, am(AM_TOP - 0.05) + V((0, 0.398 * e, 0)), (0, e, 0), [(0, 0.023), (0.006, 0.023), (0.010, 0.012)], C['black'], 12) for e in (1, -1)]; [strut(A, am(AM_TOP - 0.05) + V((0, 0.30 * e, -0.012)), am(AM_TOP - 0.34) + V((0, 0.045 * e, 0)), 0.026, 0.012, m, up=(1, 0, 0)) for e in (1, -1)]; lathe(A, am(AM_TOP) - up * 0.002, up, [(0, 0.052), (0.014, 0.052), (0.026, 0.020)], m, 18)
    # the boom's gooseneck, its end cap; the topping lift and the sheet with their blocks; the halyards made fast on two cleats
    for z in (BOOM_Z - 0.055, BOOM_Z + 0.055): clampring(A, am(z), up, am_r(z), g, 0.024)
    lathe(A, am(BOOM_Z) - V((0.115, 0, 0.075)), up, [(0, 0.013), (0.150, 0.013)], s, 10); e_ = V((BOOM_X, 0, BOOM_Z + 0.07)); lathe(A, e_, (-1, 0, 0), [(-0.050, 0.047), (-0.046, 0.053), (0.004, 0.053), (0.012, 0.030)], g, 16); clampring(A, e_ + V((0.14, 0, 0)), (1, 0, 0), 0.046, g, 0.026)
    q = e_ + V((0.14, 0, 0)); wire(A, q + up * 0.052, am(AM_TOP - 0.12) - V((0.055, 0, 0)), C['green'], 0.0065); b = V((cap_at(0.02, 1).x, 0.05, z_sd(0.3) + RAIL_H)); rblock(A, q - up * 0.052, (0.55, 0, -1), C['alu'], 0.038, 1); [wire(A, q + V((0.045, o, -0.13)), b + V((0, o, 0.030)), C['green'], 0.0065) for o in (-0.006, 0.010)]; clampring(A, b, (0, 1, 0), 0.0245, s, 0.030); F.atorus(A, b + up * 0.034, (0, 1, 0), 0.016, 0.005, lambda a: s, seg=12, rseg=5)
    for k, y in enumerate((0.085, -0.085)): top = AM_TOP - 0.16 - 0.45 * k; wire(A, am(top - 0.10) + V((0.0, y * 0.75, 0)), am(8.28) + V((0, y * 1.12, 0)), C['green'], 0.0065, 0.004, 3); F.cleat(A, am(8.22) + V((0, y * 0.93, 0)), (0, 1 if y > 0 else -1, 0), (0, 0, 1), 0.16, g); rblock(A, am(top) + V((0.0, y * 0.75, 0)), (0, 0, -1), C['alu'], 0.032, 1); clampring(A, am(top + 0.02), up, am_r(top), g, 0.026)
    for e in (1, -1): x = 1.30; p = cap_at(x, e) + V((0, e * 0.010, 0.030)); stay(A, am(AM_TOP - 0.22) + V((0.02, 0.045 * e, 0)), p); obb(A, p - up * 0.018, (0.036, 0, 0), (0, 0.006, 0), up * 0.030, s, 0.002); obb(A, p - up * 0.036, (0.050, 0, 0), (0, 0.030, 0), up * 0.005, s, 0.002)
    # the floodlight over the after deck, its cable; the stern light's bracket on the rail; the flagstaff's straps, its truck, the cleat for the line
    q = am(9.35); flood(A, q + V((0.0, -0.17, 0)), (0.6, -1, -1.1), C, post=None, w=0.110, h=0.060, dep=0.042); obb(A, q + V((0, -0.105, 0.0)), (0.014, 0, 0), (0, 0.040, 0), up * 0.006, g, 0.001); f = lambda z: am(z) + V((am_r(z) * 0.62, -am_r(z) * 0.62 - 0.012, 0)); sweep(A, [q + V((0.02, -0.12, -0.02)), f(9.10), f(8.4), f(7.4), f(zd + 0.36)] + [am(zd + 0.060) + V((0.235, -0.235, 0)), am(zd) + V((0.245, -0.245, 0))], 0.0075, C['black'], 6); lathe(A, am(zd - 0.004) + V((0.244, -0.244, 0)), up, [(0, 0.038), (0.010, 0.036), (0.034, 0.018)], C['black'], 14); [clampring(A, am(z), up, am_r(z) + 0.003, C['black'], 0.012) for z in (9.05, 8.60, 6.9)]
    x, y, z = STERN_L; rz = z_sd(0.3) + RAIL_H; xr = cap_at(0.02, 1).x; clampring(A, (xr, y, rz), (0, 1, 0), 0.0245, s, 0.034); obb(A, ((x + xr) / 2 + 0.004, y, rz + 0.034), ((xr - x) / 2 + 0.030, 0, 0), (0, 0.030, 0), up * 0.004, s, 0.002); sweep(A, [(x, y, rz + 0.034), (x, y, z - 0.032)], 0.013, s, 10); yp = -0.95 + 0.026; sweep(A, bend([(x + 0.03, y, z - 0.02), (x + 0.050, y - 0.045, rz + 0.030), (xr + 0.014, y - 0.075, rz - 0.024), (xr + 0.014, yp, rz - 0.024), (xr + 0.004, yp, rz - 0.090), (xr + 0.002, yp, cap(0.05) + 0.012)], 0.025, 3), 0.0055, C['black'], 6); [clampring(A, (xr, yy, rz), (0, 1, 0), 0.0245, C['black'], 0.010) for yy in (y - 0.14, y - 0.36)]
    lathe(A, (px, py, z0 - 0.018), up, [(0, 0.022), (0.090, 0.022), (0.094, 0.015)], s, 14); obb(A, (px + 0.020, py, z0 + 0.010), (0.022, 0, 0), (0, 0.016, 0), up * 0.014, s, 0.002); zr_ = z_sd(0.3) + RAIL_H; t = (zr_ - z0) / (pt[2] - z0); xq = lerp(px, pt[0], t); obb(A, ((xq + xr) / 2, py, zr_), ((xr - xq) / 2 + 0.012, 0, 0), (0, 0.020, 0), up * 0.010, s, 0.003); clampring(A, (xq, py, zr_), up, 0.0145, s, 0.026); lathe(A, (pt[0], py, pt[2] - 0.022), up, [(0, 0.015), (0.004, 0.026), (0.018, 0.028), (0.030, 0.017), (0.034, 0.002)], C['wood'], 14); lathe(A, (lerp(px, pt[0], 0.42), py + 0.010, lerp(z0, pt[2], 0.42)), (0, 1, 0), [(0, 0.006), (0.020, 0.006)], s, 8)

def sail_set(fine=True):
    """the steadying sail set on the mast aft: red, its luff on the mast, its foot on the boom, a gaff at its head"""
    A = Acc('sail'); X = AM[0] - 0.115; P3 = lambda x, z: (x, 0.0, z); hd, pk = (-1.25, 11.62), (X + 0.03, 11.08)
    F.sail(A, P3(X, BOOM_Z + 0.13), P3(BOOM_X + 0.20, BOOM_Z + 0.17), P3(*hd), P3(*pk), C['sail'], C['sailedge'], m_seam=C['sailseam'], belly=0.15, panels=7, fine=fine, side=(0, -1, 0))
    acyl(A, (X + 0.03, 0, pk[1] + 0.06), (hd[0] - 0.12, 0, hd[1] + 0.065), 0.034, lambda q: C['mast'], seg=10); acyl(A, (X + 0.06, 0, 11.80), (-0.30, 0, lerp(pk[1], hd[1], 0.5) + 0.10), 0.0065, lambda q: C['green'], seg=5)
    return A.done(80)
def sail_furled(fine=True):
    """the sail furled along its boom as it hangs in port: cloth in folds under its lashings, a corner hanging out, the gaff on top"""
    A = Acc('sailf'); x0, x1 = AM[0] - 0.20, BOOM_X + 0.26; n, m = (32, 18) if fine else (8, 6); zb = BOOM_Z + 0.050; T = [0.08, 0.23, 0.39, 0.55, 0.72, 0.90]
    def r(t): pinch = min(1.0, min(abs(t - q) for q in T) / 0.055); return (0.085 + 0.115 * math.sin(math.pi * min(1.0, 0.12 + t * 0.80)) ** 0.8) * (0.66 + 0.34 * ss(0, 1, pinch))
    rings = [[(lerp(x0, x1, t), r(t) * 0.80 * math.cos(a) * (1 + 0.14 * math.sin(3 * a + 9 * t) + 0.09 * math.sin(6 * a - 14 * t)), zb + 0.05 * t + r(t) * (0.50 + 1.10 * math.sin(a) * (1 + 0.12 * math.sin(5 * a + 11 * t)) - 0.35 * max(0.0, -math.sin(a)) * math.sin(math.pi * t))) for a in [2 * math.pi * k / m for k in range(m)]] for t in [i / n for i in range(n + 1)]]
    F.loft(A, rings, lambda i: C['sail'], cap0=True, cap1=True)
    for t in T: F.atorus(A, (lerp(x0, x1, t), 0, zb + 0.05 * t + r(t) * 0.52), (1, 0, 0), r(t) * 1.00 + 0.012, 0.0075, lambda a: C['rope'], seg=12, rseg=4)
    if fine:                                                    # the corner that hangs out between two lashings, its eyelet
        P = [(-0.10, 0.36), (-0.52, 0.42), (-0.74, 0.06), (-0.80, -0.27), (-0.68, -0.37), (-0.42, -0.20), (-0.10, -0.08)]; f = lambda k, z, o: (k, 0.070 + 0.060 * max(0.0, 0.2 - z) + 0.014 * math.sin(k * 19) + o, zb + z)
        for o, e in ((0.002, 1), (-0.002, -1)): [A.poly([f(-0.45, 0.02, o), f(a[0], a[1], o), f(b[0], b[1], o)], C['sail'], (0, e, 0)) for a, b in zip(P, P[1:] + P[:1])]
        F.atorus(A, V(f(-0.71, -0.25, 0.0)), (0, 1, 0), 0.018, 0.005, lambda a: C['steel'], seg=12, rseg=4)
    acyl(A, (x0 + 0.02, 0.03, zb + 0.350), (lerp(x0, x1, 0.80), 0.02, zb + 0.375), 0.031, lambda q: C['mast'], seg=10)
    return A.done(60)
# ---------- the dirt: a boat worked every day since 2012: where it comes from and where it goes (skitt.py) ----------
def dirt():
    """the runs and the stains: faint black from the rubber fenders, grime and a little green out of the freeing slots and the ovals, blood and slime over the sills to starboard and the setting port aft,
    soot over the after wall and the roof by the exhaust, rust from the anchor at the stem; the growth at the water; grime from the panes' lower corners and off the brim; on the decks and
    the working room's walls where the fish are. Nothing on the name, the mark or the call sign"""
    D = Skitt('dirt', wear, Q == 2, 0.26); D.rag = 0.4; D.many = 0.35 if Q == 2 else 0.18; H_, W_, R_, K_, I_ = C['hull'], C['white'], C['band'], C['deck'], C['inner']; at_ = lambda x: paint_line(x, Z_AF); bt = lambda x: paint_line(x, Z_BT); cl = lambda x: min(max(x, 0.0), XF)
    def mk(p): return C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_ if p.z < z_red(cl(p.x)) else W_
    def on(sg): return lambda x, z, o: outside(min(max(x, 0.004), XF - 0.05), min(z, cap(cl(x)) - 0.03), sg, o)
    fl = lambda x: bt(x) + 0.004; f1 = lambda x: FENZ(x) - 0.067; t1 = lambda x: FENZ(x) + 0.072; f2 = lambda x: FEN2[2](x) - 0.040; t2 = lambda x: FEN2[2](x) + 0.042; zl = lambda x: SLOT[2][0] - SLOT[1] / 2 - 0.012
    cuts = lambda x: [z_red(cl(x)), bt(x), at_(x)]; slot = lambda x: any(abs(x - q) < SLOT[0] / 2 + 0.05 for q in SLOTS); hole = lambda x: any(a - 0.06 < x < b + 0.06 for a, b in OPS); plate = lambda x, sg: sg < 0 and 6.74 < x < 7.78
    lf = lambda x: SLOT[2][1] + 0.05 if slot(x) else fl(x)                                                               # where a run off the fender stops: over a slot, or at the boot top
    for sg in (1, -1):
        at = on(sg); e = 11.0 if sg > 0 else 0.0
        for a, b, n_, l in ((0.62, 8.2, 2.4, 0.30),): D.fringe(at, a, b, f1, n_, l, 'svart', 0.40, H_, 1 + e + a, 0.0085, (), -0.03, floor=lf)
        for a, b in ((0.60, 9.0),) if sg > 0 else ((0.60, 1.90), (8.0, 9.0)): D.fringe(at, a, b, f2, 1.7, 0.34, 'svart', 0.34, W_, 2 + e + a, 0.0075, (), -0.03, floor=lambda x: max(t1(x) if x < 8.3 else z_red(x) + 0.01, MARKS[3] + 0.03 if MARKS[0] - 0.05 < x < MARKS[1] + 0.05 else 0.0))
        D.fringe(at, 11.6, 14.3, lambda x: FENB[1](x) - 0.070, 2.4, 0.42, 'svart', 0.40, H_, 3 + e, 0.0085, (), -0.10, floor=fl)
        w0 = lambda x: at_(x) + 0.0015; D.tide(at, 0.16, 13.0, w0, lambda x: (0.045 + 0.018 * ss(9.0, 12.0, x)) * (0.08 + 0.92 * ss(13.0, 11.6, x)), 'te', 0.46, mk, 4 + e, 0.035 if Q == 2 else 0.075); D.tide(at, 0.16, 9.0, w0, lambda x: 0.030 * (0.08 + 0.92 * ss(9.0, 7.6, x)), 'groent', 0.46, mk, 5 + e, 0.035 if Q == 2 else 0.075)
        for i, (x, l, k, w_) in enumerate(((14.58, 1.20, 0.44, 0.016), (14.44, 0.70, 0.36, 0.011), (14.70, 0.54, 0.36, 0.012), (14.30, 0.40, 0.30, 0.010))): D.run(at, x, FENB[1](x) - 0.075, l, w_, 'rust' if i < 2 else 'grums', k, H_, 50 + i + e, -0.10, floor=fl(x))      # what the anchor and its chain bring up
        for i, (x, m_) in enumerate(FREE):                      # out of the ovals over the shelter deck: over the fender, and on down where the side is whole
            for j in range(4):
                u = x + FREES[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.80; z0 = z_sd(x) + FREES[2] - FREES[1] / 2 - 0.022; kd = ('grums', 'groent', 'grums', 'svart')[j]; wh = u < 9.0
                D.run(at, u, z0, 0.16 if wh else 0.5 * hsh(i + j * 2.1), 0.0105, kd, 0.44, W_ if z0 > z_red(cl(u)) else H_, 60 + 5 * i + j + e, 0.0, fork=False, floor=t2(u) if wh else fl(u))
                if wh and not (sg < 0 and hole(u)) and not MARKS[0] - 0.08 < u < MARKS[1] + 0.08: D.run(at, u + 0.008, f2(u), 0.20 + 0.75 * hsh(i * 7.3 + j * 2.9 + e) ** 1.3, 0.0110, kd, 0.42, W_, 63 + 5 * i + j + e, -0.03, floor=t1(u) if u < 8.3 else z_red(u) + 0.01)
        for i, x0 in enumerate(SLOTS):                          # out of the slots at the working deck, down the red to the boot top: with blood in it to starboard
            for j in range((4 if sg < 0 else 2) if Q == 2 else 1): x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.82; kd = 'blod' if (sg < 0 and x0 > 4.5 and j % 3 == 0) else 'groent' if j % 4 == 1 else 'grums'; D.run(at, x, zl(x), 0.16 + 0.62 * hsh(i * 7.3 + j * 2.9 + e) ** 1.2, 0.0120, kd, 0.50, H_, 90 + i * 9 + j + e, -0.02, floor=fl(x))
        for i, (x, z) in enumerate(PORTS):
            for j in range(2): zp = z - PORT_R - 0.030; D.run(at, x + 0.055 * (2 * j - 1), zp, 0.12 + 0.18 * hsh(i * 2.2 + j + e), 0.0075, 'svart', 0.34, W_ if zp > z_red(x) else H_, 76 + 2 * i + j + e, -0.02, cuts=cuts(x), floor=fl(x))
        for i, (x, s_, z) in enumerate([q for q in CLY if q[1] == sg]):
            for j in range(3): u = x + 0.065 * (j - 1); zc = (z or cap(x) - 0.190) - CLYS[1] / 2 - 0.022; D.run(at, u, zc, 0.20 + 0.40 * hsh(i * 3 + j + e), 0.0085, ('grums', 'groent', 'svart')[j], 0.38, W_ if zc > z_red(cl(x)) else H_, 70 + 4 * i + j + e, 0.0, floor=t1(x) if x < 8.3 else FENB[1](x) + 0.075)      # off the mooring lines
        # under the cap's rolled edge down the white bulwark
        for a, b in ((0.75, 9.2),): D.fringe(at, a, b, lambda x: cap(x) - 0.036, 1.6, 0.24, 'grums', 0.32, W_, 230 + a + e, 0.0075, (), -0.02, floor=lambda x: z_sd(x) + FREES[2] + FREES[1] / 2 + 0.03 if any(abs(x - q) < FREES[0] / 2 + 0.04 for q, _ in FREE) else t2(x))
        Q == 2 and D.tide(at, 0.62, 8.20, lambda x: t1(x) + 0.0015, lambda x: 0.030 * (0.0 if plate(x, sg) else 1.0) + 0.0015, 'grums', 0.34, mk, 250 + e)
    P_, Q_ = on(1), on(-1)
    # the fish: over the sill of the hauling station and of the after opening: thick where the hauler stands and by the tub, thin between; on over the fender and down the red
    for i, (x, k, u, w_, kd) in enumerate(((7.82, 0.40, 0.40, 0.011, 'grums'), (6.66, 0.58, 0.70, 0.018, 'blod'), (6.58, 0.42, 0.34, 0.011, 'grums'), (6.42, 0.50, 0.52, 0.014, 'blod'), (6.21, 0.34, 0.24, 0.010, 'blod'), (5.98, 0.44, 0.44, 0.013, 'grums'), (5.70, 0.36, 0.30, 0.010, 'blod'), (5.33, 0.42, 0.46, 0.013, 'blod'), (5.27, 0.30, 0.20, 0.009, 'grums'), (4.92, 0.34, 0.28, 0.010, 'blod'), (4.70, 0.30, 0.20, 0.009, 'grums'), (3.92, 0.40, 0.40, 0.012, 'blod'), (3.61, 0.44, 0.52, 0.013, 'grums'), (3.18, 0.32, 0.22, 0.010, 'blod'), (2.77, 0.36, 0.34, 0.011, 'grums'), (2.31, 0.30, 0.26, 0.010, 'blod'))):
        D.run(Q_, x, SILL - 0.052, 0.10 + 0.60 * hsh(i * 2.3), w_, kd, k, W_, 80 + i, -0.02, floor=t1(x)); hsh(i * 4.9) < 0.6 and not slot(x) and D.run(Q_, x + 0.012, f1(x), u, w_ * 1.1, kd, k * 0.9, H_, 110 + i, -0.02, floor=fl(x))
    for i, (x, l, k, kd) in enumerate(((6.90, 0.36, 0.44, 'blod'), (7.06, 0.24, 0.34, 'grums'), (7.24, 0.44, 0.50, 'blod'), (7.33, 0.30, 0.40, 'blod'), (7.52, 0.22, 0.32, 'grums'))): D.run(lambda x_, z, o: Q_(x_, z, o + 0.0095), x, SILL - 0.062, l, 0.013, kd, k, C['plate'], 130 + i, -0.02, floor=t1(x) + 0.01)      # down the wear plate
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.014; D.outlet(on(sg), x, z, max(0.04, z - WLE - 0.02), 0.014 + 0.3 * (r - 0.016), ('grums', 'te', 'salt', 'grums', 'te')[i], 0.50, mk, 3 + i, -0.02, [at_(x), bt(x)], WLE)
    # the transom (its skin found with a ray on the hull as it lay whole)
    def st(y, z, o):
        h = SKIN[0].ray_cast(V((-1.0, y, z)), V((1, 0, 0)), 1.8) if Q == 2 and SKIN[0] else (None, None)
        if h[0] is None: return V((trans_x(y, z) - o, y, z)), V((-1, 0, 0))
        n = h[1] if h[1].x < 0 else -h[1]; return h[0] + n * o, n
    y0, y1, za, zh = SPORT; zr0 = z_red(0.0)
    for i in range(13): y = y0 + 0.10 + (y1 - y0 - 0.20) * (i + 0.8 * hsh(i * 2.7)) / 13; kd = ('blod', 'grums', 'blod', 'groent')[i % 4]; D.run(st, y, za - 0.060, 0.14 + 1.05 * hsh(i * 3.9) ** 1.4, 0.0115, kd, 0.46, mk, 131 + i, 0.0, cuts=[zr0, bt(0.0), at_(0.0)], floor=fl(0.05))
    for i, y in enumerate((-2.40, -1.70, -0.95, 0.35, 1.40, 1.72, 2.62)): D.run(st, y, cap(0.0) - 0.040, 0.16 + 0.30 * hsh(i * 1.9), 0.0085, ('grums', 'groent', 'svart')[i % 3], 0.34, W_, 151 + i, 0.0, floor=STERN[2] + 0.02 if abs(y) < STERN[0] + 0.06 else 5.3)
    for i, (y, z) in enumerate(((CLYT[0] - 0.05, CLYT[1] - 0.080), (CLYT[0] + 0.05, CLYT[1] - 0.080), (0.62, 4.63), (1.10, 4.63))): D.run(st, y, z, 0.24 + 0.30 * hsh(i * 3.3), 0.0085, ('grums', 'svart', 'rust', 'grums')[i], 0.36, W_, 161 + i, 0.0, floor=zr0 + 0.01)
    for i, y in enumerate((2.16 - 0.19, 2.16 + 0.19)): D.run(st, y, 3.70, 0.40, 0.010, 'rust', 0.40, H_, 113 + i, floor=fl(0.05)); D.run(st, y, 5.30, 0.40, 0.009, 'grums', 0.34, W_, 115 + i, floor=zr0 + 0.06)
    D.tide(st, -2.3, 2.3, lambda y: at_(0.05) + 0.0015, lambda y: 0.055, 'te', 0.44, mk, 97)
    # the wheelhouse: black from the lower corners of the panes, off the hand rail's feet; soot down the after wall by the exhaust; grime under the louvre
    h = house(); wl = lambda i: (lambda u, z, o: (h.P(i, u, z, -o), h.nrm(i))); B_ = bays(); aw = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0)))
    for i in range(9):
        for q, w in enumerate(B_[i] or []):
            if w[0] != 'win': continue
            for j, t in enumerate((0.05, 0.95)): u = lerp(w[1], w[2], t); p = h.P(i, u, WS, 0.0); D.run(wl(i), u, WS - 0.040, 0.05 + 0.10 * hsh(i * 5 + q * 3 + j * 1.9), 0.0070, 'svart', 0.32, W_, 30 + i * 9 + q * 5 + j, floor=max(cap(cl(p.x)) + 0.03 if abs(p.y) > 2.4 else 0.0, WS - 0.160))
            i in (3, 4, 5) and D.run(wl(i), lerp(w[1], w[2], 0.5 + 0.3 * (hsh(i + q) - 0.5)), WS - 0.170, 0.14 + 0.30 * hsh(i * 2.9 + q), 0.0080, 'grums', 0.32, W_, 330 + i * 3 + q, floor=6.36)
    for i, (y, z, l, w_, kd, k) in enumerate(((2.02, WR - 0.10, 0.62, 0.020, 'svart', 0.42), (2.12, WR - 0.10, 0.40, 0.014, 'svart', 0.38), (1.94, WR - 0.10, 0.26, 0.012, 'svart', 0.34), (AFTP[0] + 0.06, AFTP[2] - 0.045, 0.30, 0.008, 'svart', 0.34), (AFTP[1] - 0.05, AFTP[2] - 0.045, 0.44, 0.008, 'grums', 0.34), (ADOOR[0] - 0.09, 7.75, 0.50, 0.009, 'rust', 0.36), (-2.30, 7.10, 0.44, 0.009, 'grums', 0.34), (2.55, 7.00, 0.38, 0.010, 'grums', 0.34), (1.52, 7.05, 0.40, 0.009, 'grums', 0.30))): D.run(aw, y, z, l, w_, kd, k, W_, 300 + i, 0.0, floor=sdeck(WX0, y) + 0.05)
    D.tide(aw, -2.6, ADOOR[0] - 0.08, lambda y: sdeck(WX0, y) + 0.018, lambda y: 0.045, 'grums', 0.36, W_, 345); D.tide(aw, 0.30, 2.6, lambda y: sdeck(WX0, y) + 0.018, lambda y: 0.050, 'grums', 0.36, W_, 346)
    if Q == 2:                                                  # off the brim's upper edge down its face (none over the name)
        RP = roof_plan(WR)
        for i, (a, b) in enumerate(zip(RP, RP[1:] + RP[:1])):
            if i == 4: continue
            a, b = V((*a, 0)), V((*b, 0)); d = (b - a).normalized(); n = V((d.y, -d.x, 0)); L_ = (b - a).length; f = lambda u, z, o_, a=a, d=d, n=n: (lambda t: (V((*(a + d * u + n * (lerp(BRIM_O, BRIM_O * 0.32, t) + 0.0015 + o_)).xy, z)), (n + V((0, 0, 0.4))).normalized()))((z - WR) / BRIM_H)
            D.fringe(f, 0.30, L_ - 0.30, lambda u: WR + BRIM_H - 0.055, 2.6, 0.17, ('grums', 'svart')[i % 2], 0.36, R_, 171 + i, 0.0070, (), 0.0, floor=lambda u: WR + 0.028)
        ht = lambda x, y, o: (V((x, y, crown(x, y) + 0.0008 + o)), V((0, 0, 1)))
        for i, (x, y, r, kd, k) in enumerate(((9.40, 1.40, 0.16, 'svart', 0.26), (9.62, 0.62, 0.12, 'svart', 0.22), (10.60, -1.05, 0.12, 'grums', 0.18), (11.70, 0.70, 0.11, 'groent', 0.14), (11.45, -1.70, 0.12, 'svart', 0.16), (10.45, 0.55, 0.10, 'rust', 0.20))): D.patch(ht, x, y, r, kd, k, W_, 195 + i, 1.4, 0.9)
    if Q < 2: return D.done()
    # inside the working room: blood and slime under the sills by the tub and the table, grime along the floor's edge; on the floor where the fish fall, are bled and gutted
    iw = lambda x, z, o: (V((x, -(yin(x, z) - 0.0015 - o), z)), V((0, 1, 0)))
    for a, b, k, n in ((6.05, 7.5, 0.52, 9), (4.7, 5.9, 0.44, 7), (2.2, 4.1, 0.36, 7)):
        for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; D.run(iw, x, SILL - 0.060, 0.14 + 0.45 * hsh(i * 1.7 + a), 0.010 + 0.007 * hsh(i * 1.1 + a), 'blod' if i % 3 else 'grums', k, I_, 210 + i + a, 0.0, floor=ZMD + 0.60 if not slot(x) else ZMD + 0.62)
    dk = lambda u, v, o: (V((u, v, ZMD + 0.0015 + o)), V((0, 0, 1)))
    S_ = ((7.05, -2.35, 0.36, 0.26), (DROP_AT[0], DROP_AT[1] + 0.05, 0.28, 0.22), (TUB[0], TUB[1] - 0.52, 0.46, 0.10), ((TABLE[0] + TABLE[1]) / 2, TABLE[2] - 0.22, 0.56, 0.16)); g_ = lambda k: (lambda t: t * abs(t) ** 0.8)(2 * hsh(k) - 1)
    for i in range(29):
        cx, cy, sx, sy = S_[(0, 1, 1, 2, 3, 0, 3)[i % 7]]; gx_, gy_ = g_(i * 2.1), g_(i * 4.3); x, y = cx + sx * gx_, max(cy + sy * gy_, -yin(cx, ZMD) + 0.10); (HOLD[0] - 0.07 < x < HOLD[1] + 0.07 and HOLD[2] - 0.07 < y < HOLD[3] + 0.07) or D.patch(dk, x, y, (0.010 + 0.036 * hsh(i * 1.3) ** 2) * (1.25 - 0.75 * max(abs(gx_), abs(gy_))), 'blod' if i % 6 else 'salt', 0.56 if i % 6 else 0.36, K_, i * 1.9, 1.2, 0.9)
    for i in range(6): x = 0.9 + 3.4 * hsh(i * 3.9); D.patch(dk, x, -(yin(x, ZMD) - 0.10 - 0.08 * hsh(i)), 0.05 + 0.05 * hsh(i * 2.2), 'grums' if i % 3 else 'rust', 0.32, K_, 50 + i, 1.9, 0.5)
    # the shelter deck: rust round the silencer's feet and the bolted plate, soot, what stands by the hatch and the ovals; the foredeck under the winch
    sk = lambda u, v, o: (V((u, v, sdeck(u, v) + 0.0025 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd, k) in enumerate(((BOX[0] - 0.10, BOX[2] + 0.05, 0.09, 'rust', 0.44), (BOX[1] + 0.02, BOX[3] + 0.10, 0.08, 'rust', 0.40), (BOX[0] - 0.06, BOX[3] + 0.04, 0.07, 'rust', 0.40), (PLATE[1] + 0.10, PLATE[2] + 0.10, 0.08, 'rust', 0.36), (PLATE[0] - 0.12, PLATE[3] - 0.10, 0.07, 'rust', 0.32), (LIDH[0] - 0.14, LIDH[2] + 0.30, 0.09, 'grums', 0.28), (3.40, 0.35, 0.11, 'svart', 0.24), (1.90, 1.25, 0.09, 'rust', 0.30), (7.60, 1.20, 0.10, 'svart', 0.22), (6.60, 2.72, 0.09, 'groent', 0.24), (3.40, 2.74, 0.08, 'groent', 0.24), (1.55, -2.62, 0.09, 'groent', 0.24), (5.10, -2.76, 0.08, 'grums', 0.28), (8.62, -1.30, 0.08, 'svart', 0.24), (0.70, 0.30, 0.09, 'rust', 0.30),
            (WINX - 0.28, 0.16, 0.055, 'rust', 0.46), (WINX + 0.26, -0.10, 0.060, 'rust', 0.42), (WINX + 0.62, 0.05, 0.050, 'rust', 0.38), (13.72, -0.10, 0.055, 'grums', 0.32), (12.92, 0.78, 0.070, 'grums', 0.28), (13.05, -0.95, 0.075, 'groent', 0.22), (14.10, 0.12, 0.050, 'rust', 0.40))): D.patch(sk, x, y, r, kd, k, K_, 400 + i, 1.6, 0.8)
    return D.done()
# ---------- under water: the heel's shoe, the rudder, the propeller, the keel cooler's pipes, the bilge keels, the anodes ----------
RX_ = 0.660; PROP = (1.120, 0.0, 0.880); PR = 0.680              # the rudder's fore edge, the propeller, its radius
RUD = (0.76, 0.125)                                             # the rudder: how long along her, its foot
def underwater(U):
    """the shoe out from the keel's heel that carries the rudder, the rudder with its foil nose and the wedge along its after edge, the bronze propeller in its aperture, the keel cooler's pipes
    along the keel, the bilge keels, the zinc anodes, the sounders' transducers, the sea water's intake"""
    hi = Q == 2; pr, s, af = C['prop'], C['steel'], C['af']; px, py, pz = PROP; up = V((0, 0, 1)); zk = kb(X_KA)
    F.foil_rudder(U, (RX_, 0.0), RUD[1], 2.84, RUD[0], af, thick=0.12, top=lambda x: zr(max(x, 0.0)) - 0.045, n=10 if hi else 4, rows=5 if hi else 1)
    x0, x1 = RX_ - 0.17, X_KA + 0.05
    if hi: F.loft(U, [[(x, y, z) for y, z in rr(0, zk + 0.034 + dz, 0.150 - 0.03 * t, h_, 0.014, 2)] for x, t, h_, dz in ((x0, 1, 0.050, 0.004), (x0 + 0.03, 0.6, 0.066, 0.0), (1.12, 0.2, 0.070, 0.0), (x1 - 0.08, 0, 0.078, 0.002), (x1, 0, 0.078, 0.002))], lambda i: af, cap0=True, cap1=True)
    else: abox(U, x0, x1, -0.070, 0.070, zk, zk + 0.070, af)
    if Q: F.propeller(U, PROP, (1, 0, 0), PR, pr, n=4, hub=0.22, pitch=0.84, skew=0.25, cpp=False, fine=hi); sweep(U, [(px + 0.08, 0, pz), (X_KA + 0.06, 0, pz)], 0.046, s, 14 if hi else 4)
    if not hi: return
    # the wedge along the rudder's after edge, the flat bars across it, the heel's pin, the stock up through its gland
    xb = RX_ - RUD[0]; z1 = zr(0.0) - 0.070
    for sg in (1, -1): U.poly([(xb + 0.060, sg * 0.0100, RUD[1] + 0.03), (xb - 0.006, sg * 0.0380, RUD[1] + 0.03), (xb - 0.006, sg * 0.0380, z1), (xb + 0.060, sg * 0.0100, z1)], af, (0, sg, 0)); U.poly([(xb + 0.060, sg * 0.002, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, RUD[1] + 0.03), (xb - 0.006, sg * 0.0300, z1), (xb + 0.060, sg * 0.002, z1)], af, (0, -sg, 0)); U.poly([(xb - 0.006, sg * 0.0300, RUD[1] + 0.03), (xb - 0.006, sg * 0.0380, RUD[1] + 0.03), (xb - 0.006, sg * 0.0380, z1), (xb - 0.006, sg * 0.0300, z1)], af, (-1, 0, 0))
    for z in (0.50, 1.10, 1.70): [obb(U, (RX_ - 0.36, sg * 0.0435, z), (0.260, 0, 0), (0, 0.0040, 0), up * 0.030, af, 0.002) for sg in (1, -1)]
    xs_ = RX_ - 0.095; lathe(U, (xs_, 0, zk + 0.064), up, [(0, 0.056), (0.024, 0.054), (0.032, 0.040), (0.062, 0.040)], pr, 18); sweep(U, [(xs_, 0, RUD[1] + 0.02), (xs_, 0, zr(xs_) + 0.06)], 0.046, s, 14); lathe(U, (xs_, 0, zr(xs_) - 0.070), up, [(0, 0.078), (0.012, 0.090), (0.14, 0.090)], pr, 20)
    # the stern tube's boss on the keel's after edge, the nut and the zinc on the shaft's end
    lathe(U, (X_KA + 0.12, 0, pz), (-1, 0, 0), [(0, 0.122), (0.08, 0.116), (0.140, 0.096), (0.156, 0.060)], pr, 26); lathe(U, (px + 0.270, 0, pz), (-1, 0, 0), [(0, 0.050), (0.012, 0.082), (0.076, 0.082), (0.088, 0.050)], C['anode'], 20)
    def ky(x, z):
        """the keel's half thickness at the height z: it widens from its foot up into the hull (section())"""
        zk_ = kb(x); w0 = H.body(x)[0][0]; return lerp(min(wk(x), w0) if w0 > 0 else wk(x), max(w0, wk(x)), min(1.0, max(0.0, (z - zk_) / max(0.05, zr(x) - zk_))))
    for sg in (1, -1):
        # the cooler: three pipes along the keel's side with their clamps, bent in through the keel at both ends
        rise = lambda x: 0.030 * (x - 2.6)
        for z0 in (0.49, 0.71): T = [V((x, sg * (ky(x, z0 + rise(x)) + 0.058), z0 + rise(x))) for x in (2.60, 3.4, 4.2, 5.0, 5.8)]; T = [T[0] + V((-0.02, -sg * 0.090, 0))] + T + [T[-1] + V((0.02, -sg * 0.090, 0))]; sweep(U, bend(T, 0.040, 2), 0.0400, af, 8)
        for x in (3.05, 4.25, 5.40): zc = 0.60 + rise(x); yc = ky(x, zc); obox(U, (x, sg * (yc + 0.098), zc), (0.024, 0, 0), (0, 0.005, 0), up * 0.200, af); [obox(U, (x, sg * (yc + 0.049), zc + e * 0.195), (0.024, 0, 0), (0, 0.049, 0), up * 0.005, af) for e in (1, -1)]
        for x, z in ((2.08, 1.16), (2.86, 1.04), (6.90, 0.80)): F.anode(U, (x, sg * (ky(x, z) + 0.004), z), (0, sg, 0), (1, 0, 0), C['anode'], L=0.34, w=0.110, t=0.042, m_strap=s)
        F.anode(U, (RX_ - 0.36, sg * 0.0480, 1.40), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.095, t=0.034, m_strap=s)
        # the bilge keel: a bar standing square off the turn of the bilge amidships
        X = [4.0 + 0.55 * k for k in range(9)]; R_ = []
        for i, x in enumerate(X): z = 1.80; p, n = skin(x, z, sg, 0.0); d = V((n.x, n.y, n.z)).normalized(); h_ = 0.19 * min(1.0, 0.12 + 2.2 * min(i, len(X) - 1 - i) / (len(X) - 1)); t = V((0, -d.z, d.y)) * 0.012; R_.append([p - d * 0.02 + t, p + d * h_ + t * 0.7, p + d * h_ - t * 0.7, p - d * 0.02 - t])
        F.loft(U, R_, lambda i: af, cap0=True, cap1=True)
    f_ = lambda x, y: next(z for z in [zr(x) - 0.02 + 0.004 * k for k in range(300)] if H.y_at(x, z) >= abs(y))
    for x, y, r in ((8.80, -0.62, 0.095), (8.42, -0.62, 0.065)): zt = f_(x, y); lathe(U, (x, y, zt + 0.02), (0, 0, -1), [(0, r), (0.050, r), (0.064, r * 0.80)], C['dark'], 20)
    y = 0.72; zi = f_(5.6, y); sl = (f_(5.6, y + 0.08) - f_(5.6, y - 0.08)) / 0.16; e_, n_ = V((0, 1, sl)).normalized(), V((0, -sl, 1)).normalized(); obb(U, (5.6, y, zi), (0.14, 0, 0), e_ * 0.105, n_ * 0.014, pr, 0.004); [obox(U, V((5.6, y, zi)) + e_ * (0.028 * k) - n_ * 0.0142, (0.112, 0, 0), e_ * 0.006, n_ * 0.0008, C['black']) for k in range(-3, 4)]


# ---------- the whole boat ----------
SOLID = (linings, fenders, outside_gear, workdeck, topdeck, foredeck, aft_gear, side_lights, fore_mast, portal, on_roof, after_mast, underwater)
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; hull = hull_obj(); rm = room_obj(); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in SOLID: part(A, G) if part is workdeck else part(A)
    few = hullkit.FEW
    for part in (wheelhouse, helm, room): hullkit.FEW = [(0.004, 5), (0.0112, 7), (0.030, 12), (0.075, 20), (9.0, 24)] if part is helm else few; part(A, G)      # (what the player has before his eyes keeps its rounds)
    hullkit.FEW = few
    out = [hull, rm, A.done(35, small=0.085)] + ([dirt()] if Q else []); g = G.done(35)
    return [o for o in out if o], [g] if g else [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]
def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


# the empty boat's waterline is the game's sea (OB7, valg 18 A in docs/planer/om-bord.md: disp is the empty boat)
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def trans_x(y, z): return x_of(0.0, z) + stern_off(y, z)
def name_strips(G):
    """where the name and the home port are written: across the transom's white over the setting port, from port to starboard as it is read from astern (no name on the bows, Jonas 04.11.2026)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; return [[[G(trans_x(y, z) - 0.014, y, z) for y in ys] for z in STERN[1:]]]
NAME_W = 0.560               # the name on the brim over the front windows: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's face over the front windows (Jonas 11.11.2026: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»): [bottom row, top
    row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    top = roof_plan(WR); lo, hi = (BRIM_O - 0.004, WR + 0.005), (BRIM_O * 0.32, WR + BRIM_H - 0.030)
    def row(t):
        P = offset_poly(top, lerp(lo[0], hi[0], t)); z = lerp(lo[1], hi[1], t); x = max(lerp(a[0], b[0], (0 - a[1]) / (b[1] - a[1])) for a, b in zip(P, P[1:] + P[:1]) if min(a[1], b[1]) <= 0 <= max(a[1], b[1]) and abs(a[1] - b[1]) > 1e-9)
        return [G(x + off, y, z) for y in (NAME_W * (2 * k / 12 - 1) for k in range(13))]
    return [row(0.07), row(0.93)]
def mark_strips(G, n=48):
    """the registration mark's strip on each side, on the white aft of the colour's sweep, as letters(): [[bottom row, top row] starboard (from aft forward), the same to port]"""
    out = []
    for sg in (-1, 1): X = [lerp(MARKS[0], MARKS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*outside(x, z, sg, MARK_OFF)[0]) for x in X] for z in MARKS[2:]])
    return out
MARK_OFF = 0.018; CALLS = (9.520, 10.180, 0.165); CALL_Z = 6.822     # how far outside the paint the mark floats; the call sign on the wheelhouse's white side between the cap and the hand rail: from, to, its strip's height; its middle
def call_strips(G, n=6):
    """where the call sign is painted, on the walls' white under the hand rail, as letters()"""
    h = house(); U = lambda x: (x - HX[0] - RC) / (HX[1] - HX[0] - RC) * h.len(0); out = []
    for sg in (-1, 1): X = [lerp(CALLS[0], CALLS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*(h.P(0, U(x), CALL_Z + k * CALLS[2] / 2, -0.009) if sg < 0 else h.P(8, h.len(8) - U(x), CALL_Z + k * CALLS[2] / 2, -0.009))) for x in X] for k in (-1, 1)])
    return out

# ---- the places on deck (OB12 and steg 125d, docs/planer/dekk/forslag.json; docs/skipsmodeller/kyst15-grunnlag.md): the same as before in the game's coordinates ----
GYPSY_Y = -0.061; LAD_LOW = 2.640; LAD_TOP = z_sd(0.3) + RAIL_H     # the chain over the winch's gypsy; the boarding ladder's lowest rung, its hand rails' top
TUB = (6.395, -1.50); GUT_AT = (5.395, -1.90); BLEED_AT = (6.345, -2.20); DROP_AT = (6.595, -2.60)
JIG = [(1, 6.45), (1, 4.86), (1, 3.60), (1, 2.60)]               # the jigging places on the starboard sills
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferafts on their beds on the roof, one a side by the edge so that they float
    free; four ring buoys on the rail's posts; the open array on the mast's platform; the net tub and the line tubs on the working deck; the freight on the shelter deck; the crane aft to port"""
    r = lambda a: round(a, 3); h = math.pi / 2; rail = lambda x, sg: G(x, sg * (y_at(x, zs(x)) + 0.022), z_sd(x) + RAIL_H) + [r(-sg * h)]
    return {'raft': [G(RAFT[0], -RAFT[1], raft_z()) + [r(h)], G(RAFT[0], RAFT[1], raft_z()) + [r(h)]], 'buoys': [rail(1.75, -1), rail(1.75, 1), rail(7.00, -1), rail(7.00, 1)], 'radarA': G(RAD_P[0], 0, RAD_P[1]),
            'garn': {'at': G(GARN[0], GARN[1], ZMD), 'ry': 0.0}, 'stamps': {'at': G(STAMP[0], STAMP[1], ZMD), 'ry': 0.0}, 'setter': G(XA, (SPORT[0] + SPORT[1]) / 2, SPORT[2] + 0.098) + [0.0, 1],      # (its chute lies on the sill's roller)
           
            'cargo': [G(x, y, sdeck(x, y)) + [0.0] for x, y in CARGO], 'crane': {'at': G(CRANE[0], CRANE[1], sdeck(*CRANE)), 'ry': r(math.pi), 's': 1.0, 'rest': G(REST[0], REST[1], sdeck(*REST))}}
def bower(G): return {'kind': 'plog', 'kg': 60, 'fair': G(XF + RLX, 0, cap(XF) + 0.075 + 0.036), 'gypsy': G(WINX, GYPSY_Y, sdeck(WINX, 0.05) + 0.245 + 0.085), 'side': 0, 'deck': False}
def hauler_y(): return -(yin(HXX, SILL) - 0.05)

def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, sdeck(x, y) + o); W = lambda x, y: G(x, y, ZMD); fl = ZWH; ya = (ADOOR[0] + ADOOR[1]) / 2; xi = (IDOOR[0] + IDOOR[1]) / 2; yl = (LADDER[2] + LADDER[3]) / 2
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], fl + EYE_H), 'skipperAt': G(SKIP[0], SKIP[1], fl), 'hp': HP, 'fov': FOV,
            # the hands (kap. 6 of the grounds): the fisher at the hauler, the one who bleeds by the tub, the one who guts at the table, one by the gear on the working deck aft
            'crewSpots': [W(7.05, -2.55) + [1.57], W(6.45, -2.30) + [1.57], W(5.25, -1.95) + [-1.57], W(2.9, -1.7) + [1.57]],
            # typed lights (B8; 12-20 m): the masthead light on the mast's top, the side lights on the walls, the stern light on the rail, the fishing lights red over white; the work lights
            'lights': [[G(MX, 0, white_z()), [1, 0.95, 0.85], 'masthead'], [G(LAMP_X + 0.012, lamp_y(1), lamp_z()), [1, 0.12, 0.1], 'port'], [G(LAMP_X + 0.012, lamp_y(-1), lamp_z()), [0.1, 1, 0.35], 'stbd'], [G(*STERN_L), [1, 0.95, 0.85], 'stern'],
                       [G(MX + FARM, 0, FISH[1]), [1, 0.12, 0.1], 'fishR'], [G(MX + FARM, 0, FISH[0]), [1, 0.95, 0.85], 'fishW'], [G(WX0 - 0.15, -0.55, WR - 0.11), [1, 0.95, 0.85], 'work'], [G(6.90, -2.25, CEIL - 0.06), [1, 0.95, 0.85], 'work'], [G(1.45, -0.55, CEIL - 0.06), [1, 0.95, 0.85], 'work']],
            # the companion ladder from the station up to the shelter deck, and the way through the port corner's door to the foredeck
            'stairs': [{'from': W(LADDER[0] - 0.15, yl), 'to': G(LADDER[1] + 0.30, yl, sdeck(8.0, 1.25))}, {'from': G(WXS - 0.25, 1.75, sdeck(11.7, 1.75)), 'to': G(12.95, 2.05, sdeck(12.95, 2.05))}],
            'doors': [{'at': G(WX0 - 0.03, ya, sdeck(WX0, 1.4)), 'w': 0.72, 'h': 1.96, 'in': G(WX0 + 0.8, ya, sdeck(WX0 + 0.8, 1.4)), 'to': 'helm', 'open': True}, {'at': W(xi, YB - 0.03), 'w': r(IDOOR[1] - IDOOR[0]), 'h': 1.90, 'in': W(xi, YB + 0.6), 'to': 'deck', 'hinge': 'fwd'}],
            'names': name_strips(G), 'nameHouse': name_house(G), 'brim': 'hull', 'marks': mark_strips(G), 'calls': call_strips(G),
            'scr': {'plot': [G(*p) for p in plot_face(0.0115)], 'vhf': [G(*p) for p in vhf_face(0.0190)]}, 'ladder': {'low': r(LAD_LOW - WLE), 'top': r(LAD_TOP - WLE)},
            # the work at sea: the fisher at the hauler forward in the opening, the bleeding tub (the game's) aft of him, her own gutting table along the inboard wall, the hold's hatch between them
            'work': {'table': W((TABLE[0] + TABLE[1]) / 2, (TABLE[2] + TABLE[3]) / 2), 'tub': W(*TUB), 'own': True, 'top': r(ZMD + 0.90 - WL), 'stand': 1, 'gut': W(*GUT_AT) + [-1.571], 'bleed': W(*BLEED_AT) + [0.0], 'drop': W(*DROP_AT), 'nopack': True},
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])], 'hatch': G((HOLD[0] + HOLD[1]) / 2, (HOLD[2] + HOLD[3]) / 2, ZMD + 0.13), 'bunk': W(9.8, 1.0)[:1] + [r(ZMD + 0.6 - WL)] + W(9.8, 1.0)[2:], 'exhaust': G(EXH[0] - 0.36, EXH[1], WR + 1.24),
            'deck': {'y': r(ZMD - WL), 'z': r(-(6.2 - XM))}, 'gw': r(SILL - WL), 'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': r(BEAM / 2), 'beam': BEAM, 'pl': 6.0, 'rl': 2.5, 'open': False, 'hand': False,
            'pole': G(*pole_top()), 'hauler': G(HXX, hauler_y(), SILL + 0.30), 'haulerFoot': W(HXX, -(yin(HXX, ZMD + 0.02) - HFOOT)), 'jigZ': [[sd, r(XM - x), r(sd * (y_at(x, SILL) - 0.05)), r(SILL - WL)] for sd, x in JIG],
            'leanY': r(z_sd(5.0) - WL), 'filler': D(8.90, 2.60, 0.010), 'kit': kit_places(G)}


# ---------- the checks against the tables, the rules and the game's demands ----------
def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); AN = anchors(); hc_ = {}
    def half(x):
        if x not in hc_: hc_[x] = [(q[0], q[1]) for q in section(x)] + [(0.0, zs(x))]
        return hc_[x]
    ve, _, lcb = displacement(half, XA, XF, WLE); D_('den tomme båten (spillets vannlinje): %.2f t mot %.1f t i VESSELS; oppdriftens midte x %.2f' % (ve, DISP, lcb), abs(ve - DISP) / DISP < 0.05)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; mb = max(H.y_at(x, z) for x in xs[::4] for z in (WL + 1.4, zs(x))) ; mr = max(H.y_at(x, FENZ(x)) + FEN[0][4] for x in xs[8:220:4]); mw = max(H.y_at(x, WLE) for x in xs)
    D_('lengde over alt %.2f m mot %.2f; største bredde %.2f m på skroget og %.2f over fenderen mot %.2f (vannlinja %.2f, %.0f %%)' % (XF - XA, L, 2 * mb, 2 * mr, BEAM, 2 * mw, 100 * mw / mb), abs(XF - XA - L) < 0.02 and abs(2 * max(mb, mr) - BEAM) / BEAM < 0.03)
    dr = WL - min(kb(X_KA), 0.0 + kb(X_KA)); D_('dypgang %.2f m mot %.2f' % (dr, DRAFT), abs(dr - DRAFT) < 0.05)
    D_('arbeidsdekket %.2f m over vannet, shelterdekket %.2f midtskips, ripa %.2f ved stevnen og %.2f ved speilet' % (ZMD - WL, z_sd(XM) - WL, cap(XF) - WL, cap(XA) - WL), ZMD - WL > 0.6)
    D_('halestasjonen: %.2f m fri høyde (dekkskartet 1.85)' % (CEIL - ZMD), CEIL - ZMD >= 1.88); hr = WR - sdeck(11.0, 0); D_('styrhuset: %.2f m fra dekket til taket (dekkskartet 1.85)' % hr, hr >= 1.88)
    ey = ZWH + EYE_H; D_('øyet %.2f m over frontvinduenes underkant, %.2f under overkanten' % (ey - WS, WH - ey), ey - WS > 0.3 and WH - ey > 0.05)
    c = sum((V(p) for p in plot_face(0.02)), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (synsfeltet går ned til %.0f)' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    wc = wheel_c(); wx = wc.x + HO[0]; D_('rattet %.2f m forut for skipperen, setet %.2f m bak' % (wx - SKIP[0], SKIP[0] - SEAT[0]), 0.30 <= wx - SKIP[0] <= 0.55 and SKIP[0] - SEAT[0] >= 0.35)
    wz, lz = white_z(), lamp_z(); hs, hw = lz - cap(LAMP_X), wz - cap(LAMP_X); D_('topplanterna %.2f m over ripa (vedlegg I 2(b), 12-20 m: minst 2,5 m); sidelanternene %.2f m over skroget mot topplanternas %.2f (2(g): høyst tre firedeler, %.2f)' % (wz - cap(MX), hs, hw, 0.75 * hw), wz - cap(MX) >= 2.5 and hs <= 0.75 * hw)
    sp = FISH[1] - FISH[0]; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (2(i)(ii): minst 1 m), det hvite %.2f m over ripa (minst 2) og %.2f over sidelanternene (2(j): minst to ganger avstanden, %.2f)' % (sp, FISH[0] - cap(MX), FISH[0] - lz, 2 * sp), sp >= 1.0 and FISH[0] - cap(MX) >= 2.0 and FISH[0] - lz >= 2 * sp)
    pt = pole_top(); D_('topplanterna %.1f m fra flaggstanga og over den: spillet gir vimpel; toppen %.2f m over vannet mot air %.2f i VESSELS; masta akter %.2f' % (math.hypot(MX - pt[0], pt[1]), wz + 0.05 - WLE, 9.41, AM_TOP + 0.03 - WLE), math.hypot(MX - pt[0], pt[1]) > 1.0 and wz > pt[2] + 0.8 and max(wz + 0.05, AM_TOP + 0.03) - WLE <= 9.41)
    tip, low = PROP[2] + PR, PROP[2] - PR; D_('propellen Ø %.2f: %.2f m klaring til skroget over, %.2f til skoen, %.2f til kjølen forut, %.2f til roret akter; spissen %.2f m under vannet tom' % (2 * PR, zr(PROP[0]) - tip, low - kb(X_KA) - 0.07, X_KA - PROP[0] - 0.11, PROP[0] - 0.11 - RX_, WLE - tip), zr(PROP[0]) - tip > 0.10 and low - kb(X_KA) - 0.07 > 0.05 and X_KA - PROP[0] - 0.11 > 0.15 and PROP[0] - 0.11 - RX_ > 0.15 and WLE - tip > 0.3)
    # ---- the places against each other and the boat (deckcrew.js kitBoxes, 6 cm round each) ----
    D_('haleplassens ripe %.2f m over arbeidsdekket (jigRail 0.35-1.3); åpningen %.2f m høy, %.2f m lang, den akter %.2f' % (SILL - ZMD, HEAD - SILL, OP1 - OP0, AH1 - AH0), 0.35 <= SILL - ZMD <= 1.3 and HEAD - SILL >= 0.8)
    D_('haleren x %.2f, karet %.2f m akter for ham; luka %.2f m fra den som sløyer' % (HXX, HXX - TUB[0], -GUT_AT[1] * -1 - HOLD[3]), HXX - TUB[0] >= 0.5 and HOLD[3] < GUT_AT[1] - 0.25 and TABLE[1] < TUB[0] - 0.54)
    y0, y1, za, zh = SPORT; gz = SILL + 0.10; zf = z_red(0.0); D_('setteporten y %.2f til %.2f, terskelen %.2f m over arbeidsdekket; redskapet ut ved y -0.45 i %.2f; leideren %.2f m unna' % (y0, y1, za - ZMD, gz, 2.16 - 0.19 - y1), y0 + 0.1 < -0.45 < y1 - 0.1 and za + 0.15 < gz < zh - 0.15 and 0.4 <= za - ZMD <= 0.75 and 2.16 - 0.19 - y1 > 0.1)
    m6 = 0.06; ybi = lambda x: yin(x, ZMD + 0.5); gb = (GARN[0] - 0.6 - m6, GARN[0] + 0.6 + m6, GARN[1] - 0.5 - m6, GARN[1] + 0.5 + m6); sb = (STAMP[0] - 0.75 - 1.01 - m6, STAMP[0] - 0.75 + 1.01 + m6, STAMP[1] - 0.26 - 0.39 - m6, STAMP[1] - 0.26 + 0.39 + m6); yc = (y0 + y1) / 2; mg = (0.99 - 0.53 - m6, 0.99 + 0.53 + m6, yc - 0.3 - m6, yc + 0.3 + m6)
    ap = lambda a, b: a[1] <= b[0] + 1e-9 or b[1] <= a[0] + 1e-9 or a[3] <= b[2] + 1e-9 or b[3] <= a[2] + 1e-9; ir = lambda b: b[0] >= xin(ZMD) and b[1] <= XS0 + 0.01 and b[3] <= YA + 1e-9 and b[2] >= -min(ybi(b[0]), ybi(b[1])); gang = gb[2] + min(ybi(gb[0]), ybi(gb[1]))
    D_('redskapet akter: garnkaret, stampene og setterens magasin i rommet og fri av hverandre; gangen forbi garnkaret %.2f m (minst 0.7)' % gang, ir(gb) and ir(sb) and ir(mg) and ap(gb, sb) and ap(gb, mg) and ap(sb, mg) and gang >= 0.7)
    jx = sorted(x for _, x in JIG); gaps = [b - a for a, b in zip(jx, jx[1:])]; inop = lambda x: AH0 + 0.45 <= x <= AH1 - 0.45 or OP0 + 0.25 <= x <= OP1 - 0.45; hc = (HOLD[0] + HOLD[1]) / 2; hh = (HOLD[1] - HOLD[0]) / 2
    D_('juksaplassene: %d ved x %s, minst %.2f m mellom to (0.95), %.2f m fri av luka, %.2f fra haleren' % (len(JIG), jx, min(gaps), min(abs(x - hc) - hh for x in jx), HXX - max(jx)), len(JIG) == 4 and min(gaps) >= 0.95 and all(inop(x) for x in jx) and all(abs(x - hc) - hh > 0.33 for x in jx) and HXX - max(jx) > 0.6)
    hf = -AN['haulerFoot'][0]; D_('halerens fot %.2f m fra midten, %.2f innenfor sida' % (abs(hf), yin(HXX, ZMD + 0.02) - abs(hf)), yin(HXX, ZMD + 0.02) - abs(hf) >= 0.1)
    # ---- the roof: the rafts clear of the portal's legs, the turning array clear of the mast (0.61 m) ----
    fr = mx_(RAD_P[1] + 0.40) + mh(RAD_P[1] + 0.40)[0]; D_('radarens arm %.2f m fra masta når den går rundt; flåtene %.2f m fra portalens fot og %.2f innenfor takets kant' % (RAD_P[0] - 0.62 - fr, RAFT[1] - 0.375 - GY - 0.12, 3.05 - RAFT[1] - 0.375), RAD_P[0] - 0.62 - fr > 0.02 and RAFT[1] - 0.375 - GY - 0.12 > 0.03 and 3.05 - RAFT[1] - 0.375 > 0.2)
    # ---- the lettering ----
    D_('merket flyter %.0f mm utenfor sida (spillet krever %.0f); %.0f cm høye bokstaver (Jonas: 20), stripa %.2f ganger så lang som den er høy; kallesignalet %.2f ganger, %.1f cm høyt (§ 9: minst 6)' % (1000 * MARK_OFF, 6.6 + 0.6 * L, 74 * (MARKS[3] - MARKS[2]), (MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2]), (CALLS[1] - CALLS[0]) / CALLS[2], 74 * CALLS[2]), MARK_OFF >= 0.0066 + 0.0006 * L and abs((MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2]) - 4) < 0.1 and abs((CALLS[1] - CALLS[0]) / CALLS[2] - 4) < 0.2)
    D_('kallesignalet %.3f m over ripa og %.3f under håndlista' % (CALL_Z - CALLS[2] / 2 - cap(CALLS[1]) - 0.015, WS - 0.105 - 0.057 - CALL_Z - CALLS[2] / 2), CALL_Z - CALLS[2] / 2 - cap(CALLS[1]) - 0.015 > 0.02 and WS - 0.162 - CALL_Z - CALLS[2] / 2 > 0.02)
    D_('navnet på speilet z %.2f til %.2f, over setteporten (%.2f) og under ripa (%.2f)' % (STERN[1], STERN[2], zh, cap(0)), STERN[1] > zh + 0.1 and STERN[2] < cap(0) - 0.1)
    D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % (WLE - LAD_LOW), WLE - LAD_LOW >= 0.30)
    ln = stem_x(WLE + 1.5) + 0.05; D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%) og %.2f m bredt' % (ln, L, 2 * mr), -0.06 < (ln - L) / L < 0.03 and abs(2 * mr - BEAM) / BEAM < 0.05)
    worst = (0.0, 0, 0)
    for z in (1.6, 2.2, 2.7, 3.0, 3.5, 4.2, 5.0):
        X = [2.5 + 0.06 * i for i in range(200) if stem_x(z) > 2.5 + 0.06 * i + 0.5 and zr(2.5 + 0.06 * i) < z - 0.03]; yv = [H.y_at(x, z) for x in X]; d = [q - p for p, q in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f)' % worst, worst[0] < 0.02)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (24.5, -16.5, 8.4), (7.4, 0, 5.8), 35), ('stern3q', (-10.6, 15.0, 9.6), (6.2, 0, 5.6), 35), ('side', (7.5, -29, 5.0), (7.5, 0, 6.2), 35), ('above', (18.5, -12.0, 21.0), (7.0, 0, 5.4), 35), ('deck', (0.6, -4.5, 9.6), (7.0, 0.5, 6.0), 24)]
ZC = ZMD                     # the working deck's height (for shots.py K5)
EYE = (SKIP[0], SKIP[1], ZWH + EYE_H)
CLOSE = [('c_helm', (10.3, -0.3, 8.0), (12.2, -0.75, 7.2), 24, False, False), ('c_wh', (17.4, -7.4, 8.4), (10.6, -0.4, 7.4), 30, True, False), ('c_stern', (-5.0, -4.4, 7.6), (0.8, 0, 5.4), 32, True, False), ('c_bow', (18.2, -4.0, 8.2), (13.6, 0, 6.4), 30, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'ky', WLE, SHOTS)
    # the steadying sail's two parts (the game draws the one the state asks for: set at sea, furled in port; view3d/20-trawl-seine.js sailOf)
    sS, sF = sail_set(True), sail_furled(True); sS.name = 'SAIL'; sF.name = 'SAILF'
    for o in (sS, sF): o.hide_render = True
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'kyst15', 'name': 'Kystbåt 15 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'kyst15.glb', os.path.join(ROOT, 'src', 'data', 'boat-kyst15.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-kyst15-side.b64'), 7.5, 6.2, 17.4), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)),
                more=[{'name': 'sail', 'obj': sS, 'ao': False, 'show': False}, {'name': 'sailf', 'obj': sF, 'ao': False, 'show': False}])


if __name__ == '__main__':
    main()
