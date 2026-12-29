"""The older 21 m coastal vessel (kyst21): a Norwegian steel cutter with nets and line, the way the boats of the type look: one long, even sweep of the sheer
from a low waist up to a high, nearly plumb bow in the hull's own colour, a long counter stern lifting from the rudder to a thin edge, round from above, an
open foredeck behind a high bulwark with a rounded companion, a stout mast on two legs raked forward, the hauling station under its gallows, the white
deckhouse aft with side decks, and on it the wheelhouse of varnished teak with its round front standing out over the deck on brackets, the white cabin
behind it, the ochre funnel and the after mast (steg 308, 29.12.2026; the second model from the ground up).

Built after photographs of a boat of the type, afloat, on the slip and in her wheelhouse, and of two younger steel boats
(docs/skipsmodeller/kyst21-grunnlag.md kap. 13 has the sources and the list of what the model before it lacked; no photograph is in the repository). The
game's boat (VESSELS.kyst21): 21.0 x 7.2 m, 3.4 m draught, 190 t empty, 900 hp, steel, built 1978. Every place the game works at is the model's before
(OB13): the hauling station to starboard, the bleeding tub and her own gutting table aft of it, the hatch, the line tubs and the pots, the net pen on the
after deck, the setter's roller in the stern, the eight jigging places, the rafts, the crane.

The hull is ONE surface: both sides round the counter with the bar keel, up to the bulwark's cap, its inside and the decks share their points (Mesh). The
plates lie lapped in strakes with rivets along the laps, and are drawn in a little between the frames. Openings are real holes: the freeing ports, the
fairleads, the hawse pipes, the outlets, the house's portholes. The parts come from hullkit.py, fittings.py, skitt.py and sjarkkit.py.

Paint: 1 the hull, the bulwark's cap and the funnel's top band, 2 the line under the cap, the star and the dashes at the bow, the band over the wheelhouse's
panes, 3 the white: the houses, the bulwark's inside, the masts, 4 the decks. The teak, the ochre funnel and the red bottom are their own.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferafts, no radar, no
ring buoys, no crane, no setter. The gutting table is her own (work.own), so are the gallows, the derrick, the windlass and the rollers.

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/kyst21.py            -> src/data/boat-kyst21.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/kyst21.py fast       -> the same without the renders
    python3.11 tools/boats/kyst21.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/kyst21.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the stern's tip (the model before counted from the rudder stock, 1.60 m forward of it), y to port, z up from the keel's underside aft
(the base line); the empty boat's waterline, the game's sea, is z = 3.40."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from bpyutil import *
import bpyutil
import fittings as F
from hullkit import *
from skitt import Skitt
from sjarkkit import *
import hullkit

hullkit.ROUND = True; hullkit.FEW = [(0.0126, 5), (0.0145, 6), (0.021, 7), (0.034, 8), (0.050, 10), (0.080, 12), (0.14, 16), (9.0, 24)]      # the sides of what is round, after its radius
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
Q = 2                        # the detail: 2 near (lod0), 1 the middle one (lodm), 0 far (lod1)
L = 21.0; BEAM = 7.20; DRAFT = 3.40; DISP = 190.0             # VESSELS.kyst21
WL = WLE = 3.40              # the empty boat's waterline: the game's water plane (y = 0)
XA = 0.0; XF = 21.0; XM = (XA + XF) / 2; HB = BEAM / 2
X_KA = 3.15                  # the keel's after edge, the forward side of the propeller's aperture
XRS = 1.95                   # the rudder stock's x where it goes up into the counter
SLB = 0.006                  # the paint lines rise 6 mm a metre forward of midships
Z_AF = WL + 0.17; Z_BT = WL + 0.27                            # the red bottom, the dark grey edge over it

# ---------- the lines (metres; heights over the base): the hull up to the bulwark's cap ----------
def zs_(x): return 5.300 + (1.950 * ((x - 9.6) / 11.4) ** 1.90 if x > 9.6 else 0.420 * ((9.6 - x) / 9.6) ** 2.0)      # one even sweep, lowest at the house's front
SHEER = [(x, zs_(x)) for x in [0.0, 0.8, 1.6, 2.6, 3.6, 5.1, 6.6, 8.1, 9.0, 9.6, 10.2, 11.1, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 19.8, 20.4, 21.0]]
BS = [(XA, 2.980), (1.0, 3.060), (2.4, 3.230), (4.2, 3.420), (6.5, 3.530), (9.5, 3.560), (13.0, 3.540), (14.8, 3.450), (16.3, 3.230), (17.6, 2.830), (18.6, 2.330), (19.4, 1.730), (20.0, 1.150), (20.45, 0.640), (20.75, 0.290), (20.92, 0.110), (XF, 0.0)]
BW = [(XA, 0.0), (2.24, 0.0), (2.2865, 0.017), (2.3422, 0.106), (2.4909, 0.375), (2.72, 0.756), (3.15, 1.332), (3.80, 1.885), (4.80, 2.520), (6.20, 3.000), (8.00, 3.290), (10.0, 3.395), (12.2, 3.390), (14.0, 3.250), (15.4, 2.920), (16.7, 2.360), (17.9, 1.630), (18.9, 0.940), (19.6, 0.480), (20.1, 0.190), (20.36, 0.060), (XF, -0.40)]
KEEL = [(X_KA, 0.020), (6.0, 0.090), (9.0, 0.185), (12.0, 0.340), (14.5, 0.540), (16.5, 0.790), (17.9, 1.080), (18.9, 1.440), (19.6, 1.900), (20.05, 2.440), (20.30, 3.030), (20.46, 3.700), (20.62, 4.600), (20.78, 5.600), (20.93, 6.560), (XF, 7.030)]
ZROOT = [(XA, 5.500), (0.05, 5.360), (0.16, 5.105), (0.36, 4.800), (0.68, 4.470), (1.10, 4.150), (1.60, 3.830), (2.10, 3.520), (2.70, 3.110), (3.40, 2.560), (4.40, 1.790), (5.60, 1.140), (7.20, 0.740), (9.00, 0.570), (11.5, 0.520), (14.0, 0.640), (16.0, 0.870), (17.2, 1.050), (18.1, 1.220), (18.9, 1.480), (19.4, 1.760), (XF, 4.20)]
WKB = [(X_KA, 0.0), (X_KA + 0.20, 0.105), (4.5, 0.120), (12.0, 0.120), (16.0, 0.095), (18.0, 0.065), (19.6, 0.045), (XF, 0.036)]          # the bar keel's (the bar stem's) half siding
FLT = [(XA, -0.86), (1.4, -0.86), (2.8, -0.80), (4.2, -0.64), (6.0, -0.40), (8.5, -0.20), (12.0, -0.08), (14.5, 0.04), (16.5, 0.18), (18.5, 0.27), (XF, 0.24)]     # how the topsides bend: under 0 round out (the counter), over 0 hollow (the bow's flare)
GB1 = [(XA, 0.40), (4.0, 0.48), (7.0, 0.68), (10.0, 0.73), (13.0, 0.71), (16.0, 0.54), (XF, 0.34)]                                        # the bilge's fullness
GB0 = [(XA, 0.42), (4.0, 0.52), (6.0, 0.72), (10.0, 0.84), (14.0, 0.76), (16.0, 0.60), (18.0, 0.42), (XF, 0.34)]
GB2 = [(XA, 0.08), (14.0, 0.08), (16.0, 0.13), (17.5, 0.24), (19.0, 0.36), (XF, 0.40)]                                               # how fast it rises from the keel: a deep V in the forefoot
XR = 3.60                    # the stern, round from above: from full breadth here to the centre line at the tip
class Cutter(Lines):
    def body(s, x):
        """as Lines.body, with the topsides' bend and the bilge's fullness from tables: the counter's sections are round bowls, the bow's hollow"""
        k = round(x, 5)
        if k in s.cv: return s.cv[k]
        z0, sh, Bs, Bw = s.zr(x), s.zs(x), s.hbs(x), s.hbw(x); g = 1.7 - 0.7 * ss(s.xf - 3.4, s.xf - 1.2, x)
        w0 = s.wk(x) * (g if x >= s.xk + 0.16 else 1 + (g - 1) * max(0.0, x - s.xk) / 0.16)
        fl = interp(FLT, x); side = lambda y0, z_, m: [(y0 + (Bs - y0) * (t - fl * t * (1 - t)), z_ + (sh - z_) * t) for t in [(j / m) ** (1.0 if fl > -0.3 else 1.5) for j in range(m + 1)]]
        Bw = max(Bw, w0 + 0.001)
        if z0 >= s.wl - 0.002: c = side(w0, z0, 34)
        else:
            D = s.wl - z0; b = Bw - w0; u = ((Bs - Bw) * (1 - fl), sh - s.wl); n = math.hypot(*u); u = (u[0] / n, u[1] / n); h = interp(GB1, x) * D / max(u[1], 0.34)
            R = [(w0, z0), (w0 + b * interp(GB0, x), z0 + D * interp(GB2, x)), (Bw - min(u[0] * h, b * 0.8), s.wl - u[1] * h), (Bw, s.wl)]
            c = [tuple((1 - t) ** 3 * R[0][i] + 3 * (1 - t) ** 2 * t * R[1][i] + 3 * (1 - t) * t * t * R[2][i] + t ** 3 * R[3][i] for i in (0, 1)) for t in [j / 30 for j in range(31)]]
            c += side(Bw, s.wl, 22)[1:]
        mono = [c[0]]
        for p in c[1:]:
            if p[1] > mono[-1][1] + 1e-5: mono.append((max(w0, p[0]), p[1]))
        s.cv[k] = mono; return mono
H = Cutter(SHEER, BS, BW, KEEL, ZROOT, WKB, WL, XR, 2.25, 0.0, (0.5, 0.5, 0.08), fillet=0.16)
H.zs = zs_                   # (the sweep itself, not a curve through its points)
_y0 = H.y_at
def y_at(x, z):
    """the outside's half-breadth at x and z, the bar stem rounded in plan"""
    y = _y0(x, z)
    if x < 17.6: return y
    d = H.stem_x(z) - x
    if d <= 0: return 0.0 if x > 18.4 else y
    k = wk(x) * 0.85; r = 0.050; r2 = y * y - (k * max(0.0, 1 - d / 0.09)) ** 2 + 2 * r * d * max(0.0, 1 - d / 0.34) ** 2
    return lerp(y, math.sqrt(max(0.0, r2)), ss(17.8, 18.8, x))
H.y_at = y_at
zs, hbs, hbw, kb, wk, zr, x_of, stem_x, nrm, skin, stern_x = H.zs, H.hbs, H.hbw, H.kb, H.wk, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x

# ---------- the deck, one from the stern to the bow behind the bulwark ----------
BH = [(XA, 1.02), (1.6, 0.95), (15.0, 0.95), (17.0, 1.00), (19.0, 1.12), (20.2, 1.22), (XF, 1.26)]        # the bulwark's height
def z_dk(x): return zs(x) - interp(BH, x)                       # the deck at the side
def cap(x, sg=1): return zs(x)                                  # the top of the bulwark
LINE = (0.045, 0.150)                                           # the white line under the cap: from, to
ZB = [(XA, 5.500), (0.8, 4.70), (2.0, 3.95), (3.0, 3.66), (4.5, 3.56), (16.0, 3.58), (18.5, 3.72), (XF, 3.95)]     # up to here the rows follow the body's own length, over it they run between this line and the white line
LAPS = [0.36, 0.70]                                             # the laps of the plates over the water, between ZB and the white line
LAPB = [5, 9]                                                   # and under it: at these rows of the body's NB
LAP = 0.010                                                     # how far an outer strake stands out
def arc_pts(x, z1, n):
    """n + 1 points along the body from its root up to height z1, closer together where it bends: the bilge is drawn round"""
    c = H.body(x); P = [c[0]]; wt = 0.9 * ss(18.0, 15.0, x)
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
def z_line(x): return zs(x) - LINE[1]                           # the white line's lower edge
def lap_z(x, k):
    """the height of the lap k over the water at x"""
    a = max(interp(ZB, x), zr(x)); return lerp(a, z_line(x), LAPS[k])
NB, NU = 13, (3, 3, 3)                                          # rows: up the body to ZB; between it and the first lap, the second, the white line
FR = 0.52                                                       # the frames' spacing
def dent(x, z):
    """the plating drawn in a little between the frames, and the knocks of forty-eight years"""
    f = 0.5 - 0.5 * math.cos(2 * math.pi * x / FR); v = ss(WL - 0.6, WL + 0.3, z) * ss(0.02, 0.35, zs(x) - LINE[1] - z) * ss(1.2, 3.0, x) * ss(20.0, 18.6, x)
    return -(0.0036 * f + 0.0070 * ss(0.10, 0.62, n3(x * 0.9, z * 1.7, 2.2))) * v
KH = (0.006, 0.026, 0.055)                                      # the nose's rows over the stem's fore edge
EDGE = [(0.040, 0.0), (0.040, 0.034), (0.030, 0.044), (0.010, 0.044), (0.0, 0.034)]        # the cap: a flat bar bent over the bulwark's top, standing out a little (under the cap, out)
def section(x, fine=None):
    """the hull's outside at x from the keel's underside at the centre line up to the cap: [(y, z, kind of the strip over it, how far out)], the same count at every
    station. k the keel and the stem's nose, b the body, w the white line, c the cap"""
    hi = Q == 2 if fine is None else fine; s = zs(x); z0 = zr(x); w0 = H.body(x)[0][0]; e = ss(18.0, 19.2, x); out = []
    if x >= X_KA - 1e-9: zk = kb(x); wd = min(wk(x), w0) if w0 > 0 else wk(x)
    else: zk = z0; wd = 0.0
    nk = 3 if hi else 1; out.append((0.0, zk, 'k', 0.0)); KZ = KH if hi else (0.05,); top = max(1e-4, s - zk - 0.03 if s - zk > 0.04 else (s - zk) * 0.16)
    kz = lambda k: zk + min(KZ[k], top * 0.999)
    for k in range(nk): t = k / nk; z = lerp(lerp(zk, z0, t), kz(k), e); out.append((lerp(lerp(wd, w0, t), y_at(x, z), e), z, 'k', 0.0))
    zl = lerp(z0, kz(nk - 1), e); nb = NB if hi else 7 if Q else 3; zn = max(min(interp(ZB, x), s - 0.30), z0 + 0.02 if e < 1 else zl)
    fit = lambda z, kd, o: (y_at(x, z), z, kd, o) if z > zl or e <= 0 else (y_at(x, zl), zl, kd, 0.0)
    f0 = ss(0.35, 1.6, x) * (1 - ss(19.6, 20.5, x))             # (the laps run out into the stern's edge and the stem's bar)
    A = arc_pts(x, zn, nb); o_ = 0.0
    for k in range(nb):
        z = lerp(A[k][1], lerp(zl, max(zl, zn), k / nb), e); y = max(A[k][0], w0 if k == 0 else 0.0) if e <= 0 else y_at(x, z)
        if hi and k in LAPB: out.append((y, z - 0.0015, 'b', o_)); o_ = LAP * f0 - o_ if o_ < 1e-9 else 0.0; z += 0.0015
        out.append((y, z, 'b', o_ + (dent(x, z) if hi else 0.0)))
    zt = max(zn + 0.02, z_line(x)); B = [0.0] + LAPS + [1.0]
    if hi:
        for i, n in enumerate(NU):
            for k in range(n): z = lerp(zn, zt, lerp(B[i], B[i + 1], k / n)); out.append(fit(z + (0.0015 if k == 0 and i else 0.0), 'b', o_ + dent(x, z)))
            if i < 2: z = lerp(zn, zt, B[i + 1]); out.append(fit(z - 0.0015, 'b', o_)); o_ = LAP * f0 if o_ < 1e-9 else 0.0
    else:
        for k in range(3 if Q else 1): z = lerp(zn, zt, k / (3 if Q else 1)); out.append(fit(z, 'b', 0.0))
    out.append(fit(zt, 'w', o_)); out.append(fit(s - LINE[0], 'b', o_))
    if hi: out += [(y_at(x, s - u), s - u, 'c', o) for u, o in EDGE]
    else: out.append((y_at(x, s), s, 'c', 0.0))
    return out


# ---------- colours: a deep green steel hull over an oxide red bottom, white houses and bulwarks, green decks worn to the primer, varnished teak, the ochre
# funnel (zones: 1 the hull, 2 the line, the star, the band, 3 the white, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.330, 0.092, 0.080), 0.10); w('boot', (0.105, 0.125, 0.118), 0.16); w('hull', (0.016, 0.175, 0.090), 0.52, 1); w('band', (0.840, 0.840, 0.800), 0.40, 2); w('slot', (0.020, 0.028, 0.030), 0.10)
    w('white', (0.850, 0.850, 0.815), 0.42, 3); w('inner', (0.760, 0.775, 0.755), 0.24); w('ceil', (0.80, 0.80, 0.77), 0.3); w('deck', (0.034, 0.205, 0.105), 0.30, 4); w('kant', (0.024, 0.150, 0.078), 0.30, 4)
    w('steel', (0.70, 0.72, 0.74), 0.80, 0, 0.8); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.60, 0.62, 0.64), 0.50, 0, 0.6); w('check', (0.56, 0.58, 0.60), 0.45, 0, 0.6); w('plate', (0.52, 0.54, 0.55), 0.42, 0, 0.6)
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.046, 0.052), 0.20); w('frame', (0.07, 0.07, 0.08), 0.45)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.13, 0.14, 0.16), 0.4); w('cush', (0.040, 0.040, 0.046), 0.45); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.86, 0.85, 0.80), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.10, 0.10, 0.11), 0.4)
    w('wood', (0.355, 0.150, 0.048), 0.55); w('teak', (0.300, 0.118, 0.036), 0.50); w('teak2', (0.190, 0.072, 0.024), 0.45); w('wheel', (0.330, 0.130, 0.040), 0.70); w('panel', (0.790, 0.795, 0.770), 0.35); w('edge', (0.260, 0.098, 0.030), 0.60); w('brass', (0.68, 0.53, 0.24), 0.8, 0, 0.9); w('verdi', (0.060, 0.230, 0.180), 0.35); w('sole', (0.050, 0.055, 0.060), 0.08); w('chart', (0.62, 0.74, 0.72), 0.2); w('land', (0.68, 0.70, 0.36), 0.2)
    w('ocher', (0.760, 0.360, 0.048), 0.42); w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.050, 0.290, 0.200), 0.12); w('turk', (0.120, 0.480, 0.430), 0.12); w('blue', (0.030, 0.110, 0.330), 0.45); w('tarp', (0.040, 0.165, 0.110), 0.18); w('rust', (0.170, 0.085, 0.052), 0.12); w('kar', (0.60, 0.62, 0.60), 0.25); w('orange', (0.80, 0.30, 0.08), 0.12); w('hose', (0.030, 0.032, 0.036), 0.35)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.080, 0.070, 0.066), 0.22); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.74, 0.62, 0.06), 0.35); w('mast', (0.840, 0.840, 0.805), 0.45, 3); w('red', (0.60, 0.045, 0.035), 0.6); w('board', (0.88, 0.88, 0.85), 0.35); w('ice', (0.78, 0.84, 0.88), 0.35); w('fish', (0.42, 0.45, 0.42), 0.5)
    w('sail', (0.50, 0.045, 0.040), 0.08); w('sailedge', (0.32, 0.030, 0.028), 0.08); w('sailseam', (0.40, 0.036, 0.034), 0.08); w('timber', (0.40, 0.29, 0.17), 0.25)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (the mark stands where the name stands on the photographs, between the two dashes at the bow, and follows the sheer as it does there; its strip is four
# times as long as it is high, the letters three quarters of it: view3d/13-instruments.js markTex)
MARKS = (16.62, 18.46, 0.265, 0.725)   # the registration mark on each side: x from, to; from, to under the rail (34 cm letters)
DASH = ((15.52, 16.38), (18.72, 19.40)); DASHU = (0.355, 0.425)          # the white dashes aft and forward of it: x from, to; from, to under the rail
STAR = (20.02, 0.610, 0.300, 0.255)    # the four-pointed star: its middle's x, how far under the rail, half its height and half its breadth
STERN = (0.98, 5.040, 5.420)           # the name round the counter under the white line: half its width; its foot and its top
def under(x, z): return zs(min(max(x, XA), XF)) - z
def lettered(x, z):
    """1 where lettering is on her side (x along, z up), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; u = under(x, z); return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - u, u - d, 0.0))
FREE = [2.70, 5.05, 6.90, 8.75, 10.55, 12.25, 14.60]; FREES = (0.640, 0.170, 0.150)       # the freeing ports in the bulwark: x; long, high, how far over the deck
OUTS = [(8.35, -1, 0.42, 0.070), (7.10, 1, 0.55, 0.030), (5.60, 1, 0.50, 0.024), (12.2, 1, 0.58, 0.026), (4.10, -1, 0.56, 0.030), (9.40, -1, 0.70, 0.020)]     # the engine's cooling water, the bilge pumps, the deck wash, the galley, the heads: x, side, height over the sea, radius
CLY = [(1.35, 1, 0.52), (1.35, -1, 0.52), (3.35, 1, 0.42), (3.35, -1, 0.42), (18.98, 1, 0.64), (18.98, -1, 0.64)]; CLYS = (0.320, 0.170)     # the fairleads through the bulwark: x, side, how far under the rail; long, high
HAWSE = (19.36, 5.260); HAWSE_R = 0.150; HPIPE = (18.86, 0.430)          # the hawse pipes: the mouth in the side (x, z), its radius; the mouth on the deck (x, y)
THR = (17.05, 1.980, 0.240); THR2 = (4.300, 1.180, 0.230)                # the two thrusters' tunnels, through the forefoot and through the deadwood: x, height over the base, radius


# ---------- the wear, a corner at a time: a boat of 1978, worked every day, her paint in many coats (what runs and stains is dirt()) ----------
PLT = 2.60                             # how long a plate is
def plate_no(x, z):
    """which plate of the side a point is on: its strake, its number along"""
    xs_ = min(max(x, 0.0), XF); k = 0 if z < interp(ZB, xs_) else 1 if z < lap_z(xs_, 0) else 2 if z < lap_z(xs_, 1) else 3; return k, math.floor((x + (k % 2) * PLT * 0.5) / PLT)
WALK = ((13.3, -2.55, 0.9), (12.7, -2.1, 0.8), (11.6, -2.35, 0.8), (10.5, -2.35, 0.8), (13.4, -1.7, 0.8), (9.9, 0.4, 0.9), (10.3, 2.2, 0.9), (12.2, 1.7, 0.7), (6.9, -3.0, 0.7), (5.0, -3.0, 0.7), (8.6, -3.0, 0.7), (7.8, 3.0, 0.7), (5.6, 3.0, 0.7), (3.65, 0.7, 0.8), (0.95, -0.55, 0.8), (3.6, -2.3, 0.7), (15.6, -1.4, 0.9), (16.2, 1.0, 0.7), (18.2, 0.7, 0.6), (18.0, -0.9, 0.6), (14.2, -2.6, 0.8), (6.2, 2.4, 0.6))
WALKB = ((8.2, 2.1, 0.55), (6.6, 2.1, 0.55), (4.4, 1.3, 0.7), (4.4, -1.0, 0.7), (6.6, -2.1, 0.55), (8.2, -2.1, 0.55))
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; k, j = plate_no(x, z); v = 0.95 + 0.10 * hsh(k * 7.3 + j * 3.1 + side) + 0.05 * n3(x * 2.2, z * 4.0, side) + 0.025 * n3(x * 7.0, z * 1.6, side * 4.0)
        grime = 0.12 * ss(0.30, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0))); scuff = ss(0.10, 0.6, n3(x * 4.0, z * 1.8, side * 3.3)) * ss(0.75, 0.05, abs(z - 4.35)) * ss(17.0, 14.0, x)
        fade = 0.20 * ss(-0.05, 0.6, n3(x * 0.7, z * 1.1, side * 7.1)) * (0.5 + 0.5 * ss(1.4, 0.1, up)) + 0.16 * scuff + 0.10 * ss(0.05, 0.0, up); f = v * (1 - grime); c = toward(m, (0.115, 0.330, 0.215), fade)          # the green chalks pale, and the quay and the fenders rub it
        return [c[0] * f, c[1] * f, c[2] * f, (1 - 0.5 * grime) * (1 - 0.2 * scuff) * (1 - 0.7 * fade)]
    if nm == 'band':
        v = 0.97 + 0.06 * ss(0.0, 0.6, n3(x * 3.0, z * 7.0, y * 3.0)); c = toward(m, (0.74, 0.70, 0.58), 0.30 * ss(0.0, 0.7, n3(x * 1.4, y * 1.4, z * 2.0))); return [q * v for q in c] + [min(1.0, 0.9 + 0.1 * v)]
    if nm in ('af', 'boot'):
        k, j = plate_no(x, z); v = 0.90 + 0.10 * hsh(j * 5.7 + side) + 0.22 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.20, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.9 if nm == 'af' else 0.4)
        c = toward(m, (0.52, 0.30, 0.27), (0.42 if nm == 'af' else 0.10) * ss(0.02, 0.55, n3(x * 1.6, z * 3.6, side * 5.0)) * ss(WL - 0.9, WL + 0.1, z)); c = [lerp(a, b, 0.45 * g) for a, b in zip(c, toward(m, (0.105, 0.110, 0.060), 1.0))]; return [q * v for q in c]          # worn pale at the waterline, and the weed's green
    if nm in ('white', 'mast'):
        zd = sdeck(xs_, y); s = zs(xs_); inn__ = zd - 0.02 < z < s - 0.005 and abs(y) < y_at(xs_, min(z, s)) - 0.035 and abs(y) > y_at(xs_, min(z, s)) - 0.25; v = 0.97 + 0.05 * n3(x * 3.0, y * 3.0, z * 3.0); lo = 0.0
        if nm == 'white':
            if inn__: lo = 0.17 * ss(0.30, 0.0, z - zd) + 0.13 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.05                                                                   # the bulwark's inside: slime, scuffs
            elif abs(n.z) < 0.6 and z < 6.4: lo = 0.13 * ss(0.30, 0.0, z - zd) + 0.07 * ss(0.05, 0.5, n3(x * 5.0, y * 3.0, z * 1.5))                                                      # splashes round the houses' foot
            else: lo = 0.07 * ss(0.05, 0.5, n3(x * 6.0, y * 6.0, 2.0))
        r = ss(0.34, 0.70, n3(x * 5.0, y * 5.0, z * 3.4)); yl = 0.34 * ss(0.0, 0.7, n3(x * 1.1, y * 1.1, z * 1.5 + 5)); c = toward(m, (0.76, 0.70, 0.55), yl); c = [lerp(a, b, 0.22 * r) for a, b in zip(c, toward(m, (0.60, 0.42, 0.26), 1.0))]; return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm in ('deck', 'kant'):
        up = z > sdeck(xs_, y) + 1.2; w_ = 0.0
        for a, b, r in (WALKB if up else WALK): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked
        v = 0.98 + 0.13 * n3(x * 4.0, y * 4.0, 1.0) - 0.10 * ss(0.10, 0.6, n3(x * 8.0, y * 8.0, 6.0)); pr = (0.72 if not up else 0.30) * w_ * ss(-0.05, 0.36, n3(x * 4.1, y * 4.1, 8.0) + 0.55 * n3(x * 11.0, y * 11.0, 3.0))
        old = 0.34 * ss(0.0, 0.5, n3(x * 1.1, y * 1.1, 3.0)); c = toward(m, (0.075, 0.300, 0.190), old); c = [lerp(a, b, pr) for a, b in zip(c, toward(m, (0.255, 0.120, 0.070), 1.0))]; st = pr * ss(0.25, 0.60, n3(x * 9.0, y * 9.0, 5.0)); c = [lerp(a, b, 0.8 * st) for a, b in zip(c, toward(m, (0.36, 0.36, 0.35), 1.0))]
        br = 0.22 * ss(0.0, 0.55, n3(x * 1.9, y * 1.9, 8.0)); c = [lerp(a, b, br * (1 - w_)) for a, b in zip(c, toward(m, (0.085, 0.115, 0.065), 1.0))]; return [q * v for q in c] + [min(1.0, v * (1 - 0.5 * pr))]      # an older green, the red primer and the bare steel through it where they stand
    if nm in ('inner', 'ceil', 'panel'): d = 0.12 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.10 * d)]
    if nm in ('teak', 'teak2'):
        a_ = math.atan2(y, x - 8.7) * 1.9 / 0.075; b = hsh(math.floor(a_) * 1.7); g = 0.66 + 0.58 * b + 0.18 * n3(x * 14.0, y * 14.0, z * 1.3) + 0.08 * n3(x * 40.0, y * 40.0, z * 3.0); w_ = ss(0.05, 0.55, n3(x * 3.0, y * 3.0, z * 2.2)) * (0.25 + 0.75 * ss(7.55, 6.55, z)); c = toward(m, (0.40, 0.255, 0.135), 0.68 * w_ * (0.3 + 0.7 * b)); return [q * g for q in c] + [1 - 0.55 * w_]      # each board its own tone; the varnish gone grey low down
    if nm in ('wood', 'wheel', 'edge', 'timber'): g = 0.93 + 0.18 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.08 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm == 'ocher': v = 0.95 + 0.10 * n3(x * 2.0, y * 2.0, z * 1.6); so = 0.40 * ss(8.6, 9.45, z) * ss(-0.2, 0.5, n3(x * 4.0, y * 4.0, z * 1.2)); return [v * (1 - so), v * (1 - so * 0.95), v * (1 - 0.7 * so)]
    if nm in ('galv', 'plate'): v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.16 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'rust': v = 0.75 + 0.9 * ss(-0.2, 0.55, n3(x * 6.0, y * 6.0, z * 6.0)); return [v * 1.15, v, v * 0.9]
    if nm == 'iron': v = 0.9 + 0.7 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.30, v, v * 0.86]
    if nm == 'board': st = ss(-0.05, 0.45, n3(x * 9.0, y * 9.0, 4.0)) * (0.55 if n.z > 0.5 else 0.25); v = 0.95 + 0.06 * n3(x * 20, y * 20, z * 20); return [q * v for q in toward(m, (0.60, 0.36, 0.30), 0.55 * st)]
    if nm in ('sail', 'sailedge', 'sailseam', 'tarp'): v = 0.94 + 0.16 * n3(x * 3.0, y * 9.0, z * 3.0); return [v, v * 1.02, v * 1.02]
    return None


# ---------- the hull's inside: the cap, the bulwark round the whole deck, the deck itself ----------
CAPR = [(0.0, 0.106), (0.007, 0.115), (0.030, 0.115), (0.037, 0.106), (0.037, 0.060)]                    # the cap's inner half: under its top, in from the hull's edge
WT_ = 0.050                                                    # the bulwark's thickness: the inside stands so far in from the skin
WX0, WXF = 6.35, 10.02                                         # the wheelhouse on the boat deck: its after wall, its front's foremost point
def outside(x, z, sg=1, o=0.0): return skin(x, z, sg, o)
XT_ = 4.0                                                      # aft of this the inside's stations are drawn forward to where the counter still has a deck
def xa_(z):
    """where the counter's underside comes down to the height z: aft of it there is no hull at that height"""
    if z >= ZROOT[0][1]: return 0.0
    lo, hi = 0.0, XT_
    for _ in range(40):
        m = (lo + hi) / 2
        if zr(m) > z: lo = m
        else: hi = m
    return hi
_WL = {}
def wl_pt(x, z):
    """the point of the waterline at height z that the station x answers to, port side, and the way out in plan there; at the station 0 the waterline's aftmost"""
    k = (round(x, 4), round(z, 3))
    if k not in _WL:
        a = xa_(z); f = lambda x_: a + x_ * (XT_ - a) / XT_ if x_ < XT_ else x_; q = lambda x_: (f(x_), y_at(f(x_), z)); x = min(max(x, 0.0), XF)
        if x <= 1e-4: n = (-1.0, 0.0)
        else: h = min(0.02, x * 0.5, (XF - x) / 2 + 1e-4); p0, p1 = q(max(0.0, x - h)), q(min(XF, x + h)); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; l = math.hypot(dx, dy) or 1.0; n = (-dy / l, dx / l)
        p = q(x); _WL[k] = (V((p[0], p[1], z)), V((n[0], n[1], 0)))
    return _WL[k]
def inn_(x, u, d):
    """the point u under the cap's top and d in from the skin at station x, port side"""
    x = min(max(x, 0.0), XF); p, n = wl_pt(x, zs(x) - u); u_ = zs(p.x) - zs(x); return V((p.x - n.x * d, p.y - n.y * d, p.z + (u_ if u > 0.05 else 0.0)))
_XL = {}
def x_lim(d, u=0.0):
    """the station whose inside, u under the cap and d in from the skin, comes to the centre line at the stem: forward of it there is no inside at that height"""
    k = (round(d, 4), round(u, 3))
    if k not in _XL:
        lo, hi = 17.5, XF - 1e-3; d_, u_ = k
        for _ in range(40):
            m = (lo + hi) / 2
            if kb(m) < zs(m) - u_ - 0.02 and inn_(m, u_, d_).y > 0.004: lo = m
            else: hi = m
        _XL[k] = lo
    return _XL[k]
def inn(x, u, d):
    """the same with the two sides met on the centre line behind the stem: each row's points drawn aft toward the bow, so all come there together"""
    t = max(0.0, (x - 18.4) / (XF - 18.4)); q = inn_(x - (XF - x_lim(d, u)) * t * t if t > 0 else x, u, d)
    if t > 1 - 1e-5 or x < 1e-6: q.y = 0.0
    q.y = max(0.0, q.y); return q
CAMB = 0.085
def deck_y(x):
    """the deck's half breadth at x: where it meets the bulwark's inside"""
    x = min(max(x, 0.0), XF - 0.35); return max(0.0, y_at(x, z_dk(x)) - WT_ - 0.012)
def camber(x, y): yo = max(0.25, deck_y(x)); return CAMB * ss(0.0, 1.6, yo) * (1 - min(1.0, abs(y) / yo) ** 2)
def sdeck(x, y=0.0): return z_dk(min(max(x, XA), XF)) + camber(x, y)
def in_rows(x):
    """the bulwark's inside from the cap down to the deck: (under the cap, in from the skin)"""
    f = interp(BH, x)
    if Q < 2: return [(0.0, 0.110), (f, WT_)] if Q else [(f, 0.09)]
    return CAPR + [(0.055, WT_)] + [(f * t, WT_) for t in (0.36, 0.68)] + [(f - 0.120, WT_ + 0.002), (f, WT_ + 0.008)]
def cap_at(x, sg=1, d=0.036): p = inn(x, 0.0, d); return V((p.x, sg * p.y, p.z + 0.001))
def bulw(x, z, sg=1):
    """the bulwark's inside at x, z, and the way in"""
    q = V((x, max(0.0, y_at(x, z) - WT_), z)); n = nrm(min(x, XF - 0.05), z); return V((q.x, sg * q.y, z)), V((-n[0], -sg * n[1], 0)).normalized()
def bulw_n(x, z, sg=1):
    """as bulw(), the way in square on the plate, which leans out with the flare: what hangs on it lies along it"""
    return bulw(x, z, sg)[0], -outside(min(x, XF - 0.05), z, sg)[1].normalized()
def ybi(x, h=0.45): return y_at(x, z_dk(x) + h) - WT_          # how far out the deck is free at x, h over it
def ycap(x): return y_at(x, zs(x))

def stations():
    X = H.round_stations({2:22, 1:9, 0:6}[Q])
    if Q == 2: n = round((19.76 - XR) / (FR / 4)); X += [XR + (19.76 - XR) * k / n for k in range(1, n + 1)]; X += [19.90, 20.03, 20.16, 20.29, 20.42, 20.54, 20.65, 20.75]
    else: X += [XR + (20.6 - XR) * k / {1:26, 0:11}[Q] for k in range(1, {1:27, 0:12}[Q])]
    X += [XF - d for d in {2:(0.170, 0.125, 0.088, 0.055, 0.028, 0.009, 0.001), 1:(0.2, 0.08, 0.02), 0:(0.10,)}[Q]]
    sp = [XA, XF]
    if Q == 2:
        sp += [X_KA - 0.0006, X_KA, X_KA + 0.06, X_KA + 0.14, X_KA + 0.20]
        sp += stem_stations(lambda x: kb(x) + KH[2] if x >= X_KA else 0.0, [lambda x, t=t: lerp(3.3, zs(x), t) for t in (0.18, 0.36, 0.54, 0.72, 0.88)], 17.0, XF - 0.004)
    else: sp += [X_KA - 0.0006, X_KA, X_KA + 0.20] + (stem_stations(lambda x: kb(x) + KH[2] if x >= X_KA else 0.0, [lambda x: lerp(3.3, zs(x), 0.5)], 17.0, XF - 0.004) if Q else [])
    g = {2:0.024, 1:0.09, 0:0.18}[Q]; X = [x for x in X if all(abs(x - s) > (g if 0.05 < x < 20.7 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

HOUSE = (4.00, 9.60, 2.45)             # the deckhouse on the deck: x from, to, its half breadth
def hull_shell(M):
    """both sides round the counter in one: the keel and the stem's bar, the lapped plates up to the cap, the white line as rows of its own, the cap, the bulwark's inside, the deck"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}
    for sg in (1, -1):
        for x in xs:
            R = []
            for y, z, k, o in section(x): n = nrm(min(x, XF - 0.0015), z) if x > 1e-6 else (-1.0, 0.0); R.append((x + n[0] * o, max(0.0, y + n[1] * o) if x > XA + 1e-9 else 0.0, z, k))
            S[sg][x] = R
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 4.8)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; aft = b <= X_KA + 1e-6; nose = k == 'k' and a > 16.0; m = C[{'k':'af', 'b':'hull', 'w':'band', 'c':'hull'}[k]]
                out = (n[0] * 0.3, 0, -1) if k == 'k' and aft else (1, 0, -1) if k == 'k' and j < 1 else (0.2, sg, -0.1) if k == 'k' else (n[0], sg * n[1], -0.35 if a < 3.0 else -0.15)
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, out, 5 if nose else {'k':1, 'b':1, 'w':2, 'c':3}[k])
    NS = {2:12, 1:4, 0:1}[Q]
    for sg in (1, -1):
        R = {}
        for x in xs:
            W = [V(S[sg][x][-1][:3])] + [inn(x, u, d) for u, d in in_rows(x)]; o = W[-1]; D_ = [V((o.x, o.y * (1 - i / NS), 0)) for i in range(NS + 1)]; o.z = sdeck(o.x, o.y)
            for q in D_: q.z = sdeck(q.x, q.y)
            R[x] = (W, D_[1:])
        for a, b in zip(xs, xs[1:]):
            (Wa, Da), (Wb, Db) = R[a], R[b]
            for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                for j in range(len(A_) - 1):
                    c = (A_[j] + B_[j] + A_[j + 1] + B_[j + 1]) / 4
                    if m0 == 'deck' and Q and HOUSE[0] + 0.12 < min(A_[j].x, A_[j + 1].x) and max(B_[j].x, B_[j + 1].x) < HOUSE[1] - 0.12 and max(A_[j].y, B_[j].y) < HOUSE[2] - 0.12: continue      # (nothing under the house)
                    n = nrm((a + b) / 2, 5.4); last = j == len(A_) - 2; mm = C['deck'] if m0 == 'deck' else C['hull'] if (j < 4 if hi else j == 0) else C['kant'] if hi and last else C['white']      # (the waterway's foot in the deck's darker green)
                    up = m0 == 'deck' or (j <= 1 if hi else j == 0); under_ = m0 != 'deck' and hi and j in (3, 4); M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], mm, (0, 0, 1) if up else (0, 0, -1) if under_ and j == 4 else (-n[0], -sg * n[1], 0.05))
    return S

def nose_paint(M):
    """the stem's bar: the paint lines carried round it"""
    k5 = lambda: [f for f in M.bm.faces if f[M.kind] == 5]
    for z0 in (Z_AF, Z_BT): g = k5(); bmesh.ops.bisect_plane(M.bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=(XM, 0, z0), plane_no=V((-SLB, 0, 1)).normalized())
    for f in k5(): c = f.calc_center_median(); f.material_index = M.mi(C['hull' if c.z > paint_line(c.x, Z_BT) else 'boot' if c.z > paint_line(c.x, Z_AF) else 'af'])


# ---------- the openings, and what sits on the outside ----------
OPEN = (11.40, 12.40, -1.10, -0.10)    # the hold's hatch, its open part (x from, to, y from, to): the gutted fish go down there
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def free_list(): return [frame_at(x, z_dk(x) + FREES[2], sg) + (sg, x) for sg in (1, -1) for x in FREE]
def free_ring(g=0.0): return rr(0, 0, FREES[0] + 2 * g, FREES[1] + 2 * g, 0.075 + g, 3)
def cly_list(): return [frame_at(x, zs(x) - u, sg) + (sg, x) for x, sg, u in CLY]
def cly_ring(g=0.0): return rr(0, 0, CLYS[0] + 2 * g, CLYS[1] + 2 * g, CLYS[1] / 2 + g - 0.001, 4)
def hatch_cut(): x0, x1, y0, y1 = OPEN; return V(((x0 + x1) / 2, (y0 + y1) / 2, sdeck(11.9, 0.6))), V((1, 0, 0)), V((0, 1, 0)), [(-(x1 - x0) / 2, -(y1 - y0) / 2), ((x1 - x0) / 2, -(y1 - y0) / 2), ((x1 - x0) / 2, (y1 - y0) / 2), (-(x1 - x0) / 2, (y1 - y0) / 2)], 0.20
def cutters():
    """the holes in the hull (origin, u, v, outline, half depth)"""
    out = []
    for lst, ring, d in ((free_list(), free_ring(), 0.10), (cly_list(), cly_ring(), 0.10)): out += [(p - n * 0.025, u, v, ring, d) for p, n, u, v, sg, x in lst]
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 14), 0.04))
    for sg in (1, -1): p, n, u, v = frame_at(*HAWSE, sg); out.append((p, u, v, circle(HAWSE_R, 22), 0.05))
    for x, z, r in (THR, THR2): out.append((V((x, 0, z)), V((1, 0, 0)), V((0, 0, 1)), circle(r, 26), 2.0))
    return out
SKIN = [None]
def ring_strip(A, rows, m, out, mf=None):
    """a band between closed rings of points, shared edges"""
    G = [[A.v(p) for p in r] for r in rows]; n = len(G[0])
    for i, (a, b) in enumerate(zip(G, G[1:])):
        for k in range(n): j = (k + 1) % n; A.f([a[k], a[j], b[j], b[k]], mf(i) if mf else m, out((rows[i][k] + rows[i][j] + rows[i + 1][k] + rows[i + 1][j]) / 4))
def hit_skin(q, n, o, r):
    """the hull as it lay before the holes were cut: how far in from q + n o"""
    return next((h[3] for h in [SKIN[0].ray_cast(q + n * o, -n, r)] if h[0]), None)
def on_skin(q, n): d = hit_skin(q, n, 0.10, 0.22); return q if d is None else q + n * (0.10 - d)

def linings(A):
    """the openings' linings and rims: the freeing ports with their bar, the fairleads' cast frames, the outlets, the hawse pipes, the two thrusters in their tunnels; the hold under the hatch"""
    s, g_, hu, W = C['steel'], C['galv'], C['hull'], C['white']; hi = Q == 2; up = V((0, 0, 1))
    if Q == 0: return
    if not hi:
        for p, n, u, v, sg, x in free_list(): [A.poly([p + n * o + u * a + v * b for a, b in rr(0, 0, FREES[0], FREES[1], 0.05, 1)], C['cabin'], n) for o in (0.014,)]
        for p, n, u, v, sg, x in cly_list(): A.poly([p + n * 0.014 + u * a + v * b for a, b in rr(0, 0, CLYS[0], CLYS[1], 0.08, 1)], C['cabin'], n)
        return
    for lst, ringf, m_, ri, lip in ((free_list(), free_ring, hu, W, ((-0.001, 0.034), (0.008, 0.030), (0.010, 0.010), (0.004, 0.0))), (cly_list(), cly_ring, hu, W, ((-0.001, 0.062), (0.020, 0.052), (0.034, 0.030), (0.030, 0.012), (0.010, 0.0)))):
        for p, n, u, v, sg, x in lst:
            ring = [on_skin(p + u * a + v * b, n) for a, b in ringf()]; k = len(ring); d_ = [0.012 + (hit_skin(q, n, -0.012, 0.4) or WT_) + 0.002 for q in ring]; q_ = [a - n * b for a, b in zip(ring, d_)]; cc = sum(ring, V()) / k
            ring_strip(A, [[a + n * lip[-1][0] for a in ring], [a - n * 0.012 for a in ring], q_], None, lambda mid: cc - mid, lambda i: m_ if i == 0 else ri)
            ring_strip(A, [[on_skin(p + u * a + v * b, n) + n * o for a, b in ringf(g)] for o, g in lip], m_, lambda mid: n + (mid - cc) * 0.6)
            ci = sum(q_, V()) / k; big = ringf is cly_ring; ring_strip(A, [[c_ - n * o for c_ in [a + (a - ci).normalized() * g for a in q_]] for o, g in (((-0.002, 0.052), (0.016, 0.044), (0.024, 0.022), (0.004, 0.0)) if big else ((-0.002, 0.026), (0.006, 0.022), (0.006, 0.0)))], ri, lambda mid: -n + (mid - ci) * 0.4)
            if ringf is free_ring:                              # (the bar across, a hinge's two lugs over it)
                sweep(A, [p - n * 0.024 - u * (FREES[0] / 2 + 0.004), p - n * 0.024 + u * (FREES[0] / 2 + 0.004)], 0.011, hu, 6)
                for a in (-0.16, 0.16): obb(A, p + u * a + v * (FREES[1] / 2 + 0.034) + n * 0.012, u * 0.020, v * 0.024, n * 0.012, hu, 0.004)
    for x, sg, h, r in OUTS:
        rf = 0.016 if r < 0.035 else 0.026; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.004, n, [(0.0, r + rf), (0.010, r + rf), (0.015, r + rf * 0.5), (0.012, r - 0.001)], hu, 18, caps=False)
    # the hawse pipes: the cast mouth in the side with its heavy lip, the pipe up to the deck, its flange there
    for sg in (1, -1):
        p, n, u, v = frame_at(*HAWSE, sg); r = HAWSE_R; dk = V((HPIPE[0], sg * HPIPE[1], sdeck(*HPIPE) + 0.045)); ring = lambda k_, o: [p + n * o + (u * a + v * b) * k_ for a, b in circle(r, 22)]
        ring_strip(A, [ring(1.42, -0.02), ring(1.42, 0.020), ring(1.34, 0.052), ring(1.18, 0.068), ring(1.04, 0.056), ring(0.98, 0.020), ring(0.98, -0.05)], hu, lambda mid: n * 0.6 + (mid - p).normalized() * (1 if (mid - p).length > r * 1.15 else -0.5))
        ax = (dk - p).normalized(); e1 = ax.cross(up).normalized(); e2 = ax.cross(e1); q = p - n * 0.05; tube(A, [q + (u * a + v * b) * 0.98 for a, b in circle(r, 22)], (dk - q).normalized(), 0.34, C['dark'], C['black'])
        k = V((dk.x, dk.y, dk.z - 0.045)); lathe(A, k, (0, 0, 1), [(-0.01, 0.205), (0.020, 0.203), (0.050, 0.180), (0.058, 0.155), (0.046, 0.138), (-0.004, 0.130)], C['kant'], 24, caps=False); lathe(A, k + up * 0.004, (0, 0, 1), [(0, 0.132), (0.001, 0.002)], C['black'], 18, caps=False)
    # the thrusters: the tunnels right through, bars over each mouth, the propeller seen inside
    for x_, z_, r in (THR, THR2):
        K_ = circle(r, 26); f_ = lambda a, b, sg, o=0.0: (lambda h: V((x_ + a, (h[0].y if h[0] else sg * 0.1) + sg * o, z_ + b)))(SKIN[0].ray_cast(V((x_ + a, sg * 3.6, z_ + b)), V((0, -sg, 0)), 3.6)); E = {sg: [f_(a, b, sg) for a, b in K_] for sg in (1, -1)}
        for i in range(26): j = (i + 1) % 26; A.poly([E[1][i], E[1][j], E[-1][j], E[-1][i]], C['af'], V((-K_[i][0] - K_[j][0], 0, -K_[i][1] - K_[j][1])))
        for sg in (1, -1):
            ring_strip(A, [[f_(a * k_, b * k_, sg, o) for a, b in K_] for k_, o in ((1.12, -0.002), (1.06, 0.010), (1.0, 0.002))], C['af'], lambda mid: V((0, sg, 0)))
            for a in (-0.5 * r, 0.0, 0.5 * r): h = math.sqrt(r * r - a * a) + 0.01; sweep(A, [f_(a, h * q_, sg, 0.012) for q_ in (-1, -0.33, 0.33, 1)], 0.010, C['af'], 6)
        for a in range(4):
            t = math.pi * a / 2 + 0.4; d = V((math.cos(t), 0, math.sin(t))); wd = V((-d.z, 0, d.x)); c = V((x_, 0.0, z_)); k = r / 0.13; [A.poly([V((e.x, e.y + q_ * 0.003, e.z)) for e in (c + (d * 0.025 - wd * 0.016) * k + V((0, -0.02, 0)), c + (d * 0.110 - wd * 0.045) * k + V((0, -0.035, 0)), c + (d * 0.120 + wd * 0.026) * k + V((0, 0.03, 0)), c + (d * 0.025 + wd * 0.016) * k + V((0, 0.02, 0)))], C['prop'], (0, q_, 0)) for q_ in (1, -1)]
        lathe(A, (x_, -0.12, z_), (0, 1, 0), [(0, 0.03), (0.04, 0.060), (0.20, 0.060), (0.24, 0.03)], C['prop'], 16)

