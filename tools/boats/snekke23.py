"""The first boat: Father's old 23 ft wooden boat with an inboard semi-diesel, a clinker-built double-ender (Jonas 05.10.2026: «Lag en
blender modell av den første båten spillerne skal få. Det er en 23fot trebåt med innenbords semidiesel ... Den må se slitt og gammel ut»).
Third version, 28.12.2026 (Jonas: «reviderte versjoner av alle båtene ... Start gjerne med trebåten», «båtene må lages på en slik måte de
lett kan "customizes" med farger»; docs/skipsmodeller/trebat-grunnlag.md kap. 9).

The lines are now measured, not guessed: a drawing at 1:10 of a Norwegian clinker snekke for sail and motor built in 1939 (6.30 m over the
stems, 1.96 m wide, 18 mm pine on oak), its profile, plan and eleven frames. The seven laps a side were traced in the profile and their
half-breadths read off the frames, then scaled to this boat (length x 1.11, breadth x 1.15, height x 1.12: the drawing's draught aft becomes
the game's 0.62 m). Two things are not the drawing's: the body under water is a tenth deeper and a little fuller (heavier()), since she
weighs 1.9 t with the engine and the drawn boat 1.2 t at that scale, and the floorboards lie over the waterline, since the game draws
the sea over anything below it.

Eight strakes a side, each its own plank: the lower edge lies outside the one below, the lands fair into the rabbet at the hood ends
(the gains), butts where the drawing has them, rivets in the laps and through the frames. A curved stem and sternpost, a keel with drag,
the propeller in the opening between the deadwood and the rudder, a broad outboard rudder with the tiller through its head and a tiller
comb over the stern. Inside: eleven sawn frames joggled to the planks, risers, three thwarts with their knees, the sunken foredeck and
stern platform, the washboard (skvettgangen) with its coaming and the fender list outside, the engine box with the single cylinder and its
flywheel. The old tarpaulin on the foredeck, the oars, the gutting table across the port side. No fenders, no stem band, no raft and no
lifebuoy (Jonas); nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026).

The paint shop (Jonas 28.12.2026): zone 1 is the planking outside, over the bottom paint; zone 2 the fender list; zone 3 the thwarts and the
engine box; zone 4 the washboard, the foredeck, the stern platform and the floorboards. Unpainted she is old oiled wood. Every painted face
carries its plank's own shade, grain and dirt in the shade byte (PSH), so she is still a boat of planks when she is painted.

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/snekke23.py            -> src/data/boat-snekke23.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/snekke23.py fast dry   -> no renders to look at, and the GLB only in tools/boats/out
    python3.11 tools/boats/snekke23.py check      -> the checks against the tables only

Frame: x forward from the sternpost's aft face at its head, y to port, z up from the bottom of the heel; the waterline is z = WL."""
import os, sys, math, random, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import fittings as F
from mathutils import noise

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
L = 7.0; BEAM = 2.26; WL = 0.62; XM = 3.4   # 23 ft; the waterline 0.62 m over the heel; the game's origin amidships
XA = 0.0; XF = L                             # (qa/shots.py's cameras)
DISP = 1.9                                   # tonnes (VESSELS.trebat)
SID = 0.045                                  # half the siding of the keel, stem and posts: the planking lands in the rabbet at y = SID
NSTRAKE = 8; PLANK = 0.018; LAPW = 0.028     # eight strakes a side, 18 mm, the lap 28 mm wide
Z_FLOOR = 0.66                               # the floorboards, just above the waterline (the game draws the sea over anything below it)
ENG = (2.30, 3.25, 0.365, 1.18)              # the engine box: x0, x1, half-width, top (a wrasse pot, 0.42 m, stands between it and the coaming)
CYL = (2.95, 0.05)                           # the cylinder's axis (x, y)
EXH = (2.46, -0.27, 1.90)                    # the exhaust's mouth
PROP = (0.53, 0.0, 0.262); PROP_R = 0.19     # the propeller's hub and radius (15 in, a common size for 8 hp at 800 rpm)
SKIP_Y = 0.41                                # where the skipper sits, port of the tiller: the pots stand aft beside his shins
SEAT = 1.02                                  # the aft thwart's top, where the skipper sits
POLE_TOP = (-0.27, 0.0, 2.66)                # the ensign staff's top on the rudder head: above the all-round light, so the game takes her
                                             # for a boat without a mast and flies no pennant (13-instruments.js mastTop, penshot)
TILLER = ((-0.105, 0.0, 1.47), (1.02, 0.0, 1.43))        # the tiller from the rudder's axis to the grip
Q = 2                                        # the level being built: 2 near, 1 middle, 0 far
C = {}


# ---------- curves ----------
class Tab:
    """a monotone cubic through (x, y) pairs (as bpyutil.interp, Fritsch-Carlson), with its slopes worked out once"""
    def __init__(s, tab):
        tab = sorted(tab); s.xs = [p[0] for p in tab]; s.ys = [p[1] for p in tab]; n = len(tab); xs, ys = s.xs, s.ys
        d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
        m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
        for i in range(n - 1):
            if d[i] == 0: m[i] = m[i + 1] = 0
            else:
                a = m[i] / d[i]; b = m[i + 1] / d[i]; q = a * a + b * b
                if q > 9: t = 3 / math.sqrt(q); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]
        s.m = m
    def __call__(s, x):
        xs, ys, m = s.xs, s.ys, s.m
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = bisect.bisect_right(xs, x) - 1; h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return ys[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + h * m[i] * (t ** 3 - 2 * t ** 2 + t) + ys[i + 1] * (-2 * t ** 3 + 3 * t ** 2) + h * m[i + 1] * (t ** 3 - t ** 2)

class Cub:
    """a natural cubic spline through (x, y) pairs (a batten: no break in the curvature), straight on past its ends"""
    def __init__(s, pts):
        s.xs = xs = [p[0] for p in pts]; s.ys = ys = [p[1] for p in pts]; n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]
        a = [0.0] * n; b = [1.0] * n; c = [0.0] * n; d = [0.0] * n
        for i in range(1, n - 1): a[i] = h[i - 1]; b[i] = 2 * (h[i - 1] + h[i]); c[i] = h[i]; d[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
        for i in range(1, n): w = a[i] / b[i - 1]; b[i] -= w * c[i - 1]; d[i] -= w * d[i - 1]
        m = [0.0] * n; m[-1] = d[-1] / b[-1]
        for i in range(n - 2, -1, -1): m[i] = (d[i] - c[i] * m[i + 1]) / b[i]
        s.m = m; s.h = h
        s.k0 = (ys[1] - ys[0]) / h[0] - h[0] * (2 * m[0] + m[1]) / 6; s.k1 = (ys[-1] - ys[-2]) / h[-1] + h[-1] * (2 * m[-1] + m[-2]) / 6
    def __call__(s, x):
        xs, ys, m = s.xs, s.ys, s.m
        if x <= xs[0]: return ys[0] + s.k0 * (x - xs[0])
        if x >= xs[-1]: return ys[-1] + s.k1 * (x - xs[-1])
        i = bisect.bisect_right(xs, x) - 1; H = s.h[i]; u = xs[i + 1] - x; t = x - xs[i]
        return (m[i] * u ** 3 + m[i + 1] * t ** 3) / (6 * H) + (ys[i] / H - m[i] * H / 6) * u + (ys[i + 1] / H - m[i + 1] * H / 6) * t

def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def curve(pts, n):
    """n points along a smooth curve through pts (2D), by its length"""
    s = [0.0]
    for a, b in zip(pts, pts[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    X = Cub(list(zip(s, [p[0] for p in pts]))); Y = Cub(list(zip(s, [p[1] for p in pts])))
    return [(X(s[-1] * i / (n - 1)), Y(s[-1] * i / (n - 1))) for i in range(n)]


# ---------- the lines: the drawing's, scaled (metres) ----------
# the laps from the lowest to the highest and the sheer strake at the fender list's lower edge, (x, half-breadth, height) of each plank's
# lower outside corner, traced in the drawing's profile and read off its eleven frames; both ends in the rabbet
LANDS = [
    [(0.915, 0.045, 0.316), (0.966, 0.057, 0.315), (1.118, 0.084, 0.309), (1.364, 0.112, 0.304), (1.695, 0.132, 0.302), (2.098, 0.149, 0.307), (2.558, 0.165, 0.322), (3.057, 0.176, 0.344), (3.576, 0.180, 0.368),
     (4.095, 0.178, 0.392), (4.595, 0.172, 0.419), (5.055, 0.156, 0.451), (5.458, 0.128, 0.483), (5.789, 0.093, 0.512), (6.035, 0.065, 0.538), (6.186, 0.049, 0.558), (6.237, 0.045, 0.557)],
    [(0.746, 0.045, 0.503), (0.801, 0.067, 0.499), (0.965, 0.120, 0.481), (1.230, 0.175, 0.460), (1.586, 0.221, 0.439), (2.021, 0.263, 0.418), (2.517, 0.302, 0.405), (3.055, 0.330, 0.410), (3.614, 0.337, 0.432),
     (4.174, 0.327, 0.464), (4.712, 0.306, 0.502), (5.208, 0.272, 0.548), (5.642, 0.221, 0.606), (5.999, 0.156, 0.664), (6.264, 0.096, 0.712), (6.427, 0.058, 0.742), (6.482, 0.045, 0.754)],
    [(0.528, 0.045, 0.664), (0.587, 0.072, 0.651), (0.762, 0.143, 0.619), (1.045, 0.238, 0.572), (1.426, 0.330, 0.520), (1.890, 0.402, 0.476), (2.420, 0.453, 0.451), (2.995, 0.487, 0.450), (3.593, 0.502, 0.471),
     (4.190, 0.490, 0.511), (4.765, 0.449, 0.567), (5.295, 0.386, 0.638), (5.759, 0.311, 0.719), (6.140, 0.229, 0.802), (6.424, 0.143, 0.876), (6.598, 0.073, 0.926), (6.657, 0.045, 0.944)],
    [(0.338, 0.045, 0.832), (0.400, 0.097, 0.808), (0.583, 0.210, 0.748), (0.881, 0.323, 0.680), (1.281, 0.424, 0.613), (1.769, 0.530, 0.552), (2.326, 0.627, 0.515), (2.930, 0.680, 0.514), (3.559, 0.682, 0.540),
     (4.187, 0.658, 0.580), (4.791, 0.612, 0.639), (5.348, 0.525, 0.728), (5.836, 0.396, 0.839), (6.237, 0.257, 0.946), (6.535, 0.143, 1.034), (6.718, 0.070, 1.095), (6.780, 0.045, 1.106)],
    [(0.229, 0.045, 0.963), (0.292, 0.098, 0.940), (0.481, 0.227, 0.870), (0.786, 0.378, 0.788), (1.198, 0.526, 0.716), (1.699, 0.664, 0.659), (2.271, 0.773, 0.621), (2.892, 0.831, 0.608), (3.537, 0.840, 0.624),
     (4.182, 0.814, 0.668), (4.803, 0.750, 0.739), (5.375, 0.636, 0.833), (5.876, 0.480, 0.944), (6.288, 0.315, 1.059), (6.593, 0.174, 1.161), (6.782, 0.079, 1.234), (6.845, 0.045, 1.265)],
    [(0.172, 0.045, 1.084), (0.237, 0.107, 1.062), (0.428, 0.263, 0.994), (0.738, 0.451, 0.914), (1.155, 0.628, 0.840), (1.663, 0.780, 0.778), (2.244, 0.896, 0.741), (2.873, 0.964, 0.737), (3.528, 0.980, 0.761),
     (4.182, 0.952, 0.804), (4.812, 0.877, 0.870), (5.392, 0.748, 0.963), (5.901, 0.570, 1.074), (6.318, 0.374, 1.186), (6.628, 0.201, 1.288), (6.819, 0.086, 1.366), (6.883, 0.045, 1.382)],
    [(0.142, 0.045, 1.194), (0.207, 0.121, 1.176), (0.399, 0.306, 1.116), (0.712, 0.517, 1.044), (1.132, 0.704, 0.978), (1.645, 0.859, 0.926), (2.229, 0.974, 0.897), (2.864, 1.034, 0.900), (3.523, 1.045, 0.927),
     (4.183, 1.024, 0.972), (4.818, 0.966, 1.034), (5.402, 0.845, 1.116), (5.915, 0.655, 1.215), (6.335, 0.432, 1.318), (6.648, 0.230, 1.412), (6.840, 0.093, 1.479), (6.905, 0.045, 1.498)],
    [(0.114, 0.045, 1.282), (0.180, 0.123, 1.265), (0.373, 0.318, 1.218), (0.688, 0.549, 1.167), (1.110, 0.754, 1.122), (1.626, 0.914, 1.087), (2.214, 1.029, 1.071), (2.852, 1.095, 1.078), (3.515, 1.110, 1.104),
     (4.179, 1.082, 1.143), (4.817, 1.015, 1.199), (5.405, 0.892, 1.274), (5.920, 0.701, 1.360), (6.343, 0.465, 1.443), (6.657, 0.244, 1.519), (6.851, 0.096, 1.576), (6.916, 0.045, 1.583)]]
# the sheer (the top of the sheer strake, under the washboard) and the coaming's top
zs = Cub([(0.10, 1.331), (0.61, 1.218), (1.089, 1.164), (1.58, 1.13), (2.059, 1.112), (2.549, 1.111), (3.029, 1.124), (3.519, 1.145), (4.009, 1.173), (4.489, 1.208), (4.979, 1.257), (5.458, 1.323), (5.949, 1.406), (6.428, 1.503), (6.925, 1.625)])
TILT = 0.045; WASHW = 0.19; COAM = 0.034     # the washboard: how much its inner edge stands over its outer one, its width, the coaming over it
def gun(x): return zs(x) + 0.008 + TILT + COAM                              # (the drawing's: 7.5 cm over the sheer amidships)
# the keel: straight from the heel to the scarf at the forefoot, with drag (the drawing has more; the body here is deeper)
KEEL = (0.61, 0.0, 5.25, 0.095); KD = 0.10   # x0, z0, x1, z1 of its underside; its depth under the rabbet
def zk(x): return KEEL[1] + (KEEL[3] - KEEL[1]) * max(0.0, x - KEEL[0]) / (KEEL[2] - KEEL[0])
# the rabbet: up the stem and up the sternpost, where the drawing's planks end; the forefoot led down to the deeper keel
RB_F = [(4.6, zk(4.6) + KD), (5.25, zk(5.25) + KD), (5.55, 0.232), (5.85, 0.328), (6.05, 0.432), (6.237, 0.557), (6.482, 0.754), (6.657, 0.944), (6.780, 1.106), (6.845, 1.265), (6.883, 1.382), (6.905, 1.498), (6.918, 1.600), (6.928, 1.700)]
RB_A = [(0.092, 1.385), (0.100, 1.331), (0.114, 1.282), (0.142, 1.194), (0.172, 1.084), (0.229, 0.963), (0.338, 0.832), (0.528, 0.664), (0.746, 0.503), (0.915, 0.316), (1.02, zk(1.02) + KD)]
_RF = curve(RB_F, 260); _RA = curve(RB_A, 200)
_RT = Tab([p for p in _RA] + [(x, zk(x) + KD) for x in (1.2, 1.8, 2.6, 3.4, 4.0, 4.5)] + [p for p in _RF if p[0] > 4.6])
def zr(x): return _RT(x)
_RD = Tab([(p[0][0], p[0][2]) for p in LANDS] + [(1.035, 0.136), (5.807, 0.385)] + [(p[-1][0], p[-1][2]) for p in LANDS])      # the drawing's own rabbet

def heavier(x, y, z):
    """the drawn body made to carry 1.9 t: the section stretched down from the sheer to the deeper rabbet, and up to a tenth fuller at the
    bilge, both fading out toward the ends, where the drawing's own planks land"""
    s = zs(x); r0 = _RD(x); r1 = zr(x); f = max(0.0, min(1.0, (s - z) / max(1e-3, s - r0))); b = ss(0.35, 1.9, x) * ss(6.75, 5.0, x)
    k = (s - r1) / max(1e-3, s - r0); k = 1 + (k - 1) * ss(0.8, 1.4, x) * ss(6.45, 6.0, x); g = max(0.0, (f - 0.05) / 0.95)
    return SID + (y - SID) * (1 + FULL * b * 4 * g * (1 - g)), s - (s - z) * k - DEEP * b * 6.75 * g * g * (1 - g)
FULL = 0.08; DEEP = 0.06

def fair(v, lam):
    """a batten through the values v (evenly spaced in the parameter, both ends held): the least change of curvature against the distance
    from the points (Whittaker's graduation, third differences), so a millimetre's wobble in the tracing does not show as a ripple in a lap"""
    n = len(v); M = [[0.0] * (n + 1) for _ in range(n)]
    for i in range(n): w = 1e7 if i in (0, n - 1) else 1.0; M[i][i] += w; M[i][n] += w * v[i]
    D = (-1.0, 3.0, -3.0, 1.0)
    for i in range(n - 3):
        for a in range(4):
            for b in range(4): M[i + a][i + b] += lam * D[a] * D[b]
    for i in range(n):                                        # (symmetric and banded: plain elimination, no pivoting needed)
        for j in range(i + 1, min(n, i + 4)):
            f = M[j][i] / M[i][i]
            if f:
                for c in list(range(i, min(n, i + 5))) + [n]: M[j][c] -= f * M[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1): x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, min(n, i + 4)))) / M[i][i]
    return x

FAIR = 12.0
def _lands():
    out = [None]; dev = 0.0
    for T in LANDS:
        Y = Cub([(p[0], p[1]) for p in T]); Z = Cub([(p[0], p[2]) for p in T]); a, f = T[0][0], T[-1][0]
        xs = [a + (f - a) * (1 - math.cos(math.pi * i / 40)) / 2 for i in range(41)]
        P = [heavier(x, Y(x), Z(x)) for x in xs]; yy = fair([p[0] for p in P], FAIR); zz = fair([p[1] for p in P], FAIR)
        dev = max(dev, max(math.hypot(y - p[0], z - p[1]) for y, z, p in zip(yy, zz, P)))
        out.append((Cub(list(zip(xs, yy))), Cub(list(zip(xs, zz)))))
    # the sheer's own land: the list's lower edge led up to the sheer along the topsides' flare
    out[8] = (lambda x, Y=out[8][0], Z=out[8][1], Y7=out[7][0], Z7=out[7][1]: Y(x) + max(0.0, min(0.6, (Y(x) - Y7(x)) / max(0.03, Z(x) - Z7(x)))) * max(0.0, zs(x) - Z(x)) * 0.6, zs)
    return out, dev
LN, FAIR_DEV = _lands()
def _end(k, fwd):
    """the station where land k meets the rabbet"""
    lo, hi = (5.0, 6.93) if fwd else (0.09, 2.0)
    for _ in range(44):
        m = (lo + hi) / 2; over = LN[k][1](m) > zr(m)
        if over == fwd: lo = m
        else: hi = m
    return (lo + hi) / 2
XE = [(0.0, 7.0)] + [(_end(k, False), _end(k, True)) for k in range(1, 9)]          # where each land begins and ends
XA0, XF0 = XE[8]                                                                     # the planking's ends at the sheer
def land(x, k):
    """land k at station x as (half-breadth, height): 0 the rabbet, 1-7 the laps, 8 the sheer; past its end the rabbet"""
    a, f = XE[k]
    if k == 0 or x <= a or x >= f: return SID, zr(x)
    y = LN[k][0](x)                                             # (led in to y = SID where the lap meets the rabbet, over its last 0.35 m)
    for e, xe in ((x - a, a), (f - x, f)):
        if e < 0.35: y -= (LN[k][0](xe) - SID) * (1 - e / 0.35) ** 2
    return max(SID, y), LN[k][1](x)
