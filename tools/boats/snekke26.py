"""The 26 ft fibreglass snekke (snekke): a 7.9 m coastal boat with a round stern and a moulded clinker-look hull, a black twisted rope
fender in the joint between the hull and the deck, a cabin trunk with sloping front windows, an aluminium windscreen with a hard top over
the helm and an open cockpit aft for the gear; a 30 hp inboard diesel turning a three-bladed propeller in an aperture between the keel and
the rudder.

Third version, 28.12.2026 (docs/skipsmodeller/snekke-grunnlag.md kap. 10; Jonas: «lage reviderte versjoner av alle båtene», at least half
again as real, easy to paint, fitted to the work aboard). Drawn after photographs of two boats of the type (not in the repository, no name
in the model): the round stern with the laps running all the way round, the rope and its joint, the rolled deck edge, the windows, the
varnished bulkhead with its door, the teak sole. The sheer, the half-breadths, the keel and the places for the work are the second
version's (01.11.2026 and OB6 09.11.2026): the game reads them.

The hull is ONE surface (hullkit.Mesh): both sides with the laps round the stern, the keel, the rolled edge, the gunwales and the liner, the
side decks and the foredeck share their points. The outlets are real holes, cut with a boolean and lined; the windows are openings with
rubber, glass and what is behind. The dirt is skitt.py's: it begins where water, rubber, steel and fish leave it. The middle version is
built by the script too (build(1)), not squeezed together from the near one.

Paint zones: 1 the hull, 2 the sheer strake under the rope, 3 the deck moulding (the edge, the gunwales, the trunk, the hard top), 4 the
non-slip decks; the laps, the panels and the dirt keep their shade under paint (PSH).

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft, no
radar, no ring buoys. The plotter and the VHF are standard on this boat (VESSELS.snekke.std) and are part of her.

    pip install bpy==4.5.4   (Python 3.11)
    python3 tools/boats/snekke26.py            -> src/data/boat-snekke26.b64 (+ the side picture), renders in tools/boats/out/
    python3 tools/boats/snekke26.py fast       -> the same without the renders
    python3 tools/boats/snekke26.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3 tools/boats/snekke26.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the stern's top, y to port, z up from the keel's underside (the base line); the waterline is z = 1.16."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
from hullkit import Mesh, Sheet, Wall, tint_paint, n3, ss, lerp, circle, rr, bend, sweep, lathe, obb, rbox, windows, mould_roof, louvre, foot, cut_holes, tube, toward, round_plan
from skitt import Skitt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 7.9; BEAM = 2.7; DRAFT = 1.2; DISP = 3.0                 # VESSELS.snekke
WLD = 1.2; XA = 0.0; XF = 7.9; XM = (XA + XF) / 2; HB = BEAM / 2
# the waterline of the empty boat (OB6 09.11.2026, valg 18 A in docs/planer/om-bord.md: disp is the empty boat): the drawing's 1.20 (WLD,
# what the form, the paint and the fittings are drawn from) is a laden waterline; the empty boat floats 4 cm lower (check(): 3.0 t), and
# the game's frame is hers, so the boot top and the bottom paint show over the water
WL = 1.16
ZC = 1.58                    # the cockpit sole, self-draining, 0.42 m over the water
X_BH = 3.75                  # the bulkhead at the cockpit's forward end: the cabin trunk's aft face with the companionway
X_KA = 1.05                  # the keel's after edge, the forward side of the propeller's aperture
RAKE = 0.10                  # the stern's rake: its top stands this far aft of its foot
XR = 1.05; PS = 3.2          # the round stern in plan: a superellipse from full breadth at XR to the centre line at x = 0
LAPS = 6                     # the moulded clinker laps between the boot top and the sheer strake
LAP = 0.017                  # how far each lap's lower edge stands out
BAND = (0.235, 0.130)        # the smooth sheer strake: from this far under the sheer to this far under it
ROPE = 0.103                 # the rope fender's middle under the sheer
SLB = 0.012                  # the paint lines rise 12 mm a metre forward of midships (planliste kap. 29: they follow the sheer)
Z_AF = WLD + 0.05; Z_BT = WLD + 0.13                           # the antifouling to 5 cm over the water, the boot top over it (amidships)
GW = 0.14                    # the gunwale's width over the cockpit
Q = 2                        # the level being built: 2 near, 1 middle, 0 far


# ---------- the lines (metres). The sheer, the half-breadths and the stem were read off pictures of the type on 13.10.2026; the keel, the
# body's depth and the sections are the second version's (01.11.2026); the round stern is new (28.12.2026) ----------
SHEER = [(XA, 2.20), (1.0, 2.17), (2.5, 2.16), (4.0, 2.20), (5.5, 2.29), (6.6, 2.40), (7.4, 2.50), (XF, 2.56)]
BS = [(XA, 1.27), (1.0, 1.31), (2.5, 1.35), (4.0, 1.35), (5.2, 1.30), (6.1, 1.16), (6.8, 0.92), (7.3, 0.62), (7.65, 0.32), (XF, 0.0)]
BW = [(XA, 1.09), (1.0, 1.13), (2.5, 1.165), (4.0, 1.15), (5.2, 1.03), (6.1, 0.79), (6.7, 0.48), (7.1, 0.22), (7.36, 0.0), (XF, 0.0)]
# the keel's underside, the forefoot and the stem's fore edge (the profile): 1.2 m under the water at the after end of the keel (the
# game's draft), a little drag forward, the forefoot rising into the raked, rounded stem, which meets the water at 7.36 m
KB = [(X_KA, 0.03), (1.4, 0.0), (3.0, 0.0), (4.5, 0.08), (5.3, 0.22), (5.9, 0.38), (6.4, 0.56), (6.95, 0.82), (7.3, 1.12), (7.55, 1.45),
      (7.72, 1.80), (7.83, 2.18), (XF, 2.56)]
# the body's centreline where the garboard meets the keel's side (the canoe body), rising aft to the stern's foot 0.10 m under the
# water, and forward into the forefoot
ZROOT = [(XA, 1.10), (0.5, 1.03), (1.0, 0.95), (1.6, 0.87), (2.4, 0.81), (3.6, 0.79), (4.6, 0.81), (5.4, 0.83), (6.0, 0.86), (6.6, 0.91)]
WKB = [(X_KA, 0.0), (X_KA + 0.14, 0.064), (4.6, 0.066), (5.8, 0.052), (6.6, 0.036), (7.3, 0.022), (XF, 0.014)]   # the keel's (the stem's) half siding
def zs(x): return interp(SHEER, x)
def stern_round(x):
    if x >= XR: return 1.0
    return max(0.0, 1 - ((XR - max(0.0, x)) / XR) ** PS) ** (1 / PS)
def hbs(x): return max(0.0, interp(BS, x) * stern_round(x))
def hbw(x): return max(0.0, interp(BW, x) * stern_round(x))
def kb(x): return interp(KB, x) if x >= X_KA - 1e-9 else None
def wk(x): return interp(WKB, x) if x >= X_KA - 1e-9 else 0.0
def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h * h * k / 4
def zr(x):
    """the canoe body's centreline height: the root table aft and amidships, joining the profile forward with a soft fillet"""
    r = interp(ZROOT, x)
    if x < X_KA: return r
    return -smin(-r, -(kb(x) + 0.02), 0.12)
def x_of(x, z):
    """a station's point at height z, with the stern's rake carried into the stations aft of XR: its top at x = 0, its foot RAKE forward of it"""
    z0, z1 = zr(XA), zs(XA); t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
    return x + RAKE * (1 - t) * max(0.0, 1 - x / XR)
_SX = {}
def stem_x(z):
    """where the stem's fore edge is at height z"""
    k = round(z, 3)
    if k not in _SX:
        lo, hi = 5.0, XF
        if kb(hi) <= z: _SX[k] = XF
        else:
            for _ in range(40):
                m = (lo + hi) / 2
                if kb(m) < z: lo = m
                else: hi = m
            _SX[k] = hi
    return _SX[k]


# ---------- the sections ----------
def catmull(P, n=10):
    out = [P[0]]; R = [P[0]] + P + [P[-1]]
    for i in range(1, len(R) - 2):
        p0, p1, p2, p3 = R[i - 1], R[i], R[i + 1], R[i + 2]
        for k in range(1, n + 1):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out

_CV = {}
def body(x):
    """the body's half-section at x from the keel's root to the sheer as a polyline (y, z) rising in z: a hollow garboard out of the keel
    (the wine-glass section of a snekke), a soft bilge to the waterline, the topsides flaring out to the sheer; forward of the stem's
    waterline a fine V flaring to the sheer"""
    k = round(x, 5)
    if k in _CV: return _CV[k]
    z0, s, Bs, Bw = zr(x), zs(x), hbs(x), hbw(x); w0 = wk(x) + (0.018 - 0.010 * ss(6.4, 7.3, x) if x >= X_KA + 0.14 else 0.018 * max(0.0, x - X_KA) / 0.14)
    if z0 >= WLD - 0.03 or Bw < w0 + 0.02:
        P = [(w0, z0), (w0 + (Bs - w0) * 0.50, z0 + (s - z0) * 0.56), (Bs, s)]
    else:
        D = WLD - z0; b = Bw - w0
        P = [(w0, z0), (w0 + b * 0.06, z0 + D * 0.14), (w0 + b * 0.45, z0 + D * 0.36), (w0 + b * 0.80, z0 + D * 0.62), (w0 + b * 0.96, z0 + D * 0.86), (Bw, WLD),
             (Bw + (Bs - Bw) * 0.45, WLD + (s - WLD) * 0.50), (Bs, s)]
    c = catmull(P, 14); mono = [c[0]]
    for p in c[1:]:
        if p[1] > mono[-1][1] + 1e-5: mono.append((max(w0, p[0]), p[1]))
    _CV[k] = mono; return mono

def y_at(x, z):
    """the outside's half-breadth at x and height z (the body, without the laps)"""
    c = body(x)
    if z <= c[0][1]: return c[0][0] if x >= X_KA else 0.0
    for a, b in zip(c, c[1:]):
        if a[1] <= z <= b[1]: t = (z - a[1]) / max(1e-9, b[1] - a[1]); return a[0] + (b[0] - a[0]) * t
    return c[-1][0]
_NR = {}
def nrm(x, z):
    """the way out of the port side in plan at (x, z): right aft at the stern's middle, right forward at the stem"""
    if x <= 1e-4: return (-1.0, 0.0)
    if x >= XF - 1e-4: return (1.0, 0.0)
    k = (round(x, 4), round(z, 3))
    if k not in _NR:
        h = min(0.01, x / 2, (XF - x) / 2); a, b = max(x - h, 0.0), min(x + h, XF); dx = x_of(b, z) - x_of(a, z); dy = y_at(b, z) - y_at(a, z); l = math.hypot(dx, dy); _NR[k] = (-dy / l, dx / l)
    return _NR[k]

def arc_pts(x, z1, n):
    """n + 1 points along the body from its root up to height z1, evenly by length"""
    c = body(x); pts = [c[0]]
    for p in c[1:]:
        if p[1] >= z1:
            a = pts[-1]; t = (z1 - a[1]) / max(1e-9, p[1] - a[1]); pts.append((a[0] + (p[0] - a[0]) * t, z1)); break
        pts.append(p)
    if len(pts) == 1: return [pts[0]] * (n + 1)
    Lc = [0.0]
    for a, b in zip(pts, pts[1:]): Lc.append(Lc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out = []
    for k in range(n + 1):
        s = Lc[-1] * k / n
        for i in range(1, len(Lc)):
            if Lc[i] >= s - 1e-12:
                t = (s - Lc[i - 1]) / max(1e-12, Lc[i] - Lc[i - 1]); a, b = pts[i - 1], pts[i]; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); break
    return out

Z_L0 = WLD + 0.15
def lap_z(x, k):
    """the height of the k-th lap's lower edge (k = 0 the boot top's, LAPS the sheer strake's foot), following the sheer"""
    z1 = zs(x) - BAND[0] - 0.004; return Z_L0 + (z1 - Z_L0) * k / LAPS
LP = [(0.0, 1.0), (0.35, 0.45), (0.84, 0.05), (0.965, 0.0)]                  # a strake: how far up it (0..1), how much of LAP it stands out
EDGE = [(0.076, 0.016), (0.056, 0.026), (0.030, 0.024), (0.010, 0.012), (0.0, -0.008)]     # the deck's rolled edge over the rope: under the sheer, out
def lap_fade(x, z): return ss(0.05, 0.38, stem_x(z) - x)                      # the laps run out a hand's breadth from the stem
def lap_off(x, z):
    """how far the lapped outside stands out of the body at (x, z)"""
    s = zs(x)
    if z < Z_L0 - 1e-6: return 0.0
    if z >= s - BAND[0] - 1e-6:
        T = [(s - BAND[0], 0.012), (s - BAND[1], 0.012), (s - BAND[1] + 0.002, 0.002), (s - 0.078, 0.002)] + [(s - u, o) for u, o in EDGE]
        for a, b in zip(T, T[1:]):
            if z <= b[0]: return a[1] + (b[1] - a[1]) * max(0.0, (z - a[0]) / max(1e-9, b[0] - a[0]))
        return T[-1][1]
    t = (z - Z_L0) / (lap_z(x, LAPS) - Z_L0) * LAPS; t -= math.floor(t + 1e-9)
    for a, b in zip(LP, LP[1:]):
        if t <= b[0]: return LAP * lap_fade(x, z) * (a[1] + (b[1] - a[1]) * max(0.0, t - a[0]) / (b[0] - a[0]))
    return 0.0
def skin(x, z, sg=1, o=0.0):
    """the point on the lapped outside at station x and height z on the side sg, o out from it, and the way out"""
    x = min(max(x, 0.0), XF); n = nrm(x, z); d = lap_off(x, z) + o; e = 0.03; dz = (y_at(x, z + e) - y_at(x, z - e)) / (2 * e)
    return V((x_of(x, z) + n[0] * d, sg * (y_at(x, z) + n[1] * d), z)), V((n[0], sg * n[1], -dz)).normalized()

NKB = 4
def section(x, fine=True):
    """the whole half-section at x as (y, z, kind, off) from the keel's underside on the centre line to the deck's edge; the counts never
    change (points collapse where a band is empty: aft of the keel, at the stem). kind: 'k' keel, 'b' bottom, 't' the lapped topside, 'n' the
    sheer strake, 'c' the rope's channel, 'e' the deck's rolled edge; off: how far the point stands out of the body, along nrm"""
    out = []; z0 = zr(x); w = wk(x); r = body(x)[0][0]; nb = {2:14, 1:8, 0:4}[Q if fine else 0]
    if x >= X_KA:
        b = kb(x); f = min(1.0, (x - X_KA) / 0.14); ww = w * f
        out += [(0.0, b, 'k', 0), (ww * 0.55, b, 'k', 0), (ww * 0.92, b + 0.012, 'k', 0), (ww, b + 0.035, 'k', 0)]
        for i in range(1, NKB + 1): out.append((ww + (r - ww) * i / NKB, b + 0.035 + (z0 - b - 0.035) * i / NKB, 'k', 0))
    else: out += [(0.0, z0, 'k', 0)] * (4 + NKB)
    out += [(y, z, 'b', 0) for y, z in arc_pts(x, min(zs(x), max(z0, Z_L0)), nb)[1:]]
    s = zs(x); cl = lambda z: min(s, max(z0, z))
    def add(z, kd, off): zq = cl(z); out.append((y_at(x, zq), zq, kd, off * min(1.0, max(0.0, zq - z0) / 0.02)))
    if fine:
        for k in range(LAPS):
            za, zz = lap_z(x, k), lap_z(x, k + 1)
            for t, o in (LP if Q == 2 else (LP[0], LP[3])): add(lerp(za, zz, t), 't', LAP * o * lap_fade(x, za))
        for u, o, kd in ((BAND[0], 0.012, 'n'), (BAND[1], 0.012, 'n'), (BAND[1] - 0.002, 0.002, 'c'), (0.078, 0.002, 'c')): add(s - u, kd, o)
        for u, o in (EDGE if Q == 2 else (EDGE[0], EDGE[2], EDGE[4])): add(s - u, 'e', o)
    else:
        add(Z_L0 + 0.35, 't', 0)
        for u, o, kd in ((BAND[0], 0.008, 'n'), (BAND[1] - 0.002, 0.008, 'c'), (0.076, 0.016, 'e'), (0.0, 0.0, 'e')): add(s - u, kd, o)
    return out


# ---------- colours: white gelcoat, a navy sheer strake, red antifouling, a navy boot top (paint zones: 1 the hull, 2 the strake, 3 the deck
# moulding, 4 the non-slip decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.47, 0.13, 0.10), 0.12); w('boot', (0.07, 0.09, 0.16), 0.45); w('hull', (0.90, 0.90, 0.87), 0.62, 1)
    w('band', (0.085, 0.115, 0.215), 0.55, 2); w('white', (0.90, 0.90, 0.87), 0.55, 3); w('inner', (0.86, 0.86, 0.83), 0.35); w('chan', (0.30, 0.31, 0.32), 0.3)
    w('nonslip', (0.74, 0.75, 0.72), 0.06, 4); w('caulk', (0.045, 0.043, 0.040), 0.15); w('teak', (0.50, 0.33, 0.19), 0.18); w('mahog', (0.40, 0.19, 0.095), 0.50); w('oak', (0.60, 0.38, 0.17), 0.50)
    w('steel', (0.74, 0.76, 0.78), 0.85, 0, 0.85); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('alu', (0.68, 0.70, 0.72), 0.6, 0, 0.7)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.04, 0.04, 0.045), 0.4); w('rubber', (0.050, 0.052, 0.060), 0.22); w('frame', (0.07, 0.07, 0.08), 0.45)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.10, 0.10, 0.11), 0.5); w('cush', (0.13, 0.13, 0.14), 0.35); w('seat', (0.83, 0.81, 0.76), 0.40); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.88, 0.87, 0.82), 0.3)
    w('canvas', (0.075, 0.10, 0.19), 0.08); w('rope', (0.62, 0.60, 0.53), 0.1); w('blueline', (0.10, 0.22, 0.42), 0.1)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('cabin', (0.05, 0.05, 0.06), 0.2); w('curtain', (0.30, 0.33, 0.45), 0.05)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5)
    w('lens', (0.95, 0.94, 0.85), 0.9); w('board', (0.90, 0.90, 0.86), 0.35); w('red', (0.62, 0.05, 0.04), 0.6); w('needle', (0.80, 0.12, 0.06), 0.4)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)
def hsh(k): return math.modf(abs(math.sin(k * 12.9898 + 4.1) * 43758.5453))[0]


# ---------- where the lettering is, and the outlets ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex)
MARKS = (5.70, 6.51, 0.262, 0.4645)    # the registration mark on each bow under the strake: x from, to; its top and its foot under the sheer (15 cm letters, § 23)
CALLS = (4.62, 5.14, 0.290, 0.420)     # the call sign abaft it (9.6 cm letters)
STERN = (0.56, 0.250, 0.470)           # the name and the home port across the stern: half their width; top and foot under the sheer (vessel3d.js transom)
def lettered(x, up):
    """1 where lettering is on her side (x along, up under the sheer), fading out round it: the gelcoat clean there, the dirt kept off"""
    return max(ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - up, up - d, 0.0)) for a, b, c, d in (MARKS, CALLS))
EXH = (-0.45, 0.22); EXH_R = 0.045     # the wet exhaust's outlet in the stern (y, height over the water)
SCUP = [(0.99, ZC + 0.045), (-0.99, ZC + 0.045)]                       # the cockpit's drains, through the stern's corners (y, z), r 0.024
BILGE = (2.60, -1, 0.30)               # the bilge pump's outlet (x, side, height over the water)
OUTS = [BILGE, (3.30, 1, 0.36), (4.62, 1, 0.42), (4.30, -1, 0.40)]     # and the galley sink's, the shower's, the battery box's vent
OUT_R = 0.015