# ---------- on the outside: the rivets along the laps, the butts, the doubled plates, the half-round bars, the star, the dashes ----------
def lap_o(z, x):
    """how far the skin stands out of the lines at z: every other strake is the outer one"""
    if z < interp(ZB, x): return LAP
    f0 = ss(0.35, 1.6, x) * (1 - ss(19.6, 20.5, x)); return (0.0 if z < lap_z(x, 0) else LAP if z < lap_z(x, 1) else 0.0) * f0
def lap_u(x, z):
    """how far the plates stand out at x, z, the outer strake's part under the water's edge too"""
    q = min(max(x, 0.0), XF); return LAP * ss(0.35, 1.6, x) * (1 - ss(19.6, 20.5, x)) if lap_z(q, 0) <= z < lap_z(q, 1) else 0.0
# the doubled plates on each side: from x, to x, from and to in the plating's height (0 the grey, 1 the white line), rivets round them
DOUB = {1: ((12.55, 14.10, 0.06, 0.26, 1), (7.42, 8.26, 0.44, 0.64, 0), (15.45, 16.35, 0.42, 0.66, 0), (5.20, 6.40, 0.05, 0.22, 1), (10.3, 10.9, 0.74, 0.90, 0)), -1: ((6.9, 8.2, 0.06, 0.28, 0), (10.98, 11.74, 0.45, 0.66, 1), (14.4, 15.5, 0.05, 0.27, 0), (3.5, 4.3, 0.42, 0.62, 0))}
def doub_z(x, sg): return [(lerp(interp(ZB, x), z_line(x), t0), lerp(interp(ZB, x), z_line(x), t1)) for x0, x1, t0, t1, r_ in DOUB[sg] if x0 - 0.01 <= x <= x1 + 0.01]
def doub_u(x, z, sg):
    """how far a doubled plate lifts what runs down the side at x, z"""
    return 0.0062 * max([0.0] + [min(1.0, max(0.0, min((z - a + 0.009) / 0.008, (b + 0.009 - z) / 0.008))) for a, b in doub_z(x, sg)])
def rivets(A, P, m='hull', r=0.0125, h=0.0080):
    """rivets' heads on the plates: a low pyramid each, [(point, way out)]"""
    for p, n in P:
        a = n.cross(V((0, 0, 1))).normalized(); b = n.cross(a); q = [A.v(p + a * (r * i) + b * (r * j)) for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))]; t = A.v(p + n * h)
        for i in range(4): A.f([q[i], q[(i + 1) % 4], t], C[m], n)
def strake_line(x, z, o, sg): return outside(x, z, sg, o + dent(x, z))
def bar(A, x0, x1, zf, r, m, sg, step=0.30, o=0.0, k=0.62):
    """a half-round bar along the skin from x0 to x1 at the height zf(x), its ends drawn down to nothing"""
    n = max(4, round((x1 - x0) / (step if Q == 2 else 1.5))); X = [lerp(x0, x1, k_ / n) for k_ in range(n + 1)]; pr = [(-1.0, -0.15), (-0.80, 0.55), (0.0, 1.0), (0.80, 0.55), (1.0, -0.15)] if Q == 2 else [(-1, 0), (0, 1), (1, 0)]; G = []
    for i, x in enumerate(X): p, d = outside(x, zf(x), sg, o + (lap_o(zf(x), x) if Q == 2 else 0.0)); d = V((d.x, d.y, d.z * 0.5)).normalized(); up = V((0, 0, 1)); e = 0.25 if i in (0, n) else 1.0; G.append(([A.v(p + up * (a * r) + d * (b * r * k * (e if b > 0 else 1))) for a, b in pr], d))
    for (a, da), (b, db) in zip(G, G[1:]):
        for j in range(len(pr) - 1): u, w_ = pr[j + 1][0] - pr[j][0], pr[j + 1][1] - pr[j][1]; A.f([a[j], b[j], b[j + 1], a[j + 1]], m, da * u - V((0, 0, 1)) * w_)
RUB = (3.10, 15.90)                    # the rubbing bar along the working deck: from, to
def rub_z(x): return z_dk(x) - 0.085
def star_pts(sg):
    """the star's eight corners in the skin round its middle, and the middle"""
    x0, u0, hh, hw = STAR; R = []
    for k in range(8): a = math.pi * k / 4 + 0.10; r = 1.0 if k % 2 == 0 else 0.30; dx, dz = math.sin(a) * r * hw, math.cos(a) * r * hh; R.append((dx * 0.82, dz + dx * 0.30))
    return x0, zs(x0) - u0, R
def outside_gear(A):
    if Q == 0:
        return
    hi = Q == 2; hu, wh, s = C['hull'], C['band'], C['steel']; up = V((0, 0, 1))
    # the star and the dashes at the bow, painted (a hair over the plates)
    for sg in (1, -1):
        x0, z0, R = star_pts(sg); f = lambda dx, dz: outside(x0 + dx, z0 + dz, sg, 0.0045 + (dent(x0 + dx, z0 + dz) if hi else 0.0) + (lap_o(z0 + dz, x0 + dx) if hi else 0.0))
        for a, b in zip(R, R[1:] + R[:1]):
            N = 3 if hi else 1; rows = [[(lerp(a[0], b[0], i / max(1, k)) * k / N, lerp(a[1], b[1], i / max(1, k)) * k / N) for i in range(k + 1)] for k in range(N + 1)]; n = f(0, 0)[1]
            for k in range(N):
                r0, r1 = rows[k], rows[k + 1]
                for i in range(k + 1): A.poly([f(*r0[i])[0], f(*r1[i])[0], f(*r1[i + 1])[0]], wh, n)
                for i in range(k): A.poly([f(*r0[i])[0], f(*r1[i + 1])[0], f(*r0[i + 1])[0]], wh, n)
        for x0_, x1_ in DASH:
            n_ = 8 if hi else 2; g = lambda x, u: outside(x, zs(x) - u, sg, 0.0045 + ((dent(x, zs(x) - u) + lap_o(zs(x) - u, x)) if hi else 0.0)); X = [lerp(x0_, x1_, k / n_) for k in range(n_ + 1)]
            for a, b in zip(X, X[1:]): A.poly([g(a, DASHU[1])[0], g(b, DASHU[1])[0], g(b, DASHU[0])[0], g(a, DASHU[0])[0]], wh, g((a + b) / 2, DASHU[0])[1])
        # the half-round bar under the white line, the heavier one along the working deck that takes the quay
        bar(A, 0.55, 19.95, lambda x: z_line(x) - 0.030, 0.024, hu, sg); bar(A, *RUB, rub_z, 0.045, hu, sg, k=0.80)
    if not hi: return
    for sg in (1, -1):
        P = []; J = lambda x: 0.004 * hsh(x * 31.0)
        for k, sgn in ((0, 1), (1, -1)):                        # the laps over the water: the outer plate's edge has the rivets; the upper lap has two rows
            for row in ((0.040, 0.085) if k else (0.040,)):
                x = 1.5
                while x < 19.75: z = lap_z(x, k) + (-row if k == 1 else row); P.append(strake_line(x + J(x), z, LAP * ss(0.35, 1.6, x) * (1 - ss(19.6, 20.5, x)), sg)); x += 0.105
        # the butts, where one plate ends against the next: a row on each side of the seam, and the seam itself
        for k in range(3):
            i = 0
            while True:
                x = (i - (0.5 if (k + 1) % 2 else 0.0)) * PLT + 0.35 * hsh(k * 3.0 + i) ; i += 1
                if x > 19.0: break
                if x < 2.6: continue
                za = [interp(ZB, x), lap_z(x, 0), lap_z(x, 1)][k] + 0.055; zb = [lap_z(x, 0), lap_z(x, 1), z_line(x) - 0.03][k] - 0.055; o = LAP if k == 1 else 0.0
                if za < paint_line(x, Z_BT) + 0.03: za = paint_line(x, Z_BT) + 0.03
                m = max(3, round((zb - za) / 0.105))
                for j in range(m + 1):
                    z = lerp(za, zb, j / m)
                    for dx in (-0.036, 0.036): P.append(strake_line(x + dx, z, o, sg))
                Z = [lerp(za - 0.03, zb + 0.03, j / 6) for j in range(7)]; F.seam(A, [strake_line(x, z, o, sg)[0] for z in Z], lambda q_: strake_line(x, q_.z, o, sg)[1], hu, w=0.012, h=0.003)
        # doubled plates where she has been mended: welded on, their edge broken; two with rivets round
        for x0, x1, t0, t1, riv in DOUB[sg]:
            o = lambda x, z: lap_o(z, x) + dent(x, z); zf = lambda x, t: lerp(interp(ZB, x), z_line(x), t); n_ = max(3, round((x1 - x0) / 0.13)); X = [lerp(x0, x1, k / n_) for k in range(n_ + 1)]; rows = []
            for t, d, e in ((t0, -0.004, 0.0), (t0, 0.006, 0.004), (lerp(t0, t1, 0.35), 0.006, 0.004), (lerp(t0, t1, 0.7), 0.006, 0.004), (t1, 0.006, 0.004), (t1, -0.004, 0.0)): rows.append([A.v(outside(min(max(x, x0 + e), x1 - e), zf(x, t), sg, d + o(x, zf(x, t)))[0]) for x in X])
            for i in range(5):
                for k in range(n_): q = outside((X[k] + X[k + 1]) / 2, zf(X[k], (t0 + t1) / 2), sg)[1]; A.f([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]], hu, q + V((0, 0, (-1.0, 0, 0, 0, 1.0)[i])))
            for k, d in ((0, -1), (n_, 1)): q = outside(X[k], zf(X[k], (t0 + t1) / 2), sg)[1]; a = V((-q.y, q.x, 0)); A.f([r[k] for r in rows], hu, a if a.x * d > 0 else -a)
            if riv: P += [(lambda a_: (a_[0], a_[1]))(outside(x, zf(x, t) + dz, sg, 0.006 + o(x, zf(x, t)))) for t, dz in ((t0, 0.028), (t1, -0.028)) for x in [x0 + 0.03 + 0.10 * k for k in range(int((x1 - x0 - 0.04) / 0.10) + 1)]]
        P = [q for q in P if not any(math.hypot(q[0].x - p.x, q[0].z - p.z) < 0.27 for p, n, u, v, s2, x in cly_list() if s2 == sg) and math.hypot(q[0].x - HAWSE[0], q[0].z - HAWSE[1]) > 0.25]
        P = [q for q in P if not any(abs(q[0].x - x) < FREES[0] / 2 + 0.055 and abs(q[0].z - z_dk(x) - FREES[2]) < FREES[1] / 2 + 0.050 for x in FREE)]        # (none in a freeing port or on its rim)
        rivets(A, P)
        F.draft_scale(A, lambda zq, sg=sg: (lambda p, n: (p - n * 0.003, n, V((0, 0, 1)).cross(n).normalized()))(*outside(stem_x(zq) - 0.50, zq, sg, lap_u(stem_x(zq) - 0.50, zq))), WL - 0.45, WL + 0.85, C['mark'])
        F.draft_scale(A, lambda zq, sg=sg: (lambda p, n: (p - n * 0.003, n, V((0, 0, 1)).cross(n).normalized()))(*outside(3.30, zq, sg, lap_u(3.30, zq))), WL - 0.45, WL + 0.15, C['mark'])
    # the towing eye in the stem
    z = WLE + 1.05; x = stem_x(z); d = V((1, 0, -0.18)).normalized(); e = V((x, 0, z)); w2 = V((0.18, 0, 1)).normalized(); sweep(A, bend([e + w2 * 0.075 - d * 0.06, e + w2 * 0.075 + d * 0.120, e - w2 * 0.075 + d * 0.120, e - w2 * 0.075 - d * 0.06], 0.055, 5), 0.019, hu, 10)
    # the stanchions inside the bulwark: a bracket on every second frame, a flat bar along their backs
    W = C['white']; x = 1.04
    while x < 20.0:
        if True:
            xs_ = x
            for f_ in FREE:
                if abs(xs_ - f_) < 0.37: xs_ = f_ + (0.38 if xs_ >= f_ else -0.38)
            for f_ in {q[0] for q in CLY}:
                if abs(xs_ - f_) < 0.24: xs_ = f_ + (0.25 if xs_ >= f_ else -0.25)
            for sg in (1, -1):
                zd = z_dk(xs_); zt = zs(xs_) - 0.040; Z = [zd - 0.01, zd + 0.30, zd + 0.62, zt]; D_ = [0.092, 0.068, 0.050, 0.042]; row = [(bulw(xs_, z, sg), d_) for z, d_ in zip(Z, D_)]; n0 = row[1][0][1]; t = V((-n0.y, n0.x, 0)).normalized()
                for e in (1, -1):
                    for (a, da), (b, db) in zip(row, row[1:]): A.poly([a[0] + t * (e * 0.004), a[0] + n0 * da + t * (e * 0.004), b[0] + n0 * db + t * (e * 0.004), b[0] + t * (e * 0.004)], W, t * e)
                for (a, da), (b, db) in zip(row, row[1:]):
                    pa, pb = a[0] + n0 * da, b[0] + n0 * db
                    for o_, nn in ((0.004, n0), (-0.004, -n0)): A.poly([pa + t * 0.020 + n0 * o_, pa - t * 0.020 + n0 * o_, pb - t * 0.020 + n0 * o_, pb + t * 0.020 + n0 * o_], W, nn)
                    for e in (1, -1): A.poly([pa + t * (e * 0.020) - n0 * 0.004, pa + t * (e * 0.020) + n0 * 0.004, pb + t * (e * 0.020) + n0 * 0.004, pb + t * (e * 0.020) - n0 * 0.004], W, t * e)
        x += 2 * FR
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
    if Q: SKIN[0] = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    if Q == 2: cut_holes(o, cutters())
    tint_paint(o, wear); return o


# ---------- the deckhouse, the boat deck on it, the wheelhouse with its round front of varnished teak (the photographs) ----------
BDZ = 6.43                                                      # the boat deck's height in the middle
HX0, HX1, HY = HOUSE; HRC = 0.32                                # the deckhouse's after wall, its front wall, half its breadth; its front corners' radius
def bz(x, y=0.0): return BDZ + 0.045 * (1 - min(1.0, (y / 2.5) ** 2)) - 0.030 + 0.004 * (x - 6.8)       # (it rises a hair forward and is crowned)
def dplan():
    n = {2:4, 1:2, 0:1}[Q]; F_ = [(HX1 - HRC * (1 - math.cos(math.radians(90 * k / n))), HY - HRC * (1 - math.sin(math.radians(90 * k / n)))) for k in range(n + 1)]      # from the front wall round to the side
    return [(HX0, -HY)] + [(x, -y) for x, y in F_[::-1]] + F_ + [(HX0, HY)]
def dhouse(): return House(dplan(), 4.46, 4.33, 5.40, 5.72, BDZ - 0.060, lambda x, z: 0.0, 0.05)
PORT_R = 0.148; PORT_Z = 5.60                                   # the portholes: their radius, their height
SIDEP = (4.72, 6.10, 7.45)                                      # the ones in each side: x
FRONTP = (-1.62, -0.42); FPZ = 5.44                             # and the front: y; lower there, under the belly
AFTP = (-1.55, 0.78)                                            # and the after wall: y
FDOOR = (1.390, 2.025); FDZ = (4.62, 6.24)                        # the door in the front, to port of the hatch: y from, to; sill and head
ADOOR = (-0.36, 0.30); ADZ = (4.70, 6.24)                       # the door aft, onto the after deck
SDOOR = (8.36, 9.02); SDZ = (4.56, 6.22)                        # the teak door on each side forward, out to the side deck: x from, to
def dbays():
    n = len(dplan()); nc = (n - 4) // 2 + 0; L = HX1 - HRC - HX0; c = lambda u, z=PORT_Z: ('win', u - PORT_R, u + PORT_R, z - PORT_R, z + PORT_R, PORT_R); B = [None] * n
    kf = {2:5, 1:3, 0:2}[Q]                                     # the front wall's number: after the starboard side and its corner
    B[0] = [c(x - HX0) for x in SIDEP] + [('door', SDOOR[0] - HX0, SDOOR[1] - HX0, *SDZ)]; B[kf] = [c(y + HY - HRC, FPZ) for y in FRONTP] + [('door', FDOOR[0] + HY - HRC, FDOOR[1] + HY - HRC, *FDZ)]
    B[n - 2] = [('door', HX1 - HRC - SDOOR[1], HX1 - HRC - SDOOR[0], *SDZ)] + [c(HX1 - HRC - x) for x in SIDEP[::-1]]; B[n - 1] = [c(HY - y) for y in AFTP[::-1]] + [('door', HY - ADOOR[1], HY - ADOOR[0], *ADZ)]; B[n - 1].sort(key=lambda w: w[1]); return B, kf
def wing(t): return HX0 - 0.72 * (1 - t) ** 2.2                 # the after edge of the side plates, sweeping aft down to the deck: t from the deck (0) to the boat deck (1)

ZWH, WS, WH, WR = 6.66, 7.62, 8.50, 8.86                        # the wheelhouse: its sole, the panes' sills and heads, the roof's underside
WY = 1.75                                                       # half its breadth
FP = [(9.200, 1.700), (9.799, 1.161), (10.075, 0.403)]          # the round front in five flat panes: its corners to port, from the side
SX = 8.66                                                       # the side pane's after edge, where the teak ends
def wplan(): return [(WX0, -WY), (SX, -WY)] + [(x, -y) for x, y in FP] + FP[::-1] + [(SX, WY), (WX0, WY)]
def house(): return House(wplan(), ZWH, BDZ - 0.05, WS, WH, WR, lambda x, z: 0.0, 0.055)
def z_wh(): return ZWH
WDOOR = (7.94, 8.56); WDZ = (ZWH + 0.06, 8.56)                   # its door on each side, abaft the round front: x from, to; sill and head
APX = ((6.62, 7.08), (7.28, 7.74)); APZ = (7.92, 8.42)          # the two small panes on each side of the after part
def bays():
    r = 0.018; W = lambda a, b: ('win', a, b, WS, WH, r); h = house(); L = [h.len(i) for i in range(h.n)]; ap = [('win', a - WX0, b - WX0, *APZ, r) for a, b in APX]
    s0 = ap + [('door', WDOOR[0] - WX0, WDOOR[1] - WX0, *WDZ)]; q = lambda i, g=0.095: [W(g, L[i] - g)]; p0 = [('door', SX - WDOOR[1], SX - WDOOR[0], *WDZ)] + [('win', SX - b, SX - a, *APZ, r) for a, b in APX[::-1]]
    return [s0, q(1, 0.075), q(2), q(3), q(4), q(5), q(6), q(7, 0.075), p0, [('win', 1.12, 1.62, APZ[0], APZ[1], r), ('win', 1.88, 2.38, APZ[0], APZ[1], r)]]