def gain(x, k):
    """how much of the plank's thickness lap k stands out at station x: the laps are planed down to nothing at the hood ends"""
    if k == 0 or k == 8: return 0.0
    a, f = XE[k]; return ss(0.0, 0.38, f - x) * ss(0.0, 0.38, x - a)
def hb(x): return max(SID, land(x, 8)[0])

_SK = {}
def strake(x, k):
    """strake k (0 the garboard, 7 the sheer strake) at station x, port side, in the station's plane: its lower outside corner A, its upper
    outside end B under the next plank's edge, the way up it u, and the way out n"""
    if (x, k) in _SK: return _SK[(x, k)]
    A = land(x, k); T = land(x, k + 1); d = (T[0] - A[0], T[1] - A[1]); l = math.hypot(*d)
    if l < 1e-5: r = (A, A, (0.0, 1.0), (1.0, 0.0))
    else:
        n = (d[1] / l, -d[0] / l); g = PLANK * gain(x, k + 1); B = (T[0] - n[0] * g, T[1] - n[1] * g)
        d = (B[0] - A[0], B[1] - A[1]); l = math.hypot(*d) or 1.0; u = (d[0] / l, d[1] / l); r = (A, B, u, (u[1], -u[0]))
    _SK[(x, k)] = r; return r
def alive(x, k): return XE[k + 1][0] - 2e-6 <= x <= XE[k + 1][1] + 2e-6
def inside(x):
    """the planking's inside at station x from the garboard to the sheer: for each strake the lowest and the highest point of its inner
    face that shows (over the lap the plank below stands proud with its own upper edge)"""
    out = []
    for k in range(NSTRAKE):
        if not alive(x, k): continue
        A, B, u, n = strake(x, k); w = math.hypot(B[0] - A[0], B[1] - A[1]); g0, g1 = gain(x, k), gain(x, k + 1)
        lo = min(w, LAPW * g0); hi = LAPW * g1
        out.append((k, (A[0] + u[0] * lo - n[0] * PLANK, A[1] + u[1] * lo - n[1] * PLANK), (B[0] + u[0] * hi - n[0] * PLANK, B[1] + u[1] * hi - n[1] * PLANK), n))
    return out

_GI = {}
def girth(x, t):
    """a smooth line through the laps' outside corners at station x: the point (y, z) and the way out (ny, nz) at the share t of its length"""
    if x not in _GI:
        P = [land(x, k) for k in range(9)]; q = [P[0]]
        for p in P[1:]:
            if math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > 4e-3: q.append(p)
        s = [0.0]
        for a, b in zip(q, q[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        if len(q) < 2: q.append((q[0][0], q[0][1] + 0.01)); s.append(0.01)
        _GI[x] = (Cub(list(zip(s, [p[0] for p in q]))), Cub(list(zip(s, [p[1] for p in q]))), s[-1])
    Y, Z, S = _GI[x]; e = 0.004; a, b = max(0.0, t * S - e), min(S, t * S + e); dy, dz = Y(b) - Y(a), Z(b) - Z(a); l = math.hypot(dy, dz) or 1.0
    return (Y(t * S), Z(t * S)), (dz / l, -dy / l)
def y_at(x, z):
    """the half-breadth outside the planking at height z (the laps' line)"""
    P = [land(x, k) for k in range(9)]
    if z <= P[0][1]: return SID
    for a, b in zip(P, P[1:]):
        if a[1] <= z <= b[1] and b[1] - a[1] > 1e-9: return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
    return P[-1][0]
def z_low(x): return zr(x)
def in_y(x, z, d=0.0):
    """the half-breadth clear inside the planking (inside the laps' upper edges) at height z, d further in"""
    lo, hi = 0.0, 1.0
    for _ in range(26):
        m = (lo + hi) / 2; (y, zz), n = girth(x, m)
        if zz - n[1] * (2 * PLANK + 0.003) < z: lo = m
        else: hi = m
    (y, zz), n = girth(x, lo); return max(0.0, y - n[0] * (2 * PLANK + 0.003) - d)

def stations(n, ends=True):
    xs = [XA0 + (XF0 - XA0) * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    if not ends: return xs
    keep = sorted({round(v, 6) for k in range(1, 8) for v in XE[k]})
    xs = [xs[0]] + [x for x in xs[1:-1] if all(abs(x - k) > 0.012 for k in keep)] + [xs[-1]] + keep
    return sorted(xs)


# ---------- colours ----------
def colours():
    w = lambda n, rgb, g=0.15, z=0: C.__setitem__(n, mat(n, rgb, g, zone=z))
    # the planking: old pine under many summers' oil, a shade apart per plank (zone 1, the stem and the sternpost with it); the bottom tarred
    w('hull', (0.63, 0.47, 0.30), 0.16, 1); w('hull2', (0.56, 0.41, 0.26), 0.16, 1); w('hull3', (0.68, 0.53, 0.36), 0.14, 1); w('hull4', (0.59, 0.46, 0.32), 0.14, 1); w('field', (0.060, 0.062, 0.062), 0.24, 1)
    w('hull_e', (0.46, 0.33, 0.21), 0.12, 1); w('post', (0.54, 0.40, 0.26), 0.16, 1); w('rivet', (0.33, 0.23, 0.15), 0.45, 1); w('seam', (0.16, 0.11, 0.07), 0.05, 1)
    w('anti', (0.17, 0.12, 0.10), 0.3); w('anti2', (0.20, 0.14, 0.11), 0.25); w('slime', (0.23, 0.25, 0.15), 0.35)
    w('list', (0.42, 0.30, 0.19), 0.25, 2)                                             # the fender list
    w('box', (0.60, 0.48, 0.34), 0.15, 3); w('box2', (0.54, 0.43, 0.30), 0.15, 3); w('box_dk', (0.42, 0.33, 0.23), 0.12, 3); w('coam', (0.50, 0.37, 0.24), 0.25, 3)      # the engine box, the thwarts, the coaming
    w('deck', (0.63, 0.55, 0.43), 0.12, 4); w('deck2', (0.57, 0.50, 0.39), 0.12, 4); w('deck_e', (0.46, 0.39, 0.29), 0.1, 4)                                              # the washboard, the decks, the floorboards
    w('wood_in', (0.60, 0.51, 0.39), 0.12); w('wood_in2', (0.54, 0.46, 0.35), 0.12); w('wood_dk', (0.42, 0.34, 0.25), 0.12); w('bilge', (0.30, 0.25, 0.19), 0.3); w('rud', (0.52, 0.39, 0.26), 0.16, 1); w('spar', (0.66, 0.54, 0.37), 0.2)
    w('rust', (0.38, 0.20, 0.11), 0.2); w('iron', (0.16, 0.16, 0.17), 0.35); w('brass', (0.60, 0.47, 0.22), 0.6); w('copper', (0.48, 0.32, 0.20), 0.5)
    w('canvas', (0.40, 0.45, 0.36), 0.08); w('canvas2', (0.32, 0.37, 0.30), 0.08)
    w('crate3', (0.62, 0.60, 0.54), 0.25); w('table', (0.72, 0.65, 0.53), 0.1); w('steel', (0.62, 0.64, 0.66), 0.7); w('stone', (0.34, 0.35, 0.37), 0.2); w('bronze', (0.52, 0.39, 0.21), 0.6); w('rope', (0.62, 0.54, 0.40))
    w('soot', (0.06, 0.06, 0.06), 0.1); w('dark', (0.06, 0.05, 0.045), 0.1)
    # the engine's old green enamel, the marks of the years (each in the paint zone of what it lies on, darker under paint: wear()), the small things
    w('eng', (0.15, 0.31, 0.21), 0.45); w('lag', (0.56, 0.54, 0.48), 0.05); w('steel_w', (0.42, 0.42, 0.42), 0.6); w('tin', (0.46, 0.47, 0.46), 0.5); w('leather', (0.25, 0.15, 0.09), 0.2); w('nail', (0.30, 0.19, 0.12), 0.3)
    w('cut', (0.40, 0.31, 0.22), 0.1); w('knot', (0.31, 0.19, 0.11), 0.2, 1); w('weep', (0.36, 0.23, 0.14), 0.1, 1); w('crack1', (0.17, 0.11, 0.07), 0.05, 1); w('hull_new', (0.76, 0.60, 0.38), 0.2, 1)
    w('knot3', (0.31, 0.21, 0.13), 0.15, 3); w('crack3', (0.17, 0.12, 0.08), 0.05, 3); w('crack4', (0.20, 0.16, 0.11), 0.05, 4); w('groove', (0.38, 0.31, 0.22), 0.3); w('groove3', (0.30, 0.21, 0.13), 0.3)       # (the grooves: worn through the paint to the wood)
    # the lanterns' coloured glass (lanterns as geometry, typed in the anchors)
    w('lampR', (0.85, 0.08, 0.06), 0.7); w('lampG', (0.08, 0.75, 0.30), 0.7); w('lampW', (0.95, 0.93, 0.85), 0.7)
    C['glass'] = mat('glass', (0.07, 0.09, 0.10), 0.9)


def n3(x, y, z=0.0): return noise.noise(V((x, y, z)))
def hsh(k): v = math.sin(k * 12.9898 + 4.1) * 43758.5453; return v - math.floor(v)

HULLW = ('hull', 'hull2', 'hull3', 'hull4')
# the black fields on the sheer strake, one for the name on each quarter and one for the call sign and the registration mark on each bow (white on black, as the marking rules have it:
# view3d/13-instruments.js, § 23; on the bare wood the letters could not be read in the sun, 28.12.2026). Painted with the hull (zone 1)
FIELDS = ((1.205, 2.015), (4.085, 5.875))
OUTER = HULLW + ('hull_new', 'hull_e', 'post', 'seam', 'field')
MARKS = {'knot': 0.80, 'weep': 0.84, 'crack1': 0.58, 'knot3': 0.84, 'crack3': 0.60, 'crack4': 0.60, 'rivet': 0.86}      # their shade under paint
OPEN = ('list', 'box', 'box2', 'box_dk', 'coam', 'deck', 'deck2', 'deck_e', 'wood_in', 'wood_in2', 'wood_dk', 'bilge', 'rud', 'spar', 'table')
GREY = (0.60, 0.57, 0.50)        # wood gone silver in the sun and the salt
def toward(m, rgb, k):
    base = m['rgb']; return [1 + (rgb[i] / max(base[i], 1e-3) - 1) * k for i in range(3)]

def wear(p, m, n, g):
    """the wear at a corner: a multiplier of its colour (r, g, b) and the shade it keeps when the face is painted (the fourth). g: where
    in its plank the corner is: along the grain (m), across it (rows of some 3 cm) and the plank's number, so the grain follows the plank"""
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1
    if nm in MARKS or nm.startswith('groove'): q = 0.88 + 0.24 * hsh(round(x * 40) + round(z * 40)); return [q, q, q, MARKS.get(nm, 1.0)]
    if nm in OUTER or nm in OPEN:
        u, v, k = g if g is not None else (x, y * 30 + z * 30, 0.0)
        gr = n3(u * 1.15, v * 1.7, k * 3.7); fi = n3(u * 1.9, v * 5.7, k * 1.3 + 9.0); dk = ss(0.12, 0.42, n3(u * 0.55, v * 4.1, k * 2.9 + 31.0)); tone = 0.93 + 0.14 * hsh(k) if k else 1.0
    if nm in OUTER:
        xs_ = min(max(x, XA0), XF0); up = zs(xs_) - z
        e = n3(x * 0.8 + side * 7.3, z * 2.6, side) + 0.35 * gr
        s = min(0.8, 0.62 * ss(-0.05, 0.55, e) + 0.30 * ss(0.22, 0.0, up))                      # silvered in patches and along the top
        wet = ss(0.26, 0.0, z - WL); run = ss(0.12, 0.5, n3(x * 13.0, side * 3.1, 0.7)) * ss(0.55, 0.08, up)       # dark where it is wet; the runs from the list
        r = ss(0.35, 0.75, n3(x * 9.0, side * 2.2, 3.3)) * ss(0.5, 0.1, up) * 0.4               # rust from the fastenings
        gurry = (ss(0.42, 0.0, abs(x - 3.75)) * ss(0.62, 0.05, up) if side > 0 else 0.7 * ss(0.5, 0.05, abs(x - 3.85)) * ss(0.45, 0.02, up)) * ss(-0.25, 0.3, n3(x * 11.0, z * 1.2, side * 5.0))      # below the gutting table and the hauling place
        if nm == 'hull_new': s *= 0.25
        f = tone * (1 + 0.30 * gr + 0.24 * fi) * (1 - 0.24 * dk) * (1 - 0.26 * wet) * (1 - 0.13 * run) * (1 - 0.22 * gurry); t = toward(m, GREY, s)
        if nm == 'field': t = toward(m, (0.40, 0.31, 0.22), 0.42 * ss(0.20, 0.55, fi + 0.35 * gr) + 0.05)      # worn thin along the grain, the wood coming through
        c = [t[0] * f, t[1] * f * (1 + 0.03 * wet), t[2] * f]
        if r > 0.01: c = [c[i] * (1 + ((0.42, 0.22, 0.12)[i] / max(m['rgb'][i], 1e-3) - 1) * r) for i in range(3)]
        return c + [(0.92 + 0.12 * gr + 0.13 * fi - 0.09 * dk + 0.55 * (tone - 1.0)) * (1 - 0.13 * wet) * (1 - 0.06 * run) * (1 - 0.10 * gurry)]
    if nm in ('anti', 'anti2', 'slime'):
        v = 0.86 + 0.22 * n3(x * 2.5, z * 6.0, y * 2.0) + 0.18 * ss(WL - 0.25, WL, z)
        if nm == 'slime':       # the weed at the water: thick and green at the bottom of its band, thinning into the wet wood in patches at the top
            g_ = ss(WL + 0.055, WL + 0.005, z) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 6.0, side * 1.3, 4.1))) + 0.35 * ss(0.0, 0.5, n3(x * 9.0, side * 2.0, 8.0)); t = toward(m, (0.42, 0.33, 0.21), 1 - min(1.0, g_)); return [q * v for q in t]
        return [v, v, v]
    if nm in OPEN:
        lo = ss(0.95, 0.50, z); f = tone * (1 + 0.28 * gr + 0.24 * fi) * (1 - 0.20 * dk) * (1 - 0.20 * lo); pw = 0.92 + 0.12 * gr + 0.13 * fi - 0.09 * dk + 0.55 * (tone - 1.0) - 0.05 * lo
        s = 0.0; rub = 0.0
        if nm == 'coam' and side < 0: rub = ss(0.55, 0.1, abs(x - 3.85))                          # rubbed bare and pale where the lines and nets come in
        if nm == 'box' and abs(x - 1.12) < 0.2 and n.z > 0.6: rub = 0.7 * ss(0.30, 0.10, abs(y - SKIP_Y)); s = -0.3      # and where the skipper sits
        if n.z > 0.6: s = 0.45 * ss(-0.1, 0.5, n3(x * 1.7, y * 2.3, 5.5) + 0.3 * gr)                # silvered where the sun stands on it
        if nm in ('coam', 'list'): s = 0.55 * ss(0.05, 0.55, n3(x * 3.0, side, 9.0))              # worn pale by hands and lines
        if nm in ('deck', 'deck2') and z < Z_FLOOR + 0.05:                                        # the floor trodden pale along the middle, dirt at the sides
            d = ss(0.75, 0.15, abs(y)); f *= 0.86 + 0.20 * d; pw *= 0.90 + 0.10 * d
        if nm == 'table':       # the gutting board: scrubbed pale, with what will not scrub out
            st = ss(0.05, 0.45, n3(x * 6.0, y * 6.0, 2.0)) * 0.45; t = toward(m, (0.44, 0.27, 0.20), st); return [t[0] * f, t[1] * f, t[2] * f, pw]
        t = toward(m, GREY, max(0.0, s)); f *= 1 + 0.22 * rub; return [t[0] * f, t[1] * f, t[2] * f, min(1.0, pw + 0.05 * rub)]
    if nm in ('iron', 'rust'):
        c = toward(m, (0.36, 0.19, 0.10), ss(0.05, 0.45, n3(x * 5.0, y * 5.0, z * 5.0)))
        if nm == 'iron':
            s_ = ss(0.45, 0.0, (V((x, y, z)) - V(EXH)).length); c = [ci * (1 - 0.6 * s_) for ci in c]      # soot at the exhaust's mouth
        return c
    if nm in ('eng', 'lag', 'tin', 'steel_w'):
        ch = ss(0.24, 0.40, n3(x * 11.0, y * 11.0, z * 11.0 + 3.0)); v = 0.88 + 0.26 * n3(x * 7.0, y * 7.0, z * 7.0); c = toward(m, (0.30, 0.17, 0.10), {'eng': 0.9, 'lag': 0.35, 'tin': 0.55, 'steel_w': 0.5}[nm] * ch); return [q * v for q in c]
    if nm in ('copper', 'bronze'): return toward(m, (0.28, 0.42, 0.34), ss(-0.2, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)) * 0.5)         # verdigris
    if nm.startswith('crate') or nm.startswith('canvas') or nm == 'rope':
        v = (0.84 + 0.24 * n3(x * 6.0, y * 6.0, z * 6.0)) * (1 - 0.2 * ss(0.15, 0.0, z - Z_FLOOR)); return [v, v, v * 0.97]
    return None


# ---------- timber: faces that know their plank ----------
class Wood(Acc):
    """an Acc whose vertices carry where they lie in their plank (GR), for the grain; done() gives every corner its wear (TINT) and its
    shade under paint (PSH, bpyutil.mesh_arrays)"""
    def __init__(s, name): super().__init__(name); s.gr = s.bm.verts.layers.float_vector.new('GR')
    def v(s, p, g=None):
        q = s.bm.verts.new(p)
        if g is not None: q[s.gr] = (g[0] + 100.0, g[1], g[2])            # (+100: a zero means no grain given)
        return q
    def done(s, angle=40):
        if not len(s.bm.faces): s.bm.free(); return None
        bm = s.bm; T = bm.loops.layers.float_color.new('TINT'); S = bm.loops.layers.float_color.new('PSH')
        for fc in bm.faces:
            m = s.mats[fc.material_index]; fc.normal_update(); nn = fc.normal
            for l in fc.loops:
                q = l.vert[s.gr]; t = wear(l.vert.co, m, nn, (q[0] - 100.0, q[1], q[2]) if q[0] > 1.0 else None)
                if t is None: continue
                l[T] = (t[0], t[1], t[2], 1.0)
                if len(t) > 3: k = max(0.55, min(1.0, t[3])); l[S] = (k, k, k, 1.0)
        bm.verts.layers.float_vector.remove(s.gr)
        return shade(obj_from_bm(s.name, bm, s.mats), angle)

_PID = [100]
def pid(): _PID[0] += 1; return _PID[0]
def ring(w, t, c=0.004, nw=1):
    """a board's cross section: w wide, t thick, its two upper edges taken off by c, the top in nw rows"""
    c = min(c, t * 0.45, w * 0.3); a = w / 2; b = t / 2
    return [(-a, -b), (a, -b), (a, b - c)] + [(a - c - (2 * a - 2 * c) * i / nw, b) for i in range(nw + 1)] + [(-a, b - c)]