# ---------- the wear, a corner at a time: weathered gelcoat of 1980 (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; cl = lettered(xs_, up); v = 0.985 + 0.045 * n3(x * 2.6, z * 5.0, side) + 0.02 * n3(x * 9.0, z * 2.0, side * 4.0)
        t = (z - Z_L0) / (lap_z(xs_, LAPS) - Z_L0) * LAPS; ld = 0.0
        if z > Z_L0 - 0.002 and t < LAPS: t -= math.floor(t + 1e-6); ld = (0.20 * ss(0.90, 0.965, t) + 0.05 * ss(0.62, 0.90, t)) * lap_fade(xs_, z)          # the shade and the dirt under each lap
        grime = 0.13 * ss(0.17, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0)))
        scuff = 0.07 * ss(0.15, 0.6, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.28, 0.0, abs(z - (WLD + 0.55))) * (1 - cl)                                     # quays and fenders
        yl = 0.32 * ss(0.05, 0.65, n3(x * 1.2, z * 3.0, side * 7.1)) * (1 - 0.8 * cl); f = v * (1 - ld) * (1 - grime) * (1 - scuff); c = toward(m, (0.80, 0.77, 0.66), yl)
        return [c[0] * f, c[1] * f, c[2] * f * (1 - 0.08 * grime), (1 - 0.75 * ld) * (1 - 0.5 * grime) * (1 - 0.5 * scuff)]
    if nm in ('band', 'boot'):
        v = 0.95 + 0.22 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, side)) - 0.10 * ss(WLD + 0.06, WLD - 0.02, z); return [v, v, v, min(1.0, 0.9 + 0.1 * v)]               # the navy chalked by the sun
    if nm == 'af':
        v = 0.86 + 0.14 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WLD - 0.10, WLD + 0.02, z) * (0.45 + 0.55 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1)))         # slime and weed at the water
        return [v * (1 - 0.32 * g), v * (1 + 0.22 * g), v * (1 - 0.20 * g)]
    if nm == 'white':
        v = 0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0); s = zs(xs_); lo = 0.0
        if z > s + 0.02 and z < s + 0.60 and abs(n.z) < 0.6: lo = 0.09 * ss(0.12, 0.0, z - s) + 0.04 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))         # splashes round the trunk's foot, runs down it
        if n.z > 0.6 and x < X_BH and z < s + 0.05: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.10 * ss(0.5, 0.1, abs(x - 1.95))               # the gunwale walked and worked on
        yl = 0.22 * ss(0.1, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)); c = toward(m, (0.80, 0.77, 0.66), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.6 * lo]
    if nm == 'nonslip':
        v = 0.97 + 0.08 * n3(x * 5.0, y * 5.0, 1.0) - 0.10 * ss(0.15, 0.6, n3(x * 9.0, y * 9.0, 6.0)); return [v, v, v * 0.99, min(1.0, v + 0.02)]
    if nm == 'inner':
        d = 0.16 * ss(0.22, 0.0, z - ZC) + 0.06 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.10 * d)]
    if nm == 'teak':
        v = 0.94 + 0.16 * n3(x * 2.2, y * 22.0, z * 3.0); w_ = 0.0
        for a, b, r in ((1.95, -0.60, 0.55), (2.95, -0.68, 0.45), (1.85, 0.40, 0.45), (3.35, 0.30, 0.45), (2.3, 0.0, 0.6)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))
        gy = 0.30 * ss(-0.1, 0.6, n3(x * 1.6, y * 2.5, 1.0)) + 0.25 * w_; v *= 1 - 0.10 * w_; return [q * v for q in toward(m, (0.52, 0.47, 0.40), gy)]           # silvered where the sun and the boots take it
    if nm in ('mahog', 'oak'):
        g = 0.95 + 0.12 * n3(x * 14.0, y * 14.0, z * 1.6) + 0.06 * n3(x * 40.0, y * 40.0, z * 4.0); g *= 1 - 0.20 * ss(ZC + 0.12, ZC, z); return [g, g, g]
    if nm == 'board':
        st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    if nm in ('alu', 'steel'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm in ('rubber', 'canvas'): v = 1.0 + 0.7 * ss(0.05, 0.5, n3(x * 5.0, y * 5.0, z * 9.0)); return [v, v, v]                                             # chalked by salt
    if nm in ('seat', 'dial', 'rope'): v = 0.96 + 0.07 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 0.99]
    return None


# ---------- the plan of the decks ----------
def pt_in(x, d, z=None, h=None):
    """the point d metres in from the sheer's outside at station x (along the way out in plan), at height z (the sheer's), port side"""
    s = zs(x); n = nrm(x, s); return V((x_of(x, s) - n[0] * d, max(0.0, y_at(x, s) - n[1] * d), s if z is None else z))
def gw(x): return GW + (hbs(X_BH) - 1.055 - GW) * ss(3.02, X_BH, x)             # the gunwale widens inboard to a shoulder where it meets the trunk
def foot_in(x):
    """the liner's foot on the sole: 7 cm in from the hull there, and at least 3 cm in from the gunwale's inner edge"""
    n = nrm(x, ZC); p = V((x_of(x, ZC) - n[0] * 0.07, y_at(x, ZC) - n[1] * 0.07, ZC)); g = pt_in(x, gw(x)); e = (g.x - p.x) * n[0] + (g.y - p.y) * n[1]
    if e < 0.03: p -= V((n[0], n[1], 0)) * (0.03 - e)
    return V((p.x, max(0.0, p.y), ZC))
_LN = {}
def line_of(nm):
    """the cockpit's lines in plan as (x, y) from the stern's middle forward: 'edge' the gunwale's inner edge, 'foot' the liner's foot, or a
    number: so far in from the sheer's outside"""
    if nm not in _LN:
        X = [XR * (k / 60) ** 2 for k in range(61)] + [XR + (X_BH - XR) * k / 60 for k in range(1, 61)]
        _LN[nm] = [(q.x, q.y) for q in ((pt_in(x, gw(x)) if nm == 'edge' else foot_in(x) if nm == 'foot' else pt_in(x, nm)) for x in X)]
    return _LN[nm]
def y_on(nm, x):
    L_ = line_of(nm)
    if x <= L_[0][0]: return L_[0][1]
    for a, b in zip(L_, L_[1:]):
        if a[0] <= x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / max(1e-9, b[0] - a[0])
    return L_[-1][1]
def x_on(nm, y):
    """where a line of the round stern crosses the half-breadth y (its after end)"""
    L_ = line_of(nm); y = abs(y)
    for a, b in zip(L_, L_[1:]):
        if a[1] <= y <= b[1] and b[1] > a[1]: return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return L_[0][0]
def yi(x): return y_on('edge', x)                           # the gunwale's inner edge over the cockpit
def yb(x): return y_on('foot', x)                           # the liner's foot on the sole
def gunwale_y(x): return y_on(0.10, x)                      # where things stand on the gunwale's top
def zg(x): return zs(x) + 0.003                             # the gunwale's top
def stern_x(y, z):
    """the station of the stern's outside at the half-breadth y and height z"""
    y = abs(y); lo, hi = 0.0, XR
    for _ in range(40):
        m = (lo + hi) / 2
        if y_at(m, z) < y: lo = m
        else: hi = m
    return hi

TR = [(X_BH, 1.105), (5.30, 1.03), (6.20, 0.74), (6.52, 0.0)]                        # the cabin trunk's foot: the sides, the slanting panels, the two front ones
TH = [(X_BH, 1.062, 2.755), (5.225, 0.985, 2.735), (6.00, 0.665, 2.700), (6.265, 0.0, 2.695)]   # and its head (x, y, z)
def ytr(x):
    for a, b in zip(TR, TR[1:]):
        if a[0] <= x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return 0.0
def deckz(x, y):
    """the side decks and the foredeck, cambered more forward"""
    return zs(x) + 0.003 + 0.045 * ss(4.2, 6.2, x) * ss(7.86, 7.45, x) * (1 - min(1.0, abs(y) / max(hbs(x), 1e-3)) ** 2)