RH = 0.115                                                      # the roof's edge
def crown(x, y): return WR + RH + 0.085 * (1 - min(1.0, (y / 1.85) ** 2))
def rcrown(x, y): return crown(x, y)
def front_x(y, d=0.0):
    """the front's outside in plan at y, d in from it"""
    a = abs(y); P = [(10.075, 0.0)] + FP[::-1] + [(SX, WY)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if a <= y1 + 1e-9: t = (a - y0) / max(1e-6, y1 - y0); s_ = (x1 - x0) / max(1e-6, y1 - y0); return lerp(x0, x1, t) - d * math.sqrt(1 + s_ * s_)
    return SX

# the teak: a round skirt of upright boards from the sills down past the sole, on a smooth curve outside the flat panes
SKZ = (6.285, 7.535)
def skirt_curve():
    """the skirt's line in plan, from the starboard door's post round the front to the port one, as (points, way out)"""
    P = [V((SX + 0.005, -WY - 0.020, 0)), V((SX + 0.27, -WY - 0.018, 0))] + [V((x + 0.030 * c, -y - 0.030 * s_, 0)) for (x, y), (c, s_) in zip(FP, ((0.45, 0.89), (0.83, 0.56), (0.985, 0.17)))]; P += [V((p.x, -p.y, 0)) for p in P[::-1]]
    C_ = [V(p) if len(p) > 2 else V((p[0], p[1], 0)) for p in catmull([tuple(p) for p in P], 14)]; out = [C_[0]]
    for a in C_[1:]:
        if (a - out[-1]).length > 1e-4: out.append(a)
    return out
def skirt(A):
    """the boards, each with its groove, the sill's moulding over them, the dark foot board, the white belly under it back to the deckhouse's front"""
    hi = Q == 2; K_ = skirt_curve(); D_ = [0.0]
    for a, b in zip(K_, K_[1:]): D_.append(D_[-1] + (b - a).length)
    def at(l):
        l = min(max(l, 0.0), D_[-1]); i = min(len(K_) - 2, max(0, next((k for k in range(len(D_) - 1) if D_[k + 1] >= l), len(K_) - 2))); t = (l - D_[i]) / max(1e-6, D_[i + 1] - D_[i]); p = K_[i].lerp(K_[i + 1], t); d = (K_[min(i + 2, len(K_) - 1)] - K_[max(i - 1, 0)]).normalized(); return p, V((d.y, -d.x, 0))
    n = round(D_[-1] / 0.082) if hi else {1:18, 0:8}[Q]; w = D_[-1] / n; za, zb = SKZ; bul = lambda z: 0.026 * math.sin(math.pi * min(1.0, max(0.0, (z - za) / (zb - za)))) + 0.018 * (z - za) / (zb - za)          # (it swells a little and flares to the top)
    U = []
    for k in range(n): U += [(k * w, 0.007), (k * w + 0.0065, 0.0), ((k + 1) * w - 0.0065, 0.0)] if hi else [(k * w, 0.0)]
    U.append((n * w, 0.0)); Z_ = [za + 0.10, 6.72, 7.13, zb - 0.045] if hi else [za, 6.9, zb]
    G_ = [[A.v(at(l)[0] + at(l)[1] * (bul(z) - g) + V((0, 0, z))) for z in Z_] for l, g in U]
    for i in range(len(U) - 1):
        o = at((U[i][0] + U[i + 1][0]) / 2)[1]
        for j in range(len(Z_) - 1): A.f([G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]], C['teak2'] if hi and i % 3 != 1 else C['teak'], o)
    m = 34 if hi else {1:14, 0:7}[Q]; X_ = [at(D_[-1] * k / m) for k in range(m + 1)]; row = lambda z, o: [p + q * (o + bul(z)) + V((0, 0, z)) for p, q in X_]
    def band(R, ms, X_=X_):
        g = [[A.v(p) for p in r] for r in R]; m = len(X_) - 1
        for i, (a, b) in enumerate(zip(g, g[1:])):
            for k in range(m): d = (b[k].co - a[k].co); e = (X_[k + 1][0] - X_[k][0]).normalized().cross(d); A.f([a[k], a[k + 1], b[k + 1], b[k]], C[ms[i]] if isinstance(ms, list) else C[ms], e)
    l0 = 0.0
    while at(l0)[0].x < HX1 + 0.062: l0 += 0.002                  # (the foot board stops at the deckhouse's front: aft of it the boards stand on the boat deck)
    if hi:
        F_ = [at(lerp(l0, D_[-1] - l0, k / 28)) for k in range(29)]; ft = lambda z, o: [p + q * (o + bul(z)) + V((0, 0, z)) for p, q in F_]; FR = [ft(za, -0.03), ft(za, 0.010), ft(za + 0.095, 0.012), ft(za + 0.105, 0.000)]; band(FR, 'edge', F_)
        for k, d in ((0, -1), (-1, 1)): A.poly([r[k] for r in FR], C['edge'], (-1, 0, 0))
        band([row(zb - 0.050, 0.000), row(zb - 0.046, 0.020), row(zb - 0.022, 0.028), row(zb - 0.004, 0.020), row(zb, 0.012)], 'edge'); band([row(zb, 0.012), row(zb + 0.002, 0.022), row(zb + 0.022, 0.022), row(zb + 0.040, 0.004), row(zb + 0.052, -0.11)], 'white')
    else: band([row(zb, 0.0), row(zb + 0.05, -0.11)], 'white')
    # the belly: in from the skirt's foot, down and aft to the deckhouse's front, round like a boat's own
    nt, na = {2:(8, 26), 1:(3, 10), 0:(1, 6)}[Q]; w_ = lambda t: 1.330 * math.sqrt(1 - (0.93 * t) ** 2.6); d_ = lambda t: 0.435 * (1 - t) ** 1.15 + 0.004
    L0 = next(l * 0.002 for l in range(4000) if at(l * 0.002)[0].x >= HX1 - 0.002)                                              # (its top edge lies just inside the skirt's foot all the way round)
    def bp(a, t): p, q = at(lerp(L0, D_[-1] - L0, a / math.pi + 0.5)); p = p - q * 0.018; k = w_(t) / w_(0.0); return V((HX1 - 0.004 + max(0.0, p.x - HX1 + 0.004) * d_(t) / d_(0.0), p.y * k, za + 0.014 - 0.50 * t ** 1.25))
    A_ = [math.pi * (k / na - 0.5) for k in range(na + 1)]; g = [[A.v(bp(a, t / nt)) for a in A_] for t in range(nt + 1)]
    for a, b in zip(g, g[1:]):
        for k in range(na): A.f([a[k], a[k + 1], b[k + 1], b[k]], C['white'], (a[k].co + a[k + 1].co + b[k].co + b[k + 1].co) / 4 - V((HX1 - 0.35, 0, za + 0.10)))
    if hi:                                                      # (its weld to the house, the skirt's posts by the doors, the lamp under it over the working deck)
        F.seam(A, [bp(-math.pi / 2, t / 8) + V((0.006, 0, 0)) for t in range(9)] + [bp(math.pi / 2, t / 8) + V((0.006, 0, 0)) for t in range(8, -1, -1)], lambda q: V((1, 0, 0)), C['white'], w=0.030, h=0.004)
        for sg in (1, -1): obb(A, (SX - 0.006, sg * (WY + 0.022), (za + zb) / 2 + 0.05), (0.014, 0, 0), (0, 0.032, 0), (0, 0, (zb - za) / 2 - 0.03), C['edge'], 0.004)
    return at, D_[-1]

def wframe(A, h, i, w, m='edge', rail=True):
    """a pane's frame of varnished wood outside: four flat lists proud of the wall, the sill's a little deeper; and the same inside"""
    a, b, z0, z1 = w[1:5]; g = 0.050
    for d, k, o in ((0.0, 1, 0.020), (h.t, -1, 0.016)):
        R = lambda e, q: [h.P(i, u, z, d - k * q) for u, z in ((a - e, z0 - e), (b + e, z0 - e), (b + e, z1 + e), (a - e, z1 + e))]; n = h.nrm(i) * k; mc = h.P(i, (a + b) / 2, (z0 + z1) / 2, d); ring_strip(A, [R(g, -0.001), R(g, o - 0.004), R(g - 0.004, o), R(0.004, o), R(-0.0015, o - 0.004), R(-0.0015, -0.014 if k > 0 else 0.018 - h.t)], C[m], lambda mid: n * 0.8 + (mid - mc) * 0.25 if (mid - mc).dot(n) > o - 0.003 else (mid - mc) * (1 if max(abs((mid - mc).z), (mid - mc - V((0, 0, (mid - mc).z))).length) > 0 and (abs((mid - mc).z) > (z1 - z0) / 2 + g * 0.6 or (mid - mc - V((0, 0, (mid - mc).z))).length > (b - a) / 2 + g * 0.6) else -1))
        if k > 0 and rail: e = (h.P(i, b, z0) - h.P(i, a, z0)).normalized(); c = (h.P(i, a, z0) + h.P(i, b, z0)) / 2; obb(A, c - V((0, 0, g + 0.004)) + n * 0.020, e * ((b - a) / 2 + g + 0.012), n * 0.022, V((0, 0, 0.011)), C[m], 0.004)

def deckhouse(A, G):
    """the white house on the deck, its foot in the deck, round portholes under their eyebrows, its doors; the after edge of its sides sweeping aft; the boat deck on it"""
    hi = Q == 2; h = dhouse(); by, kf = dbays(); W = C['white']; up = V((0, 0, 1)); aft = V((-1, 0, 0)); c = dict(C, gasket=C['rubber'], leaf=C['white'], lin=C['panel'])
    windows(A, G, h, by, W, C['cabin'], C['galv'], C['glass'], hi, 0.30, None, nc=lambda i: 4, tight=hi)
    for i, w in [(i, w) for i in range(h.n) for w in (by[i] or [])]:
        n = h.nrm(i); u = (w[1] + w[2]) / 2
        if w[0] == 'win':
            if not hi: continue
            pz = (w[3] + w[4]) / 2; p = h.P(i, u, pz); e = (h.P(i, u + 0.1, pz) - p).normalized()
            lathe(A, p - n * 0.002, n, [(0.0, 0.212), (0.012, 0.212), (0.019, 0.200), (0.019, 0.172), (0.012, 0.158), (-0.004, 0.150)], W, 28, caps=False); screws(A, [p + n * 0.017 + (e * math.cos(t) + up * math.sin(t)) * 0.186 for t in [2 * math.pi * k / 8 + 0.2 for k in range(8)]], n, 0.0085, 0.006)
            sweep(A, [p + n * 0.012 + (e * math.cos(t) + up * math.sin(t)) * 0.232 for t in [math.pi * (0.12 + 0.76 * k / 12) for k in range(13)]], 0.010, W, prof=[(-0.004, -0.014), (0.004, -0.014), (0.004, 0.022), (-0.004, 0.022)], up=n)                   # its eyebrow
            continue
        z0, z1 = w[3:5]; p0, p1 = h.P(i, w[1], z0), h.P(i, w[2], z0); e = (p1 - p0).normalized(); wd = w[2] - w[1]; cc = (p0 + p1) / 2 + up * ((z1 - z0) / 2)
        if not hi: A.poly([h.P(i, a, z, 0.02) for a, z in ((w[1], z0), (w[2], z0), (w[2], z1), (w[1], z1))], C['teak'] if i in (0, h.n - 2) else W, n); continue
        if i in (0, h.n - 2): door(A, G, h, i, w[1], w[2], z0, z1, dict(c, leaf=C['teak'], lin=C['panel']), handle=1 if i == 0 else -1, pane=(0.56, 0.92), side=0.16, r=0.05); obb(A, cc - up * ((z1 - z0) / 2 + 0.035) + n * 0.08, e * (wd / 2), n * 0.09, up * 0.012, C['check'], 0.003)
        else: leaf_door(A, cc + n * 0.004, e, n, wd, z1 - z0, W, hinge=1 if i == kf else -1, pane=(0.30, 0.42, 0.40), r=0.09, G=G)
        sweep(A, [h.P(i, w[1] - 0.06, z1 + 0.075, -0.004), h.P(i, w[2] + 0.06, z1 + 0.075, -0.004)], 0.010, W, prof=[(-0.004, 0.0), (0.004, 0.0), (0.004, 0.045), (-0.004, 0.045)], up=n)                               # the drip list over it
    # the after edge of the sides: a plate each side sweeping aft down to the deck, a round bar along its edge
    m = 10 if hi else 3; T_ = [k / m for k in range(m + 1)]
    for sg in (1, -1):
        y = sg * HY; zf = lambda x: sdeck(x, y) - 0.02; zt = BDZ - 0.06; P = [(wing(t), lerp(zf(wing(t)), zt, t)) for t in T_]
        for (xa, za), (xb, zb) in zip(P, P[1:]):
            for s2, yy in ((sg, y), (-sg, y - sg * 0.012)): A.poly([(xa, yy, za), (HX0 + 0.002, yy, za), (HX0 + 0.002, yy, zb), (xb, yy, zb)], W, (0, s2, 0))
        A.poly([(P[0][0], y, P[0][1]), (HX0 + 0.002, y, P[0][1]), (HX0 + 0.002, y, zf(HX0))], W, (0, sg, 0))
        if Q: sweep(A, [V((x, y - sg * 0.006, z)) for x, z in P], 0.017, W, 6 if hi else 3)
    # the boat deck: its edge a white facia with a half round bead, the green carried over its top
    def cut_(P):
        out = []
        for a, b in zip(P, P[1:] + P[:1]): n_ = max(1, math.ceil(math.dist(a, b) / (0.85 if hi else 1.6))); out += [(lerp(a[0], b[0], k / n_), lerp(a[1], b[1], k / n_)) for k in range(n_)]
        return out
    o = lambda g: cut_(round_plan([(HX0 - 0.05 - g, -HY - 0.045 - g), (HX1 + 0.055 + g, -HY - 0.045 - g), (HX1 + 0.055 + g, HY + 0.045 + g), (HX0 - 0.05 - g, HY + 0.045 + g)], [0.05, 0.36, 0.36, 0.05], 5 if hi else 2)); zz = lambda p, d: (p[0], p[1], bz(p[0], p[1]) + d)
    rows = [([zz(p, -0.085) for p in o(-0.06)], None), ([zz(p, -0.085) for p in o(-0.002)], 'white'), ([zz(p, -0.030) for p in o(0.0)], 'white'), ([zz(p, -0.024) for p in o(0.016)], 'white'), ([zz(p, -0.006) for p in o(0.018)], 'white'), ([zz(p, 0.004) for p in o(0.008)], 'kant'), ([zz(p, 0.002) for p in o(-0.030)], 'kant')] if hi else [([zz(p, -0.085) for p in o(0.0)], None), ([zz(p, 0.0) for p in o(0.0)], 'white')]
    F.loft(A, [r for r, _ in rows], lambda i: C[rows[i + 1][1]], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, (mid.y - cc.y) * 2.0, 0)).normalized() + up * (2.0 if mid.z > bz(mid.x, mid.y) - 0.004 else -1.5 if mid.z < bz(mid.x, mid.y) - 0.08 else 0.0))
    X = [HX0 - 0.022] + [lerp(4.2, 9.4, k / {2:12, 1:6, 0:2}[Q]) for k in range({2:13, 1:7, 0:3}[Q])] + ([9.52, 9.60] if Q else []) + [HX1 + 0.027]; ny_ = {2:6, 1:3, 0:1}[Q]
    def yb(x): d = x - (HX1 + 0.055 - 0.36); return HY + 0.045 - (0.0 if d <= 0 else 0.36 * (1 - math.sqrt(max(0.0, 1 - (d / 0.36) ** 2)))) - (0.024 if hi else 0.0)
    for a, b in zip(X, X[1:]):
        for k in range(-ny_, ny_): t0, t1 = k / ny_, (k + 1) / ny_; A.poly([(x_, yb(x_) * t, bz(x_, yb(x_) * t) + 0.002) for x_, t in ((a, t0), (b, t0), (b, t1), (a, t1))], C['deck'], up)

def wheelhouse(A, G):
    """the wheelhouse: the after part white with two small panes a side, the door, the round front of five panes in wood over the teak skirt, the band under the thin roof"""
    hi = Q == 2; h = house(); by = bays(); W = C['white']; up = V((0, 0, 1)); f0 = set(A.bm.faces); c = dict(C, gasket=C['rubber'], leaf=C['teak'], lin=C['panel'])
    f0 = set(A.bm.faces) if hi else set()
    windows(A, G, h, by, W, C['panel'], C['edge'], C['glass'], hi, 0.30, None, nc=lambda i: 2, tight=hi)
    if hi:                                                      # (the panes' reveals are of wood, their rounded corners with them: white, they lit up between the frames seen from the helm)
        lt_, wd_ = (A.mi(C['panel']), A.mi(W)), A.mi(C['edge'])
        for f in A.bm.faces:
            if f in f0 or f.material_index not in lt_: continue
            m_ = f.calc_center_median(); d = max((m_ - h.P(i, 0.0, m_.z)).dot(h.nrm(i)) for i in range(h.n))
            if -h.t + 0.003 < d < -0.003: f.material_index = wd_
    for f in A.bm.faces:                                        # (the band over the panes, all round: the name stands there)
        if f not in f0 and len(f.verts) > 2:
            p = f.calc_center_median(); zs_f = [v.co.z for v in f.verts]
            if min(zs_f) > WH + 0.045 and max(zs_f) <= WR + 0.001 and f.material_index == A.mi(W): f.material_index = A.mi(C['band'])
    f1 = set(A.bm.faces); mould_roof(A, [(WX0, -WY), (SX, -WY)] + [(x, -y) for x, y in FP] + FP[::-1] + [(SX, WY), (WX0, WY)], WR, RH, 0.085, W, C['mast'], C['ceil'], over=0.125, r=[0.10, 0.4, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.4, 0.10], fine=hi, div=0.60 if hi else 0.0, rows=(0.80, 0.50, 0.20))
    if hi:
        for f in A.bm.faces:
            if f not in f1 and min(v.co.z for v in f.verts) > WR + RH - 0.035: f.normal_update(); f.normal.z < -0.2 and f.normal_flip()
    skirt(A)
    if not hi:
        I = [tuple(h.P(i, 0.0, ZWH, 0.060)[:2]) for i in range(h.n)]
        for a, b in zip(I, I[1:] + I[:1]): A.poly([(*a, WS - 0.1), (*b, WS - 0.1), (*b, WR), (*a, WR)], C['cabin'], (b[1] - a[1], -(b[0] - a[0]), 0))
        for i, w in [(i, w) for i in (0, 8) for w in by[i] if w[0] == 'door']: A.poly([h.P(i, u, z, 0.012) for u, z in ((w[1], w[3]), (w[2], w[3]), (w[2], w[4]), (w[1], w[4]))], C['teak'], h.nrm(i))
        return
    for i in range(h.n):
        for w in by[i]:
            if w[0] == 'win': wframe(A, h, i, w, rail=i in (0, 8, 9))
            else:
                door(A, G, h, i, w[1], w[2], w[3], w[4], c, handle=-1 if i == 0 else 1, pane=(0.52, 0.93), side=0.10, r=0.02); n = h.nrm(i); e = (h.P(i, w[2], 7.0) - h.P(i, w[1], 7.0)).normalized(); q = (h.P(i, w[1], w[3]) + h.P(i, w[2], w[3])) / 2; zd = bz(q.x, q.y) + 0.004
                obb(A, V((q.x, q.y, zd + 0.125)) + n * 0.13, e * 0.29, n * 0.115, up * 0.012, C['check'], 0.003); [obb(A, V((q.x, q.y, zd + 0.058)) + n * 0.13 + e * (k * 0.26), e * 0.004, n * 0.10, up * 0.060, W, 0.001) for k in (1, -1)]        # the step up from the boat deck
    # the white cornice under the roof, the posts between the panes left white, the drip list over the sides' panes
    p = h.P(0, 0.02, WR - 0.03); [sweep(A, [h.P(i, 0.25 if i == 0 else h.len(i) - 0.25, APZ[1] + 0.085, -0.010), h.P(i, 1.45 if i == 0 else h.len(i) - 1.45, APZ[1] + 0.085, -0.010)], 0.008, W, 5) for i in (0, 8)]
    K_ = [h.P(i, 0.0, WR - 0.040, -0.008) for i in range(h.n)]; sweep(A, [(K_[9] + K_[0]) / 2] + K_ + [(K_[9] + K_[0]) / 2], 0.014, C['band'], 6)
    # the grab rails: under the after panes, on the wall by the door
    for i, a, b in ((0, 0.20, 1.40), (8, h.len(8) - 1.40, h.len(8) - 0.20)):
        z = 7.72; sweep(A, bend([h.P(i, a, z - 0.03), h.P(i, a, z, -0.062), h.P(i, b, z, -0.062), h.P(i, b, z - 0.03)], 0.045, 4), 0.0125, W, 7); [lathe(A, h.P(i, u, z - 0.03), h.nrm(i), [(-0.002, 0.026), (0.006, 0.024)], W, 10) for u in (a, b)]
    # upright seams in the after part's plating, and its foot's bead on the boat deck
    for i in (0, 8):
        for u in (0.80, 1.52) if i == 0 else (h.len(8) - 0.80, h.len(8) - 1.52): F.seam(A, [h.P(i, u, z) for z in (BDZ + 0.02, 7.2, WR - 0.06)], lambda q, i=i: h.nrm(i), W, w=0.030, h=0.003)
    P = [V((SX - 0.02, -WY - 0.004, 0)), V((WX0 - 0.004, -WY - 0.004, 0)), V((WX0 - 0.004, WY + 0.004, 0)), V((SX - 0.02, WY + 0.004, 0))]; sweep(A, [V((q.x, q.y, bz(q.x, q.y) + 0.006)) for a, b in zip(P, P[1:]) for q in [a.lerp(b, k / 4) for k in range(5)]], 0.014, W, 6)

def leaf_door(A, c, e, out, w, h_, m, hinge=1, pane=None, r=0.045, G=None, frame=True, upv=None):
    """a flush weather door in its frame on a wall: c the opening's middle, e along the wall, out the way it faces; hinge: the side of its hinges along e; pane: (width, height, how far over the middle)"""
    up = V(upv) if upv else V((0, 0, 1)); c, e, out = V(c), V(e), V(out); s, al = C['steel'], C['alu']; R = lambda g, o: [c + e * a + up * q + out * o for a, q in rr(0, 0, w - 2 * g, h_ - 2 * g, r, 3)]; nout = lambda mid, cc: out + (mid - cc) * 0.3
    if frame: ring_strip(A, [R(-0.031, -0.012), R(-0.030, 0.004), R(-0.027, 0.008), R(-0.004, 0.008)], al, lambda mid: out + (mid - c) * 0.05); ring_strip(A, [R(-0.004, 0.008), R(-0.002, -0.004)], al, lambda mid: c - mid); ring_strip(A, [R(-0.0021, -0.003), R(0.014, -0.003)], C['rubber'], lambda mid: out)      # (and its gasket)
   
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

def chair(A, x, y, z, f, m, nc=3):
    """the skipper's leather chair: the foot plate, the post, the seat with its rolled edge, the high back with its head rest, two arms"""
    up = V((0, 0, 1)); f = V((f[0], f[1], 0)).normalized(); sd = V((-f.y, f.x, 0)); o = V((x, y, z)); s, bl = C['steel'], C['black']; at = lambda a, b, c: o + f * a + sd * b + up * c
    obb(A, at(0, 0, 0.008), f * 0.22, sd * 0.20, up * 0.008, bl, 0.003); lathe(A, at(0, 0, 0.016), up, [(0, 0.10), (0.03, 0.080), (0.05, 0.050), (0.30, 0.048), (0.31, 0.036), (0.52, 0.036)], bl, 14)
    R = lambda cx, l, w, h, r=0.09: [at(cx + a, b, h) for a, b in rr(0, 0, l, w, r, nc)]; F.loft(A, [R(0.0, 0.42, 0.44, 0.560), R(0.0, 0.50, 0.52, 0.600), R(0.0, 0.49, 0.51, 0.665), R(0.0, 0.42, 0.44, 0.690), R(0.0, 0.20, 0.22, 0.6915)], lambda i: m, cap0=True, cap1=True, out=lambda mid, cc: up if mid.z > z + 0.666 else mid - cc)
    tl = 0.20; e = (up - f * tl).normalized(); n = f * 1.0 + up * tl; b0 = at(-0.255, 0, 0.66); K = lambda w, h, c, d, r=0.09: [b0 + sd * a + e * (c + b) + n * d for a, b in rr(0, 0, w, h, r, nc)]
    for w, h, c, r in ((0.50, 0.52, 0.27, 0.12), (0.32, 0.17, 0.612, 0.07)): F.loft(A, [K(w * 0.80, h * 0.86, c, -0.055, r), K(w, h, c, -0.020, r), K(w * 0.97, h * 0.98, c, 0.035, r), K(w * 0.78, h * 0.84, c, 0.050, r), K(w * 0.40, h * 0.46, c, 0.040, r * 0.5)], lambda i: m, cap0=True, cap1=False, out=lambda mid, cc: n if (mid - b0).dot(n) > 0.036 else mid - cc); A.poly(K(w * 0.40, h * 0.46, c, 0.040, r * 0.5), m, n)
    for k in (1, -1): sweep(A, bend([at(-0.235, k * 0.285, 0.66), at(-0.250, k * 0.295, 0.885), at(0.10, k * 0.295, 0.875)], 0.05, 4), 0.012, bl, 8); a = at(-0.03, k * 0.295, 0.895); F.loft(A, [[a + f * (t * 0.17) + sd * b + up * c for b, c in rr(0, 0, 0.060 * q, 0.036 * q, 0.014 * q, 2)] for t, q in ((-1.0, 0.6), (-0.94, 1.0), (0.94, 1.0), (1.0, 0.6))], lambda i: m, cap0=True, cap1=True)

def wood_top(A, T, z, m, t=0.022):
    """a counter's top over the corners T, its edge a rounded list of dark wood"""
    for zz, d in ((z, 1), (z - t, -1)): A.poly([(x, y, zz) for x, y in T], m, (0, 0, d))
    c = (sum(p[0] for p in T) / len(T), sum(p[1] for p in T) / len(T))
    for a, b in zip(T, T[1:] + T[:1]): n = V((b[1] - a[1], a[0] - b[0], 0)); n = n if n.x * ((a[0] + b[0]) / 2 - c[0]) + n.y * ((a[1] + b[1]) / 2 - c[1]) > 0 else -n; A.poly([(a[0], a[1], z - t), (b[0], b[1], z - t), (b[0], b[1], z), (a[0], a[1], z)], C['edge'], n)


# ---------- the helm: the big spoked wheel to port of the middle, the white counter round the front, the varnished desk with the levers (the photographs from inside) ----------
SKIP = (8.64, 0.62); SEAT = (8.52, -0.42)                       # where the skipper stands at the wheel; the chair by the levers
EYE_H = 1.66; HP, FOV = -0.30, 60                               # his eyes over the sole; the view from the wheel: how far down, how wide
WHEEL_R = 0.345
CTZ, DKZ = ZWH + 0.850, ZWH + 0.955                             # the counter's top, the desk's
def wheel_c(): return V((9.030, 0.620, ZWH + 0.745))
def fin(y, d=0.075): return front_x(y, d)                       # the front's inside at y
SCRN = [((9.560, 1.085, CTZ + 0.165), 0.165, 0.135), ((9.690, 0.205, WR - 0.125), 0.085, 0.060), ((9.655, -0.405, WR - 0.135), 0.125, 0.082), ((9.560, -0.835, CTZ + 0.265), 0.140, 0.095)]      # the old chart screen to port, the two hung under the roof, the sounder to starboard on the desk
def scr_at(k):
    c, w, h = SCRN[k]; c = V(c); eye = V((SKIP[0], SKIP[1], ZWH + EYE_H - 0.05)); f = eye - c; f.z *= 0.6; f = f.normalized(); r = f.cross(V((0, 0, 1))).normalized(); u = r.cross(f).normalized(); return c, f, u if u.z > 0 else -u, w, h
def plot_face(o): c, f, u, w, h = scr_at(0); return face(c + u * 0.008, f, u, w - 0.016, h - 0.022, o)
def vhf_c(): return V((9.580, -0.095, WR - 0.105)), V((-0.90, 0.38, -0.20)).normalized()      # (within the skipper's reach from the wheel, vessel3d.test.mjs: 1.3 m)
def vhf_up(): _, f = vhf_c(); return f.cross(V((0, 0, 1)).cross(f))
def vhf_face(o): c, f = vhf_c(); return face(c, f, vhf_up(), 0.043, 0.020, o)
def screen(A, k, m_screen):
    """a flat screen: the case with its rounded edge, the pane, its foot on the desk or its arm from the roof"""
    c, f, u, w, h = scr_at(k); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.014, 3)]; F.loft(A, [R(0.030, -0.055), R(0.012, -0.036), R(0.002, -0.026), R(0.0, -0.006), R(0.002, 0.0), R(0.006, 0.003)], lambda i: C['bezel'] if k in (0, 3) else C['black'], cap0=True, cap1=True); A.poly(face(c + u * 0.008, f, u, w - 0.016, h - 0.022, 0.0050), m_screen, f)
    [lathe(A, c + r * (w - 0.03 - 0.016 * j) - u * (h - 0.0075) + f * 0.003, f, [(0, 0.0032), (0.0012, 0.0028)], C['lampG'] if j == 0 else C['switch'], 6) for j in range(4)]
    b = c - f * 0.045
    if k in (0, 3): zt = CTZ if k == 0 else DKZ; q = V((b.x, b.y, zt)); fh = V((f.x, f.y, 0)).normalized(); sweep(A, [b, q + V((0, 0, 0.012))], 0.02, C['black'], prof=[(-0.030, -0.008), (0.030, -0.008), (0.030, 0.008), (-0.030, 0.008)], up=fh); obb(A, q + V((0, 0, 0.006)), fh * 0.075, fh.cross(V((0, 0, 1))) * 0.10, V((0, 0, 0.006)), C['black'], 0.002)
    else: t = V((b.x + 0.03, b.y, WR - 0.003)); sweep(A, [b, V((t.x, t.y, b.z + 0.03)), t], 0.011, C['black'], 7); lathe(A, t, (0, 0, -1), [(0, 0.038), (0.006, 0.036), (0.010, 0.013)], C['black'], 12)

def big_wheel(A, c, ax, R, n=8, turn=0.2):
    """the old steering wheel: the thick turned rim with its brass ring let in, eight turned spokes out to their handles, the domed steel hub"""
    s, u, d = frame_of(ax); w = C['wheel']; ring = lambda r, o, k=48: [c + d * o + (s * math.cos(2 * math.pi * i / k) + u * math.sin(2 * math.pi * i / k)) * r for i in range(k)]
    sweep(A, ring(R, 0), 0.03, w, closed=True, prof=[(-0.034, -0.018), (-0.036, 0.010), (-0.026, 0.022), (0.026, 0.022), (0.036, 0.010), (0.034, -0.018), (0.018, -0.026), (-0.018, -0.026)], up=ax); sweep(A, ring(R - 0.004, 0.0195), 0.01, C['brass'], closed=True, prof=[(-0.013, 0.0), (-0.012, 0.005), (0.012, 0.005), (0.013, 0.0)], up=ax)
    for k in range(n):
        a = turn + 2 * math.pi * k / n; e = s * math.cos(a) + u * math.sin(a)
        lathe(A, c, e, [(0.040, 0.020), (0.075, 0.020), (0.090, 0.026), (0.105, 0.017), (R * 0.42, 0.024), (R * 0.56, 0.017), (R * 0.66, 0.025), (R * 0.74, 0.017), (R - 0.036, 0.019), (R + 0.036, 0.016), (R + 0.050, 0.021), (R + 0.062, 0.015), (R + 0.110, 0.021), (R + 0.150, 0.017), (R + 0.166, 0.008)], w, 10); lathe(A, c + e * (R - 0.004) + d * 0.0245, d, [(0, 0.006), (0.002, 0.005)], C['steel'], 6)
    lathe(A, c, d, [(-0.040, 0.050), (-0.030, 0.072), (0.026, 0.072), (0.030, 0.060), (0.044, 0.052), (0.056, 0.034), (0.061, 0.004)], [w, w, C['steel'], C['steel'], C['steel'], C['steel']], 22)