def bar(A, P, W, R, m, k=None, T=None, scale=None, caps=(True, True), bottom=True, me=None):
    """a timber along the points P: the cross section R [(a, b)] with a along W[i] (made square to the path) and b up (or T[i]); k the
    plank's number, me the material of its edges and ends"""
    k = pid() if k is None else k; n = len(P); rs = []; s = 0.0; me = me or m
    for i, p in enumerate(P):
        if i: s += (P[i] - P[i - 1]).length
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); w = W[i] if isinstance(W, list) else W; w = (w - t * w.dot(t)).normalized(); u = t.cross(w)
        up = T[i] if T else V((0, 0, 1))
        if u.dot(up) < 0: u = -u
        q = scale[i] if scale else (1.0, 1.0); rs.append((p, [A.v(p + w * (a * q[0]) + u * (b * q[1]), (s, a * 33 + b * 21, k)) for a, b in R]))
    for i in range(n - 1):
        (p, ra), (_, rb) = rs[i], rs[i + 1]
        for j in range(len(R)):
            jj = (j + 1) % len(R)
            if j == 0 and not bottom: continue
            top = abs(R[j][1] - R[jj][1]) < 1e-9 and j > 0
            A.f([ra[j], rb[j], rb[jj], ra[jj]], m if top else me, (ra[j].co + rb[jj].co) / 2 - (P[i] + P[i + 1]) / 2)
    if caps[0]: A.f([A.v(q.co, None) for q in rs[0][1]], me, P[0] - P[1])
    if caps[1]: A.f([A.v(q.co, None) for q in rs[-1][1]], me, P[-1] - P[-2])

def plk(A, a, b, w, t, m, wd=None, up=(0, 0, 1), c=0.004, step=0.16, row=0.036, k=None, caps=(True, True), bottom=True, me=None):
    """a straight plank from a to b (its middle line), w wide along wd, t thick along up"""
    a, b = V(a), V(b); L_ = (b - a).length; nl = max(1, int(round(L_ / step))) if Q == 2 else max(1, int(round(L_ / 0.9))); nw = max(1, int(round(w / row))) if Q == 2 else 1
    d = (b - a).normalized(); wd = V(wd) if wd is not None else V(up).cross(d)
    bar(A, [a + (b - a) * (i / nl) for i in range(nl + 1)], wd, ring(w, t, c if Q == 2 else 0.0001, nw) if Q == 2 else [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], m, k, T=[V(up)] * (nl + 1), caps=caps, bottom=bottom, me=me)


# ---------- the hull ----------
# the butts in the planks (the drawing's, one a strake; the port side's a little apart), and the sawn frames' stations (the drawing's eleven)
BUTT = {7: 4.684, 6: 3.07, 5: 1.97, 4: 5.33, 3: 2.70, 2: 4.72, 1: 3.94}
RENEW = ((1.42, (6, -1)), (2.33, (6, -1)), (5.02, (5, 1)), (5.71, (5, 1)))         # the lengths of plank let in new, paler than the rest: a pair of butts each
def new_length(k, side, xs):
    q = [x for x, (kk, sd) in RENEW if (kk, sd) == (k, side)]; return bool(q) and bool(xs) and q[0] - 0.01 < xs[0] and xs[-1] < q[1] + 0.01
FRAMES = (0.476, 1.118, 1.79, 2.25, 2.84, 3.32, 3.84, 4.40, 4.98, 5.80, 6.38)
def spt(x, k, f, side=1):
    """the point at the share f up strake k's outside at station x, a hair convex, and the way out"""
    A, B, u, n = strake(x, k); c = 0.0016 * 4 * f * (1 - f)
    return V((x, side * (A[0] + (B[0] - A[0]) * f + n[0] * c), A[1] + (B[1] - A[1]) * f + n[1] * c))
def snm(x, k, f, side=1):
    a, b = XE[k + 1]; d = 0.01; p = spt(min(b - 1e-4, x + d), k, f, side) - spt(max(a + 1e-4, x - d), k, f, side); q = spt(x, k, min(1.0, f + 0.05), side) - spt(x, k, max(0.0, f - 0.05), side)
    n = p.cross(q); n.normalize(); return n if n.y * side >= 0 else -n

def hull():
    A = Wood('hull'); fr = {2: [0.0, 0.05, 0.18, 0.31, 0.44, 0.57, 0.70, 0.84, 1.0], 1: [0.0, 1.0]}.get(Q); X = stations({2: 96, 1: 40, 0: 18}[Q], Q > 0)
    if Q == 0:       # far: smooth sides through every other lap, the inside down to the floor
        for side in (1, -1):
            for ks, inner in (((0, 2, 4, 6, 8), False), ((5, 8), True)):
                G = []
                for x in X:
                    row = []
                    for k in ks:
                        y, z = land(x, k)
                        if inner: z = max(z, Z_FLOOR - 0.02) if k < 8 else z; y = max(0.004, (in_y(x, z) if k < 8 else y - 2 * PLANK))
                        row.append(A.v(V((x, side * y, z)), (x, k * 6, k + 1 + (side > 0) * 20)))
                    G.append(row)
                for i in range(len(X) - 1):
                    for j in range(len(ks) - 1): A.f([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], C['wood_in'] if inner else C[HULLW[j % 4]], V((0, -side if inner else side, 0.0 if inner else -0.2)))
    else:
        for side in (1, -1):
            for k in range(NSTRAKE):
                a, b = XE[k + 1]; xk = [x for x in X if a - 2e-6 <= x <= b + 2e-6]; bt = BUTT.get(k)
                if k == 7: xk = sorted([x for x in xk if min(abs(x - q) for f in FIELDS for q in f) > 0.016] + [q for f in FIELDS for q in f])
                segs = [xk]
                if bt and Q == 2:
                    bt += side * 0.21; g = 0.0022; bts = sorted([bt] + [q for q, (kk, sd) in RENEW if (kk, sd) == (k, side)]); segs = [[q0 + g] * (q0 > 0) + [x for x in xk if q0 + 0.02 < x < q1 - 0.02 or (q0 <= 0 and x < q1 - 0.02) or (q1 > 8 and x > q0 + 0.02)] + [q1 - g] * (q1 < 8) for q0, q1 in zip([0.0] + bts, bts + [9.0])]
                ends = []
                for si, xs in enumerate(segs):
                    pk = 1 + k * 4 + si * 2 + (side > 0); m = C[HULLW[(k * 2 + si * 3 + (side > 0)) % 4]] if not new_length(k, side, xs) else C['hull_new']; G = []
                    for x in xs:
                        w = math.hypot(strake(x, k)[1][0] - strake(x, k)[0][0], strake(x, k)[1][1] - strake(x, k)[0][1]); row = []
                        for j, f in enumerate(fr):
                            p = spt(x, k, f, side)
                            if Q == 2 and j == 0 and k: n = strake(x, k)[3]; o = 0.0025 * gain(x, k); p = p - V((0, side * n[0] * o, n[1] * o))     # the lower edge rubbed round
                            row.append(A.v(p, (x, f * 5.3, pk)))          # (the grain follows the rows, not the metres: over a tapering plank it ran askew)
                        G.append(row)
                    ends.append(G)
                    for i in range(len(xs) - 1):
                        nn = snm((xs[i] + xs[i + 1]) / 2, k, 0.5, side)
                        for j in range(len(fr) - 1): A.f([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], C['field'] if k == 7 and any(a < (xs[i] + xs[i + 1]) / 2 < b for a, b in FIELDS) else m, nn)
                        if k:                                                 # the edge standing out over the plank below
                            g0, g1 = gain(xs[i], k), gain(xs[i + 1], k)
                            if g0 + g1 < 0.05 or not (alive(xs[i], k - 1) and alive(xs[i + 1], k - 1)): continue
                            q = []
                            for x, r in ((xs[i], G[i]), (xs[i + 1], G[i + 1])):
                                B = strake(x, k - 1)[1]; q += [A.v(V((x, side * B[0], B[1])), (x, 90, pk)), A.v(r[0].co, (x, 91, pk))]
                            u = strake(xs[i], k)[2]; A.f([q[0], q[2], q[3], q[1]], C['hull_e'], V((0, -side * u[0], -u[1])))
                for ea, eb in zip(ends, ends[1:]):                            # the butts: a dark joint a millimetre deep
                    ra, rb = ea[-1], eb[0]; nn = snm(ra[0].co.x, k, 0.5, side)
                    for j in range(len(fr) - 1): A.poly([ra[j].co - nn * 0.0012, rb[j].co - nn * 0.0012, rb[j + 1].co - nn * 0.0012, ra[j + 1].co - nn * 0.0012], C['seam'], nn)
            # the inside, down to the floorboards: each plank's face and the ledge its upper edge makes
            xi = X if Q == 2 else X
            for k in range(NSTRAKE):
                a, b = XE[k + 1]; xs = [x for x in xi if a + 0.004 <= x <= b - 0.004]; G = []
                for x in xs:
                    I = {q[0]: q for q in inside(x)}; _, lo, hi, n = I[k]; row = []
                    for f in ((0.0, 0.33, 0.67, 1.0) if Q == 2 else (0.0, 1.0)): row.append(A.v(V((x, side * max(0.02, lo[0] + (hi[0] - lo[0]) * f), lo[1] + (hi[1] - lo[1]) * f)), (x, f * 6.0, 40 + k * 2 + (side > 0))))
                    row.append(A.v(V((x, side * max(0.02, I[k + 1][1][0]), I[k + 1][1][1])), (x, 7.0, 40 + k * 2 + (side > 0))) if k + 1 in I else None); G.append(row)
                for i in range(len(xs) - 1):
                    if max(v.co.z for r in (G[i], G[i + 1]) for v in r if v) < Z_FLOOR - 0.05: continue
                    nn = -snm((xs[i] + xs[i + 1]) / 2, k, 0.5, side); nr = len(G[i]) - 1
                    for j in range(nr - 1): A.f([G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], C['wood_in'] if (k + (side > 0)) % 2 else C['wood_in2'], nn)
                    if G[i][nr] and G[i + 1][nr] and gain(xs[i], k + 1) + gain(xs[i + 1], k + 1) > 0.05:
                        q = [A.v(v.co, (v.co.x, 80, 40 + k)) for v in (G[i][nr - 1], G[i + 1][nr - 1], G[i + 1][nr], G[i][nr])]; A.f(q, C['wood_dk'], (0, 0, 1))
    waterline(A, HULLW + ('hull_new', 'hull_e', 'seam', 'field'))
    return A.done(38)

def waterline(A, names):
    """the tar below, a band of slime and weed at the water, both cut along the plane so their edges are sharp"""
    bm = A.bm; zt, zb = WL - 0.015, WL + 0.055
    out = {A.mi(C[n]) for n in names}; an = [A.mi(C[n]) for n in ('anti', 'anti2', 'slime')]
    for zc in (zt, zb):
        F_ = [f for f in bm.faces if f.material_index in out]; E = {e for f in F_ for e in f.edges}; W = {v for f in F_ for v in f.verts}
        bmesh.ops.bisect_plane(bm, geom=list(W) + list(E) + F_, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bm.verts.index_update()
    for fc in bm.faces:
        if fc.material_index not in out: continue
        c = fc.calc_center_median()
        if c.z < zt: fc.material_index = an[0] if n3(c.x * 1.3, c.z * 4, c.y) > -0.15 else an[1]
        elif c.z < zb: fc.material_index = an[2]

def rivets(A):
    """copper rivets: along every lap a hand's breadth apart, and two through each plank into the frames"""
    def dome(x, k, f, side):
        p = spt(x, k, f, side); n = snm(x, k, f, side); r, u, _ = F._onb(n); s = 0.0058
        b = [A.v(p + r * (s * math.cos(q)) + u * (s * math.sin(q)), None) for q in (0, 1.0472, 2.0944, 3.1416, 4.1888, 5.236)]; t = A.v(p + n * 0.0034, None)
        for i in range(6): A.f([b[i], b[(i + 1) % 6], t], C['rivet'], (b[i].co + b[(i + 1) % 6].co) / 2 + n * 0.002 - p)
    for side in (1, -1):
        for k in range(NSTRAKE):
            a, b = XE[k + 1]; a0, b0 = XE[k]
            if k:
                x = max(a0, a) + 0.12
                while x < min(b0, b) - 0.10:
                    if land(x, k)[1] > WL - 0.02: dome(x, k, 0.016 / max(0.03, math.dist(*strake(x, k)[:2])), side)
                    x += 0.15
            for x in FRAMES:
                if not a + 0.08 < x < b - 0.08: continue
                A_, B_ = strake(x, k)[:2]; w = math.dist(A_, B_)
                for f in (0.36, 0.72):
                    if w > 0.09 and A_[1] + (B_[1] - A_[1]) * f > WL + 0.03 and not (k == 7 and f > 0.7): dome(x, k, f, side)


# ---------- the backbone: keel, stem, deadwood, sternpost ----------
STEM = [(5.25, zk(5.25)), (5.48, 0.127), (5.72, 0.195), (5.932, 0.292), (6.10, 0.384), (6.248, 0.472), (6.39, 0.558), (6.51, 0.642), (6.597, 0.724), (6.673, 0.81), (6.749, 0.898), (6.815, 0.985), (6.869, 1.073),
        (6.913, 1.161), (6.946, 1.249), (6.972, 1.337), (6.989, 1.424), (6.998, 1.512), (7.002, 1.6), (7.0, 1.69), (6.996, 1.77)]            # the stem's face, from the keel's scarf up
STEM_TOP = 1.77; POST_TOP = 1.405
# from the sternpost's head down to the heel: the rabbet's point and the outside's: the post's aft face, the propeller's opening, the heel
STERN = [((0.082, POST_TOP), (0.0, POST_TOP)), ((0.100, 1.331), (0.004, 1.30)), ((0.142, 1.194), (0.020, 1.139)), ((0.172, 1.084), (0.058, 1.007)), ((0.229, 0.963), (0.135, 0.865)), ((0.338, 0.832), (0.255, 0.684)),
         ((0.43, 0.745), (0.353, 0.557)), ((0.528, 0.664), (0.407, 0.492)), ((0.60, 0.612), (0.52, 0.492)), ((0.66, 0.569), (0.615, 0.490)), ((0.746, 0.503), (0.668, 0.40)), ((0.84, 0.405), (0.715, 0.29)),
         ((0.915, 0.316), (0.722, 0.235)), ((0.965, 0.21), (0.672, 0.150)), ((1.02, zk(1.02) + KD), (0.622, zk(0.622)))]
def backpairs(ns, nk, nf):
    P = []
    for (r0, o0), (r1, o1) in zip(STERN, STERN[1:]):
        for i in range(ns): t = i / ns; P.append(((r0[0] + (r1[0] - r0[0]) * t, r0[1] + (r1[1] - r0[1]) * t), (o0[0] + (o1[0] - o0[0]) * t, o0[1] + (o1[1] - o0[1]) * t), 0.036))
    for i in range(nk): t = i / nk; xr = 1.02 + 4.23 * t; xo = 0.622 + (5.25 - 0.622) * t; P.append(((xr, zr(xr)), (xo, zk(xo)), 0.036))
    R = curve([p for p in RB_F if p[0] > 5.2] + [(6.930, STEM_TOP)], nf); O = curve(STEM, nf)
    for i in range(nf): t = i / (nf - 1); P.append((R[i], O[i], 0.036 - 0.014 * ss(0.0, 0.35, t)))
    return P
def backbone():
    """one timber sided 9 cm from the rabbet out, the stem's face and the keel's edges planed narrower; it goes 15 mm in behind the
    planking, so there is no crack along the rabbet; the heads of the post and the stem stand free over the washboards"""
    A = Wood('backbone'); P = backpairs(*{2: (3, 46, 56), 1: (1, 16, 20), 0: (1, 3, 8)}[Q]); N = len(P); across = (0.0, 0.34, 0.68, 0.90, 1.0) if Q == 2 else (0.0, 0.8, 1.0); s = 0.0; L_ = []
    for i, (r, o, w) in enumerate(P):
        if i: s += math.dist(P[i][1], P[i - 1][1])
        d = math.dist(r, o) or 1e-6; e = ((r[0] - o[0]) / d, (r[1] - o[1]) / d); inn = (r[0] + e[0] * 0.015, r[1] + e[1] * 0.015); row = {}
        for sd in (1, -1):
            row[sd] = [A.v(V((inn[0], sd * SID, inn[1])), (s, 0, 60))] + [A.v(V((r[0] + (o[0] - r[0]) * t, sd * (SID if t < 0.85 else SID + (w - SID) * (t - 0.85) / 0.15 if t < 1 else w), r[1] + (o[1] - r[1]) * t)), (s, d * t * 33, 60)) for t in across]
        L_.append(row)
    m = C['post']; nr = len(across) + 1
    for i in range(N - 1):
        a, b = L_[i], L_[i + 1]; o = P[i][1]; r = P[i][0]; ax = V((o[0] - r[0], 0, o[1] - r[1])).normalized()
        for sd in (1, -1):
            for j in range(nr - 1): A.f([a[sd][j], b[sd][j], b[sd][j + 1], a[sd][j + 1]], m, V((0, sd, 0)) + ax * 0.2)
        A.f([a[1][-1], b[1][-1], b[-1][-1], a[-1][-1]], m, ax)
        if P[i][0][1] > (1.18 if i < N / 2 else 1.42): A.f([A.v(q.co) for q in (a[1][0], b[1][0], b[-1][0], a[-1][0])], m, -ax)       # the heads' inboard faces
    for i, up in ((0, V((0, 0, 1))), (N - 1, V((0, 0, 1)))):
        a = L_[i]; A.f([A.v(q.co) for q in a[1]] + [A.v(q.co) for q in reversed(a[-1])], m, up)
    waterline(A, ('post',))
    if Q:       # the apron inside the stem and the sternpost (seen under the decks), and the heel iron that carries the rudder's foot
        for seq in ([p for p in _RF if 5.9 < p[0] < 6.92][::12], [p for p in _RA if p[1] > 0.55][::14]):
            pts = [V((x, 0, z)) for x, z in seq]; inb = -1 if seq[0][0] > 3 else 1; nrm_ = []
            for i in range(len(pts)): t = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); nn = V((-t.z, 0, t.x)); nrm_.append(nn if nn.x * inb > 0 else -nn)
            bar(A, [p + n_ * 0.022 for p, n_ in zip(pts, nrm_)], V((0, 1, 0)), [(-0.040, -0.03), (0.040, -0.03), (0.040, 0.03), (-0.040, 0.03)], C['wood_dk'], T=nrm_)
        obox(A, (0.79, 0, 0.004), (0.40, 0, 0.0), (0, 0.032, 0), (0, 0, 0.0075), C['rust'])
    return A.done(38)

def underwater(A):
    """the shaft from the deadwood to the propeller with the stern tube's bronze boss"""
    hx, hy, hz = PROP; xa = 0.722
    acyl(A, (hx + 0.03, 0, hz), (xa + 0.03, 0, hz + 0.005), 0.018, lambda z: C['bronze'], 10); acyl(A, (xa + 0.01, 0, hz + 0.004), (xa - 0.05, 0, hz + 0.003), 0.040, lambda z: C['bronze'], 12)


# ---------- the sheer: the fender list, the washboard, its coaming ----------
LISTC = 0.004                                                                 # the list's middle under the strake's upper edge
def ww(x): return min(WASHW - 0.052 * ss(1.95, 1.15, x), max(0.028, (hb(x) - SID) * 0.66 + 0.028))       # the washboard's width, narrower along the cockpit aft and where the sides meet
def wash(x, f, dz=0.0):
    """a point on the washboard's top at the share f from its outer edge to its inner one"""
    w = ww(x); return hb(x) - 0.003 - (w - 0.003) * f, zs(x) + 0.004 + 0.018 + TILT * (w / WASHW) * f + dz
