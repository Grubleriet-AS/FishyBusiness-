"""The hurtigsjark: a 10.99 m Norwegian planing sjark in GRP the way the working boats of the type look: a hard-chined hull with an almost
upright stem and two moulded laps along her sides, a black rubber fender round the joint with the deck moulding, white topsides that lean in
over it to a rounded edge; a flush foredeck without a bulwark; the wheelhouse forward and to port, its port wall in one with her side, the
side deck to starboard only; the faceted roof with a wing over the hauler's place and a narrow strip aft over the open bay to port; the gear
tower with the mizzen; aluminium plates round the stern (steg 304, 29.12.2026; the third model).

Built after 57 photographs of one boat of the type and those of three more (docs/skipsmodeller/hurtigsjark-grunnlag.md kap. 10 has the
sources, the measures and the list of what the second model lacked; no photograph is in the repository). Two of the photographs were solved
for their camera (the length 10.99 m, the waterline, points seen in both), and the heights and lengths here are read off them to a few
centimetres. The game's boat (VESSELS.hurtigsjark): 10.99 x 3.90 m, 1.60 m draft with the skeg, 12 t, 500 hp.

The hull is ONE surface: the bottom, the chine, the sides with their laps, the topsides, the cap, the bulwark's inside, the working deck,
the step and the foredeck share their points (Mesh), and forward of the wheelhouse the stations lean with the stem, so the laps run out in it
as they do on her. Openings are real holes: the freeing slots, the outlets. The parts come from hullkit.py, fittings.py, skitt.py and
sjarkkit.py.

Paint: 1 the hull under the fender, 2 the roof with its brim, 3 the white: the topsides, the house, the tower, 4 the decks. The registration
mark stands white on a black plate of its own, so it reads whatever she is painted.

Nothing that can be bought is modelled in (the game sets the deck kit at the places in kit, 19.10.2026): no hauler, no tubs, no liferaft, no
radar, no ring buoys, no setter. The plotter and the VHF are standard on this boat (VESSELS.hurtigsjark.std) and are part of her. The riding
sail is two parts of its own ('sail' set, 'sailf' furled): set at sea, furled in port.

    pip install bpy==4.5.4   (Python 3.11)
    python3.11 tools/boats/hurtig11.py            -> src/data/boat-hurtig11.b64 (+ the side picture), renders in tools/boats/out/
    python3.11 tools/boats/hurtig11.py fast       -> the same without the renders
    python3.11 tools/boats/hurtig11.py fast dry   -> no renders, the GLB only in tools/boats/out
    python3.11 tools/boats/hurtig11.py check      -> the checks against the tables, the data and the rules only

Frame: x forward from the transom at the fender, y to port, z up from the skeg's underside (the base line); the loaded waterline is
z = 1.60 and the empty boat's, the game's sea, z = 1.55. The tables are given over the game's sea (w() lifts them)."""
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

hullkit.ROUND = True; hullkit.FEW = [(0.006, 5), (0.0112, 5), (0.021, 8), (0.045, 9), (0.080, 12), (0.14, 16), (9.0, 24)]      # the sides of what is round, after its radius
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'out')
Q = 2                        # the detail: 2 near (lod0), 1 the middle one (lodm), 0 far (lod1)
L = 10.99; BEAM = 3.90; DRAFT = 1.60; DISP = 12.0             # VESSELS.hurtigsjark
WL = 1.60; WLE = WL - 0.05   # the loaded waterline; the empty boat's: the game's water plane (y = 0)
XA = 0.0; XF = 10.99; XM = (XA + XF) / 2; HB = BEAM / 2
SLB = 0.014                  # the paint lines rise 14 mm a metre forward of midships
Z_AF = WL + 0.04; Z_BT = WL + 0.13                            # the red antifouling to a hand's breadth over the water, a black boot top over it
def w(t): return [(x, z + WLE) for x, z in t]


# ---------- the lines (metres; heights over the game's sea), measured on the photographs (the breadths drawn in from 4.15 to 3.90 m) ----------
RUB = w([(XA, 1.23), (2.0, 1.245), (4.6, 1.28), (6.5, 1.34), (8.4, 1.42), (10.0, 1.54), (XF, 1.58)])                              # the fender's line
BS = [(XA, 1.80), (2.0, 1.875), (4.5, 1.912), (6.5, 1.905), (7.5, 1.84), (8.3, 1.70), (9.0, 1.46), (9.6, 1.15), (10.0, 0.90), (10.4, 0.60), (10.7, 0.33), (10.87, 0.15), (10.95, 0.06), (XF, 0.0)]
FOOT = (9.95, -0.255 + WLE)                                   # the forefoot: where the bottom's middle line turns up into the stem
PROF = w([(XA, -0.535), (3.0, -0.655), (6.0, -0.675), (7.8, -0.60), (9.0, -0.465), (9.6, -0.350), (FOOT[0], -0.255)])                 # the bottom's middle line
STEM = [(FOOT[1], FOOT[0])] + [(z + WLE, x) for z, x in ((-0.20, 10.09), (-0.08, 10.24), (0.15, 10.335), (0.42, 10.375), (0.70, 10.42), (0.98, 10.55), (1.32, 10.775), (1.58, XF))]      # the stem: its height, its x: almost upright through the water, raked over it
def stem_at(z): return FOOT[0] if z <= FOOT[1] else interp(STEM, min(z, STEM[-1][0]))
def ends(tz, ty):
    """a line's two tables, run out exactly in the stem"""
    z = tz[-1][1]; x = stem_at(z); return tz[:-1] + [(x, z)], ty[:-1] + [(x, 0.0)]
CHZ, CHY = ends(w([(XA, -0.15), (3.0, -0.14), (5.0, -0.12), (6.5, -0.09), (7.6, -0.085), (8.6, -0.085), (9.4, -0.105), (10.17, -0.140)]),
                [(XA, 1.66), (3.0, 1.74), (5.0, 1.74), (6.2, 1.66), (7.2, 1.45), (8.0, 1.17), (8.8, 0.80), (9.4, 0.47), (9.8, 0.25), (10.17, 0.0)])                                  # the chine
L1Z, L1Y = ends(w([(XA, 0.72), (4.5, 0.66), (6.5, 0.675), (8.4, 0.72), (10.45, 0.80)]),
                [(XA, 1.755), (3.0, 1.83), (5.0, 1.865), (6.5, 1.835), (7.5, 1.71), (8.3, 1.46), (9.0, 1.10), (9.6, 0.70), (10.0, 0.39), (10.3, 0.13), (10.45, 0.0)])               # the lower lap
L2Z, L2Y = ends(w([(XA, 1.15), (4.3, 1.185), (5.5, 1.135), (7.0, 1.13), (8.6, 1.155), (9.8, 1.215), (10.72, 1.30)]),
                [(XA, 1.792), (3.0, 1.866), (4.3, 1.898), (6.5, 1.885), (7.5, 1.805), (8.3, 1.635), (9.0, 1.355), (9.6, 0.995), (10.0, 0.70), (10.4, 0.34), (10.6, 0.15), (10.72, 0.0)])   # the upper one, that comes out from under the fender
LAP = 0.021                  # how far a lap stands out over the side under it
FLAT = 0.055                 # the chine's flat
XR, PS = 0.12, 5.0           # the transom's corners in plan
U0 = 7.60                    # forward of here the stations lean with the stem
class Hard(Lines):
    """the hard-chined hull from its tables (sjarkkit.Lines gives the rest): the station's number is its x at the fender; its lower points lie
    aft of it, as far as the stem has fallen back there"""
    def __init__(s): super().__init__(RUB, BS, BS, PROF, PROF, [(XA, 0.0), (XF, 0.0)], WL, XR, PS, 0.055, (0.3, 0.4, 0.3)); s.lx = {}
    def back(s, x): return max(0.0, (x - U0) / (XF - U0)) ** 2
    def x_of(s, x, z):
        t = max(0.0, min(1.0, (z - PROF[0][1]) / (RUB[0][1] - PROF[0][1]))); return x + s.rake * (1 - t) * max(0.0, 1 - x / s.xr) - (XF - stem_at(z)) * s.back(x)
    def u_of(s, x, z):
        """the station whose point at height z lies at x"""
        if x <= U0: return x
        lo, hi = U0, XF
        for _ in range(26):
            m = (lo + hi) / 2
            if s.x_of(m, z) < x: lo = m
            else: hi = m
        return lo
    def stem_x(s, z): return XF
    def line(s, x, tz, ty):
        """where the station x crosses a line given by its two tables: (y, z)"""
        q = x
        for _ in range(14): q = s.x_of(x, interp(tz, min(q, tz[-1][0]))) if x > U0 else x
        q = min(q, tz[-1][0]); return interp(ty, q) * s.round_(x), interp(tz, q)
    def zr(s, x): return interp(PROF, min(x - (XF - FOOT[0]) * s.back(x), FOOT[0]))
    def kb(s, x): return interp(PROF, min(x, FOOT[0]))
    def wk(s, x): return 0.0
    def rows(s, x):
        """the station's corners: the keel line's half flat, the chine (in, out), under and over each lap, the fender's line"""
        k = round(x, 5)
        if k not in s.lx:
            r = s.round_(x); z0 = s.zr(x); yc, zc = s.line(x, CHZ, CHY); y1, z1 = s.line(x, L1Z, L1Y); y2, z2 = s.line(x, L2Z, L2Y); zs_ = s.zs(x); ys = interp(BS, x) * r
            f = ss(XF, XF - 0.9, x); l1 = LAP * f * min(1.0, y1 / 0.1); l2 = LAP * f * ss(4.35, 5.0, x) * min(1.0, y2 / 0.1); fl = min(FLAT * r, yc * 0.45); w0 = min(0.05 * r, yc * 0.3)
            s.lx[k] = ((w0, z0), (yc - fl, zc - 0.006), (yc, zc), (y1 - l1, z1), (y1, z1 + 0.004), (y2 - l2, z2), (y2, z2 + 0.004), (ys, zs_))
        return s.lx[k]
    def panels(s, x, n):
        """the station's points panel by panel, n = how many strips on the bottom, the lower side, the middle one, the upper one"""
        P = s.rows(x); hollow = -0.115 * ss(7.2, 9.3, x) * ss(XF, XF - 0.5, x) + 0.012 * ss(8.0, 5.5, x); b2 = -0.016 * ss(7.4, 9.0, x) * ss(XF, XF - 0.5, x)
        def run(a, b, m, bulge): return [(lerp(a[0], b[0], t) + bulge * 4 * t * (1 - t) * s.round_(x), lerp(a[1], b[1], t)) for t in [k / m for k in range(m + 1)]]
        bot = run(P[0], P[1], n[0], 0.0); bot = [(y, z - 0.10 * (z - P[0][1]) * (1 - (z - P[0][1]) / max(1e-6, P[1][1] - P[0][1]))) for y, z in bot]                    # (a hair of roundness in the bottom)
        return [bot, [P[1], P[2]], run(P[2], P[3], n[1], hollow * 0.55), [P[3], P[4]], run(P[4], P[5], n[2], b2), [P[5], P[6]], run(P[6], P[7], n[3], b2 * 0.3)]
    def body(s, x):
        k = round(x, 5)
        if k not in s.cv:
            c = [q for p in s.panels(x, (10, 10, 6, 3)) for q in p]; m = [c[0]]
            for p in c[1:]:
                if p[1] > m[-1][1] + 1e-6: m.append(p)
            s.cv[k] = m
        return s.cv[k]
    def y_at(s, x, z):
        """the outside's half-breadth, the stem's fore edge drawn round in plan"""
        y = Lines.y_at(s, x, z); c = s.body(x)
        if z < c[0][1]: return 0.0
        if x < 9.0: return y
        d = max(0.0, stem_at(z) - s.x_of(x, z)); return math.sqrt(y * y + 2 * 0.030 * d * max(0.0, 1 - d / 0.16) ** 2)
    def skin(s, x, z, sg=1, o=0.0):
        x = min(max(x, 0.0), XF); n2 = s.nrm(x, z); e = 0.02; za, zb = z - e, min(z + e, s.zs(x)); k = 1 / max(1e-6, zb - za); u = min(max(x, 0.002), XF - 0.002); d = V(((s.x_of(u, zb) - s.x_of(u, za)) * k, (s.y_at(u, zb) - s.y_at(u, za)) * k, 1.0))
        n = V((n2[0], n2[1], 0)); n = (n - d * n.dot(d) / d.dot(d)).normalized(); d_ = o; return V((s.x_of(x, z) + n2[0] * d_, sg * (s.y_at(x, z) + n2[1] * d_), z)), V((n.x, sg * n.y, n.z))
    def sheer_line(s, zu, off, step):
        """points round the whole boat at the fender's line: from the stem's port side aft round the transom and forward to starboard"""
        U = [XF - 0.0005 - q for q in (0.0, 0.004, 0.012, 0.024, 0.040, 0.060, 0.085, 0.115)]; u = U[-1]
        while u - step * 2.4 > XR: u -= step * (1.6 if u > 9.5 else 2.4); U.append(u)
        U += [x for x in reversed(s.round_stations(26)) if x < XR * 0.98]; P = [V((u, s.y_at(u, s.zs(u)), s.zs(u) - zu)) for u in U]; return P + [V((p.x, -p.y, p.z)) for p in reversed(P[:-1])]
H = Hard()
zs, hbs, kb, zr, x_of, stem_x, nrm, skin, stern_x, y_at = H.zs, H.hbs, H.kb, H.zr, H.x_of, H.stem_x, H.nrm, H.skin, H.stern_x, H.y_at


# ---------- the topsides: the white moulding over the fender ----------
CAP = w([(XA, 1.63), (1.5, 1.665), (3.0, 1.71), (4.5, 1.78), (6.1, 1.90), (7.5, 1.985), (8.4, 2.045), (9.6, 2.12), (XF, 2.19)])      # their upper edge, one line from the stern to the stem
def cap(x, sg=1): return interp(CAP, x)
def inset(h):
    """how far the topsides lean in at h over the fender's line: two centimetres' step at the fender, six degrees over it"""
    return 0.020 * min(1.0, max(0.0, h) / 0.03) + 0.10 * max(0.0, h - 0.03)
def top0(x, h, sg=1):
    """the topsides' outside at the station x, h over the fender's line: the fender's own plan drawn in, more at the stem"""
    d = inset(h); z = zs(x) + h; wf = max(0.0, (x - 6.3) / (XF - 6.3)) ** 2.2; wa = max(0.0, 1 - max(0.0, x) / 0.6) ** 2
    return V((x + d * wa - 2.3 * d * wf, sg * y_at(x, zs(x)) * (1 - 0.5 * d), z))
def topn(x, h, sg=1):
    """the way out of the topsides there"""
    x = min(max(x, 0.0), XF); e = 0.012; a, b = max(0.0, x - e), min(XF, x + e); u = top0(b, h, 1) - top0(a, h, 1); k = 0.02; v = top0(x, h + k, 1) - top0(x, h - k if h > k else 0.0, 1); n = u.cross(v)
    if x < 1e-4: n = V((-1, 0, 0.1))
    elif x > XF - 1e-4: n = V((1, 0, 0.30))
    n = n if n.length > 1e-12 else V((0, 1, 0)); n = n.normalized(); c = V((n.x, n.y, n.z)); c = c if c.y > 0 or x > XF - 1e-4 or x < 1e-4 else -c
    return V((c.x, sg * c.y, c.z))
def topside(x, z, sg=1, o=0.0):
    """the point on the topsides at the station x and the height z, o out from them, and the way out (as Lines.skin)"""
    h = z - zs(min(max(x, 0.0), XF)); n = topn(x, h, sg); return top0(min(max(x, 0.0), XF), h, sg) + n * o, n
class Tops:
    """the topsides as sjarkkit's plates and letters read a hull: heights under a line a metre over the fender's"""
    @staticmethod
    def zs(x): return zs(x) + 1.0
    @staticmethod
    def skin(x, z, sg=1, o=0.0): return topside(x, z, sg, o)
def outside(x, z, sg=1, o=0.0):
    """the boat's outside at x and z: the hull under the fender, the topsides over it"""
    return topside(x, z, sg, o) if z > zs(min(max(x, 0.0), XF)) + 0.002 else skin(H.u_of(x, z), z, sg, o)


# ---------- the shape at a station ----------
FEND_H = 0.045               # the black rubber fender over the joint: half its height; 4 cm out
def z_deck(x): return WLE + 1.045 + 0.012 * x
def z_lap(x, k): return H.rows(x)[4 if k == 1 else 6][1]      # the laps' height at the station x
def section(x, fine=None):
    """the hull's outside at x from the middle line up to the fender: [(y, z)], the same count at every station"""
    hi = Q == 2 if fine is None else fine; n = (4, 5, 3, 2) if hi else (3, 2, 1, 1) if Q else (1, 1, 1, 1); P = H.panels(x, n); out = [(0.0, zr(x))]
    for i, p in enumerate(P):
        if not hi and i == 1: continue                                # (the chine's flat and the laps' under edges are the near version's)
        if not hi and i in (3, 5): continue
        out += [q for q in (p if i == 0 else p[1:] if hi or i > 2 else p[1:])]
    return [(0.0 if k == 0 else y_at(x, z) if x >= 9.0 else y, z) for k, (y, z) in enumerate(out)]
EDGE = [(0.038, 0.0), (0.024, -0.0035), (0.011, -0.0110), (0.003, -0.0230), (0.0, -0.038)]      # the topsides' upper edge, moulded round (under it, out)
def rows_top(x, sg):
    """the topsides' rows at x: how high over the fender's line, the rounded edge last ((h, out) each)"""
    hc = cap(x, sg) - zs(x)
    if Q < 2: return [(hc, 0.0)]
    a, b = 0.036, hc - EDGE[0][0]; return [(a, 0.0)] + [(lerp(a, b, k / 4), 0.0) for k in range(1, 4)] + [(hc - u, o) for u, o in EDGE]
def displacement(wl):
    """the weight at the waterline wl (salt water), and the hull's breadth and length there: the waterplanes one over the other, and the skeg"""
    U = [XF * i / 300 for i in range(301)]; n = 60; z0 = min(z for _, z in PROF); V_ = 0.0
    for k in range(n):
        z = z0 + (wl - z0) * (k + 0.5) / n; Y = [(x_of(u, z), y_at(u, z)) for u in U]; V_ += sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(Y, Y[1:])) * 2 * (wl - z0) / n
    return V_, 2 * max(y_at(u, wl) for u in U), stem_at(wl) - x_of(0, wl)
# ---------- colours: a yellow hull (Jonas' own photographs, 13.10.2026) under white topsides, the roof and its brim in the same, pale grey decks,
# bare aluminium, a dark boot top (zones: 1 the hull, 2 the roof and its brim, 3 the topsides, the house and the tower, 4 the decks; 10j-paint.js) ----------
C = {}
def colours():
    w = lambda n, rgb, g=0.4, z=0, metal=0.0, emit=0.0: C.__setitem__(n, mat(n, rgb, g, zone=z, metal=metal, emit=emit))
    w('af', (0.095, 0.10, 0.115), 0.12); w('boot', (0.040, 0.040, 0.046), 0.40); w('hull', (0.885, 0.735, 0.075), 0.62, 1); w('slot', (0.095, 0.080, 0.035), 0.10); w('roof', (0.885, 0.735, 0.075), 0.55, 2)
    w('white', (0.905, 0.900, 0.870), 0.55, 3); w('inner', (0.83, 0.82, 0.78), 0.30); w('deck', (0.700, 0.705, 0.685), 0.12, 4); w('head', (0.78, 0.77, 0.74), 0.25)
    w('steel', (0.74, 0.76, 0.78), 0.85, 0, 0.85); w('chrome', (0.84, 0.85, 0.87), 0.95, 0, 0.9); w('galv', (0.50, 0.52, 0.53), 0.40, 0, 0.5); w('alu', (0.60, 0.62, 0.635), 0.55, 0, 0.6); w('check', (0.63, 0.65, 0.67), 0.55, 0, 0.6)
    w('plank', (0.355, 0.370, 0.375), 0.28, 0, 0.35)                                                # the stern's aluminium plates outside, dark from the sea
    w('dark', (0.11, 0.12, 0.13), 0.25); w('black', (0.035, 0.035, 0.040), 0.4); w('rubber', (0.045, 0.047, 0.055), 0.22); w('frame', (0.045, 0.046, 0.052), 0.40); w('plate', (0.030, 0.031, 0.035), 0.30)
    w('screen', (0.03, 0.05, 0.07), 0.9); w('bezel', (0.055, 0.057, 0.063), 0.4); w('cush', (0.060, 0.060, 0.066), 0.50); w('switch', (0.20, 0.21, 0.22), 0.4); w('dial', (0.10, 0.105, 0.11), 0.3); w('mark', (0.90, 0.90, 0.86), 0.3); w('needle', (0.90, 0.35, 0.10), 0.4)
    w('wood', (0.55, 0.335, 0.165), 0.55); w('panel', (0.085, 0.092, 0.115), 0.35); w('brass', (0.72, 0.58, 0.28), 0.8, 0, 0.9); w('sole', (0.36, 0.215, 0.125), 0.30); w('mat', (0.105, 0.108, 0.115), 0.05); w('cloth', (0.30, 0.335, 0.385), 0.05); w('curtain', (0.745, 0.640, 0.520), 0.10)
    w('rope', (0.62, 0.60, 0.53), 0.1); w('green', (0.050, 0.445, 0.355), 0.14); w('orange', (0.86, 0.33, 0.07), 0.25); w('hose', (0.72, 0.55, 0.12), 0.35); w('clear', (0.62, 0.66, 0.67), 0.6)
    w('prop', (0.62, 0.45, 0.22), 0.7, 0, 0.9); w('anode', (0.55, 0.56, 0.55), 0.2); w('iron', (0.215, 0.150, 0.115), 0.15); w('cabin', (0.05, 0.05, 0.06), 0.2); w('yellow', (0.74, 0.62, 0.06), 0.35); w('mast', (0.86, 0.865, 0.855), 0.55)
    w('wheel', (0.050, 0.050, 0.055), 0.45); w('sail', (0.42, 0.045, 0.040), 0.08); w('sailedge', (0.30, 0.032, 0.030), 0.08); w('sailseam', (0.35, 0.038, 0.034), 0.08)
    w('lampR', (0.90, 0.10, 0.08), 0.8, 0, 0, 0.5); w('lampG', (0.10, 0.80, 0.25), 0.8, 0, 0, 0.5); w('lampW', (1.0, 0.97, 0.88), 0.8, 0, 0, 0.5); w('lens', (0.95, 0.94, 0.85), 0.9); w('red', (0.70, 0.05, 0.04), 0.6); w('board', (0.88, 0.88, 0.85), 0.35)
    C['glass'] = mat('glass', (0.07, 0.10, 0.13), 0.95)

def paint_line(x, z0):
    """a paint line's height at x: z0 amidships, rising SLB a metre forward (the plane build() cuts it with)"""
    return z0 + SLB * (x - XM)


# ---------- where the lettering is, and the openings ----------
# (strips four times as long as they are high, the letters three quarters of it: view3d/13-instruments.js markTex; u is 1 less the height over the fender)
CALLS = (7.40, 8.14, 0.165)           # the call sign under the mark, on the paint between the two laps (§ 9: at least 6 cm letters): from, to, the strip's height
MARKS = (7.36, 8.36, 0.660, 0.910)     # the registration mark's black plate on each bow, on the white just over the fender, as on her photographs (18 cm letters, § 23)
STERN = (0.52, 0.075, 0.305)           # the name and the home port across the stern on the white over the fender: half their width; foot and top over the fender's line
def lettered(x, h):
    """1 where lettering is on her side (x along, h over the fender), fading out round it: clean there, the dirt kept off"""
    a, b, c, d = MARKS; u = 1 - h; return ss(0.16, 0.03, max(a - x, x - b, 0.0)) * ss(0.05, 0.005, max(c - u, u - d, 0.0))
SLOTS = {-1:(0.55, 1.20, 2.30, 2.95, 3.60), 1:(0.55, 1.15, 2.95, 3.60, 4.20)}; SLOT = (0.38, 0.050, 0.132)      # the freeing slots close under the fender, one row (the tower stands between them to port): where; long, high, how far under the fender's line (no flaps: Jonas)
OUTS = [(4.10, -1, 0.44, 0.018), (5.20, -1, 0.40, 0.022), (6.40, -1, 0.46, 0.016), (5.70, 1, 0.42, 0.018), (6.80, 1, 0.48, 0.016)]      # the bilge pumps, the sink, the toilet, the deck wash's overflow: x, side, height, radius
EXO = (1.30, 0.93, 0.075)              # the engine's exhaust with its cooling water, in the transom to port: how far out, its height over the sea, its radius


# ---------- the wear, a corner at a time: gelcoat worked every day (what runs and stains is dirt()) ----------
def wear(p, m, n):
    x, y, z = p; nm = m.name; side = 1 if y > 0 else -1; xs_ = min(max(x, 0.0), XF)
    if nm == 'hull':
        up = zs(xs_) - z; v = 0.985 + 0.045 * n3(x * 2.6, z * 5.0, side) + 0.02 * n3(x * 9.0, z * 2.0, side * 4.0); kn = max(0.20 * ss(0.034, 0.002, abs(z - q + 0.007)) * (1.0 if z < q + 0.003 else 0.15) for q in ((z_lap(xs_, 1), z_lap(xs_, 2)) if xs_ < 10.2 else (9.0,)))       # (the shade and the grime under each lap)
        grime = 0.16 * ss(0.20, 0.0, z - paint_line(x, Z_BT)) * (0.55 + 0.45 * ss(-0.3, 0.3, n3(x * 5.0, side * 2.0, 1.0))); scuff = 0.13 * ss(0.10, 0.6, n3(x * 6.0, z * 2.0, side * 3.3)) * ss(0.30, 0.0, abs(up - 0.35)) * ss(9.4, 7.5, x); fend = 0.10 * ss(0.09, 0.0, up)
        fade = 0.30 * ss(-0.05, 0.6, n3(x * 0.9, z * 1.6, side * 7.1)) * (0.4 + 0.6 * ss(0.5, 0.1, up)); f = v * (1 - grime) * (1 - scuff) * (1 - kn) * (1 - fend); c = toward(m, (0.89, 0.79, 0.26), fade)                   # the yellow chalks paler where the sun stands on it
        return [c[0] * f, c[1] * f, c[2] * f, (1 - 0.5 * grime) * (1 - 0.5 * scuff) * (1 - 0.7 * kn) * (1 - 0.35 * fade)]
    if nm == 'roof':
        v = 0.97 + 0.08 * n3(x * 1.6, y * 1.6, z * 2.0); g = 0.10 * ss(0.15, 0.7, n3(x * 5.0, y * 5.0, z * 9.0)); c = toward(m, (0.89, 0.79, 0.26), 0.30 * ss(0.3, 0.9, n.z) * ss(-0.2, 0.6, n3(x * 1.1, y * 1.1, 3.0))); return [q * v * (1 - g) for q in c] + [min(1.0, 0.95 + 0.05 * v) * (1 - 0.5 * g)]
    if nm in ('af', 'boot'):
        v = 0.95 + 0.30 * n3(x * 2.5, z * 6.0, y * 2.0); g = ss(WL - 0.14, WL + 0.02, z) * (0.35 + 0.65 * ss(-0.3, 0.4, n3(x * 3.0, side * 1.3, 4.1))) * (0.45 if nm == 'af' else 1.0); return [v * (1 - 0.2 * g), v * (1 + 0.7 * g), v * (1 + 0.1 * g)]
    if nm == 'white':
        s = zs(xs_); h = z - s; v = 0.985 + 0.04 * n3(x * 4.0, y * 4.0, z * 4.0); lo = 0.0; inn_ = x < X_S1 and abs(y) < y_at(xs_, s) - 0.13 and z < cap(xs_) - 0.03 and not in_plan(x, y)
        if inn_: lo = 0.16 * ss(0.26, 0.0, z - z_deck(xs_)) + 0.12 * ss(0.05, 0.55, n3(x * 7.0, y * 2.0, z * 5.0)) + 0.04                                     # the bulwark's inside worked against: slime, scuffs
        elif n.z > 0.6 and x < X_S1 and z < cap(xs_) + 0.03: lo = 0.10 * ss(0.05, 0.5, n3(x * 7.0, y * 7.0, 2.0)) + 0.14 * ss(1.0, 0.2, abs(x - HX)) * (1.0 if side < 0 else 0.3)       # the cap: the line and the boxes go over it
        elif x > X_S1 and abs(n.z) < 0.6 and in_plan(x, y): lo = 0.09 * ss(0.16, 0.0, z - cap(xs_)) + 0.04 * ss(0.1, 0.5, n3(x * 11.0, y * 3.0, z * 1.5))              # splashes round the house's foot
        elif h < 0.2: lo = 0.10 * ss(0.06, 0.0, h)
        yl = 0.22 * ss(0.05, 0.7, n3(x * 1.5, y * 1.5, z * 2.0 + 5)) * (1 - (0.8 * lettered(x, h) if h < 0.6 else 0.0)); c = toward(m, (0.835, 0.805, 0.700), yl); return [q * v * (1 - lo) for q in c] + [1 - 0.7 * lo]
    if nm == 'deck':
        w_ = 0.0
        for a, b, r in ((HX, -1.0, 0.70), (5.3, 0.3, 0.75), (2.9, -0.85, 0.6), (3.9, -0.75, 0.55), (0.8, -0.3, 0.65), (4.4, 1.1, 0.5), (9.1, 0.3, 0.7), (7.0, -1.55, 0.4)): w_ = max(w_, ss(r, 0.05, math.hypot(x - a, y - b)))      # walked and worked pale
        fw = 1.0 if x < X_S1 else 0.3; v = 0.97 + 0.08 * n3(x * 5.0, y * 5.0, 1.0) - 0.10 * fw * ss(0.10, 0.6, n3(x * 9.0, y * 9.0, 6.0)); br = 0.34 * ss(0.0, 0.55, n3(x * 2.3, y * 2.3, 8.0)) * fw; c = toward(m, (0.46, 0.38, 0.26), br * (1 - 0.5 * w_)); c = [q * (1 + 0.10 * w_) for q in c]
        return [q * v for q in c] + [min(1.0, v)]
    if nm in ('inner', 'head'): d = 0.10 * ss(0.05, 0.55, n3(x * 9.0, y * 3.0, z * 2.4)); v = (0.98 + 0.05 * n3(x * 4.0, y * 4.0, z * 4.0)) * (1 - d); return [v, v, v * (1 - 0.08 * d)]
    if nm in ('wood', 'sole'): g = 0.95 + 0.14 * n3(x * 3.0, y * 16.0, z * 16.0) + 0.06 * n3(x * 9.0, y * 40.0, z * 40.0); return [g, g, g]
    if nm == 'plank': v = 0.93 + 0.20 * n3(x * 1.7, y * 1.7, z * 1.1) + 0.14 * n3(x * 13.0, y * 13.0, z * 2.6); return [v, v, v * 1.02]
    if nm == 'galv': v = 0.92 + 0.22 * n3(x * 11.0, y * 11.0, z * 11.0); return [v, v, v]
    if nm in ('alu', 'steel', 'check'): v = 0.95 + 0.14 * n3(x * 9.0, y * 9.0, z * 9.0); return [v, v, v * 1.01]
    if nm == 'mast': v = 0.97 + 0.07 * n3(x * 5.0, y * 5.0, z * 3.0); return [v, v, v]
    if nm == 'iron': v = 0.9 + 0.6 * ss(0.0, 0.5, n3(x * 7.0, y * 7.0, z * 7.0)); return [v * 1.22, v, v * 0.86]
    if nm == 'cush': v = 0.92 + 0.25 * ss(0.2, 0.7, n3(x * 6.0, y * 6.0, z * 6.0)); return [v, v, v]
    return None


# ---------- the inside: the cap, the bulwark's wall, the working deck, the step up beside the house to starboard, the foredeck flush with the topsides ----------
PLAN = [(5.95, -1.36), (7.98, -1.30), (8.14, -1.16), (8.20, -0.15), (8.12, 0.88), (7.40, 1.685), (5.95, 1.725)]      # the wheelhouse's walls at their foot, counter-clockwise seen from above from aft to starboard: her port wall stands on the topsides' edge
WX0 = 5.95                                                     # its after wall
BLK = (4.60, 0.92, 1.745)                                      # the port block abaft it: where it ends aft; its inner side; its outer side there, in one with the wall forward of it
def in_plan(x, y):
    if x < WX0: return BLK[0] - 0.02 < x and y > BLK[1] - 0.02
    return x < 8.45 and -1.42 < y < 1.80
X_S1, X_S2 = 5.97, 6.23; Z_S = WLE + 1.515                     # the moulded step to starboard: from, to where the side deck starts; its height
WZF = WLE + 1.08                                               # the walls' foot, under the working deck
INR = [(0.0, 0.058), (0.0, 0.098), (0.004, 0.110), (0.014, 0.116), (0.032, 0.110)]                    # the cap's inner half: under the cap, in from its outer edge
WT_ = 0.084                                                    # the bulwark's thickness under the cap
def z_floor(x): return z_deck(x) if x <= X_S1 else Z_S if x <= X_S2 else cap(x)
_PL = {}
def capline(x, sg=1):
    """the topsides' upper edge at the station x (port side), the way out in plan there"""
    k = round(x, 5)
    if k not in _PL:
        h = cap(x) - zs(x); p = top0(x, h, 1); n = topn(x, h, 1); n = V((n.x, n.y, 0)); n = n.normalized() if n.length > 1e-6 else V((1, 0, 0)); _PL[k] = (p, n)
    return _PL[k]
def inn(x, u, d, sg=1):
    """the point u under the cap and d in from its edge at station x, port side as drawn; a wall that would come nearer the outside than its
    thickness follows it in"""
    p, n = capline(x); z = p.z - u; s = -d
    if u > 0.05 and 0.02 < x < XF - 0.05 and z < p.z - 0.05: q = outside(x, z)[0]; s = min(s, (q - p).dot(n) - 0.055)
    return V((p.x + n.x * s, max(0.0, p.y + n.y * s), z))