def helm(A, G):
    """the counter and the desk with what stands on them; what is under them; the wheel on its turquoise steering gear"""
    if Q < 2: return
    z0 = ZWH; w, e_, pn = C['wood'], C['edge'], C['panel']; up = V((0, 0, 1)); aft = V((-1, 0, 0))
    # the white counter, its varnished edge: round the front from the port side to the desk
    YS = [1.60, 1.40, 1.161, 0.95, 0.75, 0.55, 0.403, 0.30]; xa = lambda y: interp([(0.30, 9.300), (0.95, 9.300), (1.20, 9.120), (1.60, 8.960)], y); zt = CTZ
    for a, b in zip(YS, YS[1:]):
        A.poly([(xa(a), a, zt), (fin(a), a, zt), (fin(b), b, zt), (xa(b), b, zt)], pn, up); A.poly([(xa(a), a, zt - 0.05), (fin(a), a, zt - 0.05), (fin(b), b, zt - 0.05), (xa(b), b, zt - 0.05)], pn, -up)
    sweep(A, [V((xa(y) - 0.004, y, zt - 0.022)) for y in YS], 0.02, e_, prof=[(-0.010, -0.028), (0.010, -0.028), (0.012, 0.018), (0.006, 0.0235), (-0.006, 0.0235), (-0.012, 0.018)], up=up)
    # the desk, higher, its corner cut off to port, the thick edge, the round grab bar before it
    D_ = [(9.310, 0.300), (9.180, 0.170), (9.180, -1.020), (9.040, -1.300), (9.040, -1.560)]; zd = DKZ; YD = [0.300, 0.170, 0.0, -0.403, -0.80, -1.020, -1.161, -1.300, -1.560]; xd = lambda y: interp([(-1.560, 9.040), (-1.300, 9.040), (-1.020, 9.180), (0.170, 9.180), (0.300, 9.310)], y)
    for a, b in zip(YD, YD[1:]):
        A.poly([(xd(a), a, zd), (fin(a), a, zd), (fin(b), b, zd), (xd(b), b, zd)], w, up); nn = V((-(a - b), xd(a) - xd(b), 0)); A.poly([(xd(a) + 0.03, a, z0), (xd(b) + 0.03, b, z0), (xd(b) + 0.03, b, zd - 0.12), (xd(a) + 0.03, a, zd - 0.12)], pn, nn); A.poly([(xd(a), a, zd - 0.12), (xd(b), b, zd - 0.12), (fin(b), b, zd - 0.12), (fin(a), a, zd - 0.12)], e_, -up)
    A.poly([(9.310, 0.300, z0), (fin(0.30), 0.300, z0), (fin(0.30), 0.300, zd), (9.310, 0.300, zd)], pn, (0, 1, 0)); sweep(A, [V((x - 0.002, y, zd - 0.060)) for x, y in D_], 0.02, e_, prof=[(-0.012, -0.060), (0.012, -0.060), (0.016, 0.044), (0.008, 0.0615), (-0.008, 0.0615), (-0.016, 0.044)], up=up)
    sweep(A, [V((9.120, 0.06, zd - 0.018)), V((9.118, -0.45, zd - 0.016)), V((9.120, -0.96, zd - 0.018))], 0.026, C['wheel'], 12); [obb(A, (9.150, y, zd - 0.030), (0.034, 0, 0), (0, 0.014, 0), (0, 0, 0.014), C['steel'], 0.004) for y in (-0.04, -0.86)]
    # on it: the three levers on their aluminium housings, red, black, black; the round gauges let into the wood in brass rings; the plate with its two lamps; the thruster's drum
    for y, a, m in ((0.075, 1.95, 'red'), (-0.045, 1.28, 'black'), (-0.250, 1.10, 'black')):
        c = V((9.420, y, zd)); X = lambda z, l: [c + V((x_, k * 0.049, z)) for x_, k in ((-l, -1), (l, -1), (l, 1), (-l, 1))]; F.loft(A, [X(0.0, 0.078), X(0.045, 0.078), X(0.082, 0.062), X(0.104, 0.036), X(0.112, 0.012)], lambda i: C['alu'], cap0=False, cap1=True); obb(A, c + V((-0.050, 0, 0.099)), (0.010, 0, 0.007), (0, 0.016, 0), (-0.001, 0, 0.0015), C['board'], 0.0005)
        k = -1 if y > 0 else 1; p = c + V((0, k * -0.052, 0.060)); d = V((-math.cos(a), 0, math.sin(a))); lathe(A, p, (0, -k, 0), [(0, 0.024), (0.006, 0.024), (0.010, 0.016)], C['steel'], 12); q = p + V((0, -k * 0.012, 0)); t = q + d * 0.185 + V((0, -k * 0.030, 0)); sweep(A, bend([q, q + d * 0.085 + V((0, -k * 0.006, 0)), t], 0.05, 4), 0.0075, C['steel'], 8); lathe(A, t - d * 0.004, d, [(0, 0.008), (0.006, 0.021), (0.022, 0.029), (0.038, 0.027), (0.050, 0.016), (0.055, 0.003)], C[m], 14)
    for y, x, R in ((-0.455, 9.545, 0.045), (-0.605, 9.545, 0.045), (-0.745, 9.555, 0.030), (-0.470, 9.330, 0.055)): lathe(A, (x, y, zd - 0.001), up, [(0, R + 0.018), (0.003, R + 0.017), (0.004, R + 0.003)], C['brass'], 22); gauge(A, V((x, y, zd + 0.001)), up, V((1, 0, 0)), R, C, 120 - 400 * abs(y + 0.6), 7)
    obb(A, (9.320, -0.690, zd + 0.004), (0.060, 0, 0), (0, 0.085, 0), up * 0.004, C['black'], 0.002); [lathe(A, (9.335, y, zd + 0.008), up, [(0, 0.014), (0.004, 0.013), (0.008, 0.009)], [C['board'], C['lampR'], C['lampR']], 12) for y in (-0.655, -0.715)]; c = V((9.420, -1.060, zd)); lathe(A, c, up, [(0, 0.082), (0.020, 0.080), (0.024, 0.066), (0.070, 0.062), (0.082, 0.046), (0.088, 0.020)], [e_, e_, C['black'], C['black'], C['black']], 22); sweep(A, bend([c + up * 0.086, c + V((-0.012, 0.0, 0.115)), c + V((-0.030, -0.045, 0.118))], 0.014, 3), 0.006, C['steel'], 7); lathe(A, c + V((-0.030, -0.045, 0.118)), (-0.4, -0.8, 0.3), [(0, 0.006), (0.006, 0.015), (0.020, 0.018), (0.030, 0.006)], C['black'], 12)
    # the compass between its two green posts on their blocks of teak, right before the wheel
    cc = V((9.560, 0.620, zt + 0.135))
    for k in (1, -1): b = V((cc.x, cc.y + k * 0.155, zt)); F.loft(A, [[b + V((x, y, z)) for x, y in rr(0, 0, l, m, 0.004, 1)] for z, l, m in ((0.0, 0.150, 0.110), (0.030, 0.130, 0.090), (0.034, 0.120, 0.080))], lambda i: e_, cap0=False, cap1=True); lathe(A, b + up * 0.034, up, [(0, 0.036), (0.008, 0.034), (0.014, 0.018), (0.060, 0.012), (0.110, 0.013), (0.122, 0.018), (0.128, 0.008)], C['verdi'], 12); sweep(A, [b + up * 0.137, V((cc.x, cc.y + k * 0.095, zt + 0.137))], 0.006, C['brass'], 6)
    lathe(A, cc - up * 0.085, up, [(0, 0.016), (0.004, 0.030), (0.030, 0.034), (0.034, 0.058), (0.062, 0.082), (0.080, 0.088), (0.084, 0.100), (0.096, 0.100), (0.100, 0.092), (0.094, 0.084)], [C['black'], C['black'], C['alu'], C['alu'], C['alu'], C['alu'], C['steel'], C['steel'], C['steel']], 26, caps=False); lathe(A, cc + up * 0.008, up, [(0, 0.085), (0.0005, 0.002)], C['dial'], 24)
    for i in range(24): a = 2 * math.pi * i / 24; o = V((math.cos(a), math.sin(a), 0)); t = V((-o.y, o.x, 0)); l = 0.022 if i % 6 == 0 else 0.010; A.poly([cc + up * 0.0092 + o * r_ + t * q for r_, q in ((0.080, -0.0014), (0.080, 0.0014), (0.080 - l, 0.0014), (0.080 - l, -0.0014))], C['needle'], up)
    A.poly([cc + up * 0.0094 + V(q) for q in ((0.055, 0, 0), (0.0, 0.007, 0), (-0.055, 0, 0), (0.0, -0.007, 0))], C['red'], up)
    screen(A, 0, C['screen']); screen(A, 1, C['screen']); screen(A, 2, C['screen']); screen(A, 3, C['screen'])
    c = V((9.300, 1.300, zt)); f = V((-0.75, -0.45, 0)).normalized(); s2 = up.cross(f); obb(A, c + up * 0.006, f * 0.085, s2 * 0.135, up * 0.006, C['black'], 0.003); e2 = (up * 0.95 - f * 0.31).normalized(); obb(A, c - f * 0.098 + e2 * 0.095, s2 * 0.135, e2 * 0.092, f * 0.004 + up * 0.0012, C['black'], 0.002); A.poly([c - f * 0.0915 + e2 * (0.095 + b) + s2 * a for a, b in ((-0.125, -0.082), (0.125, -0.082), (0.125, 0.082), (-0.125, 0.082))], C['chart'], f)      # a tablet in its case, the chart on it
    # under the counter: the steering gear in its turquoise pedestal behind the wheel, the shelf's shadow, the autopilot's panel and the cupboard under the desk
    wc = wheel_c(); ax = V((-1.0, 0, 0.055)).normalized(); F.loft(A, [[(x, y, z0 + z) for x, y in rr(9.330, 0.620, l, m, 0.05, 3)] for z, l, m in ((0.0, 0.300, 0.300), (0.05, 0.280, 0.270), (0.10, 0.230, 0.220), (0.60, 0.220, 0.210), (0.70, 0.270, 0.250), (0.82, 0.240, 0.220))], lambda i: C['turk'], cap0=False, cap1=True); lathe(A, wc - ax * 0.24, ax, [(0, 0.090), (0.05, 0.088), (0.07, 0.050), (0.23, 0.045)], C['turk'], 16)
    for a, b in zip(YS, YS[1:]): A.poly([(fin(a) - 0.01, a, z0), (fin(b) - 0.01, b, z0), (fin(b) - 0.01, b, zt - 0.05), (fin(a) - 0.01, a, zt - 0.05)], C['inner'], aft)
    big_wheel(A, wc, ax, WHEEL_R)
    p = V((9.2085, -0.480, z0 + 0.560)); obb(A, p, (0.004, 0, 0), (0, 0.170, 0), (0, 0, 0.090), C['black'], 0.003); q = p + aft * 0.0045
    for y, z, dy, dz, m in [(0.115, 0.055, 0.022, 0.014, 'red'), (0.030, 0.050, 0.045, 0.014, 'dial'), (-0.105, 0.050, 0.048, 0.016, 'dial'), (0.125, -0.055, 0.030, 0.012, 'red')] + [(0.140 - 0.036 * (i % 7), 0.012 - 0.030 * (i // 7), 0.013, 0.010, 'blue') for i in range(12)] + [(-0.075, -0.052, 0.010, 0.010, 'red'), (-0.130, -0.052, 0.011, 0.011, 'lampG')]: obb(A, q + V((0, y, z)), (0.0012, 0, 0), (0, dy, 0), (0, 0, dz), C[m], 0.0005)
    [sweep(A, [(9.2105, y, z0 + 0.02), (9.2105, y, zd - 0.13)], 0.004, e_, 4) for y in (0.02, -0.98)]; lathe(A, (9.2090, -0.90, z0 + 0.35), aft, [(0, 0.012), (0.012, 0.010), (0.022, 0.016), (0.030, 0.012)], C['brass'], 10)
    # the radio under the roof, its microphone, the cables along the corner, the brass lamp over the counter
    vc, vf = vhf_c(); vhf_set(A, vc, vf, vhf_up(), C, 0.088, 0.034, 0.062, hang=WR - 0.002, mic=-1); A.poly(face(vc, vf, vhf_up(), 0.043, 0.020, 0.0762), C['screen'], vf)
    for k in range(3): sweep(A, bend([(9.05 - 0.02 * k, 1.60 - 0.012 * k, z0 + 0.86), (9.06 - 0.02 * k, 1.60 - 0.012 * k, WR - 0.07), (8.72, 1.63 - 0.012 * k, WR - 0.045 - 0.015 * k)], 0.08, 5), 0.0055, C['board'] if k != 1 else C['black'], 5)

def room(A, G):
    """the room itself: the sole, the wood round the panes is wframe()'s; the lists under the roof, the chair, the bulkhead to the room abaft with its panel for the lanterns, the bunk and the table there"""
    if not Q: return
    z0 = ZWH; h = house(); I = h.inner(); up = V((0, 0, 1)); fwd = V((1, 0, 0)); pn, e_ = C['panel'], C['edge']; XB = 7.86
    A.poly([(x, y, z0) for x, y in I], C['sole'], up)
    if Q == 1:
        for x0, x1, y0, y1, za, zb, m in ((9.20, 9.70, -1.10, 0.30, 0.002, 0.95, pn), (9.30, 9.70, 0.30, 1.15, 0.002, 0.85, pn), (8.98, 9.06, 0.28, 0.96, 0.40, 1.10, C['wheel']), (SEAT[0] - 0.24, SEAT[0] + 0.24, SEAT[1] - 0.25, SEAT[1] + 0.25, 0.10, 0.68, C['cush']), (SEAT[0] - 0.33, SEAT[0] - 0.24, SEAT[1] - 0.25, SEAT[1] + 0.25, 0.66, 1.35, C['cush']), (6.45, 7.05, -1.65, 1.65, 0.002, 0.45, pn), (XB - 0.02, XB + 0.02, -1.68, 0.20, 0.002, 2.18, pn), (XB - 0.02, XB + 0.02, 0.95, 1.68, 0.002, 2.18, pn)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m, 0)
        return
    chair(A, SEAT[0], SEAT[1], z0, (1, 0), C['tarp'])
    F.loft(A, [[(x, y, z0 + dz) for x, y in rr(8.55, 0.10, 1.05 - g, 2.30 - g, 0.04, 2)] for dz, g in ((0.001, 0.0), (0.008, 0.008))], lambda i: C['rubber'], cap0=False, cap1=True)
    # the bulkhead and its doorway
    for y0, y1, za in ((-1.69, 0.20, z0), (0.95, 1.69, z0), (0.20, 0.95, z0 + 1.92)): [A.poly([(XB + k * 0.02, y0, za), (XB + k * 0.02, y1, za), (XB + k * 0.02, y1, WR - 0.003), (XB + k * 0.02, y0, WR - 0.003)], pn, (k, 0, 0)) for k in (1, -1)]
    R = lambda g, o: [V((XB + o, y, z)) for y, z in ((0.20 - g, z0), (0.95 + g, z0), (0.95 + g, z0 + 1.92 + g), (0.20 - g, z0 + 1.92 + g))]; R = lambda g, o: [V((XB + o, y, z)) for y, z in ((0.20 - g, z0 + 0.002), (0.95 + g, z0 + 0.002), (0.95 + g, z0 + 1.92 + g), (0.20 - g, z0 + 1.92 + g))]; ring_strip(A, [R(0.0, -0.034), R(0.0, 0.034), R(0.055, 0.034), R(0.055, 0.019)], e_, lambda mid: V((0, 0.575 - mid.y, z0 + 0.9 - mid.z)) if abs(mid.x - XB) < 0.01 else fwd if mid.x > XB + 0.030 else V((0, mid.y - 0.575, mid.z - z0 - 0.9)))
    # the grey panel for the lanterns on it: the ship's outline with its lamps, the fuses, the switch
    p = V((XB + 0.022, -0.90, z0 + 1.45)); obb(A, p + fwd * 0.03, fwd * 0.03, (0, 0.21, 0), up * 0.20, C['galv'], 0.006); q = p + fwd * 0.0605; obb(A, q + V((0, 0.02, 0.03)), (0.0015, 0, 0), (0, 0.050, 0), up * 0.125, C['black'], 0.001); O = [(0.0, 0.110), (0.030, 0.060), (0.034, 0.0), (0.026, -0.060), (-0.026, -0.060), (-0.034, 0.0), (-0.030, 0.060)]; sweep(A, [q + V((0.002, 0.02 + a, 0.04 + b)) for a, b in O], 0.0016, C['board'], 4, closed=True); [lathe(A, q + V((0.0015, 0.02 + a, 0.04 + b)), fwd, [(0, 0.006), (0.004, 0.005)], C['lampR'] if k % 3 else C['lampG'], 8) for k, (a, b) in enumerate(((0.0, 0.088), (0.018, 0.030), (-0.018, 0.030), (0.0, -0.045)))]
    [lathe(A, q + V((0, 0.105 + 0.045 * (k % 2), 0.13 - 0.045 * (k // 2))), fwd, [(0, 0.015), (0.010, 0.014), (0.016, 0.010)], C['black'], 10) for k in range(12)]; [obb(A, q + V((0.004, -0.085, 0.10 - 0.030 * k)), (0.005, 0, 0), (0, 0.010, 0), up * 0.011, C['board'], 0.002) for k in range(6)]; lathe(A, q + V((0, -0.11, -0.13)), fwd, [(0, 0.032), (0.004, 0.030), (0.012, 0.018), (0.024, 0.014)], C['black'], 14)
    # abaft it: the bunk along the after wall with its red cover, the table, the shelf with books
    rbox(A, 6.42, 7.06, -1.66, 1.66, z0 + 0.002, z0 + 0.36, pn, 0.004); F.loft(A, [[(x, y, z0 + 0.36 + dz) for x, y in rr(6.735, 0.0, 0.62 - g, 3.28 - g, 0.05, 3)] for dz, g in ((0.001, 0.02), (0.015, 0.0), (0.10, 0.0), (0.12, 0.03), (0.126, 0.10))], lambda i: C['blue'], cap0=False, cap1=True); rbox(A, 7.35, 7.80, -1.66, -0.70, z0 + 0.70, z0 + 0.73, C['wood'], 0.004); rbox(A, 7.40, 7.44, -0.78, -0.74, z0, z0 + 0.70, C['wood'], 0.003)
    # the lists of teak: under the roof along the walls and over the panes, across the deckhead
    K_ = [h.P(i, 0.0, WR - 0.016, 0.070) for i in range(h.n)]; sweep(A, [(K_[9] + K_[0]) / 2] + K_ + [(K_[9] + K_[0]) / 2], 0.018, e_, prof=[(-0.014, -0.012), (0.014, -0.012), (0.014, 0.012), (-0.014, 0.012)], up=up)
    for z in (WS - 0.075, WH + 0.085): P = [h.P(1, 0.0, z, 0.066)] + [h.P(i, h.len(i), z, 0.066) for i in range(1, 8)]; sweep(A, P, 0.012, e_, prof=[(-0.008, -0.018), (0.008, -0.018), (0.008, 0.018), (-0.008, 0.018)], up=up)
    for y in (0.95, -0.95): sweep(A, [(XB + 0.03, y, WR - 0.006), (fin(y, 0.09), y, WR - 0.006)], 0.012, e_, prof=[(-0.008, -0.030), (0.008, -0.030), (0.008, 0.030), (-0.008, 0.030)], up=up)
    lathe(A, (8.70, 0.0, WR - 0.002), (0, 0, -1), [(0, 0.085), (0.016, 0.085), (0.030, 0.070), (0.040, 0.034), (0.041, 0.004)], [C['brass'], C['lens'], C['lens'], C['lens']], 20)


# ---------- on the boat deck: the rail round it, the funnel, the cowl vents, the davit, the lockers, the raft cradles, the ladder down aft (the photographs) ----------
FUN = (5.66, 0.0, 0.405, 0.330); FUNT = 9.42                    # the funnel: x, y, half its length and half its breadth; its top
BLAD = (1.20, 1.75)                                             # the ladder up from the after deck, to port: y from, to
RAFTS = [(5.05, 1.95), (5.05, -1.95)]
DAV = (4.86, -0.98)                                             # the davit's foot
def tube_rail_(A, P, h, step=1.05, mids=(0.34, 0.66), r=0.0175, down=(True, True), m='white'):
    """a rail of white pipe over the line P on the deck: the top length, its lower ones, posts at most step apart, their feet"""
    hi = Q == 2; up = V((0, 0, 1)); T = [p + up * h for p in P]; pts = ([P[0]] if down[0] else []) + T + ([P[-1]] if down[1] else []); sweep(A, bend(pts, 0.10, 4) if hi else pts, r, C[m], 8 if hi else 3)
    if not Q: return
    for f in mids if hi else (0.5,): sweep(A, bend([p + up * (h * f) for p in P], 0.10, 3) if hi else [p + up * (h * f) for p in P], r * 0.72, C[m], 6 if hi else 3)
    F_ = [] if not down[0] else [P[0]]
    for a, b in zip(P, P[1:]):
        l = (b - a).length; n = max(1, round(l / step)); F_ += [a.lerp(b, k / n) for k in range(1, n)]
        if (b - a).length > 0.4 and b is not P[-1]: pass
    if down[1]: F_.append(P[-1])
    for q in F_:
        if hi and q not in (P[0], P[-1]): sweep(A, [q, q + up * h], r * 0.90, C[m], 7)
        elif not hi and q not in (P[0], P[-1]): sweep(A, [q, q + up * h], r * 0.9, C[m], 3)
        if hi: lathe(A, q + up * 0.002, up, [(0, 0.038), (0.006, 0.036), (0.010, 0.020)], C[m], 10, caps=False)
def cowl(A, x, y, z, h, r, R, m, d=(1, 0)):
    """a cowl vent: the pipe on its flange, the bell turned toward d, its inside red"""
    up = V((0, 0, 1)); d = V((d[0], d[1], 0)).normalized(); s = up.cross(d); b = V((x, y, z)); n = 16 if Q == 2 else 7; hi = Q == 2
    ring = lambda c, ax, r_, sq=1.0: [c + s * (math.cos(2 * math.pi * k / n) * r_) + ax.cross(s) * (math.sin(2 * math.pi * k / n) * r_ * sq) for k in range(n)]
    if hi: lathe(A, b, up, [(0, r + 0.045), (0.010, r + 0.043), (0.014, r)], C['white'], 18, caps=False)
    R_ = [ring(b, up, r), ring(b + up * (h - R * 0.9), up, r)]; c0 = b + up * (h - R * 0.9)
    for t, r_, f, u_ in ((0.30, 1.06, 0.03, 0.30), (0.62, 1.22, 0.14, 0.62), (0.88, 1.48, 0.34, 0.85), (1.0, 1.0, 0.62, 0.95)): a = t * math.pi / 2; ax = up * math.cos(a) + d * math.sin(a); R_.append(ring(c0 + d * (R * f * 1.1) + up * (R * u_), ax, r * r_ if t < 1 else R))
    F.loft(A, R_, lambda i: C[m], cap0=False, cap1=False, out=lambda mid, cc: mid - cc)
    if hi: L_ = R_[-1]; cc = sum(L_, V()) / n; ring_strip(A, [L_, [cc + (p - cc) * 0.96 + d * 0.012 for p in L_], [cc + (p - cc) * 0.90 + d * 0.004 for p in L_], [cc + (p - cc) * 0.70 - d * (R * 0.26) for p in L_]], None, lambda mid: d + (cc - mid) * 0.5, lambda i: C[m] if i < 2 else C['red']); A.poly([cc + (p - cc) * 0.70 - d * (R * 0.26) for p in L_], C['cabin'], d)
    else: A.poly(R_[-1], C['red'], d)
def boatdeck(A, G):
    """what stands on the boat deck"""
    hi = Q == 2; W = C['white']; up = V((0, 0, 1)); s, g_ = C['steel'], C['galv']; zb = lambda x, y, o=0.0: V((x, y, bz(x, y) + 0.004 + o)); yr = HY - 0.035
    # the rail: from the skirt round the forward corners, aft along the sides, across aft to the ladder's gap
    for sg in (1, -1):
        ye = BLAD[1] + 0.06 if sg > 0 else -BLAD[0] + 0.06; P = [zb(9.560, sg * 1.52), zb(9.560, sg * (yr - 0.14)), zb(9.440, sg * yr), zb(4.09, sg * yr), zb(4.03, sg * (yr - 0.06)), zb(4.03, sg * ye)]
        tube_rail_(A, P, 0.95)
    if hi:                                                      # (a short chain across the ladder's gap)
        F.whip and sweep(A, [zb(4.03, BLAD[1] + 0.06, 0.90 - 0.09 * math.sin(math.pi * k / 8)) + V((0, -(BLAD[1] - BLAD[0] + 0.12) * k / 8, 0)) for k in range(9)], 0.007, g_, 5)
    # the ladder up from the after deck, leaning against the edge
    xl = HX0 - 0.10; yl0, yl1 = BLAD[0] + 0.07, BLAD[1] - 0.07; zt = bz(HX0, 1.5) + 0.90; xf = HX0 - 0.46; zf = sdeck(xf, 1.47)
    for y in (yl0, yl1):
        P = [V((xf, y, zf)), V((xl, y, bz(HX0, y) + 0.05)), V((xl + 0.02, y, zt)), V((HX0 + 0.12, y, zt - 0.05)), V((HX0 + 0.12, y, bz(HX0, y)))]; sweep(A, bend(P, 0.10, 4) if hi else P, 0.0185, W, 8 if hi else 3)
        if hi: foot(A, P[0] + up * 0.003, 0.036, W); foot(A, P[-1] + up * 0.004, 0.036, W)
    n = 6
    for k in range(n) if Q else ():
        t = (k + 0.75) / n; z = lerp(zf, bz(HX0, 1.5) + 0.05, t); x = lerp(xf, xl, t)
        if hi: obb(A, (x, (yl0 + yl1) / 2, z), (0.045, 0, 0), (0, (yl1 - yl0) / 2, 0), (0, 0, 0.010), W, 0.004)
        else: A.poly([(x - 0.05, yl0, z), (x + 0.05, yl0, z), (x + 0.05, yl1, z), (x - 0.05, yl1, z)], W, up)
    # the funnel: an oval casing, ochre, its top band in the hull's colour, a lip, the pipes up through its top, a ladder of rungs aft
    x0, y0, a_, b_ = FUN; el = lambda z, g=0.0, n_=(28 if hi else 10 if Q else 6): [V((x0 - 0.018 * (z - BDZ) + (a_ + g) * math.copysign(abs(math.cos(2 * math.pi * k / n_)) ** 0.86, math.cos(2 * math.pi * k / n_)), y0 + (b_ + g) * math.copysign(abs(math.sin(2 * math.pi * k / n_)) ** 0.86, math.sin(2 * math.pi * k / n_)), z)) for k in range(n_)]; zf = bz(x0) - 0.01; o_ = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0))
    F.loft(A, [el(zf), el(7.4), el(8.35), el(FUNT - 0.24)], lambda i: C['ocher'], cap0=False, cap1=False, out=o_); F.loft(A, [el(FUNT - 0.24, 0.002), el(FUNT - 0.235, 0.008), el(FUNT - 0.02, 0.008)] if hi else [el(FUNT - 0.24), el(FUNT - 0.02)], lambda i: C['hull'], cap0=False, cap1=False, out=o_)
    if hi:
        ring_strip(A, [el(FUNT - 0.02, 0.008), el(FUNT - 0.016, 0.022), el(FUNT - 0.002, 0.024), el(FUNT, 0.004), el(FUNT - 0.05, -0.012)], C['hull'], lambda mid: V((mid.x - x0, mid.y - y0, 0)).normalized() + up * 0.8 if mid.z > FUNT - 0.02 else V((x0 - mid.x, y0 - mid.y, 0))); A.poly(el(FUNT - 0.05, -0.012), C['iron'], up); lathe(A, zb(x0, y0), up, [(0, 0.0), (0.001, 0.001)], W, 6, caps=False)
        ring_strip(A, [el(zf + 0.008, 0.045), el(zf + 0.020, 0.043), el(zf + 0.024, 0.0)], W, lambda mid: V((mid.x - x0, mid.y - y0, 0)).normalized() * 0.5 + up)
        for z in (7.42, 8.40): ring_strip(A, [el(z - 0.018, 0.0), el(z - 0.014, 0.006), el(z + 0.014, 0.006), el(z + 0.018, 0.0)], C['ocher'], lambda mid: V((mid.x - x0, mid.y - y0, 0)))
        xr = lambda z: x0 - 0.018 * (z - BDZ) - a_
        for k in range(8): z = 6.85 + 0.30 * k; sweep(A, bend([V((xr(z) + 0.01, -0.13, z)), V((xr(z) - 0.10, -0.13, z)), V((xr(z) - 0.10, 0.13, z)), V((xr(z) + 0.01, 0.13, z))], 0.03, 3), 0.0095, C['ocher'], 6)
        louvre(A, V((x0 - 0.018 * 0.9 + 0.02, b_ + 0.003, 7.05)), (0, 1, 0), (1, 0, 0), 0.34, 0.30, C['ocher'], C['black'], 6)
        for (dx, dy, r, t) in ((0.05, 0.0, 0.082, 0.62), (-0.18, 0.12, 0.034, 0.30), (-0.18, -0.12, 0.027, 0.22)): p = V((x0 - 0.05 + dx, dy, FUNT - 0.06)); lathe(A, p, up, [(0, r + 0.014), (0.02, r + 0.012), (0.024, r), (t, r), (t, r - 0.010), (t - 0.08, r - 0.012)], [C['iron']] * 4 + [C['black']], 18, caps=False); A.poly([p + up * (t - 0.08) + V((a, b, 0)) for a, b in circle(r - 0.012, 14)], C['black'], up)
        p = V((x0, 0.0, FUNT + 0.60)); lathe(A, V((x0, 0, FUNT + 0.56 - 0.06)) + V((-0.05 + 0.05, 0, 0)), up, [(0.0, 0.094), (0.006, 0.098), (0.030, 0.098), (0.036, 0.084)], g_, 18, caps=False)
    elif Q: A.poly(el(FUNT - 0.02), C['iron'], up); sweep(A, [V((x0, 0, FUNT - 0.03)), V((x0, 0, FUNT + 0.5))], 0.08, C['iron'], 6)
    else: A.poly(el(FUNT - 0.02), C['iron'], up)
    # the cowl vents: the big one in ochre to the engine room, a white one to the cabins
    cowl(A, 5.28, 0.63, bz(5.28, 0.63), 1.02, 0.085, 0.175, 'ocher', (-1, 0.25)); cowl(A, 6.10, -0.70, bz(6.1, -0.7), 0.82, 0.060, 0.125, 'white', (-0.2, -1))
    if not Q: return
    # the lockers: life jackets to starboard aft, tools by the wheelhouse to port, their lids with hinges and toggles
    for (xa, xb, ya, yb, h) in ((4.14, 4.52, -0.62, 0.62, 0.58), (6.42, 7.42, -2.36, -2.02, 0.40)):
        z = bz(xb, ya) + 0.05; rbox(A, xa, xb, ya, yb, z, z + h, W, 0.012 if hi else 0)
        if not hi: continue
        rbox(A, xa - 0.018, xb + 0.018, ya - 0.018, yb + 0.018, z + h, z + h + 0.045, W, 0.010); lx = xb - xa > yb - ya; [obb(A, (x, y, z - 0.026), (0.025, 0, 0), (0, 0.025, 0), (0, 0, 0.028), C['rubber'], 0.003) for x in (xa + 0.06, xb - 0.06) for y in (ya + 0.05, yb - 0.05)]
        for t in (0.2, 0.8):
            if lx: q = V((lerp(xa, xb, t), yb + 0.018, z + h - 0.01)); obb(A, q, (0.022, 0, 0), (0, 0.004, 0), (0, 0, 0.036), s, 0.002)
            else: q = V((xb + 0.018, lerp(ya, yb, t), z + h - 0.01)); obb(A, q, (0.004, 0, 0), (0, 0.022, 0), (0, 0, 0.036), s, 0.002)
    # the davit: a heavy white curved arm of welded plate, its block, its hand winch
    x, y = DAV; z = bz(x, y); C_ = [(0.0, 0.0), (0.02, 0.45), (0.10, 0.95), (0.28, 1.42), (0.42, 1.78), (0.40, 2.10), (0.24, 2.34), (0.02, 2.44)]; cc = catmull([(a, b) for a, b in C_], 4 if hi else 1); w_ = lambda t: lerp(0.115, 0.062, t); d = V((0.10, -1, 0)).normalized(); sd = V((-d.y, d.x, 0)); G_ = []
    for k, (a, b) in enumerate(cc):
        a1, b1 = cc[min(k + 1, len(cc) - 1)]; a0, b0 = cc[max(k - 1, 0)]; t_ = (V((d.x * (a1 - a0), d.y * (a1 - a0), b1 - b0))).normalized(); nn = sd.cross(t_).normalized(); p = V((x, y, z)) + d * (a - 0.10) + up * b; q = w_(k / (len(cc) - 1)); G_.append([p + nn * (i * q) + sd * (j * 0.045) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    F.loft(A, G_, lambda i: W, cap0=False, cap1=True)
    if hi:
        obb(A, V((x, y, z + 0.010)) - d * 0.10, d * 0.20, sd * 0.16, up * 0.010, W, 0.004); bolts(A, [V((x, y, z + 0.021)) - d * 0.10 + d * (i * 0.165) + sd * (j * 0.125) for i in (1, -1) for j in (1, -1)], up, 'galv', 0.013); tip = V((x, y, z)) + d * (0.02 - 0.10) + up * 2.40; lathe(A, tip - sd * 0.075, sd, [(0, 0.024), (0.15, 0.024)], s, 10)
        q = tip + d * 0.10 - up * 0.05; F.atorus(A, q - up * 0.015, sd, 0.030, 0.007, lambda a: s, 14, 6); lathe(A, q - up * 0.11 - sd * 0.024, sd, [(0, 0.052), (0.008, 0.056), (0.012, 0.044), (0.036, 0.044), (0.040, 0.056), (0.048, 0.052)], [g_, g_, C['dark'], g_, g_], 18); p = V((x, y, z + 0.82)) + d * 0.09; obb(A, p + d * 0.05, d * 0.05, sd * 0.060, up * 0.075, g_, 0.004); lathe(A, p + d * 0.13 - sd * 0.075, sd, [(0, 0.075), (0.010, 0.075), (0.012, 0.040), (0.138, 0.040), (0.140, 0.075), (0.150, 0.075)], g_, 20)
        sweep(A, bend([p + d * 0.13 + sd * 0.085, p + d * 0.13 + sd * 0.13, p + d * 0.13 + sd * 0.13 + up * 0.20, p + d * 0.13 + sd * 0.21 + up * 0.20], 0.02, 3), 0.009, s, 6); sweep(A, [p + d * 0.165 + up * 0.0, q - up * 0.11 + d * 0.045], 0.004, C['iron'], 4); sweep(A, [q - up * 0.11 - d * 0.045, q - up * 0.62 - d * 0.03], 0.004, C['iron'], 4); sweep(A, [q - up * 0.62 - d * 0.03 + V((0.0, 0, 0)), q - up * 0.70 - d * 0.03, q - up * 0.76 - d * 0.005, q - up * 0.72 + d * 0.030], 0.010, g_, 6)
        q2 = zb(x - 0.02, y + 0.42)
    # the rafts' cradles (the rafts are the game's)
    for rx, ry in RAFTS:
        for dx in (-0.36, 0.36): P = [zb(rx + dx, ry - 0.30, 0.0), zb(rx + dx, ry - 0.30, 0.10), zb(rx + dx, ry, 0.045), zb(rx + dx, ry + 0.30, 0.10), zb(rx + dx, ry + 0.30, 0.0)]; sweep(A, bend(P, 0.05, 3) if hi else P, 0.018, W, 7 if hi else 3)
        if hi: [sweep(A, [zb(rx - 0.40, ry + k, 0.016), zb(rx + 0.40, ry + k, 0.016)], 0.014, W, 6) for k in (-0.22, 0.22)]; q = zb(rx + 0.50, ry - 0.30); lathe(A, q, up, [(0, 0.032), (0.012, 0.030), (0.016, 0.014), (0.07, 0.014), (0.085, 0.026), (0.12, 0.026), (0.128, 0.012)], C['orange'], 12)
    if not hi: return
    # small things: mushroom vents, a coil of green rope on its hook, the fire hose's box, the lamp on the after wall, a bucket
    for x, y in ((4.42, 1.02), (7.0, 2.10)): p = zb(x, y); lathe(A, p, up, [(0, 0.070), (0.008, 0.068), (0.012, 0.045), (0.11, 0.045), (0.105, 0.085), (0.120, 0.098), (0.150, 0.080), (0.166, 0.030), (0.168, 0.002)], W, 18)
    p = V((WX0 - 0.002, -1.36, 7.55)); obb(A, p + V((-0.07, 0, 0)), (0.07, 0, 0), (0, 0.17, 0), up * 0.20, C['red'], 0.012); lathe(A, p + V((-0.141, 0.10, 0.02)), (-1, 0, 0), [(0, 0.014), (0.01, 0.012)], s, 10)
# ---------- the working deck, the foredeck with the companion and the windlass, the after deck, what is under water ----------
HX = 13.60; HFOOT = 0.20               # the hauler on the starboard rail (the game's), its post's foot this far inside the bulwark
GAL = (14.15, 15.05)                   # the gallows' two legs forward of it
HATCH = (11.00, 13.40, -1.10, 1.10); HATCH_H = 0.60                       # the hold's hatch
TABLE = (9.90, 11.90); TABLE_W = 0.54  # her own gutting table along the starboard bulwark
MX0, MRK = 16.10, 0.070                # the main mast's foot, how much it leans aft a metre
def mx(z): return MX0 - MRK * (z - 5.09)
KAP = (16.80, 18.05, 0.56, 1.52)       # the companion: its door's x, its fore end, half its width, its height
BUOY = (17.38, 0.78)                   # the ring buoys on the companion's sides (the game's): x, height over its foot
CRANE = (16.95, 2.00); CRZ = 6.60      # the crane's pedestal (the crane is the game's): its place, its flange's height
WLX = 18.44                            # the windlass
SETY = -0.55                           # the setting roller in the stern's bulwark
BINGE = (1.90, 3.34, -2.24, 2.20); BINGE_H, BINGE_HS = 0.17, 0.55         # the net pen: x from, to, y from, to; its boards aft and at the sides, the forward ones
# (the game's places on this deck, kept from the model before: OB13, steg 125d)
TUB = (12.45, 0.0); GUT_AT = (11.60, -2.50); BLEED_AT = (13.15, -2.15); DROP_AT = (12.95, -2.90)
def tub_y(): return -(ybi(TUB[0]) - 0.54 - 0.10)
STAMP = (12.95, 2.76); GARN = (2.67, -0.55); POTS = [(14.60, -0.75, 10), (14.60, 0.75, 10), (14.60, 2.25, 10)]; POT_SPOT = (12.65, -0.35)      # the line tubs, the net tub, the pots' stacks (x, y, how many high), where a pot is emptied
CARGO = [(10.30, 0.30, 0, 0.0), (10.30, 1.25, 0, 0.0), (10.30, -0.65, 0, 0.0), (10.30, 2.20, 0, 0.0), (11.44, 0.0, 1, math.pi / 2)]        # the freight: x, y, whether on the hatch, turned
JIG = [(-1, 11.80), (1, 7.80), (-1, 13.00), (1, 6.60), (-1, 10.60), (1, 5.40), (-1, 14.20), (1, 4.35)]             # the jigging places: the game's side (-1 port), x
def dk_n(x, y): return (V((x + 0.05, y, sdeck(x + 0.05, y))) - V((x - 0.05, y, sdeck(x - 0.05, y)))).cross(V((x, y + 0.05, sdeck(x, y + 0.05))) - V((x, y - 0.05, sdeck(x, y - 0.05)))).normalized()
def foot(A, p, r, m, n=None):
    """a foot plate; one that stands on the deck lies along it (she has much sheer forward)"""
    p = V(p); hullkit.foot(A, p, r, m, n or (dk_n(p.x, p.y) if abs(p.z - sdeck(p.x, p.y)) < 0.02 else (0, 0, 1)))
def bitts(A, x, y, z, m, h=0.36, r=0.055, gap=0.24, along=(1, 0)):
    """a pair of bitts on a doubling plate that lies along the deck, plumb, with their caps and the cross pin"""
    a = V((along[0], along[1], 0)).normalized(); n = dk_n(x, y); a_ = (a - n * a.dot(n)).normalized(); up = V((0, 0, 1)); c = dkp(x, y); obb(A, c + n * 0.006, a_ * (gap / 2 + r + 0.05), n.cross(a_) * (r + 0.03), n * 0.010, m, 0.003)
    for sg in (1, -1): p = c + a_ * (sg * gap / 2); lathe(A, p, up, [(-0.004, r), (h, r), (h + 0.001, r * 1.25), (h + 0.012, r * 1.25), (h + 0.017, r * 1.12)], m, 16 if Q == 2 else 6)
    sweep(A, [c - a_ * (gap / 2) + up * (h * 0.7), c + a_ * (gap / 2) + up * (h * 0.7)], 0.012, m, 7 if Q == 2 else 4)
def dkp(x, y, o=0.0): return V((x, y, sdeck(x, y) + o))
def set_x(): return stern_x(SETY, zs(0.1) - 0.02)
def table_y(): yo = ybi(TABLE[0], 0.9) - 0.075; return -yo, -(yo - TABLE_W)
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
    p, n, u = V(p), V(n).normalized(), V(along).normalized(); up = V((0, 0, 1)); up = (up - n * n.z).normalized() if n.z > 0 else up; u = (u - n * u.dot(n)).normalized(); s = C['steel'];      # (down a plate that leans out)
    obb(A, p + n * 0.004, u * 0.022, n * 0.005, up * 0.040, s, 0.002); sweep(A, bend([p - up * 0.010, p + n * 0.095 - up * 0.014, p + n * 0.105 + up * 0.045], 0.02, 3), 0.0085, s, 7)
    for k in range(turns):
        o = 0.022 + r + (0.062 * k / max(1, turns - 1)); g = 1 + 0.10 * math.sin(k * 2.1); sweep(A, [p + n * (o + 0.5 * r * math.sin(a * 2 + k)) + u * (R * 0.66 * g * math.sin(a) * (1 - 0.35 * math.cos(a))) - up * (R * g - R * g * math.cos(a) + r * 0.2) for a in [2 * math.pi * i / 14 for i in range(14)]], r, m, 5, closed=True)


def hatch_top(): return z_dk((HATCH[0] + HATCH[1]) / 2) + 0.085 + HATCH_H
def boards_deck(A, x0, x1, y0, y1, n):
    """duckboards to stand on: slats fore and aft on their bearers"""
    for k in range(n): y = lerp(y0, y1, (k + 0.5) / n); w = (y1 - y0) / n * 0.36; X = [x0, (x0 + x1) / 2, x1]; [obb(A, V(((a + b) / 2, y, (sdeck(a, y) + sdeck(b, y)) / 2 + 0.040)), V(((b - a) / 2, 0, (sdeck(b, y) - sdeck(a, y)) / 2)), (0, w, 0), (0, 0, 0.011), C['timber'], 0) for a, b in zip(X, X[1:])]
    for x in (x0 + 0.12, (x0 + x1) / 2, x1 - 0.12): sweep(A, [dkp(x, lerp(y0 + 0.02, y1 - 0.02, k / 3), 0.014) for k in range(4)], 0.015, C['timber'], prof=[(-0.030, -0.014), (0.030, -0.014), (0.030, 0.014), (-0.030, 0.014)], up=(0, 0, 1))

def workdeck(A):
    """the working deck between the house and the mast: the hold's hatch with its boards and the tarpaulin over its fore part, the gutting table, the hauling roller on the rail and the gallows over it, hoses,
    air pipes, seams in the plates"""
    hi = Q == 2; up = V((0, 0, 1)); s, g_, w = C['steel'], C['galv'], C['white']; x0, x1, y0, y1 = HATCH; zt = hatch_top(); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; radial = lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0)); fw = V((1, 0, 0))
    if not Q: abox(A, x0, x1, y0, y1, zt - 0.7, zt, C['timber']); return
    R = lambda g, dz: [(x, y, (sdeck(x, y) - 0.012) if dz is None else zt + dz) for x, y in rr(cx, cy, x1 - x0 + 2 * g, y1 - y0 + 2 * g, 0.09, 4 if hi else 1)]
    F.loft(A, [R(0.0, None), R(0.0, -0.15), R(0.014, -0.142), R(0.018, -0.128), R(0.014, -0.114), R(0.0, -0.106), R(0.0, -0.030), R(-0.006, -0.022)] if hi else [R(0, None), R(0, -0.02), R(0.012, 0.0)], lambda i: w, cap0=False, cap1=False, out=radial)
    if not hi: A.poly(R(0.012, 0.0), C['timber'], up)
    else:
        F.loft(A, [R(-0.006, -0.022), R(-0.030, -0.022), R(-0.032, -0.050)], lambda i: w, cap0=False, cap1=False, out=lambda mid, cc: up)
        for x in [x0 + 0.30 + 0.60 * k for k in range(4)]:      # (the brackets up its sides, shorter under the tarpaulin)
            zb_ = zt - (0.145 if x < 12.4 else 0.345)
            for sg in (1, -1): y = sg * y1; [A.poly([V((x + e, y, sdeck(x, y) - 0.01)), V((x + e, y + sg * 0.11, sdeck(x, y) - 0.01)), V((x + e, y + sg * 0.025, zb_)), V((x + e, y, zb_))], w, (e, 0, 0)) for e in (0.005, -0.005)]; a, b = V((x, y + sg * 0.11, sdeck(x, y) - 0.01)), V((x, y + sg * 0.025, zb_)); A.poly([a + fw * 0.005, a - fw * 0.005, b - fw * 0.005, b + fw * 0.005], w, (0, sg, 0.2))
        # the boards: heavy pine with iron round the ends, a grip let in at each end; one length over the open part (the game's dark hole when the hold is open)
        XB_ = [x0 + 0.034, 11.40, 11.90, 12.40, 12.90, x1 - 0.034]
        for i, (a, b) in enumerate(zip(XB_, XB_[1:])):
            for ya, yb in ((y0 + 0.034, -0.10), (-0.10, y1 - 0.034)):
                m = (b - a) / 2 - 0.004; l = (yb - ya) / 2 - 0.004; c = V(((a + b) / 2, (ya + yb) / 2, zt - 0.030)); j = 0.004 * hsh(i * 3.1 + ya)
                for q in range(3): obb(A, c + V((m * (q - 1) * 2 / 3, 0, j)), (m / 3 - 0.0015, 0, 0), (0, l - 0.05, 0), up * 0.028, C['timber'], 0.003)
                for e in (1, -1): obb(A, c + V((0, e * (l - 0.025), j)), (m - 0.001, 0, 0), (0, 0.025, 0), up * 0.0285, C['iron'], 0.003); q_ = c + V((0, e * (l - 0.13), j + 0.0282)); lathe(A, q_, up, [(0.0, 0.040), (0.0015, 0.038), (0.0010, 0.030), (0.0004, 0.002)], [C['iron'], C['iron'], C['black']], 12, caps=False); sweep(A, [q_ + V((-0.034, 0, 0.004)), q_ + V((0.034, 0, 0.004))], 0.0065, C['iron'], 5)
        # the tarpaulin over the fore part, drawn down round the coaming, its batten in the cleats with their wedges; two lashings over it
        xt = 12.44; tp = C['tarp']; n = 14; fz = lambda x, y: zt + 0.0210 + 0.004 * math.sin(x * 9.0 + y * 2.0) + 0.0035 * math.sin(y * 7.0 - x * 3.0); X = [xt + 0.012 * math.sin(3.0), 12.58, 12.75, 12.92, 13.08, 13.24, x1 + 0.012]; Y = [lerp(y0 - 0.014, y1 + 0.014, k / 14) for k in range(15)]; ed = lambda y: 0.022 * math.sin(y * 5.0) + 0.012 * math.sin(y * 13.0)
        g = [[A.v((x + (ed(y) if i == 0 else 0), y, fz(x, y))) for y in Y] for i, x in enumerate(X)]
        for a, b in zip(g, g[1:]):
            for k in range(14): A.f([a[k], b[k], b[k + 1], a[k + 1]], tp, up)
        rim = [((X[i] + (ed(Y[0]) if i == 0 else 0)), Y[0], g[i][0]) for i in range(7)] + [(X[6], Y[k], g[6][k]) for k in range(1, 15)] + [(X[i] + (ed(Y[14]) if i == 0 else 0), Y[14], g[i][14]) for i in range(5, -1, -1)]; dn = []
        for k, (x, y, v) in enumerate(rim):
            nn = V(((1.0 if x > x1 else 0.0), (-1.0 if y < y0 else 1.0 if y > y1 else 0.0), 0)).normalized(); f = 0.010 * math.sin(k * 2.1); dn.append([v, A.v((x + nn.x * (0.022 + f), y + nn.y * (0.022 + f), zt - 0.085)), A.v((x + nn.x * 0.024, y + nn.y * 0.024, zt - 0.200)), A.v((x + nn.x * (0.036 + 2 * f), y + nn.y * (0.036 + 2 * f), zt - 0.300 - 0.012 * math.sin(k * 1.3)))])
        for (a, b), (x, y, _), (x2, y2, _) in zip(zip(dn, dn[1:]), rim, rim[1:]):
            o_ = V((1.0 if x + x2 > 2 * x1 else 0.0, -1.0 if y + y2 < 2 * y0 else 1.0 if y + y2 > 2 * y1 else 0.0, 0))
            for q in range(3): A.f([a[q], b[q], b[q + 1], a[q + 1]], tp, o_)
        for sg in (1, -1):
            y = sg * (y1 + 0.046); obb(A, ((xt + x1) / 2 + 0.03, y, zt - 0.200), ((x1 - xt) / 2 - 0.04, 0, 0), (0, 0.006, 0), up * 0.026, s, 0.002)
            for x in (12.62, 13.02): obb(A, (x, y + sg * 0.031, zt - 0.200), (0.012, 0, 0), (0, 0.0355, 0), up * 0.050, w, 0.003); obb(A, (x + 0.055, y + sg * 0.022, zt - 0.196), (0.075, 0, 0.004), (0, 0.016, 0), up * 0.020, C['wood'], 0.004)
        obb(A, (x1 + 0.044, 0, zt - 0.200), (0.006, 0, 0), (0, y1 - 0.12, 0), up * 0.026, s, 0.002)
        for y in (-0.60, 0.60): obb(A, (x1 + 0.066, y, zt - 0.200), (0.036, 0, 0), (0, 0.012, 0), up * 0.050, w, 0.003); obb(A, (x1 + 0.058, y + 0.055, zt - 0.196), (0.016, 0, 0), (0, 0.075, 0.004), up * 0.020, C['wood'], 0.004)
        for x in (12.66, 13.22): sweep(A, [V((x, y0 - 0.074, zt - 0.33)), V((x, y0 - 0.052, zt - 0.10)), V((x, y0 - 0.026, zt + 0.018))] + [V((x, lerp(y0, y1, k / 8), fz(x, lerp(y0, y1, k / 8)) + 0.007)) for k in range(9)] + [V((x, y1 + 0.026, zt + 0.018)), V((x, y1 + 0.052, zt - 0.10)), V((x, y1 + 0.074, zt - 0.33))], 0.0070, C['green'], 5); [obb(A, (x, sg * (y1 + 0.036), zt - 0.350), (0.005, 0, 0), (0, 0.036, 0), up * 0.030, w, 0.002) for sg in (1, -1)]
    # the gutting table: a tray of stainless sheet on legs of tube, high against the bulwark; the boards, the knives, the shelf, the wash pipe over it with its nozzles
    tx0, tx1 = TABLE; ty0, ty1 = table_y(); zq = sdeck((tx0 + tx1) / 2, ty1) + 0.90; ym = (ty0 + ty1) / 2; xm = (tx0 + tx1) / 2; L2, W2 = (tx1 - tx0) / 2, (ty1 - ty0) / 2
    if not hi: abox(A, tx0, tx1, ty0, ty1, zq - 0.05, zq, s); abox(A, tx0, tx1, ty0, ty0 + 0.02, zq, zq + 0.14, s); sweep(A, [(tx0 + 0.06, ym, zq + 0.42), (tx1 - 0.06, ym, zq + 0.42)], 0.02, g_, 4); [abox(A, x - 0.02, x + 0.02, y - 0.02, y + 0.02, sdeck(x, y), zq - 0.05, s) for x in (tx0 + 0.06, tx1 - 0.06) for y in (ty0 + 0.05, ty1 - 0.05)]
    else:
        obb(A, (xm, ym, zq - 0.006), (L2, 0, 0), (0, W2, 0), up * 0.006, s, 0.002); obb(A, (xm, ty0 + 0.004, zq + 0.075), (L2 - 0.002, 0, 0), (0, 0.003, 0), up * 0.080, s, 0.002); [obb(A, (x, ym, zq + 0.045), (0.003, 0, 0), (0, W2, 0), up * 0.050, s, 0.002) for x in (tx0 + 0.003, tx1 - 0.003)]; sweep(A, [(tx0 + 0.002, ty1 - 0.004, zq + 0.010), (tx1 - 0.002, ty1 - 0.004, zq + 0.010)], 0.0140, s, 10); obb(A, (xm, ty1 - 0.010, zq - 0.070), (L2 - 0.02, 0, 0), (0, 0.002, 0), up * 0.060, s, 0.001)
        for k in range(3): F.loft(A, [[(x, y, zq + h) for x, y in rr(lerp(tx0, tx1, (k + 0.5) / 3), ty1 - 0.19, 0.50 - e, 0.27 - e, 0.02, 3)] for e, h in ((0.0, 0.001), (0.0, 0.016), (0.006, 0.020))], lambda i: C['board'], cap0=False, cap1=True)
        for x in (tx0 + 0.06, xm, tx1 - 0.06):
            for y in (ty0 + 0.05, ty1 - 0.05): sweep(A, [(x, y, sdeck(x, y)), (x, y, zq - 0.02)], 0.0190, s, 10); foot(A, dkp(x, y), 0.042, s)
            sweep(A, [(x, ty0 + 0.05, zq - 0.62), (x, ty1 - 0.05, zq - 0.62)], 0.0125, s, 7)
        for k in range(6): sweep(A, [(tx0 + 0.03, lerp(ty0 + 0.08, ty1 - 0.08, k / 5), zq - 0.603), (tx1 - 0.03, lerp(ty0 + 0.08, ty1 - 0.08, k / 5), zq - 0.603)], 0.0070, g_, 5)
        sweep(A, bend([(tx0 + 0.10, ty0 + 0.12, zq - 0.01), (tx0 + 0.10, ty0 + 0.12, zq - 0.30), (tx0 + 0.02, ty0 + 0.12, zq - 0.62), (tx0 + 0.02, ty0 + 0.12, sdeck(tx0, ty0) + 0.10)], 0.08, 4), 0.026, C['kar'], 12); q = V((tx1 - 0.16, ty0 + 0.026, zq + 0.11)); obb(A, q, (0.095, 0, 0), (0, 0.016, 0), up * 0.042, C['board'], 0.006); [obb(A, q + V((-0.060 + 0.040 * k, 0, 0.082)), (0.011, 0, 0), (0, 0.0085, 0), up * 0.052, C[c_], 0.004) for k, c_ in enumerate(('yellow', 'red', 'black', 'yellow'))]
        yp = ty0 + 0.10; sweep(A, bend([(tx0 + 0.05, yp, zq), (tx0 + 0.05, yp, zq + 0.44), (tx1 - 0.05, yp, zq + 0.44), (tx1 - 0.05, yp, zq)], 0.06, 4), 0.0150, s, 9); sweep(A, [(xm, yp, zq), (xm, yp, zq + 0.44)], 0.0125, s, 8)
        for k in range(3): c = V((lerp(tx0, tx1, (k + 0.5) / 3), yp, zq + 0.44)); sweep(A, bend([c, c + V((0, 0.10, 0.0)), c + V((0, 0.12, -0.09))], 0.04, 3), 0.0085, C['brass'], 7); lathe(A, c + V((0, 0.12, -0.085)), (0, 0.1, -1), [(0, 0.009), (0.012, 0.012), (0.034, 0.018), (0.036, 0.004)], C['brass'], 10); lathe(A, c + V((0, 0.05, 0.010)), up, [(0, 0.005), (0.014, 0.005), (0.016, 0.017), (0.024, 0.016)], C['red'], 8)
        sweep(A, bend([(tx0 + 0.05, yp, zq + 0.20), (tx0 - 0.06, yp, zq + 0.20), (tx0 - 0.10, yp - 0.03, sdeck(tx0, ty0) + 0.03)], 0.06, 4), 0.0110, C['hose'], 7)
        boards_deck(A, tx0 + 0.05, tx1 - 0.05, ty1 + 0.10, ty1 + 0.78, 8); boards_deck(A, HX - 0.72, HX + 0.90, -(ybi(HX) - 0.32), -(ybi(HX) - 1.12), 9)
        # the hose in its hank on the house's front, its valve; the first aid box beside it
        fx = HX1 + 0.001; hank(A, V((fx, -2.02, 6.12)), fw, (0, 1, 0), 0.0125, 4, 0.140, C['yellow']); lathe(A, (fx, -2.10, 5.10), fw, [(-0.004, 0.030), (0.006, 0.029), (0.010, 0.014), (0.050, 0.014), (0.052, 0.021), (0.085, 0.021), (0.088, 0.010)], C['brass'], 14); lathe(A, (fx + 0.066, -2.10, 5.116), up, [(0, 0.008), (0.022, 0.008), (0.024, 0.030), (0.034, 0.030), (0.036, 0.010)], C['red'], 12); sweep(A, bend([(fx + 0.085, -2.10, 5.10), (fx + 0.13, -2.10, 5.06), (fx + 0.12, -2.08, 5.50), (fx + 0.06, -2.05, 5.86)], 0.05, 3), 0.0110, C['yellow'], 7)
    # the hauling roller on the rail between its cheeks, a standing roller at each end
    zr_ = lambda x: zs(x) + 0.010; yr = -(ycap(HX) - 0.036); rx0, rx1 = HX - 0.36, HX + 0.36; sl = (zs(rx1) - zs(rx0)) / (rx1 - rx0)
    if not hi: sweep(A, [(rx0, yr, zr_(rx0) + 0.06), (rx1, yr, zr_(rx1) + 0.06)], 0.06, s, 6)
    else:
        obb(A, (HX, yr, zr_(HX) - 0.003), (0.42, 0, 0.42 * sl), (0, 0.082, 0), up * 0.005, s, 0.002)
        for x in (rx0, rx1): obb(A, (x, yr, zr_(x) + 0.060), (0.006, 0, 0), (0, 0.075, 0), up * 0.066, s, 0.004)
        a, b = V((rx0 + 0.008, yr, zr_(rx0) + 0.072)), V((rx1 - 0.008, yr, zr_(rx1) + 0.072)); ax = (b - a).normalized(); l = (b - a).length; lathe(A, a, ax, [(0, 0.016), (0.002, 0.050), (0.020, 0.056), (l / 2, 0.050), (l - 0.02, 0.056), (l - 0.002, 0.050), (l, 0.016)], C['rubber'], 20)
        for x in (rx0 + 0.04, rx1 - 0.04): c = V((x, yr - 0.100, zr_(x) + 0.006)); lathe(A, c, up, [(0, 0.024), (0.004, 0.024), (0.010, 0.019), (0.170, 0.019), (0.176, 0.025), (0.182, 0.023), (0.184, 0.006)], s, 14); obb(A, c + V((0, 0.040, -0.003)), (0.022, 0, 0), (0, 0.060, 0), up * 0.004, s, 0.002)
    # the gallows: two bent tubes from the deck inside the bulwark out over the rail, the beam between them, braces, the sheave in its cheeks
    yb = lambda x: -(deck_y(x) - 0.105); yo = -(ycap(GAL[0]) + 0.16); zg = zs(GAL[1]) + 1.72; T = []
    for x in GAL: P = [dkp(x, yb(x)), V((x, yb(x), zs(x) + 0.80)), V((x, yo, zg)), V((x, yo - 0.02, zg))]; P = bend(P[:3], 0.28, 6) if hi else P[:3]; sweep(A, P, 0.048, w, 14 if hi else 4); T.append(P[-1])
    sweep(A, [T[0] - fw * 0.04, T[1] + fw * 0.04], 0.048, w, 14 if hi else 4)
    if hi:
        for x, dx in zip(GAL, (1, -1)):
            foot(A, dkp(x, yb(x)), 0.092, w); bolts(A, [dkp(x + 0.072 * math.cos(t), yb(x) + 0.072 * math.sin(t), 0.012) for t in (0.8, 2.4, 4.0, 5.5)], up, 'galv', 0.011); obb(A, (x, (yb(x) - ybi(x, 0.9)) / 2 - 0.02, zs(x) - 0.052), (0.060, 0, 0), (0, 0.090, 0), up * 0.008, w, 0.002); sweep(A, [V((x, yo + 0.10, zg - 0.23)), V((x + dx * 0.24, yo, zg - 0.02))], 0.022, w, 8)
        c = V(((GAL[0] + GAL[1]) / 2, yo, zg - 0.048)); obb(A, c - up * 0.045, (0.010, 0, 0), (0, 0.050, 0), up * 0.055, w, 0.003); sweep(A, bend([c + V((0, -0.024, -0.070)), c + V((0, -0.024, -0.130)), c + V((0, 0.024, -0.130)), c + V((0, 0.024, -0.070))], 0.02, 3), 0.009, s, 7); q = c - up * 0.27
        for k in (1, -1): F.loft(A, [[q + V((a, k * o, b + 0.02)) for a, b in rr(0, 0, 0.17, 0.27, 0.08, 4)] for o in (0.036, 0.042)], lambda i: C['orange'], cap0=True, cap1=True)
        lathe(A, q + V((0, -0.030, 0)), (0, 1, 0), [(0, 0.030), (0.002, 0.092), (0.010, 0.094), (0.030, 0.066), (0.050, 0.094), (0.058, 0.092), (0.060, 0.030)], g_, 22); lathe(A, q + V((0, -0.050, 0)), (0, 1, 0), [(0, 0.018), (0.100, 0.018)], s, 10); obb(A, c - up * 0.14, (0.014, 0, 0), (0, 0.040, 0), up * 0.012, s, 0.003)
    if not hi: return
    # the seams in the deck's plates, welded and painted over; the brass caps of the tanks; air pipes by the bulwark to port
    P_ = [[(x, lerp(-1, 1, k / 14) * (deck_y(x) - 0.03)) for k in range(15)] for x in (10.28, 14.08)] + [[(x, sg * lerp(1.12, deck_y(x) - 0.03, k / 7)) for k in range(8)] for x in (12.2,) for sg in (1, -1)] + [[(lerp(a, b, k / 12), sg * 1.86) for k in range(13)] for a, b in ((9.64, 16.0),) for sg in (1, -1)] + [[(x, sg * lerp(2.46, deck_y(x) - 0.03, k / 3)) for k in range(4)] for x in (5.2, 7.8) for sg in (1, -1)]
    for l in P_: F.seam(A, [dkp(x, y, 0.0006) for x, y in l], lambda q: up, C['deck'], w=0.024, h=0.004)
    for x, y in ((9.82, 2.72), (10.02, 2.72), (7.15, -2.72), (14.02, 2.95)): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.052), (0.004, 0.051), (0.006, 0.042), (0.005, 0.036), (0.008, 0.034), (0.009, 0.002)], C['brass'], 18, caps=False); obb(A, c + up * 0.009, (0.020, 0, 0), (0, 0.003, 0), up * 0.003, C['brass'], 0.001)
    for x, sg, h, r in ((10.86, 1, 0.52, 0.036), (11.02, 1, 0.52, 0.036), (15.62, -1, 0.46, 0.032), (6.62, 1, 0.46, 0.030)):
        p, d = bulw(x, z_dk(x) + 0.25, sg); c = V((p.x, p.y + d.y * 0.115, 0)); c.z = sdeck(c.x, c.y) - 0.003; T = bend([c, c + up * h, c + up * h + d * (3.4 * r), c + up * (h - 2.6 * r) + d * (3.4 * r)], 1.65 * r, 5); sweep(A, T, r, w, 12, caps=False); lathe(A, c, up, [(0, r + 0.030), (0.008, r + 0.030), (0.010, r)], w, 14, caps=False); lathe(A, T[-1] - up * 0.034, up, [(0, r * 0.7), (0.001, r + 0.012), (0.044, r + 0.012), (0.046, r)], g_, 14)
    for x, sg, m_, r, n, R0 in ((15.05, 1, 'green', 0.0120, 4, 0.175), (10.30, 1, 'rope', 0.0100, 4, 0.150), (7.86, -1, 'green', 0.0110, 3, 0.150)): p, d = bulw_n(x, zs(x) - 0.13, sg); hank(A, p, d, fw, r, n, R0, C[m_])
    for sg in (1, -1): bitts(A, 9.40, sg * 3.10, sdeck(9.40, 3.10), C['kant'], h=0.36, r=0.055, gap=0.24)

def prof_kap(g=0.0, n=10):
    """the companion's profile, x and height over its foot: upright aft, round over the top and down forward"""
    x0, x1, hw, h = KAP; P = [(x0 + g * 0.4, 0.0), (x0 + g * 0.4, h - 0.10 - g), (x0 + 0.03 + g, h - 0.03 - g), (x0 + 0.10 + g, h - g)]; a, b = x1 - g - (x0 + 0.42), h - g
    return P + [(x0 + 0.42 + a * math.sin(math.radians(90 * k / n)) ** 0.92, b * math.cos(math.radians(90 * k / n)) ** 0.92 if k < n else 0.0) for k in range(n + 1)]
def foredeck(A, G):
    """before the mast: the companion under its round hood, the crane's pedestal, the windlass with its chains to the hawse pipes, the bollards on the rail, cowls, ropes"""
    hi = Q == 2; up = V((0, 0, 1)); s, g_, w, kt = C['steel'], C['galv'], C['white'], C['kant']; fw = V((1, 0, 0)); x0, x1, hw, h = KAP; zf = sdeck(x0, 0) - 0.02; P = prof_kap(0.0, {2:12, 1:4, 0:2}[Q]); z_ = lambda x, dz: sdeck(x, 0) - 0.02 if dz <= 0 else zf + dz
    # the companion
    c0 = V((x0 + 0.5, 0, 0.6))
    for (xa, a), (xb, b) in zip(P, P[1:]):
        n = V((-(b - a), 0, xb - xa)) if True else fw; n = V((b - a, 0, -(xb - xa))); m = V(((xa + xb) / 2, 0, (a + b) / 2)) - V((c0.x, 0, c0.z)); n = n if n.dot(m) > 0 else -n
        if xa < x0 + 0.005 and xb < x0 + 0.005: continue
        A.poly([(xa, -hw, z_(xa, a)), (xb, -hw, z_(xb, b)), (xb, hw, z_(xb, b)), (xa, hw, z_(xa, a))], w, n)
    for sg in (1, -1):                                          # (its sides in slices)
        for (xa, a), (xb, b) in zip(P, P[1:]):
            if xb - xa > 1e-4: A.poly([(xa, sg * hw, sdeck(xa, hw) - 0.02), (xb, sg * hw, sdeck(xb, hw) - 0.02), (xb, sg * hw, z_(xb, b)), (xa, sg * hw, z_(xa, a))], w, (0, sg, 0))
    A.poly([(x0, y, zf + z) for y, z in ((-hw, 0), (hw, 0), (hw, h - 0.10), (-hw, h - 0.10))], w, -fw)
    if not hi: A.poly([(x0 - 0.012, y, zf + z) for y, z in ((-0.34, 0.18), (0.34, 0.18), (0.34, h - 0.16), (-0.34, h - 0.16))], C['cabin'], -fw)
    else:
        for sg in (1, -1):                                      # the bead along its edges, the grab rail over its side
            sweep(A, [V((x, sg * (hw - 0.004), z_(x, a) + (0.0 if a > 0 else 0.0))) for x, a in P[1:]], 0.015, w, 7); sweep(A, bend([V((16.92, sg * hw, zf + 0.62)), V((16.92, sg * (hw + 0.062), zf + 0.62)), V((16.92, sg * (hw + 0.062), zf + 1.12)), V((16.92, sg * hw, zf + 1.12))], 0.04, 4), 0.0120, s, 8)
        leaf_door(A, V((x0 - 0.004, 0, zf + 0.17 + 0.61)), (0, 1, 0), -fw, 0.66, 1.18, w, hinge=1, pane=(0.30, 0.30, 0.24), r=0.09, G=G); obb(A, (x0 - 0.070, 0, zf + 0.115), (0.070, 0, 0), (0, 0.32, 0), up * 0.010, C['check'], 0.003)
        for q in (-0.22, 0.12): obb(A, (x0 + 0.46, q + 0.05, zf + h + 0.012), (0.30, 0, 0), (0, 0.012, 0), up * 0.012, w, 0.003)              # (runners on its top for the sliding hatch, the hatch's edge)
        q = V((17.72, 0, zf + h * 0.60)); F.mushroom_vent(A, (17.10, 0.0, zf + h - 0.004), w, r=0.045, h=0.17)
    # the crane's pedestal: a tube with its flanges and gussets, a step round it
    c = dkp(*CRANE); cz = CRZ - c.z
    if not hi: Q and sweep(A, [c, c + up * cz], 0.19, w, 8); Q and A.poly([c + up * cz + V((a, b, 0)) for a, b in circle(0.27, 8)], w, up)
    else:
        dn = dk_n(*CRANE); lathe(A, c, dn, [(-0.006, 0.33), (0.018, 0.33), (0.020, 0.17)], w, 24, caps=False); lathe(A, c, up, [(-0.02, 0.19), (cz - 0.030, 0.19), (cz - 0.028, 0.285), (cz - 0.001, 0.285), (cz, 0.002)], w, 24, caps=False); bolts(A, [dkp(c.x + 0.29 * math.cos(t), c.y + 0.29 * math.sin(t), 0.018) for t in [2 * math.pi * k / 8 + 0.2 for k in range(8)]], dn, 'galv', 0.017)
        for k in range(6):
            t = 2 * math.pi * (k + 0.5) / 6; d = V((math.cos(t), math.sin(t), 0)); e = V((-d.y, d.x, 0))
            for zz, k_ in ((0.018, 1), (cz - 0.030, -1)): zo = sdeck(c.x + d.x * 0.315, c.y + d.y * 0.315) - c.z + 0.018 if k_ > 0 else zz; [A.poly([c + d * 0.185 + up * (lerp(zz, zo, 0.55) if k_ > 0 else zz) + e * q, c + d * (0.315 if k_ > 0 else 0.270) + up * zo + e * q, c + d * 0.185 + up * (zz + k_ * 0.20) + e * q], w, e * q) for q in (0.006, -0.006)]; a_, b_ = c + d * (0.315 if k_ > 0 else 0.270) + up * zo, c + d * 0.185 + up * (zz + k_ * 0.20); A.poly([a_ + e * 0.006, a_ - e * 0.006, b_ - e * 0.006, b_ + e * 0.006], w, d + up * (0.6 * k_))
        for k in range(2): z = 0.42 + 0.36 * k; sweep(A, bend([c + V((-0.18, 0.12, z)), c + V((-0.30, 0.12, z)), c + V((-0.30, -0.12, z)), c + V((-0.18, -0.12, z))], 0.03, 3), 0.0110, w, 7)
        for k in (-0.03, 0.03): sweep(A, bend([c + V((0.19, k, 0.55)), c + V((0.26, k, 0.55)), c + V((0.27, k, 0.02))], 0.05, 4), 0.0110, C['black'], 7)
    # the windlass: its bed, the cheeks, the shaft with a gypsy for each chain, brakes with their hand wheels, the warping drums, the motor and its gear in the middle
    b = V((WLX, 0, sdeck(WLX, 0) - 0.004)); ch = b + up * 0.40; ax = V((0, 1, 0))
    if not hi: Q and [abox(A, WLX - 0.26, WLX + 0.26, -0.34, 0.34, b.z, b.z + 0.40, w), sweep(A, [ch - ax * 0.80, ch + ax * 0.80], 0.15, g_, 6)]
    else:
        obb(A, b + up * 0.030, (0.30, 0, 0), (0, 0.66, 0), up * 0.034, w, 0.006); bolts(A, [b + V((q * 0.26, r, 0.064)) for q in (1, -1) for r in (-0.60, -0.2, 0.2, 0.60)], up, 'galv', 0.015)
        for y in (-0.60, -0.26, 0.26, 0.60):
            PR_ = [(-0.200, 0.060), (0.200, 0.060), (0.100, 0.385)] + [(0.100 * math.cos(t), 0.40 + 0.100 * math.sin(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(-0.100, 0.385)]; F.prism_side(A, [(b.x + x, b.z + z) for x, z in PR_], y - 0.014, y + 0.014, w)
        lathe(A, ch - ax * 0.96, ax, [(0, 0.020), (0.004, 0.034), (1.916, 0.034), (1.92, 0.020)], s, 14)
        for sg in (1, -1):
            lathe(A, ch + ax * (sg * 0.30), ax * sg, [(0, 0.040), (0.004, 0.160), (0.030, 0.164), (0.048, 0.104), (0.092, 0.104), (0.110, 0.164), (0.128, 0.160), (0.130, 0.150), (0.225, 0.150), (0.230, 0.160), (0.240, 0.160), (0.242, 0.040)], [g_] * 7 + [C['dark']] + [g_] * 3, 26); lathe(A, ch + ax * (sg * 0.655), ax * sg, [(0, 0.118), (0.014, 0.116), (0.055, 0.082), (0.185, 0.076), (0.240, 0.088), (0.272, 0.122), (0.288, 0.122), (0.292, 0.020)], g_, 22)
            k_ = [ch + ax * (sg * (0.33 + 0.045 * 1 + 0.0)) for _ in (0,)][0]
            for j in range(5): t = 2 * math.pi * j / 5; e = V((math.cos(t), 0, math.sin(t))); [obb(A, ch + ax * (sg * (0.370 + q * 0.026)) + e * 0.128, ax * 0.010, e * 0.030, e.cross(ax) * 0.014, g_, 0.003) for q in (1, -1)]
            # the brake's band screwed tight by its wheel on a stem aft
            q = b + V((-0.24, sg * 0.478, 0.21)); d = V((-0.80, 0, 0.60)); sweep(A, [ch + V((-0.150, sg * 0.478, -0.06)), q + d * 0.02, q + d * 0.20], 0.012, s, 7); wq = q + d * 0.20; F.atorus(A, wq, d, 0.115, 0.0110, lambda t: C['red'], seg=20, rseg=6); e1 = V((0, 1, 0)); e2 = d.cross(e1).normalized(); [sweep(A, [wq - (e1 * math.cos(t) + e2 * math.sin(t)) * 0.112, wq + (e1 * math.cos(t) + e2 * math.sin(t)) * 0.112], 0.0070, C['red'], 5) for t in (0.4, 1.45, 2.5)]
            # her chain: over the gypsy, forward down into the hawse pipe; and aft down its own pipe to the locker
            gy = ch + ax * (sg * 0.370); hp = V((HPIPE[0], sg * HPIPE[1], sdeck(*HPIPE) + 0.030)); link_chain(A, gy + V((0.055, 0, 0.128)), hp, -0.010, g_, 0.110, 0.0110); link_chain(A, gy + V((-0.055, 0, 0.128)), gy + V((0.055, 0, 0.128)), -0.012, g_, 0.110, 0.0110); sp = b + V((-0.360, sg * 0.370, 0)); link_chain(A, gy + V((-0.128, 0, 0.02)), sp + up * 0.075, 0.0, g_, 0.110, 0.0110); link_chain(A, gy + V((-0.055, 0, 0.128)), gy + V((-0.128, 0, 0.02)), -0.012, g_, 0.110, 0.0110); lathe(A, V((sp.x, sp.y, sdeck(sp.x, sp.y) - 0.004)), up, [(0, 0.098), (0.010, 0.096), (0.076, 0.076), (0.084, 0.066), (0.060, 0.058)], kt, 18, caps=False); A.poly([V((sp.x + 0.060 * math.cos(t), sp.y + 0.060 * math.sin(t), sdeck(sp.x, sp.y) + 0.054)) for t in [2 * math.pi * k / 12 for k in range(12)]], C['cabin'], up)
        obb(A, b + V((0, 0, 0.20)), (0.150, 0, 0), (0, 0.215, 0), up * 0.140, w, 0.020); lathe(A, ch - ax * 0.225, ax, [(0, 0.060), (0.006, 0.175), (0.110, 0.180), (0.116, 0.060)], w, 22); lathe(A, b + V((-0.150, 0.08, 0.22)), (-1, 0, 0), [(0, 0.074), (0.012, 0.074), (0.016, 0.060), (0.130, 0.060), (0.140, 0.048)], C['blue'], 16)
        for k, y in enumerate((0.045, 0.115)): sweep(A, bend([b + V((-0.24, y, 0.275)), b + V((-0.25, y, 0.36)), b + V((-0.32, y, 0.34)), b + V((-0.345, y, 0.01))], 0.05, 4), 0.0130, C['black'], 7)
    if not hi: return
    # the bollards on the rail in pairs, the mooring bitts, the cowl vents to the forecastle, ropes laid down and hung up
    for sg in (1, -1):
        for x in (16.75, 18.10):
            t = (cap_at(x + 0.2, sg) - cap_at(x - 0.2, sg)).normalized(); c = cap_at(x, sg); nn = V((-t.y, t.x, 0)).normalized(); un = t.cross(nn) if t.cross(nn).z > 0 else nn.cross(t); obb(A, c + un * 0.006, t * 0.225, nn * 0.058, un * 0.007, C['kant'], 0.003)
            for q in (-0.14, 0.14): p = c + t * q + un * 0.010; lathe(A, p, up, [(0, 0.050), (0.010, 0.044), (0.150, 0.044), (0.158, 0.054), (0.176, 0.053), (0.182, 0.010)], C['kant'], 16)
    bitts(A, 16.45, -2.42, sdeck(16.45, 2.42), C['kant'], h=0.40, r=0.060, gap=0.26, along=(1, 0.18)); bitts(A, 18.30, -1.55, sdeck(18.30, 1.55), C['kant'], h=0.40, r=0.055, gap=0.24, along=(1, 0.5)); bitts(A, 18.30, 1.55, sdeck(18.30, 1.55), C['kant'], h=0.40, r=0.055, gap=0.24, along=(1, -0.5))
    cowl(A, 19.42, 0.40, sdeck(19.42, 0.4), 0.62, 0.050, 0.105, 'white', (1, 0.0)); cowl(A, 19.42, -0.40, sdeck(19.42, 0.4), 0.62, 0.050, 0.105, 'white', (1, 0.0)); F.mushroom_vent(A, dkp(15.72, 2.35), w, r=0.062, h=0.26)
    rope_coil(A, 17.55, -1.55, 0.250, 0.0165, 3.3, C['green']); rope_coil(A, 19.05, 1.02, 0.175, 0.0140, 2.3, C['rope'])
    for sg, x in ((1, 18.30), (-1, 18.30)): c = V((x, sg * 1.55, sdeck(x, 1.55) + 0.19)); a_ = V((1, -sg * 0.5, 0)).normalized() * 0.12; [F.atorus(A, c + a_ * k + up * (0.026 * j), (0.02 * j, 0.03, 1), 0.071, 0.0145, lambda t: C['green'], seg=14, rseg=5) for k in ((1,) if sg > 0 else (1, -1)) for j in range(3)]
    p, d = bulw_n(17.45, zs(17.45) - 0.14, -1); hank(A, p, d, V((d.y, -d.x, 0)), 0.0125, 4, 0.190, C['green'])
    # the short jackstaff in the stem's head, the bell on the companion's after face
    e = V((XF - 0.16, 0, zs(XF - 0.16))); sweep(A, [e, e + V((0.05, 0, 0.92))], 0.0125, w, 8); lathe(A, e + V((0.05, 0, 0.92)), up, [(0, 0.012), (0.006, 0.022), (0.020, 0.024), (0.034, 0.014), (0.038, 0.002)], C['brass'], 12)

def afterdeck(A):
    """abaft the house: the net pen of boards round the tubs' place, the setting roller in the stern's bulwark, bitts by the fairleads, the staff, the manhole"""
    hi = Q == 2; up = V((0, 0, 1)); s, w = C['steel'], C['white']; x0, x1, y0, y1 = BINGE
    xs_ = set_x(); zc = zs(0.1) + 0.004
    if hi:
        for dy in (-0.25, 0.25): obb(A, (xs_ + 0.080, SETY + dy, zc + 0.055), (0.095, 0, 0), (0, 0.006, 0), up * 0.062, s, 0.004)
        obb(A, (xs_ + 0.080, SETY, zc - 0.001), (0.095, 0, 0), (0, 0.262, 0), up * 0.005, s, 0.002); lathe(A, (xs_ + 0.060, SETY - 0.240, zc + 0.058), (0, 1, 0), [(-0.008, 0.014), (0.002, 0.046), (0.016, 0.050), (0.240, 0.045), (0.464, 0.050), (0.478, 0.046), (0.488, 0.014)], C['rubber'], 20); [lathe(A, (xs_ + 0.060, SETY + sg * 0.256, zc + 0.058), (0, sg, 0), [(0, 0.020), (0.010, 0.019), (0.014, 0.008)], C['galv'], 8) for sg in (1, -1)]
    elif Q: sweep(A, [(xs_ + 0.06, SETY - 0.24, zc + 0.058), (xs_ + 0.06, SETY + 0.24, zc + 0.058)], 0.05, C['rubber'], 6)
    if not Q: return
    B_ = [(x1, y0), (x1, y1), (2.22, y1 - 0.01), (2.04, 2.07), (x0, 1.93), (x0, -1.95), (2.04, -2.09), (2.22, y0 + 0.03)]      # (its after corners cut, along the bulwark)
    for i, (a, b) in enumerate(zip(B_, B_[1:] + B_[:1])):
        hh = BINGE_HS if i == 0 else BINGE_H
        n = max(1, round(math.dist(a, b) / 1.1)); P = [(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)) for k in range(n + 1)]; e = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); nn = V((-e.y, e.x, 0)); m = 1 if hh < 0.3 else 3
        for p, q in zip(P, P[1:]):
            u, v = dkp(*p), dkp(*q)
            for j in range(m): h_ = 0.024 + 0.066 + (hh - 0.03) / m * j; r_ = min(0.066, (hh - 0.03) / m / 2 - 0.008); obb(A, (u + v) / 2 + up * h_, (v - u) / 2 - e * 0.004, nn * 0.016, up * r_, C['timber'], 0.004 if hi else 0)
        if hi:
            for p in P[:-1]: c = dkp(*p); obb(A, c + up * (hh / 2) + nn * 0.026, e * 0.024, nn * 0.010, up * (hh / 2), C['galv'], 0.002); [bolts(A, [c + nn * 0.036 + up * z], nn, 'galv', 0.010) for z in ((0.09,) if m == 1 else (0.09, 0.26, 0.43))]
    if not hi: return
    for x, y in ((x0 - 0.10, -0.95), (x0 - 0.10, 0.60), (x1 + 0.12, y0 + 0.35), (x1 + 0.12, y1 - 0.35)): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.036), (0.005, 0.032)], s, 10); F.atorus(A, c + V((0.012, 0, 0.013)), (0.25, 0.1, 1), 0.026, 0.0060, lambda t: s, seg=10, rseg=4)
    for sg in (1, -1): bitts(A, 1.52, sg * 1.20, sdeck(1.52, 1.20), C['kant'], h=0.36, r=0.055, gap=0.24, along=(0.62, sg * 1.0)); c = dkp(1.52, sg * 1.20, 0.17); [F.atorus(A, c + V((0.62, sg, 0)).normalized() * 0.12 + up * (0.027 * j), (0.02 * j, 0.03, 1), 0.071, 0.0145, lambda t: C['green'], seg=14, rseg=5) for j in range(3)]
    c = dkp(3.62, -1.52); lathe(A, c, up, [(0.0, 0.232), (0.006, 0.230), (0.007, 0.205), (0.001, 0.200), (0.0050, 0.196), (0.0055, 0.002)], [s, s, C['black'], C['black'], C['check']], 26, caps=False); [lathe(A, c + V((0.11 * math.cos(t), 0.11 * math.sin(t), 0.005)), up, [(0, 0.017), (0.0014, 0.016), (0.0008, 0.010), (0.0002, 0.002)], [s, C['black'], C['black']], 10, caps=False) for t in (0.6, 0.6 + math.pi)]
    p, d = bulw_n(3.72, zs(3.72) - 0.13, 1); hank(A, p, d, (1, 0, 0), 0.0130, 4, 0.170, C['green']); [F.seam(A, [dkp(x, lerp(-1, 1, k / 14) * (deck_y(x) - 0.03), 0.0006) for k in range(15)], lambda q: up, C['deck'], w=0.024, h=0.004) for x in (1.48, 3.46)]
    e = dkp(0.52, 0.0); q = V((0.34, 0, zs(0.2) + 1.62)); a = e.lerp(q, 0.0); lathe(A, e, up, [(0, 0.045), (0.008, 0.043), (0.010, 0.028), (0.16, 0.028), (0.162, 0.020)], w, 14); sweep(A, [e + up * 0.02, q], 0.0165, C['wheel'], 8); lathe(A, q, up, [(0, 0.016), (0.006, 0.028), (0.026, 0.031), (0.044, 0.018), (0.050, 0.002)], C['brass'], 12); obb(A, (0.245, 0, zs(0.2) - 0.06), (0.21, 0, 0), (0, 0.020, 0), up * 0.012, w, 0.003)