def coam_y(x): return hb(x) - ww(x) - 0.010                                  # the coaming's middle
def gun(x): return zs(x) + 0.022 + TILT * (ww(x) / WASHW) + COAM             # its top: the boat's rail
def sheer(A):
    X = [x for x in stations({2: 84, 1: 36, 0: 14}[Q], False)]; xl = [x for x in X if 0.13 < x < XF0 - 0.03]; xw = [x for x in X if 0.115 < x < XF0 - 0.022]; xc = [x for x in X if coam_y(x) > 0.016]
    for side in (1, -1):
        if Q:       # the list, half round, along the sheer strake's upper edge and the washboard's: it leaves the strake free for the registration mark
            P = []; O = []
            for x in xl:
                A_, B_, u, n = strake(x, 7); P.append(V((x, side * (B_[0] - u[0] * LISTC), B_[1] - u[1] * LISTC))); O.append(V((0, side * n[0], n[1])))
            bar(A, P, O, [(-0.004, -0.023), (0.012, -0.022), (0.021, -0.012), (0.023, 0.0), (0.021, 0.012), (0.012, 0.022), (-0.004, 0.023)] if Q == 2 else [(-0.004, -0.023), (0.021, -0.014), (0.021, 0.014), (-0.004, 0.023)], C['list'], k=70 + side, scale=[(max(0.25, ss(0.0, 0.14, min(x - xl[0], xl[-1] - x))), max(0.45, ss(-0.05, 0.14, min(x - xl[0], xl[-1] - x)))) for x in xl])
        # the washboard, in three lengths with their butts, sprung to the sheer and leaning in over the boat
        cut_ = [0.0, 2.02 + 0.2 * side, 4.62 - 0.2 * side, 9.0] if Q == 2 else [0.0, 9.0]
        for s_ in range(len(cut_) - 1):
            xs = [cut_[s_] + 0.0015] * (s_ > 0) + [x for x in xw if cut_[s_] + 0.02 < x < cut_[s_ + 1] - 0.02] + [cut_[s_ + 1] - 0.0015] * (s_ < len(cut_) - 2); fs = [i / 5 for i in range(6)] if Q == 2 else [0.0, 1.0]; G = []; k = pid()
            for x in xs:
                y, z = wash(x, 0.0); r = [A.v(V((x, side * (y - 0.004), z - 0.018)), (x, -1, k)), A.v(V((x, side * y, z - 0.005)), (x, -0.5, k))]
                for f in fs: y, z = wash(x, f); r.append(A.v(V((x, side * (y - (0.005 if f == 0 else 0.0)), z)), (x, f * 5.0, k)))
                y, z = wash(x, 1.0); r.append(A.v(V((x, side * y, z - 0.018)), (x, 8, k))); G.append(r)
            m = C['deck'] if (s_ + (side > 0)) % 2 else C['deck2']; n = len(G[0])
            for a, b in zip(G, G[1:]):
                for j in range(n): jj = (j + 1) % n; A.f([a[j], b[j], b[jj], a[jj]], m if 1 < j < n - 2 else C['deck_e'], V((0, side, 0)) if j < 2 else (V((0, 0, 1)) if j < n - 2 else V((0, 0, -1)) if j == n - 1 else V((0, -side, 0))))
            for a, d in ((G[0], -1), (G[-1], 1)): A.f([A.v(q.co) for q in a], C['deck_e'], (d, 0, 0))
        # the coaming along its inner edge, its top worn round
        P = [V((x, side * coam_y(x), gun(x) - 0.036)) for x in xc]
        bar(A, P, V((0, 1, 0)), [(-0.010, -0.036), (0.010, -0.036), (0.010, 0.029), (0.004, 0.036), (-0.004, 0.036), (-0.010, 0.029)] if Q == 2 else [(-0.010, -0.036), (0.010, -0.036), (0.010, 0.036), (-0.010, 0.036)], C['coam'], k=74 + side)
    if Q:       # the breasthooks between the coamings' ends, fore and aft
        for xa, xb, n in ((6.60, 6.915, 5), (0.105, 0.36, 5)):
            top = []
            for i in range(n + 1):
                x = xa + (xb - xa) * i / n; y = max(0.028, coam_y(x) - 0.009); top.append((x, y, gun(x) - 0.012))
            for i in range(n):
                a, b, c, d = top[i], top[i + 1], (top[i + 1][0], -top[i + 1][1], top[i + 1][2]), (top[i][0], -top[i][1], top[i][2]); A.poly([a, b, c, d], C['coam'], (0, 0, 1)); q = [(p[0], p[1], p[2] - 0.04) for p in (a, b, c, d)]; A.poly(q, C['coam'], (0, 0, -1))
                for u, v, o in ((a, b, 1), (d, c, -1)): A.poly([u, v, (v[0], v[1], v[2] - 0.04), (u[0], u[1], u[2] - 0.04)], C['coam'], (0, o, 0))
            e = top[0] if xa > 3 else top[-1]; dx = -1 if xa > 3 else 1; A.poly([e, (e[0], -e[1], e[2]), (e[0], -e[1], e[2] - 0.04), (e[0], e[1], e[2] - 0.04)], C['coam'], (dx, 0, 0))


# ---------- inside: frames, floorboards, thwarts, risers, knees, the decks ----------
def gz(x, z, d):
    """on the smooth line d inside the laps at station x, the point at height z and the way out"""
    lo, hi = 0.0, 1.0
    for _ in range(24):
        m = (lo + hi) / 2; (y, zz), n = girth(x, m)
        if zz - n[1] * d < z: lo = m
        else: hi = m
    (y, zz), n = girth(x, lo); return y - n[0] * d, zz - n[1] * d, n, lo

def frames(A):
    """the sawn frames joggled to the planks, 58 mm sided and 45 moulded (broad and flat, as in the photographs), from under the floorboards to the washboard"""
    n = 12 if Q == 2 else 5
    for i, x in enumerate(FRAMES):
        for side in (1, -1):
            R = {}; z1 = zs(x) - 0.004
            for e, dx in enumerate((-0.029, 0.029)):
                xx = x + dx; t0 = gz(xx, Z_FLOOR - 0.04, 2 * PLANK + 0.03)[3]; t1 = gz(xx, z1, PLANK)[3]; R[e] = []
                for j in range(n + 1):
                    (y, z), nn = girth(xx, t0 + (t1 - t0) * j / n); o = PLANK + 0.0015; q = 2 * PLANK + 0.030
                    R[e].append((V((xx, side * max(0.0, y - nn[0] * o), z - nn[1] * o)), V((xx, side * max(0.0, y - nn[0] * q), min(z1, z - nn[1] * q)))))
            k = 200 + i * 2 + (side > 0); m = C['wood_in2'] if i % 2 else C['wood_in']; g = lambda j, r: (j * 0.05, r, k)
            for j in range(n):
                a0, b0 = R[0][j]; a1, b1 = R[0][j + 1]; c0, d0 = R[1][j]; c1, d1 = R[1][j + 1]
                A.f([A.v(p, h) for p, h in ((b0, g(j, 0)), (b1, g(j + 1, 0)), (d1, g(j + 1, 1)), (d0, g(j, 1)))], m, V((0, -side, 0.3)))
                A.f([A.v(p, h) for p, h in ((a0, g(j, 3)), (a1, g(j + 1, 3)), (b1, g(j + 1, 4)), (b0, g(j, 4)))], m, V((-1, 0, 0)))
                A.f([A.v(p, h) for p, h in ((c0, g(j, 6)), (c1, g(j + 1, 6)), (d1, g(j + 1, 7)), (d0, g(j, 7)))], m, V((1, 0, 0)))
                if Q == 2 and j % 2 and b0.z > Z_FLOOR:                                     # the clenched nails through its face
                    p = (b0 + d0 + b1 + d1) / 4 + V((0.010 if j % 4 == 1 else -0.010, 0, 0)); nf = (d0 - b0).cross(b1 - b0).normalized(); nf = nf if nf.y * side < 0 else -nf
                    A.poly([p + nf * 0.0013 + V((0.0055 * math.cos(q), 0, 0)) + nf.cross(V((1, 0, 0))) * (0.0055 * math.sin(q)) for q in (0, 1.05, 2.09, 3.14, 4.19, 5.24)], C['copper'], nf)

FLOOR_X = (0.80, 5.96)
def floorboards(A):
    """the floorboards, loose and worn, a finger's gap between each, the outer ones scribed to the planking; the dark bilge under them"""
    rr = random.Random(7); x0, x1 = FLOOR_X; nx = {2: 56, 1: 16, 0: 6}[Q]; xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; W = [max(0.03, in_y(x, Z_FLOOR - 0.022, 0.004)) for x in xs]
    bw = 0.150 if Q else 0.6; n = int(max(W) / bw) + 1
    for (xa, wa), (xb, wb) in zip(list(zip(xs, W)), list(zip(xs, W))[1:]): A.poly([(xa, -wa, Z_FLOOR - 0.03), (xb, -wb, Z_FLOOR - 0.03), (xb, wb, Z_FLOOR - 0.03), (xa, wa, Z_FLOOR - 0.03)], C['bilge'], (0, 0, 1))
    for j in range(-n, n):
        y0, y1 = j * bw + 0.003, (j + 1) * bw - 0.003; k = 300 + j; dz = rr.uniform(-0.003, 0.004); m = rr.choice((C['deck'], C['deck2'], C['deck'])); run = []
        for x, w in zip(xs, W):
            a, b = max(y0, -w), min(y1, w); run.append((x, a, b) if b - a > 0.002 else None)
        nw = 4 if Q == 2 else 1
        for p, q in zip(run, run[1:]):
            if not p or not q: continue
            z = Z_FLOOR + dz
            for i in range(nw):
                f0, f1 = i / nw, (i + 1) / nw; c = []
                for s, f in ((p, f0), (q, f0), (q, f1), (p, f1)): y = s[1] + (s[2] - s[1]) * f; c.append(A.v(V((s[0], y, z)), (s[0], y * 33, k)))
                A.f(c, m, (0, 0, 1))
            if Q:
                for e, o in ((1, -1), (2, 1)): A.poly([(p[0], p[e], z), (q[0], q[e], z), (q[0], q[e], z - 0.02), (p[0], p[e], z - 0.02)], C['deck_e'], (0, o, 0))
        r = [s for s in run if s]
        if Q == 2 and r:
            for nx_ in (0.98, 2.02, 3.40, 4.62, 5.72):                                            # the nails into the floor's bearers, a pair to a board
                if not r[0][0] + 0.05 < nx_ < r[-1][0] - 0.05: continue
                w = in_y(nx_, Z_FLOOR - 0.022, 0.004)
                for y in (y0 + 0.028, y1 - 0.028):
                    if abs(y) < w - 0.02: A.poly([(nx_ + 0.0045 * math.cos(q), y + 0.0045 * math.sin(q), Z_FLOOR + dz + 0.0012) for q in (0, 1.05, 2.09, 3.14, 4.19, 5.24)], C['nail'], (0, 0, 1))
            if j in (-3, 1, 2):                                                                  # the finger holes the boards are lifted by
                for hx in (1.62, 4.72): A.poly([(hx + 0.020 * math.cos(q * 0.6283), (y0 + y1) / 2 + 0.012 * math.sin(q * 0.6283), Z_FLOOR + dz + 0.0013) for q in range(10)], C['dark'], (0, 0, 1))
        for s, o in ((r[0], -1), (r[-1], 1)) if r else (): A.poly([(s[0], s[1], Z_FLOOR + dz), (s[0], s[2], Z_FLOOR + dz), (s[0], s[2], Z_FLOOR + dz - 0.03), (s[0], s[1], Z_FLOOR + dz - 0.03)], C['deck_e'], (o, 0, 0))

THWARTS = ((1.12, SEAT, 0.30), (4.25, 1.04, 0.25), (5.56, 1.08, 0.25))   # x, the top, the width (the aft one is the skipper's; the fish tub between the two others)
def thwarts(A):
    """the three thwarts on their risers, each a broad plank worn round, with a grown knee standing on it at each side up to the washboard"""
    for tx, tz, wd in THWARTS:
        hw = min(in_y(tx - wd / 2, tz - 0.036, 0.004), in_y(tx + wd / 2, tz - 0.036, 0.004)); plk(A, (tx, -hw, tz - 0.018), (tx, hw, tz - 0.018), wd, 0.036, C['box'], wd=(1, 0, 0), c=0.008, me=C['box_dk'])
        if not Q: continue
        for side in (1, -1):
            zt = zs(tx) - 0.01; pr = []
            for i in range(9 if Q == 2 else 5): t = i / (8 if Q == 2 else 4); a = 0.24 * (1 - t) ** 2.2 + 0.030; pr.append((a, tz + 0.008 + (zt - tz - 0.008) * t))
            inn = [V((tx, side * (in_y(tx, max(tz, z), 0.0) + 0.012), z)) for _, z in pr]; fac = [V((tx, side * (in_y(tx, max(tz, z), 0.0) - a), z)) for a, z in pr]; k = pid()
            for i in range(len(pr) - 1):
                for dx in (-0.019, 0.019): A.f([A.v(p + V((dx, 0, 0)), (p.y, p.z * 33, k)) for p in (inn[i], inn[i + 1], fac[i + 1], fac[i])], C['box_dk'], (dx, 0, 0))
                A.f([A.v(p + V((dx, 0, 0)), (i * 0.04, dx * 33, k)) for p, dx in ((fac[i], -0.019), (fac[i + 1], -0.019), (fac[i + 1], 0.019), (fac[i], 0.019))], C['box'], V((0, -side, 0.6)))
            A.f([A.v(p + V((dx, 0, 0))) for p, dx in ((inn[0], -0.019), (fac[0], -0.019), (fac[0], 0.019), (inn[0], 0.019))], C['box'], V((0, -side, 1)))
    if not Q: return
    # the risers along the frames under the thwarts' ends, and the stringer under the washboard
    zr_ = Tab([(t[0], t[1] - 0.036) for t in THWARTS]); xs = [0.72 + (5.86 - 0.72) * i / (36 if Q == 2 else 12) for i in range((36 if Q == 2 else 12) + 1)]
    for side in (1, -1):
        bar(A, [V((x, side * (in_y(x, zr_(x) - 0.028, 0.030) - 0.011), zr_(x) - 0.028)) for x in xs], V((0, 1, 0)), [(-0.011, -0.026), (0.011, -0.026), (0.011, 0.026), (-0.011, 0.026)], C['wood_dk'], k=80 + side)

DECKF = (6.02, 6.80, 0.105); DECKA = (0.17, 0.70, 1.045)       # the sunken foredeck (x0, x1, under the sheer) and the stern platform (x0, x1, its height)
def fdz(x): return zs(x) - DECKF[2]
def decks(A):
    """the sunken foredeck between the coamings and the stern platform under the tiller: fore and aft planks with their seams, a beam at the
    open edge"""
    for x0, x1, zf, n, edge in ((DECKF[0], DECKF[1], fdz, 6, 0), (DECKA[0], DECKA[1], lambda x: DECKA[2], 7, 1)):
        nseg = {2: 9, 1: 4, 0: 2}[Q]; xs = [x0 + (x1 - x0) * i / nseg for i in range(nseg + 1)]
        W = [max(0.012, min(in_y(x, zf(x) - 0.02, 0.003), hb(x))) for x in xs]; wm = max(W); bw = 2 * wm / (n if Q else 1)
        for (xa, wa), (xb, wb) in zip(list(zip(xs, W)), list(zip(xs, W))[1:]): A.poly([(xa, -wa, zf(xa) - 0.006), (xb, -wb, zf(xb) - 0.006), (xb, wb, zf(xb) - 0.006), (xa, wa, zf(xa) - 0.006)], C['dark'], (0, 0, 1))
        for j in range(n if Q else 1):
            y0, y1 = -wm + j * bw + 0.002, -wm + (j + 1) * bw - 0.002; k = pid(); m = C['deck2'] if j % 2 else C['deck']; nw = 3 if Q == 2 else 1; run = []
            for x, w in zip(xs, W): a, b = max(y0, -w), min(y1, w); run.append((x, a, b) if b - a > 0.006 else None)
            for p, q in zip(run, run[1:]):
                if not p or not q: continue
                for i in range(nw):
                    c = []
                    for s, f in ((p, i / nw), (q, i / nw), (q, (i + 1) / nw), (p, (i + 1) / nw)): y = s[1] + (s[2] - s[1]) * f; c.append(A.v(V((s[0], y, zf(s[0]))), (s[0], y * 33, k)))
                    A.f(c, m, (0, 0, 1))
        xe = xs[-1] if edge else xs[0]; we = W[-1] if edge else W[0]; o = 1 if edge else -1; ze = zf(xe)
        A.poly([(xe, -we, ze), (xe, we, ze), (xe, we, ze - 0.022), (xe, -we, ze - 0.022)], C['deck_e'], (o, 0, 0))
        w2 = min(in_y(xe - o * 0.05, ze - 0.09, 0.0), we); plk(A, (xe - o * 0.028, -w2, ze - 0.055), (xe - o * 0.028, w2, ze - 0.055), 0.05, 0.065, C['wood_dk'], wd=(1, 0, 0))
        if Q: A.poly([(xs[0], -W[0], zf(xs[0]) - 0.022), (xs[0], W[0], zf(xs[0]) - 0.022), (xs[-1], W[-1], zf(xs[-1]) - 0.022), (xs[-1], -W[-1], zf(xs[-1]) - 0.022)], C['wood_dk'], (0, 0, -1))