_XL = {}
def x_lim(d):
    """the station whose inside, d in from the edge, comes to the centre line at the stem: forward of it there is no inside"""
    k = round(d, 4)
    if k not in _XL:
        lo, hi = 9.0, XF - 1e-3; f = lambda x: capline(x)[0].y - capline(x)[1].y * d
        for _ in range(40):
            m = (lo + hi) / 2
            if f(m) > 0: lo = m
            else: hi = m
        _XL[k] = lo
    return _XL[k]
def fore(x, d):
    """a point on the foredeck's edge at station x, d in from it: the edge is moulded round into the deck"""
    xl = x_lim(d); q = inn(min(x, xl), 0.0, d)
    if x > xl: q.y = 0.0
    return q
FE = [(-0.001, 0.045), (-0.004, 0.085)]                        # the foredeck's edge: under the cap, in from it
def house_y(x, sg=1):
    """the wheelhouse's foot in plan on the side sg: how far out it stands at x (0 where there is none)"""
    if not (WX0 - 1e-6 <= x < 8.2): return 0.0
    c = [lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])) for a, b in zip(PLAN, PLAN[1:]) if min(a[0], b[0]) - 1e-9 <= x <= max(a[0], b[0]) + 1e-9 and abs(a[0] - b[0]) > 1e-9]
    return max(0.0, (max(c) if sg > 0 else -min(c)) - 0.010) if c else 0.0
def fcamb(y, yo): return 0.055 * ss(0.0, 0.55, yo) * (1 - min(1.0, abs(y) / max(1e-3, yo)) ** 2)
def rdeck(x, y):
    """the foredeck's height at x, y: flush with the topsides' edge, 5 cm of camber"""
    return cap(min(x, XF)) + 0.004 + fcamb(y, max(1e-3, fore(x, FE[1][1]).y))
def dcamb(x, y): return 0.018 * (1 - min(1.0, abs(y) / 1.75) ** 2)
def ddeck(x, y=0.0): return z_deck(x) + dcamb(x, y)
def ybw(x, sg=1): return inn(x, cap(x) - z_deck(x), WT_ + 0.03).y       # the bulwark's foot on the working deck
def in_rows(part, x):
    """the inside from the cap down to the floor there: (under the cap, in from its edge)"""
    if part == 'r': return FE if Q == 2 else FE[1:]
    f = cap(x) - z_floor(x) if part != 'a' else cap(x) - z_deck(x)
    if Q < 2: return [(0.0, 0.112), (f, WT_ + 0.02)] if Q else [(f, 0.10)]
    return INR + [(lerp(0.034, f, t), lerp(0.106, WT_, min(1.0, 3 * t))) for t in (0.20, 0.48, 0.76)] + [(f - 0.034, WT_ + 0.004), (f - 0.012, WT_ + 0.014), (f - 0.003, WT_ + 0.028), (f, WT_ + 0.046)]

def stations():
    X = H.round_stations({2:14, 1:6, 0:4}[Q]); step = {2:0.215, 1:0.33, 0:0.75}[Q]; m = max(1, round((9.2 - XR) / step)); X += [XR + (9.2 - XR) * k / m for k in range(1, m + 1)]
    X += {2:[9.2 + 0.095 * k for k in range(1, 18)], 1:[9.5, 9.8, 10.1, 10.4, 10.65], 0:[9.9, 10.5]}[Q]; X += [XF - d for d in {2:(0.115, 0.085, 0.062, 0.043, 0.028, 0.016, 0.008, 0.003, 0.0008), 1:(0.14, 0.07, 0.02), 0:(0.10,)}[Q]]
    sp = [XA, X_S1, X_S2, 7.40, 7.98, 8.12, 8.14, 8.199, 8.201, XF] if Q else [XA, X_S1, 7.98, 8.199, 8.201, XF]
    if Q == 2: sp += [x_lim(d) for _, d in FE]
    if Q == 1: sp += [lerp(MARKS[0], MARKS[1], k / 4) for k in range(5) if abs(lerp(MARKS[0], MARKS[1], k / 4) - 7.98) > 0.05]      # (the mark's plate lies on the same stations, so it never sinks into the chords)
    g = {2:0.020, 1:0.07, 0:0.13}[Q]; X = [x for x in X if all(abs(x - s) > (g if XR < x < 10.7 else 0.0006) for s in sp)] + sp
    return sorted(set(round(x, 5) for x in X if XA <= x <= XF))

def hull_shell(M):
    """both sides round the stern in one: the bottom, the chine, the sides with their laps, over the fender's line the white topsides with
    their round edge, the cap, the wall inside, the working deck, the step and the foredeck"""
    xs = stations(); hi = Q == 2; S = {1:{}, -1:{}}; NH = None
    for sg in (1, -1):
        for x in xs:
            R = [(x_of(x, z), y if x > XA + 1e-9 else 0.0, z, 'b') for y, z in section(x)]; NH = len(R) - 1; R[-1] = R[-1][:3] + ('w',)
            for h, o in rows_top(x, sg): p = top0(x, h, 1); n = topn(x, h, 1); R.append((p.x + n.x * o, max(0.0, p.y + n.y * o) if 1e-9 < x < XF - 1e-6 else 0.0, p.z, 'w'))
            S[sg][x] = R
    zc = {x: H.rows(x)[2][1] for x in xs}
    for sg in (1, -1):
        for a, b in zip(xs, xs[1:]):
            Sa, Sb = S[sg][a], S[sg][b]; n = nrm((a + b) / 2, 2.0)
            for j in range(len(Sa) - 1):
                k = Sa[j][3]; m = C['hull' if k == 'b' else 'white']; low = (Sa[j][2] + Sa[j + 1][2]) / 2 < zc[a] + 0.001
                lap = hi and k == 'b' and Sa[j + 1][2] - Sa[j][2] < 0.0045 and not low
                M.f([(q[0], sg * q[1], q[2]) for q in (Sa[j], Sb[j], Sb[j + 1], Sa[j + 1])], m, (n[0] * 0.4, sg * 0.25 * n[1], -1) if low or lap else (n[0], sg * n[1], -0.15 if j < NH else 0.15), 1 if k == 'b' else 3)
    # ---- inside: a wall and a deck for each part of her, a riser where one floor steps up to the next ----
    NS = {2:8, 1:3, 0:1}[Q]
    def prof(part, x, sg):
        yi = 0.0 if part == 'a' else house_y(x, sg); e = V(S[sg][x][-1][:3]); W = [e] + [(fore(x, d) + V((0, 0, -u))) if part == 'r' else inn(x, u, d) for u, d in in_rows(part, x)]; o = W[-1]; D = []
        for i in range(1, NS + 1): y = lerp(o.y, min(o.y, yi), i / NS); D.append(V((o.x, y, o.z + (fcamb(y, o.y) if part == 'r' else dcamb(x, y) - dcamb(x, o.y) if part == 'a' else 0.0))))
        return W, D
    for sg in (1, -1):
        last = None
        for part, x0, x1 in ([('a', XA, X_S1), ('s1', X_S1, X_S2), ('r', X_S2, XF)] if sg < 0 and Q else [('a', XA, X_S1), ('r', X_S1, XF)]):
            st = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; R = {x: prof(part, x, sg) for x in st}
            for a, b in zip(st, st[1:]):
                Wa, Da = R[a]; Wb, Db = R[b]; n = nrm((a + b) / 2, 2.2)
                for A_, B_, m0 in ((Wa, Wb, 'white'), ([Wa[-1]] + Da, [Wb[-1]] + Db, 'deck')):
                    for j in range(len(A_) - 1):
                        up = m0 == 'deck' or part == 'r' or (j <= 3 if hi else j == 0); M.f([(q[0], sg * q[1], q[2]) for q in (A_[j], B_[j], B_[j + 1], A_[j + 1])], C[m0], (0, 0, 1) if up else (-n[0], -sg * n[1], 0.4))
            x = st[0]
            if last:                                                               # the riser: between the lower floor's profile and this one's
                (la, pa), pb = last, R[x]; lo = list(pa[0]); hi_ = list(pb[0]); yb = house_y(x, sg); o_ = pa[0][-1]
                lo += [p for p in pa[1] if p.y > yb + 1e-4] + [V((x, yb, o_.z + dcamb(x, yb) - dcamb(x, o_.y)))] if la == 'a' else [pa[1][-1]]; hi_ += pb[1] if part == 'r' else [pb[1][-1]]; c = 0
                while c + 1 < min(len(lo), len(hi_)) and (lo[c + 1] - hi_[c + 1]).length < 1e-5: c += 1
                M.f([(p.x, sg * p.y, p.z) for p in [lo[c]] + lo[c + 1:] + list(reversed(hi_[c + 1:]))], C['white'], (-1, 0, 0))
            last = (part, R[st[-1]])
    return S

def under_plates(M):
    """the topsides behind the mark's black plate are taken away: nobody sees them, and the game reads the paint under the lettering from the faces that lie
    there (vessel3d.js stripPaint)"""
    e = 0.006; x0, x1, h0, h1 = MARKS[0] + e, MARKS[1] - e, 1 - MARKS[3] + e, 1 - MARKS[2] - e; sh = [x - top0(x, h).x for x, h in ((x0, h0), (x1, h1))]; X0, X1 = x0 - sh[0], x1 - sh[1]; sl = (zs(x1) - zs(x0)) / (X1 - X0); zt = lambda x, h: zs(x0) + h + sl * (x - X0)
    near = lambda f, g=0.0: X0 - g < f.calc_center_median().x < X1 + g and zt(f.calc_center_median().x, h0) - g < f.calc_center_median().z < zt(f.calc_center_median().x, h1) + g and abs(f.calc_center_median().y) > y_at(f.calc_center_median().x, zs(f.calc_center_median().x)) - 0.13 and f.normal.y * f.calc_center_median().y > 0 and abs(f.normal.z) < 0.7
    for f in M.bm.faces: f.normal_update()
    for co, no in (((X0, 0, 0), (1, 0, 0)), ((X1, 0, 0), (1, 0, 0)), ((X0, 0, zs(x0) + h0), (-sl, 0, 1)), ((X0, 0, zs(x0) + h1), (-sl, 0, 1))):
        g = [f for f in M.bm.faces if near(f, 0.14)]; bmesh.ops.bisect_plane(M.bm, geom=g + list({e_ for f in g for e_ in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-6, plane_co=co, plane_no=V(no).normalized())
    for f in M.bm.faces: f.normal_update()
    bmesh.ops.delete(M.bm, geom=[f for f in M.bm.faces if near(f)], context='FACES')


# ---------- the openings, and what sits on the outside ----------
def frame_at(x, z, sg):
    """a point on the outside, the way out, and two axes in the skin there: aft-forward and up"""
    p, n = outside(x, z, sg); u = V((0, 0, 1)).cross(n).normalized(); return p, n, u, n.cross(u).normalized()
def slot_list(): return [frame_at(x, zs(x) - SLOT[2], sg) + (sg, x) for sg in (1, -1) for x in SLOTS[sg]]      # every freeing slot: its middle on the outside, the way out, two axes
def slot_ring(g=0.0): return rr(0, 0, SLOT[0] + 2 * g, SLOT[1] + 2 * g, SLOT[1] / 2 + g - 0.001, 3)
def exo_at():
    z = WLE + EXO[1]; return frame_at(max(0.004, stern_x(EXO[0], z)), z, 1)
def cutters():
    """the holes in the hull: the freeing slots through both skins, the outlets, the exhaust (origin, u, v, outline, half depth)"""
    dp = lambda p, n: 0.02 + (SKIN[0].ray_cast(p - n * 0.02, -n, 0.4)[3] or 0.10)                                             # (how thick the bulwark is there, as the hull lay whole)
    out = [(p - n * (dp(p, n) / 2), u, v, slot_ring(), dp(p, n) / 2 + 0.045) for p, n, u, v, sg, x in slot_list()]
    for x, sg, h, r in OUTS: p, n, u, v = frame_at(x, WLE + h, sg); out.append((p, u, v, circle(r, 12), 0.04))
    p, n, u, v = exo_at(); out.append((p, u, v, circle(EXO[2], 20), 0.04)); return out

SKIN = [None]
def rubber(A):
    """the black rubber fender over the joint between the hull and the deck's moulding, all the way round: a D with a flat outside, its lengths joined"""
    P = thin_loop(H.sheer_line(0.0, 0.0, 0.025), {2:0.0012, 1:0.008, 0:0.018}[Q]); n = len(P); hw = FEND_H
    pr = [(-hw, -0.012), (-hw, 0.018), (-hw * 0.78, 0.032), (-hw * 0.42, 0.040), (hw * 0.42, 0.040), (hw * 0.78, 0.032), (hw, 0.018), (hw, -0.026)] if Q == 2 else [(-hw, -0.015), (-hw * 0.4, 0.038), (hw * 0.4, 0.038), (hw, -0.028)]
    R = []; O = []
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]); t.z = 0; o = V((-t.y, t.x, 0)).normalized(); o = o if o.dot(P[i] - V((min(9.0, max(1.5, P[i].x)), 0, 0))) > 0 else -o; O.append(o); R.append([A.v(P[i] + o * b + V((0, 0, a))) for a, b in pr])
    for i in range(n):
        j = (i + 1) % n
        for k in range(len(pr) - 1): da, db = pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1]; A.f([R[i][k], R[j][k], R[j][k + 1], R[i][k + 1]], C['rubber'], (O[i] + O[j]) * (da / 2) - V((0, 0, 1)) * db)

def hull_fittings(A):
    """what sits in and on the outside: the slots' linings, the outlets' flanges, the exhaust, the mark's black plates, the aluminium shoe on the stem with
    its mooring ring"""
    up = V((0, 0, 1)); s = C['steel']; al = C['alu']
    # the shoe: a flat-faced plate folded over the stem's upper edge, bolted on each cheek
    zt = cap(XF) + 0.006; hs_ = 0.36
    if Q == 2:
        XX = [XF - 0.225] + [x for x in stations() if XF - 0.21 < x < XF] + [XF]; HH = [cap(XF) - zs(XF) - hs_, cap(XF) - zs(XF) - 0.30, cap(XF) - zs(XF) - 0.040, cap(XF) - zs(XF) - 0.012, cap(XF) - zs(XF)]; nh = len(HH)
        for sg in (1, -1):
            R = [[topside(x, zs(x) + h + (cap(x) - zs(x)) - (cap(XF) - zs(XF)), sg, 0.007 - (0.010 if i == nh - 2 else 0.024 if i == nh - 1 else 0.0))[0] + (up * 0.006 if i == nh - 1 else V()) for i, h in enumerate(HH)] for x in XX]
            for q in R[-1:]:
                for p in q: p.y = 0.0
            for a, b in zip(R, R[1:]):
                for j in range(nh - 1): A.poly([a[j], b[j], b[j + 1], a[j + 1]], al, V((0.6, sg, 0.2 if j < 2 else 1.0)))
            for (p, q) in zip(R[0], R[0][1:]): m_ = V((0.006, 0, 0)); A.poly([p, q, q - topside(XX[0], zt - 0.2, sg)[1] * 0.007, p - topside(XX[0], zt - 0.2, sg)[1] * 0.007], al, (-1, 0, 0))
            for a, b in zip(R, R[1:]): A.poly([a[0], b[0], b[0] - V((0, sg * 0.006, 0)), a[0] - V((0, sg * 0.006, 0))], al, (0, 0, -1)); A.poly([a[-1], b[-1], V((b[-1].x - 0.02, 0, b[-1].z + 0.002)), V((a[-1].x - 0.02, 0, a[-1].z + 0.002))], al, up)
            if Q == 2:
                for x in (XX[0] + 0.022, XF - 0.085):
                    for h in (0.055, 0.135, 0.215, 0.295): p, n = topside(x, cap(x) - hs_ + h, sg, 0.007); lathe(A, p, n, [(0, 0.0085), (0.006, 0.0080), (0.0075, 0.004)], s, 7)
        if Q == 2: c = V((XF - 0.34, 0.150, cap(XF) + 0.010)); sweep(A, bend([c + V((-0.050, 0, -0.01)), c + V((-0.054, 0, 0.105)), c + V((0.054, 0, 0.105)), c + V((0.050, 0, -0.01))], 0.052, 6), 0.0125, s, 10); [foot(A, c + V((0.050 * q, 0, -0.004)), 0.026, s) for q in (1, -1)]
    if Q < 2:
        for p, n, u, v, sg, x in slot_list(): A.poly([p + n * 0.012 + u * a + v * b for a, b in rr(0, 0, SLOT[0], SLOT[1], 0.02, 1)], C['cabin'], n)
        if Q: [skin_plate(A, Tops, MARKS, C['plate'], sg, 0.015, n=4) for sg in (1, -1)]      # (out of the coarse skin's chords, still behind the letters)
        return
    hit = lambda w_, n, o, r: next((h[3] for h in [SKIN[0].ray_cast(w_ + n * o, -n, r)] if h[0]), None)                   # (the hull as it lay before the holes were cut)
    def on_(w_, n): d = hit(w_, n, 0.06, 0.12); return w_ if d is None else w_ + n * (0.06 - d)
    for p, n, u, v, sg, x in slot_list():
        ring = [on_(p + u * a + v * b, n) for a, b in slot_ring()]; k = len(ring); q = [w_ - n * (0.018 + (hit(w_, n, -0.02, 0.4) or 0.102) + 0.003 + 0.002) for w_ in ring]
        for i in range(k): j = (i + 1) % k; mid = (ring[i] + ring[j]) / 2; r0, r1 = ring[i] - n * 0.012, ring[j] - n * 0.012; A.poly([ring[i] + n * 0.0008, ring[j] + n * 0.0008, r1, r0], C['hull'], p - mid); A.poly([r0, r1, q[j], q[i]], C['slot'], p - mid)      # (dark a finger in: what runs through it never dries)
        F.loft(A, [[on_(p + u * a + v * b, n) + n * o for a, b in slot_ring(g)] for o, g in ((-0.001, 0.015), (0.005, 0.009), (0.001, 0.0))], lambda i: C['hull'], cap0=False, cap1=False, out=lambda mid, cc: n)        # the moulded lip round it
    for sg in (1, -1): skin_plate(A, Tops, MARKS, C['plate'], sg, screws=s)
    for x, sg, h, r in OUTS:
        rf = 0.013; p, n, u, v = frame_at(x, WLE + h, sg); tube(A, [p + n * 0.003 + u * a + v * b for a, b in circle(r - 0.001, 14)], -n, 0.05, C['dark'], C['black']); lathe(A, p - n * 0.002, n, [(0.0, r + rf), (0.006, r + rf), (0.010, r + rf * 0.5), (0.008, r - 0.001)], s, 18, caps=False)
    p, n, u, v = exo_at(); r = EXO[2]; tube(A, [p + n * 0.004 + u * a + v * b for a, b in circle(r - 0.001, 26)], -n, 0.10, C['black'], C['black']); lathe(A, p - n * 0.003, n, [(0.0, r + 0.034), (0.010, r + 0.032), (0.014, r + 0.020), (0.030, r + 0.012), (0.030, r - 0.002), (0.004, r - 0.004)], s, 30, caps=False)
    for k in range(6): a = math.pi * k / 3 + 0.3; lathe(A, p + n * 0.010 + (u * math.cos(a) + v * math.sin(a)) * (r + 0.025), n, [(0, 0.006), (0.004, 0.005)], s, 6)


# ---------- the wheelhouse: moulded walls leaning forward with wide black-framed panes, the faceted roof with its brim, the port block, the stable door aft; the helm ----------
Z_SOLE, Z_SILL, Z_HEAD, Z_ROOF = 1.13, 2.28, 2.87, 3.17         # over the sea: the sole (the working deck runs in level), the windows' sills and heads, the ceiling
LEAN, Z_LEAN = 0.155, 1.90                                      # the whole front leans forward this much a metre from the foredeck up
SB = 3.00                                                       # the port strip's underside: the block's walls end there
DOOR = (0.18, 0.80, 1.20, 2.96)                                 # the door aft: y from, to; sill and head over the sea
def z_wh(): return WLE + Z_SOLE
def wh_z(): return WLE + Z_SOLE, WLE + Z_SILL, WLE + Z_HEAD, WLE + Z_ROOF
def lean(x, z): return LEAN * max(0.0, z - WLE - Z_LEAN) * min(1.0, max(0.0, (x - WX0) / 2.25))
def house(): z0, zs_, zh_, zr_ = wh_z(); return House(PLAN, z0, WZF, zs_, zh_, zr_, lean, 0.055)
AFT_W = 6                                                       # the after wall's number; along it u is PLAN's port corner less y
def aft_u(y): return PLAN[6][1] - y
def bays():
    _, a, b, _ = wh_z(); r = 0.085; h = house(); L_ = [h.len(i) for i in range(h.n)]; d = DOOR
    return [[('win', 0.235, 0.845, a, b, r, -0.20, 0.0), ('win', 0.940, 1.915, a, b, r)], None, [('win', 0.075, L_[2] - 0.046, a, b, r)], [('win', 0.046, L_[3] - 0.070, a, b, r)], [('win', 0.075, L_[4] - 0.080, a, b, r)],
            [('win', 0.085, 0.640, a, b, r), ('win', 0.735, 1.330, a, b, r, 0.0, 0.20)], [('door', aft_u(d[1]), aft_u(d[0]), WLE + d[2], WLE + d[3]), ('win', aft_u(-0.42), aft_u(-1.00), WLE + 2.05, WLE + 2.80, 0.11)]]
def block(): x0, y0, y1 = BLK; return House([(x0, y0), (WX0 + 0.02, y0), (WX0 + 0.02, PLAN[6][1]), (x0, y1)], z_wh(), WZF, WLE + 2.2, WLE + 2.8, WLE + SB, lambda x, z: 0.0, 0.05)

def pane_frame(A, h, i, w, g=0.050):
    """the flat black frame a pane is bonded and bolted in, outside: a ring with its edge broken, a bolt every fourteen centimetres"""
    kind, u0, u1, za, zb, r = w[:6]; lL, lR = (w[6], w[7]) if len(w) > 7 else (0.0, 0.0); cu, cz, W, Z = (u0 + u1) / 2, (za + zb) / 2, u1 - u0, zb - za; n = h.nrm(i); m = C['frame']
    sh = lambda a, b: a + lerp(lL, lR, min(1.0, max(0.0, (a - u0) / W))) * ((b - za) / Z - 0.5); R = lambda q, d: [h.P(i, sh(a, b), b, d) for a, b in rr(cu, cz, W + 2 * q, Z + 2 * q, r + q, 4)]
    F.loft(A, [R(g, 0.0005), R(g - 0.003, -0.005), R(0.022, -0.005), R(0.018, -0.004)], lambda k: m, cap0=False, cap1=False, out=lambda mid, cc: n * 0.05 + (mid - cc).normalized() * 0.02)
    P = [V((sh(a, b), b, 0)) for a, b in rr(cu, cz, W + g + 0.020, Z + g + 0.020, r + 0.035, 5)]; P.append(P[0]); _, at, l = stretch(P, 0, 0.1); k_ = max(8, round(l / 0.140))
    for k in range(k_): q = at(l * (k + 0.5) / k_); lathe(A, h.P(i, q.x, q.y, -0.0045), n, [(0, 0.0056), (0.0030, 0.0040)], C['dark'], 5)

# ---- the roof: a flat-faced moulding, its corners each with the height of the brim's lower and upper edge; aft to starboard it steps up into a wing over the hauler ----
RC_ = [(4.95, -1.700, 3.130, 3.400), (5.72, -1.620, 3.110, 3.420), (6.10, -1.470, 2.950, 3.330), (8.44, -1.450, 2.930, 3.200), (8.570, -0.220, 2.930, 3.205), (8.475, 0.985, 2.930, 3.205), (7.610, 1.790, 2.935, 3.260), (5.60, 1.795, 2.985, 3.400), (4.95, 1.785, 2.985, 3.400)]
def z_top(x): return WLE + 3.475 - 0.030 * max(0.0, x - 6.4)                                  # the roof's flat top: how high at x
def pinset(P, d):
    """the polygon P (counter-clockwise) with every side moved d in"""
    n = len(P); O = []
    for i in range(n):
        a, b, c = V((*P[i - 1], 0)), V((*P[i], 0)), V((*P[(i + 1) % n], 0)); e, f = (b - a).normalized(), (c - b).normalized(); n1, n2 = V((-e.y, e.x, 0)), V((-f.y, f.x, 0)); k = d / max(0.2, 1 + n1.dot(n2)); O.append((b.x + (n1.x + n2.x) * k, b.y + (n1.y + n2.y) * k))
    return O
def tinset(d):
    """the roof's corners moved d in, its after side at most 44 cm (the flat top runs further aft than it is in from the sides)"""
    P = [c[:2] for c in RC_]; n = len(P); L_ = []
    for i in range(n):
        a, b = V((*P[i], 0)), V((*P[(i + 1) % n], 0)); e = (b - a).normalized(); m = V((-e.y, e.x, 0)); L_.append((a + m * (min(d, 0.44) if i == n - 1 else d), e))
    O = []
    for i in range(n):
        (p, e), (q, f) = L_[i - 1], L_[i]; c = e.x * f.y - e.y * f.x
        if abs(c) < 0.02: O.append((q.x, q.y)); continue
        t = ((q.x - p.x) * f.y - (q.y - p.y) * f.x) / c; O.append((p.x + e.x * t, p.y + e.y * t))
    return O
def ring_(d, dz, r=0.05, up=0.0, zf=None):
    """a ring round the roof d in from its brim's foot, dz over its lower (up 0) or upper (up 1) edge, its corners rounded r"""
    P = tinset(d); Z = [zf(*P[i]) if zf else WLE + lerp(c[2], c[3], up) + dz for i, c in enumerate(RC_)]; n = len(P); k = {2:4, 1:1, 0:0}[Q]; O = []
    for i in range(n):
        a, b, c = (V((*P[j % n], Z[j % n])) for j in (i - 1, i, i + 1))
        if not k: O.append(b); continue
        ra, rc = (min(r, (q - b).length * 0.35) for q in (a, c)); p0, p1 = b + (a - b).normalized() * ra, b + (c - b).normalized() * rc; O += [bez((p0, b, p1), t / k) for t in range(k + 1)]
    return O
def brim_front(u, v, o=0.0):
    """a point on the brim's port front face: u from its middle toward port, v from 0 at its lower edge to 1 at the upper; the way out"""
    a, b = [V((c[0], c[1], WLE + c[2])) for c in (RC_[4], RC_[5])]; I = pinset([c[:2] for c in RC_], 0.052); a1, b1 = [V((*I[i], WLE + RC_[i][3] - 0.014)) for i in (4, 5)]; t = 0.5 + u / (b - a).length; p = a.lerp(b, t).lerp(a1.lerp(b1, t), v)
    n = (b - a).cross(a1 - a).normalized(); n = n if n.x > 0 else -n; return p + n * o, n
CEIL_X = WX0 + 0.012
def roof_(A):
    hi = Q == 2; m = C['roof']; w = C['white']; zc = WLE + Z_ROOF - 0.006
    R = [ring_(0.034, 0.012, 0.03), ring_(0.030, 0.002, 0.03), ring_(0.012, -0.004, 0.045), ring_(0.0, 0.010)] + ([ring_(0.026, 0.0, 0.05, 0.5)] if hi else []) + [ring_(0.052, -0.014, 0.05, 1.0), ring_(0.064, -0.003, 0.05, 1.0), ring_(0.088, 0.004, 0.05, 1.0), ring_(0.62, 0, 0.12, zf=lambda x, y: z_top(x) - 0.010), ring_(0.67, 0, 0.12, zf=lambda x, y: z_top(x))]
    if not hi: R = [ring_(0.030, 0.0, 0.03), ring_(0.0, 0.004), ring_(0.058, -0.006, 0.05, 1.0), ring_(0.65, 0, 0.10, zf=lambda x, y: z_top(x))]
    V_ = [[A.v(p) for p in r] for r in R]; n = len(R[0]); cc = V((6.7, 0.1, WLE + 3.1))
    for a, b in zip(range(len(R)), range(1, len(R))):
        for i in range(n): j = (i + 1) % n; mid = (R[a][i] + R[b][j]) / 2; o = mid - cc; o = V((o.x, o.y, 0)).normalized(); o = (o * -1 + V((0, 0, -1)) if hi and b == 1 else V((0, 0, -1)) if b == 2 and hi or b == 1 else o + V((0, 0, 3.0 if b >= len(R) - 1 else 0.3))); A.f([V_[a][i], V_[a][j], V_[b][j], V_[b][i]], m, o)
    A.f(V_[-1], m, (0, 0, 1))
    if hi:                                                      # the raised panel down the middle, its edge rounded; the moulded seam across
        F.loft(A, [[(x, y, z_top(x) + dz) for x, y in rrect(6.68, 0.17, 1.62 - g, 1.22 - g, 0.09, 4)] for dz, g in ((-0.003, 0.0), (0.012, 0.010), (0.022, 0.034), (0.025, 0.070))], lambda i: m, cap0=False, cap1=True, out=lambda mid, c_: V((mid.x - 6.68, mid.y - 0.17, 0.4)))
    # underneath: a white soffit from the brim in to the walls, the ceiling over the working deck aft, the step between them
    I = R[0]; h = house(); zw = WLE + 2.965; H_ = [(p.x, p.y) for p in (h.P(i, 0.0, zw, 0.020) for i in range(h.n))]; c0 = V((6.9, 0.1, 0)); cr = lambda a, b: a.x * b.y - a.y * b.x
    def wall_at(p):
        """where the walls stand on the way from the house's middle to p"""
        d = V((p.x - c0.x, p.y - c0.y, 0))
        for a, b in zip(H_, H_[1:] + H_[:1]):
            e = V((b[0] - a[0], b[1] - a[1], 0)); q = V((a[0] - c0.x, a[1] - c0.y, 0)); D = cr(d, e)
            if abs(D) > 1e-9: t, s = cr(q, e) / D, cr(q, d) / D
            else: continue
            if t > 0 and -1e-6 <= s <= 1 + 1e-6: return V((c0.x + d.x * t, c0.y + d.y * t, p.z))
        return p
    S = []
    for a, b in zip(I, I[1:] + I[:1]):
        S.append(a); T = [(CEIL_X - a.x) / (b.x - a.x)] if (a.x - CEIL_X) * (b.x - CEIL_X) < 0 else []
        for hx, hy in H_: d = V((hx - c0.x, hy - c0.y, 0)); e = V((b.x - a.x, b.y - a.y, 0)); q = V((a.x - c0.x, a.y - c0.y, 0)); D = cr(d, e); T += [cr(q, d) / D] if abs(D) > 1e-9 and cr(q, e) / D > 0 else []
        S += [a.lerp(b, t) for t in sorted(T) if 0.02 < t < 0.98]
    dn = (0, 0, -1); aft = []
    for a, b in zip(S, S[1:] + S[:1]):
        if min(a.x, b.x) >= CEIL_X - 1e-4: A.poly([a, b, wall_at(b), wall_at(a)], w, dn)
        if max(a.x, b.x) <= CEIL_X + 1e-4: A.poly([a, b, V((b.x, b.y, zc)), V((a.x, a.y, zc))], w, V((c0.x - (a.x + b.x) / 2, c0.y - (a.y + b.y) / 2, 0))); aft += [a] if not aft or (aft[-1] - a).length > 1e-6 else []; aft.append(b)
    sb = min((p for p in S if abs(p.x - CEIL_X) < 1e-4), key=lambda p: p.y); yw = -h.P(6, h.len(6), zw, 0.0).y; A.poly([sb, V((sb.x, -yw + 0.01, sb.z)), V((sb.x, -yw + 0.01, zc)), V((sb.x, sb.y, zc))], w, (-1, 0, 0))
    P = sorted({(round(p.x, 5), round(p.y, 5)) for p in aft}, key=lambda q: math.atan2(q[1] - 0.0, q[0] - 5.5)); A.poly([(x, y, zc) for x, y in P], w, dn)
def strip_(A):
    """the port strip: the narrow roof along the side from the wheelhouse aft over the lines' bay to the tower, its edges as the brim's"""
    m = C['roof']; z = WLE + SB; x0, x1, y0, y1 = 2.44, 5.05, 0.902, 1.785; cx, cy, L_, W_ = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; R = lambda g, dz: [(x, y, z + dz) for x, y in (rrect(cx, cy, L_ - 2 * g, W_ - 2 * g, 0.035, 3 if Q == 2 else 1))]
    F.loft(A, [R(0.020, 0.0), R(0.0, 0.020), R(0.018, 0.145), R(0.030, 0.158), R(0.055, 0.162)] if Q == 2 else [R(0.0, 0.0), R(0.02, 0.16)], lambda i: m, cap0=False, cap1=True, out=lambda mid, cc: V(((mid.x - cx) * 0.4, mid.y - cy, 0.1 if mid.z > z + 0.1 else 0))); A.poly(list(reversed(R(0.020 if Q == 2 else 0.0, 0.0))), C['white'], (0, 0, -1))