# ---------- under water: the heel, the rudder, the propeller in its aperture, the bilge keels, the anodes (the photographs from the slip) ----------
PROP = (2.66, 0.0, 1.42); PR = 0.86
RUDZ, RUDC = (0.20, 3.06), 1.16                                 # the rudder: from, to; its chord abaft the stock
def rudc(z):
    """the rudder's chord at the height z: round abaft, its top falling away from the stock (the builder's drawing), so all of it lies under water"""
    a, b = RUDZ; return RUDC * max(0.0, 1 - abs((z - (a + b) / 2) / ((b - a) / 2)) ** 2.5) ** 0.4
def underwater(A):
    """the heel from the keel to the rudder's foot, the plate rudder with its straps, the bronze propeller on its shaft, the bilge keels, the zinc"""
    hi = Q == 2; af, s = C['af'], C['steel']; up = V((0, 0, 1)); za, zb = RUDZ; t_ = 0.020
    obb(A, (2.50, 0, 0.085), (0.78, 0, 0), (0, 0.090, 0), up * 0.065, af, 0.012 if hi else 0)
    n_ = 24 if hi else 10 if Q else 6; ZR_ = [(za + zb) / 2 - (zb - za) / 2 * math.cos(math.pi * k / n_) for k in range(n_ + 1)]
    F.prism_side(A, [(XRS + 0.10, za)] + [(XRS - max(0.02, rudc(z)), z) for z in ZR_] + [(XRS + 0.10, zb)], -t_, t_, af)
    sweep(A, [(XRS, 0, 0.12), (XRS, 0, zr(XRS) + 0.06)], 0.062, af, 14 if hi else 4)
    if not Q: return
    px, py, pz = PROP; sweep(A, [(px + 0.10, 0, pz), (X_KA + 0.10, 0, pz)], 0.080, s, 12 if hi else 5)
    F.propeller(A, PROP, (1, 0, 0), PR, C['prop'], n=4, hub=0.23, pitch=0.80, skew=0.20, cpp=False, fine=hi)
    if not hi: return
    lathe(A, (X_KA - 0.10, 0, pz), (1, 0, 0), [(0, 0.10), (0.004, 0.150), (0.09, 0.160), (0.12, 0.19), (0.40, 0.19)], af, 20, caps=False)
    for z in (0.50, 1.07, 1.64, 2.21, 2.78):                    # the straps round the stock and over the plate, riveted, as long as the blade is there
        L_ = min(0.88, min(rudc(z - 0.05), rudc(z + 0.05)) - 0.10)
        for sg in (1, -1): obb(A, (XRS - L_ / 2, sg * (t_ + 0.008), z), (L_ / 2, 0, 0), (0, 0.009, 0), up * 0.045, af, 0.004); rivets(A, [(V((XRS - 0.12 - 0.14 * k, sg * (t_ + 0.0165), z)), V((0, sg, 0))) for k in range(6) if 0.12 + 0.14 * k < L_ - 0.03], 'af', 0.018, 0.010)
        lathe(A, (XRS, 0, z - 0.050), up, [(0, 0.064), (0.002, 0.082), (0.098, 0.082), (0.100, 0.064)], af, 16, caps=False)
    lathe(A, (XRS, 0, zr(XRS) - 0.09), up, [(0, 0.064), (0.002, 0.110), (0.10, 0.125), (0.16, 0.14)], af, 18, caps=False); lathe(A, (XRS, 0, 0.140), up, [(0, 0.105), (0.05, 0.100), (0.055, 0.064)], af, 16, caps=False)
    for sg in (1, -1):
        X = [6.4 + 0.5 * k for k in range(14)]; zb_ = 1.42; P = [outside(x, zb_, sg)[0] for x in X]
        D_ = [(lambda n: V((0, n.y, min(n.z, -0.45 * abs(n.y)))).normalized())(outside(x, zb_, sg)[1]) for x in X]; H_ = [0.20 * ss(0.0, 0.5, x - X[0]) * ss(0.0, 0.5, X[-1] - x) + 0.012 for x in X]
        F.loft(A, [[p - d * 0.03 + e * 0.009, p + d * h + e * 0.006, p + d * h - e * 0.006, p - d * 0.03 - e * 0.009] for p, d, h, e in [(p, d, h, V((0, -d.z, d.y))) for p, d, h in zip(P, D_, H_)]], lambda i: af, cap0=True, cap1=True); sweep(A, [p + d * h for p, d, h in zip(P, D_, H_)], 0.014, af, 6)
        for x, z in ((5.15, 1.02), (7.9, 1.02), (12.4, 1.10), (15.8, 1.55), (3.55, 2.10)):
            p, n = outside(x, z, sg); t = V((1, -n.x / max(0.2, abs(n.y)) * (1 if n.y > 0 else -1), 0)).normalized(); F.anode(A, p, n, t, C['anode'], L=0.42, w=0.12, t=0.045, m_strap=af)
        for x, z in ((XRS - 0.74, 0.84), (XRS - 0.74, 2.10)): F.anode(A, V((x, sg * (t_ + 0.001), z)), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.10, t=0.035, m_strap=af)
    p, n = outside(11.3, 0.95, 1); lathe(A, p - n * 0.01, n, [(0, 0.092), (0.030, 0.090), (0.040, 0.076), (0.041, 0.002)], C['dark'], 18, caps=False)
    p, n = outside(7.0, 1.70, -1); u = V((0, 0, 1)).cross(n).normalized(); v = n.cross(u); obb(A, p + n * 0.004, u * 0.17, v * 0.13, n * 0.008, af, 0.003); [obb(A, p + n * 0.0125 + v * (0.036 * k), u * 0.145, v * 0.007, n * 0.002, C['black'], 0) for k in range(-3, 4)]