# ---------- the engine: the box, the semi-diesel's cylinder and hot bulb through the lid, the exhaust, the flywheel ----------
def lid_board(A, x0, x1, y0, y1, z, t, hole, m, n=28):
    """a board with a round hole (hole = (x, y, r)): the top and the underside as rings from the board's edge to the hole, its
    edges, and the wall of the hole"""
    hx, hy, r = hole
    def edge_pt(a):
        dx, dy = math.cos(a), math.sin(a); ks = []
        if dx > 1e-9: ks.append((x1 - hx) / dx)
        if dx < -1e-9: ks.append((x0 - hx) / dx)
        if dy > 1e-9: ks.append((y1 - hy) / dy)
        if dy < -1e-9: ks.append((y0 - hy) / dy)
        k = min(ks); return (hx + dx * k, hy + dy * k)
    angs = [2 * math.pi * i / n for i in range(n)] + [math.atan2(cy - hy, cx - hx) for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    angs = sorted(a % (2 * math.pi) for a in angs)
    for zz, up in ((z, 1), (z - t, -1)):
        for i in range(len(angs)):
            a, b = angs[i], angs[(i + 1) % len(angs)]; ea, eb = edge_pt(a), edge_pt(b)
            nr = 6 if up > 0 and Q == 2 else 1; ha, hb_ = (hx + r * math.cos(a), hy + r * math.sin(a)), (hx + r * math.cos(b), hy + r * math.sin(b)); mix = lambda p, q, u: (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)
            for q in range(nr):                 # (in rings, so the planks' grain shows on the lid; the plank by where the piece lies)
                P4 = (mix(ha, ea, q / nr), mix(hb_, eb, q / nr), mix(hb_, eb, (q + 1) / nr), mix(ha, ea, (q + 1) / nr)); k = 400 + int(x0 * 7) + 3 * (sum(p[1] for p in P4) / 4 > -0.15) + 3 * (sum(p[1] for p in P4) / 4 > 0.15)
                A.f([A.v(V((p[0], p[1], zz)), (p[0], p[1] * 33, k)) for p in P4], m, (0, 0, up))
    for i in range(len(angs)):
        a, b = angs[i], angs[(i + 1) % len(angs)]
        pa, pb = (hx + r * math.cos(a), hy + r * math.sin(a)), (hx + r * math.cos(b), hy + r * math.sin(b))
        A.poly([(pa[0], pa[1], z), (pb[0], pb[1], z), (pb[0], pb[1], z - t), (pa[0], pa[1], z - t)], C['box_dk'], (hx - (pa[0] + pb[0]) / 2, hy - (pa[1] + pb[1]) / 2, 0))
    for (ax, ay), (bx, by), o in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
        A.poly([(ax, ay, z), (bx, by, z), (bx, by, z - t), (ax, ay, z - t)], m, o)

def engine(A):
    x0, x1, hw, top = ENG; fine = Q == 2
    if not Q:
        abox(A, x0, x1, -hw, hw, Z_FLOOR, top, C['box2'], skip=('-z',)); acyl(A, (CYL[0], CYL[1], top), (CYL[0], CYL[1], top + 0.36), 0.13, lambda z: C['iron'], 8); acyl(A, (EXH[0] + 0.03, EXH[1], top), (EXH[0] + 0.03, EXH[1], EXH[2]), 0.055, lambda z: C['iron'], 6); return
    # the box: four boards a side with a groove between them, corner posts, a dark backing inside the grooves
    nb = 4; bh = (top - 0.035 - Z_FLOOR) / nb
    for k in range(nb):
        zc = Z_FLOOR + (k + 0.5) * bh; w = bh - 0.005; m = C['box2'] if k % 2 else C['box']
        for sd in (1, -1):
            plk(A, (x0 + 0.03, sd * (hw - 0.011), zc), (x1 - 0.03, sd * (hw - 0.011), zc), w, 0.022, m, wd=(0, 0, 1), up=(0, sd, 0), caps=(False, False), bottom=False, me=C['box_dk'])
        for xx, sd in ((x0 + 0.011, -1), (x1 - 0.011, 1)): plk(A, (xx, -hw + 0.03, zc), (xx, hw - 0.03, zc), w, 0.022, m, wd=(0, 0, 1), up=(sd, 0, 0), caps=(False, False), bottom=False, me=C['box_dk'])
    abox(A, x0 + 0.014, x1 - 0.014, -hw + 0.014, hw - 0.014, Z_FLOOR, top - 0.035, C['dark'], skip=('-z', '+z'))
    for cx in (x0 + 0.018, x1 - 0.018):
        for cy in (-hw + 0.018, hw - 0.018): plk(A, (cx, cy, Z_FLOOR), (cx, cy, top - 0.035), 0.046, 0.046, C['box_dk'], wd=(1, 0, 0), up=(0, 1 if cy > 0 else -1, 0), caps=(False, False))
    # the lid: two boards, the aft one with the exhaust's hole, the fore one with the cylinder's; the hinges and the hasp
    xm = 2.70
    lid_board(A, x0 - 0.02, xm - 0.002, -hw - 0.02, hw + 0.02, top, 0.035, (EXH[0] + 0.06, EXH[1], 0.046), C['box'], 28 if fine else 10)
    lid_board(A, xm + 0.002, x1 + 0.02, -hw - 0.02, hw + 0.02, top, 0.035, (CYL[0], CYL[1], 0.17), C['box2'], 28 if fine else 12)
    if fine:
        for sy in (-0.15, 0.15):               # the seams between the lid's planks, broken by the holes
            for xa, xb, hx, hy, r in ((x0 - 0.02, xm - 0.002, EXH[0] + 0.06, EXH[1], 0.055), (xm + 0.002, x1 + 0.02, CYL[0], CYL[1], 0.17)):
                h = math.sqrt(max(0.0, r * r - (sy - hy) ** 2)); segs = [(xa, hx - h), (hx + h, xb)] if h else [(xa, xb)]
                for u, v in segs: A.poly([(u, sy - 0.0022, top + 0.0012), (v, sy - 0.0022, top + 0.0012), (v, sy + 0.0022, top + 0.0012), (u, sy + 0.0022, top + 0.0012)], C['dark'], (0, 0, 1))
    for hy in (-0.25, 0.25):
        obox(A, (x0 + 0.06, hy, top + 0.003), (0.08, 0, 0), (0, 0.022, 0), (0, 0, 0.003), C['iron'], skip=('-z',))
        acyl(A, (x0 - 0.02, hy - 0.03, top - 0.012), (x0 - 0.02, hy + 0.03, top - 0.012), 0.009, lambda z: C['iron'], 6)
    obox(A, (x1 + 0.03, 0.0, top - 0.06), (0.004, 0, 0), (0, 0.025, 0), (0, 0, 0.05), C['iron'], skip=('-x',))
    obox(A, ((x0 + x1) / 2, hw + 0.026, top - 0.12), (0.06, 0, 0), (0, 0.004, 0), (0, 0, 0.012), C['iron'], skip=('-y',))   # a handle
    # the fuel tank's filler on the lid, brass
    acyl(A, (2.45, 0.27, top), (2.45, 0.27, top + 0.03), 0.032, lambda z: C['brass'], 12)
    acyl(A, (2.45, 0.27, top + 0.03), (2.45, 0.27, top + 0.042), 0.036, lambda z: C['brass'], 12)
    # the cylinder: the water jacket from inside the box up through the lid, the head's flange with its studs, the hot bulb on top
    cx, cy = CYL; z0 = top - 0.25
    acyl(A, (cx, cy, z0), (cx, cy, top + 0.20), 0.125, lambda z: C['eng'], 24 if fine else 14)
    for zz in (top + 0.04, top + 0.12): atorus(A, (cx, cy, zz), (0, 0, 1), 0.125, 0.008, lambda a: C['eng'], 24 if fine else 14, 4)
    acyl(A, (cx, cy, top + 0.20), (cx, cy, top + 0.235), 0.155, lambda z: C['eng'], 24 if fine else 14)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3; acyl(A, (cx + 0.137 * math.cos(a), cy + 0.137 * math.sin(a), top + 0.235), (cx + 0.137 * math.cos(a), cy + 0.137 * math.sin(a), top + 0.26), 0.012, lambda z: C['iron'], 6)
    # the hot bulb (glødehodet), a pear of iron, rust-black, with the blowlamp's bracket under it to the side
    prof = [(0.0, 0.235), (0.088, 0.235), (0.088, 0.249), (0.058, 0.252), (0.055, 0.268), (0.074, 0.290), (0.086, 0.318), (0.086, 0.345), (0.072, 0.372), (0.046, 0.388), (0.022, 0.393), (0.020, 0.412), (0.0, 0.414)]      # a bell on its flange, the plug on the top
    seg = 20 if fine else 10; rings = []
    for r, h in prof:
        rings.append([A.v(V((cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), top + h))) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            j = (k + 1) % seg; A.f([rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], C['rust'], (rings[i][k].co + rings[i + 1][j].co) / 2 - V((cx, cy, top + 0.31)))
    bx = cx - 0.17; beam(A, (cx - 0.09, cy, top + 0.27), (bx, cy, top + 0.27), 0.02, 0.008, C['iron'])
    atorus(A, (bx, cy, top + 0.27), (0, 0, 1), 0.035, 0.006, lambda a: C['iron'], 12, 4)
    # the fuel pump and the lubricator on the cylinder's side, with their copper pipes
    abox(A, cx + 0.12, cx + 0.20, cy - 0.04, cy + 0.04, top + 0.02, top + 0.12, C['eng'])
    if fine:      # the lubricator's sight feeds and its three copper pipes down to the bearings, the priming cock on the head, the compression cock's handle
        for k in range(3): yy = cy + 0.128 + 0.016 * k; F.pipe(A, [(cx + 0.075 + 0.022 * k, cy + 0.172, top + 0.115), (cx + 0.075 + 0.022 * k, cy + 0.190, top + 0.085), (cx + 0.07 + 0.024 * k, cy + 0.178, top + 0.040), (cx + 0.05 + 0.03 * k, cy + 0.150, top + 0.004), (cx + 0.05 + 0.03 * k, cy + 0.145, top - 0.04)], 0.0035, C['copper'], 5)
        acyl(A, (cx - 0.02, cy - 0.118, top + 0.235), (cx - 0.02, cy - 0.118, top + 0.275), 0.010, lambda z: C['brass'], 8); acyl(A, (cx - 0.02, cy - 0.118, top + 0.275), (cx - 0.02, cy - 0.118, top + 0.300), 0.017, lambda z: C['brass'], 10, r1=0.021); acyl(A, (cx - 0.02, cy - 0.118, top + 0.252), (cx - 0.055, cy - 0.142, top + 0.258), 0.004, lambda z: C['brass'], 5)
        obox(A, (cx - 0.128, cy + 0.0, top + 0.08), (0.0015, 0, 0), (0, 0.030, 0), (0, 0, 0.018), C['brass'], skip=('+x',))
    abox(A, cx + 0.06, cx + 0.14, cy + 0.12, cy + 0.17, top + 0.10, top + 0.19, C['brass'])
    for k in range(2): acyl(A, (cx + 0.08 + 0.04 * k, cy + 0.145, top + 0.19), (cx + 0.08 + 0.04 * k, cy + 0.145, top + 0.23), 0.012, lambda z: C['glass'], 8)
    F.pipe(A, [(cx + 0.16, cy, top + 0.12), (cx + 0.16, cy, top + 0.30), (cx + 0.06, cy, top + 0.33)], 0.006, C['copper'], 6)
    F.pipe(A, [(cx + 0.10, cy + 0.12, top + 0.14), (cx + 0.05, cy + 0.10, top + 0.14)], 0.005, C['copper'], 6)
    F.pipe(A, [(cx - 0.12, cy - 0.06, top + 0.215), (cx - 0.20, cy - 0.10, top + 0.15), (cx - 0.22, cy - 0.10, top)], 0.012, C['copper'], 8)   # the cooling water
    # the exhaust: up through the lid, the silencer, a stay to the box, the bend and the mouth
    ex, ey, ez = EXH; px = ex + 0.06
    acyl(A, (px, ey, top - 0.12), (px, ey, top + 0.14), 0.031, lambda z: C['rust'], 12, cap=False)
    acyl(A, (px, ey, top + 0.14), (px, ey, top + 0.20), 0.031, lambda z: C['iron'], 12, cap=False, r1=0.056)
    acyl(A, (px, ey, top + 0.20), (px, ey, top + 0.50), 0.056, lambda z: C['iron'], 14, cap=False)
    acyl(A, (px, ey, top + 0.50), (px, ey, top + 0.56), 0.056, lambda z: C['iron'], 14, cap=False, r1=0.031)
    if fine:       # the riser lagged with asbestos rope up to the silencer, so nobody burns himself
        for k in range(9): atorus(A, (px, ey, top + 0.022 + 0.0135 * k), (0.03 * math.sin(k * 2.1), 0.03 * math.cos(k * 1.7), 1), 0.0355, 0.0072, lambda a: C['lag'], 14, 5)
    for zz in (top + 0.26, top + 0.44): atorus(A, (px, ey, zz), (0, 0, 1), 0.056, 0.007, lambda a: C['iron'], 14, 4)
    acyl(A, (px, ey, top + 0.56), (px, ey, ez - 0.10), 0.031, lambda z: C['iron'], 12, cap=False)
    bend = [(px, ey, ez - 0.10), (px - 0.015, ey, ez - 0.045), (px - 0.04, ey, ez - 0.012), (ex, ey, ez)]
    bar(A, [V(p) for p in bend], V((0, 1, 0)), [(0.031 * math.cos(2 * math.pi * k / 12), 0.031 * math.sin(2 * math.pi * k / 12)) for k in range(12)], C['iron'], T=[V((-1, 0, 0.3))] * 4, caps=(False, False)); acyl(A, V((ex, ey, ez)) - V((-0.8, 0, 0.6)) * 0.012, V((ex, ey, ez)) - V((-0.8, 0, 0.6)) * 0.010, 0.029, lambda z: C['soot'], 12)
    atorus(A, (ex, ey, ez), (-0.8, 0, 0.6), 0.031, 0.006, lambda a: C['soot'], 12, 4)
    beam(A, (px, ey - 0.05, top + 0.35), (px, -hw - 0.005, top + 0.02), 0.025, 0.006, C['iron'])
    # the flywheel aft of the box (its own guard rail), the gear lever and the throttle beside the skipper
    fx, fz = x0 - 0.08, Z_FLOOR + 0.31
    atorus(A, (fx, 0, fz), (1, 0, 0), 0.25, 0.035, lambda a: C['steel_w'], 40 if fine else 18, 8 if fine else 5)
    acyl(A, (x0, 0, fz), (fx - 0.05, 0, fz), 0.055, lambda zz: C['eng'], 14); acyl(A, (fx - 0.066, 0, fz), (fx - 0.05, 0, fz), 0.022, lambda zz: C['steel_w'], 6)
    for k in range(6):
        e = V((0, math.cos(k * math.pi / 3), math.sin(k * math.pi / 3))); beam(A, V((fx, 0, fz)) + e * 0.05, V((fx, 0, fz)) + e * 0.225, 0.03, 0.05, C['eng'], up=(1, 0, 0))
    if fine: q = V((fx - 0.033, 0.25 * math.cos(0.9), fz + 0.25 * math.sin(0.9))); acyl(A, q, q + V((-0.055, 0, 0)), 0.013, lambda z: C['steel_w'], 10)      # the pin she is swung by
    acyl(A, (x0 - 0.15, 0.38, Z_FLOOR), (x0 - 0.05, 0.38, Z_FLOOR + 0.62), 0.016, lambda zz: C['iron'], 8)
    acyl(A, (x0 - 0.05, 0.38, Z_FLOOR + 0.60), (x0 - 0.04, 0.38, Z_FLOOR + 0.72), 0.024, lambda zz: C['wood_dk'], 8)
    acyl(A, (x0 - 0.10, 0.315, Z_FLOOR + 0.30), (x0 - 0.02, 0.315, Z_FLOOR + 0.52), 0.009, lambda zz: C['iron'], 6)
    acyl(A, (x0 - 0.02, 0.315, Z_FLOOR + 0.52), (x0 - 0.01, 0.315, Z_FLOOR + 0.57), 0.016, lambda zz: C['wood_dk'], 6)
    abox(A, x0 - 0.17, x0 - 0.06, 0.34, 0.42, Z_FLOOR, Z_FLOOR + 0.06, C['iron'])        # the lever's quadrant


# ---------- the rudder and the tiller (their own part), the propeller (its own part) ----------
# the rudder hangs on the sternpost's rake: the axis from the heel iron's pin to the head (the drawing's two hinges). The game turns the part
# about that axis (anchors skiff.tiller.rake, view3d/13-instruments.js), so the blade stays at the post when she turns
AXIS = ((0.410, 0.0, 0.03), (TILLER[0][0], 0.0, TILLER[0][2]))
RAKE = math.atan2(AXIS[0][0] - AXIS[1][0], AXIS[1][2] - AXIS[0][2])
RUD_F = Tab([(0.036, 0.404), (0.119, 0.381), (0.217, 0.354), (0.316, 0.349), (0.404, 0.365), (0.468, 0.390), (0.557, 0.341), (0.684, 0.243), (0.865, 0.123), (1.007, 0.046), (1.139, 0.008), (1.30, -0.008), (1.405, -0.012), (1.49, -0.014), (1.53, -0.032), (1.547, -0.075)])
RUD_A = Tab([(0.036, 0.118), (0.086, 0.033), (0.173, -0.033), (0.283, -0.076), (0.426, -0.098), (0.623, -0.096), (0.81, -0.106), (1.029, -0.142), (1.249, -0.174), (1.40, -0.186), (1.49, -0.186), (1.53, -0.165), (1.547, -0.120)])
RUD_PINS = (0.97, 1.21)
def rudder(A):
    """the broad outboard rudder: three boards on edge, thinning aft, the head doubled where the tiller goes through it, round on top;
    iron straps at the hinges"""
    ns = {2: 30, 1: 14, 0: 7}[Q]; nc = {2: 7, 1: 3, 0: 1}[Q]; z0, z1 = 0.036, 1.547; th = lambda u, z: (0.021 - 0.010 * u) + 0.013 * ss(1.24, 1.29, z); G = {}
    zz = sorted([z0 + (z1 - z0) * i / ns for i in range(ns + 1)] + ([1.245, 1.285, 1.52, 1.54] if Q == 2 else [])); ns = len(zz) - 1
    for sg in (1, -1):
        for i, z in enumerate(zz):
            f, a = RUD_F(z), RUD_A(z)
            for j in range(nc + 1): u = j / nc; G[(sg, i, j)] = A.v(V((f + (a - f) * u, sg * th(u, z), z)), (z, (f - a) * u * 33 + 3, 90 + int(u * 2.999)))
        for i in range(ns):
            for j in range(nc): A.f([G[(sg, i, j)], G[(sg, i + 1, j)], G[(sg, i + 1, j + 1)], G[(sg, i, j + 1)]], C['rud'], (0, sg, 0))
    for i in range(ns):
        for j, d in ((0, 1), (nc, -1)): A.f([A.v(G[k].co) for k in ((1, i, j), (1, i + 1, j), (-1, i + 1, j), (-1, i, j))], C['rud'], (d, 0, 0))
    for i, d in ((0, -1), (ns, 1)):
        for j in range(nc): A.f([A.v(G[k].co) for k in ((1, i, j), (1, i, j + 1), (-1, i, j + 1), (-1, i, j))], C['rud'], (0, 0, d))
    waterline(A, ('rud',))
    if Q < 2: return
    for sg in (1, -1):
        for u in (0.36, 0.70):                 # the seams between the boards
            P = [V((RUD_F(z) + (RUD_A(z) - RUD_F(z)) * u, sg * (th(u, z) + 0.0012), z)) for z in [0.10 + 1.13 * i / 14 for i in range(15)]]
            for p, q in zip(P, P[1:]): A.poly([p + V((0.0025, 0, 0)), q + V((0.0025, 0, 0)), q - V((0.0025, 0, 0)), p - V((0.0025, 0, 0))], C['seam'], (0, sg, 0))
        for zp in RUD_PINS:                    # the straps and their bolts
            f = RUD_F(zp); a = f - 0.17; ym = (th(0, zp) + th(0.8, zp)) / 2 + 0.004; obox(A, ((f + a) / 2, sg * ym, zp), (0.085, sg * -0.0025, 0), (0, sg * 0.0035, 0), (0, 0, 0.019), C['rust'], skip=('-y',))
            for d in (0.035, 0.09, 0.145): acyl(A, (f - d, sg * ym, zp), (f - d, sg * (ym + 0.009), zp), 0.008, lambda z: C['iron'], 6)
        acyl(A, (-0.10, sg * 0.034, 1.34), (-0.10, sg * 0.040, 1.34), 0.010, lambda z: C['iron'], 6)
    d = (V(AXIS[1]) - V(AXIS[0])).normalized()
    for zp in (0.045,) + RUD_PINS: p = V((AXIS[0][0] - math.tan(RAKE) * (zp - AXIS[0][2]), 0, zp)); acyl(A, p - d * 0.045, p + d * 0.045, 0.011, lambda z: C['iron'], 8)

def tiller_part():
    """the tiller through the rudder's head, the rudder and the flag staff in its irons on the head's after edge (their own part)"""
    A = Wood('tiller'); p0, p1 = V(TILLER[0]), V(TILLER[1]); n = 14; P = []; S = []
    for i in range(n + 1):
        t = i / n; p = p0 + V((-0.125, 0, 0.002)) + (p1 - p0 + V((0.165, 0, 0))) * t; P.append(p + V((0, 0, 0.030 * math.sin(math.pi * t) * (1 - t)))); S.append((1.0 - 0.35 * t, 1.0 - 0.38 * t))     # (a slight bow up)
    bar(A, P, V((0, 1, 0)), [(-0.017, -0.012), (-0.011, -0.021), (0.011, -0.021), (0.017, -0.012), (0.017, 0.012), (0.011, 0.021), (-0.011, 0.021), (-0.017, 0.012)], C['spar'], k=95, scale=S)
    acyl(A, p1 - V((0.05, 0, -0.002)), p1 + V((0.045, 0, 0)), 0.0165, lambda z: C['spar'], 10, r1=0.0185)
    rudder(A)
    for sg in (1, -1): obox(A, (p0.x + 0.115, sg * 0.0, p0.z + 0.030), (0.010, 0, 0), (0, 0.012, 0), (0, 0, 0.022), C['wood_dk'])       # the wedge
    foot = V((-0.203, 0, 1.26)); acyl(A, foot, POLE_TOP, 0.017, lambda z: C['spar'], 8, r1=0.011)
    for zz in (1.29, 1.44): t = (zz - foot.z) / (POLE_TOP[2] - foot.z); px = foot.x + (POLE_TOP[0] - foot.x) * t; atorus(A, (px, 0, zz), (0, 0, 1), 0.021, 0.005, lambda a: C['iron'], 10, 4)
    acyl(A, V(POLE_TOP) - V((0, 0, 0.012)), V(POLE_TOP), 0.018, lambda z: C['brass'], 8)
    return A.done()

def propeller():
    """the propeller (its own part, it turns in the game): three bronze blades of fixed pitch, in the frame of its hub"""
    A = Acc('prop')
    F.propeller(A, PROP, (1, 0, 0), PROP_R, C['bronze'], n=3, hub=0.26, pitch=0.8, skew=0.25, cpp=False)
    return A.done()


# ---------- the lanterns ----------
# Sjøveisreglene regel 23 (d)(i): 7.00 m is not under 7 m, so one all-round white and the sidelights; vedlegg I 2(d): the white at least 1 m
# higher than the sidelights. The sidelights in small iron lanterns on the washboards just forward of the forward thwart, red and green
# glass outboard, a screen board inboard; the all-round white on an iron staff through the port washboard forward of the skipper's thwart:
# the tiller swings 41 degrees each way (13-instruments.js: wheelA x 0.3, at most 2.4), and there it is out of its reach (check()).
# The anchors carry their type (vessel3d.js lanterns)
LAMP_X = 5.78; LAMP_W = (1.44, 0.735)
def lamp_y(): return hb(LAMP_X) - 0.055
def lamp_z(): return wash(LAMP_X, 0.35)[1] + 0.082
def white_z(): return lamp_z() + 1.03
def lantern_geo(A):
    fine = Q > 0
    for side, glass in ((1, 'lampR'), (-1, 'lampG')):                                  # port red, starboard green (y to port)
        yb = side * lamp_y(); z = lamp_z(); g = C[glass]; zb = wash(LAMP_X, 0.35)[1]
        bx_ = lambda x0, x1, y0, y1, z0, z1, m: abox(A, x0, x1, min(yb + side * y0, yb + side * y1), max(yb + side * y0, yb + side * y1), z0, z1, m)
        bx_(LAMP_X - 0.075, LAMP_X + 0.075, -0.062, 0.032, zb - 0.012, zb + 0.014, C['deck_e'])       # the block on the washboard
        bx_(LAMP_X - 0.05, LAMP_X + 0.05, -0.045, 0.02, z - 0.066, z + 0.06, C['iron'])               # the housing
        if fine:
            for k in range(8):                                                                      # the lens: a half round of coloured glass outboard
                a0, a1 = -math.pi / 2 + math.pi * k / 8, -math.pi / 2 + math.pi * (k + 1) / 8
                p = lambda a, zz: V((LAMP_X + 0.042 * math.sin(a), yb + side * (0.02 + 0.03 * math.cos(a)), zz))
                A.poly([p(a0, z - 0.04), p(a1, z - 0.04), p(a1, z + 0.045), p(a0, z + 0.045)], g, V((math.sin((a0 + a1) / 2), side * math.cos((a0 + a1) / 2), 0)))
            for zz in (z - 0.045, z + 0.045): bx_(LAMP_X - 0.05, LAMP_X + 0.05, 0.018, 0.056, zz - 0.004, zz + 0.004, C['iron'])
            bx_(LAMP_X - 0.10, LAMP_X + 0.10, -0.063, -0.048, zb + 0.012, z + 0.095, C['dark'])       # the screen board, matt black (LYS-02)
            acyl(A, (LAMP_X, yb - side * 0.012, z + 0.06), (LAMP_X, yb - side * 0.012, z + 0.10), 0.02, lambda zz: C['iron'], 8)
            acyl(A, (LAMP_X, yb - side * 0.012, z + 0.10), (LAMP_X, yb - side * 0.012, z + 0.115), 0.035, lambda zz: C['iron'], 8, r1=0.01)
        else: bx_(LAMP_X - 0.04, LAMP_X + 0.04, 0.02, 0.03, z - 0.04, z + 0.04, g)
    sx, sy = LAMP_W; zt = white_z(); zb = zs(sx) + 0.05; sg_ = 8 if Q else 5
    acyl(A, (sx, sy, zs(sx) - 0.24), (sx, sy, zt - 0.08), 0.015, lambda zz: C['iron'], sg_)                                          # the staff
    acyl(A, (sx, sy, zt - 0.08), (sx, sy, zt - 0.065), 0.04, lambda zz: C['iron'], 12 if Q else 6)
    acyl(A, (sx, sy, zt - 0.065), (sx, sy, zt + 0.055), 0.036, lambda zz: C['lampW'], 12 if Q else 6)                                # the white glass
    acyl(A, (sx, sy, zt + 0.055), (sx, sy, zt + 0.075), 0.045, lambda zz: C['iron'], 12 if Q else 6, r1=0.02)                         # its cap
    if fine:
        for k in range(3): a = 2 * math.pi * k / 3; acyl(A, (sx + 0.038 * math.cos(a), sy + 0.038 * math.sin(a), zt - 0.065), (sx + 0.038 * math.cos(a), sy + 0.038 * math.sin(a), zt + 0.055), 0.004, lambda zz: C['iron'], 4)
        atorus(A, (sx, sy, zt + 0.068), (1, 0, 0), 0.027, 0.004, lambda a: C['iron'], 10, 4, 0, math.pi)
        acyl(A, (sx, sy, zb - 0.03), (sx, sy, zb + 0.022), 0.034, lambda zz: C['iron'], 10)                                             # the flange on the washboard
def lantern_anchors(G):
    z = lamp_z(); sx, sy = LAMP_W; y = lamp_y() + 0.045
    return [[G(LAMP_X, y, z), [1, 0.12, 0.1], 'port'], [G(LAMP_X, -y, z), [0.1, 1, 0.35], 'stbd'], [G(sx, sy, white_z()), [1, 0.95, 0.85], 'allround']]


# ---------- on deck: the tarpaulin, the bollard, the thole pins, the oars, the bailer and the pump, the gutting table ----------
def tarp(A):
    """Father's worn tarpaulin, folded in a heap on the sunken foredeck, its loose end hanging down over the deck's after edge"""
    nu, nv = (20, 14) if Q == 2 else (9, 6); xe = DECKF[0] - 0.006; G = []; hang = 6 if Q == 2 else 3
    for i in range(nu + 1):
        if i < hang: s = i / hang; x = xe - 0.045 + 0.045 * s; hw = 0.30
        else: s = (i - hang) / (nu - hang); x = xe + 0.44 * s; hw = min(0.31, coam_y(x) - 0.018) * (1 - 0.25 * s * s)
        row = []
        for j in range(nv + 1):
            v = j / nv; yy = (2 * v - 1) * hw
            if i < hang: zz = fdz(xe) + 0.012 - (0.24 + 0.09 * n3(yy * 6.0, 1.7)) * (1 - s) ** 1.3; xx = x - 0.022 * (1 - s) * (1 + 1.6 * n3(yy * 8.0, 2.3))
            else:
                hump = 0.125 * (1 - abs(2 * v - 1) ** 3) * math.sin(math.pi * min(1.0, s * 1.12)) ** 0.5
                fold = 0.3 * math.sin(yy * 23 + 2.5 * n3(x * 4.0, yy * 4.0)) + 0.4 * n3(x * 7.0, yy * 7.0, 1); zz = fdz(x) + 0.008 + hump * (1 + 0.35 * fold); xx = x
            row.append(A.v(V((xx, yy, zz))))
        G.append(row)
    for i in range(nu):
        for j in range(nv):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]
            if i < hang: A.f(q, C['canvas'], (-1, 0, 0.2)); A.poly([p.co + V((0.006, 0, 0)) for p in q], C['canvas2'], (1, 0, 0))
            else: A.f(q, C['canvas'], (0, 0, 1))
    for y in (-0.16, 0.12):       # its lashing
        P = [V((xe + 0.44 * t - 0.004, y + 0.03 * math.sin(3 * t), fdz(xe + 0.44 * t) + 0.018 + 0.133 * math.sin(math.pi * min(1.0, t * 1.12)) ** 0.5)) for t in [i / 8 for i in range(9)]]
        if Q == 2: F.pipe(A, P, 0.005, C['rope'], 5)

TABLE = (3.42, 4.08, 0.50)
def table_z(): return round(gun(4.08) + 0.046, 3)
def gutting_table(A):
    """the gutting table across the port rail aft of the middle thwart: a scrubbed board with a rim on three sides, open over the side so
    the guts go overboard, on legs to the floor; the knife, a whetstone, the bucket for liver and roe"""
    x0, x1, yi = TABLE; zt = table_z(); yo = hb(3.75) + 0.07; n = 3
    for i in range(n): w = (x1 - x0) / n; plk(A, (x0 + (i + 0.5) * w, yi, zt - 0.015), (x0 + (i + 0.5) * w, yo, zt - 0.015), w - 0.003, 0.030, C['table'], wd=(1, 0, 0))
    for a, b in (((x0 + 0.016, yi + 0.026, zt + 0.019), (x0 + 0.016, yo - 0.08, zt + 0.019)), ((x1 - 0.016, yi + 0.026, zt + 0.019), (x1 - 0.016, yo - 0.08, zt + 0.019)), ((x0 + 0.003, yi + 0.014, zt + 0.021), (x1 - 0.003, yi + 0.014, zt + 0.021))): plk(A, a, b, 0.024, 0.05, C['wood_dk'])
    if not Q: return
    for x in (x0 + 0.08, x1 - 0.04): plk(A, (x, yi + 0.05, Z_FLOOR), (x, yi + 0.05, zt - 0.03), 0.055, 0.055, C['wood_dk'], wd=(1, 0, 0), up=(0, 1, 0))
    plk(A, (x0 + 0.05, yi + 0.05, zt - 0.055), (x1 - 0.01, yi + 0.05, zt - 0.055), 0.04, 0.05, C['wood_dk'])
    if Q < 2: return
    abox(A, 3.66, 3.80, yi + 0.12, yi + 0.17, zt, zt + 0.018, C['wood_dk'])
    board(A, [V((3.80, yi + 0.135, zt + 0.004)), V((3.98, yi + 0.13, zt + 0.004)), V((3.98, yi + 0.155, zt + 0.004)), V((3.80, yi + 0.165, zt + 0.004))], (0, 0, 1), 0.003, C['steel'])
    abox(A, 3.48, 3.60, yi + 0.25, yi + 0.30, zt, zt + 0.022, C['stone'])
    acyl(A, (3.95, 0.30, Z_FLOOR), (3.95, 0.30, Z_FLOOR + 0.24), 0.13, lambda zz: C['crate3'], 16, r1=0.15, cap=False)
    t = bucket_in(A, 3.95, 0.30, 0.13, 0.15, 0.24)

def bucket_in(A, x, y, r0, r1, h):
    """a bucket's inside, its bottom and rim, and the bail lying over the rim"""
    z = Z_FLOOR; n = 16; a = [2 * math.pi * k / n for k in range(n)]; lo = [A.v(V((x + (r0 - 0.004) * math.cos(t), y + (r0 - 0.004) * math.sin(t), z + 0.012))) for t in a]; hi = [A.v(V((x + (r1 - 0.004) * math.cos(t), y + (r1 - 0.004) * math.sin(t), z + h))) for t in a]
    for k in range(n): j = (k + 1) % n; A.f([lo[k], lo[j], hi[j], hi[k]], C['crate3'], V((x, y, z + 0.1)) - (lo[k].co + hi[j].co) / 2)
    A.f([A.v(q.co) for q in lo], C['bilge'], (0, 0, 1)); atorus(A, (x, y, z + h), (0, 0, 1), r1, 0.006, lambda t: C['crate3'], 16, 4); atorus(A, (x, y, z + h + 0.004), V((0.25, 0.1, 1)), r1 + 0.004, 0.003, lambda t: C['iron'], 14, 4, 0.2, math.pi + 0.2)

def oar(A, a, b, flat):
    """an oar from the grip at a to the blade's tip at b, the blade lying flat (flat: the blade's width direction)"""
    a, b = V(a), V(b); d = (b - a).normalized(); Ln = (b - a).length; n_ = 8 if Q == 2 else 5
    acyl(A, a, a + d * 0.12, 0.016, lambda z: C['wood_dk'], n_)
    acyl(A, a + d * 0.12, a + d * (Ln * 0.33), 0.022, lambda z: C['spar'], n_)
    acyl(A, a + d * (Ln * 0.33), a + d * (Ln - 0.62), 0.022, lambda z: C['spar'], n_, r1=0.017)
    w = V(flat).normalized(); n = d.cross(w).normalized(); w = n.cross(d).normalized()
    P = [a + d * (Ln - 0.64) + w * 0.018, a + d * (Ln - 0.38) + w * 0.065, a + d * (Ln - 0.02) + w * 0.068, b + w * 0.03, b - w * 0.03, a + d * (Ln - 0.02) - w * 0.068, a + d * (Ln - 0.38) - w * 0.065, a + d * (Ln - 0.64) - w * 0.018]
    A.poly([p + n * 0.006 for p in P], C['spar'], n); A.poly([p - n * 0.006 for p in P], C['spar'], -n)
    for p, q in zip(P, P[1:] + P[:1]): A.poly([p + n * 0.006, q + n * 0.006, q - n * 0.006, p - n * 0.006], C['spar'], (p + q) / 2 - (a + d * (Ln - 0.3)))

def oar_places():
    """the two oars, one on the other on the port riser against the frames, under the washboard between the white light's staff and the
    middle thwart's knee (28.12.2026: they lay on the thwarts, through the stack of wrasse pots beside the engine box)"""
    x0, x1 = 1.55, 4.09; z0, z1 = 1.012, 1.028; a = (x0, in_y(x0, z0, 0.030) - 0.020, z0); b = (x1, in_y(x1, z1, 0.030) - 0.072, z1)
    return [(a, b), ((a[0] + 0.03, a[1] - 0.002, a[2] + 0.042), (b[0] - 0.02, b[1] - 0.004, b[2] + 0.046))]
OARS = oar_places()
def pump_places():
    x = 1.95; z0, z1 = Z_FLOOR, gun(x) - 0.03; return ((x, -(in_y(x, z0 + 0.02) - 0.060), z0), (x, -(coam_y(x) - 0.066), z1))       # up inside the coaming, clear of the washboard
PUMP = pump_places()
def deck_gear(A):
    fine = Q == 2; tarp(A)
    # the bollard through the foredeck with its cross pin; the wooden cleats on the washboards aft
    bx = 6.52; zb = fdz(bx); zt = gun(bx) + 0.115
    acyl(A, (bx, 0, zb), (bx, 0, zt - 0.015), 0.045, lambda zz: C['wood_dk'], 12 if fine else 7); acyl(A, (bx, 0, zt - 0.015), (bx, 0, zt), 0.045, lambda zz: C['wood_dk'], 12 if fine else 7, r1=0.034)
    acyl(A, (bx, -0.085, zt - 0.06), (bx, 0.085, zt - 0.06), 0.013, lambda zz: C['iron'], 8 if fine else 5)
    for side in (1, -1):
        x = 0.74; y, z = wash(x, 0.5); c = V((x, side * y, z)); t = V((1.0, side * 0.55, -0.02)).normalized()
        for e in (-0.035, 0.035): obox(A, c + t * e + V((0, 0, 0.014)), t * 0.012, V((-t.y, t.x, 0)) * 0.012, V((0, 0, 0.016)), C['spar'])
        P = [c + t * (0.095 * s) + V((0, 0, 0.036 + 0.012 * abs(s) ** 2)) for s in (-1, -0.6, 0, 0.6, 1)]; bar(A, P, V((-t.y, t.x, 0)), [(-0.011, -0.008), (0.011, -0.008), (0.008, 0.010), (-0.008, 0.010)], C['spar'])
        # the thole pins in their blocks on the washboard, for the forward thwart
        x = 5.08; y, z = wash(x, 0.45); y2, z2 = wash(x + 0.2, 0.45); plk(A, (x - 0.09, side * wash(x - 0.09, 0.45)[0], wash(x - 0.09, 0.45)[1] + 0.012), (x + 0.27, side * wash(x + 0.27, 0.45)[0], wash(x + 0.27, 0.45)[1] + 0.012), 0.06, 0.030, C['box_dk'], c=0.008)
        for tx in (x, x + 0.16): y, z = wash(tx, 0.45); acyl(A, (tx, side * y, z + 0.01), (tx, side * y, z + 0.15), 0.012, lambda zz: C['spar'], 8 if fine else 5, r1=0.010)
    # the oars along the port side on the riser
    for a_, b_ in OARS: oar(A, a_, b_, (0, 1, 0))
    # the bailer, a wooden scoop under the skipper's thwart, and the old hand pump leaning up the starboard side, clear of the floor where
    # the nets and the line tubs stand (28.12.2026: it stood in the net tub): the barrel, the rod with its handle, the outlet through the side
    # on the plank under the name's
    bx, by = 1.08, -0.16
    if fine:
        acyl(A, (bx, by, Z_FLOOR + 0.01), (bx, by, Z_FLOOR + 0.09), 0.08, lambda zz: C['spar'], 12, cap=False, r1=0.095); acyl(A, (bx, by, Z_FLOOR + 0.006), (bx, by, Z_FLOOR + 0.012), 0.08, lambda zz: C['wood_dk'], 12)
        beam(A, (bx - 0.07, by, Z_FLOOR + 0.06), (bx - 0.25, by, Z_FLOOR + 0.11), 0.03, 0.022, C['wood_dk'])
    p0, p1 = (V(p) for p in PUMP); d = (p1 - p0).normalized(); acyl(A, p0, p1, 0.040, lambda zz: C['wood_dk'], 14 if fine else 6)
    acyl(A, p1, p1 + d * 0.018, 0.047, lambda zz: C['iron'], 14 if fine else 6); acyl(A, p1 + d * 0.018, p1 + d * 0.085, 0.008, lambda zz: C['iron'], 6)
    e = V((1, 0, 0)); acyl(A, p1 + d * 0.085 - e * 0.075, p1 + d * 0.085 + e * 0.075, 0.013, lambda zz: C['spar'], 8 if fine else 5)
    if fine:
        for t in (0.12, 0.62): atorus(A, tuple(p0 + (p1 - p0) * t), tuple(d), 0.040, 0.005, lambda a: C['iron'], 14, 4)
        q = p0 + (p1 - p0) * 0.66; o = on_hull(6, 0.55, -1)(PUMP[0][0], 0); acyl(A, q, o[0] - o[1] * 0.004, 0.017, lambda zz: C['copper'], 10, cap=False)
        atorus(A, tuple(o[0] + o[1] * 0.002), tuple(o[1]), 0.021, 0.0045, lambda a: C['copper'], 14, 5); acyl(A, o[0] + o[1] * 0.0008, o[0] + o[1] * 0.0014, 0.018, lambda zz: C['dark'], 12)
        # the mooring line in a coil on the stern platform, its end up to the starboard cleat
        for k in range(5): atorus(A, (0.46, -0.05, DECKA[2] + 0.010 + 0.013 * k), (0, 0, 1), 0.120 - 0.006 * (k % 3), 0.0075, lambda a: C['rope'], 20, 5)
        y, z = wash(0.74, 0.5); F.pipe(A, [(0.46, -0.165, DECKA[2] + 0.066), (0.53, -0.22, DECKA[2] + 0.12), (0.60, coam_y(0.60) * -1 + 0.03, gun(0.60) - 0.05), (0.62, -coam_y(0.62), gun(0.62) + 0.008), (0.72, -y, z + 0.03)], 0.0075, C['rope'], 6)


# ---------- what the years and the work have left on her (28.12.2026, Jonas: «alt av detaljer på båtene som vil heve realismen») ----------
# read off photographs of clinker-built motor snekker of this very type (docs/skipsmodeller/trebat-grunnlag.md kap. 9): the pine's knots and
# drying cracks, the weeping under the fastenings, the roves inside, a new length of plank, the grooves where the lines run
def flake(A, P, n, m, lift=0.0013):
    """a flat mark lying on a surface: the outline P lifted a hair out along n"""
    A.poly([p + n * lift for p in P], m, n)
def crack(A, at, u0, u1, w, m, step=0.06, lift=0.0013):
    """a drying crack along the grain, widest at its middle: at(u, v) gives the surface's point at u along and v (m) across, and its normal"""
    n_ = max(2, int(math.ceil((u1 - u0) / step))); R = []
    for i in range(n_ + 1):
        t = i / n_; u = u0 + (u1 - u0) * t; h = max(0.00012, w * math.sin(math.pi * t) ** 0.7) / 2; p, n = at(u, -h); q, _ = at(u, h); R.append((p + n * lift, q + n * lift, n))
    for (a, b, n), (c, d, _) in zip(R, R[1:]): A.poly([a, c, d, b], m, n)
def on_hull(k, f, side):
    """strake k's outside as a surface for flake and crack: x along, v metres up from the share f"""
    def at(x, v):
        A_, B_ = strake(x, k)[:2]; g = f + v / max(0.03, math.dist(A_, B_)); return spt(x, k, g, side), snm(x, k, min(0.95, max(0.05, g)), side)
    return at
def oval(at, u, rx, ry, n=8): return [at(u + rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n))[0] for i in range(n)]

