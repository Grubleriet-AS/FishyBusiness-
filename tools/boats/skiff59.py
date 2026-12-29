"""The skiff: an open 5.9 m aluminium plate boat with a centre console and a 60 hp outboard, the cheapest boat in the game.

Rebuilt 31.10.2026 after the pilot boat's way of working (docs/skipsmodeller/skiff-grunnlag.md, sulebas-bygging.md; Jonas: «Løft den
til samme nivå og arbeidsmåte som pilotbåten», «En mye mer detaljert modell enn vi har i dag»). The lines are the old script's tables,
measured on the general arrangement of a 5.9 m plate boat (stations 700 mm apart, 93.9 px/m; the drawing is not in the repository):
length 5.9 m, beam 2.45 m, depth 1.17 m, draft 0.3 m, deadrise 10.5 degrees at the transom. Painted white with a navy boot stripe and
a grey bottom (Jonas' choice; paint zones 1 and 2). No photograph of the boat exists here; check() compares the model with the
tables, the game's data and the rules for the lanterns.

The hull is ONE surface: both sides, the keel line, the transom with its notch for the outboard, the pods each side of it, the gunwale
tops, the inner liner with the side pockets, the bench and the splash well, the sole, the casting deck and the bow deck share their
points (Mesh). Openings are real holes: the hatches in their gutters, the side pockets, the rod holders, the bilge pump's outlet and
the tank's vent. Nothing lies in the plane of anything else: what stands on a deck has no bottom and its feet a few mm into it.
The fittings other boats can use are in fittings.py (the cleat, the lanterns, the bow roller, the hatch lid, the tread plate, the
lining of a hole, the outboard).

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026). The wheel and the throttle
are drawn by the game (render_only() draws them for the renders); the outboard and its propeller are parts of their own (they turn),
and the console's screens are anchors (skiff.scr) where the game draws its live plotter, gauges and VHF (Jonas 31.10.2026).

    pip install bpy==4.5.4   (Python 3.11)
    python3 tools/boats/skiff59.py            -> src/data/boat-skiff59.b64 (+ the side picture), renders in tools/boats/out/
    python3 tools/boats/skiff59.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3 tools/boats/skiff59.py check      -> the checks against the tables and the data only

Frame: x forward from the after end of the transom pods, y to port, z up from the keel at the transom; the waterline is z = 0.30."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import bpyutil
import fittings as F
from skitt import Skitt
from mathutils import noise

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 5.9; BEAM = 2.45; DISP = 1.0                     # VESSELS.skiff
# the waterline of the empty boat (OB5 09.11.2026, valg 18 A in docs/planer/om-bord.md: disp is the empty boat): the drawing's 0.30 gave
# 1.60 t, a loaded line (hull, motor, fuel, two men, 350 kg of fish and ice); 1.0 t floats her at 0.23. The form is the drawing's and is
# not changed; the bottom paint and the boot stripe stay where the drawing has them (Z_BOT, Z_BT), so the paint shows above the water
# when she is light, as on a real boat
WL = 0.23; XT = 0.60; XF = 5.80; XM = 3.0            # the waterline, the transom, the stem's top, the game's origin
Z_SOLE = 0.45; Z_CAST = 0.82; X_CAST = 4.08; X_BOW = 5.35; GW = 0.19; ZP = 0.62
YP = 0.34                                            # the pods' inner sides, the notch's half width
ZN = 0.70                                            # the notch's top, where the outboard clamps (25 in shaft)
ZWF = 0.56                                           # the splash well's floor, under the notch
XTT = XT + 0.20                                      # the transom top's inner edge
XW1 = 0.88                                           # the splash well's fore wall
XB1 = 1.10; Z_BENCH = 0.90                           # the bench's fore face and its top
PX0, PX1, PZ0, PZ1 = 1.30, 3.70, 0.60, 0.80          # the side pockets in the liner
Z_BOT = 0.34; Z_BT = 0.40                            # the grey bottom paint to 0.34, the navy boot stripe to 0.40, amidships (x 3.0)
SLB = 0.015                                          # the paint lines rise 15 mm a metre forward (they follow the sheer, planliste kap. 29)
PL = 0.004                                           # the plating's thickness (for the checks)


# ---------- the measured lines (metres; the general arrangement, the old script) ----------
KEEL = [(0.0, 0.0), (4.0, 0.0), (4.66, 0.04), (4.92, 0.11), (5.19, 0.21), (5.40, 0.35), (5.62, 0.56), (5.70, 0.74), (5.75, 0.88), (XF, 1.15)]
SHEER = [(0.0, 1.06), (3.0, 1.09), (5.0, 1.13), (XF, 1.15)]
HBS = [(0.0, 1.17), (0.6, 1.20), (2.5, 1.21), (3.55, 1.15), (4.08, 1.08), (4.61, 0.92), (5.14, 0.71), (5.46, 0.52), (5.73, 0.20), (XF, 0.0)]
HBC = [(0.0, 1.04), (2.5, 1.07), (3.5, 1.01), (4.1, 0.90), (4.6, 0.72), (5.0, 0.52), (5.3, 0.33), (5.55, 0.12), (5.68, 0.0), (XF, 0.0)]
ZC = [(0.0, 0.20), (2.0, 0.22), (3.0, 0.27), (4.08, 0.38), (4.6, 0.47), (5.19, 0.61), (5.5, 0.70), (5.68, 0.76), (XF, 1.15)]
def zk(x): return interp(KEEL, x)
def zs(x): return interp(SHEER, x)
def hbs(x): return max(0.0, interp(HBS, x))
def hbc(x): return max(0.0, interp(HBC, x))
def zc(x): return max(interp(ZC, x), zk(x))
def cf(x): return 0.05 * min(1.0, hbc(x) / 0.25)          # the chine flat (the reversed chine, a spray rail), narrowing into the stem
def yi(x): return max(0.05, hbs(x) - GW)                   # the inside edge of the gunwale, and the liner under it
YIT = yi(XTT)
def y4(x): return YP if x <= XT else YP * hbc(x) / hbc(XT)    # the bottom's column that is the pods' inner side aft of the transom

BI_F = [0.0, 0.25, 0.5, 0.75, 1.0]; BO_F = [0.12, 0.25, 0.38, 0.5, 0.62, 0.74, 0.86, 1.0]
BI_C = [0.0, 1.0]; BO_C = [0.5, 1.0]
def idx(fine):
    nb = len(BI_F if fine else BI_C); ich = nb + len(BO_F if fine else BO_C) - 1
    return nb - 1, ich, ich + 1, ich + 1 + (4 if fine else 3)      # the pods' column, the chine, the chine flat's edge, ZP

def dish(x):
    """how far the side's plate is drawn in between two frames by the welds inside (3 mm), so the light along her side is not dead even"""
    F_ = (0.60,) + FRAMES[:5] + (4.33, 5.02, 5.60)
    for a, b in zip(F_, F_[1:]):
        if a < x < b: return 0.0032 * math.sin(math.pi * (x - a) / (b - a)) ** 2 * ss(5.6, 4.9, x)
    return 0.0

def section(x, fine=True):
    """the half-section at station x as (y, z), from the keel: the bottom plate straight to the chine (a column at the pods' inner
    side), the chine flat, the topsides straight to the sheer with rows on the paint lines and on the pods' top; the counts never
    change, so points collapse where a band is empty (the bow)"""
    k = zk(x); c = zc(x); h = hbc(x); s = zs(x); H = hbs(x); a = min(y4(x), h)
    BI, BO = (BI_F, BO_F) if fine else (BI_C, BO_C)
    bz = lambda y: k + (c - k) * (y / h) if h > 1e-6 else k
    pts = [(a * f, bz(a * f)) for f in BI] + [(a + (h - a) * f, bz(a + (h - a) * f)) for f in BO]
    y0 = h + cf(x); z0 = min(c + 0.006, s); pts.append((y0, z0))
    # the rows up the topsides: at the pods fixed heights (the paint lines, the pods' top), forward of them even steps from the chine to
    # the sheer, blended over a metre (the paint lines are cut in afterwards: build(), bisect_plane)
    zl = [Z_BOT, Z_BT, 0.51, ZP] if fine else [Z_BOT, Z_BT, ZP]
    NT = (8 if Q == 2 else 4) if fine else 2; zb = max(ZP, z0); nr = len(zl) + NT
    zl += [zb + (s - zb) * i / NT for i in range(1, NT + 1)]
    w = ss(XT, XT + 1.0, x)
    for i, z in enumerate(zl):
        ze = z0 + (s - z0) * (i + 1) / nr
        zz = min(max(z * (1 - w) + ze * w, z0), s); t = (zz - z0) / (s - z0) if s - z0 > 1e-6 else 1.0
        pts.append((y0 + (H - y0) * t - (dish(x) * math.sin(math.pi * t) if fine else 0.0), zz))
    return pts

def y_at(x, z):
    """the half-breadth of the outside at station x and height z"""
    s = section(x)
    if z <= s[0][1]: return 0.0
    for a, b in zip(s, s[1:]):
        if a[1] <= z <= b[1] and b[1] > a[1]: return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
    return s[-1][0]

def bot_z(x, y):
    """the bottom's height under (x, y) (from the keel to the chine)"""
    h = hbc(x); k = zk(x); c = zc(x)
    return k + (c - k) * min(1.0, y / h) if h > 1e-6 else k


# ---------- the places that need stations of their own ----------
HATCH_SOLE = (3.30, 3.92, -0.32, 0.32)
HATCH_BIG = (4.16, 4.76, -0.58, 0.58)
HATCH_SMALL = (4.84, 5.26, -0.28, 0.28)
HATCH_BOW = (5.40, 5.62, -0.16, 0.16)
LID_P = (XTT + 0.04, XB1 - 0.03, 0.40, 0.96)          # the bench's lids each side of the well (port; starboard mirrored)
RODS = (1.15, 1.55)                                   # the flush rod holders in the gunwales, both sides
HOLES = [(-1, 1.24, 0.72, 0.013, 'bilge'), (-1, 1.47, 0.90, 0.008, 'vent'), (1, 1.72, 0.47, 0.018, 'scup'), (-1, 1.72, 0.47, 0.018, 'scup')]   # the hull's holes: side, x, z (the row it falls in), radius, kind
def _cell(xc, w=0.035): return [xc - w, xc + w]
SPECIAL = [XT, XT + 0.05, XTT, XW1, XB1, PX0, PX1, X_CAST, X_BOW, XTT + 0.04, XB1 - 0.03] + [v for h in (HATCH_SOLE, HATCH_BIG, HATCH_SMALL, HATCH_BOW) for v in h[:2]] + \
          [v for x in RODS for v in _cell(x, 0.04)] + [v for h in HOLES for v in _cell(h[1])]

def stations(fine=True):
    """the stations, denser near (5 cm) than in the middle version (15 cm); none of the even ones inside a hole's cell"""
    if fine:
        st = 0.05 if Q == 2 else 0.15
        xs = ([0.0, 0.15, 0.3, 0.45] if Q == 2 else [0.0, 0.3]) + [XT + st * i for i in range(1, int(round(4.90 / st)))] + [5.55, 5.6, 5.64, 5.68, 5.71, 5.74, 5.76, 5.78, 5.79, XF]
        sp = [x for x in SPECIAL]; cell = [(c - 0.036, c + 0.036) for c in [h[1] for h in HOLES]] + [(x - 0.041, x + 0.041) for x in RODS]
        xs = [x for x in xs if not any(a < x < b for a, b in cell)]
    else:
        xs = [0.0, 0.3, 1.5, 2.0, 2.5, 3.0, 3.5, 4.6, 5.0, 5.6, 5.72, XF]; sp = [XT, XTT, XW1, XB1, X_CAST, X_BOW]
    xs = [x for x in xs if all(abs(x - s) > 0.012 for s in sp)] + sp
    return sorted(set(round(x, 5) for x in xs if 0.0 <= x <= XF))


C = {}
def colours():
    """bare 5083 plate, gone grey in the salt (third version, 28.12.2026: she was white and read as plastic). The paint zones: 1 the
    topsides, 2 the boot stripe and the strake along her side, 3 the console, the bench and the inside, 4 the floor, the rail and the
    pods. What is bolted on, the rubber, the welded tube and the bottom paint are no zone and keep their own colour"""
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('bottom', (0.095, 0.105, 0.115), 0.2); w('boot', (0.05, 0.15, 0.33), 0.5, 2); w('hull', (0.495, 0.510, 0.527), 0.60, 1, 0.5); w('strake', (0.545, 0.560, 0.578), 0.62, 2, 0.5)
    w('ghost', (0.430, 0.445, 0.463), 0.45, 1, 0.5); w('scr1', (0.625, 0.640, 0.658), 0.7, 1, 0.5)
    w('gun', (0.580, 0.596, 0.612), 0.5, 4, 0.5); w('floor', (0.485, 0.500, 0.517), 0.42, 4, 0.5); w('loz', (0.710, 0.725, 0.742), 0.66, 4, 0.5)
    w('inner', (0.545, 0.560, 0.578), 0.4, 3, 0.5); w('rib', (0.600, 0.615, 0.632), 0.5, 3, 0.5); w('box', (0.565, 0.580, 0.598), 0.56, 3, 0.5)
    for z in range(5): w('bead%d' % z, (0.70, 0.715, 0.73), 0.7, z, 0.5); w('brush%d' % z, (0.585, 0.605, 0.625), 0.66, z, 0.5)
    w('rub', (0.045, 0.045, 0.05), 0.3); w('pe', (0.90, 0.90, 0.87), 0.4); w('pad', (0.055, 0.055, 0.06), 0.15); w('grip', (0.05, 0.05, 0.055), 0.1)
    w('gutter', (0.13, 0.14, 0.15), 0.2); w('alu', (0.565, 0.580, 0.598), 0.62, 0, 0.7)
    w('steel', (0.78, 0.80, 0.82), 0.85, 0, 0.8); w('chrome', (0.86, 0.87, 0.89), 0.95, 0, 0.9); w('dark', (0.06, 0.06, 0.07), 0.2)
    w('frame', (0.05, 0.05, 0.055), 0.45); w('dash', (0.075, 0.078, 0.085), 0.35); w('screen', (0.03, 0.05, 0.07), 0.9); w('cush', (0.085, 0.085, 0.095), 0.3); w('cush2', (0.24, 0.25, 0.27), 0.3)
    w('motor', (0.12, 0.12, 0.13), 0.65); w('motor2', (0.55, 0.57, 0.60), 0.5); w('leg', (0.14, 0.14, 0.15), 0.55); w('rubber', (0.04, 0.04, 0.05), 0.2)
    w('prop', (0.70, 0.72, 0.75), 0.8, 0, 0.8); w('anode', (0.55, 0.56, 0.55), 0.2); w('brass', (0.60, 0.48, 0.24), 0.6, 0, 0.7)
    w('nylon', (0.10, 0.10, 0.11), 0.35); w('switch', (0.20, 0.21, 0.22), 0.4); w('red', (0.70, 0.07, 0.05), 0.45); w('hose', (0.10, 0.30, 0.52), 0.35); w('yellow', (0.86, 0.62, 0.08), 0.4)
    w('lred', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lgreen', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lwhite', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5)
    C['glass'] = mat('glass', (0.25, 0.32, 0.36), 0.95)

def side_mat(p, x=None):
    """the hull's paint at a point (or at height p, amidships unless x is given): the bottom, the boot stripe or the topsides"""
    if hasattr(p, 'z'): z, x = p.z, p.x
    else: z = p
    d = SLB * ((x if x is not None else 3.0) - 3.0)
    return C['bottom'] if z < Z_BOT + d - 1e-4 else C['boot'] if z < Z_BT + d - 1e-4 else C['hull']


# ---------- the wear: per corner, so it runs across faces; the fourth number is the shade a painted face keeps (PSH) ----------
def n3(x, y, z=0.0): return noise.noise(V((x, y, z)))
def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def hsh(k): return math.modf(abs(math.sin(k * 12.9898 + 4.1) * 43758.5453))[0]
def toward(m, rgb, k):
    base = m['rgb']; return [1 + (rgb[i] / max(base[i], 1e-3) - 1) * k for i in range(3)]

def metal(x, y, z, a=1.0):
    """bare plate: clouds of oxide in two sizes, the mill's grain along her, pale salt bloom, a breath of warm and cold"""
    c = 0.17 * n3(x * 1.3, y * 1.1, z * 2.3) + 0.12 * n3(x * 4.1 + 7, y * 4.3, z * 6.1) + 0.07 * n3(x * 2.3, y * 11.0 + 3, z * 15.0)
    c += 0.10 * ss(0.12, 0.50, n3(x * 2.7 + 20, y * 2.9, z * 4.9)); h = 0.05 * n3(x * 0.9, y * 0.9 + 40, z * 1.7)
    v = 1 + a * c; return [v * (1 + h), v, v * (1 - h)]

OUTS = [(1.24, 0.72, -1), (1.72, 0.47, 1), (1.72, 0.47, -1)]                # what drips down her side: x, z, side
def runs(x, z, side):
    r = 0.0
    for xo, zo, sd in OUTS:
        if sd == side and z < zo + 0.01: r = max(r, ss(0.020 + (zo - z) * 0.05, 0.004, abs(x - xo)) * ss(WL, WL + 0.1, z))
    return r