# ---------- the rig: the raked mast with its two legs, the winch on it, the derrick topped up, the stays; the mast aft; what stands on the wheelhouse's roof; the lanterns ----------
MZT = 13.62; COL = 10.10                # the mast's top; the collar where its legs come in
def masthead_lantern(A, c, R=0.045, H=0.09):
    """the masthead light: its lens an arc of 225 degrees, 112.5 on each side of ahead (COLREG annex I 9(a)), the housing closing it aft, base and cap with its eye"""
    f, s_, up = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); half = math.radians(112.5); D_ = [f * math.cos(-half + 2 * half * k / 16) + s_ * math.sin(-half + 2 * half * k / 16) for k in range(17)]
    lo, hi = [A.v(c + d * R - up * (H / 2)) for d in D_], [A.v(c + d * R + up * (H / 2)) for d in D_]
    for k in range(16): A.f([lo[k], lo[k + 1], hi[k + 1], hi[k]], C['lampW'], D_[k] + D_[k + 1])
    obb(A, c - f * (0.58 * R), f * (0.42 * R), s_ * (R * 0.93), up * (H / 2), C['frame'], 0.003)
    lathe(A, c - up * (H / 2 + 0.034), up, [(0.0, R * 0.55), (0.006, R + 0.004), (0.034, R + 0.006), (0.0345, 0.004)], C['frame'], 16); lathe(A, c + up * (H / 2 - 0.0005), up, [(0.0, R + 0.008), (0.010, R + 0.008), (0.020, R * 0.60), (0.024, 0.006)], C['frame'], 16)

def mp(z, dx=0.0, y=0.0): return V((mx(z) + dx, y, z))
def mr(z): return lerp(0.158, 0.136, (z - 5.0) / (COL - 5.0)) if z <= COL + 0.16 else lerp(0.100, 0.056, (z - COL) / (MZT - COL))
LEGF = (17.80, 1.30)                    # the legs' feet: x, y
def white_z(): return MZT + 0.19        # the masthead light over it (20 m and over: rule 23, 225 degrees forward)
FISH_R, FISH_W = 13.20, 11.12; FARM = 0.42      # the fishing lights on their arms forward of the mast, red over white
SIDE = (9.34, HY + 0.02, BDZ + 0.45)    # the side lights on their screens at the boat deck's forward corners
AM = (4.72, 0.0); AMT = 11.55           # the mast aft: its foot on the boat deck, its top
def am(z): return V((AM[0] - 0.022 * (z - BDZ), 0, z))
def amr(z): return lerp(0.094, 0.044, max(0.0, z - 7.2) / (AMT - 7.2))
STERN_L = (3.985, 0.34, BDZ + 1.03)     # the stern light on the boat deck's after rail
RADP = (7.62, WR + RH + 0.085 + 0.52)   # the open array's post on the roof (the scanner is the game's): x, its plate's top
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

def boom():
    """the derrick, topped up steeply abaft the mast and a hair to port: from the wheel it stands before the mast and hides nothing more"""
    a = V((mx(6.86) - 0.40, 0.0, 6.86)); x = 14.32; return a, V((x, SKIP[1] * (1 - (x - SKIP[0]) / (mx(8.3) - SKIP[0])), 11.45))
def fore_mast(A):
    """the mast: a stout tube from the deck to the collar, a thinner one over it; the two legs with their ties; the ladder's rungs, the winch on its fore side, the derrick, blocks, stays, lamps"""
    hi = Q == 2; m, g, s, w, dk = C['mast'], C['galv'], C['steel'], C['white'], C['iron']; up = V((0, 0, 1)); fw = V((1, 0, 0)); zd = sdeck(MX0, 0); ax = (mp(12.0) - mp(6.0)).normalized(); n_ = 22 if hi else 7 if Q else 4
    lathe(A, mp(zd - 0.01), ax, [(z - zd, mr(z)) for z in ((zd, 7.0, 8.5, COL + 0.16) if hi else (zd, COL + 0.16))] + [(COL + 0.20 - zd, 0.100)] + [(z - zd, mr(z)) for z in ((11.0, 12.2, MZT) if hi else (MZT,))] + [(MZT + 0.01 - zd, 0.02)], m, n_, caps=False)
    L = []
    for sg in (1, -1): a = V((LEGF[0], sg * LEGF[1], sdeck(*LEGF) - 0.005)); b = mp(COL - 0.02, 0.06, sg * 0.10); L.append((a, b)); sweep(A, [a, b], 0.074, m, 16 if hi else 5 if Q else 3)
    at = lambda k, z: L[k][0].lerp(L[k][1], (z - L[k][0].z) / (L[k][1].z - L[k][0].z)); zt = 7.62
    if Q: sweep(A, [at(0, zt), at(1, zt)], 0.040, m, 10 if hi else 4); [sweep(A, [at(k, zt), mp(zt - 0.10, 0.06)], 0.032, m, 9 if hi else 3) for k in (0, 1)]
    h0, tip = boom(); bd = (tip - h0).normalized(); bl = (tip - h0).length; Q and lathe(A, h0, bd, [(0, 0.050), (0.10, 0.084), (bl * 0.55, 0.092), (bl - 0.05, 0.066), (bl, 0.060), (bl + 0.004, 0.02)] if hi else [(0, 0.08), (bl, 0.07)], m, 18 if hi else 5, caps=not hi)
    # the lights: the masthead light over the top, the fishing lights on their arms
    if Q:
        masthead_lantern(A, mp(white_z())); sweep(A, [mp(MZT - 0.01), mp(white_z() - 0.05)], 0.020, m, 8 if hi else 3)
        for z, k in ((FISH_R, 'R'), (FISH_W, 'W')): p = mp(z, FARM); F.allround_lantern(A, p, C['lamp' + k], C['frame'], R=0.042, H=0.08); q = mp(z - 0.11, mr(z) - 0.01); (strut(A, q, p + V((0.04, 0, -0.092)), 0.070, 0.012, m) if hi else sweep(A, [q, p - up * 0.09], 0.02, m, 3)); hi and strut(A, q - up * 0.16, p + V((-0.05, 0, -0.098)), 0.034, 0.010, m)
    # the winch: a gear case held on the mast's fore side, two drums out from it with their flanges, a warping head outside each
    wc = mp(7.50, mr(7.5) + 0.17); y_ = V((0, 1, 0))
    if Q and not hi: obox(A, wc, (0.16, 0, 0), (0, 0.13, 0), up * 0.30, w); sweep(A, [wc - y_ * 0.56, wc + y_ * 0.56], 0.13, g, 6)
    if not hi: return
    for z in (7.30, 7.70): clampring(A, mp(z), ax, mr(z), m, 0.060); obb(A, mp(z, mr(z) + 0.02), (0.045, 0, 0), y_ * 0.085, up * 0.030, w, 0.004)
    obb(A, wc, (0.130, 0, 0), y_ * 0.120, up * 0.300, w, 0.045); obb(A, wc + V((0.120, 0, -0.05)), (0.050, 0, 0), y_ * 0.075, up * 0.170, w, 0.025); bolts(A, [wc + V((0.131, a * 0.095, b * 0.255)) for a in (1, -1) for b in (1, 0.45, -0.95)], fw, 'galv', 0.012)
    for sg in (1, -1):
        o = wc + y_ * (sg * 0.115) + up * 0.02; lathe(A, o, y_ * sg, [(0, 0.115), (0.020, 0.112), (0.024, 0.215), (0.042, 0.215), (0.046, 0.128), (0.130, 0.128), (0.214, 0.128), (0.218, 0.215), (0.236, 0.215), (0.240, 0.060), (0.262, 0.058), (0.266, 0.088), (0.285, 0.090), (0.330, 0.062), (0.410, 0.056), (0.452, 0.072), (0.470, 0.098), (0.482, 0.098), (0.486, 0.010)], [w, w, w, w, dk, dk, w, w, w, g, g, g, g, g, g, g, g, g], 26)
        for k in range(7): F.atorus(A, o + y_ * (sg * (0.056 + 0.0122 * 2 * (k * 0.5 + 0.0) * 2.0)), y_, 0.131, 0.0085, lambda t: dk, seg=20, rseg=4)
        for k in range(6): t = 2 * math.pi * k / 6; e = V((math.cos(t), 0, math.sin(t))); obb(A, o + y_ * (sg * 0.240) + e * 0.150, e * 0.058, y_ * 0.006, e.cross(y_) * 0.007, w, 0.002)
    lathe(A, wc - up * 0.300, -up, [(0, 0.070), (0.012, 0.068), (0.016, 0.052), (0.150, 0.052), (0.160, 0.030)], C['blue'], 16); sweep(A, bend([wc + V((-0.05, 0.05, -0.28)), wc + V((-0.06, 0.06, -0.55)), mp(6.4, 0.165, 0.055), mp(5.3, 0.172, 0.055)], 0.08, 4), 0.0130, C['black'], 7); sweep(A, bend([wc + V((-0.05, -0.05, -0.28)), wc + V((-0.06, -0.06, -0.55)), mp(6.4, 0.165, -0.055), mp(5.3, 0.172, -0.055)], 0.08, 4), 0.0130, C['black'], 7)
    q = mp(6.55, 0.165, 0.10); obb(A, q + V((0.02, 0.03, 0)), (0.040, 0, 0), (0, 0.10, 0), up * 0.050, g, 0.006); [(sweep(A, [q + V((0.03, -0.03 + 0.055 * k, 0.05)), q + V((0.05, -0.03 + 0.055 * k, 0.17))], 0.0065, s, 6), lathe(A, q + V((0.05, -0.03 + 0.055 * k, 0.165)), up, [(0, 0.006), (0.008, 0.014), (0.022, 0.014), (0.030, 0.005)], C[c_], 10)) for k, c_ in enumerate(('red', 'black', 'black'))]
    # her foot in its flange, the collar and what is welded on it
    lathe(A, mp(zd - 0.004), dk_n(MX0, 0), [(0, 0.300), (0.018, 0.298), (0.022, 0.160)], m, 26, caps=False); bolts(A, [(lambda q: dkp(q.x, q.y, 0.017))(mp(zd) + V((0.255 * math.cos(t), 0.255 * math.sin(t), 0))) for t in [math.pi * k / 4 + 0.2 for k in range(8)]], dk_n(MX0, 0), 'galv', 0.015)
    for k in range(6): t = math.pi * k / 3 + 0.5; d = V((math.cos(t), math.sin(t), 0)); e = V((-d.y, d.x, 0)) * 0.006; o = mp(zd); [A.poly([o + d * p + up * q + e * j for p, q in ((0.150, 0.018), (0.285, 0.018), (0.285, 0.035), (0.140, 0.260))], m, e * j) for j in (1, -1)]; A.poly([o + d * 0.285 + up * 0.035 + e, o + d * 0.285 + up * 0.035 - e, o + d * 0.140 + up * 0.260 - e, o + d * 0.140 + up * 0.260 + e], m, d + up)
    clampring(A, mp(COL + 0.10), ax, 0.138, m, 0.055); clampring(A, mp(COL - 0.16), ax, 0.139, m, 0.050)
    for sg in (1, -1):                                          # (a plate between the mast and each leg under the collar)
        a, b = L[0 if sg > 0 else 1]; leg = lambda z: a.lerp(b, (z - a.z) / (b.z - a.z)); dh = leg(COL - 0.6) - mp(COL - 0.6); dh = V((dh.x, dh.y, 0)).normalized(); nn = V((-dh.y, dh.x, 0)) * 0.006; P4 = [mp(COL - 0.10) + dh * 0.10, leg(COL - 0.16), leg(COL - 0.74), mp(COL - 0.44) + dh * 0.10]
        [A.poly([p + nn * k for p in P4], m, nn * k) for k in (1, -1)]; A.poly([P4[2] + nn, P4[2] - nn, P4[3] - nn, P4[3] + nn], m, -up)
        foot(A, a + up * 0.004, 0.140, m); bolts(A, [a + V((0.112 * math.cos(t), 0.112 * math.sin(t), 0.012)) for t in (0.6, 2.2, 3.8, 5.4)], up, 'galv', 0.013); d = (b - a).normalized(); clampring(A, a.lerp(b, 0.355), d, 0.074, m, 0.018); clampring(A, a.lerp(b, 0.72), d, 0.074, m, 0.018)
    # the rungs all the way up to port, the cables down the starboard side in their clips
    for k in range(27):
        z = zd + 0.42 + 0.300 * k
        if abs(z - COL) < 0.24 or z > MZT - 0.25: continue
        r = mr(z); t = 2.25 if z < COL else 1.571; d = V((math.cos(t), math.sin(t), 0)); e = V((-d.y, d.x, 0)); o = mp(z); w2 = 0.145 if z < COL else 0.115; sweep(A, bend([o + e * w2 * 0.7 + d * (r * 0.62), o + e * w2 + d * (r + 0.115), o - e * w2 + d * (r + 0.115), o - e * w2 * 0.7 + d * (r * 0.62)], 0.03, 3), 0.0100, m, 6)
    for k, zc in ((0, FISH_R - 0.1), (1, FISH_W - 0.1), (2, MZT - 0.1)): f = lambda z, o=0.0: mp(z, (mr(z) + 0.010 + o) * math.cos(-1.9 - 0.12 * k), (mr(z) + 0.010 + o) * math.sin(-1.9 - 0.12 * k)); sweep(A, [f(z) for z in [q for q in (zc, 12.4, 11.6, 10.9) if q <= zc] + [COL + 0.24]] + [f(COL + 0.20, 0.055), f(COL + 0.05, 0.022), f(COL - 0.24, 0.018)] + [f(z) for z in (9.2, 8.0, 6.6, 5.35)], 0.0075, C['black'], 6)
    for z in (12.9, 12.0, 11.4, 10.6, 9.5, 8.8, 8.0, 7.05, 6.3, 5.6): q = mp(z, (mr(z) + 0.004) * math.cos(-2.02), (mr(z) + 0.004) * math.sin(-2.02)); d = V((math.cos(-2.02), math.sin(-2.02), 0)); obb(A, q + d * 0.012, d * 0.006, V((-d.y, d.x, 0)) * 0.036, up * 0.008, g, 0.001)
    # the small yard at the top with its bent stay, the floodlights under the collar, a pair of lamps over the deck
    q = mp(MZT - 0.16); sweep(A, [q - y_ * 0.50, q + y_ * 0.50], 0.020, m, 9); [(strut(A, q + y_ * (sg * 0.34) - up * 0.008, mp(MZT - 0.46, 0, sg * 0.050), 0.028, 0.012, m, up=(1, 0, 0)), rblock(A, q + y_ * (sg * 0.44) - up * 0.014, (0, 0, -1), C['timber'], 0.034, 1)) for sg in (1, -1)]
    for z, d, dx in ((9.52, (-1, 0.05, -1.0), -1), (11.75, (-1, 0, -0.7), -1), (9.52, (1, 0, -1.0), 1)):
        for sg in ((0.55, -0.55) if z < 10 else (0,)): p = mp(z, dx * (mr(z) + 0.16), sg * 0.30); flood(A, p, d, C, post=None, w=0.130, h=0.070, dep=0.052); obb(A, p + V((-dx * 0.09, -sg * 0.10, 0.078)), (0.10, 0, 0), (0, 0.030 + abs(sg) * 0.16, 0), up * 0.005, g, 0.001)
    # the derrick: its heel in the gooseneck, the bands and the double block at its tip, the topping lift to the collar, the runner down to the winch, the hook made fast at its heel
    gz = h0.z; obb(A, mp(gz - 0.05, -mr(gz) - 0.080), (0.085, 0, 0), y_ * 0.055, up * 0.115, m, 0.006); lathe(A, mp(gz - 0.20, -mr(gz) - 0.205), up, [(0, 0.044), (0.012, 0.046), (0.250, 0.046), (0.262, 0.030)], g, 14); [obb(A, h0 + bd * 0.02 + y_ * (0.044 * e), bd * 0.090, y_ * 0.010, bd.cross(y_) * 0.045, m, 0.004) for e in (1, -1)]; lathe(A, h0 - y_ * 0.075, y_, [(0, 0.022), (0.150, 0.022)], s, 10); [clampring(A, tip - bd * k, bd, 0.066, g, 0.040) for k in (0.09, 0.34)]; clampring(A, h0 + bd * 1.6, bd, 0.088, g, 0.030)
    tb = mp(COL + 0.02, -mr(COL) - 0.03); obb(A, tb + V((-0.02, 0, 0)), (0.055, 0, 0), y_ * 0.009, up * 0.050, m, 0.003); t2 = tip - bd * 0.09 + up * 0.075; dd = (t2 - tb).normalized(); rblock(A, tb + dd * 0.055, dd, C['orange'], 0.062, 2); rblock(A, t2 - dd * 0.010, -dd, C['orange'], 0.062, 2); [wire(A, tb + dd * 0.19 + y_ * o, t2 - dd * 0.15 + y_ * o, dk, 0.0065) for o in (-0.020, 0.0, 0.020)]
    q = tip - bd * 0.20 - V((0.075, 0, 0.02)); rblock(A, q, (-0.15, 0, -1), C['orange'], 0.062, 1); hk = h0 + bd * 0.72 + V((-0.30, 0.0, 0)); wire(A, q + V((-0.07, 0, -0.10)), hk + up * 0.16, dk, 0.0065); lathe(A, hk + up * 0.10, up, [(0, 0.012), (0.01, 0.050), (0.055, 0.050), (0.065, 0.012)], C['yellow'], 12); sweep(A, [hk + up * 0.10, hk, hk + V((0, 0.030, -0.045)), hk + V((0, 0.010, -0.090)), hk + V((0, -0.045, -0.060)), hk + V((0, -0.045, -0.030))], 0.012, s, 7); wire(A, hk + V((0, 0, -0.075)), h0 + bd * 0.10 + V((-0.06, 0, 0)), C['green'], 0.0075, 0.02, 4)
    wire(A, q + V((0.02, -0.05, -0.10)), h0 + bd * 1.6 + V((-0.02, -0.105, 0.0)), dk, 0.0065); wire(A, h0 + bd * 1.6 + V((-0.02, -0.105, 0)), wc + V((-0.10, -0.24, 0.13)), dk, 0.0065)
    for k in (0.10, 0.125): sweep(A, bend([h0 + bd * 0.35 + V((-k + 0.01, 0.03, 0)), h0 + bd * (bl * 0.5) + V((-k, 0.03, 0)), h0 + bd * (bl - 0.45) + V((-k + 0.02, 0.03, 0))], 0.4, 3), 0.0105, C['black'], 6)
    q2 = h0 + bd * (bl - 0.42) + V((-0.085, 0.03, 0)); obb(A, q2, bd * 0.055, y_ * 0.045, bd.cross(y_) * 0.030, g, 0.005); [lathe(A, q2 + bd * 0.05 + y_ * (e * 0.022), bd, [(0, 0.013), (0.03, 0.013), (0.034, 0.008), (0.055, 0.008)], C['brass'], 8) for e in (1, -1)]; sweep(A, bend([q2 + bd * 0.10 + y_ * 0.022, q2 + bd * 0.20 + y_ * 0.03, tip - bd * 0.12 + V((-0.02, 0.055, 0))], 0.04, 3), 0.0095, C['black'], 6)
    sweep(A, bend([h0 + bd * 0.35 + V((-0.09, 0.03, 0)), h0 + V((-0.10, 0.06, 0.05)), mp(6.30, -0.32, 0.09), mp(6.05, -0.17, 0.06), mp(5.34, -0.175, 0.05)], 0.10, 4), 0.0105, C['black'], 6); [clampring(A, h0 + bd * t + V((-0.055, 0.02, 0)), bd, 0.082, C['black'], 0.012) for t in (1.0, 2.4, 3.6)]
    # the stays: the shrouds from the collar to the rail, two forestays to the stem's head, the preventers aft down to the rail
    for sg in (1, -1):
        for x, zs_t in ((15.36, COL - 0.02), (15.62, 12.55)): p = cap_at(x, sg) + V((0, -sg * 0.03, 0.055)); stay(A, mp(zs_t, -0.02, sg * (mr(zs_t) + 0.02)), p); obb(A, p - up * 0.030, (0.040, 0, 0), (0, 0.008, 0), up * 0.040, s, 0.002); obb(A, p - up * 0.057, (0.062, 0, 0), (0, 0.032, 0), up * 0.006, C['kant'], 0.002)
        e = V((XF - 0.30, sg * 0.055, zs(XF - 0.3) + 0.05)); stay(A, mp(12.60, mr(12.6), sg * 0.03), e); obb(A, e - up * 0.030, (0.040, 0, 0), (0, 0.007, 0), up * 0.036, s, 0.002)
    clampring(A, mp(12.58), ax, mr(12.58), g, 0.045)