def weathering(A):
    """the planking's knots, cracks and weeping rivets, the washboard's and the thwarts' cracks, the line's grooves over the starboard rail"""
    rr = random.Random(23)
    for side in (1, -1):
        for k in range(NSTRAKE):
            a, b = XE[k + 1]; a0, b0 = XE[k]; wet = lambda x, f: spt(x, k, f, side).z < WL + 0.055
            for _ in range(5 if k > 2 else 2):                                          # knots
                x = rr.uniform(a + 0.35, b - 0.35); f = rr.uniform(0.25, 0.78); at = on_hull(k, f, side)
                if wet(x, f) or math.dist(*strake(x, k)[:2]) < 0.08: continue
                r = rr.uniform(0.006, 0.011); flake(A, oval(at, x, r * 1.35, r), at(x, 0)[1], C['knot'])
            for _ in range(3 if k > 2 else 1):                                          # cracks, short ones from the butts and the ends, long ones anywhere
                x = rr.uniform(a + 0.25, b - 0.75); f = rr.uniform(0.2, 0.8); ln = rr.uniform(0.18, 0.50)
                if wet(x, f) or wet(x + ln, f) or math.dist(*strake(x, k)[:2]) < 0.09: continue
                crack(A, on_hull(k, f, side), x, x + ln, rr.uniform(0.0010, 0.0021), C['crack1'])
            if k:                                                                       # the weeping: from under the lap down the plank below
                x = max(a0, a) + 0.12
                while x < min(b0, b) - 0.10:
                    w = math.dist(*strake(x, k - 1)[:2]); ln = rr.uniform(0.018, 0.075)
                    if rr.random() < 0.42 and alive(x, k - 1) and w > 0.10 and spt(x, k - 1, 0.98 - ln / w, side).z > WL + 0.06:
                        at = on_hull(k - 1, 0.985, side); h = rr.uniform(0.0022, 0.0045); flake(A, [at(x - h, 0)[0], at(x + h, 0)[0], at(x + h * 0.9, -ln * 0.6)[0], at(x, -ln)[0], at(x - h * 0.9, -ln * 0.6)[0]], at(x, -ln / 2)[1], C['weep'])
                    x += 0.15
        # the washboard: cracks along it, and at the hauling place to starboard the grooves the lines have cut across it
        top = lambda x, v, f=0.5: (V((x, side * (wash(x, f)[0] + v), wash(x, f)[1])), V((0, side * TILT / WASHW * -0.0, 1)))
        for _ in range(9):
            x = rr.uniform(0.5, 6.0); f = rr.uniform(0.2, 0.85); ln = rr.uniform(0.15, 0.45); crack(A, lambda u, v, f=f: top(u, v, f), x, x + ln, rr.uniform(0.0011, 0.0022), C['crack4'], step=0.05)
    for i in range(9):
        x = 3.42 + 0.09 * i + rr.uniform(-0.03, 0.03); h = rr.uniform(0.0016, 0.0030); sk = rr.uniform(-0.02, 0.02); q = []
        for f in (0.03, rr.uniform(0.35, 0.95)): y, z = wash(x + sk * f, f); q.append(V((x + sk * f, -y, z)))
        d = V((1, 0, 0)); flake(A, [q[0] - d * h, q[0] + d * h, q[1] + d * h * 0.3, q[1] - d * h * 0.3], V((0, 0, 1)), C['groove'])
        y, z = coam_y(x), gun(x); flake(A, [V((x - h, -y - 0.004, z)), V((x + h, -y - 0.004, z)), V((x + h, -y + 0.004, z)), V((x - h, -y + 0.004, z))], V((0, 0, 1)), C['groove3'])
    for tx, tz, wd in THWARTS:                                                          # the thwarts: cracks along them, a knot or two
        hw = in_y(tx, tz, 0.10); fl = lambda dy: (lambda u, v: (V((tx + dy + v, u, tz)), V((0, 0, 1))))
        for _ in range(5): y = rr.uniform(-hw, hw - 0.5); crack(A, fl(rr.uniform(-wd * 0.36, wd * 0.36)), y, y + rr.uniform(0.2, 0.6), rr.uniform(0.0011, 0.0022), C['crack3'], step=0.3)
        for _ in range(3): at = fl(rr.uniform(-wd * 0.3, wd * 0.3)); flake(A, oval(at, rr.uniform(-hw, hw), 0.012, 0.008), V((0, 0, 1)), C['knot3'])
    x0, x1, yi = TABLE; zt = table_z()                                                  # the knife's marks in the gutting board
    for _ in range(16):
        c = V((rr.uniform(x0 + 0.12, x1 - 0.12), rr.uniform(yi + 0.22, hb(3.75) - 0.06), zt)); a = rr.gauss(0.0, 0.35); d = V((math.cos(a), math.sin(a), 0)) * rr.uniform(0.02, 0.055); e = V((-d.y, d.x, 0)).normalized() * 0.0006
        flake(A, [c - d - e, c + d - e * 0.3, c + d + e * 0.3, c - d + e], V((0, 0, 1)), C['cut'])
    x0, x1, hw, top_ = ENG
    for y in (-0.31, -0.06, 0.23, 0.33): x = rr.uniform(x0, x0 + 0.12); crack(A, lambda u, v, y=y: (V((u, y + v, top_)), V((0, 0, 1))), x, x + rr.uniform(0.15, 0.28), 0.002, C['crack3'], step=0.3)