def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1
    if nm in ('hull', 'ghost', 'bead1', 'brush1', 'scr1', 'strake', 'bead2'):
        xs_ = min(max(x, 0.0), XF); up = zs(xs_) - z; c = metal(x, y, z, 1.0 if nm == 'hull' else 0.6)
        g = 0.90 + 0.13 * ss(0.65, 0.05, up)                                                       # the flare looks down at the dark sea
        grime = 0.20 * ss(0.14, 0.0, z - Z_BT - SLB * (x - 3.0)) * (0.6 + 0.4 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0)))         # over the boot stripe
        black = 0.16 * ss(0.10, 0.05, up)                                                         # rubber blacking under the fender
        scuff = (0.04 if Q == 2 else 0.12) * ss(0.12, 0.55, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.28, 0.0, abs(z - 0.66))
        gut = (0.30 * ss(0.42, 0.05, abs(x - 2.6)) * ss(0.65, 0.05, up) if side > 0 else 0.22 * ss(0.62, 0.05, abs(x - 3.1)) * ss(0.55, 0.02, up)) * ss(-0.15, 0.40, n3(x * 13.0, z * 1.3, side * 5.0)) * (0.45 if Q == 2 else 1.0)   # (near, the runs themselves are dirt()'s) under the gutting board and the hauling place
        rn = (0.08 if Q == 2 else 0.34) * runs(x, z, side); f = g * (1 - grime) * (1 - black) * (1 - scuff) * (1 - gut) * (1 - rn)
        if nm == 'hull':          # the plate is washed and rubbed bright where the lettering is stuck on, so it reads, in the same ink on both sides
            cl = 0.9 * lettered(x, up); f += (1.10 - f) * cl
        c = [c[0] * f * (1 + 0.10 * gut), c[1] * f, c[2] * f * (1 - 0.14 * gut - 0.05 * grime)]
        if nm == 'strake': rb = 0.12 * ss(0.05, 0.45, n3(x * 7.0, side * 4.0, 2.0)); c = [q * (1 + rb) for q in c]
        return c + [(0.97 + 0.03 * ss(0.5, 0.05, up)) * (1 - 0.55 * grime) * (1 - 0.6 * black) * (1 - 0.5 * scuff) * (1 - 0.4 * gut) * (1 - 0.6 * rn)]
    if nm == 'boot':
        v = 0.94 + 0.16 * n3(x * 4.0, z * 9.0, side) - 0.12 * ss(WL + 0.08, WL - 0.02, z); v *= 1 - 0.25 * runs(x, z, side); return [v, v, v, min(1.0, v)]
    if nm in ('bottom', 'bead0', 'brush0'):
        v = 0.95 + 0.35 * n3(x * 2.5, z * 6.0, y * 2.0)
        g = ss(WL - 0.07, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.35 + 0.65 * ss(4.5, 1.0, x)) if nm == 'bottom' else 0.0   # weed at the waterline
        return [v * (1 + 0.15 * g), v * (1 + 0.55 * g), v * (1 - 0.10 * g)]
    if nm in ('floor', 'loz', 'gun', 'bead4', 'brush4'):
        c = metal(x, y, z, 1.1 if nm != 'loz' else 0.6); f = 1.0; w_ = 0.0
        if z < Z_SOLE + 0.1:                                                                       # the floor: trodden bright where they stand and go, dirt in the corners
            for (a, b, r) in ((1.58, 0.0, 0.42), (2.55, 0.52, 0.40), (3.05, -0.50, 0.60), (2.2, -0.62, 0.5), (3.6, -0.40, 0.5)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, (y - b) * 1.2)))
            e = min(abs(yi(min(x, 5.3)) - abs(y)), abs(x - XB1), abs(x - X_CAST)); f = 0.80 + 0.12 * ss(0.0, 0.14, e) + 0.14 * w_
            f *= 1 - 0.22 * ss(0.5, 0.05, math.hypot(x - 2.6, y - 0.62)) * ss(-0.1, 0.4, n3(x * 9, y * 9, 1.0))                # by the gutting board
        elif abs(z - Z_CAST) < 0.05: e = min(abs(yi(min(x, 5.3)) - abs(y)), abs(x - X_BOW)); f = 0.86 + 0.14 * ss(0.0, 0.16, e)
        elif abs(z - ZP) < 0.05 and x < XT + 0.01: f = 0.82 + 0.14 * ss(0.30, 0.05, abs(x - 0.32)); f *= 1 - 0.14 * ss(0.10, 0.0, XT - x)
        elif nm != 'loz':                                                                         # the rail's top: rubbed bright by lines and nets to starboard, stained by the board
            f = 0.93 + 0.12 * (ss(0.7, 0.1, abs(x - 3.1)) if side < 0 else 0.0) + 0.08 * (ss(0.4, 0.05, abs(x - 1.32)) if side < 0 else 0.0) - 0.20 * (ss(0.42, 0.25, abs(x - 2.6)) * ss(-0.2, 0.4, n3(x * 9, y * 9, 2.0)) if side > 0 else 0.0)
        if nm == 'loz': f = 0.86 + 0.22 * w_ + 0.30 * (f - 0.86)
        psh = (0.80 + 0.12 * ss(0.8, 1.0, f)) if nm == 'floor' else min(1.0, 0.92 + 0.3 * (f - 0.9)); return [c[0] * f, c[1] * f, c[2] * f, psh]
    if nm in ('inner', 'rib', 'box', 'bead3', 'brush3'):
        c = metal(x, y, z, 1.0 if nm != 'rib' else 0.7); lo = ss(Z_SOLE + 0.20, Z_SOLE, z) if z < Z_CAST else 0.0
        f = (1 - 0.20 * lo) * (1 - 0.10 * ss(0.1, 0.5, n3(x * 13.0, y * 2.0, z * 1.6)) * ss(1.1, 0.7, z))                       # dirt at the floor, runs down the sides
        if nm == 'box': f *= 1 + 0.06 * ss(0.9, 1.3, z) - 0.10 * ss(0.10, 0.45, n3(x * 6.0, y * 6.0, z * 3.0)) * ss(0.75, 0.55, z)   # scuffed by boots low down
        return [c[0] * f, c[1] * f, c[2] * f, 0.96 - 0.14 * lo]
    if nm in ('alu', 'steel'):
        v = 0.95 + 0.18 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'pe':                                                                                # the gutting board: cut, scrubbed, never quite clean again
        st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); t = toward(m, (0.60, 0.36, 0.30), 0.55 * st); return [q * v for q in t]
    if nm in ('rub', 'pad', 'grip'):
        v = 1.0 + 0.9 * ss(0.05, 0.5, n3(x * 5.0, y * 5.0, z * 9.0)) * (1 if nm != 'pad' else 0.4); return [v, v, v]                 # chalked by salt and quays
    if nm in ('motor', 'leg'):
        v = 0.95 + 0.08 * n3(x * 6.0, y * 6.0, z * 6.0)
        if z < WL + 0.05: return toward(m, (0.25, 0.27, 0.22), 0.6 * ss(WL + 0.05, WL - 0.1, z))   # growth on the leg
        return [v, v, v]
    return None

def tint(o, f=wear):
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.loops.layers.float_color.new('TINT'); psh = bm.loops.layers.float_color.new('PSH'); mats = [s.material for s in o.material_slots]
    for fc in bm.faces:
        m = mats[fc.material_index]; fc.normal_update()
        for l in fc.loops:
            t = f(l.vert.co, m, fc.normal) or [1.0, 1.0, 1.0]; k = max(0.5, min(1.0, t[3])) if len(t) > 3 else 1.0
            l[lay] = (t[0], t[1], t[2], 1.0); l[psh] = (k, k, k, 1.0)
    bm.to_mesh(o.data); bm.free(); return o


# ---------- plate work: faces that carry a shade of their own, and the weld ----------
Q = 2                                                 # the level being built: 2 near, 1 middle, 0 far
class Sheet(Acc):
    """an Acc whose points carry a shade (kk at the time they are made), so a weld is a row of beads and a lozenge a glint; done() gives
    each corner its wear times that (TINT) and its shade under paint (PSH)"""
    def __init__(s, name): super().__init__(name); s.k = s.bm.verts.layers.float.new('K'); s.kk = 1.0
    def v(s, p): q = s.bm.verts.new(p); q[s.k] = s.kk; return q
    def done(s, angle=35):
        if not len(s.bm.faces): s.bm.free(); return None
        T = s.bm.loops.layers.float_color.new('TINT'); S = s.bm.loops.layers.float_color.new('PSH')
        for fc in s.bm.faces:
            m = s.mats[fc.material_index]; fc.normal_update(); nn = fc.normal
            for l in fc.loops:
                t = wear(l.vert.co, m, nn) or [1.0, 1.0, 1.0]; k = l.vert[s.k]; h = max(0.5, min(1.0, (t[3] if len(t) > 3 else 1.0) * min(1.0, k)))
                l[T] = (t[0] * k, t[1] * k, t[2] * k, 1.0); l[S] = (h, h, h, 1.0)
        s.bm.verts.layers.float.remove(s.k); return shade(obj_from_bm(s.name, s.bm, s.mats), angle)

def even(pts, step):
    """a line of points stepped evenly, its corners kept"""
    P = [V(p) for p in pts]; out = [P[0]]
    for a, b in zip(P, P[1:]):
        k = max(1, int(round((b - a).length / step))); out += [a + (b - a) * (i / k) for i in range(1, k + 1)]
    return out

def bead(A, pts, n, m, w=0.013, h=0.004, step=0.019, halo=0.0, mh=None):
    """a weld along pts on a surface whose way out is n (one, or one a point): a low ridge of overlapping beads, each light on its crown
    and dark where it meets the next; halo: the band beside it brushed clean, half its width"""
    if Q < 2: return
    P = [V(p) for p in pts]; N = [V(q).normalized() for q in n] if isinstance(n, list) else [V(n).normalized()] * len(P); X = []
    for i in range(len(P) - 1):
        k = max(1, int(round((P[i + 1] - P[i]).length / step)))
        for j in range(k): t = j / k; X.append((P[i].lerp(P[i + 1], t), N[i].lerp(N[i + 1], t).normalized()))
    X.append((P[-1], N[-1])); last = None; lh = None
    for i, (p, q) in enumerate(X):
        d = (X[min(i + 1, len(X) - 1)][0] - X[max(i - 1, 0)][0]).normalized(); s = d.cross(q).normalized(); r = 0.5 + 0.5 * (i % 2); j_ = 0.9 + 0.2 * hsh(i * 1.7 + p.x)
        A.kk = 0.80 + 0.10 * r; a = A.v(p + s * (w / 2) * j_ - q * 0.0006); c = A.v(p - s * (w / 2) * j_ - q * 0.0006); A.kk = 0.86 + 0.22 * r; b = A.v(p + q * h * (0.75 + 0.25 * r))
        if last: A.f([last[0], a, b, last[1]], m, q + s * 0.3); A.f([last[1], b, c, last[2]], m, q - s * 0.3)
        last = (a, b, c)
        if halo and i % 4 == 0 or halo and i == len(X) - 1:
            A.kk = 0.97 + 0.08 * hsh(i * 3.1 + p.y); e = [A.v(p + s * u + q * 0.0008) for u in (halo, 0.0, -halo)]
            if lh: A.f([lh[0], e[0], e[1], lh[1]], mh or m, q); A.f([lh[1], e[1], e[2], lh[2]], mh or m, q)
            lh = e
    A.kk = 1.0

def bend(pts, r=0.05, n=4):
    """a tube's line with its corners bent to the radius r"""
    P = [V(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u = (a - b); w = (c - b); q = min(r, u.length * 0.45, w.length * 0.45); u.normalize(); w.normalize(); s = b + u * q; e = b + w * q
        out += [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in [k / n for k in range(n + 1)]]
    return out + [P[-1]]

def tubes(A, pts, r, m, seg=8): F.pipe(A, pts, r, m, seg if Q == 2 else 5)
def post(A, foot, top, r, m, n=(0, 0, 1)):
    """an upright tube welded to a plate: the tube and the weld round its foot"""
    foot = V(foot); n = V(n).normalized(); acyl(A, foot - n * 0.002, top, r, lambda z: m, seg=8 if Q == 2 else 5, cap=False)
    if Q == 2: acyl(A, foot - n * 0.002, foot + n * 0.005, r + 0.006, lambda z: C['bead0'], seg=10, r1=r + 0.001, cap=False)

def lozenges(A, x0, x1, y0, y1, z, inside=lambda x, y: True, pitch=0.048, L_=0.031, w=0.0095, h=0.0016):
    """tread plate: raised lozenges crossed in a checker, each a facet a little proud of the plate, brighter than it where boots go"""
    if Q < 2: return
    nx = int((x1 - x0) / pitch); ny = int((y1 - y0) / pitch)
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (i + 0.5) * pitch; y = y0 + (j + 0.5) * pitch
            if x > x1 - pitch * 0.3 or y > y1 - pitch * 0.3 or not inside(x, y): continue
            a = math.pi / 4 if (i + j) % 2 else -math.pi / 4; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); c = V((x, y, z + h)); A.kk = 0.90 + 0.20 * hsh(i * 7.3 + j * 3.1)
            t = V((0, 0, 0.10 if (i + j) % 2 else -0.10)) * w
            A.poly([c - d * (L_ / 2), c - s * (w / 2) + t, c + d * (L_ / 2), c + s * (w / 2) - t], C['loz'], (0, 0, 1))
    A.kk = 1.0


# ---------- one surface: a mesh whose faces share their points ----------
class Mesh:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.d = {}; s.mats = []; s.ix = {}; s.paint = s.bm.faces.layers.int.new('paint')
    def mi(s, m):
        if m.name not in s.ix: s.ix[m.name] = len(s.mats); s.mats.append(m)
        return s.ix[m.name]
    def v(s, p):
        if isinstance(p, bmesh.types.BMVert): return p
        k = (round(p[0], 5), round(p[1], 5), round(p[2], 5)); q = s.d.get(k)
        if q is None: q = s.bm.verts.new(V(p)); s.d[k] = q
        return q
    def f(s, pts, m, out=None, paint=False):
        vs = []
        for p in pts:
            q = s.v(p)
            if q not in vs: vs.append(q)
        if len(vs) < 3: return None
        try: fc = s.bm.faces.new(vs)
        except ValueError: return None
        fc.material_index = s.mi(m); fc[s.paint] = 1 if paint else 0
        if out is not None:
            fc.normal_update()
            if fc.normal.dot(V(out)) < 0: fc.normal_flip()
        return fc
    def strip(s, A, B, m, out, paint=False, skip=lambda i, j: False):
        """faces between rows of points: A[i][j] -> rows i, columns j"""
        for i in range(len(A) - 1):
            for j in range(len(A[i]) - 1):
                if not skip(i, j): s.f([A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]], m, out(i, j) if callable(out) else out, paint)
    def quad_hole(s, pts, r, m, out, seg=16, paint=False):
        """a quad (four corners) with a round hole in its middle: a ring of points round the centre in the quad's plane, joined to the
        corners in a fan; returns the centre, the normal and the ring's points"""
        cs = [s.v(p) for p in pts]; P = [v.co.copy() for v in cs]; c = sum(P, V()) / 4
        n = (P[2] - P[0]).cross(P[3] - P[1]); n.normalize()
        if n.dot(V(out)) < 0: n = -n
        e1 = P[1] - P[0]; e1 -= n * e1.dot(n); e1.normalize(); e2 = n.cross(e1)
        ring = [c + (e1 * math.cos(2 * math.pi * k / seg) + e2 * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]
        rv = [s.bm.verts.new(p) for p in ring]
        ang = [math.atan2((p - c).dot(e2), (p - c).dot(e1)) for p in P]; order = sorted(range(4), key=lambda i: ang[i])
        rank = {order[i]: i for i in range(4)}
        near = [rank[max(range(4), key=lambda i: (P[i] - c).normalized().dot((q - c).normalized()))] for q in ring]
        for k in range(seg):
            k1 = (k + 1) % seg; s.f([rv[k], rv[k1], cs[order[near[k]]]], m, n, paint)
            r0 = near[k]
            while r0 != near[k1]:
                r1 = (r0 + 1) % 4; s.f([cs[order[r0]], cs[order[r1]], rv[k1]], m, n, paint); r0 = r1
        return c, n, ring
    def done(s, angle=30):
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts[:], dist=1e-5)
        bmesh.ops.dissolve_degenerate(s.bm, edges=s.bm.edges[:], dist=1e-6)
        return shade(obj_from_bm(s.name, s.bm, s.mats), angle)