def zhead(x):
    P = [(a[0], a[2]) for a in TH]
    for a, b in zip(P, P[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0.0, x - a[0]) / (b[0] - a[0])
    return P[-1][1]
def ttop(x, y):
    """the trunk's top inside its bevelled edge"""
    return zhead(x) + 0.075 + 0.030 * (1 - min(1.0, abs(y) / 1.0) ** 2)


# ---------- the hull as one surface ----------
def stations():
    n = {2:28, 1:9, 0:5}[Q]; X = []
    pl = [(XR * (k / 240) ** 3, 0) for k in range(241)]; pl = [(x, hbs(x)) for x, _ in pl]; d = [0.0]                    # round the stern evenly along the sheer
    for a, b in zip(pl, pl[1:]): d.append(d[-1] + math.dist(a, b))
    for k in range(n + 1):
        t = d[-1] * k / n; i = next(j for j in range(1, len(d)) if d[j] >= t - 1e-9); f = (t - d[i - 1]) / max(1e-9, d[i] - d[i - 1]); X.append(pl[i - 1][0] + (pl[i][0] - pl[i - 1][0]) * f)
    step = {2:0.082, 1:0.30, 0:0.85}[Q]; m = max(1, round((7.35 - XR) / step)); X += [XR + (7.35 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[7.35 + 0.045 * k for k in range(1, 12)], 1:[7.5, 7.7], 0:[7.7]}[Q]
    sp = [XA, X_BH, XF]
    if Q == 2:
        sp += [X_KA - 0.002, X_KA, X_KA + 0.05, X_KA + 0.10, X_KA + 0.14, 6.48, 6.52]
        sp += stem_stations(lambda x: kb(x) if x >= X_KA else 0.0, [Z_L0] + [lambda x, k=k: lap_z(x, k) for k in range(1, LAPS + 1)] + [lambda x: zs(x) - BAND[0], lambda x: zs(x) - BAND[1], lambda x: zs(x) - 0.076], 5.0, XF - 0.015)
    else: sp += [X_KA - 0.002, X_KA, X_KA + 0.14, 6.50]
    if Q == 2:          # across the flat of the stern a station hardly moves along her: set by the breadth, close on both sides of the exhaust (its shade ran half a plank out)
        st = [stern_x(y, WLD + EXH[1]) for y in (0.14, 0.27, 0.382, 0.518)]; X = [x for x in X if x > st[-1] + 0.004]; sp += st
    g = {2:0.016, 1:0.05, 0:0.10}[Q]; X = [x for x in X if all(abs(x - s) > (g if x > 0.05 else 0.004) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

HMAT = {'k':'af', 'b':'hull', 't':'hull', 'n':'band', 'c':'chan', 'e':'white'}; HKIND = {'k':1, 'b':1, 't':1, 'n':2, 'c':4, 'e':3}
def hull_shell(M):
    """both sides round the stern in one, the keel, the rolled edge and the gunwales, the cockpit's liner down to a hollow at the sole, the
    bulkhead's white, the side decks up to under the trunk and the foredeck"""
    xs = stations(); fine = Q > 0; S = {}; hi = Q == 2
    for x in xs:
        S[x] = []; s = zs(x)
        for y, z, k, o in section(x, fine): z = min(z, s - 0.006 * ss(7.78, 7.82, x)); n = nrm(min(x, 7.80), z); o *= ss(7.89, 7.80, x); S[x].append((x_of(x, z) + n[0] * o, max(0.0, y + n[1] * o), z, k))
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[a], S[b]; n = nrm((a + b) / 2, 1.6)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; dy = math.hypot(Sa[j + 1][1] - Sa[j][1], Sa[j + 1][0] - Sa[j][0]); dz = Sa[j + 1][2] - Sa[j][2]; low = abs(dz) < dy * 0.25; aft = b <= X_KA + 1e-6
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], C[HMAT[k]], (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 2 else (0.2, sg, 0) if k == 'k' else (0, 0, -1) if low and k in 'bt' else (n[0], sg * n[1], 0), HKIND[k])
    # ---- the cockpit: rows from the rolled edge in over the gunwale, down the liner, round the hollow and across the sole ----
    cp = [x for x in xs if x <= X_BH + 1e-9]; NS = {2:10, 1:4, 0:2}[Q]
    def crow(x):
        s = zs(x); g = gw(x); e = S[x][-1]; f = foot_in(x); n = nrm(x, ZC); i = pt_in(x, g, s - 0.042)
        P = [V(e[:3])] + ([pt_in(x, 0.032, s + 0.004), pt_in(x, g - 0.020, s + 0.003), pt_in(x, g - 0.005, s - 0.003)] if hi else []) + [pt_in(x, g, s - 0.016)] + ([i, V((lerp(i.x, f.x, 0.5), lerp(i.y, f.y, 0.5), lerp(i.z, ZC, 0.5)))] if hi else [])
        up = i - f; P += [f + up * (0.040 / max(up.z, 0.1))]; q = lambda d, z: V((f.x - n[0] * d, max(0.0, f.y - n[1] * d), ZC + z))
        return P + ([q(0.010, 0.012)] if hi else []) + [q(0.036, 0.0)]
    R = {x: crow(x) for x in cp}; nc = len(R[cp[0]]); ng = 4 if hi else 1
    for a, b in zip(cp, cp[1:]):
        n = nrm((a + b) / 2, ZC)
        for j in range(nc - 1):
            for sg in (1, -1): M.f([(q[0], sg * q[1], q[2]) for q in (R[a][j], R[b][j], R[b][j + 1], R[a][j + 1])], C['white'] if j < ng + (1 if hi else 0) else C['inner'], (0, 0, 1) if j < ng - (0 if hi else 0) else (-n[0], -sg * n[1], 0.4))
        A_, B_ = R[a][-1], R[b][-1]
        for i in range(NS):
            t0, t1 = 1 - 2 * i / NS, 1 - 2 * (i + 1) / NS; M.f([(A_.x, A_.y * t0, ZC), (B_.x, B_.y * t0, ZC), (B_.x, B_.y * t1, ZC), (A_.x, A_.y * t1, ZC)], C['caulk'] if hi else C['teak'], (0, 0, 1))
    # ---- forward of the bulkhead: from the edge in over the deck to under the trunk's foot, then to the middle ----
    fw = [x for x in xs if x >= X_BH - 1e-9]; NF = {2:6, 1:3, 0:2}[Q]
    def drow(x):
        e = V(S[x][-1][:3]); w = ytr(x) - 0.035 if x < 6.50 else 0.0; w = max(0.0, min(w, e.y - 0.01)); d1 = min(0.032, (e.y - w) * 0.4)
        return [e] + ([V((x, e.y - d1, deckz(x, e.y - d1)))] if hi else []) + [V((x, lerp(e.y - (d1 if hi else 0), w, i / NF), deckz(x, lerp(e.y - (d1 if hi else 0), w, i / NF)))) for i in range(1, NF + 1)]
    D = {x: drow(x) for x in fw}
    for a, b in zip(fw, fw[1:]):
        for j in range(len(D[a]) - 1):
            for sg in (1, -1): M.f([(q[0], sg * q[1], q[2]) for q in (D[a][j], D[b][j], D[b][j + 1], D[a][j + 1])], C['white'], (0, 0, 1))
    # the bulkhead's white at the sides, out to the liner (the varnished panel with its door stands before the rest)
    k0 = ng - 1 if hi else 0; half = [V(p) for p in R[cp[-1]][k0:]]; e = D[fw[0]]; ztop = zs(X_BH) + 0.003
    for sg in (1, -1): M.f([(X_BH, sg * p.y, p.z) for p in half] + [(X_BH, sg * 0.985, ZC), (X_BH, sg * 0.985, ztop), (X_BH, sg * min(half[0].y, e[-1].y), ztop)], C['white'], (-1, 0, 0))
    return S

def bez(q, t): a, b, c = q; return a * (1 - t) ** 2 + b * (2 * t * (1 - t)) + c * t * t
def stem_head(A):
    """the stem's head, where the two sides meet: the sheer strake, the rope's bed and the deck's rolled edge carried round it, closed on top"""
    if Q < 2: return
    lv = [(0.300, 0.003, 'hull'), (BAND[0] + 0.001, 0.003, 'hull'), (BAND[0], 0.015, 'band'), (BAND[1], 0.015, 'band'), (BAND[1] - 0.002, 0.005, 'chan'), (0.078, 0.005, 'chan')] + [(u, o + 0.003, 'white') for u, o in EDGE]
    n = 6; rows = []; xe = 7.79
    for u, o, m in lv:
        xt = stem_x(zs(XF) - u) + o + 0.004; q = lambda x: skin(x, zs(x) - u, 1, o - lap_off(x, zs(x) - u))[0]; p, p0 = q(xe), q(xe - 0.04); sl = (p.y - p0.y) / (p.x - p0.x); c = V((xt, max(0.010, p.y + sl * (xt - p.x)), 0)); e = V((xt, 0, 0)); h = []
        for k in range(n + 1): b = bez((p, c, e), k / n); h.append((b.x, max(0.0, b.y), zs(min(b.x, XF)) - u))
        rows.append([A.v(q_) for q_ in h] + [A.v((x, -y, z)) for x, y, z in reversed(h[:-1])])
    for i in range(len(rows) - 1):
        for k in range(2 * n): c = rows[i][k].co + rows[i + 1][k + 1].co; A.f([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]], C[lv[i + 1][2] if lv[i][2] != 'band' or lv[i + 1][2] == 'band' else 'band'], (0, 0, -1 if lv[i + 1][1] > lv[i][1] else 1) if lv[i][0] - lv[i + 1][0] < 0.004 else (c.x / 2 - xe + 0.02, c.y / 2 * 1.5, 0.02 if i < len(rows) - 3 else 0.06))
    A.f(list(rows[-1]), C['white'], (0, 0, 1))

def cutters():
    """the holes in the hull: the drains and the exhaust in the round stern, the outlets in the sides (origin, u, v, outline, half depth)"""
    out = []
    def at(x, z, sg, r, d, n=12):
        p, nn = skin(x, z, sg); u = V((0, 0, 1)).cross(nn).normalized(); out.append((p, u, nn.cross(u).normalized(), circle(r, n), d))
    for y, z in SCUP: at(stern_x(y, z), z, 1 if y > 0 else -1, 0.024, 0.05)
    at(stern_x(EXH[0], WLD + EXH[1]), WLD + EXH[1], 1 if EXH[0] > 0 else -1, EXH_R, 0.05, 18)
    for x, sg, h in OUTS: at(x, WLD + h, sg, OUT_R, 0.04)
    return out

def hull_fittings(A):
    """what sits in and on the outside: the outlets' tubes and flanges, the stem's steel strip, the clam-shell vents at the quarters"""
    def hole(x, z, sg, r, depth, mi, mf, rf, n=12):
        p, nn = skin(x, z, sg); u = V((0, 0, 1)).cross(nn).normalized(); v = nn.cross(u).normalized(); ring = [p + nn * 0.004 + u * a + v * b for a, b in circle(r, n)]
        tube(A, ring, -nn, depth, mi, C['black']); lathe(A, p - nn * 0.002, nn, [(0.0, r + rf), (0.006, r + rf), (0.009, r + rf * 0.55), (0.007, r - 0.001)], mf, n + 4, caps=False)
    if Q == 2:
        for y, z in SCUP: hole(stern_x(y, z), z, 1 if y > 0 else -1, 0.023, 0.12, C['dark'], C['steel'], 0.014)
        hole(stern_x(EXH[0], WLD + EXH[1]), WLD + EXH[1], 1 if EXH[0] > 0 else -1, EXH_R - 0.001, 0.14, C['black'], C['steel'], 0.018, 18)
        for x, sg, h in OUTS: hole(x, WLD + h, sg, OUT_R - 0.001, 0.05, C['dark'], C['steel'], 0.012, 10)
        # the stem's half-round steel strip from the forefoot to the rope, screwed on
        Z = [0.95 + (zs(7.85) - ROPE - 0.035 - 0.95) * k / 16 for k in range(17)]; sweep(A, [(stem_x(z) + 0.001, 0, z) for z in Z], 0.01, C['steel'], prof=[(-0.017, -0.004), (-0.013, 0.006), (0.0, 0.010), (0.013, 0.006), (0.017, -0.004)], up=(1, 0, 0.3))
        for sg in (1, -1):                                              # the engine room's air: two steel clam shells on each quarter, mouths aft
            for x in (0.92, 1.13):
                z = zs(x) - 0.31; p, nn = skin(x, z, sg); t = V((-nn.y, nn.x, 0)).normalized(); t = t if t.x < 0 else -t; u = nn.cross(t).normalized(); u = u if u.z > 0 else -u
                R = [[A.v(p + t * (0.052 * (2 * i / 6 - 1)) + u * (0.034 * w * math.sin(math.pi * j / 8 - math.pi / 2)) + nn * (0.002 + 0.024 * w * h * math.cos(math.pi * j / 8 - math.pi / 2))) for j in range(9)] for i, (w, h) in enumerate([(0.10, 0.0), (0.62, 0.45), (0.86, 0.75), (0.97, 0.92), (1.0, 1.0), (1.0, 1.0), (0.98, 1.0)][::1])]
                for i in range(6):
                    for j in range(8): A.f([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], C['steel'], nn * math.cos(math.pi * (j + 0.5) / 8 - math.pi / 2) + u * math.sin(math.pi * (j + 0.5) / 8 - math.pi / 2))
                A.poly([v.co - t * 0.004 for v in R[6]], C['black'], t)
    elif Q == 1: sweep(A, [(stem_x(z) + 0.006, 0, z) for z in (0.95, 1.4, 1.85, zs(7.85) - ROPE - 0.03)], 0.012, C['steel'], 4)

def sheer_line(zu, off, step):
    """points evenly round the whole boat, a closed line: from the stem's port side aft round the stern, forward to starboard and round the
    stem, zu under the sheer, off out"""
    X = sorted(set([0.0] + [XR * (k / 30) ** 2.6 for k in range(1, 31)] + [XR + (XF - 0.012 - XR) * k / 60 for k in range(1, 61)])); half = []
    for x in X: s = zs(x) - zu; n = nrm(x, s); half.append(V((x_of(x, s) + n[0] * off, y_at(x, s) + n[1] * off, s)))
    e = half[-1]; tip = V((stem_x(zs(XF) - zu) + 0.004 + off, 0, zs(XF) - zu)); line = [tip] + list(reversed(half)) + [V((p.x, -p.y, p.z)) for p in half[1:]] + [tip]; d = [0.0]
    for a, b in zip(line, line[1:]): d.append(d[-1] + (b - a).length)
    n = int(round(d[-1] / step)); n += n % 2; out = []; i = 1
    for k in range(n):
        t = d[-1] * k / n
        while d[i] < t and i < len(d) - 1: i += 1
        out.append(line[i - 1].lerp(line[i], (t - d[i - 1]) / max(1e-9, d[i] - d[i - 1])))
    return out
def rope_fender(A, r=0.027):
    """the black three-strand rope laid in the joint between hull and deck, all the way round: each strand a band sheared the way the rope
    is laid, dark where it goes down between its neighbours; a sleeve where its ends meet, on the port quarter"""
    p_ = 0.040; L_ = sheer_line(ROPE, 0.002 + r * 0.72, p_ / 2 if Q == 2 else 0.30 if Q == 1 else 0.8); n = len(L_); K_ = 6 if Q == 2 else 3; R = []
    for i in range(n):
        t = (L_[(i + 1) % n] - L_[i - 1]).normalized(); out = V((-t.y, t.x, 0)).normalized()          # (counter-clockwise seen from above it would be the right: she goes aft to port)
        if out.dot(L_[i] - V((min(6.6, max(1.2, L_[i].x)), 0, 0))) < 0: out = -out
        crown = i % 2 if Q == 2 else 1; A.kk = (1.35 if crown else 0.55) if Q == 2 else 1.0; row = []; near = min(i, n - i)
        for k in range(K_ + 1):
            a = math.radians(-105 + 210 * k / K_); sh = (k / K_ - 0.5) * 0.075 * ss(2, 8, near) if Q == 2 else 0.0; q = r * (1.05 if crown else 0.87); row.append(A.v(L_[i] + t * sh + out * (q * math.cos(a)) + V((0, 0, 1)) * (q * math.sin(a))))
        R.append((row, out))
    for i in range(n):
        (a, oa), (b, ob_) = R[i], R[(i + 1) % n]
        for k in range(K_): am = math.radians(-105 + 210 * (k + 0.5) / K_); A.f([a[k], b[k], b[k + 1], a[k + 1]], C['rubber'], (oa + ob_).normalized() * math.cos(am) + V((0, 0, 1)) * math.sin(am))
    A.kk = 1.0
    if Q == 2: i = min(range(n), key=lambda j: math.dist(L_[j], (0.42, 1.2, zs(0.4) - ROPE))); sweep(A, L_[i - 4:i + 5], r * 1.16, C['rubber'], 10)


# ---------- the decks: teak on the sole, the non-slip panels, the varnished bulkhead with its door ----------
HATCH_E = (2.32, 3.10, -0.3685, 0.3685)                         # the engine's hatch in the cockpit sole
HATCH_F = (5.36, 5.84, -0.24, 0.24)                          # the forward hatch on the trunk's top
DOOR = (0.08, 0.62, ZC + 0.30, 2.69)                         # the companionway in the bulkhead: y from, to; z from, to
_IN = {}
def inside_foot(d):
    """the liner's foot moved d inboard, as (x, y) from the stern forward"""
    if d not in _IN:
        X = [XR * (k / 60) ** 2 for k in range(61)] + [XR + (X_BH - XR) * k / 60 for k in range(1, 61)]; out = []
        for x in X: p = foot_in(x); n = nrm(x, ZC); out.append((p.x - n[0] * d, max(0.0, p.y - n[1] * d)))
        _IN[d] = out
    return _IN[d]
def y_in(d, x):
    L_ = inside_foot(d)
    if x <= L_[0][0]: return 0.0
    for a, b in zip(L_, L_[1:]):
        if a[0] <= x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / max(1e-9, b[0] - a[0])
    return L_[-1][1]
def x_in(d, y):
    for a, b in zip(inside_foot(d), inside_foot(d)[1:]):
        if a[1] <= y <= b[1] and b[1] > a[1]: return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return inside_foot(d)[0][0]
def sole(A):
    """the teak laid on the cockpit's sole: a margin plank round the liner, narrow planks fore and aft with black seams between, the engine's
    hatch flush in it with a frame of its own and two sunk rings"""
    if Q < 2: return
    z = ZC + 0.004; m0, m1 = 0.040, 0.112; a, b = inside_foot(m0), inside_foot(m1); t = C['teak']; up = (0, 0, 1)
    for i in range(0, len(a) - 2, 2):
        for sg in (1, -1): A.kk = 0.96 + 0.08 * hsh(i // 24 + sg); A.poly([(a[i][0], sg * a[i][1], z), (a[i + 2][0], sg * a[i + 2][1], z), (b[i + 2][0], sg * b[i + 2][1], z), (b[i][0], sg * b[i][1], z)], t, up)
    pit = 0.062; sm = 0.007; hx0, hx1, hy0, hy1 = HATCH_E; g = 0.009; fr = 0.055
    def strip(ya, yb, x0, x1, seed):
        n = max(1, round((x1 - x0) / 0.42)); A.kk = 0.90 + 0.18 * hsh(seed)
        for k in range(n): u, v = lerp(x0, x1, k / n), lerp(x0, x1, (k + 1) / n); A.poly([(u, ya, z), (v, ya, z), (v, yb, z), (u, yb, z)], t, up)
    top_ = max(p[1] for p in b)
    def fwd(y):
        """how far forward the margin's inner line stands outside y"""
        lo_, hi_ = 2.4, X_BH - 0.008
        if y_in(m1, hi_) - sm >= y: return hi_
        for _ in range(30): m = (lo_ + hi_) / 2; lo_, hi_ = (m, hi_) if y_in(m1, m) - sm >= y else (lo_, m)
        return lo_
    for k in range(-19, 19):
        sg = 1 if k >= 0 else -1; q_ = k if k >= 0 else -k - 1; yn, yo = q_ * pit + sm / 2, (q_ + 1) * pit - sm / 2
        if yn > top_ - sm - 0.030: continue
        if yo + sm + 0.030 > top_ - sm:                                    # the outermost plank takes up the boat's curve
            X = [x_in(m1, yn + sm) + sm]; X = [X[0]] + [lerp(x_in(m1, top_ - sm - 0.02) + sm, fwd(yn), j / 16) for j in range(17)]; A.kk = 0.90 + 0.18 * hsh(k * 1.7)
            for u, v in zip(X, X[1:]): A.poly([(u, sg * yn, z), (v, sg * yn, z), (v, sg * max(yn, y_in(m1, v) - sm), z), (u, sg * max(yn, y_in(m1, u) - sm), z)], t, up)
            continue
        hole = yo < hy1 - 0.0 + 0.004; xa, xb = x_in(m1, yn + sm) + sm, x_in(m1, yo + sm) + sm; xc, xd = fwd(yo), fwd(yn); xc = max(xc, xb + 0.05)
        A.kk = 0.90 + 0.18 * hsh(k * 1.7); A.poly([(xa, sg * yn, z), (xb, sg * yn, z), (xb, sg * yo, z)], t, up)
        if xd > xc + 0.004: A.poly([(xc, sg * yn, z), (xd, sg * yn, z), (xc, sg * yo, z)], t, up) if xd < X_BH - 0.009 else A.poly([(xc, sg * yn, z), (xd, sg * yn, z), (xd, sg * max(yn + 0.002, y_in(m1, xd) - sm), z), (xc, sg * yo, z)], t, up)
        for q, (u, v) in enumerate([(xb, xc)] if not hole else [(xb, hx0 - sm), (hx1 + sm, xc)]):
            strip(sg * yn if sg > 0 else -yo, sg * yo if sg > 0 else -yn, u, v, k * 1.7 + q * 0.31)
        if yo < hy1 - fr: strip(yn if sg > 0 else -yo, yo if sg > 0 else -yn, hx0 + fr + sm, hx1 - fr - sm, k * 2.3 + 9)
    A.kk = 1.02
    for y0, y1 in ((hy0, hy0 + fr), (hy1 - fr, hy1)): strip(y0, y1, hx0, hx1, y0 * 7)
    for x0, x1 in ((hx0, hx0 + fr), (hx1 - fr, hx1)): A.poly([(x0, hy0 + fr + 0.002, z), (x1, hy0 + fr + 0.002, z), (x1, hy1 - fr - 0.002, z), (x0, hy1 - fr - 0.002, z)], t, up)
    A.kk = 1.0
    for y in (-0.24, 0.24):                                             # the sunk rings in the hatch, the hinges at its fore edge
        lathe(A, (hx0 + 0.14, y, z + 0.0005), up, [(0, 0.036), (0.003, 0.036), (0.004, 0.026), (0.0015, 0.024)], C['steel'], 16); F.atorus(A, (hx0 + 0.14, y, z + 0.004), up, 0.021, 0.0035, lambda q: C['steel'], seg=14, rseg=4)
        obb(A, (hx1 + 0.004, y, z + 0.0035), (0.030, 0, 0), (0, 0.034, 0), (0, 0, 0.0025), C['steel'], 0.001)
    lathe(A, (1.98, 0.02, z + 0.0005), up, [(0, 0.052), (0.003, 0.052), (0.0045, 0.040)], C['steel'], 18)                            # the bilge pump's inspection cover

def pad(A, X, yo, yi_, zf, m, h=0.004, r=0.03, n=3):
    """a non-slip panel laid on a deck zf(x, y) between the lines yo(x) and yi_(x) over the stations X, its corners rounded, h thick"""
    rows = []; f = lambda x, d: (0.0 if d >= r else r * (1 - math.sqrt(max(0.0, 1 - (1 - d / r) ** 2))))
    XS = sorted(set([X[0], X[0] + r * 0.3, X[0] + r, X[-1] - r, X[-1] - r * 0.3, X[-1]] + [x for x in X if X[0] + r < x < X[-1] - r])) if Q == 2 else X
    for x in XS:
        c = f(x, min(x - X[0], X[-1] - x)) if Q == 2 else 0.0; a, b = yo(x) - c, yi_(x) + c; a = max(a, b + 0.004); rows.append([(x, lerp(a, b, k / n)) for k in range(n + 1)])
    for sg in (1, -1):
        G_ = [[A.v((x, sg * y, zf(x, y) + h)) for x, y in R] for R in rows]
        for a, b in zip(G_, G_[1:]):
            for k in range(n): A.f([a[k], b[k], b[k + 1], a[k + 1]], m, (0, 0, 1))
        if Q == 2:
            ring = [(R[0], 1) for R in rows] + [(p, 0) for p in rows[-1][1:]] + [(R[-1], -1) for R in reversed(rows[:-1])] + [(p, 0) for p in reversed(rows[0][1:-1])]; P = [q[0] for q in ring]; k = len(P); cx = sum(p[0] for p in P) / k; cy = sum(p[1] for p in P) / k
            for i in range(k):
                p, q = P[i], P[(i + 1) % k]; o = V((q[1] - p[1], -(q[0] - p[0]), 0)); o = o if o.dot(V(((p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy, 0))) > 0 else -o
                A.poly([(p[0], sg * p[1], zf(*p) + h), (q[0], sg * q[1], zf(*q) + h), (q[0], sg * q[1], zf(*q) - 0.002), (p[0], sg * p[1], zf(*p) - 0.002)], m, (o.x, sg * o.y, 0))
def non_slip(A):
    st = 0.12 if Q == 2 else 0.5; m = C['nonslip']; X = lambda a, b: [a + (b - a) * k / max(1, round((b - a) / st)) for k in range(max(1, round((b - a) / st)) + 1)]
    pad(A, X(4.02, 5.05), lambda x: hbs(x) - 0.055, lambda x: ytr(x) + 0.045, deckz, m, n=2)
    pad(A, X(5.09, 6.16), lambda x: hbs(x) - 0.055, lambda x: ytr(x) + 0.045, deckz, m, n=2 if Q < 2 else 3)
    pad(A, X(6.20, 7.36), lambda x: hbs(x) - 0.060, lambda x: max(0.055, ytr(x) + 0.05 if x < 6.52 else 0.0), deckz, m, n=4 if Q == 2 else 2)
    # on the trunk's top, either side of the middle, clear of the hatches and the handrails
    pad(A, X(2.42, 2.90), lambda x: 0.66, lambda x: 0.07, zh, m, n=6 if Q == 2 else 1); pad(A, X(3.14, 3.30), lambda x: 0.56, lambda x: 0.07, zh, m, n=5 if Q == 2 else 1)       # and on the hard top, fore and aft of the mast
    pad(A, X(4.62, 5.22), lambda x: 0.60, lambda x: 0.045, ttop, m, n=4 if Q == 2 else 1); pad(A, X(5.34, 5.86), lambda x: 0.52, lambda x: 0.32, ttop, m, n=1)

def bulkhead(A, G):
    """the trunk's after end: varnished mahogany between two uprights, the door with its arched panel, porthole and louvre, the sill, and the
    white moulding round it; the lid over the door is on the trunk's top"""
    hi = Q == 2; x0 = X_BH - 0.016; yw = 1.000; zt = 2.735; y0, y1, z0, z1 = DOOR; mh, ok = C['mahog'], C['oak']
    W = Wall((x0, yw, ZC + 0.02), (x0, -yw, ZC + 0.02), (x0, yw, zt), (x0, -yw, zt), t=0.03)        # seen from aft: port is to the left
    u = lambda y: yw - y; w = lambda z: z - ZC - 0.02; bay = [('door', u(y1), u(y0), w(z0), w(z1))]
    windows(A, G, W, [bay], mh, mh, C['rubber'], C['glass'], hi, step=0.16)
    if not hi: A.poly([(x0 + 0.02, y0, z0), (x0 + 0.02, y1, z0), (x0 + 0.02, y1, z1), (x0 + 0.02, y0, z1)], ok, (-1, 0, 0)); return
    # the door's leaf, a little in: a frame of stiles and rails round an arched raised panel, a brass-ringed porthole, a small louvre under it
    xd = x0 + 0.022; dy, dz = y1 - y0 - 0.012, z1 - z0 - 0.012; yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    A.poly([(xd + 0.012, y0, z0), (xd + 0.012, y1, z0), (xd + 0.012, y1, z1), (xd + 0.012, y0, z1)], mh, (-1, 0, 0))
    for sg in (1, -1): rbox(A, xd, xd + 0.02, yc + sg * (dy / 2 - 0.070), yc + sg * dy / 2, zc - dz / 2, zc + dz / 2, ok, 0.004)
    for a, b in ((0.0, 0.085), (0.300, 0.370), (0.905, 1.0)): rbox(A, xd + 0.001, xd + 0.02, y0 + 0.074, y1 - 0.074, zc - dz / 2 + dz * a, zc - dz / 2 + dz * b, ok, 0.004)
    louvre(A, (xd + 0.010, yc, zc - dz / 2 + dz * 0.192), (-1, 0, 0), (0, 1, 0), dy - 0.18, dz * 0.17, ok, C['black'], 6)
    pw, pz0, pz1 = (dy - 0.20) / 2, zc - dz / 2 + dz * 0.40, zc - dz / 2 + dz * 0.80; arch = [(yc - pw, pz0), (yc + pw, pz0)] + [(yc + pw * math.cos(math.pi * k / 10), pz1 + pw * 0.40 * math.sin(math.pi * k / 10)) for k in range(11)]
    F.loft(A, [[(xd + 0.011, y, z) for y, z in arch], [(xd + 0.002, yc + (y - yc) * 0.95, zc * 0 + (pz0 + pz1) / 2 + (z - (pz0 + pz1) / 2) * 0.96) for y, z in arch], [(xd + 0.002, yc + (y - yc) * 0.80, (pz0 + pz1) / 2 + (z - (pz0 + pz1) / 2) * 0.86) for y, z in arch]], lambda i: ok, cap0=False, cap1=True, out=lambda mid, cc: V((-1, 0, 0)))
    pc = V((xd + 0.001, yc, pz0 + (pz1 - pz0) * 0.72)); lathe(A, pc, (-1, 0, 0), [(0.0, 0.092), (0.010, 0.090), (0.013, 0.080), (0.008, 0.068)], C['prop'], 24, caps=False); A.poly([pc + V((-0.0065, 0.070 * math.cos(a), 0.070 * math.sin(a))) for a in [2 * math.pi * k / 20 for k in range(20)]], C['cabin'], (-1, 0, 0)); G.poly([pc + V((-0.0085, 0.069 * math.cos(a), 0.069 * math.sin(a))) for a in [2 * math.pi * k / 20 for k in range(20)]], C['glass'], (-1, 0, 0))
    # the knob and its plate, the hinges, the raised oak frame round the door, the sill, the pull rail beside it
    q = V((xd, y0 + 0.045, zc - 0.02)); obb(A, q, (0.003, 0, 0), (0, 0.020, 0), (0, 0, 0.055), C['prop'], 0.002); lathe(A, q, (-1, 0, 0), [(0, 0.010), (0.022, 0.009), (0.030, 0.019), (0.040, 0.019), (0.046, 0.010)], C['prop'], 12)
    for z in (z0 + 0.13, z1 - 0.13): lathe(A, (xd - 0.002, y1 - 0.004, z - 0.035), (0, 0, 1), [(0, 0.006), (0.004, 0.008), (0.066, 0.008), (0.070, 0.006)], C['prop'], 8)
    for a, b in (((y0 - 0.030, y0 - 0.002), (z0 - 0.02, z1 + 0.035)), ((y1 + 0.002, y1 + 0.030), (z0 - 0.02, z1 + 0.035))): rbox(A, x0 - 0.016, x0 + 0.006, a[0], a[1], b[0], b[1], ok, 0.005)
    rbox(A, x0 - 0.017, x0 + 0.006, y0 - 0.028, y1 + 0.028, z1 + 0.003, z1 + 0.036, ok, 0.005); rbox(A, x0 - 0.045, x0 + 0.030, y0 - 0.035, y1 + 0.035, z0 - 0.028, z0 - 0.002, ok, 0.006)
    # a step under the sill, a skirting, the uprights at the ends, a cover strip under the trunk's top
    rbox(A, x0 - 0.19, x0 + 0.002, y0 + 0.03, y1 - 0.03, ZC + 0.135, ZC + 0.160, C['teak'], 0.006)
    for y in (y0 + 0.07, y1 - 0.07): rbox(A, x0 - 0.165, x0 + 0.002, y - 0.012, y + 0.012, ZC + 0.004, ZC + 0.136, ok, 0.005)
    for a, b in ((y1 + 0.032, yw), (-yw, y0 - 0.032), (y0 - 0.032, y1 + 0.032)): rbox(A, x0 - 0.010, x0 + 0.002, a, b, ZC + 0.003, ZC + 0.075, ok, 0.004)
    for y in (yw - 0.020, -yw + 0.020): rbox(A, x0 - 0.012, x0 + 0.004, y - 0.020, y + 0.020, ZC + 0.01, zt, ok, 0.005)
    rbox(A, x0 - 0.012, x0 + 0.004, -yw + 0.04, yw - 0.04, zt - 0.030, zt, ok, 0.005)
    # the dark cabin behind every joint, and the cornice where the coach roof meets the bulkhead
    A.poly([(X_BH + 0.045, y, z) for y, z in ((-1.03, ZC), (1.03, ZC), (1.03, 2.762), (-1.03, 2.762))], C['cabin'], (-1, 0, 0))
    rbox(A, x0 - 0.020, X_BH + 0.006, -1.004, 1.004, zt - 0.002, zt + 0.040, ok, 0.006)
    # to port of the door: the fire extinguisher in its bracket, a round air grille, the shore lead's socket (nothing of it is for sale)
    e = V((x0 - 0.062, 0.86, ZC + 0.30)); red = C['red']; lathe(A, e, (0, 0, 1), [(0, 0.040), (0.012, 0.046), (0.235, 0.046), (0.262, 0.032), (0.270, 0.014), (0.292, 0.014)], red, 16)
    lathe(A, e + V((0, 0, 0.29)), (0, 0, 1), [(0, 0.016), (0.020, 0.016)], C['dark'], 10); obb(A, e + V((-0.012, 0, 0.318)), (0.032, 0, 0.006), (0, 0.007, 0), (0, 0, 0.005), C['dark'], 0.002); sweep(A, bend([e + V((-0.01, 0.012, 0.30)), e + V((-0.035, 0.050, 0.25)), e + V((-0.030, 0.052, 0.10))], 0.04, 3), 0.007, C['black'], 6)
    for z in (0.07, 0.19): lathe(A, e + V((0, 0, z)), (0, 0, 1), [(0, 0.0475), (0.018, 0.0475)], C['steel'], 16, caps=False)
    g = V((x0, 0.80, ZC + 0.86)); lathe(A, g, (-1, 0, 0), [(0, 0.062), (0.007, 0.060), (0.010, 0.050), (0.004, 0.046)], C['frame'], 20, caps=False); A.poly([g + V((-0.003, 0.047 * math.cos(2 * math.pi * k / 16), 0.047 * math.sin(2 * math.pi * k / 16))) for k in range(16)], C['black'], (-1, 0, 0))
    for k in range(-2, 3): h_ = math.sqrt(0.046 ** 2 - (k * 0.017) ** 2); obox(A, g + V((-0.007, k * 0.017, 0)), (0.002, 0, 0), (0, 0.003, 0), (0, 0, h_), C['frame'])

def liner(x, t, sg=1, o=0.0):
    """a point on the cockpit's side at station x, t of the way up from the sole to the gunwale, o out from it, and the way out (inboard)"""
    f, e = foot_in(x), pt_in(x, gw(x), zs(x) - 0.042); n = nrm(x, ZC); up = (e - f).normalized(); nn = V((-n[0], -n[1], 0)); nn = (nn - up * nn.dot(up)).normalized(); p = f.lerp(e, t) + nn * o
    return V((p.x, sg * p.y, p.z)), V((nn.x, sg * nn.y, nn.z))
def cockpit_sides(A):
    """on the liner: the round grilles for the engine room's air, the drains' gratings aft, the manual bilge pump's plate with its handle in
    clips, and the shallow recess line under the gunwale the photographs show"""
    if Q < 2: return
    for sg in (1, -1):
        for x in (0.62, 3.30):
            p, n = liner(x, 0.52, sg); s, u, _ = F.frame_of(n) if hasattr(F, 'frame_of') else frame_of(n)
            lathe(A, p - n * 0.001, n, [(0, 0.066), (0.007, 0.064), (0.010, 0.053), (0.004, 0.049)], C['frame'], 20, caps=False); A.poly([p + n * 0.003 + s * (0.050 * math.cos(2 * math.pi * k / 16)) + u * (0.050 * math.sin(2 * math.pi * k / 16)) for k in range(16)], C['black'], n)
            for k in range(-2, 3): h_ = math.sqrt(0.049 ** 2 - (k * 0.018) ** 2); obox(A, p + n * 0.007 + s * (k * 0.018), n * 0.002, s * 0.003, u * h_, C['frame'])
        y = SCUP[0][0]; x = stern_x(y, ZC + 0.05); p, n = liner(x + 0.02, 0.10, sg); t = V((0, 0, 1)).cross(n).normalized(); u = n.cross(t); obb(A, p + n * 0.002, t * 0.058, u * 0.034, n * 0.003, C['steel'], 0.002)
        for k in range(-3, 4): obox(A, p + n * 0.0056 + t * (k * 0.014), t * 0.0035, u * 0.024, n * 0.0004, C['black'])
    p, n = liner(2.36, 0.62, -1); t = V((0, 0, 1)).cross(n).normalized(); u = n.cross(t); obb(A, p + n * 0.004, t * 0.075, u * 0.058, n * 0.006, C['white'], 0.004); lathe(A, p + n * 0.010, n, [(0, 0.036), (0.006, 0.034), (0.012, 0.016)], C['dark'], 14)


# ---------- the cabin trunk: walls between rounded corners, the windows in their rubber, the moulding, the coach roof and what is on it ----------
CR = (0.10, 0.09, 0.09)                                       # the corners' radii: side to slant, slant to front, the middle of the front
SW = [(4.26, 4.72, 'aft'), (4.80, 5.17, 'fwd')]               # the side windows (x from, to; which edge leans)
def trunk_lines():
    """the port half's walls as (foot aft, foot forward, head aft, head forward), cut short at the corners, and the corners between them"""
    fz = lambda x, y: deckz(x, y) - 0.025; Fo = [V((x, y, fz(x, y))) for x, y in TR]; He = [V(p) for p in TH]
    Fo.append(V((Fo[2].x, -Fo[2].y, Fo[2].z))); He.append(V((He[2].x, -He[2].y, He[2].z))); W = []; K = []; tr = {}
    for P, key in ((Fo, 0), (He, 1)):
        for i, r in ((1, CR[0]), (2, CR[1]), (3, CR[2])):
            a, b = (P[i] - P[i - 1]).to_2d().normalized(), (P[i + 1] - P[i]).to_2d().normalized(); th = a.angle(b); t = r * (0.8 if key else 1.0) * math.tan(th / 2) * 2.2; q0 = P[i] + (P[i - 1] - P[i]).normalized() * t; q1 = P[i] + (P[i + 1] - P[i]).normalized() * t; tr[key, i] = (q0, P[i], q1)
    for i in range(3): W.append((Fo[0] if i == 0 else tr[0, i][2], tr[0, i + 1][0], He[0] if i == 0 else tr[1, i][2], tr[1, i + 1][0]))
    for i in (1, 2, 3): K.append((tr[0, i], tr[1, i]))
    return W, K
def trunk(A, G):
    hi = Q == 2; W, K = trunk_lines(); w = C['white']; n = {2:6, 1:2, 0:1}[Q]; st = 0.22 if hi else 9.0
    X = lambda wl, x: (wl.a0.x - x) / (wl.a0.x - wl.b0.x) * wl.w if wl.a0.x != wl.b0.x else 0.0
    for i, (fa, ff, ha, hf) in enumerate(W):
        for sg in (1, -1):
            m = lambda p: V((p.x, sg * p.y, p.z)); wl = Wall(m(ff), m(fa), m(hf), m(ha), t=0.05) if sg > 0 else Wall(m(fa), m(ff), m(ha), m(hf), t=0.05); h = wl.h; b = []
            zb = 0.025 + 0.135; zt = h - 0.055                         # the panes stand 13 cm over the deck and end under the moulding
            if i == 0:
                for x0, x1, lean in SW:
                    u0, u1 = sorted(((ff.x - x) if sg > 0 else (x - fa.x)) / (ff.x - fa.x) * wl.w for x in (x0, x1)); l = 0.085
                    # (port: u runs aft; starboard: u runs forward)
                    L0 = L1 = 0.0
                    if lean == 'aft': (L0, L1) = (0.0, -l) if sg > 0 else (l, 0.0)
                    else: (L0, L1) = (l, 0.0) if sg > 0 else (0.0, -l)
                    b.append(('win', u0, u1, zb, zt, 0.045, L0, L1))
            else: b.append(('win', 0.085, wl.w - 0.085, zb - 0.02, zt, 0.045))
            if Q: windows(A, G, wl, [b], w, C['cabin'], C['frame'], C['glass'], hi, step=st)
            if hi:                                                                     # what is seen behind the glass: the dark cabin with a curtain drawn half
                for q in b:
                    P = lambda u, z, d: wl.P(0, u, z, d); e_ = 0.045 + max(abs(q[6]), abs(q[7])) / 2 if len(q) > 7 else 0.045        # (past the raked edges: at a slant the daylight showed in the window's lower corners)
                    A.poly([P(u, z, 0.060) for u, z in ((q[1] - e_, q[3] - 0.045), (q[2] + e_, q[3] - 0.045), (q[2] + e_, q[4] + 0.045), (q[1] - e_, q[4] + 0.045))], C['cabin'], wl.nn)
                    if i < 2:
                        a, e = (q[1] - 0.01, lerp(q[1], q[2], 0.30)) if (sg > 0) == (i == 0 and q[1] < 0.3) else (lerp(q[1], q[2], 0.72), q[2] + 0.01); k = 7
                        r = [[A.v(P(lerp(a, e, j / k), z, 0.038 + 0.010 * (j % 2))) for z in (q[3] - 0.01, q[4] + 0.01)] for j in range(k + 1)]
                        for a_, b_ in zip(r, r[1:]): A.f([a_[0], b_[0], b_[1], a_[1]], C['curtain'], wl.nn)
            elif Q == 0: A.poly([m(fa), m(ff), m(hf), m(ha)], w, wl.nn); 
            if Q == 0:
                for q in b: A.poly([wl.P(0, u, z, -0.004) for u, z in ((q[1], q[3]), (q[2], q[3]), (q[2], q[4]), (q[1], q[4]))], C['cabin'], wl.nn)
    for i, (f, h) in enumerate(K):                                     # the corners, rounded; the front's middle is one for both sides
        T = [t / n for t in range(n + 1)]
        for sg in ((1, -1) if i < 2 else (1,)):
            R = [[A.v(V((q.x, sg * q.y, q.z))) for q in (bez(f, t).lerp(bez(h, t), v) for v in ((0, 0.5, 1) if hi else (0, 1)))] for t in T]
            for a, b in zip(R, R[1:]):
                for j in range(len(a) - 1): p = (a[j].co + b[j + 1].co) / 2; A.f([a[j], b[j], b[j + 1], a[j + 1]], w, (p.x - 5.0 if i else 0.3, p.y * 2, 0.1))
    # the head's line right round (port aft, forward, starboard aft), and the moulding over it: a dark piping in its groove, the moulding
    # sloping in, a rolled edge, the crowned coach roof
    half = [W[0][2]] + [lerp_v(W[0][2], W[0][3], k / 4) for k in range(1, 4)] if hi else [W[0][2]]
    for i in range(3): half += ([W[i][2], W[i][3]] if i else [W[0][3]]) + [bez(K[i][1], t / n) for t in range(1, n if i < 2 else (n // 2 + 1))]
    P = []
    for p in half:
        if not P or (p - P[-1]).length > 1e-4: P.append(p)
    if abs(P[-1].y) > 1e-3: P.append(V((bez(K[2][1], 0.5).x, 0, bez(K[2][1], 0.5).z)))
    N = len(P); O = []
    for i in range(N):
        a, b = P[max(0, i - 1)], P[min(N - 1, i + 1)]; d = (b - a).to_2d().normalized(); O.append(V((-d.y * -1 * -1, d.x * 1, 0)))
    O = [o if o.dot(V((p.x - 4.6, p.y * 3, 0))) > 0 else -o for o, p in zip(O, P)]; O[0] = V((0, 1, 0)); O[-1] = V((1, 0, 0))
    prof = [(0.0, 0.0), (0.012, 0.004), (0.014, 0.014), (0.002, 0.024), (-0.030, 0.052), (-0.052, 0.066), (-0.080, 0.0735)] if hi else [(0.0, 0.0), (0.008, 0.015), (-0.055, 0.068)]
    # (out, up): over the walls' head a lip, then the slant
    ring = lambda o, u: [(p.x + d.x * o, max(0.0, p.y + d.y * o), p.z + u) for p, d in zip(P, O)]
    rows = [ring(o, u) for o, u in prof]
    for sg in (1, -1):
        V_ = [[A.v((x, sg * y, z)) for x, y, z in r] for r in rows]
        for j in range(len(rows) - 1):
            dz = prof[j + 1][1] - prof[j][1]; do = prof[j + 1][0] - prof[j][0]
            for i in range(N - 1): o = (O[i] + O[i + 1]) / 2; A.f([V_[j][i], V_[j][i + 1], V_[j + 1][i + 1], V_[j + 1][i]], w, (o.x * dz, sg * o.y * dz, -do + 1e-4))
        # the roof: strips from the moulding's inner edge in to the middle
        last = rows[-1]; NR = 6 if hi else 2; g = [[(x, lerp(y, 0.0, k / NR)) for k in range(NR + 1)] for x, y, _ in last]
        q = [[A.v((x, sg * y, max(ttop(x, y), 0) if k else last[i][2])) for k, (x, y) in enumerate(r)] for i, r in enumerate(g)]
        for a, b in zip(q, q[1:]):
            for k in range(NR): A.f([a[k], b[k], b[k + 1], a[k + 1]], w, (0, 0, 1))
        # its after end over the bulkhead, from the walls' heads to the crown
        e = [V_[j][0].co for j in range(len(rows))] + [v.co for v in q[0][1:]]; c = V((X_BH, 0, TH[0][2] - 0.02)); A.poly([c] + [V((X_BH, 0, TH[0][2] - 0.02)) + V((0, sg * (TH[0][1]), 0))] + e, w, (-1, 0, 0))
        A.poly([(X_BH, sg * TR[0][1], zs(X_BH) - 0.02), (X_BH, sg * 0.985, zs(X_BH) - 0.02), (X_BH, sg * 0.985, TH[0][2] - 0.018), (X_BH, sg * TH[0][1], TH[0][2])], w, (-1, 0, 0))
    if hi:
        L_ = [p + o * 0.0145 + V((0, 0, 0.009)) for p, o in zip(P, O)]; sweep(A, [V((p.x, p.y, p.z)) for p in L_] + [V((p.x, -p.y, p.z)) for p in reversed(L_[:-1])], 0.0052, C['rubber'], 5)
        # the joint to the deck: a small white quarter-round along the foot
        ft = []
        for i in range(3): ft += [W[i][0], W[i][1]] + [bez(K[i][0], t / 4) for t in range(1, 4 if i < 2 else 3)]
        ft = [V((p.x, p.y, deckz(p.x, p.y) + 0.004)) for p in ft]; sweep(A, ft + [V((p.x, -p.y, p.z)) for p in reversed(ft[:-1])], 0.013, w, 6)
def lerp_v(a, b, t): return a.lerp(b, t)

LID_X = 3.925                # the companionway lid's fore edge: abaft the windscreen's foot, clear of its rake
def on_trunk(A, G):
    """on the coach roof: the short hinged lid over the companionway, all of it inside the windscreen (Jonas 28.12.2026: a sliding hatch there
    went through the glass; on the photographs she has this lid), the forward hatch in its aluminium frame, the
    handrails, two mushroom vents; on the sides the plates that carry the sidelights and the builder's empty name panels"""
    hi = Q == 2; s = C['steel']; yh0, yh1 = DOOR[0] - 0.03, DOOR[1] + 0.03; xh0, xh1 = X_BH - 0.055, LID_X; yc = (yh0 + yh1) / 2; z = lambda x, y=0.0: ttop(x, y); zl = max(z(3.8, yh0), z(3.8, yh1)) + 0.022
    if hi:
        for y in (yh0 - 0.016, yh1 + 0.016): rbox(A, X_BH + 0.004, xh1 + 0.020, y - 0.013, y + 0.013, z(3.8, y) - 0.014, zl + 0.012, C['white'], 0.006)              # the moulded sides it shuts down between
        rbox(A, xh1 + 0.006, xh1 + 0.030, yh0 - 0.004, yh1 + 0.004, z(3.9, yc) - 0.030, zl + 0.018, C['white'], 0.006)                                              # and the ledge it is hinged to
        w = 0.055; e = 0.004                                                                  # the lid: a frame round two panels, a brass strip on its after edge
        for a, b, c, d in ((xh0, xh0 + w, yh0 + e, yh1 - e), (xh1 - w, xh1, yh0 + e, yh1 - e), (xh0 + w, xh1 - w, yh0 + e, yh0 + w), (xh0 + w, xh1 - w, yh1 - w, yh1 - e), (xh0 + w, xh1 - w, yc - w / 2, yc + w / 2)): rbox(A, a, b, c, d, zl, zl + 0.022, C['oak'], 0.004)
        for a, b in ((yh0 + w, yc - w / 2), (yc + w / 2, yh1 - w)): rbox(A, xh0 + w - 0.004, xh1 - w + 0.004, a - 0.004, b + 0.004, zl + 0.002, zl + 0.014, C['teak'], 0.002)
        rbox(A, xh0 - 0.004, xh0 + 0.020, yh0 + 0.02, yh1 - 0.02, zl + 0.018, zl + 0.0245, C['prop'], 0.002)
        for y in (yh0 + 0.12, yh1 - 0.12):                                                    # two chromed hinges
            obb(A, (xh1 + 0.004, y, zl + 0.0225), (0.030, 0, 0), (0, 0.022, 0), (0, 0, 0.002), C['chrome'], 0.001); lathe(A, (xh1 + 0.004, y - 0.024, zl + 0.026), (0, 1, 0), [(0, 0.006), (0.048, 0.006)], C['chrome'], 8)
    else: rbox(A, xh0, xh1, yh0, yh1, z(3.8, yc) - 0.01, zl + 0.022, C['oak'], 0.010)
    # the forward hatch: a cast frame proud of the roof, the smoked lid, its hinges and two dogs
    x0, x1, y0, y1 = HATCH_F; zf = z((x0 + x1) / 2) + 0.026
    if Q:
        o = rr((x0 + x1) / 2, 0, x1 - x0 + 0.06, y1 - y0 + 0.06, 0.07, 4 if hi else 1); i_ = rr((x0 + x1) / 2, 0, x1 - x0 - 0.01, y1 - y0 - 0.01, 0.045, 4 if hi else 1)
        F.loft(A, [[(x, y, z(x, y) - 0.004) for x, y in o], [(x, y, zf) for x, y in o], [(x, y, zf + 0.004) for x, y in i_]], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.3)))
        A.poly([(x, y, zf - 0.004) for x, y in i_], C['cabin'], (0, 0, 1)); G.poly([(x, y, zf + 0.005) for x, y in i_], C['glass'], (0, 0, 1))
    if hi:
        for y in (-0.13, 0.13): obb(A, (x1 + 0.022, y, zf + 0.008), (0.020, 0, 0), (0, 0.022, 0), (0, 0, 0.007), C['alu'], 0.003); lathe(A, (x0 - 0.012, y, zf - 0.001), (0, 0, 1), [(0, 0.013), (0.010, 0.012), (0.013, 0.006)], C['frame'], 10)
        # the handrails: bent steel tube on its feet, either side
        for sg in (1, -1):
            pts = [(x, sg * lerp(0.80, 0.60, (x - 4.25) / 1.55)) for x in (4.25, 4.64, 5.03, 5.42, 5.80)]; ft = [V((x, y, z(x, y) - 0.002)) for x, y in pts]; tp = [p + V((0, 0, 0.075)) for p in ft]
            sweep(A, bend([ft[0]] + [tp[0] + V((0.03, 0, 0))] + tp[1:-1] + [tp[-1] - V((0.03, 0, 0))] + [ft[-1]], 0.06, 4), 0.0125, s, 8)
            for a, b in zip(ft[1:-1], tp[1:-1]): sweep(A, [a, b], 0.010, s, 8)
            for a in ft: foot(A, a + V((0, 0, 0.002)), 0.024, s)
        for x, y in ((6.02, 0.0),): F.mushroom_vent(A, (x, y, z(x, y) - 0.003), s, r=0.036, h=0.055)
    elif Q == 1:
        for sg in (1, -1): sweep(A, [V((x, sg * y, z(x, y) + dz)) for x, y, dz in ((4.25, 0.80, 0), (4.30, 0.79, 0.075), (5.75, 0.61, 0.075), (5.80, 0.60, 0))], 0.013, s, 4)

LAMP_X = 4.06                                                # the sidelights on plates on the trunk's sides, abaft the windows
def lamp_z(): return 2.655
def trunk_y(x, z):
    """the trunk's side at x and height z"""
    f = V((TR[0][0], TR[0][1])).lerp(V((TR[1][0], TR[1][1])), (x - TR[0][0]) / (TR[1][0] - TR[0][0])); h = V((TH[0][0], TH[0][1])).lerp(V((TH[1][0], TH[1][1])), (x - TH[0][0]) / (TH[1][0] - TH[0][0])); t = (z - zs(x)) / (zhead(x) - zs(x)); return f.y + (h.y - f.y) * t
def lanterns(A):
    """the sidelights on black screens set on a raised moulded plate on each side of the trunk, seen from right ahead to 22.5 degrees abaft the beam"""
    z = lamp_z()
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])):
        n = V((0.045, sg * 0.995, 0.08)).normalized(); P = lambda x, zz, o: V((x, sg * (trunk_y(x, zz) + o), zz))
        if Q == 2:                                            # the raised panel the lantern stands on
            x0, x1, za, zb = 3.83, 4.19, 2.375, 2.725; r = rrect((x0 + x1) / 2, (za + zb) / 2, x1 - x0, zb - za, 0.045, 4); F.loft(A, [[P(x, q, -0.002) for x, q in r], [P(x, q, 0.012) for x, q in r], [P(x0 + (x - x0) * 0.95 + (x1 - x0) * 0.025, za + (q - za) * 0.95 + (zb - za) * 0.025, 0.016) for x, q in r]], lambda i: C['white'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, (mid.y - cc.y) + sg * 0.4, mid.z - cc.z)))
        y = sg * (trunk_y(LAMP_X, z) + 0.052)
        F.side_lantern(A, (LAMP_X + 0.01, y, z), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'], R=0.03, H=0.05) if Q else obox(A, (LAMP_X, y, z), (0.03, 0, 0), (0, 0.02, 0), (0, 0, 0.03), m)


# ---------- the helm's shelter: the moulded coamings, the aluminium windscreen on the trunk, the hard top on it and on two posts ----------
WSX = 4.08                   # the windscreen's foot on the coach roof amidships
HT0, HTF, HTZ = 2.20, 3.66, 3.56                             # the hard top: its after edge, its fore edge, its underside
HTW = 1.11                   # its half width: over the whole cockpit, so its posts stand nearly upright and clear of whoever stands by the coaming (the deck map, 29.12.2026)
HTP = HTW - 0.085            # the after posts' heads
SCR_F = [(WSX, 0.0), (4.03, 0.60), (3.800, 0.985), (3.26, 1.150)]       # the screen's posts, foot and head in plan: the middle, the corners, the wings' ends
SCR_H = [(3.568, 0.0), (3.528, 0.58), (3.40, 0.985), (3.02, 1.050)]
COAM = [(X_BH, 1.045, 1.088), (3.50, 1.098, 1.135), (3.26, 1.150, 1.183), (3.05, 1.187, 1.213), (2.90, 1.212, 1.230), (2.68, 1.238, 1.240)]   # the coaming: x, its top's and its foot's y
def coam_z(x): return zs(x) + 0.012 + (2.800 - zs(x) - 0.012) * ss(2.70, 3.34, x)
def coam_y(x, top):
    L_ = sorted(COAM)
    for a, b in zip(L_, L_[1:]):
        if x <= b[0]: t = max(0.0, (x - a[0]) / (b[0] - a[0])); i = 1 if top else 2; return a[i] + (b[i] - a[i]) * t
    return L_[-1][1 if top else 2]
def scr_foot(i):
    x, y = SCR_F[i]; return V((x, y, ttop(x, y) - 0.004 if x > X_BH else coam_z(x) - 0.002))
def scr_head(i): x, y = SCR_H[i]; return V((x, y, HTZ + 0.012))
def coamings(A):
    """the S-curved wings from the trunk's after corners down to the gunwales: moulded, with a rounded top"""
    n = {2:22, 1:8, 0:4}[Q]; X = [lerp(X_BH + 0.02, 2.66, (k / n)) for k in range(n + 1)]; r = 0.017
    for sg in (1, -1):
        R = []
        for x in X:
            yt, yf, zt = coam_y(min(x, X_BH), True), coam_y(min(x, X_BH), False), coam_z(x); zf = zs(x) - 0.006; e = lambda z: lerp(yf, yt, (z - zf) / max(0.02, zt - zf)); m = (zf + zt) / 2
            H_ = [lerp(zf, zt - r, k / 6) for k in range(7)]; o = [(e(h) + r, h) for h in H_] + [(e(zt) + r * 0.6, zt - r * 0.3), (e(zt), zt), (e(zt) - r * 0.6, zt - r * 0.3)] + [(e(h) - r, h) for h in reversed(H_)] if Q == 2 else [(e(zf) + r, zf), (e(zt) + r, zt), (e(zt) - r, zt), (e(zf) - r, zf)]
            R.append([A.v((x, sg * y, z)) for y, z in o])
        for a, b in zip(R, R[1:]):
            for j in range(len(a) - 1): p = V((0, 0, 0)); d = (a[j + 1].co - a[j].co); A.f([a[j], b[j], b[j + 1], a[j + 1]], C['white'], (0, d.z * sg if True else 0, -d.y * sg * sg if False else abs(d.y) * 0.5 + 1e-4) if j < (len(a) - 1) / 2 else (0, d.z * sg, abs(d.y) * 0.5 + 1e-4))
        A.f(list(R[-1]), C['white'], (-1, 0, 0))

def framed(A, G, q, m, w=0.030, t=0.030, rub=0.009):
    """a pane between four corners (foot left, foot right, head right, head left, seen from outside): the mitred metal frame round it, the
    rubber inside that, the glass"""
    q = [V(p) for p in q]; n = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); k = 4
    def ins(d):
        out = []
        for i in range(k):
            a, b, c = q[i - 1], q[i], q[(i + 1) % k]; u, v = (a - b).normalized(), (c - b).normalized(); s = max(0.3, (1 - u.dot(v) ** 2) ** 0.5); out.append(b + (u + v) * (d / s))
        return out
    g = ins(w + rub); G.poly(g, C['glass'], n)
    if Q < 2: a, b = ins(0.0), ins(w); [A.poly([a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]], m, s * n) for i in range(k) for s in (1, -1)]; return
    a, b = ins(0.0), ins(w); f = n * (t / 2); c = (q[0] + q[2]) / 2
    for i in range(k):
        j = (i + 1) % k; mid = (b[i] + b[j]) / 2
        for s in (1, -1): A.poly([a[i] + f * s, a[j] + f * s, b[j] + f * s, b[i] + f * s], m, n * s); A.poly([b[i] + f * (0.55 * s), b[j] + f * (0.55 * s), g[j] + f * (0.12 * s), g[i] + f * (0.12 * s)], C['rubber'], n * s); A.poly([b[i] + f * s, b[j] + f * s, b[j] + f * (0.5 * s), b[i] + f * (0.5 * s)], m, c - mid)
        A.poly([a[i] + f, a[j] + f, a[j] - f, a[i] - f], m, (a[i] + a[j]) / 2 - c)