def roves(A):
    """inside: the rivets' roves (klinkplater) along the laps' upper edges and up the frames' faces, green with the years"""
    def rove(p, n, s=0.0062, h=0.0032):
        r, u, _ = F._onb(n); b = [p + r * (a * s) + u * (c * s) + n * 0.0003 for a, c in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; t = p + n * h
        for i in range(4): A.poly([b[i], b[(i + 1) % 4], t], C['copper'], (b[i] + b[(i + 1) % 4]) / 2 + n * 0.002 - p)
    for side in (1, -1):
        for k in range(1, NSTRAKE):
            a, b = XE[k + 1]; a0, b0 = XE[k]; x = max(a0, a) + 0.12
            while x < min(b0, b) - 0.10:
                I = {q[0]: q for q in inside(x)}
                if k - 1 in I and not any(abs(x - fx) < 0.034 for fx in FRAMES):
                    _, lo, hi, n = I[k - 1]; w = math.dist(lo, hi); f = 1 - 0.013 / max(0.03, w); y, z = lo[0] + (hi[0] - lo[0]) * f, lo[1] + (hi[1] - lo[1]) * f
                    if z > Z_FLOOR + 0.02: rove(V((x, side * y, z)), V((0, -side * n[0], -n[1])).normalized())
                x += 0.15

def fittings(A):
    """the small things: the thole pins' grommets, the oars' leathers and lashing, the turns on the bollard, the iron fairlead at the stem, the
    post under the middle thwart, the holes for lifting the floorboards, the cooling water's outlet, the blowlamp and the oil can"""
    fine = Q == 2
    tx, tz, wd = THWARTS[1]                                                              # the post under the middle thwart
    if Q: acyl(A, (tx, 0, Z_FLOOR - 0.01), (tx, 0, tz - 0.036), 0.028, lambda z: C['wood_in'], 10 if fine else 6)
    if not fine: return
    obox(A, (tx, 0, tz - 0.046), (0.07, 0, 0), (0, 0.045, 0), (0, 0, 0.010), C['wood_dk'], skip=('+z',)); acyl(A, (tx, 0, Z_FLOOR), (tx, 0, Z_FLOOR + 0.03), 0.040, lambda z: C['wood_dk'], 10)
    for side in (1, -1):                                                                 # the grommets on the after thole pins
        y, z = wash(5.08, 0.45); y2, z2 = wash(5.24, 0.45); c = V((5.08, side * y, z + 0.055)); d = V((5.24, side * y2, z2 + 0.055)) - c; d.normalize(); e = V((-d.y, d.x, 0)); P = []
        for i in range(15): a = 2 * math.pi * i / 14; P.append(c + d * (0.030 + 0.045 * math.cos(a)) + e * (0.018 * math.sin(a)) + V((0, 0, 0.012 * math.cos(a) - 0.008)))
        F.pipe(A, [tuple(p) for p in P], 0.0065, C['rope'], 6)
        # the iron fairlead on the washboard by the stem: a foot and two horns bent in over the rope
        x = 6.56; y, z = wash(x, 0.42); c = V((x, side * y, z)); t = V((1, side * -0.62, 0.22)).normalized(); obox(A, c + V((0, 0, 0.004)), t * 0.055, V((-t.y, t.x, 0)).normalized() * 0.013, V((0, 0, 0.004)), C['iron'], skip=('-z',))
        for s in (-1, 1): F.pipe(A, [tuple(c + t * (0.040 * s) + V((0, 0, 0.004))), tuple(c + t * (0.043 * s) + V((0, 0, 0.026))), tuple(c + t * (0.034 * s) + V((0, 0, 0.043))), tuple(c + t * (0.016 * s) + V((0, 0, 0.048)))], 0.0075, C['iron'], 7)
    lash = []
    for a, b in OARS:                                                                    # the oars' leathers, and the lashing round both
        a = V(a); b = V(b); d = (b - a).normalized(); L_ = (b - a).length
        acyl(A, a + d * (L_ * 0.235), a + d * (L_ * 0.235 + 0.20), 0.0245, lambda z: C['leather'], 10); atorus(A, tuple(a + d * (L_ * 0.235 + 0.004)), tuple(d), 0.026, 0.006, lambda q: C['leather'], 10, 5); lash.append(a + d * (L_ * 0.62))
    m0, m1 = lash; c = (m0 + m1) / 2; hw = (m0 - m1).length / 2; out = (m0 - m1).normalized(); up = V((0, 1, 0)); dx = V((1, 0, 0))
    for s in (-0.014, 0.0, 0.014):
        P = [c + dx * s + out * ((hw + 0.0) * (1 if math.cos(a) > 0 else -1) + 0.027 * math.cos(a)) + up * (0.027 * math.sin(a)) for a in [2 * math.pi * (i + 0.5) / 12 for i in range(13)]]; F.pipe(A, [tuple(p) for p in P], 0.006, C['rope'], 5)
    bx = 6.52; zb = fdz(bx)                                                              # three turns and a tail on the bollard
    for i in range(3): atorus(A, (bx, 0, zb + 0.050 + 0.0145 * i), (0.05 * (i - 1), 0.03, 1), 0.052, 0.0075, lambda a: C['rope'], 16, 5)
    F.pipe(A, [(bx - 0.03, 0.045, zb + 0.050), (bx - 0.10, 0.10, zb + 0.020), (bx - 0.19, 0.16, zb + 0.009), (bx - 0.30, 0.17, zb + 0.009), (bx - 0.36, 0.11, zb + 0.009)], 0.0075, C['rope'], 6)
    # the engine's cooling water goes out through a bronze outlet over the water to starboard, with the streak it has left
    ox = 2.98; k = 6; at = on_hull(k, 0.36, -1); p, n = at(ox, 0); acyl(A, p - n * 0.004, p + n * 0.007, 0.021, lambda z: C['bronze'], 14); acyl(A, p + n * 0.0072, p + n * 0.0078, 0.012, lambda z: C['dark'], 10)
    w = math.dist(*strake(ox, k)[:2]); ln = min(0.055, 0.5 * w); flake(A, [at(ox - 0.011, -0.022)[0], at(ox + 0.011, -0.022)[0], at(ox + 0.016, -0.022 - ln * 0.6)[0], at(ox + 0.004, -0.022 - ln)[0], at(ox - 0.012, -0.022 - ln * 0.8)[0]], n, C['weep'])
    # the blowlamp that heats the bulb before a start (fartøyvernsentrenes startprosedyre for semidiesel), and the oil can, on the box's lid
    t = ENG[3]; c = V((3.13, -0.33, t)); acyl(A, c, c + V((0, 0, 0.075)), 0.046, lambda z: C['brass'], 16, cap=False); acyl(A, c + V((0, 0, 0.075)), c + V((0, 0, 0.098)), 0.046, lambda z: C['brass'], 16, r1=0.016); atorus(A, tuple(c + V((0, 0, 0.006))), (0, 0, 1), 0.046, 0.004, lambda a: C['brass'], 16, 4)
    acyl(A, c + V((0, 0, 0.098)), c + V((0, 0, 0.135)), 0.008, lambda z: C['brass'], 8); j = c + V((0, 0, 0.140)); u = V((-0.42, 0.72, 0.10)).normalized(); acyl(A, j - u * 0.025, j + u * 0.030, 0.012, lambda z: C['brass'], 10); acyl(A, j + u * 0.030, j + u * 0.105, 0.021, lambda z: C['rust'], 12, cap=False, r1=0.019); acyl(A, j + u * 0.060, j + u * 0.061, 0.018, lambda z: C['soot'], 10)
    acyl(A, j - u * 0.025, j - u * 0.050, 0.013, lambda z: C['wood_dk'], 8); h = c - V((u.x, u.y, 0)).normalized() * 0.075; acyl(A, h + V((0, 0, 0.004)), h + V((0, 0, 0.090)), 0.0125, lambda z: C['wood_dk'], 9); F.pipe(A, [tuple(c + V((0, 0, 0.088))), tuple(h + V((0, 0, 0.096))), tuple(h + V((0, 0, 0.086)))], 0.004, C['brass'], 5)
    c = V((3.12, 0.335, t)); acyl(A, c, c + V((0, 0, 0.012)), 0.050, lambda z: C['tin'], 14, cap=False); acyl(A, c + V((0, 0, 0.012)), c + V((0, 0, 0.085)), 0.050, lambda z: C['tin'], 14, cap=False, r1=0.012); F.pipe(A, [tuple(c + V((0, 0, 0.080))), tuple(c + V((-0.010, -0.006, 0.125))), tuple(c + V((-0.050, -0.030, 0.185))), tuple(c + V((-0.105, -0.062, 0.215)))], 0.0055, C['tin'], 7)
    F.pipe(A, [tuple(c + V((0.040, 0.024, 0.020))), tuple(c + V((0.070, 0.042, 0.055))), tuple(c + V((0.045, 0.027, 0.082))), tuple(c + V((0.012, 0.006, 0.075)))], 0.0045, C['tin'], 6)
    # the deck's own nails: two through each plank of the stern platform's and the foredeck's beams' lines
    for x, W, zf in ((0.64, in_y(0.64, 1.02, 0.03), lambda x: DECKA[2]), (6.10, in_y(6.10, fdz(6.10) - 0.02, 0.03), fdz)):
        y = -W + 0.03
        while y < W: flake(A, [V((x + 0.0045 * math.cos(a), y + 0.0045 * math.sin(a), zf(x))) for a in (0, 1.05, 2.09, 3.14, 4.19, 5.24)], V((0, 0, 1)), C['nail']); y += 0.075


def build(q=True):
    """the boat's solids: q True or 2 the near model, 1 the middle one, False or 0 the far one"""
    global Q
    Q = 2 if q is True else 0 if q is False else q; _PID[0] = 100; A = Wood('inside'); B = Wood('gear')
    sheer(A); floorboards(A); thwarts(A); decks(A)
    if Q: frames(A); deck_gear(B)
    engine(B); underwater(B); gutting_table(B); lantern_geo(B)
    if Q == 2: rivets(B); roves(B); weathering(B)
    if Q: fittings(B)
    if Q == 0: rudder(B)
    out = [hull(), backbone(), A.done(), B.done()]; Q = 2
    return out, [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]


def cap_obj():
    """the lid inside the gunwales (drawn into depth only in the game, so the sea does not show inside the open boat when she rolls)"""
    xs = [x for x in stations(80, False) if XA0 + 0.05 <= x <= XF0 - 0.04]
    yi = lambda x: max(0.004, hb(x) - PLANK - 0.02)
    ring_ = [(x, -yi(x), zs(x) - 0.03) for x in xs] + [(x, yi(x), zs(x) - 0.03) for x in reversed(xs)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in ring_]); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    o = obj_from_bm('CAP', bm, [C['post']]); o.hide_render = True
    return o