HOLE_AT = {}
def hull_shell(M, fine=True):
    """the outside (both sides, one surface over the keel), the pods, the transom with its notch, the transom top, the gunwale tops,
    the bow deck, the liner with the side pockets, the bench, the splash well, the sole, the casting deck and its face"""
    xs = stations(fine); S = {x: section(x, fine) for x in xs}; IC4, ICH, ICF, IZP = idx(fine)
    H = C['hull']
    def nrm(sec, j, sg):
        dy = sec[j + 1][0] - sec[j][0]; dz = sec[j + 1][1] - sec[j][1]
        return (0, sg * dz, -dy) if abs(dy) + abs(dz) > 1e-7 else (0, sg, 0)
    # the outside
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[a], S[b]
            for j in range(len(Sa) - 1):
                if b <= XT + 1e-6 and (j < IC4 or j >= IZP): continue
                q = [(a, sg * Sa[j][0], Sa[j][1]), (b, sg * Sb[j][0], Sb[j][1]), (b, sg * Sb[j + 1][0], Sb[j + 1][1]), (a, sg * Sa[j + 1][0], Sa[j + 1][1])]
                out = nrm(Sa, j, sg); hit = None
                if fine and j >= ICF:
                    for h in HOLES:
                        if h[0] == sg and abs(a - (h[1] - 0.035)) < 1e-4 and abs(b - (h[1] + 0.035)) < 1e-4 and (Sa[j][1] + Sb[j][1]) / 2 <= h[2] < (Sa[j + 1][1] + Sb[j + 1][1]) / 2: hit = h
                if hit: HOLE_AT[(hit[4], sg)] = M.quad_hole(q, hit[3], H, out, 12, True)
                else: M.f(q, H, out, True)
    # the pods: inner side, top (tread plate), aft end
    pods = [x for x in xs if x <= XT + 1e-6]
    for sg in (1, -1):
        for a, b in zip(pods, pods[1:]):
            M.f([(a, sg * YP, S[a][IC4][1]), (b, sg * YP, S[b][IC4][1]), (b, sg * YP, ZP), (a, sg * YP, ZP)], H, (0, -sg, 0), True)
        PT = [0.0, 0.33, 0.66, 1.0]
        top = [[(x, sg * (YP + (S[x][IZP][0] - YP) * f), ZP) for f in PT] for x in pods]
        M.strip(top, None, C['floor'], (0, 0, 1))
        end = [(0.0, sg * YP, S[0.0][IC4][1])] + [(0.0, sg * S[0.0][j][0], S[0.0][j][1]) for j in range(IC4 + 1, IZP + 1)] + [top[0][k] for k in (2, 1, 0)]
        M.f(end, H, (-1, 0, 0), True)
    # the transom: one plate round the notch (its points those of the hull, the pods, the transom top and the well it meets)
    St = S[XT]; Hs = hbs(XT); zt = zs(XT)
    TT = lambda x: [YP, (YP + YIT) / 2, YIT, YIT + 0.055, YIT + 0.135, hbs(x)]
    P = [(-St[j][0], St[j][1]) for j in range(IC4, 0, -1)] + [(St[j][0], St[j][1]) for j in range(0, IC4 + 1)]
    P += [(YP, ZP)] + [(YP + (St[IZP][0] - YP) * f, ZP) for f in (0.33, 0.66)] + [(St[j][0], St[j][1]) for j in range(IZP, len(St))]
    P += [(y, zt) for y in reversed(TT(XT)[:-1])] + [(YP, ZN), (0.0, ZN), (-YP, ZN)] + [(-y, zt) for y in TT(XT)[:-1]]
    P += [(-St[j][0], St[j][1]) for j in range(len(St) - 1, IZP - 1, -1)] + [(-(YP + (St[IZP][0] - YP) * f), ZP) for f in (0.66, 0.33)] + [(-YP, ZP)]
    M.f([(XT, y, z) for y, z in P], H, (-1, 0, 0), True)
    # the transom top each side of the notch, into the gunwale tops
    tts = [x for x in xs if XT - 1e-6 <= x <= XTT + 1e-6]
    for sg in (1, -1):
        M.strip([[(x, sg * y, zs(x)) for y in TT(x)] for x in tts], None, C['gun'], (0, 0, 1))
        # its inner face down to the bench
        M.f([(XTT, sg * YP, Z_BENCH), (XTT, sg * YIT, Z_BENCH), (XTT, sg * YIT, zs(XTT)), (XTT, sg * (YP + YIT) / 2, zs(XTT)), (XTT, sg * YP, zs(XTT))], C['inner'], (1, 0, 0))
    # the gunwale tops (with the rod holders' holes) and the bow deck
    gws = [x for x in xs if XTT - 1e-6 <= x <= X_BOW + 1e-6]
    GC = lambda x: [yi(x), yi(x) + 0.055, yi(x) + 0.135, hbs(x)]
    for sg in (1, -1):
        for a, b in zip(gws, gws[1:]):
            ga, gb = GC(a), GC(b)
            for j in range(3):
                q = [(a, sg * ga[j], zs(a)), (b, sg * gb[j], zs(b)), (b, sg * gb[j + 1], zs(b)), (a, sg * ga[j + 1], zs(a))]
                rod = [x for x in RODS if abs(a - (x - 0.04)) < 1e-4 and abs(b - (x + 0.04)) < 1e-4]
                if fine and rod and j == 1: HOLE_AT[('rod', rod[0], sg)] = M.quad_hole(q, 0.026, C['gun'], (0, 0, 1), 14)
                else: M.f(q, C['gun'], (0, 0, 1))
    bows = [x for x in xs if x >= X_BOW - 1e-6]; Hb = hbs(X_BOW); yb = yi(X_BOW)
    BC0 = [0.0, HATCH_BOW[3], yb, yb + 0.055, yb + 0.135, Hb]
    def BC(x):
        r = hbs(x) / Hb; out = []
        for k, c in enumerate(BC0): out.append(min(max(out[-1] if out else 0.0, c if k < 2 else c * r), hbs(x)))
        return out
    rows = [[(x, -y, zs(x)) for y in reversed(BC(x)[1:])] + [(x, y, zs(x)) for y in BC(x)] for x in bows]
    hb = HATCH_BOW
    M.strip(rows, None, C['gun'], (0, 0, 1), skip=lambda i, j: fine and hb[0] <= (bows[i] + bows[i + 1]) / 2 <= hb[1] and abs((rows[i][j][1] + rows[i][j + 1][1]) / 2) < hb[3])
    if fine: gutter(M, [x for x in bows if hb[0] - 1e-6 <= x <= hb[1] + 1e-6], hb[2], hb[3], zs, [-hb[3], 0.0, hb[3]])
    # the liner: from the floor (the bench, the sole, the casting deck) up to the gunwale's inner edge, with the side pockets
    def liner(x0, x1, floor):
        lx = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]
        for sg in (1, -1):
            R = [[(x, sg * yi(x), max(floor, z)) for z in (floor, PZ0, PZ1, Z_CAST, Z_BENCH)] + [(x, sg * yi(x), zs(x))] for x in lx]
            pk = lambda i, j: fine and floor < PZ0 and j == 1 and PX0 - 1e-6 <= (lx[i] + lx[i + 1]) / 2 <= PX1 + 1e-6
            M.strip(R, None, C['inner'], (0, -sg, 0), skip=pk)
            if fine and floor < PZ0:
                px = [x for x in lx if PX0 - 1e-6 <= x <= PX1 + 1e-6]; yb_ = lambda x: y_at(x, PZ0) - 0.012
                M.strip([[(x, sg * yi(x), PZ0), (x, sg * yb_(x), PZ0)] for x in px], None, C['inner'], (0, 0, 1))
                M.strip([[(x, sg * yi(x), PZ1), (x, sg * yb_(x), PZ1)] for x in px], None, C['inner'], (0, 0, -1))
                M.strip([[(x, sg * yb_(x), PZ0), (x, sg * yb_(x), PZ1)] for x in px], None, C['inner'], (0, -sg, 0))
                for x, d in ((px[0], 1), (px[-1], -1)):
                    M.f([(x, sg * yi(x), PZ0), (x, sg * yb_(x), PZ0), (x, sg * yb_(x), PZ1), (x, sg * yi(x), PZ1)], C['inner'], (d, 0, 0))
    liner(XTT, XB1, Z_BENCH); liner(XB1, X_CAST, Z_SOLE); liner(X_CAST, X_BOW, Z_CAST)
    # the bow deck's aft face down to the casting deck, and the casting deck's face down to the sole
    for x, z0, z1, d in ((X_BOW, Z_CAST, zs(X_BOW), -1), (X_CAST, Z_SOLE, Z_CAST, -1)):
        y = yi(x); ys = [-y, -HATCH_BOW[3], 0.0, HATCH_BOW[3], y] if x == X_BOW else sorted(set([-y, -0.58, -0.32, -0.28, 0.0, 0.28, 0.32, 0.58, y]))
        zz = [z0, Z_BENCH, z1] if x == X_BOW else [z0, PZ0, PZ1, z1]
        M.strip([[(x, yy, z) for z in zz] for yy in ys], None, C['inner'], (d, 0, 0))
    # the bench: its top round the well and the lids, its face; the splash well under the notch
    bx = [x for x in xs if XTT - 1e-6 <= x <= XB1 + 1e-6]
    lp = LID_P; BCOL = lambda x: [-yi(x), -lp[3], -lp[2], -YP, 0.0, YP, lp[2], lp[3], yi(x)]
    rows = [[(x, y, Z_BENCH) for y in BCOL(x)] for x in bx]
    def bskip(i, j):
        xm = (bx[i] + bx[i + 1]) / 2; ym = (rows[i][j][1] + rows[i][j + 1][1]) / 2
        return (xm < XW1 and abs(ym) < YP) or (fine and lp[0] < xm < lp[1] and lp[2] < abs(ym) < lp[3])
    M.strip(rows, None, C['box'], (0, 0, 1), skip=bskip)
    if fine:
        for sg in (1, -1):
            lx = [x for x in bx if lp[0] - 1e-6 <= x <= lp[1] + 1e-6]
            gutter(M, lx, lp[2] if sg > 0 else -lp[3], lp[3] if sg > 0 else -lp[2], lambda x: Z_BENCH, [lp[2], lp[3]] if sg > 0 else [-lp[3], -lp[2]], rect=True)
    M.strip([[(XB1, yy, z) for z in (Z_SOLE, PZ0, PZ1, Z_CAST, Z_BENCH)] for yy in sorted(set(BCOL(XB1) + [-0.32, 0.32]))], None, C['box'], (1, 0, 0))
    wx = [x for x in xs if XT - 1e-6 <= x <= XW1 + 1e-6]
    for sg in (1, -1):
        top = [(x, sg * YP, zs(x)) for x in wx if x <= XTT + 1e-6]
        bench = [(x, sg * YP, Z_BENCH) for x in wx if XTT - 1e-6 <= x]
        poly = [(XT, sg * YP, ZN), (XT + 0.05, sg * YP, ZN), (XT + 0.05, sg * YP, ZWF), (XW1, sg * YP, ZWF)] + list(reversed(bench)) + list(reversed(top))
        M.f(poly, C['inner'], (0, -sg, 0))
    M.strip([[(XT, y, ZN) for y in (-YP, 0.0, YP)], [(XT + 0.05, y, ZN) for y in (-YP, 0.0, YP)]], None, C['gun'], (0, 0, 1))
    M.strip([[(XT + 0.05, y, z) for z in (ZWF, ZN)] for y in (-YP, 0.0, YP)], None, C['inner'], (1, 0, 0))
    fl = [XT + 0.05] + [x for x in wx if x > XT + 0.06]
    M.strip([[(x, y, ZWF) for y in (-YP, 0.0, YP)] for x in fl], None, C['floor'], (0, 0, 1))
    M.strip([[(XW1, y, z) for z in (ZWF, Z_BENCH)] for y in (-YP, 0.0, YP)], None, C['inner'], (-1, 0, 0))
    # the sole and the casting deck, tread plate, with their hatches
    def deck(x0, x1, z, hatches):
        dx = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]
        cs = sorted(set([-9.0, 9.0, 0.0] + [v for h in hatches for v in h[2:]]))
        cols = lambda x: [min(max(c, -yi(x)), yi(x)) for c in cs]          # the hatches' columns, pressed in to the liner where she narrows
        for a, b in zip(dx, dx[1:]):
            ca, cb = cols(a), cols(b)
            for j in range(len(ca) - 1):
                xm = (a + b) / 2; ym = (ca[j] + ca[j + 1]) / 2
                if fine and any(h[0] < xm < h[1] and h[2] < ym < h[3] for h in hatches): continue
                M.f([(a, ca[j], z), (b, cb[j], z), (b, cb[j + 1], z), (a, ca[j + 1], z)], C['floor'], (0, 0, 1))
        if fine:
            for h in hatches: gutter(M, [x for x in dx if h[0] - 1e-6 <= x <= h[1] + 1e-6], h[2], h[3], lambda x: z, [c for c in cols(h[0]) if h[2] - 1e-6 <= c <= h[3] + 1e-6], rect=True)
    deck(XB1, X_CAST, Z_SOLE, [HATCH_SOLE]); deck(X_CAST, X_BOW, Z_CAST, [HATCH_BIG, HATCH_SMALL])


LIDS = []
def gutter(M, gx, y0, y1, zf, ycols, rect=False, depth=0.03, w=0.016):
    """the frame of a hatch in a deck: the walls down from the hole's edge (its points the deck's), the gutter's floor round the
    lid; the lid itself (hatch_lid) sits in it 4 mm under the deck"""
    x0, x1 = gx[0], gx[-1]; ycols = ycols or [y0, (y0 + y1) / 2, y1]
    z = lambda x: zf(x)
    rim = [(x, y0) for x in gx] + [(x1, y) for y in ycols[1:]] + [(x, y1) for x in reversed(gx[:-1])] + [(x0, y) for y in reversed(ycols[1:-1])]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for (xa, ya), (xb, yb) in zip(rim, rim[1:] + rim[:1]):
        out = V((cx - (xa + xb) / 2, cy - (ya + yb) / 2, 0))
        M.f([(xa, ya, z(xa)), (xb, yb, z(xb)), (xb, yb, z(xb) - depth), (xa, ya, z(xa) - depth)], C['gutter'], out)
        ia = (xa + (w if xa < cx else -w), ya + (w if ya < cy else -w)); ib = (xb + (w if xb < cx else -w), yb + (w if yb < cy else -w))
        ia = (min(max(ia[0], x0 + w), x1 - w), min(max(ia[1], y0 + w), y1 - w)); ib = (min(max(ib[0], x0 + w), x1 - w), min(max(ib[1], y0 + w), y1 - w))
        M.f([(xa, ya, z(xa) - depth), (xb, yb, z(xb) - depth), (ib[0], ib[1], z(xb) - depth), (ia[0], ia[1], z(xa) - depth)], C['gutter'], (0, 0, 1))
    LIDS.append((x0 + 0.006, x1 - 0.006, y0 + 0.006, y1 - 0.006, z(cx) - 0.004))


# ---------- on the hull: the keel and stem bar, the welds, the fenders, the strake, the plate under the rail ----------
def sweep(A, path, outs, prof, mf, cap=True):
    """a profile [(a, b)] swept along path, a along outs[i] (made square to the path) and b across; mf(z) the material per segment"""
    n = len(path); rings = []
    for i, p in enumerate(path):
        T = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); o = outs[i] - T * outs[i].dot(T); o.normalize(); u = T.cross(o)
        rings.append((p, [A.v(p + o * a + u * b) for a, b in prof]))
    k = len(prof)
    for i in range(n - 1):
        (p, ra), (q, rb) = rings[i], rings[i + 1]; m = mf((p + q) / 2)
        for j in range(k):
            jj = (j + 1) % k; A.f([ra[j], rb[j], rb[jj], ra[jj]], m, (ra[j].co + rb[jj].co) / 2 - (p + q) / 2)
    if cap:
        A.f(list(rings[0][1]), mf(path[0]), path[0] - path[1]); A.f(list(rings[-1][1]), mf(path[-1]), path[-1] - path[-2])

def half_round(w, h, emb, n=6):
    return [(-emb, -w / 2)] + [(h * math.sin(math.pi * k / n), -w / 2 * math.cos(math.pi * k / n)) for k in range(n + 1)] + [(-emb, w / 2)]

def skin(x, z, sg=1, o=0.0):
    """the point on the outside at station x and height z on the side sg, o out from the plate, and the way out"""
    e = 0.02; y = y_at(x, z); dz = (y_at(x, z + e) - y_at(x, z - e)) / (2 * e); dx = (y_at(min(x + e, XF), z) - y_at(max(x - e, 0.0), z)) / (min(x + e, XF) - max(x - e, 0.0))
    n = V((-dx, 1, -dz)).normalized(); p = V((x, y, z)) + n * o; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, n.z))

RUB_Z = 0.036; RUB_W = 0.068; RUB_H = 0.034          # the big rubber fender under the rail: its middle under the sheer, its height, how far it stands out
LAP = 0.118                                          # the lower edge of the doubling plate under the rail
SX0, SX1 = 0.635, 4.42                               # the strake along her side, from the transom to abreast the casting deck
def strake_z(x): return 0.615 + 0.022 * (x - 0.6) + 0.020 * ss(3.4, 4.42, x)
DIAG = (1.94, 2.48, 3.02, 3.56, 4.10); DLEAN = 0.21   # the slanting fenders: where they meet the plate at the top, and how far aft they go down
NAMES = (0.70, 1.42, 0.140, 0.262)                   # the name on her quarters: x from, to, its top and its foot under the sheer (between the plate's edge and the strake)
MARKS = (4.17, 4.98, 0.140, 0.3425)                  # the registration mark at the bow (15 cm letters), forward of the last slanting fender, over the strake
CALLS = (4.47, 4.99, 0.365, 0.495)                   # the call sign under it (9.6 cm letters), forward of the strake's end
def lettered(x, up):
    """1 where lettering is stuck on her side (x along, up under the sheer), fading out round it: the plate washed there, the dirt kept off"""
    return max(ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - up, up - d, 0.0)) for a, b, c, d in (NAMES, MARKS, CALLS))