def screen(A, G):
    """the windscreen: two raked panes with the post between them, a pane on each corner, a wing on each coaming, posts in the bends, a
    grab rail across inside, two wipers"""
    al = C['alu']; f = [scr_foot(i) for i in range(4)]; h = [scr_head(i) for i in range(4)]; S_ = lambda p, sg: V((p.x, sg * p.y, p.z)); hi = Q == 2
    for sg in (1, -1):
        for i in range(3):
            a, b, c, d = S_(f[i], sg), S_(f[i + 1], sg), S_(h[i + 1], sg), S_(h[i], sg); q = [a, b, c, d] if sg > 0 else [b, a, d, c]; lift = V((0, 0, 0.012)); framed(A, G, [q[0] + lift, q[1] + lift, q[2] - lift, q[3] - lift], al, w=0.018 if hi else 0.022, rub=0.007)
        for i in ((1, 2, 3) if Q else ()): sweep(A, [S_(f[i], sg) - V((0, 0, 0.012)), S_(h[i], sg)], 0.014, al, 10 if hi else 4)
        if hi:                                                 # the rubber under the foot, on the coach roof and the coaming
            P = [S_(p, sg) for p in f]; pts = [P[0].lerp(P[1], k / 4) for k in range(4)] + [P[1].lerp(P[2], k / 4) for k in range(4)] + [P[2].lerp(P[3], k / 5) for k in range(6)]
            pts = [V((p.x, p.y, (ttop(p.x, p.y) if p.x > X_BH - 0.02 else coam_z(p.x)) + 0.004)) for p in pts]; sweep(A, pts, 0.011, C['rubber'], 8)
    if Q: sweep(A, [f[0] - V((0, 0, 0.012)), h[0]], 0.014, al, 10 if hi else 4)
    if not hi: return
    for sg in (1, -1):                                         # the wipers: the motor's cap at the head, the arm, the blade parked near the middle post
        a, b, c, d = S_(f[0], sg), S_(f[1], sg), S_(h[1], sg), S_(h[0], sg); n = ((b - a).cross(d - a)).normalized(); n = n if n.x > 0 else -n; P = lambda u, v, o: a.lerp(b, u).lerp(d.lerp(c, u), v) + n * o
        m = P(0.50, 0.945, 0.014); lathe(A, m, n, [(0, 0.024), (0.016, 0.022), (0.026, 0.012)], C['frame'], 12); e = P(0.24, 0.50, 0.030); sweep(A, [m + n * 0.020, e], 0.0055, C['frame'], 6); p, q = P(0.235, 0.80, 0.022), P(0.245, 0.20, 0.022); obb(A, (p + q) / 2, (p - q) / 2, (b - a).normalized() * 0.004, n * 0.008, C['rubber'], 0.002)
    sweep(A, bend([(3.50, -0.50, HTZ), (3.50, -0.50, 3.44), (3.50, 0.50, 3.44), (3.50, 0.50, HTZ)], 0.05, 4), 0.012, C['steel'], 8)