def to_game(p): return (-p[1], p[2] - WL, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

NET_X, NET_S, STAMP_X, STAMP_R = 1.80, 0.58, 1.86, 0.235
SETTER_X = 0.74
def setter_place():
    """the line setter over the starboard quarter: the middle of the list's top at its outer edge, turned square to the side there, its bed on the coaming; no magazine (0)"""
    x = SETTER_X; a = math.atan2(1.0, (hb(x + 0.1) - hb(x - 0.1)) / 0.2); return [round(hb(x) + 0.012, 3), round(gun(x) - 0.030 - WL, 3), round(XM - x, 3), round(a, 3), 0]

def kit_places(G):
    """the places where the game sets the deck kit (tools/deck; nothing that can be bought is modelled in, only its place, 19.10.2026):
    the ring buoy standing on the floor against the stern platform's edge, facing forward behind the skipper's thwart, under the tiller
    (and a spare place against the starboard coaming abreast of the engine). (Jonas 31.10.2026: no life raft and no lifebuoy in the model;
    the places stay for kit the player buys.) The fish tub (Jonas 04.11.2026, docs/planer/fiskekar-dekk.md: no hold, the catch in a white
    500 kg tub on deck): one 460 l tub athwartships on the floorboards between the middle and the forward thwart; no second, there is no
    room for one ([x, y, z, ry, litres, the place it stands on]). The ice box under the gutting board ([x, y, z, ry, scale]). The net tub,
    the line tubs and the freight on the floorboards aft, between the skipper's thwart and the engine box, where the gear goes out over
    the starboard quarter (OB1 09.11.2026, om-bord.md 4.1): the line tubs two abreast and the rest stacked on them (n, 28.12.2026: four on
    the floor stood in the flywheel), the net tub athwartships at NET_S of the 460 l tub's size (s; at 0.8 it stood in the gear lever and the
    two men's shins). setter: the pot and jig setter on the starboard washboard aft"""
    r = lambda a: round(a, 3)
    return {'buoys': [G(0.775, 0.0, Z_FLOOR + 0.61) + [r(math.pi)], G(2.6, -(coam_y(2.6) - 0.07), gun(2.6) + 0.05) + [r(-math.pi / 2)]],
            'tubs': [G(4.90, 0.0, Z_FLOOR) + [r(math.pi / 2), 460, -1]],
            'iskasse': G(3.75, 0.72, Z_FLOOR) + [0.0, 0.45],
            'setter': setter_place(),
            'garn': {'at': G(NET_X, 0.0, Z_FLOOR), 'ry': r(math.pi / 2), 's': NET_S},
            'stamps': {'at': G(STAMP_X, 0.26, Z_FLOOR), 'ry': 0.0, 'n': 2},
            'cargo': [G(1.78, 0.0, Z_FLOOR) + [r(math.pi / 2)]]}

# the boat's own anchor (tools/deck/anker.py, drawn and let go by the game, view3d.js drawAnchor; Jonas 21.10.2026): a grapnel of 5 kg,
# the rode over the stem head, stowed on the floor under the forward thwart
def bower(G):
    return {'kind': 'dregg', 'kg': 5, 'fair': G(6.95, 0, STEM_TOP + 0.01), 'side': 0,
            'stow': {'eye': G(5.38, 0.14, Z_FLOOR + 0.06), 'crown': G(5.86, 0.14, Z_FLOOR + 0.06)}}


# the lettering stands on whole planks, never over a lap (the lap's edge cut the letters, 28.12.2026): the registration mark on the bows
# on the sheer strake (15 cm letters), the boat's name on the same strake aft, on her quarters (10 cm; vessel3d.js namePlaces), the call sign on the strake below the mark.
# (station aft, station forward, strake, the strip's height; the letters take three quarters of it)
STRIPS = {'marks': (5.02, 5.83, 7, 0.2025), 'names': (1.25, 1.97, 7, 0.135), 'calls': (4.16, 4.80, 7, 0.160)}         # the call sign on the black field abaft the mark (it stood on the pale one under it, where neither light nor dark letters read, 28.12.2026)
def clear_of(x, k):
    """the free breadth of strake k at station x: from its lower edge to the fender list or the next plank's lap"""
    A_, B_, u, n = strake(x, k); w = math.dist(A_, B_); return 0.004, w - (LISTC + 0.025 if k == 7 else 0.004)
def strips(key, G, off=0.012):
    xa, xb, k, h = STRIPS[key]; out = []
    for sg in (-1, 1):                          # starboard first, its rows from the stern forward; port from the bow aft (vessel3d.js sideStrip)
        xs = [xa + (xb - xa) * i / 24 for i in range(25)]; xs = xs if sg < 0 else xs[::-1]; rows = ([], [])
        for x in xs:
            A_, B_, u, n = strake(x, k); s0, s1 = clear_of(x, k); c = min((s0 + s1) / 2, s1 - h / 2) if k == 7 else (s0 + s1) / 2      # (the whole strip under the list)
            for r, s in ((rows[0], c - h / 2), (rows[1], c + h / 2)): r.append(G(x, sg * (A_[0] + u[0] * s + n[0] * off), A_[1] + u[1] * s + n[1] * off))
        out.append(list(rows))
    return out

def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]
    gw = lambda x: round(gun(x) - WL, 3)
    gwx = lambda x, up: [round(coam_y(x) + 0.035, 3), round(gun(x) - WL + up, 3), round(-(x - XM), 3)]   # on the starboard rail (game x to starboard)
    sk = {'sole': round(Z_FLOOR - WL, 3), 'tiller': {'post': G(*TILLER[0]), 'grip': G(*TILLER[1]), 'rake': round(RAKE, 4)}, 'inboard': True, 'prop': G(*PROP), 'sit': True,
          'tub': G(3.92, -0.40, Z_FLOOR), 'fisher': G(3.5, -0.45, Z_FLOOR), 'reel': gwx(3.6, 0.2), 'haul': G(3.95, -0.80, Z_FLOOR + 1.125),
          # (U4: the line hauler on its post, tools/gear/haler.py, its foot on the floor inside the starboard side, the sheave at a man's
          # chest over the rail; its tray ends over the work place, where the hand coils the line)
          'haulFoot': G(3.95, -0.80, Z_FLOOR),
          # (the nets come in by hand over the rail here, valg 21 B: no net hauler under 7.5 m)
          'rail': gwx(3.95, 0.04),
          'mach': [gwx(x, 0.12) for x in (3.1, 3.6, 4.45)], 'stack': G(1.85, 0.0, Z_FLOOR), 'charm': G(2.75, 0.29, ENG[3] + 0.06),
          'skipper': G(1.12, SKIP_Y, SEAT - 0.46), 'seat': G(4.25, 0.45, 1.04 - 0.46), 'filler': G(2.45, 0.27, ENG[3] + 0.04), 'names': strips('names', G),
          # the work aboard (OB1 09.11.2026, om-bord.md 4.1; Jonas: «at utstyr står plassert på rasjonelle og logiske plasser»): the small
          # hauler just forward of the fisher on its post, the reels either side of him; the gear set over the starboard quarter (set) from
          # the tubs aft, the hand sitting on the skipper's thwart beside him to feed it out (setter, with the turn of his body); hauling,
          # the hand stands at the port side of the work place (coil) with the tub he coils the line into at his feet (coilTub), clear of the
          # fisher and the bleeding tub; the skipper at the lines stands inboard of the cleat being made fast or let go (moor)
          'set': gwx(1.6, 0.02), 'setter': G(1.12, -0.36, SEAT - 0.46) + [round(math.pi / 3, 3)],
          'coil': G(3.36, 0.42, Z_FLOOR), 'coilTub': G(3.52, 0.02, Z_FLOOR),
          'moor': {'mid': G(3.4, -0.3, Z_FLOOR), 'bow': G(5.56, -0.3, THWARTS[2][1]), 'stern': G(1.12, -0.3, SEAT)}}
    return {'bower': bower(G), 'eye': G(1.12, SKIP_Y, SEAT + 0.82), 'skipperAt': G(1.12, SKIP_Y, Z_FLOOR), 'hp': -0.22, 'fov': 62,
            'crewSpots': [G(4.25, 0.45, 1.04) + [0.0]], 'hauler': sk['haul'], 'filler': sk['filler'], 'pole': G(*POLE_TOP),
            'exhaust': G(*EXH), 'engine': G(CYL[0], CYL[1], ENG[3] + 0.2), 'skiff': sk,
            'lights': lantern_anchors(G),
            'deck': {'y': round(Z_FLOOR - WL, 3), 'z': round(-(1.2 - XM), 3)}, 'gw': gw(3.4), 'stern': round(XM + 0.1, 3), 'bow': round(-(L - XM), 3), 'side': 1.0,
            'beam': BEAM, 'pl': 2.6, 'rl': 1.2, 'open': True, 'hand': True, 'inboard': True,
            # (mate: the second at the deck work, aft of the bleeding tub facing it, clear of the one at the table: they stood in each other, F19)
            'work': {'table': G(3.75, 0.62, Z_FLOOR), 'tub': G(3.92, -0.40, Z_FLOOR), 's': 0.6, 'ry': 1.571, 'own': True, 'top': round(table_z() - WL, 3),
                     'mate': G(3.36, -0.47, Z_FLOOR)},
            'marks': strips('marks', G), 'names': strips('names', G), 'calls': strips('calls', G), 'kit': kit_places(G)}


# ---------- checks against the tables (B1) ----------
def tiller_at(t, a):
    """a point t of the way out along the tiller with the rudder turned a (rad) about its raked axis"""
    p0, p1 = TILLER; v = [(p1[i] - p0[i]) * t for i in range(3)]; ax = (-math.sin(RAKE), 0.0, math.cos(RAKE)); d = sum(v[i] * ax[i] for i in range(3)); par = [ax[i] * d for i in range(3)]; per = [v[i] - par[i] for i in range(3)]
    cr = (ax[1] * per[2] - ax[2] * per[1], ax[2] * per[0] - ax[0] * per[2], ax[0] * per[1] - ax[1] * per[0]); c, s = math.cos(a), math.sin(a); return [p0[i] + par[i] + per[i] * c + cr[i] * s for i in range(3)]
def check():
    """the model against its tables and the game's data: the length over all, the beam, the depth, the displacement up to the waterline
    (the planking's outside and the backbone), the propeller's clearance in its opening, the tiller's swing, the lanterns' heights"""
    out = []; xs = stations(400, False); A_ = []
    for x in xs:
        P = [land(x, k) for k in range(9)]; a = 0.0
        for (y0, z0), (y1, z1) in zip(P, P[1:]):
            if z0 >= WL: break
            if z1 > WL: t = (WL - z0) / (z1 - z0); y1 = y0 + (y1 - y0) * t; z1 = WL
            a += (y0 + y1) / 2 * max(0.0, z1 - z0)
        A_.append(2 * (a + SID * max(0.0, min(zr(x), WL) - max(0.0, zk(x)))) if XA0 < x < XF0 else 0.0)
    vol = sum((A_[i] + A_[i + 1]) / 2 * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1))
    out.append(('deplasement %.2f t (1,025 t/m3) mot %.1f t i VESSELS' % (vol * 1.025, DISP), abs(vol * 1.025 - DISP) / DISP < 0.03))
    lo_ = max(p[0] for p in STEM); out.append(('lengde over stevnene %.3f m (stevn %.3f, akterstevnens hode 0) mot %.2f' % (lo_, lo_, L), abs(lo_ - L) < 0.03))
    mb = max(hb(x) for x in xs) + 0.0215; out.append(('største bredde utenpå skvettlista %.3f m mot %.2f' % (2 * mb, BEAM), abs(2 * mb - BEAM) < 0.015))
    out.append(('avviket fra tegningens bord etter glattingen %.1f mm' % (FAIR_DEV * 1000), FAIR_DEV < 0.015))
    out.append(('dybde midtskips (sponning til ripe) %.2f m, fribord til ripa %.2f m, til karmen %.2f m' % (zs(3.4) - zr(3.4), zs(3.4) - WL, gun(3.4) - WL), 0.9 <= zs(3.4) - zr(3.4) <= 1.1))
    worst = 9
    for x in xs[2:-2]:
        P = [land(x, k) for k in range(9)]; worst = min(worst, min(b[1] - a[1] for a, b in zip(P, P[1:]) if b[1] - a[1] != 0.0) if any(b[1] != a[1] for a, b in zip(P, P[1:])) else 9)
    out.append(('bordene ligger i rekkefølge hele veien (minste stigning %.1f mm)' % (worst * 1000), worst > -1e-6))
    hx, _, hz = PROP; top = 0.490; out.append(('propellen: klaring over bladene %.3f m, til hælen %.3f m, til roret %.3f m, til stevnen %.3f m' % (top - hz - PROP_R, hz - PROP_R - 0.012, hx - 0.03 - RUD_F(hz), 0.722 - hx - 0.03), top - hz - PROP_R > 0.02 and hz - PROP_R > 0.03 and hx - 0.03 - RUD_F(hz) > 0.05))
    out.append(('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (white_z() - lamp_z()), white_z() - lamp_z() >= 1.0))
    out.append(('sidelanternene %.2f over ripa, den hvite %.2f: høyst 3/4 (vedlegg I 2(g))' % (lamp_z() - zs(LAMP_X), white_z() - zs(LAMP_W[0])), (lamp_z() - zs(LAMP_X)) <= 0.75 * (white_z() - zs(LAMP_W[0]))))
    out.append(('flaggstanga %.2f m over den hvite (spillet tar en lykt over stanga for en mast og setter vimpel)' % (POLE_TOP[2] - white_z()), POLE_TOP[2] > white_z()))
    # the tiller through its swing: over the coaming, clear of the white light's staff
    mc = ms = 9.0
    for i in range(0, 42):
        for j in range(1, 23):
            x, y, z = tiller_at(j / 21, math.radians(i)); y = abs(y); ms = min(ms, math.hypot(x - LAMP_W[0], y - LAMP_W[1]))
            if 0.2 < x < 6 and abs(y - coam_y(x)) < 0.04: mc = min(mc, z - 0.022 - gun(x))
            if 0.12 < x < 6 and coam_y(x) < y < hb(x): mc = min(mc, z - 0.022 - wash(x, 0.0)[1])
    out.append(('rorkulten i 41 grader: %.3f m over karmen, %.2f m fra den hvite staken, grepet %.2f m over tofta i midten og %.2f m i borde' % (mc, ms, TILLER[1][2] - SEAT, tiller_at(1, math.radians(41))[2] - SEAT), mc > 0.01 and ms > 0.12))
    # what stands inside stays inside: the oars, the anchor, the ice box, the hauler's foot, the floor
    for nm, x, y, z in (('åra akter', OARS[0][0][0], OARS[0][0][1] + 0.017, OARS[0][0][2]), ('åra fram', OARS[0][1][0], OARS[0][1][1] + 0.069, OARS[0][1][2]), ('anker fram', 5.86, 0.14 + 0.10, Z_FLOOR + 0.06), ('isboksen', 3.95, 0.72 + 0.17, Z_FLOOR + 0.04), ('haleren', 3.95, 0.80 + 0.06, Z_FLOOR + 0.02), ('skipperen', 1.12, SKIP_Y + 0.19, SEAT + 0.05), ('staken', LAMP_W[0], LAMP_W[1] + 0.015, zs(LAMP_W[0]) - 0.24)):
        d = in_y(x, z) - y; out.append(('%s: %.3f m klar av bordene' % (nm, d), d > 0.0))
    # the gear on the floor aft: clear of the flywheel with its pin, the levers, the pump, the sides and the men's shins on the thwart
    nx, ny = NET_S * 0.5, NET_S * 0.6; wheel = ENG[0] - 0.08 - 0.033 - 0.055; shin = 1.12 + 0.46
    for nm, x0, x1, hy, zt in (('garnkaret', NET_X - nx, NET_X + nx, ny, 0.44), ('linestampene', STAMP_X - STAMP_R, STAMP_X + STAMP_R, 0.26 + STAMP_R, 0.76)):
        side_ = min(in_y(x, Z_FLOOR + 0.02) for x in (x0, x1)) - hy; pump_ = min(-(PUMP[0][1] + (PUMP[1][1] - PUMP[0][1]) * t) - 0.04 for t in (0.0, 0.5)) - hy
        out.append(('%s: %.3f m til svinghjulet, %.3f til spakene, %.3f til sida, %.3f til pumpa, %.3f til leggene på tofta' % (nm, wheel - x1, ENG[0] - 0.17 - x1, side_, pump_, x0 - shin), min(wheel - x1, ENG[0] - 0.17 - x1, side_, pump_) > 0.0 and x0 - shin > -0.08))
    # the wrasse pots on the floor (0.82 x 0.42 m, the game's potSpots): one on each side of the engine box, to starboard inside the coaming
    # and to port inside the oars, and one aft of the flywheel to starboard, clear of the skipper's knees (he sits turned to the tiller)
    gap = min(coam_y(2.3 + 0.1 * i) - 0.012 for i in range(9)) - ENG[2] - 0.02
    port = min(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) - 0.022 for a, b in OARS for x in (2.28, 2.6, 3.2)) - ENG[2] - 0.02
    out.append(('leppefiskteinene: %.3f m mellom motorkassa og karmen om styrbord, %.3f m mellom kassa og årene om babord' % (gap, port), gap >= 0.425 and port >= 0.425))
    out.append(('skipperens hofte %.3f m fra karmen' % (coam_y(1.12) - 0.012 - SKIP_Y - 0.18), coam_y(1.12) - 0.012 - SKIP_Y - 0.18 > 0.0))
    for key, (xa, xb, k, h) in STRIPS.items():
        room = min(clear_of(xa + (xb - xa) * i / 20, k)[1] - clear_of(xa + (xb - xa) * i / 20, k)[0] for i in range(21)); out.append(('%s: bokstavene %.0f mm, det frie bordet %.0f mm' % (key, h * 740, room * 1000), room >= h * 0.74 and (k < 7 or min(clear_of(xa + (xb - xa) * i / 20, k)[1] for i in range(21)) - h * 0.87 > -0.002)))
    for s, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + s)
    return all(o for _, o in out)


SHOTS = [('side', (3.4, -11.0, 1.2), (3.4, 0.0, 0.9), 30), ('q3', (9.5, -6.5, 2.8), (3.4, 0.0, 0.8), 30), ('stern', (-4.5, -4.5, 2.6), (2.6, 0.0, 0.9), 30),
         ('above', (3.0, -3.5, 6.5), (3.3, 0.0, 0.7), 34), ('engine', (1.2, -1.7, 2.1), (2.9, 0.0, 1.0), 32)]
# qa/shots.py's own views
EYE = (1.12, SKIP_Y, SEAT + 0.82)
K5 = ((0.2, 0.5, 2.5), (3.6, -0.1, 0.8))
CLOSE = [('c_bow', (8.6, -2.3, 1.75), (6.1, -0.25, 1.15), 50, True, False), ('c_stern', (-1.6, -2.4, 1.9), (0.7, -0.1, 1.0), 45, True, False), ('c_prop', (-0.7, -2.0, 0.35), (0.45, 0, 0.35), 45, False, False),
         ('c_side', (3.4, -2.6, 1.25), (3.2, -1.0, 0.85), 40, True, False), ('c_in', (3.7, -0.7, 2.0), (1.2, 0.5, 0.9), 24, True, False), ('c_fwd', (2.6, 0.7, 2.1), (6.0, -0.1, 1.0), 26, True, False),
         ('c_table', (2.5, -0.9, 2.0), (3.9, 0.7, 1.0), 30, True, False), ('c_plan', (3.4, 0.001, 9.0), (3.4, 0.0, 0.7), 40, True, False), ('c_rud', (-1.7, 1.5, 1.5), (0.1, 0, 0.95), 45, True, False)]
CLOSE += [('d_hood', (7.6, -1.1, 0.95), (6.72, 0, 0.95), 60, False, False), ('d_hooda', (-0.3, -1.3, 0.9), (0.35, 0, 0.9), 60, False, False)]
def render_only(): return [propeller(), tiller_part()]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    if not check(): print('FEIL i check(), se over')
    reset(); colours()
    solids, glass = build(True)
    join(solids, 'BOAT0'); join(glass, 'GLASS0')
    pr = propeller(); tl = tiller_part()
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'snekke', WL, SHOTS)
    rel = lambda c: (lambda p: tuple(a - b for a, b in zip(to_game(p), to_game(c))))
    more = [{'name': 'cap', 'obj': cap_obj}, {'name': 'prop', 'obj': pr, 'xf_p': rel(PROP), 'xf_n': to_game_n, 'ao': False, 'show': True},
            {'name': 'tiller', 'obj': tl, 'xf_p': rel(TILLER[0]), 'xf_n': to_game_n, 'ao': True, 'show': True}]
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'snekke23', 'name': 'Trebåt 23 fot med semidiesel (7,0 m)', 'len': L, 'beam': BEAM, 'draft': WL,
          'anchors': anchors()}
    # the middle version is built, not collapsed: the laps would tear in a Decimate. With the tiller, the rudder and the propeller drawn on
    # top of it the game must stay within 120 000 points (vessel3d)
    export_boat(build, to_game, to_game_n, OUT, 'snekke23.glb', os.path.join(ROOT, 'src', 'data', 'boat-snekke23.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-snekke23-side.b64'), 3.4, 0.9, 8.2), dry='dry' in sys.argv, more=more, mid=lambda: middle(), samples=128, shade_fix=even_shade)

def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


if __name__ == '__main__':
    main()