def on_hull(A, fine=True):
    xs = stations(fine); IC4, ICH, ICF, IZP = idx(fine)
    # the keel bar along the keel and up the stem
    kx = [x for x in xs if x >= XT]; path = [V((x, 0, zk(x))) for x in kx]; outs = []
    for i, x in enumerate(kx):
        a = path[max(0, i - 1)]; b = path[min(len(kx) - 1, i + 1)]; t = (b - a).normalized(); outs.append(V((t.z, 0, -t.x)) if t.x > 0 else V((0, 0, -1)))
    sweep(A, path, outs, half_round(0.03 if fine else 0.04, 0.022, 0.004, (6 if Q == 2 else 3) if fine else 2), side_mat)
    xs2 = [x for x in xs if XT + 0.03 <= x <= XF - 0.02]
    def rubber():
        side = lambda sg: [V((x, sg * hbs(x), zs(x) - RUB_Z)) for x in xs2]
        def corner(sg):
            c = V((XT + 0.03, sg * (hbs(XT) - 0.03), zs(XT) - RUB_Z)); return [c + V((-0.03 * math.cos(a), sg * 0.03 * math.sin(a), 0)) for a in [math.pi / 2 * k / 4 for k in range(5)]]
        aft = lambda sg: [V((XT, sg * (YP + 0.02), zs(XT) - RUB_Z)), V((XT, sg * (YP + 0.3), zs(XT) - RUB_Z))]
        path = aft(-1) + corner(-1) + side(-1) + [V((XF + 0.004, 0, zs(XF) - RUB_Z))] + list(reversed(side(1))) + list(reversed(corner(1))) + list(reversed(aft(1)))
        path = [p for i, p in enumerate(path) if i == 0 or (p - path[i - 1]).length > 1e-4]; outs = []
        for i, p in enumerate(path):
            a = path[max(0, i - 1)]; b = path[min(len(path) - 1, i + 1)]; t = (b - a).normalized(); o = V((t.y, -t.x, 0))
            if o.dot(V((p.x - 3.0, p.y, 0))) < 0 and abs(p.x - XT) > 0.002: o = -o
            if abs(p.x - XT) < 0.002: o = V((-1, 0, 0))
            outs.append(o.normalized())
        return path, outs
    path, outs = rubber()
    if not fine: sweep(A, path[::3] + path[-1:], outs[::3] + outs[-1:], [(-0.004, -RUB_W / 2), (RUB_H, 0.0), (-0.004, RUB_W / 2)], lambda z: C['rub']); return
    # the big rubber D round the rail, in its aluminium channel: the channel's two lips show over and under it
    if Q == 2: sweep(A, path, outs, [(-0.003, -RUB_W / 2 - 0.006), (0.007, -RUB_W / 2 - 0.006), (0.007, RUB_W / 2 + 0.003), (-0.003, RUB_W / 2 + 0.003)], lambda z: C['alu'])
    proud = lambda P: [P[0] + (P[0] - P[1]).normalized() * 0.004] + P[1:-1] + [P[-1] + (P[-1] - P[-2]).normalized() * 0.004]       # (the rubber's ends 4 mm out of the channel's, so they don't share a plane)
    sweep(A, proud(path), outs, half_round(RUB_W, RUB_H, 0.002, 7 if Q == 2 else 3), lambda z: C['rub'])
    for sg in (1, -1):
        # the strake along her side, a half pipe welded on, its ends closed; and the slanting fenders from it up to the plate, each in its channel
        P = [skin(x, strake_z(x), sg) for x in [SX0] + [x for x in xs if SX0 + 0.02 < x < SX1 - 0.02] + [SX1]]
        sweep(A, [p for p, _ in P], [n for _, n in P], half_round(0.054, 0.027, 0.003, 6 if Q == 2 else 3), lambda z: C['strake'])
        for xt in DIAG:
            z1 = zs(xt) - RUB_Z - RUB_W / 2 - 0.012; z0 = strake_z(xt - DLEAN) + 0.030; D = [skin(xt - DLEAN * (1 - t), z0 + (z1 - z0) * t, sg, 0.005) for t in [k / 6 for k in range(7)]]      # (up over the plate's edge to the big rubber, so she slides over a quay's edge)
            if Q == 2: sweep(A, [p for p, _ in D], [n for _, n in D], [(-0.010, -0.030), (0.006, -0.030), (0.006, 0.030), (-0.010, 0.030)], lambda z: C['alu'])
            sweep(A, proud([p for p, _ in D]), [n for _, n in D], half_round(0.048, 0.032, 0.002, 6 if Q == 2 else 3), lambda z: C['rub'])
        # the doubling plate under the rail: 5 mm proud, its lower edge a line along her
        lx = [x for x in xs if XT + 0.004 <= x <= 5.74]; R = [[skin(x, zs(x) - z, sg, o)[0] for z, o in ((0.070, 0.005), (0.094, 0.005), (LAP, 0.005), (LAP, -0.002))] for x in lx]
        for a, b in zip(R, R[1:]):
            for j in range(3): A.poly([a[j], b[j], b[j + 1], a[j + 1]], C['hull'], (0, sg, 0) if j < 2 else (0, 0, -1))
    # a lifting strake a side on the bottom: an angle welded on, its ledge flat and its face upright, tapering out forward
    for sg in (1, -1):
        sx = [x for x in xs if 0.02 <= x <= 4.30]; L_ = []
        for x in sx:
            h = hbc(x); a = min(y4(x), h); ys_ = a + (h - a) * 0.38; w = 0.045 * ss(4.30, 3.70, x) * ss(0.02, 0.15, x) + 1e-4
            z0 = bot_z(x, ys_); z1 = bot_z(x, ys_ + w); L_.append([(x, sg * (ys_ - 0.002), z0 - 0.002), (x, sg * (ys_ + w), z0), (x, sg * (ys_ + w), z1 - 0.002)])
        for a, b in zip(L_, L_[1:]):
            m = side_mat(V(a[1]) * 0.5 + V(b[1]) * 0.5); A.poly([a[0], b[0], b[1], a[1]], m, (0, 0, -1)); A.poly([a[1], b[1], b[2], a[2]], m, (0, sg, 0))
    if Q < 2: return
    # ---- the welds: the chine's two corners, the transom's and the pods' edges, the foot of the doubling plate and of the strake
    zone = lambda z, x: 1 if side_mat(z, x).name == 'hull' else 0
    for sg in (1, -1):
        for j in (ICH, ICF):
            pts = [(x, section(x)[j]) for x in xs if hbc(x) > 0.01]
            for (xa, a), (xb, b) in zip(pts, pts[1:]):
                hi = min(a[1], b[1]) > WL + 0.02; bead(A, [(xa, sg * a[0], a[1]), (xb, sg * b[0], b[1])], (0, sg * 0.7, -0.7), C['bead%d' % zone((a[1] + b[1]) / 2, xa)], 0.012, 0.004, 0.025 if hi else 0.2)
        St = section(XT); S0 = section(0.0)
        bead(A, [(XT, sg * St[j][0], St[j][1]) for j in range(IZP, len(St) - 1)], (-0.7, sg * 0.7, 0), C['bead1'])
        bead(A, [(XT, sg * YP, ZP), (XT, sg * YP, ZN)], (-0.8, -sg * 0.6, 0), C['bead1'])
        bead(A, [(XT - 0.001, sg * (YP + 0.004), ZP), (XT - 0.001, sg * (St[IZP][0] - 0.005), ZP)], (-0.7, 0, 0.7), C['bead4'], 0.018, 0.006, halo=0.03, mh=C['brush4'])
        zb = Z_BT - 3.0 * SLB + 0.004; yb = y_at(0.0, zb)                                        # (over the boot stripe in the hull's zone, under it in the bottom's)
        bead(A, [(0.0, sg * YP, zb), (0.0, sg * YP, ZP), (0.0, sg * S0[IZP][0], ZP)] + [(0.0, sg * S0[j][0], S0[j][1]) for j in range(IZP - 1, ICF - 1, -1) if S0[j][1] > zb + 0.01] + [(0.0, sg * yb, zb)], (-0.7, 0, 0.4), C['bead1'])
        bead(A, [(0.0, sg * YP, S0[IC4][1]), (0.0, sg * YP, zb)], (-0.7, 0, 0.4), C['bead0'], step=0.05); bead(A, [(0.0, sg * yb, zb)] + [(0.0, sg * S0[j][0], S0[j][1]) for j in range(IZP - 1, ICF - 1, -1) if S0[j][1] < zb - 0.01], (-0.7, 0, 0.4), C['bead0'], step=0.05)
        pods = [x for x in xs if x <= XT]
        bead(A, [(x, sg * section(x)[IZP][0], ZP) for x in pods], (0, sg * 0.7, 0.7), C['bead1']); bead(A, [(x, sg * YP, ZP) for x in pods], (0, -sg * 0.7, 0.7), C['bead1'])
        lx = [x for x in xs if XT + 0.01 <= x <= 5.70]; P = [skin(x, zs(x) - LAP - 0.001, sg, 0.001) for x in lx]
        bead(A, [p for p, _ in P], [n + V((0, 0, -0.5)) for _, n in P], C['bead1'], 0.010, 0.0035, 0.022)
        for dz, u in ((0.028, 0.7), (-0.028, -0.7)):
            P = [skin(x, strake_z(x) + dz, sg, 0.0006) for x in xs if SX0 < x < SX1 and 0.0 <= math.fmod(x, 0.36) < 0.13]             # welded in stitches
            run = []
            for p, n in P + [(V((99, 0, 0)), V((0, 1, 0)))]:
                if run and p.x - run[-1][0].x > 0.09: bead(A, [q for q, _ in run], [n_ + V((0, 0, u)) for _, n_ in run], C['bead1'], 0.010, 0.0035) if len(run) > 1 else None; run = []
                run.append((p, n))
        # the frames ghost through the plate where they are stitched on inside, and a few long scratches from quays and gear
        for fx in FRAMES[:5]:                                                                    # (the one at the bow read as a crack)
            for za, zb in ((side_z0(fx) + 0.03, strake_z(fx) - 0.035), (strake_z(fx) + 0.035, zs(fx) - LAP - 0.012)):
                k = max(1, int((zb - za) / 0.055)); E = [[skin(fx + d, za + (zb - za) * i / k, sg, 0.0009)[0] for d in (-0.008, 0.008)] for i in range(k + 1)]
                for i in range(k):
                    if fx > 1.6 and any(abs(fx - (xt - DLEAN * (1 - (za + (zb - za) * (i + 0.5) / k - strake_z(fx)) / max(0.1, zs(fx) - LAP - strake_z(fx))))) < 0.05 for xt in DIAG) and za > strake_z(fx): continue
                    A.kk = 0.98 if i % 2 else 1.05; A.poly([E[i][0], E[i][1], E[i + 1][1], E[i + 1][0]], C['ghost'], (0, sg, 0))
        for i in range(16):
            r = [hsh(i * 7.7 + q * 1.31 + sg) for q in range(5)]; xa = (1.6 + 2.5 * r[0]) if i % 3 else 2.7 + 0.8 * r[0]; z = strake_z(xa) + 0.05 + 0.22 * r[1]; l = 0.08 + 0.22 * r[2]; s = (r[3] - 0.5) * 0.35
            if any(xt - DLEAN - l - 0.06 < xa < xt + 0.06 for xt in DIAG): l = 0.06
            A.kk = 0.95 + 0.15 * r[4]; a, b = skin(xa, z, sg, 0.0011)[0], skin(xa + l, z + l * s, sg, 0.0011)[0]; c = skin(xa + l * 0.5, z + l * s * 0.5 + 0.0028, sg, 0.0011)[0]; A.poly([a, b, c], C['scr1'], (0, sg, 0))
        A.kk = 1.0
    St = section(XT); bead(A, [(XT, -St[j][0], St[j][1]) for j in range(IC4, 0, -1)] + [(XT, St[j][0], St[j][1]) for j in range(IC4 + 1)], (-0.7, 0, -0.7), C['bead0'], step=0.1)
    # the stem: the two sides' plates meet in one long weld over the bar
    sx = [x for x in xs if 5.45 <= x <= XF - 0.004]
    for sg in (1, -1): bead(A, [skin(x, zk(x) + 0.020, sg, 0.002)[0] if hbs(x) > 0.02 else V((x, sg * 0.016, zk(x) + 0.01)) for x in sx if side_mat(zk(x) + 0.02, x).name == 'hull'], (0.5, sg * 0.8, 0), C['bead1'], 0.014, 0.005)

def side_z0(x): return max(section(x)[idx(True)[2]][1], Z_BT + SLB * (x - 3.0))        # the lowest bare plate of her side at x


# ---------- the fittings on and in the hull ----------
def bollard(A, x, y, z, along=(1, 0, 0)):
    """a welded tube bollard on the rail: a 48 mm pipe with a cap, a pin through it and the weld round its foot"""
    seg = 12 if Q == 2 else 6; acyl(A, (x, y, z - 0.002), (x, y, z + 0.115), 0.024, lambda q: C['alu'], seg=seg, cap=False); acyl(A, (x, y, z + 0.115), (x, y, z + 0.122), 0.028, lambda q: C['alu'], seg=seg)
    d = V(along); c = V((x, y, z + 0.082)); acyl(A, c - d * 0.075, c + d * 0.075, 0.0085, lambda q: C['steel'], seg=8 if Q == 2 else 5)
    if Q == 2:
        obox(A, (x, y, z + 0.003), (0.045, 0, 0), (0, 0.040, 0), (0, 0, 0.004), C['alu'], skip=('-z',)); acyl(A, (x, y, z + 0.006), (x, y, z + 0.013), 0.031, lambda q: C['bead0'], seg=12, r1=0.025, cap=False)

R_BOW = (4.20, 5.26, 0.27); R_PORT = (1.22, 2.12, 0.13)                      # the tube rails: along the bow both sides, and a low one to port aft: x from, to, height
def rail_y(x): return hbs(x) - 0.052
def rails(A):
    """tube rails on the rail's outer edge, clear of the rod holders and the bollards: one along the bow a side, open at the roller, and a
    low one to port aft to hold on to. None to starboard abaft the bow: the gear goes over that side its whole length"""
    r = 0.0135
    for x0, x1, h, sides, feet in ((*R_BOW, (1, -1), (4.64, 4.98)), (*R_PORT, (1,), (1.68,))):
        for sg in sides:
            top = [x0 + 0.05 + (x1 - x0 - 0.10) * i / 6 for i in range(7)]
            P = [(x0, sg * rail_y(x0), zs(x0) - 0.002)] + [(x, sg * rail_y(x), zs(x) + h) for x in top] + [(x1, sg * rail_y(x1), zs(x1) - 0.002)]
            tubes(A, bend(P, 0.06, 4 if Q == 2 else 2), r, C['alu'])
            for x in feet: post(A, (x, sg * rail_y(x), zs(x)), (x, sg * rail_y(x), zs(x) + h), r * 0.9, C['alu'])
            if Q == 2:
                for x in (x0, x1): acyl(A, (x, sg * rail_y(x), zs(x) - 0.002), (x, sg * rail_y(x), zs(x) + 0.006), r + 0.007, lambda z: C['bead0'], seg=10, r1=r + 0.001, cap=False)

FRAMES = (1.60, 2.10, 2.62, 3.12, 3.64, 5.02)         # the frames that show through her side (none under the name aft or the mark at the bow)
RIBS = {1: (1.42, 2.02, 2.86, 3.22, 3.90), -1: (1.22, 2.06, 2.56, 3.06, 3.56, 3.95)}      # the frames' edges inside, clear of the ring buoys' places
def inside(A):
    """what stands in the boat's inside: the frames' flat bars up the sides, the stringer over the pockets, the welds, the drains"""
    for sg, xr in RIBS.items():
        for x in xr:
            y = yi(x); z1 = zs(x) - 0.004
            for za, zb in ((Z_SOLE, PZ0 - 0.004), (PZ1 + 0.004, z1)): obox(A, (x, sg * (y - 0.011), (za + zb) / 2), (0.004, 0, 0), (0, 0.012, 0), (0, 0, (zb - za) / 2), C['rib'], skip=('-z', '+z'))
        sx = [XB1 + 0.01] + [x for x in stations(True) if XB1 + 0.05 < x < X_CAST - 0.03][::4] + [X_CAST - 0.01]
        for a, b in zip(sx, sx[1:]):                                                             # an angle along the pockets' upper edge, to hang things on
            pa, pb = [V((x, sg * yi(x), PZ1 + 0.010)) for x in (a, b)]; i = V((0, -sg * 0.022, 0)); u = V((0, 0, 0.016))
            A.poly([pa, pb, pb + i, pa + i], C['rib'], (0, 0, -1)); A.poly([pa + i, pb + i, pb + i + u, pa + i + u], C['rib'], (0, -sg, 0)); A.poly([pa + i + u, pb + i + u, pb + u, pa + u], C['rib'], (0, 0, 1))
        if Q < 2: continue
        lx = [x for x in stations(True) if XB1 <= x <= X_CAST]; bead(A, [(x, sg * (yi(x) - 0.001), Z_SOLE + 0.001) for x in lx], (0, -sg * 0.7, 0.7), C['bead4'], 0.017, 0.006, halo=0.022, mh=C['brush4'])
        lx = [x for x in stations(True) if X_CAST <= x <= X_BOW]; bead(A, [(x, sg * (yi(x) - 0.001), Z_CAST + 0.001) for x in lx], (0, -sg * 0.7, 0.7), C['bead4'], 0.015, 0.005)
        lx = [x for x in stations(True) if XTT <= x <= X_BOW]; bead(A, [(x, sg * yi(x), zs(x)) for x in lx], (0, -sg * 0.7, 0.7), C['bead4'], 0.011, 0.0035, 0.024)
    if Q < 2: return
    for x, z, d in ((XB1 + 0.001, Z_SOLE + 0.001, 0.7), (X_CAST - 0.001, Z_SOLE + 0.001, -0.7), (X_BOW - 0.001, Z_CAST + 0.001, -0.7)):
        y = yi(x) - 0.01; bead(A, [(x, -y, z), (x, y, z)], (d, 0, 0.7), C['bead4'], 0.016, 0.005, halo=0.02 if d > 0 else 0.0, mh=C['brush4'])
    for x, z, m in ((X_CAST, Z_CAST, 'bead4'), (XB1, Z_BENCH, 'bead3')): y = yi(x) - 0.006; bead(A, [(x, -y, z), (x, y, z)], (-0.7 if x == X_CAST else 0.7, 0, 0.7), C[m], 0.011, 0.0035)
    # the floor's plates: one seam across her forward of the console and one abaft it, ground low where they walk
    for x in SEAMS: y = yi(x) - 0.012; bead(A, [(x, -y, Z_SOLE + 0.0006), (x, y, Z_SOLE + 0.0006)], (0, 0, 1), C['bead4'], 0.014, 0.0022, halo=0.024, mh=C['brush4'])
    bead(A, [(4.80, -(yi(4.80) - 0.01), Z_CAST + 0.0006), (4.80, yi(4.80) - 0.01, Z_CAST + 0.0006)], (0, 0, 1), C['bead4'], 0.013, 0.002, halo=0.02, mh=C['brush4'])
    # the drains in the floor's corners, that go out through her sides
    for sg in (1, -1):
        c = V((1.72, sg * (yi(1.72) - 0.055), Z_SOLE + 0.0012)); F.atorus(A, c, (0, 0, 1), 0.026, 0.004, lambda a: C['alu'], seg=14, rseg=5); acyl(A, c - V((0, 0, 0.002)), c + V((0, 0, 0.0008)), 0.024, lambda z: C['dark'], seg=14)
        for k in (-1, 0, 1): obox(A, c + V((0.012 * k, 0, 0.002)), (0.002, 0, 0), (0, 0.021, 0), (0, 0, 0.0015), C['alu'], skip=('-z',))
SEAMS = (1.78, 2.98)