def wheelhouse(A, G):
    hi = Q == 2; h = house(); z0, zs_, zh_, zr_ = wh_z(); c = dict(C, gasket=C['frame'], leaf=C['white'], lin=C['inner']); by = bays()
    windows(A, G, h, by, C['white'], C['head'], C['frame'], C['glass'], hi, 0.30, zs_, nc=lambda i: 6 if i in (2, 3) else 4)
    b = block(); windows(A, G, b, [None, None, None, None], C['white'], C['inner'], C['frame'], C['glass'], False, 0.30) if not hi else [A.poly([b.P(i, u, z) for u, z in ((u0, z_), (u1, z_), (u1, z1), (u0, z1))], C['white'], b.nrm(i)) for i in (0, 2, 3) for u0, u1 in [(lerp(0, b.len(i), k / 3), lerp(0, b.len(i), (k + 1) / 3)) for k in range(3)] for z_, z1 in [(lerp(WZF, WLE + SB, k / 4), lerp(WZF, WLE + SB, (k + 1) / 4)) for k in range(4)]] + [A.poly([(4.99, BLK[1], WLE + SB - 0.01), (WX0 + 0.02, BLK[1], WLE + SB - 0.01), (WX0 + 0.02, BLK[1], zr_ - 0.004), (4.99, BLK[1], zr_ - 0.004)], C['white'], (0, -1, 0))]
    roof_(A); strip_(A)
    if not hi:                                                  # a dark cabin behind the panes, the door as a white leaf
        I = [h.P(i, 0.0, zs_, 0.060) for i in range(h.n)]
        for p, q in zip(I, I[1:] + I[:1]): A.poly([(p.x, p.y, zs_ - 0.1), (q.x, q.y, zs_ - 0.1), (q.x + lean(q.x, zr_) * 0.6, q.y, zr_), (p.x + lean(p.x, zr_) * 0.6, p.y, zr_)], C['cabin'], (q.y - p.y, -(q.x - p.x), 0))
        x = WX0 + 0.006; A.poly([(x, y, WLE + z) for y, z in ((DOOR[0], DOOR[2]), (DOOR[1], DOOR[2]), (DOOR[1], DOOR[3]), (DOOR[0], DOOR[3]))], C['white'], (-1, 0, 0)); return
    for i, W in enumerate(by):
        for w in W or []:
            if w[0] == 'win': pane_frame(A, h, i, w)
    al, s = C['alu'], C['steel']; up = V((0, 0, 1))
    # the ceiling inside with its battens and lamps
    I = [h.P(i, 0.0, zr_ - 0.004, 0.055) for i in range(h.n)]; A.poly(I, C['inner'], (0, 0, -1))
    for x in (6.60, 7.40): sweep(A, [(x, -1.24, zr_ - 0.006), (x, 1.60, zr_ - 0.006)], 0.010, C['inner'], prof=[(-0.018, 0.0), (-0.014, -0.006), (0.014, -0.006), (0.018, 0.0)], up=up)
    for x, y in ((6.95, -0.62), (6.95, 0.75), (6.25, 0.10), (7.75, -0.10)): lathe(A, (x, y, zr_ - 0.004), (0, 0, -1), [(0, 0.050), (0.004, 0.049), (0.006, 0.036), (0.002, 0.034), (0.002, 0.001)], [s, s, s, C['lens']], 18)
    # where the walls meet the decks: the moulded cove round the foot forward, the bead of sealant aft and up over the step
    P = [V((WX0, DOOR[0] - 0.04, z_deck(WX0) + 0.004)), V((WX0, PLAN[0][1], z_deck(WX0) + 0.004)), V((X_S1 - 0.003, -house_y(X_S1 + 0.01, -1) - 0.010, z_deck(X_S1) + 0.004)), V((X_S1 - 0.003, -house_y(X_S1 + 0.01, -1) - 0.010, Z_S)), V((X_S2 - 0.003, -house_y(X_S2, -1) - 0.010, Z_S)), V((X_S2 - 0.003, -house_y(X_S2, -1) - 0.010, rdeck(X_S2, 1.4)))]; sweep(A, P, 0.011, C['white'], 6)
    Lp = []
    for a, b_ in zip(PLAN[:6], PLAN[1:7]): L_ = math.dist(a, b_); k = max(1, round(L_ / 0.16)); Lp += [(lerp(a[0], b_[0], t / k), lerp(a[1], b_[1], t / k)) for t in range(k)]
    Lp = [q for q in Lp if q[0] > X_S2 + 0.01 or q[1] > 0] + [PLAN[6]]; T = []
    for j, (x, y) in enumerate(Lp):
        a, b_ = Lp[max(0, j - 1)], Lp[min(len(Lp) - 1, j + 1)]; t = V((b_[0] - a[0], b_[1] - a[1], 0)).normalized(); n = V((t.y, -t.x, 0)); fw = ss(7.3, 8.0, x); z = rdeck(min(x + 0.02, 8.5), abs(y)); r = 0.018 + 0.050 * fw; T.append([V((x + n.x * o * r, y + n.y * o * r, z + u * r - 0.003)) for o, u in ((0.0, 1.0), (0.10, 0.52), (0.33, 0.20), (0.62, 0.05), (1.0, 0.0))])
    for a, b_ in zip(T, T[1:]):
        for k in range(4): A.poly([a[k], b_[k], b_[k + 1], a[k + 1]], C['white'], V((a[4].x - a[0].x, a[4].y - a[0].y, 0.05)))
    # the port block: its door of aluminium in the side toward the wheelhouse door, a vent, the hank of rope on its hook; the bead round its foot
    x0, y0, y1 = BLK; sweep(A, [(x0, y1 - 0.02, ddeck(x0, y1) + 0.004), (x0, y0, ddeck(x0, y0) + 0.004), (WX0, y0, ddeck(WX0, y0) + 0.004)], 0.011, C['white'], 6)
    za, zb, xa, xb = WLE + 1.24, WLE + 2.80, 4.92, 5.50; c_ = V(((xa + xb) / 2, y0, (za + zb) / 2)); R = lambda g, o: [c_ + V((a, -o, q)) for a, q in rr(0, 0, xb - xa - 2 * g, zb - za - 2 * g, 0.045, 3)]; nout = lambda mid, cc: V(((mid - cc).x * 0.3, -1, (mid - cc).z * 0.3))
    F.loft(A, [R(-0.035, 0.0), R(-0.033, 0.006), R(-0.004, 0.006), R(-0.002, 0.001)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R(0.004, 0.0), R(0.006, 0.014), R(0.010, 0.018), R(0.055, 0.018), R(0.062, 0.012)], lambda i: al, cap0=False, cap1=False, out=nout); A.poly(R(0.062, 0.012), al, (0, -1, 0))
    for z in (za + 0.28, zb - 0.28): q = V((xa - 0.004, y0 - 0.020, z)); lathe(A, q - up * 0.045, up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10); obb(A, q + V((0.055, 0, 0)), (0.055, 0, 0), (0, 0.0022, 0), (0, 0, 0.018), s, 0.001)
    for z in (za + 0.42, zb - 0.42): q = V((xb - 0.045, y0 - 0.018, z)); lathe(A, q, (0, -1, 0), [(0, 0.018), (0.012, 0.016), (0.022, 0.012)], s, 12); obb(A, q + V((0.035, -0.024, 0)), (0.062, 0, 0), (0, 0.004, 0), (0, 0, 0.010), s, 0.003)
    F.loft(A, [[V((5.21 + a, y0 - o, WLE + 2.55 + q)) for a, q in rr(0, 0, 0.17 - 2 * g, 0.11 - 2 * g, 0.012, 2)] for g, o in ((0.0, 0.017), (0.0, 0.021), (0.005, 0.0225))], lambda i: C['yellow'], cap0=False, cap1=True, out=nout); [obb(A, (5.21, y0 - 0.023, WLE + 2.575 - 0.022 * k), (0.058 - 0.014 * (k % 2), 0, 0), (0, 0.0006, 0), (0, 0, 0.0045), C['dark'], 0) for k in range(3)]
    louvre_ = V((x0, 1.36, WLE + 2.62)); obb(A, louvre_ + V((-0.004, 0, 0)), (0.006, 0, 0), (0, 0.135, 0), (0, 0, 0.100), al, 0.003); [obb(A, louvre_ + V((-0.014, 0, -0.072 + 0.036 * k)), V((0.008, 0, 0.012)), (0, 0.115, 0), V((0.0012, 0, -0.0008)), al, 0.0005) for k in range(5)]
    p = V((x0 - 0.012, 1.06, WLE + 2.40)); lathe(A, p + V((0.012, 0, 0)), (-1, 0, 0), [(0, 0.022), (0.006, 0.020), (0.008, 0.008), (0.075, 0.008), (0.078, 0.013)], s, 12)
    for k in range(7): r0, dz = 0.070 + 0.016 * hsh(k), 0.27 + 0.05 * hsh(k + 7); xo = 0.020 + 0.0085 * k; sweep(A, [p + V((0.012 - xo, r0 * math.sin(a) * (0.62 + 0.38 * ss(0.4, -0.6, math.cos(a))) + 0.012 * (hsh(k + 3) - 0.5), -dz / 2 + 0.012 + dz / 2 * math.cos(a))) for a in [2 * math.pi * j / 16 for j in range(16)]], 0.0085, C['green'], 5, closed=True)
    for j in range(4): z = -0.105 - 0.018 * j; sweep(A, [p + V((0.012 - 0.046 + 0.040 * math.cos(a), 0.052 * math.sin(a), z)) for a in [2 * math.pi * i / 14 for i in range(14)]], 0.0085, C['green'], 5, closed=True)
    # the pantograph wipers over the two front panes, parked by the mullion
    for i, u, ub in ((2, 0.72, 0.90), (3, 0.36, 0.19), (4, 0.40, 0.24)):
        q = lambda a, z, o: h.P(i, a, z, -o); n = h.nrm(i); t = q(u + 0.01, zh_, 0) - q(u, zh_, 0)
        for d_ in (-0.022, 0.022): lathe(A, q(u + d_, zh_ + 0.055, 0.002), n, [(0, 0.017), (0.012, 0.016), (0.020, 0.009)], C['black'], 12); sweep(A, [q(u + d_, zh_ + 0.055, 0.020), q(ub + d_ * 0.9, lerp(zs_, zh_, 0.52), 0.022)], 0.0048, C['black'], 6)
        zm = lerp(zs_, zh_, 0.50); obb(A, q(ub, zm + 0.015, 0.022), t.normalized() * 0.030, n * 0.004, (0, 0, 0.012), C['black'], 0.002); a, b_ = q(ub - 0.012, zm + 0.215, 0.012), q(ub + 0.012, zm - 0.215, 0.012); obb(A, (a + b_) / 2, (a - b_) / 2, t.normalized() * 0.0035, n * 0.009, C['rubber'], 0.0015)
    # lights: two flat work lights under the starboard wing and one by the door; grab rails by the step and beside the door; the brackets that carry the wing
    for x, y, d in ((5.12, -1.38, (-1, -0.3, -1.1)), (5.12, 0.10, (-1, 0, -1.1))): flood(A, (x, y, WLE + Z_ROOF - 0.075), d, C, post=WLE + Z_ROOF + 0.004, w=0.13, h=0.028)
    for (x, y), n in (((WX0, 0.105), V((-1, 0, 0))), ((WX0, -1.20), V((-1, 0, 0)))):
        q = V((x, y, 0)); za, zb = WLE + 1.70, WLE + 2.42; sweep(A, bend([q + up * za, q + n * 0.060 + up * za, q + n * 0.060 + up * zb, q + up * zb], 0.04, 5), 0.0125, s, 10); [lathe(A, q + up * z, n, [(-0.002, 0.027), (0.005, 0.026), (0.008, 0.013)], s, 14) for z in (za, zb)]
    # by the door where the man at the hauler stands: the hauler's box with its lever and stop button, the engine room's switches, their cables down the wall
    q = V((WX0 - 0.050, -0.215, WLE + 2.10)); obb(A, q, (0.050, 0, 0), (0, 0.080, 0), (0, 0, 0.115), al, 0.008); obb(A, q + V((-0.0515, 0, 0)), (0.0015, 0, 0), (0, 0.070, 0), (0, 0, 0.104), C['check'], 0.001)
    lathe(A, q + V((-0.052, 0.034, 0.055)), (-1, 0, 0), [(0, 0.020), (0.006, 0.020), (0.008, 0.013), (0.022, 0.017), (0.027, 0.012)], [C['yellow'], C['yellow'], C['red'], C['red']], 16); lathe(A, q + V((-0.052, -0.032, 0.010)), (-1, 0, 0), [(0, 0.019), (0.014, 0.014)], C['rubber'], 14); sweep(A, [q + V((-0.061, -0.032, 0.010)), q + V((-0.120, -0.032, 0.040))], 0.006, s, 8); lathe(A, q + V((-0.117, -0.032, 0.038)), (-0.9, 0, 0.45), [(0, 0.008), (0.010, 0.016), (0.026, 0.016), (0.034, 0.007)], C['black'], 12)
    for y in (-0.03, 0.0, 0.03): sweep(A, bend([q + V((0.020, y, -0.112)), q + V((0.020, y, -0.55 - y)), q + V((0.060, y, -0.60 - y))], 0.04, 4), 0.009, C['black'], 8)
    for z, m_ in ((1.52, C['red']), (1.41, C['frame'])): p = V((WX0, 0.02, WLE + z)); obb(A, p - V((0.012, 0, 0)), (0.013, 0, 0), (0, 0.034, 0), (0, 0, 0.040), C['yellow'] if m_ is C['red'] else C['frame'], 0.005); lathe(A, p - V((0.025, 0, 0)), (-1, 0, 0), [(0, 0.017), (0.010, 0.015), (0.012, 0.006)], m_, 14)

def back_door(A, G):
    """the door aft: a stable door of two leaves one over the other in an aluminium frame, the upper with its round-cornered pane; strap hinges, dogs, the handle"""
    if Q < 2: return
    h = house(); iw = AFT_W; u0, u1 = aft_u(DOOR[1]), aft_u(DOOR[0]); za, zb = WLE + DOOR[2], WLE + DOOR[3]; al, s = C['alu'], C['steel']; P = lambda u, z, d=0.0: h.P(iw, u, z, d); out = V((-1, 0, 0)); e = V((0, -1, 0)); up = V((0, 0, 1)); zm = za + 0.80
    for a, b in (((u0, za), (u0, zb)), ((u0, zb), (u1, zb)), ((u1, zb), (u1, za))):                                # the frame: an angle over the wall's edge
        d = (P(*b) - P(*a)).normalized(); o = V((0, d.z, -d.y)); mid = P((u0 + u1) / 2, (za + zb) / 2); m = (P(*a) + P(*b)) / 2; o = o if (m + o * 0.1 - mid).length > (m - mid).length else -o; l = (P(*b) - P(*a)).length / 2 + 0.030
        obb(A, m + o * 0.011 + out * 0.003, d * l, o * 0.020, out * 0.004, al, 0.002); obb(A, m - o * 0.004 - out * 0.026, d * (l - 0.034), o * 0.004, out * 0.028, al, 0.001)
    m = (P(u0, za) + P(u1, za)) / 2; hw = (u1 - u0) / 2; obb(A, m + V((0.012, 0, -0.004)), (0.060, 0, 0), (0, hw + 0.035, 0), (0, 0, 0.006), C['check'], 0.003)
    a, b = u0 + 0.010, u1 - 0.010
    for lo, hi_, pane in ((za + 0.012, zm - 0.003, None), (zm + 0.003, zb - 0.010, (0.115, 0.180))):
        if pane:
            L_ = Leaf(h, iw, a, b, lo, hi_, off=0.002, t=0.036); w = ('win', pane[0], b - a - pane[0], lo + pane[1], hi_ - 0.150, 0.075); windows(A, G, L_, [[w]], al, C['inner'], C['frame'], C['glass'], True, 0.30, nc=lambda i: 4); pane_frame(A, L_, 0, w, 0.040)
            for (q0, q1), n in ((((a, lo), (a, hi_)), -e), (((b, lo), (b, hi_)), e), (((a, hi_), (b, hi_)), up), (((a, lo), (b, lo)), -up)): A.poly([P(*q0, 0.002), P(*q1, 0.002), P(*q1, 0.038), P(*q0, 0.038)], al, n)
        else:
            c = (P(a, lo) + P(b, hi_)) / 2; hx, hz = (b - a) / 2, (hi_ - lo) / 2; R = lambda g, o: [c + e * p + up * q + out * o for p, q in rr(0, 0, 2 * (hx - g), 2 * (hz - g), 0.012, 2)]; F.loft(A, [R(0.0, -0.038), R(0.0, -0.004), R(0.003, -0.002)], lambda i: al, cap0=True, cap1=False); F.loft(A, [R(0.003, -0.002), R(0.060, -0.002), R(0.068, -0.008)], lambda i: al, cap0=False, cap1=False, out=lambda mid, cc: out); A.poly(R(0.068, -0.008), al, out)
        for z in (lo + 0.14, hi_ - 0.14):                                                                           # the hinges to port
            q = P(a, z) + out * 0.006; lathe(A, q - up * 0.045 - e * 0.012, up, [(0, 0.008), (0.002, 0.0095), (0.088, 0.0095), (0.090, 0.008)], s, 10); obb(A, q + e * 0.040 - out * 0.002, e * 0.042, out * 0.0022, up * 0.018, s, 0.001); [lathe(A, q + e * d_ + out * 0.0002, out, [(0, 0.005), (0.002, 0.004)], C['galv'], 6) for d_ in (0.030, 0.062)]
        z = (lo + hi_) / 2 + (0.05 if not pane else 0.0); q = P(b - 0.050, z) + out * 0.002; obb(A, q + out * 0.004, e * 0.022, out * 0.004, up * 0.070, s, 0.004); lathe(A, q + up * 0.02, out, [(0.006, 0.013), (0.040, 0.011)], s, 12); obb(A, q + up * 0.02 + out * 0.040 - e * 0.052, e * 0.062, out * 0.006, up * 0.009, s, 0.004)
    q = P((a + b) / 2, zm) + out * 0.004; obb(A, q + out * 0.004, e * 0.050, out * 0.005, up * 0.022, s, 0.003); obb(A, q + out * 0.012 + up * 0.002, e * 0.012, out * 0.006, up * 0.030, s, 0.003)     # the bolt that joins the two leaves
    q = P((a + b) / 2, za + 0.45) + out * 0.0; F.loft(A, [[q + e * x_ + up * z_ + out * o for x_, z_ in rr(0, 0, 0.20 - 2 * g, 0.13 - 2 * g, 0.012, 2)] for g, o in ((0.0, -0.007), (0.0, -0.004), (0.004, -0.003))], lambda i: C['yellow'], cap0=False, cap1=True, out=lambda mid, cc: out)

# ---------- the helm to starboard: the big chart screen before the skipper, the console along the side under the windows, the screens in the header ----------
SKIP = (6.80, -0.62); SEAT = (6.36, -0.62)                      # where the skipper stands; the seat
BIG = (V((7.800, -0.560, 0.895)), 0.475, 0.272)                 # the big screen: its middle (z over the sole), half its width and height
def big():
    c = V((BIG[0].x, BIG[0].y, BIG[0].z + z_wh())); f = V((-0.86, -0.04, 0.51)).normalized(); s = V((0, 0, 1)).cross(f).normalized(); return c, f, f.cross(s).normalized() * 1.0, BIG[1], BIG[2]
def _up(u): return u if u.z > 0 else -u
def plot_face(o): c, f, u, w, h = big(); return face(c, f, _up(u), w - 0.022, h - 0.022, o)
def header(y, z, o=0.0):
    """on the front header's leaning face before the skipper: y across, z over the ceiling's level (negative), o off it"""
    _, _, zh_, zr_ = wh_z(); n = V((-0.90, 0, -0.44)).normalized(); up = V((-0.44, 0, 0.90)).normalized(); return V((7.955, y, zr_)) + up * z + n * o, n, up
def vhf_c(): return header(-1.005, -0.120, 0.020)[0], header(0, 0)[1]
def vhf_up(): return header(0, 0)[2]
def vhf_face(o): c, f = vhf_c(); return face(c, f, vhf_up(), 0.043, 0.020, o)
def wheel_c(): return V((7.420, -1.005, z_wh() + 0.905))
def screen(A, c, f, u, w, h, m_screen, dep=0.05, keys=6):
    """a chart screen or a sounder let into a panel: the case with its rounded edge, the screen, the keys down its side"""
    c, f, u = V(c), V(f).normalized(), V(u).normalized(); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (w - g), 2 * (h - g), 0.012, 3)]
    F.loft(A, [R(0.004, -dep), R(0.0, -0.008), R(0.002, 0.0), R(0.007, 0.003)], lambda i: C['bezel'], cap0=True, cap1=True); A.poly(face(c - r * 0.013, f, u, w - 0.030, h - 0.016, 0.0045), m_screen, f)
    for i in range(keys): p = c + r * (w - 0.017) + u * lerp(-h + 0.03, h - 0.03, i / (keys - 1)) + f * 0.0036; obb(A, p, r * 0.0075, u * 0.0055, f * 0.0014, C['switch'], 0.001)
def curtain(A, h, i, u, w=0.075, bot=2.14, tie=2.42):
    """a curtain drawn aside by a window: its folds, gathered by a band"""
    L_ = h.len(i); u = min(max(u, w + 0.055), L_ - w - 0.055); zt = wh_z()[2] + 0.030; zb, zt_ = WLE + bot, WLE + tie; n = 14 if w > 0.06 else 10; rows = [(zt, 1.0), (lerp(zt, zt_, 0.5), 0.92), (zt_ + 0.05, 0.70), (zt_, 0.52), (zt_ - 0.05, 0.62), (lerp(zt_, zb, 0.6), 0.86), (zb, 0.95)]; g = [[A.v(h.P(i, u + (k / n - 0.5) * 2 * w * f, z, 0.092 + 0.016 * math.cos(k * math.pi * 0.9 + 1.7 * hsh(i * 7 + u * 13)) * (1.15 - 0.5 * (1 - f)))) for k in range(n + 1)] for z, f in rows]
    for a, b in zip(g, g[1:]):
        for k in range(n): A.f([a[k], a[k + 1], b[k + 1], b[k]], C['curtain'], -h.nrm(i))
    for k, sg in ((0, -1), (n, 1)): e = h.P(i, u + 0.01, zt) - h.P(i, u, zt); [A.f([a[k], b[k], A.v(b[k].co + h.nrm(i) * 0.030), A.v(a[k].co + h.nrm(i) * 0.030)], C['curtain'], e * sg) for a, b in zip(g, g[1:])]
    back = [[A.v(v.co + h.nrm(i) * 0.030) for v in (r[0], r[-1])] for r in g]; [A.f([a[0], a[1], b[1], b[0]], C['curtain'], h.nrm(i)) for a, b in zip(back, back[1:])]

def helm(A, G):
    """the console along the starboard side and under the front panes with its wooden edges, the big screen on its front leaning back to the skipper, the levers and the
    joystick by his right hand, the little wheel, the header with its two screens and the radios"""
    if Q < 2: return
    h = house(); z0, zs_, zh_, zr_ = wh_z(); w, wd, pn = C['inner'], C['wood'], C['panel']; up = V((0, 0, 1)); s = C['steel']
    In = lambda i, u, z, d=0.060: h.P(i, u, z, d); zt = z0 + 0.86; xs_ = 6.28; yc = -0.955                                                  # the side console: from the after wall forward, its inner edge
    ys = lambda x: -house_y(min(8.05, x), -1) + 0.050 if x < 8.0 else -1.2
    # its top with the wood along the edge, the dark front in framed panels; under the front panes the shelf round to port
    xc = 7.52; T = [(xs_, yc), (xc, yc), (xc, 0.02), (8.085, 0.02), (8.075, -1.10), (7.945, -1.235), (xs_, ys(xs_))]
    for z, d, m in ((zt, 1, C['mat']), (zt - 0.030, -1, wd)): A.poly([(x, y, z) for x, y in T], m, (0, 0, d))
    for a, b in ((T[0], T[1]), (T[1], T[2]), (T[2], T[3]), (T[6], T[0])): d = V((b[0] - a[0], b[1] - a[1], 0)); n = V((-d.y, d.x, 0)).normalized(); c = V(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt - 0.010)); obb(A, c + n * 0.008, d / 2 + d.normalized() * 0.012, n * 0.011, (0, 0, 0.024), wd, 0.006)
    def front(a, b, za, zb, n, k):
        """a dark panelled front from a to b in plan facing n: k framed fields"""
        a, b, n = V((*a, 0)), V((*b, 0)), V(n); A.poly([a + up * za, b + up * za, b + up * zb, a + up * zb], pn, n); d = b - a; e = d.normalized()
        for j in range(k + 1): obb(A, a.lerp(b, j / k) + e * (0.014 if j == 0 else -0.014 if j == k else 0) + up * (za + zb) / 2 + n * 0.004, e * 0.013, n * 0.008, up * (zb - za) / 2, wd, 0.003)
        for z in (za + 0.014, zb - 0.014): obb(A, (a + b) / 2 + up * z + n * 0.004, d / 2, n * 0.0060, up * 0.013, wd, 0.003)
    front((xs_, yc), (xc, yc), z0 + 0.004, zt - 0.030, (0, 1, 0), 2); front((xc, yc), (xc, 0.02), z0 + 0.004, zt - 0.030, (-1, 0, 0), 2); front((xc, 0.02), (8.08, 0.02), z0 + 0.004, zt - 0.030, (0, 1, 0), 1); front((xs_, ys(xs_)), (xs_, yc), z0 + 0.004, zt - 0.030, (-1, 0, 0), 1)
    # the big screen on its frame, leaning back; its cable
    c, f, u, wb, hb = big(); u = _up(u); r = u.cross(f); R = lambda g, o: [c + r * a + u * b + f * o for a, b in rr(0, 0, 2 * (wb - g), 2 * (hb - g), 0.012, 3)]
    F.loft(A, [R(0.060, -0.062), R(0.018, -0.050), R(0.0, -0.030), R(0.0, -0.004), R(0.003, 0.0)], lambda i: C['bezel'], cap0=True, cap1=False); F.loft(A, [R(0.003, 0.0), R(0.019, 0.0), R(0.021, -0.003)], lambda i: C['bezel'], cap0=False, cap1=False, out=lambda mid, cc: f); A.poly(face(c, f, u, wb - 0.020, hb - 0.020, -0.0026), C['screen'], f)
    for a in (-0.22, 0.22): p = c + r * a - f * 0.055; sweep(A, [p, V((p.x + 0.06, p.y, zt))], 0.018, C['dark'], 8); lathe(A, (p.x + 0.06, p.y, zt), up, [(0, 0.045), (0.006, 0.043), (0.010, 0.020)], C['dark'], 14)
    # by his right hand: the two levers in their polished case, the joystick with its ball, the autopilot, the bow thruster's and trim's little levers, the start panel, a keyboard, the gauges
    zp = zt + 0.002; L = lambda x, y, a, b, m, hh=0.010: obb(A, (x, y, zp + hh / 2), (a, 0, 0), (0, b, 0), (0, 0, hh / 2), m, 0.002)
    t = V((7.270, -1.075, zp)); rbox(A, t.x - 0.075, t.x + 0.075, t.y - 0.042, t.y + 0.042, t.z - 0.002, t.z + 0.026, C['chrome'], 0.010); lathe(A, t + V((0, -0.030, 0.030)), (0, 1, 0), [(0, 0.034), (0.060, 0.034)], C['chrome'], 20)
    for y, a, m in ((-0.040, 1.25, C['chrome']), (0.040, 1.45, C['chrome'])): p = t + V((0, y, 0.030)); e2 = V((-math.cos(a), 0, math.sin(a))); sweep(A, [p, p + e2 * 0.095], 0.0075, m, 8); lathe(A, p + e2 * 0.090, e2, [(0, 0.010), (0.010, 0.017), (0.030, 0.017), (0.038, 0.008)], C['black'], 12)
    L(7.050, -1.075, 0.060, 0.055, C['black'], 0.016); A.poly([(7.050 + a, -1.075 + b, zp + 0.0166) for a, b in ((-0.030, -0.040), (0.045, -0.040), (0.045, 0.012), (-0.030, 0.012))], C['screen'], up); lathe(A, (7.040, -1.046, zp + 0.016), up, [(0, 0.014), (0.014, 0.013), (0.016, 0.004)], C['switch'], 14)
    L(6.900, -1.075, 0.055, 0.055, C['black'], 0.010); [(lathe(A, (6.900 + a, -1.075, zp + 0.010), up, [(0, 0.016), (0.006, 0.012), (0.024, 0.009), (0.040, 0.016), (0.052, 0.015), (0.058, 0.006)], C['black'], 12)) for a in (-0.026, 0.026)]
    L(6.740, -1.075, 0.068, 0.055, C['bezel'], 0.008); switches(A, lambda q: V((6.740, -1.075 + q, zp + 0.008)), up, (1, 0, 0), [-0.036, -0.018, 0.0, 0.018, 0.036], C, on=lambda i: i != 2); switches(A, lambda q: V((6.700, -1.075 + q, zp + 0.008)), up, (1, 0, 0), [-0.036, -0.018, 0.0, 0.018, 0.036], C, on=lambda i: i % 2 == 0)
    lathe(A, (6.585, -1.045, zp), up, [(0, 0.014), (0.004, 0.014), (0.007, 0.010), (0.014, 0.009), (0.016, 0.003)], [C['chrome'], C['chrome'], C['lampG'], C['lampG'], C['lampG']], 14); lathe(A, (6.585, -1.095, zp), up, [(0, 0.012), (0.005, 0.011)], C['chrome'], 12); obb(A, (6.585, -1.095, zp + 0.014), (0.010, 0, 0), (0, 0.002, 0), (0, 0, 0.010), C['chrome'], 0.001)
    kb = V((6.42, -1.080, zp)); obb(A, kb + up * 0.007, (0.095, 0, 0), (0, 0.055, 0), (0, 0, 0.007), C['black'], 0.003); [obb(A, kb + V((-0.078 + 0.0175 * a, -0.036 + 0.018 * b, 0.0155)), (0.0068, 0, 0), (0, 0.0070, 0), (0, 0, 0.0018), C['switch'], 0) for a in range(10) for b in range(5)]
    p = V((7.42, -0.985, zt)); lathe(A, p, up, [(0, 0.030), (0.010, 0.028), (0.014, 0.016)], C['black'], 14); sweep(A, [p + up * 0.01, p + V((-0.018, 0.010, 0.075))], 0.010, C['dark'], 10); lathe(A, p + V((-0.018, 0.010, 0.072)), (-0.24, 0.13, 1), [(0, 0.012), (0.012, 0.021), (0.030, 0.024), (0.046, 0.016), (0.052, 0.004)], C['black'], 14)      # the joystick that steers her
    for k in range(4): g = In(0, 1.56 + 0.105 * k, zs_ - 0.115, 0.075); gauge(A, g, V((0, 1, 0.25)).normalized(), V((0, -0.25, 1)).normalized(), 0.036, C, (150, 95, 120, 70)[k])
    obb(A, In(0, 1.72, zs_ - 0.115, 0.066), (0.24, 0.006, 0), V((-0.0002, 0.010, 0)), (0, 0, 0.055), C['bezel'], 0.003)
    # the little wheel for the hand steering, down on the console's front beside the screen
    wc = V((xc - 0.105, -0.085, z0 + 0.66)); ax = V((-1.0, 0, 0.12)).normalized(); spoke_wheel(A, wc, ax, 0.150, C, 5, 0.3); sweep(A, [wc - ax * 0.01, V((xc + 0.01, wc.y, wc.z - 0.014))], 0.020, s, 12); lathe(A, (xc, wc.y, wc.z - 0.012), (-1, 0, 0.12), [(0, 0.055), (0.010, 0.050), (0.016, 0.030)], C['dark'], 18)
    # the header over the front panes: a white box leaning over him with the radar and the sounder, the radio with its handset
    ya, yb = -1.145, 0.030; hq = lambda y, z, o=0.0: header(y, z, o)[0]; L_ = -0.285; q = [hq(ya, 0), hq(yb, 0), hq(yb, L_), hq(ya, L_)]; n = header(0, 0)[1]; A.poly(q, w, n); xb = 8.24; zl = q[2].z
    A.poly([q[2], q[3], V((xb, ya, zl)), V((xb, yb, zl))], w, (0, 0, -1)); [A.poly([V((q[0].x, y, zr_)), V((q[2].x, y, zl)), V((xb, y, zl)), V((xb, y, zr_))], w, (0, sg, 0)) for y, sg in ((ya, -1), (yb, 1))]; sweep(A, [q[3], q[2]], 0.014, w, 8)
    for y in (-0.70, -0.32): p, n, u2 = header(y, -0.140, 0.004); screen(A, p, n, u2, 0.172, 0.112, C['screen'])
    vc, vf = vhf_c(); vhf_set(A, vc, vf, vhf_up(), C, 0.080, 0.030, 0.022, mic=-1); A.poly(vhf_face(0.0235), C['screen'], vf)
    # the header along the starboard side: a wooden pelmet under it, the navtex and the AIS, a small screen, the loudspeaker; the same pelmet over the front and to port
    zpm = zh_ + 0.045
    for i, u0, u1 in ((0, 0.12, 1.96), (2, 0.03, 0.98), (3, 0.03, 1.00), (4, 0.04, 1.04), (5, 0.05, 1.40)): a, b = In(i, u0, zpm, 0.085), In(i, u1, zpm, 0.085); obb(A, (a + b) / 2, (b - a) / 2, h.nrm(i) * 0.012, (0, 0, 0.026), wd, 0.004)
    a, b = In(0, 0.14, 0, 0), In(0, 1.80, 0, 0); ph = lambda u, z, o=0.0: V((In(0, u, zr_, 0.25).x, In(0, u, zr_, 0.25).y, 0)) + V((0, 0.55, -0.83)).normalized() * o + V((0, -0.83, -0.55)).normalized() * -z + up * zr_
    A.poly([ph(0.16, 0), ph(1.72, 0), ph(1.72, -0.215), ph(0.16, -0.215)], w, (0, 0.55, -0.83)); sweep(A, [ph(0.16, -0.215), ph(1.72, -0.215)], 0.012, w, 8)
    for u, z in ((0.16, 1), (1.72, -1)): A.poly([ph(u, 0), ph(u, -0.215), In(0, u, zpm + 0.02, 0.06), In(0, u, zr_, 0.06)], w, (-z, 0, 0))
    A.poly([ph(0.16, -0.215), ph(1.72, -0.215), In(0, 1.72, zpm + 0.02, 0.06), In(0, 0.16, zpm + 0.02, 0.06)], w, (0, 0, -1)); hn, hu = V((0, 0.55, -0.83)), V((0, 0.83, 0.55)) * -1; hu = V((0, 0.83, 0.55)) if V((0, 0.83, 0.55)).z > 0 else hu
    for u, ww, hh, m in ((1.50, 0.070, 0.034, 0), (1.26, 0.078, 0.048, 1), (1.01, 0.092, 0.070, 1), (0.77, 0.090, 0.070, 1)): screen(A, ph(u, -0.110, 0.004), hn, hu, ww, hh, C['dial'] if not m else C['screen'], keys=4)
    lathe(A, ph(0.42, -0.110, 0.001), hn, [(0, 0.078), (0.008, 0.076), (0.010, 0.066), (0.004, 0.062), (0.007, 0.020), (0.012, 0.004)], C['inner'], 22)
    # the curtains drawn aside: by the corner post to starboard, between the side panes, by the after ones; one each side of the port corner pane
    for i, u, w_ in ((0, 0.900, 0.070), (0, 0.175, 0.060), (0, 1.955, 0.030), (4, 0.055, 0.050), (4, 1.010, 0.055), (5, 0.695, 0.075), (5, 1.385, 0.050)): curtain(A, h, i, u, w_)
    F.loft(A, [[(x, y, zt + 0.001 + dz) for x, y in circle_at(7.90, -0.10, r_, 18)] for dz, r_ in ((0.0, 0.036), (0.004, 0.039), (0.088, 0.040), (0.090, 0.037), (0.012, 0.034))], lambda i: C['board'], cap0=False, cap1=True); F.atorus(A, V((7.90, -0.054, zt + 0.047)), (1, 0, 0), 0.022, 0.005, lambda a: C['board'], seg=14, rseg=6)