HWP = HTW - 0.075
def zh(x, y): return HTZ + 0.105 + 0.032 * (1 - min(1.0, (y / HWP) ** 2))         # the hard top's crown
def hardtop(A):
    """the moulded hard top: its soffit, rolled edge and crowned top; the two posts to the gunwales aft, the grab rails under it, the rolled
    canvas along its after edge, the work light"""
    x0, x1 = HT0 + 0.075, HTF - 0.075; mould_roof(A, [(x0, -HWP), (x1, -HWP), (x1, HWP), (x0, HWP)], HTZ, 0.105, 0.032, C['white'], C['white'], C['inner'], over=0.075, r=[0.14, 0.20, 0.20, 0.14], fine=Q == 2, div=0.16 if Q == 2 else 0.0)
    s = C['steel']; xa = HT0 + 0.12
    for sg in (1, -1):
        y = gunwale_y(xa); sweep(A, bend([(xa, sg * y, zg(xa) - 0.002), (xa, sg * (y - 0.005), zg(xa) + 0.55), (xa + 0.02, sg * HTP, HTZ + 0.005)], 0.25, 5) if Q == 2 else [(xa, sg * y, zg(xa)), (xa + 0.02, sg * HTP, HTZ)], 0.020, s, 10 if Q == 2 else 4)
        if Q == 2:
            foot(A, (xa, sg * y, zg(xa)), 0.036, s); lathe(A, (xa + 0.02, sg * HTP, HTZ - 0.002), (0, 0, -1), [(0, 0.034), (0.008, 0.034), (0.012, 0.02)], s, 14)
            yy = HTW - 0.17; sweep(A, bend([(HT0 + 0.34, sg * yy, HTZ), (HT0 + 0.34, sg * yy, HTZ - 0.065), (HT0 + 0.98, sg * yy, HTZ - 0.065), (HT0 + 0.98, sg * yy, HTZ)], 0.04, 4), 0.011, s, 8)
    if Q == 2:
        A.kk = 1.0; X_ = HT0 - 0.028; n = 64; R = []                        # the cockpit cover rolled up along the after edge, tied with straps
        for i in range(n + 1):
            y = lerp(-0.88, 0.88, i / n); tie = min(abs(i - j) for j in range(8, n, 16)); r = 0.041 * (0.95 - (0.20, 0.08, 0.02)[min(tie, 2)] + 0.03 * math.sin(i * 0.9)) * ((0.62, 0.92)[min(i, n - i)] if min(i, n - i) < 2 else 1.0)
            R.append([V((X_ + q * math.cos(a) * 0.95, y, HTZ + 0.020 + q * math.sin(a) - 0.003 * math.sin(i * 0.4))) for a in [2 * math.pi * k / 18 for k in range(18)] for q in [r * (1 + 0.045 * math.sin(3 * a + y * 9.0) + 0.030 * math.sin(7 * a - y * 14.0))]])      # (the folds run slantwise along it)
        F.loft(A, R, lambda i: C['canvas'], cap0=True, cap1=True)
        for i in range(8, n, 16): y = lerp(-0.88, 0.88, i / n); F.atorus(A, (X_, y, HTZ + 0.02), (0, 1, 0), 0.034, 0.0045, lambda q: C['black'], seg=20, rseg=5)
        for y in (-0.42, 0.42): c = V((HT0 + 0.14, y, HTZ - 0.045)); sweep(A, [c + V((0, 0, 0.046)), c], 0.010, s, 6); obb(A, c, (0.030, 0, -0.016), (0, 0.055, 0), (0.016, 0, 0.030), C['dark'], 0.006); A.poly([c + V((-0.0315, 0, 0.0165)) + V((0.016 * v, 0.045 * u, 0.030 * v)) for u, v in ((-1, -0.75), (1, -0.75), (1, 0.75), (-1, 0.75))], C['lens'], (-1, 0, -0.5))

MASTX = 3.02
def white_z(): return zh(MASTX, 0) + 1.10
def mast(A):
    """on the hard top: the folding mast in its foot, the cross-tree, the all-round white, the VHF whip, the GPS mushroom, the horn"""
    hi = Q == 2; w = C['white']; s = C['steel']; zb = zh(MASTX, 0); sg_ = 10 if hi else 4
    if hi:
        rbox(A, MASTX - 0.075, MASTX + 0.075, -0.055, 0.055, zb - 0.008, zb + 0.010, C['alu'], 0.004)
        for y in (-0.040, 0.040): F.prism_side(A, [(MASTX - 0.05, zb + 0.008), (MASTX + 0.05, zb + 0.008), (MASTX + 0.035, zb + 0.125), (MASTX - 0.035, zb + 0.125)], y - 0.003, y + 0.003, C['alu'])
        for z in (0.045, 0.100): lathe(A, (MASTX, -0.050, zb + z), (0, 1, 0), [(0, 0.008), (0.1, 0.008)], s, 8)
    sweep(A, [(MASTX, 0, zb + 0.012), (MASTX, 0, white_z() - 0.07)], 0.026, w, sg_)
    if hi: rbox(A, MASTX - 0.016, MASTX + 0.016, -0.24, 0.24, zb + 0.70, zb + 0.724, w, 0.006)
    elif Q: abox(A, MASTX - 0.016, MASTX + 0.016, -0.24, 0.24, zb + 0.70, zb + 0.724, w)
    if Q: F.allround_lantern(A, (MASTX, 0, white_z()), C['lampW'], C['frame'])
    if not hi: return
    for y in (-0.20, 0.20): sweep(A, [(MASTX, y, zb + 0.70), (MASTX, y * 0.92, zh(MASTX, y) - 0.004)], 0.0025, s, 4)         # its stays
    F.whip(A, (HT0 + 0.25, HTW - 0.22, zh(HT0 + 0.25, HTW - 0.22) - 0.02), 1.45, w, r0=0.012, r1=0.005, m_foot=s, seg=12); F.gps(A, (HTF - 0.27, -0.62, zh(HTF - 0.27, 0.62) - 0.002), w, r=0.055, h=0.08, m_post=s)
    x, y = HTF - 0.27, 0.32; z = zh(x, y); lathe(A, (x, y, z + 0.045), (1, 0, 0.10), [(0, 0.012), (0.03, 0.020), (0.10, 0.026), (0.15, 0.040), (0.158, 0.052), (0.150, 0.046)], C['chrome'], 16, caps=False); obb(A, (x + 0.03, y, z + 0.018), (0.030, 0, 0), (0, 0.020, 0), (0, 0, 0.022), s, 0.004)
    # the plotter's and the radio's own cable gland, a small thing that is always there
    lathe(A, (MASTX - 0.16, 0.10, zb - 0.006), (0, 0, 1), [(0, 0.030), (0.014, 0.028), (0.030, 0.012), (0.045, 0.010)], C['black'], 12)

# ---------- the helm to starboard: the moulded console against the bulkhead, the black panel with its switches, gauges and compass ----------
HX0, HY0, HY1 = 3.40, -0.975, -0.28                         # the console's after face, its sides
DASH = ((3.42, 2.44), (3.70, 2.72))                         # the dash's foot and top (x, z), sloping up forward toward the skipper
WHEEL = (3.36, -0.68, 2.36); WHEEL_AX = (-1.0, 0.0, 0.55)    # the wheel's centre and its axis toward the skipper
SKIP = (2.95, -0.68)                                        # where the skipper stands
SEAT = (2.53, -0.68)                                        # the box is long enough aft to keep the bleeding tub off the deck's middle (dekkplan)
def dash_pt(t, y, o=0.0):
    (x0, z0), (x1, z1) = DASH; return V((x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t)) + dash_n() * o
def dash_n():
    (x0, z0), (x1, z1) = DASH; return V((-(z1 - z0), 0, x1 - x0)).normalized()
# the live screens (anchors.scr: the game draws the plotter and the VHF on them at the wheel; corners as the skipper reads them, bottom left,
# bottom right, top right, top left). A nine-inch plotter in the panel, the VHF overhead under the hard top
_dl = math.hypot(DASH[1][0] - DASH[0][0], DASH[1][1] - DASH[0][1])
PLOT = [(y, 0.63 + s * 0.076 / _dl) for y, s in ((-0.660, -1), (-0.886, -1), (-0.886, 1), (-0.660, 1))]     # its case (y, how far up the dash)
VHF_AT = (3.17, -0.62, HTZ - 0.052); VHF_N = (V((-0.94, 0, -0.34)).normalized(), V((-0.34, 0, 0.94)).normalized())
def plot_face(o):
    q = [dash_pt(t, u, 0.0062 + o) for u, t in PLOT]; m = sum(q, V()) / 4; e = 0.013; return [p + V((0, -math.copysign(e, p.y - m.y), 0)) - (V((p.x, 0, p.z)) - V((m.x, 0, m.z))).normalized() * e for p in q]
def vhf_face(o): return [V(VHF_AT) + VHF_N[0] * o + V((0, y, 0)) + VHF_N[1] * z for y, z in ((0.040, -0.022), (-0.045, -0.022), (-0.045, 0.022), (0.040, 0.022))]