def fittings(A, fine=True):
    if not fine:
        for sg in (1, -1):                                                                       # the bow rails, thin as they are, are what one knows her by
            P = [(x, sg * rail_y(x), zs(x) + h) for x, h in ((R_BOW[0], 0.0), (R_BOW[0] + 0.05, R_BOW[2]), (R_BOW[1] - 0.05, R_BOW[2]), (R_BOW[1], 0.0))]
            for a, b in zip(P, P[1:]): acyl(A, a, b, 0.016, lambda z: C['alu'], seg=3, cap=False)
        return
    # the rod holders in their holes, the outlets in her sides and the vent
    if Q == 2:
        for k, (c, n, ring) in HOLE_AT.items():
            if k[0] == 'rod':
                d = (-n + V((-0.25, 0, 0))).normalized(); F.hole_lining(A, ring, d, 0.22, C['dark'], C['dark']); F.atorus(A, c + n * 0.003, n, 0.031, 0.006, lambda a: C['steel'], seg=16, rseg=5)
            else:
                F.hole_lining(A, ring, -n, 0.05, C['dark'], C['dark']); F.atorus(A, c + n * 0.002, n, (ring[0] - c).length + 0.007, 0.005, lambda a: C['steel'], seg=14, rseg=5)
                if k[0] == 'vent': A.poly([c + n * 0.004 + V((-0.02, 0, 0.018)), c + n * 0.004 + V((0.02, 0, 0.018)), c + n * 0.022 + V((0.02, 0, -0.004)), c + n * 0.022 + V((-0.02, 0, -0.004))], C['steel'], n + V((0, 0, 1)))
                if k[0] == 'scup':                                                               # a rubber flap over the drain's mouth, hanging a little open
                    u = V((0.023, 0, 0)); a = c + n * 0.008 + V((0, 0, 0.026)); b = c + n * 0.018 - V((0, 0, 0.022)); A.poly([a - u, a + u, b + u, b - u], C['rubber'], n); A.poly([a - u, a + u, b + u, b - u], C['rubber'], -n)
    # the hatch lids in their gutters: tread plate on the floor and the casting deck, plain plate on the bench and at the bow
    for x0, x1, y0, y1, z in LIDS:
        bench = abs(z - (Z_BENCH - 0.004)) < 1e-3; m = C['box'] if bench else C['gun'] if z > 1.0 else C['floor']
        F.hatch_lid(A, x0, x1, y0, y1, z, m, C['steel'], '-x' if bench else '+x')
        if z < 1.0 and not bench: lozenges(A, x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, z)
    inh = lambda hs: (lambda x, y: all(not (h[0] - 0.02 < x < h[1] + 0.02 and h[2] - 0.02 < y < h[3] + 0.02) for h in hs))
    free = lambda x, y: not (CX0 - 0.03 < x < CX1 + 0.03 and abs(y) < CW + 0.03) and math.hypot(x - SEAT_X, y) > 0.18 and math.hypot(x - 2.75, y) > 0.10 and all(abs(x - q) > 0.034 for q in SEAMS) and math.hypot(x - 1.72, abs(y) - yi(1.72) + 0.055) > 0.05
    lozenges(A, XB1 + 0.035, X_CAST - 0.02, -1.10, 1.10, Z_SOLE, lambda x, y: abs(y) < yi(x) - 0.04 and inh([HATCH_SOLE])(x, y) and free(x, y))
    lozenges(A, X_CAST + 0.03, X_BOW - 0.02, -1.0, 1.0, Z_CAST, lambda x, y: abs(y) < yi(x) - 0.03 and inh([HATCH_BIG, HATCH_SMALL])(x, y) and abs(x - 4.80) > 0.028)
    for sg in (1, -1):
        gr = [(XT - 0.10 - 0.075 * k, YP + 0.09, 1.02 if sg < 0 else 0.56) for k in range(6)]   # the grip strips on the pods, where they step aboard (to port inboard of the ladder)
        lozenges(A, 0.02, XT - 0.03, (YP + 0.02) if sg > 0 else -1.15, -(YP + 0.02) if sg < 0 else 1.15, ZP, lambda x, y: abs(y) < y_at(x, ZP) - 0.03 and not any(abs(x - q[0]) < 0.04 and q[1] - 0.02 < abs(y) < q[2] + 0.02 for q in gr))
        for x, ya, yb in gr: A.poly([(x - 0.02, sg * ya, ZP + 0.0013), (x + 0.02, sg * ya, ZP + 0.0013), (x + 0.02, sg * yb, ZP + 0.0013), (x - 0.02, sg * yb, ZP + 0.0013)], C['grip'], (0, 0, 1))
        for xa, xb in ((3.12, 3.72),) if sg > 0 else ((1.72, 1.98),):                            # and on the rail, where they climb over
            A.poly([(x, sg * (yi(x) + d), zs(x) + 0.0013) for x, d in ((xa, 0.045), (xb, 0.045), (xb, 0.125), (xa, 0.125))], C['grip'], (0, 0, 1))
    # the deck plate over the tank's sender, the bung, the anodes and the eyes on the transom, the builder's plate (blank)
    F.atorus(A, (2.75, 0, Z_SOLE + 0.004), (0, 0, 1), 0.075, 0.006, lambda a: C['alu'], seg=20 if Q == 2 else 8, rseg=5 if Q == 2 else 3); acyl(A, (2.75, 0, Z_SOLE - 0.002), (2.75, 0, Z_SOLE + 0.006), 0.07, lambda z: C['alu'], seg=20 if Q == 2 else 8)
    for y in (-0.20, 0.20): F.anode(A, (XT + 0.002, y, 0.17), (-1, 0, 0), (0, 1, 0), C['anode'], L=0.15, w=0.05, t=0.02, m_strap=C['steel'])
    if Q == 2:
        for k in range(2): obox(A, (2.75, 0, Z_SOLE + 0.008), V((0.035, 0, 0)) if k else V((0, 0.035, 0)), V((0, 0.005, 0)) if k else V((0.005, 0, 0)), (0, 0, 0.003), C['alu'])
        acyl(A, (XT + 0.003, 0.12, 0.075), (XT - 0.015, 0.12, 0.075), 0.017, lambda z: C['brass'], seg=12); acyl(A, (XT - 0.015, 0.12, 0.075), (XT - 0.028, 0.12, 0.075), 0.022, lambda z: C['brass'], seg=6)
        for y in (-0.86, 0.94):
            c = V((XT, y, 0.92)); pts = [c + V((0.01, -0.035, 0))] + [c + V((-0.04 - 0.035 * math.sin(math.pi * k / 6), -0.035 * math.cos(math.pi * k / 6), 0)) for k in range(7)] + [c + V((0.01, 0.035, 0))]
            F.pipe(A, pts, 0.007, C['steel'], 6); obox(A, c + V((-0.002, 0, 0)), (0.004, 0, 0), (0, 0.06, 0), (0, 0, 0.025), C['alu'])
        obox(A, (XT - 0.0015, -0.55, 0.96), (0.0035, 0, 0), (0, 0.055, 0), (0, 0, 0.022), C['steel'])
        for sg in (1, -1): A.poly([(XT + d, sg * (hbs(XT) - 0.20), zs(XT) + h) for d, h in ((0.05, -0.002), (0.15, -0.002), (0.13, 0.055), (0.07, 0.055))], C['alu'], (0, 1, 0)); A.poly([(XT + d, sg * (hbs(XT) - 0.208), zs(XT) + h) for d, h in ((0.05, -0.002), (0.15, -0.002), (0.13, 0.055), (0.07, 0.055))], C['alu'], (0, -1, 0))
    # the bow eye on the stem, for the trailer's winch
    xe = 5.47; ze = zk(xe); d = V((0.04, 0, zk(xe + 0.02) - zk(xe - 0.02))).normalized(); t = V((d.z, 0, -d.x))     # out from the stem
    F.atorus(A, V((xe, 0, ze)) + t * 0.03, (0, 1, 0), 0.03, 0.007, lambda a: C['steel'], seg=12 if Q == 2 else 8, rseg=6 if Q == 2 else 4, a0=0, a1=2 * math.pi)
    for x in (0.95, 4.45):
        for sg in (1, -1): bollard(A, x, sg * (hbs(x) - 0.105), zs(x))
    # the fuel filler on the starboard rail aft, its cap
    fx = FILL[0]; fy = -(hbs(fx) - FILL[1])
    acyl(A, (fx, fy, zs(fx) - 0.002), (fx, fy, zs(fx) + 0.012), 0.03, lambda z: C['steel'], seg=18 if Q == 2 else 7)
    if Q == 2:
        F.atorus(A, (fx, fy, zs(fx) + 0.004), (0, 0, 1), 0.034, 0.006, lambda a: C['steel'], seg=18, rseg=5); obox(A, (fx, fy, zs(fx) + 0.016), (0.022, 0, 0), (0, 0.005, 0), (0, 0, 0.005), C['red'])
    # the bow roller at the stem (the anchor is the game's own, stowed in it: bower())
    zt = zs(5.7) + 0.02; F.bow_roller(A, (5.52, 0, zs(5.52)), (5.95, 0, zt), C['alu'], C['nylon'], R=0.035, W=0.12, deck=zs, x_end=XF - 0.01)
    # the boarding ladder on the port pod, folded up
    for y in (0.62, 0.86):
        F.pipe(A, [(0.24, y, ZP - 0.003), (0.24, y, ZP + 0.02), (0.06, y, ZP + 0.04), (-0.02, y, ZP - 0.02), (-0.02, y, 0.06)], 0.011, C['steel'], 8 if Q == 2 else 4)
        if Q == 2: obox(A, (0.24, y, ZP + 0.006), (0.03, 0, 0), (0, 0.02, 0), (0, 0, 0.008), C['steel'])
    for z in (0.14, 0.30, 0.46): acyl(A, (-0.02, 0.62, z), (-0.02, 0.86, z), 0.014, lambda q: C['steel'], seg=8 if Q == 2 else 4)
    # foam pads on the bench's lids, where the hands sit
    for y0, y1 in ((LID_P[2] + 0.02, LID_P[3] - 0.03), (-(LID_P[3] - 0.03), -(LID_P[2] + 0.02))): cushion(A, 0.865, 1.055, y0, y1, Z_BENCH + 0.002, 0.06, 0.012, 'pad')
    rails(A); inside(A); aft(A)

def cap_ring(A, c, n, r, m): F.atorus(A, c, n, r, 0.006, lambda a: m, seg=14, rseg=5)
def aft(A):
    """the motor's lines from the well into the bench (the wiring in its black sleeve, the fuel hose with its bulb), the battery's main
    switch and the locker door in the bench's face, and the hose they wash her down with on its hooks to port"""
    if Q < 2: return
    x = XB1 + 0.001
    F.pipe(A, [(0.80, -0.12, 0.60), (0.835, -0.125, 0.592), (0.86, -0.13, 0.615), (0.884, -0.13, 0.64)], 0.022, C['rubber'], 10); cap_ring(A, (XW1 - 0.002, -0.13, 0.64), (-1, 0, 0), 0.028, C['frame'])
    fu = bend([(XW1 + 0.002, 0.19, 0.66), (0.82, 0.20, 0.66), (0.76, 0.18, 0.585), (0.70, 0.10, 0.60), (0.665, 0.05, 0.70)], 0.05, 4); F.pipe(A, fu, 0.007, C['dark'], 6); cap_ring(A, (XW1 - 0.002, 0.19, 0.66), (-1, 0, 0), 0.013, C['steel'])
    b = V((0.735, 0.147, 0.593)); d = V((0.06, 0.08, -0.012)).normalized(); acyl(A, b - d * 0.035, b, 0.010, lambda z: C['rubber'], seg=8, r1=0.021); acyl(A, b, b + d * 0.035, 0.021, lambda z: C['rubber'], seg=8, r1=0.010)
    # the locker's door in the bench's face, its hinges and its latch
    y0, y1, z0, z1 = -0.27, 0.13, 0.53, 0.82
    obox(A, (x + 0.004, (y0 + y1) / 2, (z0 + z1) / 2), (0.005, 0, 0), (0, (y1 - y0) / 2, 0), (0, 0, (z1 - z0) / 2), C['box'], skip=('-x',))
    for z in (z0 + 0.06, z1 - 0.06): acyl(A, (x + 0.010, y0 + 0.004, z - 0.03), (x + 0.010, y0 + 0.004, z + 0.03), 0.006, lambda q: C['steel'], seg=8)
    acyl(A, (x + 0.008, y1 - 0.05, 0.68), (x + 0.014, y1 - 0.05, 0.68), 0.02, lambda q: C['steel'], seg=12); obox(A, (x + 0.017, y1 - 0.05, 0.68), (0.004, 0, 0), (0, 0.004, 0), (0, 0, 0.014), C['steel'])
    for k in range(4): obox(A, (x + 0.011, -0.09, 0.565 + 0.016 * k), (0.004, 0, 0), (0, 0.07, 0), (0, 0, 0.003), C['dark'], skip=('-x',))
    # the main switch, red, on its round base
    c = V((x, 0.235, 0.72)); acyl(A, c, c + V((0.012, 0, 0)), 0.038, lambda q: C['frame'], seg=18); acyl(A, c + V((0.012, 0, 0)), c + V((0.026, 0, 0)), 0.018, lambda q: C['red'], seg=12); obox(A, c + V((0.032, 0, 0)), (0.008, 0, 0), (0, 0.006, 0), (0, 0, 0.026), C['red'])
    # the wash-down hose: coiled on two hooks on the bench's face to port, its brass nozzle hanging out of the coil
    c = V((x + 0.030, HOSE[0], HOSE[1]))
    for k in range(4): F.atorus(A, c + V((0.018 * (k % 2) + 0.002 * k, 0.004 * k, -0.006 * k)), (1, 0.05 * (k - 1.5), 0.03), 0.112 + 0.006 * (k % 3), 0.0085, lambda a: C['hose'], seg=26, rseg=6)
    for dy in (-0.05, 0.05): F.pipe(A, bend([(x - 0.002, HOSE[0] + dy, HOSE[1] + 0.088), (x + 0.075, HOSE[0] + dy, HOSE[1] + 0.088), (x + 0.075, HOSE[0] + dy, HOSE[1] + 0.125)], 0.012, 3), 0.005, C['steel'], 6)
    p = c + V((0.03, 0.085, -0.075)); F.pipe(A, [p + V((0, 0, 0)), p + V((0.012, 0.006, -0.05))], 0.0085, C['hose'], 6); acyl(A, p + V((0.012, 0.006, -0.05)), p + V((0.016, 0.008, -0.12)), 0.012, lambda z: C['brass'], seg=10, r1=0.007)
HOSE = (0.60, 0.70)                                   # the wash-down hose's coil on the bench's face: y, z
FILL = (1.02, 0.045)                                  # the fuel filler: x, and how far in from the rail's outer edge it lies (in the anchors too)

GUT = (2.30, 2.90)                                   # the gutting board across the port gunwale by the console (x from, to)
def gut_top(): return zs(sum(GUT) / 2) + 0.07
def gutting_board(A):
    """the boat's own gutting board across the port gunwale abreast the console (Jonas 31.10.2026: the game's table stood behind the
    skipper, «Det går jo ikke»): a white polyethylene board from over the cockpit out a little past the fender, so the offal goes over
    the side, with a low lip round its three inboard sides and a slot to the outboard edge; on two welded brackets clamped to the rail;
    the one who guts stands on the sole between it and the console. A slot for the knives in its inboard lip"""
    x0, x1 = GUT; zt = gut_top(); yin = yi(x0) - 0.26; yout = hbs(x0) + 0.09; t = 0.025     # 5 cm past the fender: vessel3d's beam (±5 %)
    nx, ny = (12, 11) if Q == 2 else (1, 1)
    for i in range(nx):                                                                          # the top in small squares, for the stains
        for j in range(ny):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx; ya, yb = yin + (yout - yin) * j / ny, yin + (yout - yin) * (j + 1) / ny; A.poly([(xa, ya, zt), (xb, ya, zt), (xb, yb, zt), (xa, yb, zt)], C['pe'], (0, 0, 1))
    obox(A, ((x0 + x1) / 2, (yin + yout) / 2, zt - t / 2), ((x1 - x0) / 2, 0, 0), (0, (yout - yin) / 2, 0), (0, 0, t / 2), C['pe'], skip=('+z',))
    for (a, b) in (((x0, yin), (x1, yin)), ((x0, yin), (x0, yout - 0.05)), ((x1, yin), (x1, yout - 0.05))):
        c = V(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt + 0.012)); d = V((b[0] - a[0], b[1] - a[1], 0))
        obox(A, c, d * 0.5 + d.normalized() * 0.006, d.normalized().cross(V((0, 0, 1))) * 0.006, (0, 0, 0.0125), C['pe'])
    A.poly([(x0 + 0.24, yout - 0.18, zt + 0.0008), (x1 - 0.24, yout - 0.18, zt + 0.0008), (x1 - 0.24, yout, zt + 0.0008), (x0 + 0.24, yout, zt + 0.0008)], C['gutter'], (0, 0, 1))
    if Q == 2:
        for i in range(26):                                                                      # the knife's marks
            r = [hsh(i * 3.7 + q * 1.9) for q in range(4)]; c = V((x0 + 0.09 + 0.42 * r[0], yin + 0.10 + 0.22 * r[1], zt + 0.0007)); d = V((math.cos(2.2 * r[2] - 0.6), math.sin(2.2 * r[2] - 0.6), 0)) * (0.02 + 0.05 * r[3]); s = V((-d.y, d.x, 0)).normalized() * 0.0009; A.kk = 0.55 + 0.2 * r[1]; A.poly([c - d, c + s, c + d, c - s], C['pe'], (0, 0, 1))
        A.kk = 1.0
        obox(A, (x1 - 0.13, yin - 0.014, zt - 0.045), (0.055, 0, 0), (0, 0.008, 0), (0, 0, 0.050), C['pe'])                        # the knives' sheath on the inboard edge, the handles standing out of it
        for dx, h, m in ((-0.026, 0.085, 'yellow'), (0.022, 0.070, 'frame')):
            c = V((x1 - 0.13 + dx, yin - 0.014, zt + 0.004)); kd = V((0.10 if dx > 0 else -0.06, 0, 1)).normalized()
            F.loft(A, [[c + kd * (h * f) + V((0.0095 * q * math.cos(a), 0.0062 * q * math.sin(a), 0)) for a in [math.pi * k / 4 for k in range(8)]] for f, q in ((0.0, 1.0), (0.12, 0.8), (0.5, 1.05), (0.9, 1.1), (1.0, 0.7))], lambda i: C[m], cap0=False, cap1=True)
    for x in (x0 + 0.08, x1 - 0.08):                                  # the brackets: over the rail and down its inside and outside
        zg = zs(x); yo = hbs(x) + RUB_H + 0.004; yi_ = yi(x) - 0.004
        obox(A, (x, (yi_ + yo) / 2, zg + 0.010), (0.025, 0, 0), (0, (yo - yi_) / 2, 0), (0, 0, 0.010), C['alu'])
        obox(A, (x, yo + 0.003, zg - 0.030), (0.025, 0, 0), (0, 0.004, 0), (0, 0, 0.044), C['alu'])     # down over the fender
        obox(A, (x, yi_ - 0.004, zg - 0.05), (0.025, 0, 0), (0, 0.004, 0), (0, 0, 0.06), C['alu'])
        acyl(A, (x, yi_ - 0.008, zg - 0.08), (x, yi_ - 0.04, zg - 0.08), 0.008, lambda z: C['steel'], seg=8 if Q == 2 else 5)
        obox(A, (x, (yin + yout) / 2, zg + 0.020 + (zt - t - zg - 0.020) / 2), (0.02, 0, 0), (0, 0.02, 0), (0, 0, (zt - t - zg - 0.020) / 2 + 0.002), C['alu'])
        bead(A, [(x - 0.021, (yin + yout) / 2 - 0.021, zg + 0.021), (x + 0.021, (yin + yout) / 2 - 0.021, zg + 0.021)], (0, -0.7, 0.7), C['bead0'], 0.010, 0.004)