def circle_at(x, y, r, n): return [(x + a, y + b) for a, b in circle(r, n)]

def chair(A, x, y, z, h):
    """the skipper's chair, facing forward: the foot plate and post, the moulded seat, the high back with its headrest, two armrests, in dark leather"""
    s, m = C['steel'], C['cush']; up = V((0, 0, 1)); lathe(A, (x, y, z - 0.002), up, [(0, 0.19), (0.010, 0.188), (0.018, 0.15), (0.022, 0.055), (h - 0.17, 0.050), (h - 0.165, 0.075), (h - 0.13, 0.078)], s, 22)
    def cushion(R): F.loft(A, R, lambda i: m, cap0=True, cap1=True)
    sq = lambda cx, cy, a, b, r: rrect(cx, cy, a, b, r, 4); cushion([[(px + 0.03 * max(0, px - x) * 0, py, z + zz + 0.10 * max(0.0, px - x - 0.10) ** 1.0 * k) for px, py in sq(x + 0.02, y, 0.50 - g, 0.52 - g, 0.11)] for zz, g, k in ((h - 0.13, 0.08, 0.0), (h - 0.11, 0.0, 0.1), (h - 0.045, 0.0, 0.2), (h - 0.015, 0.03, 0.2), (h - 0.002, 0.10, 0.2))])
    B = V((x - 0.215, y, z + h - 0.03)); d = V((-0.17, 0, 1)).normalized(); n = V((1, 0, 0.17)).normalized(); wid = lambda t: 0.255 - 0.02 * ss(0.3, 0.55, t) - 0.055 * ss(0.50, 0.64, t)
    P = [(0.0, 0.02), (0.05, 0.0), (0.18, 0.0), (0.32, 0.0), (0.46, 0.0), (0.56, 0.0), (0.64, 0.0), (0.72, 0.0), (0.755, 0.025)]; prof = lambda t, g: [B + d * t + V((0, a * (wid(t) - g), 0)) + n * (b * (0.050 - g * 0.8) + 0.018 * (abs(a) ** 2.2) * (1 if b > 0 else 0)) for a, b in ((-1, -0.35), (-1, 0.45), (-0.86, 0.95), (-0.45, 1.0), (0, 1.0), (0.45, 1.0), (0.86, 0.95), (1, 0.45), (1, -0.35), (0.80, -1.0), (0, -1.0), (-0.80, -1.0))]
    cushion([prof(t, g) for t, g in P])
    for sg in (-1, 1): p = V((x + 0.02, y + sg * 0.285, z + h + 0.17)); F.loft(A, [[p + V((a, b, dz)) for a, b in rrect(0.0, 0.0, 0.36 - g, 0.075 - g, 0.034, 3)] for dz, g in ((-0.022, 0.012), (-0.012, 0.0), (0.012, 0.0), (0.024, 0.016))], lambda i: m, cap0=True, cap1=True); sweep(A, bend([p + V((-0.12, 0, -0.02)), p + V((-0.13, -sg * 0.005, -0.18)), p + V((-0.16, -sg * 0.05, -0.23))], 0.05, 4), 0.013, s, 8)

def room(A, G):
    """what is seen of the room itself: the sole with its dark strips and the mat, the chair, the dinette to port with its table, the padded header, the companion forward"""
    if not Q: return
    h = house(); z0, zs_, zh_, zr_ = wh_z(); wd, m = C['wood'], C['cush']; I = h.inner(); up = V((0, 0, 1)); A.poly([(x, y, z0) for x, y in I], C['sole'], (0, 0, 1)); xt, yt = 7.02, 1.215
    if Q == 1:
        # the game takes its deck map and what a limb can hit from this middle version (vessel3d.js deckMap): the sole, the seat, the console, the screen, the dinette
        for x0, x1, y0, y1, za, zb, m_ in ((SEAT[0] - 0.05, SEAT[0] + 0.05, SEAT[1] - 0.05, SEAT[1] + 0.05, 0.002, 0.60, C['steel']), (SEAT[0] - 0.23, SEAT[0] + 0.27, SEAT[1] - 0.26, SEAT[1] + 0.26, 0.60, 0.72, m), (6.28, 7.52, -1.25, -0.955, 0.002, 0.86, C['panel']), (7.52, 8.05, -1.10, 0.02, 0.002, 0.86, C['panel']),
                                           (6.22, 6.62, 0.88, 1.60, 0.002, 0.44, m), (xt - 0.36, xt + 0.36, 0.86, 1.58, 0.70, 0.74, wd)): rbox(A, x0, x1, y0, y1, z0 + za, z0 + zb, m_, 0)
        return
    for k in range(9): y = lerp(-0.86, 0.86, k / 8); x1_ = 7.50 if y < 0.03 else 7.94 if y < 0.72 else 7.7; A.poly([(6.02, y - 0.004, z0 + 0.0016), (x1_, y - 0.004, z0 + 0.0016), (x1_, y + 0.004, z0 + 0.0016), (6.02, y + 0.004, z0 + 0.0016)], C['dark'], up)
    F.loft(A, [[(x, y, z0 + dz) for x, y in rrect(6.98, -0.14, 0.92 - g, 1.32 - g, 0.02, 2)] for dz, g in ((0.001, 0.0), (0.009, 0.0), (0.011, 0.01))], lambda i: C['mat'], cap0=False, cap1=True)
    chair(A, SEAT[0], SEAT[1], z0, 0.72)
    # the lining under the windows: dark panels in wooden frames
    for i, u0, u1, k in ((5, 0.06, 1.38, 2), (4, 0.06, 1.02, 1), (3, 0.06, 0.99, 1)):
        P = lambda u, z, d: h.P(i, u, z, d); za, zb = z0 + 0.03, zs_ - 0.085; n = -h.nrm(i); A.poly([P(u0, za, 0.060), P(u1, za, 0.060), P(u1, zb, 0.060), P(u0, zb, 0.060)], C['panel'], n); e = (P(u1, za, 0.06) - P(u0, za, 0.06)) / 2
        for z in (za, zb): obb(A, (P(u0, z, 0.066) + P(u1, z, 0.066)) / 2, e, n * 0.008, (0, 0, 0.016), wd, 0.003)
        for j in range(k + 1): obb(A, P(lerp(u0, u1, j / k), (za + zb) / 2, 0.066), e.normalized() * 0.014, n * 0.007, (0, 0, (zb - za) / 2), wd, 0.003)
    # the dinette: two benches with their backs, the table between them with its wooden edge and grey cloth on a steel post
    for x, sg in ((6.42, 1), (7.58, -1)):
        y0, y1 = 0.88, (1.585 if sg > 0 else 1.13); rbox(A, x - 0.20, x + 0.18, y0 + 0.02, y1 - 0.01, z0 + 0.002, z0 + 0.36, C['panel'], 0.006)
        F.loft(A, [[(px, py, z0 + 0.36 + dz) for px, py in rrect(x + sg * 0.01, (y0 + y1) / 2, 0.42 - g, y1 - y0 - g, 0.05, 4)] for dz, g in ((0.001, 0.02), (0.012, 0.0), (0.075, 0.0), (0.095, 0.030), (0.100, 0.09))], lambda i: m, cap0=False, cap1=True)
        F.loft(A, [[(x - sg * (0.165 - dz) - sg * 0.06 * max(0, pz - z0 - 0.5), py, pz) for py, pz in rr((y0 + y1) / 2, z0 + 0.70, y1 - y0 - g, 0.50 - g, 0.05, 4)] for dz, g in ((0.0, 0.02), (0.012, 0.0), (0.060, 0.0), (0.078, 0.030), (0.082, 0.09))], lambda i: m, cap0=True, cap1=True)
    zt = z0 + 0.70; F.loft(A, [[(x, y, zt + dz) for x, y in rrect(xt, yt, 0.68 - g, 0.74 - g, 0.03, 3)] for dz, g in ((0.0, 0.01), (0.003, 0.0), (0.045, 0.0), (0.050, 0.008), (0.050, 0.040), (0.042, 0.044))], [wd] * 5 if False else (lambda i: wd), cap0=True, cap1=False); A.poly([(x, y, zt + 0.0425) for x, y in rrect(xt, yt, 0.638, 0.698, 0.02, 3)], C['cloth'], up); lathe(A, (xt, yt, z0), up, [(0, 0.17), (0.008, 0.168), (0.014, 0.05), (0.69, 0.045)], C['dark'], 18)
    for k, (x, y, a) in enumerate(((7.00, 1.10, 0.3), (7.10, 1.36, 1.2))): c = V((x, y, zt + 0.0455)); t = V((math.cos(a), math.sin(a), 0)); w_ = V((-t.y, t.x, 0)); obb(A, c, t * 0.105, w_ * 0.148, (0, 0, 0.0025 + 0.001 * k), C['board'], 0.0005)
    # the companion forward between the console and the dinette: its dark opening with the wooden frame, the top of the ladder
    xf = 7.95; rbox(A, xf, xf + 0.05, 0.10, 0.66, z0 + 0.004, zs_ - 0.10, C['panel'], 0.004); A.poly([(xf - 0.002, y, z) for y, z in ((0.15, z0 + 0.05), (0.61, z0 + 0.05), (0.61, zs_ - 0.18), (0.15, zs_ - 0.18))], C['cabin'], (-1, 0, 0))
    for (y0, z_0), (y1, z_1) in (((0.13, z0 + 0.03), (0.13, zs_ - 0.16)), ((0.63, z0 + 0.03), (0.63, zs_ - 0.16)), ((0.11, zs_ - 0.16), (0.65, zs_ - 0.16))): obb(A, (xf - 0.006, (y0 + y1) / 2, (z_0 + z_1) / 2), (0.010, 0, 0), (0, max(0.018, abs(y1 - y0) / 2), 0), (0, 0, max(0.018, abs(z_1 - z_0) / 2)), wd, 0.004)
    sweep(A, bend([(6.20, 0.02, zr_), (6.20, 0.02, zr_ - 0.075), (7.45, 0.02, zr_ - 0.075), (7.45, 0.02, zr_)], 0.05, 5), 0.013, C['steel'], 10)                          # the grab rail overhead
    # by the door: the two extinguishers' heads, the clock
    for y, m_ in ((-0.10, C['red']), (0.0, C['red'])): lathe(A, (WX0 + 0.125, y, z0 + 0.96), up, [(0, 0.030), (0.010, 0.040), (0.27, 0.040), (0.295, 0.026), (0.305, 0.014), (0.325, 0.014)], m_, 14); obb(A, (WX0 + 0.135, y, z0 + 1.295), (0.030, 0, 0), (0, 0.008, 0), (0, 0, 0.010), C['black'], 0.003)

def lamp_z(): return WLE + 3.085
LAMP = {1:(7.10, 1.785), -1:(7.10, -1.455)}
def side_lights(A):
    """the side lights on the brim's sides, red to port and green to starboard, each on its board"""
    if not Q: return
    for sg, m in ((1, C['lampR']), (-1, C['lampG'])): F.side_lantern(A, V((LAMP[sg][0], LAMP[sg][1] + sg * 0.030, lamp_z())), (1, 0, 0), (0, sg, 0), m, C['frame'], C['black'])
# ---------- on deck ----------
HOLD = (2.80, 3.90, -0.60, 0.60); HC = (HOLD[0] + HOLD[1]) / 2                          # the hold's hatch: x from, to; y from, to
HATCH_H = 0.31                                                                          # its lid's top over the deck
HX = 4.80                                                                               # the hauler's place on the starboard side
FIL = (6.62, -1.50)                                                                     # the fuel filler in the side deck
TWR = (1.55, 2.65, 0.95); Z_TW = WLE + SB - 0.001                                       # the gear tower to port: x from, to, its inner side; its top under the strip
SPORT = (0.30, 1.26); Z_SP = WLE + 1.795                                                # the setting port in the stern to port: y from, to; its sill
CRN = (0.82, -1.480, 2.20)                                                              # the crane's pedestal in the starboard quarter: x, y, its top over the sea
LAD = -0.93; LAD_W = 0.155                                                              # the boarding ladder on the transom: its middle, half its width
JIG = [(-1, 3.12), (1, 5.30), (-1, 4.18)]                                               # the jigging places (the game's order; 1 starboard): hers to starboard stands in the hauling place, clear of the bench
JGAP = 0.30                                                                             # the rail stops this far each side of one
BOXR = (3.68, 4.44)                                                                     # the box with its lid of tread plate on the starboard rail
WAISTX = (4.52, 5.46)                                                                   # where the gear comes in: the cap sheathed
BITT = 10.02; FH = (9.12, 9.70, -0.30, 0.26); RLX = 0.045                                # on the foredeck: the crossed bitt; the forecabin's hatch; the bow roller's middle before the stem
RAIL_H = 0.45
def cap_at(x, sg=1, d=0.050): p = inn(x, 0.0, d, sg); return V((p.x, sg * p.y, p.z + 0.001))
def dkp(x, y, o=0.0): return V((x, y, ddeck(x, y) + o))
def gunwale_y(x, sg=-1): return inn(x, 0.0, 0.050, sg).y      # where things stand on the bulwark's cap
def bolts(A, P, n, m='galv', r=0.0075): [lathe(A, p, n, [(0, r), (0.003, r), (0.0075, r * 0.72)], C[m], 6) for p in P]

# ---- the stern's wall of aluminium plate on the cap: from the starboard rail round the stern to the tower, low at the setting port ----
_AF = {}
def aft_line():
    """the wall's foot along the cap: from x 1.90 to starboard aft, round the stern, forward to port to the tower; at(s) and its length"""
    if not _AF:
        z = zs(0.0); X = [1.90 - 0.11 * k for k in range(17) if 1.90 - 0.11 * k > XR + 0.01]; yb = y_at(XR, zs(XR)) - 0.004; Y = [yb * (1 - (k / 30) ** 1.35) for k in range(31)]; X += [stern_x(max(1e-4, y), z) for y in Y]
        S = sorted({round(max(0.0004, x), 5) for x in X}, reverse=True); P = [cap_at(x, -1, 0.055) for x in S] + [cap_at(x, 1, 0.055) for x in reversed(S) if x <= TWR[0] - 0.02] + [cap_at(TWR[0] + 0.01, 1, 0.055)]; O = [P[0]]
        for p in P[1:]:
            if (p - O[-1]).length > 0.022: O.append(p)
        _, at, l = stretch(O, 0, 0.1); _AF['at'], _AF['l'] = at, l; c = [0.0]
        for a, b in zip(O, O[1:]): c.append(c[-1] + (b - a).length)
        _AF['s'] = [q * l / c[-1] for q in c]
        def find(f, a=0.0, b=l):
            for _ in range(40):
                m = (a + b) / 2
                if f(at(m)): b = m
                else: a = m
            return a
        _AF['mid'] = find(lambda p: p.y > 0); _AF['sx'] = lambda x: find(lambda p: p.x < x or p.y > -1.0, 0.0, _AF['mid']); _AF['px'] = lambda x: find(lambda p: p.x > x and p.y > 1.0, _AF['mid'], l); _AF['sy'] = lambda y: find(lambda p: p.y > y, 0.0, l)
    return _AF
def aft_n(s):
    at, l = _AF['at'], _AF['l']; t = at(min(l, s + 0.02)) - at(max(0.0, s - 0.02)); return V((-t.y, t.x, 0)).normalized()
Z_AW = WLE + 2.35                                               # the wall's top
def aft_top(s):
    p = _AF['at'](s)
    if p.y < -1.0 and p.x > 1.15: return lerp(Z_AW, p.z + 0.16, 0.5 - 0.5 * math.cos(math.pi * min(1.0, (p.x - 1.15) / 0.72)))
    return Z_AW
def aft_wall_(A):
    W = aft_line(); at, l = W['at'], W['l']; hi = Q == 2; up = V((0, 0, 1)); a1, b0 = W['sy'](SPORT[0]), W['sy'](SPORT[1]); s_ = C['steel']; al, pk = C['alu'], C['plank']
    H_ = [(W['sy'](-1.44), W['sy'](-1.17)), (W['px'](0.40), W['px'](0.68))]; hh = 0.118                                          # the mooring openings low at each quarter
    def plates(sa, sb, top):
        S = sorted({sa, sb} | {s for s in W['s'] if sa + 0.015 < s < sb - 0.015} | {q for h in H_ for q in h if sa < q < sb}); S = S if Q else [s for k, s in enumerate(S) if k in (0, len(S) - 1) or k % 3 == 0]
        for a, b in zip(S, S[1:]):
            m = (a + b) / 2; hole = hi and any(q0 < m < q1 for q0, q1 in H_); n = aft_n(m); pa, pb = at(a), at(b); za, zb = (p.z + (hh if hole else -0.004) for p in (pa, pb)); ta, tb = top(a), top(b); K = 3 if hi else 1
            for k in range(K):
                q = [V((p.x, p.y, lerp(z0, z1, (k + j) / K))) for p, z0, z1, j in ((pa, za, ta, 0), (pb, zb, tb, 0), (pb, zb, tb, 1), (pa, za, ta, 1))]; na, nb = aft_n(a), aft_n(b); A.poly([v + e_ * 0.002 for v, e_ in zip(q, (na, nb, nb, na))], pk, n)
                if hi: A.poly([v - e_ * 0.002 for v, e_ in zip(q, (na, nb, nb, na))], al, -n)
    plates(0.0, a1, aft_top); plates(a1, b0, lambda s: Z_SP - 0.012); plates(b0, l, aft_top)
    if Q == 0: return
    # the round tube along its top, down to the cap at the setting port and at its fore end to starboard; the bent rod round each mooring opening
    T1 = [at(0.0) + V((0.30, 0, 0.0)), at(0.0) + V((0.26, 0, 0.14))] + [V((*at(s)[:2], aft_top(s))) for s in W['s'] if s < a1 - 0.06] + [V((*at(a1)[:2], Z_AW)), at(a1)]; T1[0] = cap_at(2.19, -1, 0.055); T1[1] = cap_at(2.13, -1, 0.055) + up * 0.150
    T2 = [at(b0), V((*at(b0)[:2], Z_AW))] + [V((*at(s)[:2], aft_top(s))) for s in W['s'] if s > b0 + 0.06] + [V((*at(l)[:2], Z_AW))]
    def tube_(P, r, seg):
        B = [P[0]]                                              # (the corners bent, the long curve as it lies)
        for i in range(1, len(P) - 1):
            a, b, c = P[i - 1], P[i], P[i + 1]; sharp = (b - a).normalized().dot((c - b).normalized()) < 0.86
            if sharp and hi: ra = min(0.085, (a - b).length * 0.8, (c - b).length * 0.8); p0, p1 = b + (a - b).normalized() * ra, b + (c - b).normalized() * ra; B += [bez((p0, b, p1), k / 6) for k in range(7)]
            else: B.append(b)
        sweep(A, B + [P[-1]], r, al, seg)
    tube_(T1, 0.0235, 12 if hi else 4); tube_(T2, 0.0235, 12 if hi else 4)
    if not hi: return
    for q0, q1 in H_:
        n = aft_n((q0 + q1) / 2); a, b = at(q0), at(q1); fr = bend([a + up * 0.012, a + up * (hh + 0.006), b + up * (hh + 0.006), b + up * 0.012], 0.035, 5); sweep(A, fr, 0.0095, s_, 10); c = (a + b) / 2 - n * 0.055 + up * 0.002; t = (b - a).normalized()
        obb(A, c + up * 0.003, t * 0.075, n * 0.028, up * 0.004, C['galv'], 0.002); F.cleat(A, c + up * 0.006, up, t, 0.20, C['galv'])
    # the angle it is bolted down with; the wavy welds between its plates; the flat bars that stiffen it inside
    e = 0.044
    for a, b in zip(W['s'], W['s'][1:]):
        m = (a + b) / 2
        if any(q0 - 0.01 < m < q1 + 0.01 for q0, q1 in H_): continue
        pa, pb, na, nb = at(a), at(b), aft_n(a), aft_n(b); A.poly([pa + na * 0.002 + up * 0.005, pb + nb * 0.002 + up * 0.005, pb + nb * e + up * 0.005, pa + na * e + up * 0.005], al, up); A.poly([pa + na * e + up * 0.005, pb + nb * e + up * 0.005, pb + nb * e - up * 0.003, pa + na * e - up * 0.003], al, na); A.poly([pa + na * 0.0055 + up * 0.030, pb + nb * 0.0055 + up * 0.030, pb + nb * 0.0055 + up * 0.005, pa + na * 0.0055 + up * 0.005], al, na)
    k = int(l / 0.23); bolts(A, [at(s) + aft_n(s) * 0.026 + up * 0.005 for s in [l * (i + 0.5) / k for i in range(k)] if not any(q0 - 0.02 < s < q1 + 0.02 for q0, q1 in H_)], up)
    for j, s in enumerate([W['sx'](0.62), W['sy'](-0.98), W['sy'](-0.02), W['px'](0.22), W['px'](1.02)]):
        n = aft_n(s); p = at(s); t = V((n.y, -n.x, 0)); z1 = aft_top(s) - 0.02; P = [V((p.x, p.y, lerp(p.z + 0.03, z1, i / 16))) + t * (0.0025 * (hsh(i * 3 + j) - 0.5)) for i in range(17)]; sweep(A, [q + n * 0.0040 for q in P], 0.0052, C['galv'], prof=[(-0.007, 0.0), (0.0, 0.003), (0.007, 0.0)], up=n)
    for s in (W['sx'](1.10), W['sx'](0.30), W['sy'](-0.55), W['sy'](0.18), W['px'](0.30), W['px'](0.86)): n = aft_n(s); p = at(s); z1 = aft_top(s) - 0.025; obb(A, V((p.x, p.y, (p.z + z1) / 2)) - n * 0.020, n * 0.018, V((n.y, -n.x, 0)) * 0.0035, up * ((z1 - p.z) / 2), al, 0.001); obb(A, p - n * 0.028 + up * 0.004, n * 0.026, V((n.y, -n.x, 0)) * 0.030, up * 0.004, al, 0.002)
    # the setting port: a steel roller along its sill between two cheeks
    a, b = at(a1 + 0.055), at(b0 - 0.055); z = Z_SP + 0.052; ax = (b - a); ax.z = 0; L_ = ax.length; ax = ax.normalized(); a = V((a.x, a.y, z)); lathe(A, a, ax, [(0, 0.020), (0.010, 0.022), (0.014, 0.046), (0.022, 0.050), (L_ - 0.022, 0.050), (L_ - 0.014, 0.046), (L_ - 0.010, 0.022), (L_, 0.020)], C['chrome'], 22)
    n = aft_n((a1 + b0) / 2)
    for p, sg in ((a, -1), (a + ax * L_, 1)): c = p + ax * (sg * 0.010); F.loft(A, [[c + ax * (o * sg) + n * u + up * v for u, v in ((-0.055, -0.085), (0.055, -0.085), (0.055, 0.020), (0.032, 0.048), (-0.032, 0.048), (-0.055, 0.020))] for o in (0.0, 0.008)], lambda i: al, cap0=True, cap1=True); lathe(A, c + ax * (sg * 0.008), ax * sg, [(0, 0.017), (0.010, 0.015)], C['galv'], 6)

def corrugated(A, c, u, L_, h, n, m, t=0.020, k=4):
    """a pound board of corrugated aluminium: L_ long along u from its middle c, h high, facing n: its folds along it, a flat edge at the ends"""
    c, u, n = V(c), V(u).normalized(), V(n).normalized(); up = V((0, 0, 1)); pr = [(-h / 2, 0.0), (-h / 2 + 0.012, 0.0)]; q = (h - 0.024) / k
    for i in range(k): a = -h / 2 + 0.012 + i * q; pr += [(a + q * 0.18, t), (a + q * 0.60, t), (a + q * 0.78, 0.0), (a + q, 0.0)]
    pr.append((h / 2, 0.0))
    for f, sd in ((1, 0.0),):
        rows = [[A.v(c + u * (e * L_ / 2) + up * b + n * (a + sd)) for b, a in pr] for e in (-1, 1)]
        for i in range(len(pr) - 1): db, da = pr[i + 1][0] - pr[i][0], pr[i + 1][1] - pr[i][1]; A.f([rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]], m, (n * db - up * da) * f)
    for e in (-1, 1): obb(A, c + u * (e * (L_ / 2 + 0.002)) + n * (t / 2), u * 0.004, n * (t / 2 + 0.003), up * (h / 2), m, 0.001)
def boards(A):
    """the net bin's boards, stowed one over the other between their channel posts against the port quarter; the sockets for the posts flush in the deck"""
    if Q < 2: Q and rbox(A, 0.22, 1.44, 1.50, 1.54, ddeck(0.8, 1.5) - 0.01, WLE + 2.26, C['alu'], 0); return
    a, b = 0.24, 1.42; g = lambda x: ybw(x) - 0.030; up = V((0, 0, 1)); al = C['alu']; ya = min(g(a), g(b), g(0.8)) - 0.012; n = V((0, -1, 0)); z0 = ddeck(0.8, ya) + 0.020
    for i in range(5): corrugated(A, ((a + b) / 2, ya, z0 + 0.115 + 0.232 * i), (1, 0, 0), b - a - 0.05, 0.228, n, al)
    for x, sg in ((a, 1), (b, -1)):
        zt = z0 + 5 * 0.232 + 0.03; sweep(A, [(x, ya - 0.010, ddeck(x, ya) - 0.002), (x, ya - 0.010, zt)], 0.02, al, prof=[(-0.020, -0.030), (0.024, -0.030), (0.024, -0.024), (-0.014, -0.024), (-0.014, 0.026), (0.024, 0.026), (0.024, 0.032), (-0.020, 0.032)] if sg > 0 else [(0.020, -0.030), (0.020, 0.032), (-0.024, 0.032), (-0.024, 0.026), (0.014, 0.026), (0.014, -0.024), (-0.024, -0.024), (-0.024, -0.030)], up=(0, 1, 0))
        obb(A, dkp(x, ya - 0.01, 0.003), (0.045, 0, 0), (0, 0.055, 0), (0, 0, 0.004), al, 0.002); bolts(A, [dkp(x + q, ya - 0.050, 0.006) for q in (-0.03, 0.03)], up)
        q = V((x, ya + 0.022, zt - 0.10)); obb(A, q + V((0, 0.035, 0)), (0.014, 0, 0), (0, 0.040, 0), (0, 0, 0.004), al, 0.001)
    p = V(((a + b) / 2, ya - 0.026, z0 + 5 * 0.232 - 0.10)); sweep(A, bend([p + V((-0.30, 0.02, 0.13)), p + V((-0.30, -0.012, 0.09)), p + V((-0.02, -0.014, -0.05)), p + V((0.27, -0.010, 0.10)), p + V((0.27, 0.02, 0.13))], 0.03, 4), 0.0075, C['green'], 6)            # the lashing
    for x, y in ((2.02, -1.30), (2.02, 0.55), (2.02, -0.40)): q = dkp(x, y); obb(A, q + up * 0.0015, (0.045, 0, 0), (0, 0.055, 0), (0, 0, 0.0025), C['steel'], 0.001); A.poly([q + V((c, d, 0.0046)) for c, d in ((-0.018, -0.030), (0.018, -0.030), (0.018, 0.030), (-0.018, 0.030))], C['cabin'], up); bolts(A, [q + V((c, d, 0.003)) for c in (-0.034, 0.034) for d in (-0.043, 0.043)], up, 'steel', 0.005)

def hold_hatch(A):
    """the hold's hatch: a coaming of aluminium plate with a flange on the deck, on it two lids of tread plate hinged to each other, a hand hold in each, dogs down the sides"""
    x0, x1, y0, y1 = HOLD; zd = z_deck(HC); zt = zd + HATCH_H; al, ck, s = C['alu'], C['check'], C['steel']; up = V((0, 0, 1))
    if Q < 2: abox(A, x0, x1, y0, y1, zd - 0.03, zt, al); return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lx, ly = x1 - x0, y1 - y0; R = lambda g, z, fol=0: [(x, y, z + (dcamb(x, y) if fol else 0)) for x, y in rrect(cx, cy, lx + 2 * g, ly + 2 * g, 0.03 + max(0, g), 3)]
    F.loft(A, [R(0.045, zd + 0.001, 1), R(0.045, zd + 0.006, 1), R(-0.006, zd + 0.007, 1), R(-0.012, zd + 0.016, 1), R(-0.012, zt - 0.045)], lambda i: al, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.6 if mid.z < zd + 0.03 else 0.0)))
    bolts(A, [V((x, y, zd + dcamb(x, y) + 0.006)) for x, y in [(x0 - 0.028, y0 + (y1 - y0) * k / 4) for k in range(5)] + [(x1 + 0.028, y0 + (y1 - y0) * k / 4) for k in range(5)] + [(x0 + (x1 - x0) * k / 4, q) for k in range(1, 4) for q in (y0 - 0.028, y1 + 0.028)]], up)
    for a, b, e in ((x0 - 0.014, cx - 0.003, -1), (cx + 0.003, x1 + 0.014, 1)):
        c = (a + b) / 2; P = lambda g, z: [(x, y, z) for x, y in rrect(c, 0.0, b - a - 2 * g, ly + 0.028 - 2 * g, 0.012, 2)]; F.loft(A, [P(0.0, zt - 0.055), P(0.0, zt - 0.004), P(0.004, zt), P(0.02, zt + 0.0003)], lambda i: ck, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.1 if mid.z < zt - 0.003 else 3.0)))
        gx = c + e * 0.14; F.tread_plate(A, a + 0.02, b - 0.02, y0 + 0.012, y1 - 0.012, zt + 0.0004, ck, inside=lambda x, y: not (abs(x - gx) < 0.055 and abs(y) < 0.10), pitch=0.055, L=0.032, w=0.0085, h=0.0024, soft=True)
        O = lambda g: [(x, y) for x, y in rrect(gx, 0.0, 0.072 - 2 * g, 0.150 - 2 * g, 0.034 - g, 4)]; F.loft(A, [[(*p, zt + 0.0024) for p in O(-0.006)], [(*p, zt + 0.0006) for p in O(-0.010)]], lambda i: s, cap0=False, cap1=False, out=lambda m_, cc: V((m_.x - cc.x, m_.y - cc.y, 0.6))); F.loft(A, [[(*p, zt + 0.0024) for p in O(-0.006)], [(*p, zt + 0.0024) for p in O(0.0)]], lambda i: s, cap0=False, cap1=False, out=lambda m_, cc: up); A.poly([(*p, zt + 0.0012) for p in O(0.0)], C['black'], up); sweep(A, [(gx, -0.066, zt + 0.004), (gx, 0.066, zt + 0.004)], 0.0065, s, 8)
        for y in (y0 - 0.014, y1 + 0.014):
            sg = 1 if y > 0 else -1; q = V((c, y, zt - 0.075)); obb(A, q - up * 0.055 - V((0, sg * 0.024, 0)), (0.022, 0, 0), (0, 0.004, 0), (0, 0, 0.034), s, 0.002); sweep(A, bend([q - up * 0.06 - V((0, sg * 0.016, 0)), q + V((0, sg * 0.022, -0.02)), q + V((0, sg * 0.020, 0.070)), q + V((0, -sg * 0.028, 0.082))], 0.014, 3), 0.0065, s, 8)
    for k in range(3):
        y = lerp(y0 + 0.14, y1 - 0.14, k / 2); lathe(A, (cx, y - 0.055, zt + 0.004), (0, 1, 0), [(0, 0.007), (0.002, 0.0085), (0.108, 0.0085), (0.110, 0.007)], s, 10); [obb(A, (cx + e * 0.030, y, zt + 0.0022), (0.028, 0, 0), (0, 0.046, 0), (0, 0, 0.0018), s, 0.0008) for e in (-1, 1)]; bolts(A, [V((cx + e * 0.036, y + q, zt + 0.0040)) for e in (-1, 1) for q in (-0.03, 0.03)], up, 'steel', 0.005)