def helm(A, G):
    hi = Q == 2; w = C['white']; (x0, z0), (x1, z1) = DASH; n = dash_n(); up = (dash_pt(1, 0) - dash_pt(0, 0)).normalized(); xb = X_BH - 0.018; b = 0.028
    # the pod in profile, its edges broken: the after face, a knee, the slope, the hood
    prof = [(HX0 + 0.05, ZC + 0.003), (HX0 + 0.05, ZC + 0.09), (HX0, ZC + 0.12), (HX0, z0 - 0.045), (HX0 + 0.008, z0 - 0.012), (x0, z0), (x1, z1), (x1 + 0.025, z1 + 0.012), (xb, z1 + 0.012)]
    if not hi: prof = [(HX0, ZC), (HX0, z0), (x1, z1), (xb, z1)]
    for (xa, za), (xc, zc) in zip(prof, prof[1:]):
        d = V((-(zc - za), 0, xc - xa))
        A.poly([(xa, HY0 + b, za), (xa, HY1 - b, za), (xc, HY1 - b, zc), (xc, HY0 + b, zc)], w, d)
        for y, yy, sg in ((HY1 - b, HY1, 1), (HY0 + b, HY0, -1)):
            q = d.normalized() * b * 0.85; A.poly([(xa, y, za), (xc, y, zc), (xc - q.x, yy, zc - q.z), (xa - q.x, yy, za - q.z)], w, d.normalized() + V((0, sg, 0)))
    for yy, sg in ((HY1, 1), (HY0, -1)): A.poly([(xa + 0.016 * (xa < xb - 0.01), yy, max(ZC, za - 0.018 * (za > ZC + 0.2))) for xa, za in prof] + [(xb, yy, ZC)], w, (0, sg, 0))
    if not hi: A.poly([dash_pt(0.1, HY0 + 0.06, 0.004), dash_pt(0.1, HY1 - 0.06, 0.004), dash_pt(0.94, HY1 - 0.09, 0.004), dash_pt(0.94, HY0 + 0.09, 0.004)], C['frame'], n); atorus(A, V(WHEEL), V(WHEEL_AX), 0.19, 0.018, lambda q: C['cush'], seg=14 if Q else 8, rseg=4 if Q else 3); return
    # the black panel, a trapezoid with round corners let into the slope
    P = lambda u, t, o: dash_pt(t, 0, o) + V((0, u, 0)); yl, yr = HY1 - 0.045, HY0 + 0.045
    c = [(yr, 0.08), (yl, 0.08), (yl - 0.045, 0.95), (yr + 0.045, 0.95)]; r = [q for i in range(4) for q in [tuple(bez((V((*c[i], 0)).lerp(V((*c[i - 1], 0)), 0.06), V((*c[i], 0)), V((*c[i], 0)).lerp(V((*c[(i + 1) % 4], 0)), 0.06)), k / 3))[:2] for k in range(4)]]
    F.loft(A, [[P(u, t, 0.0) for u, t in r], [P(u, t, 0.006) for u, t in r]], lambda i: C['frame'], cap0=False, cap1=True, out=lambda mid, cc: mid - cc + n * 0.02)
    # the plotter to starboard, its bezel and dark screen; the engine's panel: the rev counter, oil, temperature and volts; the switches
    q = [dash_pt(t, u, 0.0062) for u, t in PLOT]; F.loft(A, [q, [p + n * 0.016 for p in q]], lambda i: C['bezel'], cap0=False, cap1=True); A.poly(plot_face(0.0168), C['screen'], n)
    for u, t, R in ((-0.596, 0.64, 0.043), (-0.501, 0.75, 0.026), (-0.501, 0.50, 0.026), (-0.431, 0.625, 0.026)):
        g = P(u, t, 0.0062); lathe(A, g, n, [(0, R + 0.006), (0.006, R + 0.006), (0.009, R), (0.0078, R - 0.002)], C['chrome'], 18, caps=False); lathe(A, g, n, [(0.0084, R), (0.0084, R * 0.80), (0.0084, R * 0.03)], C['dial'], 16, caps=False)
        for k in range(7): e = math.radians(215 - 250 * k / 6); d = V((0, -1, 0)) * math.cos(e) + up * math.sin(e); A.poly([g + n * 0.0091 + d * (R * 0.92) + s * (R * 0.035) for d, s in ((d, n.cross(d)), (d, -n.cross(d)))] + [g + n * 0.0091 + d * (R * 0.70)], C['black'], n)
        e = math.radians(150 if R > 0.03 else 100); d = V((0, -1, 0)) * math.cos(e) + up * math.sin(e); A.poly([g + n * 0.0098 + d * (R * 0.80), g + n * 0.0098 + n.cross(d) * (R * 0.06) - d * R * 0.12, g + n * 0.0098 - n.cross(d) * (R * 0.06) - d * R * 0.12], C['needle'], n)
    for k in range(9):
        u = lerp(-0.905, -0.350, k / 8); g = P(u, 0.19, 0.0062); obb(A, g + n * 0.003, (0, 0.014, 0), up * 0.022, n * 0.003, C['switch'], 0.002); obb(A, g + n * 0.007 + up * 0.002, (0, 0.008, 0), up * 0.013 + n * (0.003 if k % 3 else -0.003), n * 0.003, C['black'], 0.0015); A.poly([g + n * 0.0066 + up * 0.0185 + V((0, 0.0045 * x_, 0)) + up * (0.0018 * y_) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], C['lampG'] if k in (0, 2, 5) else C['dial'], n)
    g = P(-0.368, 0.42, 0.0062); lathe(A, g, n, [(0, 0.017), (0.008, 0.016), (0.010, 0.006)], C['chrome'], 14); obb(A, g + n * 0.020, (0, 0.0025, 0), up * 0.010, n * 0.012, C['chrome'], 0.001); sweep(A, [g + n * 0.028, g + n * 0.022 - up * 0.030, g + n * 0.012 - up * 0.055], 0.003, C['red'], 5)
    # the compass in its binnacle on the hood, before the wheel
    cb = V((x1 + 0.012, WHEEL[1], z1 + 0.008)); lathe(A, cb, (0, 0, 1), [(0, 0.070), (0.012, 0.070), (0.034, 0.058), (0.046, 0.058), (0.050, 0.052)], C['dark'], 20)
    for i in range(4):
        a0, a1 = math.pi / 2 * i / 4, math.pi / 2 * (i + 1) / 4
        for k in range(16): t0, t1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16; q = lambda a, t: cb + V((0.053 * math.cos(a) * math.cos(t), 0.053 * math.cos(a) * math.sin(t), 0.046 + 0.042 * math.sin(a))); A.poly([q(a0, t0), q(a0, t1), q(a1, t1), q(a1, t0)], C['screen'], q((a0 + a1) / 2, (t0 + t1) / 2) - cb - V((0, 0, 0.046)))
    F.helm_wheel(A, WHEEL, WHEEL_AX, 0.19, C['cush'], C['steel'], C['dark']); ax = V(WHEEL_AX).normalized(); sweep(A, [V(WHEEL) - ax * 0.10, V((HX0 + 0.03, WHEEL[1], WHEEL[2] - 0.055))], 0.028, C['dark'], 10); lathe(A, (HX0 + 0.001, WHEEL[1], WHEEL[2] - 0.045), (-1, 0, 0), [(0, 0.058), (0.010, 0.054), (0.016, 0.034)], C['dark'], 16)
    F.single_lever(A, (HX0 + 0.13, HY1, 2.24), (0, 1, 0), (1, 0, 0), C['dark'], C['steel'], C['black'])
    # a locker door in the pod's after face, a grab bar along the hood
    rbox(A, HX0 - 0.007, HX0 + 0.002, -0.86, -0.42, ZC + 0.20, ZC + 0.58, w, 0.006); lathe(A, (HX0 - 0.007, -0.47, ZC + 0.40), (-1, 0, 0), [(0, 0.024), (0.004, 0.022), (0.002, 0.014)], C['chrome'], 14)
    for z in (0.27, 0.51): lathe(A, (HX0 - 0.006, -0.862, ZC + z - 0.02), (0, 0, 1), [(0, 0.005), (0.04, 0.005)], C['steel'], 8)
    # the VHF overhead under the hard top, its face down and aft to the skipper, the handset on its clip with its curly cord
    vc = V(VHF_AT); f, u_ = VHF_N; obb(A, vc, f * 0.075, (0, 0.088, 0), u_ * 0.032, C['dark'], 0.006); A.poly(vhf_face(0.0756), C['screen'], f)
    for a_ in (-0.066, 0.064): lathe(A, vc + f * 0.074 + V((0, a_, 0.004)), f, [(0, 0.012), (0.012, 0.011)], C['black'], 10)
    for y in (-0.72, -0.52): obb(A, V((3.17, y, HTZ - 0.026)), (0.012, 0, 0), (0, 0.004, 0), (0, 0, 0.028), C['steel'], 0.001)
    h_ = vc + V((-0.03, 0.150, 0.006)); obb(A, h_, (0.022, 0, 0), (0, 0.030, 0), (0, 0, 0.040), C['black'], 0.008); obb(A, h_ + V((0.03, 0, 0.012)), (0.012, 0, 0), (0, 0.012, 0), (0, 0, 0.034), C['steel'], 0.002); sweep(A, [h_ + V((0, 0.0, -0.040)), h_ + V((0.01, -0.02, -0.085)), h_ + V((0.03, -0.05, -0.095)), vc + V((0.02, 0.07, -0.03))], 0.005, C['black'], 5)

def seat(A):
    """the helmsman's seat: a varnished box screwed to the sole, a locker door in its side, the white cushion with its piping and low back"""
    x, y = SEAT; hx, hy = 0.225, 0.225; zt = ZC + 0.655; ok, mh = C['oak'], C['mahog']; hi = Q == 2
    if not hi: abox(A, x - hx, x + hx, y - hy, y + hy, ZC, zt, mh); abox(A, x - hx - 0.01, x + hx + 0.01, y - hy - 0.01, y + hy + 0.01, zt, zt + 0.075, C['seat']); return
    rbox(A, x - hx + 0.012, x + hx - 0.012, y - hy + 0.012, y + hy - 0.012, ZC + 0.003, zt, mh, 0.004)
    for sx in (1, -1):
        for sy in (1, -1): rbox(A, x + sx * hx - sx * 0.032, x + sx * hx, y + sy * hy - sy * 0.032, y + sy * hy, ZC + 0.003, zt + 0.001, ok, 0.004)
    for z0_, z1_ in ((0.004, 0.060), (0.600, 0.654)):
        for sy in (1, -1): rbox(A, x - hx + 0.033, x + hx - 0.033, y + sy * (hy - 0.003), y + sy * (hy - 0.018), ZC + z0_, ZC + z1_, ok, 0.003)
        for sx in (1, -1): rbox(A, x + sx * (hx - 0.003), x + sx * (hx - 0.018), y - hy + 0.033, y + hy - 0.033, ZC + z0_, ZC + z1_, ok, 0.003)
    rbox(A, x - 0.105, x + 0.105, y + hy - 0.016, y + hy - 0.004, ZC + 0.16, ZC + 0.50, ok, 0.004); lathe(A, (x + 0.075, y + hy - 0.004, ZC + 0.34), (0, 1, 0), [(0, 0.008), (0.012, 0.007), (0.016, 0.012), (0.022, 0.010)], C['prop'], 10)
    z = V((0, 0, 1)); rings = [[V((px, py, zt + dz)) for px, py in rrect(x + 0.004, y, 2 * (hx + 0.016) * k, 2 * (hy + 0.016) * k, 0.055, 4)] for dz, k in ((0.001, 0.95), (0.012, 1.0), (0.055, 1.0), (0.074, 0.965), (0.083, 0.88), (0.080, 0.55))]; F.loft(A, rings, lambda i: C['seat'], cap0=False, cap1=True)
    sweep(A, [p + z * 0.0 for p in rings[2]], 0.004, C['canvas'], 5, closed=True)
    rb = [[V((x - hx - 0.012 + o - lean, py, zt + pz)) for py, pz in rrect(y, 0.185, (2 * hy - 0.02) * k, 0.225 * k, 0.05, 4)] for o, k, lean in ((-0.022, 0.93, 0.0), (-0.012, 1.0, 0.0), (0.020, 1.0, 0.0), (0.034, 0.92, 0.0))]; F.loft(A, rb, lambda i: C['seat'], cap0=True, cap1=True)
    for sy in (1, -1): sweep(A, [(x - hx + 0.004, y + sy * 0.12, zt - 0.08), (x - hx - 0.036, y + sy * 0.12, zt + 0.03), (x - hx - 0.036, y + sy * 0.12, zt + 0.20)], 0.009, C['steel'], 8)


# ---------- on deck: the rails, the cleats, the bollard, the bow roller, the ladder, the flagstaff, the filler ----------
GUT = (1.55, 2.12)                                           # the gutting board along the boat (x from, to)
def gut_top(): return ZC + 0.86
POLE_Y = -0.56
def pole_foot(): return x_on(0.10, POLE_Y), POLE_Y
FILL = 4.28                                                  # the fuel filler on the side deck to port, forward of the cleat and as far aft as it goes: who fills her stands in the cockpit, not on the steps down
OPEN_AFT = (-0.66, 0.96)                                     # the stern between the rails: the line setter and the net chute (vessel3d SETTERS), the ladder
LAD = 0.76                                                   # the boarding ladder's middle, to port
def rail_run(d=0.10, x0=1.40):
    """the stern rail's line on the gunwale from the starboard side round the stern to the port side, as points with their heights"""
    half = [(x, y) for x, y in line_of(d) if x <= x0]; half.append((x0, y_on(d, x0))); return [V((x, -y, zg(x))) for x, y in reversed(half)] + [V((x, y, zg(x))) for x, y in half[1:]]
def stretch(P, a, b):
    """the stretch of a polyline between the lengths a and b along it"""
    Lc = [0.0]
    for p, q in zip(P, P[1:]): Lc.append(Lc[-1] + (q - p).length)
    def at(s):
        for i in range(1, len(P)):
            if Lc[i] >= s - 1e-9: return P[i - 1].lerp(P[i], (s - Lc[i - 1]) / max(1e-9, Lc[i] - Lc[i - 1]))
        return P[-1].copy()
    return [at(a)] + [p.copy() for p, l in zip(P, Lc) if a + 0.02 < l < b - 0.02] + [at(b)], at, Lc[-1]
def thin(P, tol):
    """fewer points on a line where it is straight"""
    if len(P) < 3: return P
    a, b = P[0], P[-1]; d = (b - a).normalized(); k = max(range(1, len(P) - 1), key=lambda i: ((P[i] - a) - d * (P[i] - a).dot(d)).length)
    return P if False else ([a, b] if ((P[k] - a) - d * (P[k] - a).dot(d)).length < tol else thin(P[:k + 1], tol)[:-1] + thin(P[k:], tol))
def tube_rail(A, P, h, posts, at, r=0.0125, mid=None, br=0.09):
    """a rail of bent steel tube over the line P, h high: its ends bent down to the deck, posts at the lengths posts, a thinner one half way up"""
    s = C['steel']; up = V((0, 0, h)); hi = Q == 2; P = thin(P, 0.004 if hi else 0.02); sweep(A, bend([P[0], P[0] + up] + [p + up for p in P[1:-1]] + [P[-1] + up, P[-1]], br, 5 if hi else 2), r, s, 8 if hi else 3)
    if mid and Q: sweep(A, [p + V((0, 0, mid)) for p in P], r * 0.8, s, 6 if hi else 3)
    for l in posts: p = at(l); sweep(A, [p, p + up], r * 0.92, s, 8 if hi else 3)
    if hi:
        for p in [P[0], P[-1]] + [at(l) for l in posts]: foot(A, p, 0.030, s)

def rails(A):
    """the stern rails on the gunwale from abaft the jigging machine round the quarters, open across the stern where the gear goes out and the
    ladder hangs; the split pulpit with a teak step"""
    s = C['steel']; hi = Q == 2; R = rail_run(); _, at, Lr = stretch(R, 0, 0.1); along = lambda y: min((abs(at(Lr * k / 800).y - y) + (9 if at(Lr * k / 800).x > 0.6 else 0), Lr * k / 800) for k in range(801))[1]
    e0, e1 = along(OPEN_AFT[0]), along(OPEN_AFT[1]); P, _, _ = stretch(R, 0.0, e0); tube_rail(A, P, 0.62, [e0 * k / 3 for k in (1, 2)] if Q else [], at, mid=0.31); P, _, _ = stretch(R, e1, Lr); tube_rail(A, P, 0.62, [lerp(e1, Lr, 0.45)] if Q else [], at, mid=0.31)
    xs_ = [6.30 + (7.60 - 6.30) * k / 14 for k in range(15)]
    for sg in (1, -1):
        L_ = [V((x, sg * max(0.115, hbs(x) - 0.045), 0)) for x in xs_]; L_ = [V((p.x, p.y, deckz(p.x, p.y))) for p in L_]; _, a2, l = stretch(L_, 0, 0.1); tube_rail(A, L_, 0.60, [l * 0.34, l * 0.67] if Q else [], a2, mid=0.30, br=0.12)
    if hi:                                                     # the step between the two bows, over the anchor: teak slats on two steel bearers
        for y in (-0.085, 0.085): sweep(A, bend([(7.28, y, deckz(7.28, y)), (7.32, y, deckz(7.3, 0) + 0.135), (7.70, y, deckz(7.3, 0) + 0.165), (7.76, y, deckz(7.7, y) - 0.002)], 0.04, 4), 0.009, s, 7)
        for k in range(4): x = 7.375 + 0.085 * k; z = deckz(7.3, 0) + 0.138 + 0.079 * (x - 7.32) + 0.018; rbox(A, x - 0.033, x + 0.033, -0.125, 0.125, z - 0.009, z + 0.009, C['teak'], 0.005)