def after_mast(A):
    """the mast aft of the funnel: a white pipe with a yard on its top, struts to the boat deck, lamps, a loudhailer, the halyards; the stern light on the rail"""
    hi = Q == 2; m, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); y_ = V((0, 1, 0)); zd = bz(*AM) - 0.005; ax = (am(9.0) - am(7.0)).normalized()
    lathe(A, am(zd), ax, [(0, amr(zd))] + [(z - zd, amr(z)) for z in ((7.2, 8.6, 10.0, AMT) if hi else (AMT,))] + [(AMT - zd + 0.010, 0.015)], m, 18 if hi else 5 if Q else 3, caps=False)
    if Q: sweep(A, [am(AMT - 0.10) - y_ * 0.55, am(AMT - 0.10) + y_ * 0.55], 0.024, m, 10 if hi else 3); F.stern_lantern(A, STERN_L, (-1, 0, 0), C['lampW'], C['frame'], R=0.036, H=0.065)
    if not hi: return
    lathe(A, am(zd), up, [(0, 0.190), (0.014, 0.188), (0.018, 0.096)], m, 22, caps=False); bolts(A, [am(zd + 0.014) + V((0.155 * math.cos(t), 0.155 * math.sin(t), 0)) for t in [math.pi * k / 3 for k in range(6)]], up, 'galv', 0.012); lathe(A, am(8.40), ax, [(0, amr(8.4)), (0.02, 0.095), (0.16, 0.095), (0.18, amr(8.6))], m, 18, caps=False)
    [strut(A, am(AMT - 0.115) + y_ * (0.40 * sg), am(AMT - 0.50) + y_ * (0.040 * sg), 0.028, 0.012, m, up=(1, 0, 0)) for sg in (1, -1)]
    for sg in (1, -1): p = V((4.30, sg * 1.02, bz(4.3, 1.0) + 0.01)); sweep(A, [am(8.46) + y_ * (sg * 0.05), p], 0.026, m, 10); foot(A, p, 0.070, m)
    for k in range(11): z = 7.05 + 0.32 * k + (0.02 if k > 4 else 0); r = amr(z); o = am(z); sweep(A, bend([o + V((-r * 0.6, -0.11, 0)), o + V((-r - 0.10, -0.14, 0)), o + V((-r - 0.10, 0.14, 0)), o + V((-r * 0.6, 0.11, 0))], 0.03, 3), 0.0095, m, 6)
    # the stays forward to the boat deck's corners and aft to its rail's foot, the triatic stay's end shackled in, the halyards on their cleats
    for sg in (1, -1): p = V((6.28, sg * (HY - 0.10), bz(6.28, 2.3) + 0.055)); stay(A, am(10.9) + y_ * (sg * 0.05), p); obb(A, p - up * 0.026, (0.030, 0, 0), (0, 0.007, 0), up * 0.030, s, 0.002); p = V((4.16, sg * (HY - 0.16), bz(4.16, 2.3) + 0.055)); stay(A, am(11.0) + y_ * (sg * 0.05), p); obb(A, p - up * 0.026, (0.030, 0, 0), (0, 0.007, 0), up * 0.030, s, 0.002)
    clampring(A, am(10.95), ax, amr(10.95), g, 0.040)
    for sg in (1, -1): q = am(AMT - 0.124) + y_ * (0.48 * sg); rblock(A, q, (0, 0, -1), C['timber'], 0.030, 1); [wire(A, q + V((o, 0, -0.08)), am(7.75) + V((-0.02 + o * 0.5, sg * 0.120, 0)), C['rope'], 0.0045) for o in (-0.022, 0.022)]; F.cleat(A, am(7.72) + y_ * (sg * amr(7.72)), (0, sg, 0), (0, 0, 1), 0.17, g)
    # the lamps that light the after deck and the boat deck, the all-round anchor light's lamp box, the loudhailer
    for z, d in ((9.10, (-1, 0, -1.0)), (9.62, (0, 1, -1.0))): dv = V((d[0], d[1], 0)); p = am(z) + dv * (amr(z) + 0.15); flood(A, p, d, C, post=None, w=0.125, h=0.066, dep=0.050); obb(A, p - dv * 0.08 + up * 0.074, dv * 0.095, V((-dv.y, dv.x, 0)) * 0.026, up * 0.005, g, 0.001)
    q = am(10.35) + V((0.045, 0, 0)); obb(A, q + V((0.02, 0, 0)), (0.03, 0, 0), (0, 0.018, 0), up * 0.030, s, 0.003); lathe(A, q + V((0.05, 0, 0)), (1, 0, -0.12), [(0, 0.030), (0.06, 0.036), (0.09, 0.042), (0.19, 0.100), (0.198, 0.104), (0.19, 0.094), (0.10, 0.034), (0.095, 0.002)], C['mast'], 22, caps=False)
    f = lambda z, k: am(z) + V((-0.6 * (amr(z) + 0.009), -0.8 * (amr(z) + 0.009) - 0.0 + 0.014 * k, 0)); [sweep(A, [f(z, k) for z in (9.6 - 0.5 * k, 8.75, 8.5, 7.6, 6.60)], 0.0070, C['black'], 6) for k in (0, 1)]
    x, y, z = STERN_L; rz = bz(4.03, y) + 0.954; clampring(A, (4.03, y, rz), (0, 1, 0), 0.0175, s, 0.040); obb(A, ((x + 4.03) / 2 - 0.004, y, rz + 0.022), (0.050, 0, 0), (0, 0.034, 0), up * 0.004, s, 0.002); sweep(A, [(x, y, rz + 0.022), (x, y, z - 0.036)], 0.013, s, 9); sweep(A, bend([(x + 0.03, y, z - 0.03), (4.03, y - 0.05, rz - 0.025), (4.03, y - 0.40, rz - 0.022)], 0.03, 3), 0.0055, C['black'], 6)

def lamp_on_yoke(A, c, h, r, d, m='white'):
    """a round searchlight on a post: its foot, the yoke, the drum with its rim and cooling bands, the glass. c the foot, h how high its middle stands"""
    up = V((0, 0, 1)); c = V(c); d = V(d).normalized(); s_ = V((-d.y, d.x, 0)).normalized(); o = c + up * h; W = C[m]
    lathe(A, c, up, [(0, r * 0.62), (0.010, r * 0.60), (0.015, r * 0.24), (h - r * 1.36, r * 0.22), (h - r * 1.34, r * 0.34), (h - r * 1.22, r * 0.34)], W, 16)
    Y = [o + s_ * (r * 1.16 * math.cos(t)) - up * (r * 1.24 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]]; sweep(A, Y, r * 0.10, W, 7); [lathe(A, o + s_ * (r * 1.02 * e), s_ * e, [(0, r * 0.13), (r * 0.24, r * 0.13), (r * 0.26, r * 0.20), (r * 0.36, r * 0.20), (r * 0.38, r * 0.04)], C['steel'], 10) for e in (1, -1)]
    lathe(A, o - d * (r * 0.72), d, [(0, r * 0.20), (r * 0.10, r * 0.52), (r * 0.40, r * 0.80), (r * 0.46, r * 0.84), (r * 0.50, r * 0.80), (r * 0.78, r * 0.92), (r * 1.10, r * 0.97), (r * 1.14, r * 1.05), (r * 1.26, r * 1.05), (r * 1.28, r * 0.94), (r * 1.20, r * 0.92)], W, 26); lathe(A, o + d * (r * 0.47), d, [(0, r * 0.925), (r * 0.05, r * 0.60), (r * 0.075, r * 0.02)], C['lens'], 24, caps=False)
def roof_gear(A):
    """on the wheelhouse's roof as on the photographs: the big searchlight over the front, a smaller one at each side, black floodlights, the scanner's post, whips, the red horn, a vent, the side lights
    on the boat deck's rail"""
    hi = Q == 2; s, w, g = C['steel'], C['white'], C['galv']; up = V((0, 0, 1)); R = lambda x, y, o=-0.002: V((x, y, crown(x, y) + o)); rx, rz = RADP
    if Q:
        for sg, m_ in ((1, C['lampR']), (-1, C['lampG'])):
            p = V((SIDE[0], sg * SIDE[1], SIDE[2])); F.side_lantern(A, p, (1, 0, 0), (0, sg, 0), m_, C['frame'], C['black'], R=0.045, H=0.075); b = V((SIDE[0] - 0.10, sg * (SIDE[1] - 0.055), SIDE[2] - 0.010)); (obb(A, b, (0.36, 0, 0), (0, 0.006, 0), up * 0.115, C['black'], 0.003) if hi else obox(A, b, (0.36, 0, 0), (0, 0.006, 0), up * 0.115, C['black']))
            if hi: obb(A, p - up * 0.060 + V((-0.02, -sg * 0.025, 0)), (0.080, 0, 0), (0, 0.034, 0), up * 0.005, s, 0.001); [clampring(A, V((SIDE[0] - 0.10 + dx, sg * (HY - 0.035), bz(9.2, 2.4) + 0.004 + 0.95 * f_)), (1, 0, 0), 0.0165, s, 0.022) for dx in (-0.24, 0.10) for f_ in (0.34, 0.66)]
        lathe(A, R(rx, 0), up, [(0, 0.150), (0.012, 0.148), (0.016, 0.080), (rz - crown(rx, 0) - 0.030, 0.074), (rz - crown(rx, 0) - 0.028, 0.150), (rz - crown(rx, 0) + 0.002, 0.150)] if hi else [(0, 0.08), (rz - crown(rx, 0), 0.08)], w, 20 if hi else 5)
    if not hi:
        if Q:
            for x, y, h, r in ((9.42, 0.30, 0.56, 0.185), (8.86, 1.34, 0.34, 0.125), (8.86, -1.34, 0.34, 0.125)): c = R(x, y); sweep(A, [c, c + up * (h - r)], 0.03, w, 3); lathe(A, c + V((-r * 0.6, 0, h)), (1, 0, 0), [(0, r * 0.5), (r * 1.2, r), (r * 1.21, 0.01)], w, 8)
        return
    bolts(A, [R(rx, 0, 0.010) + V((0.118 * math.cos(t), 0.118 * math.sin(t), 0)) for t in (0.4, 1.97, 3.54, 5.11)], up, 'steel', 0.010); [strut(A, R(rx, 0) + V((0.36 * math.cos(t), 0.36 * math.sin(t), 0.004)), V((rx, 0, crown(rx, 0) + 0.36)) + V((0.06 * math.cos(t), 0.06 * math.sin(t), 0)), 0.030, 0.012, w) for t in (0.0, 2.094, 4.189)]; sweep(A, bend([V((rx - 0.07, 0.02, rz - 0.05)), V((rx - 0.13, 0.04, rz - 0.20)), V((rx - 0.10, 0.03, crown(rx, 0) + 0.10)), R(rx - 0.20, 0.06, 0.02)], 0.06, 4), 0.0110, C['black'], 7)
    lamp_on_yoke(A, R(9.42, 0.30), 0.56, 0.185, (1, 0, -0.05)); lamp_on_yoke(A, R(8.90, 1.36), 0.34, 0.125, (1, 0.25, -0.12)); lamp_on_yoke(A, R(8.90, -1.36), 0.34, 0.125, (1, -0.25, -0.12))
    for y in (-0.52, 1.02): p = R(9.30 - 0.12 * abs(y), y, 0.115); obb(A, p, (0.085, 0, 0), (0, 0.215, 0), up * 0.095, C['black'], 0.012); A.poly([p + V((0.086, a, b)) for a, b in rr(0, 0, 0.37, 0.145, 0.015, 3)], C['lens'], fw_ := V((1, 0, 0))); [obb(A, p + V((0.090, k * 0.062, 0)), (0.0030, 0, 0), (0, 0.0025, 0), up * 0.074, C['dark'], 0) for k in (-2, -1, 0, 1, 2)]; [obb(A, p + V((0, 0.222 * e, -0.05)), (0.020, 0, 0), (0, 0.004, 0), up * 0.070, s, 0.001) for e in (1, -1)]
    # the horn on its bracket, the red drum of the fog signal, the whips, two GPS heads, the vent, a hatch, the bell on the front's edge
    q = R(9.02, -0.92); obb(A, q + up * 0.030, (0.050, 0, 0), (0, 0.040, 0), up * 0.032, s, 0.004); horn(A, q + V((0.0, 0, 0.090)), 0.36, C['red']); lathe(A, q + V((-0.10, 0, 0.090)), (1, 0, 0), [(0, 0.030), (0.008, 0.062), (0.050, 0.062), (0.060, 0.030)], C['red'], 18)
    for x, y, l, r in ((8.42, -1.52, 2.25, 0.0145), (6.75, 1.50, 2.05, 0.0145), (6.55, -1.46, 1.50, 0.0115)): b = R(x, y); lathe(A, b, up, [(0, 0.044), (0.010, 0.042), (0.014, 0.024), (0.100, 0.022), (0.105, 0.016)], s, 14); F.whip(A, b + up * 0.06, l, w, r0=r, r1=r * 0.36, m_foot=s, seg=9)
    for x, y, h_, r in ((8.20, 0.72, 0.30, 0.050), (7.05, -0.80, 0.22, 0.042)): b = R(x, y); lathe(A, b, up, [(0, 0.034), (0.008, 0.033), (0.012, 0.015), (h_, 0.014)], s, 12); lathe(A, b + up * (h_ - 0.004), up, [(0, 0.018), (0.005, r), (0.024, r * 1.06), (0.050, r * 0.7), (0.058, 0.003)], w, 20)
    F.mushroom_vent(A, R(6.85, 0.55), w, r=0.075, h=0.20, seg=16); c = R(6.92, -0.10 - 1.0 + 0.35)
    for x, y in ((8.55, -0.55), (7.10, 1.05)): c = R(x, y); F.atorus(A, c + up * 0.030, (0, 1, 0), 0.026, 0.0065, lambda t: s, seg=12, rseg=5); lathe(A, c, up, [(0, 0.034), (0.006, 0.032)], s, 12)
    T = [R(9.36, 0.18, 0.010), R(9.05, 0.10, 0.010), R(8.2, 0.10, 0.010), R(7.75, 0.12, 0.010)]; [sweep(A, [p + V((0, 0.018 * k, 0)) for p in T], 0.0075, C['black'], 6) for k in (0, 1, 2)]; [obb(A, R(x, 0.118, 0.012), (0.008, 0, 0), (0, 0.040, 0), up * 0.012, s, 0.001) for x in (8.95, 8.5, 8.05)]
    # two round lamps on the teak skirt, a lamp over each side door
    for sg in (1, -1): x = front_x(0.94, -0.032); n = V((0.85, sg * 0.52, 0)).normalized(); p = V((x + 0.012, sg * 0.94, 7.20)); lathe(A, p - n * 0.02, n, [(0, 0.052), (0.040, 0.050), (0.052, 0.060), (0.066, 0.060), (0.072, 0.048)], w, 18); lathe(A, p + n * 0.049, n, [(0, 0.049), (0.010, 0.030), (0.012, 0.002)], C['lens'], 16, caps=False)
    for sg in (1, -1): p = V((7.20, sg * (WY + 0.012), 8.68)); n = V((0, sg, 0)); lathe(A, p, n, [(-0.01, 0.050), (0.030, 0.050), (0.036, 0.075), (0.050, 0.075)], w, 16); lathe(A, p + n * 0.046, n, [(0, 0.070), (0.030, 0.062), (0.048, 0.030), (0.052, 0.002)], C['lens'], 16, caps=False)
# ---------- the dirt: a steel boat of 1978 worked every day: where it comes from and where it goes (skitt.py) ----------
def dirt():
    """the runs and the stains: grime, rust and a little green out of the freeing ports down the green side, blood and slime down the side where the lines come in, rust from the hawse pipes and off
    the rubbing bars, the stain and the weed at the water; splashes and rust on the houses' white, soot over the funnel's top and the roof, rust weeping from the mast's collar; on the decks blood where the
    fish are, rust round the feet of what is bolted down. Nothing on the name or the mark"""
    D = Skitt('dirt', wear, Q == 2, 0.30); D.rag = 0.4; D.many = 0.35 if Q == 2 else 0.18; H_, W_, K_, B_, T_ = C['hull'], C['white'], C['deck'], C['band'], C['mast']; at_ = lambda x: paint_line(x, Z_AF); bt = lambda x: paint_line(x, Z_BT); cl = lambda x: min(max(x, 0.0), XF)
    lo = lap_u
    def mk(p): return C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_
    def on(sg): return lambda x, z, o: outside(min(max(x, 0.10), XF - 0.05), min(z, zs(cl(x)) - 0.03), sg, o + lo(x, z) + doub_u(x, z, sg))
    fl = lambda x: bt(x) + 0.004; cut0 = lambda x: [q for c in (lap_z(cl(x), 0), lap_z(cl(x), 1)) for q in (c - 0.0005, c + 0.0005)] + [bt(x), at_(x)]
    R0 = lambda x: rub_z(x) + 0.040; R1 = lambda x: rub_z(x) - 0.046; inbar = lambda x: RUB[0] - 0.05 < x < RUB[1] + 0.05; ml = lambda x: lettered(x, zs(cl(x)) - 0.5) > 0.02
    for sg in (1, -1):
        at = on(sg); e = 11.0 if sg > 0 else 0.0; cuts = lambda x, sg=sg: cut0(x) + [q for a, b in doub_z(cl(x), sg) for q in (a - 0.009, a - 0.001, b + 0.001, b + 0.009)]      # (over the laps and the doubled plates' edges)
        for i, x0 in enumerate(FREE):                           # out of the freeing ports, over the bar and down to the grey
            for j in range((5 if sg < 0 else 4) if Q == 2 else 2):
                x = x0 + FREES[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.84; z0 = z_dk(x) + FREES[2] - FREES[1] / 2 - 0.030; bl = sg < 0 and x0 > 10 and j % 2 == 0; kd = 'blod' if bl else ('rust', 'groent', 'grums', 'rust', 'grums')[(i + j) % 5]; k = 0.52 if bl else 0.46; w_ = 0.012 + 0.008 * hsh(i * 1.7 + j)
                if inbar(x): D.run(at, x, z0, 0.14, w_, kd, k, H_, 60 + 5 * i + j + e, 0.0, fork=False, floor=R0(x))
                D.run(at, x + 0.006, R1(x) if inbar(x) else z0, 0.22 + 0.95 * hsh(i * 7.3 + j * 2.9 + e) ** 1.4, w_, kd, k, H_, 90 + 9 * i + j + e, -0.05, cuts=cuts(x), floor=fl(x))
        D.fringe(at, RUB[0] + 0.3, RUB[1] - 0.3, R1, 1.7, 0.36, 'rust', 0.36, H_, 1 + e, 0.0075, (), -0.04, floor=fl, cuts=cuts); D.fringe(at, 0.9, 15.3, lambda x: z_line(cl(x)) - 0.060, 1.2, 0.20, 'grums', 0.30, H_, 2 + e, 0.0070, (), -0.02, floor=lambda x: R0(x) if inbar(x) else 0.0)
        w0 = lambda x: at_(x) + 0.0015; D.tide(at, 2.6, 19.6, w0, lambda x: (0.060 + 0.020 * ss(15.0, 18.5, x)) * (0.08 + 0.92 * ss(19.6, 18.6, x) * ss(2.6, 3.4, x)), 'te', 0.50, mk, 4 + e, 0.050 if Q == 2 else 0.10); D.tide(at, 2.6, 13.0, w0, lambda x: 0.040 * (0.08 + 0.92 * ss(13.0, 11.0, x) * ss(2.6, 3.4, x)), 'groent', 0.48, mk, 5 + e, 0.050 if Q == 2 else 0.10)
        D.fringe(at, 3.4, 18.6, lambda x: bt(x) - 0.001, 1.5, 0.085, 'rust', 0.44, C['boot'], 9 + e, 0.0120, (), 0.0, floor=lambda x: at_(x) + 0.002)
        hx, hz = HAWSE                                          # what the anchor and its chain bring up, from under the hawse pipe
        for i, (dx, l, k, w_) in enumerate(((0.02, 1.35, 0.52, 0.024), (-0.07, 0.86, 0.42, 0.015), (0.10, 0.62, 0.38, 0.013), (-0.13, 0.40, 0.32, 0.011))): x = hx + dx; D.run(at, x, hz - math.sqrt(max(0, 0.213 ** 2 - dx * dx)) - 0.012, l, w_, 'rust' if i != 2 else 'grums', k, H_, 50 + i + e, -0.10, cuts=cuts(x), floor=fl(x))
        for i, (x, s_, u) in enumerate([q for q in CLY if q[1] == sg]):
            for j in range(3): v = x + 0.085 * (j - 1); z = zs(x) - u - CLYS[1] / 2 - 0.070; D.run(at, v, z, 0.22 + 0.46 * hsh(i * 3 + j + e), 0.0100, ('grums', 'rust', 'groent')[j], 0.40, H_, 70 + 4 * i + j + e, 0.0, cuts=cuts(x), floor=R0(x) if inbar(x) else fl(x))
        for i, x in enumerate((7.4, 11.0, 13.0, 15.4)):         # weeping butts of the plates
            z = lap_z(x, 1) - 0.02; D.run(at, x, z, 0.30 + 0.25 * hsh(i + e), 0.0080, 'rust', 0.32, H_, 130 + i + e, -0.02, cuts=cuts(x), floor=fl(x))
    P_, Q_ = on(1), on(-1)
    # where the lines and the nets come in: over the cap and down by the hauling roller and the table
    for i, (x, l, k, w_, kd) in enumerate(((13.86, 0.60, 0.46, 0.015, 'grums'), (13.66, 1.10, 0.56, 0.020, 'blod'), (13.50, 0.85, 0.46, 0.015, 'grums'), (13.34, 0.70, 0.46, 0.014, 'blod'), (13.02, 0.45, 0.40, 0.012, 'blod'), (12.72, 0.62, 0.42, 0.013, 'grums'), (11.70, 0.40, 0.36, 0.012, 'blod'), (11.06, 0.56, 0.40, 0.013, 'grums'), (10.12, 0.40, 0.34, 0.011, 'blod'))):
        z0 = z_line(x) - 0.062; D.run(Q_, x, z0, z0 - R0(x) - 0.01, w_, kd, k, H_, 80 + i, -0.02, fork=False, floor=R0(x)); D.run(Q_, x + 0.01, R1(x), l, w_ * 1.1, kd, k * 0.9, H_, 110 + i, -0.04, cuts=cuts(x), floor=fl(x))
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.026; D.outlet(on(sg), x, z, max(0.04, z - WLE - 0.02), 0.016 + 0.3 * (r - 0.016), ('svart', 'te', 'salt', 'grums', 'te', 'grums')[i], 0.52, mk, 3 + i, -0.02, [at_(x), bt(x)], WLE)
    # the counter, seen from astern: off the setting roller, the staff
    def st(y, z, o):
        y_ = max(abs(y), 0.05); f = lambda a, b: V((stern_x(a, b), a, b)); p = f(y_, z); n = (f(y_ + 0.02, z) - p).cross(f(y_, z + 0.02) - p).normalized(); n = n if n.x < 0 else -n; s_ = 1 if y >= 0 else -1; return V((p.x, y, z)) + V((n.x, s_ * n.y, n.z)) * o, V((n.x, s_ * n.y, n.z))
    for i, (y, l, kd) in enumerate(((SETY - 0.22, 0.10, 'grums'), (SETY - 0.08, 0.09, 'blod'), (SETY + 0.05, 0.10, 'groent'), (SETY + 0.19, 0.09, 'blod'), (-1.30, 0.34, 'rust'), (1.24, 0.42, 'grums'), (1.52, 0.30, 'rust'), (-1.62, 0.46, 'grums'))): D.run(st, y, zs(0.1) - LINE[1] - 0.062, l if abs(y) > 1.05 else 0.02, 0.011, kd, 0.40, H_, 131 + i, 0.0, fork=False)
    # ---- the houses ----
    h = dhouse(); wl = lambda i: (lambda u, z, o: (h.P(i, u, z, -o), h.nrm(i))); n0 = max(range(h.n), key=lambda i: -h.nrm(i).x); LS = [i for i in range(h.n) if abs(h.nrm(i).y) > 0.99 and h.len(i) > 2.0]; fw_ = max(range(h.n), key=lambda i: h.nrm(i).x * h.len(i))
    for i in LS:
        ux = lambda x, i=i: (x - h.P(i, 0, 5).x) / (h.P(i, 1, 5).x - h.P(i, 0, 5).x); fz = lambda u, i=i: sdeck(h.P(i, u, 5).x, HY) + 0.045; sg = 1 if h.nrm(i).y > 0 else -1; lim = [ux(SDOOR[0] - 0.10), ux(SDOOR[1] + 0.10)]; clr = ((min(lim), max(lim)),)
        for q, x in enumerate(SIDEP):
            for j in range(3):
                if (q + i) % 3 != j: D.run(wl(i), ux(x) + (j - 1) * (0.035 + 0.045 * hsh(q * 5.1 + j * 2.3 + i)) + 0.02 * (hsh(q * 1.9 + i) - 0.5), PORT_Z - PORT_R - 0.040, 0.10 + 0.62 * hsh(q * 2.2 + j + i) ** 1.5, 0.0060 + 0.0050 * hsh(q + j * 3.7 + i), ('rust', 'grums', 'rust')[j], 0.40, W_, 176 + 3 * q + j + 20 * i, 0.0, floor=fz(ux(x)))
        a, b = sorted((ux(HX0 + 0.10), ux(8.1))); D.fringe(wl(i), a, b, lambda u: BDZ - 0.135, 2.2, 0.52, 'rust', 0.36, W_, 200 + i, 0.0085, clr, 0.0, floor=fz); D.tide(wl(i), a, b, fz, lambda u: 0.055, 'grums', 0.34, W_, 210 + i)
        for q, x in enumerate((SDOOR[0] - 0.04, SDOOR[1] + 0.04)): D.run(wl(i), ux(x), SDZ[0] + 0.30, 0.24, 0.010, 'rust', 0.40, W_, 220 + q + 3 * i, floor=fz(ux(x)))
    for q, (y, z, l, w_, kd, k) in enumerate(((AFTP[0] - 0.05, PORT_Z - PORT_R - 0.040, 0.50, 0.009, 'rust', 0.40), (AFTP[0] + 0.06, PORT_Z - PORT_R - 0.040, 0.30, 0.009, 'grums', 0.36), (AFTP[1] + 0.04, PORT_Z - PORT_R - 0.040, 0.46, 0.009, 'rust', 0.40), (-1.05, BDZ - 0.16, 0.80, 0.011, 'rust', 0.36), (-0.60, BDZ - 0.16, 0.50, 0.009, 'grums', 0.32), (1.10, BDZ - 0.16, 0.90, 0.010, 'grums', 0.34), (1.86, BDZ - 0.16, 0.60, 0.010, 'rust', 0.34), (-2.05, BDZ - 0.16, 0.44, 0.009, 'grums', 0.32))): D.run(lambda y_, z_, o: (V((HX0 - o, y_, z_)), V((-1, 0, 0))), y, z, l, w_, kd, k, W_, 300 + q, floor=sdeck(HX0, y) + 0.06)
    # the wheelhouse: grime from the corners of the after panes, down the band under the roof's edge (none over the name), black by the funnel
    h2 = house(); w2 = lambda i: (lambda u, z, o: (h2.P(i, u, z, -o), h2.nrm(i)))
    for i in (0, 8):
        ux = lambda x, i=i: (x - h2.P(i, 0, 7).x) / (h2.P(i, 1, 7).x - h2.P(i, 0, 7).x)
        for q, (a, b) in enumerate(APX):
            for j, x in enumerate((a + 0.02, b - 0.02)): D.run(w2(i), ux(x), APZ[0] - 0.065, 0.12 + 0.05 * hsh(q + j + i), 0.0080, 'grums', 0.34, W_, 330 + 4 * q + j + 9 * i, floor=7.76); D.run(w2(i), ux(x) + 0.03, 7.68, 0.20 + 0.55 * hsh(q * 2.1 + j + i), 0.0080, ('grums', 'rust')[j], 0.34, W_, 340 + 4 * q + j + 9 * i, floor=bz(6.8, WY) + 0.05)
        a, b = sorted((ux(WX0 + 0.05), ux(WDOOR[0] - 0.12))); D.tide(w2(i), a, b, lambda u: bz(6.9, WY) + 0.024, lambda u: 0.050, 'grums', 0.34, W_, 360 + i)
    aw = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0)))
    for q, (y, z, l, w_, kd, k) in enumerate(((0.10, 8.44, 0.90, 0.026, 'svart', 0.44), (-0.12, 8.44, 0.60, 0.018, 'svart', 0.40), (0.34, 8.44, 0.44, 0.014, 'svart', 0.36), (-1.30, 7.30, 0.46, 0.010, 'rust', 0.40), (-1.44, 7.30, 0.30, 0.009, 'rust', 0.34), (1.20, 7.90, 0.60, 0.010, 'grums', 0.34))): D.run(aw, y, z, l, w_, kd, k, W_, 370 + q, floor=bz(WX0, y) + 0.06)
    if Q < 2: return D.done()
    ht = lambda x, y, o: (V((x, y, crown(x, y) + 0.0008 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd, k) in enumerate(((6.62, 0.20, 0.20, 'svart', 0.32), (6.95, -0.30, 0.14, 'svart', 0.24), (6.80, 0.95, 0.12, 'grums', 0.18), (7.45, -1.15, 0.12, 'groent', 0.16), (9.18, 0.42, 0.075, 'rust', 0.36), (8.72, 1.30, 0.060, 'rust', 0.32), (8.74, -1.28, 0.060, 'rust', 0.32), (7.40, 0.12, 0.085, 'rust', 0.30))): D.patch(ht, x, y, r, kd, k, T_, 195 + i, 1.4, 0.9)
    # the mast: rust weeping from the collar, the winch's clamps, the foot; the legs' ends
    def mw(t): return lambda u, z, o: (lambda r: (mp(z, (r + o) * math.cos(t + u / r), (r + o) * math.sin(t + u / r)), V((math.cos(t + u / r), math.sin(t + u / r), 0))))(mr(z) + 0.0012)
    for i, (t, z, l, w_, k) in enumerate(((2.7, COL - 0.20, 1.25, 0.020, 0.50), (3.7, COL - 0.20, 0.80, 0.015, 0.44), (1.2, COL - 0.20, 0.95, 0.016, 0.46), (-1.0, COL - 0.20, 0.70, 0.014, 0.44), (3.4, 7.24, 0.62, 0.014, 0.42), (1.5, 7.24, 0.44, 0.012, 0.40), (2.9, 8.4, 0.70, 0.012, 0.34), (4.0, 6.35, 0.55, 0.012, 0.36))): D.run(mw(t), 0.0, z, l, w_, 'rust', k, T_, 400 + i, 0.0, floor=5.40)
    # inside the bulwark: slime and rust under the cap's bar, by the hauler and the table with blood in it
    def ib(sg): return lambda x, z, o: (lambda p: (V((p[0].x, p[0].y, p[0].z)) + p[1] * o, p[1]))((lambda q, d: (V(q), V(d)))(*bulw(x, z, sg)))
    for sg, X_, kd, k in ((-1, (13.3, 13.0, 12.6, 11.5, 10.8, 10.2), 'blod', 0.44), (-1, (15.9, 16.6, 17.4, 14.9), 'rust', 0.36), (1, (10.4, 11.2, 12.9, 13.7, 15.2, 16.4, 17.2), 'rust', 0.34), (1, (12.0, 14.4), 'grums', 0.32)):
        for i, x in enumerate(X_): x += 0.2 * (hsh(i + sg) - 0.5); any(abs(x - q) < 0.38 for q in FREE) or D.run(ib(sg), x, zs(x) - 0.13, 0.16 + 0.42 * hsh(i * 1.7 + sg), 0.012, kd, k, W_, 420 + i + 9 * sg, floor=z_dk(x) + 0.09)
    # the decks: blood and slime at the hauling station, the table, the hatch's open side; rust round what is bolted down
    dk = lambda u, v, o: (V((u, v, sdeck(u, v) + 0.0016 + o)), V((0, 0, 1))); g_ = lambda k: (lambda t: t * abs(t) ** 0.8)(2 * hsh(k) - 1); ty = table_y()[1]
    S_ = ((HX - 0.1, -2.62, 0.42, 0.34), (BLEED_AT[0], BLEED_AT[1], 0.40, 0.30), (DROP_AT[0], DROP_AT[1] + 0.12, 0.30, 0.26), (10.9, ty + 0.30, 0.90, 0.18))
    for i in range(30):
        cx, cy, sx, sy = S_[(0, 1, 1, 2, 3, 0, 3)[i % 7]]; a, b = g_(i * 2.1), g_(i * 4.3); x, y = cx + sx * a, max(cy + sy * b, -deck_y(cx) + 0.14); D.patch(dk, x, y, (0.012 + 0.042 * hsh(i * 1.3) ** 2) * (1.25 - 0.75 * max(abs(a), abs(b))), 'blod' if i % 6 else 'salt', 0.54 if i % 6 else 0.34, K_, i * 1.9, 1.2, 0.9)
    for i, (x, y, r, kd, k) in enumerate(((MX0 - 0.34, 0.10, 0.08, 'rust', 0.46), (MX0 + 0.10, -0.36, 0.07, 'rust', 0.44), (LEGF[0] - 0.12, 1.12, 0.07, 'rust', 0.42), (LEGF[0] - 0.12, -1.14, 0.07, 'rust', 0.42), (WLX - 0.55, 0.55, 0.08, 'rust', 0.44), (WLX - 0.45, -0.62, 0.09, 'rust', 0.42), (HPIPE[0] + 0.10, HPIPE[1] + 0.26, 0.07, 'rust', 0.42), (HPIPE[0] + 0.10, -HPIPE[1] - 0.26, 0.07, 'rust', 0.42), (CRANE[0] - 0.36, CRANE[1] - 0.12, 0.07, 'rust', 0.42), (GAL[0] - 0.10, -2.86, 0.06, 'rust', 0.40), (GAL[1] + 0.10, -2.70, 0.06, 'rust', 0.40),
            (HATCH[0] - 0.12, 0.60, 0.07, 'rust', 0.36), (HATCH[1] + 0.12, -0.50, 0.07, 'rust', 0.36), (HATCH[1] + 0.14, 0.70, 0.06, 'rust', 0.34), (1.34, 1.02, 0.07, 'rust', 0.38), (1.34, -1.02, 0.07, 'rust', 0.38), (3.62, -1.24, 0.07, 'rust', 0.36), (0.90, -0.60, 0.09, 'groent', 0.26), (3.62, 2.60, 0.10, 'groent', 0.26), (9.80, 3.00, 0.10, 'groent', 0.26), (15.4, 2.70, 0.09, 'groent', 0.24))): D.patch(dk, x, y, r, kd, k, K_, 440 + i, 1.6, 0.8)
    bd = lambda u, v, o: (V((u, v, bz(u, v) + 0.0055 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd, k) in enumerate(((FUN[0] - 0.52, 0.14, 0.10, 'svart', 0.32), (FUN[0] + 0.10, 0.46, 0.08, 'rust', 0.36), (DAV[0] + 0.10, DAV[1] - 0.24, 0.07, 'rust', 0.42), (AM[0] - 0.24, 0.06, 0.06, 'rust', 0.40), (6.22, 1.10, 0.09, 'grums', 0.26), (8.10, -2.10, 0.08, 'rust', 0.30), (4.40, 1.70, 0.07, 'rust', 0.32), (9.10, 2.12, 0.07, 'groent', 0.26))): D.patch(bd, x, y, r, kd, k, K_, 470 + i, 1.5, 0.85)
    return D.done()


# ---------- the whole boat ----------
SOLID = (linings, outside_gear, workdeck, afterdeck, fore_mast, after_mast, roof_gear, underwater); GLAZED = (foredeck, deckhouse, wheelhouse, boatdeck, helm, room)       # (the second ones have panes)
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hull = hull_obj(); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in SOLID: part(A)
    few = hullkit.FEW
    for part in GLAZED: hullkit.FEW = [(0.004, 5), (0.0112, 7), (0.030, 12), (0.075, 20), (9.0, 24)] if part is helm else few; part(A, G)      # (what the player has before his eyes keeps its rounds)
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

def on_stern(y, z, o):
    """a point on the counter, o out from it"""
    a = max(abs(y), 0.06); f = lambda q, b: V((stern_x(q, b), q, b)); p = f(a, z); n = (f(a + 0.03, z) - p).cross(f(a, z + 0.03) - p).normalized(); n = n if n.x < 0 else -n; k = 1 if y > 0 else -1 if y < 0 else 0
    x = p.x - (stern_x(0.12, z) - stern_x(0.06, z)) * (1 - abs(y) / 0.06) if abs(y) < 0.06 else p.x; return V((x, y, z)) + V((n.x, k * n.y, n.z)) * o
def name_strips(G):
    """where the name and the home port are written: round the counter under the white line, from port to starboard as it is read from astern (no name on the bows, Jonas 04.11.2026)"""
    ys = [STERN[0] * (1 - 2 * k / 20) for k in range(21)]; return [[[G(*on_stern(y, z, 0.024)) for y in ys] for z in STERN[1:]]]
NAME_W = 0.940; NAME_Z = (WH + 0.075, WR - 0.078)        # (0.078 under the roof: its edge must not hide the letters seen from 30 degrees above, navn.test.mjs) the name on the band over the front's panes: half its strip's width, from, to
def name_house(G, off=0.012):
    """the boat's name on the band over the front panes (Jonas 11.11.2026: «Navnet på båten skal bare være over styrhusvinduet på bremen og på akterspeilet»; the boat of the photographs has raised
    letters on the teak): [bottom row, top row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    return [[G(front_x(y, -off), y, z) for y in (NAME_W * (2 * k / 24 - 1) for k in range(25))] for z in NAME_Z]
MARK_OFF = 0.022; CALLS = (6.700, 7.420, 0.180); CALL_Z = 7.340      # how far outside the paint the mark floats; the call sign on the wheelhouse's white side under the after panes: from, to, its strip's height; its middle
def mark_strips(G, n=48):
    """the registration mark's strip on each side at the bow, between the dashes, as letters(): [[bottom row, top row] starboard (from aft forward), the same to port]"""
    out = []
    for sg in (-1, 1): X = [lerp(MARKS[0], MARKS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*outside(x, zs(x) - u, sg, MARK_OFF)[0]) for x in X] for u in (MARKS[3], MARKS[2])])
    return out
def call_strips(G, n=6):
    """where the call sign is painted, on the wheelhouse's sides, as letters()"""
    out = []
    for sg in (-1, 1): X = [lerp(CALLS[0], CALLS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(x, sg * (WY + 0.009), CALL_Z + k * CALLS[2] / 2) for x in X] for k in (-1, 1)])
    return out

# ---- the places on deck (OB13 and steg 125d, docs/planer/dekk/forslag.json; docs/skipsmodeller/kyst21-grunnlag.md): the same as before in the game's coordinates ----
def pot_kit(G):
    """the pots' stacks forward of the hatch and where a hauled one is emptied, on the hatch (tools/boats/potplaces.json has the same)"""
    return {'pots': {'kind': 'kong', 'at': [G(x, y, sdeck(x, y)) + [0.0, h] for x, y, h in POTS], 'spot': G(POT_SPOT[0], POT_SPOT[1], hatch_top())}}
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): two liferafts in their cradles on the boat deck, one a side by the rail so
    that they float free; four ring buoys, two on the boat deck's rail by the wheelhouse and two on the companion's sides; the open array on its post on the roof; the net tubs in the pen on the after deck
    inside the stern's roller, the line tubs to port of the hatch, the freight between the house and the hatch; the crane on its pedestal forward to port (she lies port side to, 07-harbours.js berthSide)"""
    r = lambda a: round(a, 3); h = math.pi / 2; rail = lambda x, sg: G(x, sg * (HY - 0.035 + 0.022), bz(x, 2.4) + 0.954) + [r(-sg * h)]; kap = lambda sg: G(BUOY[0], sg * KAP[2], sdeck(KAP[0], 0) - 0.02 + BUOY[1] + 0.30) + [r(-sg * h)]; xs_ = set_x()
    return {'raft': [G(x, y, bz(x, y) + 0.068) + [r(h)] for x, y in RAFTS[::-1]], 'buoys': [rail(8.12, -1), rail(8.12, 1), kap(-1), kap(1)], 'radarA': G(RADP[0], 0, RADP[1]),
            'garn': {'at': G(GARN[0], GARN[1], sdeck(*GARN)), 'ry': 0.0}, 'stamps': {'at': G(STAMP[0], STAMP[1], sdeck(*STAMP)), 'ry': 0.0}, 'setter': G(xs_ - 0.02, SETY, zs(0.1) + 0.112) + [0.0, 1],
            'cargo': [G(x, y, sdeck(x, y) if dz <= 0 else hatch_top()) + [r(ry)] for x, y, dz, ry in CARGO], 'crane': {'at': G(CRANE[0], CRANE[1], CRZ), 'ry': r(math.pi), 's': 1.2, 'rest': None}}