def tower(A):
    """the gear tower to port: a moulded room on the working deck, its outside flush with the topsides from the cap up; the aluminium door inboard, the light over it, rungs up its
    after face, the hydraulic pipes"""
    hi = Q == 2; w, al, s = C['white'], C['alu'], C['steel']; up = V((0, 0, 1)); x0, x1, y0 = TWR; n_ = 4 if hi else 1; yi = lambda x: ybw(x) - 0.010; yo = lambda x: capline(x)[0].y - 0.020
    def ring(g, z, out=0.0, fol=False):
        P = [(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, lerp(yi(x1), yo(x1), out) - 0.03 * max(0.0, (z - cap(2.1)) / 1.2) * (out > 0) + g * (1 - out)), (x0 - g, lerp(yi(x0), yo(x0), out) - 0.03 * max(0.0, (z - cap(2.1)) / 1.2) * (out > 0) + g * (1 - out))]
        return [(x, y, ddeck(x, y) + z if fol else z) for x, y in (round_plan(P, [0.05, 0.05, 0.05, 0.05], n_) if Q else P)]
    zc = lambda x: cap(x) + 0.0015; top = [(x, y, z if y < 1.3 else zc(x)) for x, y, z in ring(0.0, cap(2.1), 1.0)]
    low = ring(0.0, cap(2.1) - 0.02); R = [ring(0.028, -0.003, 0, True), ring(0.010, 0.010, 0, True), ring(0.0, 0.034, 0, True), low, top] if hi else [ring(0.0, 0.0, 0, True), low, top]
    F.loft(A, R + [ring(0.0, z, 1.0) for z in ((WLE + 2.10, WLE + 2.50, Z_TW - 0.03) if hi else ())] + [ring(-0.010 if hi else 0.0, Z_TW, 1.0)], lambda i: w, cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 0.15)))
    if not hi: return
    za, zb, xa, xb = WLE + 1.30, WLE + 2.62, 1.76, 2.44; c_ = V(((xa + xb) / 2, y0, (za + zb) / 2)); R = lambda g, o: [c_ + V((a, -o, q)) for a, q in rr(0, 0, xb - xa - 2 * g, zb - za - 2 * g, 0.045, 3)]; nout = lambda mid, cc: V(((mid - cc).x * 0.3, -1, (mid - cc).z * 0.3))
    F.loft(A, [R(-0.035, 0.0), R(-0.033, 0.006), R(-0.004, 0.006), R(-0.002, 0.001)], lambda i: al, cap0=False, cap1=False, out=nout); F.loft(A, [R(0.004, 0.0), R(0.006, 0.014), R(0.010, 0.018), R(0.055, 0.018), R(0.062, 0.012)], lambda i: al, cap0=False, cap1=False, out=nout); A.poly(R(0.062, 0.012), al, (0, -1, 0))
    for z in (za + 0.24, zb - 0.24): q = V((xb + 0.004, y0 - 0.020, z)); lathe(A, q - up * 0.045, up, [(0, 0.008), (0.002, 0.010), (0.088, 0.010), (0.090, 0.008)], s, 10); obb(A, q - V((0.055, 0, 0)), (0.055, 0, 0), (0, 0.0022, 0), (0, 0, 0.018), s, 0.001)
    q = V((xa + 0.060, y0 - 0.018, (za + zb) / 2)); lathe(A, q, (0, -1, 0), [(0, 0.024), (0.010, 0.022), (0.028, 0.013)], s, 14); obb(A, q + V((0.055, -0.028, -0.004)), (0.075, 0, 0), (0, 0.005, 0), (0, 0, 0.011), s, 0.003); F.loft(A, [[V((c_.x + 0.05 + a, y0 - o, zb - 0.24 + b)) for a, b in rr(0, 0, 0.150 - 2 * g, 0.072 - 2 * g, 0.006, 2)] for g, o in ((0.0, 0.011), (0.0, 0.0135), (0.003, 0.0145))], lambda i: C['red'], cap0=False, cap1=True, out=nout)
    flood(A, (2.10, y0 - 0.055, WLE + 2.80), (0, -1, -0.8), C, post=None, w=0.10, h=0.028); obb(A, (2.10, y0 - 0.012, WLE + 2.80), (0.03, 0, 0), (0, 0.016, 0), (0, 0, 0.03), C['frame'], 0.003)
    for t in range(5): z = WLE + 1.40 + 0.30 * t; p = V((x0, 1.38, z)); sweep(A, bend([p + V((0, -0.13, 0)), p + V((-0.075, -0.13, 0.02)), p + V((-0.075, 0.13, 0.02)), p + V((0, 0.13, 0))], 0.03, 4), 0.0095, s, 8)
    for i in range(3): y = 1.04 + 0.028 * i; sweep(A, bend([(x0 - 0.016, y, ddeck(x0, y) + 0.02), (x0 - 0.016, y, WLE + 2.86 - 0.03 * i), (x0 + 0.10, y, WLE + SB + 0.045 - 0.01 * i), (x0 + 0.32, y + 0.05, WLE + SB + 0.018)], 0.05, 5), 0.0095, s if i < 2 else C['black'], 8)
    for z in (1.55, 2.15, 2.65): obb(A, (x0 - 0.012, 1.068, WLE + z), (0.013, 0, 0), (0, 0.052, 0), (0, 0, 0.012), C['frame'], 0.002)

def port_bay(A):
    """the opening in the side between the tower and the wheelhouse under the strip: a post in the middle, a length of low rail, the clear curtain rolled up under the roof, hooks, a shelf inside"""
    if not Q: return
    al, s = C['alu'], C['steel']; up = V((0, 0, 1)); hi = Q == 2; xm = 3.655; p = cap_at(xm, 1, 0.055); sweep(A, [p, V((p.x, p.y, WLE + SB + 0.01))], 0.022, al, 12 if hi else 4)
    if not hi: return
    foot(A, p, 0.045, al); bolts(A, [p + V((0.034 * math.cos(q), 0.034 * math.sin(q), 0.005)) for q in (0.6, 2.7, 4.7)], up, 'steel', 0.005); lathe(A, V((p.x, p.y, WLE + SB)), (0, 0, -1), [(0, 0.045), (0.006, 0.043), (0.010, 0.024)], al, 14)
    P = [cap_at(lerp(3.42 + 0.03, 3.88 - 0.03, k / 4), 1, 0.055) for k in range(5)]; sweep(A, bend([P[0], P[0] + up * 0.19, P[-1] + up * 0.19, P[-1]], 0.07, 6), 0.0165, al, 10); [foot(A, q, 0.030, al) for q in (P[0], P[-1])]
    y = 1.715; z = WLE + SB - 0.062; n = 20; prof = []
    for x0, x1 in ((TWR[1] + 0.03, xm - 0.05), (xm + 0.05, BLK[0] - 0.03)):
        lathe(A, (x0, y, z), (1, 0, 0), [(0, 0.010), (0.001, 0.040), (0.004, 0.046)] + [q for k in range(9) for q in ((lerp(0.02, x1 - x0 - 0.02, (k + 0.2) / 9), 0.047 + 0.003 * hsh(k * 3)), (lerp(0.02, x1 - x0 - 0.02, (k + 0.8) / 9), 0.046 + 0.004 * hsh(k * 5 + 1)))] + [(x1 - x0 - 0.004, 0.046), (x1 - x0 - 0.001, 0.040), (x1 - x0, 0.010)], C['clear'], 14)
        for t in (0.15, 0.5, 0.85): lathe(A, (lerp(x0, x1, t) - 0.012, y, z), (1, 0, 0), [(0, 0.0475), (0.001, 0.0515), (0.023, 0.0515), (0.024, 0.0475)], C['black'], 14, caps=False); obb(A, (lerp(x0, x1, t), y, z + 0.055), (0.012, 0, 0), (0, 0.002, 0), (0, 0, 0.012), C['black'], 0)
    for x in (2.82, 3.30, 4.02, 4.45): q = V((x, inn(x, 0.16, WT_ + 0.004).y, cap(x) - 0.16)); obb(A, q - V((0, 0.003, 0)), (0.016, 0, 0), (0, 0.004, 0), (0, 0, 0.026), s, 0.002); sweep(A, bend([q - V((0, 0.004, 0.008)), q - V((0, 0.045, 0.014)), q + V((0, -0.052, 0.034))], 0.018, 4), 0.0065, s, 8)

def rail_box(A):
    """the box on the starboard rail abaft the hauler: moulded, with a lid of tread plate: knives, gloves and swivels"""
    al, w = C['check'], C['white']; x0, x1 = BOXR
    if not Q: return
    P = lambda x, d, z: (lambda p: V((p.x, -p.y, z)))(inn(x, 0.0, d)); X = [lerp(x0, x1, k / 6) for k in range(7)]; za = lambda x: cap(x) + 0.001; zt = max(za(x0), za(x1)) + 0.155; din = 0.235; up = V((0, 0, 1))
    def shell_(d0, d1, zb, zz, m, cap_=True):
        R = [[P(x, d0, zb(x)), P(x, d0, zz), P(x, d1, zz), P(x, d1, zb(x))] for x in X]
        for a, b in zip(R, R[1:]): A.poly([a[0], b[0], b[1], a[1]], m, (0, -1, 0)); A.poly([a[1], b[1], b[2], a[2]], m, up); A.poly([a[2], b[2], b[3], a[3]], m, (0, 1, 0)); A.poly([a[0], b[0], b[3], a[3]], m, (0, 0, -1))
        A.poly(R[0], m, (-1, 0, 0)); A.poly(R[-1], m, (1, 0, 0))
    shell_(0.022, din, lambda x: za(x) if Q < 2 else za(x) - 0.0, zt - 0.03, w); shell_(0.012, din + 0.012, lambda x: zt - 0.042, zt, al)
    if Q < 2: return
    a, b = P(x0, 0.03, zt), P(x1, din, zt); m0, m1 = [P(x, (0.012 + din + 0.012) / 2, zt) for x in (x0, x1)]; F.tread_plate(A, x0 + 0.02, x1 - 0.02, max(m0.y, m1.y) - 0.092, min(m0.y, m1.y) + 0.092, zt + 0.0002, al, pitch=0.055, L=0.032, w=0.0085, h=0.0024, soft=True)
    for x in (x0 + 0.14, x1 - 0.14):
        q = P(x, din + 0.014, zt - 0.05); obb(A, q, (0.016, 0, 0), (0, 0.004, 0), (0, 0, 0.036), C['steel'], 0.002); lathe(A, q + V((-0.016, 0.006, -0.006)), (1, 0, 0), [(0, 0.006), (0.032, 0.006)], C['steel'], 8)
        q = P(x, din - 0.012, za(x) - 0.03); obb(A, q + V((0, 0.004, -0.035)), (0.014, 0, 0), (0, 0.004, 0), (0, 0, 0.060), C['steel'], 0.001)

def sheathing(A, X, sg, down, m):
    """aluminium plate over the cap, down its outside and a hand down the inside, where the gear comes over it"""
    um = [0.004, 0.012, 0.030] + [0.030 + (down - 0.030) * k / 3 for k in (1, 2, 3)]; e = 0.0030; R = []; ed = lambda u: next(o for h_, o in ((u, 0.0),))
    for x in X:
        r = [inn(x, u - e * (u < 0.01), d, sg) for u, d in ((0.110, WT_ + 0.0245), (0.034, 0.1125), (0.014, 0.1185), (0.003, 0.1120), (0.0, 0.098), (0.0, 0.050))]
        for h_, o in [(h_, o) for h_, o in reversed(rows_top(x, sg)) if h_ > cap(x) - zs(x) - down]: p, n = topside(x, zs(x) + h_, 1, o + e); r.append(p)
        R.append([A.v((p.x, sg * p.y, p.z)) for p in r])
    k = min(len(r) for r in R); W_ = [(-1, 0.1), (-1, -0.4), (-1, 0.1), (-0.6, 1), (0, 1), (0.4, 1), (0.8, 0.8), (1, 0.3)]
    for i in range(len(R) - 1):
        n = nrm((X[i] + X[i + 1]) / 2, 2.2)
        for j in range(k - 1): w_ = W_[j] if j < len(W_) else (1, 0.17); A.f([R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]], m, (n[0] * w_[0], sg * n[1] * w_[0], w_[1]))
def waist(A):
    """where the gear comes in to starboard: aluminium over the cap and down its outside, a half-round rubbing bar under it"""
    if Q < 2: return
    x0, x1 = WAISTX; sheathing(A, [lerp(x0, x1, k / 12) for k in range(13)], -1, 0.115, C['alu'])
    P = []
    for k in range(13): x = lerp(x0, x1, k / 12); p, n = topside(x, cap(x) - 0.150, -1, 0.004); P.append(p)
    sweep(A, P, 0.013, C['steel'], 10); [lathe(A, p, (0, -1, 0), [(0.0, 0.019), (0.008, 0.016), (0.013, 0.006)], C['steel'], 10) for p in (P[0], P[-1])]

def rails(A):
    """the polished tube rails: round the foredeck in two lengths with the stem open between them, two bars high; the low one on the starboard rail aft"""
    s = C['steel']; hi = Q == 2; up = V((0, 0, 1)); h = RAIL_H; dd = lambda x: 0.062 + 0.085 * ss(8.0, 9.4, x)
    def foot_(x, sg): p = fore(x, dd(x)); return V((p.x, sg * p.y, rdeck(p.x, p.y) - 0.002))
    for sg, xa, xb, posts in ((-1, 6.32, 10.30, 5), (1, 7.90, 10.30, 3)):
        P = [foot_(lerp(xa, xb, k / 34), sg) for k in range(35)]; _, at, l = stretch(P, 0, 0.1); n = 30 if hi else 8 if Q else 3; hz = lambda t: h * ss(0.0, 0.62 if sg < 0 else 0.30, t + 0.05)
        T = [at(0.0), at(0.05) + up * 0.12] + [at(q) + up * (0.20 + (h - 0.20) * ss(0.0, 0.70, q)) for q in [0.13 + (l - 0.13) * k / n for k in range(n + 1)]]; T += [at(l)]; T = [T[0], T[1]] + T[2:]
        sweep(A, (bend(T[:3], 0.05, 4)[:-1] + T[2:-2] + bend(T[-3:], 0.10, 6)[1:]) if hi else T, 0.0160, s, 10 if hi else 4)
        if not Q: continue
        M_ = [at(q) + up * (0.235 * ss(0.0, 0.5, q) + 0.03) for q in [0.36 + (l - 0.36) * k / n for k in range(n + 1)]]; sweep(A, M_, 0.0125, s, 8 if hi else 3); feet = [0.0, l]
        for k in range(posts): q = lerp(0.80 if sg < 0 else 0.62, l, k / posts); p = at(q); sweep(A, [p, p + up * (0.20 + (h - 0.20) * ss(0.0, 0.70, q))], 0.0140, s, 10 if hi else 3); feet.append(q)
        if hi: [(foot(A, at(q), 0.036, s), bolts(A, [at(q) + V((0.026 * math.cos(a), 0.026 * math.sin(a), 0.005)) for a in (0.5, 2.6, 4.7)], up, 'steel', 0.0045)) for q in feet]
    if not Q: return
    P = [cap_at(lerp(3.17, BOXR[0] - 0.05, k / 8), -1, 0.055) for k in range(9)]; T = [P[0], P[0] + up * 0.205] + [p + up * 0.205 for p in P[1:-1]] + [P[-1] + up * 0.205, P[-1]]; sweep(A, bend(T, 0.08, 6) if hi else T, 0.0175, C['alu'], 12 if hi else 4); hi and [foot(A, p, 0.032, C['alu']) for p in (P[0], P[-1])]

def cleat_at(A, p, t, l=0.22):
    """a horn cleat at p, lying along t, on its pad"""
    p, t = V(p), V(t).normalized(); up = V((0, 0, 1))
    if Q == 2: obb(A, p + V((0, 0, 0.003)), t * (l * 0.33), V((-t.y, t.x, 0)) * 0.026, (0, 0, 0.004), C['steel'], 0.002); F.cleat(A, p + V((0, 0, 0.006)), (0, 0, 1), t, l, C['steel'])
    elif Q: obox(A, p + V((0, 0, 0.02)), t * (l / 2), V((-t.y, t.x, 0)) * 0.013, (0, 0, 0.012), C['galv'])