def deck_fittings(A):
    s = C['steel']; hi = Q == 2; up = (0, 0, 1)
    # the cleats, each on its pad: the quarters, the side decks by the windscreen; fairleads on the bow's edge
    spots = [(1.13, 0.10, 0.20), (4.12, 0.115, 0.20)]
    for x, d, l in spots:
        for sg in (1, -1):
            y = gunwale_y(x) if x < X_BH else hbs(x) - d; z = zg(x); 
            if not Q: continue
            t = V((1, 0, 0)) if x > 1.1 else V((nrm(x, zs(x))[1], -sg * nrm(x, zs(x))[0], 0)).normalized()
            if hi: obb(A, V((x, sg * y, z + 0.003)), t * (l * 0.31), V((-t.y, t.x, 0)) * 0.024, (0, 0, 0.004), s, 0.002); F.cleat(A, (x, sg * y, z + 0.006), up, t, l, s)
            else: obox(A, (x, sg * y, z + 0.014), t * (l / 2), V((-t.y, t.x, 0)) * 0.012, (0, 0, 0.012), s)
    if hi:
        for sg in (1, -1):
            x = 7.12; y = hbs(x) - 0.012; z = zs(x) + 0.002; n = nrm(x, z); t = V((n[1], -sg * n[0], 0)).normalized()               # the fairleads: two horns curling over the line's slot
            obb(A, (x, sg * (y - 0.02), z + 0.004), t * 0.075, V((-t.y, t.x, 0)) * 0.020, (0, 0, 0.005), s, 0.003)
            for e in (1, -1): p = V((x, sg * (y - 0.02), z + 0.006)) + t * (0.055 * e); sweep(A, bend([p, p + V((0, 0, 0.040)), p - t * (0.036 * e) + V((0, 0, 0.046))], 0.02, 4), 0.0085, s, 8)
    # the bollard on the foredeck: a steel post with its cross pin, on a round base; the chain pipe with its cap abaft it
    z = deckz(6.98, 0); lathe(A, (6.98, 0, z), up, [(-0.002, 0.075), (0.008, 0.075), (0.012, 0.046), (0.135, 0.042), (0.150, 0.054), (0.160, 0.050), (0.166, 0.020)] if hi else [(0, 0.05), (0.16, 0.05)], s, 20 if hi else 5)
    if hi:
        sweep(A, [(6.98, -0.105, z + 0.095), (6.98, 0.105, z + 0.095)], 0.012, s, 10)
        for k in range(4): a = math.pi / 4 + math.pi / 2 * k; lathe(A, (6.98 + 0.060 * math.cos(a), 0.060 * math.sin(a), z + 0.008), up, [(0, 0.007), (0.003, 0.005)], C['chrome'], 6)
        zc = deckz(7.17, 0); lathe(A, (7.17, 0.0, zc), up, [(-0.002, 0.048), (0.006, 0.047), (0.022, 0.036), (0.034, 0.034), (0.040, 0.024)], s, 16)
    zr_ = zs(7.75) + 0.035
    F.bow_roller(A, (7.44, 0, deckz(7.44, 0)), (7.96, 0, zr_), s, C['rubber'], R=0.035, W=0.10, deck=lambda x: deckz(min(x, 7.86), 0) + 0.001, x_end=XF - 0.03) if hi else obox(A, (7.72, 0, zr_ + 0.01), (0.25, 0, 0), (0, 0.045, 0), (0, 0, 0.03), s)
    # the boarding ladder on the stern to port: the stiles hooked over the edge, clear of the rope, down into the water; teak on its treads
    st = []
    for y in (LAD - 0.115, LAD + 0.115):
        xo = lambda z, o: x_of(stern_x(y, z), z) - o; zt = zg(0.2); xi = x_on(0.10, y); xe = min(xo(zs(0.2) - 0.02, 0.062), xo(zs(0.2) - ROPE, 0.078))
        P = [V((xi, y, zt - 0.002)), V((xi, y, zt + 0.055)), V((xe, y, zt + 0.055)), V((xe, y, zs(0.2) - 0.30)), V((xo(WLD + 0.18, 0.058), y, WLD + 0.18)), V((xo(WLD + 0.10, 0.045), y, WLD - 0.42))]; st.append(P)
        sweep(A, bend(P, 0.035, 4) if hi else P, 0.0125, s, 8 if hi else 3)
        if hi: foot(A, P[0], 0.026, s); q = V((xo(1.70, 0.0), y, 1.70)); sweep(A, [q, V((xo(1.70, 0.066), y, 1.70))], 0.010, s, 6); lathe(A, q, (-1, 0, 0), [(-0.004, 0.022), (0.005, 0.021), (0.008, 0.010)], C['rubber'], 12)
    def on(P, z):
        for a, b in zip(P[2:], P[3:]):
            if b.z <= z <= a.z: return a.lerp(b, (a.z - z) / (a.z - b.z))
        return P[-1]
    if Q:
        for k in range(5):
            z = WLD - 0.36 + 0.235 * k; a, b = on(st[0], z), on(st[1], z); sweep(A, [a, b], 0.010, s, 6 if hi else 3)
            if hi: obb(A, (a + b) / 2 + V((0, 0, 0.013)), (0.028, 0, 0), (b - a) * 0.40, (0, 0, 0.007), C['teak'], 0.003)
    # the flagstaff in its socket on the gunwale, raked aft, the stern light on its head
    px, py = pole_foot(); zt = zg(px); ztop = zt + 0.92; m = C['oak']; h = V((px - 0.10, py, ztop))
    sweep(A, [V((px, py, zt)).lerp(h, 0.02), h], 0.0115, m, 8 if hi else 3)
    if hi: ax = (h - V((px, py, zt))).normalized(); foot(A, (px, py, zt), 0.036, s); lathe(A, (px, py, zt), ax, [(0.004, 0.019), (0.100, 0.018), (0.104, 0.0125)], s, 12); lathe(A, V((px, py, zt)) + ax * 0.072 + V((0, 0.018, 0)), (0, 1, 0), [(0, 0.007), (0.012, 0.007)], C['chrome'], 8)
    if Q: F.stern_lantern(A, (px - 0.105, py, ztop + 0.035), (-1, 0, 0), C['lampW'], C['frame'])
    if not hi: return
    # the filler on the side deck to port, its red ring; the tank's breather on the side under the strake
    fx = FILL; fy = hbs(fx) - 0.125; zf = deckz(fx, fy) + 0.004; lathe(A, (fx, fy, zf), up, [(-0.004, 0.044), (0.005, 0.043), (0.008, 0.034), (0.006, 0.030), (0.009, 0.028), (0.010, 0.010)], s, 20); lathe(A, (fx, fy, zf + 0.0062), up, [(0, 0.0325), (0.0012, 0.0325)], C['red'], 20, caps=False); obb(A, (fx, fy, zf + 0.011), (0.020, 0, 0), (0, 0.003, 0), (0, 0, 0.003), C['dark'], 0.001)
    p, n = skin(4.10, zs(4.10) - 0.285, 1, 0.0); lathe(A, p, n, [(-0.003, 0.019), (0.004, 0.019), (0.010, 0.013), (0.020, 0.012)], s, 14); lathe(A, p + n * 0.012 - V((0, 0, 0.012)), (0, 0, 1), [(0, 0.012), (0.016, 0.013)], s, 12)
    # stainless over the rolled edge to starboard where the lines come in, screwed down
    X = [1.72 + 0.075 * k for k in range(10)]; R = []
    for x in X:
        r = [pt_in(x, d, zs(x) + 0.0052) for d in (0.105, 0.060, 0.022)] + [skin(x, zs(x) - u, 1, 0.0022)[0] for u in (0.004, 0.012, 0.032, 0.058)]; R.append([A.v((p.x, -p.y, p.z)) for p in r])
    for a, b in zip(R, R[1:]):
        for j in range(len(a) - 1): q = (a[j].co + b[j + 1].co) / 2; A.f([a[j], b[j], b[j + 1], a[j + 1]], s, (0, -(j >= 2) * (0.4 + 0.3 * (j - 2)), 1.0 if j < 3 else 0.35))
    for x in (1.76, 2.06, 2.36): p = pt_in(x, 0.085, zs(x) + 0.0052); lathe(A, (p.x, -p.y, p.z), up, [(0, 0.007), (0.002, 0.005)], C['chrome'], 8)

def gutting_board(A):
    """the boat's own gutting board across the port gunwale at working height: white, its corners round, a lip inboard and one at each end, a slot
    for the knife, its outer edge over the side so the offal goes into the sea; on two brackets from the gunwale and two struts to the liner"""
    x0, x1 = GUT; zt = gut_top(); yo = max(hbs(x0), hbs(x1)) + 0.03; yn = 0.80; s = C['steel']; b = C['board']; hi = Q == 2
    if not hi: abox(A, x0, x1, yn, yo, zt - 0.025, zt, b); [sweep(A, [(x, gunwale_y(x), zg(x)), (x, gunwale_y(x), zt - 0.02)], 0.014, s, 4) for x in ((x0 + x1) / 2,)]; return
    o = rrect((x0 + x1) / 2, (yn + yo) / 2, x1 - x0, yo - yn, 0.035, 5); i_ = rrect((x0 + x1) / 2, (yn + yo) / 2, x1 - x0 - 0.008, yo - yn - 0.008, 0.032, 5)
    F.loft(A, [[(x, y, zt - 0.022) for x, y in i_], [(x, y, zt - 0.018) for x, y in o], [(x, y, zt - 0.004) for x, y in o], [(x, y, zt) for x, y in i_]], lambda i: b, cap0=True, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, (mid.z - zt + 0.011) * 10)))
    rbox(A, x0 + 0.03, x1 - 0.03, yn + 0.004, yn + 0.022, zt - 0.002, zt + 0.032, b, 0.006)
    for x in (x0 + 0.004, x1 - 0.022): rbox(A, x, x + 0.018, yn + 0.022, yo - 0.10, zt - 0.002, zt + 0.032, b, 0.006)
    # the knife in its rack on the lip, the steel beside it (always there on such a board)
    for k, (l, m) in enumerate(((0.115, C['black']), (0.105, C['oak']))): x = x1 - 0.13 - 0.05 * k; obb(A, (x, yn - 0.006, zt + 0.010), (0.009, 0, 0), (0, 0.006, 0), (0, 0, l * 0.40), m, 0.003); obb(A, (x, yn - 0.006, zt - 0.075), (0.008, 0, 0), (0, 0.0012, 0), (0, 0, 0.055), s, 0.0006)
    rbox(A, x1 - 0.225, x1 - 0.085, yn - 0.014, yn + 0.004, zt - 0.040, zt - 0.022, b, 0.003)
    # its bearers and legs
    for x in (x0 + 0.08, x1 - 0.08):
        rbox(A, x - 0.014, x + 0.014, yn + 0.03, yo - 0.05, zt - 0.046, zt - 0.021, C['alu'], 0.003); g = gunwale_y(x); sweep(A, [(x, g, zg(x)), (x, g, zt - 0.044)], 0.0135, s, 10); foot(A, (x, g, zg(x)), 0.030, s)
        q, n = liner(x, 0.55); sweep(A, [(x, yn + 0.05, zt - 0.040), q + n * 0.010], 0.0105, s, 8); lathe(A, q, n, [(-0.003, 0.026), (0.006, 0.024), (0.010, 0.012)], s, 12)


# ---------- under water: the shoe, the rudder on its stock, the propeller on its shaft, the anodes, the transducer ----------
RX = 0.46                    # the rudder's stock (its leading edge)
PROP = (0.80, 0.0, 0.56); PR = 0.21                          # the propeller's centre and radius (30 hp at about 2:1, a 17 in wheel)
def underwater(U):
    hi = Q == 2; pr, s = C['prop'], C['steel']; px, py, pz = PROP
    F.foil_rudder(U, (RX, 0.0), 0.075, 1.0, 0.40, C['af'], thick=0.13, top=lambda x: zr(max(x, 0.0)) - 0.035, n=10 if hi else 4, rows=5 if hi else 1)
    if hi: rbox(U, RX - 0.08, X_KA + 0.16, -0.035, 0.035, -0.006, 0.042, pr, 0.008)
    else: abox(U, RX - 0.08, X_KA + 0.16, -0.035, 0.035, -0.006, 0.042, pr)
    F.propeller(U, PROP, (1, 0, 0), PR, pr, n=3, hub=0.20, pitch=0.85, skew=0.30, cpp=False, fine=hi)
    sweep(U, [(px + 0.06, 0, pz), (X_KA + 0.05, 0, pz)], 0.0135, s, 10 if hi else 4)
    if not hi: return
    lathe(U, (RX, 0, 0.040), (0, 0, 1), [(0, 0.018), (0.035, 0.018)], pr, 10); sweep(U, [(RX - 0.03, 0, 0.07), (RX - 0.03, 0, zr(RX) + 0.06)], 0.022, s, 10); lathe(U, (RX - 0.03, 0, zr(RX) - 0.035), (0, 0, 1), [(0, 0.040), (0.008, 0.045), (0.05, 0.045)], pr, 14)
    lathe(U, (X_KA + 0.04, 0, pz), (-1, 0, 0), [(0, 0.046), (0.05, 0.042), (0.075, 0.034), (0.080, 0.020)], pr, 16); lathe(U, (px + 0.17, 0, pz), (-1, 0, 0), [(0, 0.020), (0.008, 0.034), (0.042, 0.034), (0.050, 0.020)], C['anode'], 14)
    for sg in (1, -1): F.anode(U, (1.55, sg * (wk(1.55) + 0.003), 0.30), (0, sg, 0), (1, 0, 0), C['anode'], L=0.22, w=0.07, t=0.028, m_strap=s)
    def under(x, y):
        """the bottom's height at x and the half-breadth y"""
        return next((zr(x) + 0.15 * k / 40 for k in range(120) if y_at(x, zr(x) + 0.15 * k / 40) >= abs(y)), zr(x))
    zt = under(2.75, -0.30); lathe(U, (2.75, -0.30, zt + 0.02), (0, 0, -1), [(0, 0.045), (0.040, 0.045), (0.050, 0.036)], C['dark'], 16)                  # the sounder's transducer
    zi = under(3.05, 0.26); obb(U, (3.05, 0.26, zi), (0.07, 0, 0), (0, 0.055, 0), (0, 0.004, 0.012), pr, 0.004); [obox(U, (3.05, 0.26 + 0.020 * k, zi - 0.0122), (0.055, 0, 0), (0, 0.005, 0), (0, 0, 0.0008), C['black']) for k in range(-2, 3)]     # the water intake's grille


# ---------- the dirt: where water, rubber, soot and fish leave their marks (skitt.py) ----------
def dirt():
    """the runs and the stains: black from the rope fender and the windows' rubber, brown from the drains, the exhaust's soot, blood under the
    gutting board and where the gear comes in to starboard, the anchor's mud at the bow, the brown and green line at the water, and the same
    inside. Nothing on the name, the mark or the call sign"""
    D = Skitt('dirt', wear, Q == 2); H, W_, IN = C['hull'], C['white'], C['inner']; bt = lambda x: paint_line(x, Z_BT); foot_ = lambda x: zs(x) - BAND[0] - 0.003
    steps = lambda x: [q for k in range(LAPS) for q in (lap_z(x, k) + 0.0008, lap_z(x, k) - 0.0008)]                       # (the ribbon goes down each lap's edge, not through it)
    clear = [(MARKS[0] - 0.05, MARKS[1] + 0.05), (CALLS[0] - 0.04, CALLS[1] + 0.04)]; at_ = lambda x: paint_line(x, Z_AF); mk = lambda p: C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H
    for sg in (1, -1):
        at = lambda x, z, o, sg=sg: skin(min(max(x, 0.004), XF - 0.03), z, sg, o); e = 11.0 if sg > 0 else 0.0
        D.fringe(at, 0.60, 7.45, foot_, 9, 0.30, 'svart', 0.42, H, 1 + e, 0.0055, clear, -0.04, cuts=steps, floor=lambda x: bt(x) + 0.004)
        D.fringe(at, 0.60, 7.45, lambda x: lap_z(x, 3) - 0.001, 4, 0.16, 'grums', 0.34, H, 2 + e, 0.006, clear, -0.03, cuts=steps, floor=lambda x: bt(x) + 0.004)
        w0 = lambda x: bt(x) + 0.0015; rise = lambda x: 0.022 + 0.075 * ss(4.6, 7.0, x) + 0.022 * ss(1.0, 0.1, x)
        D.tide(at, 0.02, 7.42, w0, rise, 'te', 0.58, H, 4 + e); D.tide(at, 0.02, 5.2, w0, lambda x: 0.022, 'groent', 0.55, H, 5 + e)
        for i, (x, l, k) in enumerate(((7.66, 0.42, 0.55), (7.58, 0.26, 0.45), (7.72, 0.22, 0.45))): D.run(at, x, foot_(x), l, 0.013, 'rust' if i == 0 else 'grums', k, H, 50 + i + e, -0.05, cuts=steps(x))
    P = lambda x, z, o: skin(x, z, 1, o); R = lambda x, z, o: skin(x, z, -1, o)
    # the fish: from the gutting board down her port side, and where the line and the nets come in to starboard
    for at, a, b, k, q in ((P, GUT[0] - 0.02, GUT[1] + 0.02, 0.78, 60), (R, 1.72, 2.40, 0.62, 80)):
        for i in range(10):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / 10; u = 0.12 + 0.42 * hsh(i * 5.1 + q) ** 1.6; D.run(at, x, foot_(x), u, 0.0075 + 0.007 * hsh(i + q), 'blod' if i % 3 else 'grums', k * (0.6 + 0.4 * hsh(i * 3 + q)), H, q + i, -0.02, cuts=steps(x), floor=bt(x) + 0.003)
    # the outlets in the sides, each with its salt rim to the water; the breather
    for i, (x, sg, h) in enumerate(OUTS):
        at = P if sg > 0 else R; z = WLD + h - OUT_R - 0.004; D.outlet(at, x, z, z - WL + 0.02, 0.013, 'te' if i else 'grums', 0.62, mk, 3 + i, -0.02, [bt(x), at_(x)] + steps(x), WL)
    D.run(P, 4.10, zs(4.10) - 0.31, 0.20, 0.008, 'svart', 0.5, H, 7.5, cuts=steps(4.1))
    # the stern, followed by the half-breadth: the cockpit's drains with fish water in them, the exhaust's soot, brown from the ladder's feet
    S_ = lambda y, z, o: skin(max(0.004, stern_x(y, z)), z, 1 if y > 0 else -1, o); cz = lambda y: steps(0.1) + [bt(0.0), at_(0.0)]
    for i, (y, z) in enumerate(SCUP): D.outlet(S_, y, z - 0.030, z - WL - 0.03, 0.020, 'te' if i else 'blod', 0.70, mk, 20 + i, 0.0, cz(y), WL); D.run(S_, y + 0.012, z - 0.030, 0.26, 0.010, 'grums', 0.6, H, 24 + i, cuts=cz(y))
    ey, ez = EXH[0], WLD + EXH[1]; D.outlet(S_, ey, ez - EXH_R - 0.012, 0.17, 0.034, 'svart', 0.62, mk, 26, 0.0, cz(ey), WL + 0.01, 0.2)
    for i, (dy, l, w) in enumerate(((-0.052, 0.10, 0.020), (0.050, 0.13, 0.022), (0.004, 0.20, 0.030))): D.run(S_, ey + dy, ez - (EXH_R + 0.012 if dy == 0.004 else 0.012), l, w, 'svart', 0.40, mk, 61 + i, cuts=cz(ey))     # the soot round it
    for sg in (1, -1): D.fringe(S_, *((STERN[0] + 0.04, 0.98) if sg > 0 else (-0.98, -STERN[0] - 0.04)), lambda y: zs(0.1) - BAND[0] - 0.003, 10, 0.28, 'svart', 0.42, H, 93 + sg, 0.0055, (), 0.0, cuts=cz, floor=lambda y: bt(0.0) + 0.02)
    # the trunk: black from the corners of the windows' rubber and from the piping under the coach roof, rust under the lantern's screws
    for sg in (1, -1):
        T = lambda x, z, o, sg=sg: (lambda f, n: (f + n * o, n))(V((x, sg * trunk_y(x, z), z)), V((0.045, sg * 0.99, 0.10)).normalized()); e = 7.0 * sg
        for i, x in enumerate((4.27, 4.40, 4.66, 4.86, 5.04, 5.15)): D.run(T, x, zs(x) + 0.118, 0.115 - 0.05 * hsh(i + e), 0.0065, 'svart', 0.42, W_, 30 + i + e, floor=zs(x) + 0.012)
        for i, x in enumerate((3.86, 3.97, 4.15)): D.run(T, x, 2.372, 0.10 + 0.10 * hsh(i * 2 + e), 0.006, 'grums', 0.40, W_, 40 + i + e, floor=zs(x) + 0.012)
    if Q < 2: return D.done()
    # inside: from under the gunwale down the liner, most by the board; blood on the gunwale; what the seat and the console shed
    for sg in (1, -1):
        L_ = lambda x, z, o, sg=sg: liner(x, (z - ZC) / (zs(x) - 0.042 - ZC), sg, o); e = 5.0 * sg; D.fringe(L_, 0.30, 3.55, lambda x: zs(x) - 0.048, 6, 0.30, 'grums', 0.40, IN, 100 + e, 0.0055, (), 0.0, floor=lambda x: ZC + 0.012)
        D.fringe(L_, *((1.50, 2.20) if sg > 0 else (1.70, 2.40)), lambda x: zs(x) - 0.048, 13, 0.34, 'blod', 0.60, IN, 110 + e, 0.0075, (), 0.0, floor=lambda x: ZC + 0.012)
        D.tide(L_, 0.25, 3.60, lambda x: ZC + 0.006, lambda x: 0.030, 'grums', 0.42, IN, 120 + e)
    for i, (x, sg, r, k) in enumerate(((1.60, 1, 0.034, 0.5), (1.78, 1, 0.045, 0.55), (1.95, 1, 0.03, 0.5), (2.08, 1, 0.04, 0.45), (1.62, -1, 0.03, 0.4), (2.52, -1, 0.034, 0.4), (0.98, 1, 0.03, 0.3), (1.10, -1, 0.034, 0.3))):
        D.patch(lambda u, v, o: (V((u, v, zg(u) + o)), V((0, 0, 1))), x, sg * (gunwale_y(x) - 0.015), r, 'blod' if i < 6 else 'grums', k, W_, i * 2.7, 1.5, 0.75)
    # on the teak a drop stays within its plank: long thin stains by the board and the hauler
    for i in range(16):
        port = i % 2; x = (1.55 + 0.75 * hsh(i * 2.1)) if port else (1.60 + 0.9 * hsh(i * 2.9)); k = 6 + int(8 * hsh(i * 4.7)); y = (1 if port else -1) * (k * 0.062 + 0.031); D.patch(lambda u, v, o: (V((u, v, ZC + 0.004 + o)), V((0, 0, 1))), x, y, 0.018 + 0.010 * hsh(i), 'blod', 0.55, C['teak'], i * 1.9, 2.6, 0.72)
    X_ = lambda y, z, o: (V((HX0 - o, y, z)), V((-1, 0, 0))); [D.run(X_, y, 2.385, 0.12 + 0.1 * hsh(i), 0.006, 'grums', 0.35, W_, 140 + i, floor=ZC + 0.62) for i, y in enumerate((-0.90, -0.83, -0.40, -0.33))]
    return D.done()