def cushion(A, x0, x1, y0, y1, z, h, r=0.02, m='cush'):
    """a pad with its top edges rounded, its piping lighter on the vinyl ones"""
    ring = lambda inset, zz: [(x0 + inset, y0 + inset, zz), (x1 - inset, y0 + inset, zz), (x1 - inset, y1 - inset, zz), (x0 + inset, y1 - inset, zz)]
    R = [ring(0, z), ring(0, z + h - r), ring(r * 0.3, z + h - r * 0.3), ring(r, z + h)]
    F.loft(A, R, lambda i: C['cush2'] if i == 1 and m == 'cush' else C[m], cap0=False, cap1=True)


# ---------- the console, the seat and the lights ----------
CX0 = 1.88; CX1 = 2.48; CW = 0.33; CTOP = 1.30; CCH = 0.11            # the console's back (at the floor), its front, half width, top, and its bent front corners
def x_aft(z): return CX0 + (z - Z_SOLE) / (CTOP - Z_SOLE) * 0.20       # the console's back slopes forward to the dash
SCR_X = 2.19                                                           # the screens' bottom edge on the binnacle
SCR = {'plot': (0.02, 0.225, 0.15), 'gauge': (-0.165, -0.02, 0.12), 'vhf': (-0.255, -0.185, 0.07)}   # the dash's screens (the game's live ones): y from, y to, height; clear of the windscreen's port pane (28.12.2026)