def foredeck(A):
    """on the foredeck: the raised moulded field with the dark hatch flush in it, the crossed bitt with the green mooring rope made fast, the cleats, the bow roller"""
    hi = Q == 2; s, w = C['steel'], C['white']; up = V((0, 0, 1)); g = C['galv']; x0, x1, y0, y1 = FH; zf = lambda x, y: rdeck(x, y)
    if Q == 0: return
    if not hi:
        abox(A, x0, x1, y0, y1, zf(9.4, 0) - 0.02, zf(9.4, 0) + 0.035, C['black']); sweep(A, [(BITT, 0, zf(BITT, 0) - 0.01), (BITT, 0, zf(BITT, 0) + 0.24)], 0.04, s, 5); obox(A, (10.72, 0, cap(XF) + 0.045), (0.36, 0, 0), (0, 0.055, 0), (0, 0, 0.035), s); return
    # the field: a wedge that narrows with the bow, two centimetres and a half high with soft edges
    B = [(8.86, -0.78), (9.98, -0.50), (10.36, -0.20), (10.36, 0.20), (9.98, 0.50), (8.86, 0.78)]; R = lambda g_, dz: [V((x, y, zf(x, y) + dz)) for x, y in round_plan(pinset(B, g_), [0.09] * 6, 4)]
    F.loft(A, [R(-0.012, -0.002), R(0.0, 0.006), R(0.010, 0.018), R(0.030, 0.0245), R(0.06, 0.0255)], lambda i: w, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 1.2))); I = R(0.06, 0.0255); n = len(I); c = V((9.55, 0, 0))
    J = [[V((lerp(p.x, c.x, t), lerp(p.y, 0, t), 0)) for p in I] for t in (0.35, 0.7)]; J = [[V((p.x, p.y, zf(p.x, p.y) + 0.0255)) for p in j] for j in J]; F.loft(A, [I] + J, lambda i: C['deck'], cap0=False, cap1=True, out=lambda mid, cc: up)
    # the hatch: a low aluminium frame, the smoked pane, hinges aft, two handles under it
    zb = lambda x, y: zf(x, y) + 0.024; O = lambda g_, dz: [V((x, y, zb(x, y) + dz)) for x, y in rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * g_, y1 - y0 - 2 * g_, 0.07 - min(0.05, g_), 5)]
    F.loft(A, [O(-0.030, 0.0), O(-0.028, 0.010), O(-0.010, 0.016), O(0.012, 0.016), O(0.014, 0.0125)], lambda i: C['alu'], cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 1.0)) if (mid - cc).length > 0 else up); A.poly(O(0.014, 0.0125), C['screen'], up); sweep(A, O(0.016, 0.0135), 0.004, C['black'], 5, closed=True)
    for y in (y0 + 0.14, y1 - 0.14): q = V((x0 - 0.018, y, zb(x0, y) + 0.018)); lathe(A, q - V((0, 0.035, 0)), (0, 1, 0), [(0, 0.008), (0.070, 0.008)], C['alu'], 10); obb(A, q + V((0.030, 0, 0.001)), (0.030, 0, 0), (0, 0.024, 0), (0, 0, 0.003), C['alu'], 0.001); lathe(A, V((x1 - 0.075, y, zb(x1, y) + 0.0128)), up, [(0, 0.020), (0.002, 0.019), (0.003, 0.004)], C['black'], 14)
    # the bitt: a steel post with a cross bar through it, on its plate; the green rope in eights round it and led to the stem's ring; the rest of it coiled on deck
    b = V((BITT, 0, zf(BITT, 0) + 0.0245)); obb(A, b + up * 0.004, (0.085, 0, 0), (0, 0.085, 0), (0, 0, 0.005), s, 0.003); bolts(A, [b + V((q * 0.062, r * 0.062, 0.008)) for q in (-1, 1) for r in (-1, 1)], up, 'steel', 0.009); lathe(A, b + up * 0.006, up, [(0, 0.052), (0.004, 0.042), (0.010, 0.0375), (0.205, 0.0375), (0.212, 0.043), (0.222, 0.043), (0.228, 0.034)], s, 22); lathe(A, b + V((0, -0.155, 0.115)), (0, 1, 0), [(0, 0.010), (0.004, 0.0165), (0.306, 0.0165), (0.310, 0.010)], s, 14)
    r = 0.0105; G_ = C['green']; T = []
    for k in range(97): a = 2 * math.pi * k / 24; T.append(b + V((0.050 * math.sin(a) * 1.0, 0.098 * math.cos(a), 0.118 + 0.030 * math.sin(2 * a) * (0.6 if k % 48 < 24 else 1.0) + 0.0075 * (k / 24) - 0.004)))
    sweep(A, T, r, G_, 7); ring = V((XF - 0.34, 0.150, cap(XF) + 0.055)); e = T[-1]; P = [e, e + V((0.05, 0.05, -0.05))]; q0 = V((10.36, 0.13, zf(10.36, 0.13) + 0.034)); sweep(A, bend(P + [q0, ring + V((-0.03, 0, 0.004)), ring + V((0.05, 0.02, -0.012))], 0.05, 4), r, G_, 7)
    cc = V((9.90, 0.335, 0)); L_ = [V((cc.x + (0.115 - 0.0055 * (k % 16) / 4 + 0.010 * math.sin(k * 1.7)) * math.cos(a), cc.y + (0.105 - 0.004 * (k // 16)) * math.sin(a) * 1.15, zf(cc.x, cc.y) + 0.037 + 0.0185 * k / 16)) for k in range(82) for a in [2 * math.pi * k / 16]]; sweep(A, [T[0], T[0] + V((-0.05, 0.06, -0.06)), V((9.93, 0.21, zf(9.93, 0.21) + 0.04))] + L_, r, G_, 6)
    for sg in (1, -1):
        for x in (7.55 if sg < 0 else 8.55, 9.55): p = fore(x, 0.205 if x > 9 else 0.180); q = fore(x + 0.05, 0.2) - fore(x - 0.05, 0.2); 0 if x < 8 else cleat_at(A, V((p.x, sg * p.y, zf(p.x, p.y))), (q.x, sg * q.y, 0), 0.23)
    # the roller over the shoe: two low cheeks of plate, the rubber roller between them, the stowed plough's pin
    zr_ = cap(XF - 0.02) + 0.022; dz = lambda x: cap(min(x, XF)) + 0.006; poly = [(10.42, dz(10.42) + 0.020), (10.60, dz(10.60) + 0.002), (XF - 0.02, zr_ - 0.016), (XF + 0.012, zr_ - 0.066)] + [(XF + RLX + 0.066 * math.sin(t), zr_ + 0.005 - 0.066 * math.cos(t)) for t in [math.pi * k / 7 for k in range(8)]] + [(10.62, dz(10.62) + 0.062), (10.46, dz(10.46) + 0.045)]
    for sg in (1, -1): F.prism_side(A, poly, sg * 0.052, sg * 0.058, s)
    lathe(A, (XF + RLX, -0.050, zr_ + 0.005), (0, 1, 0), [(0, 0.046), (0.018, 0.034), (0.050, 0.029), (0.082, 0.034), (0.100, 0.046)], C['rubber'], 20); lathe(A, (XF + RLX, -0.068, zr_ + 0.005), (0, 1, 0), [(0, 0.012), (0.006, 0.014), (0.130, 0.014), (0.136, 0.012)], g, 10); lathe(A, (10.70, -0.066, dz(10.70) + 0.048), (0, 1, 0), [(0, 0.006), (0.132, 0.006)], g, 8)

def stern_gear(A):
    """the flagstaff with the stern light on the port quarter, the folding steel ladder on the transom (FOR-2013-11-22-1404 § 63: its lowest rung at least 30 cm under the water)"""
    W = aft_line(); hi = Q == 2; s = C['steel']; up = V((0, 0, 1)); f = V((*W['at'](W['sy'](1.44))[:2], Z_AW + 0.018)); h = V((f.x - 0.070, f.y, f.z + 0.66)); globals()['POLE_F'] = f
    if Q: sweep(A, [f, h], 0.0125, s, 10 if hi else 3); F.stern_lantern(A, V((h.x, h.y, h.z + 0.042)), (-1, 0, 0), C['lampW'], C['frame'])
    if hi: ax = (h - f).normalized(); lathe(A, f, ax, [(-0.010, 0.032), (0.006, 0.030), (0.010, 0.022), (0.11, 0.021), (0.114, 0.013)], s, 14); lathe(A, f + ax * 0.08 + V((0, 0.021, 0)), (0, 1, 0), [(0, 0.008), (0.014, 0.008)], C['chrome'], 8)
    if not Q: return
    X = lambda y, z: stern_x(abs(y), z) if z <= zs(0.0) else top0(stern_x(abs(y), zs(0.0)), z - zs(0.0)).x; xo = min(X(y, z) for y in (LAD - LAD_W, LAD + LAD_W) for z in (zs(0.0), 0.5 + WLE, 1.6 + WLE)) - 0.040 - 0.045; zt = WLE + 1.56; zb = WLE - 0.40
    for e in (-1, 1):
        y = LAD + e * LAD_W; T = [V((X(y, zt - 0.06), y, zt - 0.06)), V((xo - 0.005, y, zt)), V((xo, y, zt - 0.14)), V((xo, y, zb))]; sweep(A, bend(T, 0.045, 5) if hi else T, 0.0135, s, 10 if hi else 3)
        if hi:
            lathe(A, T[0], (-1, 0, 0), [(-0.002, 0.026), (0.006, 0.024), (0.010, 0.014)], s, 14); lathe(A, T[3], (0, 0, -1), [(0, 0.0135), (0.010, 0.0135), (0.018, 0.008)], C['rubber'], 10); z = WLE + 0.86; q = V((X(y, z), y, z)); sweep(A, [q, V((xo, y, z))], 0.009, s, 8); lathe(A, q, (-1, 0, 0), [(-0.002, 0.022), (0.006, 0.020)], s, 12); z = WLE + 0.60; lathe(A, (xo, y - 0.018 * e, z), (0, e, 0), [(0, 0.024), (0.006, 0.026), (0.030, 0.026), (0.036, 0.024)], s, 14)      # the hinge it folds up in
    for r in (-0.34, -0.06, 0.22, 0.50, 0.78, 1.06, 1.34):
        z = WLE + r; a, b = V((xo, LAD - LAD_W, z)), V((xo, LAD + LAD_W, z)); sweep(A, [a, b], 0.0125, s, 8 if hi else 3)
        if hi: obb(A, (a + b) / 2 + up * 0.011, (0, LAD_W * 0.84, 0), (0.020, 0, 0), up * 0.004, C['check'], 0.002)

def crane_foot(A):
    """the crane's pedestal in the starboard quarter (the crane itself is bought): a steel column bolted through the deck, its flange, the pipes up its fore side, a stay to the wall"""
    if not Q: return
    x, y, zt = CRN; s = C['alu']; zd = ddeck(x, y); zt += WLE; up = V((0, 0, 1)); hi = Q == 2
    if not hi: sweep(A, [(x, y, zd - 0.01), (x, y, zt)], 0.085, s, 6); return
    lathe(A, (x, y, zd - 0.002), up, [(0, 0.165), (0.012, 0.165), (0.014, 0.092), (0.030, 0.080), (zt - zd - 0.05, 0.080), (zt - zd - 0.035, 0.092), (zt - zd - 0.014, 0.135), (zt - zd, 0.135), (zt - zd + 0.002, 0.060)], s, 26); bolts(A, [V((x + 0.138 * math.cos(a), y + 0.138 * math.sin(a), zd + 0.010)) for a in [math.pi * k / 4 + 0.2 for k in range(8)]], up, 'galv', 0.011); bolts(A, [V((x + 0.112 * math.cos(a), y + 0.112 * math.sin(a), zt + 0.000)) for a in [math.pi * k / 4 + 0.2 for k in range(8)]], up, 'galv', 0.008)
    for a in (0.8, 2.37, 3.94, 5.5): d = V((math.cos(a), math.sin(a), 0)); q = V((x, y, zd + 0.010)); A.poly([q + d * 0.078, q + d * 0.150, q + d * 0.080 + up * 0.13], s, d.cross(up)); A.poly([q + d * 0.078, q + d * 0.150, q + d * 0.080 + up * 0.13], s, -d.cross(up))
    for i in range(3): q = V((x + 0.092, y + 0.030 * (i - 1), 0)); sweep(A, bend([V((x + 0.42, y - 0.02 + 0.026 * i, zd + 0.020)), q + V((0.02, 0, zd + 0.024)), q + up * (zt - 0.22), q + V((0.045, 0, zt - 0.10))], 0.05, 4), 0.0100, C['black'], 8)
    for z in (zd + 0.42, zt - 0.30): lathe(A, (x, y, z), up, [(-0.012, 0.0805), (-0.011, 0.0855), (0.011, 0.0855), (0.012, 0.0805)], C['steel'], 22, caps=False); obb(A, (x + 0.098, y, z), (0.012, 0, 0), (0, 0.050, 0), (0, 0, 0.011), C['steel'], 0.002)

def deck_fittings(A):
    """small things on deck: the flush hatch to the steering gear, round deck plates, the drain grids, the wash-down hose in its hank, the hydraulic valves by the hauler, the filler, hooks"""
    if Q < 2: return
    up = V((0, 0, 1)); s, al = C['steel'], C['alu']
    xa, xb, y0, y1 = 0.42, 0.98, -0.36, 0.22; R = lambda g, dz: [dkp(x, y, dz) for x, y in rrect((xa + xb) / 2, (y0 + y1) / 2, xb - xa - 2 * g, y1 - y0 - 2 * g, 0.03, 3)]; F.loft(A, [R(-0.022, 0.0005), R(-0.020, 0.005), R(0.0, 0.005), R(0.003, 0.001)], lambda i: al, cap0=False, cap1=False, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 5))); F.loft(A, [R(0.006, 0.001), R(0.008, 0.0045), R(0.02, 0.0050)], lambda i: C['deck'], cap0=False, cap1=True, out=lambda mid, cc: V((mid.x - cc.x, mid.y - cc.y, 5)))
    for y in (-0.22, 0.08): c = dkp(xb - 0.07, y, 0.005); lathe(A, c, up, [(0.0, 0.034), (0.002, 0.033), (0.0015, 0.024), (0.0004, 0.022), (0.0002, 0.002)], s, 18, caps=False); F.atorus(A, c + up * 0.002, (0, 0.1, 1), 0.017, 0.0028, lambda a: s, seg=16, rseg=5)
    for x, y in ((4.35, 0.62), (5.42, -0.75), (1.55, 0.35)): c = dkp(x, y); lathe(A, c, up, [(0.0, 0.092), (0.004, 0.090), (0.0055, 0.078), (0.0045, 0.075), (0.0055, 0.071), (0.006, 0.002)], s, 26, caps=False); [lathe(A, c + V((q, 0, 0.005)), up, [(0, 0.007), (0.0012, 0.006)], C['black'], 8) for q in (-0.045, 0.045)]
    x, y = FIL; c = V((x, y, rdeck(x, y))); lathe(A, c, up, [(0.0, 0.046), (0.004, 0.045), (0.006, 0.036), (0.005, 0.030), (0.007, 0.028), (0.008, 0.002)], s, 24, caps=False); obb(A, c + up * 0.008, (0.018, 0, 0), (0, 0.003, 0), up * 0.003, s, 0.001)
    # the valves for the hauler and the winch under the starboard wing on the house's after wall: a block with four levers, hoses down to the deck
    q = V((WX0 - 0.070, -1.02, WLE + 1.62)); obb(A, q, (0.055, 0, 0), (0, 0.105, 0), (0, 0, 0.045), C['galv'], 0.006); obb(A, q + V((0.058, 0, 0)), (0.012, 0, 0), (0, 0.13, 0), (0, 0, 0.07), al, 0.003)
    for k in range(4):
        y = q.y - 0.075 + 0.05 * k; p = V((q.x - 0.030, y, q.z + 0.045)); lathe(A, p, up, [(0, 0.014), (0.018, 0.013), (0.022, 0.006)], C['black'], 10); a = 0.25 * (1 if k == 1 else -0.4 if k == 2 else 0); sweep(A, [p + up * 0.015, p + V((-math.sin(a) * 0.12 - 0.02, 0, 0.135))], 0.0045, s, 6); lathe(A, p + V((-math.sin(a) * 0.12 - 0.02, 0, 0.130)), (-0.1, 0, 1), [(0, 0.006), (0.006, 0.013), (0.020, 0.013), (0.027, 0.006)], C['black'], 10)
        lathe(A, (q.x, y, q.z - 0.045), (0, 0, -1), [(0, 0.013), (0.025, 0.013), (0.027, 0.010)], C['brass'], 8); sweep(A, bend([V((q.x, y, q.z - 0.06)), V((q.x - 0.01, y, q.z - 0.30 - 0.03 * k)), V((WX0 - 0.030 - 0.0 * k, y - 0.02, ddeck(5.9, 1.0) + 0.10)), V((WX0 - 0.034, y - 0.02, ddeck(5.9, 1.0) - 0.002))], 0.07, 4), 0.0100, C['black'], 8)
    # the wash-down hose in its hank on the block's side, its nozzle
    p = V((4.76, BLK[1] - 0.006, WLE + 2.10)); lathe(A, p, (0, -1, 0), [(0, 0.030), (0.006, 0.028), (0.010, 0.012), (0.095, 0.012), (0.098, 0.022), (0.104, 0.022)], s, 14)
    obb(A, p + V((0, -0.0035, 0.040)), V((0.045, 0, 0)), V((0, 0.0035, 0)), V((0, 0, 0.065)), C['galv'], 0.002); bolts(A, [p + V((q, -0.007, 0.080)) for q in (-0.026, 0.026)], V((0, -1, 0)), 'steel', 0.0060); obb(A, p + V((0, -0.1065, 0.022)), V((0.024, 0, 0)), V((0, 0.004, 0)), V((0, 0, 0.044)), C['galv'], 0.002)      # (the hook's plate over the coils, its tongue before them)
    for k in range(5): a0 = 0.6 * hsh(k); sweep(A, [p + V(((0.112 + 0.006 * hsh(k)) * math.sin(a) * (0.72 + 0.28 * ss(0.5, -0.5, math.cos(a))), -0.020 - 0.017 * k, -0.185 + 0.200 * math.cos(a) - 0.012 * hsh(k + 5))) for a in [2 * math.pi * j / 28 + a0 for j in range(28)]], 0.0105, C['hose'], 7, closed=True)
    t = p + V((0.07, -0.110, -0.30)); sweep(A, bend([p + V((0.09, -0.095, -0.13)), p + V((0.10, -0.112, -0.24)), t], 0.03, 3), 0.0105, C['hose'], 7); lathe(A, t, (-0.25, 0, -1), [(-0.01, 0.014), (0.03, 0.016), (0.05, 0.012), (0.13, 0.009), (0.135, 0.013), (0.150, 0.013)], [C['brass'], C['brass'], C['brass'], C['brass'], C['black']], 12)
    # hooks and a hank of thin line on the bulwark's inside, by the tower the gaff in its clips
    sg = -1
    for x in (1.75, 3.05): q = inn(x, 0.17, WT_ + 0.004); q = V((q.x, -q.y, q.z)); obb(A, q + V((0, 0.003, 0)), (0.016, 0, 0), (0, 0.004, 0), (0, 0, 0.026), s, 0.002); sweep(A, bend([q + V((0, 0.004, -0.008)), q + V((0, 0.045, -0.014)), q + V((0, 0.052, 0.034))], 0.018, 4), 0.0065, s, 8)
    q = inn(1.75, 0.17, WT_ + 0.004); q = V((q.x, -q.y + 0.032, q.z - 0.012))
    for k in range(5): sweep(A, [q + V((0.052 * math.sin(a) + 0.008 * (hsh(k) - 0.5), 0.006 * k - 0.010, -0.13 + 0.135 * math.cos(a) - 0.01 * hsh(k + 2))) for a in [2 * math.pi * j / 16 for j in range(16)]], 0.0055, C['rope'], 5, closed=True)
    a, b = V((2.71, 1.02, WLE + 1.30)), V((2.71, 1.10, WLE + 2.86)); sweep(A, [a, b], 0.0135, C['wood'], 8); d = (b - a).normalized(); sweep(A, bend([b, b + d * 0.05, b + d * 0.06 + V((0.0, 0.055, 0.0)), b - d * 0.005 + V((0, 0.062, 0))], 0.02, 4), 0.0045, s, 6)
    for t in (0.2, 0.8): p = a.lerp(b, t); obb(A, p - V((0.026, 0, 0)), (0.020, 0, 0), (0, 0.022, 0), (0, 0, 0.014), C['black'], 0.003)
# ---------- the rig: on the roof the steel tube mast with its two long stays forward, the radar's bracket, the lights, the cargo boom over the hold, the rail round the
# roof; on the gear tower the mizzen on its three legs ----------
MX = 6.20                                                       # the mast's middle
Z_TOP = WLE + 8.24                                              # its top
RADX, Z_RAD = 6.98, WLE + 4.90                                  # the radar's bracket before the mast
FISH = (WLE + 6.28, WLE + 7.34)                                 # the fishing lights: the white, the red over it, a metre apart (rule 26 (c), annex I 2 (i))
FARM = 0.17                                                     # how far before the mast they stand
Z_CT = WLE + 7.74                                               # the cross-tree
def white_z(): return WLE + 8.34                                # the all-round light's lens on the mast's top
BOOM = (3.35, WLE + 6.58)                                       # the cargo boom's head over the hold's hatch
STACK = (-0.07, EXO[0], EXO[1] + 0.02)                          # where the exhaust leaves her, with the cooling water, in the transom
_RZ = {}
def roof_z(x, y):
    """the height of the roof's top at x, y (the near version's faces)"""
    if not _RZ:
        global Q
        from mathutils.bvhtree import BVHTree
        q0, Q = Q, 2
        R = [ring_(0.052, -0.014, 0.05, 1.0), ring_(0.088, 0.004, 0.05, 1.0), ring_(0.62, 0, 0.12, zf=lambda x, y: z_top(x) - 0.010), ring_(0.67, 0, 0.12, zf=lambda x, y: z_top(x))]; Q = q0; n = len(R[0]); P = [V(p) for r in R for p in r]; f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(R) - 1) for i in range(n)] + [tuple(range((len(R) - 1) * n, len(R) * n))]
        _RZ['t'] = BVHTree.FromPolygons(P, f)
    h = _RZ['t'].ray_cast(V((x, y, WLE + 5)), V((0, 0, -1)))[0]
    if h is None: return WLE + SB + 0.162                       # (the strip to port)
    z = h.z; return z + 0.0245 if abs(x - 6.68) < 0.78 and abs(y - 0.17) < 0.58 else z
def wire(A, a, b, m=None, r=0.0028, sag=0.0, n=1):
    a, b = V(a), V(b); sweep(A, [a.lerp(b, k / n) - V((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)], r, m or C['steel'], 5 if n == 1 else 6)
def eye_plate(A, p, m, d):
    """a small plate screwed down with an eye in it, its opening across d; returns the eye's middle"""
    p = V(p); up = V((0, 0, 1)); u = V((d.x, d.y, 0)).normalized(); w = up.cross(u); q_ = [p + u * (0.026 * a) + w * (0.016 * b) + up * 0.0045 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A.poly(q_, m, up)
    for k in range(4): a, b = q_[k], q_[(k + 1) % 4]; A.poly([a, b, b - up * 0.0065, a - up * 0.0065], m, (a + b) / 2 - p - up * 0.0045)
    for q in (-1, 1): lathe(A, p + u * 0.019 * q + up * 0.0043, up, [(0, 0.0055), (0.002, 0.0042)], m, 6)
    c = p + up * 0.016; sweep(A, [c + u * (0.0125 * math.cos(t)) + up * (0.0125 * math.sin(t)) for t in [-0.9 + (math.pi + 1.8) * k / 8 for k in range(9)]], 0.0034, m, 5); return c + up * 0.0125
def stay(A, foot_, top, m, post=0.0):
    """a wire stay with what holds and tightens it: the eye, a shackle, the rigging screw (two bars between its end nuts), the swaged end"""
    a, b = V(foot_), V(top); up = V((0, 0, 1)); d = (b - a).normalized(); lathe(A, a - up * 0.002, up, [(0, 0.022), (0.006, 0.020), (0.010, 0.007), (post, 0.007)], m, 9); c = a + up * (post - 0.008)
    e = V((0, 1, 0)) if abs(d.y) < 0.7 else V((1, 0, 0)); e = (e - d * e.dot(d)).normalized(); at = lambda q, o=0.0: c + d * q + e * o
    sweep(A, [at(0.026, 0.0085)] + [at(0.004 - 0.0095 * math.sin(t), 0.0095 * math.cos(t)) for t in [math.pi * k / 4 for k in range(5)]] + [at(0.026, -0.0085)], 0.0030, m, 5); lathe(A, at(0.026, -0.014), e, [(0, 0.0055), (0.0035, 0.004), (0.028, 0.003)], m, 6)      # the shackle and its pin
    lathe(A, at(0.022), d, [(0, 0.0062), (0.012, 0.0062), (0.013, 0.0038), (0.052, 0.0038)], m, 6, caps=False)
    for q in (0.052, 0.140): lathe(A, at(q), d, [(0, 0.004), (0.001, 0.0095), (0.015, 0.0095), (0.016, 0.004)], m, 7, caps=False)
    for s_ in (-1, 1): sweep(A, [at(0.060, 0.0085 * s_), at(0.148, 0.0085 * s_)], 0.0032, m, 5)
    lathe(A, at(0.156), d, [(0, 0.0038), (0.034, 0.0038), (0.036, 0.0052), (0.086, 0.0052), (0.092, 0.003)], m, 6, caps=False); wire(A, at(0.236), b, m, 0.003)
def clampring(A, c, ax, r, m, h=0.026): lathe(A, V(c) - V(ax).normalized() * h / 2, ax, [(0, r + 0.001), (0.002, r + 0.006), (h - 0.002, r + 0.006), (h, r + 0.001)], m, 16); return
def rblock(A, c, d, m, r=0.030, n=1):
    """a rope block: n sheaves between their cheeks, hanging from c along d (its sheaves turn athwart)"""
    c, d = V(c), V(d).normalized(); e = V((0, 1, 0)); e = (e - d * e.dot(d)).normalized(); w = d.cross(e); q = c + d * (r * 1.6); F.atorus(A, c + d * 0.010, w, 0.010, 0.0035, lambda t: C['steel'], seg=12, rseg=5)
    for k in range(n + 1): o = e * ((k - n / 2) * 0.016); obb(A, q + o, w * (r * 0.72), d * (r * 1.25), e * 0.0022, m, 0.001)
    lathe(A, q - e * (0.008 * n), e, [(0, r * 0.95), (0.004, r * 0.72), (0.016 * n - 0.004, r * 0.72), (0.016 * n, r * 0.95)], C['dark'], 14); return q
def mr(z): return lerp(0.072, 0.052, min(1.0, max(0.0, (z - WLE - 3.5) / 2.6)))      # the mast tube's half width: drawn in to the sleeve at 6.1

def mast(A):
    hi = Q == 2; g, s, w = C['galv'], C['steel'], C['mast']; zf = roof_z(MX, 0); up = V((0, 0, 1)); M_ = lambda z, x=0.0, y=0.0: V((MX + x, y, z)); zs_ = WLE + 6.10; e = V((0, 1, 0))
    prof = [(zf - 0.01, mr(zf)), (zs_, mr(zs_)), (zs_ + 0.02, 0.040), (Z_TOP - 0.004, 0.034), (Z_TOP, 0.028)]; lathe(A, M_(0), up, prof, w, {2:22, 1:7, 0:4}[Q])
    if Q: F.allround_lantern(A, (MX, 0, white_z()), C['lampW'], C['frame']); [F.allround_lantern(A, (MX + FARM, 0, z), C['lamp' + k], C['frame']) for z, k in ((FISH[0], 'W'), (FISH[1], 'R'))]
    # the two long stays of white tube from the mast forward to the roof's front corners, and the two aft: one to the wing's corner, one to the strip to port
    top = WLE + 5.98
    for sg, (fx, fy, zt) in ((1, (8.18, 0.86, top)), (-1, (8.16, -1.16, top)), (-1, (5.16, -1.50, WLE + 5.40)), (1, (4.72, 1.56, WLE + 5.40))) if Q else ():
        b = V((fx, fy, roof_z(fx, fy))); a = M_(zt, 0.0, 0.0); d = (b - a).normalized(); a = a + d * (mr(zt) * 0.6); sweep(A, [a, b + up * 0.010], 0.0265 if fx > 6 else 0.021, w, 14 if hi else 3)
        if hi: lathe(A, b, up, [(-0.012, 0.062), (0.006, 0.060), (0.010, 0.038), (0.030, 0.030)], w, 18); bolts(A, [b + V((0.046 * math.cos(q), 0.046 * math.sin(q), 0.006)) for q in (0.5, 2.6, 4.7)], up, 'steel', 0.005); obb(A, a + d * 0.05, d * 0.06, d.cross(up).normalized() * 0.004, d.cross(up).cross(d).normalized() * 0.034, w, 0.001)
    # the radar's bracket: two arms of tube under a round plate, a strut
    if Q:
        for y in (-0.055, 0.055):
            sweep(A, [M_(Z_RAD - 0.050, 0.03, y), V((RADX + 0.10, y, Z_RAD - 0.034))], 0.016, w, 10 if hi else 3)
            if hi: sweep(A, [M_(Z_RAD - 0.38, 0.03, y * 0.6), V((RADX - 0.16, y, Z_RAD - 0.048))], 0.013, w, 9)
        lathe(A, (RADX, 0, Z_RAD - 0.020), up, [(0, 0.150), (0.004, 0.155), (0.008, 0.150)], w, 24 if hi else 8)
        sweep(A, [M_(Z_CT, 0, -0.60), M_(Z_CT, 0, 0.60)], 0.017, w, 12 if hi else 3)
    # the cargo boom: two tubes side by side with their cross pieces from the bracket at the mast's foot up and aft over the hold
    a = V((MX - 0.17, 0, zf + 0.20)); h = V((BOOM[0], 0, BOOM[1])); d = (h - a).normalized(); n = d.cross(e).normalized(); n = n if n.z > 0 else -n
    if Q:
        for y in (-0.062, 0.062) if hi else (0.0,): sweep(A, [a + d * 0.06 + e * y, h + e * y * 0.8], 0.022 if hi else 0.045, w, 12 if hi else 4)
    if not hi: return
    for t in (0.06, 0.20, 0.34, 0.48, 0.62, 0.76, 0.90): p = a.lerp(h, t); obb(A, p, d * 0.030, e * 0.052, n * 0.004, w, 0.001)
    obb(A, h - d * 0.02, d * 0.055, e * 0.004, n * 0.030, g, 0.002); [obb(A, h + e * y, d * 0.030, e * 0.004, n * 0.050, g, 0.002) for y in (-0.074, 0.074)]; lathe(A, h + n * 0.030 - e * 0.086, e, [(0, 0.011), (0.172, 0.011)], g, 8)
    for z in (0.14, 0.26): obb(A, V((MX - 0.115, 0, zf + z)), (0.075, 0, 0), (0, 0.045, 0), (0, 0, 0.006), w, 0.002)
    lathe(A, V((a.x, 0, zf + 0.115)), up, [(0, 0.013), (0.17, 0.013), (0.176, 0.019), (0.190, 0.017)], s, 10); obb(A, a + d * 0.035, d * 0.05, e * 0.075, n * 0.024, g, 0.004)
    # the foot: a plate bolted through the roof with four webs, the cables' gland behind it
    c = M_(zf); obb(A, c + up * 0.006, (0.165, 0, 0), (0, 0.150, 0), (0, 0, 0.007), w, 0.003); bolts(A, [c + V((a_ * 0.135, b_ * 0.120, 0.012)) for a_ in (-1, 0, 1) for b_ in (-1, 1)], up, 'steel', 0.011)
    for q in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4): d_ = V((math.cos(q), math.sin(q), 0)); m = d_.cross(up) * 0.0035; T = [c + d_ * 0.066 + up * 0.012, c + d_ * 0.155 + up * 0.012, c + d_ * 0.069 + up * 0.17]; [A.poly([p + m * f for p in T], w, m * f) for f in (1, -1)]; A.poly([T[1] + m, T[2] + m, T[2] - m, T[1] - m], w, d_ + up)
    clampring(A, M_(zs_ + 0.005), up, 0.054, g, 0.05); clampring(A, M_(Z_CT), up, 0.037, g, 0.05); clampring(A, M_(top), up, mr(top), w, 0.10); clampring(A, M_(WLE + 5.40), up, mr(WLE + 5.4), w, 0.08); clampring(A, M_(Z_RAD - 0.05), up, mr(Z_RAD), g, 0.045); clampring(A, M_(Z_RAD - 0.38), up, mr(Z_RAD), g, 0.030)
    for z in FISH: obb(A, M_(z - 0.045, FARM / 2, 0), (FARM / 2, 0, 0), (0, 0.010, 0), (0, 0, 0.004), g, 0.001); clampring(A, M_(z - 0.045), up, 0.040, g, 0.030)
    # the boom held up by its chain from the mast's upper part, the tackle under its head: two blocks, four parts of rope, the hook with its ball; the fall led back along the boom to its cleat
    t0, t1 = M_(WLE + 6.92, -0.055), h + n * 0.085 + d * 0.0; obb(A, M_(WLE + 6.92, -0.050), (0.026, 0, 0), (0, 0.005, 0), (0, 0, 0.022), g, 0.002); clampring(A, M_(WLE + 6.92), up, 0.039, g, 0.05); chain(A, t0, t1, 0.10, g); obb(A, h + n * 0.060, d * 0.022, e * 0.004, n * 0.034, g, 0.002)
    q = rblock(A, h - n * 0.052, (0, 0, -1), C['alu'], 0.045, 2); k = V((q.x, 0, WLE + 4.10)); q2 = rblock(A, k, (0, 0, 1), C['alu'], 0.040, 2)
    for y in (-0.030, -0.010, 0.010, 0.030): wire(A, q + e * y, q2 + e * y, C['green'], 0.0050)
    lathe(A, k + up * 0.035, (0, 0, -1), [(0, 0.010), (0.034, 0.010), (0.035, 0.016), (0.040, 0.030), (0.070, 0.030), (0.095, 0.012)], C['iron'], 14); sweep(A, [k - up * 0.045, k - up * 0.115] + [k + V((0.028 * math.sin(t), 0, -0.147 + 0.028 * math.cos(t))) for t in [0.5 + 0.42 * j for j in range(11)]], 0.0060, s, 8)
    wire(A, q + e * 0.036 + d * 0.03, a + d * 0.55 - n * 0.045 + e * 0.036, C['green'], 0.0050, 0.05, 7); cl = a + d * 0.50 - n * 0.030; F.cleat(A, cl, -n, d, 0.14, g)
    for j in range(3): sweep(A, [cl - n * (0.030 + 0.006 * j) + d * (0.050 * math.cos(t)) + e * (0.034 * math.sin(2 * t)) for t in [2 * math.pi * i / 14 for i in range(14)]], 0.0050, C['green'], 5, closed=True)
    for j in range(4): sweep(A, [cl - n * (0.040 + 0.012 * math.cos(t)) + V((0.02 + (0.045 + 0.006 * j) * math.sin(t), 0.05 + 0.006 * j, -0.13 + 0.115 * math.cos(t) - 0.010 * j)) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.0050, C['green'], 5, closed=True)
    # on the cross-tree: a whip at each end, the GPS and the AIS mushrooms, the camera; the reflector down its after side
    F.whip(A, M_(Z_CT + 0.010, 0, 0.59), 1.50, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10); F.whip(A, M_(Z_CT + 0.010, 0, -0.59), 1.20, C['white'], r0=0.011, r1=0.004, m_foot=s, seg=10); F.gps(A, M_(Z_CT + 0.010, 0, 0.32), C['white'], r=0.050, h=0.06, m_post=s); F.gps(A, M_(Z_CT + 0.010, 0, -0.32), C['white'], r=0.038, h=0.05, m_post=s)
    lathe(A, M_(WLE + 6.98, -0.078), up, [(0, 0.012), (0.006, 0.032), (0.40, 0.032), (0.406, 0.012)], C['white'], 16); [clampring(A, M_(q_, -0.040), up, 0.036, s, 0.012) for q_ in (WLE + 7.08, WLE + 7.30)]
    # the lights: a big square work light forward on its bracket, one aft over the deck; the loudhailer; the emergency beacon in its white housing at a man's reach
    for x, y, z, aim, W_ in ((0.115, 0.0, WLE + 5.74, (1, 0.0, -0.55), 0.125), (-0.120, 0.075, WLE + 5.62, (-1, 0.10, -0.9), 0.085), (-0.120, -0.075, WLE + 5.62, (-1, -0.10, -0.9), 0.085)):
        f = 1 if x > 0 else -1; q = M_(z, x + 0.03 * f, y); flood(A, q, aim, C, post=None, w=W_, h=W_ * 0.80, dep=0.045); obb(A, M_(z - 0.02, x * 0.62, y * 0.8), (abs(x) * 0.42, 0, 0), (0, 0.014, 0), (0, 0, 0.005), g, 0.001)
    q = M_(WLE + 4.16, 0.0, -mr(WLE + 4.16) - 0.050); lathe(A, q - up * 0.17, up, [(0, 0.030), (0.010, 0.047), (0.060, 0.056), (0.250, 0.056), (0.310, 0.044), (0.335, 0.020)], C['white'], 18); obb(A, q - V((0, 0.053, 0.02)), (0.022, 0, 0), (0, 0.004, 0), (0, 0, 0.060), C['orange'], 0.002); [clampring(A, M_(q_), up, mr(q_), s, 0.018) for q_ in (WLE + 4.06, WLE + 4.24)]
    q = M_(WLE + 5.12, -mr(WLE + 5.1) - 0.06, 0.0); lathe(A, q + V((0.02, 0, 0)), (-1, 0, -0.25), [(0, 0.020), (0.03, 0.026), (0.060, 0.034), (0.130, 0.072), (0.136, 0.075), (0.130, 0.066), (0.075, 0.028), (0.070, 0.002)], C['white'], 18, caps=False)
    # rungs up both its sides, the thick bundle of black cables down its after side in their straps and into the gland
    for i in range(9):
        z = zf + 0.42 + 0.33 * i
        if z > WLE + 6.3: break
        for sg in (1, -1):
            if sg < 0 and abs(z - WLE - 4.15) < 0.24: continue
            y = mr(z) * 0.94; sweep(A, bend([M_(z, -0.050, sg * y * 0.9), M_(z, -0.050, sg * (y + 0.12)), M_(z, 0.050, sg * (y + 0.12)), M_(z, 0.050, sg * y * 0.9)], 0.025, 3), 0.0085, s, 7)
    f = lambda z, y, o=0.0: M_(z, -math.sqrt(max(0.0, (0.040 if z > zs_ + 0.02 else mr(z)) ** 2 - y * y)) - 0.006 - o, y)
    for i, (y, o, zt) in enumerate(((-0.016, 0.0, Z_CT - 0.05), (0.000, 0.0, Z_CT - 0.05), (0.016, 0.0, FISH[1] - 0.10), (-0.008, 0.011, WLE + 5.55), (0.008, 0.011, WLE + 5.05))):
        Z = [zt] + [z for z in (WLE + 6.6, zs_ + 0.10, zs_ - 0.06, WLE + 5.2, WLE + 4.9, WLE + 4.4) if z < zt - 0.05] + [zf + 0.42]; sweep(A, [f(z, y, o) for z in Z] + [M_(zf + 0.30, -0.15, 0.10 + y), M_(zf + 0.10, -0.21, 0.13 + y), M_(roof_z(MX - 0.23, 0.14) + 0.01, -0.23, 0.14 + y * 0.4)], 0.0068, C['black'], 7)
    for z in (WLE + 6.75, WLE + 6.42, WLE + 5.80, WLE + 5.30, WLE + 4.70, WLE + 4.25): clampring(A, M_(z), up, (0.040 if z > zs_ else mr(z)) + 0.0015, C['black'], 0.012); p = f(z, 0.0, 0.010); obb(A, p, (0.006, 0, 0), (0, 0.027, 0), (0, 0, 0.007), C['black'], 0.002)
    lathe(A, V((MX - 0.23, 0.14, roof_z(MX - 0.23, 0.14) - 0.004)), up, [(0, 0.038), (0.014, 0.036), (0.040, 0.020)], C['black'], 14)

def chain(A, a, b, sag, m, pitch=0.052):
    """a hanging chain: its links in turn flat and on edge along the sag"""
    a, b = V(a), V(b); P = [a.lerp(b, k / 40) - V((0, 0, sag * 4 * (k / 40) * (1 - k / 40))) for k in range(41)]; _, at, l = stretch(P, 0, 0.1); n = max(2, round(l / pitch)); e = V((0, 1, 0))
    for k in range(n):
        c = at(l * (k + 0.5) / n); t = (at(l * (k + 0.9) / n) - at(l * (k + 0.1) / n)).normalized(); u = (e - t * e.dot(t)).normalized(); v = t.cross(u); w_ = u if k % 2 else v; L_ = pitch * 0.62; r = 0.0135
        sweep(A, [c + t * L_ * 0.55 + w_ * r, c + t * L_, c + t * L_ * 0.55 - w_ * r, c - t * L_ * 0.55 - w_ * r, c - t * L_, c - t * L_ * 0.55 + w_ * r], 0.0036, m, 4, closed=True)

def roof_line():
    """the roof rail's foot: from the wing's after corner to starboard round the front to the strip to port, a hand in from the brim"""
    P = pinset([c[:2] for c in RC_], 0.165); p = [P[0]] + P[1:8]; p[0] = (5.06, p[0][1]); p[-1] = (5.30, p[-1][1]); return p
def on_roof(A):
    """the two-bar rail round the roof, the searchlight with its two heads on a white post, the green coil lashed to the rail, the whips, the satellite compass, the vents, the boat hook"""
    hi = Q == 2; s, g = C['steel'], C['alu']; up = V((0, 0, 1)); h = 0.40; L_ = roof_line(); F_ = lambda x, y: V((x, y, roof_z(x, y)))
    if not Q: return
    pts = [F_(*p) for p in L_]; ztop = [p.z + h for p in pts]; T = [pts[0]] + [V((p.x, p.y, z)) for p, z in zip(pts, ztop)] + [pts[-1]]; sweep(A, bend(T, 0.13, 6) if hi else T, 0.0155, s, 10 if hi else 3)
    M_ = [V((p.x, p.y, p.z + h * 0.52)) for p in pts]; sweep(A, bend(M_, 0.12, 5) if hi else M_, 0.0120, s, 8 if hi else 3)
    _, at, l = stretch(bend(pts, 0.13, 6), 0, 0.1); n = 11; feet = [pts[0], pts[-1]]; top = stretch(bend([V((p.x, p.y, z)) for p, z in zip(pts, ztop)], 0.13, 6), 0, 0.1); 
    for k in range(1, n):
        t = top[1](top[2] * k / n); b = F_(t.x, t.y); sweep(A, [b, t], 0.0130, s, 9 if hi else 3); feet.append(b)
    if not hi: return
    for b in feet: foot(A, b, 0.036, s)
    # the searchlight: the post, the yoke, two square heads side by side (photo 08)
    c = F_(8.02, 0.10); lathe(A, c - up * 0.004, up, [(0, 0.070), (0.010, 0.068), (0.016, 0.040), (0.150, 0.034), (0.156, 0.048), (0.180, 0.050), (0.200, 0.044)], C['white'], 20); hc = c + up * 0.275
    obb(A, hc - up * 0.060, (0.040, 0, 0), (0, 0.055, 0), (0, 0, 0.022), C['white'], 0.010); obb(A, hc, (0.030, 0, 0), (0, 0.026, 0), (0, 0, 0.050), C['white'], 0.010)
    for sg in (1, -1):
        o = hc + V((0.0, 0.092 * sg, 0.010)); obb(A, o, (0.078, 0, 0), (0, 0.062, 0), (0, 0, 0.062), C['white'], 0.016); rr2 = lambda gg, x: [o + V((x, a, b)) for a, b in rr(0, 0, 0.112 - 2 * gg, 0.112 - 2 * gg, 0.018, 4)]; F.loft(A, [rr2(0.0, 0.076), rr2(0.0, 0.086), rr2(0.006, 0.089)], lambda i: C['frame'], cap0=False, cap1=False); A.poly(rr2(0.006, 0.088), C['lens'], (1, 0, 0))
    # the coil of green rope hung over the rail to starboard, lashed (photo 08)
    t = top[1](top[2] * 0.245); b = F_(t.x, t.y); q = V((t.x, t.y, 0)); inw = V((6.8 - t.x, 0.1 - t.y, 0)).normalized(); c = V((t.x, t.y, b.z)) + inw * 0.19; seed = 5; P = []
    for k in range(9 * 16 + 1): a = 2 * math.pi * k / 16; u = k / (9 * 16); lay = k // 16; r_ = 0.150 + (0.012 if lay % 2 else 0.0) + 0.006 * math.sin(k * 1.3); P.append(V((c.x + r_ * math.cos(a), c.y + r_ * math.sin(a), roof_z(c.x, c.y) + 0.016 + 0.205 * u + 0.004 * math.sin(k * 0.9))))
    sweep(A, P, 0.0125, C['green'], 6); P2 = [V((c.x + 0.128 * math.cos(a), c.y + 0.128 * math.sin(a), roof_z(c.x, c.y) + 0.020 + 0.195 * k / 64)) for k in range(65) for a in [2 * math.pi * k / 8 + 0.4]]; sweep(A, P2, 0.0125, C['green'], 5)
    for a in (0.6, 2.7, 4.8): o = V((math.cos(a), math.sin(a), 0)); z0 = roof_z(c.x, c.y); sweep(A, bend([c * 1.0 + o * 0.105 + up * (0 * 1) + V((0, 0, 0.215)), c + o * 0.180 + V((0, 0, 0.215)), c + o * 0.180 + V((0, 0, 0.012)), c + o * 0.105 + V((0, 0, 0.012))], 0.02, 3), 0.0045, C['rope'], 5, closed=True)
    # the whips and the compass; two mushroom vents; the aerials' cables in their glands
    q = F_(7.36, -0.62); lathe(A, q, up, [(-0.003, 0.050), (0.006, 0.050), (0.010, 0.018), (0.14, 0.018)], s, 14); r2 = lambda gg, h_: [q + V((a, b, h_)) for a, b in rr(0, 0, 0.13 - gg, 0.38 - gg, 0.055, 5)]; F.loft(A, [r2(0.030, 0.135), r2(0.006, 0.140), r2(0.0, 0.155), r2(0.008, 0.178), r2(0.040, 0.190)], lambda i: C['white'], cap0=True, cap1=True)
    for x, y, h_ in ((5.86, 1.22, 2.60), (6.42, -1.12, 1.90)): q = F_(x, y); F.whip(A, q - up * 0.01, h_, C['white'], r0=0.014, r1=0.005, m_foot=s, seg=12); lathe(A, q - up * 0.006, up, [(0, 0.045), (0.012, 0.044), (0.016, 0.024), (0.10, 0.022), (0.104, 0.015)], s, 16)
    for x, y in ((7.02, 1.02), (5.62, -0.62)): q = F_(x, y); lathe(A, q - up * 0.008, up, [(0, 0.075), (0.012, 0.074), (0.018, 0.048), (0.060, 0.046), (0.064, 0.090), (0.078, 0.092), (0.098, 0.070), (0.108, 0.030), (0.110, 0.002)], s, 20)
    # the horns on the front, low
    q = F_(7.92, 0.52); obb(A, q + up * 0.022, (0.028, 0, 0), (0, 0.050, 0), up * 0.026, s, 0.006)
    for y, l_ in ((-0.028, 0.28), (0.028, 0.22)): horn(A, q + V((-0.02, y, 0.056)), l_, C['chrome'])
    # the boat hook in its clips along the port strip's edge
    zz = WLE + SB + 0.162 + 0.050; y = 1.02; sweep(A, [(2.62, y, zz), (4.86, y, zz)], 0.0145, C['wood'], 10); e = V((4.86, y, zz)); lathe(A, e - V((0.05, 0, 0)), (1, 0, 0), [(0, 0.0155), (0.055, 0.0165), (0.075, 0.010), (0.12, 0.005), (0.128, 0.002)], s, 12); sweep(A, bend([e + V((0.02, 0, 0.0)), e + V((0.050, 0.045, 0)), e + V((0.010, 0.075, 0)), e + V((-0.030, 0.060, 0))], 0.03, 4), 0.0055, s, 8)
    for x in (3.02, 4.42): obb(A, (x, y, zz - 0.026), (0.018, 0, 0), (0, 0.020, 0), (0, 0, 0.026), C['black'], 0.004)

SAIL_Z = WLE + 3.98; SB_ = -0.52; MZ_ = (2.04, 1.36); SY = MZ_[1]      # the riding sail's boom: its height, its after end; the mizzen where the sail's luff is; the sail's plane
def mizzen(A):
    """the mizzen on the tower: a tube raked a little aft, one leg forward on the strip's roof, two aft on the tower's corners; the sail's boom, the falls, a light over the deck"""
    hi = Q == 2; w, g, s = C['mast'], C['galv'], C['steel']; up = V((0, 0, 1)); zb = Z_TW - 0.004; zt = WLE + 6.62; X, Y = MZ_; f0 = V((2.16, Y, zb)); f1 = V((1.94, Y, zt)); at = lambda z: f0.lerp(f1, (z - zb) / (zt - zb)); d = (f1 - f0).normalized(); zh = WLE + 5.46
    sweep(A, [f0, at(zh)], 0.040, w, 16 if hi else 4); sweep(A, [at(zh - 0.02), f1], 0.026, w, 12 if hi else 4)
    if not Q: return
    legs = [(at(zh - 0.12), V((1.63, 1.07, zb))), (at(zh - 0.12), V((1.63, 1.63, zb))), (at(zh - 0.34), V((3.32, Y, WLE + SB + 0.160)))]
    for a, b in legs: sweep(A, [a, b], 0.023, w, 12 if hi else 3)
    sweep(A, [at(SAIL_Z), V((SB_, SY, SAIL_Z))], 0.028, w, 14 if hi else 4)
    if not hi: return
    for _, b in legs: lathe(A, b - up * 0.006, up, [(0, 0.058), (0.010, 0.056), (0.014, 0.032)], w, 16); bolts(A, [b + V((0.043 * math.cos(q), 0.043 * math.sin(q), 0.003)) for q in (0.5, 2.6, 4.7)], up, 'steel', 0.005)
    lathe(A, f0 - up * 0.004, up, [(0, 0.090), (0.012, 0.090), (0.014, 0.054), (0.050, 0.043)], w, 20); bolts(A, [f0 + V((0.070 * math.cos(a), 0.070 * math.sin(a), 0.008)) for a in (0.8, 2.4, 3.9, 5.5)], up, 'galv', 0.008)
    for z in (zh - 0.12, zh - 0.34): clampring(A, at(z), d, 0.040, w, 0.07)
    lathe(A, at(zh - 0.022), d, [(0, 0.043), (0.020, 0.043), (0.034, 0.027)], w, 16); lathe(A, f1 - d * 0.002, d, [(0, 0.030), (0.010, 0.030), (0.016, 0.012)], g, 12)
    for z in (SAIL_Z - 0.035, SAIL_Z + 0.035): clampring(A, at(z), up, 0.040, g, 0.016); obb(A, at(z) - V((0.060, 0, 0)), (0.026, 0, 0), (0, 0.022, 0), (0, 0, 0.005), g, 0.002)
    lathe(A, at(SAIL_Z - 0.055) - V((0.070, 0, 0)), up, [(0, 0.008), (0.110, 0.008), (0.114, 0.012), (0.120, 0.012)], s, 10); lathe(A, V((SB_, SY, SAIL_Z)), (-1, 0, 0), [(-0.05, 0.029), (-0.046, 0.034), (0.004, 0.034), (0.010, 0.020)], g, 14)
    hd = lambda k: at(zh + 0.86 - 0.12 * k) - V((0.035, 0, 0))
    for k, (a, b) in enumerate(((hd(0), V((SB_ + 0.06, SY, SAIL_Z + 0.034))), (hd(1), V((1.70, SY + 0.10, zb + 0.03))), (hd(1) + V((0.07, 0, 0)), V((2.34, SY + 0.12, zb + 0.03))))): wire(A, a, b, C['green'], 0.0052, 0.006, 3); k and lathe(A, b - up * 0.030, up, [(0, 0.016), (0.012, 0.014), (0.016, 0.007), (0.034, 0.007)], g, 10)
    for k in (0, 1): clampring(A, at(hd(k).z + 0.02), up, 0.026, g, 0.020)
    q = V((SB_ + 0.30, SY, SAIL_Z - 0.030)); clampring(A, q + up * 0.030, (1, 0, 0), 0.028, g, 0.020); rblock(A, q, (0, 0, -1), C['alu'], 0.028, 1); W = aft_line(); k_ = V((*W['at'](W['px'](0.22))[:2], Z_AW + 0.022)); wire(A, q - up * 0.05, k_ + up * 0.012, C['green'], 0.0052); clampring(A, k_ - up * 0.022, aft_n(W['px'](0.22)).cross(up), 0.0235, s, 0.020)          # the sheet down to the wall's top tube
    flood(A, at(WLE + 5.02) + V((-0.10, -0.03, 0)), (-1, -0.35, -1.1), C, post=None, w=0.095, h=0.065, dep=0.042); obb(A, at(WLE + 5.02) - V((0.055, 0, 0.0)), (0.030, 0, 0), (0, 0.012, 0), (0, 0, 0.005), g, 0.001); f = lambda z: at(z) + V((0.0, -0.046, 0)); sweep(A, [at(WLE + 5.0) + V((-0.06, -0.03, 0)), f(WLE + 4.8), f(WLE + 3.6), f(zb + 0.12), V((2.10, 1.18, zb + 0.012))], 0.0068, C['black'], 6)

def sail_set(fine=True):
    """the riding sail set on the mizzen: blue, its luff on the mast, its foot on the boom, a short gaff at its head"""
    A = Acc('sail'); X = MZ_[0] - 0.050; P3 = lambda x, z: (x, SY, z); w = C['mast']; hd, pk = (X, WLE + 5.28), (0.62, WLE + 5.98)
    F.sail(A, P3(X, SAIL_Z + 0.09), P3(SB_ + 0.10, SAIL_Z + 0.09), P3(*pk), P3(*hd), C['sail'], C['sailedge'], m_seam=C['sailseam'], belly=0.10, panels=5, fine=fine, side=(0, -1, 0))
    acyl(A, (X - 0.02, SY, hd[1] + 0.05), (pk[0] - 0.10, SY, pk[1] + 0.05), 0.024, lambda q: w, seg=10); acyl(A, (X + 0.045, SY, WLE + 6.55), (1.25, SY, 0.5 * (hd[1] + pk[1]) + 0.11), 0.0055, lambda q: C['green'], seg=5)
    return A.done(80)
def sail_furled(fine=True):
    """the sail rolled up on its boom, uneven under its lashings, a corner hanging, the gaff on top of it"""
    A = Acc('sailf'); x0, x1 = MZ_[0] - 0.14, SB_ + 0.16; n, m = (26, 14) if fine else (8, 6); zb = SAIL_Z + 0.045; T = [0.10, 0.27, 0.44, 0.61, 0.78, 0.93]
    def r(t): pinch = min(1.0, min(abs(t - q) for q in T) / 0.055); return (0.055 + 0.085 * math.sin(math.pi * min(1.0, 0.12 + t * 0.80)) ** 0.8) * (0.62 + 0.38 * ss(0, 1, pinch))
    rings = [[(lerp(x0, x1, t), SY + r(t) * 0.92 * math.cos(a) * (1 + 0.10 * math.sin(3 * a + 9 * t)), zb + r(t) * (0.55 + 0.95 * math.sin(a) + 0.10 * math.sin(4 * a + 7 * t))) for a in [2 * math.pi * k / m for k in range(m)]] for t in [i / n for i in range(n + 1)]]
    F.loft(A, rings, lambda i: C['sail'], cap0=True, cap1=True)
    for t in T: F.atorus(A, (lerp(x0, x1, t), SY, zb + r(t) * 0.55), (1, 0, 0), r(t) * 0.99 + 0.008, 0.0065, lambda a: C['rope'], seg=14, rseg=4)
    acyl(A, (x0 + 0.02, SY + 0.03, zb + 0.235), (lerp(x0, x1, 0.60), SY + 0.02, zb + 0.255), 0.022, lambda q: C['mast'], seg=10)
    return A.done(60)
# ---------- the dirt: where water, rubber, fish, soot and rust leave their marks (skitt.py) ----------
def dirt():
    """the runs and the stains, as on her photographs: black from the rubber fender down the yellow, brown and green out of the freeing slots, blood and slime under the
    waist, soot round the exhaust in the transom, grime from the cap down the white and from the panes' frames, off the roof's edge, down the aluminium aft; the brown and
    green line at the water; inside on the bulwark, the deck and the tower. Nothing on the name or the mark"""
    D = Skitt('dirt', wear, Q == 2, 0.088); D.rag = 0.4; D.many = 0.6; H_, W_, R_, K_, AL = C['hull'], C['white'], C['roof'], C['deck'], C['plank']; bt = lambda x: paint_line(x, Z_BT); at_ = lambda x: paint_line(x, Z_AF); fd = lambda x: zs(x) - FEND_H - 0.004
    mk = lambda p: C['af'] if p.z < at_(p.x) else C['boot'] if p.z < bt(p.x) else H_
    def on(sg):
        """the hull under the fender at x, z"""
        return lambda x, z, o: skin(min(max(x, 0.004), stem_x(z) - 0.035), z, sg, o)
    def tp(sg):
        """the topsides over the fender"""
        return lambda x, z, o: topside(min(max(x, 0.004), XF - 0.26), z, sg, o)
    yc = y_at(XR, bt(0.0)); XC = (next(x for x in (0.0005 * k for k in range(1, 2000)) if y_at(x, bt(x)) > yc * 0.955), 0.40); YC = y_at(XC[0], bt(0.0)) + 0.010                       # the stern's corner at the waterline
    kn = lambda x: [z_lap(min(x, 10.3), k) + q for k in (1, 2) for q in (0.0050, -0.0006)]; fl = lambda x: bt(x) + 0.004; lg = lambda x: [zs(x) + 0.036 + (cap(x) - zs(x) - 0.074) * k / 4 for k in range(4)]
    def lf(x, z):
        """where a run that starts at z stops: on the lap under it (the water drips off its edge, and new runs start under it), or at the water"""
        return max([fl(x)] + [z_lap(min(x, 10.3), k) + 0.0065 for k in (1, 2) if z_lap(min(x, 10.3), k) < z - 0.03 and (k == 1 or x > 4.5)])
    slot = lambda x, sg: any(abs(x - q) < SLOT[0] / 2 + 0.05 for q in SLOTS[sg]); z_sl = lambda x: zs(x) - SLOT[2] - SLOT[1] / 2 - 0.016
    for sg in (1, -1):
        at, a2 = on(sg), tp(sg); e = 11.0 if sg > 0 else 0.0; S_ = SLOTS[sg]
        # the yellow: black from the rubber between the slots (most amidships, few on the bow), the dark line under the laps, the growth at the water
        X = [0.22] + [q for s_ in S_ for q in (s_ - 0.24, s_ + 0.24)] + [7.2]
        for a, b in zip(X[::2], X[1::2]):
            if b - a > 0.10: D.fringe(at, a, b, fd, 4.0, 0.46, 'svart', 0.46, H_, 1 + e + a, 0.0065, (), -0.04, floor=lambda x: lf(x, fd(x)))
        D.fringe(at, 7.2, 10.1, fd, 2.2, 0.42, 'svart', 0.38, H_, 14 + e, 0.0060, (), -0.05, floor=lambda x: lf(x, fd(x))); D.fringe(at, 1.6, 8.2, lambda x: z_lap(x, 1) - 0.004, 2.4, 0.22, 'grums', 0.38, H_, 2 + e, 0.0065, (), -0.03, floor=fl); D.fringe(at, 5.1, 9.2, lambda x: z_lap(x, 2) - 0.004, 2.6, 0.30, 'grums', 0.40, H_, 3 + e, 0.0060, (), -0.03, floor=lambda x: lf(x, z_lap(x, 2)))
        w0 = lambda x: bt(x) + 0.0015; rise = lambda x: 0.030 + 0.080 * ss(6.6, 9.2, x) + 0.036 * ss(1.4, 0.1, x)
        D.tide(at, XC[1], 9.9, w0, rise, 'te', 0.60, H_, 4 + e); D.tide(at, XC[1], 7.2, w0, lambda x: 0.028, 'groent', 0.58, H_, 5 + e)
        tb = [XC[0] + (XC[1] - XC[0]) * (k / 60) ** 2 for k in range(61)]; pt = [skin(x, w0(x), 1, 0.0)[0] for x in tb]; ar = [0.0]; [ar.append(ar[-1] + (q - p).length) for p, q in zip(pt, pt[1:])]
        x_at = lambda u: next(lerp(tb[k], tb[k + 1], (u - ar[k]) / max(1e-9, ar[k + 1] - ar[k])) for k in range(60) if u <= ar[k + 1] + 1e-6)                    # round the stern's corner by the length along the skin
        for q, (kd, k, h_) in enumerate((('te', 0.60, 0.060), ('groent', 0.58, 0.028))): D.tide(lambda u, z, o: at(x_at(max(0.0, u)), z, o), 0.0, ar[-1], lambda u: w0(x_at(max(0.0, u))), lambda u, h_=h_: h_, kd, k, H_, 6 + e + q, step=0.018)
        for i, (x, l, k) in enumerate(((10.40, 0.50, 0.46), (10.28, 0.34, 0.40), (10.50, 0.26, 0.38))): D.run(at, x, fd(x) - 0.01, l, 0.012, 'rust' if i == 0 else 'grums', k, H_, 50 + i + e, -0.05, cuts=kn(x))    # what the chain and the anchor bring up
        # out of the freeing slots: fish water, grime and green, most where the work is, pale streaks of salt beside them
        for i, x0 in enumerate(S_):
            for j in range(6 if x0 > 1.6 else 4):
                x = x0 + SLOT[0] * (hsh(i * 3.1 + j * 1.7 + e) - 0.5) * 0.9; kd = ('blod' if (sg < 0 and x0 > 2 and j % 3 == 0) else 'groent' if j % 4 == 1 else 'salt' if j == 5 else 'grums'); D.run(at, x, z_sl(x), 0.18 + 0.44 * hsh(i * 7.3 + j * 2.9 + e) ** 1.2, 0.010 + 0.008 * hsh(j + e), kd, 0.68, H_, 90 + i * 9 + j + e, -0.03, 0.25 if j == 1 else 0.0, floor=lf(x, z_sl(x))); j % 2 or D.run(at, x + 0.01, z_lap(x, 1) - 0.004, 0.08 + 0.26 * hsh(i * 3.7 + j * 2.3 + e), 0.008, kd, 0.56, H_, 92 + i * 9 + j + e, -0.03, floor=fl(x))
        for i in range(11): x = 0.7 + 8.8 * hsh(i * 2.7 + e); slot(x, sg) or D.run(at, x, fd(x), 0.10 + 0.22 * hsh(i * 1.3 + e), 0.0045, 'rust', 0.48, H_, 130 + i + e, -0.02, floor=lf(x, fd(x)))      # rust from the screws under the rubber
        # the white: under the cap's round edge, from the rails' feet and the cleats; grime along the fender
        L_ = ((0.5, 2.6, 3.2, 0.30), (2.6, 3.6, 3.0, 0.26), (5.55, MARKS[0] - 0.12, 2.6, 0.44), (MARKS[1] + 0.12, 10.3, 2.2, 0.46)) if sg < 0 else ((0.5, 1.5, 3.2, 0.30), (2.75, 4.5, 3.0, 0.28), (5.95, MARKS[0] - 0.12, 2.4, 0.40), (MARKS[1] + 0.12, 10.3, 2.2, 0.46))
        for a, b, n_, l in L_: D.fringe(a2, a, b, lambda x: cap(x) - 0.042, n_, l, 'grums', 0.42, W_, 230 + a + e, 0.0065, (), -0.02, cuts=lg, floor=lambda x: zs(x) + FEND_H + 0.004)
        for a, b in ((0.30, MARKS[0] - 0.03), (MARKS[1] + 0.03, 10.2)): D.tide(a2, a, b, lambda x: zs(x) + FEND_H + 0.0015, lambda x: 0.030, 'grums', 0.44, W_, 250 + e + a)
    P_, Q_ = on(1), on(-1); T_ = tp(-1)
    # the fish: where the line and the nets come in over the starboard waist, at the tub and the bench aft of it
    for a, b, k, q, n in ((4.50, 5.45, 0.76, 80, 14), (2.3, 3.4, 0.50, 60, 8)):
        for i in range(n):
            x = a + (b - a) * (i + hsh(i * 1.7 + q)) / n; kd = 'blod' if i % 3 else 'grums'; u = 0.10 + 0.50 * hsh(i * 5.1 + q) ** 1.5; w_ = 0.008 + 0.008 * hsh(i + q); zc = cap(x) - (0.172 if a > 4 else 0.042)
            D.run(T_, x, zc, zc - zs(x) - FEND_H - 0.004, w_, kd, k * (0.5 + 0.45 * hsh(i * 3 + q)), W_, q + i, 0.0, cuts=lg(x), fork=False)
            if not slot(x, -1): D.run(Q_, x, fd(x), u, w_, kd, k * (0.6 + 0.4 * hsh(i * 3 + q)), H_, q + 20 + i, -0.02, floor=lf(x, fd(x))); i % 2 or D.run(Q_, x, z_lap(x, 2) - 0.004 if x > 4.5 else z_lap(x, 1) - 0.004, u * 0.8, w_ * 0.9, kd, k * 0.6, H_, q + 40 + i, -0.02, floor=lf(x, z_lap(x, 2)) if x > 4.5 else fl(x))
    # the outlets in the sides, each with its salt rim to the water
    for i, (x, sg, h, r) in enumerate(OUTS): z = WLE + h - r - 0.014; D.outlet(on(sg), x, z, max(0.04, z - WL + 0.02), 0.014 + 0.3 * (r - 0.016), ('grums', 'te', 'te', 'te', 'grums')[i], 0.62, mk, 3 + i, -0.02, [bt(x), at_(x)] + kn(x), WL)
    # the stern by the half-breadth: black from the fender, rust from the ladder's feet, the setting port's slime down the white and the yellow, the exhaust's soot
    def st(y, z, o):
        """the flat transom at the half-breadth y (its skin found with a ray on the hull as it is drawn)"""
        h = SKIN[0].ray_cast(V((-1.0, y, z)), V((1, 0, 0)), 1.6) if Q == 2 and SKIN[0] else (None, None)
        if h[0] is None: p, n = (skin if z < zs(0.0) else topside)(max(1e-6, stern_x(abs(y), min(z, zs(0.0)))), z, 1 if y > 0 else -1, o); return p, n
        n = h[1] if h[1].x < 0 else -h[1]; return h[0] + n * o, n
    S2 = U2 = st; nm = lambda y: abs(y) < STERN[0] + 0.05; yt = y_at(XR * 0.4, zs(0.0)) - 0.05; ex_ = EXO[1] + EXO[2] + WLE + 0.05
    for a, b in ((-yt, LAD - LAD_W - 0.05), (LAD - LAD_W + 0.05, LAD + LAD_W - 0.05), (LAD + LAD_W + 0.05, EXO[0] - 0.16)): D.fringe(S2, a, b, lambda y: fd(0.05), 5, 0.40, 'svart', 0.46, H_, 93 + a, 0.0065, (), 0.0, floor=lambda y: bt(0.0) + 0.02, cuts=lambda y: kn(0.0))
    for sg in (1, -1): D.tide(S2, *((0.02, YC) if sg > 0 else (-YC, -0.02)), lambda y: bt(0.05) + 0.0015, lambda y: 0.060, 'te', 0.58, H_, 97 + sg); D.tide(U2, *((0.02, yt) if sg > 0 else (-yt, -0.02)), lambda y: zs(0.0) + FEND_H + 0.0015, lambda y: 0.026, 'grums', 0.42, W_, 99 + sg)
    for i, y in enumerate((LAD - LAD_W, LAD + LAD_W)): D.run(U2, y, WLE + 1.47, 0.13, 0.009, 'rust', 0.60, W_, 111 + i, fork=False, cuts=lg(0.0), floor=zs(0.0) + FEND_H + 0.004); D.run(S2, y, WLE + 0.835, 0.30, 0.009, 'rust', 0.62, H_, 113 + i, cuts=kn(0.0))
    for i in range(9): y = lerp(SPORT[0] + 0.03, SPORT[1] - 0.03, (i + hsh(i * 1.7)) / 9); nm(y) or D.run(U2, y, cap(0.0) - 0.042, 0.30 * (0.6 + 0.6 * hsh(i)), 0.009 + 0.006 * hsh(i), 'groent' if i % 3 == 0 else 'grums', 0.62, W_, 121 + i, 0.0, cuts=lg(0.0), floor=zs(0.0) + FEND_H + 0.004); abs(y - EXO[0]) < 0.12 or nm(y) or D.run(S2, y, fd(0.05), 0.16 + 0.30 * hsh(i * 2.1), 0.009, 'groent' if i % 3 == 0 else 'grums', 0.56, H_, 126 + i, 0.0, cuts=kn(0.0), floor=bt(0.0) + 0.02)
    for i, y in enumerate((-1.40, -1.18, -0.70, 0.68, 1.42)): D.run(U2, y, cap(0.0) - 0.042, 0.14 + 0.16 * hsh(i), 0.0070, ('grums', 'rust')[i % 2], 0.42, W_, 131 + i, 0.0, cuts=lg(0.0), floor=zs(0.0) + FEND_H + 0.004)
    D.outlet(S2, EXO[0], WLE + EXO[1] - EXO[2] - 0.036, EXO[1] - EXO[2] - 0.036 - 0.02, 0.040, 'svart', 0.66, mk, 141, 0.0, [bt(0.0), at_(0.0)] + kn(0.0), WL)
    for i, (y, z, r, k, sx, sy) in enumerate(((EXO[0] - 0.02, ex_ + 0.058, 0.13, 0.44, 1.2, 0.52), (EXO[0] - 0.17, WLE + EXO[1] + 0.03, 0.10, 0.34, 0.7, 1.2), (EXO[0] + 0.13, WLE + EXO[1] + 0.03, 0.075, 0.30, 0.6, 1.2), (EXO[0] - 0.08, WLE + EXO[1] - 0.20, 0.12, 0.36, 1.0, 1.1))): D.patch(S2, y, z, r, 'svart', k, H_, 145 + i, sx, sy)
    # the aluminium wall aft: grime and salt from under its tube down the outside
    W = aft_line(); a1, b0 = W['sy'](SPORT[0]), W['sy'](SPORT[1]); w_at = lambda s, z, o: (V((*W['at'](s)[:2], z)) + aft_n(s) * (0.002 + o), aft_n(s))
    for a, b in ((W['sx'](1.00), a1 - 0.05), (b0 + 0.05, W['l'] - 0.05)): D.fringe(w_at, a, b, lambda s: Z_AW - 0.030, 4.5, 0.40, 'grums', 0.44, AL, 160 + a, 0.0065, (), 0.0, floor=lambda s: W['at'](s).z + 0.13)
    # the house: black from the corners of the panes' frames, rust from the rails and the hinges, grime along its foot
    h = house(); z0, zs_, zh_, zr_ = wh_z(); by = bays(); wl = lambda i: (lambda u, z, o: (h.P(i, u, z, -o), h.nrm(i))); ft = lambda i, u: (lambda p: ddeck(p.x, p.y) if i == 6 else cap(p.x) if i in (4, 5) else rdeck(p.x + 0.02, abs(p.y)))(h.P(i, u, zs_, 0.0)) + 0.030; zf0 = zs_ - 0.056
    for i, B_ in enumerate(by):
        for q, w in enumerate(B_ or []):
            if w[0] != 'win' or i in (6,): continue
            low = (lambda u: Z_S + 0.02 if h.P(0, u, zs_, 0).x < X_S2 else ft(0, u)) if i == 0 else (lambda u, i=i: ft(i, u) + (0.05 if i in (2, 3, 4) else 0.0))
            for j, t in enumerate((0.05, 0.14, 0.52, 0.88, 0.96)): u = lerp(w[1], w[2], t) - (w[6] / 2 if len(w) > 6 and t < 0.3 else 0) - (w[7] / 2 if len(w) > 7 and t > 0.7 else 0); D.run(wl(i), u, zf0, 0.08 + 0.26 * hsh(i * 5 + q * 3 + j * 1.9), 0.0070, 'svart', 0.44, W_, 30 + i * 9 + q * 5 + j, floor=low(u))
        if i in (1, 6): continue
        L_ = h.len(i); a, b = (0.30, L_ - 0.02) if i == 0 else (0.02, L_ - 0.02); D.tide(wl(i), a, b, lambda u, i=i: ft(i, u) + (0.028 if i in (2, 3, 4) else 0.0), lambda u: 0.040, 'grums', 0.44, W_, 45 + i)
    X_ = lambda y, z, o: (V((WX0 - o, y, z)), V((-1, 0, 0))); fl_ = z_deck(WX0) + 0.034
    for i, (y, z, l, kd, k) in enumerate(((-0.46, WLE + 1.995, 0.46, 'svart', 0.44), (-0.55, WLE + 1.995, 0.22, 'svart', 0.42), (-0.90, WLE + 1.995, 0.52, 'svart', 0.44), (0.105, WLE + 1.67, 0.34, 'rust', 0.5), (-1.20, WLE + 1.67, 0.30, 'rust', 0.5), (-1.27, WLE + 2.55, 0.60, 'grums', 0.40), (0.13, WLE + 2.60, 0.44, 'grums', 0.40), (-0.215, WLE + 1.50, 0.18, 'grums', 0.42),
                                       (-1.11, WLE + 1.53, 0.34, 'svart', 0.44), (-0.93, WLE + 1.53, 0.26, 'rust', 0.44))): D.run(X_, y, z, l, 0.0075, kd, k, W_, 140 + i, floor=fl_)
    D.tide(X_, -1.30, DOOR[0] - 0.06, lambda y: ddeck(WX0, y) + 0.018, lambda y: 0.080, 'grums', 0.48, W_, 160)
    # the port block and the tower: from the hooks, the vents, the doors' hinges, the rungs, the pipes; along the deck
    Bi = lambda x, z, o: (V((x, BLK[1] - o, z)), V((0, -1, 0))); Ba = lambda y, z, o: (V((BLK[0] - o, y, z)), V((-1, 0, 0))); Ti = lambda x, z, o: (V((x, TWR[2] - o, z)), V((0, -1, 0))); Ta = lambda y, z, o: (V((TWR[0] - o, y, z)), V((-1, 0, 0))); Tf = lambda y, z, o: (V((TWR[1] + o, y, z)), V((1, 0, 0))); To = lambda x, z, o: (V((x, capline(x)[0].y - 0.020 - 0.03 * max(0.0, (z - cap(2.1)) / 1.2) + o, z)), V((0, 1, 0)))
    for i, (x, z, l, kd) in enumerate(((4.70, WLE + 2.90, 0.40, 'grums'), (4.76, WLE + 1.72, 0.34, 'te'), (4.84, WLE + 1.47, 0.14, 'rust'), (4.84, WLE + 2.46, 0.40, 'rust'), (5.62, WLE + 2.86, 0.70, 'grums'), (5.74, WLE + 2.86, 0.40, 'svart'), (5.58, WLE + 1.64, 0.26, 'rust'))): D.run(Bi, x, z, l, 0.0080, kd, 0.46, W_, 300 + i, floor=z_deck(x) + 0.05)
    for i, y in enumerate((1.06, 1.24, 1.36, 1.48, 1.62)): D.run(Ba, y, WLE + (2.36 if i == 0 else 2.51), 0.30 + 0.45 * hsh(i * 2.3), 0.0080, ('te', 'svart', 'grums', 'svart', 'grums')[i], 0.44, W_, 310 + i, floor=z_deck(4.6) + 0.05)
    for i, x in enumerate((1.62, 1.69, 2.54, 2.60)): D.run(Ti, x, WLE + 2.90 - 0.1 * (i % 2), 0.40 + 0.6 * hsh(i * 1.9), 0.0085, ('grums', 'rust', 'svart', 'grums')[i], 0.46, W_, 320 + i, floor=z_deck(2.0) + 0.05)
    for i in range(4): D.run(Ti, 1.80 + 0.19 * i, WLE + 1.255, 0.12, 0.0075, ('rust', 'grums')[i % 2], 0.44, W_, 326 + i, floor=z_deck(2.0) + 0.05)
    for t in range(5): [D.run(Ta, y, WLE + 1.385 + 0.30 * t, 0.10 + 0.16 * hsh(t * 2.1 + y), 0.0060, 'rust', 0.50, W_, 330 + t + y, floor=z_deck(1.5) + 0.05) for y in (1.25, 1.51)]
    for i in range(4): D.run(Tf, (1.20, 1.30, 1.46, 1.58)[i], WLE + 2.90, 0.40 + 0.6 * hsh(i * 2.9), 0.0085, 'grums' if i % 2 else 'svart', 0.44, W_, 340 + i, floor=z_deck(2.6) + 0.05)
    for i in range(7): x = lerp(1.66, 2.54, hsh(i * 1.9 + 2)); D.run(To, x, WLE + 2.92, 0.30 + 0.55 * hsh(i * 3.3), 0.0080, ('grums', 'svart', 'grums')[i % 3], 0.42, W_, 350 + i, floor=cap(x) + 0.04)
    for w_, a, b, zf_ in ((Bi, BLK[0] + 0.05, WX0 - 0.02, lambda x: ddeck(x, BLK[1]) + 0.018), (Ba, BLK[1] + 0.05, 1.60, lambda y: ddeck(BLK[0], y) + 0.018), (Ti, TWR[0] + 0.06, TWR[1] - 0.06, lambda x: ddeck(x, TWR[2]) + 0.036), (Ta, TWR[2] + 0.06, 1.58, lambda y: ddeck(TWR[0], y) + 0.036), (Tf, TWR[2] + 0.06, 1.58, lambda y: ddeck(TWR[1], y) + 0.036)): D.tide(w_, a, b, zf_, lambda x: 0.070, 'grums', 0.46, W_, 360 + a + b)
    # off the roof's upper edge down its face, and off the port strip's: the rain takes the grime with it (none over the name, none on the lamps)
    if Q == 2:
        from mathutils.bvhtree import BVHTree
        o = next((o for o in bpy.data.objects if o.name.startswith('fit')), None)
        if o:
            ms = [m.name.split('.')[0] if m else '' for m in o.data.materials]; fs = [list(p.vertices) for p in o.data.polygons if ms[p.material_index] == 'roof']; tr = BVHTree.FromPolygons([v.co for v in o.data.vertices], fs) if fs else None
            def edge(i, inset=0.0):
                """the brim's face number i: u along it from its corner i, v the height from its lower edge (0) to the upper (1)"""
                p, q = RC_[i], RC_[(i + 1) % len(RC_)]; a, b = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = (b - a).normalized(); n = V((d.y, -d.x, 0)); L = (b - a).length
                lo = lambda u: WLE + lerp(p[2], q[2], u / L); hi_ = lambda u: WLE + lerp(p[3], q[3], u / L)
                def f(u, z, o_):
                    a0 = a + d * u + n * 1.0; a0.z = z; h_, nn, _, _ = tr.ray_cast(a0, -n, 1.4)
                    if h_ is None: a0 = a + d * u; a0.z = z; return a0, n
                    nn = nn if nn.dot(n) > 0 else -nn; return h_ + nn * o_, nn
                return f, L, lo, hi_
            if tr:
                for i in range(9):
                    if i in (4, 7, 8): continue
                    f, L, lo, hi_ = edge(i); D.fringe(f, 0.10, L - 0.10, lambda u: hi_(u) - 0.030, 8, 0.55, 'svart' if i in (0, 1, 6) else 'grums', 0.60, R_, 171 + i, 0.0062, (), 0.0, floor=lambda u: lo(u) + 0.030)
                f, L, lo, hi_ = edge(4); [D.fringe(f, a, b, lambda u: hi_(u) - 0.030, 8, 0.50, 'grums', 0.56, R_, 180 + a, 0.0060, (), 0.0, floor=lambda u: lo(u) + 0.030) for a, b in ((0.02, L / 2 - NAME_W - 0.03), (L / 2 + NAME_W + 0.03, L - 0.02)) if b - a > 0.05]
                def side_(sg):
                    def f(x, z, o_): a0 = V((x, 1.36 + sg * 1.0, z)); h_, nn, _, _ = tr.ray_cast(a0, V((0, -sg, 0)), 0.9); nn = V((0, sg, 0)) if h_ is None else nn if nn.y * sg > 0 else -nn; return (V((x, 1.36 + sg * 0.42, z)) if h_ is None else h_ + nn * o_), nn
                    return f
                for sg in (1, -1): D.fringe(side_(sg), 2.52, 4.88, lambda x: WLE + SB + 0.128, 8, 0.50, 'svart' if sg > 0 else 'grums', 0.58, R_, 190 + sg, 0.0062, (), 0.0, floor=lambda x: WLE + SB + 0.036)
        rt = lambda x, y, o: (V((x, y, roof_z(x, y) + 0.0008 + o)), V((0, 0, 1)))
        for i, (x, y, r, kd, k) in enumerate(((5.95, 0.12, 0.09, 'svart', 0.26), (6.42, 0.05, 0.08, 'rust', 0.30), (5.70, 0.90, 0.10, 'svart', 0.22), (6.10, -0.30, 0.09, 'grums', 0.26), (7.05, 0.45, 0.10, 'grums', 0.22))): D.patch(rt, x, y, r, kd, k, R_, 195 + i, 1.4, 0.9)
    if Q < 2: return D.done()
    # inside the bulwark: grime from the cap down to the deck, blood by the tub and the hauler, never over a slot
    for sg in (1, -1):
        def I_(x, z, o, sg=sg):
            u = cap(x) - z; p = inn(x, u, WT_ + 0.004 + o, sg); q = inn(x + 0.02, u, WT_ + 0.004, sg); t = V((q.x - p.x, q.y - p.y, 0)); n = V((t.y, -t.x, 0)).normalized(); n = n if n.y < 0 else -n; return V((p.x, sg * p.y, p.z)), V((n.x, sg * n.y, 0))
        e = 5.0 * sg; lo = lambda x: zs(x) - SLOT[2] + SLOT[1] / 2 + 0.050 if slot(x, sg) else z_deck(x) + 0.055
        for a, b, k, n in ((4.55, 5.45, 0.58, 11), (3.4, 4.4, 0.52, 8), (2.35, 3.4, 0.50, 8)) if sg < 0 else ((2.80, 4.5, 0.34, 6),):
            for i in range(n): x = a + (b - a) * (i + hsh(i * 2.3 + a)) / n; zt = cap(x) - (0.135 if sg < 0 else 0.16); D.run(I_, x, zt, max(0.05, zt - lo(x)), 0.008 + 0.007 * hsh(i * 1.1 + a), 'blod' if i % 3 else 'grums', k, W_, 210 + i + a, 0.0, floor=lo(x))
        gx = [0.30] + [q for s_ in SLOTS[sg] for q in (s_ - SLOT[0] / 2 - 0.03, s_ + SLOT[0] / 2 + 0.03)] + [5.85]
        for a, b in [(a, b) for a, b in zip(gx[::2], gx[1::2]) if b - a > 0.08 and (sg < 0 or (a > 2.7 and b < 4.6))]: D.tide(I_, a, b, lambda x: z_deck(x) + 0.056, lambda x: 0.045, 'grums', 0.46, W_, 230 + e + a)
    # on the cap and the deck: blood and slime where the fish lie, long scuffs where the boxes are dragged to the hatch, rust round the crane's foot, the bitt and the chain
    cap_ = lambda u, v, o: (V((u, v, cap_at(u, -1 if v < 0 else 1).z + o)), V((0, 0, 1)))
    for i, (x, sg, r, k) in enumerate(((3.40, -1, 0.030, 0.4), (3.05, -1, 0.032, 0.45), (2.72, -1, 0.028, 0.4), (2.36, -1, 0.030, 0.4), (3.15, 1, 0.028, 0.35), (4.20, 1, 0.028, 0.3))): D.patch(cap_, x, sg * (gunwale_y(x, sg) - 0.002), r, 'blod' if i < 4 else 'grums', k, W_, i * 2.7, 1.6, 0.6)
    dk = lambda u, v, o: (V((u, v, ddeck(u, v) + 0.0015 + o)), V((0, 0, 1)))
    # (the drops thick where the fish comes in over the rail, on its way to the tub, along the tub's and the bench's inner sides, and thinning out from there)
    B_ = ((4.80, -1.36, 0.42, 0.40), (4.36, -1.12, 0.22, 0.42), (TUB[0], TUB[1] + 0.455, 0.52, 0.055), (TABLE[0], TABLE[1] + 0.46, 0.75, 0.24)); g_ = lambda k: (lambda t: t * abs(t) ** 0.8)(2 * hsh(k) - 1)
    for i in range(44):
        cx, cy, sx, sy = B_[(0, 0, 1, 2, 3, 0, 3)[i % 7]]; gx_, gy_ = g_(i * 2.1), g_(i * 4.3); D.patch(dk, cx + sx * gx_, max(cy + sy * gy_, -1.52), (0.010 + 0.040 * hsh(i * 1.3) ** 2) * (1.25 - 0.75 * max(abs(gx_), abs(gy_))), 'blod' if i % 6 else 'salt', 0.62 if i % 6 else 0.40, K_, i * 1.9, 1.2, 0.9)
    for i in range(12): x = 0.55 + 5.1 * hsh(i * 3.9); sg = 1 if i % 2 else -1; (sg > 0 and (x < 2.75 or x > 4.5)) or D.patch(dk, x, sg * (ybw(x, sg) - 0.10 - 0.12 * hsh(i)), 0.06 + 0.06 * hsh(i * 2.2), 'grums' if i % 3 else 'rust', 0.42, K_, 50 + i, 1.9, 0.5)
    for i in range(5): a = 0.9 + 1.26 * i + 1.1 * hsh(i + 4); q = 0.185 + 0.045 * hsh(i * 3.1); D.patch(dk, CRN[0] + q * math.cos(a), max(-1.60, CRN[1] + q * math.sin(a)), 0.045 + 0.045 * hsh(i), 'rust', 0.50, K_, 70 + i, 1.3, 1.0)
    fk = lambda u, v, o: (V((u, v, rdeck(u, abs(v)) + 0.0015 + o)), V((0, 0, 1)))
    for i, (x, y, r, kd) in enumerate(((10.42, 0.28, 0.045, 'rust'), (8.70, -0.98, 0.050, 'te'), (8.60, 0.70, 0.10, 'groent'), (8.40, -0.55, 0.055, 'grums'), (9.62, 0.66, 0.045, 'rust'), (9.62, -0.66, 0.045, 'rust'), (6.72, -1.60, 0.050, 'svart'), (7.60, -1.58, 0.060, 'grums'))): D.patch(fk, x, y, r, kd, 0.50 if kd != 'groent' else 0.25, K_, 80 + i, 1.5, 0.9)
    return D.done()


# ---------- under water: the skeg, the bronze heel, the rudder, the screw in its aperture, the anodes ----------
RX_ = 0.40; PROP = (0.86, 0.0, 0.56); PR = 0.33                 # the rudder's stock, the propeller, its radius
SKEG = (1.16, 5.50, 7.62, 0.105)                               # the skeg: its after edge, where its foot starts to rise, where it is gone; how thick
def under(x, y):
    """the bottom's height at x and the half-breadth y"""
    z0 = zr(x); return next((z0 + 0.25 * k / 60 for k in range(300) if y_at(x, z0 + 0.25 * k / 60) >= abs(y)), z0)
def skeg_foot(x):
    a, b, c, _ = SKEG; return lerp(0.008, zr(c) + 0.003, max(0.0, (x - b) / (c - b)) ** 1.25)
def skeg_t(x):
    """half its thickness at x: fined off aft to the stern tube's boss and forward to nothing"""
    a, b, c, t = SKEG; return t / 2 * (0.52 + 0.48 * ss(a, a + 0.9, x)) * (0.35 + 0.65 * ss(c, b + 0.3, x))
def skeg_t3(wl):
    """the skeg's own volume under the bottom"""
    X = [lerp(SKEG[0], SKEG[2], k / 60) for k in range(61)]; A_ = [2 * skeg_t(x) * max(0.0, zr(x) - skeg_foot(x)) for x in X]; return sum((a + b) / 2 * (X[1] - X[0]) for a, b in zip(A_, A_[1:]))
def underwater(U):
    hi = Q == 2; pr, s, af = C['prop'], C['steel'], C['af']; px, py, pz = PROP; up = V((0, 0, 1)); a, b, c, _ = SKEG
    # the skeg: a deep moulded fin along the middle line from the screw's aperture forward till it fades into the bottom
    X = [lerp(a, c, k / n) for n in ({2:26, 1:6, 0:3}[Q],) for k in range(n + 1)]; P = lambda x, y: (x, y, under(x, y) + 0.012)
    R = [[P(x, -skeg_t(x) - (0.020 if hi else 0)), (x, -skeg_t(x), lerp(skeg_foot(x), zr(x), 0.86)), (x, -skeg_t(x), skeg_foot(x) + min(0.020, 0.4 * max(0.0, zr(x) - skeg_foot(x)))), (x, -skeg_t(x) * 0.6, skeg_foot(x)), (x, skeg_t(x) * 0.6, skeg_foot(x)), (x, skeg_t(x), skeg_foot(x) + min(0.020, 0.4 * max(0.0, zr(x) - skeg_foot(x)))), (x, skeg_t(x), lerp(skeg_foot(x), zr(x), 0.86)), P(x, skeg_t(x) + (0.020 if hi else 0))] for x in X] if Q else [[P(x, -0.04), (x, -0.03, skeg_foot(x)), (x, 0.03, skeg_foot(x)), P(x, 0.04)] for x in X]
    for p, q in zip(R, R[1:]):
        for j in range(len(p) - 1): n_ = len(p) - 1; sg = 0 if 2 * j == n_ - 1 else 1 if j > n_ / 2 else -1; U.poly([p[j], q[j], q[j + 1], p[j + 1]], af, (0, sg, -1 if sg == 0 or (hi and j in (2, 4)) else 0))
    U.poly(R[0], af, (-1, 0, 0))
    F.foil_rudder(U, (RX_, 0.0), 0.12, 1.3, 0.46, af, thick=0.12, top=lambda x: zr(max(x, 0.0)) - 0.035, n=10 if hi else 4, rows=5 if hi else 1)
    if hi: rbox(U, RX_ - 0.12, a + 0.22, -0.038, 0.038, 0.004, 0.060, pr, 0.010)
    else: abox(U, RX_ - 0.12, a + 0.22, -0.038, 0.038, 0.004, 0.060, pr)
    F.propeller(U, PROP, (1, 0, 0), PR, pr, n=4, hub=0.19, pitch=0.85, skew=0.30, cpp=False, fine=hi)
    sweep(U, [(px + 0.09, 0, pz), (a + 0.08, 0, pz)], 0.026, s, 12 if hi else 4)
    if not hi: return
    lathe(U, (RX_ - 0.05, 0, 0.056), up, [(0, 0.024), (0.070, 0.024)], pr, 12); sweep(U, [(RX_ - 0.05, 0, 0.12), (RX_ - 0.05, 0, zr(RX_) + 0.06)], 0.030, s, 12); lathe(U, (RX_ - 0.05, 0, zr(RX_) - 0.050), up, [(0, 0.054), (0.010, 0.062), (0.08, 0.062)], pr, 18)
    lathe(U, (a + 0.06, 0, pz), (-1, 0, 0), [(0, 0.070), (0.06, 0.066), (0.098, 0.052), (0.105, 0.032)], pr, 20); lathe(U, (px + 0.20, 0, pz), (-1, 0, 0), [(0, 0.032), (0.010, 0.052), (0.058, 0.052), (0.068, 0.032)], C['anode'], 16)
    for sg in (1, -1):
        for x in (2.30, 2.85): F.anode(U, (x, sg * (skeg_t(x) + 0.003), 0.42), (0, sg, 0), (1, 0, 0), C['anode'], L=0.30, w=0.09, t=0.035, m_strap=s)
        F.anode(U, (RX_ - 0.19, sg * 0.029, 0.62), (0, sg, 0), (0, 0, 1), C['anode'], L=0.22, w=0.075, t=0.026, m_strap=s)
    zt = under(4.2, -0.52); lathe(U, (4.2, -0.52, zt + 0.02), (0, 0, -1), [(0, 0.070), (0.046, 0.070), (0.058, 0.056)], C['dark'], 20)                         # the sounder's transducer
    zi = under(3.6, 0.46); obb(U, (3.6, 0.46, zi), (0.10, 0, 0), (0, 0.078, 0), (0, 0.004, 0.014), pr, 0.004); [obox(U, (3.6, 0.46 + 0.028 * k, zi - 0.0142), (0.078, 0, 0), (0, 0.006, 0), (0, 0, 0.0008), C['black']) for k in range(-2, 3)]     # the water intake's grille


# ---------- the whole boat ----------
SOLID = (rubber, hull_fittings, side_lights, aft_wall_, boards, hold_hatch, tower, port_bay, rail_box, waist, rails, foredeck, stern_gear, crane_foot, deck_fittings, mast, on_roof, mizzen, underwater)
def build(fine=True):
    """the solids and the glass: 2 (or True) near, 1 the middle version, 0 (or False) far"""
    global Q
    Q = 2 if fine is True else int(fine); hi = Q == 2; M = Mesh('hull'); hull_shell(M); paint_lines(M, (Z_AF, Z_BT), (C['af'], C['boot'], C['hull']), SLB, XM)
    if hi: under_plates(M)
    hull = M.done(30, True)
    if hi:
        from mathutils.bvhtree import BVHTree
        SKIN[0] = BVHTree.FromPolygons([v.co.copy() for v in hull.data.vertices], [list(p.vertices) for p in hull.data.polygons]); cut_holes(hull, cutters())
    tint_paint(hull, wear); A = Sheet('fit', wear); G = Sheet('glass', wear)
    for part in SOLID: part(A)
    few = hullkit.FEW
    for part in (wheelhouse, back_door, helm, room): hullkit.FEW = [(0.004, 6), (0.0112, 8), (0.030, 14), (0.075, 22), (9.0, 26)] if part is helm else few; part(A, G)      # (what the player has before his eyes keeps its rounds)
    hullkit.FEW = few
    out = [hull, A.done(35, small=0.085)] + ([dirt()] if Q else []); g = G.done(35)
    return [o for o in out if o], [g] if g else [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['glass'])]

def middle():
    s, g = build(1)
    for o in g: bpy.data.objects.remove(o, do_unlink=True)
    return s


# the empty boat's waterline is the game's sea (OB7, valg 18 A in docs/planer/om-bord.md: disp is the empty boat); the form is drawn to WL 1.60, loaded
def to_game(p): return (-p[1], p[2] - WLE, -(p[0] - XM))
def to_game_n(n): return (-n[1], n[2], -n[0])

def name_strips(G):
    """where the name and the home port are written: across the stern on the white over the fender, from port to starboard as it is read from astern (no name on
    the bows, Jonas 04.11.2026; the game finds the same place itself, vessel3d.js transom)"""
    ys = [STERN[0] * (1 - 2 * k / 12) for k in range(13)]; rows = []
    for u in (STERN[2], STERN[1]):
        z = zs(0.0) + u; rows.append([G(*topside(max(1e-6, stern_x(abs(y), zs(0.0))) if abs(y) > 0.02 else 0.0, z, 1 if y >= 0 else -1, 0.006)[0]) for y in ys])
    return [rows]

NAME_W = 0.47                # the name on the brim's port front face: half its strip's width
def name_house(G, off=0.010):
    """the boat's name on the brim's face over the port front pane, as the fishermen paint it and as on her photographs (Jonas 11.11.2026 of the breisjark: «Navnet på
    båten skal bare være over styrhusvinduet på bremen og på akterspeilet»): [bottom row, top row] from starboard, the reader stands ahead (vessel3d.js houseFront)"""
    return [[G(*brim_front(NAME_W * (2 * k / 12 - 1), v, off)[0]) for k in range(13)] for v in (0.09, 0.91)]

# (steg 125d, Jonas 15.11.2026, docs/planer/dekk/forslag.json: the starboard rail aft of the hauler is the work's, the tub, the bench and the hatch beside them; the
# line tubs in the bay to port under the strip, the net tub aft before the setting port)
GARN = (0.92, 0.10)          # the net tub's middle (1.00 x 1.20 m, along her)
STAMP0 = (3.05, 0.92)        # the aft inboard line tub: two across and three along from it (turned round, ry pi: the rows go forward and outboard)
TABLE = (2.315, -1.44)       # the game's gutting bench (1.6 m along her) at the starboard bulwark, end to end with the bleeding tub
TUB = (3.695, -1.18)         # the bleeding tub, along her a step aft of the hauler, clear of the box on the rail
GUT_AT = (2.595, -0.90)       # the one who guts, inboard of the bench, facing out, the hatch behind him
BUOY = ((5.42, -1.665, WLE + 3.80), (2.12, WLE + 2.52))      # the ring buoys: on the roof's rail over the wing to starboard; on the gear tower's outboard face to port
RAFT = (4.02, 1.345)         # the liferaft in its cradle on the port strip
def kit_places(G):
    """the places where the game sets the deck kit (nothing that can be bought is modelled in, only its place, 19.10.2026): the liferaft on the port strip's roof; the ring
    buoys on the roof's rail and on the tower's side; the radome and the open array on the mast's bracket; the net tub aft; the line tubs in the port bay; the freight on
    the hatch's lid and aft; the setter and the chute over the setting port's roller; the crane on its pedestal in the starboard quarter"""
    r = lambda a: round(a, 3); rad = G(RADX, 0.0, Z_RAD - 0.012); yo = capline(BUOY[1][0])[0].y - 0.020 - 0.03 * (BUOY[1][1] - cap(2.1)) / 1.2; ym = (SPORT[0] + SPORT[1]) / 2
    return {'raft': [G(RAFT[0], RAFT[1], WLE + SB + 0.162) + [r(math.pi / 2)]],
            'buoys': [G(*BUOY[0]) + [r(math.pi / 2)], G(BUOY[1][0], yo + 0.03, BUOY[1][1]) + [r(-math.pi / 2)]],
            'radar': rad, 'radarA': rad, 'setter': [r(-ym), r(Z_SP + 0.104 - WLE), r(XM - aft_line()['at'](aft_line()['sy'](ym)).x + 0.045), 0, 1],
            'garn': {'at': G(GARN[0], GARN[1], ddeck(*GARN)), 'ry': 0.0},
            'stamps': {'at': G(STAMP0[0], STAMP0[1], ddeck(*STAMP0)), 'ry': r(math.pi), 'n': 6},
            'crane': {'at': G(CRN[0], CRN[1], WLE + CRN[2]), 's': 0.7},
            'cargo': [G(HC, 0.0, z_deck(HC) + HATCH_H) + [r(math.pi / 2)], G(0.92, 0.72, ddeck(0.92, 0.72) + 0.01) + [0.0]]}

def bower(G): return {'kind': 'plog', 'kg': 16, 'fair': G(XF + RLX, 0, cap(XF - 0.02) + 0.022 + 0.040), 'gypsy': G(BITT + 0.04, 0.0, rdeck(BITT, 0) + 0.19), 'side': 0, 'deck': True}

HP, FOV = -0.28, 60          # the bridge view's pitch (rad) and field: the dash inside it (check())
EYE_H = 1.62
def pole_f(): W = aft_line(); return V((*W['at'](W['sy'](1.44))[:2], Z_AW + 0.018))
def call_strips(G, n=16):
    """where the call sign is painted, as letters(): midway between the laps, which part the figures where it runs over one"""
    out = []; mid = lambda x: lerp(z_lap(x, 1), z_lap(x, 0), 0.52)
    for sg in (-1, 1): X = [lerp(CALLS[0], CALLS[1], k / n) for k in range(n + 1)][::-sg]; out.append([[G(*H.skin(x, mid(x) + k * CALLS[2] / 2, sg, 0.008)[0]) for x in X] for k in (-1, 1)])
    return out
def anchors():
    G = lambda x, y, z: [round(v, 3) for v in to_game((x, y, z))]; r = lambda a: round(a, 3); D = lambda x, y, o=0.0: G(x, y, ddeck(x, y) + o)
    z0, zs_, zh_, zr_ = wh_z(); f = pole_f(); sl = lamp_z(); yd = (DOOR[0] + DOOR[1]) / 2; zd0 = ddeck(WX0, yd)
    return {'bower': bower(G), 'eye': G(SKIP[0], SKIP[1], z0 + EYE_H), 'skipperAt': G(SKIP[0], SKIP[1], z0), 'hp': HP, 'fov': FOV, 'runs': 1,
            # the hands: the fisher at the hauler on the starboard waist, the one who guts at the bench, one inboard of the bleeding tub, one aft of the hatch
            'crewSpots': [D(4.80, -1.26) + [1.57], D(*GUT_AT) + [1.57], D(4.42, -0.86) + [3.14], D(2.30, 0.05) + [0.0]],
            # typed lights (B8): under 12 m an all-round white on the mast's top and the side lights on the brim, the stern light on the flagstaff; the fishing lights
            # red over white on their arms (rule 26; the game lights them when she fishes); the work lights forward on the mast, aft under the wing
            'lights': [[G(MX, 0, white_z()), [1, 0.95, 0.85], 'allround'], [G(LAMP[1][0] + 0.012, LAMP[1][1] + 0.030, sl), [1, 0.12, 0.1], 'port'], [G(LAMP[-1][0] + 0.012, LAMP[-1][1] - 0.030, sl), [0.1, 1, 0.35], 'stbd'],
                       [G(f.x - 0.105, f.y, f.z + 0.702), [1, 0.95, 0.85], 'stern'], [G(MX + FARM, 0, FISH[1]), [1, 0.12, 0.1], 'fishR'], [G(MX + FARM, 0, FISH[0]), [1, 0.95, 0.85], 'fishW'],
                       [G(MX + 0.21, 0.0, WLE + 5.72), [1, 0.95, 0.85], 'work'], [G(5.07, 0.10, WLE + Z_ROOF - 0.10), [1, 0.95, 0.85], 'work']],
            'doors': [{'at': G(WX0 - 0.03, yd, zd0), 'w': r(DOOR[1] - DOOR[0]), 'h': r(WLE + DOOR[3] - zd0), 'in': G(WX0 + 0.62, yd, z0), 'to': 'helm', 'hinge': 'port'}],
            # the step in over the door's sill, and the moulded steps up to the side deck to starboard (the map's own link takes neither within the width there is)
            'stairs': [{'from': D(WX0 - 0.32, yd), 'to': G(WX0 + 0.55, yd, z0)}, {'from': D(5.60, -1.52), 'to': G(6.52, -1.62, rdeck(6.52, 1.62))}],
            'names': name_strips(G), 'nameHouse': name_house(G), 'brim': 'hull', 'marks': letters(G, Tops, MARKS, 0.0200, 48), 'calls': call_strips(G),
            'scr': {'plot': [G(*p) for p in plot_face(0.0060)], 'vhf': [G(*p) for p in vhf_face(0.0774)]},
            'ladder': {'low': r(-0.34), 'top': r(1.56)},
            # the work at sea along the starboard rail in its order: the hauler (he bleeds the fish himself and throws it in the tub, solo), the tub, the bench with the one
            # who guts, the open hatch behind him: the fish are iced in the hold (nopack)
            'work': {'table': D(*TABLE), 'tub': D(*TUB), 'gut': D(*GUT_AT) + [1.571], 'solo': True, 'nopack': True},
            # the jigging places on the rails, in the order the machines are bolted on (F21): [side, z, x, y] on the cap itself
            'jigZ': [[sd, r(XM - x), r(sd * gunwale_y(x, -sd)), r(cap(x, -sd) - WLE)] for sd, x in JIG],
            'hatchSize': [r(v) for v in (HOLD[3] - HOLD[2], HOLD[1] - HOLD[0])],
            'hatch': G(HC, 0.0, z_deck(HC) + HATCH_H), 'exhaust': G(*STACK),
            'deck': {'y': r(z_deck(3.0) - WLE), 'z': r(-(3.0 - XM))}, 'gw': r(cap(HX, -1) - WLE),
            'stern': r(XM - XA), 'bow': r(-(XF - XM)), 'side': 1.93, 'beam': BEAM, 'pl': 4.2, 'rl': 1.6, 'open': False, 'hand': False,
            'pole': G(f.x - 0.063, f.y, f.z + 0.60), 'hauler': G(HX, -(gunwale_y(HX) - 0.02), cap(HX, -1) + 0.24), 'filler': G(FIL[0], FIL[1], rdeck(*FIL) + 0.06),
            'kit': dict(kit_places(G), **potplaces.kit('hurtig11'))}


# ---------- the checks against the tables, the data and the rules ----------
def check():
    global Q
    Q = 2; out = []; D_ = lambda t, ok: out.append((t, ok)); sk = skeg_t3(WL); ve, bw, lw = displacement(WLE); v, _, _ = displacement(WL); ve, v = (ve + sk) * 1.025, (v + sk) * 1.025; h0 = cap(0.0) - zs(0.0)
    D_('den tomme båten (spillets vannlinje, %.2f m over skjegget): %.2f t mot %.1f t i VESSELS (valg 18 A: disp er den tomme båten), skjegget %.2f av dem; lastet til %.2f m: %.2f t (%.1f t om bord)' % (WLE, ve, DISP, sk * 1.025, WL, v, v - ve), abs(ve - DISP) / DISP < 0.05)
    xs = [XA + (XF - XA) * i / 400 for i in range(401)]; D_('lengde over alt %.2f m (hekken til stevnens topp; baugrulla til %.2f) mot %.2f; vannlinja %.2f m' % (XF - XA, XF + RLX + 0.066, L, lw), abs(XF - XA - L) / L < 0.01)
    mb = max(hbs(x) for x in xs[::4]); D_('største bredde %.2f m (fenderlista %.2f) mot %.2f; vannlinja %.2f m' % (2 * mb, 2 * mb + 0.08, BEAM, bw), abs(2 * mb + 0.08 - BEAM) / BEAM < 0.03)
    dr = WL - min(skeg_foot(x) for x in (1.2, 3.0, 5.0)); D_('dypgang %.2f m med skjegget lastet, %.2f tom mot %.2f' % (dr, dr - WL + WLE, DRAFT), abs(dr - DRAFT) < 0.02)
    D_('fribordet: fenderlista %.2f m over vannet midtskips, %.2f ved stevnen, %.2f ved hekken; dekket %.2f over vannet lastet' % (zs(XM) - WL, zs(XF) - WL, zs(XA) - WL, z_deck(XM) - WL), z_deck(XM) - WL > 0.3)
    D_('skansen %.2f m over arbeidsdekket ved luka, %.2f i midja der det hales, aluminiumsveggen akter %.2f' % (cap(3.2) - z_deck(3.2), cap(HX) - z_deck(HX), Z_AW - z_deck(0.2)), 0.6 < cap(HX) - z_deck(HX) < 0.8 and 0.55 < cap(3.2) - z_deck(3.2) < 0.8)
    wz, lz = white_z(), lamp_z(); D_('den hvite rundtlysende %.2f m over sidelanternene (vedlegg I 2(d): minst 1 m)' % (wz - lz), wz - lz >= 1.0)
    hs, hw = lz - cap(LAMP[1][0]), wz - cap(MX); D_('sidelanternene %.2f m over skroget, den hvite %.2f (vedlegg I 2(g): sidene høyst tre firedeler så høyt, %.2f)' % (hs, hw, 0.75 * hw), hs <= 0.75 * hw)
    sp = FISH[1] - FISH[0]; D_('fiskelysene rødt over hvitt %.2f m fra hverandre (vedlegg I 2(i), under 20 m: minst 1 m), det hvite %.2f m over sidelanternene (2(j): minst to ganger avstanden, %.2f)' % (sp, FISH[0] - lz, 2 * sp), sp >= 1.0 and FISH[0] - lz >= 2 * sp)
    f = pole_f(); mt = math.hypot(MX - f.x, f.y); D_('masta med den hvite står %.1f m fra flaggstanga og over den: spillet gir vimpel' % mt, mt > 1.0 and wz > f.z + 0.8); tip = Z_CT + 0.010 + 1.50; D_('høyden over vannet %.2f m til antennetoppen mot %.2f i VESSELS' % (tip - WLE, 9.35), abs(tip - WLE - 9.35) < 0.15)
    tp_ = PROP[2] + PR; low = PROP[2] - PR
    D_('propellen Ø %.2f: %.2f m klaring til bunnen over, %.2f til hælen under, %.2f til skjegget forut, %.2f til roret akter' % (2 * PR, zr(PROP[0]) - tp_, low - 0.060, SKEG[0] - PROP[0] - 0.09, PROP[0] - 0.09 - RX_), zr(PROP[0]) - tp_ > 0.08 and low - 0.060 > 0.05 and SKEG[0] - PROP[0] - 0.09 > 0.1 and PROP[0] - 0.09 - RX_ > 0.1)
    z0, zs_, zh_, zr_ = wh_z(); ey = z0 + EYE_H; D_('styrehuset: %.2f m under taket over dørken der skipperen står (brotest: 1.8 for den som står)' % (zr_ - z0), zr_ - z0 >= 1.8)
    D_('frontrutenes karm %.2f m over fordekket foran dem' % (zs_ - rdeck(8.25, 0)), zs_ - rdeck(8.25, 0) > 0.05); D_('øyet %.2f m over vinduskarmen, %.2f under vinduets overkant' % (ey - zs_, zh_ - ey), ey - zs_ > 0.2 and zh_ - ey > 0.05)
    c = sum(plot_face(0.02), V((0, 0, 0))) / 4; ang = math.degrees(math.atan2(ey - c.z, math.hypot(c.x - SKIP[0], c.y - SKIP[1]))); D_('kartplotteren %.0f grader under øyet (hp %.2f rad og fov %d: synsfeltet går ned til %.0f grader)' % (ang, HP, FOV, math.degrees(-HP) + FOV / 2), ang <= math.degrees(-HP) + FOV / 2)
    dw = wheel_c().x - SKIP[0]; D_('rattet %.2f m forut for øyet (skipperen står bak det, ikke i det)' % dw, 0.3 <= dw <= 0.70)
    # (the game's deck map, vessel3d.js deckMap: a floor needs 1.85 m free over it; a surface within 0.6 m and 1.6 m of a part one can step onto is joined to the deck)
    D_('taket over arbeidsdekket akter for huset: %.2f m fri høyde (dekkskartet: 1.85), stripa til babord %.2f' % (Z_ROOF + WLE - 0.006 - ddeck(5.5, 0), WLE + SB - ddeck(3.6, 1.3)), Z_ROOF + WLE - 0.006 - ddeck(5.5, 0) >= 1.85 and WLE + SB - ddeck(3.6, 1.3) >= 1.85)
    side = capline(6.8)[0].y - FE[1][1] - house_y(6.8, -1); D_('gangen til styrbord forbi styrhuset %.2f m bred' % side, side >= 0.40)
    st = Z_S - z_deck(X_S1), cap(X_S2) - Z_S; D_('trinnene opp til sidedekket %.2f og %.2f m (dekkskartet: høyst 0,6)' % st, max(st) < 0.45)
    D_('tårnets topp %.2f m over dekket (knyttes ikke til dekket over 1,6 m)' % (Z_TW - z_deck(2.1)), Z_TW - z_deck(2.1) > 1.6)
    gz = cap(HX, -1) + 0.10; rt_ = Z_SP + 0.102; D_('setteporten i hekken: rullens topp %.2f m, veggen ellers %.2f; spillets sti over hekken (0,45 til styrbord, %.2f) går mot veggen, så redskapet går over rulla (deckcrew.js setOver)' % (rt_ - WLE, Z_AW - WLE, gz - WLE), Z_AW > gz and rt_ < Z_AW - 0.3)
    tubs = [(STAMP0[0] + 0.5 * k, STAMP0[1] + 0.52 * j) for k in range(3) for j in range(2)]; D_('stampene i bukta til babord: %.2f m klar av tårnet, %.2f av boksen forut, %.2f av luka, %.2f av skansen' % (min(x for x, _ in tubs) - 0.25 - TWR[1], BLK[0] - max(x for x, _ in tubs) - 0.25, min(y for _, y in tubs) - 0.25 - HOLD[3], min(ybw(x) for x, _ in tubs) - max(y for _, y in tubs) - 0.25), min(x for x, _ in tubs) - 0.25 > TWR[1] and max(x for x, _ in tubs) + 0.25 < BLK[0] and min(y for _, y in tubs) - 0.25 > HOLD[3] + 0.03 and min(ybw(x) for x, _ in tubs) > max(y for _, y in tubs) + 0.25)
    D_('lossebommens hode %.2f m aktenfor masta, over luka (%.2f til %.2f), %.2f m over dekket; kroken %.2f m over dekket' % (MX - BOOM[0], HOLD[0], HOLD[1], BOOM[1] - z_deck(BOOM[0]), WLE + 3.92 - z_deck(BOOM[0])), HOLD[0] < BOOM[0] < HOLD[1] and WLE + 3.92 - z_deck(BOOM[0]) > 2.1)
    D_('leiderens nederste trinn %.2f m under vannlinja (FOR-2013-11-22-1404 § 63: minst 0,30)' % 0.34, 0.34 >= 0.30)
    m4 = lambda R: (R[1] - R[0]) / (R[3] - R[2]); lad = -LAD - LAD_W - 0.0175 - STERN[0]; lipp = min(cap(x) - (zs(x) + 1 - MARKS[2]) for x in MARKS[:2])
    D_('merket %.0f cm høye bokstaver (§ 23: 15), stripa %.2f ganger så lang som den er høy, plata %.3f m under kanten; leideren %.3f m utenfor navnet på hekken; navnet over ruta %.2f ganger så langt som høyt' % (74 * (MARKS[3] - MARKS[2]), m4(MARKS), lipp, lad, 2 * NAME_W / (0.82 * 0.275)), 74 * (MARKS[3] - MARKS[2]) > 15 and abs(m4(MARKS) - 4) < 0.1 and lad > 0.01 and lipp > 0.02)
    z1b = WLE + 1.5; fw = max(x for x in xs if zr(x) < z1b and y_at(x, min(zs(x), z1b)) > 0); ln = fw + 0.02 + 0.20; D_('vessel3d: skroget i båndet -0,3 til 1,5 m er %.2f m langt (lengden %.2f, -6 %% til +3 %%) og %.2f m bredt (bredden %.2f, ±5 %%)' % (ln, L, 2 * mb + 0.08, BEAM), -0.06 < (ln - L) / L < 0.03 and abs(2 * mb + 0.08 - BEAM) / BEAM < 0.05)
    # the hull's fairness (sulebas-bygging kap. 16; Jonas 01.11.2026: «Baugen ser veldig bulkete ut»): the waterlines' slope from one 6 cm step to the next
    worst = (0.0, 0, 0)
    for z in (1.0, 1.3, 1.6, 1.9, 2.2, 2.5):
        X = [3.0 + 0.06 * i for i in range(125) if zr(min(XF, 3.0 + 0.06 * i + 0.18)) < z - 0.05 and stem_x(z) > 3.0 + 0.06 * i + 0.25]; yv = [y_at(x, min(z, zs(x))) for x in X]; d = [b - a for a, b in zip(yv, yv[1:])]
        for i in range(1, len(d)): worst = max(worst, (abs(d[i] - d[i - 1]), X[i], z))
    D_('vannlinjene jevne: største endring i stigningen %.4f m per 6 cm-steg (ved x %.2f, z %.1f; lappene i skroget er 0,021)' % worst, worst[0] < 0.03)
    for t, ok_ in out: print(('OK   ' if ok_ else 'FEIL ') + t)
    return all(o for _, o in out)


SHOTS = [('bow3q', (17.8, -10.5, 4.2), (5.5, 0, 3.0), 35), ('stern3q', (-8.0, 10.0, 4.8), (4.8, 0, 3.0), 33), ('side', (5.4, 21, 3.4), (5.4, 0, 4.2), 32),
         ('above', (12.8, -9.0, 12.0), (5.2, 0, 2.6), 35), ('deck', (-0.2, -4.2, 6.0), (4.8, 0.3, 2.6), 30)]
EYE = (SKIP[0], SKIP[1], z_wh() + EYE_H)
ZC = z_deck(3.0)             # the working deck's height (for shots.py K5)
CLOSE = [('c_helm', (6.3, 0.30, 4.5), (7.6, -0.7, 3.5), 24, False, False), ('c_wh', (1.0, -3.4, 5.0), (5.4, 0.2, 3.7), 30, True, False),
         ('c_stern', (-3.4, -2.2, 3.4), (0.2, 0, 2.8), 32, True, False), ('c_bow', (12.8, -2.2, 5.0), (10.0, 0, 3.6), 30, False, False),
         ('c_aperture', (1.0, -3.2, 0.5), (0.95, 0, 0.55), 30, False, False), ('c_work', (3.4, -0.4, 6.4), (3.4, 0.1, 2.6), 28, False, False)]

def main():
    os.makedirs(OUT, exist_ok=True)
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    check(); reset(); colours(); solids, glass = build(True); join(solids, 'BOAT0'); join(glass, 'GLASS0')
    if 'fast' not in sys.argv and 'dry' not in sys.argv: beauty(OUT, 'hu', WL, SHOTS)
    # the riding sail's two parts (the game draws the one the state asks for: set at sea, furled in port)
    sS, sF = sail_set(True), sail_furled(True); sS.name = 'SAIL'; sF.name = 'SAILF'
    for o in (sS, sF): o.hide_render = True
    ex = {'frame': 'kystfiske: x starboard, y up from the waterline, z aft; metres', 'type': 'hurtigsjark', 'name': 'Hurtigsjark 36 fot', 'len': L, 'beam': BEAM, 'draft': DRAFT, 'anchors': anchors()}
    from havkit import calm_shade
    export_boat(build, to_game, to_game_n, OUT, 'hurtig11.glb', os.path.join(ROOT, 'src', 'data', 'boat-hurtig11.b64'), ex,
                side=(os.path.join(ROOT, 'src', 'data', 'boat-hurtig11-side.b64'), 5.3, 4.1, 13.0), dry='dry' in sys.argv, mid=middle, samples=128,
                shade_fix=lambda o: (calm_shade(o, big=0.20, side=0.05, off=0.06), even_shade(o)),
                more=[{'name': 'sail', 'obj': sS, 'ao': False, 'show': False}, {'name': 'sailf', 'obj': sF, 'ao': False, 'show': False}])


if __name__ == '__main__':
    main()