# ---------- the boat put together ----------
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M)
    # the paint lines cut into the outside on planes rising forward (they follow the sheer), each face painted by its side of them
    for z in (Z_AF, Z_BT):
        g = [f for f in M.bm.faces if f[M.kind] == 1]; bmesh.ops.bisect_plane(M.bm, geom=g + list(set(e for f in g for e in f.edges)) + list(set(v for f in g for v in f.verts)), dist=1e-6, plane_co=(XM, 0, z), plane_no=V((-SLB, 0, 1)).normalized())
    for f in M.bm.faces:
        if f[M.kind] == 1: c = f.calc_center_median(); f.material_index = M.mi(C['af'] if c.z < paint_line(c.x, Z_AF) else C['boot'] if c.z < paint_line(c.x, Z_BT) else C['hull'])
    hull = M.done(30, True)
    if hi: cut_holes(hull, cutters())
    tint_paint(hull, wear); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in (hull_fittings, stem_head, rope_fender, sole, non_slip, cockpit_sides, lanterns, coamings, hardtop, mast, seat, rails, deck_fittings, gutting_board, underwater): part(A)
    for part in (bulkhead, trunk, on_trunk, screen, helm): part(A, G)
    out = [hull, A.done(35)] + ([dirt()] if Q else []); g = G.done(35)
    return [o for o in out if o], [g] if g else [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]

def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


def to_game(p): return (-p[1], p[2] - WL, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def letters(G, R, o=0.006):
    """where something is written on her two sides, between the stations R[0] and R[1], from R[2] to R[3] under the sheer, on the laps: [[bottom
    row, top row] starboard (from aft forward), the same to port (from the bow aft)], each a row of 13 points left to right as it is read"""
    out = []
    for sg in (-1, 1):
        X = [R[0] + (R[1] - R[0]) * k / 12 for k in range(13)]; X = X if sg < 0 else X[::-1]; far = lambda x, u: skin(x, zs(x) - u, sg, LAP + o - lap_off(x, zs(x) - u) if u > BAND[0] else o)[0]
        out.append([[G(*far(x, R[3])) for x in X], [G(*far(x, R[2])) for x in X]])
    return out
def name_strips(G):
    """where the name and the home port are written: across the round stern over the drains, from port to starboard as it is read from astern
    (no name on the bows, Jonas 04.11.2026; the game finds the same place itself, vessel3d.js transom)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; rows = []
    for u in (STERN[2], STERN[1]):
        z = zs(0.0) - u; r = []
        for y in ys: x = max(0.004, stern_x(y, z)) if abs(y) > 0.02 else 0.0; r.append(G(*skin(x, z, 1 if y >= 0 else -1, LAP + 0.006 - lap_off(x, z))[0]))
        rows.append(r)
    return [rows]

TUBS = [(0.97, 0.50), (1.04, -0.52)]       # the catch tubs' centres (x, y), both along her (1.20 x 1.00 m over the rim, tools/deck/fisk.py kar460)
ISK = (1.855, 0.93, 0.47)                  # the ice box (x, y, scale of the 300 l tub): 1.60-2.11 under the board (1.55-2.12), clear of the net tub (2.12)
def _rr(cx, cy, hx, hy, R, n=8):
    """a rounded rectangle's outline in plan (the rim of a tub along her: hx fore and aft, hy across)"""
    out = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        a0 = math.atan2(sy, sx)
        for k in range(n + 1): a = a0 - math.pi / 4 + math.pi / 2 * k / n; out.append((cx + sx * (hx - R) + R * math.cos(a), cy + sy * (hy - R) + R * math.sin(a)))
    return out
def kit_clear():
    """the least clearance (m) from the rims of the catch tubs and the ice box to the cockpit's round liner, from the sole up to the gunwale (the
    rim stands over it), and between the two tubs. Below 0 a tub stands out through the hull (tilbakemelding #129)"""
    X = [XR * (k / 50) ** 2 for k in range(51)] + [XR + (2.6 - XR) * k / 30 for k in range(1, 31)]; lines = []
    for h in (0.0, 0.15, 0.3, 0.45, 0.56): lines.append([liner(x, h / (zs(x) - 0.042 - ZC))[0].to_2d() for x in X])
    def gap(p, L_):
        """from p (port side) out to the line, negative outside it"""
        best = 9.0; side = 1
        for a, b in zip(L_, L_[1:]):
            d = b - a; t = max(0.0, min(1.0, (p - a).dot(d) / max(1e-12, d.length_squared))); q = a + d * t; l = (p - q).length
            if l < best: best = l; side = 1 if d.x * (p.y - a.y) - d.y * (p.x - a.x) <= 0 else -1
        return best * side
    things = [(cx, cy, 0.60, 0.50, 0.15) for cx, cy in TUBS] + [(ISK[0], ISK[1], 0.54 * ISK[2], 0.36 * ISK[2], 0.14 * ISK[2])]
    return [min(gap(V((x, abs(y))), L_) for x, y in _rr(*q) for L_ in lines) for q in things], (TUBS[0][1] - 0.50) - (TUBS[1][1] + 0.50)

def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferaft in its
    cradle on the starboard side of the hard top, the radome on the port side of it; the ring buoys on the stern rail's quarters, facing out
    (the first, with the light and the line, to starboard); the fish tubs (Jonas 04.11.2026, docs/planer/fiskekar-dekk.md: no hold, the catch
    in white 500 kg tubs on deck, as many as her capacity): two 460 l tubs aft in the cockpit, side by side along her, the first to port
    ([x, y, z, ry, litres, the place it stands on, -1: the deck]); kit_clear() checks that they stand inside the round liner (#129); the ice
    box under the gutting board, forward of the port tub and aft of the net tub ([x, y, z, ry, scale]); the net tub, the line tubs and the
    freight forward in the cockpit to port (the net and the line rig never stand together), clear of the skipper, the seat and the bleeding
    tub to starboard"""
    r = lambda a: round(a, 3); zt = zh(2.75, 0.55); B = []
    for sg in (-1, 1):                                    # on the rail where it bends round the quarter, hanging on its outside, turned the way the rail faces
        x = 0.50; y = y_on(0.10, x); e = 0.06; dx, dy = 2 * e, y_on(0.10, x + e) - y_on(0.10, x - e); l = math.hypot(dx, dy); n = (-dy / l, dx / l)
        B.append(G(x + n[0] * 0.02, sg * (y + n[1] * 0.02), zg(x) + 0.60) + [r(math.atan2(-sg * n[1], -n[0]))])
    return {'raft': [G(2.72, -0.55, zt) + [r(math.pi / 2)]], 'buoys': B, 'radar': G(2.72, 0.60, zt),
            'tubs': [G(*TUBS[0][:2], ZC) + [0.0, 460, -1], G(*TUBS[1][:2], ZC) + [0.0, 460, -1]], 'iskasse': G(*ISK[:2], ZC) + [0.0, ISK[2]],
            'garn': {'at': G(2.72, 0.68, ZC), 'ry': 0.0}, 'stamps': {'at': G(2.50, 0.90, ZC), 'ry': r(math.pi / 2)}, 'cargo': [G(2.72, 0.66, ZC) + [0.0]]}

# the boat's own anchor (tools/deck/anker.py, drawn and let go by the game): a plough on the bow roller
def bower(G): return {'kind': 'plog', 'kg': 8, 'fair': G(7.96, 0, zs(7.75) + 0.075), 'side': 0}

def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; hx = 2.05; hy = -(hbs(hx) - 0.12); px, py = pole_foot(); zp = zg(px); ly = trunk_y(LAMP_X, lamp_z()) + 0.085
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], ZC + 1.65), 'skipperAt': G(SKIP[0], SKIP[1], ZC), 'hp': -0.32, 'fov': 62, 'runs': 1,
            # the hands: the fisher at the hauler on the starboard gunwale, the one who guts at the board to port, one forward of the catch
            # tubs facing them (between them and the bleeding tub; 1.35 m stood in the starboard tub once it was moved, #129)
            'crewSpots': [G(1.98, -0.62, ZC) + [1.57], G(1.84, 0.42, ZC) + [-1.57], G(1.80, -0.30, ZC) + [3.14]],
            # typed lights (B8; rule 23 (d)(i), under 12 m): the all-round white on the mast on the hard top, 2 m over the side lights
            # (annex I 2(d)); the side lights on the trunk's sides; the stern light on the flagstaff's head; the work light under the hard top
            'lights': [[G(MASTX, 0, white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP_X + 0.01, ly, lamp_z()), [1, 0.12, 0.1], 'port'], [G(LAMP_X + 0.01, -ly, lamp_z()), [0.1, 1, 0.35], 'stbd'],
                       [G(px - 0.105, py, zp + 0.955), [1, 0.95, 0.85], 'stern'], [G(HT0 + 0.10, 0.0, HTZ - 0.06), [1, 0.95, 0.85], 'work']],
            # the companionway in the bulkhead (the real door into the cabin), its sill on the sole; the crew go in here
            'doors': [{'at': G(X_BH - 0.03, (DOOR[0] + DOOR[1]) / 2, ZC), 'w': round(DOOR[1] - DOOR[0], 2), 'h': round(DOOR[3] - ZC, 2), 'in': G(4.4, (DOOR[0] + DOOR[1]) / 2, WLD + 0.15), 'to': 'cabin', 'hinge': 'stbd'}],
            'names': name_strips(G), 'marks': letters(G, MARKS), 'calls': letters(G, CALLS),
            'scr': {'plot': [G(*p) for p in plot_face(0.0186)], 'vhf': [G(*p) for p in vhf_face(0.0774)]},
            # the open cockpit aft: the hauler on the starboard gunwale abreast of the board, the gear in the cockpit
            'deck': {'y': round(ZC - WL, 3), 'z': round(-(1.4 - XM), 3)}, 'gw': round(zs(1.5) - WL, 3),
            'stern': round(XM - XA, 3), 'bow': round(-(XF - XM), 3), 'side': HB, 'beam': BEAM, 'pl': 2.6, 'rl': 1.2, 'open': True, 'hand': False,
            'pole': G(px - 0.10, py, zp + 0.90), 'hauler': G(hx, hy, zs(hx) + 0.42), 'filler': G(FILL, hbs(FILL) - 0.125, zs(FILL) + 0.03),
            # the work at sea, in its order (snekke-grunnlag kap. 6.2): the fisher at the starboard gunwale by the hauler; the bleeding tub on the
            # sole just aft of him; the gutting board is the boat's own, over the port gunwale abreast of him (own: the game draws no table; top:
            # where the fish lie), the one who guts on the sole inboard of it; the iced catch in the tub aft (kit.tubs)
            # (steg 125d, Jonas 15.11.2026: the deck laid out after the work, docs/planer/dekk/forslag.json: the tub 0.6 m forward to the middle
            # of the sole between the hauler and the board, clear of the net tub; the hauler bleeds the fish himself and throws it in (solo),
            # and nobody ices on the sole (nopack): the packer stood 0.43 m from the hauler. The tub is aft of both of them, as Jonas accepted)
            'work': {'table': G(sum(GUT) / 2, 1.08, ZC), 'tub': G(2.35, -0.15, ZC), 's': 0.75, 'own': True, 'top': round(gut_top() - WL, 3), 'solo': True, 'nopack': True},
            # the jigging places in the order the machines are bolted on (OB6 09.11.2026, om-bord.md 4.3, F15, F21), [side (1 starboard, -1 port),
            # z in the game's frame]: starboard aft of the hauler and forward of the stern rail's end (model x 1.60), the fisher at the rail
            # between the hauler and the catch tub; port in the open side between the hard top's post and the coaming (x 2.55), forward of the
            # gutting board. Only two: the third side place on a 1.8 m sole has the helm seat, the board, the ice box or a catch tub in it
            'jigZ': [[1, round(XM - 1.60, 3)], [-1, round(XM - 2.55, 3)]],
            'kit': kit_places(G)}


# ---------- the checks against the tables, the data and the rules ----------
def check():
    out = []; xs = [XA + (XF - XA) * i / 400 for i in range(401)]
    def area(x, wl):
        s = [(y, z) for y, z, _, _ in section(x)]; a = 0.0
        for (y0, z0), (y1, z1) in zip(s, s[1:]):
            za, zb = min(z0, wl), min(z1, wl)
            if z1 > z0 and za < wl: a += (y0 + y1) / 2 * (zb - za)
        return 2 * a
    vol = lambda wl: sum((area(xs[i], wl) + area(xs[i + 1], wl)) / 2 * (xs[i + 1] - xs[i]) for i in range(400)); v, vd = vol(WL) * 1.025, vol(WLD) * 1.025
    # (valg 18 A: disp is the empty boat; over 5 % off is a form to be drawn again, not a waterline to be moved)
    out.append(('deplasement %.2f t ved den tomme båtens vannlinje (%.2f m over kjølen) mot %.1f t i VESSELS; tegningens lastede vannlinje %.2f gir %.2f t (%.1f t om bord)' % (v, WL, DISP, WLD, vd, vd - v), abs(v - DISP) / DISP < 0.05))
    loa = XF - x_of(XA, zs(XA)); out.append(('lengde over alt %.2f m (hekken til stevnens topp; baugrulla til %.2f) mot %.1f' % (loa, 7.96 + 0.035, L), abs(loa - L) / L < 0.01))
    mb = max(hbs(x) for x in xs[::4]) + 0.026; out.append(('største bredde %.2f m (over dekkskanten) mot %.1f' % (2 * mb, BEAM), abs(2 * mb - BEAM) / BEAM < 0.03))
    kz = min(kb(x) for x in xs if x >= X_KA); out.append(('dypgang %.2f m med kjølen tom, %.2f lastet (skoen %.3f under) mot %.1f' % (WL - kz, WLD - kz, 0.006, DRAFT), abs(WLD - kz - DRAFT) < 0.02 and abs(WL - kz - DRAFT) / DRAFT < 0.05))
    out.append(('fribord midtskips %.2f m, ved stevnen %.2f, akter %.2f; cockpitdørken %.2f over vannet (tom)' % (zs(XM) - WL, zs(XF) - WL, zs(XA) - WL, ZC - WL), ZC - WL > 0.3))
    wz, lz = white_z(), lamp_z(); out.append(('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (wz - lz), wz - lz >= 1.0))
    hs, hw = lz - zs(LAMP_X), wz - zs(MASTX); out.append(('sidelanternene %.2f m over skroget, den hvite %.2f (vedlegg I 2(g): sidene høyst tre firedeler så høyt, %.2f)' % (hs, hw, 0.75 * hw), hs <= 0.75 * hw))
    px, py = pole_foot(); out.append(('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel (båten har mast)' % math.hypot(MASTX - px, py), math.hypot(MASTX - px, py) > 1.0 and wz > zg(px) + 0.96))
    tip = PROP[2] + PR; low = PROP[2] - PR
    out.append(('propellen: %.2f m klaring til skroget over, %.2f til skoen under, %.2f til kjølen forut, %.2f til roret akter' % (zr(PROP[0]) - tip, low - 0.042, X_KA - PROP[0] - 0.06, PROP[0] - 0.06 - RX), zr(PROP[0]) - tip > 0.08 and low - 0.042 > 0.05 and X_KA - PROP[0] - 0.06 > 0.1 and PROP[0] - 0.06 - RX > 0.1))
    out.append(('styreplassen: %.2f m under taket over dørken der skipperen står (brotest: 1.8 for den som står)' % (HTZ - ZC), HTZ - ZC >= 1.8))
    ey = ZC + 1.65; out.append(('øyet %.2f m over vindskjermens fot, %.2f under taket' % (ey - ttop(WSX, 0), HTZ - ey), ey - ttop(WSX, 0) > 0.2 and HTZ - ey > 0.15))
    out.append(('sløyebordet %.2f m over dørken, ytterkanten %.2f m utenfor ripa (vessel3d: bredden ±5 %%)' % (gut_top() - ZC, 0.03), 0.8 <= gut_top() - ZC <= 0.95))
    kc, gap = kit_clear(); out.append(('fiskekarene %.3f og %.3f m innenfor den runde foringen, iskassa %.3f; %.3f m mellom karene (tilbakemelding #129: minst 0,02)' % (kc[0], kc[1], kc[2], gap), min(kc) >= 0.02 and gap >= 0.015))
    lo = WL - (WLD - 0.36); out.append(('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % lo, lo >= 0.30))
    lad = LAD - 0.115 - 0.0125 - STERN[0]; sig = min(zs(x) - MARKS[3] - paint_line(x, Z_BT) for x in MARKS[:2])
    out.append(('merket %.0f cm høye bokstaver (§ 23: 15), kallesignalet %.1f; stripa fire ganger så lang som den er høy (%.2f, %.2f); merket %.2f m over vannlinjestripa; leideren %.2f m utenfor navnet på hekken' % (75 * (MARKS[3] - MARKS[2]), 75 * (CALLS[3] - CALLS[2]), (MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2]), (CALLS[1] - CALLS[0]) / (CALLS[3] - CALLS[2]), sig, lad),
                75 * (MARKS[3] - MARKS[2]) > 15 and abs((MARKS[1] - MARKS[0]) / (MARKS[3] - MARKS[2]) - 4) < 0.1 and abs((CALLS[1] - CALLS[0]) / (CALLS[3] - CALLS[2]) - 4) < 0.1 and CALLS[1] < MARKS[0] - 0.4 and sig > 0.05 and lad > 0.05))
    for s, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + s)
    return all(o for _, o in out)


SHOTS = [('bow3q', (14.5, -7.5, 3.4), (3.9, 0, 2.1), 40), ('stern3q', (-6.0, 6.5, 4.0), (3.4, 0, 2.1), 35), ('side', (3.9, 16, 2.2), (3.9, 0, 2.1), 35),
         ('above', (9.0, -6.0, 8.4), (3.5, 0, 1.8), 35), ('cockpit', (-2.2, -2.6, 4.4), (2.4, 0, 1.8), 35), ('bow', (13.0, -2.5, 2.6), (4.0, 0, 2.2), 40)]
EYE = (SKIP[0], SKIP[1], ZC + 1.65)
CLOSE = [('c_helm', (2.6, -0.2, 3.1), (3.5, -0.75, 2.45), 30, False, False), ('c_screen', (4.8, -2.2, 3.0), (3.7, -0.6, 3.0), 30, False, False),
         ('c_stern', (-2.2, -1.6, 1.9), (0.1, 0, 1.6), 30, True, False), ('c_bow', (9.0, -1.4, 3.1), (7.6, 0, 2.5), 30, False, False),
         ('c_aperture', (0.8, -2.6, 0.4), (0.8, 0, 0.45), 30, False, False), ('c_work', (1.0, 0.0, 3.6), (1.9, 0.2, 1.8), 28, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'sn26', WL, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'snekke', 'name': 'Plastsnekke 26 fot', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'snekke26.glb', os.path.join(ROOT, 'src', 'data', 'boat-snekke26.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-snekke26-side.b64'), 3.9, 2.0, 9.5), dry='dry' in sys.argv, mid=middle, samples=128, shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)))


if __name__ == '__main__':
    main()