def console(fine=True):
    """a box of bent and welded plate: the front and the slanting corners one sheet, the sides welded to it; a black dash screwed to the
    back, the screens on a black binnacle, and a framed screen of three flat panes with a wiper and a rail over it"""
    objs = []; glass = []; A = Sheet('console')
    def ring(z): xa = x_aft(z); return [V((xa, -CW, z)), V((CX1 - CCH, -CW, z)), V((CX1, -CW + CCH, z)), V((CX1, CW - CCH, z)), V((CX1 - CCH, CW, z)), V((xa, CW, z))]
    nz = 9 if Q == 2 else 1; mid = V((2.15, 0, 0.9)); lo = ring(Z_SOLE); hi = ring(CTOP - 0.010)
    for k in range(6):
        a0, b0, a1, b1 = lo[k], lo[(k + 1) % 6], hi[k], hi[(k + 1) % 6]; w = (b0 - a0).length; nx = max(1, int(round(w / 0.075))) if Q == 2 else 1
        G = [[A.v((a0.lerp(b0, i / nx)).lerp(a1.lerp(b1, i / nx), j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
        nrm = (b0 - a0).cross(a1 - a0); c = (a0 + b0 + a1 + b1) / 4; nrm = nrm if nrm.dot(c - mid) > 0 else -nrm
        for j in range(nz):
            for i in range(nx): A.f([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], C['box'], nrm)
    # the top, its edge bent over the walls all round
    R = lambda d, z: [V((p.x + d * (1 if p.x > 2.2 else -1), p.y + d * (1 if p.y > 0 else -1), z)) for p in ring(CTOP)]
    F.loft(A, [R(0.0, CTOP - 0.010), R(0.004, CTOP - 0.010), R(0.004, CTOP - 0.004), R(-0.001, CTOP)], lambda i: C['box'], cap0=False, cap1=True)
    if not fine:
        A.poly([(2.42, -0.22, CTOP), (2.42, 0.22, CTOP), (2.31, 0.21, 1.62), (2.31, -0.21, 1.62)], C['frame'], (1, 0, 0)); A.poly([(2.42, -0.22, CTOP), (2.42, 0.22, CTOP), (2.31, 0.21, 1.62), (2.31, -0.21, 1.62)], C['frame'], (-1, 0, 0))
        obox(A, (2.2, 0, CTOP + 0.05), (0.08, 0, 0), (0, 0.27, 0), (0, 0, 0.05), C['frame'], skip=('-z',)); objs.append(A.done(35)); return objs, glass
    # the welds: up its back corners, round its foot on the floor
    for sg in (1, -1): bead(A, [(x_aft(z), sg * CW, z) for z in (Z_SOLE + 0.004, CTOP - 0.012)], (-0.7, sg * 0.7, 0), C['bead3'], 0.013, 0.0045, halo=0.020, mh=C['brush3'])
    ft = [p + V((0, 0, 0.0012)) for p in lo]; ns = [V((-1, 0, 0)), V((0, -1, 0)), V((0.7, -0.7, 0)), V((1, 0, 0)), V((0.7, 0.7, 0)), V((0, 1, 0))]
    for k in range(6): n = (lo[(k + 1) % 6] - lo[k]).cross(V((0, 0, 1))).normalized(); bead(A, [ft[k], ft[(k + 1) % 6]], n + V((0, 0, 1)), C['bead4'], 0.018, 0.006, halo=0.024, mh=C['brush4'])
    # the dash: a black sheet screwed over the back's upper part, and the dark binnacle that carries the screens
    nz_ = V((-(CTOP - Z_SOLE), 0, 0.20)).normalized(); up = V((0.20, 0, CTOP - Z_SOLE)).normalized(); at = lambda y, z, o=0.0: V((x_aft(z), y, z)) + nz_ * o
    obox(A, at(0, 1.135, 0.003), V((0, CW - 0.022, 0)), up * 0.150, nz_ * 0.003, C['dash'])
    if Q == 2:
        for sy in (-1, 0, 1):
            for z in (1.000, 1.270):
                if sy or z > 1.1: p = at(sy * (CW - 0.038), z, 0.006); acyl(A, p, p + nz_ * 0.003, 0.0055, lambda q: C['steel'], seg=7)
    obox(A, ((x_aft(CTOP) + 0.02 + 2.30) / 2, 0, CTOP + 0.0245), ((2.30 - x_aft(CTOP) - 0.02) / 2, 0, 0), (0, 0.28, 0), (0, 0, 0.0255), C['dark'], skip=('-z',))
    for nm, (y0, y1, h) in SCR.items():
        objs.append(plate(nm, (SCR_X, 0, CTOP + 0.05), (0, 1, 0), (0.35, 0, 1), [(y0, 0.0), (y1, 0.0), (y1, h), (y0, h)], C['screen'], 0.004, 0.0, nrm=(-1, 0, 0.35)))
        objs.append(plate(nm + 'f', (SCR_X, 0, CTOP + 0.05), (0, 1, 0), (0.35, 0, 1), [(y0 - 0.02, -0.02), (y1 + 0.02, -0.02), (y1 + 0.02, h + 0.02), (y0 - 0.02, h + 0.02)], C['frame'], 0.001, 0.0, nrm=(-1, 0, 0.35)))
        u = V((0.35, 0, 1)); o = V((SCR_X, 0, CTOP + 0.05)); q = [o + V((0, y0 - 0.02, 0)) - u * 0.02, o + V((0, y1 + 0.02, 0)) - u * 0.02, o + V((0, y1 + 0.02, 0)) + u * (h + 0.02), o + V((0, y0 - 0.02, 0)) + u * (h + 0.02)]      # the units behind the screens
        b = [p + V((0.030, 0, -0.004)) for p in q]; A.poly(b, C['frame'], (1, 0, 0))
        for i, d in ((0, (0, 0, -1)), (1, (0, 1, 0)), (2, (0, 0, 1)), (3, (0, -1, 0))): A.poly([q[i], q[(i + 1) % 4], b[(i + 1) % 4], b[i]], C['frame'], d)
    acyl(A, (2.13, 0.0, CTOP + 0.045), (2.13, 0.0, CTOP + 0.075), 0.045, lambda z: C['dark'], seg=16 if Q == 2 else 7); objs.append(sphere('compass', (2.13, 0.0, CTOP + 0.105), 0.042, C['screen'], (1, 1, 0.8), *((16, 8) if Q == 2 else (8, 5))))
    # the door on the back under the wheel: a plate in its raised frame, the hinges and the latch
    za = 0.56; zb = 0.93; c0 = at(0, (za + zb) / 2); hh = (zb - za) / 2 / up.z
    obox(A, c0 + nz_ * 0.005, V((0, 0.20, 0)), up * hh, nz_ * 0.005, C['box'])
    for sg in (1, -1):
        obox(A, c0 + nz_ * 0.004 + V((0, sg * 0.214, 0)), V((0, 0.012, 0)), up * (hh + 0.026), nz_ * 0.005, C['rub']); obox(A, c0 + nz_ * 0.004 + up * (sg * (hh + 0.014)), V((0, 0.202, 0)), up * 0.012, nz_ * 0.005, C['rub'])
        if Q == 2: acyl(A, c0 + nz_ * 0.012 + V((0, 0.20, 0)) + up * (sg * 0.10) - up * 0.03, c0 + nz_ * 0.012 + V((0, 0.20, 0)) + up * (sg * 0.10) + up * 0.03, 0.006, lambda z: C['steel'], seg=8)
    obox(A, c0 + nz_ * 0.016 + V((0, -0.16, 0)), V((0, 0.012, 0)), up * 0.04, nz_ * 0.006, C['steel'])
    # the switch panel left of the wheel, the key switch by the lever
    zp = 1.150; cp = at(0.255, zp, 0.007); obox(A, cp, V((0, 0.042, 0)), up * 0.09, nz_ * 0.004, C['switch'])
    if Q == 2:
        for k in range(5):
            p = cp + nz_ * 0.004 + up * (-0.07 + 0.035 * k); acyl(A, p + V((0, -0.016, 0)), p + V((0, -0.016, 0)) + nz_ * 0.020, 0.0045, lambda z: C['rub'], seg=6)
            obox(A, p + V((0, 0.018, 0)) + nz_ * 0.002, V((0, 0.007, 0)), up * 0.004, nz_ * 0.002, C['lgreen'] if k < 3 else C['lred'])
    ck = V((2.26, -CW - 0.004, 0.86)); obox(A, ck, (0.045, 0, 0), (0, 0.004, 0), (0, 0, 0.035), C['switch'])
    if Q == 2:
        acyl(A, ck + V((0, -0.004, 0.0)), ck + V((0, -0.022, 0.0)), 0.009, lambda z: C['steel'], seg=10)
        F.pipe(A, [ck + V((0, -0.024, 0)), ck + V((0.012, -0.030, -0.02)), ck + V((0.01, -0.026, -0.055))], 0.0035, C['red'], 5)            # the dead man's cord on the key
    # its front: the service hatch with its two quarter-turn locks, the louvres under it
    x = CX1; obox(A, (x + 0.004, 0, 1.02), (0.005, 0, 0), (0, 0.17, 0), (0, 0, 0.16), C['box'], skip=('-x',))
    if Q == 2:
        for sy in (1, -1):
            acyl(A, (x + 0.008, sy * 0.13, 1.14), (x + 0.014, sy * 0.13, 1.14), 0.014, lambda q: C['steel'], seg=12); obox(A, (x + 0.016, sy * 0.13, 1.14), (0.003, 0, 0), (0, 0.0025, 0), (0, 0, 0.010), C['frame'])
            for z in (0.90, 1.02): acyl(A, (x + 0.008, sy * 0.155, z), (x + 0.0115, sy * 0.155, z), 0.005, lambda q: C['steel'], seg=6)
        for k in range(6):
            z = 0.62 + 0.030 * k; A.poly([(x + 0.0012, -0.12, z), (x + 0.0012, 0.12, z), (x + 0.0012, 0.12, z + 0.012), (x + 0.0012, -0.12, z + 0.012)], C['dark'], (1, 0, 0)); A.poly([(x + 0.001, -0.125, z + 0.018), (x + 0.001, 0.125, z + 0.018), (x + 0.011, 0.12, z + 0.007), (x + 0.011, -0.12, z + 0.007)], C['box'], (1, 0, 1))
    # the screen: three flat panes in a black frame that stands on the console's top; a wiper on the front one
    zw0 = CTOP + 0.004; zw1 = 1.62; lo4 = [V((2.33, -0.305, zw0)), V((2.45, -0.215, zw0)), V((2.45, 0.215, zw0)), V((2.33, 0.305, zw0))]; hi4 = [V((2.18, -0.290, zw1)), V((2.30, -0.205, zw1)), V((2.30, 0.205, zw1)), V((2.18, 0.290, zw1))]
    bm = bmesh.new()
    for k in range(3):
        q = [lo4[k], lo4[k + 1], hi4[k + 1], hi4[k]]; f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot((q[0] + q[1]) / 2 - V((2.2, 0, zw0))) < 0: f.normal_flip()
        n = f.normal.copy(); e = (q[1] - q[0]).normalized()
        for a, b in ((q[0], q[1]), (q[3], q[2]), (q[0], q[3]), (q[1], q[2])):                    # the frame round each pane: 24 mm bars, 12 mm thick
            d = (b - a).normalized(); s = n.cross(d); inn = s if s.dot((q[0] + q[1] + q[2] + q[3]) / 4 - (a + b) / 2) > 0 else -s; obox(A, (a + b) / 2 + inn * 0.010, d * ((b - a).length / 2), inn * 0.012, n * 0.006, C['frame'])
    glass.append(shade(obj_from_bm('windscreen', bm, [C['glass']]), 10))
    if Q == 2:
        n = (lo4[2] - lo4[1]).cross(hi4[1] - lo4[1]).normalized(); n = n if n.x > 0 else -n; o = V((2.45, 0.0, zw0)); uu = (hi4[1] - lo4[1]); uu = V((uu.x, 0, uu.z)).normalized()
        p0 = o + V((0, 0.12, 0)) + uu * 0.022 + n * 0.014; p1 = o + V((0, -0.02, 0)) + uu * 0.20 + n * 0.018
        obox(A, p0 - n * 0.002, n * 0.012, V((0, 0.018, 0)), uu * 0.018, C['frame']); F.pipe(A, [p0, p1], 0.005, C['frame'], 6)                                   # the wiper's motor head, arm and blade
        d = V((0, 0.35, 0)) + uu; d.normalize(); obox(A, p1 - n * 0.004, d * 0.11, n.cross(d) * 0.004, n * 0.006, C['rubber'])
        for y in (-0.15, 0.0, 0.15): p = V((2.45, y, zw0)) + uu * 0.010 + n * 0.006; acyl(A, p, p + n * 0.003, 0.005, lambda q: C['steel'], seg=6)
    # the rail over the screen: up from the bases on the console's sides, over the top edge, down the other side
    rz = zw1 + 0.045
    P = [(2.36, -(CW + 0.035), CTOP - 0.07), (2.36, -(CW + 0.035), CTOP + 0.06), (2.24, -0.325, rz), (2.265, -0.215, rz), (2.265, 0.215, rz), (2.24, 0.325, rz), (2.36, CW + 0.035, CTOP + 0.06), (2.36, CW + 0.035, CTOP - 0.07)]
    F.pipe(A, bend(P, 0.06, 4 if Q == 2 else 2), 0.013, C['alu'], 8 if Q == 2 else 5)
    for sg in (1, -1):
        obox(A, (2.36, sg * (CW + 0.004), CTOP - 0.07), (0.035, 0, 0), (0, 0.004, 0), (0, 0, 0.035), C['alu']); acyl(A, (2.36, sg * (CW + 0.044), CTOP - 0.07), (2.36, sg * (CW + 0.006), CTOP - 0.07), 0.016, lambda z: C['alu'], seg=8 if Q == 2 else 5)
        q = V((2.265, sg * 0.15, rz)); p = V((2.30, sg * 0.15, zw1 + 0.004)); obox(A, (p + q) / 2, (q - p) * 0.5, V((0, 0.012, 0)), V((0.4, 0, 0.6)).normalized() * 0.004, C['frame'])                  # the clips that hold the screen's top edge
        F.pipe(A, bend([(2.02, sg * (CW + 0.002), 0.95), (2.02, sg * (CW + 0.055), 0.95), (2.40, sg * (CW + 0.055), 0.95), (2.40, sg * (CW - 0.018), 0.95)], 0.035, 4 if Q == 2 else 1), 0.013, C['alu'], 8 if Q == 2 else 5)      # the hand rails on its sides
        if Q == 2: acyl(A, (2.02, sg * (CW - 0.001), 0.95), (2.02, sg * (CW + 0.006), 0.95), 0.019, lambda z: C['bead3'], seg=10, r1=0.014, cap=False)
    objs.append(A.done(35)); return objs, glass

SEAT_X = 1.275                                        # the helm seat's post (it stood at 1.35 and its cushion reached into the skipper's legs)
def seat(A, fine=True):
    """the helm seat: a bucket on a post bolted to the floor, its cushion short enough to stand in front of, a back with wings, a foot ring"""
    x = SEAT_X; s = 20 if Q == 2 else 8
    acyl(A, (x, 0, Z_SOLE - 0.002), (x, 0, Z_SOLE + 0.012), 0.15, lambda z: C['alu'], seg=s); acyl(A, (x, 0, Z_SOLE + 0.012), (x, 0, 0.80), 0.038, lambda z: C['alu'], seg=14 if Q == 2 else 6, cap=False)
    if Q == 2:
        for k in range(6): a = math.pi / 3 * k; p = V((x + 0.125 * math.cos(a), 0.125 * math.sin(a), Z_SOLE + 0.011)); acyl(A, p, p + V((0, 0, 0.008)), 0.009, lambda z: C['steel'], seg=6)
        bead(A, [(x + 0.041 * math.cos(a), 0.041 * math.sin(a), Z_SOLE + 0.0125) for a in [math.pi * k / 7 for k in range(15)]], (0, 0, 1), C['bead0'], 0.014, 0.006)
        F.atorus(A, (x, 0, 0.62), (0, 0, 1), 0.15, 0.011, lambda a: C['steel'], seg=24, rseg=6)
        for k in range(3): a = 2 * math.pi * k / 3; acyl(A, (x + 0.036 * math.cos(a), 0.036 * math.sin(a), 0.62), (x + 0.142 * math.cos(a), 0.142 * math.sin(a), 0.62), 0.008, lambda z: C['steel'], seg=6)
    obox(A, (x, 0, 0.812), (0.11, 0, 0), (0, 0.13, 0), (0, 0, 0.013), C['frame']); D = 0.155; W = 0.215; n = 5 if Q == 2 else 1
    # the cushion: a low middle between two raised bolsters, its fore edge rounded down
    prof = [(-1.0, 0.0), (-1.0, 0.075), (-0.90, 0.103), (-0.72, 0.105), (-0.58, 0.082), (0.0, 0.076), (0.58, 0.082), (0.72, 0.105), (0.90, 0.103), (1.0, 0.075), (1.0, 0.0)] if Q == 2 else [(-1.0, 0.0), (-1.0, 0.09), (0.0, 0.08), (1.0, 0.09), (1.0, 0.0)]
    rows = [(-D, 0.92, 0.94), (-D + 0.025, 1.0, 1.0), (D * 0.35, 1.0, 1.0), (D - 0.05, 0.99, 0.96), (D - 0.014, 0.96, 0.78), (D, 0.92, 0.45)]
    F.loft(A, [[(x + dx, W * u * kw, 0.826 + h * kh) for u, h in prof] for dx, kw, kh in rows], lambda i: C['cush2'] if i == 3 and Q == 2 else C['cush'], cap0=True, cap1=True)
    # the back: a shell on two brackets, its wings forward
    for sy in (0.10, -0.10): obox(A, (x - D - 0.012, sy, 0.93), (0.006, 0, 0), (0, 0.02, 0), (0, 0, 0.12), C['alu'])
    bp = [(-1.0, 0.055), (-0.80, 0.020), (-0.55, 0.006), (0.0, 0.0), (0.55, 0.006), (0.80, 0.020), (1.0, 0.055)] if Q == 2 else [(-1.0, 0.055), (0.0, 0.0), (1.0, 0.055)]
    def br(z, w, lean, t=1.0): f = [(x - D + 0.010 - lean + d + 0.030 * t, W * w * u, z) for u, d in bp]; return f + [(x - D - 0.028 - lean + d * 0.9, W * w * u * 1.01, z) for u, d in reversed(bp)]
    F.loft(A, [br(0.965, 0.90, 0.0, 0.6), br(0.99, 0.97, 0.002), br(1.12, 1.0, 0.018), br(1.26, 0.95, 0.040), br(1.325, 0.80, 0.052, 0.8), br(1.342, 0.66, 0.056, 0.3)], lambda i: C['cush2'] if i == 2 and Q == 2 else C['cush'], cap0=True, cap1=True)

# ---------- the dirt: where water, rubber, fish and mud leave their marks (skitt.py) ----------
def dirt():
    """the runs and the stains: black under the fenders, brown from the steel, a salt-rimmed run under each outlet, blood and slime under the
    gutting board and where the gear comes in over the rail to starboard, mud at the bow under the roller, the brown and green line at the
    water, and the same inside. Nothing on the name aft or on the mark at the bow"""
    D = Skitt('dirt', wear, Q == 2); H, IN, FL = C['hull'], C['inner'], C['floor']; plate_ = lambda p: side_mat(p); bt = lambda x: Z_BT + SLB * (x - 3.0)
    name = (NAMES[0] - 0.05, NAMES[1] + 0.03); mark = (MARKS[0] - 0.05, CALLS[1] + 0.03); tops = [(x - 0.05, x + 0.05) for x in DIAG]
    for sg in (1, -1):
        at = lambda x, z, o, sg=sg: skin(min(max(x, 0.01), XF - 0.004), z, sg, o); e = 11.0 if sg > 0 else 0.0
        lap = lambda x: zs(x) - LAP - 0.004; foot = lambda x: strake_z(x) - 0.027; top = lambda x: strake_z(x) + 0.030 if SX0 - 0.03 < x < SX1 + 0.03 else bt(x) + 0.01
        # the rubber bleeds: a fringe under the plate's edge the length of her, and a run on from the foot of each slanting fender, below the strake
        D.fringe(at, 1.50, 5.55, lap, 11, 0.24, 'svart', 0.48, H, 1 + e, 0.0055, tops + [mark], -0.05, floor=top)
        for i, xt in enumerate(DIAG):
            x = xt - DLEAN; D.run(at, x + 0.012, foot(x), 0.17 + 0.16 * hsh(i + e), 0.012, 'svart', 0.62, plate_, 30 + i + e, -0.012, cuts=(bt(x),)); D.run(at, x - 0.022, foot(x), 0.07 + 0.08 * hsh(i * 3 + e), 0.006, 'svart', 0.5, H, 40 + i + e)
        D.fringe(at, SX0 + 0.03, SX1, foot, 8, 0.17, 'grums', 0.40, H, 2 + e, 0.006, (), -0.04, floor=lambda x: bt(x) + 0.004)
        # the drains from the floor: brown with salt along the edges, to the water
        D.outlet(at, 1.72, 0.452, 0.24, 0.020, 'te', 0.72, plate_, 3 + e, -0.02, (bt(1.72),), WL - 0.02)
        # the stain at the waterline: brown and high at the bow, green and low aft
        wl_ = lambda x: max(bt(x), zc(x) + 0.010) + 0.0015; rise = lambda x: 0.022 + 0.060 * ss(3.2, 5.0, x) + 0.020 * ss(1.2, 0.3, x)
        D.tide(at, 0.02, 5.38, wl_, rise, 'te', 0.60, H, 4 + e); D.tide(at, 0.02, 3.9, wl_, lambda x: 0.022, 'groent', 0.55, H, 5 + e)
        # the anchor's mud and the chain's rust, down each bow from the roller
        for i, (x, l, k) in enumerate(((5.60, 0.34, 0.60), (5.52, 0.22, 0.45), (5.66, 0.18, 0.5))): D.run(at, x, lap(x), l, 0.013, 'rust' if i == 0 else 'grums', k, H, 50 + i + e, -0.05)
    P = lambda x, z, o: skin(x, z, 1, o); R = lambda x, z, o: skin(x, z, -1, o); lap = lambda x: zs(x) - LAP - 0.004
    # the fish: from the gutting board down her port side past the strake, and over the starboard rail where the line and the nets come in
    for at, a, b, k, q in ((P, 2.32, 2.88, 0.78, 60), (R, 2.75, 3.50, 0.55, 80)):
        n = 9 if q == 60 else 8
        for i in range(n):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / n; u = 0.10 + 0.22 * hsh(i * 5.1 + q)
            if any(abs(x - t) < 0.05 for t in DIAG): continue
            D.run(at, x, lap(x), u, 0.0075 + 0.006 * hsh(i + q), 'blod' if i % 3 else 'grums', k * (0.6 + 0.4 * hsh(i * 3 + q)), H, q + i, -0.012, floor=strake_z(x) + 0.030)
            if u > 0.19: D.run(at, x - 0.012, strake_z(x) - 0.027, 0.10 + 0.14 * hsh(i * 9 + q), 0.007, 'grums', k * 0.6, H, q + 20 + i, -0.012)
    # the bilge's outlet and the tank's vent to starboard
    D.outlet(R, 1.24, 0.705, 0.052, 0.013, 'grums', 0.7, H, 5.5, floor=strake_z(1.24) + 0.028); D.outlet(R, 1.235, strake_z(1.24) - 0.027, 0.27, 0.017, 'grums', 0.72, plate_, 6.5, -0.015, (bt(1.24),), WL)
    D.run(R, 1.47, 0.890, 0.15, 0.007, 'svart', 0.5, H, 7.5)
    # the transom: brown from the lifting eyes and the ladder's feet, black under the fender's stumps, the pods' after faces stained at the water
    T = lambda y, z, o: (V((XT - o, y, z)), V((-1, 0, 0))); B = lambda y, z, o: (V((-o, y, z)), V((-1, 0, 0)))
    for i, y in enumerate((-0.86, 0.94)):
        for d, l in ((-0.036, 0.24), (0.034, 0.17)): D.run(T, y + d, 0.893, l, 0.008, 'rust', 0.55, H, 90 + i * 3 + l, 0.0, floor=ZP + 0.02)
    for sg in (1, -1): D.fringe(T, sg * (YP + 0.04) if sg > 0 else -1.02, 1.02 if sg > 0 else -(YP + 0.04), zs(XT) - RUB_Z - RUB_W / 2 - 0.004, 10, 0.16, 'svart', 0.5, H, 93 + sg, 0.0055, floor=ZP + 0.02); D.tide(B, *((YP + 0.03, 0.92) if sg > 0 else (-0.92, -YP - 0.03)), bt(0.0) + 0.002, lambda y: 0.05, 'groent', 0.55, H, 95 + sg)
    for y in (0.62, 0.86): D.run(B, y, ZP - 0.012, 0.13, 0.007, 'rust', 0.45, H, 97 + y)
    if Q < 2: return D.done()
    # inside: runs under the rail's edge, most under the holders and by the board; blood and mud on the floor; the console's rail feet
    for sg in (1, -1):
        L = lambda x, z, o, sg=sg: (V((x, sg * (yi(x) - o), z)), V((0, -sg, 0))); rb = [(x - 0.02, x + 0.02) for x in RIBS[sg]]; e = 5.0 * sg
        D.fringe(L, XB1 + 0.05, X_CAST - 0.05, lambda x: zs(x) - 0.012, 6, 0.17, 'grums', 0.45, IN, 100 + e, 0.0055, rb, floor=PZ1 + 0.03)
        for i, x in enumerate(RODS): D.run(L, x + 0.004, zs(x) - 0.012, 0.15, 0.009, 'grums', 0.6, IN, 110 + i + e, floor=PZ1 + 0.03)
        D.fringe(L, XB1 + 0.05, X_CAST - 0.05, PZ0 - 0.004, 5, 0.12, 'grums', 0.45, IN, 120 + e, 0.006, rb, floor=Z_SOLE + 0.01)
    L = lambda x, z, o: (V((x, yi(x) - o, z)), V((0, -1, 0)))
    for i in range(7): x = 2.36 + 0.075 * i + 0.03 * hsh(i); D.run(L, x, zs(x) - 0.012, 0.09 + 0.15 * hsh(i * 2.2), 0.008, 'blod', 0.62, IN, 130 + i, floor=PZ1 + 0.03)
    S_ = lambda x, y, o: (V((x, y, Z_SOLE + o)), V((0, 0, 1)))
    for i, (x, y, r, k, kd) in enumerate(((2.62, 0.78, 0.11, 0.62, 'blod'), (2.42, 0.66, 0.06, 0.55, 'blod'), (2.80, 0.62, 0.075, 0.5, 'blod'), (3.05, 0.86, 0.09, 0.45, 'grums'), (3.30, -0.72, 0.13, 0.40, 'grums'), (2.70, -0.80, 0.07, 0.40, 'blod'), (1.55, -0.30, 0.09, 0.35, 'grums'), (1.60, 0.24, 0.10, 0.35, 'grums'))): D.patch(S_, x, y, r, kd, k, FL, i * 1.9, 1.25, 0.85)
    N_ = lambda sg: (lambda x, z, o: (V((x, sg * (CW + o), z)), V((0, sg, 0))))
    for sg in (1, -1):
        for i, (x, z, l) in enumerate(((2.045, 0.935, 0.20), (2.36, CTOP - 0.107, 0.13))): D.run(N_(sg), x, z, l, 0.007, 'grums', 0.5, C['box'], 140 + i + sg)
    G_ = lambda y, x, o: (V((x, y, zs(x) + o)), V((0, 0, 1)))                                              # (the rail's top by the board: stained)
    for i, x in enumerate((2.34, 2.52, 2.71, 2.86)): D.patch(lambda u, v, o: (V((u, v, zs(u) + o)), V((0, 0, 1))), x, yi(x) + 0.075, 0.034 + 0.02 * hsh(i), 'blod', 0.5, C['gun'], i * 2.7, 1.5, 0.7)
    return D.done()

LAMP_S = (5.42, 0.40); POLE = (0.85, 1.05)
def lamp_z(): return zs(LAMP_S[0]) + 0.045
def white_z(): return lamp_z() + 1.05
def lanterns(A, fine=True):
    """the sidelights on the bow deck, each with its screen inboard; the all-round white on its pole at the port quarter, which carries
    the ensign too (pole)"""
    for sg, m in ((1, C['lred']), (-1, C['lgreen'])):
        F.side_lantern(A, (LAMP_S[0], sg * LAMP_S[1], lamp_z()), (1, 0, 0), (0, sg, 0), m, C['frame'], C['dark'], foot=0.015)
    x, y = POLE; zb = zs(x)
    acyl(A, (x, y, zb - 0.002), (x, y, zb + 0.03), 0.032, lambda z: C['steel'], seg=14 if Q == 2 else 6)
    acyl(A, (x, y, zb + 0.03), (x, y, white_z() - 0.065), 0.014, lambda z: C['steel'], seg=10)
    F.allround_lantern(A, (x, y, white_z()), C['lwhite'], C['frame'])


# ---------- the outboard and its propeller (parts of their own; they turn in the game) ----------
PIVOT = (XT, 0.0, ZN)
OBM = {}
def outboard(fine=True, hp=60, nm='outboard', pn='prop'):
    A = Acc(nm); P = Acc(pn)
    M_ = {'cowl': C['motor'], 'band': C['motor2'], 'leg': C['leg'], 'steel': C['steel'], 'chrome': C['chrome'], 'dark': C['dark'], 'rubber': C['rubber'], 'anode': C['anode'], 'prop': C['prop']}
    pc = F.outboard(A, P, (XT, 0.0, ZN), hp, M_, shaft=0.635, fine=fine)
    OBM[pn] = tuple(round(v, 4) for v in pc)
    return A.done(35, tint=lambda p, m, n: (wear(p, m, n) or [1.0, 1.0, 1.0])[:3]), P.done(60)
PROPC = (XT - 0.66, 0.0, ZN - 0.635 - 0.165)
# the 90 hp outboard (D6, EQUIP.motor90): the same motor at 90 hp (the powerhead and the gearcase grow with hp ** 0.3), its own parts
# outboard90 and prop90, which the game draws when the player has bought it (view3d/12-skiff.js, 13-instruments.js drawSkiff)
S90 = (90 / 60.0) ** 0.3
PROPC90 = (XT - 0.66 * S90, 0.0, ZN - 0.635 - 0.165 * S90)


# ---------- the wheel and the throttle, only for the renders (the game draws its own, turning) ----------
WHEEL = (1.995, 0.0, 1.12); TILT = 0.35; LEVER = (2.10, -0.345, 1.05)
def wheel_part():
    """the steering wheel (fittings.helm_wheel) at the origin, its axis aft toward the skipper: the part 'wheel', which the game turns
    at skiff.wheel, tilted by wheelTilt (13-instruments.js)"""
    A = Acc('wheel'); F.helm_wheel(A, (0, 0, 0), (-1, 0, 0), 0.19, C['cush'], C['steel'], C['dark']); return A.done(40)

def render_only():
    w = wheel_part(); w.name = 'r_wheel'; w.location = WHEEL; w.rotation_euler = (0, TILT, 0)
    objs = [w]
    objs.append(box('r_lever_box', LEVER[0] - 0.08, LEVER[0] + 0.08, -0.36, -0.336, LEVER[2] - 0.08, LEVER[2] + 0.08, C['dark']))
    objs.append(cyl('r_lever', (LEVER[0], -0.36, LEVER[2]), (LEVER[0] - 0.03, -0.37, LEVER[2] + 0.17), 0.012, C['dark'], 8))
    return objs


def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); fine = Q > 0
    HOLE_AT.clear(); LIDS.clear()
    M = Mesh('hull'); hull_shell(M, fine)
    if fine: assert len(HOLE_AT) == len(HOLES) + 2 * len(RODS), HOLE_AT.keys()          # (the outlets were never cut: a station stood in the middle of each)
    for z in (Z_BOT, Z_BT):
        g = [f for f in M.bm.faces if f[M.paint]]
        ge = list(set([e for f in g for e in f.edges])); gv = list(set([v for f in g for v in f.verts]))
        bmesh.ops.bisect_plane(M.bm, geom=g + ge + gv, dist=1e-6, plane_co=(3.0, 0, z), plane_no=V((-SLB, 0, 1)).normalized())
    for f in M.bm.faces:
        if f[M.paint]: f.material_index = M.mi(side_mat(f.calc_center_median()))
    hull = tint(M.done(30))
    A = Sheet('fit'); on_hull(A, fine); fittings(A, fine); seat(A, fine); lanterns(A, fine); gutting_board(A)
    objs, glass = console(fine); ds = dirt() if fine else None
    out = [hull, A.done(35)] + [o if o.data.color_attributes.get('PSH') else tint(o) for o in objs] + ([ds] if ds else [])
    if not glass: glass = [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]
    return out, glass

def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


def cap_obj():
    """the lid inside the gunwales (depth only in the game, so the sea does not show in the open boat)"""
    xs = [x for x in stations(True) if XT <= x <= X_BOW]
    ring = [(x, -yi(x), zs(x) - 0.03) for x in xs] + [(x, yi(x), zs(x) - 0.03) for x in reversed(xs)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in ring]); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    o = obj_from_bm('CAP', bm, [C['gun']]); o.hide_render = True
    return o


def to_game(p): return (-p[1], p[2] - WL, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])
def rel_game(c):
    g = to_game(c); return lambda p: tuple(a - b for a, b in zip(to_game(p), g))

NET_AT = (1.70, -0.655)     # the net tub, abreast the console's back (it stood at 1.50, under the knees of the one who feeds the nets out)
TUB = (3.47, 0.52)          # the catch tub's place on the sole forward of the console, port side (a 460 l tub, 04.11.2026)
ICEBOX = (2.60, 0.82)       # the ice box under the gutting board (a 300 l tub at 0.5, 04.11.2026)
BLEED = (1.92, 0.75)        # the bleeding tub on the sole just aft of the gutting board, by the one who guts (04.11.2026)
def kit_places(G):
    """the places where the game sets the deck kit (tools/deck; nothing that can be bought is modelled in, only its place, 19.10.2026):
    the ring buoy on the inside of the starboard side aft by the skipper's seat, its bracket under the gunwale's edge (a spare place
    on the port side); the fish tubs (Jonas 04.11.2026: the boat has no hold, so the catch lies in white 500 kg tubs on deck, as many
    as her capacity; docs/planer/fiskekar-dekk.md): the first on the sole forward of the console to port (TUB), clear of the casting
    deck forward and of the gutting board aft; there is no room for a second ([x, y, z, ry, litres, the place it stands on, -1: the deck]);
    the ice box under the gutting board (ICEBOX: [x, y, z, ry, scale]); the freight on the casting deck.
    The line tubs and the net tub on the sole aft, to starboard of the skipper and abaft the console, where the gear goes out over the
    starboard quarter clear of the outboard (OB5 09.11.2026, om-bord.md 4.2; Jonas: «at utstyr står plassert på rasjonelle og logiske
    plasser»): they stood forward of the fisher and on the casting deck, so the gear set over the stern ran through the console and the
    skipper (F20). The line tubs two along the boat (ry: the pair forward, n: two to a layer, the rest stacked on them; two across do
    not fit between the skipper and the liner), the net tub at 0.62 of the 460 l tub (s), between the bench and the console"""
    r = lambda a: round(a, 3)
    return {'buoys': [G(1.63, -(yi(1.63) + 0.004), zs(1.63) - 0.04) + [r(-math.pi / 2)], G(2.42, yi(2.42) + 0.004, zs(2.42) - 0.04) + [r(math.pi / 2)]],
            'tubs': [G(TUB[0], TUB[1], Z_SOLE) + [0.0, 460, -1]],
            'iskasse': G(ICEBOX[0], ICEBOX[1], Z_SOLE) + [0.0, 0.5],
            'garn': {'at': G(NET_AT[0], NET_AT[1], Z_SOLE), 'ry': 0.0, 's': 0.62},
            'stamps': {'at': G(1.40, -0.58, Z_SOLE), 'ry': r(math.pi / 2), 'n': 2},
            'cargo': [G(4.70, 0.0, Z_CAST) + [0.0]]}

# the boat's own anchor (tools/deck/anker.py, drawn and let go by the game): its kind and mass, the fairlead (the bow roller's top)
def bower(G):
    return {'kind': 'plog', 'kg': 4, 'fair': G(5.95, 0, zs(5.7) + 0.055), 'side': 0}

SKIP_X = 1.58                                         # where the skipper stands, clear of the seat
def screens(G):
    """the corners of the live screens (the game's plotter, gauges and VHF), in the order texQuad takes them (bottom left, bottom
    right, top right, top left as seen by the skipper), 2 mm proud of the bezels"""
    out = {}
    u = V((0.35, 0, 1)); n = V((-1, 0, 0.35)).normalized(); o = V((SCR_X, 0, CTOP + 0.05)) + n * 0.0065
    for nm, (y0, y1, h) in SCR.items():
        # the skipper looks forward (+x), so his left is +y: bottom left is y1
        out[nm] = [G(*(o + V((0, y1, 0)))), G(*(o + V((0, y0, 0)))), G(*(o + V((0, y0, 0)) + u * h)), G(*(o + V((0, y1, 0)) + u * h))]
    return out

def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]
    sole = round(Z_SOLE - WL, 3); gwz = lambda x: zs(x) - WL
    rgy = lambda x: round(hbs(x) - GW / 2, 3)            # the middle of the starboard gunwale (game x is to starboard)
    names = []
    for sg, xs in ((1, [4.95 - 0.70 * k / 12 for k in range(13)]), (-1, [4.25 + 0.70 * k / 12 for k in range(13)])):
        B = []; T = []
        for x in xs:
            for arr, dz in ((B, 0.31), (T, 0.13)):
                z = zs(x) - dz; y = y_at(x, z) + 0.012; arr.append(G(x, sg * y, z))
        names.append([B, T])
    gw_ = lambda x, up: [rgy(x), round(gwz(x) + up, 3), round(-(x - XM), 3)]
    sk = {'sole': sole, 'wheel': G(*WHEEL), 'wheelTilt': TILT, 'lever': G(LEVER[0], -0.38, LEVER[2]), 'motor': G(*PIVOT),
          'prop': [round(a - b, 3) for a, b in zip(to_game(PROPC), to_game(PIVOT))],
          'prop90': [round(a - b, 3) for a, b in zip(to_game(PROPC90), to_game(PIVOT))],
          'tub': G(TUB[0], TUB[1], Z_SOLE), 'fisher': G(2.90, -0.45, Z_SOLE), 'reel': gw_(2.95, 0.215),
          # the work aboard (OB5 09.11.2026, om-bord.md 4.2, as OB1 on the wooden boat): the line hauler on its post (tools/gear/haler.py)
          # just forward of the fisher, its foot on the sole inside the starboard liner (haulFoot) and the sheave at a man's chest (haul,
          # as snekke23.py); the jigging machines either side of it on the starboard gunwale, clear of its arm (they stood at 2.70, 3.30
          # and 3.85, the middle one where the post stands)
          'haul': G(3.32, -0.86, Z_SOLE + 1.125), 'haulFoot': G(3.32, -0.86, Z_SOLE),
          'mach': [gw_(x, 0.13) for x in (2.62, 3.80, 2.10)], 'stack': G(1.40, -0.58, Z_SOLE), 'charm': G(2.16, -0.20, 1.69),
          # the nets come in by hand over the starboard rail abreast the fisher (valg 21 B: no net hauler under 7.5 m)
          'rail': gw_(3.00, 0.04),
          # setting: the gear goes out over the starboard quarter (set) between the rod holders, clear of the outboard in its well; the
          # hand sits on the starboard bench beside it (setter, his body turned to it) and feeds it out from the tubs on the sole in front
          # of him, while the skipper steers at the console. Hauling: the hand stands forward of the fisher on the starboard side of the
          # sole (coil), clear of the catch tub to port, with the tub he coils the line into at his feet against the liner (coilTub).
          # At the quay the skipper takes the lines himself, inboard of each cleat (moor: forward of the console amidships, on the
          # casting deck at the bow, abaft the starboard bench at the stern)
          'set': gw_(1.32, 0.02), 'setter': G(0.95, -0.55, 0.96 - 0.46) + [0.95],
          'coil': G(3.66, -0.24, Z_SOLE), 'coilTub': G(3.70, -0.70, Z_SOLE),
          'moor': {'mid': G(2.62, -0.55, Z_SOLE), 'bow': G(4.50, -0.28, Z_CAST), 'stern': G(1.22, -0.62, Z_SOLE)},
          'skipper': G(SKIP_X, 0.0, Z_SOLE), 'seat': G(0.95, 0.55, 0.96 - 0.46), 'filler': G(FILL[0], -(hbs(FILL[0]) - FILL[1]), zs(FILL[0]) + 0.02), 'names': names,
          'scr': screens(G)}
    # the name on her quarters under the plate's edge (as the wooden boat's: from aft on starboard, from forward on port)
    # and so with the registration mark and the call sign under it, at the bow (the search in vessel3d.js found no place clear of the fenders)
    def letters(R):
        out = []
        for sg in (-1, 1):
            X = [R[0] + (R[1] - R[0]) * k / 12 for k in range(13)]; X = X if sg < 0 else X[::-1]
            out.append([[G(*skin(x, zs(x) - R[3], sg, 0.006)[0]) for x in X], [G(*skin(x, zs(x) - R[2], sg, 0.006)[0]) for x in X]])
        return out
    x, y = POLE
    return {'names': letters(NAMES), 'marks': letters(MARKS), 'calls': letters(CALLS), 'runs': 1, 'bower': bower(G), 'eye': G(1.62, 0.0, Z_SOLE + 1.62), 'skipperAt': G(SKIP_X, 0.0, Z_SOLE), 'hp': -0.40, 'fov': 62,
            'crewSpots': [G(0.95, 0.55, 0.96 - 0.46) + [0.0]], 'hauler': sk['haul'], 'filler': sk['filler'], 'pole': G(x, y, white_z() - 0.10),
            # typed lights (B8; rule 23 (d)(i): she makes 24 kn): the sides on the bow deck, the all-round white on its pole at the port
            # quarter, 1.05 m over the sides (annex I 2(d)) and within a metre of the ensign (mastTop: no pennant)
            'lights': [[G(LAMP_S[0], LAMP_S[1], lamp_z()), [1, 0.12, 0.1], 'port'], [G(LAMP_S[0], -LAMP_S[1], lamp_z()), [0.1, 1, 0.35], 'stbd'], [G(x, y, white_z()), [1, 0.95, 0.85], 'allround']],
            'deck': {'y': sole, 'z': round(-(1.2 - XM), 3)}, 'gw': round(gwz(3.0), 3), 'stern': round(XM + 0.1, 3), 'bow': -2.2, 'side': 0.83,
            'beam': 2.45, 'pl': 2.4, 'rl': 1.0, 'open': True, 'hand': True, 'skiff': sk,
            # the work at sea, in its order (Jonas 31.10.2026: «logisk og realistisk»): the fisher at the starboard rail forward of the
            # console by the hauler; the bleeding tub on the sole just aft of the gutting board (Jonas 04.11.2026: «Bløggekaret må stå
            # rett ved sløyebord/benk»; it stood forward of the fisher, who stood in it), the fisher tosses the bled fish over to it; the
            # gutting board is the boat's own, across the port gunwale abreast the console (own:
            # the game draws no table; top: where the fish lie), the one who guts on the sole between it and the console; the iced
            # catch in the 460 l tubs forward of the board (kit.tubs, TUB)
            # (mate: the second at the deck work, OB5: with no place of his own the game put him 0.62 m outboard of the bleeding tub,
            # outside the port side over the sea; he stands on the starboard side of the sole by the catch tub, facing it to port (the
            # fourth number, his heading in the boat), and ices the gutted fish in it, clear of the one at the board)
            'work': {'table': G(sum(GUT) / 2, 0.92, Z_SOLE), 'tub': G(BLEED[0], BLEED[1], Z_SOLE), 's': 0.75, 'own': True, 'top': round(gut_top() - WL, 3),
                     'mate': G(3.30, -0.30, Z_SOLE) + [round(-math.pi / 2, 3)]}, 'kit': kit_places(G)}