def bower(G):
    """her own anchor (tools/deck/anker.py, view3d drawAnchor): a Hall anchor stowed in the starboard hawse pipe, the spare to port; the chain on deck is the model's"""
    hw = lambda sg: {'fair': G(*outside(HAWSE[0], HAWSE[1], sg, 0.03)[0]), 'pipe': G(HPIPE[0], sg * HPIPE[1], sdeck(*HPIPE) + 0.05)}
    return dict(hw(-1), kind='hall', kg=250, gypsy=G(WLX, -0.46, sdeck(WLX, 0) + 0.66), side=1, deck=False, spare=hw(1))
def pole_top(): return V((0.34, 0.0, zs(0.2) + 1.65))
FILL = (7.55, 3.05)                                             # the fuel's filler on the port side deck
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, sdeck(x, y) + o); fl = ZWH; ty0, ty1 = table_y(); yl = (BLAD[0] + BLAD[1]) / 2; fy = (FDOOR[0] + FDOOR[1]) / 2; sx = (SDOOR[0] + SDOOR[1]) / 2; wx = (WDOOR[0] + WDOOR[1]) / 2; W_ = [1, 0.95, 0.85]
    sd = lambda sg: {'at': D(sx, sg * (HY + 0.03)), 'w': r(SDOOR[1] - SDOOR[0]), 'h': r(SDZ[1] - sdeck(sx, HY)), 'in': D(sx, sg * (HY - 0.8)), 'to': 'cabin', 'hinge': 'fwd'}; wd = lambda sg: {'at': G(wx, sg * (WY + 0.03), bz(wx, WY)), 'w': r(WDOOR[1] - WDOOR[0]), 'h': r(WDZ[1] - bz(wx, WY)), 'in': G(wx, sg * (WY - 0.8), fl), 'to': 'helm', 'open': True}
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], fl + EYE_H), 'skipperAt': G(SKIP[0], SKIP[1], fl), 'hp': HP, 'fov': FOV,
            # the hands: the fisher at the hauler, the one who bleeds by the tub, the one who guts at the table, one by the nets aft
            'crewSpots': [D(HX - 0.2, -(ybi(HX) - 0.55)) + [1.57], D(TUB[0], tub_y() + 0.85) + [1.57], D(10.9, ty1 + 0.34) + [1.57], D(3.35, 0.9)[:1] + D(3.62, 0.9)[1:] + [3.14]],
            # typed lights (20 m and over): the masthead light on the mast's top, the side lights on their boards at the boat deck's corners, the stern light on its rail aft, the fishing lights red over white; the work lights
            'lights': [[G(*mp(white_z())), W_, 'masthead'], [G(SIDE[0], SIDE[1], SIDE[2]), [1, 0.12, 0.1], 'port'], [G(SIDE[0], -SIDE[1], SIDE[2]), [0.1, 1, 0.35], 'stbd'], [G(*STERN_L), W_, 'stern'],
                       [G(*mp(FISH_R, FARM)), [1, 0.12, 0.1], 'fishR'], [G(*mp(FISH_W, FARM)), W_, 'fishW'], [G(9.36, 1.02, crown(9.2, 1.0) + 0.115), W_, 'work'], [G(*mp(9.50, -0.30)), W_, 'work'], [G(*(am(9.08) + V((-0.26, 0, 0)))), W_, 'work']],
            # the ladder the deck map cannot find itself (over 1.6 m): from the after deck up to the boat deck
            'stairs': [{'from': D(HX0 - 0.72, yl), 'to': G(HX0 + 0.36, yl, bz(HX0 + 0.36, yl))}],
            # the doors (B4): the deckhouse's front door onto the working deck (the crew's way in), its teak doors to the side decks, the after one; the wheelhouse's door on each side from the boat deck
            'doors': [{'at': D(HX1 + 0.03, fy), 'w': r(FDOOR[1] - FDOOR[0]), 'h': r(FDZ[1] - sdeck(HX1, fy)), 'in': D(HX1 - 0.8, fy), 'to': 'cabin', 'hinge': 'fwd'}, sd(-1), sd(1), {'at': D(HX0 - 0.03, (ADOOR[0] + ADOOR[1]) / 2), 'w': r(ADOOR[1] - ADOOR[0]), 'h': r(ADZ[1] - sdeck(HX0, 0)), 'in': D(HX0 + 0.8, (ADOOR[0] + ADOOR[1]) / 2), 'to': 'cabin'}, wd(1), wd(-1)],
            'names': name_strips(G), 'nameHouse': name_house(G), 'marks': mark_strips(G), 'calls': call_strips(G), 'scr': {'plot': [G(*p) for p in plot_face(0.0115)], 'vhf': [G(*p) for p in vhf_face(0.0190)]},
            # the work at sea: the fisher at the hauler on the starboard rail, the bleeding tub (the game's) just aft of him by the bulwark, her own gutting table aft of that, the one who ices at the hatch's coaming inboard of them
            'work': {'table': D((TABLE[0] + TABLE[1]) / 2, (ty0 + ty1) / 2), 'tub': D(TUB[0], tub_y()), 'own': True, 'top': r(sdeck(10.9, 3.1) + 0.90 - WL), 'tl': r(TABLE[1] - TABLE[0]), 'ry': 1.571, 'gut': D(*GUT_AT) + [1.571], 'bleed': D(*BLEED_AT) + [1.571], 'drop': D(*DROP_AT), 'nopack': True},
            # (steg 125d: the hatch's opening [across, along], open while she fishes: the game draws the dark well and the lid tipped up on it; hatchCover the whole cover: the hold's middle for the trim, where a pot is tipped)
            'hatchSize': [r(OPEN[3] - OPEN[2]), r(OPEN[1] - OPEN[0])], 'hatch': G((OPEN[0] + OPEN[1]) / 2, (OPEN[2] + OPEN[3]) / 2, hatch_top()), 'hatchCover': G((HATCH[0] + HATCH[1]) / 2, 0.0, hatch_top()),
            'bunk': D(5.6, 1.2, 0.6), 'exhaust': G(FUN[0] - 0.05, 0, FUNT + 0.62), 'deck': {'y': r(sdeck(10.5, 2.0) - WL), 'z': r(-(10.5 - XM))}, 'gw': r(cap(10.5) - WL), 'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': r(BEAM / 2), 'beam': BEAM, 'pl': 8.4, 'rl': 2.7, 'open': False, 'hand': False,
            'pole': G(*pole_top()), 'hauler': G(HX, -(ycap(HX) - 0.02), cap(HX) + 0.35), 'haulerFoot': D(HX, -(ybi(HX) - HFOOT)), 'jigZ': [[sd, r(XM - x), r(sd * (ycap(x) - 0.05)), r(cap(x) + 0.012 - WL)] for sd, x in JIG], 'filler': D(FILL[0], FILL[1], 0.010), 'kit': dict(kit_places(G), **pot_kit(G))}


# ---------- the checks against the tables, the rules and the game's demands ----------
def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); AN = anchors(); hc_ = {}
    def half(x):
        if x not in hc_: hc_[x] = [(0.0, kb(x) if x >= X_KA else zr(x))] + ([(min(wk(x), H.body(x)[0][0]), kb(x))] if x >= X_KA else []) + H.body(x) + [(0.0, zs(x))]
        return hc_[x]
    ve, _, lcb = displacement(half, XA, XF, WLE); D_('den tomme båten (spillets vannlinje): %.1f t mot %.1f t i VESSELS; oppdriftens midte x %.2f' % (ve, DISP, lcb), abs(ve - DISP) / DISP < 0.05)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; mb = max(y_at(x, zs(x)) for x in xs) + EDGE[1][1]; mw = max(y_at(x, WLE) for x in xs[60:380])
    D_('lengde over alt %.2f m mot %.2f; største bredde %.2f m over ripa mot %.2f (vannlinja %.2f, %.0f %%)' % (XF - XA, L, 2 * mb, BEAM, 2 * mw, 100 * mw / mb), abs(XF - XA - L) < 0.02 and abs(2 * mb - BEAM) / BEAM < 0.03)
    dr = WL - min(kb(X_KA), RUDZ[0] - 0.17); D_('dypgang %.2f m mot %.2f' % (dr, DRAFT), abs(dr - DRAFT) < 0.08)
    D_('dekket %.2f m over vannet midtskips på det laveste, ripa %.2f midtskips, %.2f ved stevnen, %.2f akter' % (min(z_dk(x) for x in xs) - WL, cap(XM) - WL, cap(XF) - WL, cap(XA) - WL), min(z_dk(x) for x in xs) - WL > 0.6)
    ey = ZWH + EYE_H; D_('styrhuset: %.2f m fra dørken til taket; øyet %.2f m over frontvinduenes underkant, %.2f under overkanten' % (WR - ZWH, ey - WS, WH - ey), WR - ZWH >= 1.88 and ey - WS > 0.3 and WH - ey > 0.05)
    c = sum((V(p) for p in plot_face(0.02)), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartskjermen %.0f grader under øyet (synsfeltet går ned til %.0f)' % (ang, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    wc = wheel_c(); D_('rattet %.2f m forut for skipperen, stolen %.2f m fra ham' % (wc.x - SKIP[0], math.hypot(SEAT[0] - SKIP[0], SEAT[1] - SKIP[1])), 0.30 <= wc.x - SKIP[0] <= 0.60 and math.hypot(SEAT[0] - SKIP[0], SEAT[1] - SKIP[1]) >= 0.6)
    # ---- the lanterns (sjøveisreglene, vedlegg I, 20 m and over) ----
    hull_ = max(cap(MX0), zs(MX0)); wz, lz = white_z(), SIDE[2]; hw = wz - hull_; D_('topplanterna %.2f m over skroget (2(a)(i): minst 6 m og minst bredden %.2f, høyst 12); forut for midtskips (3(a)): x %.2f' % (hw, BEAM, mx(wz)), hw >= max(6.0, BEAM) and hw <= 12 and mx(wz) > XM)
    D_('sidelanternene %.2f m over skroget (2(g): høyst tre firedeler av topplanternas høyde, %.2f), akter for den (3(b)) og %.2f m fra sida' % (lz - cap(SIDE[0]), 0.75 * hw, y_at(SIDE[0], zs(SIDE[0])) - SIDE[1]), lz - cap(SIDE[0]) <= 0.75 * hw and SIDE[0] < mx(wz) and y_at(SIDE[0], zs(SIDE[0])) - SIDE[1] <= 1.15)
    sp = FISH_R - FISH_W; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (2(i)(i): minst 2 m), det hvite %.2f m over skroget (minst 4) og %.2f over sidelanternene (2(j): minst to ganger avstanden, %.2f); topplanterna %.2f over det røde' % (sp, FISH_W - cap(MX0), FISH_W - lz, 2 * sp, wz - FISH_R), sp >= 2.0 and FISH_W - cap(MX0) >= 4.0 and FISH_W - lz >= 2 * sp and wz - FISH_R >= 0.5)
    pt = pole_top(); D_('topplanterna %.1f m fra flaggstanga og over den: spillet gir vimpel; toppen %.2f m over vannet mot air 10.56 i VESSELS; masta akter %.2f' % (mx(wz) - pt.x, wz + 0.07 - WLE, AMT + 0.03 - WLE), wz > pt.z + 0.8 and max(wz + 0.07, AMT + 0.03) - WLE <= 10.56)
    a, b = boom(); D_('bommen fra %.2f til %.2f m, spissen %.2f m under masta; fra rattet %.1f grader fra masta' % (a.z, b.z, MZT - b.z, abs(math.degrees(math.atan2(b.y - SKIP[1], b.x - SKIP[0]) - math.atan2(-SKIP[1], mx(8.3) - SKIP[0])))), a.z - sdeck(a.x, 0) >= 1.85 and b.x > HATCH[1])
    tip, low = PROP[2] + PR, PROP[2] - PR; D_('propellen Ø %.2f: %.2f m klaring til skroget over, %.2f til hælen under; spissen %.2f m under vannet tom' % (2 * PR, zr(PROP[0]) - tip, low - 0.10, WLE - tip), zr(PROP[0]) - tip > 0.12 and low > 0.2 and WLE - tip > 0.4)
    # ---- the places against each other and the boat (deckcrew.js kitBoxes, 6 cm round each) ----
    m6 = 0.06; ap = lambda a, b: a[1] <= b[0] + 1e-9 or b[1] <= a[0] + 1e-9 or a[3] <= b[2] + 1e-9 or b[3] <= a[2] + 1e-9; ir = lambda b, x0, x1: b[0] >= x0 and b[1] <= x1 and b[3] <= min(ybi(b[0]), ybi(b[1])) and b[2] >= -min(ybi(b[0]), ybi(b[1]))
    ty0, ty1 = table_y(); tb = (TABLE[0], TABLE[1], ty0, ty1); ub = (TUB[0] - 0.36 - m6, TUB[0] + 0.36 + m6, tub_y() - 0.54 - m6, tub_y() + 0.54 + m6); hat = (HATCH[0] - 0.02, HATCH[1] + 0.02, HATCH[2] - 0.02, HATCH[3] + 0.02); sb = (STAMP[0] - 0.75 - 1.01 - m6, STAMP[0] - 0.75 + 1.01 + m6, STAMP[1] - 0.26 - 0.39 - m6, STAMP[1] - 0.26 + 0.39 + m6)
    D_('haleren x %.2f: ripa %.2f m over dekket (jigRail 0.35-1.3), karet %.2f m akter for ham, bordet %.2f m akter for karet; %.2f m gang mellom bordet og luka' % (HX, cap(HX) - z_dk(HX), HX - TUB[0], ub[0] - TABLE[1], HATCH[2] - ty1), 0.35 <= cap(HX) - z_dk(HX) <= 1.3 and HX - TUB[0] >= 0.5 and ap(tb, ub) and ap(ub, hat) and HATCH[2] - ty1 >= 0.9 and ir(ub, HX1, 16))
    D_('stampene om babord x %.2f-%.2f, y %.2f-%.2f: %.2f m gang til luka, %.2f til skansekledningen' % (*sb, sb[2] - hat[3], min(ybi(sb[0]), ybi(sb[1])) - sb[3]), ap(sb, hat) and sb[2] - hat[3] >= 0.7 and ir(sb, HX1, 16))
    r_ = 0.725 + m6; pk = []
    for i, (x, y, h_) in enumerate(POTS): bx = (x - r_, x + r_, y - r_, y + r_); pk.append(bx[1] <= MX0 - 0.31 + 0.12 and bx[3] <= ybi(x) and all(math.hypot(x - q[0], y - q[1]) >= 1.45 for j, q in enumerate(POTS) if j != i) and ap(bx, ub) and ap(bx, hat) and ap(bx, sb) and bx[2] > -(ybi(HX) - 0.55 - 0.45))
    D_('teinestablene (ring 1,45 m): %s; plass til %d; %.2f m fri til masta' % (', '.join('x %.2f y %.2f h %d' % q for q in POTS), sum(h_ for *_, h_ in POTS), mx(5.2) - 0.16 - POTS[0][0] - 0.725), all(pk) and sum(h_ for *_, h_ in POTS) >= 30)
    pj = json.load(open(os.path.join(HERE, 'potplaces.json'))); pj = pj.get('kyst21') or next((v['kyst21'] for v in pj.values() if isinstance(v, dict) and 'kyst21' in v), {}); mk = AN['kit']['pots']; near_ = lambda a, b: len(a) == len(b) and all(abs(p - q) < 0.02 for p, q in zip(a, b))
    D_('potplaces.json har de samme stablene og samme sted der teina tømmes: %s mot %s' % (pj.get('spot'), mk['spot']), len(pj.get('at', [])) == len(mk['at']) and all(near_(a, b) for a, b in zip(pj['at'], mk['at'])) and near_(pj['spot'], mk['spot']))
    cb = [(x - 0.6 - m6, x + 0.6 + m6, y - 0.4 - m6, y + 0.4 + m6) if abs(ry) < 0.1 else (x - 0.4 - m6, x + 0.4 + m6, y - 0.6 - m6, y + 0.6 + m6) for x, y, dz, ry in CARGO]
    D_('lasteenhetene: %d plasser, fri av hverandre, bordet og stampene; %.2f m fra huset' % (len(cb), min(b[0] for b, q in zip(cb, CARGO) if q[2] <= 0) - HX1), all(ap(a, b) for i, a in enumerate(cb) for b in cb[i + 1:]) and all(ap(b, tb) and ap(b, sb) for b in cb) and min(b[0] for b in cb) - HX1 >= -0.02)
    gb = (GARN[0] - 0.6 - m6, GARN[0] + 0.6 + m6, GARN[1] - 0.5 - m6, GARN[1] + 0.5 + m6); xs_ = set_x(); D_('garnkaret x %.2f-%.2f i bingen %.2f-%.2f, rett forut for setterullen (y %.2f, %.2f m over dekket: setOver 0,35-1,7); %.2f m gang bak huset' % (gb[0], gb[1], BINGE[0], BINGE[1], SETY, zs(0.1) + 0.11 - sdeck(0.9, SETY), HX0 - BINGE[1]), gb[0] >= BINGE[0] - 0.02 and gb[1] <= BINGE[1] and abs(GARN[1] - SETY) < 0.05 and 0.35 <= zs(0.1) + 0.11 - sdeck(0.9, SETY) <= 1.7 and HX0 - BINGE[1] >= 0.65)
    D_('sidedekkene forbi huset %.2f m brede akter og %.2f forut' % (ybi(HX0 + 0.4) - HY, ybi(HX1 - 0.3) - HY), ybi(HX0 + 0.4) - HY >= 0.75 and ybi(HX1 - 0.3) - HY >= 0.8)
    js = {sd: sorted(x for s_, x in JIG if s_ == sd) for sd in (1, -1)}; gaps = [b - a for sd in js for a, b in zip(js[sd], js[sd][1:])]; D_('juksaplassene: %d, fire om babord (x %s) og fire om styrbord (x %s), minst %.2f m mellom to' % (len(JIG), js[-1], js[1], min(gaps)), len(JIG) == 8 and min(gaps) >= 1.0 and all(0.35 <= cap(x) - z_dk(x) <= 1.3 for _, x in JIG))
    D_('kranen på sokkelen x %.2f, y %.2f: %.2f m til lukas midte, %.2f m ut til kaikanten, flensen %.2f m over dekket (fører på dekket inntil 2,4 m unna)' % (*CRANE, math.hypot(CRANE[0] - (HATCH[0] + HATCH[1]) / 2, CRANE[1]), HB - CRANE[1], CRZ - sdeck(*CRANE)), y_at(CRANE[0], z_dk(CRANE[0]) + 0.4) - CRANE[1] >= 0.4)
    fr = FUN[0] + FUN[2]; D_('radarens arm %.2f m fra skorsteinen når den går rundt; flåtene %.2f m innenfor båtdekkets kant' % (RADP[0] - 0.95 - fr, HY - RAFTS[0][1] - 0.375), RADP[0] - 0.95 - fr > 0.02 and HY - RAFTS[0][1] - 0.375 > 0.05)
    # ---- the lettering ----
    hm = MARKS[3] - MARKS[2]; D_('merket flyter %.0f mm utenfor sida (spillet krever %.0f); %.0f cm høye bokstaver, stripa %.2f ganger så lang som den er høy; kallesignalet %.2f ganger, %.1f cm høyt (minst 6)' % (1000 * MARK_OFF, 6.6 + 0.6 * L, 74 * hm, (MARKS[1] - MARKS[0]) / hm, (CALLS[1] - CALLS[0]) / CALLS[2], 74 * CALLS[2]), MARK_OFF >= 0.0066 + 0.0006 * L and abs((MARKS[1] - MARKS[0]) / hm - 4) < 0.2 and abs((CALLS[1] - CALLS[0]) / CALLS[2] - 4) < 0.2)
    D_('navnet på båndet over rutene z %.3f-%.3f mellom rutene (%.2f) og taket (%.2f); akter z %.2f-%.2f under den hvite streken (%.2f)' % (*NAME_Z, WH, WR, STERN[1], STERN[2], z_line(0.1)), NAME_Z[0] > WH + 0.05 and NAME_Z[1] < WR - 0.05 and STERN[2] < z_line(0.1) - 0.05)
    ln = stem_x(WLE + 1.5) - max(0.0, next(x for x in xs if zr(x) < WLE + 1.5)); D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%)' % (ln, L), -0.06 < (ln - L) / L < 0.03)
    worst = (0.0, 0, 0)
    for z in (1.2, 1.8, 2.4, 3.0, 3.4, 4.0, 4.6, 5.0):
        X = [1.2 + 0.06 * i for i in range(320)]; X = [x for x in X if stem_x(z) > x + 0.6 and zr(x) < z - 0.06 and zr(x - 0.18) < z - 0.06]; yv = [y_at(x, z) for x in X]; d = [q - p for p, q in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f)' % worst, worst[0] < 0.02)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (36.0, -22.0, 9.0), (10.5, 0, 6.0), 35), ('stern3q', (-13.0, 19.0, 11.0), (9.0, 0, 6.0), 35), ('side', (10.5, -40, 6.0), (10.5, 0, 7.0), 35), ('above', (28.0, -18.0, 24.0), (10.5, 0, 5.0), 35), ('deck', (5.6, -9.0, 11.0), (12.6, 0, 5.5), 35)]
ZC = z_dk(12.0)              # the working deck's height (for shots.py K5)
EYE = (SKIP[0], SKIP[1], ZWH + EYE_H)
CLOSE = [('c_helm', (7.4, 0.1, 8.3), (9.3, 0.3, 7.5), 24, False, False), ('c_wh', (17.0, -7.0, 9.8), (8.6, -0.3, 7.6), 30, True, False), ('c_stern', (-6.5, -5.0, 8.2), (1.4, 0, 5.2), 32, True, False), ('c_bow', (26.0, -6.0, 9.4), (17.6, 0, 6.2), 30, True, False), ('c_haul', (12.9, -10.0, 7.4), (12.8, -2.6, 5.2), 30, True, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'ky', WLE, SHOTS)
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'kyst21', 'name': 'Older coastal vessel 21 m', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'kyst21.glb', os.path.join(ROOT, 'src', 'data', 'boat-kyst21.b64'), ex, side=(os.path.join(ROOT, 'src', 'data', 'boat-kyst21-side.b64'), 10.5, 7.0, 24.0), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06, inset=0.05), even_shade(o, place=True)))


if __name__ == '__main__':
    main()