# ---------- the checks against the tables, the data and the rules ----------
def check():
    out = []
    xs = [XT + (XF - XT) * i / 400 for i in range(401)]
    def area(x, wl=WL):
        s = section(x); a = 0.0
        for (y0, z0), (y1, z1) in zip(s, s[1:]):
            za, zb = min(z0, wl), min(z1, wl)
            if z1 > z0 and za < wl: a += (y0 + y1) / 2 * (zb - za)
        return 2 * a
    def vol(wl):
        A_ = [area(x, wl) for x in xs]; v = sum((A_[i] + A_[i + 1]) / 2 * (xs[i + 1] - xs[i]) for i in range(400))
        s = section(XT); pa = 0.0
        for (y0, z0), (y1, z1) in zip(s, s[1:]):
            za, zb = min(z0, wl), min(z1, wl)
            if z1 > z0 and za < wl: pa += max(0.0, (y0 + y1) / 2 - YP) * (zb - za)
        return v + 2 * pa * XT
    v = vol(WL); wl1 = WL
    for _ in range(40):
        if vol(wl1) * 1.025 > DISP: wl1 -= 0.005
        else: break
    out.append(('deplasement %.2f t ved vannlinja %.2f mot %.1f t i VESSELS (den tomme båten, valg 18 A: høyst 5 %% fra); %.1f t gir vannlinja %.2f' % (v * 1.025, WL, DISP, DISP, wl1), abs(v * 1.025 - DISP) / DISP <= 0.05))
    out.append(('lengde %.2f m (podene til stevnen; baugrulla til %.2f) mot %.1f' % (XF, 5.95 + 0.035 * 1.1, L), abs(XF - L) / L < 0.03))
    mb = max(hbs(x) for x in xs)
    out.append(('største bredde ved ripa %.3f m, over fenderlista %.3f, mot %.2f' % (2 * mb, 2 * mb + 2 * RUB_H, BEAM), abs(2 * mb + 2 * RUB_H - BEAM) / BEAM < 0.05))
    out.append(('dybde midtskips %.2f m, fribord %.2f m' % (zs(3.0), zs(3.0) - WL), 1.0 <= zs(3.0) <= 1.2))
    out.append(('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (white_z() - lamp_z()), white_z() - lamp_z() >= 1.0))
    x, y = POLE
    out.append(('flagget på lyktestanga, %.2f m under lykta (spillet: en hvit lykt mer enn 1 m fra flaggstanga er en mast)' % 0.10, True))
    out.append(('propellen %.3f m under kjølen, skroget klar av motorbeinet' % (0.0 - (PROPC[2] - 0.17)), PROPC[2] + 0.17 < 0.0 + 0.10))
    out.append(('motorbrønnen: gulvet %.2f over vannlinja, hakket %.2f over dørken' % (ZWF - WL, ZN - Z_SOLE), ZWF > WL + 0.2))
    # what stands on her side and her rail keeps clear of each other: the name, the strake, the slanting fenders, the mark at the bow
    a = min(zs(x) - NAMES[3] - strake_z(x) - 0.027 for x in (NAMES[0], NAMES[1])); b = min(DIAG) - DLEAN - 0.024 - NAMES[1]; c = MARKS[0] - max(DIAG) - 0.024; d = min(min(zs(x) - MARKS[3] - strake_z(x) - 0.030 for x in (MARKS[0], SX1)), CALLS[0] - SX1 - 0.03)
    out.append(('navnet på låringen: %.3f m over slitelista, %.3f m fra første skrålist; merket i baugen %.3f m fra den siste, det og kallesignalet %.3f m fra slitelista' % (a, b, c, d), a > 0.01 and b > 0.05 and c > 0.04 and d > 0.015))
    a = min(abs(q - x) for q in (1.68, *R_PORT[:2], *R_BOW[:2]) for x in (*RODS, 0.95, 4.45)); b = min(hbs(x) - 0.052 - 0.0135 - (yi(x) + 0.095 + 0.037) for x in RODS if x > R_PORT[0])
    out.append(('rekkerørene: føttene %.3f m fra stangholdere og pullerter langs ripa, røret %.3f m utenfor stangholderne' % (a, b), a > 0.06 and b > -0.015))
    # the skipper and the gear round the console: his legs (0.10 m thick) before the seat's cushion, the net tub between the console and the side, and off the knees of the one on the bench
    hw = 0.62 * 0.5; hl = 0.62 * 0.6; a = SKIP_X - 0.10 - (SEAT_X + 0.155); b = -NET_AT[1] - hw - CW - 0.0; c = yi(NET_AT[0] + hl) - 0.024 + NET_AT[1] - hw; d = NET_AT[0] - hl - (1.06 + 0.16)
    out.append(('skipperens legger %.3f m foran stolputa; garnkaret %.3f m fra konsollen, %.3f m fra sida, kanten %.3f m foran benkeputa + 16 cm' % (a, b, c, d), a >= 0.02 and b >= 0.0 and c > 0.0 and d > 0.05))
    for s, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + s)
    return all(o for _, o in out)


SHOTS = [('bow3q', (8.5, -5.6, 2.6), (2.9, 0, 0.8), 35), ('stern3q', (-3.6, 4.4, 2.8), (2.4, 0, 0.7), 35), ('side', (2.9, -11.5, 1.0), (2.9, 0, 0.9), 35),
         ('above', (6.5, -4.5, 6.5), (2.8, 0, 0.6), 35), ('cockpit', (0.3, -1.6, 2.3), (3.2, 0.2, 0.7), 26)]

# qa/shots.py's own views
EYE = (1.60, 0.0, Z_SOLE + 1.62); K5 = ((0.1, -1.3, 2.7), (3.1, 0.1, 0.7))
CLOSE = [('c_bow', (7.9, -2.4, 1.9), (5.0, -0.3, 0.9), 45, True, False), ('c_stern', (-2.0, -2.0, 1.9), (0.7, 0.0, 0.8), 40, True, False), ('c_side', (2.6, -3.4, 1.15), (2.6, -1.0, 0.75), 40, True, False),
         ('c_con', (0.75, -0.55, 1.95), (2.2, 0.05, 1.05), 28, True, False), ('c_front', (4.1, 0.75, 1.9), (2.3, -0.05, 0.95), 32, True, False), ('c_bench', (2.35, 0.85, 1.75), (0.9, 0.1, 0.72), 28, True, False),
         ('c_plan', (2.9, 0.001, 9.0), (2.9, 0.0, 0.7), 42, True, False), ('c_gut', (1.6, 0.05, 1.9), (2.6, 1.0, 1.1), 35, True, False)]

# the middle version (lodm) under bpyutil's 40 000: the game draws the outboard (1 828 triangles) and the propeller (1 344) on top of it,
# and the middle model with them must stay within the 120 000 points vessel3d allows (the same as the wooden boat, 31.10.2026)
# (28.12.2026: built by the script, middle(), not collapsed: the plate edges and the names' field stay whole)

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check()
    reset(); colours()
    solids, glass = build(True)
    join(solids, 'BOAT0'); join(glass, 'GLASS0')
    ob, pr = outboard(True); ob9, pr9 = outboard(True, 90, 'outboard90', 'prop90'); ob9.hide_render = pr9.hide_render = True; ro = join(render_only(), 'RENDER_ONLY'); wh = wheel_part(); wh.hide_render = True
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'sk', WL, SHOTS)
    ro.hide_render = True
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'skiff', 'name': 'Aluminiumsbåt 19 fot med midtkonsoll (5,9 m)', 'len': L, 'beam': BEAM, 'draft': 0.6,
          'anchors': anchors()}
    more = [{'name': 'cap', 'obj': cap_obj}, {'name': 'outboard', 'obj': ob, 'xf_p': rel_game(PIVOT), 'ao': True, 'show': True},
            {'name': 'prop', 'obj': pr, 'xf_p': rel_game(PROPC), 'ao': False, 'show': True},
            # (the 90 hp baked with the 60 hp hidden: they stand in the same place)
            {'name': 'outboard90', 'obj': lambda: (setattr(ob, 'hide_render', True), setattr(ob9, 'hide_render', False), ob9)[2], 'xf_p': rel_game(PIVOT), 'ao': True, 'show': False},
            {'name': 'prop90', 'obj': pr9, 'xf_p': rel_game(PROPC90), 'ao': False, 'show': False},
            {'name': 'wheel', 'obj': wh, 'xf_p': lambda p: (-p[1], p[2], -p[0]), 'ao': False, 'show': False}]
    ro.hide_render = False
    export_boat(build, to_game, to_game_n, OUT, 'skiff59.glb', os.path.join(ROOT, 'src', 'data', 'boat-skiff59.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-skiff59-side.b64'), 2.9, 1.0, 7.0), dry='dry' in sys.argv, more=more, mid=middle, samples=128, shade_fix=even_shade)


if __name__ == '__main__':
    main()
